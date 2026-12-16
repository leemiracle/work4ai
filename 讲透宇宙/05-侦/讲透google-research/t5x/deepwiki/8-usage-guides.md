<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/t5x · page 8 Usage Guides · fetched 2026-11-24 -->

# Usage Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/models.md](docs/models.md)
- [docs/usage/decoding.md](docs/usage/decoding.md)
- [docs/usage/eval.md](docs/usage/eval.md)
- [docs/usage/finetune.md](docs/usage/finetune.md)
- [docs/usage/gin.md](docs/usage/gin.md)
- [docs/usage/infer-files.md](docs/usage/infer-files.md)
- [docs/usage/infer-seqio.md](docs/usage/infer-seqio.md)
- [docs/usage/metrics.md](docs/usage/metrics.md)
- [docs/usage/partitioning.md](docs/usage/partitioning.md)
- [docs/usage/pretrain.md](docs/usage/pretrain.md)
- [t5x/configs/runs/eval.gin](t5x/configs/runs/eval.gin)
- [t5x/configs/runs/finetune.gin](t5x/configs/runs/finetune.gin)
- [t5x/configs/runs/infer.gin](t5x/configs/runs/infer.gin)
- [t5x/configs/runs/infer_from_tfexample_file.gin](t5x/configs/runs/infer_from_tfexample_file.gin)
- [t5x/configs/runs/pretrain.gin](t5x/configs/runs/pretrain.gin)

</details>



This document provides practical guides for using T5X, a framework for training, fine-tuning, evaluating, and running inference with T5 models. These guides are intended for users already familiar with basic T5X concepts who need instructions for common workflows. For a high-level overview of the repository architecture, see [Core Components](#2).

## T5X Workflow Overview

```mermaid
flowchart TD
    subgraph InputData["Input Data"]
        Tasks["SeqIO Tasks/Mixtures"]
        TFExamples["TF Example Files"]
    end

    subgraph Configuration["Configuration"]
        GinConfig["Gin Configuration"]
        ModelParams["Model Parameters"]
        DecodingParams["Decoding Parameters"]
    end

    subgraph Execution["Execution Workflows"]
        Train["Training\ntrain.py"]
        Finetune["Fine-tuning\nfinetune.gin"]
        Evaluate["Evaluation\neval.py"]
        Infer["Inference\ninfer.py"]
    end

    subgraph Output["Output"]
        Checkpoints["Model Checkpoints"]
        Metrics["Evaluation Metrics"]
        Predictions["Prediction Results"]
    end

    Tasks --> Train
    Tasks --> Finetune
    Tasks --> Evaluate
    Tasks --> Infer
    TFExamples --> Infer
    
    GinConfig --> Train
    GinConfig --> Finetune
    GinConfig --> Evaluate
    GinConfig --> Infer
    
    ModelParams --> Train
    ModelParams --> Finetune
    ModelParams --> Evaluate
    ModelParams --> Infer
    
    DecodingParams --> Infer
    DecodingParams --> Evaluate
    
    Train --> Checkpoints
    Finetune --> Checkpoints
    Evaluate --> Metrics
    Infer --> Predictions
```

Sources: [docs/usage/finetune.md](), [docs/usage/pretrain.md](), [docs/usage/eval.md](), [docs/usage/infer-seqio.md](), [docs/usage/infer-files.md]()

## 1. Training and Fine-tuning

### 1.1 Training a Model from Scratch

Training a model from scratch involves:

1. Choose a model architecture
2. Select a SeqIO Task/Mixture 
3. Configure training parameters
4. Launch training

Basic pretraining configuration example:

```gin
include 't5x/examples/t5/t5_1_1/small.gin'
include 't5x/configs/runs/pretrain.gin'

# Register necessary SeqIO Tasks/Mixtures
import t5.data.mixtures

MIXTURE_OR_TASK_NAME = "c4_v220_span_corruption"
TASK_FEATURE_LENGTHS = {"inputs": 512, "targets": 114}
TRAIN_STEPS = 1000000
DROPOUT_RATE = 0.0
BATCH_SIZE = 256
```

To launch the training:

```bash
MODEL_DIR="/tmp/pretrain-model/"
python -m t5x.train_unfragmented \
  --gin_file=path/to/config.gin \
  --gin.MODEL_DIR=\"${MODEL_DIR}\" \
  --alsologtostderr
```

Key pretraining parameters in [t5x/configs/runs/pretrain.gin]():
- `MIXTURE_OR_TASK_NAME`: Dataset and training objective
- `TASK_FEATURE_LENGTHS`: Maximum sequence lengths
- `TRAIN_STEPS`: Total training steps
- `BATCH_SIZE`: Training batch size
- `MODEL_DIR`: Directory for checkpoints and logs

Sources: [docs/usage/pretrain.md](), [t5x/configs/runs/pretrain.gin]()

### 1.2 Fine-tuning a Model

Fine-tuning adapts a pretrained model to a downstream task:

1. Choose a pretrained model and checkpoint
2. Select a SeqIO Task/Mixture for fine-tuning
3. Configure fine-tuning parameters
4. Launch fine-tuning

Example fine-tuning configuration:

```gin
include 't5x/configs/runs/finetune.gin'
include 't5x/examples/t5/t5_1_1/small.gin'

# Register necessary SeqIO Tasks/Mixtures
import t5.data.tasks

MIXTURE_OR_TASK_NAME = "wmt_t2t_ende_v003"
TASK_FEATURE_LENGTHS = {"inputs": 256, "targets": 256}
TRAIN_STEPS = 1020000  # 1M pre-trained steps + 20k fine-tuning steps
DROPOUT_RATE = 0.0
INITIAL_CHECKPOINT_PATH = "gs://t5-data/pretrained_models/t5x/t5_1_1_small/checkpoint_1000000"
LOSS_NORMALIZING_FACTOR = 233472
```

To launch fine-tuning:

```bash
MODEL_DIR="/tmp/finetune-model/"
python -m t5x.train_unfragmented \
  --gin_file=path/to/config.gin \
  --gin.MODEL_DIR=\"${MODEL_DIR}\" \
  --alsologtostderr
```

Key fine-tuning parameters defined in [t5x/configs/runs/finetune.gin]():
- `INITIAL_CHECKPOINT_PATH`: Path to pretrained checkpoint
- `TRAIN_STEPS`: Total steps including pretrained steps
- `LOSS_NORMALIZING_FACTOR`: Required when fine-tuning Mesh TensorFlow checkpoints
- `TASK_FEATURE_LENGTHS`: Input and target sequence lengths

Sources: [docs/usage/finetune.md](), [t5x/configs/runs/finetune.gin]()

### T5X Training Pipeline

```mermaid
flowchart TD
    subgraph Inputs["Inputs"]
        GinConfig["Gin Configuration Files"]
        SeqIOTasks["SeqIO Tasks/Mixtures"]
    end
    
    subgraph CoreComponents["Core Training Components"]
        DatasetConfig["utils.DatasetConfig\nData Pipeline Configuration"]
        Trainer["trainer.Trainer\nTraining Loop Manager"]
        Model["models.BaseModel\nModel Implementation"]
        Partitioner["partitioning.PjitPartitioner\nDevice Partitioning"]
        Checkpointer["utils.CheckpointConfig\nCheckpoint Management"]
    end
    
    subgraph Outputs["Outputs"]
        Checkpoints["Model Checkpoints"]
        Metrics["TensorBoard Metrics"]
    end
    
    GinConfig --> DatasetConfig
    GinConfig --> Trainer
    GinConfig --> Model
    GinConfig --> Partitioner
    GinConfig --> Checkpointer
    
    SeqIOTasks --> DatasetConfig
    
    DatasetConfig --> Trainer
    Model --> Trainer
    Partitioner --> Trainer
    Checkpointer --> Trainer
    
    Trainer --> Checkpoints
    Trainer --> Metrics
```

Sources: [docs/usage/finetune.md](), [docs/usage/pretrain.md](), [t5x/configs/runs/pretrain.gin](), [t5x/configs/runs/finetune.gin]()

## 2. Evaluation

Evaluation measures model performance on specific tasks:

1. Choose a model and checkpoint
2. Select a task for evaluation
3. Configure evaluation parameters
4. Launch evaluation

Example evaluation configuration:

```gin
include 't5x/configs/runs/eval.gin'
include 't5x/examples/t5/t5_1_1/small.gin'

# Register necessary SeqIO Tasks/Mixtures
import google_research.t5_closed_book_qa.t5_cbqa.tasks

CHECKPOINT_PATH = 'gs://t5-data/pretrained_models/t5x/flan_t5_small/checkpoint_1198000'
MIXTURE_OR_TASK_NAME = 'natural_questions_open'
```

To launch evaluation:

```bash
EVAL_OUTPUT_DIR="/tmp/model-eval/"
python -m t5x.eval_unfragmented \
  --gin_file=path/to/config.gin \
  --gin.EVAL_OUTPUT_DIR=\"${EVAL_OUTPUT_DIR}\" \
  --alsologtostderr
```

After evaluation completes, parse metrics into CSV:

```bash
python -m t5.scripts.parse_tb \
  --summary_dir="${EVAL_OUTPUT_DIR}/inference_eval" \
  --seqio_summaries \
  --out_file="${EVAL_OUTPUT_DIR}/results.csv" \
  --alsologtostderr
```

Key evaluation parameters defined in [t5x/configs/runs/eval.gin]():
- `CHECKPOINT_PATH`: Path to model checkpoint
- `MIXTURE_OR_TASK_NAME`: Task/mixture to evaluate on
- `EVAL_OUTPUT_DIR`: Directory for evaluation results

Understanding different metrics types:
- `accuracy` and `cross_ent_loss`: Token-level teacher-forced metrics on validation data
- Metrics under the `eval` section: Task-specific metrics from inference (often what you'd report)

Sources: [docs/usage/eval.md](), [t5x/configs/runs/eval.gin]()

## 3. Inference

T5X supports two main inference modes: using SeqIO Tasks/Mixtures or using TF Example files directly.

### 3.1 Inference with SeqIO Tasks

Example configuration:

```gin
include 't5x/configs/runs/infer.gin'
include 't5x/examples/t5/t5_1_1/small.gin'

CHECKPOINT_PATH = 'gs://t5-data/pretrained_models/t5x/flan_t5_small/checkpoint_1198000'
MIXTURE_OR_TASK_NAME = 'natural_questions_open'
MIXTURE_OR_TASK_MODULE = 'google_research.t5_closed_book_qa.t5_cbqa.tasks'
TASK_FEATURE_LENGTHS = {'inputs': 38, 'targets': 18}
```

Sources: [docs/usage/infer-seqio.md](), [t5x/configs/runs/infer.gin]()

### 3.2 Inference with TF Example Files

Example configuration:

```gin
include 't5x/configs/runs/infer_from_tfexample_file.gin'
include 't5x/examples/t5/t5_1_1/small.gin'

CHECKPOINT_PATH = 'gs://t5-data/pretrained_models/t5x/flan_t5_small/checkpoint_1198000'
TF_EXAMPLE_FILE_PATHS = ['/path/to/tfrecord/files/*.tfrecord']
TF_EXAMPLE_FILE_TYPE = 'tfrecord'  # Supports 'tfrecord', 'recordio', and 'sstable'
FEATURE_LENGTHS = {'inputs': 38, 'targets': 18}
create_task_from_tfexample_file.inputs_key = 'question'  # Map TF Example field to model input
```

To launch inference (for either method):

```bash
INFER_OUTPUT_DIR="/tmp/model-infer/"
python -m t5x.infer_unfragmented \
  --gin_file=path/to/config.gin \
  --gin.INFER_OUTPUT_DIR=\"${INFER_OUTPUT_DIR}\" \
  --alsologtostderr
```

Results are written as JSON files to the output directory.

Sources: [docs/usage/infer-files.md](), [t5x/configs/runs/infer_from_tfexample_file.gin]()

### Inference Pipeline

```mermaid
flowchart TD
    subgraph InputSource["Input Source"]
        SeqIO["SeqIO Tasks/Mixtures\nutils.DatasetConfig"]
        TFExamples["TF Example Files\ncreate_task_from_tfexample_file"]
    end
    
    subgraph ModelComponents["Model Components"]
        ModelConfig["Model Definition\nmodels.BaseModel"]
        Checkpoint["Checkpoint\nutils.RestoreCheckpointConfig"]
        DecodingStrategy["Decoding Strategy\ndecoding.py"]
    end
    
    subgraph InferencePipeline["Inference Pipeline"]
        InferScript["infer.py\nMain Inference Function"]
        Partitioner["partitioning.PjitPartitioner\nDevice Management"]
    end
    
    subgraph Output["Output"]
        JSONOutput["JSON Output Files"]
    end
    
    SeqIO --> InferScript
    TFExamples --> InferScript
    
    ModelConfig --> InferScript
    Checkpoint --> InferScript
    DecodingStrategy --> InferScript
    Partitioner --> InferScript
    
    InferScript --> JSONOutput
```

Sources: [docs/usage/infer-seqio.md](), [docs/usage/infer-files.md](), [t5x/configs/runs/infer.gin](), [t5x/configs/runs/infer_from_tfexample_file.gin]()

## 4. Decoding Strategies

T5X provides several decoding strategies to control sequence generation:

### 4.1 Beam Search

Configure beam search in Gin:

```gin
models.EncoderDecoderModel.predict_batch_with_aux.num_decodes = 4  # beam size
models.EncoderDecoderModel.decode_fn = @decoding.beam_search
decoding.beam_search.alpha = 0.6  # length penalty
```

### 4.2 Temperature Sampling

Configure temperature sampling in Gin:

```gin
models.EncoderDecoderModel.predict_batch_with_aux.num_decodes = 1
models.EncoderDecoderModel.decode_fn = @decoding.temperature_sample
decoding.temperature_sample:
  temperature = 0.5  # lower = more deterministic
  topk = 20  # limit sampling to top k tokens
  # topp = 0.9  # alternatively use nucleus sampling
```

Key parameters:
- `temperature`: Controls randomness (lower = more deterministic)
- `topk`: Limits sampling to top k tokens 
- `topp`: Nucleus sampling threshold (use either topk or topp, not both)
- `num_decodes`: Number of sequences to generate

Sources: [docs/usage/decoding.md]()

## 5. Model and Data Partitioning

T5X enables efficient distribution of large models across accelerator devices.

### Partitioning Architecture

```mermaid
flowchart TD
    subgraph Hardware["Hardware Configuration"]
        Devices["Accelerator Devices\nTPU/GPU"]
        Mesh["Device Mesh\njax.sharding.Mesh"]
    end
    
    subgraph PartitioningSystem["Partitioning System"]
        PjitPartitioner["partitioning.PjitPartitioner\nMain Partitioning Class"]
        LogicalRules["Logical Axis Rules\nMap model dimensions to hardware"]
        ModelParallelSubmesh["Model Parallel Submesh\nDevice subdivision"]
    end
    
    subgraph DistributionTypes["Distribution Types"]
        DataParallel["Data Parallelism\nSharded batches"]
        ModelParallel["Model Parallelism\nSharded parameters"]
        FullSharding["2D Sharding\nBoth data and model"]
    end
    
    Devices --> Mesh
    Mesh --> PjitPartitioner
    LogicalRules --> PjitPartitioner
    ModelParallelSubmesh --> PjitPartitioner
    
    PjitPartitioner --> DataParallel
    PjitPartitioner --> ModelParallel
    PjitPartitioner --> FullSharding
```

Sources: [docs/usage/partitioning.md]()

Partitioning is configured in two steps:

1. Specify logical axes names for parameter and activation arrays
2. Map logical names to physical accelerator axes

Example partitioning configuration:

```gin
partitioning.PjitPartitioner:
  num_partitions = 8  # or use model_parallel_submesh for more control
  logical_axis_rules = @partitioning.standard_logical_axis_rules()

partitioning.standard_logical_axis_rules:
  activation_partitioning_dims = 2  # 2D activation sharding
  parameter_partitioning_dims = 2  # 2D parameter sharding
```

Common partitioning strategies:
- **Data-only parallelism**: Replicate parameters, shard batch
- **Model parallelism**: Shard model parameters, replicate batch
- **Full 2D sharding**: Shard both model parameters and batch

Sources: [docs/usage/partitioning.md]()

## 6. Model Selection

T5X provides easy access to numerous pre-trained models through configuration files and checkpoints.

| Model Family | Description | Best Use Case |
|--------------|-------------|--------------|
| T5 1.1 | Improved T5 with GEGLU activation | English-language tasks |
| mT5 | Multilingual T5 | Multilingual tasks |
| ByT5 | Token-free, byte-level model | Spelling, pronunciation, morphology tasks |
| LongT5 | Specialized for long sequences | Tasks with long contexts |
| Flan-T5 | Instruction-tuned model | Few-shot learning, instruction following |

Each model is available in various sizes (Small, Base, Large, XL, XXL) with corresponding parameter counts.

To use a pre-trained model, include its configuration file and specify its checkpoint:

```gin
include 't5x/examples/t5/t5_1_1/small.gin'  # Model architecture definition
INITIAL_CHECKPOINT_PATH = "gs://t5-data/pretrained_models/t5x/t5_1_1_small/checkpoint_1000000"  # Checkpoint
```

Sources: [docs/models.md]()

## 7. Monitoring and Debugging

### 7.1 Understanding Metrics

T5X logs several metrics to TensorBoard:

- `accuracy` and `cross_ent_loss`: Token-level teacher-forced metrics (training perspective)
- Metrics under `eval` section: Task-specific metrics (usually what to report)

Dataset splits used for different metrics:
- `train`: The main training dataset
- `training_eval`: Runs teacher-forcing on validation split for tracking training signals
- `infer_eval`: Runs full inference (not teacher-forced) for proper metrics calculation

### 7.2 Launching TensorBoard

```bash
tensorboard --logdir=/path/to/model_dir
```

### 7.3 Parsing Metrics to CSV

```bash
python -m t5.scripts.parse_tb \
  --summary_dir="${OUTPUT_DIR}/inference_eval" \
  --seqio_summaries \
  --out_file="${OUTPUT_DIR}/results.csv" \
```

Sources: [docs/usage/finetune.md](), [docs/usage/eval.md]()

---

