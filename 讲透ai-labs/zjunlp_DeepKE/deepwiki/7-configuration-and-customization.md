<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/DeepKE · page 7 Configuration and Customization · fetched 2026-11-19 -->

# Configuration and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_CNSCHEMA.md](README_CNSCHEMA.md)
- [README_CNSCHEMA_CN.md](README_CNSCHEMA_CN.md)
- [example/ae/standard/README.md](example/ae/standard/README.md)
- [example/ae/standard/README_CN.md](example/ae/standard/README_CN.md)
- [example/ae/standard/conf/model/lm.yaml](example/ae/standard/conf/model/lm.yaml)
- [example/ae/standard/predict.py](example/ae/standard/predict.py)
- [example/ae/standard/run.py](example/ae/standard/run.py)
- [example/llm/InstructKGC/README.md](example/llm/InstructKGC/README.md)
- [example/llm/InstructKGC/README_CN.md](example/llm/InstructKGC/README_CN.md)
- [example/llm/InstructKGC/ft_scripts/fine_qwen2.bash](example/llm/InstructKGC/ft_scripts/fine_qwen2.bash)
- [example/llm/InstructKGC/infer_scripts/infer_qwen2.bash](example/llm/InstructKGC/infer_scripts/infer_qwen2.bash)
- [example/llm/README.md](example/llm/README.md)
- [example/llm/README_CN.md](example/llm/README_CN.md)
- [example/llm/assets/qwen_logo.png](example/llm/assets/qwen_logo.png)
- [example/ner/standard/README.md](example/ner/standard/README.md)
- [example/ner/standard/README_CN.md](example/ner/standard/README_CN.md)
- [example/ner/standard/run_bert.py](example/ner/standard/run_bert.py)
- [example/ner/standard/w2ner/README.md](example/ner/standard/w2ner/README.md)
- [example/ner/standard/w2ner/README_CN.md](example/ner/standard/w2ner/README_CN.md)
- [example/re/prepare-data/README.md](example/re/prepare-data/README.md)
- [example/re/prepare-data/README_CN.md](example/re/prepare-data/README_CN.md)
- [example/re/prepare-data/ds_label_data.py](example/re/prepare-data/ds_label_data.py)
- [example/re/standard/README.md](example/re/standard/README.md)
- [example/re/standard/README_CN.md](example/re/standard/README_CN.md)
- [example/re/standard/conf/config.yaml](example/re/standard/conf/config.yaml)
- [example/re/standard/conf/model/lm.yaml](example/re/standard/conf/model/lm.yaml)
- [example/re/standard/conf/train.yaml](example/re/standard/conf/train.yaml)
- [example/re/standard/predict.py](example/re/standard/predict.py)
- [example/re/standard/run.py](example/re/standard/run.py)
- [pics/architectures.png](pics/architectures.png)
- [pics/logo.png](pics/logo.png)
- [pics/logo_cnschema.png](pics/logo_cnschema.png)
- [pics/logo_zju_klab.png](pics/logo_zju_klab.png)
- [src/deepke/attribution_extraction/standard/tools/dataset.py](src/deepke/attribution_extraction/standard/tools/dataset.py)
- [src/deepke/attribution_extraction/standard/utils/nnUtils.py](src/deepke/attribution_extraction/standard/utils/nnUtils.py)
- [src/deepke/relation_extraction/standard/tools/dataset.py](src/deepke/relation_extraction/standard/tools/dataset.py)
- [src/deepke/relation_extraction/standard/utils/nnUtils.py](src/deepke/relation_extraction/standard/utils/nnUtils.py)

</details>



This section provides a comprehensive overview of DeepKE's configuration system and explains how to customize the toolkit for specific knowledge extraction tasks. DeepKE uses Hydra, a flexible configuration framework, to manage different aspects of the system including data processing, model architecture, training parameters, and prediction settings.

For information about specific extraction tasks like Named Entity Recognition or Relation Extraction, see [Named Entity Recognition (NER)](#5.1) and [Relation Extraction (RE)](#5.2).

## Configuration System Overview

DeepKE uses the Hydra configuration framework to manage all configurable aspects of the system. This provides a consistent way to set parameters across different components while allowing for easy overrides through command-line arguments.

```mermaid
flowchart TB
    subgraph "Configuration System"
        config["config.yaml (Main)"]
        train["train.yaml (Training)"]
        predict["predict.yaml (Prediction)"]
        custom["custom.yaml (User-defined)"]
        model["model/*.yaml (Model-specific)"]
        
        config --> train
        config --> predict
        config --> custom
        config --> model
    end
    
    subgraph "Entry Points"
        run["run.py"]
        predict_script["predict.py"]
        finetune["finetune.py"]
    end
    
    run --> |"@hydra.main"| config
    predict_script --> |"@hydra.main"| config
    finetune --> |"@hydra.main"| config
```

Sources: [README.md:49-52](README.md), [example/ner/standard/README_CN.md:54-62](example/ner/standard/README_CN.md), [example/re/standard/README.md:50-53](example/re/standard/README.md), [example/ner/standard/run_bert.py:13-19](example/ner/standard/run_bert.py)

## Configuration File Structure

The configuration files in DeepKE follow a hierarchical structure with task-specific organization. Each task directory contains a `conf` folder with configuration files.

```mermaid
flowchart LR
    subgraph "conf/"
        config["config.yaml"]
        train["train.yaml"]
        predict["predict.yaml"]
        custom["custom.yaml"]
        
        subgraph "hydra/"
            subgraph "model/"
                bert["bert.yaml"]
                lstmcrf["lstmcrf.yaml"]
                w2ner["w2ner.yaml"]
                cnn["cnn.yaml"]
                rnn["rnn.yaml"]
                transformer["transformer.yaml"]
                capsule["capsule.yaml"]
                gcn["gcn.yaml"]
                lm["lm.yaml"]
            end
        end
        
        config --> train
        config --> predict
        config --> custom
        config --> hydra
    end
    
    subgraph "Task-specific folders"
        ner["NER configurations"]
        re["RE configurations"]
        ae["AE configurations"]
        llm["LLM configurations"]
    end
    
    config --> ner & re & ae & llm
```

Sources: [example/ner/standard/README.md:51-52](example/ner/standard/README.md), [example/re/standard/README_CN.md:45-46](example/re/standard/README_CN.md), [example/re/standard/run.py:7-10](example/re/standard/run.py)

### Core Configuration Files

1. **config.yaml**: Main configuration file that defines which model to use and other global settings
2. **train.yaml**: Contains training-specific parameters
3. **predict.yaml**: Contains prediction-specific parameters
4. **custom.yaml**: Contains user-defined parameters that override default settings

### Model-Specific Configuration Files

Located in `conf/hydra/model/`, these files contain parameters specific to each model architecture:

| Model File | Task | Description |
|------------|------|-------------|
| bert.yaml | NER, RE, AE | Configuration for BERT-based models |
| lstmcrf.yaml | NER | Configuration for BiLSTM-CRF models |
| w2ner.yaml | NER | Configuration for W2NER models |
| cnn.yaml | RE | Configuration for CNN models |
| rnn.yaml | RE | Configuration for RNN models |
| transformer.yaml | RE | Configuration for Transformer models |
| capsule.yaml | RE | Configuration for Capsule Network models |
| gcn.yaml | RE | Configuration for GCN models |
| lm.yaml | RE, AE | Configuration for language model-based approaches |

Sources: [example/ner/standard/README_CN.md:54-63](example/ner/standard/README_CN.md), [example/re/standard/README.md:68-76](example/re/standard/README.md)

## Common Configuration Parameters

### Data Parameters

```yaml
# Data paths and processing options
data_path: "data"             # Path to data directory
train_file: "train.txt"       # Training file name
valid_file: "valid.txt"       # Validation file name
test_file: "test.txt"         # Test file name
save_path: "checkpoints"      # Path to save model checkpoints
load_path: null               # Path to load a pre-trained model
```

### Model Parameters

```yaml
# Model selection and architecture
model_name: "bert"            # Model name (bert, lstmcrf, cnn, etc.)
hidden_size: 768              # Hidden layer size
dropout: 0.1                  # Dropout rate
freeze: false                 # Whether to freeze pre-trained weights
case_sensitive: true          # Whether the model is case-sensitive
```

### Training Parameters

```yaml
# Training hyperparameters
batch_size: 32                # Batch size for training
epoch: 10                     # Number of training epochs
learning_rate: 2e-5           # Learning rate
weight_decay: 0.01            # Weight decay for regularization
warmup_ratio: 0.1             # Ratio of warmup steps
max_grad_norm: 1.0            # Maximum gradient norm for clipping
seed: 1234                    # Random seed for reproducibility
use_wandb: false              # Whether to use Weights & Biases for tracking
use_multi_gpu: false          # Whether to use multiple GPUs for training
gpu_ids: "0,1,2,3"            # GPU IDs to use for multi-GPU training
show_plot: false              # Whether to visualize loss during training
```

### Prediction Parameters

```yaml
# Prediction settings
fp: "checkpoints/best_model.pth"  # Path to the model for prediction
out_path: "results"               # Path to save prediction results
max_seq_len: 128                  # Maximum sequence length
threshold: 0.5                    # Prediction threshold
```

Sources: [example/ner/standard/README.md:56-62](example/ner/standard/README.md), [example/re/standard/README_CN.md:45-46](example/re/standard/README_CN.md), [example/ner/standard/run_bert.py:125-145](example/ner/standard/run_bert.py)

## Customizing Models

DeepKE allows customization of models through configuration files without changing the code. The main ways to customize models are:

### Selecting Model Architecture

To select a model architecture, modify the `hydra/model` parameter in the `config.yaml` file:

```yaml
# In config.yaml
defaults:
  - hydra/model: bert  # Can be changed to lstmcrf, w2ner, cnn, rnn, etc.
```

### Modifying Model Parameters

Model-specific parameters can be modified in the corresponding model configuration file (`conf/hydra/model/<model_name>.yaml`):

```yaml
# Example for bert.yaml
bert:
  model_name_or_path: "bert-base-cased"  # Pre-trained model path
  cache_dir: "pretrained"                # Cache directory for pre-trained models
  max_seq_length: 128                    # Maximum sequence length
  hidden_dropout_prob: 0.1               # Hidden layer dropout probability
  attention_probs_dropout_prob: 0.1      # Attention dropout probability
```

### Using Pre-trained Models

DeepKE supports using pre-trained language models. You can specify the model path and type in the model configuration file:

```yaml
# Example for lm.yaml
lm:
  lm_file: "path/to/pretrained/model"    # Path to pre-trained model
  model_type: "bert"                     # Model type (bert, roberta, etc.)
```

Sources: [example/ner/standard/README.md:85-91](example/ner/standard/README.md), [example/re/standard/README.md:51-52](example/re/standard/README.md)

## Task-Specific Configuration

Each task in DeepKE has its own configuration specifics. The following diagram shows the key configuration components for different tasks:

```mermaid
flowchart TD
    subgraph "Task-Specific Configuration"
        ner["Named Entity Recognition (NER)"]
        re["Relation Extraction (RE)"]
        ae["Attribute Extraction (AE)"]
        ee["Event Extraction (EE)"]
        llm["LLM-based Extraction"]
    end
    
    subgraph "NER Configuration"
        ner_models["Models: BERT, BiLSTM-CRF, W2NER"]
        ner_params["Key Parameters:
        - label_scheme
        - lstm_hidden
        - word_embedding_dim
        - max_seq_length
        - case_sensitive"]
    end
    
    subgraph "RE Configuration"
        re_models["Models: CNN, RNN, Capsule, 
        GCN, Transformer, BERT"]
        re_params["Key Parameters:
        - pos_emb_dim
        - conv_filter_sizes
        - attn_heads
        - gcn_layers
        - pretrained_model_path"]
    end
    
    subgraph "AE Configuration"
        ae_models["Models: BERT, CNN"]
        ae_params["Key Parameters:
        - attribute_types
        - entity_types
        - value_types
        - max_seq_length"]
    end
    
    subgraph "LLM Configuration"
        llm_models["Models: LLaMA, ChatGLM, MOSS, etc."]
        llm_params["Key Parameters:
        - model_name
        - template
        - lora_r/lora_alpha
        - bits (for quantization)
        - max_source_length
        - max_target_length"]
    end
    
    ner --> ner_models
    ner --> ner_params
    re --> re_models
    re --> re_params
    ae --> ae_models
    ae --> ae_params
    llm --> llm_models
    llm --> llm_params
```

Sources: [example/ner/standard/README_CN.md:9-14](example/ner/standard/README_CN.md), [example/re/standard/README.md:69-76](example/re/standard/README.md), [example/llm/README.md:279-312](example/llm/README.md), [example/llm/InstructKGC/README.md:320-333](example/llm/InstructKGC/README.md)

### Named Entity Recognition (NER)

For NER tasks, key configurations include:

1. **Model Selection**: Choose between BERT, BiLSTM-CRF, or W2NER models
2. **Tokenization**: Configure tokenization settings for different languages
3. **Label Scheme**: Configure the labeling scheme (BIOES, BIO, etc.)

Tips for NER configuration:
- For BERT model with People's Daily dataset, recommended settings: `learning_rate=2e-5, num_train_epochs=10`
- For small datasets, use a smaller learning rate to avoid rapid parameter updates
- For large datasets, increase the learning rate to accelerate model convergence

Sources: [example/ner/standard/README_CN.md:92-94](example/ner/standard/README_CN.md)

### Relation Extraction (RE)

For RE tasks, key configurations include:

1. **Model Selection**: Choose between CNN, RNN, Capsule, GCN, Transformer, or BERT models
2. **Entity Handling**: Configure how entities are represented in the input
3. **Position Embeddings**: Configure position embeddings to capture relative positions

RE-specific configuration tips:
- Multi-GPU training: Set `use_multi_gpu=True` and specify `gpu_ids` in `train.yaml`
- Visualization: Set `show_plot=True` to visualize loss during training
- Sentence preprocessing: Control Chinese splitting, entity replacement options

Sources: [example/re/standard/README_CN.md:45-46](example/re/standard/README_CN.md)

### Attribute Extraction (AE)

For AE tasks, key configurations include:

1. **Model Selection**: Choose between BERT or CNN models
2. **Entity and Attribute Types**: Configure entity and attribute types
3. **Value Recognition**: Configure value extraction settings

Sources: [example/ae/standard/README.md:31-46](example/ae/standard/README.md)

### LLM-based Knowledge Extraction

For LLM-based knowledge extraction tasks:

1. **Model Selection**: Choose from LLaMA, ChatGLM, MOSS, Baichuan, etc.
2. **Fine-tuning Method**: Configure LoRA, P-Tuning, or In-Context Learning
3. **Instruction Templates**: Configure templates for different tasks
4. **Quantization**: Configure quantization settings for efficient inference

LLM-specific tips:
- Set appropriate values for `max_source_length`, `max_target_length`, and `cutoff_len` based on memory constraints
- For RTX3090, recommended batch size is 2-4 and use 4-bit quantization
- Different models require different templates (e.g., `alpaca`, `baichuan`, `llama2`)

Sources: [example/llm/README.md:325-333](example/llm/README.md), [example/llm/InstructKGC/README.md:325-331](example/llm/InstructKGC/README.md)

## Using Hydra for Advanced Configuration

DeepKE leverages Hydra's features for advanced configuration management:

### Command-line Overrides

Parameters can be overridden through command-line arguments:

```bash
python run.py learning_rate=1e-5 batch_size=16 epoch=20
```

### Configuration Composition

Hydra allows composing configurations from multiple sources:

```bash
python run.py +train=few_shot
```

This command loads the base configuration and overrides it with settings from `few_shot.yaml`.

### Multirun for Parameter Sweeps

Hydra supports parameter sweeps for hyperparameter tuning:

```bash
python run.py -m learning_rate=1e-5,2e-5,3e-5 batch_size=16,32,64
```

This runs the model with all combinations of the specified learning rates and batch sizes.

Sources: [example/ner/standard/README_CN.md:308-323](example/ner/standard/README_CN.md), [example/ner/standard/run_bert.py:13-19](example/ner/standard/run_bert.py)

## Data Configuration and Customization

DeepKE supports various data formats and preprocessing options that can be configured:

### Supported Data Formats

- **NER**: JSON, DOCX, TXT formats with word-label pairs
- **RE**: JSON, XLSX, CSV formats with sentence-relation-entity triplets
- **AE**: CSV format with sentence-attribute-entity-value quadruplets

### Data Preprocessing Options

Configure data preprocessing through parameters in configuration files:

```yaml
# Data preprocessing options
chinese_split: true           # Whether to split Chinese text
replace_entity_with_type: false  # Replace entity mentions with their types
replace_entity_with_scope: false  # Replace entity mentions with their scopes
add_special_tokens: true      # Add special tokens for pre-trained models
```

### Data Augmentation and Weak Supervision

DeepKE supports data augmentation and weak supervision through configuration:

1. **Automatic Labeling**: Configure paths to dictionaries and raw text for weak supervision
2. **Data Augmentation**: Configure augmentation strategies for low-resource scenarios

Sources: [example/ner/standard/README.md:67-81](example/ner/standard/README.md), [example/re/standard/README.md:43-48](example/re/standard/README.md)

## Best Practices and Tips

### General Configuration Tips

1. **Model Selection**: Choose the appropriate model based on your task, data size, and available resources
2. **Hyperparameter Tuning**: Use wandb for tracking and visualizing model performance during hyperparameter tuning
3. **Resource Management**: Configure batch size and sequence length based on your hardware limitations

### Memory Management

1. **Reduce Batch Size**: If encountering out-of-memory errors, reduce the batch size
2. **Model Quantization**: For large models, use quantization (e.g., set `bits=4` for 4-bit quantization)
3. **Gradient Accumulation**: Use gradient accumulation to simulate larger batch sizes

### Performance Optimization

1. **Multi-GPU Training**: Enable multi-GPU training for faster processing
2. **Learning Rate Scheduling**: Configure learning rate scheduling for better convergence
3. **Preprocessing Parallelization**: Set `preprocessing_num_workers` to use multiple workers for data preprocessing

### Common Issues and Solutions

1. **ModuleNotFoundError**: Ensure all dependencies are installed correctly
2. **CUDA Out of Memory**: Reduce batch size, sequence length, or model size
3. **Slow Online Installation**: Download pre-trained models beforehand and save them in the `pretrained` folder

Sources: [README.md:600-617](README.md), [example/ner/standard/README_CN.md:92-94](example/ner/standard/README_CN.md), [example/llm/InstructKGC/README.md:330-335](example/llm/InstructKGC/README.md)

## Configuration Examples

### Example 1: Configuring BERT for NER

```yaml
# In config.yaml
defaults:
  - hydra/model: bert

# In bert.yaml
bert:
  model_name_or_path: "bert-base-chinese"
  max_seq_length: 128
  hidden_dropout_prob: 0.1
  
# In train.yaml
batch_size: 32
learning_rate: 2e-5
num_train_epochs: 10
```

### Example 2: Configuring CNN for Relation Extraction

```yaml
# In config.yaml
defaults:
  - hydra/model: cnn

# In cnn.yaml
cnn:
  input_size: 100
  filter_sizes: [2, 3, 4, 5]
  filter_num: 200
  
# In train.yaml
batch_size: 64
learning_rate: 1e-3
num_train_epochs: 30
```

### Example 3: Configuring LoRA for LLM Fine-tuning

```yaml
# In config.yaml
model_name: "llama"
template: "alpaca"

# Training parameters
per_device_train_batch_size: 2
gradient_accumulation_steps: 4
learning_rate: 5e-5
max_source_length: 400
max_target_length: 300

# LoRA parameters
lora_r: 16
lora_alpha: 32
lora_dropout: 0.05
```

Sources: [example/ner/standard/README.md:85-91](example/ner/standard/README.md), [example/re/standard/README.md:51-53](example/re/standard/README.md), [example/llm/InstructKGC/README.md:280-311](example/llm/InstructKGC/README.md)

## Configuration for Specific Scenarios

### Low-Resource (Few-Shot) Scenario

For few-shot learning scenarios, adjust the configuration to optimize for small datasets:

```yaml
# In train.yaml for few-shot learning
batch_size: 4
learning_rate: 1e-5
num_train_epochs: 20
```

### Document-Level Scenario

For document-level tasks, configure the model to handle longer texts:

```yaml
# In config.yaml for document-level RE
max_seq_length: 512
max_entity_pair_distance: 100
```

### Multimodal Scenario

For multimodal tasks, configure both text and visual components:

```yaml
# In config.yaml for multimodal NER/RE
vision_model: "faster_rcnn"
text_model: "bert-base-uncased"
fusion_method: "concatenation"
```

Sources: [example/ner/standard/README_CN.md:307-321](example/ner/standard/README_CN.md), [example/re/standard/README_CN.md:412-434](example/re/standard/README_CN.md)

By following these configuration guidelines, you can customize DeepKE for various knowledge extraction tasks and scenarios without modifying the source code.

---

