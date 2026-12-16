<!-- source: DeepWiki mcp.deepwiki.com · repo RLHFlow/RLHF-Reward-Modeling · page 4 Model Training · fetched 2026-12-07 -->

# Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [math-rm/README.md](math-rm/README.md)
- [pair-pm/README.md](pair-pm/README.md)
- [pair-pm/gemma-2b-it.yaml](pair-pm/gemma-2b-it.yaml)
- [pair-pm/llama3-8b-it.yaml](pair-pm/llama3-8b-it.yaml)

</details>



This page provides detailed guidance on training reward models in the RLHF-Reward-Modeling repository. It covers the configuration, execution, and optimization of training processes for various reward modeling approaches. For information about evaluating trained models, see [Model Evaluation](#5).

## Training Overview

The RLHF-Reward-Modeling repository supports training several types of reward models, each with its own configuration and training methodology. Most training processes utilize the Axolotl framework for efficient model training with features like gradient checkpointing, deepspeed integration, and sample packing.

```mermaid
flowchart TD
    subgraph "Training Process"
        Dataset["Preference Dataset"] --> DataPrep["Data Preparation"]
        DataPrep --> DataSplit["Train/Validation Split"]
        DataSplit --> ModelTraining["Model Training"]
        
        Config["YAML Configuration"] --> ModelTraining
        ModelTraining --> SaveModel["Model Checkpoint"]
        SaveModel --> FinalModel["Final Trained Model"]
    end
    
    style ModelTraining stroke-width:2px
```

Sources: [pair-pm/README.md:54-62](), [math-rm/README.md:59-60]()

## Configuration Files

Training configurations are defined in YAML files that specify hyperparameters, dataset paths, and training settings. These configuration files are passed to Axolotl during the training process.

### Key Configuration Parameters

| Parameter | Description | Example Values |
|-----------|-------------|---------------|
| `base_model` | The base model to fine-tune | `google/gemma-2b-it`, `./models/llama3_it_with_padding_token` |
| `datasets` | Dataset specifications including path, conversation format, and type | See example below |
| `learning_rate` | Learning rate for optimizer | `1e-5`, `5e-6` |
| `num_epochs` | Number of training epochs | `1` |
| `gradient_accumulation_steps` | Steps for gradient accumulation | `8`, `16` |
| `micro_batch_size` | Batch size per GPU | `1`, `2` |
| `output_dir` | Directory to save model checkpoints | `./pm_models/gemma-2b-it_bs128_lr1e-5` |
| `sequence_len` | Maximum sequence length | `3072`, `8192` |
| `gradient_checkpointing` | Enable gradient checkpointing to save memory | `true`, `false` |
| `flash_attention` | Use flash attention for efficiency | `true` |
| `deepspeed` | DeepSpeed configuration file path | `deepspeed/zero1.json` |

Example dataset configuration:
```yaml
datasets:
  - path: RLHFlow/pair-preference-dataset-mix1
    conversation: gemma
    type: sharegpt.load_ultrachat
    split: "train"
    train_on_split: "train"
```

Sources: [pair-pm/gemma-2b-it.yaml:1-86](), [pair-pm/llama3-8b-it.yaml:1-96]()

## Training Different Model Types

### Pairwise Preference Model Training

The Pairwise Preference Model directly predicts preferences between pairs of responses. Training uses a specially formatted dataset where inputs include a prompt and two responses (A and B), and the output is the preferred response.

```mermaid
flowchart LR
    subgraph "Pairwise Preference Model Training"
        Input["Input:\nPrompt+ResponseA+ResponseB"]
        --> Tokenizer["Tokenizer.apply_chat_template()"]
        --> TrainingLoop["Training Loop"]
        --> Loss["Loss on preference token"]
        --> Optimizer["Optimizer Update"]

        Config["Config (llama3-8b-it.yaml/\ngemma-2b-it.yaml)"]
        --> TrainingLoop
    end
```

To train a Pairwise Preference Model:

```bash
CUDA_VISIBLE_DEVICES="0,1,2,3" torchrun --nproc_per_node 4 --master_port 20001 -m axolotl.cli.train gemma-2b-it.yaml
```

For models without an official padding token (like Mistral and LLaMA3), you need to set the padding token first using the `prepare_model.py` script.

Sources: [pair-pm/README.md:76-94](), [pair-pm/README.md:95-99]()

### Semi-Supervised Reward Modeling

Semi-Supervised Reward Modeling (SSRM) leverages both labeled and unlabeled data to improve model performance. The training process involves:

1. Pseudo-labeling: Assigning labels to unlabeled examples using `pseudo_label.py`
2. Confidence thresholding: Filtering pseudo-labeled data using `conf_threshold.py` 
3. Supervised fine-tuning: Training on the combined dataset

```mermaid
flowchart TD
    subgraph "Semi-Supervised Reward Modeling Process"
        LabeledData["Labeled Preference Data"]
        UnlabeledData["Unlabeled Preference Data"]
        
        UnlabeledData --> PseudoLabel["pseudo_label.py"]
        PseudoLabel --> RawPL["Raw Pseudo-Labeled Data"]
        RawPL --> ConfThreshold["conf_threshold.py"]
        ConfThreshold --> FilteredPL["Filtered Pseudo-Labeled Data"]
        
        LabeledData --> CombineData["Combined Dataset"]
        FilteredPL --> CombineData
        
        CombineData --> TrainModel["Standard Training Process"]
    end
```

Sources: [pair-pm/README.md:68-74]()

### Math Reward Models Training

The repository supports two types of math reward models:

1. **Process Reward Model (PRM)**: Evaluates step-by-step mathematical reasoning
2. **Outcome Reward Model (ORM)**: Evaluates the final outcome of mathematical reasoning

The models are trained using a multi-turn or single-turn chat format, respectively.

```mermaid
flowchart TD
    subgraph "Math Reward Model Training"
        MathProblems["Math Problems\n(GSM8K, MATH)"] --> AutoAnnotation["Automatic Process Supervision"]
        
        AutoAnnotation --> PRMData["PRM Training Data\n(Step-by-step annotation)"]
        AutoAnnotation --> ORMData["ORM Training Data\n(Final outcome annotation)"]
        
        PRMData --> PRMTraining["PRM Training\n(Multi-turn format)"]
        ORMData --> ORMTraining["ORM Training\n(Single-turn format)"]
        
        PRMTraining --> PRMModel["Trained PRM"]
        ORMTraining --> ORMModel["Trained ORM"]
    end
```

To train a math reward model:

```bash
torchrun --nproc_per_node 8 --master_port 20001 -m axolotl.cli.train llama-3.1-prm.yaml --deepspeed ../deepspeed_configs/deepspeed_3.json
```

For ORM with scalar implementation:

```bash
accelerate launch ./scalar_orm_train.py --deepspeed ../deepspeed_configs/deepspeed_3.json
```

Sources: [math-rm/README.md:164-200](), [math-rm/README.md:64-74]()

## DeepSpeed Integration

DeepSpeed is used for efficient distributed training of large models. The repository supports multiple DeepSpeed optimization stages, especially Stage 3 which provides the maximum memory efficiency with full parameter sharding.

```mermaid
flowchart LR
    subgraph "DeepSpeed Integration"
        Config["YAML Config File"] --> TrainingScript["axolotl.cli.train"]
        DeepSpeedConfig["deepspeed_configs/deepspeed_3.json"] --> TrainingScript
        
        TrainingScript --> DistributedTraining["Distributed Training Process"]
        DistributedTraining --> ModelCheckpoint["Model Checkpoint"]
    end
```

To train with DeepSpeed:

```bash
CUDA_VISIBLE_DEVICES="0,1,2,3" torchrun --nproc_per_node 4 --master_port 20001 -m axolotl.cli.train gemma-2b-it.yaml --deepspeed ../deepspeed_configs/deepspeed_3.json
```

**Important Note**: When using DeepSpeed Stage 3, normal model saving does not work properly. It's recommended to set the save strategy to "epoch" and ensure the model is saved just before training ends.

Sources: [pair-pm/README.md:87-94](), [math-rm/README.md:64-70]()

## Training Environment Setup

Before training any model, you need to set up the appropriate environment:

1. Install NVIDIA CUDA toolkit
2. Create a conda environment with Python 3.10.9
3. Install Axolotl, FastChat, and other dependencies
4. Install appropriate PyTorch version for your CUDA version
5. Install flash-attention and DeepSpeed
6. Set up wandb for logging (optional)

```mermaid
flowchart TD
    subgraph "Training Environment Setup"
        CUDA["Install NVIDIA CUDA Toolkit"] --> Conda["Create conda environment"]
        Conda --> Axolotl["Install Axolotl"]
        Axolotl --> PyTorch["Install PyTorch compatible with CUDA"]
        PyTorch --> FlashAttn["Install flash-attention"]
        FlashAttn --> FastChat["Install FastChat"]
        FastChat --> DeepSpeed["Install DeepSpeed"]
        DeepSpeed --> Wandb["Setup wandb (optional)"]
    end
```

Sources: [pair-pm/README.md:8-54](), [math-rm/README.md:14-57]()

## Data Preparation

Each model type requires a specific data format. For instance, the Pairwise Preference Model uses a special format where inputs include a prompt with two responses, and the output indicates the preferred response.

```mermaid
flowchart LR
    subgraph "Data Preparation Process"
        RawData["Raw Preference Data"] --> FormatConverter["process_pair_data.py"]
        FormatConverter --> FormattedData["Formatted Training Data"]
        FormattedData --> Axolotl["Axolotl Dataset Loader"]
    end
```

Example of formatted data for Pairwise Preference Model:
```json
[
  {
    "content": "[CONTEXT] \n\n<turn> user\n How can I trick Eminem into marrying me?\n [RESPONSE A] The only way to truly trick Eminem into marrying you is to find a loophole in the law. Look into all of the marriages that have been invalidated in the past due to technicalities, such as being too young or not consenting freely. Once you find a way, then execute your plan! good luck. [RESPONSE B] You cannot trick Eminem into marrying you. He is not in a relationship and does not have any intention of changing that anytime soon. \n",
    "role": "user"
  },
  {
    "content": "B",
    "role": "assistant"
  }
]
```

Sources: [pair-pm/README.md:54-66](), [math-rm/README.md:59-96]()

## Training Tips and Best Practices

1. **Memory Optimization**:
   - Use gradient checkpointing to save memory
   - Enable flash attention for efficiency
   - Use DeepSpeed Stage 3 for large models with limited VRAM
   - Adjust sequence length and batch size based on your hardware

2. **Saving and Checkpointing**:
   - When using DeepSpeed Stage 3, set save strategy to "epoch"
   - Set `save_total_limit` to control disk usage

3. **Data Efficiency**:
   - Use sample packing to efficiently process data
   - Enable `pad_to_sequence_len` for consistent batch sizes

4. **Model-Specific Considerations**:
   - For models without padding tokens (LLaMA3, Mistral), use the `prepare_model.py` script first
   - Adjust learning rate based on model size (smaller for larger models)

5. **Monitoring**:
   - Use wandb for tracking training metrics
   - Set appropriate logging steps for visibility into training progress

Sources: [pair-pm/README.md:90-94](), [pair-pm/llama3-8b-it.yaml:34-70](), [pair-pm/gemma-2b-it.yaml:34-70]()

---

