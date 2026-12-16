<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/pix2seq · extra page Object Detection · fetched 2026-11-24 -->

# Object Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [colabs/pix2seq_finetuning_object_detection.ipynb](colabs/pix2seq_finetuning_object_detection.ipynb)
- [colabs/pix2seq_inference_multitask.ipynb](colabs/pix2seq_inference_multitask.ipynb)
- [colabs/pix2seq_inference_object_detection.ipynb](colabs/pix2seq_inference_object_detection.ipynb)
- [configs/dataset_configs.py](configs/dataset_configs.py)
- [tasks/object_detection.py](tasks/object_detection.py)

</details>



## Purpose and Scope

This document details the implementation of object detection in the Pix2Seq framework. Pix2Seq approaches object detection as a sequence generation problem, where bounding boxes and class labels are predicted as sequences of tokens by an autoregressive decoder. This document covers the core implementation, data representation, training, inference, and evaluation components of the object detection task in Pix2Seq.

For related tasks like instance segmentation and keypoint detection, see the respective documentation sections.

## Conceptual Overview

Pix2Seq reformulates object detection as a language modeling task. Rather than using specialized prediction heads as in traditional object detection architectures, Pix2Seq generates sequences of coordinates and class labels via an autoregressive decoder. 

For object detection, the output sequence follows a specific format:
- Each object is represented by 5 tokens: `[y1, x1, y2, x2, class_id]`
- Coordinates are normalized and quantized values
- Class IDs are integers shifted by a vocabulary offset

This sequence-based approach allows object detection to be handled within the same framework as other vision tasks, enabling multi-task learning with a unified architecture.

```mermaid
flowchart TB
    subgraph "Object Detection as Sequence Generation"
        direction TB
        image["Input Image"] --> encoder["Image Encoder"]
        encoder --> features["Image Features"]
        features --> decoder["Autoregressive Decoder"]
        prompt["Task Prompt Token (10)"] --> decoder
        decoder --> sequence["Output Sequence:\ny1,x1,y2,x2,class_id,\ny1,x1,y2,x2,class_id,..."]
        sequence --> postprocess["Post-processing"]
        postprocess --> boxes["Bounding Boxes &\nClass Predictions"]
    end
```

Sources: [tasks/object_detection.py:35-47](). [colabs/pix2seq_inference_object_detection.ipynb:32-51]().

## Core Implementation

The object detection task is implemented in the `TaskObjectDetection` class, which is registered with the task registry under the name 'object_detection'. This class inherits from the base `task_lib.Task` class and handles all object detection-specific processing.

```mermaid
classDiagram
    class Task {
        +__init__(config)
        +preprocess_single(dataset, batch_duplicates, training)
        +preprocess_batched(batched_examples, training)
        +infer(model, preprocessed_outputs)
        +postprocess_tpu(batched_examples, pred_seq, logits)
        +postprocess_cpu(outputs, train_step)
        +evaluate(summary_writer, step, eval_tag)
    }
    
    class TaskObjectDetection {
        +__init__(config)
        +preprocess_single(dataset, batch_duplicates, training)
        +preprocess_batched(batched_examples, training)
        +infer(model, preprocessed_outputs)
        +postprocess_tpu(batched_examples, pred_seq, logits)
        +postprocess_cpu(outputs, train_step)
        +evaluate(summary_writer, step, eval_tag)
        +compute_scalar_metrics(step)
        +reset_metrics()
    }
    
    Task <|-- TaskObjectDetection
```

Sources: [tasks/object_detection.py:35-124]()

### Key Components

#### Task Configuration

The task relies on several key configuration parameters:

```
config.task.max_seq_len              # Maximum sequence length for outputs
config.task.quantization_bins        # Number of bins for coordinate quantization
config.task.max_instances_per_image  # Maximum number of objects per image
config.task.noise_bbox_weight        # Weight for noise bounding boxes
config.model.coord_vocab_shift       # Shift for coordinate vocabulary
```

Sources: [tasks/object_detection.py:42-47]()

#### Data Processing

The processing pipeline consists of two main stages:

1. **Single example preprocessing** (`preprocess_single`): Performs image augmentation and filtering.
2. **Batched preprocessing** (`preprocess_batched`): Quantizes and serializes object instances, creating input/target sequences and token weights.

The sequences are built by:
1. Quantizing bounding box coordinates
2. Shifting coordinates and class labels by vocabulary offsets
3. Flattening into a sequence format

Sources: [tasks/object_detection.py:56-128](), [tasks/object_detection.py:352-416]()

## Data Representation

### Sequence Format

Object detection data is represented as sequences with the following format:

1. **Prompt token**: A special token (ID 10) that indicates the object detection task
2. **Object sequences**: Each object is represented by 5 tokens: `[y1, x1, y2, x2, class_id]`
3. **End token**: A special token to indicate the end of the sequence

### Coordinate Quantization

Coordinates are normalized to the range [0, 1] and then quantized into discrete bins, enabling the model to output coordinates as discrete tokens:

```mermaid
flowchart LR
    subgraph "Coordinate Quantization Process"
        norm["Normalized Coordinates\n(0.0-1.0)"] --> quant["Quantization\n(0-bins-1)"] 
        quant --> shift["Vocabulary Shifting\n(+coord_vocab_shift)"]
        shift --> tokens["Coordinate Tokens"]
    end
```

Sources: [tasks/object_detection.py:375-379]()

### Class Label Encoding

Class labels undergo a similar process:

```mermaid
flowchart LR
    subgraph "Class Label Encoding"
        label["Class Label\n(1-N)"] --> shift["Vocabulary Shifting\n(+BASE_VOCAB_SHIFT)"] 
        shift --> token["Class Token"]
    end
```

During training, various label corruption strategies (like `rand_cls` and `real_n_fake_cls`) are used to improve robustness.

Sources: [tasks/object_detection.py:380-406]()

## Inference Process

The inference pipeline involves the following steps:

1. **Prepare Inputs**: Convert the input image to the expected format and create a prompt sequence consisting of the object detection task token.

2. **Model Inference**: The model takes the image and prompt sequence as input and generates a predicted sequence.

3. **Sequence Decoding**: The output sequence is decoded into bounding boxes and class labels.

4. **Post-processing**: Bounding boxes are rescaled to the original image size, and additional processing like score thresholding may be applied.

```python
# Inference flow (simplified from object_detection.py)
prompt_seq = task_utils.build_prompt_seq_from_task_id(self.task_vocab_id, prompt_shape=(bsz, 1))
pred_seq, logits, _ = model.infer(
    image, prompt_seq, encoded=None,
    max_seq_len=(config.max_instances_per_image_test * 5 + 1),
    temperature=config.temperature, top_k=config.top_k, top_p=config.top_p)
```

Sources: [tasks/object_detection.py:130-144]()

### Sequence Decoding

The `decode_object_seq_to_bbox` function converts the model's output sequences back into bounding boxes, class labels, and confidence scores:

```mermaid
flowchart LR
    subgraph "Sequence Decoding Process"
        seq["Output Sequence"] --> parse["Parse into\nGroups of 5"]
        parse --> split["Split into\nCoordinates and Classes"]
        split --> undo["Undo Vocabulary\nShifts"]
        undo --> dequant["Dequantize\nCoordinates"]
        dequant --> scaled["Scaled Coordinates\n& Class Predictions"]
    end
```

Sources: [tasks/object_detection.py:146-175]()

## Evaluation

Object detection models are evaluated using standard COCO metrics:

1. **Precision and Recall**: Calculated at various IoU thresholds
2. **Average Precision (AP)**: Calculated for each class and averaged
3. **AP@IoU=0.5, AP@IoU=0.75**: AP at specific IoU thresholds
4. **AP_small, AP_medium, AP_large**: AP for different object sizes

The `evaluate` method in `TaskObjectDetection` handles the evaluation process, using the COCO evaluation tools.

Sources: [tasks/object_detection.py:270-312]()

## Visualization

The repository includes visualization tools for object detection results:

```python
# Visualization function (simplified)
def add_image_summary_with_bbox(images, bboxes, classes, scores, category_names, image_ids, step, tag, max_images_shown=3):
  new_images = []
  for image_, boxes_, scores_, classes_ in zip(images, bboxes, scores, classes):
    keep_indices = np.where(classes_ > 0)[0]
    image = vis_utils.visualize_boxes_and_labels_on_image_array(
        image=image_,
        boxes=boxes_[keep_indices],
        classes=classes_[keep_indices],
        scores=scores_[keep_indices],
        category_index=category_names,
        use_normalized_coordinates=True,
        min_score_thresh=0.1,
        max_boxes_to_draw=100)
    new_images.append(tf.image.convert_image_dtype(image, tf.float32))
  return new_images
```

Sources: [tasks/object_detection.py:327-349]()

## Usage Examples

### Inference with Pretrained Models

Pix2Seq provides several pretrained object detection models with different backbones and resolutions:

| Backbone | Image size | COCO AP | Example location |
|----------|------------|---------|------------------|
| ResNet-50 | 640x640 | 39.1 | gs://pix2seq/coco_det_finetune/resnet_640x640 |
| ResNet-50 (C4) | 640x640 | 44.7 | gs://pix2seq/coco_det_finetune/resnetc_640x640 |
| ViT-B | 640x640 | 44.2 | gs://pix2seq/coco_det_finetune/vit_b_640x640 |
| ViT-L | 640x640 | 47.6 | gs://pix2seq/coco_det_finetune/vit_l_640x640 |

To perform inference with a pretrained model:

1. Load the model and configuration
2. Create a prompt sequence for object detection
3. Run inference
4. Decode and visualize the results

Sources: [colabs/pix2seq_inference_object_detection.ipynb:30-90]()

### Fine-tuning on Custom Datasets

To fine-tune a Pix2Seq model for object detection on a custom dataset:

1. Create a custom dataset class that implements the necessary features and labels
2. Configure the model and training parameters
3. Set up the training loop
4. Fine-tune the model
5. Evaluate the results

Sources: [colabs/pix2seq_finetuning_object_detection.ipynb:30-192]()

## Implementation Details

### Task Registry and Configuration

The object detection task is registered in the task registry and configured through a configuration dictionary:

```python
@task_lib.TaskRegistry.register('object_detection')
class TaskObjectDetection(task_lib.Task):
  """Object detection task with coco metric evaluation."""

  def __init__(self, config: ml_collections.ConfigDict):
    super().__init__(config)

    if config.task.get('max_seq_len', 'auto') == 'auto':
      self.config.task.max_seq_len = config.task.max_instances_per_image * 5
    self._category_names = task_utils.get_category_names(
        config.dataset.get('category_names_path'))
    metric_config = config.task.get('metric')
    if metric_config and metric_config.get('name'):
      self._coco_metrics = metric_registry.MetricRegistry.lookup(
          metric_config.name)(config)
    else:
      self._coco_metrics = None
```

Sources: [tasks/object_detection.py:35-52]()

### Key Methods

The `TaskObjectDetection` class implements several key methods:

- **preprocess_single**: Filters and augments individual examples from the dataset
- **preprocess_batched**: Creates input and target sequences from batched examples
- **infer**: Performs inference given the model and preprocessed outputs
- **postprocess_tpu**: Organizes results after fitting the batched examples
- **postprocess_cpu**: Post-processes outputs, computes metrics, and creates visualizations
- **evaluate**: Evaluates results on accumulated outputs

Sources: [tasks/object_detection.py:56-324]()

## Conclusion

Pix2Seq's approach to object detection as a sequence generation problem offers a unified framework for various vision tasks. The implementation in `TaskObjectDetection` handles all aspects of the process, from data preparation to model inference and evaluation. This sequence-based approach allows object detection to share the same architecture and training process as other tasks like instance segmentation, keypoint detection, and image captioning.

---

