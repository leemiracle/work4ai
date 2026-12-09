<!-- source: DeepWiki mcp.deepwiki.com · repo resemble-ai/resemble-enhance · page 6 Training · fetched 2026-12-09 -->

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [resemble_enhance/enhancer/train.py](resemble_enhance/enhancer/train.py)

</details>



This page provides a comprehensive guide to training custom models with the Resemble Enhance system. It covers the multi-stage training process, data preparation requirements, and implementation details. For information about using pre-trained models for inference, see [Command Line Interface](#5).

## Training Pipeline Overview

Resemble Enhance uses a multi-stage training pipeline to build effective speech enhancement models. The training process consists of three main stages:

```mermaid
flowchart TB
    subgraph "Data Preparation"
        FG["Foreground Speech\n(Clean Audio)"]
        BG["Background Non-Speech\n(Noise, Music, etc.)"]
        RIR["Room Impulse Responses\n(.npy files)"]
    end

    subgraph "Training Stages"
        D["Stage 1: Denoiser Warmup\n(Optional but Recommended)"]
        E1["Stage 2: Enhancer Stage 1\nAutoencoder & Vocoder Training"]
        E2["Stage 3: Enhancer Stage 2\nLatent CFM Training"]
    end

    subgraph "Outputs"
        DM["Denoiser Model\n(runs/denoiser)"]
        EM1["Enhancer Stage 1 Model\n(runs/enhancer_stage1)"]
        EM2["Enhancer Stage 2 Model\n(runs/enhancer_stage2)"]
    end

    FG --> D
    BG --> D
    RIR --> D
    D --> DM

    FG --> E1
    BG --> E1
    RIR --> E1
    DM -.-> E1
    E1 --> EM1

    FG --> E2
    BG --> E2
    RIR --> E2
    DM --> E2
    EM1 --> E2
    E2 --> EM2
```

Sources: [README.md:68-91]()</file>

## Data Preparation

Before training, you must prepare three types of datasets:

1. **Foreground Speech (fg)**: Clean speech recordings without noise or distortion
2. **Background Non-Speech (bg)**: Non-speech audio such as ambient noise, music, etc.
3. **Room Impulse Responses (rir)**: Used for realistic acoustic simulation

Organize your data according to the following directory structure:

```
data
├── fg
│   ├── 00001.wav
│   └── ...
├── bg
│   ├── 00001.wav
│   └── ...
└── rir
    ├── 00001.npy
    └── ...
```

The audio files should ideally be high-quality 44.1kHz recordings for optimal results. The system will use these datasets to create mixed training examples by combining foreground speech with background noise and room impulse responses.

Sources: [README.md:50-65]()

## Training Process

### Stage 1: Denoiser Warmup (Optional)

Although the denoiser can be trained jointly with the enhancer, a warmup training phase is recommended. This establishes a strong foundation for speech separation before enhancement.

```bash
python -m resemble_enhance.denoiser.train --yaml config/denoiser.yaml runs/denoiser
```

This command trains the denoiser model and saves it to the `runs/denoiser` directory.

### Stage 2: Enhancer Stage 1

The first stage of enhancer training focuses on the autoencoder and vocoder components. This stage learns to create high-quality audio reconstructions.

```bash
python -m resemble_enhance.enhancer.train --yaml config/enhancer_stage1.yaml runs/enhancer_stage1
```

During this stage, the system trains in autoencoder mode (`lcfm_training_mode=ae`), where the model learns to reconstruct clean audio from clean inputs.

### Stage 3: Enhancer Stage 2

The second stage of enhancer training focuses on the latent conditional flow matching (LCFM) model, which is responsible for enhancing noisy or distorted audio.

```bash
python -m resemble_enhance.enhancer.train --yaml config/enhancer_stage2.yaml runs/enhancer_stage2
```

During this stage, the system trains in conditional flow matching mode (`lcfm_training_mode=cfm`), where the model learns to transform noisy audio representations into clean ones.

Sources: [README.md:68-91](), [resemble_enhance/enhancer/train.py:64-72]()

## Training Components and Data Flow

The following diagram illustrates the key components involved in the training process and how data flows through them:

```mermaid
flowchart TB
    subgraph "Training Data"
        FGW["fg_wavs\n(Clean Audio)"]
        BGW["bg_wavs\n(Background Noise)"]
        FGDW["fg_dwavs\n(Denoised Clean)"]
        BGDW["bg_dwavs\n(Denoised Background)"]
    end

    subgraph "Training Loop Components"
        TL["TrainLoop\n(train_loop)"]
        EG["Engine G\n(Enhancer Model)"]
        ED["Engine D\n(Discriminator)"]
        FG["feed_G\n(Generator Forward Pass)"]
        FD["feed_D\n(Discriminator Forward Pass)"]
        EF["eval_fn\n(Evaluation Function)"]
    end

    subgraph "Training Modes"
        AE["Autoencoder Mode\n(lcfm_training_mode=ae)"]
        CFM["CFM Mode\n(lcfm_training_mode=cfm)"]
    end

    subgraph "Outputs"
        LOSSES["Model Losses"]
        PREDS["Enhanced Predictions"]
        EVALS["Evaluation Samples"]
    end

    FGW --> AE
    FGW -- "Real Samples" --> FD
    
    FGW --> CFM
    FGDW --> CFM
    BGDW --> CFM
    
    AE --> FG
    CFM --> FG
    
    FG --> EG
    EG --> PREDS
    PREDS -- "Fake Samples" --> FD
    
    FG --> LOSSES
    FD --> LOSSES
    
    TL --> FG
    TL --> FD
    TL --> EF
    
    EF --> EVALS
```

Sources: [resemble_enhance/enhancer/train.py:127-139](), [resemble_enhance/enhancer/train.py:64-81]()

## Training Implementation Details

### TrainLoop and Model Engines

The training process is orchestrated by the `TrainLoop` class, which manages the training of both the generator (enhancer) and discriminator models. These models are wrapped in `Engine` objects that handle distributed training, checkpointing, and optimization.

```mermaid
classDiagram
    class TrainLoop {
        +run_dir: Path
        +train_dl: DataLoader
        +engine_G: Engine
        +engine_D: Engine
        +feed_G: Function
        +feed_D: Function
        +eval_fn: Function
        +run(max_steps)
        +save_checkpoint(tag)
    }
    
    class Engine {
        +model: Module
        +config_class: DeepSpeedConfig
        +ckpt_dir: Path
        +load_checkpoint()
        +global_step: int
    }
    
    class Enhancer {
        +lcfm: LCFM
        +univnet: UnivNet
        +denoiser: Denoiser
        +to_mel(x): Tensor
    }
    
    class Discriminator {
        +mpd: MPD
        +msd: MSD
    }
    
    TrainLoop --> "1" Engine : engine_G
    TrainLoop --> "1" Engine : engine_D
    Engine --> "1" Enhancer : model (G)
    Engine --> "1" Discriminator : model (D)
```

The training loop loads both the generator (Enhancer) and discriminator models and manages the alternating training process between them. GAN training begins after a specified number of steps (`gan_training_start_step`) to allow the generator to learn basic reconstruction first.

Sources: [resemble_enhance/enhancer/train.py:20-40](), [resemble_enhance/enhancer/train.py:127-139]()

### Training Modes

The enhancer model supports two training modes:

1. **Autoencoder Mode (`lcfm_training_mode=ae`)**: In this mode, the model is trained to reconstruct clean audio from clean inputs. This is used in Stage 1 to train the autoencoder and vocoder components.

2. **Conditional Flow Matching Mode (`lcfm_training_mode=cfm`)**: In this mode, the model is trained to transform noisy audio representations into clean ones. This is used in Stage 2 to train the latent CFM model.

The training mode determines the inputs provided to the model:

```python
# From train.py feed_G function
if hp.lcfm_training_mode == "ae":
    pred = engine(batch["fg_wavs"], batch["fg_wavs"])
elif hp.lcfm_training_mode == "cfm":
    alpha_fn = lambda: random.uniform(*hp.mix_alpha_range)
    mx_dwavs = mix_fg_bg(batch["fg_dwavs"], batch["bg_dwavs"], alpha=alpha_fn)
    pred = engine(mx_dwavs, batch["fg_wavs"], batch["fg_dwavs"])
```

Sources: [resemble_enhance/enhancer/train.py:64-72]()

### Evaluation During Training

During training, the `eval_fn` function periodically generates evaluation samples to monitor progress. These samples include:

1. Input audio (which may be clean or mixed with noise, depending on the training mode)
2. Predicted enhanced audio
3. Target (ground truth) audio
4. Mel spectrograms for visual comparison

These samples are saved to the evaluation directory with timestamps, allowing you to track improvement over time.

Sources: [resemble_enhance/enhancer/train.py:83-126]()

## Configuration Parameters

Each training stage has its own YAML configuration file:

1. `config/denoiser.yaml`: Configuration for the denoiser warmup
2. `config/enhancer_stage1.yaml`: Configuration for the first stage of enhancer training
3. `config/enhancer_stage2.yaml`: Configuration for the second stage of enhancer training

Important parameters include:

| Parameter | Description |
|-----------|-------------|
| `lcfm_training_mode` | Training mode ("ae" or "cfm") |
| `max_steps` | Maximum number of training steps |
| `gan_training_start_step` | Step at which to start training the discriminator |
| `mix_alpha_range` | Range for mixing foreground and background audio |
| `denoiser_run_dir` | Directory containing the pre-trained denoiser for stage 2 |
| `deepspeed_config` | Configuration for distributed training |

The configuration is loaded and saved automatically by the `HParams` class, ensuring consistency between training runs.

Sources: [resemble_enhance/enhancer/train.py:55-60]()

## Training Tips

1. **Data Quality**: Use high-quality audio recordings for training. The model's output quality heavily depends on the training data quality.

2. **Compute Resources**: Training requires significant computational resources, particularly GPU memory. Using distributed training with DeepSpeed can help manage memory requirements.

3. **Progressive Training**: Follow the three-stage process outlined above for best results. Each stage builds upon the previous one.

4. **Monitoring**: Regularly check the evaluation outputs during training to ensure the model is learning effectively. Look for clear improvements in audio quality and mel spectrograms.

5. **Checkpointing**: The system automatically saves checkpoints during training, which allows you to resume training if interrupted.

---

