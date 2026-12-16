# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [imgs/pipeline.jpg](imgs/pipeline.jpg)

</details>



This document provides a comprehensive overview of the `pytorch-vsumm-reinforce` repository, a PyTorch implementation of deep reinforcement learning for unsupervised video summarization. The system uses the REINFORCE algorithm with a diversity-representativeness reward function to automatically generate video summaries without supervision.

The repository implements the approach described in "Deep Reinforcement Learning for Unsupervised Video Summarization with Diversity-Representativeness Reward" (AAAI'18). For detailed information about specific system components, see [Core Training System](#2), [System Architecture](#3), [Data Processing and Utilities](#4), and [Analysis and Visualization](#5).

## System Purpose and Architecture

The system trains a Deep Summarization Network (DSN) using reinforcement learning to select representative and diverse video segments for summarization. The core workflow involves training a recurrent neural network to output frame-level importance scores, sampling binary selection actions, computing rewards based on diversity and representativeness, and updating the policy using REINFORCE.

### High-Level System Architecture

```mermaid
graph TB
    subgraph "Data Layer"
        A["`eccv16_dataset_summe_google_pool5.h5`<br/>Video Features"]
        B["`create_split.py`<br/>Dataset Splitter"] 
        C["`summe_splits.json`<br/>Train/Test Splits"]
    end
    
    subgraph "Core RL Training"
        D["`main.py`<br/>Training Orchestrator"]
        E["`DSN`<br/>models.py"]
        F["`compute_reward()`<br/>rewards.py"]
        G["`generate_summary()`<br/>vsum_tools.py"]
    end
    
    subgraph "Analysis Pipeline"
        H["`parse_log.py`<br/>Training Curves"]
        I["`parse_json.py`<br/>Per-Video Analysis"]
        J["`visualize_results.py`<br/>Score Visualization"]
        K["`summary2video.py`<br/>Video Generation"]
    end
    
    subgraph "Utilities"
        L["`utils.py`<br/>Helper Functions"]
        M["`knapsack_ortools()`<br/>knapsack.py"]
    end
    
    A --> B
    B --> C
    A --> D
    C --> D
    D --> E
    E --> F
    F --> D
    D --> G
    G --> M
    
    D --> H
    D --> I
    D --> J
    D --> K
    
    D --> L
```

Sources: [README.md:1-88](), [main.py](), [models.py](), [rewards.py](), [vsum_tools.py](), [create_split.py]()

### Core Training Data Flow

```mermaid
flowchart TD
    A["`h5_dataset`<br/>Video Features"] --> B["`DSN.forward()`<br/>LSTM + Linear"]
    B --> C["`torch.bernoulli()`<br/>Action Sampling"]
    C --> D["`compute_reward()`<br/>rewards.py"]
    D --> E["`REINFORCE`<br/>Policy Gradient"]
    E --> B
    
    B --> F["`generate_summary()`<br/>Evaluation Mode"]
    F --> G["`knapsack_ortools()`<br/>Optimization"]
    G --> H["`evaluate()`<br/>F-score Metrics"]
    
    subgraph "Training Outputs"
        I["`log_train.txt`<br/>Training Logs"]
        J["`rewards.json`<br/>Reward History"]
        K["`model_epoch_X.pth.tar`<br/>Checkpoints"]
    end
    
    subgraph "Evaluation Outputs"
        L["`results.h5`<br/>Evaluation Results"]
        M["`summary.mp4`<br/>Video Files"]
    end
    
    E --> I
    D --> J
    E --> K
    H --> L
    L --> M
```

Sources: [main.py](), [models.py](), [rewards.py](), [vsum_tools.py](), [knapsack.py]()

## Key System Components

The system consists of several interconnected modules that handle different aspects of the video summarization pipeline:

| Component | File | Primary Classes/Functions | Purpose |
|-----------|------|---------------------------|---------|
| Training Orchestrator | `main.py` | `train()`, `evaluate()` | Coordinates training and evaluation workflows |
| Neural Network | `models.py` | `DSN` class | Implements the Deep Summarization Network |
| Reward Computation | `rewards.py` | `compute_reward()` | Calculates diversity and representativeness rewards |
| Summarization Tools | `vsum_tools.py` | `generate_summary()`, `evaluate()` | Summary generation and evaluation metrics |
| Data Preparation | `create_split.py` | `create_split()` | Creates train/test dataset splits |
| Analysis Tools | `parse_log.py`, `parse_json.py` | Visualization functions | Training progress analysis |
| Utilities | `utils.py`, `knapsack.py` | Helper functions | Common operations and optimization |

Sources: [README.md:28-77](), [main.py](), [models.py](), [rewards.py](), [vsum_tools.py]()

### Deep Summarization Network Architecture

The core neural network (`DSN` class in `models.py`) implements a recurrent architecture for processing sequential video features:

```mermaid
graph LR
    A["`Video Features`<br/>seq_len x feat_dim"] --> B["`Bidirectional LSTM/GRU`<br/>DSN.lstm/gru"]
    B --> C["`Linear Layer`<br/>DSN.linear"]
    C --> D["`Sigmoid Activation`<br/>torch.sigmoid()"]
    D --> E["`Frame Scores`<br/>Probability Distribution"]
    E --> F["`Bernoulli Sampling`<br/>torch.bernoulli()"]
    F --> G["`Binary Actions`<br/>Frame Selection"]
```

Sources: [models.py]()

## Reinforcement Learning Workflow

The system implements the REINFORCE algorithm with a specialized reward function for video summarization:

### Reward Function Components

```mermaid
graph TB
    subgraph "Reward Computation"
        A["`compute_reward()`<br/>rewards.py"] --> B["`Diversity Reward`<br/>Inter-segment Distance"]
        A --> C["`Representativeness Reward`<br/>Coverage Metric"]
    end
    
    subgraph "Diversity Calculation"
        B --> D["`pairwise_distances()`<br/>Feature Similarity"]
        D --> E["`Reward Scaling`<br/>Normalization"]
    end
    
    subgraph "Representativeness Calculation"  
        C --> F["`Selected vs Original`<br/>Feature Comparison"]
        F --> G["`Coverage Score`<br/>Representativeness"]
    end
    
    E --> H["`Combined Reward`<br/>Weighted Sum"]
    G --> H
```

Sources: [rewards.py]()

### Training and Evaluation Pipeline

The `main.py` orchestrates both training and evaluation phases with distinct workflows:

```mermaid
graph TD
    subgraph "Training Phase"
        A["`--mode train`<br/>Command Line"] --> B["`train() function`<br/>main.py"]
        B --> C["`DSN.forward()`<br/>Forward Pass"]
        C --> D["`Action Sampling`<br/>Bernoulli"]
        D --> E["`compute_reward()`<br/>Reward Calculation"]
        E --> F["`REINFORCE Update`<br/>Policy Gradient"]
        F --> C
    end
    
    subgraph "Evaluation Phase"
        G["`--evaluate flag`<br/>Command Line"] --> H["`evaluate() function`<br/>main.py"]
        H --> I["`generate_summary()`<br/>vsum_tools.py"]
        I --> J["`knapsack_ortools()`<br/>Optimization"]
        J --> K["`Evaluation Metrics`<br/>F-score, Precision, Recall"]
    end
    
    subgraph "Output Artifacts"
        L["`Model Checkpoints`<br/>.pth.tar files"]
        M["`Training Logs`<br/>log_train.txt"]
        N["`Results`<br/>results.h5"]
    end
    
    F --> L
    F --> M
    K --> N
```

Sources: [main.py](), [README.md:30-43]()

## Data Processing and Analysis

The system provides comprehensive tools for data preparation and result analysis:

### Data Preparation Workflow

The `create_split.py` module handles dataset partitioning for cross-validation:

```mermaid
graph LR
    A["`HDF5 Dataset`<br/>Video Features"] --> B["`create_split()`<br/>create_split.py"]
    B --> C["`Random Splits`<br/>--num-splits parameter"]
    C --> D["`JSON Output`<br/>Train/Test Keys"]
    D --> E["`main.py`<br/>Dataset Loading"]
```

Sources: [create_split.py](), [README.md:22-26]()

### Analysis and Visualization Tools

The repository includes several specialized analysis tools for monitoring training progress and evaluating results:

| Tool | Input | Output | Purpose |
|------|-------|--------|---------|
| `parse_log.py` | `log_train.txt` | `overall_reward.png` | Training progress visualization |
| `parse_json.py` | `rewards.json` | `epoch_reward_X.png` | Per-video reward analysis |
| `visualize_results.py` | `results.h5` | `score_X.png` | GT vs machine score comparison |
| `summary2video.py` | `results.h5` + frames | `summary.mp4` | Video generation from summaries |

Sources: [README.md:45-75](), [parse_log.py](), [parse_json.py](), [visualize_results.py](), [summary2video.py]()

The system provides a complete end-to-end pipeline for deep reinforcement learning-based video summarization, from data preparation through training to comprehensive analysis and visualization of results.

---

# Page: Core Training System

# Core Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)

</details>



## Purpose and Scope

The Core Training System serves as the central orchestrator for the entire deep reinforcement learning pipeline in the pytorch-vsumm-reinforce repository. This system manages both training and evaluation workflows, coordinating the neural network model, reward computation, and video summarization components through a unified command-line interface and training loop architecture.

For detailed information about the individual components orchestrated by this system, see [System Architecture](#3). For data preparation workflows, see [Dataset Preparation](#4.1). For analysis of training outputs, see [Analysis and Visualization](#5).

## System Architecture Overview

The Core Training System is implemented primarily in `main.py` and acts as the coordination layer between all major system components:

### Core Training System Flow

```mermaid
flowchart TD
    A["main()"] --> B["Argument Parsing"]
    B --> C["Dataset Loading"]
    C --> D["Model Initialization"]
    D --> E{"Evaluate Mode?"}
    
    E -->|Yes| F["evaluate()"]
    E -->|No| G["Training Loop"]
    
    G --> H["Episode Sampling"]
    H --> I["Reward Computation"]
    I --> J["REINFORCE Update"]
    J --> K["Baseline Update"]
    K --> L{"More Epochs?"}
    L -->|Yes| H
    L -->|No| M["Save Model"]
    M --> F
    
    F --> N["vsum_tools.generate_summary()"]
    N --> O["vsum_tools.evaluate_summary()"]
    O --> P["Results Output"]
    
    subgraph "Key Components"
        Q["DSN Model"]
        R["compute_reward()"]
        S["Bernoulli Distribution"]
        T["Adam Optimizer"]
    end
    
    H --> Q
    H --> S
    I --> R
    J --> T
```

Sources: [main.py:60-208]()

### Training System Components Integration

```mermaid
graph TB
    subgraph "main.py Training Orchestrator"
        A["main()"] 
        B["train_loop"]
        C["evaluate()"]
    end
    
    subgraph "External Dependencies"
        D["DSN from models.py"]
        E["compute_reward from rewards.py"]
        F["vsum_tools module"]
        G["h5py.File dataset"]
        H["torch.optim.Adam optimizer"]
        I["Bernoulli distribution"]
    end
    
    subgraph "Training Artifacts"
        J["rewards.json"]
        K["log_train.txt"]
        L["model_epochN.pth.tar"]
        M["result.h5"]
    end
    
    A --> B
    A --> C
    B --> D
    B --> E
    B --> H
    B --> I
    C --> F
    A --> G
    
    B --> J
    A --> K
    A --> L
    C --> M
```

Sources: [main.py:1-22](), [main.py:84-86](), [main.py:88](), [main.py:107-146](), [main.py:159-205]()

## Command-Line Interface

The system provides a comprehensive command-line interface through `argparse` with the following major parameter categories:

### Dataset Configuration
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--dataset` | str | required | Path to HDF5 dataset file |
| `--split` | str | required | Path to JSON split file |
| `--split-id` | int | 0 | Split index to use |
| `--metric` | str | required | Evaluation metric (tvsum/summe) |

### Model Architecture
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--input-dim` | int | 1024 | Input feature dimension |
| `--hidden-dim` | int | 256 | Hidden unit dimension of DSN |
| `--num-layers` | int | 1 | Number of RNN layers |
| `--rnn-cell` | str | lstm | RNN cell type |

### Training Parameters
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--lr` | float | 1e-05 | Learning rate |
| `--weight-decay` | float | 1e-05 | Weight decay rate |
| `--max-epoch` | int | 60 | Maximum training epochs |
| `--num-episode` | int | 5 | Episodes per training step |
| `--beta` | float | 0.01 | Summary length penalty weight |

Sources: [main.py:23-52]()

## Training Workflow

### Initialization Phase

The training system begins with comprehensive initialization:

1. **Environment Setup**: GPU configuration, random seed setting, and CUDA initialization [main.py:55-72]()
2. **Dataset Loading**: HDF5 dataset opening and split file parsing [main.py:74-82]()
3. **Model Creation**: DSN instantiation with specified architecture parameters [main.py:84-86]()
4. **Optimizer Setup**: Adam optimizer with learning rate scheduling [main.py:88-91]()

### Main Training Loop

The core training loop implements the REINFORCE algorithm with baseline estimation:

```mermaid
flowchart TD
    A["Epoch Start"] --> B["Shuffle Training Keys"]
    B --> C["For Each Video"]
    C --> D["Load Features"]
    D --> E["Forward Pass: model(seq)"]
    E --> F["Sample Actions: Bernoulli(probs)"]
    F --> G["Episode Loop"]
    
    G --> H["Sample Action"]
    H --> I["Compute Log Probability"]
    I --> J["Compute Reward"]
    J --> K["Calculate Expected Reward"]
    K --> L{"More Episodes?"}
    L -->|Yes| H
    L -->|No| M["Backward Pass"]
    
    M --> N["Update Baseline"]
    N --> O["Record Rewards"]
    O --> P{"More Videos?"}
    P -->|Yes| C
    P -->|No| Q["Next Epoch"]
    
    subgraph "Key Variables"
        R["probs: model output"]
        S["actions: sampled selections"]
        T["baselines: video baselines"]
        U["reward_writers: training history"]
    end
    
    E --> R
    F --> S
    N --> T
    O --> U
```

Sources: [main.py:113-143]()

### REINFORCE Implementation Details

The system implements REINFORCE with several key components:

1. **Action Sampling**: Uses `Bernoulli(probs)` to sample binary actions for frame selection [main.py:125]()
2. **Cost Function**: Combines expected reward and summary length penalty [main.py:124](), [main.py:132]()
3. **Baseline Updates**: Exponential moving average with α=0.1 [main.py:139]()
4. **Gradient Clipping**: Clips gradients to norm 5.0 to prevent instability [main.py:137]()

Sources: [main.py:124-140]()

## Evaluation Workflow

### Evaluation Process

The evaluation system processes test videos to generate performance metrics:

```mermaid
flowchart TD
    A["evaluate() Function"] --> B["Set Model to Eval Mode"]
    B --> C["For Each Test Video"]
    C --> D["Load Video Features"]
    D --> E["Forward Pass: model(seq)"]
    E --> F["Extract Probabilities"]
    F --> G["Load Video Metadata"]
    
    G --> H["vsum_tools.generate_summary()"]
    H --> I["vsum_tools.evaluate_summary()"]
    I --> J["Record F-score"]
    J --> K{"Save Results?"}
    K -->|Yes| L["Save to result.h5"]
    K -->|No| M{"More Videos?"}
    L --> M
    M -->|Yes| C
    M -->|No| N["Calculate Average F-score"]
    
    subgraph "Metadata Required"
        O["change_points"]
        P["n_frames"]
        Q["n_frame_per_seg"]
        R["picks"]
        S["user_summary"]
    end
    
    G --> O
    G --> P
    G --> Q
    G --> R
    G --> S
```

Sources: [main.py:159-205]()

### Evaluation Metrics

The system supports two evaluation protocols:
- **TVSum**: Uses average F-score across all user annotations
- **SumMe**: Uses maximum F-score across all user annotations

The evaluation process generates:
1. **F-scores**: Per-video performance metrics [main.py:185-186]()
2. **Machine Summaries**: Binary frame selection vectors [main.py:184]()
3. **Results File**: HDF5 file containing scores and summaries [main.py:191-195]()

Sources: [main.py:164](), [main.py:168-200]()

## Key System Properties

### Memory Management
- Uses `torch.no_grad()` context during evaluation to reduce memory usage [main.py:161]()
- Implements proper dataset closure with `dataset.close()` [main.py:157]()

### Logging and Monitoring
- Redirects stdout to log files for training/evaluation sessions [main.py:62-64]()
- Records detailed training progress including epoch rewards [main.py:143]()
- Saves comprehensive reward history in JSON format [main.py:145]()

### Model Persistence
- Supports model resumption from checkpoints [main.py:92-96]()
- Saves final model state after training completion [main.py:152-155]()
- Handles both GPU and CPU model state extraction [main.py:152]()

Sources: [main.py:61-64](), [main.py:92-96](), [main.py:152-157]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models.py](models.py)
- [rewards.py](rewards.py)
- [vsum_tools.py](vsum_tools.py)

</details>



This document provides a comprehensive overview of the key architectural components that comprise the pytorch-vsumm-reinforce video summarization system. It covers the three primary subsystems: the Deep Summarization Network (DSN), the reward computation system, and the video summarization tools that work together to implement deep reinforcement learning for unsupervised video summarization.

For detailed implementation information about the neural network architecture, see [Deep Summarization Network (DSN)](#3.1). For comprehensive coverage of reward computation mechanisms, see [Reward System](#3.2). For video summarization algorithms and evaluation metrics, see [Video Summarization Tools](#3.3). For information about the main training orchestrator that coordinates these components, see [Core Training System](#2).

## Architecture Overview

The system implements a reinforcement learning approach to video summarization with three core architectural components that work in concert:

```mermaid
graph TB
    subgraph "Input Layer"
        A[VideoFeatures] --> B["Feature Sequences<br/>(seq_len, dim)"]
        C[ChangePoints] --> D["Segment Boundaries<br/>(cps)"]
    end
    
    subgraph "Deep Summarization Network"
        B --> E[DSN]
        E --> F["LSTM/GRU<br/>(bidirectional)"]
        F --> G["Linear Layer<br/>(fc)"]
        G --> H["Sigmoid<br/>(importance scores)"]
    end
    
    subgraph "Reward System" 
        H --> I[compute_reward]
        I --> J["Diversity Reward<br/>(reward_div)"]
        I --> K["Representativeness Reward<br/>(reward_rep)"]
        J --> L["Combined Reward<br/>(reward)"]
        K --> L
    end
    
    subgraph "Summary Generation"
        H --> M[generate_summary]
        D --> M
        M --> N["knapsack_dp<br/>(optimization)"]
        N --> O["Binary Summary<br/>(keyshot selection)"]
    end
    
    subgraph "Evaluation"
        O --> P[evaluate_summary]
        Q["Ground Truth<br/>(user_summary)"] --> P
        P --> R["Metrics<br/>(F-score, Precision, Recall)"]
    end
    
    L --> E
```

**System Architecture Overview**
*Sources: models.py, rewards.py, vsum_tools.py*

## Core Components

### Deep Summarization Network (DSN)

The `DSN` class in [models.py:7-21]() serves as the primary neural network architecture. It implements a bidirectional recurrent neural network that processes video feature sequences and outputs importance scores for each frame.

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| **RNN Layer** | `nn.LSTM` or `nn.GRU` | Processes sequential video features bidirectionally |
| **Linear Layer** | `nn.Linear(hid_dim*2, 1)` | Maps RNN hidden states to scalar importance scores |
| **Activation** | `F.sigmoid` | Normalizes outputs to [0,1] probability range |

The network architecture is configurable with parameters for input dimensions (`in_dim=1024`), hidden dimensions (`hid_dim=256`), number of layers (`num_layers=1`), and cell type (`cell='lstm'` or `'gru'`).

*Sources: models.py:7-21*

### Reward Computation System

The reward system implements a dual-component reward function through the `compute_reward` function in [rewards.py:4-56](). This system drives the reinforcement learning process by evaluating the quality of frame selections.

```mermaid
graph LR
    A["Feature Sequence<br/>(seq)"] --> B[compute_reward]
    C["Action Sequence<br/>(actions)"] --> B
    
    B --> D["Diversity Reward<br/>(reward_div)"]
    B --> E["Representativeness Reward<br/>(reward_rep)"]
    
    D --> F["Combined Reward<br/>(reward = (div + rep) * 0.5)"]
    E --> F
    
    subgraph "Diversity Computation"
        G["Dissimilarity Matrix<br/>(dissim_mat)"] --> D
        H["Temporal Distance Filter<br/>(temp_dist_thre=20)"] --> D
    end
    
    subgraph "Representativeness Computation"
        I["Distance Matrix<br/>(dist_mat)"] --> E
        J["Minimum Distance<br/>(closest frame)"] --> E
    end
```

**Reward System Components**
*Sources: rewards.py:4-56*

The reward computation handles several key aspects:

| Reward Type | Computation | Purpose |
|-------------|-------------|---------|
| **Diversity** | `dissim_submat.sum() / (num_picks * (num_picks - 1.))` | Penalizes redundant frame selections |
| **Representativeness** | `torch.exp(-dist_mat.mean())` | Rewards selections that represent the full video |
| **Temporal Filtering** | `temp_dist_thre=20` | Ignores distant temporal similarities |

*Sources: rewards.py:29-54*

### Video Summarization Tools

The `vsum_tools.py` module provides the core algorithms for generating and evaluating video summaries. It bridges the gap between neural network outputs and final video summaries.

```mermaid
graph TB
    subgraph "Summary Generation Pipeline"
        A["Importance Scores<br/>(ypred)"] --> B[generate_summary]
        C["Change Points<br/>(cps)"] --> B
        D["Frame Positions<br/>(positions)"] --> B
        
        B --> E["Segment Scoring<br/>(seg_score calculation)"]
        E --> F["Optimization Method<br/>(method='knapsack'/'rank')"]
        F --> G[knapsack_dp]
        F --> H["Ranking Selection<br/>(np.argsort)"]
        G --> I["Binary Summary<br/>(keyshot selection)"]
        H --> I
    end
    
    subgraph "Evaluation Pipeline"
        I --> J[evaluate_summary]
        K["Ground Truth<br/>(user_summary)"] --> J
        J --> L["Precision<br/>(overlap/machine_sum)"]
        J --> M["Recall<br/>(overlap/gt_sum)"] 
        J --> N["F-Score<br/>(2*prec*rec/(prec+rec))"]
    end
```

**Video Summarization Pipeline**
*Sources: vsum_tools.py:5-113*

The summarization tools implement two primary functions:

| Function | Input Parameters | Output | Purpose |
|----------|------------------|--------|---------|
| `generate_summary` | `ypred`, `cps`, `n_frames`, `nfps`, `positions` | Binary summary vector | Converts importance scores to keyshot selections |
| `evaluate_summary` | `machine_summary`, `user_summary` | F-score, precision, recall | Compares machine summary against ground truth |

*Sources: vsum_tools.py:5-61, vsum_tools.py:63-113*

## Component Interactions

The architectural components interact through a well-defined data flow that implements the reinforcement learning training loop:

```mermaid
sequenceDiagram
    participant Features as "Video Features"
    participant DSN as "DSN Model"
    participant Actions as "Action Sampling"
    participant Rewards as "compute_reward"
    participant Summary as "generate_summary" 
    participant Eval as "evaluate_summary"
    
    Features->>DSN: Forward pass (seq)
    DSN->>Actions: Importance scores (p)
    Actions->>Rewards: Binary actions
    Features->>Rewards: Feature sequences
    Rewards->>DSN: Reward signal (REINFORCE)
    
    Note over DSN, Rewards: Training Loop
    
    DSN->>Summary: Final importance scores
    Summary->>Eval: Binary summary
    Eval->>Summary: Performance metrics
```

**Component Interaction Sequence**
*Sources: models.py:18-21, rewards.py:4-56, vsum_tools.py:5-61*

The system maintains clear separation of concerns:

- **DSN** focuses solely on learning to predict frame importance
- **Reward System** evaluates selection quality without knowledge of network internals  
- **Summarization Tools** handle optimization and evaluation independently of the learning process

This modular design enables flexible experimentation with different network architectures, reward formulations, and summarization strategies while maintaining system coherence.

*Sources: models.py, rewards.py, vsum_tools.py*

---

# Page: Deep Summarization Network (DSN)

# Deep Summarization Network (DSN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models.py](models.py)

</details>



This document covers the neural network architecture that serves as the core policy network in the reinforcement learning video summarization system. The DSN (Deep Summarization Network) is responsible for processing video frame features and generating frame-level importance scores that guide the video summarization process.

For information about how the DSN integrates with the reward computation system, see [Reward System](#3.2). For details on the complete training pipeline, see [Core Training System](#2).

## Architecture Overview

The DSN implements a straightforward yet effective neural network architecture consisting of a bidirectional recurrent layer followed by a linear projection layer. The network processes sequential video features and outputs probability scores indicating the importance of each frame for inclusion in the video summary.

### Network Architecture Diagram

```mermaid
graph TD
    A[Input:"Video Features<br/>(batch_size, seq_len, in_dim)"] --> B[RNN:"Bidirectional LSTM/GRU<br/>(hid_dim, num_layers)"]
    B --> C[Hidden:"Concatenated Hidden States<br/>(batch_size, seq_len, hid_dim*2)"]
    C --> D[Linear:"Fully Connected Layer<br/>(hid_dim*2 -> 1)"]
    D --> E[Sigmoid:"Activation Function"]
    E --> F[Output:"Frame Probabilities<br/>(batch_size, seq_len, 1)"]
    
    style A fill:#f9f9f9
    style F fill:#f9f9f9
    style B fill:#e8f4fd
    style D fill:#e8f4fd
    style E fill:#fff2e8
```

Sources: [models.py:7-21]()

## Network Components

### Recurrent Layer Configuration

The DSN uses either LSTM or GRU cells configured as bidirectional networks to capture both forward and backward temporal dependencies in video sequences. The bidirectional configuration doubles the effective hidden dimension, allowing the network to consider context from both past and future frames when computing importance scores.

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `cell` | RNN cell type (`'lstm'` or `'gru'`) | `'lstm'` |
| `in_dim` | Input feature dimension | `1024` |
| `hid_dim` | Hidden state dimension (per direction) | `256` |
| `num_layers` | Number of stacked RNN layers | `1` |
| `bidirectional` | Enable bidirectional processing | `True` |
| `batch_first` | Input tensor format | `True` |

### Linear Projection Layer

The linear layer maps the concatenated bidirectional hidden states (dimension `hid_dim*2`) to a single scalar value per frame. This scalar represents the raw importance score before normalization.

### Activation Function

The network applies sigmoid activation to convert raw scores into probability values between 0 and 1, representing the likelihood that each frame should be included in the video summary.

Sources: [models.py:9-16](), [models.py:18-21]()

## Forward Pass Data Flow

The forward pass processes video features through the following sequence:

```mermaid
flowchart LR
    subgraph Input
        A[x:"(batch_size, seq_len, in_dim)"]
    end
    
    subgraph RNN_Processing
        B[self.rnn:"LSTM/GRU Layer"]
        C[h:"Hidden States<br/>(batch_size, seq_len, hid_dim*2)"]
    end
    
    subgraph Output_Generation
        D[self.fc:"Linear Layer"]
        E[F.sigmoid:"Sigmoid Activation"]
        F[p:"Frame Probabilities<br/>(batch_size, seq_len, 1)"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

The forward method implementation follows this exact sequence: RNN processing extracts hidden representations, the linear layer generates raw scores, and sigmoid activation produces normalized probabilities.

Sources: [models.py:18-21]()

## Integration with Reinforcement Learning

### DSN in the RL Training Pipeline

The DSN serves as the policy network in the REINFORCE algorithm, where the output probabilities parameterize Bernoulli distributions used for action sampling during training.

```mermaid
graph TD
    subgraph Video_Processing
        A[Video:"HDF5 Features"] --> B[DSN:"Neural Network"]
    end
    
    subgraph Policy_Network
        B --> C[Probabilities:"Frame Importance Scores"]
        C --> D[Bernoulli:"Action Distribution"]
        D --> E[Actions:"Binary Frame Selection"]
    end
    
    subgraph RL_Loop
        E --> F[Reward:"Diversity + Representativeness"]
        F --> G[REINFORCE:"Policy Gradient Update"]
        G --> B
    end
    
    subgraph Summary_Generation
        C --> H[vsum_tools:"Knapsack Optimization"]
        H --> I[Summary:"Final Video Summary"]
    end
```

### Model Instantiation and Usage

The DSN class is instantiated with configurable parameters and integrates seamlessly with PyTorch's automatic differentiation system for gradient-based training.

| Usage Context | Configuration | Purpose |
|---------------|---------------|---------|
| Training | Gradient computation enabled | Policy network updates via REINFORCE |
| Evaluation | Inference mode | Deterministic summary generation |
| Summary Generation | Probability extraction | Input to knapsack optimization |

Sources: [models.py:7-21]()

## Configuration Options

### Cell Type Selection

The network supports both LSTM and GRU cell types, with LSTM as the default choice. The selection affects memory capacity and computational efficiency:

- **LSTM**: Better long-term memory retention, higher computational cost
- **GRU**: Faster computation, simpler architecture, competitive performance

### Dimension Scaling

The `hid_dim` parameter controls the representational capacity of the network. Larger values increase model capacity but also computational requirements and potential overfitting risk.

### Layer Depth

The `num_layers` parameter allows stacking multiple RNN layers for increased model complexity, though the default single-layer configuration often provides sufficient performance for video summarization tasks.

Sources: [models.py:9-16]()

---

# Page: Reward System

# Reward System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rewards.py](rewards.py)

</details>



This document covers the reward computation mechanism that drives the reinforcement learning process in the video summarization system. The reward system evaluates the quality of frame selections by computing diversity and representativeness scores, which guide the Deep Summarization Network training through the REINFORCE algorithm.

For information about the neural network architecture that uses these rewards, see [Deep Summarization Network (DSN)](#3.1). For details about the training orchestration, see [Core Training System](#2).

## Overview

The reward system is implemented as a single function `compute_reward` in [rewards.py:4-56]() that evaluates the quality of video frame selections. The system computes two complementary reward components that are combined to form the final reward signal:

| Reward Component | Purpose | Mathematical Basis |
|-----------------|---------|-------------------|
| Diversity Reward | Encourages selection of dissimilar frames | Cosine dissimilarity matrix |
| Representativeness Reward | Ensures coverage of original video content | Euclidean distance minimization |

The reward function operates on feature sequences and binary action sequences, returning a scalar reward value that indicates the quality of the frame selection.

**Reward System Architecture**

```mermaid
graph TD
    A["seq: Feature Sequence"] --> C["compute_reward()"]
    B["actions: Binary Actions"] --> C
    
    C --> D["pick_idxs: Selected Indices"]
    D --> E["Diversity Computation"]
    D --> F["Representativeness Computation"]
    
    E --> G["dissim_mat: Dissimilarity Matrix"]
    E --> H["reward_div: Diversity Reward"]
    
    F --> I["dist_mat: Distance Matrix"]
    F --> J["reward_rep: Representativeness Reward"]
    
    H --> K["Combined Reward"]
    J --> K
    K --> L["Final Scalar Reward"]
    
    M["ignore_far_sim"] --> E
    N["temp_dist_thre"] --> E
    O["use_gpu"] --> C
```

Sources: [rewards.py:4-56]()

## Diversity Reward Computation

The diversity reward encourages the selection of frames that are dissimilar to each other, preventing redundant selections. The computation follows these steps:

1. **Normalization**: Feature vectors are L2-normalized [rewards.py:34]()
2. **Dissimilarity Matrix**: Computed as `1 - cosine_similarity` [rewards.py:35]()
3. **Submatrix Extraction**: Only selected frame pairs are considered [rewards.py:36]()
4. **Temporal Filtering**: Optionally ignores distant frame similarities [rewards.py:37-41]()
5. **Average Dissimilarity**: Final diversity score [rewards.py:42]()

**Diversity Reward Computational Flow**

```mermaid
flowchart TD
    A["normed_seq = _seq / _seq.norm()"] --> B["dissim_mat = 1 - matmul(normed_seq, normed_seq.t())"]
    B --> C["dissim_submat = dissim_mat[pick_idxs, pick_idxs]"]
    
    D["ignore_far_sim = True"] --> E{"Temporal Distance Check"}
    E -->|"dist > temp_dist_thre"| F["dissim_submat[far_pairs] = 1.0"]
    E -->|"dist <= temp_dist_thre"| G["Keep Original Values"]
    
    C --> H["reward_div = dissim_submat.sum() / (num_picks * (num_picks - 1))"]
    F --> H
    G --> H
    
    I["num_picks == 1"] --> J["reward_div = 0"]
    I --> H
```

Sources: [rewards.py:29-42]()

### Special Cases

- **Single Selection**: When only one frame is selected (`num_picks == 1`), diversity reward is set to zero [rewards.py:30-32]()
- **No Selection**: When no frames are selected (`num_picks == 0`), total reward is zero [rewards.py:20-24]()
- **Temporal Distance Filtering**: When `ignore_far_sim=True`, frame pairs separated by more than `temp_dist_thre` frames are assigned maximum dissimilarity [rewards.py:37-41]()

## Representativeness Reward Computation

The representativeness reward ensures that selected frames adequately represent the content of the entire video sequence. It measures how well the selected frames cover the feature space of all frames.

**Representativeness Computation Process**

```mermaid
graph TD
    A["_seq: All Frame Features"] --> B["dist_mat: Pairwise Distances"]
    B --> C["dist_mat = pow(_seq, 2).sum().expand()"]
    C --> D["dist_mat = dist_mat + dist_mat.t()"]
    D --> E["dist_mat.addmm_(-2, _seq, _seq.t())"]
    
    F["pick_idxs: Selected Indices"] --> G["dist_mat = dist_mat[:, pick_idxs]"]
    E --> G
    
    G --> H["min_distances = dist_mat.min(1)[0]"]
    H --> I["mean_min_distance = min_distances.mean()"]
    I --> J["reward_rep = exp(-mean_min_distance)"]
```

Sources: [rewards.py:44-51]()

The representativeness reward computation involves:

1. **Distance Matrix Construction**: Euclidean distances between all frame pairs [rewards.py:45-47]()
2. **Selected Frame Distances**: Extract distances to selected frames only [rewards.py:48]()
3. **Minimum Distance Per Frame**: Find closest selected frame for each frame [rewards.py:49]()
4. **Exponential Reward**: Apply exponential decay to mean minimum distance [rewards.py:51]()

## Reward Combination and Output

The final reward combines diversity and representativeness components with equal weighting:

```python
reward = (reward_div + reward_rep) * 0.5
```

This combination is implemented at [rewards.py:54]() and ensures that both aspects of summary quality are equally important during training.

**Final Reward Integration**

```mermaid
graph LR
    A["reward_div: Diversity Score"] --> C["Combined Reward"]
    B["reward_rep: Representativeness Score"] --> C
    C --> D["reward = (reward_div + reward_rep) * 0.5"]
    D --> E["Return Scalar Reward"]
    
    F["use_gpu"] --> G["GPU Memory Transfer"]
    G --> E
```

Sources: [rewards.py:54]()

## Implementation Parameters

The reward function accepts several configuration parameters that affect computation:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ignore_far_sim` | bool | True | Whether to ignore temporal distant similarities |
| `temp_dist_thre` | int | 20 | Threshold for temporal distance filtering |
| `use_gpu` | bool | False | Whether to perform computations on GPU |

### GPU Support

The function supports GPU computation through the `use_gpu` parameter. When enabled, reward tensors are moved to CUDA memory [rewards.py:23]() and [rewards.py:32]().

### Temporal Distance Filtering

When `ignore_far_sim=True`, the system assumes that frames separated by more than `temp_dist_thre` positions are automatically dissimilar. This prevents the model from being penalized for selecting frames that are far apart temporally but might be similar in content [rewards.py:37-41]().

Sources: [rewards.py:4-56]()

---

# Page: Video Summarization Tools

# Video Summarization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [knapsack.py](knapsack.py)
- [vsum_tools.py](vsum_tools.py)

</details>



This document covers the video summarization utilities that convert neural network predictions into binary summary vectors and evaluate their quality against ground truth summaries. These tools provide the core algorithms for segment selection and performance assessment in the reinforcement learning pipeline. For information about the neural network that generates the predictions, see [Deep Summarization Network (DSN)](#3.1). For details about the reward computation that uses these evaluation metrics, see [Reward System](#3.2).

## Summary Generation System

The summary generation system transforms importance scores from the neural network into binary summary vectors through two primary methods: knapsack optimization and ranking-based selection. The core function `generate_summary()` handles this conversion process.

### Summary Generation Algorithm

```mermaid
flowchart TD
    A["ypred (importance scores)"] --> B["generate_summary()"]
    C["cps (change points)"] --> B
    D["positions (frame positions)"] --> B
    E["nfps (frames per segment)"] --> B
    
    B --> F["Frame Score Assignment"]
    F --> G["Segment Score Computation"]
    G --> H{"method == 'knapsack'?"}
    
    H -->|Yes| I["knapsack_dp()"]
    H -->|No| J["Ranking Selection"]
    
    I --> K["Segment Selection"]
    J --> K
    K --> L["Binary Summary Vector"]
    
    M["proportion (summary length)"] --> B
    N["limits (frame budget)"] --> I
    N --> J
```

The algorithm operates in several phases:

1. **Frame Score Assignment** - Maps predicted importance scores to individual frames based on their positions in the original video [vsum_tools.py:18-28]()
2. **Segment Score Computation** - Averages frame scores within each video segment defined by change points [vsum_tools.py:30-34]()  
3. **Segment Selection** - Chooses segments using either knapsack optimization or ranking method [vsum_tools.py:38-49]()
4. **Binary Vector Generation** - Creates final binary summary vector indicating selected frames [vsum_tools.py:51-61]()

### Selection Methods

| Method | Algorithm | Optimization Goal | Implementation |
|--------|-----------|-------------------|----------------|
| `knapsack` | Dynamic Programming | Maximize value within capacity constraint | `knapsack_dp()` from `knapsack.py` |
| `rank` | Greedy Selection | Select highest-scoring segments first | Simple ranking with capacity check |

The knapsack method provides optimal segment selection by treating each segment as an item with value (importance score) and weight (number of frames), while the ranking method uses a simpler greedy approach.

**Sources:** [vsum_tools.py:5-61]()

## Evaluation System

The evaluation system compares machine-generated summaries against human-annotated ground truth summaries using standard information retrieval metrics.

### Evaluation Metrics Computation

```mermaid
flowchart TD
    A["machine_summary (binary vector)"] --> B["evaluate_summary()"]
    C["user_summary (ground truth)"] --> B
    
    B --> D["Binarization Process"]
    D --> E["Length Alignment"]
    E --> F["Per-User Comparison Loop"]
    
    F --> G["Overlap Calculation"]
    G --> H["Precision = overlap / machine_sum"]
    G --> I["Recall = overlap / gt_sum"]
    H --> J["F-score = 2*P*R/(P+R)"]
    I --> J
    
    J --> K{"eval_metric == 'avg'?"}
    K -->|Yes| L["Average Across Users"]
    K -->|No| M["Maximum Across Users"]
    
    L --> N["Final Metrics (F-score, Precision, Recall)"]
    M --> N
```

The evaluation process handles multiple human annotators and provides two aggregation strategies:

- **Average (`avg`)** - Computes mean performance across all human summaries [vsum_tools.py:103-106]()
- **Maximum (`max`)** - Takes best performance against any human summary [vsum_tools.py:107-111]()

### Metric Calculations

For each user summary, the system computes:

- **Precision** = `overlap_duration / (machine_summary.sum() + 1e-8)` 
- **Recall** = `overlap_duration / (gt_summary.sum() + 1e-8)`
- **F-score** = `(2 * precision * recall) / (precision + recall)`

The overlap duration represents the number of frames selected by both machine and human annotators [vsum_tools.py:92-98]().

**Sources:** [vsum_tools.py:63-113]()

## Knapsack Optimization

The knapsack optimization solver provides optimal segment selection for video summary generation using dynamic programming.

### Knapsack Algorithm Implementation

```mermaid
flowchart TD
    A["values (segment scores)"] --> B["knapsack_dp()"]
    C["weights (segment lengths)"] --> B
    D["n_items (number of segments)"] --> B
    E["capacity (frame budget)"] --> B
    
    B --> F["Input Validation"]
    F --> G["DP Table Initialization"]
    G --> H["Dynamic Programming Loop"]
    
    H --> I["table[i,w] = max(include, exclude)"]
    I --> J["keep[i,w] = selection decision"]
    J --> K["Backtrack Solution"]
    K --> L["picks (selected segment indices)"]
    
    M["check_inputs()"] --> F
```

### Algorithm Characteristics

| Property | Value | Description |
|----------|-------|-------------|
| Time Complexity | O(nW) | n = segments, W = capacity |
| Space Complexity | O(nW) | DP table storage |
| Problem Type | 0/1 Knapsack | Each segment selected once or not at all |
| Solution Quality | Optimal | Guaranteed maximum value solution |

The algorithm uses two tables:
- `table[i,w]` - Maximum value achievable with first i items and capacity w
- `keep[i,w]` - Binary indicator for whether item i is included in optimal solution

**Sources:** [knapsack.py:25-55]()

## Integration with RL Pipeline

The video summarization tools integrate with the reinforcement learning system at multiple points in the training and evaluation pipeline.

### RL Pipeline Integration

```mermaid
flowchart LR
    A["DSN Network"] --> B["ypred (importance scores)"]
    B --> C["generate_summary()"]
    D["Video Metadata"] --> C
    C --> E["binary_summary"]
    
    E --> F["evaluate_summary()"]
    G["Ground Truth"] --> F
    F --> H["F-score, Precision, Recall"]
    
    H --> I["Reward Computation"]
    I --> J["REINFORCE Update"]
    J --> A
    
    subgraph "vsum_tools.py"
        C
        F
    end
    
    subgraph "Training Loop"
        A
        I
        J
    end
```

### Usage in Training Pipeline

1. **Forward Pass** - DSN generates importance scores for video segments
2. **Summary Generation** - `generate_summary()` converts scores to binary vectors using knapsack optimization
3. **Evaluation** - `evaluate_summary()` computes performance metrics against ground truth
4. **Reward Calculation** - Evaluation metrics feed into reward computation for policy gradient updates

The tools support both training (where summaries are generated for reward computation) and evaluation modes (where final model performance is assessed).

**Sources:** [vsum_tools.py:1-113](), [knapsack.py:1-78]()

---

# Page: Data Processing and Utilities

# Data Processing and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [create_split.py](create_split.py)
- [utils.py](utils.py)

</details>



This document covers the data processing workflows and common utility functions that support the video summarization system. This includes dataset preparation, train/test splitting, file operations, logging, and checkpointing utilities that are used throughout the reinforcement learning pipeline.

For detailed information about dataset preparation workflows, see [Dataset Preparation](#4.1). For comprehensive documentation of shared utility functions, see [Common Utilities](#4.2).

## Data Processing Pipeline Overview

The data processing system transforms raw HDF5 video feature datasets into structured training/testing splits while providing essential utilities for file management, logging, and model checkpointing.

### Data Processing Workflow

```mermaid
flowchart TD
    A["HDF5 Dataset"] --> B["create_split.py"]
    B --> C["split_random()"]
    C --> D["JSON Split Files"]
    D --> E["Training Pipeline"]
    
    F["utils.py"] --> G["File Operations"]
    F --> H["Logging System"] 
    F --> I["Checkpointing"]
    F --> J["Metrics Tracking"]
    
    G --> K["mkdir_if_missing()"]
    G --> L["read_json()"]
    G --> M["write_json()"]
    
    H --> N["Logger class"]
    I --> O["save_checkpoint()"]
    J --> P["AverageMeter class"]
    
    E --> F
    
    subgraph "Dataset Processing"
        B
        C
        D
    end
    
    subgraph "System Utilities"
        F
        G
        H
        I
        J
    end
```

Sources: [create_split.py:1-60](), [utils.py:1-95]()

## Dataset Splitting System

The dataset splitting system handles the conversion of HDF5 video feature datasets into structured JSON split files for training and evaluation.

### Split Generation Architecture

```mermaid
graph TD
    A["argparse.ArgumentParser"] --> B["Command Line Args"]
    B --> C["create() function"]
    C --> D["h5py.File()"]
    D --> E["dataset.keys()"]
    E --> F["split_random()"]
    F --> G["np.random.choice()"]
    G --> H["train_keys, test_keys"]
    H --> I["write_json()"]
    I --> J["splits.json"]
    
    subgraph "Configuration Parameters"
        K["--dataset"]
        L["--save-dir"]
        M["--save-name"] 
        N["--num-splits"]
        O["--train-percent"]
    end
    
    K --> B
    L --> B
    M --> B
    N --> B
    O --> B
    
    subgraph "Split Logic"
        F
        G
        H
    end
```

Sources: [create_split.py:11-17](), [create_split.py:20-32](), [create_split.py:34-60]()

The `create_split.py` script provides the following key components:

| Component | Function | Purpose |
|-----------|----------|---------|
| `split_random()` | [create_split.py:20-32]() | Randomly divides video keys into training and testing sets |
| `create()` | [create_split.py:34-58]() | Main orchestrator that loads HDF5 data and generates multiple splits |
| Command-line interface | [create_split.py:11-17]() | Configurable parameters for dataset path, output location, and split ratios |

### Split Configuration Options

The splitting system supports the following configuration parameters:

- `--dataset`: Path to input HDF5 dataset file (required)
- `--save-dir`: Output directory for JSON split files (default: 'datasets')
- `--save-name`: Base name for output files (default: 'splits')  
- `--num-splits`: Number of random splits to generate (default: 5)
- `--train-percent`: Percentage of data for training (default: 0.8)

Sources: [create_split.py:11-17]()

## Common Utilities System

The utilities module provides essential infrastructure functions used throughout the video summarization system.

### Utility Functions Architecture

```mermaid
graph TD
    A["utils.py"] --> B["File Operations"]
    A --> C["Logging System"]
    A --> D["Model Management"] 
    A --> E["Metrics Tracking"]
    
    B --> F["mkdir_if_missing()"]
    B --> G["read_json()"]  
    B --> H["write_json()"]
    
    C --> I["Logger class"]
    I --> J["sys.stdout"]
    I --> K["file output"]
    
    D --> L["save_checkpoint()"]
    L --> M["torch.save()"]
    
    E --> N["AverageMeter class"]
    N --> O["update()"]
    N --> P["reset()"]
    
    subgraph "Core Utility Classes"
        I
        N
    end
    
    subgraph "File System Functions"
        F
        G
        H
        L
    end
```

Sources: [utils.py:11-17](), [utils.py:19-37](), [utils.py:39-41](), [utils.py:43-78](), [utils.py:80-88]()

### Key Utility Components

| Component | Type | Purpose |
|-----------|------|---------|
| `mkdir_if_missing()` | Function | Creates directories if they don't exist, handles race conditions |
| `AverageMeter` | Class | Tracks running averages and current values for metrics |
| `Logger` | Class | Dual output logging to console and file simultaneously |
| `save_checkpoint()` | Function | Saves PyTorch model state with directory creation |
| `read_json()` / `write_json()` | Functions | JSON file I/O with automatic directory creation |

Sources: [utils.py:11-17](), [utils.py:19-37](), [utils.py:43-78](), [utils.py:39-41](), [utils.py:80-88]()

### Logger Class Implementation

The `Logger` class provides comprehensive logging functionality:

- **Dual Output**: Writes to both console (`sys.stdout`) and file simultaneously
- **Context Management**: Supports `with` statement usage via `__enter__` and `__exit__`
- **Automatic Flushing**: Ensures immediate write-through to disk via `os.fsync()`
- **Safe Cleanup**: Proper file handle management in `__del__` and `close()` methods

Sources: [utils.py:43-78]()

### AverageMeter Class Implementation

The `AverageMeter` class tracks statistical metrics during training:

- **Current Value**: Stores the most recent measurement in `val`
- **Running Average**: Maintains cumulative average in `avg`
- **Accumulation**: Tracks total sum and count for precise average calculation
- **Reset Capability**: Provides `reset()` method to clear all tracked values

Sources: [utils.py:19-37]()

## Integration with Core System

The data processing and utilities integrate with the main training system through several key interfaces:

- **Dataset Loading**: JSON split files created by `create_split.py` are consumed by the main training orchestrator
- **Logging Infrastructure**: The `Logger` class is used throughout the system for training progress tracking
- **Model Persistence**: The `save_checkpoint()` function handles model state saving during training
- **Metrics Tracking**: `AverageMeter` instances track reward values and training statistics

Sources: [create_split.py:53-54](), [utils.py:43-78](), [utils.py:39-41](), [utils.py:19-37]()

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [create_split.py](create_split.py)

</details>



This document covers the dataset preparation system responsible for creating training and testing splits from HDF5 video feature datasets. The system provides a command-line tool for randomly partitioning video datasets into multiple cross-validation splits that are consumed by the main training pipeline.

For information about the core training system that uses these splits, see [Core Training System](#2). For details about common utilities used in dataset operations, see [Common Utilities](#4.2).

## Overview

The dataset preparation system centers around the `create_split.py` script, which takes HDF5 datasets containing video features and generates JSON files with randomized train/test splits. This preprocessing step is essential for reproducible experimentation in the video summarization pipeline.

## Dataset Splitting Workflow

The following diagram illustrates the complete dataset preparation workflow:

```mermaid
flowchart TD
    A["HDF5 Dataset File"] --> B["create_split.py"]
    B --> C["split_random() Function"]
    C --> D["Random Key Assignment"]
    D --> E["Train/Test Validation"]
    E --> F["Split Dictionary Creation"]
    F --> G["JSON Output Generation"]
    G --> H["Cross-validation Splits File"]
    
    I["Command Line Args"] --> B
    J["utils.write_json()"] --> G
    
    B --> K["Dataset Key Extraction"]
    K --> C
    
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
    style C fill:#f9f9f9,stroke:#333,stroke-width:2px
    style H fill:#e8f4f8,stroke:#333,stroke-width:2px
```

**Dataset Preparation Workflow**

Sources: [create_split.py:1-60]()

## Command-Line Interface

The `create_split.py` script provides a flexible command-line interface for configuring the dataset splitting process:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `-d, --dataset` | string | *required* | Path to input HDF5 dataset file |
| `--save-dir` | string | `'datasets'` | Directory to save output JSON file |
| `--save-name` | string | `'splits'` | Filename for output (without extension) |
| `--num-splits` | integer | `5` | Number of cross-validation splits to generate |
| `--train-percent` | float | `0.8` | Percentage of data allocated to training |

The argument parsing is handled at the module level using `argparse.ArgumentParser`, allowing for immediate validation of required parameters.

Sources: [create_split.py:11-17]()

## Split Generation Process

The core splitting logic is implemented through two main functions that work together to create randomized dataset partitions:

```mermaid
graph TD
    A["Dataset Keys"] --> B["split_random()"]
    B --> C["np.random.choice()"]
    C --> D["Random Index Selection"]
    D --> E["Key Assignment Loop"]
    E --> F["Train Keys List"]
    E --> G["Test Keys List"]
    F --> H["Overlap Validation"]
    G --> H
    H --> I["Return Train/Test Keys"]
    
    J["num_videos"] --> C
    K["num_train"] --> C
    
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
    style H fill:#fff2cc,stroke:#333,stroke-width:2px
```

**Random Split Generation Logic**

The `split_random` function performs the following operations:

1. **Random Index Generation**: Uses `np.random.choice()` to select training video indices without replacement [create_split.py:23]()
2. **Key Assignment**: Iterates through dataset keys, assigning them to train or test sets based on selected indices [create_split.py:24-28]()
3. **Validation**: Ensures no overlap exists between training and testing sets using set intersection [create_split.py:30]()

The main `create` function orchestrates multiple split generations:

1. **Dataset Loading**: Opens HDF5 file and extracts video keys [create_split.py:38-39]()
2. **Split Calculation**: Computes train/test counts based on percentage [create_split.py:41-42]()
3. **Multi-Split Generation**: Creates specified number of independent random splits [create_split.py:46-51]()
4. **JSON Serialization**: Saves all splits to a single JSON file using `write_json` utility [create_split.py:53-54]()

Sources: [create_split.py:20-32](), [create_split.py:34-57]()

## Output Format and Integration

The system generates JSON files with a standardized structure that integrates seamlessly with the training pipeline:

```mermaid
graph LR
    A["splits.json"] --> B["List of Split Objects"]
    B --> C["Split Object"]
    C --> D["train_keys: List[str]"]
    C --> E["test_keys: List[str]"]
    
    F["Training System"] --> A
    G["Cross-validation Loop"] --> B
    
    style A fill:#e8f4f8,stroke:#333,stroke-width:2px
    style C fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**JSON Output Structure and Integration**

Each split object in the JSON file contains:
- `train_keys`: List of video identifiers for training
- `test_keys`: List of video identifiers for testing

This format is consumed directly by the main training system, which loads the appropriate split based on command-line arguments or configuration settings. The JSON structure supports multiple cross-validation runs using different random partitions of the same dataset.

Sources: [create_split.py:48-51]()

## Integration with Training Pipeline

The dataset preparation system serves as the initial step in the video summarization workflow, creating the data partitions that drive reproducible experimentation. The generated splits ensure consistent train/test separation across multiple training runs and enable proper cross-validation evaluation of model performance.

Sources: [create_split.py:1-60]()

---

# Page: Common Utilities

# Common Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils.py](utils.py)

</details>



This document covers the shared utility functions and classes provided by the `utils.py` module that support the core video summarization system. These utilities handle common tasks including file system operations, metric tracking, model checkpointing, logging, and configuration management that are used throughout the training and evaluation pipeline.

For information about dataset preparation utilities, see [Dataset Preparation](#4.1). For details about the core training system that uses these utilities, see [Core Training System](#2).

## Overview

The common utilities module provides five main categories of functionality that support the reinforcement learning video summarization system:

```mermaid
graph TB
    subgraph "File System Operations"
        A[mkdir_if_missing]
    end
    
    subgraph "Metric Tracking"
        B[AverageMeter]
    end
    
    subgraph "Model Persistence" 
        C[save_checkpoint]
    end
    
    subgraph "Logging System"
        D[Logger]
    end
    
    subgraph "Configuration Management"
        E[read_json]
        F[write_json]
    end
    
    subgraph "Core System Integration"
        G["main.py Training Loop"]
        H["Model Checkpointing"]
        I["Training Metrics"]
        J["Log Output"]
        K["Config Files"]
    end
    
    A --> G
    B --> I
    C --> H
    D --> J
    E --> K
    F --> K
    
    I --> G
    H --> G
    J --> G
    K --> G
```

**Utility Function Categories and Core System Integration**

Sources: [utils.py:1-95]()

## File System Operations

### Directory Creation

The `mkdir_if_missing` function provides safe directory creation with error handling for concurrent access scenarios common in distributed training environments.

```mermaid
graph LR
    A[mkdir_if_missing] --> B["os.makedirs"]
    B --> C{"Directory Exists?"}
    C -->|No| D["Create Directory"]
    C -->|Yes| E["Handle EEXIST"]
    D --> F["Success"]
    E --> F
    
    subgraph "Usage Locations"
        G["save_checkpoint"]
        H["Logger.__init__"]
        I["write_json"]
    end
    
    A --> G
    A --> H  
    A --> I
```

**mkdir_if_missing Function Flow and Dependencies**

The function handles the race condition where multiple processes might try to create the same directory simultaneously by catching `OSError` with `errno.EEXIST` and only re-raising other types of OS errors.

Sources: [utils.py:11-17]()

## Metric Tracking

### AverageMeter Class

The `AverageMeter` class implements a running average calculator that tracks both current values and cumulative statistics during training.

| Method | Purpose | Usage |
|--------|---------|-------|
| `__init__()` | Initialize meter | Called once per metric |
| `reset()` | Clear all values | Called at epoch start |
| `update(val, n=1)` | Add new measurement | Called per batch |
| `val` | Current value | Access latest measurement |
| `avg` | Running average | Access cumulative average |
| `sum` | Total sum | Access accumulated sum |
| `count` | Sample count | Access total samples |

The class maintains four key attributes that are updated atomically:

```mermaid
graph TB
    A[AverageMeter.update] --> B["self.val = val"]
    A --> C["self.sum += val * n"] 
    A --> D["self.count += n"]
    A --> E["self.avg = self.sum / self.count"]
    
    subgraph "State Variables"
        F["val: Current Value"]
        G["sum: Cumulative Sum"]
        H["count: Total Samples"]
        I["avg: Running Average"]
    end
    
    B --> F
    C --> G
    D --> H
    E --> I
```

**AverageMeter State Update Process**

Sources: [utils.py:19-37]()

## Model Persistence

### Checkpoint Saving

The `save_checkpoint` function provides standardized PyTorch model persistence with automatic directory creation.

```python
# Function signature and usage pattern
def save_checkpoint(state, fpath='checkpoint.pth.tar'):
    mkdir_if_missing(osp.dirname(fpath))
    torch.save(state, fpath)
```

The function expects a `state` dictionary typically containing:
- Model state dict
- Optimizer state dict  
- Epoch number
- Best performance metrics
- Training configuration

Sources: [utils.py:39-41]()

## Logging System

### Logger Class

The `Logger` class implements dual-output logging that simultaneously writes to console and an external file, supporting both context manager and direct usage patterns.

```mermaid
graph TB
    A[Logger.__init__] --> B{"fpath provided?"}
    B -->|Yes| C["Create file handle"]
    B -->|No| D["Console only mode"]
    
    C --> E[Logger.write]
    D --> E
    
    E --> F["console.write(msg)"]
    E --> G{"file handle exists?"}
    G -->|Yes| H["file.write(msg)"]
    G -->|No| I["Skip file write"]
    
    subgraph "Cleanup Methods"
        J[Logger.flush]
        K[Logger.close]
        L[Logger.__del__]
    end
    
    J --> M["Flush both streams"]
    K --> N["Close file handle"]
    L --> K
```

**Logger Class Architecture and Write Flow**

The Logger implements several key methods:

| Method | Purpose | Details |
|--------|---------|---------|
| `write(msg)` | Output message | Writes to both console and file |
| `flush()` | Force write | Calls `os.fsync()` for file persistence |
| `close()` | Cleanup resources | Closes file handle safely |
| `__enter__/__exit__` | Context manager | Enables `with` statement usage |

Sources: [utils.py:43-78]()

## Configuration Management

### JSON Operations

The module provides standardized JSON file operations with automatic directory creation and formatted output.

```mermaid
graph LR
    subgraph "JSON Reading"
        A[read_json] --> B["open(fpath, 'r')"]
        B --> C["json.load(f)"]
        C --> D["Return object"]
    end
    
    subgraph "JSON Writing"
        E[write_json] --> F["mkdir_if_missing"]
        F --> G["open(fpath, 'w')"]
        G --> H["json.dump with formatting"]
    end
    
    subgraph "Formatting Options"
        I["indent=4"]
        J["separators=(',', ': ')"]
    end
    
    H --> I
    H --> J
```

**JSON File Operations Flow**

The `write_json` function applies consistent formatting with 4-space indentation and clean separators to ensure readable configuration files. Both functions integrate with the directory creation utility to handle file path preparation automatically.

Sources: [utils.py:80-88]()

## Integration with Core System

These utilities are extensively used throughout the video summarization system:

```mermaid
graph TB
    subgraph "main.py Training Integration"
        A["main.py:train_epoch"]
        B["main.py:test"]  
        C["main.py:main"]
    end
    
    subgraph "Utility Usage Patterns"
        D["AverageMeter for loss tracking"]
        E["Logger for training output"]
        F["save_checkpoint for models"]
        G["read_json for config loading"]
        H["write_json for results saving"]
    end
    
    A --> D
    A --> E
    B --> E
    C --> F
    C --> G
    C --> H
    
    subgraph "File System Operations"
        I["Directory creation"]
        J["Safe file writing"]
        K["Error handling"]
    end
    
    D --> I
    E --> I
    F --> I
    G --> J
    H --> J
    
    I --> K
    J --> K
```

**Utility Integration with Core Training System**

The utilities provide the foundational infrastructure that enables:

- **Reliable training loops** through metric tracking and logging
- **Persistent model storage** with automatic directory management  
- **Configuration management** for reproducible experiments
- **Robust file operations** with proper error handling

Sources: [utils.py:1-95]()

---

# Page: Analysis and Visualization

# Analysis and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parse_json.py](parse_json.py)
- [parse_log.py](parse_log.py)
- [summary2video.py](summary2video.py)
- [visualize_results.py](visualize_results.py)

</details>



## Purpose and Scope

This section covers the comprehensive analysis and visualization ecosystem provided by the pytorch-vsumm-reinforce system. The analysis tools enable researchers to monitor training progress, examine per-video performance, evaluate model outputs, and generate final video summaries from machine-generated selections.

The analysis system processes various training artifacts including log files, reward histories, model checkpoints, and evaluation results to produce visualizations and video outputs. For specific implementation details of individual components, see [Training Analysis](#5.1), [Reward Analysis](#5.2), [Results Visualization](#5.3), and [Video Generation](#5.4).

## Analysis Pipeline Overview

The analysis ecosystem transforms training and evaluation artifacts into interpretable visualizations and video outputs through a series of specialized tools.

```mermaid
flowchart TD
    subgraph "Training Artifacts"
        A["log_train.txt"]
        B["rewards.json"]
        C["model.pth.tar"]
    end
    
    subgraph "Evaluation Artifacts"
        D["results.h5"]
        E["frame_directory/"]
    end
    
    subgraph "Analysis Tools"
        F["parse_log.py"]
        G["parse_json.py"]
        H["visualize_results.py"]
        I["summary2video.py"]
    end
    
    subgraph "Output Visualizations"
        J["overall_reward.png"]
        K["epoch_reward_X.png"]
        L["score_X.png"]
        M["summary.mp4"]
    end

    A --> F
    B --> G
    D --> H
    D --> I
    E --> I
    
    F --> J
    G --> K
    H --> L
    I --> M
```

Sources: [parse_log.py:1-55](), [parse_json.py:1-45](), [visualize_results.py:1-38](), [summary2video.py:1-44]()

## Command-Line Analysis Tools

Each analysis tool provides a command-line interface for processing specific artifact types. The tools follow consistent patterns for input validation, output generation, and file handling.

```mermaid
graph TD
    subgraph "parse_log.py Interface"
        A1["--path log_train.txt"]
        A2["movingaverage()"]
        A3["overall_reward.png"]
    end
    
    subgraph "parse_json.py Interface"
        B1["--path rewards.json"]
        B2["--idx video_index"]
        B3["epoch_reward_X.png"]
    end
    
    subgraph "visualize_results.py Interface"
        C1["--path results.h5"]
        C2["score comparison plots"]
        C3["score_X.png files"]
    end
    
    subgraph "summary2video.py Interface"
        D1["--path results.h5"]
        D2["--frm-dir frame_directory"]
        D3["--fps --width --height"]
        D4["summary.mp4"]
    end
    
    A1 --> A2
    A2 --> A3
    
    B1 --> B3
    B2 --> B3
    
    C1 --> C2
    C2 --> C3
    
    D1 --> D4
    D2 --> D4
    D3 --> D4
```

Sources: [parse_log.py:25-27](), [parse_json.py:26-28](), [visualize_results.py:7-10](), [summary2video.py:8-17]()

## Training Progress Analysis

The system provides tools to analyze training progress through reward tracking and smoothing. The `parse_log.py` tool extracts reward values from training logs and applies moving average smoothing to reduce variance.

### Key Components

| Component | Function | Input | Output |
|-----------|----------|-------|---------|
| `movingaverage()` | Smooths reward curves | Raw reward values | Smoothed values |
| Regex extraction | Parses log files | `log_train.txt` | Reward floats |
| Matplotlib plotting | Generates curves | Smoothed rewards | PNG files |

The reward extraction uses the pattern `'reward ([\.\deE+-]+)'` to capture floating-point reward values from log lines, handling scientific notation and negative values.

Sources: [parse_log.py:20-24](), [parse_log.py:35-44](), [parse_log.py:49-54]()

## Per-Video Reward Analysis

The `parse_json.py` tool enables analysis of individual video performance throughout training. It reads reward histories stored in JSON format and generates per-video reward curves.

### Video Selection and Processing

The tool accepts a video index parameter to select which video's rewards to visualize from the JSON file containing all video reward histories. The same moving average smoothing is applied to reduce variance in per-video reward curves.

| Parameter | Purpose | Default |
|-----------|---------|----------|
| `--idx` | Video index selection | 0 |
| Window size | Moving average window | 8 epochs |

Sources: [parse_json.py:26-35](), [parse_json.py:37-44]()

## Results Visualization

The `visualize_results.py` tool processes HDF5 evaluation results to create score comparison plots. It generates side-by-side visualizations comparing ground truth scores with machine-generated scores for each video.

### Score Comparison Format

Each visualization contains:
- Top subplot: Ground truth scores (red)
- Bottom subplot: Machine scores (blue) 
- Title: Video identifier and F-score performance
- Output: `score_X.png` files for each video

The tool iterates through all videos in the results file and generates individual comparison plots, providing visual assessment of model performance against human annotations.

Sources: [visualize_results.py:15-36]()

## Video Generation Pipeline

The `summary2video.py` tool converts binary summary selections into actual video files by processing frame directories and encoding selected frames into MP4 format.

### Frame Processing Workflow

```mermaid
flowchart LR
    A["results.h5"] --> B["machine_summary"]
    C["frame_directory/"] --> D["000001.jpg to NNNNNN.jpg"]
    B --> E["Binary selection array"]
    D --> F["Individual frame files"]
    E --> G["Selected frame indices"]
    F --> G
    G --> H["cv2.VideoWriter"]
    H --> I["summary.mp4"]
```

### Video Configuration Parameters

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `--fps` | Output frame rate | 30 |
| `--width` | Frame width | 640 |
| `--height` | Frame height | 480 |
| `--save-name` | Output filename | `summary.mp4` |

The frame naming convention expects zero-padded 6-digit filenames starting from `000001.jpg`. The tool resizes frames to specified dimensions and writes selected frames to the output video using OpenCV's VideoWriter with MP4V codec.

Sources: [summary2video.py:19-28](), [summary2video.py:30-44]()

## Common Analysis Patterns

All analysis tools follow consistent patterns for robustness and usability:

### File Validation
- Path existence checking using `osp.exists()`
- File extension validation for expected formats
- Error handling with descriptive messages

### Output Management
- Automatic output directory creation when needed
- Consistent naming conventions for generated files
- Files saved to same directory as input by default

### Matplotlib Configuration
- Backend set to 'Agg' for headless operation
- Consistent plot styling and labeling
- Automatic figure cleanup with `plt.close()`

These patterns ensure the analysis tools work reliably in both interactive and batch processing environments.

Sources: [parse_log.py:29-33](), [parse_json.py:31-33](), [summary2video.py:31-32]()

---

# Page: Training Analysis

# Training Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parse_log.py](parse_log.py)

</details>



## Purpose and Scope

This document covers the training analysis capabilities for monitoring reinforcement learning progress in the video summarization system. The focus is on parsing training logs generated during the RL training process and creating visualizations to track reward progression over epochs. 

For per-video reward analysis and detailed reward breakdowns, see [Reward Analysis](#5.2). For evaluation result visualization and performance comparisons, see [Results Visualization](#5.3).

## Training Log Analysis Workflow

The training analysis system processes log files generated by the main training orchestrator to extract reward values and create smoothed visualization curves. This enables researchers to monitor convergence behavior and training stability.

```mermaid
flowchart TD
    A["main.py"] --> B["log_train.txt<br/>Training Log File"]
    B --> C["parse_log.py<br/>Log Parser"]
    C --> D["regex_reward<br/>Pattern Matching"]
    D --> E["rewards[]<br/>Raw Reward Values"]
    E --> F["movingaverage()<br/>Smoothing Function"]
    F --> G["overall_reward.png<br/>Training Curve"]
    
    H["Command Line<br/>-p flag"] --> C
    
    subgraph "Processing Steps"
        D
        E
        F
    end
    
    subgraph "Output"
        G
    end
```

**Sources:** [parse_log.py:1-55]()

## Log Parsing Mechanism

The `parse_log.py` script implements a regex-based parsing system to extract reward values from training log files. The core parsing logic uses pattern matching to identify reward entries in the log output.

### Regex Pattern Matching

The system uses a compiled regular expression to locate reward values in log lines:

| Component | Pattern | Purpose |
|-----------|---------|---------|
| `regex_reward` | `'reward ([\.\deE+-]+)'` | Matches floating-point reward values |
| Match Group | `group(1)` | Extracts numeric reward value |
| Float Conversion | `float(reward_match.group(1))` | Converts string to numeric type |

The parsing loop processes each line in the training log file [parse_log.py:38-44]():

```mermaid
flowchart TD
    A["log_train.txt<br/>Input File"] --> B["f.readlines()<br/>Line Iterator"]
    B --> C["regex_reward.search(line)<br/>Pattern Matching"]
    C --> D{"reward_match<br/>Found?"}
    D -->|Yes| E["reward_match.group(1)<br/>Extract Value"]
    D -->|No| F["Continue to<br/>Next Line"]
    E --> G["float()<br/>Type Conversion"]
    G --> H["rewards.append()<br/>Store Value"]
    H --> F
    F --> I["rewards[]<br/>Complete Array"]
```

**Sources:** [parse_log.py:35-44]()

## Reward Smoothing and Visualization

The raw reward values extracted from training logs typically exhibit high variance due to the stochastic nature of reinforcement learning. The system applies moving average smoothing to create more readable training curves.

### Moving Average Implementation

The `movingaverage()` function implements a convolution-based smoothing algorithm [parse_log.py:20-23]():

| Parameter | Type | Description |
|-----------|------|-------------|
| `values` | `np.array` | Raw reward values |
| `window` | `int` | Smoothing window size (default: 8) |
| `weights` | `np.array` | Uniform weights for convolution |
| `sma` | `np.array` | Smoothed moving average output |

```mermaid
flowchart LR
    A["rewards[]<br/>Raw Values"] --> B["np.repeat(1.0, window)/window<br/>Uniform Weights"]
    B --> C["np.convolve(values, weights, 'valid')<br/>Convolution"]
    C --> D["sma[]<br/>Smoothed Values"]
    D --> E["plt.plot(rewards)<br/>Visualization"]
    
    subgraph "Smoothing Process"
        B
        C
    end
```

**Sources:** [parse_log.py:20-23](), [parse_log.py:47]()

## Usage and Output Generation

The training analysis tool provides a command-line interface for processing training logs and generating visualization outputs.

### Command Line Interface

| Argument | Flag | Type | Required | Description |
|----------|------|------|----------|-------------|
| `path` | `-p, --path` | `str` | Yes | Path to `log_train.txt` file |

Input validation ensures the specified file exists and has the correct `.txt` extension [parse_log.py:29-33]().

### Output Generation

The system generates matplotlib-based training curves with the following specifications:

```mermaid
flowchart TD
    A["Smoothed Rewards<br/>sma[]"] --> B["plt.plot(rewards)<br/>Line Plot"]
    B --> C["plt.xlabel('epoch')<br/>X-axis Label"]
    C --> D["plt.ylabel('reward')<br/>Y-axis Label"]
    D --> E["plt.title('Overall rewards')<br/>Plot Title"]
    E --> F["plt.savefig()<br/>Save to File"]
    F --> G["overall_reward.png<br/>Output File"]
    
    H["osp.dirname(args.path)<br/>Same Directory"] --> F
```

The output file `overall_reward.png` is saved in the same directory as the input log file, enabling convenient access alongside training artifacts [parse_log.py:49-54]().

**Sources:** [parse_log.py:25-27](), [parse_log.py:49-54]()

## Error Handling and Validation

The system implements robust input validation to ensure reliable operation:

| Validation Check | Error Condition | Exception Type |
|------------------|-----------------|----------------|
| File existence | `not osp.exists(args.path)` | `ValueError` |
| File extension | `osp.splitext()[-1] != '.txt'` | `ValueError` |

This validation prevents runtime errors and provides clear feedback for incorrect usage patterns [parse_log.py:29-33]().

**Sources:** [parse_log.py:29-33]()

---

# Page: Reward Analysis

# Reward Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parse_json.py](parse_json.py)
- [parse_json.sh](parse_json.sh)

</details>



## Purpose and Scope

This document covers the per-video reward analysis tools in the pytorch-vsumm-reinforce system. These tools parse reward history data from training to generate individual video reward curves and analyze training progression for specific videos. For information about the overall training progress visualization, see [Training Analysis](#5.1). For details about the reward computation mechanism itself, see [Reward System](#3.2).

The reward analysis system provides capabilities for:
- Parsing JSON reward files to extract per-video training data
- Generating smoothed reward curves for individual videos
- Batch processing multiple videos for comprehensive analysis
- Creating visualization plots to monitor training performance per video

## Reward Data Structure

During training, the system accumulates reward history in a structured JSON format where each video is tracked separately across training epochs.

```mermaid
graph TD
    A["rewards.json"] --> B["video_key_1"]
    A --> C["video_key_2"] 
    A --> D["video_key_N"]
    B --> E["[epoch_1_reward, epoch_2_reward, ...]"]
    C --> F["[epoch_1_reward, epoch_2_reward, ...]"]
    D --> G["[epoch_1_reward, epoch_2_reward, ...]"]
    
    H["parse_json.py"] --> A
    H --> I["movingaverage()"]
    I --> J["epoch_reward_X.png"]
```

**Reward JSON Structure and Processing Flow**

Sources: [parse_json.py:31-35]()

The reward data structure consists of a dictionary where keys represent video identifiers and values contain arrays of reward values collected during each training epoch.

## Individual Video Analysis

The `parse_json.py` script provides the core functionality for analyzing rewards for individual videos during the training process.

### Core Analysis Function

The system implements a moving average smoothing function to reduce the high variance typically found in reinforcement learning rewards:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `movingaverage()` | Reduces reward variance using convolution | [parse_json.py:21-24]() |
| Argument parsing | Command-line interface for video selection | [parse_json.py:26-29]() |
| Reward extraction | Selects specific video from JSON data | [parse_json.py:31-35]() |
| Visualization | Generates matplotlib plots | [parse_json.py:37-44]() |

### Command-Line Interface

The analysis tool accepts the following parameters:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `-p, --path` | string | Path to rewards.json file | Required |
| `-i, --idx` | integer | Video index to visualize (0-based) | 0 |

Sources: [parse_json.py:26-29]()

### Processing Pipeline

```mermaid
flowchart TD
    A["Command Line Input"] --> B["read_json()"]
    B --> C["rewards.json"]
    C --> D["Extract video key by index"]
    D --> E["Get reward array for video"]
    E --> F["Convert to numpy array"]
    F --> G["Apply movingaverage(window=8)"]
    G --> H["Generate matplotlib plot"]
    H --> I["Save epoch_reward_X.png"]
    
    J["args.path"] --> B
    K["args.idx"] --> D
    L["plt.plot()"] --> H
    M["plt.savefig()"] --> I
```

**Individual Video Reward Analysis Pipeline**

Sources: [parse_json.py:31-44]()

The processing applies an 8-epoch moving average window to smooth out the high variance inherent in reinforcement learning rewards, making trends more visible in the resulting visualizations.

## Batch Processing System

For comprehensive analysis across all videos in a dataset, the system provides automated batch processing through a shell script.

### Batch Processing Script

The `parse_json.sh` script automates reward analysis across multiple videos:

```mermaid
graph TD
    A["parse_json.sh"] --> B["Set NUM=39"]
    B --> C["for i in seq 0 NUM"]
    C --> D["python parse_json.py -p log/rewards.json -i $i"]
    D --> E["epoch_reward_0.png"]
    D --> F["epoch_reward_1.png"]
    D --> G["epoch_reward_N.png"]
    C --> C
```

**Batch Processing Workflow**

Sources: [parse_json.sh:5-11]()

### Configuration Parameters

| Parameter | Purpose | Location |
|-----------|---------|----------|
| `NUM` | Total number of videos minus 1 (0-based indexing) | [parse_json.sh:5]() |
| Path | Hardcoded path to rewards.json | [parse_json.sh:10]() |

The script generates individual reward curve plots for each video in the dataset, enabling researchers to analyze training performance across the entire video collection.

## Visualization Output Format

The reward analysis system generates standardized visualization outputs with consistent formatting and naming conventions.

### Plot Specifications

| Component | Configuration | Implementation |
|-----------|---------------|----------------|
| X-axis | Epoch number | [parse_json.py:41]() |
| Y-axis | Smoothed reward value | [parse_json.py:42]() |
| Title | Video key identifier | [parse_json.py:43]() |
| Output filename | `epoch_reward_X.png` format | [parse_json.py:44]() |
| Backend | Agg (non-GUI) matplotlib | [parse_json.py:5-6]() |

### Data Smoothing

The system applies moving average smoothing with a fixed window size of 8 epochs to address the high variance characteristic of reinforcement learning rewards. This smoothing operation uses NumPy convolution for efficient computation.

Sources: [parse_json.py:19-24](), [parse_json.py:38]()

## Integration with Training System

The reward analysis tools integrate with the broader training ecosystem by consuming JSON files generated during the training process and producing visualization outputs for research analysis.

```mermaid
graph LR
    A["main.py Training Loop"] --> B["rewards.json Generation"]
    B --> C["parse_json.py Analysis"]
    C --> D["epoch_reward_X.png Outputs"]
    
    E["parse_json.sh Batch Script"] --> C
    F["Research Analysis"] --> D
    
    G["utils.read_json()"] --> C
    H["matplotlib.pyplot"] --> D
```

**Integration with Training Ecosystem**

Sources: [parse_json.py:8](), [parse_json.py:6-7]()

The analysis system relies on the `utils.read_json()` function for data loading and uses matplotlib with the Agg backend for headless plot generation, making it suitable for server environments without display capabilities.

---

# Page: Results Visualization

# Results Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imgs/epoch_reward_0.png](imgs/epoch_reward_0.png)
- [imgs/epoch_reward_13.png](imgs/epoch_reward_13.png)
- [imgs/epoch_reward_15.png](imgs/epoch_reward_15.png)
- [imgs/overall_reward.png](imgs/overall_reward.png)
- [visualize_results.py](visualize_results.py)

</details>



This page documents the tools and workflows for visualizing evaluation results from the video summarization model. The system provides capabilities to compare ground truth importance scores with machine-generated scores and analyze model performance through visual plots. For training progress visualization, see [Training Analysis](#5.1). For per-video reward analysis, see [Reward Analysis](#5.2). For generating actual video outputs, see [Video Generation](#5.4).

## Purpose and Workflow Overview

The results visualization system processes HDF5 evaluation result files to generate comparative plots showing ground truth versus machine-predicted importance scores for each video. This enables researchers to visually assess model performance, identify patterns in prediction accuracy, and understand how well the model captures human-annotated importance patterns.

```mermaid
flowchart TD
    A["`Model Evaluation
    main.py`"] --> B["`HDF5 Results File
    results.h5`"]
    B --> C["`visualize_results.py
    Results Visualization`"]
    C --> D["`Score Comparison Plots
    score_*.png`"]
    
    E["`Ground Truth Scores
    gtscore`"] --> B
    F["`Machine Scores
    score`"] --> B
    G["`F-score Metrics
    fm`"] --> B
    H["`Binary Summaries
    machine_summary`"] --> B
    
    C --> I["`Visual Analysis
    Performance Assessment`"]
    
    subgraph "HDF5 Structure"
        J["`Video Key 1`"]
        K["`Video Key 2`"]
        L["`Video Key N`"]
    end
    
    B --> J
    B --> K  
    B --> L
```

Sources: [visualize_results.py:1-38]()

## Input Data Format

The visualization system expects HDF5 files containing evaluation results with a specific structure. Each video is represented as a top-level key in the HDF5 file, with associated datasets containing evaluation metrics and predictions.

| Dataset | Description | Shape | Data Type |
|---------|-------------|-------|-----------|
| `score` | Machine-generated importance scores | `(n_frames,)` | float |
| `gtscore` | Ground truth importance scores | `(n_frames,)` | float |
| `machine_summary` | Binary frame selection | `(n_frames,)` | int |
| `fm` | F-score evaluation metric | scalar | float |

```mermaid
graph TD
    A["`HDF5 Results File
    results.h5`"] --> B["`Video Key
    video_001`"]
    A --> C["`Video Key
    video_002`"]  
    A --> D["`Video Key
    video_N`"]
    
    B --> E["`score
    Machine Importance`"]
    B --> F["`gtscore
    Ground Truth`"]
    B --> G["`machine_summary
    Binary Selection`"]
    B --> H["`fm
    F-score Metric`"]
    
    subgraph "Data Processing"
        I["`score extraction
    h5_res[key]['score'][...]`"]
        J["`gtscore extraction
    h5_res[key]['gtscore'][...]`"]
        K["`F-score extraction
    h5_res[key]['fm'][()]`"]
    end
    
    E --> I
    F --> J
    H --> K
```

Sources: [visualize_results.py:12-19]()

## Visualization Generation Process

The `visualize_results.py` script processes each video in the HDF5 file independently, creating dual-subplot comparative visualizations. The generation process follows a consistent pattern for standardized visual analysis.

```mermaid
flowchart TD
    A["`Parse Arguments
    --path results.h5`"] --> B["`Open HDF5 File
    h5py.File(args.path, 'r')`"]
    B --> C["`Extract Video Keys
    h5_res.keys()`"]
    C --> D["`For Each Video Key`"]
    
    D --> E["`Extract Data Arrays
    score, gtscore, fm`"]
    E --> F["`Create Figure
    plt.subplots(2)`"]
    F --> G["`Plot Ground Truth
    axs[0].plot(gtscore, 'red')`"]
    G --> H["`Plot Machine Scores  
    axs[1].plot(score, 'blue')`"]
    H --> I["`Set Title with F-score
    video {key} F-score {fm:.1%}`"]
    I --> J["`Save Plot
    score_{key}.png`"]
    J --> K["`Print Progress
    Done video {key}`"]
    
    K --> L{"`More Videos?`"}
    L -->|Yes| D
    L -->|No| M["`Close HDF5 File
    h5_res.close()`"]
```

Sources: [visualize_results.py:7-38]()

## Plot Configuration and Output Format

The visualization system generates standardized comparative plots with specific formatting to ensure consistent analysis across different videos and evaluation runs.

### Plot Structure

Each generated plot contains two vertically stacked subplots:

- **Top subplot**: Ground truth importance scores (red line)
- **Bottom subplot**: Machine-generated importance scores (blue line) with F-score in title

### Plot Formatting

```mermaid
graph TD
    A["`Matplotlib Figure
    fig, axs = plt.subplots(2)`"] --> B["`Top Subplot (axs[0])
    Ground Truth Scores`"]
    A --> C["`Bottom Subplot (axs[1])  
    Machine Scores`"]
    
    B --> D["`Red Line Plot
    color='red'`"]
    B --> E["`No Tick Labels
    set_xticklabels([])
    set_yticklabels([])`"]
    B --> F["`X-axis Limits
    set_xlim(0, n)`"]
    
    C --> G["`Blue Line Plot
    color='blue'`"]
    C --> H["`Title with F-score
    video {key} F-score {fm:.1%}`"]
    C --> I["`No Tick Labels
    set_xticklabels([])
    set_yticklabels([])`"]
    C --> J["`X-axis Limits
    set_xlim(0, n)`"]
    
    K["`Save Configuration
    bbox_inches='tight'`"] --> L["`Output File
    score_{key}.png`"]
    
    A --> K
```

Sources: [visualize_results.py:21-34]()

## Integration with Evaluation Pipeline

The results visualization system integrates with the broader evaluation and analysis ecosystem, processing outputs from model evaluation and providing inputs for performance analysis.

```mermaid
flowchart LR
    A["`Training System
    main.py`"] --> B["`Model Checkpoints
    *.pth.tar`"]
    B --> C["`Evaluation Mode
    main.py --mode eval`"]
    C --> D["`HDF5 Results
    results.h5`"]
    
    D --> E["`visualize_results.py
    Score Visualization`"]
    D --> F["`Other Analysis Tools
    summary2video.py`"]
    
    E --> G["`Score Plots
    score_*.png`"]
    
    subgraph "Analysis Ecosystem"
        H["`Training Curves
    parse_log.py`"]
        I["`Reward Analysis
    parse_json.py`"]
        E
        J["`Video Generation
    summary2video.py`"]
    end
    
    G --> K["`Visual Performance
    Assessment`"]
    
    style E fill:#f9f9f9
    style G fill:#e1f5fe
```

Sources: [visualize_results.py:1-38]()

## Command Line Usage

The visualization script accepts a single required argument specifying the path to the HDF5 results file:

```bash
python visualize_results.py -p path/to/results.h5
```

The script automatically processes all videos in the results file and saves individual comparison plots in the same directory as the input file.

Sources: [visualize_results.py:7-10]()

---

# Page: Video Generation

# Video Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [summary2video.py](summary2video.py)

</details>



This page documents the video generation system that converts machine-generated binary video summaries into actual playable video files. The system takes HDF5 evaluation results containing binary summary vectors and reconstructs them into MP4 videos by selecting and concatenating the appropriate video frames.

For information about generating the binary summaries that serve as input to this system, see [Video Summarization Tools](#3.3). For analysis of the evaluation results that this system processes, see [Results Visualization](#5.3).

## System Integration

The video generation system serves as the final output stage of the video summarization pipeline, converting abstract binary summaries into tangible video files that can be viewed and evaluated.

```mermaid
flowchart TD
    A["main.py<br/>Training System"] --> B["results.h5<br/>Evaluation Results"]
    C["Frame Directory<br/>Original Video Frames"] --> D["summary2video.py<br/>Video Generator"]
    B --> D
    D --> E["summary.mp4<br/>Final Video Output"]
    
    subgraph "Input Requirements"
        F["machine_summary<br/>Binary Vector"]
        G["Frame Files<br/>000001.jpg, 000002.jpg, ..."]
    end
    
    B --> F
    C --> G
    F --> D
    G --> D
    
    subgraph "Configuration"
        H["FPS Settings"]
        I["Resolution Settings"] 
        J["Output Format"]
    end
    
    H --> D
    I --> D
    J --> D
```

Sources: [summary2video.py:1-44]()

## Technical Implementation

The video generation system is implemented in `summary2video.py` as a standalone command-line tool that processes HDF5 evaluation results and reconstructs videos from individual frame files.

### Core Components

| Component | Function | Implementation |
|-----------|----------|----------------|
| **Result Reader** | Loads binary summaries from HDF5 | `h5py.File()` operations |
| **Frame Processor** | Selects and resizes frames | `frm2video()` function |
| **Video Writer** | Encodes frames into MP4 | `cv2.VideoWriter` |
| **CLI Interface** | Handles user configuration | `argparse` parser |

```mermaid
flowchart LR
    A["h5py.File<br/>HDF5 Reader"] --> B["machine_summary<br/>Binary Array"]
    C["cv2.imread<br/>Frame Loader"] --> D["frm2video<br/>Frame Processor"]
    B --> D
    D --> E["cv2.VideoWriter<br/>Video Encoder"]
    E --> F["summary.mp4<br/>Output File"]
    
    subgraph "Frame Selection Logic"
        G["for idx, val in enumerate(summary)"]
        H["if val == 1"]
        I["include frame"]
    end
    
    B --> G
    G --> H
    H --> I
    I --> D
```

Sources: [summary2video.py:19-28](), [summary2video.py:39-43]()

## Command Line Interface

The system provides a comprehensive CLI with required and optional parameters for flexible video generation.

### Required Parameters

| Parameter | Description | Usage |
|-----------|-------------|-------|
| `-p, --path` | Path to HDF5 result file | Contains machine summaries |
| `-d, --frm-dir` | Path to frame directory | Source frames for reconstruction |

### Optional Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `-i, --idx` | 0 | Index of summary key in HDF5 file |
| `--fps` | 30 | Output video frame rate |
| `--width` | 640 | Frame width in pixels |
| `--height` | 480 | Frame height in pixels |
| `--save-dir` | 'log' | Output directory |
| `--save-name` | 'summary.mp4' | Output filename |

Sources: [summary2video.py:8-16]()

## Frame Processing Logic

The core video generation logic is implemented in the `frm2video()` function, which processes frames based on the binary summary vector.

```mermaid
flowchart TD
    A["summary array<br/>[0,1,1,0,1,0,...]"] --> B["enumerate(summary)"]
    B --> C{"val == 1?"}
    C -->|Yes| D["Calculate frame name<br/>str(idx+1).zfill(6) + '.jpg'"]
    C -->|No| E["Skip frame"]
    D --> F["cv2.imread<br/>Load frame"]
    F --> G["cv2.resize<br/>Resize to target dimensions"]
    G --> H["vid_writer.write<br/>Add to video"]
    E --> I["Next frame"]
    H --> I
    I --> J{"More frames?"}
    J -->|Yes| B
    J -->|No| K["Complete video"]
```

The frame naming convention follows a zero-padded 6-digit format starting from `000001.jpg`. This can be modified in the code to match different naming schemes.

Sources: [summary2video.py:19-28]()

## Video Output Configuration

The system uses OpenCV's `VideoWriter` with MP4V codec for video encoding. The output configuration is established during initialization and maintained throughout the frame processing.

### Video Writer Setup

```mermaid
graph TD
    A["cv2.VideoWriter"] --> B["Output Path<br/>osp.join(save_dir, save_name)"]
    A --> C["Codec<br/>cv2.VideoWriter_fourcc(*'MP4V')"]
    A --> D["FPS<br/>args.fps"]
    A --> E["Resolution<br/>(args.width, args.height)"]
    
    F["Frame Processing"] --> G["cv2.resize<br/>Match target resolution"]
    G --> H["vid_writer.write<br/>Add to video stream"]
    H --> I["vid_writer.release<br/>Finalize video file"]
```

The system ensures all frames are resized to match the specified output resolution before writing to maintain consistent video dimensions.

Sources: [summary2video.py:33-38](), [summary2video.py:27-28](), [summary2video.py:44]()

## Data Flow Integration

The video generation system integrates with the broader evaluation pipeline by reading machine-generated summaries from the same HDF5 files produced by the training system.

### HDF5 Structure Access

The system accesses evaluation results using the following data structure:
- **File**: HDF5 results file from evaluation
- **Key Selection**: Uses `args.idx` to select from available keys
- **Summary Access**: Reads `machine_summary` dataset from selected key

This design allows processing multiple video summaries from a single evaluation run by specifying different index values.

Sources: [summary2video.py:39-42]()

---

# Page: Project Information

# Project Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This document covers project metadata, licensing information, and repository configuration details for the pytorch-vsumm-reinforce codebase. For information about the core training system and architecture, see [Core Training System](#2) and [System Architecture](#3). For dataset preparation and project structure details, see [Data Processing and Utilities](#4).

## License Information

The pytorch-vsumm-reinforce project is distributed under the MIT License, providing broad permissions for use, modification, and distribution. The license grants users the right to use, copy, modify, merge, publish, distribute, sublicense, and sell copies of the software without restriction.

### License Details

| Attribute | Value |
|-----------|-------|
| License Type | MIT License |
| Copyright Year | 2018 |
| Copyright Holder | Kaiyang |
| Permissions | Use, Copy, Modify, Merge, Publish, Distribute, Sublicense, Sell |
| Conditions | Include copyright notice and license text |
| Limitations | No warranty provided |

The license requires that the copyright notice and license text be included in all copies or substantial portions of the software. The software is provided "as is" without warranty of any kind, and the authors are not liable for any claims, damages, or other liability arising from the use of the software.

**Sources:** [LICENSE:1-22]()

## Repository Configuration

The repository uses a comprehensive `.gitignore` configuration to exclude various types of files and directories from version control. This ensures that only source code and essential configuration files are tracked, while generated files, dependencies, and system-specific files are excluded.

### Ignored File Categories

```mermaid
graph TD
    A["Repository Root"] --> B["Custom Exclusions"]
    A --> C["Python-specific Files"]
    A --> D["OS-generated Files"]
    A --> E["Development Tools"]
    A --> F["Build Artifacts"]
    
    B --> B1["datasets/"]
    B --> B2["log/"]
    
    C --> C1["__pycache__/"]
    C --> C2["*.py[cod]"]
    C --> C3["*.egg-info/"]
    
    D --> D1[".DS_Store"]
    D --> D2["Thumbs.db"]
    D --> D3["ehthumbs.db"]
    
    E --> E1[".ipynb_checkpoints"]
    E --> E2[".venv/"]
    E --> E3[".mypy_cache/"]
    
    F --> F1["build/"]
    F --> F2["dist/"]
    F --> F3["*.egg"]
```

**Repository Exclusion Configuration**

### Custom Project Exclusions

The repository specifically excludes two key directories that contain runtime-generated content:

- `datasets/` - Directory containing video feature datasets and training data
- `log/` - Directory containing training logs, model checkpoints, and evaluation results

These exclusions prevent large data files and frequently-changing log files from being committed to version control, keeping the repository focused on source code.

**Sources:** [.gitignore:1-3]()

### Development Environment Exclusions

The configuration excludes common development environment artifacts:

| Category | Examples | Purpose |
|----------|----------|---------|
| Python Runtime | `__pycache__/`, `*.py[cod]`, `*$py.class` | Compiled Python bytecode |
| Virtual Environments | `.venv/`, `venv/`, `ENV/` | Python virtual environment directories |
| Package Management | `*.egg-info/`, `build/`, `dist/` | Python packaging artifacts |
| IDE/Editor | `.spyderproject/`, `.ropeproject/` | IDE-specific configuration |
| Testing | `.coverage`, `htmlcov/`, `.tox/` | Test coverage and framework files |

**Sources:** [.gitignore:15-119]()

## Project Structure Overview

The repository follows a standard Python project layout with specific directories for different types of content. The `.gitignore` configuration reveals the expected project structure and workflow.

```mermaid
graph TB
    subgraph "Source Code" 
        A["*.py Files"]
        B["Core Modules"]
    end
    
    subgraph "Data Layer"
        C["datasets/ (ignored)"]
        D["HDF5 Files"]
        E["JSON Splits"]
    end
    
    subgraph "Runtime Artifacts"
        F["log/ (ignored)"]
        G["Model Checkpoints"]
        H["Training Logs"]
        I["Reward Files"]
    end
    
    subgraph "Development Environment"
        J["__pycache__/ (ignored)"]
        K[".venv/ (ignored)"]
        L["*.egg-info/ (ignored)"]
    end
    
    subgraph "Project Configuration"
        M["LICENSE"]
        N[".gitignore"]
    end
    
    A --> B
    C --> D
    C --> E
    F --> G
    F --> H
    F --> I
    
    style C fill:#ffebee
    style F fill:#ffebee
    style J fill:#ffebee
    style K fill:#ffebee
    style L fill:#ffebee
```

**Project Directory Structure and Version Control**

The diagram shows how the `.gitignore` configuration shapes the project structure by excluding specific directories (shown with light background) while preserving source code and configuration files in version control.

**Sources:** [.gitignore:1-3](), [LICENSE:1-22]()