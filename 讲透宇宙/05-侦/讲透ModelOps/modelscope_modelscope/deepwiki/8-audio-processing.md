<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/modelscope · page 8 Audio Processing · fetched 2026-11-28 -->

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modelscope/models/audio/sv/DTDNN.py](modelscope/models/audio/sv/DTDNN.py)
- [modelscope/models/audio/sv/DTDNN_layers.py](modelscope/models/audio/sv/DTDNN_layers.py)
- [modelscope/models/audio/sv/ERes2Net.py](modelscope/models/audio/sv/ERes2Net.py)
- [modelscope/models/audio/sv/ERes2NetV2.py](modelscope/models/audio/sv/ERes2NetV2.py)
- [modelscope/models/audio/sv/ERes2Net_aug.py](modelscope/models/audio/sv/ERes2Net_aug.py)
- [modelscope/models/audio/sv/Res2Net.py](modelscope/models/audio/sv/Res2Net.py)
- [modelscope/models/audio/sv/ResNet.py](modelscope/models/audio/sv/ResNet.py)
- [modelscope/models/audio/sv/cluster_backend.py](modelscope/models/audio/sv/cluster_backend.py)
- [modelscope/models/audio/sv/ecapa_tdnn.py](modelscope/models/audio/sv/ecapa_tdnn.py)
- [modelscope/models/audio/sv/lanuage_recognition_eres2net.py](modelscope/models/audio/sv/lanuage_recognition_eres2net.py)
- [modelscope/models/audio/sv/lanuage_recognition_model.py](modelscope/models/audio/sv/lanuage_recognition_model.py)
- [modelscope/models/audio/sv/speaker_change_locator.py](modelscope/models/audio/sv/speaker_change_locator.py)
- [modelscope/models/audio/sv/speaker_change_locator_xvector.py](modelscope/models/audio/sv/speaker_change_locator_xvector.py)
- [modelscope/pipelines/audio/language_recognition_eres2net_pipeline.py](modelscope/pipelines/audio/language_recognition_eres2net_pipeline.py)
- [modelscope/pipelines/audio/language_recognition_pipeline.py](modelscope/pipelines/audio/language_recognition_pipeline.py)
- [modelscope/pipelines/audio/segmentation_clustering_pipeline.py](modelscope/pipelines/audio/segmentation_clustering_pipeline.py)
- [modelscope/pipelines/audio/speaker_change_locating_pipeline.py](modelscope/pipelines/audio/speaker_change_locating_pipeline.py)
- [modelscope/pipelines/audio/speaker_verification_eres2net_pipeline.py](modelscope/pipelines/audio/speaker_verification_eres2net_pipeline.py)
- [modelscope/pipelines/audio/speaker_verification_eres2netv2_pipeline.py](modelscope/pipelines/audio/speaker_verification_eres2netv2_pipeline.py)
- [modelscope/pipelines/audio/speaker_verification_light_pipeline.py](modelscope/pipelines/audio/speaker_verification_light_pipeline.py)
- [modelscope/pipelines/audio/speaker_verification_res2net_pipeline.py](modelscope/pipelines/audio/speaker_verification_res2net_pipeline.py)
- [modelscope/pipelines/audio/speaker_verification_resnet_pipeline.py](modelscope/pipelines/audio/speaker_verification_resnet_pipeline.py)
- [modelscope/pipelines/audio/speech_separation_pipeline.py](modelscope/pipelines/audio/speech_separation_pipeline.py)
- [modelscope/preprocessors/asr.py](modelscope/preprocessors/asr.py)
- [modelscope/utils/audio/audio_utils.py](modelscope/utils/audio/audio_utils.py)
- [modelscope/utils/pipeline_schema.json](modelscope/utils/pipeline_schema.json)
- [requirements/audio.txt](requirements/audio.txt)
- [requirements/audio/audio_asr.txt](requirements/audio/audio_asr.txt)
- [tests/pipelines/test_automatic_speech_recognition.py](tests/pipelines/test_automatic_speech_recognition.py)
- [tests/pipelines/test_face_recognition_onnx_transface.py](tests/pipelines/test_face_recognition_onnx_transface.py)
- [tests/pipelines/test_speaker_verification.py](tests/pipelines/test_speaker_verification.py)

</details>



This page documents ModelScope's audio processing capabilities, covering speech recognition, speaker verification, language recognition, speaker diarization, and speech separation tasks. Audio processing in ModelScope follows the unified pipeline architecture, providing consistent interfaces for diverse audio AI tasks.

For text-to-speech and audio generation tasks, see [Multi-Modal Tasks](#9). For audio feature extraction in multi-modal contexts, see [Multi-Modal Model Architectures](#9.2).

## Audio Task Overview

ModelScope supports multiple audio processing tasks through specialized pipelines and models. The audio domain integrates with the broader pipeline system while providing audio-specific preprocessing and model architectures.

```mermaid
graph TB
    subgraph "Audio Tasks"
        ASR["auto_speech_recognition"]
        SV["speaker_verification"] 
        LRE["speech_language_recognition"]
        SD["speaker_diarization"]
        SS["speech_separation"]
        ANS["acoustic_noise_suppression"]
        AEC["acoustic_echo_cancellation"]
        AQ["audio_quantization"]
    end
    
    subgraph "Pipeline Registration"
        PIPELINES["PIPELINES Registry"]
        TasksEnum["Tasks Enumeration"]
    end
    
    subgraph "Audio Utilities"
        AudioUtils["audio_utils.py"]
        ASRPreproc["asr.py preprocessor"]
        WavToScp["WavToScp"]
    end
    
    subgraph "Model Architectures"
        FunASR["FunASR Integration"]
        ERes2Net["ERes2Net Models"]
        CAMPPlus["CAMPPlus Models"] 
        ECAPATDNN["ECAPA-TDNN Models"]
        ClusterBackend["ClusterBackend"]
    end
    
    ASR --> PIPELINES
    SV --> PIPELINES  
    LRE --> PIPELINES
    SD --> PIPELINES
    SS --> PIPELINES
    
    PIPELINES --> AudioUtils
    AudioUtils --> WavToScp
    AudioUtils --> ASRPreproc
    
    PIPELINES --> FunASR
    PIPELINES --> ERes2Net
    PIPELINES --> CAMPPlus
    PIPELINES --> ECAPATDNN
    PIPELINES --> ClusterBackend
```

**Sources:** [modelscope/utils/constant.py:Tasks](), [modelscope/pipelines/builder.py:PIPELINES](), [modelscope/utils/audio/audio_utils.py:1-354]()

## Core Audio Utilities

The audio utilities provide fundamental functions for audio data handling, format conversion, and preprocessing operations across all audio tasks.

### Audio Format Support and Conversion

ModelScope supports multiple audio formats and provides utilities for seamless format conversion and data extraction.

```mermaid
graph LR
    subgraph "Supported Formats"
        FLAC[".flac"]
        MP3[".mp3"] 
        OGG[".ogg"]
        OPUS[".opus"]
        WAV[".wav"]
        PCM[".pcm"]
    end
    
    subgraph "Format Utilities"
        extract_pcm_from_wav["extract_pcm_from_wav()"]
        ndarray_pcm_to_wav["ndarray_pcm_to_wav()"]
        load_bytes_from_url["load_bytes_from_url()"]
    end
    
    subgraph "Data Generation"
        generate_scp_from_url["generate_scp_from_url()"]
        generate_sv_scp_from_url["generate_sv_scp_from_url()"]
        generate_sd_scp_from_url["generate_sd_scp_from_url()"]
    end
    
    FLAC --> extract_pcm_from_wav
    MP3 --> extract_pcm_from_wav
    WAV --> extract_pcm_from_wav
    
    extract_pcm_from_wav --> generate_scp_from_url
    load_bytes_from_url --> generate_scp_from_url
    
    generate_scp_from_url --> generate_sv_scp_from_url
    generate_scp_from_url --> generate_sd_scp_from_url
```

**Sources:** [modelscope/utils/audio/audio_utils.py:20-21](), [modelscope/utils/audio/audio_utils.py:90-122](), [modelscope/utils/audio/audio_utils.py:150-195](), [modelscope/utils/audio/audio_utils.py:211-302]()

### Audio Preprocessing Pipeline

The `WavToScp` preprocessor provides a unified interface for converting various audio inputs into the format expected by ModelScope audio models.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `WavToScp` | Audio format preprocessing | `__call__()`, `forward()`, `config_checking()` |
| `TtsTrainType` | TTS training type constants | `TRAIN_TYPE_SAMBERT`, `TRAIN_TYPE_BERT`, `TRAIN_TYPE_VOC` |
| `TtsCustomParams` | TTS parameter definitions | `VOICE_NAME`, `AM_CKPT`, `VOC_CKPT` |

**Sources:** [modelscope/preprocessors/asr.py:15-17](), [modelscope/utils/audio/audio_utils.py:23-39]()

## Speaker Verification System

Speaker verification determines whether two audio samples belong to the same speaker. ModelScope provides multiple speaker verification architectures through a unified pipeline interface.

### Speaker Verification Pipeline Architecture

```mermaid
graph TB
    subgraph "Pipeline Interface"
        SpeakerVerificationPipeline["SpeakerVerificationPipeline"]
        Res2Net_Pipeline["Res2Net_Pipeline"]
        ERes2Net_Pipeline["ERes2Net_Pipeline"] 
        ERes2NetV2_Pipeline["ERes2NetV2_Pipeline"]
        ResNet_Pipeline["ResNet_Pipeline"]
    end
    
    subgraph "Model Architectures"
        ERes2Net["SpeakerVerificationERes2Net"]
        ERes2NetV2["SpeakerVerificationERes2NetV2"]
        CAMPPlus["SpeakerVerificationCAMPPlus"]
        Res2Net["Res2Net Model"]
        ResNet["ResNet Model"]
        ECAPATDNN["ECAPA-TDNN Model"]
    end
    
    subgraph "Processing Steps"
        preprocess["preprocess()"]
        forward["forward()"]
        postprocess["postprocess()"]
        compute_cos_similarity["compute_cos_similarity()"]
    end
    
    SpeakerVerificationPipeline --> preprocess
    Res2Net_Pipeline --> preprocess
    ERes2Net_Pipeline --> preprocess
    
    preprocess --> forward
    forward --> postprocess
    postprocess --> compute_cos_similarity
    
    forward --> ERes2Net
    forward --> CAMPPlus
    forward --> Res2Net
    forward --> ECAPATDNN
```

**Sources:** [modelscope/pipelines/audio/speaker_verification_light_pipeline.py:25-27](), [modelscope/pipelines/audio/speaker_verification_res2net_pipeline.py:23-25](), [modelscope/pipelines/audio/speaker_verification_eres2net_pipeline.py:23-25]()

### Speaker Verification Models

ModelScope implements several state-of-the-art speaker verification architectures, each registered with specific model names:

| Architecture | Model Registration | Key Features |
|--------------|-------------------|--------------|
| `ERes2Net` | `Models.eres2net_sv` | Enhanced Res2Net with local/global fusion |
| `ERes2Net_aug` | `Models.eres2net_aug_sv` | Augmented version with more parameters |
| `ERes2NetV2` | `Models.eres2netv2_sv` | Optimized version with pruned structures |
| `CAMPPlus` | `Models.campplus_sv` | Context-Aware Multi-Path Plus architecture |
| `ECAPA-TDNN` | `Models.ecapa_tdnn_sv` | Emphasized Channel Attention TDNN |

**Sources:** [modelscope/models/audio/sv/ERes2Net.py:299-301](), [modelscope/models/audio/sv/ERes2Net_aug.py:295-297](), [modelscope/models/audio/sv/ERes2NetV2.py:285-287](), [modelscope/models/audio/sv/DTDNN.py:149-151]()

## Speech Recognition System

Automatic Speech Recognition (ASR) converts spoken language into text. ModelScope integrates with FunASR for advanced speech recognition capabilities.

### ASR Pipeline Integration

```mermaid
graph TB
    subgraph "ASR Pipeline Entry"
        Tasks_auto_speech_recognition["Tasks.auto_speech_recognition"]
        pipeline_function["pipeline()"]
    end
    
    subgraph "Preprocessing"
        WavToScp["WavToScp preprocessor"]
        config_checking["config_checking()"]
        env_setting["env_setting()"]
    end
    
    subgraph "FunASR Integration"
        funasr_models["FunASR Models"]
        paraformer["Paraformer Models"]
        uniASR["UniASR Models"]
        conformer["Conformer Models"]
    end
    
    subgraph "Configuration"
        model_config["Model Configuration"]
        am_model_config["am_model_config"]
        lm_model_config["lm_model_config"]
        vocab_file["vocab_file"]
    end
    
    Tasks_auto_speech_recognition --> pipeline_function
    pipeline_function --> WavToScp
    WavToScp --> config_checking
    config_checking --> env_setting
    
    config_checking --> model_config
    model_config --> am_model_config
    model_config --> lm_model_config
    model_config --> vocab_file
    
    env_setting --> funasr_models
    funasr_models --> paraformer
    funasr_models --> uniASR
    funasr_models --> conformer
```

**Sources:** [modelscope/preprocessors/asr.py:80-234](), [tests/pipelines/test_automatic_speech_recognition.py:83-267]()

### ASR Model Support

ModelScope supports various ASR model architectures through FunASR integration:

| Model Family | Example Model ID | Features |
|-------------|------------------|----------|
| Paraformer | `damo/speech_paraformer_asr_nat-zh-cn-16k-common-vocab8358-tensorflow1` | Non-autoregressive transformer |
| UniASR | `damo/speech_UniASR_asr_2pass-zh-cn-16k-common-vocab8358-tensorflow1-online` | Two-pass architecture |
| Conformer | `damo/speech_conformer_asr_nat-zh-cn-16k-aishell1-vocab4234-pytorch` | Convolution-augmented transformer |

**Sources:** [tests/pipelines/test_automatic_speech_recognition.py:84-267]()

## Language Recognition System  

Speech language recognition identifies the language spoken in audio input. ModelScope provides models based on ERes2Net and CAMPPlus architectures.

### Language Recognition Architecture

```mermaid
graph TB
    subgraph "Language Recognition Pipeline"
        LanguageRecognitionPipeline["LanguageRecognitionPipeline"]
        speech_language_recognition["Tasks.speech_language_recognition"]
    end
    
    subgraph "Model Architectures"
        LanguageRecognitionERes2Net["LanguageRecognitionERes2Net"]
        LanguageRecognitionCAMPPlus["LanguageRecognitionCAMPPlus"]
    end
    
    subgraph "Components"
        encoder["Encoder (ERes2Net/CAMPPlus)"]
        backend["LinearClassifier Backend"]
        extract_feature["_extract_feature()"]
    end
    
    subgraph "Processing Flow"
        preprocess_lre["preprocess()"]
        forward_lre["forward()"]
        postprocess_lre["postprocess()"]
    end
    
    speech_language_recognition --> LanguageRecognitionPipeline
    LanguageRecognitionPipeline --> preprocess_lre
    preprocess_lre --> forward_lre
    forward_lre --> postprocess_lre
    
    forward_lre --> LanguageRecognitionERes2Net
    forward_lre --> LanguageRecognitionCAMPPlus
    
    LanguageRecognitionERes2Net --> encoder
    LanguageRecognitionCAMPPlus --> encoder
    encoder --> backend
    encoder --> extract_feature
```

**Sources:** [modelscope/pipelines/audio/language_recognition_pipeline.py:25-28](), [modelscope/models/audio/sv/lanuage_recognition_model.py:48-50](), [modelscope/models/audio/sv/lanuage_recognition_eres2net.py:49-51]()

## Speaker Diarization System

Speaker diarization segments audio by speaker identity and determines "who spoke when". ModelScope provides clustering-based diarization with optional speaker change locating.

### Diarization Pipeline Architecture

```mermaid
graph TB
    subgraph "Diarization Pipeline"
        SegmentationClusteringPipeline["SegmentationClusteringPipeline"]
        SpeakerChangeLocatingPipeline["SpeakerChangeLocatingPipeline"]
    end
    
    subgraph "Processing Steps"
        vad_preprocessing["VAD Preprocessing"]
        segmentation["Segmentation (chunk())"]
        embedding_extraction["Embedding Extraction"]
        clustering["Clustering"]
        postprocessing["Post-processing"]
    end
    
    subgraph "Supporting Models"
        sv_pipeline["Speaker Verification Pipeline"]
        vad_pipeline["VAD Pipeline"]
        change_locator_pipeline["Change Locator Pipeline"]
    end
    
    subgraph "Clustering Backend"
        ClusterBackend["ClusterBackend"]
        SpectralCluster["SpectralCluster"]
        UmapHdbscan["UmapHdbscan"]
    end
    
    SegmentationClusteringPipeline --> vad_preprocessing
    vad_preprocessing --> segmentation
    segmentation --> embedding_extraction
    embedding_extraction --> clustering
    clustering --> postprocessing
    
    vad_preprocessing --> vad_pipeline
    embedding_extraction --> sv_pipeline
    postprocessing --> change_locator_pipeline
    
    clustering --> ClusterBackend
    ClusterBackend --> SpectralCluster
    ClusterBackend --> UmapHdbscan
```

**Sources:** [modelscope/pipelines/audio/segmentation_clustering_pipeline.py:26-28](), [modelscope/pipelines/audio/speaker_change_locating_pipeline.py:24-26](), [modelscope/models/audio/sv/cluster_backend.py:135-137]()

### Clustering Algorithms

ModelScope implements two clustering approaches for speaker diarization:

| Algorithm | Implementation | Use Case |
|-----------|----------------|----------|
| `SpectralCluster` | Unnormalized Laplacian spectral clustering | Small to medium datasets (<2048 embeddings) |
| `UmapHdbscan` | UMAP + HDBSCAN clustering | Large datasets (≥2048 embeddings) |

**Sources:** [modelscope/models/audio/sv/cluster_backend.py:17-100](), [modelscope/models/audio/sv/cluster_backend.py:102-133](), [modelscope/models/audio/sv/cluster_backend.py:159-164]()

## Audio Model Architectures

ModelScope implements several advanced neural architectures specifically designed for audio processing tasks.

### Enhanced Res2Net (ERes2Net) Family

The ERes2Net family incorporates local and global feature fusion for improved speaker recognition performance:

```mermaid
graph TB
    subgraph "ERes2Net Architecture"
        input_layer["Input Layer (1 → m_channels)"]
        layer1["Layer1 (BasicBlockERes2Net)"]
        layer2["Layer2 (BasicBlockERes2Net)"] 
        layer3["Layer3 (BasicBlockERes2Net_AFF)"]
        layer4["Layer4 (BasicBlockERes2Net_AFF)"]
    end
    
    subgraph "Feature Fusion"
        fuse_mode12["AFF Fusion 1-2"]
        fuse_mode123["AFF Fusion 1-2-3"]
        fuse_mode1234["AFF Fusion 1-2-3-4"]
    end
    
    subgraph "Pooling and Output"
        pooling_layer["Statistics Pooling"]
        embedding_layer["Linear Embedding"]
    end
    
    input_layer --> layer1
    layer1 --> layer2
    layer2 --> layer3
    layer3 --> layer4
    
    layer2 --> fuse_mode12
    layer3 --> fuse_mode123
    layer4 --> fuse_mode1234
    
    fuse_mode1234 --> pooling_layer
    pooling_layer --> embedding_layer
```

**Sources:** [modelscope/models/audio/sv/ERes2Net.py:190-297](), [modelscope/models/audio/sv/ERes2Net_aug.py:192-293](), [modelscope/models/audio/sv/ERes2NetV2.py:185-283]()

### CAMPPlus Architecture

CAMPPlus combines frequency convolution modules with densely connected time delay neural networks:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `FCM` | Frequency feature extraction | 2D convolution with residual blocks |
| `CAMDenseTDNNBlock` | Temporal modeling | Dense TDNN with channel attention |
| `TransitLayer` | Dimension reduction | 1x1 convolution between blocks |
| `StatsPool` | Feature aggregation | Statistics pooling (mean + std) |

**Sources:** [modelscope/models/audio/sv/DTDNN.py:24-70](), [modelscope/models/audio/sv/DTDNN.py:72-147]()

---

