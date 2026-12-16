<!-- source: DeepWiki mcp.deepwiki.com · repo charent/ChatLM-mini-Chinese · page 5 Model Training · fetched 2026-11-26 -->

# Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model/trainer.py](model/trainer.py)

</details>



This page provides a comprehensive overview of the model training process in ChatLM-mini-Chinese. It explains the complete training pipeline, including the core components, configuration options, and workflow from pre-training to preference optimization. For details about specific training stages, see [Pre-Training](#5.1), [Supervised Fine-Tuning (SFT)](#5.2), and [Direct Preference Optimization (DPO)](#5.3).

## Training Pipeline Overview

The ChatLM-mini-Chinese training pipeline consists of three sequential stages that progressively improve the model's capabilities:

1. **Text-to-Text Pre-training**: The initial stage where the T5 model learns basic language understanding and generation from large-scale data.
2. **Supervised Fine-Tuning (SFT)**: The model is fine-tuned on instruction data to better follow human requirements.
3. **Direct Preference Optimization (DPO)**: Further optimization to align the model with human preferences.

### Training Pipeline Diagram

```mermaid
flowchart TB
    subgraph "Training System Architecture"
        datasets["Training Datasets"] --> pretrainStage["Pre-training Stage"]
        tokenizer["Tokenizer"] --> pretrainStage
        pretrainConfig["TrainConfig"] --> pretrainStage
        
        pretrainStage --> pretrainedModel["Pretrained T5 Model"]
        pretrainedModel --> sftStage["SFT Stage"]
        sftConfig["SFTconfig"] --> sftStage
        belleData["BELLE Dataset"] --> sftStage
        
        sftStage --> sftModel["SFT Model"]
        sftModel --> dpoStage["DPO Stage"]
        dpoConfig["DpoConfig"] --> dpoStage
        prefData["Preference Datasets"] --> dpoStage
        
        dpoStage --> finalModel["Final Model"]
    end
```

Sources: [README.md:87-148]()

## Core Training Components

The training system is built around the `ChatTrainer` class, which manages the entire training process, including model initialization, dataset loading, training loop execution, model evaluation, and checkpoint saving.

### ChatTrainer Class Structure

```mermaid
classDiagram
    class ChatTrainer {
        -train_config: TrainConfig
        -model_config: T5ModelConfig
        -logger: Logger
        -model: TextToTextModel
        -accelerator: Accelerator
        +__init__(train_config, model_config)
        +train(is_keep_training, is_finetune)
        +evaluate(model, tokenizer, dataloader, accelerator, eval_steps)
        +test(best_epoch)
        +save_model(suffix)
        +delete_early_checkpoint(epoch, keep_latest_n)
    }
    
    class TextToTextModel {
        +my_generate(input_ids, attention_mask, max_seq_len)
    }
    
    class TrainConfig {
        +train_file: str
        +validation_file: str
        +tokenizer_dir: str
        +batch_size_per_gpu: int
        +learn_rate: float
        +max_seq_len: int
        +mixed_precision: str
    }
    
    class T5ModelConfig {
        +vocab_size: int
        +d_model: int
        +d_ff: int
        +num_layers: int
        +num_decoder_layers: int
        +num_heads: int
    }
    
    class MyDataset {
        +parquet_file: str
        +tokenizer_dir: str
        +keep_in_memory: bool
        +max_seq_len: int
        +collate_fn(data)
    }
    
    ChatTrainer --> TextToTextModel: trains
    ChatTrainer --> TrainConfig: uses
    ChatTrainer --> T5ModelConfig: uses
    ChatTrainer --> MyDataset: loads data with
```

Sources: [model/trainer.py:34-599]()

## Training Configuration System

The training process is configured through a set of configuration classes that control various aspects of the training, including data paths, model architecture, training parameters, and optimization settings.

### Configuration Classes

| Configuration Class | Purpose | Key Parameters |
|-------------------|---------|---------------|
| `TrainConfig` | Controls training process | `train_file`, `validation_file`, `batch_size_per_gpu`, `learn_rate`, `epochs` |
| `T5ModelConfig` | Defines model architecture | `d_model`, `d_ff`, `num_layers`, `num_decoder_layers`, `num_heads` |
| `SFTconfig` | Controls SFT process | `finetune_from_ckp_file`, `sft_train_file` |
| `DpoConfig` | Controls DPO process | `sft_model_file`, `dpo_train_file`, `beta` |

Sources: [model/trainer.py:35-38](), [README.md:126-146]()

## Training Workflow

The training process follows a sequential workflow that begins with data preparation and ends with the final optimized model.

### Training Process Flow

```mermaid
sequenceDiagram
    participant User
    participant ChatTrainer
    participant Accelerator
    participant DataLoader
    participant Model
    participant Optimizer
    
    User->>ChatTrainer: Initialize(train_config, model_config)
    ChatTrainer->>Accelerator: Initialize(mixed_precision, gradient_accumulation_steps)
    ChatTrainer->>DataLoader: Create train/validation dataloaders
    ChatTrainer->>Model: Initialize T5 model
    
    alt is_finetune == True
        ChatTrainer->>Model: Load checkpoint
        ChatTrainer->>Model: Freeze embedding and encoder layers
    end
    
    ChatTrainer->>Optimizer: Initialize Adafactor optimizer
    ChatTrainer->>Accelerator: Prepare(model, optimizer, dataloaders)
    
    loop For each epoch
        loop For each batch
            ChatTrainer->>Model: Forward pass
            ChatTrainer->>Accelerator: Backward(loss)
            
            alt (step + 1) % accumulation_steps == 0
                ChatTrainer->>Optimizer: Step()
                ChatTrainer->>Optimizer: Zero_grad()
            end
            
            alt (step + 1) % save_steps == 0
                ChatTrainer->>ChatTrainer: save_model('epoch_x_latest')
            end
        end
        
        ChatTrainer->>ChatTrainer: evaluate()
        
        alt cur_bleu4_score >= best_bleu4
            ChatTrainer->>ChatTrainer: save_model('best')
        end
    end
    
    User->>ChatTrainer: test(best_epoch)
```

Sources: [model/trainer.py:126-321](), [model/trainer.py:407-461]()

## Key Training Methods

### The `train()` Method

The `train()` method in `ChatTrainer` is the central function that handles the training process. It:

1. Initializes the accelerator for distributed training
2. Creates data loaders for training and validation datasets
3. Sets up the model, optimizer, and learning rate scheduler
4. Executes the training loop, including:
   - Forward and backward passes
   - Gradient accumulation and clipping
   - Model evaluation and checkpoint saving

The method supports two key modes:
- **Pre-training**: Training the model from scratch
- **Fine-tuning**: Loading a pre-trained model and fine-tuning it, with certain layers frozen

Sources: [model/trainer.py:126-407]()

### The `evaluate()` Method

The `evaluate()` method calculates the BLEU-4 score on the validation dataset, which is used to determine the best model checkpoint during training.

Sources: [model/trainer.py:407-461]()

### The `save_model()` Method

The `save_model()` method handles checkpoint saving, ensuring proper synchronization in distributed training environments.

Sources: [model/trainer.py:76-93]()

## Training Dataset System

The training system uses a custom dataset implementation that efficiently handles large parquet files and supports dynamic maximum sequence lengths.

### Dataset Loading Workflow

```mermaid
flowchart LR
    subgraph "Dataset Loading System"
        parquetFile["Parquet Files"]
        tokenizer["Pre-trained Tokenizer"]
        
        parquetFile --> MyDataset["MyDataset"]
        tokenizer --> MyDataset
        
        MyDataset --> DataLoader["DataLoader"]
        MyDataset --> collateFn["collate_fn"]
        collateFn --> DataLoader
        
        DataLoader --> batchData["Batch Data"]
        batchData --> |"input_ids,\ninput_mask,\ntarget_ids"| Model["TextToTextModel"]
    end
```

Sources: [model/trainer.py:172-202]()

## Hardware Requirements and Optimization

The training system is designed to work on modest hardware configurations:

- **Pre-training**: Minimum 4GB VRAM (with `batch_size=1`, mixed precision)
- **Memory Management**: Dynamically determines whether to keep datasets in memory based on available system resources
- **Distributed Training**: Supports multi-GPU training through the Accelerator API

Sources: [README.md:12-23](), [model/trainer.py:147-154]()

## Training Process Timeline

The complete training process for the ChatLM-mini-Chinese model follows this timeline:

1. **Tokenizer Training**: Half-day process to create a custom tokenizer for Chinese
2. **Text-to-Text Pre-training**: 8 days of training with dynamic learning rates (1e-4 to 5e-3)
3. **Supervised Fine-Tuning (SFT)**: 2 days with dynamic learning rates (1e-7 to 5e-5)
4. **DPO Optimization**: 3 hours of preference optimization with a learning rate of 1e-5

Sources: [README.md:125-137]()

## Training Metrics and Monitoring

The training system monitors and reports various metrics during training:

| Metric | Purpose | Timing |
|--------|---------|--------|
| Training Loss | Monitor training progress | Every logging step |
| BLEU-4 Score | Evaluate generation quality | End of each epoch |
| Learning Rate | Track optimization process | Throughout training |

Progress tracking is implemented with a rich console interface that displays real-time training metrics, progress bars, and estimated completion times.

Sources: [model/trainer.py:279-321](), [model/trainer.py:407-461]()

## Specific Training Configurations

Each training stage uses optimized configurations tailored to its specific requirements:

### Pre-training Configuration

- **Optimizer**: Adafactor (recommended for T5 in the original paper)
- **Learning Rate Scheduler**: OneCycleLR for dynamic learning rate adjustment
- **Mixed Precision**: FP16 or BF16 to reduce memory usage
- **Gradient Accumulation**: Supports training with small batch sizes on limited hardware

### Fine-tuning Configuration

- **Parameter Freezing**: Freezes embedding and encoder layers during fine-tuning
- **Lower Learning Rates**: Uses significantly lower learning rates (1e-7 to 5e-5)
- **Smaller Datasets**: Uses the BELLE instruction dataset for fine-tuning

Sources: [model/trainer.py:217-226](), [model/trainer.py:231-259](), [README.md:126-137]()

## Training Command Examples

To start different types of training processes, the following commands can be used:

1. **Pre-training**:
```bash
accelerate launch --multi_gpu --num_processes [gpu_count] ./train.py train
```

2. **SFT Fine-tuning**:
```bash
accelerate launch --multi_gpu --num_processes [gpu_count] ./train.py --is_finetune=True
```

3. **Continue training from a checkpoint**:
```bash
accelerate launch --multi_gpu --num_processes [gpu_count] ./train.py train --is_keep_training=True
```

Sources: [README.md:297-327]()

## Summary

The ChatLM-mini-Chinese training system provides a comprehensive pipeline for taking a model from pre-training through fine-tuning and preference optimization. It's designed to be resource-efficient, with support for training on modest hardware while maintaining good performance. The system includes robust monitoring, evaluation, and checkpoint management capabilities to ensure effective model development.

---

