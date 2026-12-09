<!-- source: DeepWiki mcp.deepwiki.com · repo prateeky2806/ties-merging · page 6 Configuration Reference · fetched 2026-11-28 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/ia3_base.json](configs/ia3_base.json)
- [configs/ia3_base_fs.json](configs/ia3_base_fs.json)
- [configs/t5_base.json](configs/t5_base.json)
- [configs/t5_large.json](configs/t5_large.json)

</details>



This document provides a comprehensive reference for all configuration parameters used throughout the TIES-Merging system. It covers the JSON configuration files that control training, evaluation, and model merging workflows for both T5 and IA3 model architectures.

For information about the training system that uses these configurations, see [Training System](#4.1). For evaluation system configuration usage, see [Evaluation System](#4.3).

## Configuration File Overview

The TIES-Merging system uses JSON configuration files to specify parameters for different model architectures and training scenarios. All configuration files are located in the `configs/` directory and follow a standardized parameter schema.

### Configuration File Types

| Configuration File | Model Architecture | Training Type | Purpose |
|-------------------|-------------------|---------------|---------|
| `t5_base.json` | T5-Base | Full Fine-tuning | Standard T5-base model training |
| `t5_large.json` | T5-Large | Full Fine-tuning | Large-scale T5 model training |
| `ia3_base.json` | T0_3B with IA3 | Parameter-Efficient | IA3 adapter training |
| `ia3_base_fs.json` | T0_3B with IA3 | Few-Shot | IA3 with few-shot evaluation |

Sources: [configs/t5_base.json:1-23](), [configs/t5_large.json:1-23](), [configs/ia3_base.json:1-35](), [configs/ia3_base_fs.json:1-33]()

## Configuration Parameter Mapping

```mermaid
graph TD
    subgraph "Configuration Files"
        T5B["configs/t5_base.json"]
        T5L["configs/t5_large.json"] 
        IA3B["configs/ia3_base.json"]
        IA3FS["configs/ia3_base_fs.json"]
    end
    
    subgraph "System Components"
        TR["src/training.py"]
        INF["src/inference.py"]
        MERGE["src/ties_merging.py"]
        MC["src/model/ModelConfig.py"]
        CP["src/model/Checkpointer.py"]
    end
    
    subgraph "Parameter Categories"
        MP["Model Parameters<br/>pretrained_model, peft_method"]
        TP["Training Parameters<br/>lr, optimizer, num_batches"]
        EP["Evaluation Parameters<br/>eval_batch_size, eval_template_idx"]
        DP["Dataset Parameters<br/>train_dataset_mixture, max_datapoints_per_dataset"]
        RP["Resource Parameters<br/>use_bfloat16, gradient_accumulation_factor"]
        SP["Sequence Parameters<br/>max_seq_len, max_gen_len"]
    end
    
    T5B --> MP & TP & EP & DP & RP & SP
    T5L --> MP & TP & EP & DP & RP & SP
    IA3B --> MP & TP & EP & DP & RP & SP
    IA3FS --> MP & TP & EP & DP & RP & SP
    
    MP --> MC
    TP --> TR
    EP --> INF
    DP --> TR & INF
    RP --> TR & INF
    SP --> TR & INF
    
    MC --> TR & INF & MERGE
    CP --> TR
```

Sources: [configs/t5_base.json:1-23](), [configs/t5_large.json:1-23](), [configs/ia3_base.json:1-35](), [configs/ia3_base_fs.json:1-33]()

## Model Architecture Parameters

These parameters define the base model architecture and parameter-efficient fine-tuning methods.

### Core Model Parameters

| Parameter | Type | T5-Base | T5-Large | IA3-Base | IA3-FS | Description |
|-----------|------|---------|----------|----------|--------|-------------|
| `pretrained_model` | String | `"t5-base"` | `"t5-large"` | `"bigscience/T0_3B"` | `"bigscience/T0_3B"` | HuggingFace model identifier |
| `peft_method` | String | N/A | N/A | `"ia3"` | `"ia3"` | Parameter-efficient fine-tuning method |

### Model-Specific Configurations

The `peft_method` parameter is only used in IA3 configurations and specifies the parameter-efficient fine-tuning approach. When `peft_method` is set to `"ia3"`, the system applies the IA3 (Infused Adapter by Inhibiting and Amplifying Inner Activations) method to the base model.

Sources: [configs/t5_base.json:2](), [configs/t5_large.json:2](), [configs/ia3_base.json:2-3](), [configs/ia3_base_fs.json:2-3]()

## Training Parameters

Training parameters control the optimization process, learning rates, and training duration.

### Core Training Configuration

| Parameter | Type | T5-Base | T5-Large | IA3-Base | IA3-FS | Description |
|-----------|------|---------|----------|----------|--------|-------------|
| `train_batch_size` | Integer | `256` | `64` | `8` | `16` | Training batch size |
| `gradient_accumulation_factor` | Integer | `4` | `16` | `16` | `16` | Gradient accumulation steps |
| `lr` | Float | `1e-4` | `1e-4` | `0.0001` | `0.0001` | Learning rate |
| `num_batches` | Integer | `75000` | `75000` | `10000` | `10000` | Total training batches |
| `optimizer` | String | `"adamw"` | `"adamw"` | `"adamw"` | `"adamw"` | Optimizer algorithm |

### Advanced Training Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `scheduler` | String/null | `null` | Learning rate scheduler |
| `warmup_ratio` | Float | `0.0` | Warmup ratio for learning rate |
| `weight_decay` | Float | `0.0` | Weight decay regularization |
| `norm_to_clip_gradient` | Float/null | `null` | Gradient clipping norm |
| `seed` | Integer | `42` | Random seed for reproducibility |

The effective batch size is calculated as `train_batch_size * gradient_accumulation_factor`, allowing for large effective batch sizes even with limited GPU memory.

Sources: [configs/t5_base.json:3-11](), [configs/t5_large.json:8-15](), [configs/ia3_base.json:10-17,26,32-33](), [configs/ia3_base_fs.json:11-21,31-32]()

## Evaluation Parameters

These parameters configure the evaluation and inference processes.

### Evaluation Batch Configuration

| Parameter | Type | T5-Base | T5-Large | IA3-Base | IA3-FS | Description |
|-----------|------|---------|----------|----------|--------|-------------|
| `eval_batch_size` | Integer | `256` | `64` | `16` | `16` | Evaluation batch size |
| `eval_template_idx` | Integer | `0` | `0` | `-2` | `-2` | Template index for evaluation |
| `train_template_idx` | Integer | `0` | `0` | `-2` | `-2` | Template index for training |

### Evaluation Control Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `should_eval_at_beginning` | Boolean | `false`/`true` | Whether to evaluate before training |
| `should_eval_train` | Boolean | `false` | Whether to evaluate on training set |
| `should_eval_validation` | Boolean | `true` | Whether to evaluate on validation set |
| `length_normalization` | Boolean | `false` | Whether to apply length normalization |

### Template Index Usage

The `eval_template_idx` and `train_template_idx` parameters control which prompt templates are used:
- `0`: First template in the template list
- `-2`: All templates except the last two
- `-1`: All available templates

Sources: [configs/t5_base.json:4-7,13,18](), [configs/t5_large.json:5,8-11,16,18](), [configs/ia3_base.json:8-9,21-23,27](), [configs/ia3_base_fs.json:8-9,22-24,28]()

## Dataset Parameters

Dataset parameters specify which data mixtures and datasets to use for training and evaluation.

### Dataset Mixture Configuration

| Parameter | Type | T5 Models | IA3 Models | Description |
|-----------|------|-----------|------------|-------------|
| `train_dataset_mixture` | String | `"t5_mixture"` | `"T0_held_out"` | Training dataset mixture name |
| `inference_dataset_mixture` | String | `"t5_mixture"` | `"T0_held_out"` / `null` | Evaluation dataset mixture name |
| `train_dataset` | String/null | N/A | `null` | Individual training dataset |
| `inference_dataset` | String/null | N/A | `null` | Individual evaluation dataset |

### Dataset Limits and Sampling

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_datapoints_per_dataset` | Integer | `500000` | Maximum samples per dataset |
| `few_shot_random_seed` | Integer | `0` | Random seed for few-shot sampling (IA3-FS only) |

The dataset mixture system allows combining multiple datasets with specific sampling strategies. When `inference_dataset_mixture` is `null`, no evaluation dataset mixture is used.

Sources: [configs/t5_base.json:16-17,20](), [configs/t5_large.json:3-4,20](), [configs/ia3_base.json:5-6,12,28-29](), [configs/ia3_base_fs.json:6,10,13]()

## Resource Management Parameters

These parameters control memory usage, precision, and computational resources.

### Precision and Memory Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `use_bfloat16_during_training` | Boolean | `true` | Use bfloat16 precision for training |
| `use_bfloat16_during_eval` | Boolean | `true` | Use bfloat16 precision for evaluation |

The bfloat16 precision setting reduces memory usage and can improve training speed on compatible hardware while maintaining model quality.

Sources: [configs/t5_base.json:21-22](), [configs/t5_large.json:21-22](), [configs/ia3_base.json:30-31](), [configs/ia3_base_fs.json:29-30]()

## Checkpoint and Persistence Parameters

These parameters control model checkpointing, saving, and resumption behavior.

### Checkpoint Configuration

| Parameter | Type | T5 Models | IA3 Models | Description |
|-----------|------|-----------|------------|-------------|
| `checkpoint_frequency` | Integer | `100` | `1000` | Batches between checkpoints |
| `resume_checkpoint_filepath` | String/null | N/A | `null` | Path to resume from checkpoint |

### Persistence Control

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `should_save_most_recent_state` | Boolean | `true` | Save most recent model state |
| `should_save_to_gcp` | Boolean | `false` | Upload checkpoints to Google Cloud |
| `early_stopping_num_checkpoints_without_improvement` | Integer | `5` | Early stopping patience (IA3 only) |

The checkpoint frequency differs between model architectures to balance storage costs with recovery granularity.

Sources: [configs/t5_base.json:12](), [configs/t5_large.json:16](), [configs/ia3_base.json:4,18,24-25,34](), [configs/ia3_base_fs.json:4,19]()

## Sequence and Generation Parameters

These parameters control input sequence lengths and text generation behavior.

### Sequence Length Configuration

| Parameter | Type | T5 Models | IA3 Models | Description |
|-----------|------|-----------|------------|-------------|
| `max_seq_len` | Integer | `128` | `512` | Maximum input sequence length |
| `max_gen_len` | Integer | `64` | `64` | Maximum generated sequence length |

### Generation Configuration Flow

```mermaid
graph LR
    subgraph "Input Processing"
        INPUT["Raw Text Input"]
        TOK["Tokenizer"]
        TRUNC["Truncation Logic"]
    end
    
    subgraph "Configuration Parameters"
        MSL["max_seq_len<br/>128 (T5) / 512 (IA3)"]
        MGL["max_gen_len<br/>64"]
    end
    
    subgraph "Model Processing"
        ENC["Encoder"]
        DEC["Decoder"]
        GEN["Generated Output"]
    end
    
    INPUT --> TOK
    TOK --> TRUNC
    MSL --> TRUNC
    TRUNC --> ENC
    ENC --> DEC
    MGL --> DEC
    DEC --> GEN
```

The sequence length parameters directly impact memory usage and processing time. IA3 models use longer input sequences to accommodate more complex prompts and few-shot examples.

Sources: [configs/t5_base.json:14-15](), [configs/t5_large.json:6-7](), [configs/ia3_base.json:13-14](), [configs/ia3_base_fs.json:14-15]()

## Configuration Usage Patterns

Different configuration files are designed for specific use cases in the TIES-Merging workflow.

### Training Configuration Selection

| Use Case | Configuration File | Key Characteristics |
|----------|-------------------|-------------------|
| Standard T5 Fine-tuning | `t5_base.json` | Large batch sizes, short sequences |
| Large-scale T5 Training | `t5_large.json` | Smaller batch sizes, gradient accumulation |
| Parameter-Efficient Training | `ia3_base.json` | Small batch sizes, longer sequences |
| Few-Shot Evaluation | `ia3_base_fs.json` | Few-shot seed, no dataset mixture |

### Parameter Relationships

The configurations demonstrate several important relationships:
- Larger models (T5-Large, IA3) use smaller batch sizes due to memory constraints
- IA3 configurations use longer sequences (`max_seq_len`: 512 vs 128) for complex prompts
- Checkpoint frequency is lower for IA3 models (every 1000 vs 100 batches) due to smaller model updates
- Template indices differ between architectures (`-2` for IA3, `0` for T5) based on evaluation methodology

Sources: [configs/t5_base.json:1-23](), [configs/t5_large.json:1-23](), [configs/ia3_base.json:1-35](), [configs/ia3_base_fs.json:1-33]()

---

