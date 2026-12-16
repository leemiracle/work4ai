<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/distilling-step-by-step · page 3 Core Methodology · fetched 2026-11-24 -->

# Core Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model_utils.py](model_utils.py)

</details>



This document explains the step-by-step distillation approach that forms the foundation of the Distilling Step-by-Step system. It covers the multi-task learning architecture, loss computation mechanism, and how this methodology differs from standard finetuning and distillation approaches. For implementation details of specific training modes, see [Usage Guide](#5). For system components and execution flow, see [System Architecture](#4).

## Fundamental Concept

The Distilling Step-by-Step methodology introduces a novel approach to model training that simultaneously teaches models to generate both final predictions and intermediate reasoning steps (rationales). Unlike standard distillation which only transfers final outputs from teacher to student models, this approach captures and transfers the reasoning process itself.

### Training Paradigm Comparison

| Approach | Input Processing | Output Generation | Knowledge Transfer |
|----------|------------------|-------------------|-------------------|
| Standard Finetuning | Single task prefix | Final answer only | Ground truth labels |
| Standard Distillation | Single task prefix | Final answer only | LLM predictions |
| Step-by-Step Distillation | Dual task prefixes | Answer + rationale | LLM predictions + reasoning |

The system operates through two distinct task prefixes that transform the same input into different learning objectives:

**Multi-Task Training Architecture**

```mermaid
graph TB
    subgraph InputProcessing["Input Processing"]
        RawInput["Raw Input"] --> TaskPrefixDataCollator
        TaskPrefixDataCollator --> PredictTask["predict: + input"]
        TaskPrefixDataCollator --> ExplainTask["explain: + input"]
    end
    
    subgraph ModelArchitecture["T5 Model Architecture"]
        PredictTask --> T5Model["T5 Encoder-Decoder"]
        ExplainTask --> T5Model
        T5Model --> PredictionHead["Prediction Output"]
        T5Model --> RationaleHead["Rationale Output"]
    end
    
    subgraph LossComputation["Loss Computation"]
        PredictionHead --> PredLoss["pred_outputs.loss"]
        RationaleHead --> ExplLoss["expl_outputs.loss"] 
        PredLoss --> WeightedLoss["α × pred_loss + (1-α) × expl_loss"]
        ExplLoss --> WeightedLoss
        AlphaParameter["alpha parameter"] --> WeightedLoss
    end
    
    subgraph TrainingComponents["Implementation Components"]
        TaskPrefixTrainer --> ComputeLoss["compute_loss()"]
        ComputeLoss --> WeightedLoss
    end
```

*Sources: [README.md:25-26](), [model_utils.py:42-55]()*

## Multi-Task Architecture Implementation

The core methodology is implemented through specialized components that handle the dual-task nature of step-by-step distillation:

### TaskPrefixDataCollator

The `TaskPrefixDataCollator` class extends HuggingFace's `DataCollatorForSeq2Seq` to prepare data for multi-task training. It splits each training example into two separate tasks:

```mermaid
graph LR
    subgraph DataSeparation["Data Separation Process"]
        Features["Input Features"] --> DataFrame["pd.DataFrame(features)"]
        DataFrame --> PredFeatures["pred_features"]
        DataFrame --> ExplFeatures["expl_features"]
    end
    
    subgraph FeatureMapping["Feature Mapping"]
        PredFeatures --> PredCols["input_ids, attention_mask, labels"]
        ExplFeatures --> ExplCols["expl_input_ids, expl_attention_mask, aux_labels"]
        ExplCols --> RenamedCols["→ input_ids, attention_mask, labels"]
    end
    
    subgraph OutputFormat["Output Structure"]
        PredCols --> PredBatch["pred: batch"]
        RenamedCols --> ExplBatch["expl: batch"]
        PredBatch --> FinalOutput["{'pred': pred_features, 'expl': expl_features}"]
        ExplBatch --> FinalOutput
    end
```

*Sources: [model_utils.py:26-39]()*

### TaskPrefixTrainer

The `TaskPrefixTrainer` extends HuggingFace's `Seq2SeqTrainer` to implement weighted multi-task learning:

**Loss Computation Mechanism**

```mermaid
flowchart TD
    subgraph ModelForward["Forward Pass"]
        Inputs["inputs"] --> PredInputs["inputs['pred']"]
        Inputs --> ExplInputs["inputs['expl']"]
        PredInputs --> ModelPred["model(**inputs['pred'])"]
        ExplInputs --> ModelExpl["model(**inputs['expl'])"]
    end
    
    subgraph LossCalculation["Loss Calculation"]
        ModelPred --> PredOutputs["pred_outputs.loss"]
        ModelExpl --> ExplOutputs["expl_outputs.loss"]
        PredOutputs --> WeightedSum["self.alpha * pred_outputs.loss"]
        ExplOutputs --> WeightedSum2["(1. - self.alpha) * expl_outputs.loss"]
        WeightedSum --> FinalLoss["Combined Loss"]
        WeightedSum2 --> FinalLoss
    end
    
    subgraph Parameters["Training Parameters"]
        Alpha["self.alpha"] --> WeightedSum
        Alpha --> WeightedSum2
        OutputRationale["self.output_rationale"] --> PredictionStep["prediction_step()"]
    end
```

*Sources: [model_utils.py:42-56]()*

## Loss Function Mathematics

The step-by-step distillation methodology uses a weighted combination of two loss functions:

```
Total Loss = α × L_prediction + (1 - α) × L_rationale
```

Where:
- **α (alpha)**: Task weight parameter controlling the balance between prediction and rationale learning
- **L_prediction**: Cross-entropy loss for final answer prediction
- **L_rationale**: Cross-entropy loss for rationale generation

### Alpha Parameter Configuration

| Alpha Value | Training Focus | Use Case |
|-------------|----------------|----------|
| α = 1.0 | Pure prediction | Standard finetuning equivalent |
| α = 0.5 | Balanced multi-task | Recommended for step-by-step distillation |
| α = 0.0 | Pure rationale | Reasoning-focused training |

The recommended value of `α = 0.5` provides equal weighting to both tasks, allowing the model to learn comprehensive reasoning while maintaining prediction accuracy.

*Sources: [README.md:25-26](), [model_utils.py:53]()*

## Training Mode Comparison

The system supports three distinct training paradigms through the `model_type` parameter:

**Training Mode Decision Tree**

```mermaid
graph TD
    ModelType{"model_type parameter"} 
    ModelType --> Standard["standard"]
    ModelType --> TaskPrefix["task_prefix"]
    
    Standard --> LabelType{"label_type parameter"}
    LabelType --> GT["gt: Standard Finetuning"]
    LabelType --> LLM["llm: Standard Distillation"]
    
    TaskPrefix --> StepByStep["Step-by-Step Distillation"]
    StepByStep --> DualTask["Dual task training"]
    DualTask --> PredictionTask["Prediction: final answers"]
    DualTask --> RationaleTask["Rationale: reasoning steps"]
    
    GT --> Seq2SeqTrainer["Uses: Seq2SeqTrainer"]
    LLM --> Seq2SeqTrainer
    PredictionTask --> TaskPrefixTrainer["Uses: TaskPrefixTrainer"]
    RationaleTask --> TaskPrefixTrainer
```

*Sources: [README.md:33-35](), [model_utils.py:42]()*

### Key Differences

**Standard Approaches:**
- Train on single task (prediction only)
- Use standard HuggingFace `Seq2SeqTrainer`
- Generate final answers without explicit reasoning

**Step-by-Step Distillation:**
- Train on dual tasks simultaneously  
- Use custom `TaskPrefixTrainer` with weighted loss
- Generate both answers and reasoning rationales
- Enables smaller models to achieve better performance

## Prediction and Evaluation

During inference, the `TaskPrefixTrainer` handles prediction for both tasks through the `prediction_step` method:

**Prediction Process Flow**

```mermaid
sequenceDiagram
    participant Trainer as TaskPrefixTrainer
    participant Model as T5Model
    participant PredTask as Prediction Task
    participant ExplTask as Explanation Task
    
    Trainer->>Model: inputs['pred']
    Model->>PredTask: Forward pass
    PredTask->>Trainer: pred_outputs
    
    alt output_rationale enabled
        Trainer->>Model: inputs['expl'] 
        Model->>ExplTask: Forward pass
        ExplTask->>Trainer: expl_outputs
    else output_rationale disabled
        Trainer->>Trainer: expl_outputs = pred_outputs (placeholder)
    end
    
    Trainer->>Trainer: Combine losses: α × pred_loss + (1-α) × expl_loss
    Trainer->>Trainer: Return [pred_outputs, expl_outputs]
```

*Sources: [model_utils.py:58-78]()*

This architecture enables the system to generate both task-specific outputs while maintaining a unified training framework that can scale to different model sizes and datasets.

---

