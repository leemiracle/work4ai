<!-- source: DeepWiki mcp.deepwiki.com · repo asvspoof-challenge/2021 · page 2 Baseline Countermeasures · fetched 2026-12-09 -->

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

