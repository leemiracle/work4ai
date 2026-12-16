<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/pix2struct · page 4 Task System · fetched 2026-11-24 -->

# Task System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pix2struct/preprocessing/convert_refexp.py](pix2struct/preprocessing/convert_refexp.py)
- [pix2struct/tasks.py](pix2struct/tasks.py)

</details>



## Purpose and Scope

This document describes the Task System in Pix2Struct, which defines how different visual language tasks and datasets are configured, processed, and consumed by the model. The Task System provides a standardized interface for registering tasks, specifying data sources, defining preprocessing pipelines, and configuring evaluation metrics across a variety of vision-language tasks. For information about data preprocessing utilities used by these tasks, see [Data Processing Pipeline](#3).

## Task System Overview

The Pix2Struct Task System is built on top of [SeqIO](https://github.com/google/seqio), a library for processing sequential data for language models. It provides a unified framework for defining tasks across different visual language understanding scenarios such as image captioning, visual question answering, UI understanding, and more.

```mermaid
graph TB
    subgraph "Task System"
        TaskRegistry["SeqIO TaskRegistry"]
        MixtureRegistry["SeqIO MixtureRegistry"]
        TaskDef["Task Definitions"]
        PREPROC["Standard Preprocessors"]
        POSTPROC["Postprocessors"]
        METRICS["Evaluation Metrics"]
    end

    TFRecs["TFRecord Files"] --> TaskRegistry
    TaskDef --> TaskRegistry
    PREPROC --> TaskDef
    POSTPROC --> TaskDef
    METRICS --> TaskDef
    TaskRegistry --> MixtureRegistry
    
    TaskRegistry --> TrainingLoop["Training Loop"]
    TaskRegistry --> EvalLoop["Evaluation Loop"]
    TaskRegistry --> InferenceSystem["Inference System"]

    class TaskRegistry,TaskDef emphasis
```

Sources: [pix2struct/tasks.py:74-83]()

## Task Definition Components

Each task in Pix2Struct is defined with standardized components that control how data is processed and evaluated.

```mermaid
graph TD
    subgraph "Task Definition"
        TaskName["Task Name"]
        DataSource["TFExampleDataSource"]
        Preprocessors["Standard Preprocessors"]
        OutputFeatures["Output Features"]
        PostprocessFn["Postprocess Function"]
        MetricFns["Metric Functions"]
    end

    TFRecords["TFRecord Files"] --> DataSource
    DataSource --> Preprocessors
    Preprocessors --> Model["Pix2Struct Model"]
    Model --> Predictions["Model Predictions"]
    Predictions --> PostprocessFn
    PostprocessFn --> MetricFns

    class TaskName,Preprocessors,PostprocessFn,MetricFns emphasis
```

Sources: [pix2struct/tasks.py:59-83]()

### Key Components

1. **Task Name**: Unique identifier for the task
2. **Data Source**: Points to TFRecord files for different splits (train/validation/test)
3. **Preprocessors**: Standard pipeline for processing images and text
4. **Output Features**: Defines input and target feature specifications
5. **Postprocess Function**: Transforms model outputs for evaluation
6. **Metric Functions**: Defines how task performance is measured

## Standard Output Features and Key Mappings

The Task System defines standard output features and key mappings that are used across all tasks.

```python
OUTPUT_FEATURES = dict(
    inputs=seqio.ContinuousFeature(rank=2, dtype=tf.float32),
    targets=seqio.Feature(
        vocabulary=seqio.SentencePieceVocabulary(
            "gs://pix2struct-data/sentencepiece.model")))

KEY_MAP = dict(
    inputs="image",
    targets="parse",
    parse="parse",
    image="image",
    id="id",
    group_id="group_id")
```

Sources: [pix2struct/tasks.py:27-39]()

## Standard Preprocessors

All tasks use a standardized set of preprocessors to transform raw data into model-ready format:

```python
PREPROCESSORS = [
    functools.partial(seqio.preprocessors.rekey, key_map=KEY_MAP),
    preprocessors.sample_one(key="targets"),
    preprocessors.image_decoder(key="inputs", channels=3),
    preprocessors.normalize_image(key="inputs"),
    preprocessors.image_to_patches(key="inputs"),
    seqio.preprocessors.tokenize_and_append_eos,
]
```

Sources: [pix2struct/tasks.py:41-48]()

The preprocessing pipeline handles:
1. Key standardization
2. Sampling from multiple possible target texts when available
3. Image decoding
4. Image normalization
5. Converting images to patches for the model
6. Text tokenization

## TFRecord Feature Specification

The Task System expects TFRecord files with the following feature specification:

```python
FEATURE_DESCRIPTION = {
    "id": tf.io.FixedLenFeature([], tf.string, default_value="no-id"),
    "image": tf.io.FixedLenFeature([], tf.string),
    "parse": tf.io.FixedLenSequenceFeature([], tf.string, allow_missing=True),
    "group_id": tf.io.FixedLenFeature(
        [], tf.string, default_value="no-group-id"),
}
```

Sources: [pix2struct/tasks.py:50-56]()

## Task Registration Flow

The `add_pix2struct_task` function provides a standardized way to register tasks:

```mermaid
graph LR
    TaskName["Task Name"] --> AddTask["add_pix2struct_task()"]
    BaseDir["Base Directory"] --> AddTask
    FilePatterns["File Patterns"] --> AddTask
    MetricFns["Metric Functions"] --> AddTask
    PostprocessFn["Postprocess Function"] --> AddTask
    
    AddTask --> BuildPaths["Build File Paths"]
    BuildPaths --> RegisterTask["seqio.TaskRegistry.add()"]
    RegisterTask --> DataSource["Configure TFExampleDataSource"]
    RegisterTask --> SetPreprocessors["Set Standard Preprocessors"]
    RegisterTask --> SetOutputFeatures["Set Output Features"]
    RegisterTask --> SetPostprocess["Set Postprocess Function"]
    RegisterTask --> SetMetrics["Set Metric Functions"]
    
    class AddTask,RegisterTask emphasis
```

Sources: [pix2struct/tasks.py:59-83]()

## Supported Tasks

The Pix2Struct Task System supports various tasks:

| Task Name | Purpose | Special Configuration |
|-----------|---------|------------------------|
| `textcaps` | Image captioning with text focus | Default configuration |
| `screen2words` | UI screenshot captioning | Default configuration |
| `docvqa` | Document visual question answering | Default configuration |
| `infographicvqa` | Infographic VQA | Default configuration |
| `ocrvqa` | OCR-based VQA | Default configuration |
| `chartqa` | Chart question answering | Mixture of human and augmented data |
| `ai2d` | AI2D diagram question answering | Default configuration |
| `refexp` | Referring expressions | Custom metrics and postprocessing |
| `widget_captioning` | UI widget captioning | Default configuration |

Sources: [pix2struct/tasks.py:106-189]()

## Task Mixtures

Tasks can be combined into mixtures for joint training. For example, the `chartqa` task is defined as a mixture of human-created and automatically augmented data:

```python
seqio.MixtureRegistry.add(
    "chartqa",
    ["chartqa_human", "chartqa_augmented"],
    default_rate=1.0)
```

Sources: [pix2struct/tasks.py:158-161]()

## Special Task Configurations

Some tasks require special configurations:

### RefExp Task

The `refexp` task uses specialized metrics for instance ranking and a group target postprocessor:

```python
add_pix2struct_task(
    name="refexp",
    # ...
    metric_fns=[functools.partial(
        metrics.instance_ranking_metrics,
        group_fn=lambda t: t["group_id"],
        correct_fn=lambda t: t["parse"][0] == "true",
        ranking_fn=lambda p, s: (p == "true", s * (1 if p == "true" else -1))
    )],
    postprocess_fn=postprocessors.group_target)
```

Sources: [pix2struct/tasks.py:170-182]()

### Placeholder Task

A special placeholder task is defined for demo purposes:

```python
placeholder_bytes = io.BytesIO()
PIL.Image.new("RGB", size=(1, 1)).save(placeholder_bytes, "png")
placeholder_dataset = tf.data.Dataset.from_tensors({
    "image": placeholder_bytes.getvalue(),
    "parse": [""],
    "id": "",
    "group_id": "",
})
seqio.TaskRegistry.add(
    name="placeholder_pix2struct",
    source=seqio.FunctionDataSource(
        dataset_fn=lambda split, shuffle_files: placeholder_dataset,
        splits=("placeholder",),
    ),
    preprocessors=PREPROCESSORS,
    output_features=OUTPUT_FEATURES,
)
```

Sources: [pix2struct/tasks.py:86-103]()

## Data Flow Through the Task System

The following diagram illustrates how data flows through the Task System:

```mermaid
graph TD
    subgraph "Raw Data Processing"
        RawData["Raw Dataset Files"] --> Converter["Dataset Converter"]
        Converter --> TFRecords["TFRecord Files"]
    end

    subgraph "Task System"
        TFRecords --> TaskRegistration["Task Registration"]
        TaskRegistration --> DataSource["TFExampleDataSource"]
        DataSource --> Preprocessors["Standard Preprocessors"]
        Preprocessors --> ModelReady["Model-Ready Data"]
    end

    subgraph "Training and Evaluation"
        ModelReady --> TrainingLoop["T5X Training Loop"]
        TrainingLoop --> ModelOutputs["Model Outputs"]
        ModelOutputs --> PostprocessFn["Postprocess Function"]
        PostprocessFn --> MetricFns["Metric Functions"]
    end

    class TFRecords,TaskRegistration,Preprocessors,PostprocessFn emphasis
```

Sources: [pix2struct/tasks.py:59-83](), [README.md:38-56]()

## Task System Integration with Preprocessing

The Task System integrates with preprocessing pipelines that convert raw datasets into the standardized TFRecord format:

```mermaid
graph TD
    subgraph "Data Preprocessing"
        RawData["Raw Dataset"] --> Converter["Dataset Converter"]
        RicoImages["RICO Images Repository"] --> Converter
        Converter --> TFRecords["TFRecord Files"]
    end

    subgraph "Task System"
        TFRecords --> add_pix2struct_task["add_pix2struct_task()"]
        add_pix2struct_task --> TaskRegistry["SeqIO TaskRegistry"]
    end

    subgraph "Usage"
        TaskRegistry --> TrainingCommand["T5X Training Command"]
        TaskRegistry --> EvalCommand["T5X Eval Command"]
        TaskRegistry --> InferenceUtils["inference_utils.py"]
    end

    class Converter,add_pix2struct_task,TaskRegistry emphasis
```

Sources: [pix2struct/tasks.py:59-83](), [README.md:38-56](), [pix2struct/preprocessing/convert_refexp.py:46-137]()

## Usage Examples

The Task System is used in various scenarios:

### Training

```bash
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

Sources: [README.md:333-344]()

### Evaluation

```bash
python -m t5x.eval \
  --gin_search_paths="pix2struct/configs" \
  --gin_file="models/pix2struct.gin" \
  --gin_file="runs/eval.gin" \
  --gin_file="sizes/base.gin" \
  --gin.MIXTURE_OR_TASK_NAME="'screen2words'" \
  --gin.CHECKPOINT_PATH="'$PIX2STRUCT_DIR/experiments/screen2words_base/checkpoint_286600'" \
  --gin.EVAL_OUTPUT_DIR="'$PIX2STRUCT_DIR/experiments/test_exp/test_eval'" \
  --gin.EVAL_SPLIT="'test'" \
  --gin.TASK_FEATURE_LENGTHS="{'inputs': 4096, 'targets': 128}" \
  --gin.BATCH_SIZE=32
```

Sources: [README.md:353-364]()

## Conclusion

The Pix2Struct Task System provides a standardized way to define, register, and configure tasks for visual language understanding. It ensures that diverse datasets can be processed through a common pipeline, enabling consistent training, evaluation, and inference across different visual understanding tasks.

---

