<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/sam2 · page 9 Evaluation · fetched 2026-11-19 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sav_dataset/sav_evaluator.py](sav_dataset/sav_evaluator.py)
- [sav_dataset/utils/sav_benchmark.py](sav_dataset/utils/sav_benchmark.py)

</details>



This document describes the evaluation tools and methodologies used to benchmark SAM2's performance on video segmentation tasks. The evaluation system primarily focuses on measuring the quality of video object segmentation through standardized metrics, following conventions established in datasets like DAVIS and SA-V.

## Overview of Evaluation System

The SAM2 evaluation system is designed to assess the model's performance on video object segmentation tasks by comparing predicted masks against ground truth annotations. The system supports multiple evaluation formats and provides comprehensive metrics to quantify segmentation quality.

```mermaid
flowchart TD
    subgraph "Evaluation System"
        Input["Input:\n- GT Masks Path\n- Prediction Masks Path"] --> Validation["Validate Folder Structure"]
        Validation --> ParallelEval["Parallel Evaluation"]
        ParallelEval --> VideoEval["VideoEvaluator\n(Per Video)"]
        VideoEval --> FrameEval["Frame-by-Frame\nEvaluation"]
        FrameEval --> Metrics["Calculate Metrics:\n- IoU (J)\n- Boundary F-score (F)\n- J&F"]
        Metrics --> Report["Generate Report"]
    end
```

Sources: [sav_dataset/sav_evaluator.py](), [sav_dataset/utils/sav_benchmark.py:316-488]()

## Supported Dataset Formats

The evaluation system supports two primary dataset structures:

### 1. SA-V Format

```mermaid
flowchart TD
    subgraph "SA-V Format Structure"
        root["GT_ROOT"] --> videoA["video_id"]
        videoA --> objA["000/"]
        videoA --> objB["001/"]
        objA --> frame1A["frame_id.png\n(Binary mask for object 000)"]
        objA --> frame2A["..."]
        objB --> frame1B["frame_id.png\n(Binary mask for object 001)"]
        objB --> frame2B["..."]
    end
```

### 2. DAVIS-like Format

```mermaid
flowchart TD
    subgraph "DAVIS-like Format Structure"
        root["GT_ROOT"] --> videoA["video_id"]
        videoA --> frame1["frame_id.png\n(May contain multiple objects)"]
        videoA --> frame2["..."]
    end
```

Sources: [sav_dataset/sav_evaluator.py:15-41](), [sav_dataset/utils/sav_benchmark.py:107-130]()

## Key Evaluation Components

The evaluation system consists of several key components working together to provide comprehensive assessment of SAM2's performance.

```mermaid
classDiagram
    class VideoEvaluator {
        +__init__(gt_root, pred_root, skip_first_and_last)
        +__call__(vid_name)
        +get_gt_and_pred(gt_path, pred_path, f_name, is_sav_format)
        +scan_vid_folder(vid_name)
        +consolidate(eval_results)
    }
    
    class Evaluator {
        +__init__(boundary, name, obj_id)
        +feed_frame(mask, gt)
        +conclude()
    }
    
    class benchmark {
        +benchmark(gt_roots, mask_roots, strict, num_processes, verbose, skip_first_and_last)
    }
    
    benchmark --> VideoEvaluator : uses
    VideoEvaluator --> Evaluator : uses
```

Sources: [sav_dataset/utils/sav_benchmark.py:26-145](), [sav_dataset/utils/sav_benchmark.py:225-313](), [sav_dataset/utils/sav_benchmark.py:316-488]()

## Evaluation Process

The evaluation process follows these steps:

1. **Initialization**: Paths to ground truth and prediction masks are provided to the `sav_evaluator.py` script.

2. **Folder Validation**: The system validates that both ground truth and prediction folders have the same structure. In strict mode, all videos in ground truth must have corresponding predictions.

3. **Parallel Processing**: Multiple videos are evaluated in parallel using Python's multiprocessing to improve performance.

4. **Per-Video Evaluation**: For each video:
   - The folder structure is scanned to determine format (SA-V or DAVIS-like)
   - For each object in the video:
     - Each frame is processed (optionally skipping first and last frames)
     - Ground truth and prediction masks are compared
     - Metrics are accumulated

5. **Report Generation**: Results are compiled and saved to a CSV file in the prediction root directory.

```mermaid
sequenceDiagram
    participant User
    participant Evaluator as "sav_evaluator.py"
    participant Benchmark as "benchmark()"
    participant VideoEval as "VideoEvaluator"
    participant FrameEval as "Evaluator"
    
    User->>Evaluator: Run with GT and Pred paths
    Evaluator->>Benchmark: Call benchmark()
    Benchmark->>Benchmark: Validate folders
    loop For each video
        Benchmark->>VideoEval: Process video
        VideoEval->>VideoEval: Scan folder structure
        loop For each object
            loop For each frame
                VideoEval->>FrameEval: Feed frame
                FrameEval->>FrameEval: Compute IoU and F-score
            end
            FrameEval->>VideoEval: Return metrics
        end
        VideoEval->>Benchmark: Return video results
    end
    Benchmark->>Benchmark: Compute global metrics
    Benchmark->>User: Display results
    Benchmark->>User: Save CSV report
```

Sources: [sav_dataset/sav_evaluator.py:80-89](), [sav_dataset/utils/sav_benchmark.py:316-488]()

## Evaluation Metrics

The system uses three primary metrics to evaluate segmentation quality:

### 1. Intersection over Union (IoU or "J" metric)

The IoU measures the overlap between the predicted mask and ground truth mask:

```
IoU = intersection / (union - intersection)
```

where:
- intersection = area of overlap between prediction and ground truth
- union = total area covered by both prediction and ground truth

### 2. Boundary F-score ("F" metric)

The Boundary F-score evaluates the precision and recall of boundary pixels:

```
F = 2 * precision * recall / (precision + recall)
```

where:
- precision = matched predicted boundary pixels / total predicted boundary pixels
- recall = matched ground truth boundary pixels / total ground truth boundary pixels

Boundary pixels are dilated by a small radius (default: 0.8% of image diagonal) to account for small misalignments.

### 3. J&F Score

The J&F score is the average of IoU and Boundary F-score, providing a balanced assessment of segmentation quality:

```
J&F = (J + F) / 2
```

Sources: [sav_dataset/utils/sav_benchmark.py:215-313](), [sav_dataset/utils/sav_benchmark.py:156-213]()

## Running Evaluation

To evaluate SAM2's performance on a dataset, use the `sav_evaluator.py` script with the following parameters:

| Parameter | Description |
|-----------|-------------|
| `--gt_root` | Path to the ground truth annotations folder |
| `--pred_root` | Path to the predicted masks folder (must match GT structure) |
| `--num_processes` | Number of concurrent processes for parallel evaluation (default: 16) |
| `--strict` | Enforce that all videos in GT have corresponding predictions |
| `--quiet` | Run evaluation without printing information to console |
| `--do_not_skip_first_and_last_frame` | Include first and last frames in evaluation (not standard for semi-supervised VOS) |

Example usage:

```bash
python sav_dataset/sav_evaluator.py --gt_root /path/to/gt_masks --pred_root /path/to/pred_masks
```

Sources: [sav_dataset/sav_evaluator.py:44-79](), [sav_dataset/sav_evaluator.py:80-89]()

## Output Format

The evaluation results are presented in two formats:

1. **Console Output**: If verbose mode is enabled, detailed results are printed to the console, showing per-video and global metrics.

2. **CSV Report**: A CSV file named `results.csv` is saved in the prediction root directory with the following format:

```
sequence,obj, J&F,   J,   F
Global score,   , 75.3, 72.1, 78.5
video_name,001, 80.1, 78.5, 81.7
video_name,002, 72.6, 69.8, 75.4
...
```

This format provides:
- Overall global scores across all objects and videos
- Per-object scores for each video
- All three metrics (J&F, J, F) reported for each entry

Sources: [sav_dataset/utils/sav_benchmark.py:457-481]()

## Special Evaluation Considerations

### First and Last Frame Skipping

By default, the evaluation system skips the first and last frames of each video. This is standard practice in semi-supervised video object segmentation evaluation (like DAVIS benchmark) because:

1. The first frame often provides the initial segmentation (annotation)
2. The last frame may have special handling in some methods

This behavior can be changed using the `--do_not_skip_first_and_last_frame` flag.

### Multi-dataset Evaluation

The system supports evaluating on multiple datasets at once, calculating metrics separately for each dataset as well as globally.

Sources: [sav_dataset/utils/sav_benchmark.py:344-351](), [sav_dataset/sav_evaluator.py:70-77]()

---

