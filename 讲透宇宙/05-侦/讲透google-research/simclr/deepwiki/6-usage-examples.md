<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/simclr · page 6 Usage Examples · fetched 2026-11-24 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [colabs/finetuning.ipynb](colabs/finetuning.ipynb)
- [colabs/load_and_inference.ipynb](colabs/load_and_inference.ipynb)
- [requirements.txt](requirements.txt)
- [tf2/README.md](tf2/README.md)
- [tf2/requirements.txt](tf2/requirements.txt)

</details>



This page provides practical examples and workflows for using the SimCLR framework. It covers how to utilize pre-trained models for inference, fine-tuning, and integration with custom datasets. The examples include both TensorFlow 1.x and TensorFlow 2.x implementations.

For details about the model architecture, see [Model Architecture](#2). For information about the training pipeline, see [Training Pipeline](#4).

## Pre-trained Models Overview

SimCLR provides pre-trained models for both SimCLRv1 and SimCLRv2, with various configurations available. These models can be accessed as checkpoints, TF1 Hub modules, or TF2 SavedModels.

### Available Models

#### SimCLRv2 Models

| Depth | Width | SK | Parameters (M) | F-T (1%) | F-T (10%) | F-T (100%) | Linear eval | Supervised |
|------:|------:|---:|---------------:|---------:|----------:|-----------:|------------:|----------:|
| 50    | 1X    | No  | 24            | 57.9     | 68.4      | 76.3       | 71.7        | 76.6      |
| 50    | 1X    | Yes | 35            | 64.5     | 72.1      | 78.7       | 74.6        | 78.5      |
| 50    | 2X    | No  | 94            | 66.3     | 73.9      | 79.1       | 75.6        | 77.8      |
| 152   | 3X    | Yes | 795           | 74.9     | 80.1      | 83.1       | 79.8        | 80.5      |

#### SimCLRv1 Models

| Model          | ImageNet Top-1 |
|----------------|---------------:|
| ResNet50 (1x)  | 69.1           |
| ResNet50 (2x)  | 74.2           |
| ResNet50 (4x)  | 76.6           |

Sources: [README.md:1-62]()/[tf2/README.md:1-42]()

### Model Storage Locations

```
# SimCLRv2 checkpoints
gs://simclr-checkpoints/simclrv2/pretrained           # Pre-trained models with linear eval head
gs://simclr-checkpoints/simclrv2/finetuned_1pct       # Fine-tuned models on 1% of labels
gs://simclr-checkpoints/simclrv2/finetuned_10pct      # Fine-tuned models on 10% of labels
gs://simclr-checkpoints/simclrv2/finetuned_100pct     # Fine-tuned models on 100% of labels
gs://simclr-checkpoints/simclrv2/supervised           # Supervised models with the same architectures

# TF2 SavedModels
gs://simclr-checkpoints-tf2/simclrv2/pretrained       # Pre-trained models with linear eval head
gs://simclr-checkpoints-tf2/simclrv2/finetuned_1pct   # Fine-tuned models on 1% of labels
gs://simclr-checkpoints-tf2/simclrv2/finetuned_10pct  # Fine-tuned models on 10% of labels
gs://simclr-checkpoints-tf2/simclrv2/finetuned_100pct # Fine-tuned models on 100% of labels
```

Sources: [README.md:35-44]()/[tf2/README.md:18-26]()

## Loading Pre-trained Models

There are several ways to load and use pre-trained SimCLR models, depending on your TensorFlow version and use case.

### Model Loading Workflows

```mermaid
graph TB
    subgraph "SimCLR Model Sources"
        Checkpoint["Pre-trained Checkpoint"]
        HubModuleTF1["TF1 Hub Module"]
        SavedModelTF2["TF2 SavedModel"]
    end
    
    subgraph "Loading Methods"
        LoadCheckpoint["checkpoint = tf.train.load_checkpoint()"]
        LoadHubModuleTF1["module = hub.Module()"]
        LoadSavedModelTF2["model = tf.saved_model.load()"]
    end
    
    subgraph "Usage Scenarios"
        FeatureExtract["Feature Extraction"]
        LinearEval["Linear Evaluation"]
        FineTune["Fine-tuning"]
    end
    
    Checkpoint --> LoadCheckpoint
    HubModuleTF1 --> LoadHubModuleTF1
    SavedModelTF2 --> LoadSavedModelTF2
    
    LoadCheckpoint --> FeatureExtract & LinearEval & FineTune
    LoadHubModuleTF1 --> FeatureExtract & LinearEval & FineTune
    LoadSavedModelTF2 --> FeatureExtract & LinearEval & FineTune
```

Sources: [colabs/load_and_inference.ipynb:377-399]()/[colabs/finetuning.ipynb:807-809]()

### Loading a Checkpoint

```python
# Load checkpoint and count parameters
checkpoint_path = 'gs://simclr-checkpoints/simclrv2/finetuned_100pct/r50_1x_sk0/'
checkpoint = tf.train.load_checkpoint(checkpoint_path)

# Optionally, you can count parameters or inspect variables
def count_params(checkpoint, excluding_vars=[], verbose=True):
    vdict = checkpoint.get_variable_to_shape_map()
    cnt = 0
    for name, shape in vdict.items():
        skip = False
        for evar in excluding_vars:
            if re.search(evar, name):
                skip = True
        if skip:
            continue
        if verbose:
            print(name, shape)
        cnt += np.prod(shape)
    cnt = cnt / 1e6
    print(f"Total number of parameters: {cnt:.2f}M")
    return cnt

# Count parameters, excluding certain variables
_ = count_params(checkpoint, excluding_vars=['global_step', "Momentum", 'ema', 'memory', 'head'], verbose=False)
```

Sources: [colabs/load_and_inference.ipynb:377-399]()

### Loading a TF1 Hub Module

```python
import tensorflow.compat.v1 as tf
tf.disable_eager_execution()
import tensorflow_hub as hub

# Load pre-trained model from hub
hub_path = 'gs://simclr-checkpoints/simclrv2/finetuned_100pct/r50_1x_sk0/hub/'
module = hub.Module(hub_path, trainable=False)

# Use the module with input data
features = module(inputs=images, signature="default", as_dict=True)

# Available outputs in the features dictionary
# 'default' or 'final_avg_pool': [batch_size, 2048] representation
# 'logits_sup': [batch_size, 1000] supervised classification logits
# 'initial_max_pool', 'block_group1/2/3/4': intermediate representations
```

Sources: [colabs/load_and_inference.ipynb:1022-1027]()/[colabs/finetuning.ipynb:807-809]()

### Loading a TF2 SavedModel

```python
import tensorflow as tf

# Load the SavedModel
model_path = "gs://simclr-checkpoints-tf2/simclrv2/finetuned_100pct/r50_1x_sk0/saved_model/"
saved_model = tf.saved_model.load(model_path)

# Use the model
def get_features(image_batch):
    # The model can be called directly
    outputs = saved_model(image_batch, trainable=False)
    # Access different outputs
    features = outputs['final_avg_pool']  # Representations
    logits = outputs['logits_sup']        # Classification logits
    return features, logits
```

Sources: [tf2/README.md:99-139]()

## Inference with Pre-trained Models

Once you've loaded a pre-trained model, you can use it for inference. This section demonstrates how to preprocess images, extract features, and classify images.

### Inference Pipeline

```mermaid
graph LR
    subgraph "Input Preparation"
        InputImage["Input Image"]
        Preprocess["preprocess_image(image, 224, 224)"]
    end
    
    subgraph "Model Inference"
        ModuleLoad["module = hub.Module(hub_path)"]
        Features["features = module(image)"]
    end
    
    subgraph "Output Processing"
        Representation["representation = features['final_avg_pool']"]
        Logits["logits = features['logits_sup']"]
        Prediction["prediction = tf.argmax(logits)"]
    end
    
    InputImage --> Preprocess
    Preprocess --> ModuleLoad
    ModuleLoad --> Features
    Features --> Representation
    Features --> Logits
    Logits --> Prediction
```

Sources: [colabs/load_and_inference.ipynb:899-918]()/[colabs/load_and_inference.ipynb:1022-1027]()

### Image Preprocessing

```python
def preprocess_image(image, height, width, is_training=False,
                     color_distort=True, test_crop=True):
    """Preprocesses the given image.
    Args:
        image: `Tensor` representing an image of arbitrary size.
        height: Height of output image.
        width: Width of output image.
        is_training: `bool` for whether the preprocessing is for training.
        color_distort: whether to apply the color distortion.
        test_crop: whether or not to extract a central crop of the images
            (as for standard ImageNet evaluation) during the evaluation.
    Returns:
        A preprocessed image `Tensor` of range [0, 1].
    """
    image = tf.image.convert_image_dtype(image, dtype=tf.float32)
    if is_training:
        return preprocess_for_train(image, height, width, color_distort)
    else:
        return preprocess_for_eval(image, height, width, test_crop)
```

Sources: [colabs/load_and_inference.ipynb:899-918]()

### Example: Inference with TensorFlow Flowers Dataset

```python
# Load and preprocess dataset
batch_size = 5
dataset_name = 'tf_flowers'

tfds_dataset, tfds_info = tfds.load(
    dataset_name, split='train', with_info=True)
num_images = tfds_info.splits['train'].num_examples
num_classes = tfds_info.features['label'].num_classes

def _preprocess(x):
    x['image'] = preprocess_image(
        x['image'], 224, 224, is_training=False, color_distort=False)
    return x

dataset = tfds_dataset.map(_preprocess).batch(batch_size)
x = tf.data.make_one_shot_iterator(dataset).get_next()

# Load model and perform inference
hub_path = 'gs://simclr-checkpoints/simclrv2/finetuned_100pct/r50_1x_sk0/hub/'
module = hub.Module(hub_path, trainable=False)
key = module(inputs=x['image'], signature="default", as_dict=True)
logits_t = key['logits_sup'][:, :]

# Classification
with tf.Session() as sess:
    sess.run(tf.global_variables_initializer())
    image, logits, labels = sess.run([x['image'], logits_t, x['label']])
    predictions = np.argmax(logits, axis=1)
    
    # Map predictions to class names
    tf_flowers_labels = ['dandelion', 'daisy', 'tulips', 'sunflowers', 'roses']
    for i in range(batch_size):
        true_label = tf_flowers_labels[labels[i]]
        pred_label = tf_flowers_labels[predictions[i]]
        print(f"Image {i}: True: {true_label}, Predicted: {pred_label}")
```

Sources: [colabs/load_and_inference.ipynb:944-960]()/[colabs/load_and_inference.ipynb:1022-1027]()/[colabs/finetuning.ipynb:998-1006]()

## Fine-tuning Examples

SimCLR models can be fine-tuned on labeled data. You can fine-tune just the linear head or the entire network, depending on your needs.

### Fine-tuning Workflow

```mermaid
graph TB
    subgraph "Pre-trained Models"
        SimCLR["SimCLR Pre-trained Model"]
    end
    
    subgraph "Fine-tuning Options"
        LinearHead["Linear Head Only: --fine_tune_after_block=4"]
        FullNetwork["Full Network: --fine_tune_after_block=-1"]
    end
    
    subgraph "Dataset Options"
        Full["100% Labels: --dataset=imagenet2012"]
        Partial10["10% Labels: --dataset=imagenet2012_subset/10pct"]
        Partial1["1% Labels: --dataset=imagenet2012_subset/1pct"]
    end
    
    subgraph "Training Configuration"
        Optimizer["--optimizer=lars/momentum"]
        LearningRate["--learning_rate=0.005/0.1"]
        BatchSize["--train_batch_size=1024/512"]
    end
    
    SimCLR --> LinearHead & FullNetwork
    LinearHead & FullNetwork --> Full & Partial10 & Partial1
    Full & Partial10 & Partial1 --> Optimizer & LearningRate & BatchSize
```

Sources: [README.md:111-144]()/[README.md:154-166]()

### Linear Head Fine-tuning (Single GPU)

```bash
python run.py --mode=train_then_eval --train_mode=finetune \
  --fine_tune_after_block=4 --zero_init_logits_layer=True \
  --variable_schema='(?!global_step|(?:.*/|^)Momentum|head)' \
  --global_bn=False --optimizer=momentum --learning_rate=0.1 --weight_decay=0.0 \
  --train_epochs=100 --train_batch_size=512 --warmup_epochs=0 \
  --dataset=cifar10 --image_size=32 --eval_split=test --resnet_depth=18 \
  --checkpoint=/tmp/simclr_test --model_dir=/tmp/simclr_test_ft --use_tpu=False
```

Sources: [README.md:111-144]()

### Linear Head Fine-tuning (Cloud TPU)

```bash
python run.py --mode=train_then_eval --train_mode=finetune \
  --fine_tune_after_block=4 --zero_init_logits_layer=True \
  --variable_schema='(?!global_step|(?:.*/|^)Momentum|head)' \
  --global_bn=False --optimizer=momentum --learning_rate=0.1 --weight_decay=1e-6 \
  --train_epochs=90 --train_batch_size=4096 --warmup_epochs=0 \
  --dataset=imagenet2012 --image_size=224 --eval_split=validation \
  --data_dir=$DATA_DIR --model_dir=$MODEL_DIR --checkpoint=$CHKPT_DIR \
  --use_tpu=True --tpu_name=$TPU_NAME --train_summary_steps=0
```

Sources: [README.md:111-144]()

### Full Network Fine-tuning (1% of labels)

```bash
python run.py --mode=train_then_eval --train_mode=finetune \
  --fine_tune_after_block=-1 --zero_init_logits_layer=True \
  --variable_schema='(?!global_step|(?:.*/|^)Momentum|head_supervised)' \
  --global_bn=True --optimizer=lars --learning_rate=0.005 \
  --learning_rate_scaling=sqrt --weight_decay=0 \
  --train_epochs=60 --train_batch_size=1024 --warmup_epochs=0 \
  --dataset=imagenet2012_subset/1pct --image_size=224 --eval_split=validation \
  --data_dir=$DATA_DIR --model_dir=$MODEL_DIR --checkpoint=$CHKPT_DIR \
  --use_tpu=True --tpu_name=$TPU_NAME --train_summary_steps=0 \
  --num_proj_layers=3 --ft_proj_selector=1
```

Sources: [README.md:154-166]()

### Fine-tuning Example with TF2

```python
class Model(tf.keras.Model):
  def __init__(self, path):
    super(Model, self).__init__()
    # Load a pretrained SimCLR model
    self.saved_model = tf.saved_model.load(path)
    # Linear head
    self.dense_layer = tf.keras.layers.Dense(units=num_classes,
        name="head_supervised_new")
    self.optimizer = tf.keras.optimizers.SGD(learning_rate=0.1, momentum=0.9)

  def call(self, x):
    with tf.GradientTape() as tape:
      # Use `trainable=False` since we do not wish to update batch norm
      # statistics of the loaded model. If fine-tuning everything, set this to True.
      outputs = self.saved_model(x['image'], trainable=False)
      logits_t = self.dense_layer(outputs['final_avg_pool'])
      loss_t = tf.reduce_mean(tf.nn.softmax_cross_entropy_with_logits(
        labels = tf.one_hot(x['label'], num_classes), logits=logits_t))
      dense_layer_weights = self.dense_layer.trainable_weights
      print('Variables to train:', dense_layer_weights)
      # Note: We only compute gradients wrt the linear head. To fine-tune all
      # weights use self.trainable_weights instead.
      grads = tape.gradient(loss_t, dense_layer_weights)
      self.optimizer.apply_gradients(zip(grads, dense_layer_weights))
    return loss_t, x["image"], logits_t, x["label"]

model = Model("gs://simclr-checkpoints-tf2/simclrv2/finetuned_100pct/r50_1x_sk0/saved_model/")

# Use tf.function to speed up training
@tf.function
def train_step(x):
  return model(x)
  
ds = build_dataset(...)
iterator = iter(ds)
for _ in range(num_steps):
  train_step(next(iterator))
```

Sources: [tf2/README.md:99-139]()

### Example: Fine-tuning with TensorFlow Flowers Dataset

```python
# Load dataset and preprocess
batch_size = 64
dataset_name = 'tf_flowers'

tfds_dataset, tfds_info = tfds.load(
    dataset_name, split='train', with_info=True)
num_images = tfds_info.splits['train'].num_examples
num_classes = tfds_info.features['label'].num_classes

def _preprocess(x):
  x['image'] = preprocess_image(
      x['image'], 224, 224, is_training=False, color_distort=False)
  return x
x = tfds_dataset.map(_preprocess).batch(batch_size)
x = tf.data.make_one_shot_iterator(x).get_next()

# Load the base network and set it to non-trainable (for speedup fine-tuning)
hub_path = 'gs://simclr-checkpoints/simclrv2/finetuned_100pct/r50_1x_sk0/hub/'
module = hub.Module(hub_path, trainable=False)
key = module(inputs=x['image'], signature="default", as_dict=True)

# Attach a trainable linear layer to adapt for the new task
with tf.variable_scope('head_supervised_new', reuse=tf.AUTO_REUSE):
  logits_t = tf.layers.dense(inputs=key['final_avg_pool'], units=num_classes)
loss_t = tf.reduce_mean(tf.nn.softmax_cross_entropy_with_logits_v2(
    labels=tf.one_hot(x['label'], num_classes), logits=logits_t))

# Setup optimizer and training op
optimizer = LARSOptimizer(
    learning_rate,
    momentum=momentum,
    weight_decay=weight_decay,
    exclude_from_weight_decay=['batch_normalization', 'bias', 'head_supervised'])
variables_to_train = tf.trainable_variables() 
train_op = optimizer.minimize(
    loss_t, global_step=tf.train.get_or_create_global_step(),
    var_list=variables_to_train)
```

Sources: [colabs/finetuning.ipynb:785-828]()/[colabs/finetuning.ipynb:956-974]()

## Using SimCLR with Custom Datasets

SimCLR models can be applied to custom datasets for feature extraction, linear evaluation, or fine-tuning.

### Custom Dataset Workflow

```mermaid
graph TB
    subgraph "Data Pipeline"
        CustomDataset["Custom Dataset"]
        DataLoader["tfds.load() or tf.data.Dataset"]
        Preprocessor["preprocess_image()"]
        BatchProcess["dataset.batch()"]
    end
    
    subgraph "Model Application"
        LoadModel["Load SimCLR Model"]
        FeatureExtraction["Extract Features"]
        LinearClassifier["Linear Classifier"]
    end
    
    subgraph "Training and Evaluation"
        TrainClassifier["Train Classifier"]
        EvaluateModel["Evaluate Model"]
    end
    
    CustomDataset --> DataLoader --> Preprocessor --> BatchProcess
    BatchProcess --> LoadModel --> FeatureExtraction --> LinearClassifier
    LinearClassifier --> TrainClassifier --> EvaluateModel
```

Sources: [colabs/load_and_inference.ipynb:944-960]()/[colabs/finetuning.ipynb:767-782]()

### Example: Creating a Custom Dataset Pipeline

```python
import tensorflow_datasets as tfds

# Option 1: Use an existing dataset from TFDS
dataset_name = 'tf_flowers'  # or your custom dataset
tfds_dataset, tfds_info = tfds.load(
    dataset_name, split='train', with_info=True)
num_classes = tfds_info.features['label'].num_classes

# Option 2: Create a dataset from files
def get_dataset_from_files(file_pattern, batch_size):
    def _parse_function(filename):
        image_string = tf.io.read_file(filename)
        image = tf.image.decode_jpeg(image_string, channels=3)
        # Extract label from filename or other sources
        # ...
        return {'image': image, 'label': label}
    
    filenames = tf.data.Dataset.list_files(file_pattern)
    dataset = filenames.map(_parse_function)
    return dataset

# Preprocessing function for either option
def _preprocess(x):
    x['image'] = preprocess_image(
        x['image'], 224, 224, is_training=False, color_distort=False)
    return x

# Create the final dataset
dataset = tfds_dataset.map(_preprocess).batch(batch_size)
```

Sources: [colabs/load_and_inference.ipynb:944-960]()/[colabs/finetuning.ipynb:767-782]()

### Example: Feature Extraction from Custom Dataset

```python
# Load model
hub_path = 'gs://simclr-checkpoints/simclrv2/pretrained/r50_1x_sk0/hub/'
module = hub.Module(hub_path, trainable=False)

# Extract features
features_dataset = []
labels_dataset = []

with tf.Session() as sess:
    sess.run(tf.global_variables_initializer())
    iterator = tf.data.make_one_shot_iterator(dataset)
    next_batch = iterator.get_next()
    
    try:
        while True:
            batch = sess.run(next_batch)
            features = sess.run(
                module(batch['image'], signature="default", as_dict=True)['final_avg_pool'])
            features_dataset.append(features)
            labels_dataset.append(batch['label'])
    except tf.errors.OutOfRangeError:
        pass

# Concatenate all batches
features_all = np.concatenate(features_dataset, axis=0)
labels_all = np.concatenate(labels_dataset, axis=0)

# Train a classifier on the extracted features
# For example, using scikit-learn:
from sklearn.linear_model import LogisticRegression
classifier = LogisticRegression(random_state=0, max_iter=1000)
classifier.fit(features_all, labels_all)
```

Sources: [colabs/load_and_inference.ipynb:1022-1027]()/[colabs/finetuning.ipynb:807-809]()

---

