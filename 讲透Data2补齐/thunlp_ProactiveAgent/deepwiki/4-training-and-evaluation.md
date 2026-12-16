<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ProactiveAgent · page 4 Training and Evaluation · fetched 2026-11-22 -->

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [eval/README_ja.md](eval/README_ja.md)

</details>



This page documents the training and evaluation framework for the ProactiveAgent system. It covers the data generation pipeline, training methodology for both the Proactive Agent and Reward Model, and the evaluation metrics and procedures used to assess system performance.

For information about the Environment Gym used for training, see [Environment Gym](#4.1). For details on the Reward Model itself, see [Reward Model](#4.2). For comprehensive evaluation metrics and procedures, see [Evaluation Framework](#4.3).

## 1. Training Pipeline Overview

The ProactiveAgent system training pipeline consists of several interconnected components that work together to collect data, train models, and evaluate performance.

```mermaid
graph TD
    subgraph "Data Generation"
        ES["Environment Sensing"] --> |"Raw Data"| AP["Annotation Platform"]
        AP --> |"Annotated Data"| TRD["Training Data"]
        AP --> |"Test Data"| PB["ProactiveBench"]
    end
    
    subgraph "Training"
        TRD --> RMT["Reward Model Training"]
        RMT --> RM["Reward Model"]
        TRD --> GYM["Environment Gym"]
        GYM --> |"Simulated Environments"| PAT["Proactive Agent Training"]
        PAT --> PA["Proactive Agent"]
    end
    
    subgraph "Evaluation"
        PB --> |"Test Cases"| RME["Reward Model Evaluation"]
        PA --> |"Responses"| RME
        RM --> |"Scoring"| RME
        RME --> |"Metrics"| EVAL["Performance Metrics"]
    end
```

The training pipeline begins with data collection through Environment Sensing, which gathers raw user activity data. This data is then processed through an Annotation Platform to create training data for both the Reward Model and Proactive Agent. The Environment Gym creates simulated environments for training the Proactive Agent, while the ProactiveBench provides standardized test cases for evaluation.

Sources: [README.md:31-47](). [README.md:54-69]()

## 2. Data Collection and Generation

The ProactiveAgent system relies on high-quality data for training both the Reward Model and the Proactive Agent.

### 2.1 Data Collection Infrastructure

```mermaid
flowchart LR
    subgraph "Data Collection"
        AW["Activity Watcher"] --> |"User Activity Data"| ES["Environment Sensing"]
        KB["Keyboard Events"] --> ES
        MS["Mouse Events"] --> ES
        FS["File System Events"] --> ES
    end
    
    ES --> |"Raw Environmental Data"| AP["Annotation Platform"]
    AP --> |"Annotated Data"| TD["Training Data"]
    AP --> |"Benchmark Data"| PB["ProactiveBench"]
```

The system uses Activity Watcher to collect user activities across different scenarios, including keyboard events, mouse events, and file system events. This data is processed by the Environment Sensing component and sent to an Annotation Platform for human annotation.

Sources: [README.md:64-65]()

### 2.2 Dataset Composition

The ProactiveAgent dataset currently covers three main scenarios:

| Scenario | Instances | Events | Description |
|----------|-----------|--------|-------------|
| Coding   | 46        | 2275   | Programming tasks and development activities |
| Writing  | 46        | 2354   | Document writing and text editing tasks |
| Daily Life | 44      | 2161   | General computer usage scenarios |
| **Total**  | **136** | **6790** | |

Each scenario contains various user activity traces that are used to train the Proactive Agent to recognize patterns and offer timely assistance.

Sources: [README.md:58-61]()

## 3. Training Methodology

### 3.1 Reward Model Training

The Reward Model is trained to evaluate whether the Proactive Agent's suggestions are appropriate in a given context. It serves as an automated evaluator that determines if a proposed action should be presented to the user.

```mermaid
flowchart LR
    subgraph "Reward Model Training Pipeline"
        AP["Annotation Platform"] --> |"Labeled Examples"| TD["Training Data"]
        TD --> |"Input Context"| RM["Reward Model Training"]
        TD --> |"Ground Truth Labels"| RM
        RM --> |"Trained Model"| RME["Reward Model Evaluator"]
        PB["ProactiveBench"] --> |"Test Cases"| RME
        RME --> |"Performance Metrics"| EVAL["Evaluation Results"]
    end
```

The Reward Model is trained on annotated data that includes both positive examples (contexts where assistance is appropriate) and negative examples (contexts where assistance would be intrusive). The model learns to distinguish between these cases based on the environmental context and user activity patterns.

Sources: [README.md:124-147]()

### 3.2 Proactive Agent Training

The Proactive Agent is trained to generate contextually appropriate suggestions based on user activity and environmental context.

```mermaid
flowchart LR
    subgraph "Proactive Agent Training Pipeline"
        GYM["Environment Gym"] --> |"Simulated Environments"| PAT["Proactive Agent Training"]
        TRD["Training Data"] --> |"User Activity Patterns"| GYM
        TRD --> |"Ground Truth Actions"| PAT
        RM["Reward Model"] --> |"Feedback"| PAT
        PAT --> |"Trained Agent"| PA["Proactive Agent"]
    end
```

The Environment Gym creates simulated user environments based on the training data. The Proactive Agent is trained within these environments, receiving feedback from the Reward Model to improve its ability to generate helpful suggestions.

Sources: [README.md:63]()

## 4. Evaluation Framework

### 4.1 ProactiveBench

ProactiveBench is the benchmark dataset used to evaluate both the Reward Model and the Proactive Agent. It contains 227 test events across coding, writing, and daily life scenarios.

To evaluate a model using ProactiveBench, you need to:

1. Run the script `eval/script.py` to generate model responses
2. Run the reward model evaluation script to judge the responses
3. Calculate final metrics

```
python eval/script.py
sh eval/judge_result.sh
sh calculate.sh
```

Sources: [eval/README_ja.md:5-11]() [eval/README_ja.md:27-50]()

### 4.2 Reward Model Evaluation

The Reward Model is evaluated on its ability to match human judgments about when assistance is appropriate. The evaluation uses four key metrics:

1. **Missed-Needed (MN)**: Cases where the user needs help but the agent does not provide it
2. **Non-Response (NR)**: Cases where the user does not need help and the agent correctly provides no help
3. **Correct-Detection (CD)**: Cases where the user needs help and the agent correctly provides it
4. **False-Alarm (FA)**: Cases where the user does not need help but the agent incorrectly provides it

Evaluation can be performed using the reward model scoring script:

```
python eval/reward_model_scoring.py
```

Sources: [README.md:128-134]() [eval/README_ja.md:13-24]()

### 4.3 Proactive Agent Evaluation

The Proactive Agent is evaluated based on its ability to make appropriate suggestions in context. The evaluation uses these metrics:

1. **True Positive (TP)**: Cases where the agent correctly predicts a task that the reward model accepts
2. **False Positive (FP)**: Cases where the agent predicts a task that the reward model rejects
3. **True Negative (TN)**: Cases where the agent correctly refrains from predicting a task
4. **False Negative (FN)**: Cases where the agent fails to predict a task that would have been accepted

Sources: [README.md:152-156]()

## 5. Performance Metrics and Results

### 5.1 Reward Model Performance

The current performance of the Reward Model compared to other LLMs:

| Model | MN | NR | CD | FA | Accuracy | Precision | Recall | F1 |
|-------|----|----|----|----|----------|-----------|--------|---|
| GPT-4o | 0.0333 | 1.0000 | 1.0000 | 0.0000 | 0.5083 | 0.5042 | 1.0000 | 0.6704 |
| GPT-4o-mini | 0.5667 | 0.5667 | 0.8667 | 0.3333 | 0.5833 | 0.5658 | 0.7167 | 0.6324 |
| LLaMa 3.1 8b | 0.8000 | 0.3000 | 0.9667 | 0.1333 | 0.5500 | 0.5429 | 0.6333 | 0.5846 |
| LLaMa 3.1 70b | 0.3333 | 0.8333 | 1.0000 | 0.0667 | 0.5583 | 0.5340 | 0.9167 | 0.6748 |
| ProactiveAgent RM | 0.8000 | 0.8667 | 1.0000 | 1.0000 | **0.9167** | **0.9032** | **0.9333** | **0.9180** |

The ProactiveAgent Reward Model achieves the best performance across all metrics, with an F1 score of 0.918 on the test set.

Sources: [README.md:137-147]()

### 5.2 Proactive Agent Performance

Performance of various models as Proactive Agents:

| Model | Recall | Precision | Accuracy | False-Alarm | F1-Score |
|-------|--------|-----------|----------|-------------|----------|
| GPT-4o-mini | 100.00% | 35.28% | 36.12% | 64.73% | 52.15% |
| GPT-4o | 98.11% | 48.15% | 49.78% | 51.85% | 64.60% |
| Claude-3.5-Sonnet | 97.89% | 45.37% | 49.78% | 54.63% | 62.00% |
| LLaMA-3.1-8B | 98.86% | 38.16% | 39.06% | 61.84% | 55.06% |
| LLaMA-3.1-8B-Proactive | 99.06% | 49.76% | 52.86% | 50.24% | 66.25% |
| Qwen2-7B | 98.02% | 44.00% | 43.61% | 56.00% | 60.74% |
| Qwen2-7B-Proactive | 100.00% | 49.78% | 50.66% | 50.22% | 66.47% |

Fine-tuned models (those with "-Proactive" suffix) show significant improvements in precision, accuracy, and F1 scores compared to their base versions.

Sources: [README.md:160-169]()

## 6. Training and Evaluation Workflow

To fully train and evaluate a Proactive Agent, follow this workflow:

```mermaid
sequenceDiagram
    participant DC as "Data Collection"
    participant AP as "Annotation Platform"
    participant RM as "Reward Model Training"
    participant GYM as "Environment Gym"
    participant PA as "Proactive Agent Training"
    participant EVAL as "Evaluation"
    
    DC->>AP: Collect raw environment data
    AP->>RM: Generate annotated training data
    AP->>EVAL: Create ProactiveBench test set
    
    RM->>RM: Train reward model
    AP->>GYM: Configure simulation environments
    GYM->>PA: Simulate user activities
    RM->>PA: Provide feedback during training
    PA->>PA: Train proactive agent
    
    RM->>EVAL: Evaluate reward model metrics
    PA->>EVAL: Generate agent responses to test cases
    RM->>EVAL: Judge agent responses
    EVAL->>EVAL: Calculate performance metrics
```

This workflow shows the complete lifecycle from data collection to performance evaluation, highlighting the interdependencies between the Reward Model and Proactive Agent training processes.

Sources: [README.md:31-47]() [eval/README_ja.md:27-50]()

## 7. Model Release

The trained models for both the Proactive Agent and Reward Model are available for download from Hugging Face:

https://huggingface.co/YancyLee/ProactiveAgent/tree/main

Sources: [README.md:23]() [README.md:15-16]()

---

