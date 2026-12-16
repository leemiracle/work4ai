<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/pix2seq · extra page Instance Segmentation and Keypoint Detection · fetched 2026-11-24 -->

# Instance Segmentation and Keypoint Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tasks/instance_segmentation.py](tasks/instance_segmentation.py)
- [tasks/keypoint_detection.py](tasks/keypoint_detection.py)

</details>



## Purpose and Scope

This document describes the implementation of instance segmentation and keypoint detection tasks in the Pix2Seq framework. While object detection (covered in [Object Detection](#3.2.1)) predicts bounding boxes and classes, instance segmentation adds pixel-precise masks for each object, and keypoint detection adds anatomical keypoints (like joints for human poses). Both tasks leverage Pix2Seq's sequence-based approach, representing visual concepts as sequences that can be generated via autoregressive decoders.

## Overview

In Pix2Seq, instance segmentation and keypoint detection follow the same core concept: transforming visual recognition problems into sequence prediction tasks. Both tasks extend basic object detection by:

1. First obtaining object bounding boxes (either predicted or from ground truth)
2. Then using these boxes as context to predict more detailed annotations (polygon points or keypoints)
3. Converting these sequence predictions back into spatial representations (masks or keypoint coordinates)

```mermaid
flowchart LR
    subgraph Input["Input Processing"]
        image["Input Image"]
    end
    
    subgraph Detection["Object Detection"]
        image --> boxes["Bounding Boxes"]
        image --> classes["Object Classes"]
    end
    
    subgraph Detail["Instance Details"]
        boxes --> insPrompt["Instance-specific Prompts"]
        classes --> insPrompt
        insPrompt --> seqGen["Sequence Generation"]
    end
    
    subgraph Output["Task-Specific Output"]
        seqGen --> polygons["Polygon Points\n(Instance Segmentation)"]
        seqGen --> keypoints["Keypoints\n(Keypoint Detection)"]
        polygons --> masks["Binary Masks"]
    end
```

Sources: [tasks/instance_segmentation.py:130-172](), [tasks/keypoint_detection.py:139-198]()

## Implementation Architecture

Both instance segmentation and keypoint detection are implemented as subclasses of the base `Task` class, with similar processing pipelines but task-specific details:

```mermaid
classDiagram
    class Task {
        +preprocess_single()
        +preprocess_batched()
        +infer()
        +postprocess_tpu()
        +postprocess_cpu()
        +evaluate()
    }
    
    class TaskInstanceSegmentation {
        +task_vocab_id
        +_coco_metrics
        +preprocess_single()
        +preprocess_batched()
        +infer()
        +postprocess_tpu()
        +postprocess_cpu()
        +evaluate()
    }
    
    class TaskKeypointDetection {
        +task_vocab_id
        +_coco_metrics
        +preprocess_single()
        +preprocess_batched()
        +infer()
        +postprocess_tpu()
        +postprocess_cpu()
        +evaluate()
    }
    
    Task <|-- TaskInstanceSegmentation
    Task <|-- TaskKeypointDetection
```

Sources: [tasks/instance_segmentation.py:36-38](), [tasks/keypoint_detection.py:35-37]()

### Data Flow Pipeline

Both tasks follow this general processing pipeline:

```mermaid
flowchart TD
    subgraph Preprocessing["Preprocessing"]
        dataset["Dataset"] --> preprocess["preprocess_single()"]
        preprocess --> batched["preprocess_batched()"]
        batched --> model["Model Input"]
    end
    
    subgraph Inference["Inference"]
        model --> detectionPrompt["Task ID + Prompt\n(Object Detection)"]
        detectionPrompt --> detectionOutput["Bounding Boxes\nand Classes"]
        detectionOutput --> instancePrompt["Instance-specific Prompts"]
        instancePrompt --> instanceOutput["Predicted Sequences"]
    end
    
    subgraph Postprocessing["Postprocessing"]
        instanceOutput --> decode["Decode Sequences to Points"]
        decode --> rescale["Rescale to Original Image"]
        rescale --> taskOutput["Task-specific Output\n(Masks or Keypoints)"]
    end
    
    subgraph Evaluation["Evaluation"]
        taskOutput --> metrics["COCO Metrics"]
        taskOutput --> viz["Visualization"]
    end
```

Sources: [tasks/instance_segmentation.py:54-128, 174-242](), [tasks/keypoint_detection.py:54-128, 202-282]()

## Instance Segmentation Details

Instance segmentation in Pix2Seq represents object masks as sequences of polygon vertex coordinates. The system handles the conversion between these sequence representations and binary masks.

### Key Components

1. **Sequence Representation**: Object masks are represented as sequences of (x,y) coordinates defining polygon vertices
2. **Polygon to Mask Conversion**: Predicted polygon points are converted to binary masks for evaluation
3. **Ensemble Mechanism**: Multiple predicted masks can be aggregated for better quality

### Sequence Format

For instance segmentation, the sequence follows this structure:

```
[TASK_ID] [CLASS] [YMIN] [XMIN] [YMAX] [XMAX] [Y1] [X1] [Y2] [X2] ... [Yn] [Xn]
```

Where:
- `[TASK_ID]`: Token identifying instance segmentation task
- `[CLASS]`, `[YMIN]`, `[XMIN]`, `[YMAX]`, `[XMAX]`: Object class and bounding box
- `[Y1]`, `[X1]`, ...: Coordinates of polygon vertices defining the mask

Sources: [tasks/instance_segmentation.py:97-113]()

### Inference Process

During inference, the process follows these steps:

1. If not using ground truth boxes, first predict object bounding boxes
2. For each detected object, create an instance-specific prompt with task ID, box, and class
3. Generate sequences of polygon points for each instance
4. Convert polygon points to masks using the COCO mask utility
5. Optionally ensemble multiple mask predictions for better quality

```mermaid
flowchart TD
    subgraph Inference["Inference Pipeline"]
        direction LR
        image["Image"] --> boxPred["Box Prediction"]
        boxPred --> prompt["Build Instance Prompts"]
        prompt --> seqGen["Generate Point Sequences"]
        seqGen --> convert["Convert to RLE Masks"]
        convert --> ensemble["Ensemble Multiple Predictions"]
    end
    
    subgraph Components["Key Functions"]
        buildPrompt["build_instance_prompt_seq()"]
        decodePts["decode_instance_seq_to_points()"]
        toMask["segment_to_mask_rle()"]
        ensembleFn["ensemble_mask_np()"]
    end
    
    prompt --- buildPrompt
    seqGen --- decodePts
    convert --- toMask
    ensemble --- ensembleFn
```

Sources: [tasks/instance_segmentation.py:130-172](), [tasks/instance_segmentation.py:407-449]()

### Mask Conversion and Ensemble

The system uses these key functions for mask processing:

- `segment_to_mask_rle()`: Converts polygon segments to RLE-encoded masks
- `mask_rle_to_mask_np()`: Converts RLE masks to NumPy arrays
- `ensemble_mask_np()`: Combines multiple mask predictions via averaging

Sources: [tasks/instance_segmentation.py:407-449]()

## Keypoint Detection Details

Keypoint detection predicts anatomical keypoints (e.g., joints for human poses) for each detected object. It handles visibility states and provides mechanisms for handling missing keypoints.

### Key Components

1. **Keypoint Representation**: Sequences of (x,y) coordinates for predefined keypoints
2. **Visibility Handling**: Special tokens to indicate invisible keypoints
3. **Missing Keypoint Strategies**: Approaches for handling missing keypoints (e.g., using bounding box center)

### Sequence Format

For keypoint detection, the sequence follows this structure:

```
[TASK_ID] [CLASS] [YMIN] [XMIN] [YMAX] [XMAX] [Y1] [X1] [Y2] [X2] ... [Yn] [Xn]
```

Where:
- `[TASK_ID]`: Token identifying keypoint detection task
- `[CLASS]`, `[YMIN]`, `[XMIN]`, `[YMAX]`, `[XMAX]`: Object class and bounding box
- `[Y1]`, `[X1]`, ...: Coordinates of keypoints (with special values for invisible keypoints)

Sources: [tasks/keypoint_detection.py:93-107]()

### Invisible Keypoint Handling

Keypoint detection has a mechanism for handling invisible or missing keypoints:

1. During training, keypoints can be randomly masked as invisible for robustness
2. During inference, invisible keypoints can be:
   - Suppressed in the output
   - Replaced with the bounding box center
3. For evaluation, different strategies for handling invisible keypoints are available

```mermaid
flowchart TD
    subgraph Training["Training"]
        trainPoints["Keypoint Sequence"] --> randomMask["Random Masking"]
        randomMask --> specToken["Special Invisible Tokens"]
    end
    
    subgraph Inference["Inference"]
        keypoints["Predicted Keypoints"] --> detectInv["Detect Invisible Tokens"]
        detectInv --> strategies["Handling Strategies"]
        strategies --> boxCenter["Replace with\nBox Center"]
        strategies --> suppress["Suppress\nInvisible Token"]
    end
```

Sources: [tasks/keypoint_detection.py:108-132](), [tasks/keypoint_detection.py:255-267]()

### Handling of Missing Keypoints

The system implements several strategies for handling missing or invisible keypoints:

```python
# Strategy 1: Replace invisible keypoint with bbox center
pred_points = tf.where(tf.cast(invisible_point, tf.bool),
                       bbox_center_points, pred_points)

# Strategy 2: Replace instance with no visible keypoint with bbox center (commented out)
# no_keypoint = tf.reduce_prod(utils.tf_float32(invisible_point), -1)
# pred_points = tf.where(tf.cast(tf.expand_dims(no_keypoint, -1), tf.bool),
#                        bbox_center_points, pred_points)
```

Sources: [tasks/keypoint_detection.py:260-267]()

## Evaluation and Metrics

Both tasks use COCO evaluation metrics for performance assessment:

### COCO Metrics Integration

```mermaid
flowchart TD
    subgraph Preprocessing["Metric Setup"]
        config["Metric Config"] --> metricReg["Metric Registry Lookup"]
        metricReg --> cocoMetric["COCO Metrics Instance"]
    end
    
    subgraph Evaluation["Evaluation Flow"]
        prediction["Task Predictions"] --> recordPred["Record Predictions"]
        recordPred --> computeMetrics["Compute Metrics"]
        computeMetrics --> log["Log Metrics"]
    end
    
    subgraph Results["Results Storage"]
        recordPred --> storage["Store Predictions"]
        storage --> resultFile["Result Pickle File"]
    end
```

Sources: [tasks/instance_segmentation.py:326-353](), [tasks/keypoint_detection.py:343-369]()

## Visualization

Both tasks implement specialized visualization functions to display predictions:

- **Instance Segmentation**: `add_image_summary_with_mask()` - Visualizes predicted masks with colored overlays
- **Keypoint Detection**: `add_image_summary_with_keypoints()` - Visualizes keypoints with connections between joints

The keypoint visualization includes a predefined skeleton that connects keypoints representing human joints:

```python
keypoint_edges = [
    [16, 14], [14, 12], [17, 15], [15, 13], [12, 13], [6, 12],
    [7, 13], [6, 7], [6, 8], [7, 9], [8, 10], [9, 11], [2, 3],
    [1, 2], [1, 3], [2, 4], [3, 5], [4, 6], [5, 7]
]
```

Sources: [tasks/instance_segmentation.py:365-383](), [tasks/keypoint_detection.py:382-411]()

## Usage with Multi-Task Models

Both instance segmentation and keypoint detection can be used with the multi-task Pix2Seq models as shown in the README examples:

### Instance Segmentation Evaluation

```bash
config=configs/config_multi_task.py:instance_segmentation@coco/2017_instance_segmentation,vit-b
val_file_pattern=gs://pix2seq/multi_task/data/coco/det_boxes/vit_b_640x640/*.tfrecord
num_samples=8  # Number of masks to aggregate
model_dir=/tmp/pix2seq_eval_ins
python3 run.py --config=$config --model_dir=$model_dir --mode=eval \
  --config.dataset.val_file_pattern=$val_file_pattern \
  --config.task.ensemble_num_samples=$num_samples
```

### Keypoint Detection Evaluation

```bash
config="configs/config_multi_task.py:keypoint_detection@coco/2017_keypoint_detection,vit-b"
val_file_pattern=gs://pix2seq/multi_task/data/coco/det_boxes/vit_b_640x640/*.tfrecord
model_dir=/tmp/pix2seq_eval_key
python3 run.py --config=$config --model_dir=$model_dir --mode=eval \
  --config.dataset.val_file_pattern=$val_file_pattern
```

Sources: [README.md:135-154]()

## Summary

Instance segmentation and keypoint detection in Pix2Seq demonstrate how complex vision tasks can be unified under a sequence-based approach. Both tasks:

1. Extend object detection by adding more detailed annotations
2. Convert spatial coordinates into sequences during preprocessing
3. Generate predictions as sequences that are decoded back to spatial coordinates
4. Use task-specific postprocessing to handle the unique aspects of each task
5. Share evaluation methodology through COCO metrics

This unified approach allows these diverse tasks to be handled by a single model architecture with task-specific prompts and decoders.

---

