<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/pix2seq · page 2 Getting Started · fetched 2026-11-24 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [colabs/pix2seq_finetuning_object_detection.ipynb](colabs/pix2seq_finetuning_object_detection.ipynb)
- [colabs/pix2seq_inference_multitask.ipynb](colabs/pix2seq_inference_multitask.ipynb)
- [colabs/pix2seq_inference_object_detection.ipynb](colabs/pix2seq_inference_object_detection.ipynb)
- [configs/dataset_configs.py](configs/dataset_configs.py)

</details>



This guide helps you set up the Pix2Seq repository and start using it for various computer vision tasks through a unified sequence-based approach. Pix2Seq transforms traditional computer vision tasks (object detection, instance segmentation, keypoint detection, and image captioning) into sequence generation problems, providing a consistent and flexible interface.

For detailed information about the core architecture and concepts behind Pix2Seq, see [Overview](#1) and [Core Components](#3).

## Installation

First, install the Pix2Seq repository and its dependencies:

```bash
git clone https://github.com/google-research/pix2seq.git
pip install -r requirements.txt
```

Download COCO annotations for evaluation:

```bash
annotations_dir=/tmp/coco_annotations
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/captions_train2017_eval_compatible.json -P $annotations_dir
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/captions_val2017_eval_compatible.json -P $annotations_dir
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/instances_train2017.json -P $annotations_dir
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/instances_val2017.json -P $annotations_dir
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/person_keypoints_train2017.json -P $annotations_dir
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/person_keypoints_val2017.json -P $annotations_dir
```

If accessing pretrained checkpoints is slow, you can download them with `gsutil cp -r gs://cloud_folder local_folder`.

Sources: [README.md:72-91]()

## Inference Examples

### Object Detection

Pix2Seq provides pre-trained models for object detection with various backbones:

| Backbone | Image size | COCO AP | Checkpoint location |
|----------|------------|---------|---------------------|
| ResNet-50 | 640x640 | 39.1 | gs://pix2seq/coco_det_finetune/resnet_640x640 |
| ViT-B | 640x640 | 44.2 | gs://pix2seq/coco_det_finetune/vit_b_640x640 |
| ViT-L | 640x640 | 47.6 | gs://pix2seq/coco_det_finetune/vit_l_640x640 |

Here's how to run inference with a pre-trained object detection model:

```python
import tensorflow as tf
import numpy as np
from PIL import Image
import json
import os
import ml_collections
from models import ar_model as model_lib
from data import data_utils
from tasks.object_detection import TaskObjectDetection
from tasks.visualization import vis_utils

# Load model configuration
model_dir = 'gs://pix2seq/coco_det_finetune/resnet_640x640'
with tf.io.gfile.GFile(os.path.join(model_dir, 'config.json'), 'r') as f:
  config = ml_collections.ConfigDict(json.loads(f.read()))

# Set batch size to 1 for inference
config.eval.batch_size = 1
config.task.vocab_id = 10  # object_detection task vocab id

# Create task and model
task = TaskObjectDetection(config)
model = model_lib.Model(config)

# Restore checkpoint
checkpoint = tf.train.Checkpoint(
    model=model, global_step=tf.Variable(0, dtype=tf.int64))
ckpt = tf.train.latest_checkpoint(model_dir)
checkpoint.restore(ckpt).expect_partial()

# Load and preprocess image
image = np.array(Image.open('your_image.jpg'))
features = {
    'image': tf.image.convert_image_dtype(image, tf.float32),
    'image/id': 0,
    'orig_image_size': tf.shape(image)[0:2],
}
n_instance = config.task.max_instances_per_image_test
labels = {
    'label': tf.zeros([n_instance], tf.int64),
    'bbox': tf.zeros([n_instance, 4], tf.float32),
    'is_crowd': tf.zeros([n_instance], tf.bool),
    'area': tf.zeros([n_instance]),
}

# Preprocess for evaluation
features, labels = data_utils.preprocess_eval(
    features, labels,
    max_image_size=config.model.image_size,
    max_instances_per_image=n_instance,
    object_coordinate_keys=('bbox',))

# Batch for model
features = {k: tf.expand_dims(v, 0) for k, v in features.items()}
labels = {k: tf.expand_dims(v, 0) for k, v in labels.items()}
preprocessed_outputs = (features['image'], None, (features, labels))

# Run inference
infer_outputs = task.infer(model, preprocessed_outputs)
results = task.postprocess_tpu(*infer_outputs)

# Visualize results
vis = vis_utils.visualize_boxes_and_labels_on_image_array(
    image=np.array(image),
    boxes=results[3][0],  # pred_bboxes_rescaled
    classes=results[4][0],  # pred_classes
    scores=results[5][0],  # scores
    category_index=task._category_names,
    use_normalized_coordinates=False,
    min_score_thresh=0.5)
```

Sources: [colabs/pix2seq_inference_object_detection.ipynb:69-130](), [README.md:38-51]()

### Multi-task Inference

Pix2Seq provides models trained on multiple tasks simultaneously:

| Backbone | Image size | Checkpoint location |
|----------|------------|---------------------|
| ViT-B | 640x640 | gs://pix2seq/multi_task/ckpt/vit_b_640x640 |
| ViT-B | 1024x1024 | gs://pix2seq/multi_task/ckpt/vit_b_1024x1024 |

Here's an example of using a multi-task model:

```python
import tensorflow as tf
import numpy as np
import copy
from PIL import Image

from configs import config_multi_task
from tasks import task as task_lib
from models import ar_model as model_lib
from data import data_utils

# Load multi-task configuration
config = config_multi_task.get_config('object_detection@coco/2017_object_detection+' +
                                     'instance_segmentation@coco/2017_instance_segmentation+' +
                                     'keypoint_detection@coco/2017_keypoint_detection+' +
                                     'captioning@coco/2017_captioning,vit-b')
config.training = False

# Restore checkpoint
model = model_lib.Model(config)
checkpoint = tf.train.Checkpoint(
    model=model, global_step=tf.Variable(0, dtype=tf.int64))
model_dir = 'gs://pix2seq/multi_task/ckpt/vit_b_640x640'
ckpt = tf.train.latest_checkpoint(model_dir)
checkpoint.restore(ckpt).expect_partial()

# Helper function to get task-specific config and task
def get_task_config_and_infer_fn(config, task_name):
  tconfig = copy.deepcopy(config)
  for t in config.tasks:
    if t['name'] == task_name:
      tconfig.task = t
  for d in config.datasets:
    if d['name'] == task_name:
      tconfig.dataset = d
      
  task = task_lib.TaskRegistry.lookup(task_name)(tconfig)
  
  @tf.function
  def infer(model, preprocessed_outputs):
    return task.infer(model, preprocessed_outputs)
    
  return tconfig, task, infer

# Get task configuration, task instance, and inference function
config_det, task_det, infer_det = get_task_config_and_infer_fn(config, "object_detection")

# Prepare image for inference (similar to single-task example)
# ...

# Run inference for object detection
infer_outputs = infer_det(model, preprocessed_outputs)
results = task_det.postprocess_tpu(*infer_outputs)

# For other tasks, get their configurations and inference functions:
# - "instance_segmentation"
# - "keypoint_detection" 
# - "captioning"
```

Sources: [colabs/pix2seq_inference_multitask.ipynb:114-185](), [README.md:53-64]()

## Inference Workflow Diagram

The following diagram illustrates the workflow for running inference with Pix2Seq:

```mermaid
flowchart LR
    subgraph InputStage["Input Stage"]
        img["Input Image"] --> preprocess["data_utils.preprocess_eval()"]
    end
    
    subgraph LoadModel["Model Loading"]
        config["ml_collections.ConfigDict"] --> model["model_lib.Model()"]
        ckpt["Checkpoint"] --> restore["checkpoint.restore()"]
    end
    
    subgraph InferenceStage["Inference Stage"]
        task["task_lib.TaskRegistry.lookup()"] --> infer["task.infer()"]
        model --> infer
        preprocess --> infer
        infer --> postprocess["task.postprocess_tpu()"]
    end
    
    subgraph OutputStage["Output Stage"]
        postprocess --> visualize["vis_utils.visualize_boxes_and_labels_on_image_array()"]
    end
```

Sources: [colabs/pix2seq_inference_object_detection.ipynb:69-130](), [colabs/pix2seq_inference_multitask.ipynb:138-147]()

## Fine-tuning Guide

You can fine-tune Pix2Seq models on your own datasets. This section demonstrates how to do this with a custom dataset for object detection.

### 1. Define a Custom Dataset

First, create a Dataset class that extracts features and labels from your data format:

```python
from data.dataset import Dataset
import tensorflow as tf
import numpy as np

class CustomDataset(Dataset):
  def extract(self, example, training):
    """Extracts needed features & annotations into a flat dictionary."""
    # These features are needed by the object detection task
    features = {
        'image': tf.image.convert_image_dtype(example['image'], tf.float32),
        'image/id': 0,  # dummy int
    }

    # The following labels are needed by the object detection task
    label = example['objects']['label'] + 1  # 0 is reserved for padding
    bbox = example['objects']['bbox']

    # Compute areas for each bounding box
    def get_area(bboxes):
      return np.asarray([
          (b[2] - b[0]) * (b[3] - b[1]) for b in bboxes], dtype=np.int32)

    areas = tf.numpy_function(get_area, (bbox,), (tf.int32,))
    areas = tf.reshape(areas, [tf.shape(label)[0]])

    labels = {
        'label': label,
        'bbox': bbox,
        'area': areas,
        'is_crowd': tf.zeros_like(label, tf.bool),
    }
    return features, labels
```

### 2. Configure Fine-tuning

Set up a configuration for fine-tuning:

```python
import ml_collections
import json
import os

# Load configuration from a pretrained model
pretrained_model_dir = 'gs://pix2seq/obj365_pretrain/resnet_640x640_b256_s400k/'
with tf.io.gfile.GFile(os.path.join(pretrained_model_dir, 'config.json'), 'r') as f:
  config = ml_collections.ConfigDict(json.loads(f.read()))

# Update configuration for your dataset
config.dataset.tfds_name = 'your_dataset_name'  # If using TF Datasets
config.dataset.batch_duplicates = 1
config.dataset.coco_annotations_dir = None

# Configure the task
config.task.name = 'object_detection'
config.task.vocab_id = 10  # Object detection task vocab ID
config.task.max_instances_per_image_test = 10
config.tasks = [config.task]

# Update model and training parameters
config.model.name = 'encoder_ar_decoder'
config.model.pretrained_ckpt = pretrained_model_dir
config.train.batch_size = 8
config.optimization.learning_rate = 3e-5
config.optimization.warmup_steps = 10
```

### 3. Run Fine-tuning

Train the model on your dataset:

```python
import tensorflow as tf
from models import model_lib
import utils

# Build distributed strategy
strategy = utils.build_strategy()

with strategy.scope():
  # Initialize dataset
  dataset = CustomDataset(config)
  
  # Get task
  task = task_lib.TaskRegistry.lookup(config.task.name)(config)
  tasks = [task]
  
  # Create dataset pipeline
  ds = dataset.pipeline(
      process_single_example=task.preprocess_single,
      global_batch_size=config.train.batch_size,
      training=True)
  
  # Setup trainer
  trainer = model_lib.TrainerRegistry.lookup(config.model.name)(
      config, model_dir='your_model_dir')
  data_iterator = iter(ds)
  
  # Training loop with tf.function for efficiency
  steps_per_loop = 10
  train_steps = 1000  # Set to desired number of steps
  
  @tf.function
  def train_multiple_steps(iterator, tasks):
    train_step = lambda xs, ts=tasks: trainer.train_step(xs, ts, strategy)
    for _ in tf.range(steps_per_loop):
      strategy.run(train_step, (next(iterator),))
  
  global_step = trainer.optimizer.iterations
  cur_step = global_step.numpy()
  
  while cur_step < train_steps:
    train_multiple_steps(data_iterator, tasks)
    cur_step = global_step.numpy()
    print(f"Done training {cur_step} steps.")
```

### 4. Command-line Training and Evaluation

You can also run training and evaluation using the command-line interface:

For training:
```bash
python run.py --mode=train --model_dir=/tmp/model_dir --config=configs/config_det_finetune.py --config.train.batch_size=32 --config.train.epochs=20 --config.optimization.learning_rate=3e-5
```

For evaluation:
```bash
python run.py --mode=eval --model_dir=/tmp/model_dir --config=configs/config_det_finetune.py --config.eval.batch_size=40
```

Sources: [colabs/pix2seq_finetuning_object_detection.ipynb:148-230](), [README.md:93-114]()

## Fine-tuning Workflow Diagram

This diagram illustrates the workflow for fine-tuning Pix2Seq models:

```mermaid
flowchart TD
    subgraph DatasetSetup["Dataset Setup"]
        customDS["CustomDataset class"] -->|"extract()"| features["Features & Labels"]
        features --> preprocess["task.preprocess_single()"]
        preprocess --> pipeline["dataset.pipeline()"]
    end
    
    subgraph ModelSetup["Model Setup"]
        config["ConfigDict"] --> modelConfig["Model Configuration"]
        pretrained["Pretrained Checkpoint"] --> restore["Load Weights"]
        modelConfig --> trainer["model_lib.TrainerRegistry.lookup()"]
        restore --> trainer
    end
    
    subgraph TrainingLoop["Training Loop"]
        pipeline --> dataIter["Iterator"]
        trainer --> trainStep["trainer.train_step()"]
        dataIter --> trainStep
        trainStep --> checkpoint["Save Checkpoint"]
        checkpoint --> trainStep
    end
    
    subgraph EvaluationFlow["Evaluation"]
        checkpoint --> evalModel["Evaluation Model"]
        evalData["Evaluation Dataset"] --> evalInfer["task.infer()"]
        evalModel --> evalInfer
        evalInfer --> metrics["Compute Metrics"]
    end
```

Sources: [colabs/pix2seq_finetuning_object_detection.ipynb:765-807](), [README.md:93-104]()

## Pix2Seq Sequence Generation Concept

The following diagram illustrates how Pix2Seq transforms vision tasks into sequence generation problems:

```mermaid
flowchart LR
    subgraph InputProcessing["Input Processing"]
        img["Input Image"] --> encoder["Image Encoder\n(ViT/ResNet/FIT)"]
        encoder --> features["Image Features"]
    end
    
    subgraph SequenceGeneration["Sequence Generation"]
        features --> arDecoder["AutoregressiveDecoder"]
        taskPrompt["Task-Specific Prompt"] --> arDecoder
        arDecoder --> outputSeq["Generated Token Sequence"]
    end
    
    subgraph TaskProcessing["Task-Specific Interpretation"]
        outputSeq --> objDet["Object Detection\n(class, x1, y1, x2, y2)"]
        outputSeq --> instSeg["Instance Segmentation\n(mask points)"]
        outputSeq --> keypoints["Keypoint Detection\n(keypoint coordinates)"]
        outputSeq --> caption["Image Captioning\n(text tokens)"]
    end
```

Sources: [README.md:3-11]()

---

