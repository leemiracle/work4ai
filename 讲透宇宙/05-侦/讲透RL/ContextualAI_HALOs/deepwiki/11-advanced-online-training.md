<!-- source: DeepWiki mcp.deepwiki.com · repo ContextualAI/HALOs · page 11 Advanced Online Training · fetched 2026-11-13 -->

# Advanced Online Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/launch_online_dpo_interactive.sh](scripts/launch_online_dpo_interactive.sh)

</details>



This document describes how to implement advanced online training workflows in the HALOs framework. Online training refers to the iterative process of model alignment where models generate outputs, receive feedback (either from humans or automated systems), and then are further aligned based on that feedback in a continuous feedback loop.

## Purpose and Scope

The HALOs framework supports implementation of online training workflows that enable:

1. Training an initial model using a preference optimization method
2. Generating samples from that model
3. Evaluating or labeling those samples with a reward model
4. Creating a new dataset from those labeled samples
5. Training an improved model on the new dataset
6. Repeating the process to continuously enhance model alignment

This document focuses specifically on the implementation of these feedback loops. For information about specific training algorithms, see [Paired Preference Trainers](#3.2) and [Unpaired Preference Trainers](#3.3).

Sources: [README.md:115-121](), [scripts/launch_online_dpo_interactive.sh:1-116]()

## Online Training Workflow

The online training approach creates a continuous improvement cycle that allows models to learn from their own outputs and improve iteratively.

### Online Training Cycle

```mermaid
flowchart TD
    A["Initial Model Training"]
    B["Sample Generation"]
    C["Feedback/Labeling"]
    D["New Dataset Creation"]
    E["Model Refinement"]
    
    A -->|"Trained Model"| B
    B -->|"Model Outputs"| C
    C -->|"Labeled Outputs"| D
    D -->|"Preference Dataset"| E
    E -->|"Improved Model"| B
    
    subgraph "Code Components"
        A <-->|"launch.py"| training["Trainer Classes"]
        B <-->|"train.sample.py"| sampling["Sample Generation"]
        C <-->|"label.py"| labeling["Labeling Process"]
        D <-->|"JSON Dataset"| dataset["Data Storage"]
    end
```

Sources: [README.md:115-121](), [scripts/launch_online_dpo_interactive.sh:60-110]()

## Implementation Components

To implement an online training workflow, you need the following components:

1. **Initial Model Training**: A base model trained with SFT or a preference-based method
2. **Reward Model**: A model that can evaluate generated samples
3. **Sample Generation System**: Functionality to generate outputs from the model
4. **Labeling Mechanism**: System to evaluate or label the generated samples
5. **Dataset Creation**: Process to convert labeled samples into a training dataset
6. **Iterative Training**: Method to train improved models using the new datasets

### Component Relationships

```mermaid
classDiagram
    class "launch.py" {
        +main()
        +configure_training()
    }
    
    class "train.sample.py" {
        +generate_samples()
        +save_samples()
    }
    
    class "label.py" {
        +label_samples()
        +create_dataset()
    }
    
    class "JSON Dataset" {
        +prompts
        +chosen_responses
        +rejected_responses
    }
    
    class "BasicTrainer" {
        +train()
        +eval()
        +save()
    }
    
    class "PairedPreferenceTrainer" {
        +loss()
        +get_batch_metrics()
    }
    
    "launch.py" --> "BasicTrainer": instantiates
    "BasicTrainer" <|-- "PairedPreferenceTrainer": extends
    "train.sample.py" --> "JSON Dataset": produces
    "label.py" --> "JSON Dataset": produces
    "JSON Dataset" --> "launch.py": consumed by
```

Sources: [README.md:7-11](), [README.md:115-121](), [scripts/launch_online_dpo_interactive.sh:60-110]()

## Example Online Training Workflow

Below is a detailed description of an example online training workflow using DPO, as implemented in the HALOs framework. This example demonstrates a three-round iterative improvement process.

### Workflow Steps

1. **Train a reward model** to evaluate generated outputs
2. **Train an initial model (R1)** using DPO on a base dataset
3. **Generate samples** from the R1 model
4. **Label the samples** using the reward model
5. **Create a new dataset** from the labeled samples
6. **Train an improved model (R2)** using the new dataset
7. **Generate samples** from the R2 model
8. **Label these new samples** using the reward model
9. **Create another dataset** for potential further training
10. **Evaluate the improved model** on benchmark tasks

### Implementation Detail

The following table outlines the specific commands and their purposes in the online training workflow:

| Step | Command | Purpose |
|------|---------|---------|
| 1 | `accelerate launch launch.py loss=bradley-terry...` | Train a reward model using Bradley-Terry preference training |
| 2 | `accelerate launch launch.py loss=dpo...` | Train initial policy model (R1) using DPO |
| 3 | `python -m train.sample $R1_CKPT...` | Generate samples from R1 model |
| 4 | `accelerate launch label.py $REWARD_CKPT...` | Label generated samples using the reward model |
| 5 | Output to `R2_data.json` | Create dataset from labeled samples |
| 6 | `accelerate launch launch.py loss=dpo... datasets=[R2_data.json]` | Train R2 model using the new dataset |
| 7 | `python -m train.sample $R2_CKPT...` | Generate samples from improved R2 model |
| 8 | `accelerate launch label.py $REWARD_CKPT...` | Label R2 samples using the reward model |
| 9 | Output to `R3_data.json` | Create another dataset for further training |
| 10 | `lm_eval --model hf...` | Evaluate the R2 model on benchmark tasks |

Sources: [scripts/launch_online_dpo_interactive.sh:60-115]()

## Detailed Workflow Diagram

```mermaid
sequenceDiagram
    participant RM as "Reward Model"
    participant R1 as "Policy Model (R1)"
    participant R2 as "Improved Model (R2)"
    participant DS as "Datasets"
    participant Eval as "Evaluation"
    
    Note over RM: Train Reward Model
    Note over R1: Train Initial Policy Model (R1)
    
    R1->>DS: Generate Samples
    DS->>RM: Process Samples
    RM->>DS: Label Samples
    DS->>R2: Create R2_data.json
    
    Note over R2: Train Improved Model (R2)
    
    R2->>DS: Generate New Samples
    DS->>RM: Process New Samples
    RM->>DS: Label New Samples
    DS->>DS: Create R3_data.json
    
    R2->>Eval: Evaluate on Benchmarks
```

Sources: [scripts/launch_online_dpo_interactive.sh:60-115]()

## Implementation Example

Below is an analysis of the script that implements the online training workflow:

### Script Structure

The script [scripts/launch_online_dpo_interactive.sh]() performs the following key functions:

1. **Environment Setup** (lines 7-41): Defines helper functions to find free ports and initialize the environment
2. **Model Path Setup** (lines 49-53): Sets paths for different model checkpoints
3. **Reward Model Training** (lines 55-66): Trains a reward model using Bradley-Terry loss
4. **Initial Policy Training** (lines 68-79): Trains R1 policy model using DPO
5. **Sample Generation** (line 81): Generates samples from R1 model
6. **Sample Labeling** (lines 83-88): Labels samples using the reward model
7. **Improved Model Training** (lines 90-101): Trains R2 model on the labeled data
8. **Second Sample Generation** (line 103): Generates samples from R2 model
9. **Second Sample Labeling** (lines 105-110): Labels new samples using the reward model
10. **Model Evaluation** (lines 112-115): Evaluates the improved model on benchmarks

### Key Configuration Parameters

For each training step, the script configures:
- Loss function type (e.g., `bradley-terry`, `dpo`)
- Learning rate (`$LR`)
- Beta parameter (`$BETA`): Controls the balance between preference optimization and reference model
- Batch size and gradient accumulation
- Number of examples for training (`n_examples`)

Sources: [scripts/launch_online_dpo_interactive.sh:1-116]()

## Best Practices for Online Training

When implementing online training workflows, consider the following best practices:

1. **Reward Model Quality**: The quality of your reward model significantly impacts the effectiveness of the entire workflow
2. **Dataset Diversity**: Ensure that the generated samples cover a wide range of scenarios
3. **Checkpoint Management**: Keep track of all model checkpoints to enable comparison between iterations
4. **Evaluation**: Consistently evaluate models on the same benchmarks to measure improvement
5. **Parameter Tuning**: The beta parameter in preference optimization methods significantly affects training outcomes

### Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Degraded performance after iterations | Overfitting to reward model | Incorporate diverse feedback sources |
| Mode collapse | Too aggressive preference optimization | Adjust beta parameter to a lower value |
| Slow convergence | Learning rate too low | Gradually increase learning rate |
| Inconsistent improvements | Insufficient training data | Generate more samples in each iteration |
| Resource limitations | Large model sizes | Use LoRA or parameter-efficient fine-tuning |

Sources: [README.md:126-156](), [scripts/launch_online_dpo_interactive.sh:1-116]()

## Advanced Configuration

To customize the online training workflow, you can modify:

1. **Number of Iterations**: Add more rounds of sample generation and training
2. **Sampling Parameters**: Adjust temperature, top_p, or other generation parameters
3. **Training Methods**: Switch between different training algorithms (DPO, KTO, etc.)
4. **Data Filtering**: Implement filtering of generated samples before labeling
5. **Multi-Reward Models**: Use multiple reward models for more robust feedback

### Example Extension: Model Distillation

An advanced extension of the online training workflow could include distillation steps where a smaller model learns from the improved larger model:

```mermaid
flowchart TD
    A["Large Model Training"] -->|"Trained Model"| B["Sample Generation"]
    B -->|"Model Outputs"| C["Labeling"]
    C -->|"Labeled Data"| D["New Dataset"]
    D -->|"Training Data"| E["Smaller Model Training"]
    E -->|"Distilled Model"| F["Deployment"]
```

Sources: [README.md:1-168]()

## Conclusion

Advanced online training provides a powerful framework for iteratively improving model alignment through continuous feedback loops. By generating samples, labeling them, and training on the resulting dataset, models can be progressively aligned to better meet desired objectives.

The HALOs framework provides all the necessary components to implement these workflows, from model training and sample generation to labeling and dataset creation. By following the examples and best practices outlined in this document, you can create effective online training pipelines for your specific use cases.

---

