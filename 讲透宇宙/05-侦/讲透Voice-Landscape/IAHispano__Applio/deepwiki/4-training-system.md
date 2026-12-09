<!-- source: DeepWiki mcp.deepwiki.com · repo IAHispano/Applio · page 4 Training System · fetched 2026-12-09 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core.py](core.py)
- [rvc/train/process/extract_index.py](rvc/train/process/extract_index.py)
- [rvc/train/process/extract_model.py](rvc/train/process/extract_model.py)
- [rvc/train/process/model_information.py](rvc/train/process/model_information.py)
- [rvc/train/train.py](rvc/train/train.py)
- [rvc/train/utils.py](rvc/train/utils.py)
- [tabs/train/train.py](tabs/train/train.py)

</details>



The Training System transforms raw audio datasets into trained voice conversion models through a comprehensive pipeline of data preprocessing, feature extraction, neural network training, and model export. The system is orchestrated through `core.py` and can be initiated via the web interface, command line, or programmatically.

The training process follows the Retrieval-based Voice Conversion (RVC) methodology, using GAN-based neural networks to learn voice conversion mappings. The system supports distributed training across multiple GPUs and includes advanced features like checkpointing and automated model export.

Sources: [core.py:491-555](), [rvc/train/train.py:1-974](), [tabs/train/train.py:1-800]()

## Training Pipeline Overview

The training system follows a sequential pipeline that processes raw audio files through multiple stages to produce trained models ready for inference.

**Training Pipeline Architecture**

```mermaid
graph TD
    subgraph "Input Data"
        RAW_AUDIO["Raw Audio Files<br/>(.wav, .mp3, .flac, etc.)"]
        CONFIG_JSON["Training Configuration<br/>config.json"]
    end
    
    subgraph "Preprocessing Stage"
        PREPROCESS_PY["PreProcess class<br/>preprocess.py"]
        SLICER["Slicer<br/>Audio segmentation"]
        SLICED_AUDIOS["sliced_audios/<br/>Training segments"]
    end
    
    subgraph "Feature Extraction Stage"
        EXTRACT_PY["FeatureInput class<br/>extract.py"]
        F0_EXTRACTION["F0 Extraction<br/>RMVPE/CREPE/FCPE"]
        EMBEDDING_EXTRACTION["Embedding Extraction<br/>ContentVec/HuBERT"]
        EXTRACTED_DIR["extracted/ directory<br/>Embeddings"]
        FILELIST["filelist.txt<br/>Training manifest"]
    end
    
    subgraph "Training Stage"
        TRAIN_PY["train.py<br/>Main training script"]
        SYNTHESIZER["Synthesizer<br/>Generator network"]
        DISCRIMINATOR["MultiPeriodDiscriminator<br/>Discriminator network"]
        CHECKPOINTS["G_*.pth & D_*.pth<br/>Model checkpoints"]
    end
    
    subgraph "Model Export Stage"
        EXTRACT_MODEL["extract_model()<br/>Model extraction"]
        EXTRACT_INDEX["extract_index.py<br/>FAISS index generation"]
        FINAL_MODEL["Final .pth model<br/>Inference-ready"]
        INDEX_FILE[".index file<br/>Feature search index"]
    end
    
    RAW_AUDIO --> PREPROCESS_PY
    CONFIG_JSON --> PREPROCESS_PY
    PREPROCESS_PY --> SLICER
    SLICER --> SLICED_AUDIOS
    
    SLICED_AUDIOS --> EXTRACT_PY
    EXTRACT_PY --> F0_EXTRACTION
    EXTRACT_PY --> EMBEDDING_EXTRACTION
    EMBEDDING_EXTRACTION --> EXTRACTED_DIR
    EXTRACTED_DIR --> FILELIST
    
    FILELIST --> TRAIN_PY
    TRAIN_PY --> SYNTHESIZER
    TRAIN_PY --> DISCRIMINATOR
    SYNTHESIZER --> CHECKPOINTS
    
    CHECKPOINTS --> EXTRACT_MODEL
    EXTRACTED_DIR --> EXTRACT_INDEX
    EXTRACT_MODEL --> FINAL_MODEL
    EXTRACT_INDEX --> INDEX_FILE
```

Sources: [rvc/train/train.py:1-974](), [rvc/train/process/extract_model.py:1-115](), [rvc/train/process/extract_index.py:1-75]()

For details on the full lifecycle and hardware management, see [Training Pipeline Overview](#4.1).

## Data Preprocessing

The preprocessing stage transforms raw audio files into training-ready segments. This stage handles audio normalization, high-pass filtering, and noise reduction before slicing the audio into smaller chunks for efficient training.

The system uses a `Slicer` utility to detect voice activity and segment audio based on silence thresholds. The processed segments are stored in the `sliced_audios/` directory within the experiment folder.

For details, see [Data Preprocessing](#4.2).

Sources: [rvc/train/train.py:105-107](), [tabs/train/train.py:160-188]()

## Feature Extraction

Feature extraction transforms audio segments into fundamental frequency (F0) curves and speaker embeddings. 

- **F0 Extraction**: Supports multiple predictors including `RMVPE`, `FCPE`, and `CREPE` to capture the melodic contour of the voice.
- **Embedding Extraction**: Uses models like `ContentVec` or `HuBERT` to extract semantic speech representations.
- **Manifest Generation**: Produces a `filelist.txt` manifest that maps audio segments to their extracted features.

For details, see [Feature Extraction](#4.3).

Sources: [rvc/train/train.py:118](), [rvc/train/process/extract_index.py:13-36]()

## Model Training Process

The core training loop is implemented in `rvc/train/train.py`. It utilizes a Generative Adversarial Network (GAN) architecture consisting of a `Synthesizer` (Generator) and a `MultiPeriodDiscriminator`.

**Core Training Code Entities**

```mermaid
classDiagram
    class TrainProcess {
        +main()
        +start()
        +run()
    }
    class TrainingLoop {
        +train_and_evaluate()
        +save_checkpoint()
        +load_checkpoint()
    }
    class DataManagement {
        +DistributedBucketSampler
        +DataLoader
        +cache_data_in_gpu
    }
    TrainProcess --> TrainingLoop : orchestrates
    TrainingLoop --> DataManagement : consumes
    TrainingLoop --> Synthesizer : updates
    TrainingLoop --> MultiPeriodDiscriminator : updates
```

The system supports multi-GPU distributed training using `torch.distributed` and `DistributedDataParallel`. Key optimizations include `cache_data_in_gpu` for faster iterations and `save_only_latest` to manage disk space by pruning old checkpoints.

For details, see [Model Training Process](#4.4).

Sources: [rvc/train/train.py:165-234](), [rvc/train/train.py:61-66](), [rvc/train/utils.py:34-123]()

## Loss Functions and Optimization

Applio employs a sophisticated loss objective to ensure high-fidelity voice cloning. The optimization process uses the `AnyPrecisionAdamW` optimizer, supporting `bf16` and `fp16` mixed precision for improved performance on modern hardware.

| Loss Category | Implementation | Purpose |
|---------------|----------------|---------|
| **Adversarial** | `discriminator_loss`, `generator_loss` | Ensures realistic waveform generation |
| **Feature** | `feature_loss` | Matches internal discriminator representations |
| **Spectral** | `MultiScaleMelSpectrogramLoss` | Ensures frequency-domain accuracy |
| **Variational** | `kl_loss` | Regularizes the latent space |

For details, see [Loss Functions and Optimization](#4.5).

Sources: [rvc/train/train.py:25-30](), [rvc/train/train.py:90-101](), [rvc/train/losses.py]()

## Model Finalization and Indexing

Once training is complete, the model must be finalized for inference. This involves two critical steps:

1. **Model Extraction**: The `extract_model` function strips training-specific gradients and optimizer states, producing a lightweight `.pth` file containing only the generator weights and necessary metadata.
2. **Index Generation**: The `extract_index.py` script uses the `FAISS` library to create a retrieval index. It clusters extracted features using `MiniBatchKMeans` to enable efficient feature matching during voice conversion.

Sources: [rvc/train/process/extract_model.py:27-115](), [rvc/train/process/extract_index.py:49-75](), [rvc/train/process/model_information.py:15-47]()

---

