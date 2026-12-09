<!-- source: DeepWiki mcp.deepwiki.com · repo jaywalnut310/vits · page 4 Training Process · fetched 2026-12-09 -->

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data_utils.py](data_utils.py)
- [losses.py](losses.py)

</details>



This document explains the training process for VITS (Variational Inference with adversarial learning for end-to-end Text-to-Speech), covering data preparation, model training, loss functions, and optimization procedures. For information about model inference, see [Inference Process](#5).

## Overview of Training Pipeline

VITS training combines variational inference with adversarial learning in an end-to-end pipeline. The training process involves text encoding, posterior encoding, flow-based transforms, alignment search, and audio generation with adversarial feedback.

```mermaid
flowchart TD
    subgraph "VITS Training Pipeline"
        direction TB
        
        TextIn["Text Input"] --> TextProc["Text Processing"]
        AudioIn["Audio Input"] --> SpecCalc["Spectrogram Calculation"]
        
        TextProc --> TextEnc["Text Encoder"]
        SpecCalc --> PostEnc["Posterior Encoder"]
        
        TextEnc --> |"m_p, logs_p"| FlowFwd["Flow Forward Transform"]
        PostEnc --> |"z, m_q, logs_q"| FlowFwd
        
        FlowFwd --> MonoAlign["Monotonic Alignment Search"]
        MonoAlign --> |"attn"| DurPred["Duration Predictor Training"]
        MonoAlign --> |"z_p"| Generator["Generator"]
        
        Generator --> |"y_hat"| Disc["Discriminator"]
        AudioIn --> |"y"| Disc
        
        Disc --> Loss["Loss Calculation"]
        DurPred --> Loss
        FlowFwd --> |"KL loss"| Loss
        
        Loss --> OptimStep["Optimization Step"]
    end
```

Sources: [README.md:15-24]()

## Data Preparation and Loading

Before training, text and audio data must be properly prepared and loaded. VITS uses specialized data loaders that process both text and audio inputs.

### Single-Speaker Training Data

For single-speaker training (e.g., LJ Speech dataset), the following components are used:

```mermaid
classDiagram
    class TextAudioLoader {
        +audiopaths_and_text
        +text_cleaners
        +sampling_rate
        +filter_length
        +hop_length
        +win_length
        +add_blank
        +get_audio_text_pair()
        +get_audio()
        +get_text()
    }
    
    class TextAudioCollate {
        +return_ids
        +call(batch)
    }
    
    TextAudioLoader --> TextAudioCollate : provides data to
```

Sources: [data_utils.py:14-98](), [data_utils.py:100-148]()

### Multi-Speaker Training Data

For multi-speaker training (e.g., VCTK dataset), similar but extended components are used:

```mermaid
classDiagram
    class TextAudioSpeakerLoader {
        +audiopaths_sid_text
        +text_cleaners
        +sampling_rate
        +filter_length
        +hop_length
        +win_length
        +add_blank
        +get_audio_text_speaker_pair()
        +get_audio()
        +get_text()
        +get_sid()
    }
    
    class TextAudioSpeakerCollate {
        +return_ids
        +call(batch)
    }
    
    TextAudioSpeakerLoader --> TextAudioSpeakerCollate : provides data to
```

Sources: [data_utils.py:152-293]()

### Data Processing Steps

1. **Text Processing**:
   - Text is converted to phoneme sequences using text cleaners
   - Blank tokens are optionally added (interspersed with phonemes)
   - Text is converted to tensor format

2. **Audio Processing**:
   - Audio is loaded and normalized
   - Mel spectrogram is computed and cached to disk
   - Audio and spectrogram are returned as tensors

3. **Batch Construction**:
   - Sequences are padded to match the longest sequence in batch
   - For efficiency, a special sampler groups similar-length sequences

```mermaid
flowchart LR
    subgraph "Data Processing Pipeline"
        direction TB
        Text["Raw Text"] --> PhonemeConv["Phoneme Conversion"]
        PhonemeConv --> BlankAdd["Add Blank Tokens"]
        BlankAdd --> TextTensor["Text Tensor"]
        
        Audio["Audio File"] --> AudioNorm["Audio Normalization"]
        AudioNorm --> SpecCal["Spectrogram Calculation"]
        SpecCal --> SpecCache["Cached Spectrogram"]
        
        TextTensor & SpecCache --> Batch["Batch Formation"]
        Batch --> Padding["Zero Padding"]
        Padding --> FinalBatch["Final Batch"]
    end
```

Sources: [data_utils.py:58-91](), [data_utils.py:106-148]()

### Efficient Batch Creation with DistributedBucketSampler

To handle variable-length sequences efficiently, VITS uses a bucketed sampler that groups sequences of similar lengths:

```mermaid
classDiagram
    class DistributedBucketSampler {
        +dataset
        +batch_size
        +boundaries
        +lengths
        +buckets
        +num_samples_per_bucket
        +_create_buckets()
        +_bisect()
        +__iter__()
    }
```

The sampler:
1. Creates buckets based on sequence length boundaries
2. Distributes samples among different processes for parallel training
3. Ensures each batch contains sequences of similar length
4. Optionally shuffles batches for better generalization

Sources: [data_utils.py:296-392]()

## Training Process Implementation

### Training Configuration

Training begins with loading a configuration file that specifies:
- Model architecture parameters
- Training hyperparameters
- Data paths and processing settings

The configuration is loaded via JSON files:
- `configs/ljs_base.json` for LJ Speech (single speaker)
- `configs/vctk_base.json` for VCTK (multi-speaker)

### Training Commands

```
# Single-speaker training
python train.py -c configs/ljs_base.json -m ljs_base

# Multi-speaker training
python train_ms.py -c configs/vctk_base.json -m vctk_base
```

Sources: [README.md:47-54]()

### Training Loop Structure

For each training batch:

1. **Forward Pass**:
   - Text is encoded to produce prior distribution parameters (`m_p`, `logs_p`)
   - Audio is encoded by the posterior encoder to produce latent representation (`z`) and posterior distribution parameters (`m_q`, `logs_q`)
   - Flow module transforms between prior and posterior distributions
   - Monotonic alignment search finds the alignment between text and speech
   - Generator produces audio from the latent representation
   - Discriminator evaluates both real and generated audio

2. **Loss Calculation**:
   - Generator adversarial loss
   - Feature matching loss
   - Discriminator loss
   - KL divergence loss
   - Duration prediction loss

3. **Optimization Step**:
   - Gradient calculation
   - Parameter updates for generator and discriminator

```mermaid
sequenceDiagram
    participant DataLoader
    participant Model as SynthesizerTrn
    participant Optimizer
    participant LossFuncs as Loss Functions
    
    loop For each batch
        DataLoader->>Model: text, spec, audio, (speaker_id)
        
        Model->>Model: text_encoding(text)
        Model->>Model: posterior_encoding(spec)
        Model->>Model: flow_forward(z, m_p, logs_p)
        Model->>Model: monotonic_align_search()
        Model->>Model: duration_predictor(x, x_mask)
        Model->>Model: generator(z_p)
        Model->>Model: discriminator(y_hat, y)
        
        Model->>LossFuncs: compute_losses(m_p, logs_p, m_q, logs_q, z, y, y_hat, etc.)
        LossFuncs->>Model: combined_loss
        
        Model->>Optimizer: backward(generator_loss)
        Optimizer->>Model: step(generator_optimizer)
        
        Model->>Optimizer: backward(discriminator_loss)
        Optimizer->>Model: step(discriminator_optimizer)
    end
```

Sources: [README.md:15-24]()

## Loss Functions

The training process uses multiple loss functions to optimize different aspects of the model:

### Generator Losses

1. **Generator Adversarial Loss** - Encourages the generator to produce realistic speech:
   ```python
   def generator_loss(disc_outputs):
     loss = 0
     for dg in disc_outputs:
       l = torch.mean((1-dg)**2)
       loss += l
     return loss
   ```

2. **Feature Matching Loss** - Matches intermediate features of real and generated samples:
   ```python
   def feature_loss(fmap_r, fmap_g):
     loss = 0
     for dr, dg in zip(fmap_r, fmap_g):
       for rl, gl in zip(dr, dg):
         loss += torch.mean(torch.abs(rl - gl))
     return loss * 2
   ```

3. **KL Divergence Loss** - For the variational aspect, ensures the posterior distribution stays close to the prior:
   ```python
   def kl_loss(z_p, logs_q, m_p, logs_p, z_mask):
     kl = logs_p - logs_q - 0.5
     kl += 0.5 * ((z_p - m_p)**2) * torch.exp(-2. * logs_p)
     kl = torch.sum(kl * z_mask) / torch.sum(z_mask)
     return kl
   ```

### Discriminator Loss

Helps discriminator distinguish between real and generated audio:
```python
def discriminator_loss(disc_real_outputs, disc_generated_outputs):
  loss = 0
  for dr, dg in zip(disc_real_outputs, disc_generated_outputs):
    r_loss = torch.mean((1-dr)**2)
    g_loss = torch.mean(dg**2)
    loss += (r_loss + g_loss)
  return loss
```

Sources: [losses.py:1-61]()

## Training Workflow Diagram

The complete training workflow combines all the elements described above:

```mermaid
flowchart TD
    subgraph "VITS Training Workflow"
        direction TB
        
        Config["Configuration Loading"] --> DataLoading["Data Loading Setup"]
        DataLoading --> ModelInit["Model Initialization"]
        ModelInit --> OptimizerInit["Optimizer Setup"]
        
        OptimizerInit --> TrainLoop["Training Loop"]
        
        subgraph "Per Iteration"
            BatchLoad["Batch Loading"] --> TextEnc["Text Encoding"]
            TextEnc --> PostEnc["Posterior Encoding"]
            PostEnc --> FlowOps["Flow Operations"]
            FlowOps --> AlignSearch["Alignment Search"]
            AlignSearch --> GenAudio["Audio Generation"]
            GenAudio --> DiscEval["Discriminator Evaluation"]
            DiscEval --> LossCalc["Loss Calculation"]
            LossCalc --> GradientUpdate["Parameter Update"]
        end
        
        TrainLoop --> Validation["Periodic Validation"]
        Validation --> Checkpoint["Model Checkpointing"]
    end
```

The training process alternates between generator and discriminator updates, following the GAN training paradigm, but with additional components for the variational and duration aspects of the model.

## Preprocessing Requirements

Before training can begin, some preprocessing steps are necessary:

1. **Monotonic Alignment Search Module Compilation**:
   ```
   cd monotonic_align
   python setup.py build_ext --inplace
   ```

2. **Text Preprocessing** (if needed):
   ```
   python preprocess.py --text_index 1 --filelists filelists/ljs_audio_text_train_filelist.txt filelists/ljs_audio_text_val_filelist.txt filelists/ljs_audio_text_test_filelist.txt
   ```

Sources: [README.md:35-44]()

## Multi-Speaker Training Considerations

For multi-speaker training, additional steps include:

1. Speaker ID handling in the data loader
2. Speaker embedding in the model
3. Conditioning the model's components on the speaker embedding

The multi-speaker version uses `TextAudioSpeakerLoader` and `TextAudioSpeakerCollate` instead of their single-speaker counterparts, and requires speaker IDs to be included in the input data files.

Sources: [data_utils.py:152-293]()

## Summary

The VITS training process combines techniques from variational autoencoders, flow-based models, and GANs to create a high-quality end-to-end text-to-speech system. The process integrates:

1. Text and audio processing
2. Bucketed data loading for efficient training
3. Variational posterior encoding
4. Flow-based transformations
5. Monotonic alignment search
6. Adversarial training with feature matching
7. Stochastic duration prediction

These components work together to create a model that produces natural and expressive speech from text input.

---

