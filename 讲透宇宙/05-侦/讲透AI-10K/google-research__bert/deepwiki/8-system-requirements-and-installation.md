<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/bert · page 8 System Requirements and Installation · fetched 2026-11-19 -->

# System Requirements and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



## Purpose and Scope

This document outlines the system requirements for running BERT (Bidirectional Encoder Representations from Transformers) and provides detailed installation instructions. It covers hardware requirements, software dependencies, and configuration guidelines for different deployment scenarios. For information about the BERT model architecture, see [Core Model Architecture](#2), and for information about pre-training BERT, see [Pre-training BERT](#6).

## System Requirements

### Hardware Requirements

BERT has different hardware requirements depending on the model size and the task you're performing. The following diagram illustrates the relationship between BERT models and hardware requirements:

```mermaid
flowchart TD
    A["Hardware Requirements"]
    
    A --> B["CPU"]
    A --> C["GPU"]
    A --> D["Cloud TPU"]
    
    B --> B1["All BERT models<br>Lower performance<br>Suitable for inference"]
    
    C --> C1["BERT-Base Models"]
    C --> C2["BERT-Large Models<br>(Limited capabilities)"]
    
    C1 --> C11["Min 12GB RAM<br>Fine-tuning & Feature Extraction"]
    C2 --> C21["Min 16GB RAM<br>Small batch sizes only"]
    
    D --> D1["BERT-Large Models"]
    D1 --> D11["64GB RAM<br>Full fine-tuning<br>Pre-training"]
    
    style B1 stroke-width:1px
    style C11 stroke-width:1px
    style C21 stroke-width:1px
    style D11 stroke-width:1px
```

The following table shows the maximum batch sizes for different BERT models and sequence lengths on a single Titan X GPU (12GB RAM):

| Model | Sequence Length | Max Batch Size |
|-------|----------------|----------------|
| BERT-Base | 64 | 64 |
| BERT-Base | 128 | 32 |
| BERT-Base | 256 | 16 |
| BERT-Base | 320 | 14 |
| BERT-Base | 384 | 12 |
| BERT-Base | 512 | 6 |
| BERT-Large | 64 | 12 |
| BERT-Large | 128 | 6 |
| BERT-Large | 256 | 2 |
| BERT-Large | 320 | 1 |
| BERT-Large | 384 | 0 (OOM) |
| BERT-Large | 512 | 0 (OOM) |

Sources: [README.md:692-708]()

### Software Requirements

BERT has the following software dependencies:

```mermaid
flowchart LR
    A["BERT Software<br>Dependencies"]
    
    A --> B["Core Requirements"]
    A --> C["Optional Components"]
    
    B --> B1["TensorFlow 1.11.0"]
    B --> B2["Python 2.x/3.x"]
    
    C --> C1["Cloud TPU API<br>(for TPU usage)"]
    C --> C2["TensorFlow Hub<br>(for hub modules)"]
    
    style B1 stroke-width:1px
    style B2 stroke-width:1px
```

- **TensorFlow**: The codebase was tested with TensorFlow 1.11.0
- **Python**: Compatible with both Python 2 and Python 3 (more thoroughly tested with Python 2)
- **Cloud TPU API**: Required only if using Cloud TPUs
- **TensorFlow Hub**: Required only if using the TF Hub integration

Sources: [README.md:384-386]()

## Installation Steps

### Setting up the Environment

Follow these steps to set up BERT on your system:

```mermaid
flowchart TD
    A["BERT Installation Process"]
    
    A --> B["1. Clone Repository"]
    B --> C["2. Set Up Python Environment"]
    C --> D["3. Install Dependencies"]
    D --> E["4. Download Pre-trained Models"]
    E --> F["5. Verify Installation"]
    
    B --> B1["git clone https://github.com/google-research/bert.git"]
    C --> C1["Create virtual environment<br>Install Python"]
    D --> D1["pip install tensorflow==1.11.0"]
    E --> E1["Download model files<br>from Google Storage"]
    F --> F1["Run simple inference test"]
    
    style B1 stroke-width:1px
    style C1 stroke-width:1px
    style D1 stroke-width:1px
    style E1 stroke-width:1px
    style F1 stroke-width:1px
```

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/google-research/bert.git
   cd bert
   ```

2. **Set Up Python Environment**:
   It's recommended to use a virtual environment:
   ```bash
   # For Python 3
   python3 -m venv bert-env
   source bert-env/bin/activate

   # For Python 2
   virtualenv bert-env
   source bert-env/bin/activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install tensorflow==1.11.0
   ```

4. **Download Pre-trained Models**:
   Download the pre-trained BERT model of your choice. The models are available as .zip files that contain:
   - TensorFlow checkpoint (`bert_model.ckpt`)
   - Vocabulary file (`vocab.txt`)
   - Configuration file (`bert_config.json`)

   Common model options include:

   | Model | Description | Size |
   |-------|-------------|------|
   | [BERT-Base, Uncased](https://storage.googleapis.com/bert_models/2018_10_18/uncased_L-12_H-768_A-12.zip) | 12-layer, 768-hidden, 12-heads | 110M parameters |
   | [BERT-Large, Uncased](https://storage.googleapis.com/bert_models/2018_10_18/uncased_L-24_H-1024_A-16.zip) | 24-layer, 1024-hidden, 16-heads | 340M parameters |
   | [BERT-Base, Cased](https://storage.googleapis.com/bert_models/2018_10_18/cased_L-12_H-768_A-12.zip) | 12-layer, 768-hidden, 12-heads | 110M parameters |
   | [BERT-Large, Cased](https://storage.googleapis.com/bert_models/2018_10_18/cased_L-24_H-1024_A-16.zip) | 24-layer, 1024-hidden, 16-heads | 340M parameters |
   | [BERT-Base, Multilingual Cased](https://storage.googleapis.com/bert_models/2018_11_23/multi_cased_L-12_H-768_A-12.zip) | 104 languages, 12-layer, 768-hidden, 12-heads | 110M parameters |
   | [BERT-Base, Chinese](https://storage.googleapis.com/bert_models/2018_11_03/chinese_L-12_H-768_A-12.zip) | Chinese Simplified and Traditional, 12-layer, 768-hidden, 12-heads | 110M parameters |

   After downloading, extract the files to a directory of your choice.

Sources: [README.md:344-365]()

## Configuration for Different Environments

### Running on CPU/GPU

By default, BERT will use available GPUs for training and inference. No special configuration is required for GPU usage if you have properly installed TensorFlow with GPU support.

### Running on Cloud TPUs

To use Cloud TPUs with BERT, add the following flags to your command:

```bash
--use_tpu=True \
--tpu_name=$TPU_NAME
```

When using Cloud TPUs, you'll need to store the pre-trained models and output directories on Google Cloud Storage:

```bash
--output_dir=gs://some_bucket/my_output_dir/
```

Pre-trained models can be found in Google Cloud Storage at `gs://bert_models/2018_10_18/`.

Sources: [README.md:391-422]()

## Memory Considerations and Optimization

### Memory Usage Factors

The primary factors affecting memory usage in BERT are:

```mermaid
flowchart TD
    A["Memory Usage<br>Factors"]
    
    A --> B["max_seq_length"]
    A --> C["train_batch_size"]
    A --> D["Model Type"]
    A --> E["Optimizer"]
    
    B --> B1["Shorter sequences<br>use less memory"]
    C --> C1["Smaller batches<br>use less memory"]
    D --> D1["BERT-Base vs BERT-Large"]
    E --> E1["Adam requires more<br>memory than others"]
    
    style B1 stroke-width:1px
    style C1 stroke-width:1px
    style D1 stroke-width:1px
    style E1 stroke-width:1px
```

1. **`max_seq_length`**: Shorter sequence lengths significantly reduce memory usage
2. **`train_batch_size`**: Memory usage is directly proportional to batch size
3. **Model type**: BERT-Large requires more memory than BERT-Base
4. **Optimizer**: The Adam optimizer used by default requires additional memory for momentum vectors

Sources: [README.md:673-689]()

### Handling Out-of-Memory Issues

If you encounter out-of-memory issues, try these solutions:

1. **Reduce sequence length**: Use the smallest `max_seq_length` that works for your task
2. **Reduce batch size**: Lower the `train_batch_size` parameter
3. **Use BERT-Base instead of BERT-Large**: For many tasks, BERT-Base provides good results
4. **Consider feature extraction**: Instead of fine-tuning the full model, use BERT as a feature extractor

Sources: [README.md:667-729]()

## Verification and Testing

After installation, you can verify your setup by running a simple classification example on the MRPC dataset:

```bash
export BERT_BASE_DIR=/path/to/bert/uncased_L-12_H-768_A-12
export GLUE_DIR=/path/to/glue

python run_classifier.py \
  --task_name=MRPC \
  --do_eval=true \
  --data_dir=$GLUE_DIR/MRPC \
  --vocab_file=$BERT_BASE_DIR/vocab.txt \
  --bert_config_file=$BERT_BASE_DIR/bert_config.json \
  --init_checkpoint=$BERT_BASE_DIR/bert_model.ckpt \
  --max_seq_length=128 \
  --output_dir=/tmp/mrpc_output/
```

If the evaluation runs successfully, your installation is working correctly.

Sources: [README.md:432-462]()

## Troubleshooting

### Common Issues

1. **TensorFlow version incompatibility**: Ensure you're using TensorFlow 1.11.0
2. **Out-of-memory errors**: Reduce batch size or sequence length
3. **CUDA/GPU issues**: Make sure your CUDA and cuDNN versions are compatible with TensorFlow 1.11.0
4. **Cloud TPU access**: Verify your GCP permissions and TPU availability

### GPU Memory Errors

If you see out-of-memory errors when using a GPU, especially with BERT-Large models, consider:

1. Using Cloud TPUs if possible
2. Extracting features instead of fine-tuning
3. Using gradient accumulation (not implemented in the current release)
4. Gradient checkpointing (not implemented in the current release)

Sources: [README.md:712-729]()

## Next Steps

After successful installation, you can:

1. Fine-tune BERT for classification tasks - see [Fine-tuning BERT](#4)
2. Use BERT for question answering with SQuAD - see [Question Answering](#4.2)
3. Extract features from BERT - see [Feature Extraction](#5)
4. Pre-train BERT on your own corpus - see [Pre-training BERT](#6)

Sources: [README.md:374-389](), [README.md:731-763]()