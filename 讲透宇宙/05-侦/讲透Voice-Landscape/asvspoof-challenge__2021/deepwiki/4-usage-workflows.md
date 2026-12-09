<!-- source: DeepWiki mcp.deepwiki.com · repo asvspoof-challenge/2021 · page 4 Usage Workflows · fetched 2026-12-09 -->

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

