<!-- source: DeepWiki mcp.deepwiki.com · repo RVC-Project/Retrieval-based-Voice-Conversion-WebUI · page 4 Training Pipeline · fetched 2026-12-09 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config.py](configs/config.py)
- [docs/en/README.en.md](docs/en/README.en.md)
- [docs/fr/README.fr.md](docs/fr/README.fr.md)
- [docs/jp/README.ja.md](docs/jp/README.ja.md)
- [docs/kr/Changelog_KO.md](docs/kr/Changelog_KO.md)
- [docs/kr/README.ko.han.md](docs/kr/README.ko.han.md)
- [docs/kr/README.ko.md](docs/kr/README.ko.md)
- [docs/pt/README.pt.md](docs/pt/README.pt.md)
- [docs/tr/README.tr.md](docs/tr/README.tr.md)
- [infer-web.py](infer-web.py)
- [infer/lib/rmvpe.py](infer/lib/rmvpe.py)
- [infer/lib/train/data_utils.py](infer/lib/train/data_utils.py)
- [infer/lib/train/mel_processing.py](infer/lib/train/mel_processing.py)
- [infer/lib/train/utils.py](infer/lib/train/utils.py)
- [infer/modules/train/train.py](infer/modules/train/train.py)

</details>



The Training Pipeline is the core component of the Retrieval-based Voice Conversion (RVC) system that enables users to create custom voice models. This document explains the complete training process, from raw audio preparation to model deployment.

For information about the inference process, see [Voice Conversion System](#3). For real-time conversion, see [Real-time GUI](#2.2).

## Overview of the Training Pipeline

The RVC Training Pipeline transforms raw voice recordings into a specialized neural model that can convert any source voice into the target voice. The pipeline consists of four major stages:

1. **Data Preprocessing**: Converting raw audio recordings into a standardized format
2. **Feature Extraction**: Extracting acoustic features and pitch information
3. **Model Training**: Training the neural network models for voice conversion
4. **Index Training**: Building a feature retrieval index for top-1 similarity search

```mermaid
flowchart TD
    A["Raw Voice Recordings"] --> B["Data Preprocessing"]
    B --> C["Feature Extraction"]
    C --> D["Model Training"]
    C --> E["Index Training"]
    D --> F["Trained Voice Model (.pth)"]
    E --> G["Feature Index (.index)"]
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class B,C,D,E process;
    class A,F,G data;
```

Sources: [infer-web.py:218-254](), [infer-web.py:258-395](), [infer-web.py:464-612](), [infer-web.py:615-711]()

## Training Data Requirements

For optimal results, the RVC system requires:

- At least 10 minutes of clean audio recordings of the target voice
- Low background noise and consistent recording quality
- Diverse phonetic content (various sounds and speech patterns)
- Consistent voice characteristics across recordings

Audio files should be in WAV format, though the system can convert other formats automatically.

## The One-Key Training Process

The RVC system provides a streamlined "one-key" training option that automatically executes all training stages in sequence.

```mermaid
sequenceDiagram
    participant User
    participant WebUI
    participant DataProcessor
    participant FeatureExtractor
    participant ModelTrainer
    participant IndexTrainer
    
    User->>WebUI: Configure training parameters
    User->>WebUI: Select audio dataset
    User->>WebUI: Start one-key training
    WebUI->>DataProcessor: preprocess_dataset()
    DataProcessor-->>WebUI: Processed data
    WebUI->>FeatureExtractor: extract_f0_feature()
    FeatureExtractor-->>WebUI: Extracted features
    WebUI->>ModelTrainer: click_train()
    ModelTrainer-->>WebUI: Trained model
    WebUI->>IndexTrainer: train_index()
    IndexTrainer-->>WebUI: Feature index
    WebUI-->>User: Complete trained model
```

Sources: [infer-web.py:714-778]()

## Training Pipeline Components

### 1. Data Preprocessing

Data preprocessing standardizes the raw audio data to make it suitable for model training.

```mermaid
flowchart TD
    A["Raw Audio Files"] --> B["Audio Slicing"]
    B --> C["Audio Resampling (to 16kHz)"]
    C --> D["Normalized Audio"]
    D --> E["Preprocessed Dataset\n/logs/{exp_dir}/0_gt_wavs/"]
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class B,C process;
    class A,D,E data;
```

Key preprocessing operations:
- **Audio slicing**: Breaking long audio files into manageable segments
- **Resampling**: Converting all audio to a standard sample rate (16kHz for feature extraction)
- **Normalization**: Adjusting audio volume to a standard level

Sources: [infer-web.py:218-254]()

### 2. Feature Extraction

The feature extraction stage converts preprocessed audio into acoustic features and pitch information required for training.

```mermaid
flowchart TD
    subgraph "Feature Extraction"
        A["Preprocessed Audio"] --> B["HuBERT Feature Extraction"]
        A --> C["F0/Pitch Extraction"]
        
        C -->|"PM"| D1["Parselmouth Algorithm"]
        C -->|"Harvest"| D2["PyWorld Harvest"]
        C -->|"Crepe"| D3["TorchCrepe"]
        C -->|"RMVPE"| D4["RMVPE Algorithm"]
        
        D1 --> E["F0 Features\n/logs/{exp_dir}/2a_f0/"]
        D2 --> E
        D3 --> E
        D4 --> E
        
        E --> F["F0 NSF Features\n/logs/{exp_dir}/2b-f0nsf/"]
        B --> G["Content Features\n/logs/{exp_dir}/3_feature256/ or 3_feature768/"]
    end
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class B,C,D1,D2,D3,D4 process;
    class A,E,F,G data;
```

Key feature extraction components:
- **Content features**: Using HuBERT to extract acoustic features (256-dim for v1 or 768-dim for v2)
- **F0 features**: Extracting pitch information using one of four methods:
  - Parselmouth (PM): Fast and suitable for most voices
  - Harvest: Better for low-pitched voices but slower
  - Crepe: High accuracy but GPU-intensive
  - RMVPE: Best accuracy and performance balance, suitable for all voices

The extracted features are stored in the experiment directory for model training.

Sources: [infer-web.py:258-395](), [infer/lib/rmvpe.py:162-372]()

### 3. Model Training

The model training stage uses the extracted features to train a neural voice conversion model.

```mermaid
flowchart TD
    A["Content Features"] --> E["Data Loader"]
    B["F0 Features"] --> E
    C["F0 NSF Features"] --> E
    D["Speaker ID"] --> E
    
    E --> F["Training Loop"]
    
    G["Pretrained Generator\n(optional)"] --> F
    H["Pretrained Discriminator\n(optional)"] --> F
    
    F --> I["Generator Network"]
    F --> J["Discriminator Network"]
    
    I --> K["Loss Functions"]
    J --> K
    
    K --> L["Gradient Updates"]
    L --> F
    
    F --> M["Checkpoint Saving"]
    M --> N["Final Model\n.pth files"]
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,B,C,D,G,H,N data;
    class E,F,I,J,K,L,M process;
```

Key model training components:
- **Neural architecture**: Uses a GAN-based model with Generator and Discriminator
- **Model versions**: 
  - v1: Uses 256-dim features from 9-layer HuBERT + final_proj
  - v2: Uses 768-dim features from 12-layer HuBERT and adds 3 period discriminators
- **Training parameters**: 
  - batch_size: Amount of data processed in each iteration
  - epochs: Number of complete passes through the training dataset
  - learning_rate: Controls the speed of model updates

During training, the system periodically saves checkpoints to allow resuming training or extracting models at different stages.

Sources: [infer-web.py:464-612](), [infer/modules/train/train.py:95-636]()

### 4. Index Training

The index training stage builds a feature retrieval index that enables the voice conversion system to replace source features with the most similar features from the training set.

```mermaid
flowchart TD
    A["Content Features"] --> B["Feature Concatenation"]
    B --> C["Feature Processing"]
    C -->|"Large Dataset"| D["K-means Clustering\n(for large datasets)"]
    D --> E["FAISS Index Creation"]
    C -->|"Small Dataset"| E
    E --> F["Index Training"]
    F --> G["Add Features to Index"]
    G --> H["Final Index\n.index file"]
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,H data;
    class B,C,D,E,F,G process;
```

Key index training components:
- **Feature concatenation**: Combines all content features into a single large matrix
- **K-means clustering** (for large datasets): Reduces the feature space to improve efficiency
- **FAISS index**: Uses Facebook AI Similarity Search for efficient top-1 retrieval
- **Index parameters**: Configures the index for optimal retrieval performance
  - `n_ivf`: Number of Voronoi cells (calculated based on dataset size)
  - `nprobe`: Number of cells to search during retrieval

The final index is saved alongside the model and is used during inference to perform feature replacement.

Sources: [infer-web.py:615-711]()

## Training Configuration Parameters

The training process can be customized with various parameters:

| Parameter | Description | Default Value | Notes |
|-----------|-------------|---------------|-------|
| `exp_dir` | Experiment directory name | (required) | Created under `logs/` |
| `sr` | Audio sample rate | "40k" | Options: "32k", "40k", "48k" |
| `if_f0` | Whether to use F0 (pitch) | 1 (true) | Set to 0 for pitch-insensitive models |
| `f0method` | Pitch extraction method | "rmvpe" | Options: "pm", "harvest", "crepe", "rmvpe" |
| `batch_size` | Training batch size | Varies by GPU | Larger = faster but needs more VRAM |
| `total_epoch` | Total training epochs | 20 | Higher = better quality but more time |
| `save_epoch` | Save frequency (epochs) | 5 | How often to save checkpoints |
| `if_save_latest` | Save only latest checkpoint | "是" (yes) | Saves disk space but limits options |
| `pretrained_G` | Pretrained generator path | "" | For transfer learning |
| `pretrained_D` | Pretrained discriminator path | "" | For transfer learning |
| `gpus` | GPU indices to use | "0" | Multiple GPUs: "0-1-2" |
| `if_cache_gpu` | Cache dataset in GPU | "否" (no) | Speeds up training but uses more VRAM |
| `if_save_every_weights` | Save model at each save_epoch | "否" (no) | Creates multiple checkpoints |
| `version` | Model version | "v1" | Options: "v1", "v2" |

Sources: [infer-web.py:714-778](), [infer/lib/train/utils.py:291-396]()

## Training Pipeline File Structure

The training pipeline organizes files in the following directory structure:

```
logs/
└── {exp_dir}/
    ├── 0_gt_wavs/           # Preprocessed audio files
    ├── 1_16k_wavs/          # Resampled audio (16kHz)
    ├── 2a_f0/               # F0 (pitch) features
    ├── 2b-f0nsf/            # F0 features for NSF
    ├── 3_feature256/        # HuBERT features (v1)
    │   or
    ├── 3_feature768/        # HuBERT features (v2)
    ├── filelist.txt         # List of training files
    ├── train.log            # Training log
    ├── G_*.pth              # Generator checkpoints
    ├── D_*.pth              # Discriminator checkpoints
    ├── total_fea.npy        # Combined features for indexing
    └── added_*.index        # FAISS index file
```

Sources: [infer-web.py:481-489](), [infer-web.py:659-711]()

## Model Architecture

The RVC system uses a GAN architecture with specialized components for voice conversion:

```mermaid
flowchart TD
    subgraph "Generator Architecture"
        A["Input Features"] --> B["Encoder"]
        B --> C["Transformer Blocks"]
        C --> D["Flow-based Decoder"]
        D --> E["Neural Source Filter (NSF)"]
        E --> F["Converted Audio"]
    end
    
    subgraph "Discriminator Architecture"
        G["Audio Input"] --> H["Multi-Period Discriminator"]
        H --> I["Multi-Scale Discriminator"]
        I --> J["Real/Fake Classification"]
    end
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class B,C,D,E,H,I component;
    class A,F,G,J data;
```

Key architecture details:
- **Generator**: Transforms source voice features to target voice
  - v1: Uses 256-dimensional features from HuBERT
  - v2: Uses 768-dimensional features from HuBERT
- **Discriminator**: Ensures the generated voice sounds realistic
  - v1: Standard multi-period discriminator
  - v2: Enhanced with 3 additional period discriminators

Sources: [infer/modules/train/train.py:56-68](), [infer/modules/train/train.py:166-184]()

## Loss Functions

The training process uses multiple loss functions to achieve high-quality voice conversion:

1. **Generator Loss Components**:
   - Generator adversarial loss
   - Feature matching loss
   - Mel-spectrogram reconstruction loss
   - KL divergence loss

2. **Discriminator Loss Components**:
   - Discriminator real loss
   - Discriminator fake loss

These losses work together to ensure the converted voice sounds natural and matches the target voice characteristics.

Sources: [infer/modules/train/train.py:477-494](), [infer/lib/train/losses.py]()

## Training Process Workflow

The complete training process workflow from raw audio to deployed model:

```mermaid
flowchart TD
    A["Raw Audio Dataset"] --> B["preprocess_dataset()"]
    B --> C["Processed Audio Files"]
    
    C --> D["extract_f0_feature()"]
    D --> E1["Content Features"]
    D --> E2["F0 Features"]
    
    E1 --> F["click_train()"]
    E2 --> F
    F --> G["Trained Model"]
    
    E1 --> H["train_index()"]
    H --> I["Feature Index"]
    
    G --> J["Ready for Inference"]
    I --> J
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class B,D,F,H process;
    class A,C,E1,E2,G,I,J data;
```

Sources: [infer-web.py:714-778]()

## Performance Considerations

Training performance depends on hardware resources, dataset size, and configuration parameters:

- **GPU Memory Requirements**:
  - 4GB VRAM: Limited batch size, longer training time
  - 8GB VRAM: Reasonable performance for most models
  - 16GB+ VRAM: Optimal training performance, larger batch sizes

- **Training Time Examples**:
  - 10-minute dataset, 16GB VRAM: ~1-2 hours
  - 30-minute dataset, 16GB VRAM: ~3-5 hours

- **Multi-GPU Training**:
  - Specify multiple GPUs in the `gpus` parameter (e.g., "0-1")
  - Distributed training splits the workload across GPUs
  - Proportionally increases batch size for faster training

Sources: [infer-web.py:67-119](), [configs/config.py:138-200](), [infer/modules/train/train.py:96-117]()

## Troubleshooting Common Training Issues

| Issue | Possible Causes | Solutions |
|-------|----------------|-----------|
| Out of memory errors | Batch size too large, insufficient GPU memory | Reduce batch size, use lower precision (fp16) |
| Poor audio quality | Insufficient training data, noisy source audio | Add more clean training data, preprocess audio better |
| Training hangs or crashes | Hardware limitations, corrupted data | Check GPU usage, verify dataset integrity |
| Overfitting | Too many epochs with small dataset | Use early stopping, add more diverse training data |
| Slow training | Inefficient F0 method, low batch size | Use faster F0 method (PM or RMVPE), optimize batch size |

## Conclusion

The RVC Training Pipeline transforms raw voice recordings into a specialized voice conversion model through a series of interconnected stages. By preprocessing data, extracting features, training neural models, and building feature indices, the system creates high-quality voice conversion models that can transform any source voice into the target voice.

The training pipeline is designed to be accessible to users with varying technical expertise, offering both one-click training for beginners and advanced customization options for experienced users.

---

