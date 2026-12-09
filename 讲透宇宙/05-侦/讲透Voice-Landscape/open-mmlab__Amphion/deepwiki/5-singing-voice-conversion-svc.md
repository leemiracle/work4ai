<!-- source: DeepWiki mcp.deepwiki.com · repo open-mmlab/Amphion · page 5 Singing Voice Conversion (SVC) · fetched 2026-12-09 -->

# Singing Voice Conversion (SVC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bins/svc/inference.py](bins/svc/inference.py)
- [egs/svc/DiffComoSVC/README.md](egs/svc/DiffComoSVC/README.md)
- [egs/svc/MultipleContentsSVC/README.md](egs/svc/MultipleContentsSVC/README.md)
- [egs/svc/README.md](egs/svc/README.md)
- [egs/svc/VitsSVC/README.md](egs/svc/VitsSVC/README.md)
- [egs/svc/VitsSVC/run.sh](egs/svc/VitsSVC/run.sh)
- [models/svc/diffusion/diffusion_inference.py](models/svc/diffusion/diffusion_inference.py)
- [models/svc/vevosing/README.md](models/svc/vevosing/README.md)
- [models/svc/vits/__init__.py](models/svc/vits/__init__.py)
- [preprocessors/Emilia/README.md](preprocessors/Emilia/README.md)

</details>



## Purpose and Scope

Singing Voice Conversion (SVC) is a specialized audio generation task that transforms the singing voice of a source singer into the voice of a target singer while preserving the original musical content (melody, lyrics, rhythm). Unlike speech-based Voice Conversion (see [Voice Conversion](#4)), SVC must handle the unique characteristics of singing, including extended pitch ranges, vibrato, sustained notes, and musical expressiveness.

Amphion's SVC framework provides multiple model architectures and content feature extractors, enabling state-of-the-art performance across various singing voice conversion scenarios. The toolkit supports both traditional diffusion-based models and accelerated consistency models, as well as a unified speech-singing model (Vevo1.5, see [Vevo1.5 Unified Speech and Singing](#5.1)).

Sources: [README.md:85-88](), [egs/svc/README.md:1-16]()

---

## SVC Architecture Overview

The core pipeline of SVC in Amphion follows a disentanglement-and-synthesis paradigm: first extracting speaker-agnostic representations (content and prosody) from source audio, then injecting target speaker information through an acoustic decoder, and finally synthesizing high-quality waveforms via a vocoder.

### High-Level SVC Pipeline

```mermaid
graph LR
    SourceAudio["Source Audio<br/>(Singer A)"]
    ContentExt["Content Feature<br/>Extraction"]
    ProsodyExt["Prosody Feature<br/>Extraction"]
    SpeakerEmb["Target Speaker<br/>Embedding"]
    AcousticModel["Acoustic Decoder<br/>(DiffWaveNetSVC,<br/>DiffComoSVC, etc.)"]
    Vocoder["Vocoder<br/>(BigVGAN, etc.)"]
    TargetAudio["Target Audio<br/>(Singer B)"]
    
    SourceAudio --> ContentExt
    SourceAudio --> ProsodyExt
    
    ContentExt --> AcousticModel
    ProsodyExt --> AcousticModel
    SpeakerEmb --> AcousticModel
    
    AcousticModel --> Vocoder
    Vocoder --> TargetAudio
```

**Figure 1: High-Level SVC Pipeline**

Sources: [egs/svc/README.md:9-15]()

### Component Breakdown

| Component | Description | Supported Implementations |
|-----------|-------------|---------------------------|
| **Content Extractor** | Extracts speaker-agnostic phonetic/linguistic content | WeNet, Whisper, ContentVec |
| **Prosody Extractor** | Extracts pitch (F0) and energy features | Dio, Harvest, RMVPE algorithms |
| **Speaker Embedding** | Encodes target speaker identity | Speaker Look-Up Table, Reference Encoder (developing) |
| **Acoustic Decoder** | Generates mel-spectrograms from features | DiffWaveNetSVC, DiffComoSVC, TransformerSVC, VitsSVC |
| **Vocoder** | Synthesizes waveforms from spectrograms | BigVGAN, HiFi-GAN, NSF-HiFiGAN |

Sources: [egs/svc/README.md:17-34]()

---

## Content Feature Extraction

Amphion's SVC framework leverages multiple pretrained acoustic models to extract content features. The diversity of these features has been systematically investigated in the MultipleContentsSVC paper, showing that combining features from different models improves conversion quality.

### Supported Content Extractors

#### WeNet Features
- **Source**: ASR-based model trained on multilingual speech
- **Usage**: Extracts phonetic content representations
- **Configuration**: Located in `processors/content_extractor.py`

#### Whisper Features  
- **Source**: OpenAI's multilingual ASR model
- **Model**: `whisper-large-v2` by default
- **Usage**: Robust content extraction with strong multilingual support
- **Extraction**: Implemented in [processors/audio_features_extractor.py]()

#### ContentVec Features
- **Source**: Self-supervised learning model for speech content
- **Usage**: Speaker-agnostic content representations
- **Characteristics**: Particularly effective for disentangling speaker identity from content

### Content Feature Extraction Pipeline

```mermaid
graph TB
    Audio["Source Audio<br/>(.wav, .mp3, .flac)"]
    
    subgraph PretrainedModels["Pretrained Content Models"]
        WeNet["WeNet<br/>ASR-based"]
        Whisper["Whisper<br/>whisper-large-v2"]
        ContentVec["ContentVec<br/>SSL-based"]
    end
    
    subgraph FeatureStorage["Feature Storage"]
        WeNetFeat["wenet/<br/>features.npy"]
        WhisperFeat["whisper/<br/>features.npy"]
        ContentVecFeat["contentvec/<br/>features.npy"]
    end
    
    Audio --> WeNet
    Audio --> Whisper
    Audio --> ContentVec
    
    WeNet --> WeNetFeat
    Whisper --> WhisperFeat
    ContentVec --> ContentVecFeat
    
    WeNetFeat --> CombinedFeatures["Combined Content<br/>Features"]
    WhisperFeat --> CombinedFeatures
    ContentVecFeat --> CombinedFeatures
    
    CombinedFeatures --> AcousticModel["Acoustic Model<br/>Input"]
```

**Figure 2: Content Feature Extraction Architecture**

### Prosody Feature Extraction

In addition to content features, SVC requires prosody features to preserve the musical characteristics of singing:

- **F0 (Fundamental Frequency)**: Extracted using Dio, Harvest, or RMVPE algorithms
- **Energy**: Root Mean Square (RMS) energy computed frame-by-frame
- **Duration**: Phoneme-level timing alignment (optional)

These features are extracted via [processors/acoustic_extractor.py]() and stored in structured directories under `processed_dir/<dataset>/`.

Sources: [README.md:87-88](), [egs/svc/MultipleContentsSVC/README.md:17](), [egs/svc/README.md:19-21]()

---

## Supported Acoustic Models

Amphion implements multiple acoustic decoder architectures for SVC, each with distinct characteristics and trade-offs.

### Model Architecture Comparison

| Model | Architecture Type | Key Features | Inference Speed | Quality |
|-------|------------------|--------------|-----------------|---------|
| **DiffWaveNetSVC** | Diffusion | Bidirectional dilated CNN, DDPM/DDIM/PNDM samplers | 40-1000 steps | High |
| **DiffComoSVC** | Consistency Distillation | Conformer + distilled diffusion | 1 step | High (fast) |
| **TransformerSVC** | Transformer | Non-autoregressive, encoder-only | Fast | Good |
| **VitsSVC** | VAE + Flow + GAN | End-to-end, similar to so-vits-svc | Very fast | High |

Sources: [egs/svc/README.md:25-33]()

### Architecture Details

#### DiffWaveNetSVC (MultipleContentsSVC)

The `DiffWaveNetSVC` model uses a diffusion-based approach with a **Bidirectional Non-Causal Dilated CNN** as the denoising network. The architecture is inspired by WaveNet, DiffWave, and DiffSVC.

**Key Components**:
- **Condition Encoder**: Combines content features, F0, energy, and speaker embeddings via [modules/encoder/condition_encoder.py:ConditionEncoder]()
- **Diffusion Wrapper**: Implements the denoising network at [models/svc/diffusion/diffusion_wrapper.py:DiffusionWrapper]()
- **Noise Schedulers**: Supports DDPM, DDIM, and PNDM via `diffusers` library

```mermaid
graph TB
    subgraph Input["Input Features"]
        ContentFeat["Content Features<br/>(Whisper, ContentVec, etc.)"]
        F0["F0 / Pitch"]
        Energy["Energy"]
        SpkEmb["Speaker Embedding"]
    end
    
    subgraph ConditionEncoder["Condition Encoder"]
        Concat["Feature Concatenation"]
        CondNet["Conditioning Network"]
    end
    
    subgraph DiffusionProcess["Diffusion Process"]
        Noise["Gaussian Noise<br/>ε ~ N(0, I)"]
        TimeStep["Timestep t"]
        DenoisingNet["Bidirectional Dilated CNN<br/>DiffWaveNetSVC"]
        Scheduler["Noise Scheduler<br/>(DDPM/DDIM/PNDM)"]
    end
    
    Output["Mel-Spectrogram<br/>Prediction"]
    
    ContentFeat --> Concat
    F0 --> Concat
    Energy --> Concat
    SpkEmb --> Concat
    
    Concat --> CondNet
    
    CondNet --> DenoisingNet
    Noise --> DenoisingNet
    TimeStep --> DenoisingNet
    
    DenoisingNet --> Scheduler
    Scheduler --> DenoisingNet
    Scheduler --> Output
```

**Figure 3: DiffWaveNetSVC Architecture**

**Inference Configuration**:
- Configurable inference steps: 40 (PNDM), 100 (DDIM), or 1000 (DDPM)
- Set via `diffusion_inference_steps` in [bins/svc/inference.py:206-210]()
- Scheduler selection in configuration: [models/svc/diffusion/diffusion_inference.py:25-39]()

Sources: [egs/svc/MultipleContentsSVC/README.md:17-19](), [models/svc/diffusion/diffusion_inference.py:1-64](), [egs/svc/README.md:27-28]()

#### DiffComoSVC (Consistency Model)

`DiffComoSVC` accelerates diffusion-based SVC through **consistency distillation**, enabling high-quality single-step inference.

**Architecture**:
- **Conformer Encoder**: Generates coarse mel-spectrogram from content features
- **Diffusion Decoder**: Bidirectional dilated CNN refines coarse output
- **Consistency Distillation**: Student model learns to match teacher's multi-step output in one step

**Training Stages**:
1. **Teacher Model Training**: Train full diffusion model with 40 inference steps
   - Configuration: `comosvc.distill = false` in [egs/svc/DiffComoSVC/README.md:84-103]()
   - Uses Karras diffusion scheduling with σ_min=0.002, σ_max=80, ρ=7
2. **Consistency Distillation**: Distill teacher into student model
   - Configuration: `comosvc.distill = true`, specify `teacher_model_path`
   - Student updated via exponential moving average (EMA)
   - Conformer and condition encoder frozen during distillation

```mermaid
graph TB
    subgraph TeacherModel["Teacher Model (Multi-Step)"]
        TeacherConformer["Conformer Encoder<br/>6 layers, 2 heads"]
        TeacherDiffusion["Diffusion Decoder<br/>Bidirectional CNN<br/>40 steps"]
    end
    
    subgraph StudentModel["Student Model (One-Step)"]
        StudentConformer["Conformer Encoder<br/>(Frozen from Teacher)"]
        StudentDiffusion["Diffusion Decoder<br/>(EMA Updated)"]
    end
    
    Input["Content + Prosody<br/>Features"]
    CoarseMel["Coarse Mel-Spec"]
    
    Input --> TeacherConformer
    Input --> StudentConformer
    
    TeacherConformer --> CoarseMel
    StudentConformer --> CoarseMel
    
    CoarseMel --> TeacherDiffusion
    CoarseMel --> StudentDiffusion
    
    TeacherDiffusion --> TeacherOutput["Multi-Step Output<br/>(40 steps)"]
    StudentDiffusion --> StudentOutput["Single-Step Output<br/>(1 step)"]
    
    TeacherOutput -.->|"Consistency Loss"| StudentDiffusion
```

**Figure 4: DiffComoSVC Consistency Distillation**

Sources: [egs/svc/DiffComoSVC/README.md:1-11](), [egs/svc/DiffComoSVC/README.md:80-192]()

#### TransformerSVC

A non-autoregressive, encoder-only Transformer architecture for SVC.

**Characteristics**:
- Faster inference than diffusion models
- Direct mel-spectrogram prediction without iterative refinement
- Encoder-only design for parallel processing

Sources: [egs/svc/README.md:30]()

#### VitsSVC

End-to-end SVC model based on the VITS architecture, adapted from so-vits-svc.

**Architecture Components**:
- **VAE (Variational Autoencoder)**: Encodes mel-spectrograms to latent space
- **Flow**: Normalizing flow for flexible distribution modeling
- **GAN**: Adversarial training for high-fidelity waveform generation
- **Content Encoder**: Replaces VITS text encoder with ContentVec/Whisper features

**Advantages**:
- End-to-end training without separate vocoder
- Direct waveform generation
- Very fast inference (single forward pass)

Sources: [egs/svc/VitsSVC/README.md:1-3](), [egs/svc/README.md:32-33]()

---

## Vevo1.5: Unified Speech and Singing

Vevo1.5 extends the Vevo framework (see [Vevo Family](#4.1)) to support unified modeling of both speech and singing voice. This enables a single model to perform multiple tasks including SVC, VC, TTS, AC, SVS, and voice editing.

### Architecture Components

Vevo1.5 consists of five trainable components:

| Component | Description | Vocabulary Size | Frame Rate | Parameters |
|-----------|-------------|----------------|------------|------------|
| **Prosody Tokenizer** | Coarse-grained prosody/melody contour | 512 | 6.25 Hz | ~56.25 bps |
| **Content-Style Tokenizer** | Fine-grained content-style tokens | 16384 | 12.5 Hz | ~175 bps |
| **AR Transformer** | Predicts content-style from text/prosody | - | - | 780M |
| **FM Transformer** | Generates mel-spec from tokens | - | - | 350M |
| **Vocoder** | Mel-spec to waveform (Vocos-based) | - | - | 250M |

### Two Inference Modes

#### FM-Only Mode (Timbre Control)
Used for standard SVC/VC tasks where only timbre needs to be changed:
- Input: Source audio
- Extract: Content-style tokens + prosody tokens from source
- Condition: Target speaker embedding
- Generate: Mel-spectrogram via FM Transformer
- Synthesize: Audio via Vocoder

```mermaid
graph LR
    SourceAudio["Source Audio"]
    CSTokenizer["Content-Style<br/>Tokenizer"]
    ProsodyTokenizer["Prosody<br/>Tokenizer"]
    FMTransformer["FM Transformer<br/>(350M params)"]
    Vocoder["Vocos Vocoder<br/>(250M params)"]
    Output["Target Audio"]
    
    SourceAudio --> CSTokenizer
    SourceAudio --> ProsodyTokenizer
    
    CSTokenizer --> FMTransformer
    ProsodyTokenizer --> FMTransformer
    TargetSpk["Target Speaker<br/>Embedding"] --> FMTransformer
    
    FMTransformer --> Vocoder
    Vocoder --> Output
```

**Figure 5: Vevo1.5 FM-Only Mode (Timbre Control)**

#### AR+FM Mode (Full Control)
Used for tasks requiring text/prosody/style control (TTS, SVS, voice editing):
- Input: Text (phones) + optional prosody reference
- AR Stage: Predict content-style tokens from text
- FM Stage: Generate mel-spectrogram from tokens
- Synthesize: Audio via Vocoder

```mermaid
graph LR
    Text["Text / Phones"]
    ProsodyRef["Optional Prosody<br/>Reference"]
    ARTransformer["AR Transformer<br/>(780M params)"]
    CSTokens["Content-Style<br/>Tokens"]
    FMTransformer["FM Transformer<br/>(350M params)"]
    Vocoder["Vocos Vocoder<br/>(250M params)"]
    Output["Target Audio"]
    
    Text --> ARTransformer
    ProsodyRef -.->|"Optional"| ARTransformer
    
    ARTransformer --> CSTokens
    CSTokens --> FMTransformer
    TargetSpk["Target Speaker<br/>Embedding"] --> FMTransformer
    
    FMTransformer --> Vocoder
    Vocoder --> Output
```

**Figure 6: Vevo1.5 AR+FM Mode (Full Control)**

### Training Data

Vevo1.5 models are trained on:
- **Emilia-101k**: ~101,000 hours of speech (6 languages)
- **Sing-0.4k**: ~400 hours of singing voice (ACESinger, OpenSinger, M4Singer, etc.)
- **SingNet-7k** (optional): ~7,000 hours of internal singing data

The unified training enables the model to handle both speech and singing voice characteristics within a single framework.

Sources: [models/svc/vevosing/README.md:1-98]()

---

## Training Pipeline

### Workflow Stages

```mermaid
graph TB
    subgraph Stage1["Stage 1: Data Preparation"]
        Dataset["Dataset Download<br/>M4Singer, Opencpop,<br/>OpenSinger, SVCC, VCTK"]
        Config["Configure Paths<br/>exp_config.json"]
    end
    
    subgraph Stage2["Stage 2: Feature Extraction"]
        PretrainedDL["Download Pretrained<br/>Models (Whisper, ContentVec)"]
        AcousticExt["Extract Acoustic<br/>Features (F0, Energy, Mel)"]
        ContentExt["Extract Content<br/>Features"]
        Statistics["Compute Statistics<br/>(pitch, mel normalization)"]
    end
    
    subgraph Stage3["Stage 3: Model Training"]
        TrainConfig["Configure Training<br/>Hyperparameters"]
        Training["Train Acoustic Model<br/>(DiffWaveNetSVC, etc.)"]
        Checkpoints["Save Checkpoints<br/>log_dir/exp_name/"]
    end
    
    subgraph Stage4["Stage 4: Optional - Distillation"]
        TeacherTrain["Train Teacher Model<br/>(DiffComoSVC)"]
        Distill["Consistency Distillation<br/>to Student Model"]
    end
    
    subgraph Stage5["Stage 5: Inference"]
        LoadModel["Load Trained Model<br/>+ Vocoder"]
        SourceAudio["Source Audio<br/>Input"]
        Convert["Feature Extraction<br/>+ Conversion"]
        OutputAudio["Output Audio"]
    end
    
    Dataset --> Config
    Config --> PretrainedDL
    
    PretrainedDL --> AcousticExt
    PretrainedDL --> ContentExt
    AcousticExt --> Statistics
    ContentExt --> Statistics
    
    Statistics --> TrainConfig
    TrainConfig --> Training
    Training --> Checkpoints
    
    Checkpoints --> TeacherTrain
    TeacherTrain --> Distill
    
    Checkpoints --> LoadModel
    Distill --> LoadModel
    LoadModel --> Convert
    SourceAudio --> Convert
    Convert --> OutputAudio
```

**Figure 7: Complete SVC Training and Inference Workflow**

### Stage 1: Data Preparation

**Supported Datasets**:
- **M4Singer**: Multi-singer Mandarin singing corpus
- **Opencpop**: Chinese pop singing dataset
- **OpenSinger**: Multi-singer corpus with various styles
- **SVCC**: Singing Voice Conversion Challenge dataset
- **VCTK**: Multi-speaker speech corpus (for mixed speech-singing training)

**Configuration**: Specify dataset paths in `exp_config.json`:
```json
{
    "dataset": ["m4singer", "opencpop", "opensinger", "svcc", "vctk"],
    "dataset_path": {
        "m4singer": "[M4Singer dataset path]",
        "opencpop": "[Opencpop dataset path]",
        ...
    }
}
```

**Custom Dataset Support**: 
Amphion supports custom SVC datasets following a specific file structure. See [egs/svc/MultipleContentsSVC/README.md:83-111]() for details on `use_custom_dataset` configuration.

Sources: [egs/svc/MultipleContentsSVC/README.md:55-111](), [egs/svc/DiffComoSVC/README.md:22-47]()

### Stage 2: Feature Extraction

**Execution**: Run preprocessing stage via shell script:
```bash
sh egs/svc/MultipleContentsSVC/run.sh --stage 1
```

This executes [bins/svc/preprocess.py]() which performs:

1. **Acoustic Feature Extraction**:
   - Mel-spectrogram: n_mels, hop_length configured in `exp_config.json`
   - F0 extraction: Using Dio, Harvest, or RMVPE
   - Energy extraction: Frame-wise RMS computation
   - Implementation: [processors/acoustic_extractor.py]()

2. **Content Feature Extraction**:
   - Parallel extraction from multiple models (Whisper, ContentVec, WeNet)
   - Implementation: [processors/content_extractor.py]()
   - Dataloader-based extraction for efficiency: [bins/svc/inference.py:64-67]()

3. **Statistics Computation**:
   - Pitch statistics: Mean, std per speaker for normalization
   - Mel min-max: For min-max normalization (if enabled)
   - Stored as JSON files in `processed_dir/`

**Feature Storage Structure**:
```
processed_dir/
├── [dataset_name]/
│   ├── train.json
│   ├── valid.json
│   ├── test.json
│   ├── mel/
│   ├── f0/
│   ├── energy/
│   ├── whisper/
│   ├── contentvec/
│   ├── wenet/
│   └── pitch_statistics.json
```

Sources: [egs/svc/MultipleContentsSVC/README.md:112-141](), [bins/svc/inference.py:35-68]()

### Stage 3: Model Training

**Execution**: Run training stage:
```bash
sh egs/svc/MultipleContentsSVC/run.sh --stage 2 --name [YourExptName] --gpu "0"
```

This invokes [bins/svc/train.py]() with HuggingFace Accelerate for distributed training support.

**Training Configuration**: 
Key hyperparameters in `exp_config.json`:
```json
{
    "train": {
        "batch_size": 32,
        "max_epoch": 1000,
        "adamw": {
            "lr": 2.0e-4
        },
        "exponential_lr": {
            "lr_decay": 0.999
        }
    }
}
```

**Checkpoint Management**:
- Saved to `log_dir/[exp_name]/checkpoint/`
- Includes model weights, optimizer state, scheduler state
- Tensorboard logs saved to `log_dir/[exp_name]/`

**Resume Training**:
```bash
# Resume from latest checkpoint
sh egs/svc/MultipleContentsSVC/run.sh --stage 2 --name [YourExptName] --resume true

# Resume from specific checkpoint
sh egs/svc/MultipleContentsSVC/run.sh --stage 2 --name [YourExptName] \
    --resume true --resume_from_ckpt_path "[checkpoint_path]"

# Fine-tune from another experiment
sh egs/svc/MultipleContentsSVC/run.sh --stage 2 --name [YourExptName] \
    --resume true --resume_from_ckpt_path "[checkpoint_path]" --resume_type "finetune"
```

The difference between `resume` and `finetune`:
- `resume`: Loads all training states (model, optimizer, scheduler, random states)
- `finetune`: Loads only model weights

Sources: [egs/svc/MultipleContentsSVC/README.md:143-209](), [egs/svc/DiffComoSVC/README.md:80-134]()

### Stage 4: Consistency Distillation (DiffComoSVC Only)

For DiffComoSVC, an additional distillation stage accelerates inference:

1. **Train Teacher Model**: Full diffusion model with 40 steps
   - Set `comosvc.distill = false` in config
   - Train until convergence

2. **Distill Student Model**: Single-step model
   - Set `comosvc.distill = true` in config
   - Specify `teacher_model_path` to teacher checkpoint
   - Student learns to match teacher's output in one step via consistency loss
   - Conformer and condition encoder frozen; only diffusion decoder updated via EMA

Sources: [egs/svc/DiffComoSVC/README.md:136-192]()

---

## Inference Pipeline

### Inference Workflow

```mermaid
graph TB
    subgraph InputProcessing["Input Processing"]
        SourceInput["Source Audio<br/>(.wav, .mp3, .flac)"]
        Segmentation["Audio Segmentation<br/>(10s max, 1s overlap)"]
        FeatureExtraction["Feature Extraction<br/>(Content, F0, Energy)"]
    end
    
    subgraph ModelLoading["Model Loading"]
        AcousticModel["Load Acoustic Model<br/>Checkpoint"]
        Vocoder["Load Vocoder<br/>(BigVGAN, etc.)"]
        SpeakerTable["Load Speaker Table<br/>singers.json"]
    end
    
    subgraph Conversion["Conversion"]
        TargetSpkSelect["Select Target<br/>Speaker"]
        KeyShift["Optional Key Shift<br/>(transpose semitones)"]
        AcousticInference["Acoustic Model<br/>Inference"]
        VocoderInference["Vocoder Synthesis"]
    end
    
    subgraph OutputProcessing["Output Processing"]
        MergeSegments["Merge Segments<br/>(with overlap)"]
        OutputAudio["Output Audio<br/>.wav file"]
    end
    
    SourceInput --> Segmentation
    Segmentation --> FeatureExtraction
    
    AcousticModel --> AcousticInference
    Vocoder --> VocoderInference
    SpeakerTable --> TargetSpkSelect
    
    FeatureExtraction --> TargetSpkSelect
    TargetSpkSelect --> KeyShift
    KeyShift --> AcousticInference
    AcousticInference --> VocoderInference
    VocoderInference --> MergeSegments
    MergeSegments --> OutputAudio
```

**Figure 8: SVC Inference Pipeline**

### Running Inference

**Execution**: Run inference stage:
```bash
sh egs/svc/MultipleContentsSVC/run.sh --stage 3 --gpu "0" \
    --infer_expt_dir ckpts/svc/[YourExptName] \
    --infer_output_dir ckpts/svc/[YourExptName]/result \
    --infer_source_audio_dir [Your Audios Folder] \
    --infer_target_speaker "opencpop_female1" \
    --infer_key_shift "autoshift"
```

**Parameters**:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--infer_expt_dir` | Experiment directory containing checkpoint | `ckpts/svc/[YourExptName]` |
| `--infer_output_dir` | Output directory for converted audio | `ckpts/svc/[YourExptName]/result` |
| `--infer_source_file` | JSON file with test utterances | `data/[YourDataset]/test.json` |
| `--infer_source_audio_dir` | Directory with audio files | `[Your Audios Folder]` |
| `--infer_target_speaker` | Target speaker name from `singers.json` | `opencpop_female1` |
| `--infer_key_shift` | Semitone transposition | `autoshift`, `3`, `-3` |
| `--diffusion_inference_steps` | Steps for diffusion models | `40` (PNDM), `1000` (DDPM) |

### Inference Implementation

The inference pipeline is orchestrated by [bins/svc/inference.py]():

1. **Model Initialization**: [bins/svc/inference.py:128-132]()
   - Loads acoustic model checkpoint
   - Loads vocoder checkpoint
   - Builds inference class based on model type:
     - `DiffWaveNetSVC`: [models/svc/diffusion/diffusion_inference.py:DiffusionInference]()
     - `DiffComoSVC`: [models/svc/comosvc/comosvc_inference.py:ComoSVCInference]()
     - `TransformerSVC`: [models/svc/transformer/transformer_inference.py:TransformerInference]()
     - `VitsSVC`: [models/svc/vits/vits_inference.py:VitsInference]()

2. **Audio Preprocessing** (for directory input): [bins/svc/inference.py:35-68]()
   - Segment long audio into chunks (max 10s, 1s overlap)
   - Extract features for each segment
   - Compute per-audio statistics

3. **Batch Inference**: [models/svc/diffusion/diffusion_inference.py:55-63]()
   - Process features through condition encoder
   - Generate mel-spectrograms via acoustic model
   - Synthesize waveforms via vocoder

4. **Post-processing**: [bins/svc/inference.py:71-86]()
   - Merge segmented audio with cross-fade
   - Apply key shift (pitch transposition)
   - Save to output directory

Sources: [bins/svc/inference.py:1-266](), [egs/svc/MultipleContentsSVC/README.md:210-238](), [models/svc/diffusion/diffusion_inference.py:15-64]()

### Vocoder Support

Amphion provides a fine-tuned **BigVGAN vocoder** specifically for singing voice:
- Trained on 120+ hours of singing voice data
- Superior quality for singing compared to general-purpose vocoders
- Download from pretrained models repository
- Configuration: `--infer_vocoder_dir` parameter

For other vocoder options, see [Vocoders](#6.2).

Sources: [egs/svc/MultipleContentsSVC/README.md:213-214](), [egs/svc/DiffComoSVC/README.md:196-197]()

---

## Configuration System

SVC models use JSON-based hierarchical configuration files (`exp_config.json`) that specify all training and inference settings.

### Configuration Structure

```json
{
    "base_config": "config/svc.json",
    "model_type": "DiffWaveNetSVC",
    "dataset": ["m4singer", "opencpop", ...],
    "dataset_path": { ... },
    
    "preprocess": {
        "processed_dir": "data",
        "sample_rate": 24000,
        "use_min_max_norm_mel": true,
        "extract_audio": true,
        "extract_mel": true,
        "extract_pitch": true,
        "extract_energy": true,
        "extract_whisper_feature": true,
        "extract_contentvec_feature": true,
        "pitch_extractor": "dio",
        "f0_min": 50,
        "f0_max": 1100
    },
    
    "model": {
        "condition_encoder": { ... },
        "diffusion": {
            "scheduler_settings": {
                "num_train_timesteps": 1000,
                "beta_start": 0.0001,
                "beta_end": 0.02,
                "beta_schedule": "linear"
            }
        }
    },
    
    "train": {
        "batch_size": 32,
        "max_epoch": 1000,
        "save_checkpoint_stride": [5, 20],
        "adamw": {
            "lr": 2.0e-4
        }
    },
    
    "inference": {
        "diffusion": {
            "scheduler": "pndm",
            "scheduler_settings": {
                "num_inference_timesteps": 40
            }
        }
    }
}
```

### Key Configuration Sections

**Preprocessing Settings**:
- `extract_whisper_feature`, `extract_contentvec_feature`: Enable content extractors
- `pitch_extractor`: Choose F0 algorithm (dio, harvest, rmvpe)
- `f0_min`, `f0_max`: Pitch range for singing (wider than speech)

**Model Settings**:
- `condition_encoder`: Configuration for combining input features
- `diffusion`: Diffusion-specific settings (scheduler, timesteps, beta schedule)
- `comosvc`: DiffComoSVC-specific settings (conformer layers, distillation flag)

**Training Settings**:
- `batch_size`: Samples per batch (adjust based on GPU memory)
- `max_epoch`: Maximum training epochs
- `save_checkpoint_stride`: Checkpoint saving frequency
- Optimizer settings: Learning rate, weight decay, etc.

**Inference Settings**:
- `scheduler`: DDPM, DDIM, or PNDM for diffusion models
- `num_inference_timesteps`: Trade-off between quality and speed

Sources: [egs/svc/MultipleContentsSVC/README.md:63-80](), [egs/svc/DiffComoSVC/README.md:84-176]()

---

## Code Organization

### Key Files and Directories

| Path | Description |
|------|-------------|
| `egs/svc/` | SVC recipe directories (MultipleContentsSVC, DiffComoSVC, etc.) |
| `egs/svc/*/run.sh` | Shell scripts for data prep, training, inference |
| `egs/svc/*/exp_config.json` | Model-specific configuration files |
| `bins/svc/preprocess.py` | Feature extraction entry point |
| `bins/svc/train.py` | Training entry point |
| `bins/svc/inference.py` | Inference entry point |
| `models/svc/diffusion/` | DiffWaveNetSVC implementation |
| `models/svc/comosvc/` | DiffComoSVC implementation |
| `models/svc/transformer/` | TransformerSVC implementation |
| `models/svc/vits/` | VitsSVC implementation |
| `models/svc/vevosing/` | Vevo1.5 implementation |
| `models/svc/base/` | Base SVC classes and utilities |
| `processors/acoustic_extractor.py` | Acoustic feature extraction |
| `processors/content_extractor.py` | Content feature extraction |
| `modules/encoder/condition_encoder.py` | Condition encoder for combining features |

### Model Implementation Classes

```mermaid
graph TB
    SVCInference["SVCInference<br/>(Base Class)<br/>models/svc/base/"]
    
    DiffusionInference["DiffusionInference<br/>models/svc/diffusion/<br/>diffusion_inference.py"]
    ComoSVCInference["ComoSVCInference<br/>models/svc/comosvc/<br/>comosvc_inference.py"]
    TransformerInference["TransformerInference<br/>models/svc/transformer/<br/>transformer_inference.py"]
    VitsInference["VitsInference<br/>models/svc/vits/<br/>vits_inference.py"]
    
    DiffusionWrapper["DiffusionWrapper<br/>models/svc/diffusion/<br/>diffusion_wrapper.py"]
    ConditionEncoder["ConditionEncoder<br/>modules/encoder/<br/>condition_encoder.py"]
    
    DiffusionPipeline["DiffusionInferencePipeline<br/>models/svc/diffusion/<br/>diffusion_inference_pipeline.py"]
    
    Schedulers["Diffusers Schedulers<br/>DDPMScheduler<br/>DDIMScheduler<br/>PNDMScheduler"]
    
    SVCInference --> DiffusionInference
    SVCInference --> ComoSVCInference
    SVCInference --> TransformerInference
    SVCInference --> VitsInference
    
    DiffusionInference --> DiffusionWrapper
    DiffusionInference --> ConditionEncoder
    DiffusionInference --> DiffusionPipeline
    
    ComoSVCInference --> DiffusionWrapper
    ComoSVCInference --> ConditionEncoder
    
    DiffusionPipeline --> Schedulers
```

**Figure 9: SVC Model Class Hierarchy**

Sources: [bins/svc/inference.py:23-32](), [models/svc/diffusion/diffusion_inference.py:15]()

---

## Performance and Quality

### Model Comparison Results

Based on the MultipleContentsSVC paper demonstrations:

- **Content Feature Diversity**: Combining multiple content features (Whisper + ContentVec) improves conversion quality over single features
- **Vocoder Impact**: Fine-tuned BigVGAN significantly outperforms general-purpose vocoders for singing voice
- **Inference Speed**: 
  - DiffWaveNetSVC (PNDM 40 steps): ~5s for 10s audio
  - DiffComoSVC (1 step): ~0.5s for 10s audio (10× faster)
  - VitsSVC: ~0.2s for 10s audio (end-to-end)

### Evaluation Metrics

Amphion provides comprehensive evaluation for SVC (see [Evaluation and Metrics](#9)):
- **Spectrogram Distortion**: MCD, PESQ, FAD, STOI
- **F0 Modeling**: F0 RMSE, F0 Pearson Correlation, V/UV F1
- **Speaker Similarity**: Cosine similarity via RawNet3, WavLM, Resemblyzer

Sources: [README.md:109-113](), [egs/svc/MultipleContentsSVC/README.md:1-5]()

---

## Related Systems

- **Voice Conversion (Speech)**: See [Voice Conversion](#4) for speech-focused VC systems (Vevo-Timbre, Vevo-Voice, FACodec, Noro)
- **Accent Conversion**: See [Accent Conversion](#4) for Vevo-Style zero-shot AC
- **Vocoder**: See [Vocoders](#6.2) for details on BigVGAN, HiFi-GAN, and other neural vocoders
- **Evaluation**: See [Evaluation and Metrics](#9) for comprehensive audio quality assessment
- **Visualization**: See [SingVisio](#10.1) for interactive visualization of diffusion-based SVC models

Sources: [README.md:25-31](), [egs/svc/README.md:34]()

---

