<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/pix2struct · page 6 Training and Evaluation · fetched 2026-11-24 -->

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pix2struct/metrics.py](pix2struct/metrics.py)
- [pix2struct/metrics_test.py](pix2struct/metrics_test.py)
- [pix2struct/models_test.py](pix2struct/models_test.py)
- [pix2struct/preprocessing/convert_refexp.py](pix2struct/preprocessing/convert_refexp.py)

</details>



This document outlines the process of training and evaluating Pix2Struct models. It covers the training pipeline, evaluation metrics, available checkpoints, and instructions for running training and evaluation commands. For information about using pretrained models for inference, see the [Inference System](#5).

## Training Pipeline Overview

Pix2Struct implements training as a lightweight wrapper around the [T5X](https://github.com/google-research/t5x) library, which handles the core training loop. The pipeline follows a standard machine learning workflow with training steps interleaved with evaluations on a validation set.

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        Config["Gin Configuration Files"] --> Train["t5x.train"]
        Dataset["Preprocessed TFRecord Data"] --> Train
        Train --> Checkpoint["Model Checkpoints"]
        Train -- "Validation Metrics" --> EarlyStop["Early Stopping Logic"]
        EarlyStop -- "Controls" --> Train
    end

    Checkpoint --> Eval["t5x.eval"]
    Dataset --> Eval
    Eval --> Metrics["Evaluation Metrics"]
```

Sources: [README.md:299-345]()

## Training Configuration

The training process is highly configurable using Gin configuration files located in the `configs/` directory. These files specify model architecture, size, optimization parameters, and other training settings.

Key configuration files for training include:
- `models/pix2struct.gin`: Defines the model architecture
- `runs/train.gin`: Configuration for the training loop
- `sizes/*.gin`: Specifies model sizes (tiny, base, large)
- `optimizers/*.gin`: Defines optimization algorithms (e.g., Adafactor)
- `schedules/*.gin`: Sets learning rate schedules
- `init/*.gin`: Specifies weight initialization methods (e.g., from pretrained checkpoints)

```mermaid
flowchart TD
    subgraph "Configuration System"
        ModelConfig["models/pix2struct.gin"] -- "Defines" --> Architecture["Model Architecture"]
        RunConfig["runs/train.gin"] -- "Configures" --> TrainLoop["Training Loop"]
        SizeConfig["sizes/base.gin"] -- "Sets" --> ModelSize["Model Parameters"]
        OptimizerConfig["optimizers/adafactor.gin"] -- "Controls" --> Optimization["Optimization Process"]
        ScheduleConfig["schedules/*.gin"] -- "Defines" --> LRSchedule["Learning Rate Schedule"]
        InitConfig["init/*.gin"] -- "Specifies" --> Initialization["Weight Initialization"]
    end

    Architecture --> Train["Training Command"]
    TrainLoop --> Train
    ModelSize --> Train
    Optimization --> Train
    LRSchedule --> Train
    Initialization --> Train
```

Sources: [README.md:332-344](), [models_test.py:30-36]()

## Running Training

To run a training job, use the `t5x.train` command with appropriate Gin configurations. The following example shows how to finetune a pretrained base Pix2Struct model on the Screen2Words dataset:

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

This command:
1. Specifies the model architecture (`models/pix2struct.gin`)
2. Sets the training configuration (`runs/train.gin`)
3. Selects the model size (`sizes/base.gin`)
4. Configures the optimizer (`optimizers/adafactor.gin`)
5. Sets the learning rate schedule (`schedules/screen2words.gin`)
6. Initializes from a pretrained checkpoint (`init/pix2struct_base_init.gin`)
7. Specifies the task name (`screen2words`)
8. Sets the output directory for model checkpoints
9. Defines input and target sequence lengths
10. Sets the batch size

Sources: [README.md:332-344](), [models_test.py:37-42]()

## Evaluation Process

Evaluation in Pix2Struct is performed using the `t5x.eval` command, which assesses model performance on a specified split (typically the test set). The evaluation process loads a trained checkpoint and computes various metrics to measure performance.

```mermaid
flowchart LR
    subgraph "Evaluation System"
        Checkpoint["Model Checkpoint"] --> Eval["t5x.eval"]
        TestData["Test Dataset"] --> Eval
        Eval --> MetricsCalc["metrics.py"]
        MetricsCalc --> Results["Evaluation Results"]
    end

    subgraph "Available Metrics"
        EM["Exact Match"]
        ANLS["ANLS (DocVQA)"]
        Relaxed["Relaxed Accuracy"]
        CIDEr["CIDEr Score"]
        Ranking["Instance Ranking"]
    end

    MetricsCalc --> EM
    MetricsCalc --> ANLS
    MetricsCalc --> Relaxed
    MetricsCalc --> CIDEr
    MetricsCalc --> Ranking
```

Sources: [README.md:348-363](), [metrics.py:15-151]()

## Evaluation Metrics

Pix2Struct employs a variety of evaluation metrics tailored to different tasks:

| Metric | Description | Use Case |
|--------|-------------|----------|
| Exact Match | Percentage of predictions that exactly match one of the targets | General text generation |
| ANLS | Average Normalized Levenshtein Similarity | Document VQA tasks |
| Relaxed Accuracy | Allows minor inaccuracy (±5%) for numeric answers | Chart QA, numeric answers |
| CIDEr | Consensus-based Image Description Evaluation | Image captioning tasks |
| Instance Ranking | Accuracy of ranking instances within a group | UI element reference |

These metrics are implemented in the `metrics.py` file, with the main function `pix2struct_metrics` combining multiple metrics into a single evaluation dictionary.

Sources: [metrics.py:15-151](), [metrics_test.py:90-118]()

### ANLS Metric

The ANLS (Average Normalized Levenshtein Similarity) metric is particularly important for document visual question answering tasks. It calculates a normalized edit distance between the prediction and target, with a threshold parameter θ (set to 0.5 for DocVQA):

```
ANLS = 1 - (edit_distance / max(len(target), len(prediction))) if normalized_ld < θ else 0
```

Where edit_distance is the Levenshtein distance between the target and prediction strings.

Sources: [metrics.py:58-78]()

### Instance Ranking Metrics

For tasks like UI element reference (RefExp), where the model must identify the correct element from multiple candidates, instance ranking metrics are used. These measure whether the model correctly ranks the true instance highest among a group:

```mermaid
flowchart TD
    subgraph "Instance Ranking Evaluation"
        Candidates["Multiple UI Element Candidates"] --> Model["Pix2Struct Model"]
        Model --> Scores["Prediction + Confidence Scores"]
        Scores --> Ranking["Ranking Function"]
        Ranking --> HighestRanked["Highest Ranked Element"]
        HighestRanked --> Comparison["Compare with Ground Truth"]
        Comparison --> Accuracy["Group Accuracy"]
    end
```

Sources: [metrics.py:153-203](), [metrics_test.py:22-88](), [preprocessing/convert_refexp.py:44-114]()

## Running Evaluation

To evaluate a trained model, use the `t5x.eval` command with the appropriate checkpoint path. For example:

```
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

This command:
1. Loads the model architecture and size configurations
2. Specifies the evaluation configuration
3. Identifies the dataset to evaluate on
4. Points to the checkpoint path to load model weights
5. Sets the output directory for evaluation results
6. Specifies the split to evaluate on (test)
7. Defines input and target sequence lengths
8. Sets the batch size for evaluation

Sources: [README.md:348-363]()

## Available Checkpoints

Pix2Struct provides both pretrained and finetuned checkpoints for various tasks.

### Finetuned Checkpoints

The following table shows the available finetuned checkpoints for both base and large model sizes:

| Task | Base Model Checkpoint | Large Model Checkpoint |
|------|------------------------|------------------------|
| TextCaps | `gs://pix2struct-data/textcaps_base/checkpoint_280400` | `gs://pix2struct-data/textcaps_large/checkpoint_180600` |
| ChartQA | `gs://pix2struct-data/chartqa_base/checkpoint_287600` | `gs://pix2struct-data/charqa_large/checkpoint_182600` |
| WidgetCaptioning | `gs://pix2struct-data/widget_captioning_base/checkpoint_281600` | `gs://pix2struct-data/widget_captioning_large/checkpoint_181600` |
| Screen2Words | `gs://pix2struct-data/screen2words_base/checkpoint_282600` | `gs://pix2struct-data/screen2words_large/checkpoint_183000` |
| RefExp | `gs://pix2struct-data/refexp_base/checkpoint_290000` | `gs://pix2struct-data/refexp_large/checkpoint_187800` |
| DocVQA | `gs://pix2struct-data/docvqa_base/checkpoint_284400` | `gs://pix2struct-data/docvqa_large/checkpoint_184000` |
| InfographicVQA | `gs://pix2struct-data/infographicvqa_base/checkpoint_284000` | `gs://pix2struct-data/infographicvqa_large/checkpoint_182000` |
| OCR-VQA | `gs://pix2struct-data/ocrvqa_base/checkpoint_290000` | `gs://pix2struct-data/ocrvqa_large/checkpoint_188400` |
| AI2D | `gs://pix2struct-data/ai2d_base/checkpoint_284400` | `gs://pix2struct-data/ai2d_large/checkpoint_184000` |

These checkpoints can be used for evaluation or as starting points for further finetuning. When using these checkpoints, ensure that the size configuration (`sizes/base.gin` or `sizes/large.gin`) matches the checkpoint size.

Sources: [README.md:366-385]()

## Training Environment

Pix2Struct training is designed to run on TPU hardware. Google Cloud TPU VMs are recommended for training larger models.

```mermaid
flowchart TD
    subgraph "Training Environment Setup"
        CreateTPU["Create TPU VM"] --> InstallEnv["Install Pix2Struct"]
        InstallEnv --> ConfigureGCS["Configure GCS Access"]
        ConfigureGCS --> RunTraining["Run Training Command"]
        RunTraining --> MonitorMetrics["Monitor Training Metrics"]
        MonitorMetrics --> Checkpoint["Save Checkpoints"]
        Checkpoint --> Evaluate["Run Evaluation"]
    end
```

To set up a TPU for training:

1. Create a TPU VM:
   ```
   TPU_TYPE=v3-8
   TPU_NAME=pix2struct-$TPU_TYPE
   TPU_ZONE=europe-west4-a
   gcloud compute tpus tpu-vm create $TPU_NAME \
     --zone=$TPU_ZONE \
     --accelerator-type=$TPU_TYPE \
     --version=tpu-vm-base
   gcloud compute tpus tpu-vm ssh $TPU_NAME --zone=$TPU_ZONE
   ```

2. Install the Pix2Struct package as described in the [Installation](#1.1) page.

3. Run the training command as described in the "Running Training" section.

4. When done, clean up the TPU VM:
   ```
   gcloud compute tpus tpu-vm delete $TPU_NAME --zone=$TPU_ZONE
   ```

Sources: [README.md:307-321](), [README.md:442-446]()

## Testing the Training Pipeline

For development purposes, you can test the training pipeline with minimal resources using the `ModelsTest` in `models_test.py`. This test initializes a tiny model and runs a single training step to verify that the training pipeline is functioning correctly.

The test:
1. Loads the model configuration from `models/pix2struct.gin`
2. Initializes a small model with random weights
3. Creates a trainer with a single batch
4. Runs one training step

This test can be useful for verifying changes to the model architecture or training pipeline without requiring extensive computational resources.

Sources: [models_test.py:25-80]()

## Conclusion

Training and evaluating Pix2Struct models involves configuring the model architecture, size, and training parameters using Gin configuration files, then using the T5X library's training and evaluation commands. The system provides a flexible framework for experimenting with different model configurations and finetuning for various visual language understanding tasks.

For using trained models in applications, refer to the [Inference System](#5) documentation, which explains how to load trained checkpoints and perform inference on new images.

---

