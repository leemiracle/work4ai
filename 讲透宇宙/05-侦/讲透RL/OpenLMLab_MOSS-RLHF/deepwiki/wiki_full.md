# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

MOSS-RLHF is a comprehensive implementation of Reinforcement Learning from Human Feedback (RLHF) for large language models (LLMs). Its primary purpose is to align LLMs with human preferences through a three-stage process: supervised fine-tuning, reward modeling, and reinforcement learning optimization using Proximal Policy Optimization (PPO). 

This document provides a high-level overview of the MOSS-RLHF system architecture, its components, and how they interact. For more detailed information about specific components, please refer to their dedicated pages:
- For detailed system architecture, see [System Architecture](#1.1)
- For installation instructions, see [Installation and Setup](#1.2)
- For core model specifics, see [Core Models](#2)

Sources: [README.md:59-69]()

## System Architecture

MOSS-RLHF implements a full RLHF pipeline consisting of three main stages:

### RLHF Pipeline
```mermaid
graph TD
    pretrained_llm["Pre-trained LLM<br>e.g., Llama-7B"] --> sft_model["SFT Model"]
    sft_model -->|"Generate Responses"| preference_data["Human Preference Data"]
    preference_data --> rm_training["Reward Model Training"]
    sft_model --> ppo_training["Policy Model Training<br>with PPO"]
    rm_training -->|"Provides Reward Signal"| ppo_training
    ppo_training --> final_policy["Final Policy Model<br>Aligned with Human Preferences"]
    
    subgraph "Stage1"["Stage 1: Supervised Fine-Tuning"]
        sft_model
    end
    subgraph "Stage2"["Stage 2: Reward Modeling"]
        preference_data
        rm_training
    end
    subgraph "Stage3"["Stage 3: Reinforcement Learning"]
        ppo_training
        final_policy
    end
```

Sources: [README.md:60-69]()

The RLHF pipeline consists of:

1. **Supervised Fine-Tuning (SFT)**: A pre-trained language model is fine-tuned on specific instruction-following tasks.
2. **Reward Modeling**: A model is trained to predict human preferences between response pairs.
3. **Reinforcement Learning**: The policy model is optimized using PPO to generate responses that maximize the reward predicted by the reward model.

Sources: [README.md:71-77]()

## Core Components

MOSS-RLHF comprises several interdependent components that work together to implement the RLHF pipeline:

### Component Relationships
```mermaid
graph TD
    subgraph "Models"
        rm["Reward Model"]
        sft["SFT Model"]
        policy["Policy Model"]
        rm_zh["Chinese Reward Model"]
        ref["Reference Model"]
    end
    
    subgraph "Training_Scripts"
        train_rm["train_rm.py / train_rm.sh"]
        train_ppo["train_ppo.py / train_ppo_zh.sh / train_ppo_en.sh"]
    end
    
    subgraph "Data_Handling"
        reward_data["reward_datahelper.py"]
        ppo_data["ppo_datahelper.py"]
        hh_dataset["hh-rlhf-strength-cleaned Dataset"]
    end
    
    subgraph "Weight_Management"
        merge_en["merge_weight_en.py"]
        merge_zh["merge_weight_zh.py"]
    end
    
    hh_dataset --> reward_data
    reward_data --> train_rm
    train_rm --> rm
    train_rm --> rm_zh
    
    sft --> train_ppo
    rm --> train_ppo
    rm_zh --> train_ppo
    ppo_data --> train_ppo
    train_ppo --> policy
    
    sft --> ref
    ref --> train_ppo
    
    merge_en --> rm
    merge_en --> sft
    merge_en --> policy
    merge_zh --> rm_zh
```

Sources: [README.md:44-57](), [README.md:113-146]()

The system includes:

| Component | Type | Role |
|-----------|------|------|
| SFT Model | Model | Fine-tuned base model for instruction-following tasks |
| Reward Model | Model | Predicts human preferences between response pairs |
| Policy Model | Model | Model optimized through RL to align with human preferences |
| Reference Model | Model | Used to calculate KL divergence during PPO training |
| `train_rm.py` | Script | Main script for reward model training |
| `train_ppo.py` | Script | Main script for PPO training |
| `ppo_datahelper.py` | Module | Data handling for PPO training |
| `reward_datahelper.py` | Module | Data handling for reward model training |
| `merge_weight_en.py` | Utility | Weight differencing tool for English models |
| `merge_weight_zh.py` | Utility | Weight differencing tool for Chinese models |

Sources: [README.md:113-146](), [README.md:169-175]()

## PPO Training Architecture

The PPO training process is a critical component of MOSS-RLHF, implementing the reinforcement learning stage of the pipeline:

### PPO Training Flow
```mermaid
graph LR
    policy_model["Policy Model"] --> environment["Environment"]
    ref_model["Reference Model"] --> kl_div["KL Divergence"]
    reward_model["Reward Model"] --> reward_signal["Reward Signal"]
    
    environment --> responses["Responses"]
    responses --> reward_signal
    reward_signal --> advantages["Advantages"]
    kl_div --> ppo_loss["PPO Loss"]
    advantages --> ppo_loss
    ppo_loss --> policy_update["Policy Update"]
    policy_update --> policy_model
    
    subgraph "PPO_Components"
        ppo_trainer["PPOTrainer"]
        tokenizer["Tokenizer"]
        batch_gen["Batch Generator"]
        accelerator["Accelerator"]
    end
    
    ppo_trainer --> policy_model
    ppo_trainer --> ref_model
    ppo_trainer --> reward_model
    tokenizer --> ppo_trainer
    batch_gen --> ppo_trainer
    accelerator --> ppo_trainer
```

Sources: [README.md:154-165]()

Key elements of the PPO training process:
- The **Policy Model** generates responses to prompts
- The **Reward Model** evaluates these responses
- The **Reference Model** helps maintain KL divergence constraints
- The **PPOTrainer** orchestrates the training process

The system includes specialized versions for both English and Chinese models, with separate training scripts (`train_ppo_en.sh` and `train_ppo_zh.sh`).

Sources: [README.md:154-165]()

## Weight Management System

Due to licensing restrictions, MOSS-RLHF implements a weight differencing mechanism that allows sharing model improvements without distributing complete model weights:

### Weight Differencing Mechanism
```mermaid
graph TD
    subgraph "Original_Models"
        llama["Original Llama-7B"] 
        chinese_llama["OpenChineseLLama-7B"]
    end
    
    subgraph "Weight_Functions"
        make_diff["make_diff Function"]
        recover["recover Function"]
    end
    
    subgraph "Weight_Diffs"
        en_rm_diff["English Reward Model Diff"]
        en_sft_diff["English SFT Model Diff"]
        en_policy_diff["English Policy Model Diff"]
        zh_rm_diff["Chinese Reward Model Diff"]
    end
    
    subgraph "Recovered_Models"
        rec_rm["Recovered Reward Model"]
        rec_sft["Recovered SFT Model"]
        rec_policy["Recovered Policy Model"]
    end
    
    llama --> make_diff
    chinese_llama --> make_diff
    llama --> recover
    chinese_llama --> recover
    
    make_diff --> en_rm_diff
    make_diff --> en_sft_diff
    make_diff --> en_policy_diff
    make_diff --> zh_rm_diff
    
    recover --> rec_rm
    recover --> rec_sft
    recover --> rec_policy
    
    en_rm_diff --> recover
    en_sft_diff --> recover
    en_policy_diff --> recover
    zh_rm_diff --> recover
```

Sources: [README.md:115-145]()

This mechanism:
1. Creates weight differences between fine-tuned models and original base models
2. Distributes only these differences
3. Allows users to recover full model weights by combining the differences with the original models

For more details on this process, see [Weight Management System](#4).

Sources: [README.md:115-145]()

## Data Processing Pipeline

The data processing pipeline handles various dataset types needed for training:

### Data Processing Flow
```mermaid
graph TD
    subgraph "Data_Sources"
        hh_dataset["Human Preference Dataset<br>hh-rlhf-strength-cleaned"]
        ppo_prompts["Prompts for PPO Training"]
    end
    
    subgraph "Dataset_Classes"
        rm_dialog["RMDialogDataset"]
        only_prompt["OnlyPromptDataset"]
        experience["ExperienceDataset"]
        ppo_sft["PPOSFTDataset"]
    end
    
    subgraph "Training_Processes"
        rm_training["Reward Model Training"]
        ppo_training["PPO Training"]
    end
    
    hh_dataset --> rm_dialog
    ppo_prompts --> only_prompt
    only_prompt --> ppo_training
    ppo_training --> experience
    experience --> ppo_training
    ppo_sft --> ppo_training
    rm_dialog --> rm_training
```

Sources: [README.md:169-175]()

Key dataset classes include:
- **RMDialogDataset**: Processes preference data for reward model training
- **OnlyPromptDataset**: Handles prompts for PPO training
- **ExperienceDataset**: Stores experiences generated during PPO training
- **PPOSFTDataset**: Processes data for PPO training with SFT data

For more details on data handling, see [PPO Data Handling](#3.1.1) and [Reward Model Data Handling](#3.2.1).

Sources: [README.md:169-175](), [README.md:22]()

## Contributions and Technical Innovations

MOSS-RLHF makes several notable contributions to the field:

1. Competitive Chinese and English reward models with good cross-model generalization
2. In-depth analysis of PPO algorithms and introduction of PPO-max for stable training
3. Complete implementation of RLHF for aligning LLMs with human preferences

The project has received recognition, including the Best Paper Award at NIPS 2023 Workshop on Instruction Tuning and Instruction Following.

Sources: [README.md:3-5](), [README.md:65-69]()

## System Requirements

MOSS-RLHF requires:
- Python 3.8
- PyTorch 1.13.1
- CUDA 11.7 (for GPU acceleration)
- Various dependencies including Hugging Face libraries, DeepSpeed, and other utilities

For detailed setup instructions, see [Installation and Setup](#1.2).

Sources: [README.md:81-107]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [models/README.md](models/README.md)

</details>



This document provides a detailed explanation of the MOSS-RLHF system architecture, outlining how various components interact to implement Reinforcement Learning from Human Feedback for large language models. For information about installation and environment setup, see [Installation and Setup](#1.2).

## Overview

MOSS-RLHF implements a complete pipeline for aligning large language models with human preferences. The system follows the standard three-stage RLHF approach:

1. **Supervised Fine-Tuning (SFT)** of a pre-trained language model
2. **Reward Model Training** using human preference data
3. **Policy Optimization** through Proximal Policy Optimization (PPO)

The architecture supports both English and Chinese language models and includes a weight differencing mechanism to facilitate model sharing while respecting original model licenses.

## High-Level Pipeline Architecture

```mermaid
graph TD
    A["Pre-trained LLM<br>(Llama-7B/OpenChineseLlama-7B)"] --> B["SFT Model"]
    B -->|"Generate Responses"| C["Human Preference Data"]
    C --> D["Reward Model Training"]
    B --> E["Policy Model Training<br>(PPO)"]
    D -->|"Provides Reward Signal"| E
    E --> F["Final Policy Model<br>Aligned with Human Preferences"]
    
    subgraph "Stage 1: Supervised Fine-Tuning"
        B
    end
    subgraph "Stage 2: Reward Modeling"
        C
        D
    end
    subgraph "Stage 3: Reinforcement Learning"
        E
        F
    end
```

Sources: [README.md:60-77]()

## Core Components and Interactions

The following diagram illustrates the key components of the MOSS-RLHF system and their relationships:

```mermaid
graph TD
    subgraph "Models"
        RM["RewardModel"]
        SFT["SFTModel"]
        PM["PolicyModel"]
        RM_ZH["ChineseRewardModel"]
        REF["ReferenceModel"]
    end
    
    subgraph "Training Scripts"
        TR_RM["train_rm.py/train_rm.sh"]
        TR_PPO["train_ppo.py/train_ppo_zh.sh/train_ppo_en.sh"]
    end
    
    subgraph "Data Handling"
        RMD["reward_datahelper.py"]
        PPOD["ppo_datahelper.py"]
        HHD["hh-rlhf-strength-cleaned Dataset"]
    end
    
    subgraph "Weight Management"
        MWE["merge_weight_en.py"]
        MWZ["merge_weight_zh.py"]
    end
    
    HHD --> RMD
    RMD --> TR_RM
    TR_RM --> RM
    TR_RM --> RM_ZH
    
    SFT --> TR_PPO
    RM --> TR_PPO
    RM_ZH --> TR_PPO
    PPOD --> TR_PPO
    TR_PPO --> PM
    
    SFT --> REF
    REF --> TR_PPO
    
    MWE --> RM
    MWE --> SFT
    MWE --> PM
    MWZ --> RM_ZH
```

Sources: [README.md:109-146]()

## PPO Training Architecture

The PPO (Proximal Policy Optimization) training process is the core of the RLHF implementation. The diagram below illustrates the PPO training architecture:

```mermaid
graph LR
    A["PolicyModel"] --> B{"Environment"}
    C["ReferenceModel"] --> D{"KL Divergence"}
    E["RewardModel"] --> F{"Reward Signal"}
    
    B --> G["Generated Responses"]
    G --> F
    F --> H["Advantages"]
    D --> I["PPO Loss Calculation"]
    H --> I
    I --> J["Policy Update"]
    J --> A
    
    subgraph "PPO Components"
        K["PPOTrainer"]
        L["Tokenizer"]
        M["BatchGenerator"]
        N["Accelerator"]
    end
    
    K --> A
    K --> C
    K --> E
    L --> K
    M --> K
    N --> K
```

The PPO training process involves:
1. The policy model generates responses to given prompts
2. The reward model evaluates these responses
3. The reference model (typically the SFT model) is used to calculate KL divergence to prevent the policy model from deviating too far
4. The PPO algorithm optimizes the policy based on rewards and KL penalties

Sources: [README.md:152-165]()

## Data Processing Pipeline

The data processing pipeline handles different types of datasets needed for reward model training and PPO training:

```mermaid
graph TD
    subgraph "Data Sources"
        A["Human Preference Dataset<br>hh-rlhf-strength-cleaned"]
        B["Prompts for PPO Training"]
    end
    
    subgraph "Data Processing Classes"
        C["RMDialogDataset"]
        D["OnlyPromptDataset"]
        E["ExperienceDataset"]
        F["PPOSFTDataset"]
    end
    
    subgraph "Training Processes"
        G["Reward Model Training"]
        H["PPO Training"]
    end
    
    A --> C
    B --> D
    D --> H
    H --> E
    E --> H
    F --> H
    C --> G
```

For reward model training, the system uses:
- `RMDialogDataset` which processes human preference data from sources like the annotated hh-rlhf dataset

For PPO training, the system uses:
- `OnlyPromptDataset` to provide prompts for response generation
- `ExperienceDataset` to store experiences (prompts, responses, rewards) gathered during training
- `PPOSFTDataset` to provide additional supervised fine-tuning data if needed

Sources: [README.md:168-175]()

## Weight Management System

MOSS-RLHF uses a weight differencing mechanism to facilitate model sharing while respecting original model licenses:

```mermaid
graph TD
    subgraph "Original Models"
        A["Original Llama-7B"]
        B["OpenChineseLlama-7B"]
    end
    
    subgraph "Weight Differencing Functions"
        C["make_diff Function"]
        D["recover Function"]
    end
    
    subgraph "Weight Differences"
        E["English Reward Model Diff"]
        F["English SFT Model Diff"]
        G["English Policy Model Diff"]
        H["Chinese Reward Model Diff"]
    end
    
    subgraph "Recovered Models"
        I["Recovered Reward Model"]
        J["Recovered SFT Model"]
        K["Recovered Policy Model"]
    end
    
    A --> C
    B --> C
    A --> D
    B --> D
    
    C --> E
    C --> F
    C --> G
    C --> H
    
    D --> I
    D --> J
    D --> K
    
    E --> D
    F --> D
    G --> D
    H --> D
```

The weight management system works as follows:
1. Weight differences are created between the original base models and the fine-tuned models
2. These differences are distributed instead of the full models
3. Users can recover the full fine-tuned models by combining the weight differences with the original base models

This approach respects the licenses of the original models while allowing the distribution of improvements made through RLHF.

Sources: [README.md:117-145]()

## Multilingual Support

MOSS-RLHF supports both English and Chinese language models:

```mermaid
graph TD
    subgraph "English Pipeline"
        A["Llama-7B"] --> B["English SFT Model"]
        B --> C["English Policy Model"]
        D["English Reward Model"] --> C
    end
    
    subgraph "Chinese Pipeline"
        E["OpenChineseLlama-7B"] --> F["Chinese SFT Model"]
        F --> G["Chinese Policy Model"]
        H["Chinese Reward Model"] --> G
    end
    
    subgraph "Training Scripts"
        I["train_ppo_en.sh"]
        J["train_ppo_zh.sh"]
        K["train_rm.sh"]
    end
    
    I --> C
    J --> G
    K --> D
    K --> H
```

The system provides separate training scripts for English and Chinese models, with appropriate weight management for each language.

Sources: [README.md:27-39](), [README.md:156-165]()

## Technical Implementation Details

The MOSS-RLHF implementation includes several key technical components:

1. **Model Architecture**:
   - Reward Model: A pre-trained language model with a value head added to predict the quality of generated responses
   - Policy Model: The model being optimized through RLHF
   - Reference Model: Typically the SFT model, used to calculate KL divergence

2. **Training Process**:
   - Reward Model Training: Uses pairwise preference data to train a model that predicts human preferences
   - PPO Training: Iteratively optimizes the policy model based on reward signals and KL divergence

3. **Weight Management**:
   - Weight Differencing: Creates and distributes only the differences between base and fine-tuned models
   - Weight Recovery: Allows users to recover full model weights by combining differences with original models

The implementation focuses on stability and efficiency in training, with the PPO-max algorithm ensuring stable model alignment with human preferences.

Sources: [README.md:60-69]()

## Conclusion

The MOSS-RLHF system architecture provides a complete pipeline for aligning large language models with human preferences through RLHF. It includes components for supervised fine-tuning, reward modeling, and policy optimization, with support for both English and Chinese language models. The weight differencing mechanism facilitates model sharing while respecting original model licenses, making it a practical solution for researchers and developers working on language model alignment.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides detailed instructions for setting up the MOSS-RLHF environment and preparing the necessary model weights for training. MOSS-RLHF requires specific dependencies and follows a multi-step setup process to ensure proper functionality of its reinforcement learning components.

For information about the overall system architecture, please see [System Architecture](#1.1).

## System Requirements

### Hardware Requirements

To effectively work with the MOSS-RLHF system, you'll need:

- CUDA-capable GPU(s) with at least 16GB VRAM (24GB+ recommended for 7B models)
- Sufficient RAM (32GB+ recommended)
- Adequate storage space for models and datasets (100GB+ recommended)

### Software Requirements

MOSS-RLHF has been tested with the following software environment:

- Python 3.8
- PyTorch 1.13.1
- CUDA 11.7

## Environment Setup

The recommended approach is to use a conda virtual environment. Follow these steps to set up your environment:

### 1. Create a New Python Virtual Environment

```bash
conda update conda -n base -c defaults
conda create -n rlhf python=3.8
conda activate rlhf
```

### 2. Install PyTorch and TensorBoard

```bash
conda install pytorch==1.13.1 pytorch-cuda=11.7 tensorboard -c pytorch -c nvidia
```

### 3. Install Additional Dependencies

```bash
conda install datasets accelerate safetensors chardet cchardet -c huggingface -c conda-forge
pip3 install transformers sentencepiece einops triton==1.0.0 rouge jionlp==1.4.14 nltk sacrebleu cpm_kernels
```

### 4. Install DeepSpeed

```bash
apt install libaio-dev
DS_BUILD_OPS=1 pip install deepspeed
```

Alternatively, you can install all dependencies from the requirements.txt file:

```bash
pip install -r requirements.txt
```

Sources: [README.md:79-107](), [requirements.txt]()

## Environment Structure

The MOSS-RLHF system consists of several interconnected components that need to be properly set up:

```mermaid
flowchart TD
    subgraph "Environment Setup"
        A["Python Virtual Environment"]
        B["PyTorch 1.13.1 + CUDA 11.7"]
        C["HuggingFace Libraries"]
        D["DeepSpeed"]
    end
    
    subgraph "Model Setup"
        E["Base Models<br>(e.g., Llama-7B)"]
        F["Weight Differentials"]
        G["Recovered Models"]
        H["Data Sources"]
    end
    
    subgraph "Training Components"
        I["Reward Model Training"]
        J["PPO Training"]
    end
    
    A --> B
    B --> C
    B --> D
    E --> G
    F --> G
    G --> I
    G --> J
    H --> I
    H --> J
    
    C -.-> I
    C -.-> J
    D -.-> I
    D -.-> J
```

Sources: [README.md]()

## Model Weight Setup

Due to licensing restrictions, MOSS-RLHF uses a weight differencing mechanism to distribute model weights. You'll need to recover the full model weights by combining the base model with the differential weights.

### Model Weight Recovery Process

```mermaid
flowchart LR
    A["Base Model<br>(e.g., Llama-7B)"] --> D["merge_weight_*.py<br>recover function"]
    B["Weight Differential<br>(from HuggingFace)"] --> D
    D --> C["Recovered Full Model"]
```

### Model Recovery Steps

#### 1. Obtain Base Models

You need to have access to the original base models:
- For English models: `decapoda-research/llama-7b-hf`
- For Chinese models: `OpenChineseLLaMA-7B`

#### 2. Download Weight Differentials

Download the weight differentials from HuggingFace:

**English Models:**
- SFT model: `fnlp/moss-rlhf-sft-model-7B-en`
- Reward model: `fnlp/moss-rlhf-reward-model-7B-en`
- Policy model: `fnlp/moss-rlhf-policy-model-7B-en`

**Chinese Models:**
- Reward model: `Ablustrund/moss-rlhf-reward-model-7B-zh`

#### 3. Recover Full Model Weights

Use the provided scripts to recover full model weights:

**For English models:**

```bash
# Reward model
python merge_weight_en.py recover --path_raw decapoda-research/llama-7b-hf --path_diff ./models/moss-rlhf-reward-model-7B-en/diff --path_tuned ./models/moss-rlhf-reward-model-7B-en/recover --model_type reward

# SFT model
python merge_weight_en.py recover --path_raw decapoda-research/llama-7b-hf --path_diff ./models/moss-rlhf-sft-model-7B-en/diff --path_tuned ./models/moss-rlhf-sft-model-7B-en/recover --model_type sft

# Policy model
python merge_weight_en.py recover --path_raw decapoda-research/llama-7b-hf --path_diff ./models/moss-rlhf-policy-model-7B-en/diff --path_tuned ./models/moss-rlhf-policy-model-7B-en/recover --model_type policy
```

**For Chinese models:**

```bash
python merge_weight_zh.py recover --path_raw decapoda-research/llama-7b-hf --path_diff ./models/moss-rlhf-reward-model-7B-zh/diff --path_tuned ./models/moss-rlhf-reward-model-7B-zh/recover
```

Sources: [README.md:114-145](), [merge_weight_en.py](), [merge_weight_zh.py]()

## Dataset Preparation

For reward model training, you'll need to prepare the appropriate human preference dataset:

1. The repository supports the use of the standard HH-RLHF dataset or the specially annotated version provided by the team
2. Download the annotated HH-RLHF dataset with preference strength: [hh-rlhf-strength-cleaned](https://huggingface.co/datasets/fnlp/hh-rlhf-strength-cleaned)

For PPO training, you'll need:
1. A trained SFT model
2. A trained reward model
3. Prompts for generating responses

Sources: [README.md:168-175]()

## Verification and Troubleshooting

After completing the installation and setup process, verify your environment:

### 1. Check GPU Availability

```bash
python -c "import torch; print(torch.cuda.is_available(), torch.cuda.device_count(), torch.cuda.get_device_name(0))"
```

This should show that CUDA is available, the number of available GPUs, and the name of the first GPU.

### 2. Verify DeepSpeed Installation

```bash
python -c "import deepspeed; print(deepspeed.__version__)"
```

### 3. Check Model Recovery

Verify that the model recovery process was successful by examining the model directories:

```bash
ls -la ./models/moss-rlhf-reward-model-7B-en/recover
```

The directory should contain the standard HuggingFace model files (config.json, pytorch_model.bin, etc.).

## Next Steps

Once your environment is set up correctly and the models are recovered, you can proceed to:

1. [Reward Model Training Pipeline](#3.2) - For training your own reward model
2. [PPO Training Pipeline](#3.1) - For aligning your model with human preferences using PPO

## Compatibility Table

| Component | Tested Version | Compatibility Notes |
|-----------|---------------|---------------------|
| Python | 3.8 | Primary version, not tested with Python 3.9+ |
| PyTorch | 1.13.1 | With CUDA 11.7 |
| transformers | 4.30.2 | HuggingFace Transformers library |
| deepspeed | 0.9.5 | For distributed training |
| accelerate | Latest | HuggingFace Accelerate library |
| GPU | NVIDIA | Tested on NVIDIA GPUs with CUDA support |

Sources: [requirements.txt](), [README.md]()

---

# Page: Core Models

# Core Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train_ppo.py](train_ppo.py)
- [utils.py](utils.py)

</details>



This page documents the core model components of the MOSS-RLHF system, which implements Reinforcement Learning from Human Feedback for large language models. These models form the foundation of the RLHF pipeline, which aligns language models with human preferences. For information about training pipelines, see [Training Pipelines](#3).

## Overview

The MOSS-RLHF system consists of four primary model types, each serving a specific purpose in the RLHF process:

```mermaid
flowchart TD
    A["Pre-trained Base LLM<br>(e.g., Llama-7B)"] --> B["SFT Model<br>(Supervised Fine-Tuned)"]
    B --> C["Policy Model<br>(Optimized via PPO)"]
    B --> D["Reference Model<br>(Fixed copy of SFT)"]
    A --> E["Reward Model<br>(Trained on preference data)"]
    
    D -- "KL divergence constraint" --> C
    E -- "Reward signal" --> C
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:2px
    style B fill:#f5f5f5,stroke:#333,stroke-width:2px 
    style C fill:#f5f5f5,stroke:#333,stroke-width:2px
    style D fill:#f5f5f5,stroke:#333,stroke-width:2px
    style E fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [README.md:60-69](). [train_ppo.py:163-180]()

## Model Architectures

The MOSS-RLHF system implements two primary model architectures based on the LLaMA architecture:

```mermaid
classDiagram
    class LlamaForCausalLM {
        +forward()
        +generate()
    }
    
    class Llama {
        -opt
        -tokenizer
        +forward(decoder_input, incr_state)
        +generate(batch, **kwargs)
    }
    
    class LlamaRewardModel {
        -opt
        -tokenizer
        -reward_head: Linear(hidden_size, 1)
        +forward(decoder_input, only_last)
    }
    
    LlamaForCausalLM <|-- Llama
    LlamaForCausalLM <|-- LlamaRewardModel
    
    note for Llama "Used for SFT, Policy, and Reference models"
    note for LlamaRewardModel "Used for Reward model"
```

Sources: [train_ppo.py:15-135]()

### 1. Llama (SFT, Policy, and Reference Models)

The `Llama` class extends `LlamaForCausalLM` and is used for models that generate text:

```mermaid
flowchart LR
    subgraph "Llama Class Functionality"
        A["forward()"] --> B["Process input with<br>attention masks"]
        B --> C["Return logits and<br>incremental states"]
        
        D["generate()"] --> E["Iterative token<br>generation"]
        E --> F["Apply temperature<br>& repetition penalty"]
        F --> G["Apply nucleus<br>sampling (top-p)"]
        G --> H["Return generated<br>responses"]
    end
```

Key implementation details:
- Forward pass handles attention masking and incremental states for efficient generation
- Generation includes temperature control, repetition penalty, and nucleus (top-p) sampling
- Provides length normalization for scoring generation candidates

Sources: [train_ppo.py:15-110](), [utils.py:143-158]()

### 2. LlamaRewardModel (Reward Model)

The `LlamaRewardModel` class extends `LlamaForCausalLM` but adds a reward head for scoring text:

```mermaid
flowchart LR
    subgraph "LlamaRewardModel Functionality"
        A["Input text"] --> B["Process through<br>LLaMA backbone"]
        B --> C["Extract hidden states"]
        C --> D["Linear reward head"]
        D --> E["Scalar reward score"]
    end
```

Key implementation details:
- Adds a single linear layer (reward head) on top of the LLaMA model
- Can extract rewards from only the last token or all tokens in a sequence
- Returns scalar values representing the quality/preference score of the input text

Sources: [train_ppo.py:113-135]()

## Model Roles and Relationships

Each model in the MOSS-RLHF system plays a specific role in the RLHF pipeline:

```mermaid
flowchart TD
    subgraph "RLHF Training Process"
        A["SFT Model<br>(Llama Class)"] --> B{"Generate responses<br>to prompts"}
        B --> C["Policy Model<br>(Llama Class)"]
        
        D["Reference Model<br>(Llama Class)"] --> E{"Calculate KL<br>divergence"}
        F["Reward Model<br>(LlamaRewardModel)"] --> G{"Calculate reward<br>for responses"}
        
        E --> H["PPO Loss"]
        G --> H
        H --> I["Update Policy Model"]
        I --> C
    end
```

Sources: [train_ppo.py:174-183]()

### SFT Model

- **Purpose**: Provides the starting point for RL optimization after supervised fine-tuning on demonstration data
- **Implementation**: Uses the `Llama` class
- **Usage**: Serves as the initial checkpoint for both the policy and reference models

### Policy Model

- **Purpose**: The model being actively optimized through PPO to align with human preferences
- **Implementation**: Uses the `Llama` class
- **Usage**: Generates responses that are evaluated by the reward model and optimized via PPO

### Reference Model

- **Purpose**: Constrains policy model updates to prevent significant divergence from the original behavior
- **Implementation**: Uses the `Llama` class (identical to SFT model but kept frozen)
- **Usage**: Computes KL divergence with the policy model to regularize updates

### Reward Model

- **Purpose**: Provides the reward signal that guides policy optimization
- **Implementation**: Uses the `LlamaRewardModel` class with additional reward head
- **Usage**: Scores generated responses to provide the reinforcement learning reward signal

Sources: [train_ppo.py:163-183]()

## Model Variants and Languages

MOSS-RLHF supports both English and Chinese language models:

| Model Type | English | Chinese |
|------------|---------|---------|
| Base Model | Llama-7B | OpenChineseLlama-7B |
| SFT Model | moss-rlhf-sft-model-7B-en | Not publicly released |
| Reward Model | moss-rlhf-reward-model-7B-en | moss-rlhf-reward-model-7B-zh |
| Policy Model | moss-rlhf-policy-model-7B-en | Not publicly released |

Sources: [README.md:27-39](), [README.md:42-57]()

## Model Loading and Weight Management

MOSS-RLHF implements a weight differencing mechanism to share model improvements without distributing complete weights:

```mermaid
flowchart TD
    subgraph "Weight Management System"
        A["Original Base Model<br>(e.g., Llama-7B)"] --> B{"Weight Differencing<br>Algorithm"}
        C["MOSS-RLHF Models"] --> B
        
        B --> D["Model Weight Differences<br>(Distributable)"]
        
        A --> E{"Weight Recovery<br>Algorithm"}
        D --> E
        
        E --> F["Reconstructed<br>MOSS-RLHF Models"]
    end
```

Key components of the weight management system:
- Original base models (Llama-7B, OpenChineseLlama-7B) provide the foundation
- Weight differences are computed and distributed instead of full model weights
- Recovery process combines original weights with differences to reconstruct full models

The weight differencing system is implemented in:
- `merge_weight_en.py` for English models
- `merge_weight_zh.py` for Chinese models

Example recovery process:
```
python merge_weight_en.py recover \
  --path_raw decapoda-research/llama-7b-hf \
  --path_diff ./models/moss-rlhf-reward-model-7B-en/diff \
  --path_tuned ./models/moss-rlhf-reward-model-7B-en/recover \
  --model_type reward
```

Sources: [README.md:110-146]()

## Model Initialization in Training

During training, models are initialized sequentially:

```mermaid
sequenceDiagram
    participant Main as "Main Training Loop"
    participant Policy as "Policy Model"
    participant Critic as "Critic Model"
    participant Ref as "Reference Model"
    participant Reward as "Reward Model"
    participant Trainer as "PPO Trainer"
    
    Main->>Policy: Load from path
    Main->>Critic: Load from path
    Main->>Ref: Copy from Policy
    Main->>Reward: Copy from Critic
    Main->>Trainer: Initialize with all models
    Trainer->>Main: Begin training
```

Sources: [train_ppo.py:163-183]()

This initialization process ensures that the models work together properly:
1. Policy and critic models are loaded from their respective paths
2. Reference model is initialized from the same checkpoint as the policy model
3. Reward model is initialized from the same checkpoint as the critic model
4. All models are passed to the PPO trainer for the RLHF training process

---

# Page: Reward Model

# Reward Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rm/reward_datahelper.py](rm/reward_datahelper.py)
- [rm/reward_trainer.py](rm/reward_trainer.py)
- [train_rm.py](train_rm.py)

</details>



The Reward Model is a critical component in the MOSS-RLHF system that learns to predict human preferences between different responses to the same prompt. It serves as the feedback mechanism that guides the reinforcement learning process, providing reward signals that help align the language model with human preferences. This page describes the architecture, implementation, and training process of the Reward Model within the broader RLHF pipeline.

For information about how the trained Reward Model is used during reinforcement learning, see [Policy Model](#2.2).

## Architecture

The Reward Model in MOSS-RLHF is implemented as a modified language model with an additional reward head that outputs a scalar value representing the predicted human preference for a given response.

```mermaid
graph TD
    subgraph "LlamaRewardModel Architecture"
        A["Base LLM (LlamaForCausalLM)"] --> B["Hidden States"]
        B --> C["Reward Head\n(Linear Layer)"]
        C --> D["Scalar Reward Value"]
        
        E["Input Tokens"] --> A
        
        subgraph "Optional Components"
            B --> F["LM Head"]
            F --> G["Language Modeling Logits"]
        end
    end
```

Sources: [train_rm.py:13-43]()

The `LlamaRewardModel` class extends `LlamaForCausalLM` with the following key modifications:

1. A **reward head** - A linear layer that takes the final hidden state of the last token and outputs a scalar reward value.
2. Optional **language modeling** capabilities - Can be enabled to calculate language modeling loss alongside reward prediction.

The architecture is designed to process pairs of responses (chosen and rejected) and predict a higher reward for the preferred response.

### Key Components

```mermaid
classDiagram
    class LlamaRewardModel {
        +torch.nn.Linear reward_head
        +bool calculate_lm_loss
        +forward(decoder_input, rank_all)
    }
    
    class LlamaForCausalLM {
        +model
        +lm_head
    }
    
    LlamaRewardModel --|> LlamaForCausalLM : extends
```

Sources: [train_rm.py:13-43]()

The reward model has two prediction modes:
- **Default mode**: Outputs a scalar reward based on the last token's hidden state
- **Rank all mode**: Produces token-level reward values for all tokens in the sequence

## Data Handling

The reward model training process requires a specific data format consisting of triplets: context, chosen response, and rejected response.

```mermaid
graph LR
    subgraph "Input Data Structure"
        A["Context\n(Prompt)"] --> B["Chosen Response\n(Higher Human Preference)"]
        A --> C["Rejected Response\n(Lower Human Preference)"]
    end
    
    subgraph "Dataset Processing"
        D["RMDialogDataset"] --> E["Tokenization"]
        E --> F["Batching"]
        F --> G["Training Samples"]
    end
```

Sources: [rm/reward_datahelper.py:37-207]()

The `RMDialogDataset` class handles:
1. Loading human preference data from JSON files
2. Tokenizing the context and responses
3. Creating positive and negative examples for comparison
4. Batching samples for efficient training

### Data Format

Each training example consists of:
- A context (dialogue history)
- A chosen response (preferred by humans)
- A rejected response (less preferred by humans)

These examples are processed to create pairs of sequences (context+chosen, context+rejected) that are used to train the reward model to distinguish between preferred and non-preferred responses.

Sources: [rm/reward_datahelper.py:82-103]()

## Training Process

The reward model is trained to maximize the predicted reward difference between chosen and rejected responses.

```mermaid
graph TD
    subgraph "Reward Model Training Process"
        A["Input Batch\n(Context+Chosen, Context+Rejected)"] --> B["Forward Pass"]
        B --> C["Calculate Rewards"]
        C --> D["Calculate Probability\nP(chosen > rejected)"]
        D --> E["Optimize Negative Log Likelihood"]
    end
    
    subgraph "Optional LM Loss"
        C --> F["Calculate LM Logits"]
        F --> G["Calculate LM Loss"]
        G --> H["Weighted Combined Loss"]
        E --> H
    end
    
    H --> I["Backpropagation"]
    I --> J["Update Model"]
```

Sources: [rm/reward_trainer.py:134-166]()

### Loss Function

The primary loss function used for training is based on the binary preference between two responses:

1. For each (chosen, rejected) pair, calculate scalar rewards
2. Calculate the probability that the chosen response is better: `P = sigmoid(reward_chosen - reward_rejected)`
3. Optimize the negative log likelihood: `-log(P)`

Optionally, an additional language modeling loss can be included with a configurable weight factor.

Sources: [rm/reward_trainer.py:134-166]()

### Training Configuration

The `RewardTrainer` class manages the training process with the following capabilities:

- Learning rate scheduling with warmup and inverse square root decay
- Distributed training support
- Gradient checkpointing for memory efficiency
- Regular evaluation and checkpointing
- Comprehensive metrics tracking

Sources: [rm/reward_trainer.py:42-396]()

## Integration with RLHF Pipeline

The reward model is a critical component of the RLHF pipeline, providing feedback that guides the policy model optimization.

```mermaid
graph TD
    subgraph "RLHF Pipeline"
        A["Pre-trained LLM"] --> B["SFT Model"]
        
        subgraph "Reward Model Training"
            C["Human Preference Dataset"] --> D["RMDialogDataset"]
            D --> E["RewardTrainer"]
            E --> F["Trained Reward Model"]
        end
        
        subgraph "PPO Training"
            B --> G["Policy Model"]
            F --> H["Reward Signal"]
            H --> I["PPO Optimization"]
            I --> G
        end
    end
```

Sources: [train_rm.py:45-103]()

The reward model is trained before the reinforcement learning phase and remains fixed during PPO training. It evaluates the quality of responses generated by the policy model, providing a scalar reward that serves as the optimization target.

## Implementation Details

### Model Initialization

The reward model can be initialized either from a pre-trained language model or from a checkpoint of a previously trained reward model:

```mermaid
graph TD
    subgraph "Model Initialization"
        A["Command Line Arguments"] --> B{"Init checkpoint\nspecified?"}
        B -->|"Yes"| C["Load from checkpoint"]
        B -->|"No"| D["Load pre-trained LLM"]
        C --> E["Add reward head"]
        D --> E
        E --> F["Initialize Trainer"]
    end
```

Sources: [train_rm.py:77-96]()

### Key Configuration Options

The reward model training can be customized with several configuration options:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `reward_lm_loss_factor` | Weight for optional language modeling loss | 0.0 |
| `batch_size` | Training batch size | - |
| `gradient_checkpoint` | Whether to use gradient checkpointing | False |
| `validation_metric` | Metric for model validation | "rm_acc" |
| `lr` | Learning rate | - |
| `warmup_steps` | Number of warmup steps for LR scheduler | - |
| `save_per_step` | Number of steps between checkpoints | - |

Sources: [train_rm.py:45-103](), [rm/reward_trainer.py:42-105]()

### Performance Metrics

The reward model training tracks several metrics:

- `rm_acc`: Accuracy of preference prediction
- `rm_loss`: Loss for the reward prediction
- `clen`: Average context length
- `ctrunc`: Average truncation rate
- `ppl`: Perplexity (if LM loss is enabled)
- `token_acc`: Token prediction accuracy (if LM loss is enabled)
- `lm_loss`: Language modeling loss (if enabled)

Sources: [rm/reward_trainer.py:84-104]()

## Usage Example

Training a reward model requires:

1. A dataset of human preferences
2. A pre-trained language model
3. Configuration for training parameters

The training script handles the process from initialization to evaluation:

```
python train_rm.py --hf_model_name_or_path <path_to_base_model> \
                   --data_path <path_to_preference_data> \
                   --model_save_path <path_for_checkpoints> \
                   --reward_lm_loss_factor 0.1 \
                   --batch_size 8 \
                   --gradient_checkpoint True \
                   --train_steps 10000 \
                   --validation_metric rm_acc \
                   --save_per_step 1000
```

Once trained, the reward model can be used to evaluate responses or provide rewards during the PPO training phase of RLHF.

Sources: [train_rm.py:45-103]()

## Conclusion

The Reward Model is a foundational component of the MOSS-RLHF system, enabling the alignment of language models with human preferences. By learning to predict which responses humans would prefer, it provides the feedback mechanism necessary for reinforcement learning. The implementation in this codebase supports both English and Chinese models, with options for distributed training and various optimization strategies.

The modular design allows for flexibility in configuration and integration with other components of the RLHF pipeline, making it a powerful tool for improving language model alignment.

---

# Page: Policy Model

# Policy Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train_ppo.py](train_ppo.py)
- [utils.py](utils.py)

</details>



## Purpose and Scope

The Policy Model is the final optimized model in the MOSS-RLHF pipeline that generates text aligned with human preferences. It represents the culmination of the RLHF process, where a Supervised Fine-Tuned (SFT) model is further refined through Reinforcement Learning from Human Feedback using Proximal Policy Optimization (PPO). 

This document details the Policy Model's architecture, implementation, and role in the RLHF system. For information about the Reward Model that provides the reinforcement signal, see [Reward Model](#2.1).

Sources: [README.md:38-39](), [README.md:44-51]()

## Model Architecture

The Policy Model in MOSS-RLHF is implemented as the `Llama` class in `train_ppo.py`, which inherits from Hugging Face's `LlamaForCausalLM`. It maintains the core Llama architecture while adding functionality needed for reinforcement learning and generation.

```mermaid
graph TD
    subgraph "Policy Model Architecture"
        Input["Input Tokens"] --> Embedding["Embedding Layer"]
        Embedding --> TransformerLayers["Transformer Layers"]
        TransformerLayers --> LMHead["Language Modeling Head"]
        LMHead --> Logits["Output Logits"]
        
        subgraph "Generation Process"
            Logits --> NucleusSampling["Nucleus Sampling"]
            NucleusSampling --> TokenSelection["Token Selection"]
        end
    end
```

Sources: [train_ppo.py:15-110]()

## Initialization and Configuration

The Policy Model is initialized from pre-trained weights, typically starting from an SFT model. During training, it's loaded with:

```mermaid
graph LR
    subgraph "Policy Model Initialization"
        PretrainedPath["policy_model_path"] --> LoadModel["Llama.from_pretrained()"]
        Options["Training Options"] --> LoadModel
        Tokenizer["Tokenizer"] --> LoadModel
        LoadModel --> PolicyModel["Policy Model"]
        PolicyModel --> GradCheckpoint["Set Gradient Checkpointing"]
    end
```

Sources: [train_ppo.py:164-166](), [train_ppo.py:182]()

## Key Functional Components

### Forward Processing

The `forward` method processes input tokens and returns logits and incremental states for efficient autoregressive generation:

```mermaid
graph LR
    subgraph "Forward Method Flow"
        DecoderInput["decoder_input"] --> AttentionMask["Create attention_mask"]
        IncrState["incr_state (optional)"] --> |"If present"| TruncateInput["Truncate input to last token"]
        AttentionMask --> ModelForward["super().forward()"]
        TruncateInput --> ModelForward
        ModelForward --> Logits["logits"]
        ModelForward --> NewIncrStates["new_incr_states"]
        Logits --> Return["Return (logits, new_incr_states)"]
        NewIncrStates --> Return
    end
```

The forward method handles:
- Creating attention masks from input tokens
- Processing incremental states for efficient generation
- Returning logits and updated incremental states

Sources: [train_ppo.py:21-38]()

### Text Generation

The Policy Model implements text generation with nucleus sampling via the `generate` method:

```mermaid
graph TD
    subgraph "Generation Process"
        Input["Decoder Input"] --> InitState["Initialize Generation State"]
        InitState --> GenerationLoop["Generation Loop"]
        GenerationLoop --> ForwardPass["Call forward() for Next Token Logits"]
        ForwardPass --> ApplyRepPenalty["Apply Repetition Penalty"]
        ApplyRepPenalty --> ApplyTemperature["Apply Temperature"]
        ApplyTemperature --> NucleusSampling["Top-p (Nucleus) Sampling"]
        NucleusSampling --> SelectToken["Select Next Token"]
        SelectToken --> AppendToken["Append to Output Sequence"]
        AppendToken --> CheckEOS["Check for EOS or Max Length"]
        CheckEOS -->|"Not Done"| ForwardPass
        CheckEOS -->|"Done"| FinishGeneration["Finish Generation"]
    end
```

Key parameters include:
- `maxlen_res`: Maximum response length
- `temperature`: Controls randomness
- `repetition_penalty`: Penalizes repeated tokens
- `topp`: Controls nucleus sampling threshold

Sources: [train_ppo.py:40-110](), [utils.py:143-158]()

## Integration with PPO Training

The Policy Model is optimized through PPO, which requires interactions with multiple components:

```mermaid
graph TD
    subgraph "PPO Training System"
        PM["PolicyModel (Llama)"] --> Generate["Generate Responses"]
        Generate --> Evaluate["Evaluate Responses"]
        
        RM["RewardModel (LlamaRewardModel)"] --> Evaluate
        Evaluate --> CalculateRewards["Calculate Rewards"]
        
        CM["CriticModel (LlamaRewardModel)"] --> CalculateAdvantage["Calculate Advantage"]
        CalculateRewards --> CalculateAdvantage
        
        RefM["ReferenceModel (Llama)"] --> CalculateKL["Calculate KL Divergence"]
        PM --> CalculateKL
        
        CalculateAdvantage --> ComputePPOLoss["Compute PPO Loss"]
        CalculateKL --> ComputePPOLoss
        
        ComputePPOLoss --> UpdatePolicy["Update Policy Model"]
        UpdatePolicy --> PM
    end
```

During PPO training:
1. The Policy Model generates responses to prompts
2. The Reward Model evaluates these responses
3. The Critic Model helps calculate advantages
4. The Reference Model provides a KL divergence term to prevent the policy from drifting too far
5. The policy is updated to maximize rewards while staying close to the reference

Sources: [train_ppo.py:137-185](), [README.md:71-77]()

## Policy Model Weights Management

MOSS-RLHF implements a weight differencing system to distribute model improvements while respecting original model licenses:

```mermaid
graph TD
    subgraph "Policy Model Weight Management"
        OriginalLlama["Original Llama-7B"] --> Recovery["Recovery Process"]
        WeightDiff["Policy Model Weight Differences"] --> Recovery
        Recovery --> FullPolicyModel["Full Policy Model"]
        
        subgraph "Using merge_weight_en.py"
            CMD["python merge_weight_en.py recover"]
            PathRaw["--path_raw decapoda-research/llama-7b-hf"]
            PathDiff["--path_diff ./models/.../diff"]
            PathTuned["--path_tuned ./models/.../recover"]
            ModelType["--model_type policy"]
        end
    end
```

Sources: [README.md:120-142]()

## Relationship with Other Models

The Policy Model is part of an ecosystem of models in the MOSS-RLHF system:

```mermaid
graph LR
    subgraph "MOSS-RLHF Model Relationships"
        BaseLLM["Base LLM (Llama-7B)"] --> SFT["SFT Model"]
        SFT --> Policy["Policy Model"]
        SFT --> Reference["Reference Model (Copy of SFT)"]
        
        HumanPref["Human Preference Data"] --> RM["Reward Model"]
        
        Reference --> |"KL Divergence"| PPO["PPO Training"]
        Policy --> |"Actions"| PPO
        RM --> |"Rewards"| PPO
        PPO --> |"Updates"| Policy
    end
```

Key relationships:
- Starts from an SFT model
- Constrained by the reference model (usually identical to initial SFT model)
- Guided by the reward model's feedback
- Enhanced through PPO training

Sources: [train_ppo.py:164-180](), [README.md:61-69]()

## Deployment and Usage

The trained Policy Model can be used for generating human-aligned responses. MOSS-RLHF provides pre-trained English policy models that can be recovered using weight differences:

1. Download the weight differences from Hugging Face:
   ```
   https://huggingface.co/fnlp/moss-rlhf-policy-model-7B-en
   ```

2. Recover the full model by merging with Llama-7B:
   ```
   python merge_weight_en.py recover --path_raw decapoda-research/llama-7b-hf --path_diff ./models/moss-rlhf-policy-model-7B-en/diff --path_tuned ./models/moss-rlhf-policy-model-7B-en/recover --model_type policy
   ```

The resulting model can be loaded using Hugging Face's `AutoModelForCausalLM`.

Sources: [README.md:38-39](), [README.md:120-142]()

---

# Page: Training Pipelines

# Training Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train_ppo.py](train_ppo.py)
- [train_rm.py](train_rm.py)
- [utils.py](utils.py)

</details>



This document provides a comprehensive overview of the training pipelines implemented in MOSS-RLHF. These pipelines form the core of the system's ability to align large language models with human preferences through reinforcement learning from human feedback (RLHF).

For information about the specific model architectures used within these pipelines, see [Core Models](#2).

## Pipeline Overview

MOSS-RLHF implements two main training pipelines that form stages 2 and 3 of the complete RLHF methodology:

1. **Reward Model Training Pipeline**: Trains a model to predict human preferences between different responses to the same prompt
2. **PPO (Proximal Policy Optimization) Training Pipeline**: Uses the reward model to optimize a policy model that generates responses aligned with human preferences

The following diagram illustrates how these pipelines fit into the overall RLHF workflow:

```mermaid
graph TD
    A["Pre-trained LLM<br>Llama-7B/OpenChineseLlama-7B"] --> B["SFT Model"]
    B -->|"Generate Responses"| C["Human Preference Data"]
    C --> D["Reward Model Training"]
    B --> E["Policy Model Training<br>with PPO"]
    D -->|"Provides Reward Signal"| E
    E --> F["Final Policy Model<br>Aligned with Human Preferences"]
    
    subgraph "Stage 1: Supervised Fine-Tuning"
        B
    end
    subgraph "Stage 2: Reward Modeling"
        C
        D
    end
    subgraph "Stage 3: Reinforcement Learning"
        E
        F
    end
```

Sources:
- [README.md:60-77]()
- [train_rm.py:1-104]()
- [train_ppo.py:1-190]()

## Reward Model Training Pipeline

The reward model training pipeline creates a model that can predict human preferences by assigning scalar reward values to generated text.

### Reward Model Architecture and Training Flow

```mermaid
graph TD
    subgraph "Reward Model Architecture"
        Input["Input Text"] --> Tokenizer["Tokenizer"]
        Tokenizer --> LlamaBackbone["Llama Backbone"]
        LlamaBackbone --> LastHidden["Last Hidden State"]
        LastHidden --> RewardHead["Reward Head<br>(Linear Layer)"]
        RewardHead --> Score["Scalar Reward Score"]
    end
    
    subgraph "Training Process"
        HHData["Human Preference Dataset<br>hh-rlhf-strength-cleaned"] --> RMDataset["RMDialogDataset"]
        RMDataset --> DataLoader["DataLoader"]
        
        PreLLM["Pre-trained LLM"] --> RModel["LlamaRewardModel"]
        
        DataLoader --> Trainer["RewardTrainer"]
        RModel --> Trainer
        
        Trainer --> TrainingLoop["Training Loop"]
        TrainingLoop --> Loss["Comparative Loss<br>(preferred > non-preferred)"]
        Loss --> Update["Parameter Update"]
        Update --> Checkpoint["Model Checkpointing"]
    end
```

The reward model is implemented as a class that extends `LlamaForCausalLM` with an additional reward head that outputs a scalar value:

```python
class LlamaRewardModel(LlamaForCausalLM):
    def __init__(self, config, opt, tokenizer):
        super().__init__(config)
        self.reward_head = torch.nn.Linear(config.hidden_size, 1, bias=False)
        
    def forward(self, decoder_input, rank_all=False):
        # Process input through the model
        output = self.model.forward(input_ids=decoder_input, 
                                     attention_mask=attention_mask, 
                                     return_dict=True)
        
        # Extract hidden states and compute reward
        if not rank_all:
            # Only get reward for the last token
            logits = self.reward_head(output.last_hidden_state[:, -1, :]).squeeze(-1)
        else:
            # Get reward for all tokens
            logits = self.reward_head(output.last_hidden_state).squeeze(-1)
            
        return (logits,)
```

The training process involves:
1. Loading paired examples where humans preferred one response over another
2. Training the model to assign higher scores to preferred responses
3. Using a comparative loss function to optimize the model parameters

Sources:
- [train_rm.py:13-43]()
- [README.md:168-175]()

## PPO Training Pipeline

The PPO training pipeline optimizes a policy model to generate responses that maximize rewards according to the reward model, while maintaining reasonable similarity to a reference model.

### PPO Training Components and Workflow

```mermaid
graph TD
    subgraph "Model Components"
        Policy["Policy Model<br>(LlamaForCausalLM)"]
        Ref["Reference Model<br>(Frozen SFT Model)"]
        RModel["Reward Model<br>(LlamaRewardModel)"]
        Critic["Critic Model<br>(Value Estimator)"]
    end
    
    subgraph "Data Flow"
        Prompts["Training Prompts"] --> OnlyPrompt["OnlyPromptDataset"]
        OnlyPrompt --> PPOTrainer["PPOTrainer"]
        PPOTrainer --> Experience["ExperienceDataset"]
        Experience --> PPOTrainer
    end
    
    subgraph "Training Loop"
        Generate["Generate Responses"] --> Evaluate["Evaluate Rewards"]
        Evaluate --> Advantage["Calculate Advantages"]
        Advantage --> KL["Apply KL Penalty"]
        KL --> Loss["Compute PPO Loss"]
        Loss --> Update["Update Policy"]
    end
    
    Policy --> PPOTrainer
    Ref --> PPOTrainer
    RModel --> PPOTrainer
    Critic --> PPOTrainer
    
    PPOTrainer --> Generate
    Evaluate --> RModel
    KL --> Ref
    Update --> Policy
```

The PPO generation and optimization process:

```mermaid
graph LR
    Prompt["Prompt"] --> PolicyModel["Policy Model"]
    PolicyModel --> Response["Generated Response"]
    
    Response --> RewardModel["Reward Model"]
    RewardModel --> RewardScore["Reward Score"]
    
    Response --> RefModel["Reference Model"]
    Response --> PolicyEval["Policy Evaluation"]
    
    RefModel --> RefProbs["Reference Log Probs"]
    PolicyEval --> PolicyProbs["Policy Log Probs"]
    
    RefProbs --> KLDiv["KL Divergence"]
    PolicyProbs --> KLDiv
    
    RewardScore --> PPOLoss["PPO Loss Calculation"]
    KLDiv --> PPOLoss
    
    PPOLoss --> PolicyUpdate["Policy Parameter Update"]
    PolicyUpdate --> PolicyModel
```

The PPO pipeline uses several model classes:

1. `Llama` class for policy and reference models (extends `LlamaForCausalLM`):
   - Handles text generation with parameters like temperature and repetition penalty
   - Implements nucleus sampling for response generation

2. `LlamaRewardModel` class for reward and critic models:
   - Evaluates the quality of generated responses
   - Provides reward signals for optimization

Sources:
- [train_ppo.py:15-135]()
- [README.md:114-165]()

## Implementation Details

### Reward Model Training Implementation

The reward model training process is implemented in `train_rm.py`. Key components include:

1. **Initialization**:
   ```python
   # Load initial model
   model = LlamaRewardModel.from_pretrained(
       opt.hf_model_name_or_path, opt, get_tokenizer(opt)
   )
   
   # Create trainer
   trainer = RewardTrainer(opt, model, accelerator)
   ```

2. **Training Process**:
   - Load human preference data (hh-rlhf-strength-cleaned dataset)
   - Process data through the model to get reward scores
   - Compute comparative loss between preferred and non-preferred responses
   - Update model parameters to maximize this objective

3. **Execution**:
   ```bash
   # Train reward model
   bash train_rm.sh
   ```

Sources:
- [train_rm.py:45-103]()
- [README.md:168-175]()

### PPO Training Implementation

The PPO training process is implemented in `train_ppo.py`. Key components include:

1. **Model Initialization**:
   ```python
   # Load policy model
   policy_model = Llama.from_pretrained(opt.policy_model_path, opt, tokenizer)
   
   # Load critic model
   critic_model = LlamaRewardModel.from_pretrained(opt.critic_model_path, opt, tokenizer)
   
   # Load reference model
   ref_model = Llama.from_pretrained(opt.policy_model_path, opt, tokenizer)
   
   # Load reward model
   reward_model = LlamaRewardModel.from_pretrained(opt.critic_model_path, opt, tokenizer)
   ```

2. **PPO Training Process**:
   - Generate responses using the policy model
   - Evaluate responses with the reward model
   - Calculate KL divergence between policy and reference models
   - Compute PPO loss and update policy model parameters
   - Repeat this process for multiple iterations

3. **Execution**:
   ```bash
   # For English models
   bash train_ppo_en.sh
   
   # For Chinese models
   bash train_ppo_zh.sh
   ```

Sources:
- [train_ppo.py:137-190]()
- [README.md:156-165]()

## Technical Components

### Model Interaction

The training pipelines involve complex interactions between different models:

| Model | Role | Implementation |
|-------|------|---------------|
| Policy Model | Generates responses to prompts; being optimized | Llama class in train_ppo.py |
| Reference Model | Provides baseline for KL divergence calculation | Frozen copy of SFT model |
| Reward Model | Evaluates quality of generated responses | LlamaRewardModel in train_rm.py |
| Critic Model | Estimates value function for PPO | Shares architecture with reward model |

### Distributed Training Support

Both pipelines support distributed training through the Accelerate library:

```python
# Setup accelerator for distributed training
accelerator = setup_accelerator()

# Configure deepspeed
deepspeed_states = AcceleratorState().deepspeed_plugin
deepspeed_states.deepspeed_config["train_micro_batch_size_per_gpu"] = opt.batch_size
```

This enables efficient training across multiple GPUs and nodes, with support for:
- Gradient checkpointing
- Mixed precision training
- Distributed data parallelism

Sources:
- [train_ppo.py:138-151]()
- [train_rm.py:46-69]()
- [utils.py:9-18]()

### Utility Functions

The training pipelines leverage various utility functions from `utils.py`:

1. **Distributed Training Utilities**:
   - `setup_accelerator()`: Initializes the Accelerator for distributed training
   - `synchronize_if_distributed()`: Synchronizes processes in distributed setting

2. **Training Utilities**:
   - `whiten()`: Normalizes reward values
   - `RunningMoments`: Tracks statistics of data streams
   - `top_p_logits()`: Implements nucleus sampling for text generation

3. **Logging and Monitoring**:
   - `print_rank_0()`: Prints information from the main process only

Sources:
- [utils.py:1-187]()

## Multilingual Support

MOSS-RLHF supports training in both English and Chinese:

- **English Pipeline**: Uses Llama-7B as base model
  - SFT model: moss-rlhf-sft-model-7B-en
  - Reward model: moss-rlhf-reward-model-7B-en
  - Policy model: moss-rlhf-policy-model-7B-en

- **Chinese Pipeline**: Uses OpenChineseLlama-7B as base model
  - Reward model: moss-rlhf-reward-model-7B-zh

Each language has dedicated training scripts (e.g., `train_ppo_en.sh` vs `train_ppo_zh.sh`) and weight management utilities (e.g., `merge_weight_en.py` vs `merge_weight_zh.py`).

Sources:
- [README.md:28-39]()
- [README.md:124-145]()

## Training Pipeline Integration

The following diagram illustrates how the reward model and PPO training pipelines integrate with each other:

```mermaid
graph TD
    subgraph "Reward Model Training"
        HH["Human Preference Dataset"] --> RMTrain["RewardTrainer"]
        PreLLM["Pre-trained LLM"] --> RM["LlamaRewardModel"]
        RMTrain --> RM
    end
    
    subgraph "PPO Training"
        Prompts["Training Prompts"] --> PPOTrain["PPOTrainer"]
        SFT["SFT Model"] --> Policy["Policy Model"]
        SFT --> RefModel["Reference Model"]
        RM --> PPOTrain
        Policy --> PPOTrain
        RefModel --> PPOTrain
        PPOTrain --> Policy
    end
    
    RM -->|"Provides Reward Signal"| PPOTrain
```

This integration forms a complete RLHF system where:
1. The reward model is trained on human preference data
2. The trained reward model guides the optimization of the policy model
3. The final policy model produces responses aligned with human preferences

Sources:
- [README.md:60-77]()
- [train_ppo.py:182-183]()

---

# Page: PPO Training Pipeline

# PPO Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config_ppo.py](config_ppo.py)
- [train_ppo.py](train_ppo.py)
- [train_ppo_en.sh](train_ppo_en.sh)
- [train_ppo_zh.sh](train_ppo_zh.sh)
- [utils.py](utils.py)

</details>



This document provides a technical overview of the Proximal Policy Optimization (PPO) training pipeline in the MOSS-RLHF system. The PPO training represents the final phase of Reinforcement Learning from Human Feedback (RLHF), where a pre-trained language model is optimized based on reward signals derived from human preferences.

For information about reward model training, see [Reward Model Training Pipeline](#3.2). For information about data handling in PPO, see [PPO Data Handling](#3.1.1).

## 1. Pipeline Architecture

The PPO training pipeline optimizes a policy model (language model) using reinforcement learning with rewards derived from a trained reward model, while keeping the policy from deviating too far from a reference model.

### PPO Training Process

```mermaid
flowchart TD
    subgraph "Models"
        A["Policy Model\n(Llama)"] 
        B["Reference Model\n(Llama)"]
        C["Critic Model\n(LlamaRewardModel)"]
        D["Reward Model\n(LlamaRewardModel)"]
    end
    
    subgraph "Training Loop"
        E["Sample Responses\nfrom Environment"]
        F["Compute Rewards"]
        G["Calculate Advantages\n(GAE)"]
        H["Optimize Policy\nwith PPO Loss"]
        I["Optimize Critic"]
    end
    
    A -->|"Generate Responses"| E
    E -->|"Prompt + Response"| F
    D -->|"Score Responses"| F
    B -->|"KL Penalty"| H
    F -->|"Reward Values"| G
    C -->|"Value Estimates"| G
    G -->|"Advantages"| H
    H -->|"Update Weights"| A
    G -->|"TD Error"| I
    I -->|"Update Weights"| C

    classDef modelNode fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef processNode fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    class A,B,C,D modelNode
    class E,F,G,H,I processNode
```

Sources: [train_ppo.py:137-183]()

## 2. Core Components

### 2.1 Key Models

The PPO training pipeline uses four distinct models that work together:

| Model Type | Class | Purpose |
|------------|-------|---------|
| Policy Model | `Llama` | The model being optimized to follow human preferences |
| Reference Model | `Llama` | Copy of the initial policy model to prevent excessive drift |
| Critic Model | `LlamaRewardModel` | Estimates value functions for PPO advantage calculation |
| Reward Model | `LlamaRewardModel` | Provides reward signals for generated responses |

All models are based on the Llama architecture, with the reward and critic models including an additional reward head.

```mermaid
classDiagram
    LlamaForCausalLM <|-- Llama
    LlamaForCausalLM <|-- LlamaRewardModel
    
    class LlamaForCausalLM {
        +model
        +forward()
    }
    
    class Llama {
        +tokenizer
        +opt
        +forward(decoder_input, incr_state)
        +generate(batch)
    }
    
    class LlamaRewardModel {
        +tokenizer
        +opt
        +reward_head
        +forward(decoder_input, only_last)
    }
```

Sources: [train_ppo.py:15-39](), [train_ppo.py:113-134]()

### 2.2 Model Implementation

The `Llama` class extends `LlamaForCausalLM` with generation capabilities used for sampling responses during PPO training:

- Forward method provides logits and incremental states
- Generate method produces text responses with nucleus sampling
- Built-in handling for repetition penalties and length normalization

The `LlamaRewardModel` adds a reward head (linear layer) on top of the base model to predict scalar reward values:

```python
self.reward_head = torch.nn.Linear(config.hidden_size, 1, bias=False)
```

Sources: [train_ppo.py:15-110](), [train_ppo.py:113-134]()

## 3. Training Process

### 3.1 Initialization

The PPO training begins with loading four models:

1. **Policy Model**: The model being optimized (initialized from SFT model)
2. **Reference Model**: Used for calculating KL divergence penalty
3. **Critic Model**: Learns to predict value functions for advantage calculation
4. **Reward Model**: Provides reward signals for policy optimization

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Accelerator as "setup_accelerator()"
    participant PolicyModel as "Llama.from_pretrained()"
    participant CriticModel as "LlamaRewardModel.from_pretrained()"
    participant RefModel as "Reference Model"
    participant RewModel as "Reward Model"
    participant Trainer as "PPOTrainer"
    
    Main->>Accelerator: setup distributed environment
    Main->>+PolicyModel: load from policy_model_path
    PolicyModel-->>-Main: return policy_model
    Main->>+CriticModel: load from critic_model_path
    CriticModel-->>-Main: return critic_model
    Main->>+RefModel: load from policy_model_path
    RefModel-->>-Main: return ref_model
    Main->>+RewModel: load from critic_model_path
    RewModel-->>-Main: return reward_model
    Main->>+Trainer: initialize with models
    Trainer-->>-Main: return trainer
    Main->>+Trainer: train()
```

Sources: [train_ppo.py:137-183]()

### 3.2 PPO Configuration

The PPO training process is highly configurable through command-line arguments defined in `config_ppo.py`. Key parameters include:

| Category | Parameters | Description |
|----------|------------|-------------|
| Learning | `--lr`, `--critic_lr` | Learning rates for policy and critic models |
| PPO Parameters | `--gamma`, `--lam` | Discount factor and GAE parameter |
| Clipping | `--pg_clip`, `--value_clip`, `--advantage_clip` | Clipping parameters for stability |
| KL Control | `--kl_penalty_weight` | Weight for KL divergence from reference model |
| Generation | `--maxlen_res`, `--temperature`, `--topp` | Parameters for response generation |
| Optimization | `--use_reward_scaling`, `--use_advantage_norm` | Training optimization techniques |

Sources: [config_ppo.py:3-71](), [train_ppo_en.sh:5-40](), [train_ppo_zh.sh:5-40]()

### 3.3 Training Techniques

The PPO implementation includes several advanced techniques to improve training stability:

1. **Reward Manipulation**:
   - Reward clipping (`--use_reward_clip`)
   - Reward scaling (`--use_reward_scaling`)
   - Reward normalization (`--use_reward_norm`)

2. **Policy Optimization**:
   - Policy loss clipping (`--use_policy_loss_clip`)
   - KL penalty for policy divergence (`--kl_penalty_weight`)

3. **Value Function**:
   - Critic loss clipping (`--use_critic_loss_clip`)
   - Generalized Advantage Estimation (GAE) with parameters `--gamma` and `--lam`

4. **Advantage Processing**:
   - Advantage normalization (`--use_advantage_norm`)
   - Advantage clipping (`--use_advantage_clip`)

Sources: [config_ppo.py:30-58](), [utils.py:70-141]()

## 4. Distributed Training Setup

The PPO training pipeline uses the Accelerate library for distributed training across multiple GPUs:

```mermaid
flowchart TD
    A["train_ppo.py"] --> B["setup_accelerator()"]
    B --> C["Accelerator Object"]
    C --> D{"Distributed\nTraining?"}
    D -->|"Yes"| E["DeepSpeed Plugin"]
    D -->|"No"| F["Single GPU Training"]
    E --> G["PPOTrainer with\nDistributed Config"]
    F --> H["PPOTrainer"]
    
    subgraph "Acceleration Components"
        B
        C
        D
        E
        F
    end
```

The training process leverages DeepSpeed for efficient training with large models:

- Zero-3 optimization for memory efficiency
- Gradient checkpointing to reduce memory usage
- Node-local checkpointing for distributed settings

Sources: [utils.py:8-45](), [train_ppo.py:137-145]()

## 5. Usage Examples

### 5.1 English Model Training

The repository includes scripts for training both English and Chinese models. For English models:

```bash
accelerate launch --config_file accelerate_config.yaml train_ppo.py \
    --tokenizer_name_or_path models/moss-rlhf-reward-model-7B-en \
    --policy_model_path models/moss-rlhf-sft-model-7B-en/recover \
    --critic_model_path models/moss-rlhf-reward-model-7B-en/recover \
    --model_save_path outputs/models/ppo/ppo_model_en \
    --lang en
```

Key parameters for English models:
- KL penalty weight: 0.01
- Learning rates: 5e-7 (policy), 1.5e-6 (critic)

Sources: [train_ppo_en.sh:5-40]()

### 5.2 Chinese Model Training

For Chinese models:

```bash
accelerate launch --config_file accelerate_config.yaml train_ppo.py \
    --tokenizer_name_or_path models/moss-rlhf-reward-model-7B-zh \
    --policy_model_path models/sft_model \
    --critic_model_path models/moss-rlhf-reward-model-7B-zh/recover \
    --model_save_path outputs/models/ppo/ppo_model_zh \
    --lang zh
```

Key parameters for Chinese models:
- KL penalty weight: 0.1 (higher than English)
- Same learning rates as English

Sources: [train_ppo_zh.sh:5-40]()

## 6. Implementation Notes

### 6.1 Nucleus Sampling

During response generation, the models use nucleus sampling with a temperature parameter:

```python
# Score is softmaxed with temperature division
score = torch.softmax(score.div(temperature), dim=-1)
# Nucleus (top-p) sampling is applied
probs = top_p_logits(score, topp=topp, filter_value=0)
# Sample from the resulting distribution
tok_ids = torch.multinomial(probs, 1)[:, 0]
```

This helps generate diverse and high-quality responses during the exploration phase of PPO.

Sources: [train_ppo.py:70-83](), [utils.py:143-158]()

### 6.2 Reward Calculation

The reward calculation pipeline includes:

1. Response generation from policy model
2. Forward pass through reward model to get raw scores
3. Optional reward manipulations:
   - Scaling using a running mean/std estimator
   - Clipping to prevent extreme values
   - KL penalty to prevent excessive divergence from reference model

The `RunningMoments` class tracks the running statistics for reward normalization:

```python
class RunningMoments:
    def __init__(self, accelerator):
        self.mean = 0
        self.std = 1
        self.var = 1
        self.count = 1e-24
        self.accelerator = accelerator
```

Sources: [utils.py:88-125]()

## 7. Conclusion

The PPO Training Pipeline represents the final stage in the RLHF process, where the language model is fine-tuned to align with human preferences. It balances the reward signal from the reward model against the KL divergence from the reference model to produce a policy that generates responses aligned with human preferences while maintaining fluency and coherence.

By using a combination of advanced RL techniques, distributed training optimizations, and careful parameter tuning, the pipeline can effectively optimize large language models like Llama-7B in both English and Chinese language settings.

---

# Page: PPO Data Handling

# PPO Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/ppo_data/train.json](data/ppo_data/train.json)
- [data/ppo_data/valid.json](data/ppo_data/valid.json)
- [ppo/ppo_datahelper.py](ppo/ppo_datahelper.py)

</details>



## Purpose and Scope

This document details the data handling mechanisms used in the Proximal Policy Optimization (PPO) training pipeline of the MOSS-RLHF system. It covers the dataset classes, data loading processes, batch generation, and special data transformations required for PPO training. For information about the overall PPO training process, see [PPO Training Pipeline](#3.1), and for reward model data handling, see [Reward Model Data Handling](#3.2.1).

## Dataset Class Hierarchy

The PPO data handling system is built around a hierarchical class structure that provides flexibility and reusability across different data handling requirements.

```mermaid
classDiagram
    class "IterDataset" {
        +__len__()
        +sample_generator()
        +batch_generator()
        +final_generator()
        +__iter__()
        +batchify()
    }
    class "OnlyPromptDataset" {
        +load_data()
        +format()
        +batchify()
        +batch_generator()
    }
    class "ExperienceDataset" {
        +get_advantages_and_returns()
        +format()
        +batchify()
        +batch_generator()
    }
    class "PPOSFTDataset" {
        +load_data()
        +format()
        +batchify()
        +batch_generator()
    }
    
    IterDataset <|-- OnlyPromptDataset
    IterDataset <|-- ExperienceDataset
    IterDataset <|-- PPOSFTDataset
```

Sources: [ppo/ppo_datahelper.py:55-173](), [ppo/ppo_datahelper.py:175-271](), [ppo/ppo_datahelper.py:274-360]()

### Base Class: IterDataset

`IterDataset` serves as the foundation for all dataset classes in the PPO pipeline. It provides core functionality for data iteration, sample generation, and batch preparation.

Key methods include:
- `sample_generator()`: Yields formatted samples from the dataset
- `batch_generator()`: Groups samples into batches
- `final_generator()`: Produces the final batched data ready for model input
- `batchify()`: Transforms a list of samples into a structured batch

Sources: [ppo/ppo_datahelper.py:55-99]()

## Main Dataset Classes

### OnlyPromptDataset

The `OnlyPromptDataset` class handles loading and processing of user prompts that will be used during rollout (sampling) phase of PPO.

```mermaid
flowchart LR
    A["JSON Files"] --> B["OnlyPromptDataset"]
    B --> C["Text Processing"]
    C -->|"apply_special_tokens()"| D["Tokenization"]
    D -->|"truncate_if_needed()"| E["Batched Prompts"]
    E --> F["Model for Sampling"]
    
    subgraph "OnlyPromptDataset Flow"
        B
        C
        D
        E
    end
```

Key features:
- Loads prompts from JSON files in the specified data path
- Adds special tokens for human/assistant prompts based on language
- Handles token length limitations through truncation
- Supports distributed training by partitioning data across processes
- Maintains a continuous prompt stream during training through infinite iteration

Sources: [ppo/ppo_datahelper.py:102-173]()

### ExperienceDataset

The `ExperienceDataset` processes the experiences collected during the PPO rollout phase, including model responses, rewards, and values.

```mermaid
flowchart TD
    A["Rollout Experiences"] --> B["ExperienceDataset"]
    B --> C["Calculate Advantages"]
    C --> D["Calculate Returns"]
    D --> E["Create Loss Masks"]
    E --> F["Generate Batches"]
    F --> G["PPO Training Update"]
    
    subgraph "PPO Experience Processing"
        B
        C
        D
        E
        F
    end
```

Key features:
- Calculates advantages and returns using GAE (Generalized Advantage Estimation)
- Creates loss masks to differentiate between context (prompt) and response tokens
- Structures experiences for PPO updates
- Handles distributed training scenarios
- Packages data for efficient batch processing

Sources: [ppo/ppo_datahelper.py:175-271]()

### PPOSFTDataset

The `PPOSFTDataset` handles data for supervised fine-tuning within the PPO training process.

```mermaid
flowchart LR
    A["SFT JSON Files"] --> B["PPOSFTDataset"]
    B --> C["Process Conversations"]
    C --> D["Add Special Tokens"]
    D --> E["Create Loss Masks"]
    E --> F["Generate Batches"]
    F --> G["PPO Pre-training Loss"]
    
    subgraph "PPO SFT Data Flow"
        B
        C
        D
        E
        F
    end
```

Key features:
- Loads conversation data from JSON files
- Formats conversations with appropriate special tokens
- Creates loss masks to focus training on assistant responses
- Provides additional supervised learning signal during PPO training
- Supports continuous training through infinite iteration

Sources: [ppo/ppo_datahelper.py:274-360]()

## Data Processing and Transformation

### Special Token Handling

The PPO data pipeline uses special tokens to differentiate between human and assistant turns in conversations, with support for both English and Chinese languages.

```mermaid
flowchart TD
    A["Input Text"] --> B{"Language?"}
    B -->|"English"| C["Human: / Assistant:"]
    B -->|"Chinese"| D["<|Human|> / <|MOSS|>"]
    C --> E["Apply Tokens"]
    D --> E
    E --> F["Tokenize"]
    F --> G["Format for Model"]
```

Key utility functions:
- `get_human_prompt(opt)`: Returns language-specific human prompt
- `get_assistant_prompt(opt)`: Returns language-specific assistant prompt
- `get_special_prompt(i, opt)`: Alternates between human and assistant prompts
- `get_model_prompt(context, eos_token, opt)`: Formats the entire context for model input

Sources: [ppo/ppo_datahelper.py:13-53]()

### Advantages and Returns Calculation

For PPO training, the `ExperienceDataset` calculates advantages and returns using the Generalized Advantage Estimation (GAE) algorithm:

```mermaid
flowchart LR
    A["Rewards"] --> C["GAE Calculation"]
    B["Values"] --> C
    C --> D["Advantages"]
    D --> E["Returns = Advantages + Values"]
    
    subgraph "PPO Reinforcement Signal"
        C
        D
        E
    end
```

The implementation follows the standard GAE formula:
- Initialize `lastgaelam = 0`
- For each timestep t (in reverse order):
  - Calculate δ = r_t + γV_{t+1} - V_t
  - Update lastgaelam = δ + γλ * lastgaelam
  - Set advantage_t = lastgaelam
- Calculate returns as advantages + values

Sources: [ppo/ppo_datahelper.py:192-208]()

## Data Flow in PPO Training

The following diagram illustrates how the dataset classes interact within the overall PPO training pipeline:

```mermaid
flowchart TD
    A["JSON Prompt Files"] --> B["OnlyPromptDataset"]
    B --> C["Rollout Phase"]
    C --> D["Model Generates Responses"]
    D --> E["Reward Model Evaluation"]
    
    F["SFT Data Files"] --> G["PPOSFTDataset"]
    
    E --> H["Experience Collection"]
    H --> I["ExperienceDataset"]
    I --> J["PPO Update Phase"]
    G --> J
    
    J --> K["Improved Policy Model"]
    K --> C
    
    subgraph "Data Processing Components"
        B
        G
        I
    end
```

This cycle continues until the training is complete, with each iteration potentially improving the policy model.

Sources: [ppo/ppo_datahelper.py:102-173](), [ppo/ppo_datahelper.py:175-271](), [ppo/ppo_datahelper.py:274-360]()

## Example Data Structure

The PPO training uses JSON data files containing conversation examples. Here's a representation of the data structure:

```mermaid
flowchart TD
    A["JSON File"] --> B["List of Conversations"]
    B --> C["Conversation 1"]
    B --> D["Conversation 2"]
    B --> E["..."]
    
    C --> F["Turn 1 (Human)"]
    C --> G["Turn 2 (Assistant)"]
    C --> H["..."]
    
    subgraph "Data Structure"
        B
        C
        D
        E
        F
        G
        H
    end
```

Example conversation format from the data files:
```
[
  "列出两种沙漠生物群系的名称。",
  "1. 撒哈拉绿洲生物群系 (Sahara Desert oasis biome)
   2. 地中海沙漠和灌木丛生物群系 (Mediterranean desert and shrubland biome)"
]
```

Sources: [data/ppo_data/train.json:1-139](), [data/ppo_data/valid.json:1-139]()

## Implementation Details

### Batch Processing

All dataset classes implement a `batchify` method that transforms individual samples into batches suitable for model input. Key operations include:

1. Padding sequences to equal length
2. Converting lists to PyTorch tensors
3. Creating appropriate attention masks
4. Constructing loss masks to focus on specific parts of the sequence during training

For example, `ExperienceDataset.batchify` creates tensors for:
- Input text vectors
- Loss masks
- Log probabilities
- Values, advantages, and returns
- Reward information

Sources: [ppo/ppo_datahelper.py:237-270]()

### Distributed Training Support

All dataset classes support distributed training through:
- Data partitioning based on process rank and world size
- Proper batch distribution across multiple GPUs
- Compatible batch generation for distributed environments

The implementation uses the Accelerator object to determine the process rank and total number of processes:

```python
if accelerator and self.accelerator.use_distributed:
    self.data = self.data[self.accelerator.process_index::self.accelerator.num_processes]
```

Sources: [ppo/ppo_datahelper.py:125-127](), [ppo/ppo_datahelper.py:296-297]()

## Summary

The PPO data handling system provides a flexible and efficient pipeline for training language models using the PPO algorithm. It handles data loading, processing, and batch generation for both the rollout phase (generating responses) and the update phase (optimizing the policy). The system supports both English and Chinese languages, distributed training, and additional supervised fine-tuning signals.

Key components include:
- Base `IterDataset` class with common functionality
- `OnlyPromptDataset` for handling prompts during rollout
- `ExperienceDataset` for processing experiences during updates
- `PPOSFTDataset` for additional supervised fine-tuning
- Utility functions for special token handling and data formatting

This data pipeline serves as the foundation for the PPO training process in the MOSS-RLHF system.

---

# Page: Reward Model Training Pipeline

# Reward Model Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config_rm.py](config_rm.py)
- [train_rm.py](train_rm.py)
- [train_rm.sh](train_rm.sh)

</details>



## Purpose and Scope

This document details the reward model training pipeline within the MOSS-RLHF system. The reward model is a critical component that learns to predict human preferences by assigning scores to model-generated responses. It provides the reinforcement signal that guides the policy model towards generating more human-aligned outputs during the RLHF process.

For information about the PPO training process that uses this reward model, see [PPO Training Pipeline](#3.1).

## Reward Model Architecture

The reward model in MOSS-RLHF is built on top of the LlamaForCausalLM architecture with an additional reward head to predict preference scores.

```mermaid
classDiagram
    class LlamaForCausalLM {
        model: LlamaModel
        lm_head: Linear
        forward()
    }
    
    class LlamaRewardModel {
        reward_head: Linear(hidden_size, 1)
        calculate_lm_loss: bool
        tokenizer
        forward(decoder_input, rank_all)
    }
    
    LlamaForCausalLM <|-- LlamaRewardModel
    
    note for LlamaRewardModel "Adds a linear layer on top\nof the language model to\npredict reward scores"
```

The reward model processes dialogue samples and outputs scalar reward values that represent the predicted quality or preference of each response. The `LlamaRewardModel` class implements:

- A linear reward head that maps from the model's hidden state to a scalar reward value
- Optional language modeling loss calculation for multi-task learning
- Handling of both single-point and sequential reward prediction

Sources: [train_rm.py:13-43]()

## Training Configuration

The reward model training pipeline is configured through a set of parameters defined in `config_rm.py`. Key configurable aspects include:

| Parameter Category | Key Parameters | Description |
|--------------------|----------------|-------------|
| Training Settings | `lr`, `batch_size`, `train_steps`, `warmup_steps` | Basic training hyperparameters |
| Model Settings | `gradient_checkpoint`, `reward_lm_loss_factor` | Memory optimization and loss calculation options |
| Data Settings | `context_truncate`, `delimiter` | How dialogue context is processed |
| Path Settings | `data_path`, `model_save_path`, `init_checkpoint_model` | Locations for data, checkpoints, and model outputs |
| Logging | `save_per_step`, `print_interval`, `logdir` | Training monitoring configuration |

Sources: [config_rm.py:1-40]()

## Training Pipeline Overview

The reward model training pipeline follows this general process:

```mermaid
flowchart TD
    subgraph "Initialization"
        A["Setup Accelerator"] --> B["Configure DeepSpeed"]
        B --> C["Load Initial Model"]
        C --> D["Initialize RewardTrainer"]
    end
    
    subgraph "Training Loop"
        D --> E["Load Pairwise Preference Data"]
        E --> F["Train Reward Model"]
        F --> G["Evaluate Model"]
        G --> H["Save Checkpoint"]
        H --> F
    end
    
    subgraph "Code Components"
        I["main() in train_rm.py"]
        J["RewardTrainer.train()"]
        K["RMDialogDataset"]
    end
    
    I --- A
    J --- F
    K --- E
```

The reward model training workflow consists of:

1. **Setup**: Initialize distributed training environment with DeepSpeed and accelerate
2. **Model Initialization**: Load either a fresh pre-trained model or continue from a checkpoint
3. **Training Process**: Pass model to the `RewardTrainer` which manages the training loop
4. **Checkpointing**: Save model weights periodically during training
5. **Evaluation**: Assess model performance on validation data

Sources: [train_rm.py:45-98](), [train_rm.sh:10-27]()

## Reward Model Implementation Details

The `LlamaRewardModel` extends the base LlamaForCausalLM model by:

1. Adding a single linear layer (reward head) on top of the model's hidden states
2. Modifying the forward pass to output reward values instead of language modeling logits
3. Supporting two prediction modes:
   - Standard mode: Predict reward for the entire sequence based on the final token
   - Rank-all mode: Predict sequential rewards for all tokens in the sequence

```mermaid
sequenceDiagram
    participant Input as "Dialogue Input"
    participant RM as "LlamaRewardModel"
    participant Base as "Base LLM"
    participant RHead as "Reward Head"
    
    Input->>RM: decoder_input, rank_all=False
    activate RM
    RM->>RM: Create attention_mask
    RM->>Base: Forward pass
    activate Base
    Base-->>RM: last_hidden_state
    deactivate Base
    
    alt rank_all=False
        RM->>RHead: last_hidden_state[:, -1, :]
        RHead-->>RM: Single scalar reward
    else rank_all=True
        RM->>RHead: last_hidden_state
        RHead-->>RM: Sequence of rewards
    end
    
    alt calculate_lm_loss=True
        RM->>RM: Calculate LM logits
        RM-->>Input: (rewards, lm_logits)
    else calculate_lm_loss=False
        RM-->>Input: (rewards,)
    end
    deactivate RM
```

The forward pass extracts either the final token's hidden state (for a single reward score) or processes all hidden states (for token-by-token rewards). An optional language modeling loss can be calculated alongside the reward prediction.

Sources: [train_rm.py:13-43]()

## Training Script Configuration

The reward model training is launched using the `train_rm.sh` script, which sets up distributed training with accelerate:

Key configuration in the launch script:
- Uses 8 GPUs for distributed training
- Sets batch size to 4 per GPU
- Uses gradient checkpointing for memory efficiency
- Sets context length to 2048 tokens
- Trains for 1000 steps with 100 warmup steps
- Saves checkpoints every 500 steps

The script uses the Hugging Face Accelerate library with a custom config file to orchestrate the distributed training process.

Sources: [train_rm.sh:10-27]()

## Integration with RLHF Pipeline

The reward model serves as the preference signal provider in the broader RLHF pipeline:

```mermaid
flowchart LR
    subgraph "RLHF Pipeline"
        A["SFT Model"] -->|"Generate Responses"| B["Human Preference Data"]
        B -->|"Train"| C["Reward Model"]
        A -->|"Initialize"| D["Policy Model"]
        C -->|"Provide Reward Signal"| E["PPO Training"]
        D -->|"Update via PPO"| E
        E -->|"Produces"| F["Aligned LLM"]
    end
    
    subgraph "Code Entities"
        G["train_rm.py"]
        H["LlamaRewardModel"]
        I["RewardTrainer"]
    end
    
    G --- C
    H --- C
    I --- C
```

During the RLHF process, the trained reward model evaluates the quality of responses generated by the policy model, providing a scalar reward signal that guides the policy optimization process.

Sources: [train_rm.py:45-98]()

## Running Reward Model Training

To train a reward model, use the provided script with appropriate configurations:

1. Ensure the required data is available in the specified data path
2. Configure accelerate for your hardware setup
3. Adjust hyperparameters in `train_rm.sh` as needed
4. Launch training with the script

The process uses DeepSpeed for efficient distributed training and includes checkpointing for resuming training or saving the best model based on validation metrics.

The most important monitoring metrics during training include:
- `rm_loss`: The primary reward modeling loss
- `accuracy`: How well the model predicts the preferred response
- `lm_loss`: If enabled, the language modeling loss

Sources: [train_rm.sh:10-27](), [config_rm.py:1-40]()

## Conclusion

The reward model training pipeline is a crucial component of the MOSS-RLHF system, enabling the learning of human preferences from pairwise comparison data. The trained reward model provides the reinforcement signal that guides policy optimization in the PPO stage, leading to language models that better align with human preferences.

The implementation leverages Llama architecture with an added reward head and supports distributed training through DeepSpeed and Accelerate for efficient scaling across multiple GPUs.

---

# Page: Reward Model Data Handling

# Reward Model Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rm/reward_datahelper.py](rm/reward_datahelper.py)

</details>



This page documents the data handling system for the Reward Model component of the MOSS-RLHF system. The Reward Model is a critical part of the RLHF pipeline that learns to predict human preferences between pairs of responses. This document specifically covers how dialogue data is loaded, processed, and transformed into training batches for the reward model. For information about the Reward Model Training Pipeline, see [Reward Model Training Pipeline](#3.2).

## Overview

The Reward Model data handling system processes preference data pairs (chosen vs rejected responses) for training a model that can score responses according to human preferences. It supports distributed training and provides efficient batching with appropriate padding and truncation.

```mermaid
graph TD
    A["JSON Files<br>(Preference Pairs)"] --> B["RMDialogDataset"]
    B -->|"_load_data()"| C["Raw Data Tuples<br>(context, chosen, rejected)"]
    C -->|"_encode_sample()"| D["Tokenized Samples"]
    D -->|"batch_generator()"| E["Batched Samples"]
    E -->|"_batchify()"| F["Training Tensors"]
    F --> G["Reward Model Training"]
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E fill:#f5f5f5,stroke:#333,stroke-width:1px
    style F fill:#f5f5f5,stroke:#333,stroke-width:1px
    style G fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [rm/reward_datahelper.py:37-207]()

## Core Data Structure

The reward model training data consists of preference pairs where human evaluators have indicated which of two model responses they prefer for a given prompt/context. The system handles this data through several transformations:

```mermaid
graph LR
    A["JSON Data"] -->|"Loading"| B["Internal Representation<br>(context, chosen, rejected)"]
    B -->|"Processing"| C["Tokenized Vectors"]
    C -->|"Batching"| D["Tensor Batches<br>- text_vec<br>- loss_mask<br>- text_len<br>- n_tokens"]
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [rm/reward_datahelper.py:83-103](), [rm/reward_datahelper.py:157-172]()

## RMDialogDataset Class

The primary class for reward model data handling is `RMDialogDataset`, which inherits from PyTorch's `IterableDataset`. This class handles:

1. Loading preference data from JSON files
2. Processing dialogue contexts and responses
3. Tokenizing text data
4. Generating batches for training
5. Distributed dataset splitting

```mermaid
classDiagram
    class RMDialogDataset {
        -tokenizer
        -data: List[Tuple]
        -batch_size: int
        -c_trunc: int
        +__init__(opt, accelerator, mode)
        +__iter__()
        +__len__()
        -_load_data(dpath)
        -_build_prompt(context)
        -_encode_sample(sample)
        -_batchify(batch_samples)
        +sample_generator()
        +batch_generator()
    }
    
    class IterableDataset {
        +__iter__()
    }
    
    IterableDataset <|-- RMDialogDataset
```

Sources: [rm/reward_datahelper.py:37-207]()

### Initialization and Data Loading

When initialized, `RMDialogDataset` loads data from JSON files matching the specified mode (train or valid). The class supports distributed training by partitioning the dataset across multiple processes.

The dataset loading workflow:

1. Scan the data directory for files ending with "{mode}.json" (e.g., "train.json")
2. Load and parse each JSON file
3. Extract valid samples as (context, chosen, rejected) tuples
4. For distributed training, split data among processes

Sources: [rm/reward_datahelper.py:38-71](), [rm/reward_datahelper.py:83-103]()

## Data Format and Validation

The system expects data in a specific format and performs validation to ensure quality:

| Field | Description |
|-------|-------------|
| chosen | List of dialogue turns with the chosen response at the end |
| rejected | List of dialogue turns with the rejected response at the end |

The system validates samples by checking:
- Equal length of chosen and rejected dialogue histories
- Non-empty turn content
- Different final responses between chosen and rejected

Invalid samples are logged and skipped during processing.

Sources: [rm/reward_datahelper.py:83-103]()

## Sample Processing and Encoding

The `_encode_sample` method transforms raw data samples into tokenized vectors suitable for model input:

1. Add appropriate prefixes to dialogue turns (Human:/Assistant:)
2. Tokenize the chosen and rejected responses
3. Tokenize the dialogue context
4. Handle truncation if contexts exceed the maximum allowed length
5. Create loss masks to focus training on specific parts of the input

The processing includes special token handling (BOS, EOS, and padding tokens) and truncation strategies that prioritize preserving the most recent dialogue context.

Sources: [rm/reward_datahelper.py:106-155]()

## Batch Generation

The batch generation process:

1. Collects samples until the batch size is reached
2. Pads sequences to uniform length
3. Creates tensors for model input
4. Handles distributed dataset splitting for multi-worker setups

```mermaid
graph TD
    A["sample_generator()"] -->|"yields samples"| B["batch_generator()"]
    B -->|"collects samples"| C["_batchify()"]
    C -->|"creates tensors"| D["Training Batch"]
    
    E["Dataset"] -->|"__iter__()"| A
    
    subgraph "Batch Contents"
        D --> F["text_vec: Token IDs<br>(chosen & rejected)"]
        D --> G["loss_mask: Boolean mask"]
        D --> H["text_len: Original lengths"]
        D --> I["n_tokens: Total tokens"]
        D --> J["n_exps: Batch size"]
    end
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E fill:#f5f5f5,stroke:#333,stroke-width:1px
    style F fill:#f5f5f5,stroke:#333,stroke-width:1px
    style G fill:#f5f5f5,stroke:#333,stroke-width:1px
    style H fill:#f5f5f5,stroke:#333,stroke-width:1px
    style I fill:#f5f5f5,stroke:#333,stroke-width:1px
    style J fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [rm/reward_datahelper.py:157-207]()

### Batch Structure

The final batched data structure contains:

| Field | Description | Type |
|-------|-------------|------|
| text_vec | Tokenized IDs for chosen and rejected responses with context | torch.LongTensor |
| loss_mask | Masks to focus training on specific parts | torch.BoolTensor |
| text_len | Original text lengths before padding | List[int] |
| n_tokens | Total number of tokens in the batch | int |
| text_trunc | Flags indicating if samples were truncated | List[int] |
| n_exps | Number of examples in the batch | int |

Sources: [rm/reward_datahelper.py:157-172]()

## Tokenization and Special Token Handling

The reward model data handling system uses the LlamaTokenizer with specific configuration for special tokens:

- BOS token: `<s>`
- EOS token: `</s>`
- PAD token: `<unk>` (with ID 0)
- All tokenized samples end with the EOS token ID

The tokenization process ensures consistent handling of dialogues and maintains the conversation structure needed for the reward model to properly learn human preferences.

Sources: [rm/reward_datahelper.py:20-35]()

## Integration with Training Pipeline

In the training pipeline, the `RMDialogDataset` integrates with PyTorch's DataLoader system, which handles:

1. Multi-worker data loading for increased throughput
2. Automatic shuffling for training data
3. Batch prefetching for improved training efficiency

The dataset's compatibility with PyTorch's IterableDataset interface allows for streaming large datasets without loading them entirely into memory.

Sources: [rm/reward_datahelper.py:173-207]()

This data handling system provides the foundation for training the Reward Model, which is a critical component in the RLHF pipeline for aligning language models with human preferences.

---

# Page: Weight Management System

# Weight Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [merge_weight_en.py](merge_weight_en.py)
- [merge_weight_zh.py](merge_weight_zh.py)

</details>



## Purpose and Scope

The Weight Management System in MOSS-RLHF provides mechanisms for creating, distributing, and recovering model weights while respecting licensing restrictions of foundational language models. It enables the sharing of fine-tuned models (like reward models, SFT models, and policy models) without distributing the complete weights of base models like Llama-7B.

This document explains the weight differencing mechanism and model recovery process implemented in the MOSS-RLHF codebase. For information about the models themselves, see [Core Models](#2).

Sources: [README.md:108-145](), [merge_weight_en.py:23-173](), [merge_weight_zh.py:23-129]()

## System Overview

### Weight Management Process Flow

```mermaid
flowchart TD
    subgraph "Model Weight Differencing"
        A["Base Model<br>(Llama-7B)"] --> |"Used as reference"| B["make_diff()"]
        C["Fine-tuned Model<br>(Reward/SFT/Policy)"] --> |"Provides tuned weights"| B
        B --> D["Weight Difference<br>(Distributable)"]
    end
    
    subgraph "Model Weight Recovery"
        D --> |"Downloaded by users"| E["recover()"]
        A --> |"User downloads separately"| E
        E --> F["Reconstructed<br>Full Model"]
    end
```

The Weight Management System consists of two primary operations:
1. **Weight Differencing**: Creating distributable weight differences between fine-tuned models and their base models
2. **Model Recovery**: Reconstructing complete model weights by combining base models with the distributed differences

Sources: [merge_weight_en.py:23-87](), [merge_weight_zh.py:23-65](), [README.md:118-145]()

## Weight Differencing Mechanism

The weight differencing mechanism allows the project to distribute only the modifications made to the base model during fine-tuning, rather than the entire model weights.

### Technical Implementation

```mermaid
sequenceDiagram
    participant User
    participant makeDiff as "make_diff()"
    participant ModelLoader as "Model Loader"
    participant WeightProcessor as "Weight Processor"
    
    User->>makeDiff: Provide paths to base and tuned models
    makeDiff->>ModelLoader: Load base model
    ModelLoader-->>makeDiff: Return base model state dict
    makeDiff->>ModelLoader: Load tuned model
    ModelLoader-->>makeDiff: Return tuned model state dict
    makeDiff->>WeightProcessor: Compute weight differences
    WeightProcessor->>WeightProcessor: For each layer weight:<br>diff = tuned - base
    WeightProcessor-->>makeDiff: Return weight differences
    makeDiff->>User: Save diff to specified path
```

The `make_diff` function is implemented in both English and Chinese weight management modules with similar logic:

1. Loads the fine-tuned model (reward model, SFT model, or policy model)
2. Loads the raw base model (e.g., Llama-7B)
3. Obtains the state dictionaries for both models
4. Subtracts the base model weights from the fine-tuned model weights
5. Saves the resulting differences to the specified path

The weight differencing is primarily focused on the transformer layers, as indicated by the `if 'layers' in key` check when processing state dictionary keys.

Sources: [merge_weight_en.py:25-87](), [merge_weight_zh.py:25-65]()

## Model Recovery Process

The model recovery process allows users to reconstruct full model weights by combining the base model with the distributed weight differences.

### Recovery Workflow

```mermaid
flowchart LR
    subgraph "Input"
        A["Base Model<br>(e.g., Llama-7B)"]
        B["Weight Differences<br>(From HuggingFace)"]
    end
    
    subgraph "Recovery Process"
        C["recover() Function"]
        D["Weight Addition<br>recovered = base + diff"]
        E["Integrity Check<br>checksum verification"]
    end
    
    subgraph "Output"
        F["Reconstructed<br>Complete Model"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
```

The `recover` function implements the model recovery process:

1. Loads the base model from the specified path
2. Loads the weight differences from the distribution source
3. Adds the base model weights to the difference weights
4. Performs an integrity check using a checksum verification
5. Optionally saves the reconstructed model to the specified path

### Integrity Verification

The system uses a simple checksum verification to ensure that the recovered model weights maintain integrity:

```python
# Calculates the sum of all weight values in the model
allsum = sum(state_dict_recovered[key].sum() for key in state_dict_recovered)

# Compares against an expected value
assert torch.allclose(
    allsum, torch.full_like(allsum, fill_value=expected_sum),
    rtol=1e-5, atol=1e-8
)
```

Each model type has a specific expected checksum value:
- English Reward Model: 50810.703125
- English SFT Model: 50874.84765625
- Chinese Reward Model: 49954.0859375

Sources: [merge_weight_en.py:90-173](), [merge_weight_zh.py:69-129](), [README.md:118-145]()

## Supported Models and Differencing

The Weight Management System supports several model types across English and Chinese languages:

| Language | Model Type | Functions | Checksum Value |
|----------|------------|-----------|---------------|
| English  | Reward Model | `make_diff`, `recover` | 50810.703125 |
| English  | SFT Model | `make_diff`, `recover` | 50874.84765625 |
| English  | Policy Model | `make_diff`, `recover` | Varies |
| Chinese  | Reward Model | `make_diff`, `recover` | 49954.0859375 |

### Model Loading Framework

```mermaid
flowchart TD
    subgraph "Model Type Determination"
        A["model_type Parameter"] -->|"reward"| B["LlamaRewardModel"]
        A -->|"sft"| C["Llama (SFT variant)"]
        A -->|"policy"| D["Llama (Policy variant)"]
    end
    
    subgraph "Model Loading"
        E["from_pretrained()"]
        B --> E
        C --> E
        D --> E
        E --> F["Model Instance"]
    end
    
    subgraph "Weight Processing"
        F --> G["state_dict()"]
        G --> H["Weight Operations"]
    end
```

Both English and Chinese implementations use similar model loading frameworks but with different model classes and parameters.

Sources: [merge_weight_en.py:25-87](), [merge_weight_zh.py:25-65](), [merge_weight_en.py:90-173](), [merge_weight_zh.py:69-129]()

## Usage Guidelines

### Creating Weight Differences

To create weight differences for distribution, use the `make_diff` function:

```bash
# For English models
python merge_weight_en.py make_diff --path_raw decapoda-research/llama-7b-hf --path_tuned ./models/your-tuned-model --path_diff ./models/your-diff-model --model_type reward

# For Chinese models
python merge_weight_zh.py make_diff --path_raw decapoda-research/llama-7b-hf --path_tuned ./models/your-tuned-model --path_diff ./models/your-diff-model
```

### Recovering Model Weights

To recover complete model weights from differences:

```bash
# For English Reward model
python merge_weight_en.py recover --path_raw decapoda-research/llama-7b-hf --path_diff ./models/moss-rlhf-reward-model-7B-en/diff --path_tuned ./models/moss-rlhf-reward-model-7B-en/recover --model_type reward

# For English SFT model
python merge_weight_en.py recover --path_raw decapoda-research/llama-7b-hf --path_diff ./models/moss-rlhf-sft-model-7B-en/diff --path_tuned ./models/moss-rlhf-sft-model-7B-en/recover --model_type sft

# For English Policy model
python merge_weight_en.py recover --path_raw decapoda-research/llama-7b-hf --path_diff ./models/moss-rlhf-policy-model-7B-en/diff --path_tuned ./models/moss-rlhf-policy-model-7B-en/recover --model_type policy

# For Chinese Reward model
python merge_weight_zh.py recover --path_raw decapoda-research/llama-7b-hf --path_diff ./models/moss-rlhf-reward-model-7B-zh/diff --path_tuned ./models/moss-rlhf-reward-model-7B-zh/recover
```

### Available Pre-trained Weight Differences

The project provides several pre-trained model weight differences on HuggingFace:

| Model | HuggingFace Repository |
|-------|------------------------|
| English Reward Model | fnlp/moss-rlhf-reward-model-7B-en |
| English SFT Model | fnlp/moss-rlhf-sft-model-7B-en |
| English Policy Model | fnlp/moss-rlhf-policy-model-7B-en |
| Chinese Reward Model | Ablustrund/moss-rlhf-reward-model-7B-zh |

Sources: [README.md:108-145](), [merge_weight_en.py:25-173](), [merge_weight_zh.py:25-129]()

## Technical Implementation Details

### Weight Differencing Components

The weight differencing process specifically targets transformer layers in the model architecture:

```python
for key in tqdm.tqdm(state_dict_tuned):
    if 'layers' in key:
        state_dict_tuned[key].add_(-state_dict_raw[key])
```

### Recovery Components

The recovery process mirrors the differencing operation:

```python
for key in tqdm.tqdm(state_dict_recovered):
    if 'layers' in key:
        state_dict_recovered[key].add_(state_dict_raw[key])
```

Both operations focus on the transformer layers, preserving other components like token embeddings and output heads as they were in the fine-tuned model.

Sources: [merge_weight_en.py:82-84](), [merge_weight_en.py:158-160](), [merge_weight_zh.py:61-63](), [merge_weight_zh.py:114-116]()

---

# Page: Weight Differencing Mechanism

# Weight Differencing Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [merge_weight_en.py](merge_weight_en.py)
- [merge_weight_zh.py](merge_weight_zh.py)

</details>



## Purpose and Overview

The Weight Differencing Mechanism is a core component of the MOSS-RLHF system that enables distribution of fine-tuned model improvements without sharing complete weights of the original pre-trained models. This approach addresses licensing constraints associated with base models like LLaMA while allowing researchers to benefit from the RLHF-improved versions.

For information about how to recover complete models using these weight differences, see [Model Recovery Process](#4.2).

## How Weight Differencing Works

The mechanism operates on a simple mathematical principle: instead of distributing the complete weights of a fine-tuned model, only the difference between the fine-tuned model's weights and the original model's weights is distributed. Users can then reconstruct the full fine-tuned model by adding these differences back to their copy of the original model.

```mermaid
flowchart LR
    A["Original LLM Model<br>(e.g., Llama-7B)"] --> C{"Weight Subtraction<br>(make_diff)"}
    B["Fine-tuned Model<br>(SFT/RM/Policy)"] --> C
    C --> D["Weight Differences<br>(Distributable)"]
    D --> E{"Weight Addition<br>(recover)"}
    A --> E
    E --> F["Reconstructed<br>Fine-tuned Model"]

    classDef operation fill:#f5f5f5,stroke:#333
    classDef model fill:#f5f5f5,stroke:#333
    class A,B,D,F model
    class C,E operation
```

Sources: [merge_weight_en.py:24-87](), [merge_weight_zh.py:24-66]()

## Implementation Details

The Weight Differencing Mechanism is implemented through two main functions in both English and Chinese model handling files:

1. `make_diff`: Creates weight differences by subtracting original model weights from fine-tuned model weights
2. `recover`: Reconstructs fine-tuned models by adding the original model weights to the weight differences

### Technical Process

```mermaid
sequenceDiagram
    participant OM as "Original Model"
    participant FT as "Fine-tuned Model"
    participant WD as "Weight Differences"
    participant RM as "Reconstructed Model"
    
    note over OM,FT: Creation Phase (make_diff)
    FT->>FT: Load fine-tuned model
    OM->>OM: Load original model
    FT->>WD: For each layer
    OM->>WD: Subtract original weights
    WD->>WD: Save differenced weights
    
    note over OM,RM: Recovery Phase (recover)
    WD->>WD: Load weight differences
    OM->>OM: Load original model
    WD->>RM: For each layer
    OM->>RM: Add original weights
    RM->>RM: Verify checksum integrity
    RM->>RM: Save reconstructed model
```

Sources: [merge_weight_en.py:24-87](), [merge_weight_en.py:89-173]()

## Code Architecture

The Weight Differencing Mechanism supports different model types, each with specific handling methods and integrity checksums:

```mermaid
classDiagram
    class WeightDifferencing {
        make_diff()
        recover()
    }
    
    class ModelTypes {
        "reward": LlamaRewardModel
        "sft": Llama
        "policy": Llama
    }
    
    class ChecksumValues {
        "en-reward": 50810.703125
        "en-sft": 50874.84765625
        "zh-reward": 49954.0859375
    }
    
    WeightDifferencing --> ModelTypes: "Handles"
    WeightDifferencing --> ChecksumValues: "Verifies with"
```

Sources: [merge_weight_en.py:35-61](), [merge_weight_en.py:121-150](), [merge_weight_zh.py:58-59]()

## Creating Weight Differences

The `make_diff` function follows these steps:

1. Load the fine-tuned model (can be reward, SFT, or policy model)
2. Load the original model (typically LLaMA-7B)
3. For each layer in the model:
   - Subtract the original weight from the fine-tuned weight
4. Save the resulting weight differences

### Key Implementation Details:

- Only layer weights are differenced, preserving other model components
- A checksum of the model is calculated for integrity verification
- Different model types (reward, SFT, policy) are handled with specific loading methods

Sources: [merge_weight_en.py:24-87](), [merge_weight_zh.py:24-66]()

## Recovering Models

The `recover` function reconstructs a complete model:

1. Load the original model
2. Load the weight differences
3. For each layer:
   - Add the original weight to the difference
4. Verify integrity through checksum comparison
5. Save the reconstructed model if requested

### Integrity Verification

The system performs a basic integrity check by comparing the sum of all weights to an expected value:

| Model Type | Language | Expected Checksum |
|------------|----------|------------------|
| Reward Model | English | 50810.703125 |
| SFT Model | English | 50874.84765625 |
| Reward Model | Chinese | 49954.0859375 |

This check ensures the reconstruction process completed correctly and all files were properly transferred.

Sources: [merge_weight_en.py:89-173](), [merge_weight_zh.py:68-128]()

## Model Types Supported

The weight differencing mechanism supports three types of models in the RLHF pipeline:

1. **Reward Models**: Used to score responses based on human preferences
2. **SFT Models**: Supervised fine-tuned models that serve as the starting point for RLHF
3. **Policy Models**: Models optimized through PPO to align with human preferences

Each model type is handled with specific loading and saving procedures to maintain their architectural integrity.

Sources: [merge_weight_en.py:35-61](), [merge_weight_en.py:121-150]()

## Usage Example

To create weight differences:

```
python merge_weight_en.py make_diff --path_raw decapoda-research/llama-7b-hf --path_tuned your_tuned_model --path_diff output_diff_path --model_type reward
```

To recover a complete model:

```
python merge_weight_en.py recover --path_raw decapoda-research/llama-7b-hf --path_diff weight_diff_path --path_tuned recovered_model_path --model_type reward
```

Sources: [merge_weight_en.py:30-33](), [merge_weight_en.py:98-113]()

## Multilingual Support

The system maintains separate scripts for English and Chinese models:

- `merge_weight_en.py`: Handles English reward, SFT, and policy models
- `merge_weight_zh.py`: Specifically designed for Chinese reward models

This separation ensures proper handling of language-specific model characteristics and checksums.

Sources: [merge_weight_en.py](), [merge_weight_zh.py]()

## Technical Limitations

- The differencing mechanism only modifies layer weights, not other model components
- Model architecture must be identical between original and fine-tuned versions
- Checksums are specific to each model type and language
- Users must have access to the original models to reconstruct the fine-tuned versions

The Weight Differencing Mechanism is a critical component that enables the MOSS-RLHF project to share improvements while respecting licensing restrictions of base models.

---

# Page: Model Recovery Process

# Model Recovery Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [merge_weight_en.py](merge_weight_en.py)
- [merge_weight_zh.py](merge_weight_zh.py)

</details>



## Purpose and Scope

This document describes the process for recovering full model weights from weight differentials in the MOSS-RLHF system. Due to licensing restrictions, the project cannot directly release complete weights of fine-tuned models based on Llama-7B. Instead, the project provides weight difference files that can be combined with the original base model to reconstruct the tuned models. This page explains how to use the provided scripts to recover the full weights of Reward Models, SFT Models, and Policy Models for both English and Chinese language variants.

For information about how the weight differences are created, see [Weight Differencing Mechanism](#4.1).

## Weight Differencing System Overview

The weight differencing approach allows sharing model improvements without distributing complete model weights, addressing licensing constraints of the original models (Llama-7B and OpenChineseLlama-7B).

```mermaid
graph TD
    subgraph "Original Base Model"
        A["Base Weights<br>(Original Llama-7B)"]
    end
    
    subgraph "Weight Difference"
        B["Weight Differential<br>(Stored in HuggingFace Repo)"]
    end
    
    subgraph "Recovery Process"
        C["merge_weight_en.py/merge_weight_zh.py<br>recover() function"]
    end
    
    subgraph "Recovered Model"
        D["Complete Model Weights<br>(Reward/SFT/Policy Model)"]
    end
    
    A --> C
    B --> C
    C --> D
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Diagram: Weight differencing and recovery system overview**

Sources: [README.md:114-145](), [merge_weight_en.py:89-173]()

## Available Model Differentials

The following model differentials are available through HuggingFace repositories:

| Model Type | Language | HuggingFace Repository |
|------------|----------|------------------------|
| Reward Model | English | fnlp/moss-rlhf-reward-model-7B-en |
| SFT Model | English | fnlp/moss-rlhf-sft-model-7B-en |
| Policy Model | English | fnlp/moss-rlhf-policy-model-7B-en |
| Reward Model | Chinese | Ablustrund/moss-rlhf-reward-model-7B-zh |

Sources: [README.md:123-133]()

## Recovery Process Flow

The model recovery process follows these main steps:

```mermaid
sequenceDiagram
    participant User
    participant Script as "merge_weight_en.py/merge_weight_zh.py"
    participant Original as "Original Base Model"
    participant Diff as "Weight Differential"
    participant Recovered as "Recovered Full Model"
    
    User->>Script: Invoke recover() function with paths
    Script->>Original: Load original model weights
    Script->>Diff: Load weight differential
    Script->>Script: Add weight differential to original weights
    Script->>Script: Perform integrity check
    Script->>Recovered: Save recovered model
    Recovered->>User: Return recovered model for use
    
    note over Script: Integrity check ensures<br>complete recovery by<br>verifying parameter sum
```

**Diagram: Model recovery process sequence**

Sources: [merge_weight_en.py:89-173](), [merge_weight_zh.py:68-129]()

## Recovery Instructions for English Models

To recover any of the English models (Reward, SFT, or Policy), follow these steps:

1. Download the original Llama-7B model
2. Download the weight differential from the appropriate HuggingFace repository
3. Run the recovery script with the correct parameters

### Command Syntax for English Models

```bash
python merge_weight_en.py recover --path_raw decapoda-research/llama-7b-hf --path_diff ./models/MODEL_NAME/diff --path_tuned ./models/MODEL_NAME/recover --model_type MODEL_TYPE
```

Where:
- `--path_raw` specifies the path to the original Llama-7B model
- `--path_diff` specifies the path to the downloaded weight differential
- `--path_tuned` specifies the output path for the recovered model
- `--model_type` specifies the type of model being recovered ("reward", "sft", or "policy")

### Example Commands

For the English Reward Model:
```bash
python merge_weight_en.py recover --path_raw decapoda-research/llama-7b-hf --path_diff ./models/moss-rlhf-reward-model-7B-en/diff --path_tuned ./models/moss-rlhf-reward-model-7B-en/recover --model_type reward
```

For the English SFT Model:
```bash
python merge_weight_en.py recover --path_raw decapoda-research/llama-7b-hf --path_diff ./models/moss-rlhf-sft-model-7B-en/diff --path_tuned ./models/moss-rlhf-sft-model-7B-en/recover --model_type sft
```

For the English Policy Model:
```bash
python merge_weight_en.py recover --path_raw decapoda-research/llama-7b-hf --path_diff ./models/moss-rlhf-policy-model-7B-en/diff --path_tuned ./models/moss-rlhf-policy-model-7B-en/recover --model_type policy
```

Sources: [README.md:137-142](), [merge_weight_en.py:89-173]()

## Recovery Instructions for Chinese Model

To recover the Chinese Reward Model, follow these steps:

1. Download the original Llama-7B model
2. Download the weight differential from the HuggingFace repository
3. Run the recovery script with the correct parameters

### Command Syntax for Chinese Model

```bash
python merge_weight_zh.py recover --path_raw decapoda-research/llama-7b-hf --path_diff ./models/moss-rlhf-reward-model-7B-zh/diff --path_tuned ./models/moss-rlhf-reward-model-7B-zh/recover
```

Sources: [README.md:144](), [merge_weight_zh.py:68-129]()

## Technical Implementation Details

### Recovery Function Implementation

The recovery process is implemented in the `recover()` function in both [merge_weight_en.py]() and [merge_weight_zh.py](). The function performs the following operations:

1. Loads the original base model (Llama-7B)
2. Loads the weight differential
3. For each layer in the model, adds the differential weights to the original weights
4. Performs an integrity check to ensure successful recovery
5. Saves the recovered model to the specified output path

```mermaid
flowchart TD
    A["Start Recovery Process"] --> B["Load Original Model"]
    B --> C["Load Weight Differential"]
    C --> D["Iterate Through Model Layers"]
    D --> E["Add Differential to Original Weights<br>state_dict_recovered[key].add_(state_dict_raw[key])"]
    E --> F{"Integrity Check<br>Parameter Sum Verification"}
    F -->|"Pass"| G["Save Recovered Model"]
    F -->|"Fail"| H["Report Error"]
    G --> I["End Recovery Process"]
    H --> I
    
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

**Diagram: Recovery function implementation flow**

Sources: [merge_weight_en.py:89-173](), [merge_weight_zh.py:68-129]()

### Integrity Checking

Each model type has an expected parameter sum value used for verification:

| Model Type | Language | Expected Sum Value |
|------------|----------|-------------------|
| Reward Model | English | 50810.703125 |
| SFT Model | English | 50874.84765625 |
| Policy Model | English | Custom value (varies) |
| Reward Model | Chinese | 49954.0859375 |

The integrity check ensures that:
1. All files were downloaded completely
2. The recovery process completed successfully
3. The recovered model matches the expected configuration

The check is implemented using `torch.allclose()` to compare the sum of all parameters with the expected value, allowing for small numerical differences.

Sources: [merge_weight_en.py:162-168](), [merge_weight_zh.py:118-124]()

### Model Loading Implementation

Different model types use different model classes for loading:

```mermaid
graph TD
    subgraph "Model Types"
        A["LlamaRewardModel<br>For Reward Models"]
        B["Llama<br>For SFT and Policy Models"]
    end
    
    subgraph "Loading Process"
        C["from_pretrained() Method"]
    end
    
    subgraph "Parameters"
        D["Model Path"]
        E["Device Configuration"]
        F["Data Type (torch.float32)"]
        G["Memory Usage Settings"]
    end
    
    A --> C
    B --> C
    D --> C
    E --> C
    F --> C
    G --> C
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
    style G fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Diagram: Model loading implementation**

Sources: [merge_weight_en.py:115-150](), [merge_weight_zh.py:93-106]()

## Potential Issues and Troubleshooting

### Common Issues

1. **Integrity Check Failure**: This typically indicates incomplete or corrupted model files. Ensure that you've downloaded all files completely.

2. **Out of Memory Errors**: Recovery process can be memory-intensive. Use the `--device "cpu"` parameter if running on limited GPU memory, or consider using a machine with more RAM.

3. **Model Type Mismatch**: Ensure you're specifying the correct `--model_type` parameter for English models. This is crucial for proper loading and checking.

### Performance Considerations

- The recovery process can be accelerated by using a GPU by specifying `--device "cuda"`.
- For very large models, the process may require significant memory. If experiencing memory issues, run on a machine with more RAM or use CPU processing.

Sources: [merge_weight_en.py:89-173](), [merge_weight_zh.py:68-129](), [README.md:114-145]()

---

# Page: Distributed Training Configuration

# Distributed Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [accelerate_config.yaml](accelerate_config.yaml)
- [train_ppo.py](train_ppo.py)
- [utils.py](utils.py)

</details>



This document explains how the MOSS-RLHF system implements distributed training to efficiently train large language models using multiple GPUs and nodes. It covers the DeepSpeed integration, process synchronization mechanisms, and memory optimization techniques used throughout the training pipeline.

For information about the training pipelines themselves, see [Training Pipelines](#3).

## Overview of Distributed Training Architecture

The MOSS-RLHF system leverages the Hugging Face Accelerate library with DeepSpeed integration to enable efficient distributed training. This setup allows the system to scale across multiple GPUs and nodes while optimizing memory usage through techniques like ZeRO (Zero Redundancy Optimizer).

```mermaid
flowchart TD
    subgraph "Distributed Training Components"
        A["setup_accelerator()"] --> B["Accelerator"]
        B --> C["AcceleratorState"]
        C --> D["DeepSpeed Config"]
        B --> E["synchronize_if_distributed()"]
        B --> F["PPOTrainer"]
        D --> G["ZeRO Stage Configuration"]
        D --> H["Gradient Accumulation"]
        D --> I["Mixed Precision (BF16)"]
    end

    subgraph "Process Coordination"
        J["main_process (Rank 0)"] --> K["Worker Processes"]
        J --> L["print_rank_0()"]
        K --> M["Synchronization Barriers"]
        M --> N["get_global_statistics()"]
    end

    B -.-> J
    B -.-> K
```

Sources: [utils.py:10-14](), [train_ppo.py:139-144](), [utils.py:16-18]()

## DeepSpeed Configuration

MOSS-RLHF uses DeepSpeed with Zero Redundancy Optimizer (ZeRO) to optimize memory usage during training. The system is configured through the `accelerate_config.yaml` file, which specifies important settings like ZeRO stage, gradient clipping, and precision.

### Key DeepSpeed Settings

| Setting | Value | Purpose |
|---------|-------|---------|
| zero_stage | 2 | Partitions optimizer states and gradients |
| gradient_clipping | 1.0 | Prevents gradient explosion |
| offload_optimizer_device | none | No CPU offloading for optimizer |
| offload_param_device | none | No CPU offloading for parameters |
| mixed_precision | bf16 | Uses bfloat16 for efficient computation |

These settings are loaded and applied during the training process, with certain parameters like batch size being set programmatically:

```mermaid
flowchart LR
    A["accelerate_config.yaml"] --> B["AcceleratorState"]
    B --> C["deepspeed_plugin"]
    C --> D["deepspeed_config"]
    E["train_ppo.py: main()"] --> F["Set batch size<br>and checkpoint config"]
    D --> F
```

Sources: [accelerate_config.yaml:1-23](), [train_ppo.py:142-144]()

## Accelerator Setup and Process Management

The distributed training environment is initialized using the `setup_accelerator()` function, which creates a global accelerator instance. This instance is used throughout the codebase to manage the distributed processes.

### Process Initialization Flow

```mermaid
sequenceDiagram
    participant M as "Main Script (train_ppo.py)"
    participant A as "Accelerator"
    participant P as "Processes"
    participant D as "DeepSpeed"
    
    M->>A: setup_accelerator()
    A->>A: Initialize with split_batches=True
    M->>P: Set seeds for reproducibility
    M->>D: Configure deepspeed_states
    M->>M: Load models
    M->>A: synchronize_if_distributed()
    A->>P: Wait for all processes
    M->>M: Initialize PPOTrainer with accelerator
    M->>M: Begin training
```

The `setup_accelerator()` function creates a singleton accelerator instance used throughout the codebase:

```python
def setup_accelerator():
    global accelerator
    if accelerator is None:
        accelerator = Accelerator(split_batches=True)
    return accelerator
```

Sources: [utils.py:10-14](), [train_ppo.py:139]()

## Synchronization Mechanisms

MOSS-RLHF implements several synchronization mechanisms to ensure proper coordination between distributed processes.

### Process Synchronization

The `synchronize_if_distributed()` function creates synchronization barriers where all processes must wait for each other before proceeding:

```python
def synchronize_if_distributed():
    if accelerator.use_distributed:
        accelerator.wait_for_everyone()
```

This is especially important before model initialization and after training to ensure all processes have completed their tasks.

### DeepSpeed Stage 3 Synchronization

For DeepSpeed ZeRO-3, which partitions parameters across GPUs, special synchronization is needed during forward passes to avoid deadlocks:

```mermaid
flowchart TD
    subgraph "synchronize_forward_on_stage3"
        A["Check if done"] -->|Yes| B["Set sync = 0"]
        A -->|No| C["Set sync = 1"]
        B --> D["Call fake_forward_fn()"]
        D --> E["Reduce sync value"]
        E --> F["Check if sync > 1e-5"]
        F -->|Yes| D
        C --> G["Reduce sync across processes"]
    end
```

Sources: [utils.py:16-18](), [utils.py:20-32](), [train_ppo.py:181]()

## Statistics Collection in Distributed Setting

Collecting statistics like means and variances across distributed processes requires special handling. MOSS-RLHF implements utility functions to gather and compute these values correctly.

### Global Statistics Collection

```mermaid
flowchart LR
    A["Local Tensor Statistics"] --> B["get_global_statistics()"]
    B --> C["Move to accelerator device"]
    C --> D["Compute sum and count"]
    D --> E["Reduce across processes"]
    E --> F["Calculate global mean"]
    F --> G["Calculate squared differences"]
    G --> H["Reduce squared differences"]
    H --> I["Calculate global variance"]
    I --> J["Return statistics to CPU"]
```

The system also uses a `RunningMoments` class to track statistics over time, which is essential for reward normalization in the PPO training process.

Sources: [utils.py:70-86](), [utils.py:88-125]()

## Memory Optimization Techniques

Beyond ZeRO optimization, MOSS-RLHF employs several memory optimization techniques:

1. **Gradient Checkpointing**: Enabled for both policy and critic models to reduce memory usage at the cost of recomputing some activations during the backward pass.

2. **Mixed Precision Training**: Uses bfloat16 (BF16) to reduce memory requirements and speed up computation.

3. **Reward Whitening**: Implemented in the `whiten()` function, which normalizes rewards across distributed processes, improving training stability.

```mermaid
flowchart TD
    subgraph "Memory Optimization Components"
        A["ZeRO Stage 2"] -->|"Partitions optimizer states"| E["Reduced GPU Memory Usage"]
        B["Gradient Checkpointing"] -->|"Trades compute for memory"| E
        C["BF16 Mixed Precision"] -->|"Reduces tensor sizes"| E
        D["Node-local Checkpointing"] -->|"Optimizes storage"| F["Efficient Checkpointing"]
    end
```

Sources: [train_ppo.py:166-171](), [accelerate_config.yaml:4-8](), [accelerate_config.yaml:18](), [utils.py:128-141]()

## Practical Configuration

To run distributed training with MOSS-RLHF, the `accelerate_config.yaml` must be properly configured. The current configuration specifies:

- 7 processes on a single machine
- DeepSpeed as the distributed backend
- ZeRO stage 2 optimization
- BF16 mixed precision

The main process IP and port are configured for process coordination. When launching training, the Accelerate library uses this configuration to set up the distributed environment.

### Logging in Distributed Environment

The system configures logging to include the process rank, making it easier to trace issues in the distributed setting:

```python
logging.basicConfig(
    format='%(asctime)s - ' + f'Rank: {accelerator.process_index}' + ' - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    level=logging.INFO
)
```

Sources: [accelerate_config.yaml:9-23](), [train_ppo.py:147-151]()

## Integration with PPO Training

The distributed training configuration integrates with the PPO training process through the `PPOTrainer` class, which takes the accelerator as an argument:

```mermaid
flowchart TD
    A["main() function"] --> B["setup_accelerator()"]
    B --> C["Configure DeepSpeed"]
    C --> D["Load Models"]
    D --> E["synchronize_if_distributed()"]
    E --> F["Initialize PPOTrainer"]
    F --> G["Start Training"]
    
    subgraph "PPOTrainer internals"
        H["Batch Distribution"] 
        I["Model Parallelism"]
        J["Gradient Synchronization"]
    end
    
    F --> H
    F --> I
    F --> J
```

The `PPOTrainer` class handles the complexities of distributed training, including:
- Distributing batches across processes
- Synchronizing gradients during updates
- Collecting and normalizing statistics across processes

Sources: [train_ppo.py:182-183]()

---

# Page: Metrics and Evaluation

# Metrics and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metric.py](metric.py)
- [train_ppo.py](train_ppo.py)
- [utils.py](utils.py)

</details>



This document provides a comprehensive overview of the metrics and evaluation methods used within the MOSS-RLHF system. It covers the metrics implementation, collection mechanisms, and how they're utilized during model training and evaluation processes. For information about the training pipelines themselves, see [Training Pipelines](#3).

## 1. Metrics Framework

MOSS-RLHF implements a flexible metrics framework that enables tracking of model performance during both reward model training and PPO-based policy optimization.

```mermaid
graph TD
    subgraph "Metrics Hierarchy"
        M["Metric"] --> |"Base class"| MM["MeanMetric"]
        M --> |"Base class"| SM["SumMetric"]
        M --> |"Base class"| RM["RealtimeMetric"]
        MM --> |"Specialized"| PPL["PPLMetric"]
    end
    
    subgraph "Metrics Management"
        MC["Metrics Container"] --> M1["Metric 1"]
        MC --> M2["Metric 2"]
        MC --> M3["Metric 3"]
        MC --> |"Manages"| TL["TensorBoard Logging"]
        MC --> |"Handles"| DM["Distributed Metrics"]
    end

    subgraph "Key Operations"
        KO1["add()"]
        KO2["val()"]
        KO3["reset()"]
        KO4["all_gather_metrics()"]
        KO5["write_tensorboard()"]
    end
```

Sources: [metric.py:7-107]()

### 1.1 Base Metric Classes

The metrics system is built around several core metric classes:

| Metric Class | Purpose | Key Methods |
|--------------|---------|-------------|
| `Metric` | Abstract base class defining the interface | `add()`, `val()`, `reset()` |
| `MeanMetric` | Computes average of values | `add()`, `many()`, `val()` |
| `SumMetric` | Accumulates sum of values | `add()`, `many()`, `val()` |
| `RealtimeMetric` | Tracks most recent value | `add()`, `val()` |
| `PPLMetric` | Calculates perplexity (exp of mean loss) | `val()` |

Sources: [metric.py:7-107]()

### 1.2 Metrics Container

The `Metrics` class serves as a container that manages multiple metric objects and handles distributed metrics calculation, logging, and visualization.

```mermaid
classDiagram
    class Metrics {
        +Dict metrics
        +String mode
        +Dict opt
        +Accelerator accelerator
        +SummaryWriter tb_writer
        +create_metric(metric_name, metric_obj)
        +record_metric(metric_name, val)
        +record_metric_many(metric_name, vals, counts)
        +reset(no_reset)
        +all_gather_metrics()
        +write_tensorboard(global_step, gathered_metrics)
        +display(global_step, data_size, gathered_metrics)
        +flush()
    }
    
    class Metric {
        +add(val)
        +val()
        +reset()
        +compute(val)
    }
    
    Metrics *-- Metric : contains
```

Sources: [metric.py:109-184]()

## 2. PPO Training Metrics

During PPO training, the system tracks several key metrics to evaluate the performance and convergence of the policy model.

```mermaid
graph TD
    subgraph "PPO Training Metrics"
        RM["Reward Model Score"] --> RW["Reward Mean"]
        KL["KL Divergence"] --> KP["KL Penalty"]
        LP["Length Penalty"]
        PL["Policy Loss"]
        VL["Value Loss"]
        PPL["Perplexity"]
        ENT["Policy Entropy"]
    end
    
    subgraph "Metric Collection Points"
        GEN["Generation Step"] --> RM
        GEN --> LP
        OPT["Optimization Step"] --> VL
        OPT --> PL
        OPT --> KL
        OPT --> PPL
        OPT --> ENT
    end
    
    subgraph "Visualization"
        TB["TensorBoard"]
        LOG["Console Logs"]
    end
    
    RM --> TB
    KL --> TB
    LP --> TB
    PL --> TB
    VL --> TB
    PPL --> TB
    ENT --> TB
    
    TB --> LOG
```

Sources: [train_ppo.py:137-190](), [metric.py:155-184]()

### 2.1 Key Training Metrics

The following metrics are particularly important for monitoring PPO training:

1. **Reward Model Score**: Output from the reward model indicating the quality of generated responses.
2. **KL Divergence**: Measures how much the policy model diverges from the reference model.
3. **Policy Loss**: The combined PPO objective that includes rewards and KL penalties.
4. **Value Loss**: Error in value function approximation.
5. **Perplexity**: Exponential of the average negative log-likelihood, measuring model fluency.

Sources: [train_ppo.py:50-110]()

### 2.2 Reward Metrics

The reward calculation is a critical component, with multiple factors contributing to the overall reward signal:

```mermaid
graph LR
    subgraph "Reward Calculation"
        RM["Reward Model"] --> |"Raw Score"| RS["Raw Reward"]
        RS --> |"Normalization"| NR["Normalized Reward"]
        REF["Reference Model"] --> |"Log Probs"| KLD["KL Divergence"]
        KLD --> |"KL Penalty"| PKL["Penalized KL"]
        NR --> FR["Final Reward"]
        PKL --> |"Subtraction"| FR
        LP["Length Penalty"] --> |"Adjustment"| FR
    end
```

Sources: [train_ppo.py:63-95](), [utils.py:128-141]()

## 3. Distributed Metrics Calculation

MOSS-RLHF supports distributed training, with specialized handling for metrics aggregation across multiple processes.

```mermaid
graph TD
    subgraph "Process 1"
        M1["Local Metrics"]
    end
    
    subgraph "Process 2"
        M2["Local Metrics"]
    end
    
    subgraph "Process N"
        MN["Local Metrics"]
    end
    
    M1 --> |"gather"| GM["Global Metrics"]
    M2 --> |"gather"| GM
    MN --> |"gather"| GM
    
    GM --> |"mean/sum"| FM["Final Metrics"]
    FM --> TB["TensorBoard"]
    FM --> CL["Console Logs"]
```

Key functions for distributed metrics:

1. `all_gather_metrics()`: Gathers metrics from all processes and computes the mean or sum.
2. `get_global_statistics()`: Computes element-wise mean and variance of tensors across processes.
3. `whiten()`: Normalizes values across distributed processes.

Sources: [metric.py:138-153](), [utils.py:70-86](), [utils.py:128-141]()

## 4. Metrics Visualization and Logging

MOSS-RLHF provides two primary methods for visualizing and tracking metrics:

1. **TensorBoard Integration**: Metrics are automatically logged to TensorBoard with appropriate tags.
2. **Console Logging**: Key metrics are displayed in the console during training.

```mermaid
graph TD
    M["Metrics"] --> |"write_tensorboard()"| TB["TensorBoard Writer"]
    M --> |"display()"| CL["Console Logs"]
    TB --> VIZ["Visualization"]
    
    subgraph "TensorBoard Metrics"
        RM["Reward"]
        KL["KL Divergence"]
        PL["Policy Loss"]
        VL["Value Loss"]
        PPL["Perplexity"]
        LR["Learning Rate"]
    end
    
    TB --> RM
    TB --> KL
    TB --> PL
    TB --> VL
    TB --> PPL
    TB --> LR
```

Sources: [metric.py:155-184]()

## 5. Normalization and Statistical Utilities

MOSS-RLHF implements several statistical utilities for metrics normalization and processing:

### 5.1 Running Moments

The `RunningMoments` class tracks the running mean and standard deviation of data streams, useful for normalizing rewards during training.

```mermaid
classDiagram
    class RunningMoments {
        +float mean
        +float std
        +float var
        +float count
        +Accelerator accelerator
        +update(xs)
    }
```

Sources: [utils.py:88-125]()

### 5.2 Whitening Function

The `whiten` function normalizes values across distributed processes, ensuring consistent reward scaling:

```
whiten(xs, mask, shift_mean, accelerator)
```

Sources: [utils.py:128-141]()

## 6. Metrics Implementation Details

The metrics system is designed to be flexible and extensible, with several implementation details worth noting:

1. **Metric Aggregation**: Metrics can be combined using the `__add__` operator, facilitating aggregation across batches.
2. **Distributed Awareness**: The system is aware of distributed training and handles metric synchronization automatically.
3. **Custom Computation**: Metrics can implement custom `compute` methods to transform values before recording.

Sources: [metric.py:7-28](), [metric.py:56-57](), [metric.py:75-76](), [metric.py:95-96](), [metric.py:105-106]()

## 7. Evaluation Methods

In addition to training metrics, MOSS-RLHF employs several evaluation methods:

### 7.1 Generation Evaluation

During policy model training, the system evaluates generation quality using:

1. **Reward Model Scores**: Assessing the quality of generated responses.
2. **Perplexity**: Measuring the fluency of generated text.
3. **KL Divergence**: Ensuring the policy doesn't deviate too far from the reference model.

Sources: [train_ppo.py:41-110]()

### 7.2 Inference Utilities

The system includes utilities for text generation and evaluation, such as:

1. **Nucleus Sampling**: Implemented in `top_p_logits` for controlled text generation.
2. **Log Probability Calculation**: Using `logprobs_from_logits` to compute token probabilities.
3. **Entropy Calculation**: Through `get_category_distribution_entropy` to measure uncertainty.

Sources: [utils.py:143-174]()

## Summary

The metrics and evaluation system in MOSS-RLHF provides comprehensive tracking of model performance throughout the training process. It supports distributed training environments, offers visualization through TensorBoard, and implements specialized metrics for reinforcement learning from human feedback. The system's modular design allows for easy extension with new metric types and evaluation methods.

---

# Page: Multilingual Support

# Multilingual Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [merge_weight_en.py](merge_weight_en.py)
- [merge_weight_zh.py](merge_weight_zh.py)
- [train_ppo_en.sh](train_ppo_en.sh)
- [train_ppo_zh.sh](train_ppo_zh.sh)

</details>



## Purpose and Scope

This document details how MOSS-RLHF implements multilingual capabilities for both English and Chinese language models. It covers language-specific model initialization, training pipelines, weight management, and configuration differences. For information about the general RLHF architecture and training methodology, see [Overview](#1) and [Training Pipelines](#3).

## Supported Languages and Architecture

MOSS-RLHF provides dedicated model paths, training scripts, and weight management mechanisms for both English and Chinese language models.

```mermaid
graph TD
    A["MOSS-RLHF System"] --> B["English Pipeline (--lang en)"]
    A --> C["Chinese Pipeline (--lang zh)"]
    
    B --> D["English Reward Model<br>moss-rlhf-reward-model-7B-en"]
    B --> E["English SFT Model<br>moss-rlhf-sft-model-7B-en"]
    B --> F["English Policy Model<br>ppo_model_en"]
    
    C --> G["Chinese Reward Model<br>moss-rlhf-reward-model-7B-zh"]
    C --> H["Chinese SFT Model<br>sft_model"]
    C --> I["Chinese Policy Model<br>ppo_model_zh"]
    
    D -.-> J["LlamaRewardModel.from_pretrained()"]
    E -.-> K["Llama.from_pretrained()"]
    G -.-> J
    H -.-> K
```

Sources: [train_ppo_en.sh:9-12](), [train_ppo_zh.sh:9-12]()

## Language-Specific Training Pipelines

MOSS-RLHF implements language-specific PPO training pipelines for English and Chinese, controlled through the `--lang` parameter in training scripts.

```mermaid
graph TD
    A["train_ppo.py"] -->|"--lang en"| B["English PPO Pipeline"]
    A -->|"--lang zh"| C["Chinese PPO Pipeline"]
    
    B --> D["English Tokenizer<br>moss-rlhf-reward-model-7B-en"]
    B --> E["English Policy Model<br>moss-rlhf-sft-model-7B-en/recover"]
    B --> F["English Critic Model<br>moss-rlhf-reward-model-7B-en/recover"]
    B --> G["English Hyperparameters<br>kl_penalty_weight=0.01"]
    
    C --> H["Chinese Tokenizer<br>moss-rlhf-reward-model-7B-zh"]
    C --> I["Chinese Policy Model<br>sft_model"]
    C --> J["Chinese Critic Model<br>moss-rlhf-reward-model-7B-zh/recover"]
    C --> K["Chinese Hyperparameters<br>kl_penalty_weight=0.1"]
    
    G --> L["train_ppo_en.sh"]
    K --> M["train_ppo_zh.sh"]
```

Sources: [train_ppo_en.sh:9-39](), [train_ppo_zh.sh:9-39]()

### Configuration Differences

The training configurations for English and Chinese models have subtle but important differences:

| Parameter | English | Chinese |
|-----------|---------|---------|
| Tokenizer Path | `moss-rlhf-reward-model-7B-en` | `moss-rlhf-reward-model-7B-zh` |
| Policy Model Path | `moss-rlhf-sft-model-7B-en/recover` | `sft_model` |
| KL Penalty Weight | 0.01 | 0.1 |
| Language Flag | `--lang en` | `--lang zh` |
| Log Directory | `outputs/tensorboard_log/ppo/ppo_model_en` | `outputs/tensorboard_log/ppo/ppo_model_zh` |

Sources: [train_ppo_en.sh:9-39](), [train_ppo_zh.sh:9-39]()

## Weight Management System

MOSS-RLHF employs a weight differencing mechanism for both languages to create distributable weight differences that can be applied to base models.

```mermaid
graph TD
    A["Base LLaMA Model"] --> B{"Language Selection"}
    B -->|"English Models"| C["make_diff in merge_weight_en.py"]
    B -->|"Chinese Models"| D["make_diff in merge_weight_zh.py"]
    
    C --> E["English Reward Model Diff"]
    C --> F["English SFT Model Diff"]
    C --> G["English Policy Model Diff"]
    D --> H["Chinese Reward Model Diff"]
    
    E --> I["recover in merge_weight_en.py<br>model_type='reward'"]
    F --> J["recover in merge_weight_en.py<br>model_type='sft'"]
    G --> K["recover in merge_weight_en.py<br>model_type='policy'"]
    H --> L["recover in merge_weight_zh.py"]
    
    I --> M["Full English Reward Model<br>Checksum: 50810.703125"]
    J --> N["Full English SFT Model<br>Checksum: 50874.84765625"]
    K --> O["Full English Policy Model"]
    L --> P["Full Chinese Reward Model<br>Checksum: 49954.0859375"]
```

Sources: [merge_weight_en.py:24-73](), [merge_weight_zh.py:24-65](), [merge_weight_en.py:89-173](), [merge_weight_zh.py:69-129]()

### English Weight Management

The English weight management system handles three model types:

1. **Reward Model**: Uses `LlamaRewardModel.from_pretrained()` with checksum `50810.703125`
2. **SFT Model**: Uses `Llama.from_pretrained()` with checksum `50874.84765625`
3. **Policy Model**: Uses `Llama.from_pretrained()` with custom checksum

The `merge_weight_en.py` script provides two main functions:
- `make_diff()`: Creates weight differences between fine-tuned and base models
- `recover()`: Reconstructs full model weights from base models and weight differences

Sources: [merge_weight_en.py:24-173]()

### Chinese Weight Management

The Chinese weight management primarily focuses on the reward model:

1. **Reward Model**: Uses `LlamaRewardModel.from_pretrained()` with checksum `49954.0859375`

The `merge_weight_zh.py` script provides similar functionality as its English counterpart but is specifically configured for Chinese models.

Sources: [merge_weight_zh.py:24-137]()

## Implementation Details

### Weight Differencing Mechanism

Both language pipelines use a similar approach for weight differencing:

1. Load the tuned model and the base model
2. Compute the difference between their weights
3. Save the differences for distribution

For recovery:
1. Load the base model and the weight differences
2. Add the differences to the base model weights
3. Verify the integrity through checksums

```python
# Weight differencing pseudocode
for key in model_weights:
    if 'layers' in key:
        tuned_weights[key] -= base_weights[key]

# Recovery pseudocode
for key in model_weights:
    if 'layers' in key:
        recovered_weights[key] += base_weights[key]
```

Sources: [merge_weight_en.py:82-86](), [merge_weight_en.py:158-160](), [merge_weight_zh.py:61-63](), [merge_weight_zh.py:115-116]()

## Using Multilingual Models

To switch between English and Chinese models:

1. **For English:**
   ```bash
   # Use English models
   --tokenizer_name_or_path models/moss-rlhf-reward-model-7B-en
   --policy_model_path models/moss-rlhf-sft-model-7B-en/recover
   --critic_model_path models/moss-rlhf-reward-model-7B-en/recover
   --lang en
   ```

2. **For Chinese:**
   ```bash
   # Use Chinese models
   --tokenizer_name_or_path models/moss-rlhf-reward-model-7B-zh
   --policy_model_path models/sft_model
   --critic_model_path models/moss-rlhf-reward-model-7B-zh/recover
   --lang zh
   ```

Sources: [train_ppo_en.sh:9-38](), [train_ppo_zh.sh:9-38]()

## Language-specific Integrity Checks

Each language model has its own integrity verification mechanism:

```mermaid
graph TD
    A["Model Integrity Verification"] --> B{"Language Selection"}
    
    B -->|"English"| C["English Reward Model<br>Checksum: 50810.703125"]
    B -->|"English"| D["English SFT Model<br>Checksum: 50874.84765625"]
    B -->|"English"| E["English Policy Model<br>Custom Checksum"]
    
    B -->|"Chinese"| F["Chinese Reward Model<br>Checksum: 49954.0859375"]
    
    C --> G["torch.allclose() verification"]
    D --> G
    E --> G
    F --> G
    
    G -->|"Success"| H["Model Verified"]
    G -->|"Failure"| I["Integrity Check Failed"]
```

Sources: [merge_weight_en.py:162-168](), [merge_weight_zh.py:118-124]()

The integrity check is performed using `torch.allclose()` to verify that the sum of all model parameters matches the expected checksum value for the specific language and model type.

---

# Page: Licensing Information

# Licensing Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DATA_LICENSE](DATA_LICENSE)
- [MODEL_LICENSE](MODEL_LICENSE)

</details>



This page documents the licensing structure of the MOSS-RLHF system, detailing the licenses that govern the use of models, code, and data in the repository. Understanding these licenses is essential for researchers and developers who wish to use, modify, or distribute components of the MOSS-RLHF system.

## License Overview

The MOSS-RLHF project uses two distinct licenses:

1. **GNU Affero General Public License v3.0 (AGPL-3.0)** - Applied to model code and weights
2. **Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)** - Applied to dataset components

## Model License (AGPL-3.0)

The model components, including model code and associated weight differences, are licensed under the GNU Affero General Public License v3.0.

### Key Provisions of AGPL-3.0

| Provision | Description |
|-----------|-------------|
| Source Code Access | Must provide source code when distributing the program |
| Network Use | Server applications must make source code available to users |
| Modifications | All modifications must be released under the same license |
| Patent Rights | Includes an express grant of patent rights from contributors |
| Commercial Use | Permitted, but subject to all other license conditions |

### AGPL-3.0 Implications for MOSS-RLHF

The AGPL-3.0 license has significant implications for anyone using or modifying the MOSS-RLHF models:

1. If you modify the models and distribute them (including deploying them as a service), you must make your modifications available under AGPL-3.0
2. If you deploy the models as a network service, you must provide the complete source code to users
3. Weight difference files are considered part of the model and are subject to the same license terms

Sources: [MODEL_LICENSE:1-208]()

## Data License (CC BY-NC 4.0)

The dataset components used in the MOSS-RLHF system are licensed under the Creative Commons Attribution-NonCommercial 4.0 International License.

### Key Provisions of CC BY-NC 4.0

| Provision | Description |
|-----------|-------------|
| Attribution | Must give appropriate credit to the original creators |
| NonCommercial | Cannot use the material for commercial purposes |
| Adaptations | Permitted to remix, transform, and build upon the material |
| Share Alike | Not required (unlike some other CC licenses) |
| Distribution | May distribute the material under these terms |

### CC BY-NC 4.0 Implications for MOSS-RLHF

The CC BY-NC 4.0 license affects how the datasets can be used:

1. The datasets cannot be used for commercial purposes
2. Any publication or distribution that uses the datasets must provide appropriate attribution
3. You may create derivative datasets, but they must also be used for non-commercial purposes

Sources: [DATA_LICENSE:1-407]()

## Licensing Architecture

The following diagram illustrates the licensing structure of the MOSS-RLHF system:

```mermaid
flowchart TD
    subgraph "MOSS-RLHF Project"
        subgraph "Model Components (AGPL-3.0)"
            A["RewardModel"]
            B["PolicyModel"]
            C["Weight Difference Files"]
            D["Model Training Code"]
        end
        
        subgraph "Dataset Components (CC BY-NC 4.0)"
            E["Human Preference Dataset"]
            F["Prompts for PPO Training"]
            G["Preference Pairs Data"]
        end
    end
    
    H["Original Base Models\n(External with own licenses)"]
    
    H --> |"Used with\nweight differences"| C
    C --> |"Applied to"| H
    C --> |"Creates"| A
    C --> |"Creates"| B
    D --> |"Trains"| A
    D --> |"Trains"| B
    E --> |"Used by"| D
    F --> |"Used by"| D
    G --> |"Used by"| D
```

Sources: [MODEL_LICENSE:1-208](), [DATA_LICENSE:1-407]()

## Weight Differencing and Licensing Implications

The MOSS-RLHF project uses a weight differencing mechanism to distribute model improvements without sharing complete weights of the original models. This approach has important licensing implications.

```mermaid
flowchart LR
    subgraph "Original Model (External License)"
        A["Original LLM\ne.g., Llama-7B"]
    end
    
    subgraph "MOSS-RLHF Components (AGPL-3.0)"
        B["Weight Difference Files"]
        C["merge_weight_en.py and\nmerge_weight_zh.py"]
        D["make_diff function"]
        E["recover function"]
    end
    
    subgraph "End User Environment"
        F["Recovered Reward Model"]
        G["Recovered Policy Model"]
    end
    
    A --> |"Input to"| D
    D --> |"Generates"| B
    B --> |"Distributed to users"| E
    A --> |"User must obtain\nseparately"| E
    E --> |"Creates"| F
    E --> |"Creates"| G
    C --> |"Contains"| D
    C --> |"Contains"| E
```

### Licensing Implications of Weight Differencing

1. **Original Model Licensing**: Users must separately obtain the original base models (e.g., Llama-7B) and comply with their respective licenses.

2. **Weight Difference Files**: These files are licensed under AGPL-3.0 and represent the model improvements developed in MOSS-RLHF.

3. **Combined Models**: When a user combines the original model with the weight differences, the resulting model becomes subject to both:
   - The original model's license
   - The AGPL-3.0 license from the MOSS-RLHF weight differences

4. **Compatibility Considerations**: Users must ensure that the original model's license is compatible with AGPL-3.0 before combining them.

Sources: [MODEL_LICENSE:1-208]()

## Commercial Use Restrictions

When considering commercial use of MOSS-RLHF components, be aware of these key restrictions:

1. **Dataset Components**: Cannot be used for commercial purposes under CC BY-NC 4.0
2. **Model Components**: Can be used commercially, but:
   - Must comply with AGPL-3.0 (including providing source code)
   - Cannot use the CC BY-NC 4.0 datasets for commercial applications
3. **Original Base Models**: Commercial use depends on the license of the original models

## Attribution Requirements

### For Dataset Components (CC BY-NC 4.0)

When using or redistributing the dataset components, you must:

1. Give appropriate credit to MOSS-RLHF creators
2. Provide a link to the CC BY-NC 4.0 license
3. Indicate if changes were made to the datasets
4. Not suggest that the creators endorse your use

### For Model Components (AGPL-3.0)

When distributing the model components or derivatives:

1. Preserve all copyright notices and license texts
2. Document any modifications you've made with dates
3. Make the complete source code available, including your modifications

Sources: [DATA_LICENSE:227-271](), [MODEL_LICENSE:73-79]()

## License Compliance Flowchart

The following diagram outlines the compliance requirements based on how you intend to use the MOSS-RLHF system:

```mermaid
flowchart TD
    A["How will you use MOSS-RLHF?"] --> B["Research/Non-commercial"]
    A --> C["Commercial Application"]
    
    B --> D["Using Models Only"]
    B --> E["Using Datasets"]
    B --> F["Using Models + Datasets"]
    
    C --> G["Using Models Only"]
    C --> H["Using Datasets"]
    C --> I["Using Models + Datasets"]
    
    D --> J["Comply with AGPL-3.0\n- Provide source code\n- License modifications under AGPL"]
    E --> K["Comply with CC BY-NC 4.0\n- Provide attribution\n- Non-commercial use only"]
    F --> L["Comply with both licenses"]
    
    G --> M["Comply with AGPL-3.0\n- Provide source code\n- License modifications under AGPL"]
    H --> N["Not permitted under\nCC BY-NC 4.0"]
    I --> O["Not permitted due to\nCC BY-NC 4.0 restrictions"]
```

Sources: [MODEL_LICENSE:1-208](), [DATA_LICENSE:1-407]()

## Summary

Understanding the dual licensing structure of MOSS-RLHF is crucial for proper use:

1. **Model code and weights** are under **AGPL-3.0**, which:
   - Allows commercial use but requires source code sharing
   - Requires server applications to make code available to users
   - Applies to all derivative works

2. **Dataset components** are under **CC BY-NC 4.0**, which:
   - Prohibits commercial use
   - Requires attribution
   - Allows for adaptation and redistribution for non-commercial purposes

3. **Weight differencing** creates a situation where:
   - Users must comply with both the original model's license
   - And the AGPL-3.0 license of the weight differences

For any specific licensing questions not covered here, consult the full license texts in the repository.