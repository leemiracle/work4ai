<!-- source: DeepWiki mcp.deepwiki.com · repo open-mmlab/mmdetection · page 8 Tools and Utilities · fetched 2026-11-19 -->

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/test.yml](.circleci/test.yml)
- [.dev_scripts/benchmark_valid_flops.py](.dev_scripts/benchmark_valid_flops.py)
- [.dev_scripts/gather_models.py](.dev_scripts/gather_models.py)
- [MANIFEST.in](MANIFEST.in)
- [configs/simple_copy_paste/metafile.yml](configs/simple_copy_paste/metafile.yml)
- [dataset-index.yml](dataset-index.yml)
- [demo/demo_multi_model.py](demo/demo_multi_model.py)
- [docs/en/user_guides/dataset_prepare.md](docs/en/user_guides/dataset_prepare.md)
- [docs/en/user_guides/useful_hooks.md](docs/en/user_guides/useful_hooks.md)
- [docs/en/user_guides/useful_tools.md](docs/en/user_guides/useful_tools.md)
- [docs/zh_cn/user_guides/dataset_prepare.md](docs/zh_cn/user_guides/dataset_prepare.md)
- [docs/zh_cn/user_guides/useful_hooks.md](docs/zh_cn/user_guides/useful_hooks.md)
- [docs/zh_cn/user_guides/useful_tools.md](docs/zh_cn/user_guides/useful_tools.md)
- [mmdet/models/layers/normed_predictor.py](mmdet/models/layers/normed_predictor.py)
- [mmdet/models/roi_heads/sparse_roi_head.py](mmdet/models/roi_heads/sparse_roi_head.py)
- [mmdet/models/utils/wbf.py](mmdet/models/utils/wbf.py)
- [mmdet/utils/util_random.py](mmdet/utils/util_random.py)
- [pytest.ini](pytest.ini)
- [tests/test_models/test_seg_heads/test_panoptic_fpn_head.py](tests/test_models/test_seg_heads/test_panoptic_fpn_head.py)
- [tools/analysis_tools/analyze_results.py](tools/analysis_tools/analyze_results.py)
- [tools/analysis_tools/benchmark.py](tools/analysis_tools/benchmark.py)
- [tools/analysis_tools/confusion_matrix.py](tools/analysis_tools/confusion_matrix.py)
- [tools/analysis_tools/eval_metric.py](tools/analysis_tools/eval_metric.py)
- [tools/analysis_tools/fuse_results.py](tools/analysis_tools/fuse_results.py)
- [tools/analysis_tools/get_flops.py](tools/analysis_tools/get_flops.py)
- [tools/analysis_tools/optimize_anchors.py](tools/analysis_tools/optimize_anchors.py)
- [tools/analysis_tools/test_robustness.py](tools/analysis_tools/test_robustness.py)
- [tools/dataset_converters/scripts/preprocess_coco2017.sh](tools/dataset_converters/scripts/preprocess_coco2017.sh)
- [tools/dataset_converters/scripts/preprocess_voc2007.sh](tools/dataset_converters/scripts/preprocess_voc2007.sh)
- [tools/dataset_converters/scripts/preprocess_voc2012.sh](tools/dataset_converters/scripts/preprocess_voc2012.sh)
- [tools/misc/print_config.py](tools/misc/print_config.py)
- [tools/model_converters/publish_model.py](tools/model_converters/publish_model.py)
- [tools/model_converters/upgrade_model_version.py](tools/model_converters/upgrade_model_version.py)
- [tools/model_converters/upgrade_ssd_version.py](tools/model_converters/upgrade_ssd_version.py)

</details>



MMDetection offers a comprehensive suite of tools for analysis, benchmarking, dataset preparation, model conversion, and deployment. This page documents the available utilities in the MMDetection codebase to help users extract insights from their models, convert between formats, analyze performance, and deploy their trained models.

This page focuses on standalone command-line utilities. For information about dataset preparation, see [Dataset Prepare](#5.3). For information about training and inference, see [Training](#6) and [Inference](#7) respectively.

## Overview of Available Tools

MMDetection provides a wide range of tools organized into the following categories:

```mermaid
flowchart TD
    subgraph "Tools Categories"
        A["Analysis Tools"] --> A1["Result Analysis"]
        A --> A2["Log Analysis"]
        A --> A3["Benchmarking"]
        A --> A4["Visualization"]
        A --> A5["Error Analysis"]
        A --> A6["Optimization"]
        
        B["Model Conversion Tools"] --> B1["Format Conversion"]
        B --> B2["Version Migration"]
        B --> B3["Publishing Tools"]
        
        C["Dataset Tools"] --> C1["Dataset Conversion"]
        C --> C2["Dataset Download"]
        C --> C3["Dataset Analysis"]
        
        D["Deployment Tools"] --> D1["Model Serving"]
        D --> D2["ONNX Conversion"]
        
        E["Miscellaneous"] --> E1["Config Utilities"]
        E --> E2["Development Helpers"]
    end
```

Sources: [docs/en/user_guides/useful_tools.md](), [tools/analysis_tools/analyze_results.py](), [tools/analysis_tools/benchmark.py](), [tools/model_converters/publish_model.py]()

## Analysis Tools

Analysis tools help you assess model performance, interpret results, and gain insights into your models' behavior.

### Log Analysis

The log analysis tool allows you to plot loss/mAP curves from training logs and calculate average training speed.

```shell
# Plot loss curves
python tools/analysis_tools/analyze_logs.py plot_curve ${LOG_FILE} [--keys ${KEYS}] [--title ${TITLE}] [--legend ${LEGEND}] [--out ${OUT_FILE}]

# Calculate training speed
python tools/analysis_tools/analyze_logs.py cal_train_time ${LOG_FILE} [--include-outliers]
```

**Example:**
```shell
# Plot classification and regression loss curves
python tools/analysis_tools/analyze_logs.py plot_curve log.json --keys loss_cls loss_bbox --out losses.pdf

# Compare bbox mAP from two runs
python tools/analysis_tools/analyze_logs.py plot_curve log1.json log2.json --keys bbox_mAP --legend run1 run2
```

Sources: [docs/en/user_guides/useful_tools.md:4-49](), [docs/zh_cn/user_guides/useful_tools.md:4-49]()

### Results Analysis

The results analysis tool calculates per-image mAP and visualizes the best and worst performing detections.

```shell
python tools/analysis_tools/analyze_results.py \
      ${CONFIG} \
      ${PREDICTION_PATH} \
      ${SHOW_DIR} \
      [--show] \
      [--wait-time ${WAIT_TIME}] \
      [--topk ${TOPK}] \
      [--show-score-thr ${SHOW_SCORE_THR}] \
      [--cfg-options ${CFG_OPTIONS}]
```

Arguments:
- `config`: Model config file path
- `prediction_path`: Path to prediction results (pickle format) from `tools/test.py`
- `show_dir`: Directory to save visualized images
- `--topk`: Number of top and bottom performing images to save (default: 20)
- `--show-score-thr`: Score threshold for detections (default: 0)

Sources: [docs/en/user_guides/useful_tools.md:51-112](), [tools/analysis_tools/analyze_results.py]()

### Performance Benchmarking

#### FLOPs and Parameters Calculation

Compute model complexity (FLOPs and parameter count):

```shell
python tools/analysis_tools/get_flops.py ${CONFIG_FILE} [--shape ${INPUT_SHAPE}]
```

Output example:
```
==============================
Input shape: (3, 1280, 800)
Flops: 239.32 GFLOPs
Params: 37.74 M
==============================
```

Notes:
- FLOPs depend on input shape (default: 1, 3, 1280, 800)
- Some operators like GN and custom operators may not be counted
- Two-stage detector FLOPs depend on proposal count

Sources: [docs/en/user_guides/useful_tools.md:362-386](), [tools/analysis_tools/get_flops.py]()

#### FPS Benchmarking

Measure model inference speed:

```shell
python -m torch.distributed.launch --nproc_per_node=1 --master_port=${PORT} tools/analysis_tools/benchmark.py \
    ${CONFIG} \
    [--checkpoint ${CHECKPOINT}] \
    [--repeat-num ${REPEAT_NUM}] \
    [--max-iter ${MAX_ITER}] \
    [--log-interval ${LOG_INTERVAL}] \
    --launcher pytorch
```

Sources: [docs/en/user_guides/useful_tools.md:481-501](), [tools/analysis_tools/benchmark.py]()

### Confusion Matrix

The confusion matrix tool analyzes detection results and generates a confusion matrix visualization.

```shell
python tools/analysis_tools/confusion_matrix.py ${CONFIG} ${DETECTION_RESULTS} ${SAVE_DIR} --show
```

Example output:

![Confusion Matrix Example]

Sources: [docs/en/user_guides/useful_tools.md:569-585](), [tools/analysis_tools/confusion_matrix.py]()

### Error Analysis for COCO

Analyze COCO results by different error categories:

```shell
python tools/analysis_tools/coco_error_analysis.py ${RESULT} ${OUT_DIR} [--ann ${ANN}] [--types ${TYPES[TYPES...]}]
```

Example:
```shell
# Analyze bbox errors
python tools/analysis_tools/coco_error_analysis.py \
       results.bbox.json \
       results \
       --ann=data/coco/annotations/instances_val2017.json
```

Sources: [docs/en/user_guides/useful_tools.md:213-254](), [docs/zh_cn/user_guides/useful_tools.md:213-254]()

### Robustness Testing

Evaluates model robustness against various corruptions like noise, blur, weather effects, etc.

```shell
python tools/analysis_tools/test_robustness.py ${CONFIG} ${CHECKPOINT} \
       --out ${OUTPUT_FILE} \
       --corruptions ${CORRUPTION_TYPES} \
       --severities ${SEVERITY_LEVELS}
```

Available corruption types:
- Individual: `gaussian_noise`, `shot_noise`, `impulse_noise`, `defocus_blur`, etc.
- Groups: `all`, `benchmark`, `noise`, `blur`, `weather`, `digital`

Sources: [docs/en/user_guides/useful_tools.md:475-478](), [tools/analysis_tools/test_robustness.py]()

### YOLO Anchor Optimization

Optimize anchor boxes for YOLO models using:
1. K-means clustering
2. Differential evolution

```shell
# Using k-means
python tools/analysis_tools/optimize_anchors.py ${CONFIG} --algorithm k-means --input-shape ${INPUT_SHAPE [WIDTH HEIGHT]} --output-dir ${OUTPUT_DIR}

# Using differential evolution
python tools/analysis_tools/optimize_anchors.py ${CONFIG} --algorithm differential_evolution --input-shape ${INPUT_SHAPE [WIDTH HEIGHT]} --output-dir ${OUTPUT_DIR}
```

Example:
```shell
python tools/analysis_tools/optimize_anchors.py configs/yolo/yolov3_d53_8xb8-320-273e_coco.py --algorithm differential_evolution --input-shape 608 608 --device cuda --output-dir work_dirs
```

Sources: [docs/en/user_guides/useful_tools.md:525-546](), [tools/analysis_tools/optimize_anchors.py]()

### Multi-Model Fusion

Fuse predictions from multiple models using Weighted Boxes Fusion (WBF):

```shell
python tools/analysis_tools/fuse_results.py \
       ${PRED_RESULTS} \
       [--annotation ${ANNOTATION}] \
       [--weights ${WEIGHTS}] \
       [--fusion-iou-thr ${FUSION_IOU_THR}] \
       [--skip-box-thr ${SKIP_BOX_THR}] \
       [--conf-type ${CONF_TYPE}] \
       [--eval-single ${EVAL_SINGLE}] \
       [--save-fusion-results ${SAVE_FUSION_RESULTS}] \
       [--out-dir ${OUT_DIR}]
```

Parameters:
- `--weights`: Model weights for fusion (default: equal weights)
- `--fusion-iou-thr`: IoU threshold for matching (default: 0.55)
- `--skip-box-thr`: Confidence threshold to exclude from fusion (default: 0)
- `--conf-type`: Confidence computation method (`avg`, `max`, `box_and_model_avg`, `absent_model_aware_avg`)

Sources: [docs/en/user_guides/useful_tools.md:114-186](), [tools/analysis_tools/fuse_results.py](), [mmdet/models/utils/wbf.py]()

### Evaluation Metrics

Run a standalone evaluation with specific metrics:

```shell
python tools/analysis_tools/eval_metric.py ${CONFIG} ${PKL_RESULTS} [--cfg-options ${CFG_OPTIONS}]
```

Sources: [docs/en/user_guides/useful_tools.md:505-513](), [tools/analysis_tools/eval_metric.py]()

### Separated & Occluded Mask Metric

Evaluate detection of occluded vs separated instances:

```shell
python tools/analysis_tools/coco_occluded_separated_recall.py results.pkl --out occluded_separated_recall.json
```

Sample output:
```
+-----------+--------+-------------+
| mask type | recall | num correct |
+-----------+--------+-------------+
| occluded  | 58.79% | 3263        |
| separated | 31.94% | 1125        |
+-----------+--------+-------------+
```

Sources: [docs/en/user_guides/useful_tools.md:587-636]()

## Visualization Tools

### Dataset Visualization

Browse dataset images and annotations visually:

```shell
python tools/analysis_tools/browse_dataset.py ${CONFIG} [--output-dir ${OUTPUT_DIR}] [--not-show] [--show-interval ${SHOW_INTERVAL}]
```

Sources: [docs/en/user_guides/useful_tools.md:189-198]()

### Model Visualization

Visualize model architecture by first converting to ONNX format (limited support, RetinaNet supported).

Sources: [docs/en/user_guides/useful_tools.md:200-207]()

### Detection Result Visualization

MMDetection also offers [DetVisGUI](https://github.com/Chien-Hung/DetVisGUI/tree/mmdetection) for lightweight visualization of detection results.

Sources: [docs/en/user_guides/useful_tools.md:209-210]()

## Model Conversion Tools

```mermaid
flowchart TD
    subgraph "Model Conversion Workflow"
        A["MMDetection Models"] -->|"publish_model.py"| B["Deployable Models"]
        A -->|"regnet2mmdet.py"| A
        A -->|"detectron2pytorch.py"| A
        A -->|"upgrade_model_version.py"| A
        A -->|"upgrade_ssd_version.py"| A
        
        B -->|"mmdet2torchserve.py"| C["TorchServe Model"]
        
        A -->|"ONNX Conversion"| D["ONNX Model"]
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [docs/en/user_guides/useful_tools.md:389-445](), [tools/model_converters/publish_model.py]()

### Model Publishing

Prepare a model for publication:

```shell
python tools/model_converters/publish_model.py ${INPUT_FILENAME} ${OUTPUT_FILENAME}
```

This tool:
1. Converts model weights to CPU tensors
2. Removes optimizer states
3. Computes and appends checksum to filename

Example:
```shell
python tools/model_converters/publish_model.py work_dirs/faster_rcnn/latest.pth faster_rcnn_r50_fpn_1x_20190801.pth
```

Output: `faster_rcnn_r50_fpn_1x_20190801-{hash id}.pth`

Sources: [docs/en/user_guides/useful_tools.md:423-445](), [tools/model_converters/publish_model.py]()

### Model Version Migration

#### MMDetection 1.x to 2.x

```shell
python tools/model_converters/upgrade_model_version.py ${IN_FILE} ${OUT_FILE} [--num-classes NUM_CLASSES]
```

#### RegNet to MMDetection

```shell
python tools/model_converters/regnet2mmdet.py ${SRC} ${DST}
```

#### Detectron ResNet to PyTorch

```shell
python tools/model_converters/detectron2pytorch.py ${SRC} ${DST} ${DEPTH}
```

#### SSD Version Upgrade

```shell
python tools/model_converters/upgrade_ssd_version.py ${IN_FILE} ${OUT_FILE}
```

Sources: [docs/en/user_guides/useful_tools.md:394-421](), [tools/model_converters/upgrade_model_version.py](), [tools/model_converters/upgrade_ssd_version.py]()

## Dataset Tools

### Dataset Conversion

Convert between dataset formats:

```shell
# Convert Cityscapes to COCO format
python tools/dataset_converters/cityscapes.py ${CITYSCAPES_PATH} [--img-dir ${IMG_DIR}] [--gt-dir ${GT_DIR}] [-o ${OUT_DIR}] [--nproc ${NPROC}]

# Convert Pascal VOC to COCO format
python tools/dataset_converters/pascal_voc.py ${DEVKIT_PATH} [-o ${OUT_DIR}]
```

Sources: [docs/en/user_guides/useful_tools.md:447-454]()

### Dataset Download

Download common datasets:

```shell
# Download COCO 2017
python tools/misc/download_dataset.py --dataset-name coco2017

# Download Pascal VOC 2007
python tools/misc/download_dataset.py --dataset-name voc2007

# Download LVIS
python tools/misc/download_dataset.py --dataset-name lvis
```

For users in China, datasets can also be downloaded from [OpenDataLab](https://opendatalab.com/?source=OpenMMLab%20GitHub).

Sources: [docs/en/user_guides/useful_tools.md:456-472](), [docs/zh_cn/user_guides/dataset_prepare.md:282-309]()

## Deployment Tools

### Model Serving with TorchServe

MMDetection supports deploying models via TorchServe:

#### 1. Install TorchServe

```shell
python -m pip install torchserve torch-model-archiver torch-workflow-archiver nvgpu
```

#### 2. Convert to TorchServe format

```shell
python tools/deployment/mmdet2torchserve.py ${CONFIG_FILE} ${CHECKPOINT_FILE} \
--output-folder ${MODEL_STORE} \
--model-name ${MODEL_NAME}
```

#### 3. Start TorchServe

```shell
torchserve --start --ncs \
  --model-store ${MODEL_STORE} \
  --models ${MODEL_NAME}.mar
```

#### 4. Test deployment

```shell
curl -O https://raw.githubusercontent.com/pytorch/serve/master/docs/images/3dogs.jpg
curl http://127.0.0.1:8080/predictions/${MODEL_NAME} -T 3dogs.jpg
```

#### 5. Compare with PyTorch results

```shell
python tools/deployment/test_torchserver.py ${IMAGE_FILE} ${CONFIG_FILE} ${CHECKPOINT_FILE} ${MODEL_NAME} \
[--inference-addr ${INFERENCE_ADDR}] [--device ${DEVICE}] [--score-thr ${SCORE_THR}]
```

Sources: [docs/en/user_guides/useful_tools.md:256-358]()

## Miscellaneous Utilities

### Config Examination

Print full configurations with expanded imports:

```shell
python tools/misc/print_config.py ${CONFIG} [--options ${OPTIONS}]
```

Sources: [docs/en/user_guides/useful_tools.md:515-522](), [tools/misc/print_config.py]()

### Model Collection

`tools/gather_models.py` helps collect benchmark models:

```shell
python tools/misc/gather_models.py ${ROOT} --out ${OUT_DIR} [--best]
```

This utility:
1. Finds all models in a directory
2. Converts checkpoints to a standardized format
3. Collects metrics and generates metadata files

Sources: [.dev_scripts/gather_models.py]()

## Tool Calling Workflow

The diagram below illustrates the typical workflow for using MMDetection tools:

```mermaid
flowchart TD
    subgraph "Model Development Lifecycle"
        A["Data Preparation"] --> B["Training"]
        B --> C["Evaluation"]
        C --> D["Analysis"]
        D --> E["Deployment"]
        
        A1["Dataset Download/Convert<br>download_dataset.py<br>dataset_converters/*.py"] --> A
        A2["Dataset Visualization<br>browse_dataset.py"] --> A
        
        B1["Config Examination<br>print_config.py"] --> B
        B2["Anchor Optimization<br>optimize_anchors.py"] --> B
        
        C1["Testing<br>test.py"] --> C
        C2["Evaluation<br>eval_metric.py"] --> C
        
        D1["Results Analysis<br>analyze_results.py"] --> D
        D2["Log Analysis<br>analyze_logs.py"] --> D
        D3["Error Analysis<br>coco_error_analysis.py"] --> D
        D4["Robustness Testing<br>test_robustness.py"] --> D
        D5["Confusion Matrix<br>confusion_matrix.py"] --> D
        D6["Model Complexity<br>get_flops.py"] --> D
        D7["Benchmarking<br>benchmark.py"] --> D
        
        E1["Model Publication<br>publish_model.py"] --> E
        E2["Model Conversion<br>model_converters/*.py"] --> E
        E3["Model Serving<br>mmdet2torchserve.py"] --> E
    end
```

Sources: [docs/en/user_guides/useful_tools.md]()

## Development Tools

These tools are primarily for MMDetection developers:

### Memory Profiler Hook

```python
custom_hooks = [
    dict(type='MemoryProfilerHook', interval=50)
]
```

This hook monitors memory usage during training, helping detect memory leaks and abnormal memory consumption.

Sample output:
```
The system has 250 GB (246360 MB + 9407 MB) of memory and 8 GB (5740 MB + 2452 MB) of swap memory in total. Currently 9407 MB (4.4%) of memory and 5740 MB (29.9%) of swap memory were consumed. And the current training process consumed 5434 MB of memory.
```

Sources: [docs/en/user_guides/useful_hooks.md:10-33](), [docs/zh_cn/user_guides/useful_hooks.md:10-35]()

### Check Invalid Loss Hook

```python
custom_hooks = [
    dict(type='CheckInvalidLossHook', interval=50)
]
```

This hook monitors for NaN or infinite losses during training.

Sources: [docs/en/user_guides/useful_hooks.md:45-103](), [docs/zh_cn/user_guides/useful_hooks.md:47-107]()

### Additional Development Hooks

MMDetection also provides specialized hooks like:
- `NumClassCheckHook`: Verifies class count consistency 
- `SetEpochInfoHook`: Updates epoch information
- `SyncNormHook`: Synchronizes normalization layers
- `YOLOXLrUpdaterHook`: Special learning rate updater for YOLOX
- `YOLOXModeSwitchHook`: Handles YOLOX training mode switching

Sources: [docs/en/user_guides/useful_hooks.md:6-44]()

---

