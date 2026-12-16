<!-- source: DeepWiki mcp.deepwiki.com · repo babysor/MockingBird · page 4 Model Training · fetched 2026-11-12 -->

# Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README-CN.md
- README.md
- gen_voice.py
- models/synthesizer/hparams.py
- models/synthesizer/models/vits.py
- models/synthesizer/train_vits.py

</details>



This document provides a comprehensive guide to training the various models in the MockingBird voice cloning system. It covers how to train each of the three core components: encoder, synthesizer, and vocoder. For information on preprocessing data before training, see [Audio Preprocessing](#3.2).

## Training Pipeline Overview

The MockingBird system consists of three main components that need to be trained individually:

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        A["Preprocessed Data"] --> B["Encoder Training"]
        A --> C["Synthesizer Training"]
        A --> D["Vocoder Training"]
        
        B --> E["Encoder Model"]
        C --> F["Synthesizer Model"]
        D --> G["Vocoder Model"]
        
        E --> H["Inference"]
        F --> H
        G --> H
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px 
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
    style G fill:#f9f9f9,stroke:#333,stroke-width:1px
    style H fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:106-123](), [README-CN.md:96-147]()

Each component has specific training requirements and procedures.

## Training Prerequisites

Before starting training, ensure you have:

1. Prepared your environment according to the [Installation Guide](#1.2)
2. Preprocessed your dataset as described in [Audio Preprocessing](#3.2)
3. Sufficient computational resources (preferably a GPU)

## Encoder Training

The encoder model is responsible for converting voice samples into speaker embeddings that capture the unique characteristics of a voice.

### Encoder Preprocessing

Before training the encoder, you must preprocess your datasets:

```bash
python encoder_preprocess.py <datasets_root>
```

You can specify which datasets to use with the `-d` parameter, separating multiple datasets with commas:

```bash
python encoder_preprocess.py <datasets_root> -d librispeech_other,voxceleb1,aidatatang_200zh
```

Sources: [README.md:108-109](), [README-CN.md:101-103]()

### Encoder Training Process

To train the encoder:

```bash
python encoder_train.py my_run <datasets_root>/SV2TTS/encoder
```

The encoder training uses visdom for visualization, which can be disabled with the `-no_visdom` flag. For better monitoring, run the visdom server in a separate terminal with the command `visdom`.

Sources: [README.md:111-112](), [README-CN.md:104-105]()

```mermaid
flowchart LR
    subgraph "Encoder Training Process"
        A["Preprocessed Utterances"] --> B["GE2E Loss"]
        B --> C["Speaker Embedding Space"]
        C --> D["Trained Encoder Model"]
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:168-171](), [README-CN.md:198-204]()

The encoder is trained using the Generalized End-to-End (GE2E) loss function, which helps create an embedding space where utterances from the same speaker are close together, while utterances from different speakers are far apart.

## Synthesizer Training

The synthesizer generates mel spectrograms from text using the speaker embeddings produced by the encoder. There are two main approaches to training the synthesizer:

### Standard Tacotron-based Synthesizer

#### Synthesizer Preprocessing

Preprocess your dataset for synthesizer training:

```bash
python pre.py <datasets_root> -d {dataset} -n {number}
```

Parameters:
- `-d {dataset}`: Specify dataset (aidatatang_200zh, magicdata, aishell3, data_aishell)
- `-n {number}`: Specify the number of parallel processes (CPU dependent)

Sources: [README.md:116-119](), [README-CN.md:109-113]()

#### Synthesizer Training Process

Train the synthesizer using:

```bash
python ./control/cli/synthesizer_train.py mandarin <datasets_root>/SV2TTS/synthesizer
```

Sources: [README.md:120-123](), [README-CN.md:116-119]()

```mermaid
flowchart TD
    subgraph "Synthesizer Training Pipeline"
        A["Text Input"] --> B["Encoder Module"]
        E["Speaker Embedding"] --> B
        B --> C["Attention Mechanism"]
        C --> D["Decoder Module"]
        D --> F["Postnet"]
        F --> G["Mel Spectrogram"]
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
    style G fill:#f9f9f9,stroke:#333,stroke-width:1px
```

The synthesizer training involves learning an attention mechanism that aligns text with audio features, which is crucial for producing natural-sounding speech. The training process is complete when you see clear attention alignments in the visualizations and the loss is sufficiently low.

Sources: [README-CN.md:280-282]()

### VITS Synthesizer Training

VITS (Variational Inference with adversarial learning for end-to-end Text-To-Speech) is an alternative synthesizer that can be trained. It provides an end-to-end approach that combines the synthesizer and vocoder.

To train the VITS model:

```bash
python ./control/cli/synthesizer_train.py mandarin <datasets_root>/SV2TTS/synthesizer --model vits
```

The VITS model architecture includes multiple components as shown below:

```mermaid
flowchart LR
    subgraph "VITS Model Architecture"
        A["Text Input"] --> B["TextEncoder"]
        B --> C["StochasticDurationPredictor"]
        D["PosteriorEncoder"] --> E["Flow"]
        E --> F["Generator"]
        F --> G["Audio Output"]
        H["Emotion Embedding"] --> B
        
        C --> I["Flow"]
        I --> F
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
    style G fill:#f9f9f9,stroke:#333,stroke-width:1px
    style H fill:#f9f9f9,stroke:#333,stroke-width:1px
    style I fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [models/synthesizer/models/vits.py:389-528](), [models/synthesizer/train_vits.py:1-394]()

The VITS training process involves:
1. Training a generator to produce realistic audio
2. Training a discriminator to distinguish between real and generated audio
3. Using adversarial training to improve the quality of the generated audio

The training progress can be monitored using TensorBoard, which shows spectrograms, attention alignments, and loss metrics.

## Vocoder Training

The vocoder converts mel spectrograms into audio waveforms. MockingBird supports multiple vocoder architectures:

### Vocoder Preprocessing

Preprocess your data for vocoder training:

```bash
python vocoder_preprocess.py <datasets_root> -m <synthesizer_model_path>
```

Where `<synthesizer_model_path>` points to your best trained synthesizer model.

Sources: [README.md:138-139](), [README-CN.md:133-135]()

### Training WaveRNN Vocoder

Train the WaveRNN vocoder:

```bash
python ./control/cli/vocoder_train.py <trainid> <datasets_root>
```

Where `<trainid>` is an identifier for your training run.

Sources: [README.md:142-143](), [README-CN.md:138-141]()

### Training HiFi-GAN Vocoder

Train the HiFi-GAN vocoder:

```bash
python ./control/cli/vocoder_train.py <trainid> <datasets_root> hifigan
```

Sources: [README.md:145-146](), [README-CN.md:142-144]()

### Training Fre-GAN Vocoder

Train the Fre-GAN vocoder:

```bash
python ./control/cli/vocoder_train.py <trainid> <datasets_root> --config config.json fregan
```

Sources: [README.md:145-146](), [README-CN.md:145-147]()

```mermaid
flowchart TD
    subgraph "Vocoder Training Options"
        A["Preprocessed Mel Spectrograms"] --> B["WaveRNN Training"]
        A --> C["HiFi-GAN Training"]
        A --> D["Fre-GAN Training"]
        
        B --> E["WaveRNN Model"]
        C --> F["HiFi-GAN Model"]
        D --> G["Fre-GAN Model"]
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
    style G fill:#f9f9f9,stroke:#333,stroke-width:1px
```

For multi-GPU training of GAN vocoders, modify the "num_gpus" parameter in the JSON configuration file located in the GAN folder.

Sources: [README-CN.md:148]()

## Training Hyperparameters

The training process is controlled by hyperparameters defined in configuration files. For the synthesizer, these are defined in [models/synthesizer/hparams.py:1-78]().

Key hyperparameters for the synthesizer include:

```python
tts_schedule = [(2,  1e-3,  10_000,  12),   # Progressive training schedule
                (2,  5e-4,  15_000,  12),   # (r, lr, step, batch_size)
                (2,  2e-4,  20_000,  12),   # (r, lr, step, batch_size)
                (2,  1e-4,  30_000,  12),   #
                (2,  5e-5,  40_000,  12),   #
                (2,  1e-5,  60_000,  12),   #
                (2,  5e-6, 160_000,  12),   # r = reduction factor (# of mel frames
                (2,  3e-6, 320_000,  12),   #     synthesized for each decoder iteration)
                (2,  1e-6, 640_000,  12)],  # lr = learning rate
```

This schedule progressively adjusts the learning rate and batch size as training progresses.

Sources: [models/synthesizer/hparams.py:34-42]()

## Managing GPU Memory

When training models, you may encounter GPU memory limitations. Here are some strategies to address this:

### For Synthesizer Training

Adjust the batch size in `synthesizer/hparams.py`:

```python
# Before
tts_schedule = [(2,  1e-3,  20_000,  12),   # Progressive training schedule
                (2,  5e-4,  40_000,  12),   # (r, lr, step, batch_size)
                (2,  2e-4,  80_000,  12),   #
                (2,  1e-4, 160_000,  12),   # r = reduction factor (# of mel frames
                (2,  3e-5, 320_000,  12),   #     synthesized for each decoder iteration)
                (2,  1e-5, 640_000,  12)],  # lr = learning rate

# After
tts_schedule = [(2,  1e-3,  20_000,  8),   # Progressive training schedule
                (2,  5e-4,  40_000,  8),   # (r, lr, step, batch_size)
                (2,  2e-4,  80_000,  8),   #
                (2,  1e-4, 160_000,  8),   # r = reduction factor (# of mel frames
                (2,  3e-5, 320_000,  8),   #     synthesized for each decoder iteration)
                (2,  1e-5, 640_000,  8)],  # lr = learning rate
```

Sources: [README.md:186-202](), [README-CN.md:222-236]()

### For Vocoder Preprocessing

Adjust the batch size in `synthesizer/hparams.py`:

```python
# Before
synthesis_batch_size = 16,  # For vocoder preprocessing and inference.

# After
synthesis_batch_size = 8,   # For vocoder preprocessing and inference.
```

Sources: [README.md:206-219](), [README-CN.md:238-252]()

### For Vocoder Training

Adjust the batch size in `vocoder/wavernn/hparams.py`:

```python
# Before
voc_batch_size = 100

# After
voc_batch_size = 6
```

Sources: [README.md:222-236](), [README-CN.md:254-269]()

## When to Stop Training

Training should continue until you observe:

1. For the synthesizer: 
   - Clear attention patterns in the visualizations
   - Loss values below 0.4

2. For the encoder and vocoder:
   - Stability in the loss values
   - Good audio quality in generated samples

Example of a good attention alignment:

![Attention Alignment](https://user-images.githubusercontent.com/7423248/128587252-f669f05a-f411-4811-8784-222156ea5e9d.png)

Example of a good mel spectrogram:

![Mel Spectrogram](https://user-images.githubusercontent.com/7423248/128587255-4945faa0-5517-46ea-b173-928eff999330.png)

Sources: [README.md:249-251](), [README-CN.md:280-283]()

## Using Pretrained Models

If you prefer not to train models from scratch, you can use pretrained models provided by the community:

| Component | Download Link | Notes |
|-----------|--------------|-------|
| Synthesizer | [Baidu Link (code: 4j5d)](https://pan.baidu.com/s/1iONvRxmkI-t1nHqxKytY3g) | 75k steps trained on multiple datasets |
| Synthesizer | [Baidu Link (code: om7f)](https://pan.baidu.com/s/1fMh9IlgKJlL2PIiRTYDUvw) | 25k steps trained on multiple datasets |
| Synthesizer | [OneDrive Link](https://yisiou-my.sharepoint.com/:u:/g/personal/lawrence_cheng_fawenyo_onmicrosoft_com/EWFWDHzee-NNg9TWdKckCc4BC7bK2j9cCbOWn0-_tK0nOg?e=n0gGgC) | 200k steps with Taiwan accent |

Sources: [README.md:126-133](), [README-CN.md:126-133]()

## Training Sequence Diagram

The following diagram illustrates the complete training workflow for all components:

```mermaid
sequenceDiagram
    participant User
    participant DataProcessor as "Data Processor"
    participant EncoderTrainer as "Encoder Trainer"
    participant SynthesizerTrainer as "Synthesizer Trainer"
    participant VocoderTrainer as "Vocoder Trainer"
    participant Models as "Trained Models"
    
    User->>DataProcessor: Provide raw audio datasets
    DataProcessor->>EncoderTrainer: Preprocess for encoder (encoder_preprocess.py)
    DataProcessor->>SynthesizerTrainer: Preprocess for synthesizer (pre.py)
    
    EncoderTrainer->>Models: Train encoder model (encoder_train.py)
    Note over EncoderTrainer,Models: Uses GE2E loss function
    
    SynthesizerTrainer->>Models: Train synthesizer model (synthesizer_train.py)
    Note over SynthesizerTrainer,Models: Monitor attention alignments
    
    Models->>DataProcessor: Use trained synthesizer
    DataProcessor->>VocoderTrainer: Preprocess for vocoder (vocoder_preprocess.py)
    VocoderTrainer->>Models: Train vocoder model (vocoder_train.py)
    Note over VocoderTrainer,Models: Choose between WaveRNN, HiFi-GAN, or Fre-GAN
    
    Models->>User: Complete set of trained models
```

Sources: [README.md:106-146](), [README-CN.md:97-147]()

## Conclusion

Training the components of the MockingBird voice cloning system requires computational resources and patience, but the process is well-structured and straightforward. By following this guide, you should be able to train models that can clone voices with high quality. Once trained, these models can be used for inference as described in [Voice Generation](#5).

---

