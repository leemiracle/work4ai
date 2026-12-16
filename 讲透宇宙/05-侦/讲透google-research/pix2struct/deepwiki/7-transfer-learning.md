<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/pix2struct · page 7 Transfer Learning · fetched 2026-11-24 -->

# Transfer Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pix2struct/preprocessing/convert_refexp.py](pix2struct/preprocessing/convert_refexp.py)
- [pix2struct/transfer_utils.py](pix2struct/transfer_utils.py)

</details>



This page documents the transfer learning capabilities in Pix2Struct, explaining how to leverage pretrained models for downstream tasks. Pix2Struct provides utilities and workflows for efficiently transferring knowledge from pretrained checkpoints to new target tasks, allowing you to benefit from models already trained on large datasets.

## Overview

Transfer learning in Pix2Struct enables you to:

1. Use pretrained Base and Large models as starting points for new tasks
2. Configure custom learning rate schedules for effective knowledge transfer
3. Specify which parts of a pretrained model to restore
4. Fine-tune models on task-specific datasets

The transfer learning workflow connects pretrained models to downstream tasks through a configurable pipeline that manages checkpoint restoration and training optimization.

```mermaid
flowchart LR
    PretrainedModel["Pretrained Model\n(Base/Large)"] --> TransferConfig["Transfer Configuration"]
    TransferConfig --> Finetuning["Finetuning Process"]
    TaskData["Task-Specific Dataset"] --> Finetuning
    Finetuning --> FinetuneModel["Finetuned Model"]
    
    subgraph "Transfer Configuration Components"
        RestoreConfig["TransferRestoreCheckpointConfig"]
        LRSchedule["Learning Rate Schedule"]
        InitConfig["Initialization Config"]
    end
    
    TransferConfig --- RestoreConfig
    TransferConfig --- LRSchedule
    TransferConfig --- InitConfig
```

**Transfer Learning Workflow in Pix2Struct**

Sources: [pix2struct/transfer_utils.py](), [README.md:300-345]()

## Available Pretrained Models

Pix2Struct provides two pretrained model sizes that can be used as starting points for transfer learning:

| Model Size | Description | GCS Path for Checkpoint |
|------------|-------------|-------------------------|
| Base | Smaller model, faster inference | Referenced in configs/init/pix2struct_base_init.gin |
| Large | Larger model, better accuracy | Referenced in configs/init/pix2struct_large_init.gin |

The model checkpoints are configured via Gin configuration files in the `configs/init` directory, which specify the paths to the pretrained model weights.

Sources: [README.md:300-345]()

## Transfer Learning Components

### TransferRestoreCheckpointConfig

The `TransferRestoreCheckpointConfig` class extends T5X's `RestoreCheckpointConfig` to provide specific functionality for transfer learning scenarios:

```mermaid
classDiagram
    class RestoreCheckpointConfig {
        +str path
        +str mode
        +dict[str, str] path_map
        +__post_init__()
    }
    
    class TransferRestoreCheckpointConfig {
        +str path
        +str mode
        +dict[str, str] path_map
        +Optional[int] steps
        +__post_init__()
    }
    
    RestoreCheckpointConfig <|-- TransferRestoreCheckpointConfig
```

**TransferRestoreCheckpointConfig Inheritance**

The `TransferRestoreCheckpointConfig` adds a `steps` parameter that allows you to specify a particular checkpoint step, automatically constructing the full checkpoint path.

```python
@dataclasses.dataclass
class TransferRestoreCheckpointConfig(utils.RestoreCheckpointConfig):
  """Transfer restore checkpoint config."""
  steps: Optional[int] = None

  def __post_init__(self):
    super().__post_init__()
    if self.steps is not None:
      assert self.mode == "specific"
      self.path = os.path.join(self.path, f"checkpoint_{self.steps}")
```

Sources: [pix2struct/transfer_utils.py:25-35]()

### Learning Rate Schedule

Transfer learning often benefits from specialized learning rate schedules. Pix2Struct provides the `transfer_warmup_cosine_decay_schedule` function, which creates a learning rate schedule with:

1. A fixed period of zero learning rate
2. A warmup phase
3. A cosine decay phase

```mermaid
graph LR
    subgraph "transfer_warmup_cosine_decay_schedule"
        direction TB
        Start["Start Step"] --> ZeroLR["Zero Learning Rate"]
        ZeroLR --> Warmup["Warmup Phase"]
        Warmup --> Decay["Cosine Decay"]
        Decay --> End["End Step"]
    end
    
    Input1["peak_value"] --> Warmup
    Input2["warmup_steps"] --> Warmup
    Input3["start_step"] --> Start
    Input4["end_step"] --> End
    Input5["end_value"] --> Decay
    Input6["cycle_length_ratio"] --> Decay
    
    Warmup --> PeakLR["Peak Learning Rate"]
    PeakLR --> Decay
    Decay --> EndLR["End Learning Rate"]
```

**Transfer Learning Rate Schedule**

The learning rate schedule helps the model adapt to new tasks while preserving knowledge from pretraining.

Sources: [pix2struct/transfer_utils.py:37-63]()

## Using Transfer Learning

### Configuration Setup

To use transfer learning with Pix2Struct, you need to configure:

1. The pretrained model initialization
2. The task-specific learning rate schedule
3. The target task and dataset

Configuration is managed through Gin config files located in the `pix2struct/configs` directory.

```mermaid
flowchart TD
    GinConfig["Gin Configuration System"]
    
    subgraph "Transfer Learning Configs"
        InitConfig["init/*.gin\n(Pretrained Model)"]
        ModelConfig["models/pix2struct.gin\n(Model Architecture)"]
        SizeConfig["sizes/*.gin\n(Model Size)"]
        ScheduleConfig["schedules/*.gin\n(Learning Rate Schedule)"]
        RunConfig["runs/train.gin\n(Training Setup)"]
    end
    
    GinConfig --> InitConfig
    GinConfig --> ModelConfig
    GinConfig --> SizeConfig
    GinConfig --> ScheduleConfig
    GinConfig --> RunConfig
    
    InitConfig --> Train["t5x.train Command"]
    ModelConfig --> Train
    SizeConfig --> Train
    ScheduleConfig --> Train
    RunConfig --> Train
```

**Transfer Learning Configuration System**

Sources: [README.md:300-345]()

### Example Workflow

Here's an example workflow for finetuning a pretrained Base model on the Screen2Words dataset:

1. Configure the transfer learning parameters:
   - Use the pretrained Base model
   - Set up Screen2Words-specific learning rate schedule
   - Configure model task parameters

2. Run the training command:

```
python -m t5x.train \
  --gin_search_paths="pix2struct/configs" \
  --gin_file="models/pix2struct.gin" \
  --gin_file="runs/train.gin" \
  --gin_file="sizes/base.gin" \
  --gin_file="optimizers/adafactor.gin" \
  --gin_file="schedules/screen2words.gin" \
  --gin_file="init/pix2struct_base_init.gin" \
  --gin.MIXTURE_OR_TASK_NAME="'screen2words'" \
  --gin.MODEL_DIR="'$PIX2STRUCT_DIR/experiments/screen2words_base'" \
  --gin.TASK_FEATURE_LENGTHS="{'inputs': 4096, 'targets': 128}" \
  --gin.BATCH_SIZE=32
```

This command sets up the training pipeline using the pretrained Base model as the starting point, adapting it to the Screen2Words task.

Sources: [README.md:329-345]()

### Finetuned Model Checkpoints

The following table lists the available finetuned model checkpoints for various tasks, which can themselves be used as starting points for further transfer learning:

| Task | Base Model Checkpoint | Large Model Checkpoint |
|------|----------------------|------------------------|
| TextCaps | gs://pix2struct-data/textcaps_base/checkpoint_280400 | gs://pix2struct-data/textcaps_large/checkpoint_180600 |
| ChartQA | gs://pix2struct-data/chartqa_base/checkpoint_287600 | gs://pix2struct-data/charqa_large/checkpoint_182600 |
| WidgetCaptioning | gs://pix2struct-data/widget_captioning_base/checkpoint_281600 | gs://pix2struct-data/widget_captioning_large/checkpoint_181600 |
| Screen2Words | gs://pix2struct-data/screen2words_base/checkpoint_282600 | gs://pix2struct-data/screen2words_large/checkpoint_183000 |
| RefExp | gs://pix2struct-data/refexp_base/checkpoint_290000 | gs://pix2struct-data/refexp_large/checkpoint_187800 |
| DocVQA | gs://pix2struct-data/docvqa_base/checkpoint_284400 | gs://pix2struct-data/docvqa_large/checkpoint_184000 |
| InfographicVQA | gs://pix2struct-data/infographicvqa_base/checkpoint_284000 | gs://pix2struct-data/infographicvqa_large/checkpoint_182000 |
| OCR-VQA | gs://pix2struct-data/ocrvqa_base/checkpoint_290000 | gs://pix2struct-data/ocrvqa_large/checkpoint_188400 |
| AI2D | gs://pix2struct-data/ai2d_base/checkpoint_284400 | gs://pix2struct-data/ai2d_large/checkpoint_184000 |

Sources: [README.md:366-382]()

## Advanced Transfer Learning Techniques

### Custom Learning Rate Schedules

The `transfer_warmup_cosine_decay_schedule` function allows for customization of learning rate schedules for transfer learning:

```mermaid
flowchart TD
    subgraph "Learning Rate Schedule Components"
        ZeroLR["Zero Learning Rate\n(Before start_step)"]
        WarmupPhase["Warmup Phase\n(Linear Increase)"]
        DecayPhase["Cosine Decay Phase"]
    end
    
    Parameters["Function Parameters:
    - peak_value: Max learning rate
    - warmup_steps: Steps for warmup
    - start_step: When to start
    - end_step: When to end
    - end_value: Final learning rate
    - cycle_length_ratio: Adjust decay curve"]
    
    Parameters --> ZeroLR
    Parameters --> WarmupPhase
    Parameters --> DecayPhase
    
    ZeroLR --> WarmupPhase
    WarmupPhase --> DecayPhase
```

**Transfer Learning Rate Schedule Components**

The learning rate schedule can be adjusted based on:
- Task complexity
- Dataset size
- Model size (Base vs. Large)
- Training duration

Sources: [pix2struct/transfer_utils.py:37-63]()

### Task-specific Adaptation

Different tasks may require specific adaptation strategies:

1. **Text-rich tasks** (DocVQA, OCR-VQA): Focus on preserving text recognition capabilities
2. **Visual reasoning tasks** (ChartQA, AI2D): Emphasize spatial understanding
3. **UI understanding tasks** (Screen2Words, WidgetCaptioning): Balance text and visual elements

The model's response to transfer learning can be controlled through:
- Batch size adjustment
- Task-specific learning rate schedules
- Input and output sequence length configuration

For example, the RefExp task uses a unique preprocessing approach that includes:
- Drawing bounding boxes on images
- Rendering question text as headers
- Managing positive and negative samples

Sources: [pix2struct/preprocessing/convert_refexp.py:44-121](), [README.md:300-345]()

## Integration with Training and Evaluation

Transfer learning in Pix2Struct is fully integrated with the training and evaluation pipelines. After configuring transfer learning parameters, you can:

1. Train models using the `t5x.train` command
2. Evaluate models using the `t5x.eval` command
3. Perform inference using `example_inference.py` or the web demo

```mermaid
flowchart LR
    TransferConfig["Transfer Learning Configuration"] --> Training["t5x.train"]
    TransferConfig --> Evaluation["t5x.eval"]
    TransferConfig --> Inference["Inference System"]
    
    Training --> Checkpoint["Finetuned Checkpoint"]
    Checkpoint --> Evaluation
    Checkpoint --> Inference
    
    Inference --> CLI["Command-line Interface\n(example_inference.py)"]
    Inference --> WebDemo["Web Demo\n(demo.py)"]
```

**Integration with Training and Inference Systems**

Sources: [README.md:300-439]()

## Best Practices

When applying transfer learning with Pix2Struct:

1. **Model Selection**: Choose Base models for faster iteration and Large models for best performance
2. **Learning Rate**: Start with lower learning rates for tasks similar to pretraining and higher rates for more distant tasks
3. **Batch Size**: Use smaller batch sizes for limited data and larger batch sizes for diverse datasets
4. **Sequence Lengths**: Adjust input and output sequence lengths based on task requirements
5. **Evaluation**: Regularly evaluate on validation sets to prevent overfitting

Following these practices will help you effectively leverage Pix2Struct's transfer learning capabilities for your specific visual language understanding tasks.

Sources: [README.md:300-382](), [pix2struct/transfer_utils.py:37-63]()

---

