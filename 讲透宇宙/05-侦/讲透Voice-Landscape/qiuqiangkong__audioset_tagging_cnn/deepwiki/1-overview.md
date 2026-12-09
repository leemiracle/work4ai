<!-- source: DeepWiki mcp.deepwiki.com · repo qiuqiangkong/audioset_tagging_cnn · page 1 Overview · fetched 2026-12-09 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of the PANNs (Large-Scale Pretrained Audio Neural Networks) repository, which implements a complete system for audio pattern recognition using deep learning on the AudioSet dataset. The system enables audio tagging, sound event detection, and transfer learning for audio classification tasks.

For information about specific data preparation steps, see [Dataset Preparation Workflow](#3.1). For model training procedures, see [Training System](#5). For using pre-trained models, see [Inference System](#6).

## Purpose and Capabilities

PANNs is a research codebase that achieves state-of-the-art performance on large-scale audio classification by training convolutional neural networks directly on raw audio waveforms from the AudioSet dataset. The system provides:

- **Audio Tagging**: Classify audio recordings into 527 AudioSet categories with mAP up to 0.439
- **Sound Event Detection**: Frame-wise detection of audio events in continuous recordings  
- **Transfer Learning**: Fine-tune pre-trained models for custom audio classification tasks
- **Multiple Architectures**: CNN, ResNet, MobileNet variants optimized for audio processing

The system processes approximately 5000 hours of audio data with 527 sound classes, significantly outperforming the Google AudioSet baseline (0.317 mAP vs 0.439 mAP).

## System Architecture Overview

The PANNs system consists of four main subsystems working together to provide end-to-end audio pattern recognition capabilities:

### Core System Components

```mermaid
graph TB
    subgraph "Data Pipeline"
        download["scripts/1_download_dataset.sh<br/>YouTube audio retrieval"]
        pack["scripts/2_pack_waveforms_to_hdf5s.sh<br/>HDF5 storage optimization"]
        index["scripts/3_create_training_indexes.sh<br/>Training index generation"]
        train_script["scripts/4_train.sh<br/>Training orchestration"]
    end
    
    subgraph "Model Zoo"
        cnn14["Cnn14<br/>Main architecture<br/>mAP: 0.431"]
        resnet["ResNet22/38/54<br/>Deep residual networks"]
        mobile["MobileNetV1/V2<br/>Lightweight models"]
        wavegram["Wavegram-Logmel-CNN<br/>Best performance<br/>mAP: 0.439"]
        decision["DecisionLevelMax/Avg/Att<br/>SED-optimized models"]
    end
    
    subgraph "Training System"
        main_py["pytorch/main.py<br/>Training orchestrator"]
        config_py["config.py<br/>527 class taxonomy"]
        data_generator["Data generators<br/>Balanced/Alternate sampling"]
    end
    
    subgraph "Inference System"
        inference_py["pytorch/inference.py<br/>Audio tagging + SED"]
        finetune_py["pytorch/finetune_template.py<br/>Transfer learning"]
        pretrained["Pre-trained checkpoints<br/>Zenodo repository"]
    end
    
    download --> pack
    pack --> index
    index --> train_script
    train_script --> main_py
    
    config_py --> main_py
    data_generator --> main_py
    main_py --> cnn14
    main_py --> resnet
    main_py --> mobile
    main_py --> wavegram
    main_py --> decision
    
    cnn14 --> pretrained
    resnet --> pretrained
    mobile --> pretrained
    wavegram --> pretrained
    decision --> pretrained
    
    pretrained --> inference_py
    pretrained --> finetune_py
```

Sources: [README.md:1-247](), [scripts/1_download_dataset.sh](), [scripts/2_pack_waveforms_to_hdf5s.sh](), [scripts/3_create_training_indexes.sh](), [scripts/4_train.sh](), [pytorch/main.py](), [pytorch/inference.py](), [pytorch/finetune_template.py](), [config.py]()

### Data Flow Architecture

The system processes audio data through a carefully designed pipeline that optimizes for both training efficiency and model performance:

```mermaid
flowchart LR
    subgraph "Raw Data"
        youtube["YouTube Videos<br/>AudioSet URLs"]
        metadata["CSV Metadata<br/>class_labels_indices.csv"]
    end
    
    subgraph "Processed Storage"
        hdf5_wave["HDF5 Waveforms<br/>workspace/hdf5s/waveforms/"]
        hdf5_targets["HDF5 Targets<br/>workspace/hdf5s/targets/"]
        indexes["Training Indexes<br/>Sampling metadata"]
    end
    
    subgraph "Training Data Loading"
        AudioSetDataset["AudioSetDataset<br/>HDF5 data loader"]
        TrainSampler["TrainSampler<br/>Random sampling"]
        BalancedTrainSampler["BalancedTrainSampler<br/>Class-balanced sampling"]
        EvaluateSampler["EvaluateSampler<br/>Sequential evaluation"]
    end
    
    subgraph "Model Training"
        pytorch_main["pytorch/main.py train<br/>Training loop"]
        model_architectures["Model Architectures<br/>CNN14, ResNet, etc."]
        checkpoints["Saved Checkpoints<br/>.pth files"]
    end
    
    youtube --> hdf5_wave
    metadata --> hdf5_targets
    hdf5_wave --> indexes
    hdf5_targets --> indexes
    
    indexes --> AudioSetDataset
    AudioSetDataset --> TrainSampler
    AudioSetDataset --> BalancedTrainSampler
    AudioSetDataset --> EvaluateSampler
    
    TrainSampler --> pytorch_main
    BalancedTrainSampler --> pytorch_main
    EvaluateSampler --> pytorch_main
    
    pytorch_main --> model_architectures
    model_architectures --> checkpoints
```

Sources: [README.md:86-141](), [utils/data_generator.py](), [pytorch/main.py]()

## Key Performance Metrics

The PANNs system achieves state-of-the-art performance on AudioSet classification:

| Model Architecture | mAP Score | Use Case |
|-------------------|-----------|----------|
| Cnn14 | 0.431 | General audio tagging |
| Cnn14_16k | 0.438 | 16kHz optimized |
| Wavegram-Logmel-CNN | 0.439 | Best overall performance |
| Cnn14_DecisionLevelMax | 0.385 | Sound event detection |
| Google Baseline | 0.317 | Reference comparison |

The system processes the AudioSet dataset containing:
- **5000+ hours** of audio data
- **527 sound classes** from AudioSet taxonomy
- **~2M audio clips** across training and evaluation sets
- **1.1 TB** total storage for processed waveforms

Sources: [README.md:3](), [README.md:192-196]()

## Available Model Architectures

The repository provides a comprehensive model zoo with architectures optimized for different use cases:

### CNN Family
- `Cnn6`, `Cnn10`, `Cnn14`: Increasing depth CNN architectures
- `Cnn14_no_specaug`, `Cnn14_no_dropout`: Ablation variants
- `Cnn14_16k`, `Cnn14_8k`: Sample rate optimized versions

### ResNet Family  
- `ResNet22`, `ResNet38`, `ResNet54`: Deep residual networks
- `Res1dNet31`: 1D convolution variant for raw waveform processing

### Specialized Architectures
- `MobileNetV1`, `MobileNetV2`: Lightweight mobile-optimized models
- `LeeNet11`, `LeeNet24`: 1D CNN variants
- `Wavegram_Cnn14`, `Wavegram_Logmel_Cnn14`: Multi-representation models

### Decision-Level Models
- `DecisionLevelMax`: Optimized for sound event detection
- `DecisionLevelAvg`: Average pooling variant
- `DecisionLevelAtt`: Attention-based pooling

Sources: [pytorch/models.py](), [README.md:57-74]()

## Usage Patterns

The system supports three primary usage patterns:

1. **Inference with Pre-trained Models**: Use downloaded checkpoints for immediate audio tagging or sound event detection via `pytorch/inference.py`

2. **Training from Scratch**: Complete data pipeline from raw AudioSet through `scripts/1_download_dataset.sh` → `scripts/4_train.sh` → `pytorch/main.py`

3. **Transfer Learning**: Fine-tune pre-trained models for custom tasks using `pytorch/finetune_template.py` with `Transfer_Cnn14` architecture

The modular design allows users to leverage any combination of these patterns based on their specific requirements and computational resources.

Sources: [README.md:11-82](), [README.md:209-227]()

---

