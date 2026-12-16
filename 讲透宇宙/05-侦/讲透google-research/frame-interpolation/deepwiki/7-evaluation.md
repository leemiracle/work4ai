<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/frame-interpolation · page 7 Evaluation · fetched 2026-11-24 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval/config/middlebury.gin](eval/config/middlebury.gin)
- [eval/config/ucf101.gin](eval/config/ucf101.gin)
- [eval/config/vimeo_90K.gin](eval/config/vimeo_90K.gin)

</details>



The Evaluation subsystem in the FILM (Frame Interpolation for Large Motion) framework provides tools and metrics to assess the performance of frame interpolation models on standard benchmark datasets. This document describes how to evaluate trained models, the metrics used, supported benchmark datasets, and the evaluation workflow.

For information about model training, see [Model Training](#6).

## Evaluation Metrics

FILM uses four standard image quality metrics to evaluate the performance of interpolated frames:

| Metric | Description |
|--------|-------------|
| L1 | Mean Absolute Error - measures absolute pixel-wise differences |
| L2 | Mean Squared Error - measures squared pixel-wise differences |
| SSIM | Structural Similarity Index - measures structural similarity between images |
| PSNR | Peak Signal-to-Noise Ratio - measures peak signal-to-noise ratio in decibels |

These metrics compare the generated intermediate frame with a ground truth frame, with higher SSIM and PSNR values indicating better quality interpolation.

Sources: [eval/config/middlebury.gin:17](), [eval/config/ucf101.gin:17](), [eval/config/vimeo_90K.gin:17]()

## Benchmark Datasets

FILM supports evaluation on several common benchmark datasets for frame interpolation:

| Dataset | Description | TFRecord Format |
|---------|-------------|-----------------|
| Vimeo-90K | Large dataset with 90,000 video clips | vimeo_interp_test.tfrecord@3 |
| Middlebury-Other | Widely used benchmark for optical flow | middlebury_other.tfrecord@3 |
| UCF101 | Action recognition dataset also used for frame interpolation | UCF101_interp_test.tfrecord@2 |
| Xiph | High-resolution (2K and 4K) dataset for testing | Configured in xiph_2K.gin and xiph_4K.gin |

Sources: [README.md:130-136](), [eval/config/middlebury.gin:18](), [eval/config/ucf101.gin:18](), [eval/config/vimeo_90K.gin:18]()

## Evaluation System Architecture

Diagram: Evaluation System Architecture

```mermaid
graph TD
    FILMModel["FILM Neural Network"] --> EvalSystem["Evaluation System"]
    BenchmarkData["Benchmark Datasets"] --> EvalSystem
    
    EvalSystem --> EvalCLI["eval.eval_cli"]
    
    subgraph "Metrics Calculation"
        L1["L1 Metric"]
        L2["L2 Metric"]
        SSIM["SSIM Metric"]
        PSNR["PSNR Metric"]
    end
    
    EvalCLI --> L1
    EvalCLI --> L2
    EvalCLI --> SSIM
    EvalCLI --> PSNR
    
    subgraph "Benchmark TFRecords"
        Vimeo["Vimeo-90K"]
        Middlebury["Middlebury-Other"]
        UCF101["UCF101"]
        Xiph["Xiph 2K/4K"]
    end
    
    BenchmarkData --> Vimeo
    BenchmarkData --> Middlebury
    BenchmarkData --> UCF101
    BenchmarkData --> Xiph
    
    L1 --> Results["Evaluation Results"]
    L2 --> Results
    SSIM --> Results
    PSNR --> Results
```

Sources: [README.md:214-236](), [eval/config/middlebury.gin](), [eval/config/ucf101.gin](), [eval/config/vimeo_90K.gin]()

## Evaluation Command-Line Interface

The main entry point for evaluation is the `eval.eval_cli` script, which takes a Gin configuration file specifying the evaluation dataset and the path to the model to be evaluated.

Basic usage:

```bash
python3 -m eval.eval_cli \
   --gin_config eval/config/<eval_dataset>.gin \
   --model_path <path_to_saved_model>
```

Where:
- `<eval_dataset>.gin` is one of the configuration files in `eval/config/` directory
- `<path_to_saved_model>` is the path to the SavedModel to evaluate

Sources: [README.md:228-236]()

## Configuration Files

Evaluation is configured using Gin configuration files located in the `eval/config/` directory:

| Configuration File | Dataset | Purpose |
|--------------------|---------|---------|
| middlebury.gin | Middlebury-Other | Evaluates on Middlebury benchmark |
| ucf101.gin | UCF101 | Evaluates on UCF101 benchmark |
| vimeo_90K.gin | Vimeo-90K | Evaluates on Vimeo-90K benchmark |
| xiph_2K.gin | Xiph 2K | Evaluates on 2K resolution Xiph benchmark |
| xiph_4K.gin | Xiph 4K | Evaluates on 4K resolution Xiph benchmark |

Each configuration file specifies:
- The experiment name (e.g., `experiment.name = 'middlebury'`)
- The maximum number of examples to evaluate (`evaluation.max_examples = -1` for all examples)
- The metrics to compute (`evaluation.metrics = ['l1', 'l2', 'ssim', 'psnr']`)
- The TFRecord file containing the evaluation data

Sources: [README.md:214-225](), [eval/config/middlebury.gin:15-18](), [eval/config/ucf101.gin:15-18](), [eval/config/vimeo_90K.gin:15-18]()

## Evaluation Data Flow

Diagram: Evaluation Data Flow

```mermaid
flowchart TD
    TFRecord["TFRecord Dataset"] --> FrameTriplet["Frame Triplet"]
    FrameTriplet --> Frame1["frame_1"]
    FrameTriplet --> GroundTruth["frame_2 (Ground Truth)"]
    FrameTriplet --> Frame3["frame_3"]
    
    Frame1 --> FILMModel["FILM Model"]
    Frame3 --> FILMModel
    FILMModel --> PredictedFrame["Predicted Intermediate Frame"]
    
    PredictedFrame --> MetricsCalculation["Metrics Calculation"]
    GroundTruth --> MetricsCalculation
    
    MetricsCalculation --> L1["L1 Score"]
    MetricsCalculation --> L2["L2 Score"]
    MetricsCalculation --> SSIM["SSIM Score"]
    MetricsCalculation --> PSNR["PSNR Score"]
    
    L1 --> AggregatedResults["Aggregated Results"]
    L2 --> AggregatedResults
    SSIM --> AggregatedResults
    PSNR --> AggregatedResults
```

Sources: [README.md:130-147](), [README.md:228-236]()

## Evaluation Workflow

Diagram: Complete Evaluation Process

```mermaid
sequenceDiagram
    participant User
    participant EvalCLI as "eval.eval_cli"
    participant GinConfig as "Gin Configuration"
    participant FILMModel as "FILM SavedModel"
    participant TFRecordDataset as "TFRecord Dataset"
    participant MetricsCalculator as "Metrics Calculator"
    
    User->>EvalCLI: Run with gin config & model path
    EvalCLI->>GinConfig: Load configuration
    GinConfig->>EvalCLI: Return dataset path & metrics
    EvalCLI->>FILMModel: Load pre-trained model
    EvalCLI->>TFRecordDataset: Load test examples
    
    loop For each test example
        EvalCLI->>TFRecordDataset: Get next example
        TFRecordDataset->>EvalCLI: Return frame triplet
        Note over EvalCLI: Extract frame_1, frame_2 (gt), frame_3
        EvalCLI->>FILMModel: Generate interpolated frame from frame_1 & frame_3
        FILMModel->>EvalCLI: Return predicted frame
        EvalCLI->>MetricsCalculator: Compare predicted frame with ground truth
        MetricsCalculator->>EvalCLI: Return L1, L2, SSIM, PSNR values
        EvalCLI->>EvalCLI: Accumulate metrics
    end
    
    EvalCLI->>User: Report average L1, L2, SSIM, PSNR across dataset
```

Sources: [README.md:228-236]()

## Running an Evaluation

To evaluate a model on a benchmark dataset, follow these steps:

1. Ensure you have the pre-trained model in SavedModel format
2. Choose the appropriate evaluation configuration file for your target benchmark
3. Run the evaluation command:

```bash
python3 -m eval.eval_cli \
   --gin_config eval/config/vimeo_90K.gin \
   --model_path <pretrained_models>/film_net/L1/saved_model
```

The script processes all examples in the dataset, computing the specified metrics for each example, and then outputs the average scores.

Sources: [README.md:228-236]()

## Creating Benchmark TFRecords

Before evaluation, benchmark datasets need to be converted to TFRecord format. The repository provides dedicated scripts to create TFRecords for each benchmark dataset:

```bash
python3 -m datasets.create_middlebury_tfrecord \
  --input_dir=<root folder of middlebury-other> \
  --output_tfrecord_filepath=<output tfrecord filepath> \
  --num_shards=3
```

Similar scripts exist for other datasets:
- `datasets.create_vimeo90K_tfrecord`
- `datasets.create_ucf101_tfrecord`
- `datasets.create_xiph_tfrecord`

Each TFRecord contains frame triplets (frame_1, frame_2, frame_3) where frame_2 is the ground truth intermediate frame.

Sources: [README.md:147-160]()

## Example Results

Below are sample evaluation results for FILM models on benchmark datasets:

| Model | Dataset | PSNR | SSIM |
|-------|---------|------|------|
| FILM-L1 | Vimeo-90K | 35.18 | 0.9779 |
| FILM-VGG | Vimeo-90K | 35.31 | 0.9785 |
| FILM-Style | Vimeo-90K | 34.98 | 0.9777 |

Note: Actual results may vary based on model training parameters and dataset preprocessing.

Sources: [README.md:234-236]()

---

