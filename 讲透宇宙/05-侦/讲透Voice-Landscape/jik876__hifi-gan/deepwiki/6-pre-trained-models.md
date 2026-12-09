<!-- source: DeepWiki mcp.deepwiki.com · repo jik876/hifi-gan · page 6 Pre-trained Models · fetched 2026-12-09 -->

# Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an overview of the pre-trained HiFi-GAN models available in the repository, their characteristics, and how to use them. For detailed information about fine-tuning these models, see [Fine-tuning Guide](#6.2). For understanding the underlying model architectures, see [Generator Models](#2.1).

## Available Pre-trained Models

HiFi-GAN provides several pre-trained generator models trained on different datasets and with different architectures. These models are ready for immediate use in speech synthesis tasks.

The pre-trained models can be downloaded from the official repository and are organized as follows:

| Model Name | Generator Version | Training Dataset | Fine-Tuned |
|------------|------------------|-----------------|------------|
| LJ_V1      | V1               | LJSpeech        | No         |
| LJ_V2      | V2               | LJSpeech        | No         |
| LJ_V3      | V3               | LJSpeech        | No         |
| LJ_FT_T2_V1| V1               | LJSpeech        | Yes (Tacotron2) |
| LJ_FT_T2_V2| V2               | LJSpeech        | Yes (Tacotron2) |
| LJ_FT_T2_V3| V3               | LJSpeech        | Yes (Tacotron2) |
| VCTK_V1    | V1               | VCTK            | No         |
| VCTK_V2    | V2               | VCTK            | No         |
| VCTK_V3    | V3               | VCTK            | No         |
| UNIVERSAL_V1| V1              | Universal       | No         |

Sources: [README.md:44-61]()

### Pre-trained Model Hierarchy

```mermaid
graph TD
    subgraph "Generator Architectures"
        V1["V1 Generator"]
        V2["V2 Generator"]
        V3["V3 Generator"]
    end
    
    subgraph "Training Datasets"
        LJ["LJSpeech Dataset"]
        VCTK["VCTK Dataset"]
        UNIV["Universal Dataset"]
    end
    
    subgraph "Pre-trained Models"
        LJ_V1["LJ_V1"]
        LJ_V2["LJ_V2"]
        LJ_V3["LJ_V3"]
        
        LJ_FT_T2_V1["LJ_FT_T2_V1"]
        LJ_FT_T2_V2["LJ_FT_T2_V2"]
        LJ_FT_T2_V3["LJ_FT_T2_V3"]
        
        VCTK_V1["VCTK_V1"]
        VCTK_V2["VCTK_V2"]
        VCTK_V3["VCTK_V3"]
        
        UNIVERSAL_V1["UNIVERSAL_V1"]
    end
    
    V1 --> LJ_V1
    V1 --> LJ_FT_T2_V1
    V1 --> VCTK_V1
    V1 --> UNIVERSAL_V1
    
    V2 --> LJ_V2
    V2 --> LJ_FT_T2_V2
    V2 --> VCTK_V2
    
    V3 --> LJ_V3
    V3 --> LJ_FT_T2_V3
    V3 --> VCTK_V3
    
    LJ --> LJ_V1
    LJ --> LJ_V2
    LJ --> LJ_V3
    LJ --> LJ_FT_T2_V1
    LJ --> LJ_FT_T2_V2
    LJ --> LJ_FT_T2_V3
    
    VCTK --> VCTK_V1
    VCTK --> VCTK_V2
    VCTK --> VCTK_V3
    
    UNIV --> UNIVERSAL_V1
    
    subgraph "Fine-tuning"
        T2["Tacotron2"]
    end
    
    T2 --> LJ_FT_T2_V1
    T2 --> LJ_FT_T2_V2
    T2 --> LJ_FT_T2_V3
```

Sources: [README.md:44-61]()

## Model Characteristics

### Generator Versions Comparison

The HiFi-GAN repository provides three generator architectures (V1, V2, and V3) with different size and performance characteristics:

1. **V1 Generator**: The largest model with the highest quality output. Offers the best audio fidelity but requires the most computational resources.

2. **V2 Generator**: A medium-sized model that provides a good balance between quality and computational efficiency.

3. **V3 Generator**: The smallest model optimized for efficiency. While it offers slightly lower audio quality than the larger versions, it's significantly faster and can run even on CPU with reasonable performance.

### Dataset-specific Models

Models are trained on different datasets to cater to various use cases:

1. **LJSpeech Models**: Optimized for single female speaker voice synthesis. Ideal for audiobook-like applications with a consistent voice.

2. **VCTK Models**: Trained on multi-speaker data, these models can handle a wider range of voice characteristics and are useful when generating speech for multiple speakers.

3. **Universal Model**: Designed as a general-purpose model that can serve as a foundation for transfer learning to new domains and speakers.

### Fine-tuned Models

Some models (LJ_FT_T2_V1, LJ_FT_T2_V2, LJ_FT_T2_V3) are fine-tuned with mel-spectrograms generated from Tacotron2. These models are specifically optimized for end-to-end speech synthesis when using Tacotron2 as the text-to-mel-spectrogram front-end.

## Model Selection Workflow

```mermaid
flowchart TD
    start["Start Model Selection"]
    
    cpu_or_gpu{"CPU or GPU \nAvailable?"}
    start --> cpu_or_gpu
    
    cpu_or_gpu -->|"GPU \n(High Resources)"| quality_priority{"Quality \nPriority?"}
    cpu_or_gpu -->|"CPU \n(Limited Resources)"| v3["Choose V3 Model"]
    
    quality_priority -->|"Highest Quality"| v1["Choose V1 Model"]
    quality_priority -->|"Balanced"| v2["Choose V2 Model"]
    
    v1 --> multi_speaker{"Multiple \nSpeakers?"}
    v2 --> multi_speaker
    v3 --> multi_speaker
    
    multi_speaker -->|"Single Speaker"| lj["LJSpeech Models"]
    multi_speaker -->|"Multiple Speakers"| vctk["VCTK Models"]
    
    lj --> tts{"Using with \nTacotron2?"}
    vctk --> use_case
    
    tts -->|"Yes"| ft["Fine-tuned Models \n(LJ_FT_T2_*)"]
    tts -->|"No"| use_case
    
    use_case{"Use Case?"}
    
    use_case -->|"Direct Use"| ready["Ready for Inference"]
    use_case -->|"Transfer Learning"| universal["Consider UNIVERSAL_V1"]
    
    universal --> ready
    ft --> ready
```

Sources: [README.md:44-62]()

## Downloading and Using Pre-trained Models

### Downloading the Models

The pre-trained models can be downloaded from the Google Drive link provided in the repository README:
```
https://drive.google.com/drive/folders/1-eEYTB5Av9jNql0WGBlRoi-WH2J7bp5Y?usp=sharing
```

Sources: [README.md:46]()

### Inference Process with Pre-trained Models

HiFi-GAN supports two main inference workflows using pre-trained models:

1. **Inference from WAV files**: Converts existing audio files to mel-spectrograms and then back to audio using the generator.
2. **End-to-end inference**: Generates audio directly from mel-spectrograms produced by text-to-speech models like Tacotron2 or Glow-TTS.

```mermaid
flowchart LR
    subgraph "Inference from WAV"
        wav["Audio WAV Files"] --> infer_wav["inference.py"]
        ckpt1["Pre-trained Model \nCheckpoint"] --> infer_wav
        infer_wav --> gen_wav["Generated Audio"]
    end
    
    subgraph "End-to-End Inference"
        mel["Mel-Spectrogram \nFiles"] --> infer_e2e["inference_e2e.py"]
        ckpt2["Pre-trained Model \nCheckpoint"] --> infer_e2e
        infer_e2e --> gen_e2e["Generated Audio"]
    end
    
    subgraph "Code Implementation Details"
        infer_wav -.-> inference["inference.py \nProcess Flow"]
        infer_e2e -.-> inference_e2e["inference_e2e.py \nProcess Flow"]
        
        inference -->|"1. Load Model"| load_model["Load Generator \nModel State"]
        inference -->|"2. Process WAV"| gen_mel["Generate Mel-Spectrogram"]
        inference -->|"3. Generate Audio"| infer["Run Generator \nInference"]
        
        inference_e2e -->|"1. Load Model"| load_model
        inference_e2e -->|"2. Load Mel"| load_mel["Load Mel-Spectrogram"]
        inference_e2e -->|"3. Generate Audio"| infer
    end
```

Sources: [README.md:80-99]()

### Example Commands

#### Inference from WAV files:
1. Create a directory named `test_files` and place your WAV files there
2. Run the following command:
   ```
   python inference.py --checkpoint_file [path_to_model_checkpoint]
   ```
3. Generated files will be saved in the `generated_files` directory

Sources: [README.md:80-87]()

#### End-to-end inference from mel-spectrograms:
1. Create a directory named `test_mel_files` and place your mel-spectrogram files there
2. Run the following command:
   ```
   python inference_e2e.py --checkpoint_file [path_to_model_checkpoint] 
   ```
3. Generated files will be saved in the `generated_files_from_mel` directory

Sources: [README.md:90-99]()

## Transfer Learning with Universal Model

The repository provides a Universal V1 model that includes discriminator weights specifically designed for transfer learning to other datasets. This model serves as an excellent starting point for adapting HiFi-GAN to new domains or speakers.

To use the Universal model for transfer learning:

1. Download the UNIVERSAL_V1 model checkpoint
2. Follow the fine-tuning process described in the [Fine-tuning Guide](#6.2)
3. Use your target dataset for the fine-tuning process

When fine-tuning from the Universal model, you typically need less training data and fewer iterations to achieve good quality results compared to training from scratch.

Sources: [README.md:61-62](), [README.md:64-77]()

## Performance Considerations

When selecting a pre-trained model, consider these performance characteristics:

- **V1 models**: Highest quality but most resource-intensive (~167.9x faster than real-time on V100 GPU)
- **V2 models**: Balanced quality and performance
- **V3 models**: Optimized for efficiency (~13.4x faster than real-time on CPU)

The fine-tuned models (LJ_FT_T2_*) provide optimized performance when used with Tacotron2-generated mel-spectrograms, resulting in better audio quality for end-to-end speech synthesis.

Sources: [README.md:16-20]()

---

