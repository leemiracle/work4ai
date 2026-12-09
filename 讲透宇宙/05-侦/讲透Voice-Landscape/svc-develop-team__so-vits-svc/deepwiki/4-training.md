<!-- source: DeepWiki mcp.deepwiki.com · repo svc-develop-team/so-vits-svc · page 4 Training · fetched 2026-12-09 -->

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)
- [data_utils.py](data_utils.py)
- [train.py](train.py)

</details>



This document provides a comprehensive guide to training the so-vits-svc model. It covers the main model training process, as well as optional components like diffusion model training. For information about preparing data before training, see [Data Preparation](#3) and for inference after training, see [Inference](#5).

## Training Overview

The so-vits-svc training process involves training a generative adversarial network (GAN) based on the VITS architecture, where the text input has been replaced with acoustic features extracted from source audio. The system uses a combination of a generator (SynthesizerTrn) and discriminator (MultiPeriodDiscriminator) trained adversarially.

```mermaid
flowchart TD
    subgraph "Training Process"
        PreprocessedData["Preprocessed Dataset\n(HuBERT/ContentVec, F0, Spectrograms)"] --> DataLoader["TextAudioSpeakerLoader"]
        DataLoader --> BatchProcessing["Batch Processing"]
        
        BatchProcessing --> DiscriminatorForward["Discriminator Forward Pass"]
        DiscriminatorForward --> DiscriminatorLoss["Discriminator Loss Calculation"]
        DiscriminatorLoss --> DiscriminatorUpdate["Discriminator Parameter Update"]
        
        BatchProcessing --> GeneratorForward["Generator Forward Pass"]
        GeneratorForward --> GeneratorLoss["Generator Loss Calculation\n(Adversarial, Reconstruction, KL)"]
        GeneratorLoss --> GeneratorUpdate["Generator Parameter Update"]
        
        DiscriminatorUpdate --> ModelCheckpoint
        GeneratorUpdate --> ModelCheckpoint["Model Checkpoint Saving"]
        ModelCheckpoint --> Evaluation["Periodic Evaluation"]
    end
```

Sources: [train.py:25-329]()

## Training Prerequisites

Before starting the training process, ensure you have:

1. Preprocessed your dataset as described in [Data Preparation](#3)
2. Generated the configuration files (`config.json` for main model, `diffusion.yaml` for diffusion model)
3. Pre-trained models (optional but recommended):
   - Base models: `G_0.pth` and `D_0.pth` (place in `logs/44k/`)
   - Diffusion base model: `model_0.pt` (place in `logs/44k/diffusion/` if using diffusion)

### Configuration Parameters

Key training parameters in `config.json`:

| Parameter | Description |
|-----------|-------------|
| `keep_ckpts` | Number of checkpoint models to keep (0 = keep all) |
| `all_in_mem` | Whether to load all data into memory |
| `batch_size` | Batch size for training |
| `fp16_run` | Whether to use mixed precision training |
| `learning_rate` | Initial learning rate |
| `epochs` | Total number of training epochs |
| `c_mel` | Weight for mel-spectrogram loss |
| `c_kl` | Weight for KL divergence loss |

Sources: [README.md:278-286](), [train.py:34-45]()

## Main Model Training

The main SVC model is trained using the `train.py` script. This script handles the training loop, loss computation, optimization, and checkpoint saving.

### Training Command

```bash
python train.py -c configs/config.json -m 44k
```

Sources: [README.md:351-353]()

### Training Architecture

```mermaid
graph TD
    subgraph "Main Model Training"
        Input["Input Data\n- HuBERT/ContentVec Embeddings\n- F0 Contour\n- Spectrograms\n- Speaker ID"] --> SynthesizerTrn["SynthesizerTrn\n(Generator)"]
        
        SynthesizerTrn --> GeneratedAudio["Generated Audio"]
        GeneratedAudio --> Discriminator["MultiPeriodDiscriminator"]
        
        RealAudio["Real Audio"] --> Discriminator
        
        Discriminator --> DiscLoss["Discriminator Loss"]
        SynthesizerTrn --> MelLoss["Mel-Spectrogram Loss"]
        SynthesizerTrn --> KLLoss["KL Divergence Loss"]
        SynthesizerTrn --> F0Loss["F0 Prediction Loss\n(optional)"]
        Discriminator --> FeatureLoss["Feature Matching Loss"]
        Discriminator --> AdvLoss["Adversarial Loss"]
        
        DiscLoss --> DiscOptimizer["Discriminator Optimizer"]
        
        MelLoss & KLLoss & F0Loss & FeatureLoss & AdvLoss --> GenLoss["Generator Total Loss"]
        GenLoss --> GenOptimizer["Generator Optimizer"]
    end
```

Sources: [train.py:134-214](), [modules/losses.py]() (inferred)

### Key Training Components

1. **Model Components**:
   - **Generator** (`SynthesizerTrn`): Converts HuBERT/ContentVec embeddings, F0, and speaker ID into audio
   - **Discriminator** (`MultiPeriodDiscriminator`): Distinguishes between real and generated audio

2. **Optimizer**:
   - AdamW optimizer for both generator and discriminator
   - Learning rate scheduling with optional warmup

3. **Data Processing**:
   - `TextAudioSpeakerLoader`: Handles loading and processing training data
   - Volume augmentation (optional): Adjusts audio volume for data augmentation

4. **Gradient Scaling**:
   - Uses PyTorch's GradScaler for mixed precision training

Sources: [train.py:74-114](), [data_utils.py:18-129]()

## Training Process Details

The training process follows these steps for each epoch:

1. **Batch Processing**:
   - Load a batch of data (HuBERT/ContentVec embeddings, F0, spectrograms, etc.)
   - Move data to GPU

2. **Generator Forward Pass**:
   - Process inputs through the generator to produce synthesized audio
   - Generate mel-spectrograms from the synthesized audio

3. **Discriminator Training**:
   - Compute discriminator outputs for real and synthesized audio
   - Calculate discriminator loss
   - Update discriminator parameters

4. **Generator Training**:
   - Compute discriminator outputs for the synthesized audio
   - Calculate generator losses (adversarial, feature matching, mel, KL, F0)
   - Update generator parameters

5. **Logging and Evaluation**:
   - Periodically log training progress
   - Save model checkpoints
   - Perform evaluation on validation data

```mermaid
sequenceDiagram
    participant Data as DataLoader
    participant G as Generator (SynthesizerTrn)
    participant D as Discriminator (MultiPeriodDiscriminator)
    participant Opt as Optimizers
    
    Data->>G: HuBERT, F0, UV, Spec, Speaker ID
    G->>G: Generate audio (y_hat)
    G->>G: Convert to mel-spectrogram
    
    rect rgb(240, 240, 240)
        Note over D: Discriminator Training
        G-->>D: Generated audio (detached)
        Data-->>D: Real audio
        D->>D: Compute real/fake scores
        D->>Opt: Calculate discriminator loss
        Opt->>D: Update discriminator weights
    end
    
    rect rgb(240, 240, 240)
        Note over G: Generator Training
        G->>D: Generated audio
        Data->>D: Real audio
        D->>G: Feature maps and scores
        G->>G: Calculate losses (mel, KL, feature, adv, F0)
        G->>Opt: Compute total generator loss
        Opt->>G: Update generator weights
    end
    
    G->>G: Every N steps, save checkpoint
    G->>G: Every M steps, evaluate model
```

Sources: [train.py:148-267]()

### Data Flow During Training

The data flow through the system during training involves several stages of transformation:

```mermaid
flowchart TD
    subgraph "Data Processing"
        FilePaths["Dataset File Paths"] --> DataLoader["TextAudioSpeakerLoader"]
        DataLoader --> |"c, f0, spec, y, spk, lengths, uv, volume"| BatchCollate["TextAudioCollate"]
        BatchCollate --> |"Padded Batches"| GPU["Move to GPU"]
    end
    
    subgraph "Generator Forward Pass"
        GPU --> InputFeatures["Input Features\n- Content (c)\n- F0\n- UV (Unvoiced)\n- Speaker ID (g)"]
        InputFeatures --> SynthesizerTrn["SynthesizerTrn.forward()"]
        SynthesizerTrn --> GeneratorOutputs["Generator Outputs\n- y_hat (audio)\n- ids_slice\n- z_mask\n- Internal variables\n- F0 predictions"]
    end
    
    subgraph "Discriminator Forward Pass"
        RealAudio["Real Audio (y)"] --> Discriminator["MultiPeriodDiscriminator"]
        GeneratorOutputs --> |"y_hat"| Discriminator
        Discriminator --> DiscriminatorOutputs["Discriminator Outputs\n- Real/Fake scores\n- Feature maps"]
    end
    
    subgraph "Loss Calculation"
        DiscriminatorOutputs --> DiscLoss["Discriminator Loss"]
        GeneratorOutputs --> |"y_hat_mel"| MelLoss["Mel Spectrogram Loss"]
        GeneratorOutputs --> |"z_p, logs_q, etc."| KLLoss["KL Divergence Loss"]
        DiscriminatorOutputs --> |"Feature maps"| FeatureMatchingLoss["Feature Matching Loss"]
        DiscriminatorOutputs --> |"y_d_hat_g"| GeneratorLoss["Generator Adversarial Loss"]
        GeneratorOutputs --> |"pred_lf0, lf0"| F0Loss["F0 Prediction Loss (optional)"]
        
        MelLoss & KLLoss & FeatureMatchingLoss & GeneratorLoss & F0Loss --> TotalGenLoss["Total Generator Loss"]
    end
    
    subgraph "Optimization"
        DiscLoss --> OptimizerD["Discriminator Optimizer"]
        TotalGenLoss --> OptimizerG["Generator Optimizer"]
        OptimizerD --> WeightsD["Update Discriminator Weights"]
        OptimizerG --> WeightsG["Update Generator Weights"]
    end
```

Sources: [train.py:148-214](), [data_utils.py:131-185]()

### Loss Functions

The training process uses several loss functions:

1. **Discriminator Loss**: Combination of losses for real and generated audio
2. **Generator Adversarial Loss**: Makes the generator produce audio that fools the discriminator
3. **Feature Matching Loss**: Ensures feature similarity between real and generated audio
4. **Mel-Spectrogram Loss**: L1 loss between real and generated mel-spectrograms
5. **KL Divergence Loss**: Regularizes the latent space
6. **F0 Prediction Loss**: MSE loss for automatic F0 prediction (optional)

The total generator loss is a weighted sum of these components:

```
loss_gen_all = loss_gen + loss_fm + loss_mel * c_mel + loss_kl * c_kl + loss_lf0
```

Sources: [train.py:187-207]()

## Diffusion Model Training (Optional)

The diffusion model provides a post-processing step that can improve audio quality. It's trained separately after the main model using the `train_diff.py` script.

### Training Command

```bash
python train_diff.py -c configs/diffusion.yaml
```

Sources: [README.md:358-362]()

### Diffusion Model Configuration

Key parameters in `diffusion.yaml`:

| Parameter | Description |
|-----------|-------------|
| `cache_all_data` | Whether to load all data into memory |
| `duration` | Duration of audio slices for training |
| `batch_size` | Batch size for training |
| `timesteps` | Total number of diffusion steps (default 1000) |
| `k_step_max` | Maximum diffusion steps to train (0 = train all steps) |

Sources: [README.md:294-303]()

## Training Progress Monitoring

The training process provides several ways to monitor progress:

1. **Console Logs**: Display loss values, learning rate, and other metrics
2. **TensorBoard Visualizations**:
   - Loss curves for generator and discriminator
   - Spectrograms of real and generated audio
   - Audio samples from evaluation
   - F0 predictions (if enabled)

The training script automatically logs these metrics at intervals specified by `log_interval` and `eval_interval` parameters.

Sources: [train.py:215-254](), [train.py:276-325]()

## Checkpoint Management

During training, model checkpoints are saved at regular intervals:

1. Generator checkpoint: `G_{step}.pth`
2. Discriminator checkpoint: `D_{step}.pth`

The training can be resumed from the latest checkpoint. You can control how many checkpoints to keep with the `keep_ckpts` parameter in `config.json`.

Sources: [train.py:257-264]()

## Distributed Training

The training script supports distributed training across multiple GPUs using PyTorch's Distributed Data Parallel (DDP). This is handled automatically when multiple GPUs are detected.

```mermaid
flowchart TD
    subgraph "Multi-GPU Training"
        Main["Main Process"] --> |"spawn processes"| GPU1["GPU 0 Process"]
        Main --> |"spawn processes"| GPU2["GPU 1 Process"]
        Main --> |"spawn processes"| GPU3["GPU N Process"]
        
        GPU1 --> |"backward"| GradSync["Gradient Synchronization"]
        GPU2 --> |"backward"| GradSync
        GPU3 --> |"backward"| GradSync
        
        GradSync --> GPU1Update["Update Model on GPU 0"]
        GradSync --> GPU2Update["Update Model on GPU 1"]
        GradSync --> GPU3Update["Update Model on GPU N"]
    end
```

Sources: [train.py:35-44](), [train.py:56-57]()

## Tips for Successful Training

1. **GPU Memory Management**:
   - Adjust `batch_size` based on your GPU memory
   - Enable `fp16_run` for mixed precision training to reduce memory usage

2. **Training Stability**:
   - Start with pre-trained models (`G_0.pth`, `D_0.pth`) for better stability
   - Monitor the loss values - they should generally decrease over time
   - If training becomes unstable, try reducing the learning rate

3. **Training Duration**:
   - The number of steps needed depends on the dataset size and complexity
   - For good results, usually 30,000+ steps are needed
   - Models continue to improve with more training steps

4. **Data Quality Impact**:
   - Clean, consistent audio data produces better models
   - Sufficient data per speaker (15+ minutes) is recommended for good results

Sources: [README.md:345-362]()

## Troubleshooting Common Training Issues

| Issue | Possible Solutions |
|-------|-------------------|
| Out of memory error | Reduce batch size, enable fp16_run, use shorter audio segments |
| NaN loss values | Reduce learning rate, check for corrupted audio files, restart from earlier checkpoint |
| Poor audio quality | Train longer, use more data, ensure data quality, try different F0 predictors |
| Slow training | Enable all_in_mem if you have enough RAM, use more GPUs, reduce eval_interval |
| Unstable GAN training | Use pre-trained models, balance generator and discriminator loss weights |

Sources: [README.md]() (implied from general guidance)

## After Training

Once training is complete, you can:

1. Use the trained model for inference (see [Inference](#5))
2. Compress the model to reduce its size (see [Model Compression](#6))
3. Export the model to ONNX format for deployment (see [Deployment](#8))

The trained models will be saved in the `logs/44k` directory, with the main model files being the latest `G_*.pth` and the diffusion model (if trained) in `logs/44k/diffusion/model_*.pt`.

Sources: [README.md:363-364]()

---

