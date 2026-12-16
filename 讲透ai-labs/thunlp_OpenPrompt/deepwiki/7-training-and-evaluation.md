<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenPrompt · page 7 Training and Evaluation · fetched 2026-11-19 -->

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/cli.py](experiments/cli.py)
- [openprompt/trainer.py](openprompt/trainer.py)

</details>



This document describes the training and evaluation system in OpenPrompt, which manages the complete lifecycle of prompt-based models from initialization through training to final evaluation. The system is built around a flexible Runner architecture that handles different task types (classification, generation) and supports various prompt learning paradigms.

For information about data handling before it reaches the training pipeline, see [Data Handling](#6).

## Runner Architecture

The training and evaluation system in OpenPrompt uses a hierarchical "Runner" architecture that handles all aspects of model training and evaluation.

```mermaid
graph TD
    subgraph "Runner System Hierarchy"
        BaseRunner["BaseRunner"] --> ClassificationRunner["ClassificationRunner"]
        BaseRunner --> GenerationRunner["GenerationRunner"] 
        ClassificationRunner --> LMBFFRunner["LMBFFClassificationRunner"]
        ClassificationRunner --> ProtoVerbRunner["ProtoVerbClassificationRunner"]
    end
```

### Base Runner

The `BaseRunner` class provides the core functionality for:
- Managing training, validation, and test dataloaders
- Configuring optimizers and learning rate schedulers
- Executing training and evaluation loops
- Checkpointing model states
- Logging metrics via TensorBoard

Sources: [openprompt/trainer.py:30-357]()

### Task-Specific Runners

OpenPrompt provides specialized runners for different tasks:

**ClassificationRunner**
- Handles classification-specific loss functions (cross-entropy, NLL)
- Processes classification metrics (accuracy, F1, etc.)
- Manages label handling for classification tasks

**GenerationRunner**
- Manages generation-specific inference processes
- Supports text generation metrics (BLEU, ROUGE, etc.)
- Handles sequence generation parameters

Sources: [openprompt/trainer.py:359-466](), [openprompt/trainer.py:468-520]()

### Specialized Runners

OpenPrompt also includes specialized runners for advanced techniques:

- **LMBFFClassificationRunner**: Implements the Language Model for Better Few-shot Finetuning approach with automatic template and verbalizer generation
- **ProtoVerbClassificationRunner**: Implements the Prototypical Verbalizer approach for few-shot learning

## Training Flow

The complete training process in OpenPrompt follows this structured flow:

```mermaid
flowchart TD
    subgraph "Training Flow"
        Configure["1. Configure Optimizers"] --> Initialize["2. Prompt Initialize"]
        Initialize --> TrainEpoch["3. Training Epoch"]
        TrainEpoch --> ValidEpoch["4. Validation Epoch"]
        ValidEpoch --> |"Better score"| SaveBest["5a. Save Best Checkpoint"]
        ValidEpoch --> SaveLast["5b. Save Last Checkpoint"]
        SaveBest --> NextEpoch["6. Check Stop Criterion"]
        SaveLast --> NextEpoch
        NextEpoch --> |"Continue"| TrainEpoch
        NextEpoch --> |"Finished"| TestEpoch["7. Test Best Model"]
    end
```

Sources: [openprompt/trainer.py:323-356]()

### Optimizer Configuration

A key feature of OpenPrompt's training system is its ability to use different optimizers for different components of the model:

```mermaid
flowchart LR
    subgraph "Component-Specific Optimization"
        OptConfig["Optimizer Configuration"] --> PLMOpt["PLM Optimizer"]
        OptConfig --> TemplateOpt["Template Optimizer"]
        OptConfig --> VerbalizerOpt["Verbalizer Optimizer"]
        
        PLMOpt --> AdamW["AdamW + Scheduler"]
        TemplateOpt --> |"Based on template type"| TemplateOptimizers["AdamW/Adafactor/Custom"]
        VerbalizerOpt --> |"Based on verbalizer type"| VerbalizerOptimizers["AdamW/Custom"]
    end
```

The system distinguishes between:
- PLM parameters - typically using AdamW with linear warmup
- Template parameters - with optimization strategies based on template type
- Verbalizer parameters - for learnable verbalizers

Sources: [openprompt/trainer.py:105-197]()

### Training Loop Execution

The training loop processes each batch with support for:

```mermaid
flowchart TD
    subgraph "Training Loop"
        Batch["Batch from DataLoader"] --> Forward["Forward Pass"]
        Forward --> Loss["Loss Computation"]
        Loss --> Backward["Backward Pass"]
        Backward --> |"Optional"| GradientClip["Gradient Clipping"]
        GradientClip --> |"Every N steps"| Optimize["Optimizer Step"]
        Optimize --> LRSchedule["Learning Rate Schedule"]
        LRSchedule --> NextBatch["Next Batch"]
    end
```

The training loop includes features like:
- Gradient accumulation for effective larger batch sizes
- Gradient clipping to prevent exploding gradients
- Per-component optimization with different optimizers
- Logging of training metrics

Sources: [openprompt/trainer.py:279-317]()

### Checkpointing System

OpenPrompt's comprehensive checkpointing system saves:

| Component | What's Saved |
|-----------|-------------|
| Model | Complete state dictionary |
| Optimizers | States for all optimizers |
| Schedulers | States for all schedulers |
| Training State | Current epoch, step, best score |
| Validation Metrics | Performance on validation set |

This enables:
- Resuming training from interruptions
- Model selection based on validation metrics
- Test-time deployment of best models

Sources: [openprompt/trainer.py:199-253]()

## Evaluation Process

The evaluation process assesses model performance on validation and test datasets:

```mermaid
flowchart LR
    subgraph "Evaluation Process"
        InferenceStep["Inference Step"] --> |"Batch by batch"| CollectOutputs["Collect Outputs"]
        CollectOutputs --> SaveResults["Save Results"]
        SaveResults --> CalculateMetrics["Calculate Metrics"]
        CalculateMetrics --> LogMetrics["Log Metrics"]
    end
```

### Task-Specific Evaluation

Evaluation differs based on the task type:

**Classification Task Evaluation**
- Extracts logits from model outputs
- Converts logits to predicted labels
- Compares predictions with ground truth
- Calculates metrics like accuracy, F1, etc.

**Generation Task Evaluation**
- Generates text sequences from inputs
- Compares generated text with target text
- Calculates metrics like BLEU, ROUGE, etc.

Sources: [openprompt/trainer.py:263-277](), [openprompt/trainer.py:403-425](), [openprompt/trainer.py:495-516]()

## Learning Settings

OpenPrompt supports different learning paradigms:

```mermaid
flowchart TD
    subgraph "Learning Settings"
        CLI["CLI Entry Point"] --> Config["Configuration"]
        Config --> Settings["Learning Setting"]
        Settings --> FullShot["Full-Shot Learning"]
        Settings --> FewShot["Few-Shot Learning"]
        Settings --> ZeroShot["Zero-Shot Learning"]
        
        FewShot --> |"Uses"| Sampler["FewShotSampler"]
        Sampler --> |"Creates"| SampledDatasets["Sampled Datasets"]
        
        FullShot --> Runner["Runner System"]
        SampledDatasets --> Runner
        ZeroShot --> |"Test Only"| Runner
    end
```

- **Full-shot learning**: Uses the entire training dataset
- **Few-shot learning**: Uses a small sample of examples per class
- **Zero-shot learning**: No training data, direct inference

The system handles all these scenarios through the configuration system and appropriate runner selection.

Sources: [experiments/cli.py:57-118]()

## Command-Line Interface Integration

OpenPrompt provides a convenient CLI for running experiments:

```mermaid
flowchart TD
    subgraph "CLI Integration"
        CLI["cli.py"] --> |"Parse Arguments"| Config["Load Configuration"]
        Config --> |"Select"| LearningSettings["Learning Settings"]
        LearningSettings --> BuildTrainer["Build Trainer"]
        
        BuildTrainer --> LoadPLM["Load PLM"]
        BuildTrainer --> LoadTemplate["Load Template"]
        BuildTrainer --> LoadVerbalizer["Load Verbalizer"]
        BuildTrainer --> BuildDataloaders["Build Dataloaders"]
        
        LoadPLM --> CreateModel["Create PromptModel"]
        LoadTemplate --> CreateModel
        LoadVerbalizer --> CreateModel
        
        CreateModel --> SelectRunner["Select Runner Class"]
        BuildDataloaders --> SelectRunner
        
        SelectRunner --> Run["runner.run()"]
    end
```

The CLI handles the full experiment lifecycle, from configuration to results reporting.

Sources: [experiments/cli.py:120-193]()

## Practical Usage Examples

### Training a Classification Model

To train a classification model using OpenPrompt:

1. Define your configuration in a YAML file
2. Run the CLI with your configuration:
   ```bash
   python experiments/cli.py --config_yaml configs/classification_config.yaml
   ```

### Resuming Training

To resume training from a checkpoint:

```bash
python experiments/cli.py --config_yaml configs/classification_config.yaml --resume path/to/experiment
```

### Evaluation Only

To evaluate a trained model without training:

```bash
python experiments/cli.py --config_yaml configs/classification_config.yaml --test path/to/experiment
```

Sources: [experiments/cli.py:42-195]()

---

