<!-- source: DeepWiki mcp.deepwiki.com · repo neuralmagic/sparseml · page 7 Examples and Tutorials · fetched 2026-11-28 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [examples/llama7b_quantize_sparse_cnn.py](examples/llama7b_quantize_sparse_cnn.py)
- [examples/llama7b_sparse_quantized/2:4_w4a16_recipe.yaml](examples/llama7b_sparse_quantized/2:4_w4a16_recipe.yaml)
- [examples/llama7b_sparse_quantized/README.md](examples/llama7b_sparse_quantized/README.md)
- [examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py](examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py)
- [examples/llama7b_w4a16_quantization.ipynb](examples/llama7b_w4a16_quantization.ipynb)
- [examples/llama7b_w4a16_quantization.py](examples/llama7b_w4a16_quantization.py)
- [examples/llama7b_w8a8_quantization.py](examples/llama7b_w8a8_quantization.py)
- [src/sparseml/transformers/compression/quantization_format.py](src/sparseml/transformers/compression/quantization_format.py)

</details>



This page provides a comprehensive collection of example use cases, sample recipes, and tutorials for applying SparseML to different model types. These examples demonstrate how to use SparseML's recipe-driven approach for model optimization across various frameworks and model architectures. For information about specific optimizer techniques, see [Sparsification Techniques](#4); for details about framework integrations, see [Framework Integrations](#5).

## Introduction to SparseML Examples

SparseML provides a recipe-driven workflow for model optimization that enables users to apply techniques like pruning and quantization to their models. The examples in this section demonstrate how to use SparseML with different model architectures and frameworks, showing practical applications of the library for various use cases.

The typical workflow for using SparseML follows this pattern:

```mermaid
flowchart LR
    A["Select/Create Recipe"] --> B["Initialize Model"]
    B --> C["Prepare Dataset"]
    C --> D["Apply Recipe"]
    D --> E["Export Optimized Model"]
    
    subgraph "Recipe Execution Methods"
    D --> D1["Training with Sparsification"]
    D --> D2["One-Shot Calibration"]
    D --> D3["Multi-Stage Optimization"]
    end
```

Sources: [src/sparseml/transformers/finetune/text_generation.py:52-68](). [examples/llama7b_sparse_quantized/README.md:10-66]()

## Recipe-Driven Optimization

SparseML recipes are YAML files that define the optimization techniques to apply to a model. These recipes can be simple one-shot quantization recipes or complex multi-stage workflows combining pruning, fine-tuning, and quantization.

### Recipe Structure

```mermaid
flowchart TD
    Recipe["Recipe YAML"] --> S1["Stage 1"]
    Recipe --> S2["Stage 2"]
    Recipe --> S3["Stage 3"]
    
    S1 --> M1["Modifier 1"]
    S1 --> M2["Modifier 2"]
    
    S2 --> M3["Modifier 3"]
    
    S3 --> M4["Modifier 4"]
    S3 --> M5["Modifier 5"]
    
    M1 --> P1["Parameters"]
    M2 --> P2["Parameters"]
    M3 --> P3["Parameters"]
    M4 --> P4["Parameters"]
    M5 --> P5["Parameters"]
```

#### Example: Multi-Stage Recipe for Llama 7B

```yaml
sparsity_stage:
  run_type: oneshot
  sparsity_modifiers:
    SparseGPTModifier:
      sparsity: 0.5
      mask_structure: "2:4"
      sequential_update: false
finetuning_stage:
  run_type: train
  finetuning_modifiers:
    ConstantPruningModifier:
      targets: [
        're:.*q_proj.weight',
        're:.*k_proj.weight', 
        're:.*v_proj.weight',
        're:.*o_proj.weight',
        're:.*gate_proj.weight',
        're:.*up_proj.weight',
        're:.*down_proj.weight',
      ]
      start: 0
quantization_stage:
  run_type: oneshot
  quantization_modifiers:
    GPTQModifier:
      sequential_update: false
      ignore: ["lm_head"]
      config_groups:
        group_0:
          weights:
            num_bits: 4
            type: "int"
            symmetric: true
            strategy: "channel"
          targets: ["Linear"]
```

Sources: [examples/llama7b_sparse_quantized/2:4_w4a16_recipe.yaml:1-36](). [src/sparseml/transformers/finetune/runner.py:249-313]()

## Transformer Model Examples

SparseML provides concrete examples for optimizing transformer models, particularly LLMs. The key distinction is between single-stage optimization using `oneshot` and multi-stage workflows using `apply`.

### Core Functions: `oneshot` vs `apply`

SparseML provides two primary functions for optimization:

```mermaid
flowchart TD
    subgraph "oneshot_function"
        oneshot_input["oneshot()"] --> oneshot_use["Single-stage optimization"]
        oneshot_use --> oneshot_examples["Quantization only<br/>Pruning only<br/>Calibration-based"]
    end
    
    subgraph "apply_function" 
        apply_input["apply()"] --> apply_use["Multi-stage optimization"]
        apply_use --> apply_examples["Sparsification → Fine-tuning<br/>Training → Quantization<br/>Complex recipes"]
    end
    
    subgraph "Common_Parameters"
        params["model, dataset, recipe<br/>output_dir, splits<br/>calibration parameters"]
    end
    
    oneshot_input -.-> params
    apply_input -.-> params
```

Sources: [examples/llama7b_w4a16_quantization.py:43-53](), [examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py:38-54]()

### Example 1: Simple W4A16 Quantization

The most straightforward example quantizes Llama 7B to 4-bit weights using `oneshot`:

```python
# From examples/llama7b_w4a16_quantization.py
import torch
from sparseml.transformers import SparseAutoModelForCausalLM, oneshot

recipe = """
quant_stage:
    quant_modifiers:
        GPTQModifier:
            sequential_update: false
            ignore: ["lm_head"]
            config_groups:
                group_0:
                    weights:
                        num_bits: 4
                        type: "int"
                        symmetric: true
                        strategy: "channel"
                    targets: ["Linear"]
"""

model = SparseAutoModelForCausalLM.from_pretrained(
    "zoo:llama2-7b-ultrachat200k_llama2_pretrain-base", 
    torch_dtype=torch.bfloat16, 
    device_map="auto"
)

oneshot(
    model=model,
    dataset="ultrachat-200k",
    recipe=recipe,
    output_dir="./output_llama7b_w4a16_channel_compressed",
    splits={"calibration": "train_gen[:5%]"},
    num_calibration_samples=512,
    save_compressed=True,
)
```

Sources: [examples/llama7b_w4a16_quantization.py:1-54]()

### Example 2: W8A8 Dynamic Quantization

For higher precision quantization with activation quantization:

```python
# From examples/llama7b_w8a8_quantization.py
recipe = """
quant_stage:
    quant_modifiers:
        GPTQModifier:
            config_groups:
                group_0:
                    weights:
                        num_bits: 8
                        type: "int"
                        symmetric: true
                        strategy: "tensor"
                    input_activations:
                        num_bits: 8
                        type: "int"
                        symmetric: true
                        dynamic: true
                        strategy: "token"
                    targets: ["Linear"]
"""
```

Sources: [examples/llama7b_w8a8_quantization.py:7-27]()

### Example 3: Multi-Stage Sparse Quantization

The most comprehensive example combines sparsification, fine-tuning, and quantization using `apply`:

```python
# From examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py
from sparseml.transformers import SparseAutoModelForCausalLM, apply

# Multi-stage recipe: sparsity → fine-tuning → quantization
recipe = "2:4_w4a16_recipe.yaml"  # See recipe structure below

model = SparseAutoModelForCausalLM.from_pretrained(
    "zoo:llama2-7b-ultrachat200k_llama2_pretrain-base",
    torch_dtype=torch.bfloat16, device_map="auto"
)

apply(
    model=model,
    dataset="ultrachat-200k",
    recipe=recipe,
    output_dir="output_llama7b_2:4_w4a16_channel",
    splits={"calibration": "train_gen[:5%]", "train": "train_gen"},
    max_seq_length=512,
    num_calibration_samples=512,
    num_train_epochs=0.5,
    learning_rate=0.0001,
    gradient_checkpointing=True,
)
```

The corresponding recipe shows the three-stage process:

```yaml
# From examples/llama7b_sparse_quantized/2:4_w4a16_recipe.yaml
sparsity_stage:
  run_type: oneshot
  sparsity_modifiers:
    SparseGPTModifier:
      sparsity: 0.5
      mask_structure: "2:4"
      sequential_update: false

finetuning_stage:
  run_type: train
  finetuning_modifiers:
    ConstantPruningModifier:
      targets: ['re:.*q_proj.weight', 're:.*k_proj.weight', ...]
      start: 0

quantization_stage:
  run_type: oneshot
  quantization_modifiers:
    GPTQModifier:
      sequential_update: false
      ignore: ["lm_head"]
      config_groups:
        group_0:
          weights:
            num_bits: 4
            strategy: "channel"
```

Sources: [examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py:1-55](), [examples/llama7b_sparse_quantized/2:4_w4a16_recipe.yaml:1-36]()

### Example 4: Quantizing Pre-Sparsified Models

When working with already sparse models, you can apply quantization while preserving sparsity:

```python
# From examples/llama7b_quantize_sparse_cnn.py
model_stub = "neuralmagic/SparseLlama-2-7b-cnn-daily-mail-pruned_50.2of4"
model = SparseAutoModelForCausalLM.from_pretrained(
    model_stub, torch_dtype=torch.bfloat16, device_map="auto"
)

# Custom dataset preprocessing for CNN Daily Mail
dataset = load_dataset("abisee/cnn_dailymail", "1.0.0", split="train[:5%]")

def process_sample(sample):
    formatted = "Article:\n{}\n\n### Summarization:\n{}".format(
        sample["article"], sample["highlights"]
    )
    return tokenizer(formatted, max_length=4096, truncation=True)

tokenized_dataset = dataset.map(process_sample, remove_columns=["article", "highlights", "id"])

oneshot(
    model=model,
    dataset=tokenized_dataset,
    recipe=recipe,  # W4A16 quantization recipe
    output_dir="./llama7b_sparse_24_w4a16_channel_compressed",
    num_calibration_samples=1024,
    save_compressed=True,
)
```

Sources: [examples/llama7b_quantize_sparse_cnn.py:28-74]()

### Jupyter Notebook Examples

SparseML provides Jupyter notebook examples with detailed explanations:

```mermaid
flowchart LR
    notebook["llama7b_w4a16_quantization.ipynb"] --> steps["Step-by-step execution"]
    steps --> recipe_def["Recipe Definition"]
    steps --> model_init["Model Initialization"] 
    steps --> dataset_config["Dataset Configuration"]
    steps --> oneshot_exec["Oneshot Execution"]
    steps --> output_analysis["Output Analysis"]
```

The notebook includes:
- Detailed explanations of each parameter
- Memory requirements (45GB GPU for parallel, 32GB with `sequential_update: true`)
- Compression format options (`save_compressed` parameter)
- Configuration validation steps

Sources: [examples/llama7b_w4a16_quantization.ipynb:7-139]()

### Quantization Strategies and Compression Formats

SparseML supports multiple quantization strategies and automatically infers compression formats:

| Strategy | Description | Use Case |
|----------|-------------|----------|
| `channel` | Per-channel quantization | Best accuracy, larger model |
| `tensor` | Per-tensor quantization | Smaller model, faster inference |
| `group` | Group-wise quantization | Balance between accuracy and size |

The compression format is automatically inferred based on bit depth:

```mermaid
flowchart TD
    model_quantized["is_model_quantized()"] --> check_format["quantization_format specified?"]
    check_format -->|Yes| use_specified["Use specified format"]
    check_format -->|No| check_compressed["save_compressed=True?"]
    check_compressed -->|Yes| check_bits["Check quantization bits"]
    check_bits --> four_bit["All 4-bit weights?"]
    four_bit -->|Yes| pack_format["CompressionFormat.pack_quantized"]
    four_bit -->|No| int_format["CompressionFormat.int_quantized"]
    check_compressed -->|No| infer_format["Infer from config"]
```

Sources: [src/sparseml/transformers/compression/quantization_format.py:29-58]()

## Computer Vision Examples

SparseML integrates with popular computer vision frameworks to provide optimization capabilities for visual models.

### YOLOv8 Integration

The SparseML YOLOv8 integration builds on Ultralytics' implementation, adding sparsification capabilities:

```mermaid
flowchart TD
    subgraph "SparseTrainer Architecture"
        SparseTrainer["SparseTrainer"] --> |extends| BaseTrainer["Ultralytics BaseTrainer"]
        SparseTrainer --> InitMethods["Initialization Methods"]
        SparseTrainer --> TrainMethods["Training Methods"]
        SparseTrainer --> ValidMethods["Validation Methods"]
        SparseTrainer --> ExportMethods["Export Methods"]
        
        InitMethods --> SetupModel["setup_model()"]
        InitMethods --> BuildManagers["_build_managers()"]
        
        TrainMethods --> Train["train()"]
        TrainMethods --> SetupTrain["_setup_train()"]
        
        ValidMethods --> SparseValidator["SparseValidator"]
    end
    
    subgraph "Task-Specific Trainers"
        SparseDetectionTrainer["SparseDetectionTrainer"] --> |extends| SparseTrainer
        SparseClassificationTrainer["SparseClassificationTrainer"] --> |extends| SparseTrainer
        SparseSegmentationTrainer["SparseSegmentationTrainer"] --> |extends| SparseTrainer
    end
    
    SparseYOLO["SparseYOLO"] --> |uses| SparseDetectionTrainer
    SparseYOLO --> |uses| SparseClassificationTrainer
    SparseYOLO --> |uses| SparseSegmentationTrainer
```

Example usage from the command line:

```bash
# Training with SparseML recipe
python -m sparseml.yolov8.train \
    --recipe path/to/recipe.yaml \
    --model yolov8n.pt \
    --data coco128.yaml \
    --epochs 100

# Exporting to ONNX with one-shot quantization
python -m sparseml.yolov8.export \
    --model path/to/trained_model.pt \
    --one-shot path/to/quantization_recipe.yaml \
    --save-dir exported_model \
    --export-samples 10
```

Sources: [src/sparseml/yolov8/trainers.py:89-681](), [src/sparseml/yolov8/validators.py:35-207](), [src/sparseml/yolov8/export.py:15-104](), [src/sparseml/yolov8/train.py:15-103]()

### TorchVision Integration

SparseML integrates with TorchVision for image classification tasks:

```mermaid
flowchart TD
    subgraph "TorchVision Training Pipeline"
        A["Model Initialization"] --> B["Dataset Loading"]
        B --> C["Optimizer Setup"]
        C --> D["Apply Recipe"]
        D --> E["Training Loop"]
        E --> F["Evaluation"]
        F --> G["Model Export"]
    end
    
    subgraph "SparseML Integration"
        ScheduledModifierManager["ScheduledModifierManager"] --> |initialize| Manager["manager.initialize()"]
        Manager --> |modify| ModifyModel["model.modify()"]
        Manager --> |modify| ModifyOptim["optimizer.modify()"]
        
        ModifyModel --> TrainLoop["train_one_epoch()"]
        ModifyOptim --> TrainLoop
    end
    
    D --> ScheduledModifierManager
```

The TorchVision integration supports various image classification models and datasets, and allows for applying sparsification techniques during training through recipes.

Example command line usage:

```bash
# Train a ResNet50 model with a sparsification recipe
python -m sparseml.pytorch.torchvision.train \
    --recipe path/to/recipe.yaml \
    --dataset-path path/to/imagenet \
    --arch-key resnet50 \
    --batch-size 256 \
    --epochs 100
```

Sources: [src/sparseml/pytorch/torchvision/train.py:15-970]()

## Common Workflows and Patterns

### Workflow 1: Single-Stage Optimization (`oneshot`)

Use `oneshot` for calibration-based optimization without training:

```mermaid
flowchart TD
    subgraph "oneshot_workflow"
        A["SparseAutoModelForCausalLM.from_pretrained()"] --> B["Define recipe string/YAML"]
        B --> C["Prepare calibration dataset"]
        C --> D["oneshot(model, dataset, recipe, ...)"]
        D --> E["Model saved with compression"]
    end
    
    subgraph "Key_Parameters"
        F["save_compressed: bool<br/>num_calibration_samples: int<br/>splits: dict<br/>sequential_update: bool"]
    end
    
    D -.-> F
```

**Example use cases:**
- Pure quantization (W4A16, W8A8)
- Pure pruning (magnitude, SparseGPT, WANDA)
- Post-training optimization

Sources: [examples/llama7b_w4a16_quantization.py:43-53](), [examples/llama7b_w8a8_quantization.py:49-59]()

### Workflow 2: Multi-Stage Optimization (`apply`)

Use `apply` for complex recipes involving training:

```mermaid
flowchart TD
    subgraph "apply_workflow"
        A["SparseAutoModelForCausalLM.from_pretrained()"] --> B["Load multi-stage recipe YAML"]
        B --> C["Prepare train/calibration splits"]
        C --> D["apply(model, dataset, recipe, ...)"]
        D --> E["Stage 1: Sparsification"]
        E --> F["Stage 2: Fine-tuning"]
        F --> G["Stage 3: Quantization"]
        G --> H["Final optimized model"]
    end
    
    subgraph "Training_Parameters"
        I["num_train_epochs: float<br/>learning_rate: float<br/>gradient_checkpointing: bool<br/>lr_scheduler_type: str"]
    end
    
    D -.-> I
```

**Example use cases:**
- Sparsification + recovery fine-tuning + quantization
- Gradual sparsification during training
- Knowledge distillation workflows

Sources: [examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py:38-54]()

### Workflow 3: Custom Dataset Processing

For datasets not natively supported, implement custom preprocessing:

```mermaid
flowchart TD
    subgraph "Custom_Dataset_Workflow"
        A["load_dataset()"] --> B["Define process_sample()"]
        B --> C["dataset.map(process_sample)"]
        C --> D["Tokenization with SparseAutoTokenizer"]
        D --> E["Use with oneshot/apply"]
    end
    
    subgraph "Processing_Functions"
        F["Format text appropriately<br/>Handle max_length/truncation<br/>Remove unnecessary columns<br/>Add padding if needed"]
    end
    
    B -.-> F
```

Sources: [examples/llama7b_quantize_sparse_cnn.py:47-58]()

### Export and Compression Workflow

After optimization, models can be saved in different compression formats:

```mermaid
flowchart TD
    subgraph "Compression_Decision_Tree"
        A["Optimized Model"] --> B["save_compressed=True?"]
        B -->|Yes| C["infer_quantization_format()"]
        B -->|No| D["Save uncompressed"]
        
        C --> E["Check bit depths"]
        E --> F["All 4-bit weights?"]
        F -->|Yes| G["pack_quantized format"]
        F -->|No| H["int_quantized format"]
        
        G --> I["Model ready for vLLM"]
        H --> J["Model ready for ONNX Runtime"]
        D --> K["Model preserves original weights"]
    end
```

**Compression formats:**
- `pack_quantized`: Packs 8 int4 weights into single int32 (for vLLM)
- `int_quantized`: Standard integer quantization format  
- Uncompressed: Preserves original weights for further optimization

Sources: [src/sparseml/transformers/compression/quantization_format.py:42-57]()

### Memory Management Patterns

Large models require careful memory management:

```mermaid
flowchart TD
    subgraph "Memory_Optimization_Strategies"
        A["Model Loading"] --> B["torch_dtype=torch.bfloat16"]
        A --> C["device_map='auto'"]
        
        D["Recipe Configuration"] --> E["sequential_update=true"]
        D --> F["gradient_checkpointing=True"]
        
        G["Dataset Configuration"] --> H["Use dataset splits"]
        G --> I["Limit calibration samples"]
        G --> J["Set max_seq_length"]
    end
    
    subgraph "Memory_Trade_offs"
        K["Speed vs Memory<br/>sequential_update: false = faster<br/>sequential_update: true = less memory"]
    end
    
    E -.-> K
```

**Memory requirements:**
- W4A16 quantization: ~45GB GPU (parallel) or ~32GB GPU (sequential)
- W8A8 quantization: Similar requirements
- Multi-stage optimization: Higher memory during fine-tuning stages

Sources: [examples/llama7b_w4a16_quantization.ipynb:11](), [examples/llama7b_sparse_quantized/README.md:5]()

## Using Session Management in Custom Code

For advanced usage, SparseML provides a SessionManagerMixIn that can be used to integrate SparseML into custom training loops:

```mermaid
flowchart TD
    subgraph "SessionManagerMixIn Lifecycle"
        A["initialize_session()"] --> B["create_optimizer()"]
        B --> C["training_step()"]
        C --> D["compute_loss()"]
        D --> E["finalize_session()"]
    end
    
    subgraph "CallbackFlow"
        C --> C1["batch_start()"]
        D --> D1["loss_calculated()"]
        D --> D2["optim_pre_step()"]
    end
```

This mixin provides hooks for integrating SparseML's optimization techniques into custom training loops, enabling fine-grained control over the sparsification process.

Sources: [src/sparseml/transformers/finetune/session_mixin.py:57-595]()

## Data Loading and Processing

SparseML provides utilities for loading and processing datasets for different tasks:

```mermaid
flowchart TD
    subgraph "Dataset Loading Architecture"
        TextGenerationDataset["TextGenerationDataset"] --> |extends| OpenPlatypus["OpenPlatypusDataset"]
        TextGenerationDataset --> |extends| GSM8K["GSM8KDataset"]
        TextGenerationDataset --> |extends| UltraChat["UltraChatDataset"]
        TextGenerationDataset --> |extends| Custom["CustomDataset"]
        
        TextGenerationDataset --> GetRawDataset["get_raw_dataset()"]
        TextGenerationDataset --> TokenizeAndProcess["tokenize_and_process()"]
    end
    
    subgraph "DataHelpers"
        FormatCalibration["format_calibration_data()"]
        MakeDatasetSplits["make_dataset_splits()"]
        GetCustomDatasets["get_custom_datasets_from_path()"]
    end
```

These utilities make it easy to prepare datasets for different optimization workflows, particularly for calibration data needed in one-shot quantization.

Sources: [src/sparseml/transformers/finetune/data/base.py:33-234](), [src/sparseml/transformers/finetune/data/data_helpers.py:36-260](), [src/sparseml/transformers/finetune/data/data_args.py:1-169](), [tests/sparseml/transformers/finetune/data/test_dataset_loading.py:1-378]()

## Dataset Usage Patterns

SparseML supports both built-in datasets and custom dataset processing:

### Built-in Dataset Support

| Dataset | Usage Pattern | Splits Configuration | Example |
|---------|---------------|---------------------|---------|
| `ultrachat-200k` | Text generation calibration/training | `{"calibration": "train_gen[:5%]", "train": "train_gen"}` | LLM optimization |
| Custom HuggingFace datasets | Via `load_dataset()` | Manual preprocessing required | Domain-specific tasks |
| Tokenized datasets | Direct `datasets.Dataset` objects | Pre-processed data | Custom workflows |

### Dataset Split Patterns

```mermaid
flowchart TD
    subgraph "Dataset_Split_Strategy"
        A["Full Dataset"] --> B["Calibration Split"]
        A --> C["Training Split"]
        A --> D["Validation Split"]
        
        B --> E["[:5%] for quick calibration<br/>[:10%] for better accuracy"]
        C --> F["Full training set<br/>or subset for fine-tuning"]
        D --> G["Optional for evaluation"]
    end
    
    subgraph "Example_Configurations"
        H["splits = {'calibration': 'train_gen[:5%]'}<br/>splits = {'calibration': 'train[:10%]', 'train': 'train[10%:]'}"]
    end
```

### Custom Dataset Processing

For domain-specific datasets, implement preprocessing functions:

```python
# Example from llama7b_quantize_sparse_cnn.py
def process_sample(sample):
    formatted = "Article:\n{}\n\n### Summarization:\n{}".format(
        sample["article"], sample["highlights"]
    )
    return tokenizer(
        formatted, 
        max_length=max_seq_length, 
        truncation=True,
        padding=False
    )

tokenized_dataset = dataset.map(
    process_sample, 
    remove_columns=["article", "highlights", "id"]
)
```

### Dataset Configuration Parameters

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `max_seq_length` | Token limit per sample | 512, 1024, 2048, 4096 |
| `num_calibration_samples` | Samples for calibration | 256, 512, 1024, 2048 |
| `pad_to_max_length` | Padding strategy | `False` for oneshot, `True` for training |

Sources: [examples/llama7b_quantize_sparse_cnn.py:38-58](), [examples/llama7b_w4a16_quantization.py:37-40](), [examples/llama7b_sparse_quantized/llama7b_sparse_w4a16.py:22-24]()

## Conclusion

The examples and tutorials provided in SparseML demonstrate the library's capabilities for optimizing different types of models across various domains. The recipe-driven approach allows for a flexible yet consistent way to apply optimization techniques, making it easy to integrate into existing workflows. For more detailed information about specific use cases, refer to the following sections:

- [Transformers Fine-tuning Examples](#7.1) for detailed examples of fine-tuning transformer models
- [Computer Vision Examples](#7.2) for more examples of optimizing computer vision models

---

