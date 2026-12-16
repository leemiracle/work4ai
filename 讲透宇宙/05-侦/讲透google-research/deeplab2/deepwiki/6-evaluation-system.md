<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/deeplab2 · page 6 Evaluation System · fetched 2026-11-24 -->

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluator.proto](evaluator.proto)
- [model/builder_test.py](model/builder_test.py)
- [model/post_processor/max_deeplab.py](model/post_processor/max_deeplab.py)
- [model/post_processor/max_deeplab_test.py](model/post_processor/max_deeplab_test.py)
- [model/utils.py](model/utils.py)
- [trainer/evaluator.py](trainer/evaluator.py)
- [trainer/vis.py](trainer/vis.py)
- [utils/panoptic_instances.py](utils/panoptic_instances.py)

</details>



The Evaluation System in DeepLab2 provides mechanisms to assess the performance of trained models on various segmentation tasks including semantic, instance, panoptic, and video panoptic segmentation. It handles metric calculation, prediction post-processing, visualization, and result storage.

For training functionality, see [Training System](#5). For model architecture details, see [Model Architecture](#3).

## System Architecture

The evaluation system consists of several key components that work together to provide comprehensive model assessment:

```mermaid
graph TD
    config["EvaluatorOptions Config"] --> Evaluator["Evaluator Class"]
    
    subgraph "Evaluation System"
        Evaluator --> Metrics["Metrics"]
        Evaluator --> PostProcessors["Post-Processors"]
        Evaluator --> Visualization["Visualization"]
        
        Metrics --> IoU["Mean IoU"]
        Metrics --> PQ["PanopticQuality"]
        Metrics --> AP["Instance AP"]
        Metrics --> STQ["STQuality"]
        Metrics --> VPQ["VideoPanopticQuality"]
        Metrics --> DepthMetrics["DepthMetrics"]
        
        PostProcessors --> PDLabProcessor["PanopticDeepLab Processor"]
        PostProcessors --> MaXProcessor["MaX-DeepLab Processor"]
        PostProcessors --> ViPProcessor["ViP-DeepLab Processor"]
        
        Visualization --> SavePredictions["store_predictions()"]
        Visualization --> StoreRawPredictions["store_raw_predictions()"]
    end
    
    Model["DeepLab Model"] --> Evaluator
    Dataset["Evaluation Dataset"] --> Evaluator
    Evaluator --> Results["Evaluation Metrics"]
    Evaluator --> VisOutput["Visualization Output"]
    Evaluator --> RawPreds["Raw Predictions"]
```

Sources: [trainer/evaluator.py:45-67](). [trainer/vis.py:164-329](), [trainer/vis.py:331-448]().

## Evaluation Process

The evaluation system follows a standardized process implemented through the `Evaluator` class, which inherits from `orbit.StandardEvaluator`. Here's how the process flows:

```mermaid
flowchart TD
    Start["Start Evaluation"] --> Init["Initialize Metrics\n(eval_begin)"]
    Init --> DatasetIterator["Create Dataset Iterator"]
    DatasetIterator --> EvalLoop["Evaluation Loop"]
    
    subgraph "Per-Step Processing"
        EvalLoop --> ModelInference["Run Model Inference\n(eval_step)"]
        ModelInference --> UndoPreprocessing["Undo Preprocessing\n(utils.undo_preprocessing)"]
        UndoPreprocessing --> UpdateMetrics["Update Metrics\n(eval_reduce)"]
        UpdateMetrics --> Visualize["Visualize & Store Results\n(vis.store_predictions)"]
    end
    
    EvalLoop --> FinalizeMetrics["Compute Final Metrics\n(eval_end)"]
    FinalizeMetrics --> LogResults["Log Evaluation Results"]
    LogResults --> End["End Evaluation"]
```

Sources: [trainer/evaluator.py:127-141](), [trainer/evaluator.py:143-189](), [trainer/evaluator.py:326-410](), [trainer/evaluator.py:262-325]().

The evaluation process is implemented through four key methods:

1. `eval_begin()`: Resets metrics and creates output directories
2. `eval_step()`: Processes a batch of data through the model
3. `eval_reduce()`: Updates metrics with prediction results
4. `eval_end()`: Finalizes metrics and returns evaluation results

## Supported Tasks and Metrics

The system determines which metrics to use based on the supported tasks in the model configuration:

```mermaid
graph LR
    subgraph "Tasks"
        SemanticSeg["Semantic Segmentation"]
        PanopticSeg["Panoptic Segmentation"]
        InstanceSeg["Instance Segmentation"]
        VideoSeg["Video Panoptic Segmentation"]
        DepthVideoSeg["Depth-Aware Video Panoptic Segmentation"]
    end
    
    subgraph "Evaluation Metrics"
        IoU["MeanIoU\n(semantic accuracy)"]
        PQ["PanopticQuality\n(PQ, SQ, RQ)"]
        AP["Average Precision\n(AP_Mask)"] 
        STQ["STQuality\n(STQ, AQ, IoU)"]
        VPQ["VideoPanopticQuality\n(VPQ metrics)"]
        Depth["DepthMetrics\n(SILog, ErrorRel)"]
    end
    
    SemanticSeg --> IoU
    PanopticSeg --> PQ
    InstanceSeg --> AP
    VideoSeg --> STQ
    DepthVideoSeg --> VPQ
    DepthVideoSeg --> Depth
```

Sources: [trainer/evaluator.py:92-126](), [trainer/evaluator.py:276-324]().

### Metric Initialization

Metrics are initialized based on the supported tasks detected in the configuration:

```python
self._eval_iou_metric = tf.keras.metrics.MeanIoU(self._dataset_info.num_classes, 'IoU')

if common.TASK_PANOPTIC_SEGMENTATION in self._supported_tasks:
  self._eval_pq_metric = panoptic_quality.PanopticQuality(...)
  
if common.TASK_INSTANCE_SEGMENTATION in self._supported_tasks:
  self._eval_ap_metric = instance_ap.PanopticInstanceAveragePrecision(...)
  
if common.TASK_VIDEO_PANOPTIC_SEGMENTATION in self._supported_tasks:
  self._eval_tracking_metric = stq.STQuality(...)
  
if common.TASK_DEPTH_AWARE_VIDEO_PANOPTIC_SEGMENTATION in self._supported_tasks:
  self._eval_vpq_metric = vpq.VideoPanopticQuality(...)
  self._eval_depth_metric = depth_metrics.DepthMetrics()
```

Sources: [trainer/evaluator.py:92-126]().

## Post-Processing

The post-processing pipeline converts raw model outputs into final prediction formats:

```mermaid
flowchart TD
    ModelOutputs["Model Raw Outputs"] --> TaskType{"Task Type"}
    
    TaskType -->|"Semantic"| Semantic["Semantic Map"]
    TaskType -->|"Panoptic\n(PanopticDeepLab)"| PDLab["Center + Offset\nProcessing"]
    TaskType -->|"Panoptic\n(MaX-DeepLab)"| MaX["MaX-DeepLab\nProcessing"]
    
    PDLab --> CenterHeatmap["Process Center\nHeatmap"]
    CenterHeatmap --> Offset["Apply Center\nOffsets"]
    Offset --> InstanceMap["Generate\nInstance Map"]
    InstanceMap --> PDLabMerge["Merge with\nSemantic Map"]
    
    MaX --> PostProcType{"Post-Processing\nStrategy"}
    PostProcType -->|"pixelwise"| PixelWise["Pixel-wise\nPost-Processing"]
    PostProcType -->|"maskwise"| MaskWise["Mask-wise\nPost-Processing"]
    
    PixelWise --> GetMaskID["_get_mask_id_and_semantic_maps()"]
    MaskWise --> MaskThresh["Apply Confidence\nThresholds"]
    MaskThresh --> MaskReorder["Reorder Masks by\nConfidence Score"]
    MaskReorder --> PasteMasks["Paste Binary Masks\nSequentially"]
    PasteMasks --> GetMaskID
    
    GetMaskID --> MergeMaps["_merge_mask_id_and_semantic_maps()"]
    MergeMaps --> FilterSizes["Filter by\nArea Thresholds"]
    
    Semantic --> PanopticOutput["Final Segmentation Output"]
    PDLabMerge --> PanopticOutput
    FilterSizes --> PanopticOutput
```

Sources: [model/post_processor/max_deeplab.py:133-488](), [model/utils.py:109-146]().

### MaX-DeepLab Post-Processing

For MaX-DeepLab, the post-processing pipeline includes these key functions:

1. `_get_mask_id_and_semantic_maps`: Processes pixel-space mask logits and transformer class probabilities
2. `_merge_mask_id_and_semantic_maps`: Combines mask ID maps and semantic maps into final panoptic segmentation
3. `_filter_by_count`: Filters segments based on area thresholds

The system supports two post-processing strategies:
- `pixelwise`: Uses argmax operations on pixel and transformer class logits
- `maskwise`: Applies thresholding to create binary masks which are then pasted sequentially based on confidence

Sources: [model/post_processor/max_deeplab.py:133-488](), [evaluator.proto:42-77]().

## Visualization

The evaluation system can visualize and store various prediction outputs:

| Output Type | Function | Description |
|-------------|----------|-------------|
| Semantic prediction | `save_annotation()` | Color-coded class maps |
| Instance prediction | `create_rgb_from_instance_map()` | Color-coded instance maps |
| Panoptic prediction | `save_parsing_result()` | Combined semantic and instance |
| Center heatmap | `overlay_heatmap_on_image()` | Visualized instance centers |
| Offset prediction | `flow_to_color()` | Vector field visualization |
| Error analysis | `save_annotation()` | Maps showing prediction errors |

Sources: [trainer/vis.py:331-448]().

### Raw Prediction Storage

The system can store raw predictions in various formats for further analysis or test server submission:

```python
def store_raw_predictions(predictions, image_filename, dataset_info, save_dir, sequence,
                          raw_panoptic_format='two_channel_png',
                          convert_to_eval=True):
```

Supported formats for panoptic predictions:
- `two_channel_png`: R-channel for semantic labels, G-channel for instance IDs
- `three_channel_png`: RGB channels for semantic and instance IDs
- `two_channel_numpy_array`: NumPy array with semantic and instance channels

Sources: [trainer/vis.py:164-329]().

## Configuration

The evaluation system is configured through the `EvaluatorOptions` protocol buffer:

| Category | Key Parameters | Description |
|----------|----------------|-------------|
| **Scheduling** | `eval_steps`, `eval_interval` | Control when and how long to run evaluation |
| **Thresholds** | `center_score_threshold`, `transformer_class_confidence_threshold` | Set confidence thresholds |
| **Area Filters** | `stuff_area_limit`, `thing_area_limit` | Filter segments based on area |
| **Post-processing** | `transformer_post_processing` | Choose between "pixelwise" or "maskwise" |
| **Visualization** | `save_predictions`, `num_vis_samples` | Control visualization output |
| **Raw Predictions** | `save_raw_predictions`, `raw_panoptic_format` | Configure raw prediction storage |

Sources: [evaluator.proto:20-131]().

## Implementation Notes

The Evaluator implementation has some important characteristics to be aware of:

1. **Performance Consideration**: As noted in the code: "The evaluator is not well-optimized for inference speed. There are some redundant outputs, e.g., visualization results, evaluation loss, and so on. We still compute them in this implementation with the goal to provide more detailed information for research development. One should remove those redundant outputs for a faster inference speed."

2. **Batch Size Limitation**: The current implementation only supports a batch size of 1 during evaluation due to the need to resize predictions to the original image dimensions.

3. **TensorFlow Function Support**: The system can use TensorFlow function compilation for evaluation steps which improves performance, controlled by the `use_tf_function` configuration option.

Sources: [trainer/evaluator.py:16-23](), [trainer/evaluator.py:190-192]().

---

