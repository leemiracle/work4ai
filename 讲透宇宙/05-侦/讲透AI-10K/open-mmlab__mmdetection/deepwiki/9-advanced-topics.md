<!-- source: DeepWiki mcp.deepwiki.com · repo open-mmlab/mmdetection · page 9 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/glip/README.md](configs/glip/README.md)
- [configs/grounding_dino/README.md](configs/grounding_dino/README.md)
- [configs/grounding_dino/grounding_dino_swin-t_pretrain_obj365_goldg_cap4m.py](configs/grounding_dino/grounding_dino_swin-t_pretrain_obj365_goldg_cap4m.py)
- [configs/grounding_dino/metafile.yml](configs/grounding_dino/metafile.yml)
- [mmdet/models/dense_heads/grounding_dino_head.py](mmdet/models/dense_heads/grounding_dino_head.py)
- [mmdet/models/detectors/glip.py](mmdet/models/detectors/glip.py)
- [mmdet/models/detectors/grounding_dino.py](mmdet/models/detectors/grounding_dino.py)
- [mmdet/models/language_models/bert.py](mmdet/models/language_models/bert.py)
- [mmdet/models/layers/transformer/deformable_detr_layers.py](mmdet/models/layers/transformer/deformable_detr_layers.py)
- [mmdet/models/layers/transformer/detr_layers.py](mmdet/models/layers/transformer/detr_layers.py)
- [mmdet/models/layers/transformer/grounding_dino_layers.py](mmdet/models/layers/transformer/grounding_dino_layers.py)
- [mmdet/models/roi_heads/bbox_heads/bbox_head.py](mmdet/models/roi_heads/bbox_heads/bbox_head.py)
- [mmdet/models/roi_heads/cascade_roi_head.py](mmdet/models/roi_heads/cascade_roi_head.py)
- [mmdet/models/roi_heads/grid_roi_head.py](mmdet/models/roi_heads/grid_roi_head.py)
- [mmdet/models/roi_heads/htc_roi_head.py](mmdet/models/roi_heads/htc_roi_head.py)
- [mmdet/models/roi_heads/mask_heads/fcn_mask_head.py](mmdet/models/roi_heads/mask_heads/fcn_mask_head.py)
- [mmdet/models/roi_heads/mask_scoring_roi_head.py](mmdet/models/roi_heads/mask_scoring_roi_head.py)
- [mmdet/models/roi_heads/scnet_roi_head.py](mmdet/models/roi_heads/scnet_roi_head.py)
- [mmdet/models/roi_heads/standard_roi_head.py](mmdet/models/roi_heads/standard_roi_head.py)
- [mmdet/models/roi_heads/test_mixins.py](mmdet/models/roi_heads/test_mixins.py)
- [requirements/multimodal.txt](requirements/multimodal.txt)
- [requirements/optional.txt](requirements/optional.txt)
- [requirements/runtime.txt](requirements/runtime.txt)

</details>



This document covers advanced features and techniques in MMDetection that are beyond the basic detection concepts. It details specialized detection paradigms, model architectures, and performance enhancement strategies for users who are already familiar with the fundamentals of object detection and the MMDetection framework.

For basic overview information, see [Overview](#1). For installation instructions, see [Installation and Setup](#2).

## Test-Time Augmentation

Test-Time Augmentation (TTA) is a technique that applies various transformations to test images, performs inference on each transformed image, and then merges the predictions to obtain more robust results.

```mermaid
flowchart TD
    subgraph "TTA Pipeline"
        direction LR
        img["Original Image"] --> |"Multiple Transforms"| transforms["Transformed Images"]
        transforms --> |"Model Inference"| preds["Multiple Predictions"]
        preds --> |"merge_aug_bboxes\nmerge_aug_masks"| merged["Merged Results"]
        merged --> |"NMS"| final["Final Predictions"]
    end

    subgraph "Implementation Details"
        direction LR
        merge_bbox["merge_aug_bboxes()"]
        merge_mask["merge_aug_masks()"]
        aug_test_bbox["aug_test_bboxes()"]
        aug_test_mask["aug_test_mask()"]
    end

    preds --> merge_bbox
    preds --> merge_mask
    merge_bbox --> aug_test_bbox
    merge_mask --> aug_test_mask
```

MMDetection implements TTA for both bounding box and mask predictions:

1. **Bounding Box TTA**: 
   - The `aug_test_bboxes` method in ROI heads applies different transformations (flipping, scaling) to test images.
   - Predictions from each transformation are converted to the original image space.
   - Results are merged using `merge_aug_bboxes`, which averages prediction scores across augmentations.
   - Finally, non-maximum suppression (NMS) is applied to remove duplicate detections.

2. **Mask TTA**:
   - Similar to bounding box TTA, mask predictions from different augmented views are gathered.
   - The `merge_aug_masks` function averages the mask predictions.
   - For binary masks, a threshold is applied to generate the final segmentation result.

### Implementation Example

To use TTA in cascade-style detectors:

```python
# Bounding box TTA
aug_bboxes = []
aug_scores = []
for x, img_meta in zip(feats, img_metas):
    # Apply transformations
    # Get predictions for this augmentation
    bbox_results = self._bbox_forward(x, rois)
    bboxes, scores = self.bbox_head.get_bboxes(...)
    aug_bboxes.append(bboxes)
    aug_scores.append(scores)

# Merge augmented predictions
merged_bboxes, merged_scores = merge_aug_bboxes(
    aug_bboxes, aug_scores, img_metas, rcnn_test_cfg)
```

Sources:
- [mmdet/models/roi_heads/test_mixins.py:52-91](mmdet/models/roi_heads/test_mixins.py:52-91)
- [mmdet/models/roi_heads/test_mixins.py:141-171](mmdet/models/roi_heads/test_mixins.py:141-171)
- [mmdet/models/roi_heads/cascade_roi_head.py:425-444](mmdet/models/roi_heads/cascade_roi_head.py:425-444)

## Grounded Object Detection

Grounded Object Detection combines language understanding with visual detection to enable text-guided object detection. This paradigm allows models to detect objects described in natural language queries, bridging the gap between vision and language modalities.

### Key Concepts

```mermaid
flowchart LR
    subgraph "Grounded Object Detection"
        direction LR
        text["Text Input\n'find the dog'"] --> language["Language Model"]
        image["Image Input"] --> backbone["Image Backbone"]
        
        language --> embeddings["Text Embeddings"]
        backbone --> features["Visual Features"]
        
        embeddings --> fusion["Vision-Language Fusion"]
        features --> fusion
        
        fusion --> detector["Object Detector"]
        detector --> results["Grounded Detection Results"]
    end
```

### GLIP: Grounded Language-Image Pre-training

GLIP unifies object detection and phrase grounding through a shared localization task. It leverages both detection data with box annotations and image-text pairs with implicit localization information.

```mermaid
flowchart TD
    subgraph "GLIP Architecture"
        direction TB
        image["Input Image"] --> backbone["Backbone (Swin-T/B)"]
        text["Text Query\n'dog . cat .'"] --> tokenizer["BERT Tokenizer"]
        
        backbone --> neck["FPN Neck"]
        tokenizer --> language_model["Language Model (BERT)"]
        
        neck --> det_head["Detection Head"]
        language_model --> text_features["Text Features"]
        
        text_features --> det_head
        
        det_head --> bbox["Bounding Boxes"]
        det_head --> scores["Detection Scores"]
        
        subgraph "Text Processing Pipeline"
            direction TB
            text_input["Input Text"] --> tokens_positive["Tokens Positive"]
            tokens_positive --> positive_map["Positive Map"]
            positive_map --> labels["Label to Token Mapping"]
        end
    end
```

Key components of GLIP:

1. **Text Processing**:
   - Tokenizes text queries using BERT tokenizer
   - Identifies positive tokens corresponding to each entity
   - Creates positive maps between tokens and object classes

2. **Vision-Language Fusion**:
   - Uses BERT language model to extract text features
   - Fuses language features with visual features in the detection head

3. **Inference Process**:
   - Takes both an image and text prompts as input
   - Returns bounding boxes for objects matching the text description

Example usage:

```python
# Example text input format
text_prompt = "bench . car ."  # Each entity is separated by " . "

# For custom entities with enhanced prompts
enhanced_text_prompts = {
    "person": {"prefix": "a ", "name": "person", "suffix": " walking"}
}
```

Sources:
- [mmdet/models/detectors/glip.py:16-98](mmdet/models/detectors/glip.py:16-98)
- [mmdet/models/detectors/glip.py:193-290](mmdet/models/detectors/glip.py:193-290)
- [configs/glip/README.md:1-42](configs/glip/README.md:1-42)

### GroundingDINO

GroundingDINO enhances the DINO (Detection Transformer) architecture with grounded pre-training, marrying transformer-based detection with language understanding.

```mermaid
flowchart TD
    subgraph "GroundingDINO Architecture"
        direction TB
        image["Input Image"] --> backbone["Backbone (Swin-T/B)"]
        text["Text Query"] --> languageModel["BERT Tokenizer & Model"]
        
        backbone --> neck["FPN Neck"]
        languageModel --> textFeatures["Text Features"]
        
        neck --> encoder["Grounding DINO Transformer Encoder"]
        textFeatures --> encoder
        
        encoder --> visualFeatures["Enhanced Visual Features"]
        encoder --> memoryText["Enhanced Text Features"]
        
        visualFeatures --> decoder["Grounding DINO Transformer Decoder"]
        memoryText --> decoder
        decoder --> queries["Output Queries"]
        
        queries --> head["Grounding DINO Head"]
        memoryText --> head
        
        head --> boxes["Bounding Boxes"]
        head --> labels["Text-Aligned Labels"]
    end
```

Key improvements over GLIP:

1. **Enhanced Transformer Architecture**:
   - Incorporates cross-attention mechanisms between text and image features
   - Uses a two-stage detection approach for better localization

2. **Visual-Language Fusion**:
   - Bidirectional attention blocks for feature fusion
   - Contrastive learning between visual and text embeddings

3. **Performance**:
   - Strong zero-shot transfer capabilities
   - State-of-the-art performance on open-vocabulary detection benchmarks

Sources:
- [mmdet/models/detectors/grounding_dino.py:45-303](mmdet/models/detectors/grounding_dino.py:45-303)
- [mmdet/models/layers/transformer/grounding_dino_layers.py:25-134](mmdet/models/layers/transformer/grounding_dino_layers.py:25-134)
- [configs/grounding_dino/README.md:1-67](configs/grounding_dino/README.md:1-67)

### Language Model Integration

Both GLIP and GroundingDINO integrate BERT as their language backbone:

```mermaid
flowchart LR
    subgraph "Language Model Integration"
        direction TB
        text["Input Text"] --> tokenizer["BERT Tokenizer"]
        tokenizer --> tokens["Tokenized Input"]
        tokens --> bert["BERT Model"]
        bert --> features["Text Features"]
        
        subgraph "Special Token Processing"
            direction TB
            special["Special Tokens Detection"] --> mask["Attention Mask Generation"]
            mask --> position["Position IDs"]
        end
    end
```

Implementation details:

1. **Tokenization and Feature Extraction**:
   - Uses Hugging Face's BERT implementation
   - Generates token embeddings for text inputs

2. **Text Processing**:
   - Identifies special tokens to segment phrases
   - Creates attention masks to focus on relevant tokens
   - Handles entity extraction from plain text using NLP techniques

3. **Configuration**:
   - Models can be configured to use local BERT models if online access is restricted

Sources:
- [mmdet/models/language_models/bert.py:19-72](mmdet/models/language_models/bert.py:19-72)
- [configs/grounding_dino/README.md:28-42](configs/grounding_dino/README.md:28-42)
- [configs/glip/README.md:42-57](configs/glip/README.md:42-57)

## Advanced Region-based Detectors

MMDetection implements several advanced region-based detectors that extend the basic R-CNN framework with more sophisticated architectures.

### Cascade R-CNN and Variants

Cascade R-CNN uses a sequence of detectors trained with increasing IoU thresholds to progressively refine detection results.

```mermaid
flowchart TD
    subgraph "Cascade R-CNN Architecture"
        direction TB
        input["Input Image"] --> backbone["Backbone"]
        backbone --> neck["Neck (FPN)"]
        neck --> rpn["Region Proposal Network"]
        rpn --> rois["Region Proposals"]
        
        subgraph "Cascade of Detectors"
            direction LR
            stage1["Stage 1\nIoU=0.5"] --> stage2["Stage 2\nIoU=0.6"] --> stage3["Stage 3\nIoU=0.7"]
        end
        
        rois --> stage1
        stage1 --> refined1["Refined Boxes"]
        refined1 --> stage2
        stage2 --> refined2["Refined Boxes"]
        refined2 --> stage3
        stage3 --> final["Final Predictions"]
    end
```

Key features:

1. **Multi-stage Refinement**:
   - Each stage refines the output of the previous stage
   - Progressive IoU thresholds improve localization accuracy

2. **Quality Distribution Matching**:
   - Each stage's detector is specialized for a specific quality range
   - Avoids overfitting to a single IoU threshold

3. **Implementation**:
   - `CascadeRoIHead` manages multiple detection stages
   - `_refine_roi` method implements the box refinement process
   - Each stage has its own bbox_head and loss weights

Sources:
- [mmdet/models/roi_heads/cascade_roi_head.py:22-54](mmdet/models/roi_heads/cascade_roi_head.py:22-54)
- [mmdet/models/roi_heads/cascade_roi_head.py:446-520](mmdet/models/roi_heads/cascade_roi_head.py:446-520)

### Hybrid Task Cascade (HTC)

HTC extends Cascade R-CNN by adding interleaved detection and segmentation tasks, and incorporating spatial context.

```mermaid
flowchart TB
    subgraph "Hybrid Task Cascade"
        direction TB
        input["Input Image"] --> backbone["Backbone"] --> neck["Neck"]
        neck --> rpn["RPN"] --> rois["Region Proposals"]
        
        subgraph "Stage 1"
            direction LR
            bbox1["BBox Head 1"] --> mask1["Mask Head 1"]
        end
        
        subgraph "Stage 2"
            direction LR
            bbox2["BBox Head 2"] --> mask2["Mask Head 2"]
        end
        
        subgraph "Stage 3"
            direction LR
            bbox3["BBox Head 3"] --> mask3["Mask Head 3"]
        end
        
        rois --> bbox1
        bbox1 --> refined1["Refined Boxes 1"]
        mask1 --> mask_feat1["Mask Features 1"]
        
        refined1 --> bbox2
        mask_feat1 --> mask2
        bbox2 --> refined2["Refined Boxes 2"]
        mask2 --> mask_feat2["Mask Features 2"]
        
        refined2 --> bbox3
        mask_feat2 --> mask3
        bbox3 --> final_bbox["Final Boxes"]
        mask3 --> final_mask["Final Masks"]
        
        semantic["Semantic Segmentation"] --> bbox1
        semantic --> bbox2
        semantic --> bbox3
        semantic --> mask1
        semantic --> mask2
        semantic --> mask3
    end
```

Key features:

1. **Task Interleaving**:
   - Interleaves bounding box regression and mask prediction
   - Each stage's mask head uses refined boxes from the same stage

2. **Information Flow**:
   - Mask information flows between stages
   - Each mask head takes the features from previous mask heads

3. **Spatial Context**:
   - Incorporates semantic segmentation to provide global context
   - Fuses semantic features with box and mask features

Sources:
- [mmdet/models/roi_heads/htc_roi_head.py:20-69](mmdet/models/roi_heads/htc_roi_head.py:20-69)
- [mmdet/models/roi_heads/htc_roi_head.py:152-219](mmdet/models/roi_heads/htc_roi_head.py:152-219)

### Mask Scoring R-CNN

Mask Scoring R-CNN adds a mask IoU prediction branch to estimate the quality of each predicted mask.

```mermaid
flowchart TD
    subgraph "Mask Scoring R-CNN"
        direction TB
        input["Input Image"] --> backbone["Backbone"] --> neck["Neck"]
        neck --> rpn["RPN"] --> rois["ROIs"]
        
        rois --> bbox_head["Bbox Head"] 
        bbox_head --> bbox["Detection Results"]
        
        bbox --> mask_head["Mask Head"]
        mask_head --> masks["Mask Predictions"]
        mask_head --> mask_feats["Mask Features"]
        
        mask_feats --> miou_head["Mask IoU Head"]
        masks --> miou_head
        miou_head --> miou_score["Mask IoU Scores"]
        
        masks --> final["Final Results"]
        miou_score --> final
    end
```

Key features:

1. **Mask Quality Estimation**:
   - Adds a mask IoU prediction branch
   - Predicts the IoU between each predicted mask and its ground truth

2. **Score Calibration**:
   - Re-scores masks based on predicted IoU
   - Aligns classification confidence with segmentation quality

3. **Implementation**:
   - Built on top of the standard RoI head
   - Reuses mask features for IoU prediction

Sources:
- [mmdet/models/roi_heads/mask_scoring_roi_head.py:17-31](mmdet/models/roi_heads/mask_scoring_roi_head.py:17-31)
- [mmdet/models/roi_heads/mask_scoring_roi_head.py:31-74](mmdet/models/roi_heads/mask_scoring_roi_head.py:31-74)

### Grid R-CNN

Grid R-CNN replaces bounding box regression with a grid point localization mechanism for more accurate localization.

```mermaid
flowchart TD
    subgraph "Grid R-CNN"
        direction TB
        input["Input Image"] --> backbone["Backbone"] --> neck["Neck"]
        neck --> rpn["RPN"] --> proposals["Region Proposals"]
        
        proposals --> bbox_head["Bbox Head"]
        bbox_head --> box_cls["Box Classification"]
        
        proposals --> grid_head["Grid Head"]
        grid_head --> grid_points["Predicted Grid Points"]
        
        grid_points --> converter["Grid Point to Box Converter"]
        converter --> refined_boxes["Refined Bounding Boxes"]
        
        box_cls --> results["Detection Results"]
        refined_boxes --> results
    end
```

Key features:

1. **Grid Point Localization**:
   - Predicts a set of grid points inside each proposal
   - Uses these points to determine the object boundaries more precisely

2. **Training Strategy**:
   - Applies random jittering to positive proposals during training
   - Improves robustness to imperfect region proposals

3. **Implementation**:
   - Adds a specialized grid head to the standard RoI head
   - Extracts grid features from ROIs

Sources:
- [mmdet/models/roi_heads/grid_roi_head.py:17-37](mmdet/models/roi_heads/grid_roi_head.py:17-37)
- [mmdet/models/roi_heads/grid_roi_head.py:38-76](mmdet/models/roi_heads/grid_roi_head.py:38-76)

## Contributing to MMDetection

MMDetection welcomes contributions, especially for advanced features and models. When contributing to advanced topics, consider the following guidelines:

1. **Follow Coding Standards**:
   - Maintain consistent style with the existing codebase
   - Use proper type hints and docstrings

2. **Testing**:
   - Implement test cases for new features
   - Ensure backward compatibility

3. **Documentation**:
   - Add thorough documentation for new models and features
   - Include usage examples and model configurations

For more details, see [Contributing to MMDetection](#9.3).

Sources:
- [requirements/runtime.txt:1-8](requirements/runtime.txt:1-8)
- [requirements/optional.txt:1-5](requirements/optional.txt:1-5)
- [requirements/multimodal.txt:1-5](requirements/multimodal.txt:1-5)

---

