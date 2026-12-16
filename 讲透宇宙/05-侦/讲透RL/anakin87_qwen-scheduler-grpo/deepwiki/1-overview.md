<!-- source: DeepWiki mcp.deepwiki.com · repo anakin87/qwen-scheduler-grpo · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/qwen_scheduler_logo.png](images/qwen_scheduler_logo.png)
- [images/qwen_scheduler_logo_mini.png](images/qwen_scheduler_logo_mini.png)

</details>



This document provides a technical overview of the Qwen Scheduler GRPO system, a project that uses Group Relative Policy Optimization (GRPO) to train a language model to generate optimized event schedules. The system demonstrates how reinforcement learning can teach language models to reason about and solve scheduling problems without explicit examples, using only prompts and reward functions.

Sources: [README.md:1-9]()

## Purpose and Scope

The Qwen Scheduler GRPO system addresses the task of creating optimal schedules from lists of events with varying priorities. The system's purpose is to:

1. Generate a synthetic dataset of event scheduling problems
2. Train a language model using GRPO to solve these problems
3. Evaluate the model's ability to create valid, optimized schedules

Unlike supervised fine-tuning approaches, this system does not show the model any target completions during training—it learns entirely through reinforcement signals based on the quality of its generated schedules.

For information about installing and setting up the system, see [Installation and Requirements](#1.1).

Sources: [README.md:3-9](), [README.md:22-34]()

## System Architecture

The system consists of four main components that form a pipeline from data generation to evaluation:

```mermaid
flowchart TD
    subgraph "dataset_generation"
        DG["generate.py"]
        EC["events_categories_names.json"]
    end
    
    subgraph "training"
        TN["train_grpo.ipynb"]
        RF["Reward Functions"]
    end
    
    subgraph "inference"
        UI["unsloth_inference.py"]
        VI["vllm_inference.py"]
    end
    
    subgraph "evaluation"
        EV["eval.py"]
        EM["Evaluation Metrics"]
    end
    
    DG -->|"Creates dataset"| TN
    EC -->|"Provides event categories"| DG
    TN -->|"Produces fine-tuned model"| UI
    TN -->|"Produces fine-tuned model"| VI
    RF -->|"Guides training"| TN
    UI -->|"Generates schedules"| EV
    VI -->|"Generates schedules"| EV
    EM -->|"Measures performance"| EV
```

Sources: [README.md:82-87]()

## Problem Definition

The system tackles a specific scheduling optimization problem:

- **Input**: A list of events (each with name, start time, end time) and priorities
- **Goal**: Create a schedule that maximizes the total duration of selected events, weighted by priority
- **Constraints**: Events in the schedule must not overlap
- **Scoring**: Priority events get a weight of 2, normal events get a weight of 1

### Example Input/Output

Input:
```
Events:
- Event A (01:27 - 01:42)
- Event B (01:15 - 02:30)
- Event C (15:43 - 17:43)

Priorities:
- Event B
```

Expected Output:
```xml

<schedule>
<event>
<name>Event B</name>
<start>01:15</start>
<end>02:30</end>
</event>
<event>
<name>Event C</name>
<start>15:43</start>
<end>17:43</end>
</event>
</schedule>
```

Sources: [README.md:36-68]()

## Training Approach and Workflow

The system uses GRPO (Group Relative Policy Optimization), a reinforcement learning technique, to train the Qwen language model. The training process involves:

```mermaid
graph TD
    A["Dataset Generation"] -->|"Event scheduling problems"| B["GRPO Training"]
    B -->|"Fine-tuned model"| C["Inference"]
    C -->|"Generated schedules"| D["Evaluation"]
    
    subgraph "GRPO_Training_Loop"
        E["Qwen Base Model"] -->|"Generate candidates"| F["Reward Computation"]
        F -->|"Optimization signals"| G["Parameter Updates"]
        G --> E
    end
    
    B --- GRPO_Training_Loop
```

The workflow consists of:

1. **Dataset Generation**: Creates synthetic event scheduling problems
2. **GRPO Training**: Iteratively improves the model through reward-based learning
3. **Inference**: Generates schedules using the trained model
4. **Evaluation**: Assesses the quality of generated schedules

Sources: [README.md:5-7](), [README.md:82-87]()

## Code Organization

The repository is organized into the following key components that implement the system architecture:

```mermaid
classDiagram
    class DatasetGeneration {
        generate.py
        events_categories_names.json
    }
    
    class Training {
        train_grpo.ipynb
        prompts.txt
    }
    
    class Inference {
        unsloth_inference.py
        vllm_inference.py
    }
    
    class Evaluation {
        eval.py
        metrics
        visualizations
    }
    
    DatasetGeneration --> Training : provides data
    Training --> Inference : produces model
    Inference --> Evaluation : generates schedules
```

| Component | Main Files | Purpose |
|-----------|------------|---------|
| Dataset Generation | `dataset_generation/generate.py`, `dataset_generation/events_categories_names.json` | Generate synthetic event scheduling problems |
| Training | `train_grpo.ipynb`, `prompts.txt` | Implement GRPO training with reward functions |
| Inference | `evaluation/unsloth_inference.py`, `evaluation/vllm_inference.py` | Run inference with the trained model |
| Evaluation | `evaluation/eval.py` | Evaluate the quality of generated schedules |

Sources: [README.md:82-87]()

## Reward Functions

The GRPO training process relies on several reward functions to guide the model's learning:

```mermaid
flowchart LR
    subgraph "Reward_Components"
        FR["Format Reward"]
        SR["Sorted Events Reward"]
        SCR["Score Reward"]
    end
    
    subgraph "Model_Training"
        TN["train_grpo.ipynb"]
    end
    
    FR -->|"Ensures valid XML"| TN
    SR -->|"Ensures time ordering"| TN
    SCR -->|"Maximizes schedule score"| TN
```

The reward functions evaluate:
1. Format compliance (valid XML structure)
2. Event sequence validity (temporal ordering, no overlaps)
3. Schedule optimization (maximizing weighted duration)

Sources: [README.md:5-7]()

## Results

The system successfully trained a 7B parameter model that:
- Outperforms its base model in creating valid schedules
- Follows the required output format
- Adheres to most scheduling rules
- Shows improvement in schedule optimization

The model still faces challenges with preventing overlapping events, indicating potential areas for improvement in the reward function design.

Sources: [README.md:70-80]()

## Key Resources

The project includes several important resources:

- **Dataset**: [Events Scheduling dataset](https://huggingface.co/datasets/anakin87/events-scheduling)
- **Model**: [anakin87/qwen-scheduler-7b-grpo](https://huggingface.co/anakin87/qwen-scheduler-7b-grpo)
- **Training Visualization**: Available in the Weight and Biases report
- **Blog Post**: Detailed explanation of the project approach and findings

For more detailed information about specific components, please refer to the respective wiki pages:
- [Dataset Generation](#2)
- [GRPO Training](#3)
- [Inference](#4)
- [Evaluation](#5)

Sources: [README.md:88-92]()

---

