# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive introduction to the ASVspoof 2021 Baseline Countermeasures (CM) & Evaluation Package. The repository contains tools, baseline systems, and evaluation methods for detecting spoofed and deepfake speech across three different tracks. For detailed information about specific baseline implementations, see [Baseline Countermeasures](#2), and for evaluation metrics and tools, see [Evaluation Package](#3).

## Purpose and Scope

The ASVspoof 2021 repository serves as the official codebase for the ASVspoof 2021 Challenge, providing:

1. Four baseline countermeasure systems for detecting spoofed and synthetic speech
2. Evaluation tools to measure the performance of countermeasure systems
3. Support for three distinct evaluation tracks: Logical Access (LA), Physical Access (PA), and Deepfake (DF)

This repository enables researchers to develop, test, and compare speech spoofing countermeasures using standardized metrics and protocols.

Sources: [README.md:1-9]()

## Repository Structure and Main Components

The repository consists of two primary components: the baseline countermeasures and the evaluation package. The following diagram illustrates the high-level structure:

```mermaid
graph TD
    subgraph "ASVspoof_2021_Repository"
        A["Baseline Countermeasures"] --> B["CQCC-GMM"]
        A --> C["LFCC-GMM"]
        A --> D["LFCC-LCNN"]
        A --> E["RawNet2"]
        
        F["Evaluation Package"] --> G["min t-DCF Calculator"]
        F --> H["EER Calculator"] 
        F --> I["Keys & Meta-labels"]
        F --> J["Interactive Notebook"]
        
        subgraph "Challenge_Tracks"
            K["LA (Logical Access)"]
            L["PA (Physical Access)"]
            M["DF (Deepfake)"]
        end
        
        B & C & D & E --- K & L & M
        K & L & M --- F
    end
```

Sources: [README.md:7-23]()

## Baseline Countermeasures

The repository provides four baseline countermeasure systems, each implementing different approaches to detecting spoofed and synthetic speech:

| Baseline | Features | Classifier | Implementation |
|----------|----------|------------|----------------|
| CQCC-GMM | Constant Q Cepstral Coefficients | Gaussian Mixture Model | Matlab & Python |
| LFCC-GMM | Linear Frequency Cepstral Coefficients | Gaussian Mixture Model | Matlab & Python |
| LFCC-LCNN | Linear Frequency Cepstral Coefficients | Light Convolutional Neural Network | PyTorch |
| RawNet2 | Raw waveform (end-to-end) | Deep Neural Network | PyTorch |

Each countermeasure produces scores that indicate the likelihood of an audio sample being genuine (higher scores) or spoofed (lower scores).

Sources: [README.md:7-14]()

## System Architecture and Workflow

The following diagram illustrates the system architecture and workflow for using the ASVspoof 2021 repository:

```mermaid
flowchart TD
    A["Audio Input"] --> B["Baseline CMs"]
    
    subgraph "Baseline_Countermeasures"
        B --> C["CQCC-GMM"]
        B --> D["LFCC-GMM"]
        B --> E["LFCC-LCNN"]
        B --> F["RawNet2"]
    end
    
    C & D & E & F --> G["CM Scores"]
    
    G --> H["Evaluation Package"]
    I["Keys & Meta-labels"] --> H
    J["Optional ASV Scores"] -.-> H
    
    subgraph "Evaluation_Package"
        H --> K["min t-DCF Calculation"]
        H --> L["EER Calculation"]
    end
    
    K --> M["Performance Metrics"]
    L --> M
    
    subgraph "Tracks"
        N["LA"] 
        O["PA"]
        P["DF"]
    end
    
    N & O & P --- B
    N & O & P --- H
```

The workflow typically involves:
1. Processing audio through one or more baseline countermeasures
2. Generating CM scores that indicate genuine vs. spoofed probability
3. Evaluating performance using the evaluation package tools
4. Analyzing results across different tracks and scenarios

Sources: [README.md:7-23]()

## Evaluation Tools

The repository includes comprehensive evaluation tools to assess countermeasure performance:

```mermaid
graph TD
    A["Evaluation Package"] --> B["Keys & Meta-labels"]
    A --> C["Evaluation Scripts"]
    A --> D["Interactive Notebook"]
    
    B --> E["LA Track Keys"]
    B --> F["PA Track Keys"] 
    B --> G["DF Track Keys"]
    
    C --> H["min t-DCF Calculator"]
    C --> I["EER Calculator"]
    
    J["CM Score File"] --> H & I
    K["Optional ASV Score File"] -.-> H
    
    H & I --> L["Performance Metrics"]
    
    D --> M["ASVspoof2021_eval_notebook.ipynb"]
```

The evaluation package enables researchers to:
1. Download and use the full set of keys and meta-labels for all tracks
2. Compute both pooled and decomposed min t-DCF and EER metrics
3. Interactively evaluate countermeasure performance through a Jupyter notebook

Sources: [README.md:16-33]()

## Challenge Tracks

The ASVspoof 2021 Challenge includes three distinct tracks, each targeting different spoofing and deepfake scenarios:

| Track | Full Name | Focus | 
|-------|-----------|-------|
| LA | Logical Access | Text-to-speech and voice conversion spoofing attacks |
| PA | Physical Access | Replay attacks in physical environments |
| DF | Deepfake | Synthetic speech generated using deep learning |

Each track comes with specific datasets, protocols, and evaluation criteria. For detailed information about each track, see [ASVspoof Challenge Tracks](#5).

Sources: [README.md:9]()

## References

The repository includes comprehensive documentation and references to published papers about the ASVspoof 2021 Challenge:

1. ASVspoof 2021 summary paper on arXiv
2. ASVspoof 2021 evaluation plan
3. ASVspoof 2021 workshop summary paper
4. Paper on t-DCF (tandem detection cost function) metrics

These references provide the theoretical foundation and detailed explanation of the challenge, evaluation metrics, and baseline systems.

Sources: [README.md:35-103]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval-package/README.md](eval-package/README.md)
- [eval-package/download.sh](eval-package/download.sh)

</details>



This document explains the organization of files and directories within the ASVspoof 2021 challenge repository, and how different components relate to each other. For information about the evaluation metrics used in the repository, see [Evaluation Metrics](#3.1).

## High-Level Organization

The ASVspoof 2021 repository is organized around two main components: baseline countermeasures (CMs) and an evaluation package. These components support three tracks: Logical Access (LA), Physical Access (PA), and Deepfake (DF).

### Repository Components Diagram

```mermaid
graph TD
    A["ASVspoof 2021 Repository"] --> B["Baseline Countermeasures"]
    A --> C["Evaluation Package"]
    
    B --> D["RawNet2<br>(End-to-End DNN)"]
    B --> E["LFCC-LCNN<br>(Feature + DNN)"]
    B --> F["CQCC-GMM<br>(Feature + GMM)"]
    B --> G["LFCC-GMM<br>(Feature + GMM)"]
    
    C --> H["min t-DCF Calculation"]
    C --> I["EER Calculation"]
    C --> J["Keys & Meta-labels"]
    C --> K["Jupyter Notebook Interface"]
    
    subgraph "Tracks"
        L["LA - Logical Access"]
        M["PA - Physical Access"]
        N["DF - Deepfake"]
    end
    
    B --- L & M & N
    C --- L & M & N
```

Sources: [README.md:7-14](), [README.md:16-21]()

## Track-Specific Directory Structure

Each track (LA, PA, and DF) follows a similar directory structure containing implementations of the baseline countermeasures. The evaluation package is a separate component with tools common to all tracks.

### Directory Structure Diagram

```mermaid
graph TD
    A["Repository Root"] --> B["LA<br>(Logical Access Track)"]
    A --> C["PA<br>(Physical Access Track)"]
    A --> D["DF<br>(Deepfake Track)"]
    A --> E["eval-package<br>(Evaluation Tools)"]
    
    B --> B1["Baseline Implementations"]
    B1 --> B1a["CQCC-GMM"]
    B1 --> B1b["LFCC-GMM"]
    B1 --> B1c["LFCC-LCNN"]
    B1 --> B1d["RawNet2"]
    
    B --> B2["Scripts"]
    B2 --> B2a["00_download.sh"]
    B2 --> B2b["01_wrapper_eval.sh"]
    B2 --> B2c["02_eval_alternative.sh"]
    
    C --> C1["Similar structure to LA"]
    D --> D1["Similar structure to LA"]
    
    E --> E1["download.sh"]
    E --> E2["main.py"]
    E --> E3["config.py"]
    E --> E4["ASVspoof2021_eval_notebook.ipynb"]
```

Sources: [README.md:7-14]()

## Evaluation Package Structure

The evaluation package contains scripts and tools for downloading keys and meta-labels, computing performance metrics, and visualizing results.

### Evaluation Package Components

| Component | Description |
|-----------|-------------|
| `download.sh` | Script to download keys and meta-labels |
| `main.py` | Main script to compute min t-DCF and EER metrics |
| `config.py` | Configuration parameters for different tracks |
| `ASVspoof2021_eval_notebook.ipynb` | Interactive Jupyter notebook for evaluation |

Sources: [eval-package/README.md:37-115](), [eval-package/download.sh:1-76]()

## Keys and Meta-labels Structure

After downloading using the provided scripts, the keys and meta-labels are organized in a specific directory structure:

```mermaid
graph TD
    A["keys/"] --> B["LA/"]
    A --> C["PA/"]
    A --> D["DF/"]
    
    B --> B1["CM/"]
    B --> B2["ASV/"]
    
    B1 --> B1a["trial_metadata.txt"]
    B1 --> B1b["LFCC-GMM/"]
    B1 --> B1c["CQCC-GMM/"]
    B1 --> B1d["LFCC-LCNN/"]
    B1 --> B1e["RawNet2/"]
    
    B1b & B1c & B1d & B1e --> B1f["score.txt"]
    
    B2 --> B2a["trial_metadata.txt"]
    B2 --> B2b["ASVtorch_kaldi/"]
    B2b --> B2c["score.txt"]
    
    C --> C1["Similar structure to LA"]
    D --> D1["Similar structure to LA"]
```

Sources: [eval-package/README.md:56-72]()

## Evaluation Pipeline

The evaluation pipeline takes CM scores, optional ASV scores, and keys/meta-labels as input. It calculates both pooled and decomposed metrics (min t-DCF and EER) across different experimental conditions.

### Evaluation Pipeline Diagram

```mermaid
graph TD
    A["User System"] --> B["CM Score File<br>(score.txt)"]
    A --> C["Optional: ASV Score File"]
    
    B & C & D --> E["main.py<br>(Evaluation Entry Point)"]
    D["Downloaded Keys &<br>Meta-labels"] --> E
    
    E --> F["compute_decomposed_mintdcf_eer"]
    E --> G["compute_tDCF_C012"]
    G --> F
    
    F --> H["Results:<br>min t-DCF & EER"]
    
    subgraph "Track Configuration Files"
        I["ConfigLA"]
        J["ConfigPA"]
        K["ConfigDF"]
    end
    
    I & J & K --> E
```

Sources: [eval-package/README.md:80-114]()

## Workflow for Using the Repository

The standard workflow for using the ASVspoof 2021 repository involves the following steps:

```mermaid
flowchart TD
    A["Step 1:<br>Download Components"] --> B["run download.sh<br>in eval-package/"]
    B --> C["Keys and<br>Meta-labels"]
    
    D["Step 2:<br>Evaluate Models"] --> E["run main.py<br>with CM scores"]
    C --> E
    E --> F["Evaluation Results<br>(min t-DCF & EER)"]
    
    G["Step 3 (Optional):<br>Train New Models"] --> H["Use baseline CMs<br>as reference"]
    H --> I["Generate new<br>score file"]
    I --> E
    
    J["Step 4:<br>Compare Results"] --> K["Compare with<br>baseline scores"]
    F --> J
```

Sources: [eval-package/README.md:37-114]()

## File Download Process

The repository uses a standardized process for downloading necessary files, which is implemented in the `download.sh` script:

```mermaid
sequenceDiagram
    participant User
    participant Script as "download.sh"
    participant Server as "ASVspoof.org"
    
    User->>Script: Execute script
    loop For each track (LA, PA, DF)
        Script->>Server: Request key & meta-label package
        Server-->>Script: Download .tar.gz file
        Script->>Script: Verify MD5 checksum
        Script->>Script: Extract files to keys/ directory
    end
    Script-->>User: Keys & meta-labels ready
```

Sources: [eval-package/download.sh:1-75](), [eval-package/README.md:15-24]()

## Meta-Label Format

Each track uses a specific format for meta-labels in the `trial_metadata.txt` files. These meta-labels provide detailed information about each trial:

### LA Track Meta-Labels

| Field | Example | Description |
|-------|---------|-------------|
| Speaker ID | `LA_0009` | ID of the speaker |
| Trial ID | `LA_E_9332881` | Unique trial identifier |
| Codec | `alaw` | Codec used (none, alaw, pstn, etc.) |
| Transmission | `ita_tx` | Transmission condition |
| Attack ID | `A07` | Spoofing attack identifier |
| Key | `spoof` | Trial type (bonafide or spoof) |
| Trimming | `notrim` | Speech frame trimming status |
| Subset | `eval` | Dataset subset (eval, progress, hidden) |

### PA Track Meta-Labels

PA meta-labels include environment factors, attacker factors, and additional information about the trial.

### DF Track Meta-Labels

DF meta-labels include codec information, data source, attack type, and vocoder type.

Sources: [eval-package/README.md:136-266]()

## Summary

The ASVspoof 2021 repository is structured to facilitate research and development of countermeasures against spoofed and deepfake speech. The repository provides:

1. Four baseline countermeasure implementations (RawNet2, LFCC-LCNN, CQCC-GMM, LFCC-GMM) across three tracks
2. A comprehensive evaluation package with tools for performance assessment
3. Standardized workflows for downloading data, evaluating models, and analyzing results

This structure supports the goal of the ASVspoof challenge: to develop and evaluate robust countermeasures against various forms of speech spoofing attacks.

Sources: [README.md:1-108](), [eval-package/README.md:1-268]()

---

# Page: Baseline Countermeasures

# Baseline Countermeasures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This document provides an overview of the four baseline countermeasures (CMs) included in the ASVspoof 2021 repository. These CMs serve as reference systems designed to detect spoofed and deepfake speech across three different tracks: Logical Access (LA), Physical Access (PA), and Deepfake (DF). For detailed information about specific countermeasures, please refer to their respective pages: [RawNet2 Baseline](#2.1), [LFCC-LCNN Baseline](#2.2), and [GMM-based Baselines](#2.3).

## Overview of Baseline Countermeasures

The ASVspoof 2021 repository includes four distinct baseline countermeasures:

| Baseline | Feature Extraction | Classifier | Implementation |
|----------|-------------------|------------|----------------|
| CQCC-GMM | Constant Q-Cepstral Coefficients | Gaussian Mixture Model | Matlab & Python |
| LFCC-GMM | Linear Frequency Cepstral Coefficients | Gaussian Mixture Model | Matlab & Python |
| LFCC-LCNN | Linear Frequency Cepstral Coefficients | Light Convolutional Neural Network | PyTorch |
| RawNet2 | End-to-End (Raw Audio) | Deep Neural Network | PyTorch |

These baselines represent different approaches to spoofing detection, ranging from traditional signal processing methods to modern deep learning techniques. All four baselines are available for all three tracks (LA, PA, and DF), providing a comprehensive foundation for anti-spoofing research.

Sources: [README.md:7-14]()

## Countermeasure Architecture and Processing Flow

### Processing Flow Diagram

The following diagram illustrates how the different baseline countermeasures process audio to determine whether it's bonafide or spoofed:

```mermaid
flowchart LR
    subgraph "Input"
        audioInput["Audio Input"]
    end
    
    subgraph "Feature Extraction"
        cqccExtract["CQCC_Extractor"]
        lfccExtract["LFCC_Extractor"]
    end
    
    subgraph "Classifiers"
        gmmCQCC["GMM_Bonafide/Spoof"]
        gmmLFCC["GMM_Bonafide/Spoof"]
        lcnnClass["LCNN_Classifier"]
        rawnet2["RawNet2_End2End"]
    end
    
    subgraph "Scoring"
        scoreCQCCGMM["CQCC-GMM_Score"]
        scoreLFCCGMM["LFCC-GMM_Score"]
        scoreLFCCLCNN["LFCC-LCNN_Score"]
        scoreRawNet2["RawNet2_Score"]
        
        cmDecision["CM_Decision: Bonafide/Spoof"]
    end
    
    audioInput --> cqccExtract
    audioInput --> lfccExtract
    audioInput --> rawnet2
    
    cqccExtract --> gmmCQCC
    lfccExtract --> gmmLFCC
    lfccExtract --> lcnnClass
    
    gmmCQCC --> scoreCQCCGMM
    gmmLFCC --> scoreLFCCGMM
    lcnnClass --> scoreLFCCLCNN
    rawnet2 --> scoreRawNet2
    
    scoreCQCCGMM --> cmDecision
    scoreLFCCGMM --> cmDecision
    scoreLFCCLCNN --> cmDecision
    scoreRawNet2 --> cmDecision
```

Sources: [README.md:7-14]()

## Countermeasure Approaches

The baseline countermeasures can be categorized into two main approaches:

1. **Traditional Feature-Based Approaches** (CQCC-GMM, LFCC-GMM, LFCC-LCNN):
   - First extract acoustic features from the audio signal
   - Then apply a classifier to determine if the speech is bonafide or spoofed

2. **End-to-End Approach** (RawNet2):
   - Processes raw audio directly without explicit feature extraction
   - Uses deep neural networks to learn relevant features automatically

### GMM-based Countermeasures

Both CQCC-GMM and LFCC-GMM use Gaussian Mixture Models as classifiers:

- **CQCC-GMM**: Extracts Constant Q-Cepstral Coefficients (CQCC) features, which provide variable time-frequency resolution that better matches human auditory perception
  
- **LFCC-GMM**: Extracts Linear Frequency Cepstral Coefficients (LFCC) features, which use a linear frequency scale providing uniform resolution across the spectrum

The GMM-based approach typically involves:
- Training separate GMMs for bonafide and spoofed speech
- During testing, computing log-likelihood ratios to make the final decision

### Neural Network-based Countermeasures

- **LFCC-LCNN**: Uses LFCC features as input to a Light Convolutional Neural Network (LCNN)
  
- **RawNet2**: An end-to-end approach that operates directly on raw audio waveforms without explicit feature extraction

The neural network approaches are implemented using PyTorch, a popular deep learning framework.

Sources: [README.md:7-14]()

## Repository Organization

The following diagram illustrates how the countermeasures are organized within the repository structure:

```mermaid
flowchart TD
    subgraph "ASVspoof2021_Repository"
        LA["LA_Track"]
        PA["PA_Track"]
        DF["DF_Track"]
        evalPkg["eval-package"]
    end
    
    subgraph "Baselines_Per_Track"
        cqccGMM["CQCC-GMM"]
        lfccGMM["LFCC-GMM"]
        lfccLCNN["LFCC-LCNN"]
        rawNet2["RawNet2"]
    end
    
    subgraph "Evaluation_Tools"
        keyMeta["Keys_and_Meta-labels"]
        minTDCF["min_t-DCF_Calculator"]
        eerCalc["EER_Calculator"]
        notebook["Jupyter_Notebook"]
    end
    
    LA --> cqccGMM & lfccGMM & lfccLCNN & rawNet2
    PA --> cqccGMM & lfccGMM & lfccLCNN & rawNet2
    DF --> cqccGMM & lfccGMM & lfccLCNN & rawNet2
    
    evalPkg --> keyMeta & minTDCF & eerCalc & notebook
```

Each track (LA, PA, DF) contains implementations of all four baseline countermeasures. The `eval-package` contains tools for evaluating the performance of these countermeasures.

Sources: [README.md:7-23]()

## Usage Workflow

The typical workflow for using the baseline countermeasures involves:

```mermaid
flowchart TD
    subgraph "Step1_Download"
        download["00_download.sh"]
        models["Pre-trained_Models"]
        toyData["Toy_Dataset"]
    end
    
    subgraph "Step2_Evaluate"
        wrapperEval["01_wrapper_eval.sh"]
        evalAlt["02_eval_alternative.sh"]
        mainConfig["main.py_&_config.py"]
        logScores["Log_Files_&_Scores"]
    end
    
    subgraph "Step3_Train_Optional"
        toyExample["02_toy_example.sh"]
        train["00_train.sh"]
    end
    
    subgraph "Step4_Assessment"
        evalAPI["evaluation_API"]
        results["min_t-DCF_&_EER_Results"]
    end
    
    download --> models & toyData
    
    wrapperEval --> evalAlt
    evalAlt --> mainConfig
    mainConfig --> logScores
    
    toyExample --> train
    train --> mainConfig
    
    logScores --> evalAPI
    evalAPI --> results
```

1. **Download Components**: Use `00_download.sh` to obtain pre-trained models and toy datasets
2. **Evaluate Models**: Use `01_wrapper_eval.sh` for model evaluation
3. **Train New Models (Optional)**: Use `02_toy_example.sh` if you want to train your own models
4. **Assess Performance**: Use the evaluation API to calculate min t-DCF and EER metrics

Sources: [README.md:16-23]()

## Integration with ASV Systems

The countermeasures are designed to work alongside Automatic Speaker Verification (ASV) systems in a tandem configuration:

```mermaid
flowchart TD
    subgraph "Input"
        speechInput["Speech_Input"]
    end
    
    subgraph "Systems"
        asvSystem["ASV_System"]
        cmSystem["Countermeasure_System"]
    end
    
    subgraph "Scores"
        asvScore["ASV_Score"]
        cmScore["CM_Score"]
    end
    
    subgraph "Decision"
        tandemSystem["Tandem_System"]
        decision["Accept/Reject_Decision"]
    end
    
    speechInput --> asvSystem & cmSystem
    asvSystem --> asvScore
    cmSystem --> cmScore
    asvScore & cmScore --> tandemSystem
    tandemSystem --> decision
```

1. The ASV system produces a score indicating whether the speaker identity is verified
2. The countermeasure system produces a score indicating whether the speech is bonafide
3. The tandem system combines these scores to make a final decision

This tandem configuration is reflected in the min t-DCF metric, which evaluates the performance of the combined ASV and CM systems.

## Performance Evaluation

The performance of the baseline countermeasures is evaluated using two main metrics:

1. **Equal Error Rate (EER)**: Measures the performance of the countermeasure alone
2. **Minimum tandem Detection Cost Function (min t-DCF)**: Measures the performance of the countermeasure working in tandem with an ASV system

For detailed information about these metrics and the evaluation process, please refer to the [Evaluation Package](#3) and [Evaluation Metrics](#3.1) pages.

Sources: [README.md:16-23]()

## Summary

The ASVspoof 2021 repository provides four baseline countermeasures that represent different approaches to detecting spoofed and deepfake speech:

- **Traditional signal processing + statistical modeling**: CQCC-GMM and LFCC-GMM
- **Feature extraction + deep learning**: LFCC-LCNN
- **End-to-end deep learning**: RawNet2

These baselines are available for all three tracks (LA, PA, DF), providing a comprehensive foundation for anti-spoofing research. They serve as reference systems for the challenge participants and provide a starting point for developing more advanced countermeasures.

Sources: [README.md:7-14]()

---

# Page: RawNet2 Baseline

# RawNet2 Baseline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DF/Baseline-RawNet2/README.md](DF/Baseline-RawNet2/README.md)
- [LA/Baseline-RawNet2/README.md](LA/Baseline-RawNet2/README.md)
- [PA/Baseline-RawNet2/README.md](PA/Baseline-RawNet2/README.md)

</details>



## Purpose and Scope

This document provides detailed information about the RawNet2 baseline countermeasure (CM) implemented in the ASVspoof 2021 challenge. RawNet2 is an end-to-end neural network model that operates directly on raw audio waveforms without requiring explicit feature extraction. Unlike other baselines that process acoustic features like LFCCs or CQCCs (see [GMM-based Baselines](#2.3) and [LFCC-LCNN Baseline](#2.2)), RawNet2 learns to extract relevant representations directly from the raw signal, making it a fundamentally different approach to anti-spoofing.

## System Overview

RawNet2 represents a significant advancement in audio spoofing detection by eliminating the need for hand-crafted features. The system processes raw waveform data and learns to discriminate between genuine and spoofed speech through a deep neural network architecture.

```mermaid
flowchart LR
    A["Raw Audio Waveform"] --> B["SincConv Layer"]
    B --> C["ResBlocks"]
    C --> D["Gated Recurrent Unit (GRU)"]
    D --> E["Fully Connected Layers"]
    E --> F["Output (Bonafide/Spoof Score)"]
```

Sources: [DF/Baseline-RawNet2/README.md:6-7](), [LA/Baseline-RawNet2/README.md:6-7](), [PA/Baseline-RawNet2/README.md:6-7]()

## Architectural Details

RawNet2 employs a specialized architecture designed for processing raw waveform data directly. The model consists of several key components working together to detect spoofed audio.

```mermaid
flowchart TD
    A["Raw Audio Input"] --> B["SincConv Layer\n(Parameterized Bandpass Filters)"]
    B --> C["Pre-activation ResBlocks\n(with LeakyReLU)"]
    C --> D["Max Feature Map\n(Channel Attention)"]
    D --> E["Self-attentive Pooling\n(Temporal Attention)"]
    E --> F["GRU Layer\n(Temporal Context)"]
    F --> G["Fully Connected Layers"]
    G --> H["Output Layer\n(Binary Classification)"]
    
    subgraph "Feature Learning"
        B
        C
        D
    end
    
    subgraph "Temporal Modeling"
        E
        F
    end
    
    subgraph "Classification"
        G
        H
    end
```

Sources: [DF/Baseline-RawNet2/README.md:6-7](), [LA/Baseline-RawNet2/README.md:6-7](), [PA/Baseline-RawNet2/README.md:6-7]()

### Key Components

1. **SincConv Layer**: The first layer consists of parameterized sinc functions that model bandpass filters. These filters follow a Mel-scale distribution to focus on perceptually relevant frequency bands.

2. **Residual Blocks**: A series of pre-activation residual blocks with LeakyReLU activations process the filtered outputs.

3. **Attention Mechanisms**: Both channel attention (Max Feature Map) and temporal attention (self-attentive pooling) are used to focus on discriminative features.

4. **GRU Layer**: A Gated Recurrent Unit captures temporal relationships in the data.

5. **Classification Layer**: Fully connected layers that produce the final bonafide/spoof classification score.

## Implementation Details

RawNet2 is implemented for all three tracks of the ASVspoof 2021 challenge: Logical Access (LA), Physical Access (PA), and Deepfake (DF). The implementation is consistent across tracks, using PyTorch as the deep learning framework.

### Dependencies and Environment

RawNet2 requires the following environment setup:

- Python 3.6.10
- PyTorch 1.4.0
- Additional dependencies specified in requirements.txt

### Training Data

All RawNet2 models, regardless of the track, are trained on the Logical Access (LA) train partition of the ASVspoof 2019 dataset. This demonstrates the model's generalization capabilities across different spoofing scenarios.

## Usage Instructions

### Installation

```
$ git clone https://github.com/asvspoof-challenge/2021.git
$ cd 2021/[TRACK]/Baseline-RawNet2/
$ conda create --name rawnet_anti_spoofing python=3.6.10
$ conda activate rawnet_anti_spoofing
$ conda install pytorch=1.4.0 -c pytorch
$ pip install -r requirements.txt
```

Replace `[TRACK]` with LA, PA, or DF depending on which track you're working with.

Sources: [DF/Baseline-RawNet2/README.md:9-18](), [LA/Baseline-RawNet2/README.md:9-18](), [PA/Baseline-RawNet2/README.md:9-18]()

### Training

To train a RawNet2 model, use the following command:

```
python main.py --track=DF --loss=CCE --lr=0.0001 --batch_size=32
```

Training parameters:
- `--track`: Specifies the challenge track (LA, PA, or DF)
- `--loss`: Loss function (CCE = Categorical Cross-Entropy)
- `--lr`: Learning rate
- `--batch_size`: Batch size for training

Sources: [DF/Baseline-RawNet2/README.md:25-29](), [LA/Baseline-RawNet2/README.md:25-29](), [PA/Baseline-RawNet2/README.md:25-29]()

### Testing

#### Evaluation Set

To test a trained model on the evaluation set:

```
python main.py --track=DF --loss=CCE --is_eval --eval --model_path='/path/to/your/your_best_model.pth' --eval_output='eval_CM_scores.txt'
```

#### Using Pre-trained Models

Pre-trained models that follow a Mel-scale distribution of the sinc filters at the input layer are provided:

```
python main.py --track=DF --loss=CCE --is_eval --eval --model_path='/path/to/your/pre_trained_DF_model.pth' --eval_output='pre_trained_eval_CM_scores.txt'
```

#### Development Set

To test on the development set of ASVspoof 2019:

```
python main.py --track=DF --loss=CCE --eval --model_path='/path/to/your/best_model.pth' --eval_output='dev_CM_scores.txt'
```

Sources: [DF/Baseline-RawNet2/README.md:31-48](), [LA/Baseline-RawNet2/README.md:31-48](), [PA/Baseline-RawNet2/README.md:31-48]()

## Integration with Evaluation Pipeline

RawNet2 integrates with the ASVspoof 2021 evaluation pipeline. The model outputs a CM score file that can be processed by the evaluation API to calculate performance metrics.

```mermaid
flowchart LR
    A["RawNet2 Model"] --> B["CM Score File\n(.txt format)"]
    B --> C["Evaluation API"]
    D["Keys & Meta-labels"] --> C
    C --> E["Performance Metrics\n(EER, min t-DCF)"]
    
    subgraph "Model Evaluation"
        A
        B
    end
    
    subgraph "Performance Analysis"
        C
        D
        E
    end
```

For detailed information about evaluating the model's performance using the standard metrics, see [Evaluation Metrics](#3.1).

## Research Background

RawNet2 for anti-spoofing was developed by Tak et al. and presented at ICASSP 2021 in the paper "End-to-End anti-spoofing with RawNet2". The approach builds on the original RawNet2 architecture (designed for speaker verification) by adapting it for the task of spoofing detection.

## Technical Reference

### Model Parameters and Architecture Details

The RawNet2 model follows this general architecture:

| Layer Type | Output Shape | Parameters |
|------------|--------------|------------|
| SincConv   | Batch × F × T | F filters with learned center frequencies and bandwidths |
| ResBlocks  | Batch × C × T' | Multiple residual blocks with increasing channel dimensions |
| Attention  | Batch × C | Self-attentive pooling over the temporal dimension |
| GRU        | Batch × H | Bidirectional GRU with hidden size H |
| FC Layers  | Batch × 2 | Final classification layers for bonafide/spoof |

F = number of filters, T = time steps, C = channel dimensions, H = hidden size

Sources: [DF/Baseline-RawNet2/README.md:6-7](), [LA/Baseline-RawNet2/README.md:6-7](), [PA/Baseline-RawNet2/README.md:6-7]()

## Citation

If using RawNet2 in research, please cite:

```
@INPROCEEDINGS{9414234,
  author={Tak, Hemlata and Patino, Jose and Todisco, Massimiliano and Nautsch, Andreas and Evans, Nicholas and Larcher, Anthony},
  booktitle={IEEE International Conference on Acoustics, Speech and Signal Processing (ICASSP)}, 
  title={End-to-End anti-spoofing with RawNet2}, 
  year={2021},
  pages={6369-6373}
}
```

Sources: [DF/Baseline-RawNet2/README.md:52-64](), [LA/Baseline-RawNet2/README.md:52-64](), [PA/Baseline-RawNet2/README.md:52-64]()

---

# Page: LFCC-LCNN Baseline

# LFCC-LCNN Baseline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DF/Baseline-LFCC-LCNN/project/00_download.sh](DF/Baseline-LFCC-LCNN/project/00_download.sh)
- [DF/Baseline-LFCC-LCNN/project/README](DF/Baseline-LFCC-LCNN/project/README)
- [LA/Baseline-LFCC-LCNN/README.md](LA/Baseline-LFCC-LCNN/README.md)
- [LA/Baseline-LFCC-LCNN/project/00_download.sh](LA/Baseline-LFCC-LCNN/project/00_download.sh)
- [PA/Baseline-LFCC-LCNN/project/00_download.sh](PA/Baseline-LFCC-LCNN/project/00_download.sh)
- [PA/Baseline-LFCC-LCNN/project/README](PA/Baseline-LFCC-LCNN/project/README)

</details>



## Purpose

This document describes the LFCC-LCNN (Linear Frequency Cepstral Coefficients - Light Convolutional Neural Network) baseline countermeasure for the ASVspoof 2021 Challenge. The LFCC-LCNN baseline is one of the four official baseline countermeasures provided in the repository, alongside RawNet2 (see [RawNet2 Baseline](#2.1)), CQCC-GMM and LFCC-GMM (see [GMM-based Baselines](#2.3)). The LFCC-LCNN model is implemented for all three tracks of the ASVspoof 2021 Challenge: Logical Access (LA), Physical Access (PA), and Deepfake (DF).

Sources: [LA/Baseline-LFCC-LCNN/README.md:1-7](), [DF/Baseline-LFCC-LCNN/project/README:1-8]()

## Architecture Overview

### LFCC-LCNN Approach

The LFCC-LCNN baseline uses a two-stage approach for spoofed/deepfake speech detection:

1. **Feature Extraction**: Linear Frequency Cepstral Coefficients (LFCC) as front-end acoustic features
2. **Classification**: Light Convolutional Neural Network (LCNN) as back-end classifier

This model combines traditional acoustic feature extraction with deep learning classification to detect artificially generated or manipulated speech.

### System Architecture Diagram

```mermaid
flowchart TD
    subgraph "LFCC-LCNN_System"
        A["Audio Input"] --> B["LFCC Feature Extraction"]
        B --> C["LCNN Classifier"]
        C --> D["Score Output"]
    end
    
    subgraph "Feature_Extraction_Details"
        B1["Window & Frame"]
        B2["Linear Filter Bank (max freq: 4kHz)"]
        B3["Log Operation"]
        B4["DCT"]
        
        B1 --> B2 --> B3 --> B4
    end
    
    subgraph "LCNN_Architecture"
        C1["Input Layer"]
        C2["Max-Feature-Map Layers"]
        C3["Max Pooling Layers"]
        C4["Fully Connected Layers"]
        
        C1 --> C2 --> C3 --> C4
    end
    
    B --- B1
    C --- C1
    
    D --> E["Output Score (higher = more likely bona fide)"]
```

Sources: [LA/Baseline-LFCC-LCNN/README.md:110-114](), [DF/Baseline-LFCC-LCNN/project/README:111-114]()

## Implementation Details

### Repository Organization

The LFCC-LCNN baseline is organized with parallel implementations for each of the three ASVspoof 2021 tracks.

```mermaid
flowchart LR
    subgraph "Repository_Structure"
        A["ASVspoof 2021 Repository"]
        A --> LA["LA/Baseline-LFCC-LCNN"]
        A --> PA["PA/Baseline-LFCC-LCNN"]
        A --> DF["DF/Baseline-LFCC-LCNN"]
        
        subgraph "Track_Implementation"
            LA1["project/baseline_LA"]
            PA1["project/baseline_PA"]
            DF1["project/baseline_DF"]
        end
        
        LA --> LA1
        PA --> PA1
        DF --> DF1
        
        subgraph "Common_Components"
            CC1["main.py - Main function"]
            CC2["model.py - Model definition"]
            CC3["config.py - Configuration"]
            CC4["__pretrained/trained_network.pt"]
            CC5["00_train.sh - Training script"]
            CC6["01_eval.sh - Evaluation script"]
            CC7["02_eval_alternative.sh - Wrapper script"]
        end
        
        LA1 & PA1 & DF1 --- CC1 & CC2 & CC3 & CC4 & CC5 & CC6 & CC7
    end
```

Sources: [DF/Baseline-LFCC-LCNN/project/README:5-8](), [LA/Baseline-LFCC-LCNN/README.md:98-114]()

### Code Organization

The code is organized to separate the training/inference process, model definition, and data configuration:

| Directory/File | Function |
|---------------|----------|
| `./core_scripts` | Scripts to manage training, data I/O, etc. |
| `./core_modules` | Pytorch modules |
| `./sandbox` | New functions and modules to be tested |
| `./project` | Project directories (one folder per model per dataset) |
| `./project/*/main.py` | Script to load data and run training/inference |
| `./project/*/model.py` | Model definition using PyTorch |
| `./project/*/config.py` | Configurations for training/validation/test data |

Sources: [LA/Baseline-LFCC-LCNN/README.md:98-114]()

## Pre-trained Models

The repository provides pre-trained LFCC-LCNN models for all three tracks:

- **LA & DF tracks**: Models trained using ASVspoof2019 LA training set
- **PA track**: Model trained using ASVspoof2019 PA training set

These pre-trained models can be downloaded via the provided download script.

Sources: [LA/Baseline-LFCC-LCNN/project/00_download.sh:10-68](), [DF/Baseline-LFCC-LCNN/project/README:37-38]()

## Technical Specifications

### Feature Extraction (LFCC)

The LFCC front-end uses a specific configuration:
- Linear filter bank with maximum frequency set to 4kHz (instead of 8kHz as mentioned in the referenced paper)

The LFCC feature extraction process follows these steps:
1. Windowing and framing the input audio
2. Applying a linear filter bank (maximum frequency: 4kHz)
3. Log operation
4. Discrete Cosine Transform (DCT)

Sources: [DF/Baseline-LFCC-LCNN/project/README:111-114]()

### Classification (LCNN)

The LCNN classifier is a light convolutional neural network architecture that uses:
- Max-Feature-Map layers for feature selection
- Max pooling layers for dimensionality reduction
- Fully connected layers for classification

The detailed architecture is described in the paper referenced in the README: https://arxiv.org/abs/2103.11326

## Usage Instructions

### Environment Setup

The LFCC-LCNN baseline requires:
- Linux with GPU support
- Conda
- Python 3 (tested on Python 3.8)
- PyTorch 1.6+ (tested on PyTorch 1.6)
- numpy (tested on 1.18.1)
- scipy (tested on 1.4.1)
- torchaudio (tested on 0.6.0)
- librosa (0.8.0) with numba (0.48.0)

A Conda environment can be set up using the provided `env.yml` file:

```bash
# Create environment
conda env create -f env.yml

# Load environment
conda activate pytorch-asvspoof2021
```

Sources: [LA/Baseline-LFCC-LCNN/README.md:5-26]()

### Evaluation Workflow

```mermaid
flowchart TD
    subgraph "Evaluation_Process"
        A["Download pre-trained model"] --> B["00_download.sh"]
        B --> C["Evaluate trials"] --> D["01_wrapper_eval.sh"]
        
        D --> E["Output: log_eval_score.txt"]
        E --> F["Score Format: 'Filename score'"]
        F --> G["Higher score = more likely bona fide"]
    end
```

To evaluate trials using the pre-trained model:

1. Download the pre-trained models and toy dataset:
   ```bash
   cd project
   bash 00_download.sh
   ```

2. Run the evaluation script:
   ```bash
   bash 01_wrapper_eval.sh
   ```

This script provides a convenient way to evaluate trials in one folder. You only need to specify:
- Path to the folder containing the trials
- Name for the trial set (any string)
- Path to the trained model

Sources: [LA/Baseline-LFCC-LCNN/README.md:32-38](), [DF/Baseline-LFCC-LCNN/project/README:14-19]()

### Training Workflow

```mermaid
flowchart TD
    subgraph "Training_Process"
        A["Download data"] --> B["00_download.sh"]
        B --> C["Run training script"] --> D["02_toy_example.sh"]
        D --> E["00_train.sh"]
        
        E --> F["Output: trained_network.pt"]
        E --> G["Output: log_train.txt"]
        E --> H["Output: log_err.txt"]
    end
```

To train a new model:

1. Download the toy dataset (or prepare your own dataset):
   ```bash
   cd project
   bash 00_download.sh
   ```

2. Run the training script:
   ```bash
   bash 02_toy_example.sh
   ```

This script demonstrates how to train and evaluate a model. If using other datasets, the dataset directory and related configuration files must be prepared in advance.

Sources: [LA/Baseline-LFCC-LCNN/README.md:40-47](), [DF/Baseline-LFCC-LCNN/project/README:21-29]()

### Output Scores

The evaluation produces scores in `log_eval_score.txt` with the format:
```
File_name score
LA_E_1066571 19.160793
```

The score is a scalar indicating how likely the trial is to be bona fide (human voice). A higher score means the audio is more likely to be bona fide.

The code assumes target labels of:
- 0 for spoof (artificial) audio
- 1 for bona fide (human) audio

Sources: [DF/Baseline-LFCC-LCNN/project/README:94-103]()

## Performance Considerations

- For systems with limited GPU memory, reduce the `--batch-size` parameter in the training script (`*/00_train.sh`)
- On an Nvidia P100 GPU, scoring requires approximately:
  - LA track: 1 hour
  - PA track: 4 hours
  - DF track: 4 hours

Sources: [LA/Baseline-LFCC-LCNN/README.md:57-59](), [DF/Baseline-LFCC-LCNN/project/README:90-92]()

## File Formats

The LFCC-LCNN baseline supports the following audio formats:
- WAV format (16/32-bit PCM or 32-bit float) readable by `scipy.io.wavfile.read`
- FLAC format readable by `soundfile`

The input waveform must be mono-channel. If using WAV format, modify the configuration file to change `input_exts = ['.flac']` to `input_exts = ['.wav']`.

Sources: [LA/Baseline-LFCC-LCNN/README.md:72-82]()

## References

The LFCC-LCNN implementation is based on:
1. Paper: http://arxiv.org/abs/2103.11326
2. PyTorch implementation: https://github.com/nii-yamagishilab/project-NN-Pytorch-scripts

Sources: [LA/Baseline-LFCC-LCNN/README.md:119-121]()

---

# Page: GMM-based Baselines

# GMM-based Baselines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DF/Baseline-CQCC-GMM/matlab/README.md](DF/Baseline-CQCC-GMM/matlab/README.md)
- [DF/Baseline-LFCC-GMM/matlab/README.md](DF/Baseline-LFCC-GMM/matlab/README.md)
- [LA/Baseline-CQCC-GMM/matlab/CQCC_GMM_ASVspoof_2021_baseline.m](LA/Baseline-CQCC-GMM/matlab/CQCC_GMM_ASVspoof_2021_baseline.m)
- [LA/Baseline-LFCC-GMM/matlab/LFCC_GMM_ASVspoof_2021_baseline.m](LA/Baseline-LFCC-GMM/matlab/LFCC_GMM_ASVspoof_2021_baseline.m)
- [PA/Baseline-CQCC-GMM/matlab/CQCC_GMM_ASVspoof_2021_baseline.m](PA/Baseline-CQCC-GMM/matlab/CQCC_GMM_ASVspoof_2021_baseline.m)
- [PA/Baseline-LFCC-GMM/matlab/LFCC_GMM_ASVspoof_2021_baseline.m](PA/Baseline-LFCC-GMM/matlab/LFCC_GMM_ASVspoof_2021_baseline.m)

</details>



## Overview

This document details the Gaussian Mixture Model (GMM) based countermeasure baselines provided in the ASVspoof 2021 Challenge repository. The baselines comprise two distinct systems:

1. CQCC-GMM: A system using Constant Q Cepstral Coefficients as front-end features
2. LFCC-GMM: A system using Linear Frequency Cepstral Coefficients as front-end features

Both systems are implemented in MATLAB and serve as reference implementations for all three tracks of the ASVspoof 2021 Challenge: Logical Access (LA), Physical Access (PA), and Deepfake (DF). These baselines follow the traditional approach of feature extraction followed by statistical modeling, as opposed to the end-to-end neural approaches discussed in [RawNet2 Baseline](#2.1) and [LFCC-LCNN Baseline](#2.2).

Sources:
- [DF/Baseline-LFCC-GMM/matlab/README.md]()
- [DF/Baseline-CQCC-GMM/matlab/README.md]()

## System Architecture

The GMM-based baselines follow a two-stage architecture:

1. **Front-end**: Feature extraction from audio signals
   - CQCC extraction for the CQCC-GMM system
   - LFCC extraction for the LFCC-GMM system

2. **Back-end**: GMM-based classification
   - Two GMMs are trained: one for genuine (bonafide) speech and one for spoofed speech
   - Log-likelihood ratio scoring is used for detection decisions

### Architecture Diagram

```mermaid
flowchart LR
    subgraph "System Architecture"
        direction LR
        Input["Audio Input"] --> FE["Feature Extraction"]
        FE --> GMM["GMM-based Classifier"]
        GMM --> Score["CM Scores"]
        
        subgraph "Front-end Options"
            direction TB
            CQCC["CQCC Extraction"]
            LFCC["LFCC Extraction"]
        end
        
        subgraph "Back-end Classification"
            direction TB
            GM["Genuine Model"]
            SM["Spoof Model"]
            LLR["Log-Likelihood Ratio"]
        end
        
        FE --> CQCC
        FE --> LFCC
        GMM --> GM
        GMM --> SM
        GM & SM --> LLR
    end
```

Sources:
- [LA/Baseline-CQCC-GMM/matlab/CQCC_GMM_ASVspoof_2021_baseline.m:9-14]()
- [LA/Baseline-LFCC-GMM/matlab/LFCC_GMM_ASVspoof_2021_baseline.m:9-14]()

### Processing Pipeline

```mermaid
flowchart TD
    subgraph "GMM-based Processing Pipeline"
        direction TB
        Input["Audio Input (.flac)"] --> FE["Feature Extraction"]
        FE --> Feature["Feature Vectors"]
        Feature --> GM["Compute Genuine Log-Likelihood"]
        Feature --> SM["Compute Spoof Log-Likelihood"]
        GM & SM --> LLR["Log-Likelihood Ratio"]
        LLR --> Decision["Detection Decision"]
    end
```

Sources:
- [LA/Baseline-CQCC-GMM/matlab/CQCC_GMM_ASVspoof_2021_baseline.m:154-169]()
- [LA/Baseline-LFCC-GMM/matlab/LFCC_GMM_ASVspoof_2021_baseline.m:159-175]()

## Front-end Feature Extraction

### CQCC Features

Constant Q Cepstral Coefficients (CQCCs) are acoustic features designed with variable frequency resolution. They provide higher frequency resolution for lower frequencies and higher temporal resolution for higher frequencies.

CQCC feature extraction configuration:

| Parameter | Value (LA/DF) | Value (PA) | Description |
|-----------|---------------|------------|-------------|
| B | 12 | 12 | Number of bins per octave |
| fmin | 62.50 Hz | 62.50 Hz | Lowest frequency to be analyzed |
| fmax | 4000 Hz | 8000 Hz | Highest frequency to be analyzed |
| d | 16 | 16 | Number of uniform samples in the first octave |
| cf | 19 | 19 | Number of cepstral coefficients (excluding 0th) |
| Mode | 'ZsdD' | 'ZsdD' | Includes static, delta, and delta-delta coefficients |

The implementation uses the `cqcc` function:

```
x_fea = cqcc(x, fs, B, fmax, fmin, d, cf, 'ZsdD');
```

Sources:
- [DF/Baseline-CQCC-GMM/matlab/README.md:15-22]()
- [LA/Baseline-CQCC-GMM/matlab/CQCC_GMM_ASVspoof_2021_baseline.m:47-52]()
- [PA/Baseline-CQCC-GMM/matlab/CQCC_GMM_ASVspoof_2021_baseline.m:47-52]()

### LFCC Features

Linear Frequency Cepstral Coefficients (LFCCs) are derived from the linear frequency filterbank, providing uniform resolution across the frequency spectrum.

LFCC feature extraction configuration:

| Parameter | Value (LA/DF) | Value (PA) | Description |
|-----------|---------------|------------|-------------|
| window_length | 30 ms | 30 ms | Analysis window length |
| NFFT | 1024 | 1024 | FFT size |
| no_Filter | 70 | 70 | Number of filters |
| no_coeff | 19 | 19 | Number of coefficients (including 0th) |
| low_freq | 0 Hz | 0 Hz | Lowest frequency to be analyzed |
| high_freq | 4000 Hz | 8000 Hz | Highest frequency to be analyzed |

The implementation uses the `lfcc_bp` function to extract static, delta, and delta-delta coefficients:

```
[stat, delta, double_delta] = lfcc_bp(x, fs, window_length, NFFT, no_Filter, no_coeff, low_freq, high_freq);
x_fea = [stat delta double_delta]';
```

Sources:
- [DF/Baseline-LFCC-GMM/matlab/README.md:15-22]()
- [LA/Baseline-LFCC-GMM/matlab/LFCC_GMM_ASVspoof_2021_baseline.m:47-53]()
- [PA/Baseline-LFCC-GMM/matlab/LFCC_GMM_ASVspoof_2021_baseline.m:47-53]()

## GMM Back-end

The Gaussian Mixture Model (GMM) back-end is implemented using the VLFeat open source library. The system trains two GMMs:

1. A genuine (bonafide) speech model
2. A spoofed speech model

### GMM Configuration

| Parameter | Value | Description |
|-----------|-------|-------------|
| Components | 512 | Number of Gaussian components |
| Training Algorithm | EM | Expectation-Maximization algorithm |
| Initialization | Random | Random initialization of GMM parameters |
| Max Iterations | 10 | Maximum number of EM iterations |

### Training Process

```mermaid
flowchart TD
    subgraph "GMM Training Process"
        direction TB
        Train["Training Data"] --> Split["Split by Labels"]
        Split --> GF["Genuine Files"]
        Split --> SF["Spoof Files"]
        
        GF --> GFE["Extract CQCC/LFCC Features"]
        SF --> SFE["Extract CQCC/LFCC Features"]
        
        GFE --> GMT["Train Genuine GMM"]
        SFE --> SMT["Train Spoof GMM"]
        
        GMT --> GM["Genuine Model (m, s, w)"]
        SMT --> SM["Spoof Model (m, s, w)"]
        
        GM & SM --> Save["Save Models"]
    end
```

The GMMs are trained using the `vl_gmm` function from VLFeat:

```
[genuineGMM.m, genuineGMM.s, genuineGMM.w] = vl_gmm([genuineFeatureCell{:}], no_components, 'verbose', 'MaxNumIterations', max_iterations);
[spoofGMM.m, spoofGMM.s, spoofGMM.w] = vl_gmm([spoofFeatureCell{:}], no_components, 'verbose', 'MaxNumIterations', max_iterations);
```

Sources:
- [DF/Baseline-CQCC-GMM/matlab/README.md:24-28]()
- [LA/Baseline-CQCC-GMM/matlab/CQCC_GMM_ASVspoof_2021_baseline.m:73-77]()
- [LA/Baseline-CQCC-GMM/matlab/CQCC_GMM_ASVspoof_2021_baseline.m:130-136]()

### Scoring Process

The systems compute scores as the log-likelihood ratio between the genuine model and the spoof model:

```
llk_genuine = mean(compute_llk(x_fea, genuineGMM.m, genuineGMM.s, genuineGMM.w));
llk_spoof = mean(compute_llk(x_fea, spoofGMM.m, spoofGMM.s, spoofGMM.w));
scores_cm(i) = llk_genuine - llk_spoof;
```

Higher scores indicate a higher likelihood of the audio being genuine, while lower scores suggest spoofed audio.

Sources:
- [LA/Baseline-CQCC-GMM/matlab/CQCC_GMM_ASVspoof_2021_baseline.m:164-168]()
- [LA/Baseline-LFCC-GMM/matlab/LFCC_GMM_ASVspoof_2021_baseline.m:170-174]()

## Implementation Across Tracks

The GMM-based baselines are implemented for all three ASVspoof 2021 Challenge tracks with minor configuration differences.

### Track-specific Configurations

| Parameter | LA | PA | DF |
|-----------|----|----|-----|
| CQCC Max Frequency | 4000 Hz | 8000 Hz | 4000 Hz |
| LFCC Max Frequency | 4000 Hz | 8000 Hz | 4000 Hz |
| Training Data | ASVspoof 2019 LA | ASVspoof 2019 PA | ASVspoof 2019 DF |
| Evaluation Data | ASVspoof 2021 LA | ASVspoof 2021 PA | ASVspoof 2021 DF |

### Cross-Track Implementation Structure

```mermaid
flowchart TD
    subgraph "GMM-based Baselines Across Tracks"
        direction TB
        
        CQCC["CQCC-GMM Baseline"] --> CQCC_LA["LA Implementation"]
        CQCC --> CQCC_PA["PA Implementation"]
        CQCC --> CQCC_DF["DF Implementation"]
        
        LFCC["LFCC-GMM Baseline"] --> LFCC_LA["LA Implementation"]
        LFCC --> LFCC_PA["PA Implementation"]
        LFCC --> LFCC_DF["DF Implementation"]
        
        CQCC_LA & LFCC_LA --> LA["LA Track"]
        CQCC_PA & LFCC_PA --> PA["PA Track"]
        CQCC_DF & LFCC_DF --> DF["DF Track"]
        
        LA & PA & DF --> EVAL["ASVspoof 2021 Evaluation"]
        
        subgraph "Logical Access"
            LA_CQCC_File["CQCC_GMM_ASVspoof_2021_baseline.m"]
            LA_LFCC_File["LFCC_GMM_ASVspoof_2021_baseline.m"]
        end
        
        subgraph "Physical Access"
            PA_CQCC_File["CQCC_GMM_ASVspoof_2021_baseline.m"]
            PA_LFCC_File["LFCC_GMM_ASVspoof_2021_baseline.m"]
        end
        
        subgraph "Deepfake"
            DF_CQCC_File["CQCC_GMM_ASVspoof_2021_baseline.m"]
            DF_LFCC_File["LFCC_GMM_ASVspoof_2021_baseline.m"]
        end
    end
```

Sources:
- [LA/Baseline-CQCC-GMM/matlab/CQCC_GMM_ASVspoof_2021_baseline.m]()
- [LA/Baseline-LFCC-GMM/matlab/LFCC_GMM_ASVspoof_2021_baseline.m]()
- [PA/Baseline-CQCC-GMM/matlab/CQCC_GMM_ASVspoof_2021_baseline.m]()
- [PA/Baseline-LFCC-GMM/matlab/LFCC_GMM_ASVspoof_2021_baseline.m]()
- [DF/Baseline-CQCC-GMM/matlab/README.md]()
- [DF/Baseline-LFCC-GMM/matlab/README.md]()

## Usage and Configuration

### Pre-trained Models

The repository provides pre-trained models for all tracks and both systems. These can be used by setting:

```matlab
use_preTrained_models = true;
```

The pre-trained models are automatically downloaded from the ASVspoof 2021 website when this option is enabled:

```matlab
url = 'http://www.asvspoof.org/asvspoof2021/pre_trained_LA_CQCC-GMM.zip';
outfilename = websave('preTrained/pre_trained_LA_CQCC-GMM.zip', url);
```

### Model Training

For training your own models, set:

```matlab
use_preTrained_models = false;
```

And configure the training parameters as needed:

- Feature extraction parameters (B, fmin, fmax, etc. for CQCC; window_length, NFFT, etc. for LFCC)
- GMM parameters (no_components, max_iterations)
- Downsampling factors for training data (bonafide_ds_factor, spoof_ds_factor)

### Evaluation Process

The evaluation process follows these steps:

1. Read the evaluation protocol
2. For each evaluation trial:
   - Load the audio file
   - Extract CQCC or LFCC features
   - Compute log-likelihoods for both models
   - Calculate the log-likelihood ratio score
3. Save scores to a file in the specified format

The score file can then be used with the evaluation package to compute performance metrics such as EER and min t-DCF. For more details on evaluation metrics, see [Evaluation Metrics](#3.1).

Sources:
- [LA/Baseline-CQCC-GMM/matlab/CQCC_GMM_ASVspoof_2021_baseline.m:35-63]()
- [LA/Baseline-LFCC-GMM/matlab/LFCC_GMM_ASVspoof_2021_baseline.m:35-63]()
- [PA/Baseline-CQCC-GMM/matlab/CQCC_GMM_ASVspoof_2021_baseline.m:35-63]()
- [PA/Baseline-LFCC-GMM/matlab/LFCC_GMM_ASVspoof_2021_baseline.m:35-63]()

## References

The GMM-based baselines are based on the following publications:

### CQCC Features
- M. Todisco, H. Delgado and N. Evans, "Constant Q cepstral coefficients: a spoofing countermeasure for automatic speaker verification", Computer, Speech and Language, vol. 45, pp. 516–535, 2017.
- M. Todisco, H. Delgado, N. Evans, "A new feature for automatic speaker verification anti-spoofing: Constant Q cepstral coefficients," in Proc. ODYSSEY 2016, The Speaker and Language Recognition Workshop, 2016.

### LFCC Features
- H. Tak, J. Patino, A. Nautsch, N. Evans, M. Todisco, "Spoofing Attack Detection using the Non-linear Fusion of Sub-band Classifiers" in Proc INTERSPEECH, 2020.
- M. Sahidullah, T. Kinnunen, C. Hanilçi, "A Comparison of Features for Synthetic Speech Detection," in Proc INTERSPEECH, 2015.

### GMM Implementation
- VLFeat open source library: http://www.vlfeat.org/

Sources:
- [DF/Baseline-CQCC-GMM/matlab/README.md:18-28]()
- [DF/Baseline-LFCC-GMM/matlab/README.md:18-27]()

---

# Page: Evaluation Package

# Evaluation Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval-package/README.md](eval-package/README.md)

</details>



## Purpose and Scope

The ASVspoof 2021 Evaluation Package provides tools for assessing the performance of spoofing countermeasure (CM) systems across all three tracks of the challenge: Logical Access (LA), Physical Access (PA), and Deepfake (DF). It computes standard metrics for anti-spoofing performance and offers detailed breakdowns by condition. This page documents the components, usage, and features of the evaluation package.

For information about the baseline countermeasures themselves, see [Baseline Countermeasures](#2).

Sources: [eval-package/README.md:1-12]()

## Components and Architecture

The Evaluation Package consists of Python scripts and supporting files that process CM scores, optionally ASV scores, and compute performance metrics.

### Evaluation Architecture

```mermaid
flowchart TD
    A["CM Score File"] --> D["main.py"]
    B["ASV Score File (optional)"] --> D
    C["Keys & Meta-labels"] --> D
    
    D --> E["compute_tDCF_C012()"]
    D --> F["compute_decomposed_mintdcf_eer()"]
    E --> F
    
    F --> G["Pooled min t-DCF"]
    F --> H["Pooled EER"]
    F --> I["Decomposed min t-DCF"]
    F --> J["Decomposed EER"]
    
    K["Track Configuration"] --> D
```

Sources: [eval-package/README.md:35-114]()

### File Organization

```mermaid
graph TD
    A["eval-package"] --> B["main.py"]
    A --> C["download.sh"]
    A --> D["ASVspoof2021_eval_notebook.ipynb"]
    
    C --> E["keys directory"]
    E --> F["LA"]
    E --> G["PA"]
    E --> H["DF"]
    
    F --> I["CM"]
    F --> J["ASV"]
    
    I --> K["trial_metadata.txt"]
    I --> L["baseline score files"]
    
    J --> M["trial_metadata.txt"]
    J --> N["ASV score file"]
```

Sources: [eval-package/README.md:47-72]()

## Installation and Setup

The Evaluation Package requires Python with several dependencies:

```bash
pip install numpy
pip install pandas
pip install matplotlib
```

You'll need to download the keys and meta-labels for the tracks you're evaluating using the provided script:

```bash
bash download.sh
```

This creates a `./keys` directory containing all necessary files for evaluation across the three tracks.

Sources: [eval-package/README.md:39-72]()

## Command-Line Usage

The package provides a command-line interface through `main.py` that supports various evaluation scenarios:

### Basic Usage

Most common use case - compute results using pre-computed t-DCF C012 coefficients:

```bash
python main.py --cm-score-file score.txt --track LA --subset eval
```

### Advanced Usage Scenarios

#### Recomputing C012 coefficients with official ASV scores

```bash
python main.py --cm-score-file score.txt --track LA --subset eval --recompute-c012 --c012-path ./LA-c012.npy
```

#### Using custom ASV scores for evaluation

```bash
python main.py --cm-score-file score.txt --track LA --subset eval --recompute-c012 --c012-path ./LA-c012.npy --asv-score-file ./asv-score.txt
```

#### Using pre-computed C012 coefficients

```bash
python main.py --cm-score-file score.txt --track LA --subset eval --c012-path ./LA-c012.npy
```

Sources: [eval-package/README.md:77-114](), [eval-package/README.md:116-124]()

## Interactive Notebook

The package includes a Jupyter notebook (`ASVspoof2021_eval_notebook.ipynb`) that demonstrates the min t-DCF and EER computation in detail. This notebook can be run locally or via Google Colab.

```mermaid
flowchart TD
    A["Upload CM Score File"] --> B["Select Track & Configuration"]
    B --> C["Optional: Upload ASV Score File"]
    C --> D["Compute Metrics"]
    D --> E["Display Results Tables"]
    E --> F["Generate Visualizations"]
```

The notebook provides an interactive interface for uploading score files and analyzing results without running command-line scripts.

Sources: [eval-package/README.md:126-132]()

## Metrics and Scoring

The Evaluation Package computes two primary metrics:

1. **Equal Error Rate (EER)**: The point where false acceptance rate equals false rejection rate
2. **minimum tandem Detection Cost Function (min t-DCF)**: A measure of the CM system's performance when working in tandem with an ASV system

These metrics are calculated both as pooled values (across all conditions) and decomposed by specific conditions, allowing for detailed performance analysis.

```mermaid
graph TD
    A["Score Files"] --> B["Evaluation API"]
    B --> C["Pooled Analysis"]
    B --> D["Decomposed Analysis"]
    
    C --> E["Overall min t-DCF"]
    C --> F["Overall EER"]
    
    D --> G["Condition-specific min t-DCF"]
    D --> H["Condition-specific EER"]
    
    I["Conditions"] --> D
    I --> J["LA: Codec, Transmission, Attack"]
    I --> K["PA: Room, Microphone, Distance"]
    I --> L["DF: Codec, Source, Vocoder"]
```

Sources: [eval-package/README.md:5-10]()

## Key and Meta-label Files

The package uses key and meta-label files that contain ground truth and condition information for each trial. Each line includes trial identifiers, condition information, and bonafide/spoof labels.

### Meta-label Structure

The meta-labels follow a track-specific structure:

#### LA Track Example
```
LA_0009 LA_E_9332881 alaw ita_tx A07 spoof notrim eval
```
- Speaker ID
- Trial ID
- Codec (none, alaw, pstn, etc.)
- Transmission condition
- Attack ID
- Key (bonafide/spoof)
- Trimming status
- Subset (eval/progress/hidden)

#### PA Track Example
```
PA_0010 PA_E_1000001 R3 M3 d4 r1 m1 s4 c4 spoof notrim eval
```
Includes environment factors (rooms, microphones, distances) and attacker factors (rooms, devices, distances)

#### DF Track Example
```
LA_0023 DF_E_2000011 nocodec asvspoof A14 spoof notrim progress traditional_vocoder - - - -
```
Includes codec information, data source, attack ID, vocoder type, etc.

Sources: [eval-package/README.md:136-266]()

## Unique Features of the Evaluation Package

The ASVspoof 2021 Evaluation Package provides several advancements over previous versions:

1. **Full Keys and Meta-labels**: Downloads and uses the complete set of keys and meta-data
2. **Decomposed Metrics**: Computes both pooled and condition-specific min t-DCFs and EERs
3. **Custom ASV Integration**: Allows users to provide their own ASV scores for evaluation
4. **Interactive Analysis**: Provides both command-line and notebook interfaces

This package is the recommended evaluation tool for the ASVspoof 2021 Challenge as it offers more comprehensive analysis options than previous versions.

Sources: [eval-package/README.md:5-12]()

## Using Baseline Scores for Testing

The package includes baseline CM score files that can be used to test the evaluation scripts:

```bash
ls keys/*/CM/*/score.txt
```

These baseline scores provide a reference point for comparison and can help users verify their setup works correctly.

Sources: [eval-package/README.md:116-124]()

---

# Page: Evaluation Metrics

# Evaluation Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [eval-package/ASVspoof2021_eval_notebook.ipynb](eval-package/ASVspoof2021_eval_notebook.ipynb)
- [eval-package/README.md](eval-package/README.md)

</details>



## Purpose and Scope

This document provides a detailed explanation of the evaluation metrics used in the ASVspoof 2021 Challenge to assess the performance of spoofing countermeasure (CM) systems. It covers the two primary metrics:

1. Equal Error Rate (EER) - for assessing standalone CM performance
2. Minimum tandem Detection Cost Function (min t-DCF) - for evaluating CM performance in tandem with Automatic Speaker Verification (ASV) systems

This page focuses specifically on the calculation methodology and interpretation of these metrics. For information about how to use the evaluation package to compute these metrics on your own systems, please see [Interactive Evaluation](#3.2). For track-specific evaluation configurations, refer to the respective track documentation ([LA](#5.1), [PA](#5.2), [DF](#5.3)).

## Overview of Evaluation Metrics

The ASVspoof 2021 challenge employs two complementary evaluation metrics to provide a comprehensive assessment of countermeasure performance.

```mermaid
flowchart TD
    A["CM Scores"] --> B["Evaluation Process"]
    C["ASV Scores (optional)"] --> B
    D["Keys & Meta-labels"] --> B
    
    B --> E["EER Calculation"]
    B --> F["min t-DCF Calculation"]
    
    E --> G["CM Standalone Performance"]
    F --> H["CM Performance in Tandem with ASV"]
    
    subgraph "Evaluation Metrics"
        E
        F
    end
```

Sources: [eval-package/ASVspoof2021_eval_notebook.ipynb:193-246](), [eval-package/ASVspoof2021_eval_notebook.ipynb:584-602](), [eval-package/ASVspoof2021_eval_notebook.ipynb:604-733]()

## Equal Error Rate (EER)

### Definition and Calculation

The Equal Error Rate (EER) is a standard metric used to measure the performance of binary classification systems. In the context of spoofing countermeasures, it represents the operating point where the False Acceptance Rate (FAR) equals the False Rejection Rate (FRR):

- **False Acceptance Rate (FAR)**: The proportion of spoofed trials incorrectly classified as bonafide
- **False Rejection Rate (FRR)**: The proportion of bonafide trials incorrectly classified as spoofed

```mermaid
graph TD
    A["CM System"] --> B["Scores"]
    
    B --> C["Threshold Sweep"]
    C --> D["Detection Error Trade-off"]
    
    D --> E["FAR: Pfa_cm = proportion of\nspoof trials >= threshold"]
    D --> F["FRR: Pmiss_cm = proportion of\nbonafide trials < threshold"]
    
    E & F --> G["EER = operating point\nwhere FAR = FRR"]
    
    H["bonafide_score_cm"] --> C
    I["spoof_score_cm"] --> C
```

Sources: [eval-package/ASVspoof2021_eval_notebook.ipynb:217-250](), [eval-package/ASVspoof2021_eval_notebook.ipynb:584-602]()

### Implementation Details

The EER is computed in the ASVspoof 2021 evaluation package through the following algorithm:

1. Compute the detection error trade-off (DET) curve by sweeping through all possible threshold values
2. For each threshold:
   - Calculate the FAR (false acceptance rate of spoofed trials)
   - Calculate the FRR (false rejection rate of bonafide trials)
3. Find the point where |FAR - FRR| is minimized
4. The EER is calculated as the mean of the FAR and FRR at this point

The implementation of this calculation can be found in the `compute_eer` function in the evaluation package:

```python
def compute_eer(target_scores, nontarget_scores):
    """ Returns equal error rate (EER) and the corresponding threshold. """
    frr, far, thresholds = compute_det_curve(target_scores, nontarget_scores)
    abs_diffs = np.abs(frr - far)
    min_index = np.argmin(abs_diffs)
    eer = np.mean((frr[min_index], far[min_index]))
    return eer, thresholds[min_index]
```

Sources: [eval-package/ASVspoof2021_eval_notebook.ipynb:238-246]()

## tandem Detection Cost Function (t-DCF)

### Concept and Motivation

The tandem Detection Cost Function (t-DCF) was specifically designed for evaluating spoofing countermeasures in the context of an ASV system. It assesses the performance of a tandem system where:

```
Speech sample → [CM] → [ASV] → Decision
```

The CM acts as a "gatekeeper" - only samples that pass the CM (classified as bonafide) are forwarded to the ASV system for speaker verification. This approach accounts for the real-world deployment scenario where both systems work together.

```mermaid
flowchart TD
    A["Speech Input"] --> B["Countermeasure\n(CM)"]
    B -->|"Classified as\nbonafide"| C["ASV System"]
    B -->|"Classified as\nspoof"| D["Rejected"]
    C -->|"Speaker verified"| E["Accepted"]
    C -->|"Speaker not\nverified"| F["Rejected"]
    
    subgraph "t-DCF Evaluation"
        G["Bonafide CM Scores"] --> H["min t-DCF\nCalculation"]
        I["Spoof CM Scores"] --> H
        J["ASV Error Rates"] --> H
        K["Cost Model"] --> H
        H --> L["min t-DCF"]
    end
```

Sources: [eval-package/ASVspoof2021_eval_notebook.ipynb:248-385](), [eval-package/README.md:85-114]()

### Mathematical Formulation

The t-DCF is mathematically formulated as a weighted combination of error rates from both the CM and ASV systems:

```
tDCF = C0 + C1 * Pmiss_cm + C2 * Pfa_cm
```

Where:
- **C0, C1, C2**: Coefficients derived from the cost model and ASV error rates
- **Pmiss_cm**: Miss rate of the CM (falsely rejecting bonafide trials)
- **Pfa_cm**: False alarm rate of the CM (falsely accepting spoof trials)

The minimum t-DCF (min t-DCF) is the minimum value of the normalized t-DCF across all possible operating points (thresholds) of the CM.

Sources: [eval-package/ASVspoof2021_eval_notebook.ipynb:645-654](), [eval-package/ASVspoof2021_eval_notebook.ipynb:734-760]()

### Cost Model and Components

The t-DCF calculation uses a cost model with the following parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| Ptar      | Prior probability of target speaker | 0.9405 |
| Pnon      | Prior probability of non-target speaker | 0.0095 |
| Pspoof    | Prior probability of spoofing attack | 0.05 |
| Cmiss     | Cost of falsely rejecting target speaker | 1 |
| Cfa       | Cost of falsely accepting non-target speaker | 10 |
| Cfa_spoof | Cost of falsely accepting spoof | 10 |

The coefficients C0, C1, C2 are calculated as follows:

```
C0 = Ptar * Cmiss * Pmiss_asv + Pnon * Cfa * Pfa_asv
C1 = Ptar * Cmiss - (Ptar * Cmiss * Pmiss_asv + Pnon * Cfa * Pfa_asv)
C2 = Pspoof * Cfa_spoof * Pfa_spoof_asv
```

Where:
- **Pmiss_asv**: Miss rate of the ASV system (rejecting target speaker)
- **Pfa_asv**: False alarm rate of the ASV system (accepting non-target speaker)
- **Pfa_spoof_asv**: False alarm rate of the ASV system for spoof attacks

Sources: [eval-package/ASVspoof2021_eval_notebook.ipynb:644-654](), [eval-package/ASVspoof2021_eval_notebook.ipynb:1189-1196]()

### Normalization and Interpretation

The t-DCF is normalized by dividing it by the default t-DCF value:

```
tDCF_norm = tDCF / (C0 + min(C1, C2))
```

The default t-DCF represents the performance of a system where either all trials are accepted by the CM (min(C1, C2) = C2) or all trials are rejected (min(C1, C2) = C1).

Interpretation of min t-DCF values:
- **min t-DCF = 0**: Perfect countermeasure
- **0 < min t-DCF < 1**: The CM provides some benefit
- **min t-DCF = 1**: The CM provides no benefit compared to no CM
- **min t-DCF > 1**: The CM degrades ASV performance

Sources: [eval-package/ASVspoof2021_eval_notebook.ipynb:749-752]()

## Computing Metrics in ASVspoof 2021

### Computation Process

The ASVspoof 2021 evaluation package provides a unified framework for computing both EER and min t-DCF across different tracks and conditions.

```mermaid
flowchart TD
    A["CM Score File"] --> B["Score Loading"]
    B --> C["Filter by Conditions"]
    
    subgraph "Pooled Metrics"
        C --> D["All Bonafide Scores"]
        C --> E["All Spoof Scores"]
        D & E --> F["Overall EER"]
        D & E --> G["Overall min t-DCF"]
    end
    
    subgraph "Decomposed Metrics"
        C --> H["Per-condition\nBonafide Scores"]
        C --> I["Per-condition\nSpoof Scores"]
        H & I --> J["Per-condition EER"]
        H & I --> K["Per-condition min t-DCF"]
    end
    
    L["ASV Scores (optional)"] -.-> M["C0, C1, C2 Computation"]
    M --> G
    M --> K
```

Sources: [eval-package/ASVspoof2021_eval_notebook.ipynb:961-1177](), [eval-package/README.md:85-114]()

### Pooled and Decomposed Metrics

The evaluation package computes metrics in two ways:

1. **Pooled Metrics**: Overall performance calculated using all trials regardless of conditions
2. **Decomposed Metrics**: Performance broken down by specific conditions relevant to each track

The decomposed metrics allow for a more detailed analysis of system performance across different scenarios and can help identify specific weaknesses or strengths.

### Track-Specific Evaluation Factors

Each track in ASVspoof 2021 has specific factors for decomposed evaluation:

| Track | Primary Decomposition Factors |
|-------|-------------------------------|
| LA    | Codec type (none, alaw, pstn, etc.)<br>Transmission condition (ita_tx, sin_tx, etc.)<br>Attack type (A07-A19) |
| PA    | Environment factors (room, microphone, distance)<br>Attacker factors (room, microphone, device, distance) |
| DF    | Codec (nocodec, low_mp3, high_mp3, etc.)<br>Data source (asvspoof, vcc2018, vcc2020)<br>Vocoder type (traditional, neural, etc.) |

Sources: [eval-package/README.md:136-267]()

## Evaluation Workflow and Implementation

### Score File Format

The CM score files are expected to be in a specific format:

```
TRIAL_ID SCORE
```

Where:
- **TRIAL_ID**: Unique identifier for the trial
- **SCORE**: Higher scores indicate stronger bonafide decisions

Example:
```
LA_E_9332881 0.7652
LA_E_9823651 -1.2537
```

Sources: [eval-package/README.md:78-114]()

### C012 Coefficient Handling

The package provides several options for handling the C0, C1, C2 coefficients needed for min t-DCF calculation:

1. Use pre-computed coefficients provided by organizers
2. Recompute coefficients using official ASV scores
3. Compute coefficients using custom ASV scores
4. Use previously computed and saved coefficients

```mermaid
flowchart TD
    A["CM Score File"] --> B["Evaluation Process"]
    
    subgraph "C012 Source Options"
        C["Pre-computed\nOfficial Values"] 
        D["Computed from\nOfficial ASV Scores"]
        E["Computed from\nCustom ASV Scores"]
        F["Previously Saved\nValues"]
    end
    
    C --> B
    D --> B
    E --> B
    F --> B
    
    B --> G["EER & min t-DCF\nCalculation"]
    G --> H["Pooled & Decomposed\nResults"]
```

Sources: [eval-package/ASVspoof2021_eval_notebook.ipynb:778-828](), [eval-package/README.md:85-114]()

### Command-Line Interface

The evaluation package provides a command-line interface through `main.py` with options for controlling the evaluation process:

| Parameter | Description |
|-----------|-------------|
| --cm-score-file | Path to the CM score file |
| --track | Track name (LA, PA, DF) |
| --subset | Subset for evaluation (eval, progress, hidden) |
| --recompute-c012 | Flag to recompute C012 coefficients |
| --c012-path | Path to save/load C012 coefficients |
| --asv-score-file | Path to custom ASV score file (optional) |

Sources: [eval-package/README.md:78-114]()

## Summary

The ASVspoof 2021 challenge uses two complementary metrics to evaluate countermeasure performance:

1. **Equal Error Rate (EER)**: Measures standalone CM performance at the operating point where false acceptance equals false rejection
2. **Minimum tandem Detection Cost Function (min t-DCF)**: Evaluates CM performance in the context of an ASV system considering prior probabilities and costs of different error types

These metrics can be computed both as pooled (overall) values and decomposed by various factors specific to each track, providing a comprehensive assessment of countermeasure systems.

The evaluation package provides flexible tools for computing these metrics with different configurations and analyzing performance across various conditions.

---

# Page: Interactive Evaluation

# Interactive Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval-package/ASVspoof2021_eval_notebook.ipynb](eval-package/ASVspoof2021_eval_notebook.ipynb)

</details>



## Purpose and Scope

This document provides a comprehensive guide to the Jupyter notebook-based interactive evaluation interface included in the ASVspoof 2021 repository. The interactive evaluation system enables researchers to analyze countermeasure performance, calculate evaluation metrics, visualize results, and compare different systems through an intuitive notebook interface rather than command-line scripts.

For information about the evaluation metrics themselves (EER and min t-DCF), see [Evaluation Metrics](#3.1).

## Overview of the Interactive Evaluation System

The interactive evaluation component serves as a user-friendly frontend to the core evaluation API, allowing users to:

1. Load and analyze CM (countermeasure) score files
2. Calculate performance metrics across different conditions
3. Generate visualizations of system performance
4. Compare multiple systems side-by-side
5. Explore detailed breakdowns of results by attack types or conditions

```mermaid
flowchart TD
    A["Jupyter Notebook Interface"] --> B["Score File Loading"]
    A --> C["Configuration Selection"]
    A --> D["Metric Calculation"]
    A --> E["Results Visualization"]
    
    B --> F["evaluation_API"]
    C --> F
    F --> D
    D --> E
    
    subgraph "Evaluation Components"
        F --> G["compute_decomposed_mintdcf_eer"]
        F --> H["compute_tDCF_C012"]
        H --> G
    end
    
    subgraph "Track Configurations"
        I["ConfigLA"]
        J["ConfigPA"]
        K["ConfigDF"]
    end
    
    I & J & K --> C
```

## Setting Up the Jupyter Environment

To use the interactive evaluation component, you need to have Jupyter installed and the repository properly set up.

### Prerequisites

- Python 3.6+
- Jupyter notebook/lab
- Required dependencies installed
- ASVspoof 2021 repository cloned and configured

### Launching the Notebook

The interactive evaluation notebook is located in the `eval-package` directory of the repository.

1. Navigate to the repository's `eval-package` directory
2. Launch Jupyter: `jupyter notebook` or `jupyter lab`
3. Open the evaluation notebook file

## Core Functionality

The notebook provides access to key evaluation functions through an interactive interface.

```mermaid
graph TD
    A["Jupyter Notebook"] --> B["Load CM Scores"]
    A --> C["Select Track Configuration"]
    A --> D["Load Optional ASV Scores"]
    A --> E["Load Keys and Metadata"]
    
    B & C & D & E --> F["Run Evaluation"]
    
    F --> G["Calculate Pooled EER"]
    F --> H["Calculate Pooled min t-DCF"]
    F --> I["Calculate Decomposed EER"]
    F --> J["Calculate Decomposed min t-DCF"]
    
    G & H & I & J --> K["Generate Visualizations"]
    K --> L["DET Curves"]
    K --> M["Score Distributions"]
    K --> N["Performance by Condition"]
    K --> O["System Comparison"]
```

### Loading and Analyzing Score Files

The notebook enables loading of CM score files for analysis. Score files should follow the format expected by the evaluation API:

```
[UTTERANCE_ID] [CM_SCORE]
```

Where higher CM scores indicate bonafide/genuine speech predictions.

### Configuration Selection

The notebook allows selecting the appropriate configuration based on the track:

- Logical Access (LA)
- Physical Access (PA)
- Deepfake (DF)

Each configuration contains specific parameters related to the evaluation metrics calculation.

### Performance Metric Calculation

The notebook interfaces with the evaluation API to calculate:

1. Equal Error Rate (EER)
2. Minimum tandem Detection Cost Function (min t-DCF)
3. Decomposed metrics by attack conditions

### Visualizations and Result Analysis

Interactive visualizations include:

1. Detection Error Tradeoff (DET) curves
2. Score distributions for bonafide and spoof trials
3. Performance breakdown by attack types
4. Comparative analysis across multiple systems

## Common Workflows

### Basic System Evaluation

The following workflow demonstrates a basic evaluation of a single countermeasure system:

1. Load CM score file
2. Select appropriate configuration (LA/PA/DF)
3. Calculate pooled EER and min t-DCF
4. Generate DET curve and score distributions
5. Analyze results

### Performance Analysis by Condition

For detailed analysis across different attack conditions:

1. Load CM score file and metadata
2. Configure track settings
3. Run decomposed evaluation
4. Analyze performance variations across conditions
5. Identify strengths/weaknesses for specific attack types

### Comparing Multiple Systems

To compare different countermeasure approaches:

1. Load multiple CM score files
2. Configure evaluation settings
3. Calculate metrics for each system
4. Generate comparative visualizations
5. Analyze relative performance

## Notebook Components and Code Organization

The interactive evaluation notebook interfaces with the evaluation API defined in the repository. Key components and their relationships are shown below:

```mermaid
classDiagram
    class "EvaluationNotebook" {
        +load_cm_scores()
        +load_asv_scores()
        +select_configuration()
        +calculate_metrics()
        +visualize_results()
        +compare_systems()
    }
    
    class "evaluation_API" {
        +read_scores()
        +compute_eer()
        +compute_tDCF()
        +compute_decomposed_metrics()
    }
    
    class "ConfigTrack" {
        +Pmiss_asv
        +Pfa_asv
        +Cmiss
        +Cfa
    }
    
    class "Visualization" {
        +plot_det_curve()
        +plot_score_distributions()
        +plot_decomposed_results()
        +plot_system_comparison()
    }
    
    "EvaluationNotebook" --> "evaluation_API" : calls
    "EvaluationNotebook" --> "ConfigTrack" : uses
    "EvaluationNotebook" --> "Visualization" : uses
    "evaluation_API" --> "ConfigTrack" : references
```

## Example Usage

Below is a typical usage pattern within the notebook:

1. Import required libraries and modules
2. Load CM score file(s)
3. Select configuration (LA/PA/DF)
4. Calculate metrics
5. Generate visualizations
6. Analyze results

The notebook includes code cells with detailed comments to guide users through each step of the evaluation process.

## Tips for Effective Analysis

- **Compare against baselines**: Always compare your system against the provided baselines for context
- **Analyze decomposed metrics**: Look at performance across different attack types to identify specific weaknesses
- **Consider both EER and min t-DCF**: While EER is intuitive, min t-DCF better reflects real-world deployment scenarios
- **Visualize score distributions**: Understanding the separation between bonafide and spoof score distributions can provide insights for threshold selection
- **Save results systematically**: Document your evaluation runs with consistent naming and organization for future reference

## Conclusion

The interactive evaluation notebook provides a powerful and user-friendly way to analyze countermeasure performance in the ASVspoof 2021 challenge. By combining the computational capabilities of the evaluation API with the interactive nature of Jupyter notebooks, researchers can gain deeper insights into system behavior and make more informed improvements to their countermeasure approaches.

---

# Page: Usage Workflows

# Usage Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DF/Baseline-LFCC-LCNN/project/00_download.sh](DF/Baseline-LFCC-LCNN/project/00_download.sh)
- [LA/Baseline-LFCC-LCNN/project/00_download.sh](LA/Baseline-LFCC-LCNN/project/00_download.sh)
- [PA/Baseline-LFCC-LCNN/project/00_download.sh](PA/Baseline-LFCC-LCNN/project/00_download.sh)
- [README.md](README.md)

</details>



This document describes the common workflows for using the ASVspoof 2021 baseline countermeasure (CM) models and evaluation package. It covers the step-by-step processes for downloading components, evaluating pre-trained models, training new models, and assessing performance. For detailed information about individual countermeasure models, refer to [Baseline Countermeasures](#2) and its sub-pages. For in-depth information about the evaluation metrics and package, see [Evaluation Package](#3).

## Component Download Workflow

The ASVspoof 2021 repository requires several components to be downloaded before use, including toy datasets for testing and pre-trained models for each track.

### Download Process

```mermaid
flowchart TD
    A["Start Download"] --> B["Execute 00_download.sh script"]
    B --> C["Download toy dataset"]
    B --> D["Download pre-trained models"]
    D --> E["Download LA track model"]
    D --> F["Download PA track model"]
    D --> G["Download DF track model"]
    C & E & F & G --> H["Download complete"]
```

**Steps to download components:**

1. Navigate to your track's baseline directory (LA, PA, or DF)
2. Ensure the `DATA` directory exists
3. Run the download script:
   ```bash
   cd project
   ./00_download.sh
   ```

The script will:
- Download a toy dataset into the `DATA` directory
- Download pre-trained models for each track that has a corresponding baseline directory
- Extract and place the models in the appropriate `__pretrained` directories

Sources: [LA/Baseline-LFCC-LCNN/project/00_download.sh:1-69](), [PA/Baseline-LFCC-LCNN/project/00_download.sh:1-69](), [DF/Baseline-LFCC-LCNN/project/00_download.sh:1-69]()

## Model Evaluation Workflow

The evaluation workflow allows you to generate CM scores using pre-trained models on test datasets, which can then be used to compute performance metrics.

### Evaluation Process

```mermaid
flowchart TD
    A["Start Evaluation"] --> B["Execute wrapper script"]
    B --> C["Load configuration settings"]
    C --> D{"Model type"}
    D -->|"LFCC-LCNN"| E["Evaluate LFCC-LCNN model"]
    D -->|"RawNet2"| F["Evaluate RawNet2 model"]
    D -->|"GMM-based"| G["Evaluate GMM model"]
    E & F & G --> H["Generate score file"]
    H --> I["Output CM scores"]
    I --> J["Use with evaluation package"]
```

**Steps to evaluate models:**

1. Navigate to your track's baseline directory
2. Ensure pre-trained models are downloaded
3. Run the evaluation wrapper script with appropriate parameters
4. Collect the resulting score file for use with the evaluation package

The evaluation process varies slightly depending on the model type (LFCC-LCNN, RawNet2, or GMM-based), but all follow a similar workflow of loading the model, processing the test data, and generating scores.

Sources: [README.md:16-21]()

## Model Training Workflow

For researchers who wish to train their own models, the repository provides training scripts for each baseline model.

### Training Process

```mermaid
flowchart TD
    A["Start Training"] --> B["Prepare dataset"]
    B --> C["Configure training parameters"]
    C --> D["Execute training script"]
    D --> E["Training iterations"]
    E --> F["Validate on development set"]
    F -->|"Continue training"| E
    F -->|"Training complete"| G["Save trained model"]
    G --> H["Evaluate performance"]
```

**Steps to train a new model:**

1. Prepare your dataset in the required format
2. Configure training parameters in the appropriate configuration file
3. Run the training script for your chosen model
4. Monitor training progress and validation performance
5. After training completes, the model can be used for evaluation

Different baseline models have specific training procedures, but they typically involve configuring feature extraction parameters, model architecture, and training hyperparameters before starting the training process.

Sources: [README.md:7-14]()

## Performance Assessment Workflow

After obtaining CM scores, the evaluation package allows you to assess the performance of your models using standard metrics.

### Evaluation Package Workflow

```mermaid
flowchart TD
    A["Start Assessment"] --> B["Prepare CM score file"]
    B --> C["Download keys and meta-labels"]
    C --> D["Use evaluation API"]
    D --> E["Compute min t-DCF"]
    D --> F["Compute EER"]
    E & F --> G["Analyze results"]
    G --> H["Compare with baselines"]

    subgraph "Track-specific Config"
        I["ConfigLA"]
        J["ConfigPA"]
        K["ConfigDF"]
    end

    I & J & K --> D
```

**Steps for performance assessment:**

1. Generate a score file using your model
2. Download the full set of keys and meta-labels for your track
3. Use the evaluation package API to compute metrics:
   - min t-DCF (primary metric)
   - Equal Error Rate (EER)
4. Analyze pooled and decomposed results
5. Compare with baseline performance

The evaluation package includes an interactive Jupyter notebook for easier analysis of results.

Sources: [README.md:16-32]()

## Complete System Workflow

The diagram below shows how all the workflows interconnect in a typical usage scenario of the ASVspoof 2021 repository.

```mermaid
graph TD
    subgraph "1. Component Download"
        A["00_download.sh"] --> B["Toy Dataset"]
        A --> C["Pre-trained Models"]
    end

    subgraph "2. Model Training (Optional)"
        D["Data Preparation"] --> E["Model Configuration"]
        E --> F["Training Script"]
        F --> G["Trained Model"]
    end

    subgraph "3. Model Evaluation"
        H["Test Data"] --> I["Evaluation Script"]
        C --> I
        G --> I
        I --> J["CM Score File"]
    end

    subgraph "4. Performance Assessment"
        K["Keys & Meta-labels"] --> L["Evaluation API"]
        J --> L
        L --> M["min t-DCF & EER Results"]
    end

    B --> D
    B --> H
```

This integrated workflow demonstrates the typical usage pattern of the ASVspoof 2021 repository, from downloading components to assessing model performance.

Sources: [README.md:7-32](), [LA/Baseline-LFCC-LCNN/project/00_download.sh:1-69](), [PA/Baseline-LFCC-LCNN/project/00_download.sh:1-69](), [DF/Baseline-LFCC-LCNN/project/00_download.sh:1-69]()

## Track-Specific Workflows

The ASVspoof 2021 challenge includes three tracks (LA, PA, and DF), each with specific workflows and configurations.

```mermaid
graph TD
    subgraph "ASVspoof 2021 Tracks"
        LA["Logical Access (LA)"]
        PA["Physical Access (PA)"]
        DF["Deepfake (DF)"]
    end

    subgraph "Workflow Components"
        DL["Download Scripts"] 
        PT["Pre-trained Models"]
        EV["Evaluation Scripts"]
        TR["Training Scripts"]
        EP["Evaluation Package"]
    end

    LA --> DL
    PA --> DL
    DF --> DL
    
    DL --> PT
    PT --> EV
    TR --> EV
    EV --> EP
```

Each track follows the same general workflow but uses track-specific:
- Pre-trained models
- Dataset organization
- Configuration parameters
- Evaluation protocols

For detailed information about each track, see [ASVspoof Challenge Tracks](#5).

Sources: [README.md:9-14]()

---

# Page: Model Training

# Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DF/Baseline-RawNet2/README.md](DF/Baseline-RawNet2/README.md)
- [LA/Baseline-LFCC-LCNN/project/README](LA/Baseline-LFCC-LCNN/project/README)
- [LA/Baseline-RawNet2/README.md](LA/Baseline-RawNet2/README.md)
- [PA/Baseline-RawNet2/README.md](PA/Baseline-RawNet2/README.md)

</details>



This page provides a comprehensive guide for training new countermeasure (CM) models in the ASVspoof 2021 challenge repository. It covers the training procedures for both the LFCC-LCNN and RawNet2 baseline models across all three challenge tracks: Logical Access (LA), Physical Access (PA), and Deepfake (DF).

For information about evaluating pre-trained models, see [Model Evaluation](#4.2).

## 1. Training Workflow Overview

The ASVspoof 2021 repository provides two families of neural-based countermeasure models that can be trained:

1. **LFCC-LCNN**: Features extraction-based model that extracts Linear Frequency Cepstral Coefficients (LFCC) and uses a Light CNN for classification
2. **RawNet2**: End-to-end model that operates directly on raw audio waveforms

Each model has training scripts and configurations for all three challenge tracks (LA, PA, DF).

### General Training Workflow Diagram

```mermaid
flowchart TD
    A["Dataset Preparation"] --> B["Configure Training Parameters"]
    B --> C["Run Training Script"]
    C --> D["Model Training Process"]
    D --> E["Save Trained Model"]
    E --> F["Evaluation (Optional)"]
    
    subgraph "Model-Specific Training"
        G["LFCC-LCNN Training"] 
        H["RawNet2 Training"]
    end
    
    D --> G
    D --> H
```

Sources: [LA/Baseline-LFCC-LCNN/project/README](), [DF/Baseline-RawNet2/README.md]()

## 2. Training LFCC-LCNN Models

The LFCC-LCNN model extracts LFCC features and processes them through a Light CNN architecture.

### 2.1 Training Process Architecture

```mermaid
flowchart LR
    A["Audio Input"] --> B["LFCC Feature\nExtraction"]
    B --> C["Light CNN"]
    C --> D["Output Score"]
    
    subgraph "Training Script Flow"
        E["00_train.sh"] --> F["main.py"]
        F --> G["Model Training\n(model.py)"]
        H["config.py"] --> F
    end
```

Sources: [LA/Baseline-LFCC-LCNN/project/README]()

### 2.2 Prerequisites and Setup

Before training an LFCC-LCNN model:

1. Prepare your dataset directory following the structure used in the toy example
2. Configure the training parameters in `config.py`
3. Make sure you have sufficient GPU memory (adjust batch size if needed)

### 2.3 Training Commands

To train an LFCC-LCNN model using the provided scripts:

```bash
# 1. First download the toy dataset (if not already done)
bash 00_download.sh

# 2. Run the training script
bash 02_toy_example.sh
```

Alternatively, you can directly call the training script:

```bash
# In the track-specific baseline directory (e.g., LA/Baseline-LFCC-LCNN)
bash 00_train.sh
```

Sources: [LA/Baseline-LFCC-LCNN/project/README:20-25]()

### 2.4 Configuration Parameters

The LFCC-LCNN model's training parameters are specified in the `config.py` file:

| Parameter | Description |
|-----------|-------------|
| `--batch-size` | Number of samples per mini-batch |
| dataset strings | Names for train/validation/evaluation datasets |
| feature parameters | Configuration for LFCC feature extraction |
| model parameters | Configuration for the LCNN architecture |

**Note**: If you encounter GPU memory issues, reduce the batch size in the training script.

Sources: [LA/Baseline-LFCC-LCNN/project/README:92-92]()

### 2.5 Output Files

Training an LFCC-LCNN model produces the following output files:

| File | Description |
|------|-------------|
| `epochNNN.pt` | Model checkpoint after NNN-th epoch |
| `trained_network.pt` | Final trained model |
| `log_train.txt` | Training log |
| `log_err.txt` | Error log (contains training loss for each trial) |
| `log_eval.txt` | Evaluation log (if evaluation is performed) |
| `log_eval_score.txt` | Scores for each trial from evaluation |

Sources: [LA/Baseline-LFCC-LCNN/project/README:70-81]()

## 3. Training RawNet2 Models

RawNet2 is an end-to-end model that operates directly on raw audio waveforms without explicit feature extraction.

### 3.1 RawNet2 Training Architecture

```mermaid
flowchart LR
    A["Raw Audio"] --> B["SincConv\nLayer"]
    B --> C["Residual\nBlocks"]
    C --> D["GRU"]
    D --> E["FC Layers"]
    E --> F["Output Score"]
    
    subgraph "Training Script Flow"
        G["main.py"] --> H["Model\nTraining"]
        I["Command Line\nArguments"] --> G
    end
```

Sources: [DF/Baseline-RawNet2/README.md](), [LA/Baseline-RawNet2/README.md](), [PA/Baseline-RawNet2/README.md]()

### 3.2 Prerequisites and Setup

To train a RawNet2 model:

1. Create and activate a dedicated conda environment:

```bash
conda create --name rawnet_anti_spoofing python=3.6.10
conda activate rawnet_anti_spoofing
conda install pytorch=1.4.0 -c pytorch
pip install -r requirements.txt
```

2. Prepare the ASVspoof 2019 LA train partition dataset (downloadable from [datashare.is.ed.ac.uk](https://datashare.is.ed.ac.uk/handle/10283/3336))

Sources: [DF/Baseline-RawNet2/README.md:9-18]()

### 3.3 Training Command

To train a RawNet2 model:

```bash
python main.py --track=DF --loss=CCE --lr=0.0001 --batch_size=32
```

Key parameters:
- `--track`: Challenge track (LA, PA, or DF)
- `--loss`: Loss function (CCE = Categorical Cross Entropy)
- `--lr`: Learning rate
- `--batch_size`: Mini-batch size

Sources: [DF/Baseline-RawNet2/README.md:26-29](), [LA/Baseline-RawNet2/README.md:26-29](), [PA/Baseline-RawNet2/README.md:26-29]()

## 4. Dataset Preparation

For both models, the dataset must be properly structured for training.

### 4.1 Dataset Structure

```mermaid
graph TD
    A["Dataset Directory"] --> B["protocol.txt"]
    A --> C["scp directory"]
    A --> D["train_dev directory"]
    A --> E["eval directory"]
    
    C --> F["Lists of files\nfor train/dev/eval"]
    D --> G["Waveform files for\ntrain and validation"]
    E --> H["Waveform files for\nevaluation"]
```

Sources: [LA/Baseline-LFCC-LCNN/project/README:45-56]()

### 4.2 Protocol File Format

The protocol file contains the information about each audio file, including:
- File path
- Speaker ID
- Trial type (bonafide/spoof)
- Attack type (if applicable)

This file is used to organize training, validation, and evaluation sets.

## 5. Tips and Best Practices

1. **GPU Memory Management**: 
   - For LFCC-LCNN, if GPU memory is insufficient, reduce `--batch-size` in the training script
   - For RawNet2, adjust batch size through command line arguments

2. **Dataset Preparation**:
   - When using custom datasets, follow the structure shown in the toy example
   - Use meaningful names for datasets in configuration files to differentiate between different data sets

3. **Track-Specific Considerations**:
   - Make sure to use the right track flag (`--track=LA`, `--track=PA`, or `--track=DF`) depending on your application

4. **Model Interpretation**:
   - Higher scores from the trained models indicate that the input is more likely to be bonafide (human voice)
   - A score of 0 indicates a spoofed sample, while 1 indicates a bonafide sample

Sources: [LA/Baseline-LFCC-LCNN/project/README:92-109](), [DF/Baseline-RawNet2/README.md:26-29]()

## 6. Training to Evaluation Pipeline

```mermaid
flowchart TD
    A["Dataset\nPreparation"] --> B["Model Training"]
    B --> C["Save Trained\nModel"]
    C --> D["Model Evaluation"]
    D --> E["Score Generation"]
    E --> F["Performance\nAssessment"]
    
    subgraph "Evaluation Metrics"
        G["EER Calculation"]
        H["min t-DCF\nCalculation"]
    end
    
    F --> G
    F --> H
```

Sources: [LA/Baseline-LFCC-LCNN/project/README](), [DF/Baseline-RawNet2/README.md]()

## 7. Model-Specific Training Details

### 7.1 LFCC-LCNN Implementation

The LFCC-LCNN model follows the architecture described in [https://arxiv.org/abs/2103.11326](https://arxiv.org/abs/2103.11326) with a slight modification: the maximum frequency of the linear filter bank is set to 4kHz instead of 8kHz.

The model architecture consists of:
1. LFCC feature extraction front-end
2. Light CNN with residual blocks
3. Output layer providing score indicating likelihood of being bonafide

Sources: [LA/Baseline-LFCC-LCNN/project/README:110-113]()

### 7.2 RawNet2 Implementation

The RawNet2 model follows the architecture described in [https://arxiv.org/abs/2011.01108](https://arxiv.org/abs/2011.01108). It's an end-to-end approach using:
1. Sinc-convolution front-end (with Mel-scale filter distribution)
2. Residual blocks
3. Gated Recurrent Unit (GRU)
4. Fully connected output layers

Sources: [DF/Baseline-RawNet2/README.md:7-7](), [LA/Baseline-RawNet2/README.md:7-7](), [PA/Baseline-RawNet2/README.md:7-7]()

---

# Page: Model Evaluation

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DF/Baseline-LFCC-LCNN/project/01_wrapper_eval.sh](DF/Baseline-LFCC-LCNN/project/01_wrapper_eval.sh)
- [DF/Baseline-LFCC-LCNN/project/baseline_DF/01_eval.sh](DF/Baseline-LFCC-LCNN/project/baseline_DF/01_eval.sh)
- [DF/Baseline-LFCC-LCNN/project/baseline_DF/02_eval_alternative.sh](DF/Baseline-LFCC-LCNN/project/baseline_DF/02_eval_alternative.sh)
- [LA/Baseline-LFCC-LCNN/project/01_wrapper_eval.sh](LA/Baseline-LFCC-LCNN/project/01_wrapper_eval.sh)
- [PA/Baseline-LFCC-LCNN/project/01_wrapper_eval.sh](PA/Baseline-LFCC-LCNN/project/01_wrapper_eval.sh)

</details>



This document explains how to evaluate countermeasure (CM) models in the ASVspoof 2021 Challenge framework and generate score files for subsequent metric calculation. For information about training models, see [Model Training](#4.1). For details on evaluation metrics and the evaluation package, see [Evaluation Package](#3) and [Evaluation Metrics](#3.1).

## 1. Overview of Evaluation Methods

The ASVspoof 2021 repository provides two main approaches for evaluating countermeasure models:

1. **Standard Evaluation**: Uses a pre-configured `config.py` file and the `01_eval.sh` script
2. **Quick Evaluation**: Uses the `02_eval_alternative.sh` script or the convenient wrapper `01_wrapper_eval.sh`

```mermaid
flowchart TD
    A["Audio Files"] --> B["Evaluation Process"]
    
    B --> C["Standard Evaluation"]
    B --> D["Quick Evaluation"]
    
    C --> E["01_eval.sh"]
    D --> F["01_wrapper_eval.sh"] --> G["02_eval_alternative.sh"]
    
    E & G --> H["main.py --inference"]
    
    H --> I["Score File"]
    H --> J["Log File"]
    
    I --> K["Evaluation Package<br>(min t-DCF, EER)"]
```

Sources:
- [DF/Baseline-LFCC-LCNN/project/01_wrapper_eval.sh]()
- [LA/Baseline-LFCC-LCNN/project/01_wrapper_eval.sh]()
- [PA/Baseline-LFCC-LCNN/project/01_wrapper_eval.sh]()
- [DF/Baseline-LFCC-LCNN/project/baseline_DF/01_eval.sh]()
- [DF/Baseline-LFCC-LCNN/project/baseline_DF/02_eval_alternative.sh]()

## 2. Quick Evaluation with Wrapper Scripts

The wrapper scripts provide a convenient way to evaluate models without the need to manually configure the `config.py` file. This is particularly useful when testing on different evaluation sets.

### 2.1 Using the Wrapper Script

The `01_wrapper_eval.sh` script is available for all three tracks (LA, PA, DF) and works identically across them:

```mermaid
sequenceDiagram
    participant User
    participant Wrapper as "01_wrapper_eval.sh"
    participant EvalScript as "02_eval_alternative.sh"
    participant Python as "main.py"
    
    User->>Wrapper: Execute script
    Wrapper->>Wrapper: Setup Python environment
    Wrapper->>Wrapper: Extract toy example data
    Wrapper->>EvalScript: Pass data path, name, and model
    EvalScript->>EvalScript: Create test.lst file
    EvalScript->>EvalScript: Set environment variables
    EvalScript->>Python: Run inference
    Python->>EvalScript: Generate log with scores
    EvalScript->>EvalScript: Extract scores from log
    EvalScript->>User: Display score file location
```

Sources:
- [DF/Baseline-LFCC-LCNN/project/01_wrapper_eval.sh]()
- [LA/Baseline-LFCC-LCNN/project/01_wrapper_eval.sh]()
- [PA/Baseline-LFCC-LCNN/project/01_wrapper_eval.sh]()
- [DF/Baseline-LFCC-LCNN/project/baseline_DF/02_eval_alternative.sh]()

### 2.2 Running Evaluation

To evaluate a model using the wrapper script:

```bash
# Navigate to the appropriate track directory (LA, PA, or DF)
cd Baseline-LFCC-LCNN/project

# Run the wrapper script
bash 01_wrapper_eval.sh
```

The script will:
1. Set up the Python environment
2. Extract a toy example dataset (if not already extracted)
3. Run the evaluation using a pre-trained model
4. Generate a score file

Sources:
- [DF/Baseline-LFCC-LCNN/project/01_wrapper_eval.sh:26-40]()

### 2.3 Custom Evaluation Sets

To evaluate on your own dataset, you can use the `02_eval_alternative.sh` script directly:

```bash
bash 02_eval_alternative.sh PATH_TO_WAV_DIR NAME_OF_DATA_SET TRAINED_MODEL
```

Where:
- `PATH_TO_WAV_DIR`: Absolute path to the directory containing evaluation waveforms
- `NAME_OF_DATA_SET`: An arbitrary name for the evaluation set
- `TRAINED_MODEL`: Path to the trained model file

Sources:
- [DF/Baseline-LFCC-LCNN/project/baseline_DF/02_eval_alternative.sh:17-22]()

## 3. Standard Evaluation Process

The standard evaluation approach uses the `01_eval.sh` script and requires a pre-configured `config.py` file.

### 3.1 Configuration Requirements

Before running standard evaluation, ensure:
1. The `config.py` file is properly configured with your evaluation dataset
2. Test data list (`test.lst`) and protocol file are prepared

### 3.2 Running Standard Evaluation

To run the standard evaluation:

```bash
# Navigate to the baseline directory for your track (LA, PA, or DF)
cd baseline_TRACK

# Run the evaluation script
bash 01_eval.sh
```

By default, this will use the pre-trained model from the `__pretrained` directory.

Sources:
- [DF/Baseline-LFCC-LCNN/project/baseline_DF/01_eval.sh:1-20]()

## 4. Evaluation Process Internals

Behind the scenes, both evaluation methods ultimately call `main.py` with the `--inference` flag. The process follows these steps:

```mermaid
flowchart TB
    A["Input: Audio Files"] --> B["Create Test List<br>(.lst file)"]
    B --> C["Run main.py with<br>--inference flag"]
    C --> D["Load Pre-trained Model"]
    D --> E["Process Audio Files"]
    E --> F["Generate Scores"]
    F --> G["Extract Scores<br>from Log File"]
    G --> H["Final Score File<br>(fileid score)"]
    
    subgraph "main.py Inference Process"
        D
        E
        F
    end
```

### 4.1 Score File Format

The evaluation process generates a score file with the following format:

```
filename1 score1
filename2 score2
...
```

Where:
- `filename` is the audio file identifier
- `score` is the countermeasure score (higher values typically indicate bonafide speech)

Sources:
- [DF/Baseline-LFCC-LCNN/project/baseline_DF/01_eval.sh:16-18]()
- [DF/Baseline-LFCC-LCNN/project/baseline_DF/02_eval_alternative.sh:50-57]()

## 5. Using Alternative Evaluation Methods

### 5.1 Direct Inference

For more control over the evaluation process, you can directly use `main.py` with the appropriate arguments:

```bash
python main.py --inference --model-forward-with-file-name --trained-model PATH_TO_MODEL
```

Common arguments include:
- `--inference`: Enables inference mode
- `--model-forward-with-file-name`: Includes filenames in the output
- `--trained-model`: Specifies the trained model path
- `--module-config`: Specifies an alternative configuration module (used by `02_eval_alternative.sh`)

Sources:
- [DF/Baseline-LFCC-LCNN/project/baseline_DF/01_eval.sh:16-17]()
- [DF/Baseline-LFCC-LCNN/project/baseline_DF/02_eval_alternative.sh:50-55]()

## 6. Integration with Evaluation Package

After generating score files, these can be passed to the evaluation package to calculate performance metrics such as Equal Error Rate (EER) and minimum tandem Detection Cost Function (min t-DCF).

```mermaid
flowchart LR
    A["Model Evaluation"] --> B["Score File<br>(fileid score)"]
    B --> C["Evaluation Package"]
    D["ASV Scores<br>(optional)"] --> C
    E["Keys &<br>Meta-labels"] --> C
    
    C --> F["Pooled EER"]
    C --> G["Pooled min t-DCF"]
    C --> H["Decomposed EER"]
    C --> I["Decomposed min t-DCF"]
```

Sources:
- [DF/Baseline-LFCC-LCNN/project/baseline_DF/01_eval.sh:18]()
- [DF/Baseline-LFCC-LCNN/project/baseline_DF/02_eval_alternative.sh:57]()

## 7. Summary

The ASVspoof 2021 repository provides flexible methods for evaluating countermeasure models:

1. **Quick Evaluation**: Use `01_wrapper_eval.sh` or `02_eval_alternative.sh` for rapid evaluation without complex configuration.
2. **Standard Evaluation**: Use `01_eval.sh` with a pre-configured `config.py` file for more customized evaluation.

Both methods generate score files that can be processed by the evaluation package to compute performance metrics.

For detailed instructions on using the evaluation package and understanding the metrics, see [Evaluation Package](#3) and [Evaluation Metrics](#3.1).

---

# Page: ASVspoof Challenge Tracks

# ASVspoof Challenge Tracks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the three challenge tracks in the ASVspoof 2021 challenge: Logical Access (LA), Physical Access (PA), and Deepfake (DF). Each track represents different attack scenarios and conditions for speech spoofing detection. This page describes their general purposes, differences, and relationships to the evaluation framework. For detailed information about specific tracks, see the dedicated pages for [Logical Access](#5.1), [Physical Access](#5.2), and [Deepfake](#5.3).

## Introduction to ASVspoof Challenge Tracks

The ASVspoof 2021 challenge is structured around three distinct tracks, each addressing different types of spoofing attacks and scenarios. These tracks form the foundation for evaluating countermeasures in the context of automatic speaker verification (ASV) security.

```mermaid
graph TD
    A["ASVspoof 2021 Challenge"] --> B["Logical Access (LA)"]
    A --> C["Physical Access (PA)"]
    A --> D["Deepfake (DF)"]
    
    B --> E["Synthetic speech<br>and voice conversion"]
    C --> F["Replay attacks<br>through physical devices"]
    D --> G["Deepfake audio<br>in the wild"]
    
    H["Countermeasures<br>(CMs)"] --> B & C & D
    
    I["Evaluation<br>Framework"] --> B & C & D
    
    subgraph "Metrics"
        J["EER"]
        K["min t-DCF"]
    end
    
    I --- J & K
```

Sources: [README.md:9-14]()

## Track Characteristics

Each track in the ASVspoof 2021 challenge has distinct characteristics reflecting different real-world spoofing scenarios:

| Track | Attack Type | Environment | Main Focus | Challenge |
|-------|------------|-------------|------------|-----------|
| Logical Access (LA) | Speech synthesis & voice conversion | Direct system input | Detection of synthesized speech | Advancing speech synthesis technologies |
| Physical Access (PA) | Replay attacks | Physical acoustic environment | Detection of replayed speech | Environmental and channel variability |
| Deepfake (DF) | Manipulated audio | "In the wild" conditions | Detection of manipulated media | Diverse sources and unknown manipulation techniques |

The tracks are designed to address complementary aspects of the speech spoofing detection problem, covering both controlled laboratory conditions and real-world scenarios.

Sources: [README.md:9-14](), [README.md:27-31]()

## Track Datasets and Keys

Each track uses dedicated datasets with corresponding keys and meta-labels that allow for detailed performance evaluation:

```mermaid
graph LR
    A["Track Datasets<br>& Keys"] --> B["LA-keys-full.tar.gz"]
    A --> C["PA-keys-full.tar.gz"]
    A --> D["DF-keys-full.tar.gz"]
    
    B --> E["LA Dataset<br>Meta-labels"]
    C --> F["PA Dataset<br>Meta-labels"]
    D --> G["DF Dataset<br>Meta-labels"]
    
    E & F & G --> H["Decomposed<br>Evaluation"]
    
    subgraph "Evaluation Process"
        I["CM Scores"] --> J["evaluation_API"]
        K["ASV Scores<br>(optional)"] --> J
        E & F & G --> J
        J --> L["Track-specific<br>Results"]
    end
```

The datasets include both bonafide (genuine) speech samples and various types of spoofed speech specific to each track. The meta-labels enable evaluation across different conditions, providing a more nuanced assessment of countermeasure performance.

Sources: [README.md:25-33]()

## Baseline Countermeasures Across Tracks

All four baseline countermeasures are available for each of the three tracks, allowing for consistent comparison across different spoofing scenarios:

| Baseline CM | Implementation | Feature | Classifier | LA | PA | DF |
|-------------|----------------|---------|------------|----|----|-----|
| CQCC-GMM | Matlab & Python | CQCC | GMM | ✓ | ✓ | ✓ |
| LFCC-GMM | Matlab & Python | LFCC | GMM | ✓ | ✓ | ✓ |
| LFCC-LCNN | PyTorch | LFCC | LCNN (DNN) | ✓ | ✓ | ✓ |
| RawNet2 | PyTorch | Raw Audio | End-to-End DNN | ✓ | ✓ | ✓ |

This cross-track approach enables researchers to understand the generalization capabilities of different countermeasure techniques across varying attack scenarios.

Sources: [README.md:7-14]()

## Track Configuration and Evaluation

Each track has a specific configuration used in the evaluation process. These configurations are defined in the evaluation package and determine how the metrics are calculated for each track:

```mermaid
flowchart TD
    A["Track Configurations"] --> B["ConfigLA"]
    A --> C["ConfigPA"]
    A --> D["ConfigDF"]
    
    B & C & D --> E["evaluation_API"]
    
    F["CM Scores"] --> E
    G["Keys & Meta-labels"] --> E
    
    E --> H["compute_decomposed_mintdcf_eer"]
    
    H --> I["Pooled min t-DCF"]
    H --> J["Pooled EER"]
    H --> K["Decomposed min t-DCF"]
    H --> L["Decomposed EER"]
    
    subgraph "Track-specific Results"
        I & J & K & L
    end
```

The evaluation pipeline takes countermeasure scores and track-specific configurations to calculate various performance metrics. The decomposed metrics provide insights into system performance under different conditions within each track.

Sources: [README.md:16-23]()

## Evaluation Metrics Across Tracks

The ASVspoof challenge employs two primary metrics for evaluating countermeasure performance across all tracks:

1. **Equal Error Rate (EER)** - Measures the standalone performance of the countermeasure
2. **Minimum tandem Detection Cost Function (min t-DCF)** - Measures the performance of the countermeasure when used in tandem with an ASV system

These metrics are calculated both as pooled values (across all test data) and as decomposed values (for specific subsets of the data based on meta-labels) for each track.

```mermaid
graph TD
    A["Evaluation Metrics"] --> B["Equal Error Rate<br>(EER)"]
    A --> C["Minimum tandem Detection<br>Cost Function (min t-DCF)"]
    
    B --> D["Pooled EER"]
    B --> E["Decomposed EER<br>by Condition"]
    
    C --> F["Pooled min t-DCF"]
    C --> G["Decomposed min t-DCF<br>by Condition"]
    
    subgraph "Track LA"
        H["LA Conditions"]
        D & F --> I["LA Overall Performance"]
        E & G --> J["LA Detailed Performance"]
        H --> E & G
    end
    
    subgraph "Track PA"
        K["PA Conditions"]
        D & F --> L["PA Overall Performance"]
        E & G --> M["PA Detailed Performance"]
        K --> E & G
    end
    
    subgraph "Track DF"
        N["DF Conditions"]
        D & F --> O["DF Overall Performance"]
        E & G --> P["DF Detailed Performance"]
        N --> E & G
    end
```

Sources: [README.md:16-21](), [README.md:85-102]()

## Track Workflow and File Organization

The repository organizes files and resources by track, with specific directories and scripts for each:

```mermaid
graph TD
    A["ASVspoof 2021 Repository"] --> B["LA/<br>Logical Access Track"]
    A --> C["PA/<br>Physical Access Track"]
    A --> D["DF/<br>Deepfake Track"]
    A --> E["eval-package/<br>Evaluation Tools"]
    
    B & C & D --> F["00_download.sh<br>Download components"]
    B & C & D --> G["01_wrapper_eval.sh<br>Evaluate models"]
    B & C & D --> H["00_train.sh<br>Train models"]
    
    F --> I["Pre-trained Models<br>& Toy Dataset"]
    G --> J["Score Files"]
    H --> K["New CM Models"]
    
    J --> L["evaluation_API"]
    E --> L
    
    L --> M["Track-specific<br>Results"]
```

This organization allows researchers to work with each track independently while maintaining a consistent workflow across all tracks.

Sources: [README.md:7-14](), [README.md:16-23]()

## Summary

The ASVspoof 2021 challenge is organized into three distinct tracks (LA, PA, and DF), each addressing different spoofing attack scenarios. All tracks use the same set of baseline countermeasures and evaluation metrics, but with track-specific configurations and datasets. This structured approach enables comprehensive evaluation of spoofing countermeasures across a range of realistic scenarios, from synthetic speech to deepfakes "in the wild."

For detailed information about each track, please refer to the dedicated pages:
- [Logical Access (LA)](#5.1)
- [Physical Access (PA)](#5.2)
- [Deepfake (DF)](#5.3)

---

# Page: Logical Access (LA)

# Logical Access (LA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LA/Baseline-LFCC-LCNN/project/README](LA/Baseline-LFCC-LCNN/project/README)
- [README.md](README.md)

</details>



## Purpose and Scope

This document details the Logical Access (LA) track in the ASVspoof 2021 Challenge. The LA track focuses on detecting spoofed speech that is directly injected into speaker verification systems through digital interfaces, without passing through a physical acoustic channel. For information about the Physical Access track, see [Physical Access (PA)](#5.2), and for the Deepfake track, see [Deepfake (DF)](#5.3).

## LA Track Overview

Logical Access refers to attacks where synthetic speech is injected directly into a verification system's pipeline. These attacks typically involve speech generated by text-to-speech (TTS) systems, voice conversion (VC) technologies, or other speech synthesis methods.

```mermaid
graph TD
    A["Audio Input"] --> B["ASV System"]
    A --> C["Countermeasure (CM) System"]
    
    B --> D["Speaker Verification Score"]
    C --> E["Spoofing Detection Score"]
    
    D & E --> F["Decision Module"]
    F --> G["Accept/Reject Decision"]
    
    H["LA Attack Vectors"] --> |"Direct Digital Injection"| A
    
    subgraph "LA Attack Types"
        I["Text-to-Speech (TTS)"]
        J["Voice Conversion (VC)"]
        K["Hybrid Methods"]
    end
```

Sources: [README.md:9-14]()

## LA Dataset and Keys

The LA track uses specific datasets and evaluation protocols defined by challenge keys and meta-labels.

```mermaid
flowchart TD
    A["LA-keys-full.tar.gz"] --> B["Protocol Files"]
    B --> C["CM Development"]
    B --> D["CM Evaluation"]
    
    C --> E["Training Data"]
    C --> F["Development Data"]
    D --> G["Evaluation Data"]
    
    subgraph "Data Labels"
        H["Bona fide (1)"]
        I["Spoof (0)"]
    end
    
    J["Downloadable from ASVspoof Website"]
    J --> A
```

The LA keys and meta-labels can be downloaded from:
```
https://www.asvspoof.org/asvspoof2021/LA-keys-full.tar.gz
```

Sources: [README.md:25-33]()

## Baseline Countermeasure Models

Four baseline countermeasure models are provided for the LA track:

```mermaid
graph TD
    A["Audio Input"] --> B["Feature Extraction"]
    A --> C["Raw Audio"]
    
    B --> D["CQCC Features"]
    B --> E["LFCC Features"]
    
    D --> F["GMM Classifier"]
    E --> G["GMM Classifier"]
    E --> H["LCNN Classifier"]
    
    C --> I["RawNet2 DNN"]
    
    F --> J["CQCC-GMM Score"]
    G --> K["LFCC-GMM Score"]
    H --> L["LFCC-LCNN Score"]
    I --> M["RawNet2 Score"]
    
    J & K & L & M --> N["Spoofing Decision"]
```

Sources: [README.md:7-14]()

### CQCC-GMM
Extracts Constant Q Cepstral Coefficients (CQCC) features and uses a Gaussian Mixture Model (GMM) classifier to discriminate between bona fide and spoofed speech.

### LFCC-GMM
Extracts Linear Frequency Cepstral Coefficients (LFCC) features and uses a GMM classifier for detection.

### LFCC-LCNN
Extracts LFCC features and employs a Light Convolutional Neural Network (LCNN) for classification. The LFCC front-end uses a linear filter bank with maximum frequency set to 4kHz.

### RawNet2
An end-to-end deep neural network that processes raw audio without explicit feature extraction.

Sources: [LA/Baseline-LFCC-LCNN/project/README:110-114]()

## LA Directory Structure and Implementation

The LA track implementation has the following structure in the repository:

```mermaid
graph TD
    A["LA/"] --> B["Baseline-LFCC-LCNN/"]
    A --> C["Other baseline implementations"]
    
    B --> D["project/"]
    D --> E["baseline_LA/"]
    
    E --> F["00_train.sh"]
    E --> G["01_eval.sh"]
    E --> H["02_eval_alternative.sh"]
    E --> I["main.py"]
    E --> J["config.py"]
    E --> K["model.py"]
    E --> L["__pretrained/"]
    
    L --> M["trained_network.pt"]
```

The pre-trained models for the LA track were trained using the ASVspoof2019 LA train set.

Sources: [LA/Baseline-LFCC-LCNN/project/README:4-6](), [LA/Baseline-LFCC-LCNN/project/README:37-39]()

## LA Track Workflow

The workflow for the LA track involves model training, evaluation, and performance assessment:

```mermaid
flowchart TD
    A["Download Components"] --> B["00_download.sh"]
    B --> C["Pre-trained Models"]
    B --> D["Toy Dataset"]
    
    E["Evaluate Models"] --> F["01_wrapper_eval.sh"]
    F --> G["02_eval_alternative.sh"]
    G --> H["main.py + config.py"]
    
    I["Train New Models"] --> J["00_train.sh"]
    J --> H
    
    H --> K["Score Output Files"]
    K --> L["Evaluation Package"]
    L --> M["EER & min t-DCF Calculation"]
    
    N["LA Keys & Meta-labels"] --> L
```

Sources: [LA/Baseline-LFCC-LCNN/project/README:9-29]()

## Using the LA Baseline

### Evaluating with Pre-trained Models

To evaluate trials using pre-trained LA models:

1. Download pre-trained model and toy dataset:
   ```
   bash 00_download.sh
   ```

2. Run evaluation:
   ```
   bash 01_wrapper_eval.sh
   ```

This will generate score files for the evaluation data.

### Training New Models

To train new LA countermeasure models:

1. Download necessary components:
   ```
   bash 00_download.sh
   ```

2. Run training and evaluation script:
   ```
   bash 02_toy_example.sh
   ```

Sources: [LA/Baseline-LFCC-LCNN/project/README:9-29]()

## Score Format and Interpretation

The LA countermeasure output scores indicate how likely a trial contains bona fide (human) speech:

- Higher scores suggest greater likelihood of being genuine human speech
- In the implementation, bona fide trials are labeled as 1, and spoof trials as 0

Example score file format:
```
File_name score
LA_E_1066571 19.160793
```

Sources: [LA/Baseline-LFCC-LCNN/project/README:85-100]()

## Evaluation Methodology

The LA track uses two primary metrics:

1. **Equal Error Rate (EER)**: Measures the standalone performance of the countermeasure
2. **Minimum tandem Detection Cost Function (min t-DCF)**: Measures the performance when the countermeasure works alongside an ASV system

```mermaid
flowchart TD
    A["CM Scores"] --> B["evaluation_API"]
    C["ASV Scores (optional)"] --> B
    D["LA Keys & Meta-labels"] --> B
    
    B --> E["compute_eer"]
    B --> F["compute_tDCF"]
    
    E --> G["EER Result"]
    F --> H["min t-DCF Result"]
    
    G --> I["Performance Report"]
    H --> I
    
    subgraph "Configuration"
        J["ConfigLA"]
    end
    
    J --> B
```

The evaluation package can calculate both pooled metrics (across all conditions) and decomposed metrics (broken down by attack type).

Sources: [README.md:16-23]()

## Output Log Files

The evaluation process generates several log files:

- `log_train.txt`: Training progress and metrics
- `log_err.txt`: Error log containing training loss for each trial
- `log_eval.txt`: Evaluation process log
- `log_eval_score.txt`: Score of each trial extracted from evaluation log
- `log_eval_err.txt`: Error log for evaluation

These files provide detailed information about model performance and can be used for debugging or analysis.

Sources: [LA/Baseline-LFCC-LCNN/project/README:77-81]()

## Conclusion

The Logical Access track provides a framework for evaluating countermeasures against direct injection attacks on speaker verification systems. The repository includes pre-trained models, evaluation scripts, and a comprehensive evaluation package to assess countermeasure performance.

---

# Page: Physical Access (PA)

# Physical Access (PA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PA/Baseline-LFCC-LCNN/project/README](PA/Baseline-LFCC-LCNN/project/README)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the Physical Access (PA) track of the ASVspoof 2021 Challenge. Physical Access refers to scenarios where spoofed speech is played back through a physical device (such as a speaker) and then recorded by a microphone before being processed by an automatic speaker verification (ASV) system. This document details the PA track's characteristics, dataset, baseline countermeasures, configuration, and evaluation protocols. For information about other tracks, see [Logical Access (LA)](#5.1) or [Deepfake (DF)](#5.3).

Sources: [README.md:9-14](). [eval-package/README.md]()

## PA Attack Scenario

```mermaid
flowchart LR
    A["Spoofed Speech"] --> B["Physical Playback Device"]
    B --> C["Acoustic Environment"]
    C --> D["Recording Microphone"]
    D --> E["ASV System"]
    F["Countermeasure (CM)"] --> G["Accept/Reject Decision"]
    E --> G
```

The Physical Access (PA) track addresses replay attacks, where a previously recorded sample of bonafide speech is captured, stored, and later replayed through a loudspeaker in an attempt to fool an automatic speaker verification system. This attack scenario introduces additional acoustic artifacts due to:

1. Speaker playback characteristics
2. Recording device characteristics
3. Room and environmental acoustics
4. Microphone capture effects

Unlike Logical Access attacks which occur in the digital domain, PA attacks manifest in the physical acoustic domain, making them particularly challenging to detect as they involve real-world physical conditions.

Sources: [README.md:29-30]()

## PA Dataset Organization

```mermaid
flowchart TD
    A["PA Dataset"] --> B["Train Set"]
    A --> C["Development Set"]
    A --> D["Evaluation Set"]
    B --> E["Bonafide Utterances"]
    B --> F["Spoofed Utterances"]
    C --> G["Bonafide Utterances"]
    C --> H["Spoofed Utterances"]
    D --> I["Bonafide Utterances"]
    D --> J["Spoofed Utterances"]
    K["PA Keys and Metadata"] --> L["protocol.txt"]
    K --> M["Meta-labels"]
```

The PA track utilizes a dataset specifically designed to capture the acoustic characteristics of replay attacks. It contains:

- Audio files organized into train, development, and evaluation partitions
- A protocol file that maps each audio file to its class (bonafide or spoof)
- Meta-labels that provide additional information about recording conditions

The full set of keys and meta-labels for the PA track can be downloaded from:
`https://www.asvspoof.org/asvspoof2021/PA-keys-full.tar.gz`

Sources: [README.md:29-31](), [PA/Baseline-LFCC-LCNN/project/README:44-56]()

## Baseline Countermeasures for PA

The ASVspoof 2021 Challenge provides four baseline countermeasure systems for the PA track:

### 1. CQCC-GMM

```mermaid
flowchart LR
    A["Audio Input"] --> B["CQCC Feature Extraction"]
    B --> C["GMM Classifier"]
    C --> D["Bonafide/Spoof Score"]
```

Constant Q Cepstral Coefficients (CQCC) features are extracted from the input audio and classified using a Gaussian Mixture Model (GMM).

### 2. LFCC-GMM

```mermaid
flowchart LR
    A["Audio Input"] --> B["LFCC Feature Extraction"]
    B --> C["GMM Classifier"]
    C --> D["Bonafide/Spoof Score"]
```

Linear Frequency Cepstral Coefficients (LFCC) features are extracted from the input audio and classified using a Gaussian Mixture Model (GMM).

### 3. LFCC-LCNN

```mermaid
flowchart LR
    A["Audio Input"] --> B["LFCC Feature Extraction"]
    B --> C["Light CNN Classifier"]
    C --> D["Bonafide/Spoof Score"]
```

LFCC features are extracted and then processed by a Light Convolutional Neural Network (LCNN). For the PA track, the LFCC front-end uses a maximum frequency of 4kHz in the linear filter bank (rather than 8kHz).

### 4. RawNet2

```mermaid
flowchart LR
    A["Raw Audio Input"] --> B["RawNet2 End-to-End Model"]
    B --> C["Bonafide/Spoof Score"]
```

RawNet2 is an end-to-end deep neural network that processes raw audio waveforms directly without explicit feature extraction.

Sources: [README.md:9-14](), [PA/Baseline-LFCC-LCNN/project/README:110-113]()

## PA Code Organization

```mermaid
flowchart TD
    subgraph "PA Track"
        A["PA Directory"]
        A --> B["Baseline-CQCC-GMM"]
        A --> C["Baseline-LFCC-GMM"]
        A --> D["Baseline-LFCC-LCNN"]
        A --> E["Baseline-RawNet2"]
        
        D --> F["00_train.sh - Training Script"]
        D --> G["01_eval.sh - Evaluation Script"]
        D --> H["02_eval_alternative.sh - Alternative Eval"]
        D --> I["main.py - Main Function"]
        D --> J["config.py - Configuration"]
        D --> K["model.py - Model Definition"]
        D --> L["__pretrained/trained_network.pt - Pretrained Model"]
    end
    
    M["eval-package"] --> N["ASVspoof2021_eval_notebook.ipynb"]
    M --> O["PA-keys-full.tar.gz"]
```

The code for the PA track is organized in a dedicated directory, with separate subdirectories for each baseline countermeasure. The LFCC-LCNN baseline includes scripts for training and evaluation, configuration files, model definitions, and pretrained models. The evaluation package provides tools for computing performance metrics.

The pretrained models for the PA track were trained using the ASVspoof2019 PA training set.

Sources: [PA/Baseline-LFCC-LCNN/project/README:36-38](), [PA/Baseline-LFCC-LCNN/project/README:58-81](), [README.md:16-21]()

## PA Data Format and Scores

For the PA track, the countermeasure systems produce scores for each trial, with higher scores indicating a higher likelihood of the audio being bonafide (human speech). The score output format is:

```
File_name score
PA_E_1066571 19.160793
```

The target labels used in the code are:
- 0 for spoof (artificially generated/replayed speech)
- 1 for bonafide (genuine human speech)

Sources: [PA/Baseline-LFCC-LCNN/project/README:94-103]()

## Usage Workflow for PA

```mermaid
flowchart TD
    A["Download Components"] --> B["00_download.sh"]
    B --> C["Pretrained Models"]
    B --> D["Toy Dataset"]
    
    E["Evaluate Models"] --> F["01_wrapper_eval.sh"]
    F --> G["Specify Path to PA Trials"]
    F --> H["Specify Name for Trial Set"]
    F --> I["Specify Path to Trained Model"]
    
    J["Train New Models"] --> K["02_toy_example.sh"]
    K --> L["00_train.sh"]
    L --> M["main.py with config.py"]
    
    N["Assess Performance"] --> O["evaluation_API"]
    P["Score Files"] --> O
    Q["PA Keys & Meta-labels"] --> O
    O --> R["Compute min t-DCF & EER"]
    R --> S["Performance Metrics"]
```

The typical workflow for the PA track involves:

1. **Download components**:
   ```bash
   bash 00_download.sh
   ```

2. **Evaluate using pretrained models**:
   ```bash
   bash 01_wrapper_eval.sh
   ```
   This script provides a convenient way to evaluate trials in one folder by specifying the path to the folder, a name for the trial set, and the path to the trained model.

3. **Train new models and evaluate** (optional):
   ```bash
   bash 02_toy_example.sh
   ```
   This script demonstrates how to train and evaluate a model using the provided data.

4. **Assess performance** using the evaluation package to compute min t-DCF and EER metrics.

Note that the toy dataset provided with the repository is a small subset of the ASVspoof2019 LA database, used for demonstration purposes for all three tracks.

Sources: [PA/Baseline-LFCC-LCNN/project/README:9-40]()

## Evaluation Metrics

```mermaid
flowchart LR
    A["CM Score Files"] --> C["Evaluation API"]
    B["Optional ASV Score Files"] --> C
    D["PA Keys & Meta-labels"] --> C
    C --> E["compute_decomposed_mintdcf_eer"]
    C --> F["compute_tDCF_C012"]
    F --> E
    E --> G["Pooled min t-DCF"]
    E --> H["Pooled EER"]
    E --> I["Decomposed min t-DCF"]
    E --> J["Decomposed EER"]
```

The performance of PA countermeasures is evaluated using:

1. **Equal Error Rate (EER)**: The point where the false acceptance rate equals the false rejection rate.

2. **Minimum tandem Detection Cost Function (min t-DCF)**: A metric that combines the performance of both the countermeasure and an ASV system.

The evaluation package computes both pooled metrics (across all conditions) and decomposed metrics (for specific conditions). The full set of keys and meta-labels is required for comprehensive evaluation.

Sources: [README.md:16-31]()

## Key References

For more information about the Physical Access track and the ASVspoof 2021 Challenge, refer to:

1. ASVspoof 2021 summary paper: [https://arxiv.org/abs/2210.02437](https://arxiv.org/abs/2210.02437)
2. ASVspoof 2021 evaluation plan: [https://www.asvspoof.org/asvspoof2021/asvspoof2021_evaluation_plan.pdf](https://www.asvspoof.org/asvspoof2021/asvspoof2021_evaluation_plan.pdf)
3. Paper on t-DCF metric: [https://doi.org/10.1109/TASLP.2020.3009494](https://doi.org/10.1109/TASLP.2020.3009494)

Sources: [README.md:35-103]()

---

# Page: Deepfake (DF)

# Deepfake (DF)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DF/Baseline-LFCC-LCNN/project/README](DF/Baseline-LFCC-LCNN/project/README)
- [README.md](README.md)

</details>



## Purpose and Scope

The Deepfake (DF) track in ASVspoof 2021 focuses on the detection of synthesized speech generated using deepfake technologies. This document covers the baseline countermeasures provided for the DF track, their implementation, usage workflows, and evaluation methodologies. The DF track represents one of the three main tracks in the ASVspoof 2021 Challenge, specifically targeting deepfake speech detection.

For information about the other tracks, see:
- [Logical Access (LA)](#5.1)
- [Physical Access (PA)](#5.2)

## DF Track Overview

The DF track evaluates countermeasure (CM) systems' ability to detect artificial speech created using deep learning-based voice synthesis methods. Similar to the LA and PA tracks, the DF track provides four baseline countermeasure systems that serve as reference implementations.

### DF Track Position in ASVspoof 2021 Challenge

```mermaid
graph TD
    A["ASVspoof 2021 Repository"] --> B["LA Track"]
    A --> C["PA Track"]
    A --> D["DF Track"]
    
    D --> E["Baseline CMs"]
    D --> F["Evaluation Package"]
    
    E --> G["CQCC-GMM"]
    E --> H["LFCC-GMM"]
    E --> I["LFCC-LCNN"]
    E --> J["RawNet2"]
    
    F --> K["Keys and Meta-labels"]
    F --> L["min t-DCF Calculation"]
    F --> M["EER Calculation"]
```

Sources: [README.md:7-14](), [README.md:16-21]()

## Dataset and Resources

The DF track uses specific keys and meta-labels for evaluation. These can be downloaded from the ASVspoof website or through the provided scripts.

### Key Files and Resources

- **DF Keys and Meta-labels**: Available at `https://www.asvspoof.org/asvspoof2021/DF-keys-full.tar.gz` with MD5 hash `dabbc5628de4fcef53036c99ac7ab93a`
- **Toy Dataset**: A small subset of the ASVspoof2019 LA database, used for demonstration with all baseline systems
- **Pre-trained Models**: The baseline models for DF were trained using the ASVspoof2019 LA train set

Sources: [README.md:25-31](), [DF/Baseline-LFCC-LCNN/project/README:37-39]()

## Baseline Countermeasure Systems

The DF track provides four baseline countermeasure systems, each using different approaches to detect deepfake speech.

### Baseline CM Architecture and Processing Flow

```mermaid
graph LR
    A["Audio Input"] --> B["Feature Extraction Based CMs"]
    A --> C["End-to-End CM"]
    
    B --> D["CQCC Features"]
    B --> E["LFCC Features"]
    
    D --> F["GMM Classifier"]
    E --> G["GMM Classifier"]
    E --> H["LCNN Classifier"]
    
    C --> I["RawNet2"]
    
    F --> J["CQCC-GMM Score"]
    G --> K["LFCC-GMM Score"]
    H --> L["LFCC-LCNN Score"]
    I --> M["RawNet2 Score"]
    
    J & K & L & M --> N["Bonafide/Spoof Decision"]
```

Sources: [README.md:10-14](), [DF/Baseline-LFCC-LCNN/project/README:94-100]()

### CQCC-GMM and LFCC-GMM Baselines

These baselines use a traditional two-stage approach:
1. Feature extraction (CQCC or LFCC)
2. Classification with Gaussian Mixture Models (GMMs)

Both are implemented in Matlab and Python.

### LFCC-LCNN Baseline

The LFCC-LCNN baseline uses:
1. LFCC feature extraction with the maximum frequency of the linear filter bank set to 4kHz (not 8kHz)
2. Light Convolutional Neural Network (LCNN) classifier

This model architecture is detailed in a paper available at https://arxiv.org/abs/2103.11326.

### RawNet2 Baseline

RawNet2 is an end-to-end deep neural network that:
1. Operates directly on raw audio waveforms without explicit feature extraction
2. Uses a neural network architecture to learn discriminative features

Sources: [DF/Baseline-LFCC-LCNN/project/README:110-114]()

## DF Implementation Structure

The DF track implementation follows a specific file structure with organized scripts for training, evaluation, and configuration.

### File Organization

```mermaid
graph TD
    A["DF/"] --> B["Baseline-LFCC-LCNN/project/"]
    B --> C["baseline_DF/"]
    B --> D["00_download.sh"]
    B --> E["01_wrapper_eval.sh"]
    B --> F["02_toy_example.sh"]
    
    C --> G["00_train.sh"]
    C --> H["01_eval.sh"]
    C --> I["02_eval_alternative.sh"]
    C --> J["main.py"]
    C --> K["config.py"]
    C --> L["config_auto.py"]
    C --> M["model.py"]
    C --> N["__pretrained/trained_network.pt"]
```

Sources: [DF/Baseline-LFCC-LCNN/project/README:41-82]()

## Usage Workflow

The DF baseline systems provide a straightforward workflow for both evaluation and training.

### Quick Start Guide

1. Download pre-trained models and toy dataset:
   ```bash
   bash 00_download.sh
   ```

2. Evaluate trials using pre-trained models:
   ```bash
   bash 01_wrapper_eval.sh
   ```

3. Re-train the model and perform evaluation:
   ```bash
   bash 02_toy_example.sh
   ```

Note: If GPU memory is insufficient, reduce `--batch-size` in the training script (`00_train.sh`).

### Evaluation Workflow

```mermaid
flowchart TD
    A["Audio Trials"] --> B["baseline_DF/main.py"]
    B --> C["CM Scores File"]
    
    D["DF Keys and Meta-labels"] --> E["eval-package/"]
    C --> E
    
    E --> F["compute_tDCF_EER"]
    
    F --> G["min t-DCF Values"]
    F --> H["EER Values"]
```

Sources: [DF/Baseline-LFCC-LCNN/project/README:9-25](), [DF/Baseline-LFCC-LCNN/project/README:83-90]()

## Evaluation Methodology

### Metrics

The DF track uses two primary evaluation metrics:

1. **min t-DCF (tandem Detection Cost Function)**: 
   - Primary metric that evaluates the countermeasure in tandem with an ASV system
   - Considers both CM and ASV performance together

2. **EER (Equal Error Rate)**:
   - Secondary metric that evaluates the CM performance in isolation
   - The operating point where false acceptance rate equals false rejection rate

### Score Interpretation

The scores output by baseline systems follow this format:
```
File_name score
LA_E_1066571 19.160793
```

Where:
- Higher scores indicate greater likelihood of being bonafide (human) speech
- Lower scores indicate greater likelihood of being spoofed/fake speech
- The systems use 0 and 1 as target labels for spoof and bonafide trials, respectively

Sources: [DF/Baseline-LFCC-LCNN/project/README:94-103]()

## Data Preparation and Training

When using the DF baseline with custom datasets, proper data preparation is essential:

1. Dataset directory and configuration files must be prepared in advance
2. Examine the toy example in `DATA/toy_example` to understand the required format
3. Configuration is handled in `config.py` and track-specific settings

The training process creates several log files:
- `log_train.txt`: Training progress information
- `log_err.txt`: Error log (includes training loss per trial)
- `log_eval.txt`: Evaluation results
- `log_eval_score.txt`: Score for each evaluated trial

Sources: [DF/Baseline-LFCC-LCNN/project/README:23-36](), [DF/Baseline-LFCC-LCNN/project/README:71-82]()

## Summary

The DF track in ASVspoof 2021 provides a comprehensive framework for evaluating deepfake speech detection systems. With four baseline countermeasures, standardized evaluation metrics, and a well-defined workflow, researchers can develop and benchmark their own countermeasure systems against established baselines.

The track follows the overall design philosophy of ASVspoof 2021, using the same baseline countermeasure architectures as the LA and PA tracks, but with specific configurations and datasets relevant to deepfake speech detection.

Sources: [README.md:7-14](), [DF/Baseline-LFCC-LCNN/project/README:1-4]()