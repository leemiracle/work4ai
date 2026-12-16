<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/albert · page 6 Model Export and Serving · fetched 2026-11-24 -->

# Model Export and Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [albert_glue_fine_tuning_tutorial.ipynb](albert_glue_fine_tuning_tutorial.ipynb)
- [export_checkpoints.py](export_checkpoints.py)
- [export_to_tfhub.py](export_to_tfhub.py)

</details>



This document explains how to export trained ALBERT models for deployment and inference. The ALBERT repository provides two primary methods for exporting models: as TensorFlow Hub modules and as standard TensorFlow checkpoints. This guide covers how to use both methods and how to integrate exported models into applications.

## Overview of Export Options

ALBERT models can be exported using two approaches, each with different use cases:

```mermaid
flowchart TD
    TrainedModel["Trained ALBERT Model"] --> ExportTFHub["export_to_tfhub.py"]
    TrainedModel --> ExportCheckpoints["export_checkpoints.py"]
    
    ExportTFHub --> TFHubModule["TF-Hub Module"]
    ExportCheckpoints --> TFCheckpoint["TensorFlow Checkpoint"]
    
    TFHubModule --> TFHubFineTuning["Fine-tuning via TF-Hub API"]
    TFHubModule --> TFHubInference["Direct inference via module signatures"]
    
    TFCheckpoint --> CheckpointFineTuning["Custom fine-tuning"]
    TFCheckpoint --> CheckpointInference["Custom model loading and inference"]
```

Sources: [export_to_tfhub.py](), [export_checkpoints.py]()

## Exporting to TensorFlow Hub

TensorFlow Hub provides a platform for sharing pre-trained models. The `export_to_tfhub.py` script converts ALBERT checkpoints into TF-Hub modules that can be easily integrated into TensorFlow projects.

### How to Export to TF-Hub

To export an ALBERT model to TF-Hub, use the following command:

```bash
python -m albert.export_to_tfhub \
  --albert_directory=/path/to/albert/model \
  --checkpoint_name=model.ckpt-best \
  --export_path=/path/to/export \
  --do_lower_case=true \
  --use_einsum=true
```

Parameters:
- `albert_directory`: Directory containing the ALBERT model files (includes configuration and checkpoint)
- `checkpoint_name`: Name of the checkpoint to export (default: "model.ckpt-best")
- `export_path`: Path where the TF-Hub module will be saved
- `do_lower_case`: Whether to lower case the input text
- `use_einsum`: Whether to use tf.einsum or tf.reshape+tf.matmul for dense layers (must be False for TFLite compatibility)

Sources: [export_to_tfhub.py:191-201]()

### Structure of the TF-Hub Module

The exported TF-Hub module contains several components:

```mermaid
flowchart TD
    subgraph "TF-Hub Module"
        ModuleVars["Module Variables"] --> Signatures["Signatures"]
        ModuleVars --> Assets["Assets"]
        
        Signatures --> TokensSig["tokens Signature"]
        Signatures --> SopSig["sop Signature"] 
        Signatures --> MlmSig["mlm Signature"]
        Signatures --> TokenizationSig["tokenization_info Signature"]
        
        Assets --> ConfigFile["config_file (albert_config.json)"]
        Assets --> VocabModel["vocab_model (30k-clean.model)"]
        Assets --> VocabFile["vocab_file (30k-clean.vocab)"]
    end
```

The module includes four signatures for different use cases:

1. **tokens signature**: Used for general embedding purposes
   - Inputs: `input_ids`, `input_mask`, `segment_ids`
   - Outputs: `sequence_output`, `pooled_output`

2. **sop signature**: For sentence order prediction
   - Inputs: `input_ids`, `input_mask`, `segment_ids`
   - Outputs: `sequence_output`, `pooled_output`, `sop_log_probs`

3. **mlm signature**: For masked language modeling
   - Inputs: `input_ids`, `input_mask`, `segment_ids`, `mlm_positions`
   - Outputs: `sequence_output`, `pooled_output`, `mlm_logits`

4. **tokenization_info signature**: Provides tokenization information
   - Outputs: `vocab_file`, `do_lower_case`

Sources: [export_to_tfhub.py:114-189]()

### Using the TF-Hub Module

Here's how to use the exported TF-Hub module in your code:

```python
import tensorflow as tf
import tensorflow_hub as hub

# Load the module with appropriate tags
tags = set()
if is_training:
    tags.add("train")
albert_module = hub.Module("https://tfhub.dev/google/albert_base/1", tags=tags, trainable=True)

# Prepare inputs
albert_inputs = dict(
    input_ids=input_ids,
    input_mask=input_mask,
    segment_ids=segment_ids
)

# Get embeddings using the "tokens" signature
albert_outputs = albert_module(
    inputs=albert_inputs,
    signature="tokens",
    as_dict=True
)

# Access outputs
sequence_output = albert_outputs["sequence_output"]  # Token-level embeddings
pooled_output = albert_outputs["pooled_output"]      # Sentence-level embedding
```

Sources: [README.md:101-121]()

## Exporting as TensorFlow Checkpoints

The repository also provides the `export_checkpoints.py` script for exporting ALBERT models as standard TensorFlow checkpoints. This approach is useful for more direct control over the model variables.

### How to Export Checkpoints

To export an ALBERT model as a checkpoint, use:

```bash
python -m albert.export_checkpoints \
  --albert_directory=/path/to/albert/model \
  --checkpoint_name=model.ckpt-best \
  --export_path=/path/to/export \
  --do_lower_case=true
```

Parameters:
- `albert_directory`: Directory containing ALBERT model files
- `checkpoint_name`: Name of the checkpoint to export (default: "model.ckpt-best")
- `export_path`: Path where the checkpoint will be saved
- `do_lower_case`: Whether the model uses lowercase inputs

Sources: [export_checkpoints.py:147-157]()

### Structure of the Exported Checkpoint

The exported checkpoint includes:
- ALBERT model variables
- MLM prediction head
- Sentence order prediction head

The export process removes optimizer-specific variables (like LAMB optimizer states) for a cleaner checkpoint.

Sources: [export_checkpoints.py:151-156]()

### Using the Exported Checkpoint

To use the exported checkpoint:

```mermaid
flowchart TD
    LoadConfig["Load AlbertConfig"] --> CreateModel["Create AlbertModel"]
    CreateModel --> InitFromCheckpoint["Initialize from checkpoint"]
    InitFromCheckpoint --> CreateSession["Create TensorFlow session"]
    CreateSession --> RunModel["Run inference"]
    
    subgraph "Inference Process"
        direction LR
        RawText["Raw text"] --> Tokenize["Tokenize input"]
        Tokenize --> CreateFeatures["Create features"]
        CreateFeatures --> ModelInference["Model inference"]
        ModelInference --> ProcessOutputs["Process outputs"]
    end
```

Example code for loading and using a checkpoint:

```python
import tensorflow as tf
from albert import modeling

# Load configuration
albert_config = modeling.AlbertConfig.from_json_file('/path/to/albert_config.json')

# Create model
input_ids = tf.placeholder(tf.int32, [None, None])
input_mask = tf.placeholder(tf.int32, [None, None])
segment_ids = tf.placeholder(tf.int32, [None, None])

model = modeling.AlbertModel(
    config=albert_config,
    is_training=False,
    input_ids=input_ids,
    input_mask=input_mask,
    token_type_ids=segment_ids,
    use_one_hot_embeddings=False
)

# Initialize from checkpoint
tvars = tf.trainable_variables()
init_checkpoint = '/path/to/exported/checkpoint'
(assignment_map, _) = modeling.get_assignment_map_from_checkpoint(tvars, init_checkpoint)
tf.train.init_from_checkpoint(init_checkpoint, assignment_map)

# Create session and run inference
with tf.Session() as sess:
    sess.run(tf.global_variables_initializer())
    # Run inference
    outputs = sess.run(
        [model.get_sequence_output(), model.get_pooled_output()],
        feed_dict={
            input_ids: [...],
            input_mask: [...],
            segment_ids: [...]
        }
    )
```

Sources: [export_checkpoints.py:107-143]()

## Available Pre-trained Models

The ALBERT repository provides several pre-trained models that can be downloaded and used directly:

### Version 2 Models (Recommended)

| Model | Tar File | TF-Hub |
|-------|----------|--------|
| Base | [Tar file](https://storage.googleapis.com/albert_models/albert_base_v2.tar.gz) | [TF-Hub](https://tfhub.dev/google/albert_base/3) |
| Large | [Tar file](https://storage.googleapis.com/albert_models/albert_large_v2.tar.gz) | [TF-Hub](https://tfhub.dev/google/albert_large/3) |
| Xlarge | [Tar file](https://storage.googleapis.com/albert_models/albert_xlarge_v2.tar.gz) | [TF-Hub](https://tfhub.dev/google/albert_xlarge/3) |
| Xxlarge | [Tar file](https://storage.googleapis.com/albert_models/albert_xxlarge_v2.tar.gz) | [TF-Hub](https://tfhub.dev/google/albert_xxlarge/3) |

### Version 1 Models

| Model | Tar File | TF-Hub |
|-------|----------|--------|
| Base | [Tar file](https://storage.googleapis.com/albert_models/albert_base_v1.tar.gz) | [TF-Hub](https://tfhub.dev/google/albert_base/1) |
| Large | [Tar file](https://storage.googleapis.com/albert_models/albert_large_v1.tar.gz) | [TF-Hub](https://tfhub.dev/google/albert_large/1) |
| Xlarge | [Tar file](https://storage.googleapis.com/albert_models/albert_xlarge_v1.tar.gz) | [TF-Hub](https://tfhub.dev/google/albert_xlarge/1) |
| Xxlarge | [Tar file](https://storage.googleapis.com/albert_models/albert_xxlarge_v1.tar.gz) | [TF-Hub](https://tfhub.dev/google/albert_xxlarge/1) |

### Chinese Models

| Model | Download Link |
|-------|--------------|
| Base | [Tar file](https://storage.googleapis.com/albert_models/albert_base_zh.tar.gz) |
| Large | [Tar file](https://storage.googleapis.com/albert_models/albert_large_zh.tar.gz) |
| Xlarge | [Tar file](https://storage.googleapis.com/albert_models/albert_xlarge_zh.tar.gz) |
| Xxlarge | [Tar file](https://storage.googleapis.com/albert_models/albert_xxlarge_zh.tar.gz) |

Sources: [README.md:24-28](), [README.md:92-99]()

## Using Pre-trained Models in Fine-tuning Scripts

Most fine-tuning scripts in the repository support using TF-Hub modules via the `--albert_hub_module_handle` flag. This allows you to fine-tune a pre-trained model directly from TF-Hub without manually downloading it.

Example for GLUE tasks:

```bash
python -m albert.run_classifier \
  --data_dir=... \
  --output_dir=... \
  --albert_hub_module_handle=https://tfhub.dev/google/albert_base/3 \
  --spm_model_file=from_tf_hub \
  --do_train \
  --do_eval \
  --do_predict \
  --do_lower_case \
  --max_seq_length=128 \
  --optimizer=adamw \
  --task_name=MNLI \
  --warmup_step=1000 \
  --learning_rate=3e-5 \
  --train_step=10000 \
  --save_checkpoints_steps=100 \
  --train_batch_size=128
```

When using a TF-Hub module, you can specify `--spm_model_file=from_tf_hub` to use the SentencePiece model included in the TF-Hub module.

Sources: [README.md:184-186](), [albert_glue_fine_tuning_tutorial.ipynb:279-297]()

## End-to-End Fine-tuning Example

The repository includes a Colab notebook (`albert_glue_fine_tuning_tutorial.ipynb`) that demonstrates end-to-end fine-tuning of ALBERT models on GLUE tasks using TF-Hub. This notebook covers:

1. Setting up a TPU environment
2. Importing ALBERT modules
3. Preparing data and selecting a model
4. Running fine-tuning using a TF-Hub module

This notebook serves as a practical example of using exported ALBERT models for downstream tasks.

Sources: [albert_glue_fine_tuning_tutorial.ipynb]()

## Common Issues and Troubleshooting

### TFLite Compatibility

If you plan to use your model with TensorFlow Lite, make sure to set the `--use_einsum=False` flag when exporting to TF-Hub. This replaces einsum operations with reshape and matmul operations that are compatible with TFLite.

Sources: [export_to_tfhub.py:41-45]()

### Finding the SentencePiece Model

The SentencePiece model file is included in the TF-Hub module as an asset. When using a TF-Hub module for fine-tuning, you can specify `--spm_model_file=from_tf_hub` to use the included model. If using the model tar files, the SentencePiece model can be found as `30k-clean.model` in the extracted directory.

Sources: [README.md:188-189]()