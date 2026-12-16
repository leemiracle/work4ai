<!-- source: DeepWiki mcp.deepwiki.com · repo OpenLMLab/MOSS-RLHF · page 1 Overview · fetched 2026-12-07 -->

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

