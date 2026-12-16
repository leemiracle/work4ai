<!-- source: DeepWiki mcp.deepwiki.com · repo Open-Reasoner-Zero/Open-Reasoner-Zero · page 4 Evaluation · fetched 2026-11-13 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ORZ_paper.pdf](ORZ_paper.pdf)
- [README.md](README.md)

</details>



This document provides a technical overview of Open-Reasoner-Zero's evaluation methodology, benchmarks, and system architecture. The evaluation system is designed to assess the mathematical reasoning capabilities of policy models at various stages of training and post-training. For detailed instructions on running evaluations, see [Running Evaluations](#4.2).

## Evaluation Overview

The Open-Reasoner-Zero evaluation system measures model performance on mathematical reasoning tasks using standardized benchmark datasets. Evaluation occurs both during training (to monitor progress) and after training (to assess final model quality).

```mermaid
flowchart LR
    A["Policy Model"] --> B["Evaluation Engine"]
    C["Evaluation Datasets"] --> B
    B --> D["Performance Metrics"]
    D --> E["Training Pipeline Feedback"]
    D --> F["Final Model Assessment"]
    
    subgraph "Benchmark Datasets"
        G["Math500"]
        H["AIME2024"]
        I["GPQA Diamond"]
    end
    
    C --- G
    C --- H
    C --- I
```

Sources: [README.md:43-47]()

## Evaluation Methodology

Open-Reasoner-Zero employs a standardized evaluation approach across all model sizes (0.5B, 1.5B, 7B, and 32B). Performance is measured by generating multiple responses for each problem and calculating the accuracy rate.

### Key Metrics

- **Accuracy**: Percentage of correctly solved problems
- **Response sampling**: 16 responses per problem for reliable assessment
- **Training progress tracking**: Regular evaluation during training to create performance curves

```mermaid
sequenceDiagram
    participant PM as "Policy Model"
    participant EE as "Evaluation Engine"
    participant ED as "Evaluation Dataset"
    participant M as "Metrics Calculator"
    
    PM->>EE: Model checkpoint
    ED->>EE: Test problems
    EE->>EE: Generate 16 responses per problem
    EE->>M: Responses
    M->>M: Calculate accuracy
    M->>PM: Performance feedback
```

Sources: [README.md:45-47]()

## Benchmark Datasets

Open-Reasoner-Zero uses three primary benchmark datasets to evaluate mathematical reasoning capabilities:

| Dataset | Description | Difficulty | Focus Areas |
|---------|-------------|------------|-------------|
| Math500 | 500 mathematical problems covering diverse areas | Medium-High | Algebra, Calculus, Probability |
| AIME2024 | American Invitational Mathematics Examination questions | Very High | Advanced competition mathematics |
| GPQA Diamond | Most challenging subset of GPQA | Extremely High | Graduate-level physics and mathematics |

The evaluation datasets are carefully selected to provide a comprehensive assessment of mathematical reasoning abilities across different difficulty levels.

```mermaid
graph TD
    subgraph "Benchmark Hierarchy"
        A["Mathematical Reasoning Assessment"]
        A --> B["Math500<br>(Medium-High Difficulty)"]
        A --> C["AIME2024<br>(Very High Difficulty)"]
        A --> D["GPQA Diamond<br>(Extremely High Difficulty)"]
    end
```

Sources: [README.md:43-47](), [README.md:66]()

## Evaluation System Architecture

The evaluation system integrates with the broader Open-Reasoner-Zero architecture, particularly the training pipeline. Evaluation results drive the training process by providing feedback on model performance.

```mermaid
flowchart TD
    subgraph "Open-Reasoner-Zero Evaluation System"
        A["Policy Model<br>Checkpoint"] --> B["vLLM Inference Engine"]
        C["Evaluation Datasets"] --> D["Data Loader"]
        D --> E["Test Problem Generator"]
        E --> B
        B --> F["Response Generator<br>(16 responses/problem)"]
        F --> G["Accuracy Calculator"]
        G --> H["Performance Metrics"]
        H --> I["Training Feedback Loop"]
        H --> J["Model Comparison"]
    end
    
    subgraph "Integration Points"
        K["PPO Training Pipeline"]
        L["Model Selection"]
        M["Checkpoint Management"]
    end
    
    I --- K
    J --- L
    H --- M
```

Sources: [README.md:45-47](), [README.md:43-47]()

## Performance Results

The evaluation system has demonstrated the impressive mathematical reasoning capabilities of Open-Reasoner-Zero models across different sizes.

### Key Findings

- ORZ-32B achieves superior performance on AIME2024, MATH500, and GPQA Diamond compared to equivalent models
- Performance scales with model size, with larger models consistently outperforming smaller ones
- Hard data mining through an "annealing" stage improves AIME2024 performance from ~41% to ~48%

```mermaid
gantt
    title "Relative Performance Scale (Conceptual)"
    dateFormat X
    axisFormat %s
    
    section "Math500"
        ORZ-0.5B  : 0, 25
        ORZ-1.5B  : 0, 40
        ORZ-7B    : 0, 60
        ORZ-32B   : 0, 75
    
    section "AIME2024"
        ORZ-0.5B  : 0, 10
        ORZ-1.5B  : 0, 20
        ORZ-7B    : 0, 35
        ORZ-32B   : 0, 48
    
    section "GPQA Diamond"
        ORZ-0.5B  : 0, 5
        ORZ-1.5B  : 0, 15
        ORZ-7B    : 0, 25
        ORZ-32B   : 0, 40
```

Sources: [README.md:66](), [README.md:45-47]()

## Evaluation Process Flow

The following diagram illustrates the step-by-step process of evaluating Open-Reasoner-Zero models:

```mermaid
flowchart LR
    A["Load Policy Model"] --> B["Load Evaluation Dataset"]
    B --> C["Create vLLM Engine"]
    C --> D["Generate Responses<br>(16 per problem)"]
    D --> E["Calculate Accuracy"]
    E --> F["Record Metrics"]
    F --> G["Update Training<br>(if during training)"]
    
    subgraph "Model Selection"
        H["ORZ-0.5B"]
        I["ORZ-1.5B"]
        J["ORZ-7B"]
        K["ORZ-32B"]
    end
    
    H -.-> A
    I -.-> A
    J -.-> A
    K -.-> A
```

Sources: [README.md:45-47]()

## Evaluation During Training

Open-Reasoner-Zero regularly evaluates models during training to track progress and guide the training process. This continuous evaluation helps identify when models are improving or plateauing.

```mermaid
stateDiagram-v2
    [*] --> "Start Training"
    "Start Training" --> "Train N Steps"
    "Train N Steps" --> "Save Checkpoint"
    "Save Checkpoint" --> "Run Evaluation"
    "Run Evaluation" --> "Record Metrics"
    "Record Metrics" --> "Continue Training?"
    
    "Continue Training?" --> "Train N Steps" : Yes
    "Continue Training?" --> "Final Evaluation" : No
    "Final Evaluation" --> [*]
```

Sources: [README.md:47-50]()

## Relationship to Training Pipeline

The evaluation system is tightly integrated with the PPO training pipeline, providing crucial feedback that guides the reinforcement learning process.

```mermaid
flowchart TD
    subgraph "PPO Training Pipeline"
        A["Data Preparation"] --> B["Rollout Generation"]
        B --> C["Compute Rewards"]
        C --> D["Update Policy"]
        D --> E["Evaluation Checkpoint"]
        E --> F["Continue Training?"]
        F -->|"Yes"| B
        F -->|"No"| G["Final Model"]
    end
    
    subgraph "Evaluation System"
        H["Load Checkpoint"] --> I["Run Benchmarks"]
        I --> J["Calculate Metrics"]
        J --> K["Update Training Records"]
    end
    
    E --> H
    K --> F
```

Sources: [README.md:43-50]()

## Data Mining from Evaluations

Evaluation results not only measure model performance but also inform data selection for further training, particularly for hard data mining:

```mermaid
flowchart LR
    A["First Stage Training"] --> B["Evaluation"]
    B --> C["Identify Hard Problems"]
    C --> D["Create Hard Dataset"]
    D --> E["Second Stage 'Annealing' Training"]
    E --> F["Final Evaluation"]
    
    subgraph "Hard Data Mining Result"
        G["AIME2024: 41% → 48%"]
    end
    
    F --- G
```

Sources: [README.md:66](), [README.md:91-93]()

---

