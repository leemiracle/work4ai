<!-- source: DeepWiki mcp.deepwiki.com · repo asvspoof-challenge/2021 · page 1 Overview · fetched 2026-12-09 -->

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

