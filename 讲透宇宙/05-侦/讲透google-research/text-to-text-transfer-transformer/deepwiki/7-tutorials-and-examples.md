<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/text-to-text-transfer-transformer · page 7 Tutorials and Examples · fetched 2026-11-24 -->

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/t5-trivia.ipynb](notebooks/t5-trivia.ipynb)

</details>



This page provides practical guides, tutorials, and examples for using the T5 (Text-to-Text Transfer Transformer) framework. These resources are designed to help users get started with T5, understand its capabilities, and learn how to implement specific use cases. For detailed information about the underlying architectural components, see [Data Processing System](#2) and [Model Components](#3).

## Interactive Tutorials

T5 provides interactive Colab notebooks that allow you to experiment with the framework without needing to set up your own infrastructure.

### T5 Trivia Notebook

The most comprehensive tutorial is the T5 Trivia notebook, which demonstrates how to fine-tune a pre-trained T5 model on closed-book question answering tasks. This notebook covers:

- Creating and preprocessing custom datasets (Natural Questions and TriviaQA)
- Defining new tasks and mixtures
- Fine-tuning pre-trained T5 models on a free Cloud TPU
- Evaluating model performance
- Running inference on new questions
- Exporting models for deployment

You can access this tutorial via the following link: [t5-trivia.ipynb](https://colab.research.google.com/github/google-research/text-to-text-transfer-transformer/blob/main/notebooks/t5-trivia.ipynb)

#### Workflow Diagram

```mermaid
flowchart LR
    subgraph "Data Preparation"
        Raw["Raw Datasets"] --> Process["Preprocess Data"]
        Process --> Tasks["Define Tasks"]
        Tasks --> Mixture["Create Mixture"]
    end
    
    subgraph "Model Training"
        Mixture --> Finetune["Fine-tune Model"]
        PretrainedModel["Pre-trained T5 Model"] --> Finetune
    end
    
    subgraph "Evaluation & Inference"
        Finetune --> Eval["Evaluate Model"]
        Finetune --> Predict["Predict on New Data"]
        Finetune --> Export["Export SavedModel"]
    end

    style Raw fill:white,stroke:black
    style Process fill:white,stroke:black
    style Tasks fill:white,stroke:black
    style Mixture fill:white,stroke:black
    style PretrainedModel fill:white,stroke:black
    style Finetune fill:white,stroke:black
    style Eval fill:white,stroke:black
    style Predict fill:white,stroke:black
    style Export fill:white,stroke:black
```

Sources: [notebooks/t5-trivia.ipynb:54-99](), [notebooks/t5-trivia.ipynb:724-735](), [notebooks/t5-trivia.ipynb:844-869](), [notebooks/t5-trivia.ipynb:903-920](), [notebooks/t5-trivia.ipynb:1175-1215](), [notebooks/t5-trivia.ipynb:1244-1261]()

### T5 Deploy Notebook

There is also a notebook demonstrating how to export a T5 model and package it in a Docker image for serving:

[t5-deploy.ipynb](https://colab.research.google.com/github/google-research/text-to-text-transfer-transformer/blob/main/notebooks/t5-deploy.ipynb)

Sources: [README.md:331-342]()

## Command-Line Examples

The following examples show how to use the T5 framework from the command line for common tasks.

### Training a Model from Scratch

To train a model from scratch on a specific task, use the following command:

```bash
t5_mesh_transformer  \
  --tpu="${TPU_NAME}" \
  --gcp_project="${PROJECT}" \
  --tpu_zone="${ZONE}" \
  --model_dir="${MODEL_DIR}" \
  --t5_tfds_data_dir="${DATA_DIR}" \
  --gin_file="dataset.gin" \
  --gin_file="models/bi_v1.gin" \
  --gin_param="utils.tpu_mesh_shape.model_parallelism = 1" \
  --gin_param="utils.tpu_mesh_shape.tpu_topology = '${TPU_SIZE}'" \
  --gin_param="MIXTURE_NAME = 'glue_mrpc_v002'"
```

Sources: [README.md:188-204]()

### Fine-Tuning a Pre-trained Model

To fine-tune one of the pre-trained T5 models:

```bash
t5_mesh_transformer  \
  --tpu="${TPU_NAME}" \
  --gcp_project="${PROJECT}" \
  --tpu_zone="${ZONE}" \
  --model_dir="${MODEL_DIR}" \
  --t5_tfds_data_dir="${DATA_DIR}" \
  --gin_file="dataset.gin" \
  --gin_param="utils.tpu_mesh_shape.model_parallelism = 1" \
  --gin_param="utils.tpu_mesh_shape.tpu_topology = '${TPU_SIZE}'" \
  --gin_param="MIXTURE_NAME = 'glue_mrpc_v002'" \
  --gin_file="gs://t5-data/pretrained_models/small/operative_config.gin"
```

Sources: [README.md:221-232]()

### Evaluating a Model

To evaluate a model on a specific task:

```bash
t5_mesh_transformer \
  --tpu="${TPU_NAME}" \
  --gcp_project="${PROJECT}" \
  --tpu_zone="${ZONE}" \
  --model_dir="${MODEL_DIR}" \
  --gin_file="${MODEL_DIR}/operative_config.gin" \
  --t5_tfds_data_dir=${DATA_DIR} \
  --gin_file="eval.gin" \
  --gin_file="beam_search.gin" \
  --gin_param="run.dataset_split = 'validation'" \
  --gin_param="utils.tpu_mesh_shape.tpu_topology = '${TPU_SIZE}'" \
  --gin_param="MIXTURE_NAME = 'glue_mrpc_v002'" \
  --gin_param="eval_checkpoint_step = 'all'"
```

Sources: [README.md:266-282]()

### Generating Predictions

To generate predictions from a trained model:

```bash
t5_mesh_transformer \
  --tpu="${TPU_NAME}" \
  --gcp_project="${PROJECT}" \
  --tpu_zone="${ZONE}" \
  --model_dir="${MODEL_DIR}" \
  --gin_file="${MODEL_DIR}/operative_config.gin" \
  --gin_file="infer.gin" \
  --gin_file="sample_decode.gin" \
  --gin_param="input_filename = '/path/to/inputs.txt'" \
  --gin_param="output_filename = '/tmp/outputs.txt'" \
  --gin_param="utils.tpu_mesh_shape.tpu_topology = '${TPU_SIZE}'" \
  --gin_param="infer_checkpoint_step = 'all'"
```

Sources: [README.md:297-310]()

### Exporting a SavedModel

To export a trained model as a SavedModel:

```bash
t5_mesh_transformer \
  --gcp_project="${PROJECT}" \
  --tpu_zone="${ZONE}" \
  --model_dir="${MODEL_DIR}" \
  --use_model_api \
  --mode="export_predict" \
  --export_dir="/path/to/export/dir"
```

Sources: [README.md:324-332]()

### Using GPU Instead of TPU

For users who wish to use GPUs instead of TPUs:

```bash
t5_mesh_transformer  \
  --model_dir="${MODEL_DIR}" \
  --t5_tfds_data_dir="${DATA_DIR}" \
  --gin_file="dataset.gin" \
  --gin_param="utils.run.mesh_shape = 'model:3,batch:2'" \
  --gin_param="utils.run.mesh_devices = ['gpu:0','gpu:1','gpu:2','gpu:3','gpu:4','gpu:5']" \
  --gin_param="MIXTURE_NAME = 'glue_mrpc_v002'" \
  --gin_file="gs://t5-data/pretrained_models/small/operative_config.gin"
```

Sources: [README.md:350-358]()

## Task and Mixture Creation

T5 allows you to define custom tasks and combine them into mixtures for multi-task learning. The following diagram illustrates the components involved in task creation and their relationships to the T5 code entities:

```mermaid
graph TD
    subgraph "Task Definition Flow"
        DSF["dataset_fn()"] --> Task["seqio.Task"]
        PP1["Preprocessor 1"] --> Task
        PP2["Preprocessor 2"] --> Task
        SPM["SentencePiece Model"] --> Task
        MF["Metric Function"] --> Task
        Task --> TR["seqio.TaskRegistry"]
    end

    subgraph "Mixture Creation Flow"
        Task1["Task 1"] --> Mix["seqio.Mixture"]
        Task2["Task 2"] --> Mix
        Rate["Mixing Rate"] --> Mix
        Mix --> MR["seqio.MixtureRegistry"]
    end

    subgraph "Model Usage"
        TR --> Model["t5.models.MtfModel"]
        MR --> Model
        Model --> Train["model.train()"]
        Model --> Finetune["model.finetune()"]
        Model --> Evaluate["model.eval()"]
        Model --> Predict["model.predict()"]
    end

    style DSF fill:white,stroke:black
    style PP1 fill:white,stroke:black
    style PP2 fill:white,stroke:black
    style SPM fill:white,stroke:black
    style MF fill:white,stroke:black
    style Task fill:white,stroke:black
    style TR fill:white,stroke:black
    style Task1 fill:white,stroke:black
    style Task2 fill:white,stroke:black
    style Rate fill:white,stroke:black
    style Mix fill:white,stroke:black
    style MR fill:white,stroke:black
    style Model fill:white,stroke:black
    style Train fill:white,stroke:black
    style Finetune fill:white,stroke:black
    style Evaluate fill:white,stroke:black
    style Predict fill:white,stroke:black
```

Sources: [README.md:40-56](), [README.md:76-78](), [notebooks/t5-trivia.ipynb:447-476](), [notebooks/t5-trivia.ipynb:730-735]()

### Task Examples

#### Example 1: TFDS Dataset Task

Creating a task from a TensorFlow Datasets source:

```python
seqio.TaskRegistry.add(
    "triviaqa_context_free",
    source=seqio.TfdsDataSource(
        tfds_name="trivia_qa/unfiltered.nocontext:1.1.0",
        tfds_data_dir=DATA_DIR),
    preprocessors=[
        tiviaqa_extract_qa,
        trivia_preprocessor,
        seqio.preprocessors.tokenize_and_append_eos,
    ],
    postprocess_fn=t5.data.postprocessors.lower_text,
    metric_fns=[t5.evaluation.metrics.accuracy],
    output_features=DEFAULT_OUTPUT_FEATURES,
)
```

Sources: [notebooks/t5-trivia.ipynb:685-699]()

#### Example 2: Custom Dataset Function Task

Creating a task from a custom dataset function:

```python
seqio.TaskRegistry.add(
    "nq_context_free",
    source=seqio.FunctionDataSource(
        dataset_fn=nq_dataset_fn,
        splits=["train", "validation"],
        num_input_examples=num_nq_examples),
    preprocessors=[
        trivia_preprocessor,
        seqio.preprocessors.tokenize_and_append_eos,
    ],
    postprocess_fn=t5.data.postprocessors.lower_text,
    metric_fns=[t5.evaluation.metrics.accuracy],
    output_features=DEFAULT_OUTPUT_FEATURES,
)
```

Sources: [notebooks/t5-trivia.ipynb:457-476]()

### Mixture Example

Creating a mixture that combines multiple tasks:

```python
seqio.MixtureRegistry.add(
    "trivia_all",
    ["nq_context_free", "triviaqa_context_free"],
     default_rate=1.0
)
```

Sources: [notebooks/t5-trivia.ipynb:730-735]()

## Code Entity Mapping

The following diagram maps tutorial examples to their corresponding T5 code entities, helping users understand how the tutorial components relate to the actual implementation:

```mermaid
graph LR
    subgraph "Tutorial Examples"
        TQ["Trivia QA Example"] --> DSP["Data Source & Preprocessing"]
        TQ --> TC["Task Creation"]
        TQ --> MC["Mixture Creation"]
        TQ --> FT["Fine-tuning"]
        TQ --> EV["Evaluation"]
        TQ --> PR["Prediction"]
    end
    
    subgraph "T5 Code Entities"
        DSP --> TFS["seqio.TfdsDataSource"]
        DSP --> FDS["seqio.FunctionDataSource"]
        TC --> TR["seqio.TaskRegistry"]
        MC --> MR["seqio.MixtureRegistry"]
        FT --> MM["t5.models.MtfModel.finetune()"]
        EV --> ME["t5.models.MtfModel.eval()"]
        PR --> MP["t5.models.MtfModel.predict()"]
    end
    
    subgraph "Framework Tools"
        TR --> SMT["t5_mesh_transformer"]
        MR --> SMT
        MM --> SMT
        ME --> SMT
        MP --> SMT
    end

    style TQ fill:white,stroke:black
    style DSP fill:white,stroke:black
    style TC fill:white,stroke:black
    style MC fill:white,stroke:black
    style FT fill:white,stroke:black
    style EV fill:white,stroke:black
    style PR fill:white,stroke:black
    style TFS fill:white,stroke:black
    style FDS fill:white,stroke:black
    style TR fill:white,stroke:black
    style MR fill:white,stroke:black
    style MM fill:white,stroke:black
    style ME fill:white,stroke:black
    style MP fill:white,stroke:black
    style SMT fill:white,stroke:black
```

Sources: [notebooks/t5-trivia.ipynb:457-476](), [notebooks/t5-trivia.ipynb:685-699](), [notebooks/t5-trivia.ipynb:730-735](), [notebooks/t5-trivia.ipynb:862-869](), [notebooks/t5-trivia.ipynb:916-920](), [notebooks/t5-trivia.ipynb:1196-1204]()

## End-to-End Example Workflows

This section demonstrates complete workflows for common T5 use cases.

### Closed-Book Question Answering

The following table outlines the steps to implement a closed-book QA system using T5, as demonstrated in the T5 Trivia notebook:

| Step | Description | Code Reference |
|------|-------------|---------------|
| 1. Data Preparation | Convert raw QA datasets to T5-compatible format | [notebooks/t5-trivia.ipynb:274-327]() |
| 2. Create Dataset Functions | Define functions to load and preprocess the data | [notebooks/t5-trivia.ipynb:375-392]() |
| 3. Define Preprocessors | Create functions to convert examples to text-to-text format | [notebooks/t5-trivia.ipynb:412-428]() |
| 4. Register Tasks | Define tasks for each dataset | [notebooks/t5-trivia.ipynb:457-476](), [notebooks/t5-trivia.ipynb:685-699]() |
| 5. Create Mixture | Combine tasks into a mixture | [notebooks/t5-trivia.ipynb:730-735]() |
| 6. Initialize Model | Set up the T5 model with appropriate parameters | [notebooks/t5-trivia.ipynb:776-816]() |
| 7. Fine-tune | Fine-tune the pre-trained model on the mixture | [notebooks/t5-trivia.ipynb:862-869]() |
| 8. Evaluate | Evaluate model performance on validation data | [notebooks/t5-trivia.ipynb:916-920]() |
| 9. Predict | Generate answers for new questions | [notebooks/t5-trivia.ipynb:1196-1204]() |
| 10. Export (Optional) | Export the model for deployment | [notebooks/t5-trivia.ipynb:1244-1261]() |

Sources: [notebooks/t5-trivia.ipynb]()

### Reproducing Paper Experiments

To reproduce experiments from the T5 paper:

1. Choose an experiment from the `gs://t5-data/experiments` directory
2. Pre-train using the provided operative config:

```bash
export PRETRAIN_MODEL_DIR="${BUCKET}/obj-prefix_lm"
t5_mesh_transformer  \
  --tpu="${TPU_NAME}" \
  --gcp_project="${PROJECT}" \
  --tpu_zone="${ZONE}" \
  --model_dir="${PRETRAIN_MODEL_DIR}" \
  --gin_file="gs://t5-data/experiments/objectives/obj-prefix_lm/operative_config.gin" \
  --gin_param="utils.tpu_mesh_shape.model_parallelism = 1" \
  --gin_param="utils.tpu_mesh_shape.tpu_topology = '${TPU_SIZE}'"
```

3. Fine-tune on a downstream task:

```bash
export FINETUNE_MODEL_DIR="${BUCKET}/obj-prefix_lm/cnn_dailymail_v002"
t5_mesh_transformer  \
  --tpu="${TPU_NAME}" \
  --gcp_project="${PROJECT}" \
  --tpu_zone="${ZONE}" \
  --model_dir="${FINETUNE_MODEL_DIR}" \
  --gin_file="gs://t5-data/experiments/objectives/obj-prefix_lm/cnn_dailymail_v002/operative_config.gin" \
  --gin_param="init_checkpoint = '${PRETRAIN_MODEL_DIR}/model.ckpt-524288'" \
  --gin_param="utils.tpu_mesh_shape.model_parallelism = 1" \
  --gin_param="utils.tpu_mesh_shape.tpu_topology = '${TPU_SIZE}'"
```

Sources: [README.md:376-414]()

## Tips and Best Practices

Here are some useful tips for working with the T5 framework:

### Deterministic Training

For reproducible results, use the following parameters:

```bash
--train_gin_param="mesh_train_dataset_fn.seed=${SEED}" \
--train_gin_param="utils.run.skip_seen_data = True" 
```

Sources: [README.md:423-426]()

### Language Model Training

For language modeling tasks:

```bash
--objective="lm" \
--train_gin_param="utils.run.model_type = \"lm\"" 
```

Sources: [README.md:430-433]()

### Model Size Selection

The following table can help you choose an appropriate model size based on available resources:

| Model Size | Parameters | TPU Requirements | Batch Size (v2-8 TPU) | Notes |
|------------|------------|------------------|------------------------|-------|
| Small | 60M | v2-8 | 256 | Good for quick experiments |
| Base | 220M | v2-8 | 128 | Good balance of size and performance |
| Large | 770M | v2-8 | 64 | Better performance, slower training |
| 3B | 3B | v2-8 | 16 | High performance, requires >5GB storage |
| 11B | 11B | v3-8+ | Not suitable for v2-8 | Best performance, requires larger TPU |

Sources: [notebooks/t5-trivia.ipynb:776-802](), [README.md:436-445]()