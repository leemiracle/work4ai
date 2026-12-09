<!-- source: DeepWiki mcp.deepwiki.com · repo deezer/spleeter · page 6 Research Background · fetched 2026-12-09 -->

# Research Background

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/spleeter_logo.png](images/spleeter_logo.png)
- [paper.bib](paper.bib)
- [paper.md](paper.md)

</details>



## Purpose and Scope

This document explains the research foundation behind Spleeter, covering the underlying source separation techniques, model architectures, training methodology, performance benchmarks, and academic context. It provides technical insight into how and why Spleeter was developed, and how it relates to the broader Music Information Retrieval (MIR) research landscape. For practical usage information, see [Command Line Interface](#1.2) or [Python API](#1.3).

Sources: [README.md:88-92](), [paper.md:36-42]()

## Music Source Separation Overview

Source separation is a fundamental problem in signal processing that aims to isolate individual sound sources from mixed audio recordings. In the context of music, this typically involves separating a song into its constituent components like vocals, drums, bass, and other instruments.

### Evolution of Music Source Separation

```mermaid
flowchart LR
    subgraph "Research Progression"
        direction LR
        BSS["Blind Source Separation"] --> Matrix["Matrix Factorization\n(NMF/PLCA)"] --> DNN["Deep Neural Networks"] --> CNN["CNN-based Models"] --> UNet["U-Net Architecture"] --> Spleeter["Spleeter\n(State-of-the-art)"]
    end

    subgraph "Evaluation Frameworks"
        SISEC["SiSec Evaluation\nCampaigns"] --> MUSDB["MUSDB18 Dataset"] --> Metrics["SDR/SIR/SAR/ISR\nMetrics"]
    end

    DNN --> SISEC
    MUSDB --> Spleeter
```

Sources: [paper.md:28-29](), [paper.bib:3-11](), [paper.bib:54-65]()

### Source Separation Metrics

The research community evaluates source separation algorithms using four standard metrics:

| Metric | Full Name | Measures |
|--------|-----------|----------|
| SDR | Signal to Distortion Ratio | Overall separation quality |
| SIR | Signal to Interference Ratio | Isolation from other sources |
| SAR | Signal to Artifacts Ratio | Freedom from algorithmic artifacts |
| ISR | source Image to Spatial distortion Ratio | Spatial accuracy preservation |

Sources: [paper.md:62-64](), [paper.bib:54-65]()

## Neural Architecture and Training

Spleeter implements state-of-the-art deep learning techniques for source separation. This section explains the technical details of the neural network architecture and training process.

### U-Net Architecture

Spleeter's models are based on the U-Net architecture, an encoder-decoder convolutional neural network specifically adapted for source separation tasks.

```mermaid
flowchart TD
    Input["Input Spectrogram"] --> Encoder
    
    subgraph "U-Net Architecture"
        Encoder["Encoder (6 layers)"] --> Bottleneck["Bottleneck Layer"]
        Bottleneck --> Decoder["Decoder (6 layers)"]
        
        Encoder -->|"Skip Connections"| Decoder
    end
    
    Decoder --> Masks["Source Masks"]
    Masks --> MaskedSTFT["Masked STFT"]
    Input --> MaskedSTFT
    MaskedSTFT --> ISTFT["Inverse STFT"]
    ISTFT --> Output["Separated Sources"]
    
    subgraph "Training"
        Loss["L1 Loss"] 
    end
    
    Output --> Loss
    GroundTruth["Ground Truth Sources"] --> Loss
```

The implemented U-Net contains:
- 12 total layers (6 encoder, 6 decoder)
- Skip connections between corresponding encoder and decoder layers
- Trained to output soft masks for each target source
- Loss function: L1-norm between masked input spectrograms and target spectrograms

Sources: [paper.md:52-54]()

### Training Process

- **Optimizer**: Adam optimizer
- **Training Data**: Deezer's internal datasets (including the Bean dataset)
- **Training Duration**: Approximately one week on a single GPU
- **Separation Method**: Either soft masking or multi-channel Wiener filtering

Sources: [paper.md:52-54]()

## Performance Benchmarks

Spleeter was benchmarked against other state-of-the-art music source separation systems, notably Open-Unmix and Demucs, using the standard musdb18 dataset.

### Comparison with Other Systems

```mermaid
graph LR
    subgraph "Source Separation Systems"
        Spleeter["Spleeter"]
        OpenUnmix["Open-Unmix"]
        Demucs["Demucs"]
    end
    
    subgraph "Performance Metrics"
        SDR["SDR (Signal to\nDistortion Ratio)"]
        Speed["Processing Speed"]
    end
    
    Spleeter -->|"Competitive"| SDR
    OpenUnmix -->|"Baseline"| SDR
    Demucs -->|"Slightly Better"| SDR
    
    Spleeter -->|"100x faster than\nreal-time (GPU)"| Speed
    OpenUnmix -->|"Slower"| Speed
    Demucs -->|"Slower"| Speed
```

Spleeter achieves competitive performance with state-of-the-art systems while offering significantly faster processing speed.

Sources: [paper.md:62-84](), [README.md:19]()

### Detailed Performance Metrics

The following table shows the performance of Spleeter compared to Open-Unmix and Demucs on the musdb18 benchmark for the 4-stems separation task (all values in dB, higher is better):

| Instrument | Metric | Spleeter (Mask) | Spleeter (MWF) | Open-Unmix | Demucs |
|------------|--------|----------------|----------------|------------|-------|
| Vocals | SDR | 6.55 | 6.86 | 6.32 | 7.05 |
| Vocals | SIR | 15.19 | 15.86 | 13.33 | 13.94 |
| Vocals | SAR | 6.44 | 6.99 | 6.52 | 7.00 |
| Vocals | ISR | 12.01 | 11.95 | 11.93 | 12.04 |
| Bass | SDR | 5.10 | 5.51 | 5.23 | 6.70 |
| Drums | SDR | 5.93 | 6.71 | 5.73 | 7.08 |
| Other | SDR | 4.24 | 4.55 | 4.02 | 4.47 |

Notable observations:
- Spleeter outperforms Open-Unmix on SDR for all instruments
- Demucs achieves slightly better SDR values but is computationally more demanding
- Multi-channel Wiener filtering (MWF) post-processing improves Spleeter's performance

Sources: [paper.md:66-83]()

### Computational Efficiency

Spleeter was designed with speed as a critical factor:

- Can process 100 seconds of stereo audio in less than 1 second on a GeForce RTX 2080 GPU
- Processed the entire musdb18 test dataset (3h27m of audio) in under 2 minutes
- Model loading time: approximately 15 seconds

This efficiency makes Spleeter particularly valuable for processing large music collections or for use in data preparation pipelines for other MIR tasks.

Sources: [paper.md:58-60](), [README.md:19]()

## Research Applications

Spleeter was created to facilitate various MIR research tasks by providing high-quality source separation as a preprocessing step.

```mermaid
flowchart TD
    Spleeter["Spleeter Source Separation"] --> VocalAnalysis["Vocal Analysis"]
    Spleeter --> Transcription["Music Transcription"]
    Spleeter --> Classification["Multi-label Classification"]
    Spleeter --> Other["Other MIR Tasks"]
    
    VocalAnalysis --> LyricsAlign["Audio/Lyrics Alignment"]
    VocalAnalysis --> LyricsTrans["Lyrics Transcription"]
    VocalAnalysis --> SingerID["Singer Identification"]
    VocalAnalysis --> MelodyExtract["Vocal Melody Extraction"]
    
    Transcription --> Chord["Chord Transcription"]
    Transcription --> Drums["Drums Transcription"]
    Transcription --> Bass["Bass Transcription"]
    Transcription --> Beat["Beat Tracking"]
    
    Classification --> Genre["Genre Classification"]
    Classification --> Mood["Mood Detection"]
    
    Other --> Cover["Cover Detection"]
    Other --> Remixing["Creative Remixing"]
    Other --> CustomEval["Custom Model Evaluation"]
```

Sources: [paper.md:36-42](), [README.md:10-17]()

### Potential Research Benefits

- **Data Scarcity Situations**: Isolated stems can help in scenarios with limited labeled data
- **Feature Engineering**: Specific features from isolated sources may improve performance in downstream tasks
- **Benchmarking**: Provides a common baseline for comparing new source separation models
- **Transfer Learning**: Pre-trained models can be fine-tuned for specific applications

Sources: [paper.md:38-40]()

## Research Context and Citation

Spleeter is part of a growing body of research on music source separation. The paper describing Spleeter was published in the Journal of Open Source Software (JOSS) in 2020.

### Citing Spleeter

If using Spleeter in research work, the authors request citation of:

```
@article{spleeter2020,
  doi = {10.21105/joss.02154},
  url = {https://doi.org/10.21105/joss.02154},
  year = {2020},
  publisher = {The Open Journal},
  volume = {5},
  number = {50},
  pages = {2154},
  author = {Romain Hennequin and Anis Khlif and Felix Voituret and Manuel Moussallam},
  title = {Spleeter: a fast and efficient music source separation tool with pre-trained models},
  journal = {Journal of Open Source Software},
  note = {Deezer Research}
}
```

Sources: [README.md:94-109]()

### Related Research

Spleeter builds upon several key papers in the field:
- U-Net architecture for singing voice separation (Jansson et al., 2017)
- Signal Separation Evaluation Campaign (SiSec) methodology
- The MUSDB18 dataset for music separation (Rafii et al., 2017)
- Deezer's previous work on singing voice separation and training data (Pretet et al., 2019)

Contemporaneous systems include:
- Open-Unmix (Stöter et al., 2019)
- Demucs (Défossez et al., 2019)

Sources: [paper.bib:3-145](), [paper.md:62-83]()

## Pre-trained Model Capabilities

Spleeter offers three different pre-trained models, each capable of separating music into a different number of stems:

| Model | Components | Notes |
|-------|------------|-------|
| 2 stems | Vocals, Accompaniment | Basic vocal isolation |
| 4 stems | Vocals, Drums, Bass, Other | Standard multi-instrument separation |
| 5 stems | Vocals, Drums, Bass, Piano, Other | First released model with piano separation |

The 2-stems and 4-stems models were rigorously evaluated on the musdb18 dataset and show state-of-the-art performance. The 5-stems model represents a novel contribution to the field, as it is the first published model capable of isolating the piano component.

Sources: [README.md:15-17](), [paper.md:46-51]()