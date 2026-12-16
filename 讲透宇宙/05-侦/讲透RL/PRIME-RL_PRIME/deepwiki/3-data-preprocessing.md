<!-- source: DeepWiki mcp.deepwiki.com · repo PRIME-RL/PRIME · page 3 Data Preprocessing · fetched 2026-11-13 -->

# Data Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_preprocessing/README.md](data_preprocessing/README.md)

</details>



## Purpose and Scope

This document provides an overview of the data preprocessing pipeline in the PRIME system. The primary purpose of this component is to curate high-quality training data for reinforcement learning, consisting of mathematics and coding problems with reliable outcome verifiers. This preprocessed data enables automatic verification of solution correctness during model training.

For information about how this data is used during model training, see [Training System](#2) and [Training Pipeline](#2.1).

## Data Sources and Output

The preprocessing pipeline transforms raw data from multiple sources into a clean, structured dataset suitable for reinforcement learning:

| Data Type | Sources | Initial Count | Final Count |
|-----------|---------|---------------|-------------|
| Mathematics | NuminaMath-CoT | ~860K problems | 457K problems |
| Coding | APPS, CodeContests, TACO, Codeforces | - | 27K problems |

All problems in the final dataset include verifiable answers (LaTeX solutions for math and test cases for coding), enabling automated verification during training.

Sources:
- [data_preprocessing/README.md:3-8]()

## Preprocessing Pipeline Overview

The data preprocessing process follows a four-stage pipeline:

### Data Preprocessing Workflow

```mermaid
flowchart LR
    A["Raw Data Sources"] --> B["stage1_filter.py"]
    B --> C["stage2_format_choice.py"]
    C --> D["stage3_merge.py"]
    D --> E["stage4_judge.py"]
    E --> F["Final RL Training Data"]
    
    B --> B1["filtered_data.json"]
    C --> C1["reformatted_qa.json"]
    D --> D1["merged_data.json"]
    E --> E1["validated_problems.json"]
    
    subgraph "Input Data"
        G["NuminaMath-CoT (860K)"]
        H["APPS"]
        I["CodeContests"] 
        J["TACO"]
        K["Codeforces"]
    end
    
    G & H & I & J & K --> A
```

Sources:
- [data_preprocessing/README.md:8-9]()

Let's examine each stage in detail:

### Stage 1: Filtering

The first stage employs a systematic rule-based approach to filter and classify mathematical problems:

- **Excluded content**: Problems containing figures/diagrams and proof questions
- **Classification**: Problems are categorized into question-answering, multiple-choice, or fill-in-the-blank formats
- **Implementation**: `stage1_filter.py`

For more detailed information about the filtering process, see [Stage 1: Filtering](#3.1).

Sources:
- [data_preprocessing/README.md:10-20]()

### Stage 2: Format Choice

The second stage transforms multiple-choice questions into a direct question-answer format through three sequential processes:

1. **Rule-based filtering**: Removes questions that inherently require multiple-choice options
2. **LLM-based filtering**: Uses Llama-3.1-8B-Instruct for nuanced classification of remaining questions
3. **LLM-based formatting**: Reformats convertible questions through:
   - Question Reformatting: Removing choice indicators and restructuring questions
   - Solution Reformatting: Converting multiple-choice solutions into step-by-step derivations with standardized LaTeX format

**Implementation**: `stage2_format_choice.py`

For more detailed information about the format choice process, see [Stage 2: Format Choice](#3.2).

Sources:
- [data_preprocessing/README.md:22-41]()

### Stage 3: Merge

The third stage merges all question-answer pairs from different sources and performs additional filtering:

- **Purpose**: Ensure consistency and quality across the combined dataset
- **Process**: Simple merging operation followed by additional filtering
- **Implementation**: `stage3_merge.py`

For more detailed information about the merging process, see [Stage 3: Merge](#3.3).

Sources:
- [data_preprocessing/README.md:43-51]()

### Stage 4: Judge

The final stage performs comprehensive validation using state-of-the-art language models:

- **Models used**: QwQ-32B-Preview and Qwen2.5-Math-72B-Instruct
- **Validation approach**: Each problem undergoes five independent validation attempts
- **Consistency measures**:
  - Status Consistency: Agreement on problem solvability
  - Answer Consistency: Consistency of solutions and agreement with ground truth
- **Retention criteria**: Only problems with consistent solvability, solution agreement, and alignment with ground truth
- **Implementation**: `stage4_judge.py`

For more detailed information about the judging process, see [Stage 4: Judge](#3.4).

Sources:
- [data_preprocessing/README.md:53-90]()

## Integration with PRIME System

The following diagram illustrates how the data preprocessing component integrates with the rest of the PRIME system:

### PRIME System Integration

```mermaid
flowchart TB
    A["Data Preprocessing"] --> B["validated_problems.json"]
    B --> C["PRIME Training Pipeline"]
    
    subgraph "Preprocessing Scripts"
        D["stage1_filter.py"]
        E["stage2_format_choice.py"]
        F["stage3_merge.py"]
        G["stage4_judge.py"]
        
        D --> E --> F --> G
    end
    
    subgraph "Training Components"
        H["RayPRIMETrainer (main_ppo.py)"]
        I["DatasetManager (dataset_manager.py)"]
        J["ActorRolloutRefWorker (worker.py)"]
        K["PRIMERewardModelWorker (worker.py)"]
        L["PPOTrainer (ppo_train.py)"]
        
        I --> J
        I --> K
        J & K --> L
        H --> I
    end
    
    A --- D
    G --- B
    B --> I
    C --- H
```

Sources:
- [data_preprocessing/README.md:3-8]()

## Data Structure and Format

The processed data follows a structured format with key components:

| Component | Description | Format |
|-----------|-------------|--------|
| Problem Statement | Mathematical or coding problem | Natural language text |
| Expected Answer | Correct solution | LaTeX format (math) or code (coding) |
| Verification Method | Method to verify correctness | LaTeX answers or test cases |

### Example Data Format (Math Problem)

```json
{
  "problem": "Find the value of x if 2x + 5 = 15.",
  "solution": "We have the equation 2x + 5 = 15.\nSubtracting 5 from both sides, we get 2x = 10.\nDividing both sides by 2, we get x = 5.\n\\boxed{5}",
  "answer": "5"
}
```

## Running the Pipeline

Each stage of the preprocessing pipeline can be executed independently:

```shell
# Stage 1: Initial filtering
python stage1_filter.py

# Stage 2: Format conversion (requires GPU)
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 python stage2_format_choice.py

# Stage 3: Merge datasets
python stage3_merge.py

# Stage 4: Validate problems and solutions (requires GPU)
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 python stage4_judge.py
```

**Note**: Stages 2 and 4 require GPU resources for LLM inference. You can specify different models for the judging stage by modifying the `model_path` parameter.

Sources:
- [data_preprocessing/README.md:16-20]()
- [data_preprocessing/README.md:37-41]()
- [data_preprocessing/README.md:47-51]()
- [data_preprocessing/README.md:84-90]()

---

