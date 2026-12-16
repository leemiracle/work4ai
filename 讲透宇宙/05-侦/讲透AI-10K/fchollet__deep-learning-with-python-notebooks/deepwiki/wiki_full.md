# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Deep Learning with Python Notebooks repository. This repository contains Jupyter notebooks that implement the code samples from François Chollet's book "Deep Learning with Python, 2nd Edition". The notebooks serve as practical companions to the theoretical concepts covered in the book, enabling readers to run and experiment with the code directly.

For detailed information about the repository organization, see [Repository Structure](#1.1).

## Repository Architecture

The repository consists of a collection of Jupyter notebooks organized by book chapters, covering fundamental deep learning concepts to advanced applications.

```mermaid
graph TD
    subgraph "Repository Foundation"
        README["README.md"]
        LICENSE["LICENSE (MIT)"]
    end

    subgraph "Core Fundamentals"
        math["Chapter 2: Mathematical Building Blocks"]
        keras["Chapter 3: Intro to Keras/TensorFlow"]
        nn_basics["Chapter 4: Neural Network Basics"]
        ml_fund["Chapter 5: ML Fundamentals"]
        keras_deep["Chapter 7: Working with Keras"]
    end
    
    subgraph "Computer Vision"
        cv_intro["Chapter 8: Intro to DL for CV"]
        cv_segment["Chapter 9.1: Image Segmentation"]
        cv_arch["Chapter 9.2: Modern ConvNet Architectures"]
        cv_interpret["Chapter 9.3: Interpreting ConvNets"]
    end
    
    subgraph "Sequence Processing"
        time["Chapter 10: DL for Timeseries"]
        text_intro["Chapter 11.1: Text Processing Intro"]
        seq_models["Chapter 11.2: Sequence Models"]
        transformer["Chapter 11.3: Transformer"]
        seq2seq["Chapter 11.4: Sequence-to-Sequence"]
    end
    
    subgraph "Generative Models"
        text_gen["Chapter 12.1: Text Generation"]
        deep_dream["Chapter 12.2: Deep Dream"]
        style_transfer["Chapter 12.3: Neural Style Transfer"]
        vae["Chapter 12.4: Variational Autoencoders"]
        gan["Chapter 12.5: GANs"]
    end
    
    subgraph "Best Practices"
        real_world["Chapter 13: Best Practices"]
        conclusions["Chapter 14: Conclusions"]
    end
    
    README --> math
    math --> keras
    keras --> nn_basics
    nn_basics --> ml_fund
    ml_fund --> keras_deep
    
    keras_deep --> cv_intro
    cv_intro --> cv_segment
    cv_intro --> cv_arch
    cv_intro --> cv_interpret
    
    keras_deep --> time
    time --> text_intro
    text_intro --> seq_models
    seq_models --> transformer
    transformer --> seq2seq
    
    keras_deep --> text_gen
    text_gen --> deep_dream
    deep_dream --> style_transfer
    style_transfer --> vae
    vae --> gan
    
    gan --> real_world
    real_world --> conclusions
```

Sources: [README.md:1-36]()

## Technical Framework Components

The repository demonstrates the integration of various deep learning components through TensorFlow and Keras:

```mermaid
graph LR
    subgraph "TensorFlow Framework"
        tf["TensorFlow Core"]
        keras["Keras API"]
        layers["Layers API"]
        optimizers["Optimizers"]
        losses["Loss Functions"]
        metrics["Metrics"]
        callbacks["Callbacks"]
    end
    
    subgraph "Model Building Approaches"
        sequential["Sequential API"]
        functional["Functional API"]
        subclass["Model Subclassing"]
        grad_tape["tf.GradientTape"]
    end
    
    subgraph "Application Domains"
        vision["Computer Vision"]
        text["Text Processing"]
        time_series["Time Series"]
        generative["Generative Models"]
    end
    
    tf --> keras
    keras --> layers
    keras --> optimizers
    keras --> losses
    keras --> metrics
    keras --> callbacks
    
    keras --> sequential
    keras --> functional
    keras --> subclass
    tf --> grad_tape
    
    sequential --> vision
    sequential --> text
    sequential --> time_series
    
    functional --> vision
    functional --> text
    functional --> time_series
    functional --> generative
    
    subclass --> vision
    subclass --> text
    subclass --> generative
    
    grad_tape --> vision
    grad_tape --> text
    grad_tape --> generative
```

Sources: Repository structure diagrams

## Content Structure

The notebooks are organized into logical groupings based on deep learning domains:

| Domain | Chapters | Key Concepts |
|--------|----------|--------------|
| Fundamentals | 2-5, 7 | Neural network mathematics, Keras API, tensors, optimization, model training |
| Computer Vision | 8-9 | Convolutional neural networks, image segmentation, visualization techniques |
| Sequence Processing | 10-11 | Time series forecasting, text processing, RNNs, Transformers, sequence-to-sequence models |
| Generative Models | 12 | Text generation, DeepDream, neural style transfer, variational autoencoders, GANs |
| Best Practices | 13-14 | Real-world deployment, model optimization techniques |

Sources: [README.md:10-35]()

## Core Learning Paths

The repository supports multiple learning paths depending on the user's interests:

```mermaid
flowchart TD
    start["Core Fundamentals:
    Chapters 2-5, 7"]
    
    cv["Computer Vision Path:
    Chapters 8-9"]
    
    nlp["Natural Language Processing Path:
    Chapters 11.1-11.4"]
    
    time["Time Series Path:
    Chapter 10"]
    
    gen["Generative Models Path:
    Chapter 12.1-12.5"]
    
    best["Best Practices:
    Chapters 13-14"]
    
    start --> cv
    start --> nlp
    start --> time
    start --> gen
    
    cv --> best
    nlp --> best
    time --> best
    gen --> best
```

Sources: [README.md:10-35]()

## Technical Environment

The notebooks in this repository use TensorFlow 2.6 and Keras as the primary deep learning framework. They are designed to be accessible via direct execution in Google Colab, with links provided in the README.md file.

Each notebook contains:
- Runnable code blocks
- Section titles that correspond to the book
- Implementation of algorithms and models described in the book

The notebooks deliberately omit the explanatory text, figures, and pseudocode found in the book, as they are intended to be used alongside the book, not as standalone tutorials.

Sources: [README.md:5-9]()

## Key Model Architectures

The repository implements multiple model architectures across different domains:

| Domain | Key Model Architectures | Notebook Reference |
|--------|------------------------|-------------------|
| Computer Vision | Basic CNNs, ResNet-style models, Xception, U-Net for segmentation | Chapters 8-9 |
| Text Processing | Word embeddings, RNNs, LSTMs, Transformers | Chapter 11 |
| Time Series | RNNs, 1D CNNs, WaveNet-style models | Chapter 10 |
| Generative | VAEs, GANs, autoregressive models | Chapter 12 |

Sources: [README.md:16-33]()

## License and Attribution

The repository is released under the MIT License, which permits unrestricted use, modification, and distribution provided the original copyright notice is included. All code was created by François Chollet as companion material for the book "Deep Learning with Python, 2nd Edition".

Sources: [LICENSE:1-21]()

## Related Documentation

For more specialized information on specific aspects of this repository:

- For detailed repository organization, see [Repository Structure](#1.1)
- For Keras model creation approaches, see [Working with Keras Models](#2.1)
- For computer vision implementations, see [Computer Vision with Deep Learning](#3)
- For sequence and text processing, see [Sequence Processing](#4)
- For generative model implementations, see [Generative Deep Learning](#5)

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document details the organization of the "Deep Learning with Python" repository, explaining how the Jupyter notebooks are structured and how they correspond to chapters in the book "Deep Learning with Python, 2nd Edition" by François Chollet. This page focuses specifically on the repository's file organization and chapter progression, providing a map to navigate the codebase efficiently. For information about specific deep learning concepts, refer to the appropriate technical sections in [Keras and TensorFlow Fundamentals](#2).

## Repository Overview

The repository contains Jupyter notebooks that implement the code samples found in the book. These notebooks are designed to be used alongside the book, as they only contain runnable code blocks and section titles, omitting the explanatory text, figures, and pseudocode found in the book.

```mermaid
graph TD
    subgraph "Repository Structure"
        readme["README.md - Main documentation"]
        license["LICENSE - MIT License"]
        notebooks["Jupyter Notebooks - Code implementations"]
    end
    
    subgraph "Notebook Organization"
        core["Core Concepts (Ch 2-5, 7)"]
        cv["Computer Vision (Ch 8-9)"]
        seq["Sequence Processing (Ch 10-11)"]
        gen["Generative Models (Ch 12)"]
        best["Best Practices (Ch 13-14)"]
    end
    
    readme --> notebooks
    notebooks --> core
    notebooks --> cv
    notebooks --> seq
    notebooks --> gen
    notebooks --> best
```

Sources: [README.md:1-9]()

## Notebook Naming Convention

Notebooks follow a consistent naming pattern based on their corresponding book chapters. The filenames reflect the chapter number and content focus:

- Single-topic chapters: `chapter<number>_<topic-description>.ipynb`
- Multi-part chapters: `chapter<number>_part<part-number>_<topic-description>.ipynb`

This naming system allows for easy mapping between the book's content and its code implementation.

## Chapter Progression and Content Categories

The repository is organized around a logical progression of deep learning concepts, starting with fundamentals and moving to more advanced applications.

```mermaid
flowchart TD
    subgraph "Foundation"
        math["Chapter 2: Mathematical Building Blocks"]
        intro["Chapter 3: Introduction to Keras and TensorFlow"]
        basics["Chapter 4: Neural Networks Basics"]
        ml["Chapter 5: ML Fundamentals"]
    end
    
    subgraph "Advanced Keras"
        keras["Chapter 7: Working with Keras"]
    end
    
    subgraph "Applications"
        cv_basic["Chapter 8: Intro to DL for Computer Vision"]
        cv_adv["Chapter 9: Advanced Computer Vision"]
        time["Chapter 10: Deep Learning for Timeseries"]
        text["Chapter 11: Deep Learning for Text"]
        gen["Chapter 12: Generative Deep Learning"]
    end
    
    subgraph "Practical Guidance"
        best["Chapter 13: Best Practices"]
        concl["Chapter 14: Conclusions"]
    end
    
    math --> intro
    intro --> basics
    basics --> ml
    ml --> keras
    
    keras --> cv_basic
    keras --> time
    keras --> text
    
    cv_basic --> cv_adv
    
    cv_adv --> gen
    text --> gen
    
    keras --> best
    cv_adv --> best
    time --> best
    text --> best
    gen --> best
    
    best --> concl
```

Sources: [README.md:10-35]()

## Notebook Content Categories

The repository is organized into five major content categories:

### 1. Core Keras & TensorFlow (Chapters 2-5, 7)
Foundation concepts covering mathematical principles, Keras API basics, and machine learning fundamentals.

### 2. Computer Vision (Chapters 8-9)
Techniques for image analysis, including basic convolutional neural networks, advanced architectures, segmentation, and network interpretation.

### 3. Sequence Processing (Chapters 10-11)
Methods for handling sequential data, including time series forecasting and natural language processing.

### 4. Generative Deep Learning (Chapter 12)
Techniques for generating new content, including text generation, DeepDream, neural style transfer, variational autoencoders, and GANs.

### 5. Best Practices (Chapters 13-14)
Practical guidance for applying deep learning in real-world scenarios.

Sources: [README.md:10-35]()

## Detailed Notebook Structure

The following table provides a comprehensive overview of all notebook files in the repository and their corresponding chapter in the book:

| Notebook Filename | Book Chapter | Topic |
|-------------------|-------------|-------|
| chapter02_mathematical-building-blocks.ipynb | Chapter 2 | Mathematical foundations of neural networks |
| chapter03_introduction-to-keras-and-tf.ipynb | Chapter 3 | Introduction to Keras and TensorFlow |
| chapter04_getting-started-with-neural-networks.ipynb | Chapter 4 | Basic neural networks for classification and regression |
| chapter05_fundamentals-of-ml.ipynb | Chapter 5 | Core machine learning concepts |
| chapter07_working-with-keras.ipynb | Chapter 7 | Deep dive into Keras functionality |
| chapter08_intro-to-dl-for-computer-vision.ipynb | Chapter 8 | Computer vision fundamentals |
| chapter09_part01_image-segmentation.ipynb | Chapter 9.1 | Image segmentation techniques |
| chapter09_part02_modern-convnet-architecture-patterns.ipynb | Chapter 9.2 | Advanced CNN architectures |
| chapter09_part03_interpreting-what-convnets-learn.ipynb | Chapter 9.3 | Visualization and interpretation of CNNs |
| chapter10_dl-for-timeseries.ipynb | Chapter 10 | Time series analysis |
| chapter11_part01_introduction.ipynb | Chapter 11.1 | Text processing introduction |
| chapter11_part02_sequence-models.ipynb | Chapter 11.2 | RNN-based sequence models |
| chapter11_part03_transformer.ipynb | Chapter 11.3 | Transformer architecture |
| chapter11_part04_sequence-to-sequence-learning.ipynb | Chapter 11.4 | Seq2seq models |
| chapter12_part01_text-generation.ipynb | Chapter 12.1 | Text generation techniques |
| chapter12_part02_deep-dream.ipynb | Chapter 12.2 | DeepDream algorithm |
| chapter12_part03_neural-style-transfer.ipynb | Chapter 12.3 | Neural style transfer |
| chapter12_part04_variational-autoencoders.ipynb | Chapter 12.4 | Variational autoencoders |
| chapter12_part05_gans.ipynb | Chapter 12.5 | Generative adversarial networks |
| chapter13_best-practices-for-the-real-world.ipynb | Chapter 13 | Real-world application best practices |
| chapter14_conclusions.ipynb | Chapter 14 | Conclusions and future directions |

Sources: [README.md:12-35]()

## Implementation Details and Dependencies

The notebooks are designed to run with TensorFlow 2.6 and can be accessed directly through Google Colab links provided in the README. This allows users to run the notebooks without installing dependencies locally.

```mermaid
graph TD
    subgraph "Technical Implementation"
        tf["TensorFlow 2.6"]
        colab["Google Colab Environment"]
        jupyter["Jupyter Notebook Format"]
    end
    
    subgraph "Notebook Dependencies"
        tf --> keras_api["Keras API"]
        tf --> tf_ops["TensorFlow Operations"]
        
        keras_api --> seq_api["Sequential API"]
        keras_api --> func_api["Functional API"]
        keras_api --> subclass["Model Subclassing"]
        
        tf_ops --> data_pipe["Data Pipeline Tools"]
        tf_ops --> grad_tape["GradientTape"]
    end
    
    colab --> tf
    jupyter --> colab
```

Sources: [README.md:8-9](), [README.md:12-35]()

## License Information

The repository is distributed under the MIT License, allowing for unrestricted use, modification, and distribution of the code, provided that the original copyright notice is included.

Sources: [LICENSE:1-21]()

---

# Page: Keras and TensorFlow Fundamentals

# Keras and TensorFlow Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter02_mathematical-building-blocks.ipynb](chapter02_mathematical-building-blocks.ipynb)
- [chapter03_introduction-to-keras-and-tf.ipynb](chapter03_introduction-to-keras-and-tf.ipynb)
- [chapter07_working-with-keras.ipynb](chapter07_working-with-keras.ipynb)

</details>



## Purpose and Scope

This document provides an overview of the core building blocks of deep learning using Keras and TensorFlow as implemented in this repository. It covers fundamental concepts including tensors, model building approaches, training methodologies, and essential components for developing neural networks. For more detailed information on specific implementation approaches, see [Working with Keras Models](#2.1) and [Neural Network Fundamentals](#2.3).

## What are TensorFlow and Keras?

TensorFlow is an open-source machine learning framework developed by Google that provides comprehensive tools for building and training neural networks. Keras is a high-level API that runs on top of TensorFlow, offering an intuitive interface for rapid development of deep learning models.

The relationship between these components can be understood as follows:

```mermaid
graph TD
    subgraph "TensorFlow Framework"
        tf["TensorFlow Core"]
        keras["Keras API"]
        layers["Layers API"]
        optimizers["Optimizers"]
        losses["Loss Functions"]
        metrics["Metrics"]
        callbacks["Callbacks"]
        grad_tape["GradientTape"]
    end
    
    tf --> keras
    keras --> layers
    keras --> optimizers
    keras --> losses
    keras --> metrics
    keras --> callbacks
    tf --> grad_tape
```

Sources: [chapter03_introduction-to-keras-and-tf.ipynb:27-46](). [chapter07_working-with-keras.ipynb:757-809]().

## Core TensorFlow Components

### Tensors and Variables

Tensors are multi-dimensional arrays that serve as the fundamental data structures in TensorFlow. They come in various ranks:

| Tensor Type | Rank | Example |
|-------------|------|---------|
| Scalar | 0 | Single value (e.g., `42`) |
| Vector | 1 | 1D array (e.g., `[1, 2, 3]`) |
| Matrix | 2 | 2D array (e.g., `[[1, 2], [3, 4]]`) |
| N-dimensional | N | Higher-dimensional arrays |

Variables are special tensors that store mutable state (like model weights) that can be updated during training.

```mermaid
graph TD
    subgraph "Tensor Operations"
        constant["tf.constant / tf.ones / tf.zeros"]
        random["tf.random.normal / tf.random.uniform"]
        variable["tf.Variable"]
        ops["Math Operations (+, *, etc.)"]
        reshape["Reshaping / Transposing"]
    end
    
    constant --> variable
    random --> variable
    variable --> ops
    ops --> reshape
```

Sources: [chapter03_introduction-to-keras-and-tf.ipynb:126-289](). [chapter02_mathematical-building-blocks.ipynb:292-562]().

### Automatic Differentiation with GradientTape

TensorFlow's `GradientTape` is a mechanism for automatic differentiation that records operations for backpropagation. This is essential for training neural networks as it allows automatic computation of gradients.

```python
# Example of using GradientTape
x = tf.Variable(0.)
with tf.GradientTape() as tape:
    y = 2 * x + 3
gradient = tape.gradient(y, x)
```

Sources: [chapter03_introduction-to-keras-and-tf.ipynb:330-403](). [chapter07_working-with-keras.ipynb:1061-1094]().

## Building Models in Keras

Keras offers three primary approaches for building deep learning models:

```mermaid
graph TD
    subgraph "Model Building Approaches in Keras"
        sequential["Sequential API"]
        functional["Functional API"]
        subclass["Model Subclassing"]
    end
    
    sequential -->|"Simple linear stack"| model["Keras Model"]
    functional -->|"Complex topologies"| model
    subclass -->|"Complete flexibility"| model
    
    model --> compile["model.compile()"]
    compile --> fit["model.fit()"]
    fit --> evaluate["model.evaluate()"]
    evaluate --> predict["model.predict()"]
```

Sources: [chapter07_working-with-keras.ipynb:36-741](). [chapter03_introduction-to-keras-and-tf.ipynb:656-739]().

### Sequential API

The Sequential API provides the simplest way to build models by stacking layers in a linear sequence.

```python
model = keras.Sequential([
    layers.Dense(64, activation="relu"),
    layers.Dense(10, activation="softmax")
])

# Alternative incremental approach
model = keras.Sequential()
model.add(layers.Dense(64, activation="relu"))
model.add(layers.Dense(10, activation="softmax"))
```

Sources: [chapter07_working-with-keras.ipynb:45-95](). [chapter03_introduction-to-keras-and-tf.ipynb:741-766]().

### Functional API

The Functional API allows more flexibility in model architecture, enabling the creation of models with multiple inputs, multiple outputs, and shared layers.

```python
# Basic Functional API example
inputs = keras.Input(shape=(3,))
features = layers.Dense(64, activation="relu")(inputs)
outputs = layers.Dense(10, activation="softmax")(features)
model = keras.Model(inputs=inputs, outputs=outputs)
```

Sources: [chapter07_working-with-keras.ipynb:212-245](). [chapter07_working-with-keras.ipynb:377-444]().

### Model Subclassing

Model subclassing offers maximum flexibility by allowing you to define the forward pass logic in a `call` method.

```python
class CustomModel(keras.Model):
    def __init__(self):
        super().__init__()
        self.dense1 = layers.Dense(64, activation="relu")
        self.dense2 = layers.Dense(10, activation="softmax")
        
    def call(self, inputs):
        x = self.dense1(inputs)
        return self.dense2(x)
```

Sources: [chapter07_working-with-keras.ipynb:562-610](). [chapter03_introduction-to-keras-and-tf.ipynb:683-714]().

## The Training Process

### Model Compilation

Compilation configures the learning process by specifying:
- Optimizer: Algorithm for updating weights
- Loss function: Measure of prediction error
- Metrics: Functions to evaluate model performance

```python
model.compile(
    optimizer="rmsprop",  # or keras.optimizers.RMSprop()
    loss="sparse_categorical_crossentropy",  # or keras.losses.SparseCategoricalCrossentropy()
    metrics=["accuracy"]  # or [keras.metrics.Accuracy()]
)
```

Sources: [chapter07_working-with-keras.ipynb:757-802](). [chapter03_introduction-to-keras-and-tf.ipynb:798-826]().

### Training with fit()

The `fit()` method trains the model by:
1. Dividing data into batches
2. Performing forward and backward passes
3. Updating weights using the optimizer
4. Tracking metrics over epochs

```python
history = model.fit(
    train_images, 
    train_labels,
    epochs=5,
    batch_size=128,
    validation_data=(val_images, val_labels)
)
```

Sources: [chapter07_working-with-keras.ipynb:766-802](). [chapter03_introduction-to-keras-and-tf.ipynb:852-870]().

### Evaluation and Prediction

After training, evaluate the model on test data and generate predictions:

```python
# Evaluate model
test_metrics = model.evaluate(test_images, test_labels)

# Generate predictions
predictions = model.predict(test_images)
```

Sources: [chapter07_working-with-keras.ipynb:800-801](). [chapter03_introduction-to-keras-and-tf.ipynb:937-950]().

## Custom Training Loops

For advanced use cases, Keras allows custom training loops using `GradientTape`:

```mermaid
graph TD
    subgraph "Custom Training Loop"
        tape["tf.GradientTape()"]
        forward["Forward Pass: model(inputs)"]
        loss["Calculate Loss: loss_fn(targets, predictions)"]
        backward["Compute Gradients: tape.gradient(loss, model.weights)"]
        update["Update Weights: optimizer.apply_gradients(zip(gradients, model.weights))"]
    end
    
    tape --> forward
    forward --> loss
    loss --> backward
    backward --> update
    update -->|"Next Batch"| tape
```

Sources: [chapter07_working-with-keras.ipynb:1112-1152](). [chapter07_working-with-keras.ipynb:1214-1245]().

### Example Custom Training Step

```python
def train_step(inputs, targets):
    with tf.GradientTape() as tape:
        predictions = model(inputs, training=True)
        loss = loss_fn(targets, predictions)
    gradients = tape.gradient(loss, model.trainable_weights)
    optimizer.apply_gradients(zip(gradients, model.trainable_weights))
    return loss
```

Sources: [chapter07_working-with-keras.ipynb:1131-1152](). [chapter03_introduction-to-keras-and-tf.ipynb:577-598]().

### Accelerating Training with tf.function

Using the `@tf.function` decorator can significantly speed up custom training loops by compiling them into graph-mode TensorFlow operations:

```python
@tf.function
def train_step(inputs, targets):
    # Same implementation as above
    # ...
```

Sources: [chapter07_working-with-keras.ipynb:1252-1294]().

## Extending Keras Functionality

### Custom Layers

Create custom layers by subclassing `keras.layers.Layer`:

```python
class SimpleDense(keras.layers.Layer):
    def __init__(self, units, activation=None):
        super().__init__()
        self.units = units
        self.activation = activation
        
    def build(self, input_shape):
        self.w = self.add_weight(
            shape=(input_shape[-1], self.units),
            initializer="random_normal"
        )
        self.b = self.add_weight(
            shape=(self.units,),
            initializer="zeros"
        )
        
    def call(self, inputs):
        y = tf.matmul(inputs, self.w) + self.b
        if self.activation is not None:
            y = self.activation(y)
        return y
```

Sources: [chapter03_introduction-to-keras-and-tf.ipynb:683-714]().

### Custom Metrics

Extend Keras metrics by subclassing `keras.metrics.Metric`:

```python
class RootMeanSquaredError(keras.metrics.Metric):
    def __init__(self, name="rmse", **kwargs):
        super().__init__(name=name, **kwargs)
        self.mse_sum = self.add_weight(name="mse_sum", initializer="zeros")
        self.total_samples = self.add_weight(
            name="total_samples", initializer="zeros", dtype="int32")

    def update_state(self, y_true, y_pred, sample_weight=None):
        y_true = tf.one_hot(y_true, depth=tf.shape(y_pred)[1])
        mse = tf.reduce_sum(tf.square(y_true - y_pred))
        self.mse_sum.assign_add(mse)
        num_samples = tf.shape(y_pred)[0]
        self.total_samples.assign_add(num_samples)

    def result(self):
        return tf.sqrt(self.mse_sum / tf.cast(self.total_samples, tf.float32))

    def reset_state(self):
        self.mse_sum.assign(0.)
        self.total_samples.assign(0)
```

Sources: [chapter07_working-with-keras.ipynb:810-870]().

### Custom Callbacks

Create custom callbacks by subclassing `keras.callbacks.Callback`:

```python
class LossHistory(keras.callbacks.Callback):
    def on_train_begin(self, logs):
        self.per_batch_losses = []

    def on_batch_end(self, batch, logs):
        self.per_batch_losses.append(logs.get("loss"))

    def on_epoch_end(self, epoch, logs):
        # Process batch losses at the end of each epoch
        # ...
```

Sources: [chapter07_working-with-keras.ipynb:946-1002]().

## Common Keras Components

### Layers API

The core building blocks of Keras models:

| Layer Type | Description | Common Use Cases |
|------------|-------------|------------------|
| `Dense` | Fully connected layer | Classification, regression |
| `Conv2D` | 2D convolutional layer | Image processing |
| `LSTM/GRU` | Recurrent layers | Sequence processing |
| `Dropout` | Regularization layer | Preventing overfitting |
| `BatchNormalization` | Normalization layer | Stabilizing training |
| `Embedding` | Word embedding layer | Text processing |

Sources: [chapter03_introduction-to-keras-and-tf.ipynb:664-782](). [chapter07_working-with-keras.ipynb:36-95]().

### Optimizers, Losses, and Metrics

```mermaid
graph LR
    subgraph "Keras Training Components"
        optimizer["Optimizers:
        - SGD
        - RMSprop
        - Adam"]
        
        loss["Loss Functions:
        - MeanSquaredError
        - BinaryCrossentropy
        - SparseCategoricalCrossentropy"]
        
        metrics["Metrics:
        - Accuracy
        - Precision/Recall
        - Custom Metrics"]
    end
    
    optimizer --> model["keras.Model"]
    loss --> model
    metrics --> model
```

Sources: [chapter03_introduction-to-keras-and-tf.ipynb:798-826](). [chapter07_working-with-keras.ipynb:757-802]().

## Model Development Workflow

The typical workflow for developing neural networks with Keras:

1. **Data Preparation**
   - Load and preprocess data
   - Split into training/validation/test sets
   - Normalize features

2. **Model Definition**
   - Choose appropriate API (Sequential, Functional, Subclassing)
   - Define architecture and layers

3. **Model Compilation**
   - Select optimizer, loss function, and metrics

4. **Model Training**
   - Use `fit()` or custom training loop
   - Monitor validation metrics
   - Apply callbacks (early stopping, checkpointing)

5. **Model Evaluation**
   - Assess performance on test data
   - Fine-tune if necessary

6. **Inference**
   - Deploy model
   - Generate predictions on new data

Sources: [chapter03_introduction-to-keras-and-tf.ipynb:656-950](). [chapter07_working-with-keras.ipynb:757-802]().

## Conclusion

Keras and TensorFlow provide a comprehensive framework for developing deep learning models, from simple linear classifiers to complex architectures. The components covered in this document form the foundation for all the deep learning examples in this repository, with more specialized techniques built on top of these fundamentals.

---

# Page: Working with Keras Models

# Working with Keras Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter03_introduction-to-keras-and-tf.ipynb](chapter03_introduction-to-keras-and-tf.ipynb)
- [chapter07_working-with-keras.ipynb](chapter07_working-with-keras.ipynb)

</details>



## Purpose and Scope

This document explains the different approaches to creating models using Keras in the Deep Learning with Python codebase. It covers the three main methods of building models (Sequential API, Functional API, and Model subclassing), how to mix these approaches, and how to use the built-in training and evaluation loops. For information about implementing custom training loops with TensorFlow's low-level operations, see [Custom Training Loops](#2.2).

## Different Ways to Build Keras Models

Keras provides three distinct approaches to building deep learning models, each with different levels of flexibility and complexity.

```mermaid
flowchart TD
    subgraph "Model Building Approaches"
        sequential["Sequential API"]
        functional["Functional API"]
        subclass["Model Subclassing"]
    end

    sequential --> |"Simple linear\nstack of layers"| use_cases
    functional --> |"Complex graph\nwith multiple\ninputs/outputs"| use_cases
    subclass --> |"Custom forward pass\nand training logic"| use_cases

    subgraph "Use Cases"
        use_cases["Model Types"]
    end

    use_cases --> simple_models["Simple Models"]
    use_cases --> branching["Branching Models"]
    use_cases --> multi_io["Multi-input/output"]
    use_cases --> custom["Custom Logic"]

    classDef default stroke-width:1px;
```

Sources: [chapter07_working-with-keras.ipynb:45-47](), [chapter07_working-with-keras.ipynb:212-213](), [chapter07_working-with-keras.ipynb:562-563]()

### The Sequential Model

The Sequential model is the simplest way to build a model in Keras. It represents a linear stack of layers, where each layer has exactly one input tensor and one output tensor.

#### Basic Usage

You can create a Sequential model either by passing a list of layers to the constructor or by incrementally adding layers using the `add()` method.

```mermaid
flowchart LR
    input["Input Tensor"] --> layer1["Dense(64, activation='relu')"]
    layer1 --> layer2["Dense(10, activation='softmax')"]
    layer2 --> output["Output Tensor"]

    classDef default stroke-width:1px;
```

Sources: [chapter07_working-with-keras.ipynb:68-71](), [chapter07_working-with-keras.ipynb:91-93]()

#### Model Building Process

When using the Sequential API, the model is built (weights are created) when:
1. The first layer receives its input shape
2. The `build()` method is called with an input shape
3. The model processes its first batch of data

You can explicitly specify the input shape to build the model in advance:

```mermaid
sequenceDiagram
    participant User
    participant Model as "Sequential Model"
    participant Layers

    User->>Model: Create model
    User->>Model: Add keras.Input(shape=(3,))
    Model->>Layers: Initialize first layer
    User->>Model: Add more layers
    Note over Model,Layers: Model knows input shape upfront
    User->>Model: Call model.summary()
    Model->>User: Display architecture with shapes
    
    classDef default stroke-width:1px;
```

Sources: [chapter07_working-with-keras.ipynb:113-114](), [chapter07_working-with-keras.ipynb:178-181](), [chapter07_working-with-keras.ipynb:191-193]()

#### Limitations

The Sequential API is great for simple models but lacks flexibility for models with:
- Multiple inputs or outputs
- Layer sharing
- Non-linear topology (e.g., residual connections, multi-branch models)

Sources: [chapter07_working-with-keras.ipynb:45-47]()

### The Functional API

The Functional API provides more flexibility than the Sequential model by treating layers as functions that can be called on tensors to produce new tensors.

#### Basic Usage

```mermaid
flowchart TD
    inputs["keras.Input(shape=(3,))"] --> features["layers.Dense(64, activation='relu')"]
    features --> outputs["layers.Dense(10, activation='softmax')"]
    inputs & outputs --> model["keras.Model(inputs, outputs)"]

    classDef default stroke-width:1px;
```

Sources: [chapter07_working-with-keras.ipynb:241-244](), [chapter07_working-with-keras.ipynb:254-256]()

#### Multi-Input, Multi-Output Models

One of the major advantages of the Functional API is the ability to create models with multiple inputs and outputs.

```mermaid
flowchart TD
    title["Input: title\n(vocabulary_size,)"]
    text_body["Input: text_body\n(vocabulary_size,)"]
    tags["Input: tags\n(num_tags,)"]

    title & text_body & tags --> concat["layers.Concatenate()"]
    concat --> features["layers.Dense(64, activation='relu')"]
    
    features --> priority["Dense(1, activation='sigmoid')\nOutput: priority"]
    features --> department["Dense(num_departments, activation='softmax')\nOutput: department"]
    
    title & text_body & tags & priority & department --> model["keras.Model(inputs=[title, text_body, tags],\noutputs=[priority, department])"]

    classDef default stroke-width:1px;
```

Sources: [chapter07_working-with-keras.ipynb:351-366]()

#### Training Multi-Input, Multi-Output Models

You can train multi-input, multi-output models by providing lists or dictionaries of inputs and targets:

```mermaid
sequenceDiagram
    participant User
    participant Model
    participant Optimizer
    participant Loss
    participant Metrics

    User->>Model: compile(optimizer, loss, metrics)
    User->>Model: fit([title_data, text_body_data, tags_data], [priority_data, department_data])
    Model->>Optimizer: Update weights
    Model->>Loss: Calculate losses
    Model->>Metrics: Update metrics
    Model->>User: Return history

    Note over User,Model: Alternative: Using dictionaries
    User->>Model: fit({"title": title_data, ...}, {"priority": priority_data, ...})

    classDef default stroke-width:1px;
```

Sources: [chapter07_working-with-keras.ipynb:394-444]()

#### Layer Connectivity and Visualization

The Functional API provides access to the connectivity information between layers, allowing for model visualization and the ability to create new models by reusing intermediate layer outputs.

```mermaid
flowchart LR
    subgraph "Model Visualization"
        model["model"] --> plot["keras.utils.plot_model(model)"]
        plot --> diagram["Visual representation\nof model architecture"]
    end

    subgraph "Layer Access"
        model2["model"] --> layers["model.layers[i]"]
        layers --> input["layer.input"]
        layers --> output["layer.output"]
    end

    subgraph "Model Extension"
        features["intermediate_layer_output"] --> new_output["new_output_layer"]
        model3["original_model"] & features & new_output --> new_model["New model with\nadditional outputs"]
    end

    classDef default stroke-width:1px;
```

Sources: [chapter07_working-with-keras.ipynb:463-464](), [chapter07_working-with-keras.ipynb:495-496](), [chapter07_working-with-keras.ipynb:504-505](), [chapter07_working-with-keras.ipynb:536-542]()

### Model Subclassing

For maximum flexibility, Keras allows you to subclass the `Model` class and implement your own forward pass logic.

#### Basic Implementation

```mermaid
classDiagram
    class keras.Model {
        +__init__()
        +call(inputs)
        +compile()
        +fit()
        +evaluate()
        +predict()
    }
    
    class CustomerTicketModel {
        -concat_layer
        -mixing_layer
        -priority_scorer
        -department_classifier
        +__init__(num_departments)
        +call(inputs)
    }
    
    keras.Model <|-- CustomerTicketModel
    
    note for CustomerTicketModel "Implements custom forward\npass logic in call() method"
```

Sources: [chapter07_working-with-keras.ipynb:590-609]()

#### Usage

When using a subclassed model, you define the layers in the `__init__` method and implement the forward pass in the `call` method:

```mermaid
sequenceDiagram
    participant User
    participant Model as "CustomerTicketModel"
    participant Layers

    User->>Model: Create model(num_departments=4)
    Note over Model: __init__ creates layers
    User->>Model: Call model(input_data)
    Model->>Model: call(input_data)
    Note over Model: Custom forward pass logic
    Model->>User: Return outputs
    
    User->>Model: compile(optimizer, loss, metrics)
    User->>Model: fit(input_data, target_data)
    Note over Model: Training uses the call method
    
    classDef default stroke-width:1px;
```

Sources: [chapter07_working-with-keras.ipynb:619-648]()

#### Limitations

While subclassed models offer maximum flexibility, they also have some drawbacks:
- The model architecture is hidden within the `call` method code
- No direct access to layer connectivity
- Cannot use functions like `model.summary()` effectively
- Cannot save/serialize the model architecture (only weights)

Sources: [chapter07_working-with-keras.ipynb:657-658]()

### Mixing and Matching Different Components

Keras allows you to mix and match these approaches, creating hybrid models that combine their strengths.

#### Functional Model with Subclassed Components

```mermaid
flowchart TD
    inputs["keras.Input(shape=(3,))"]
    features["layers.Dense(64, activation='relu')(inputs)"]
    classifier["Classifier(num_classes=10)"]
    
    inputs --> features
    features --> classifier
    inputs & classifier --> model["keras.Model(inputs, outputs)"]
    
    classDef default stroke-width:1px;
```

Sources: [chapter07_working-with-keras.ipynb:686-704]()

#### Subclassed Model with Functional Components

```mermaid
flowchart TD
    subgraph "Functional Component"
        f_inputs["keras.Input(shape=(64,))"]
        f_outputs["layers.Dense(1, activation='sigmoid')(f_inputs)"]
        f_inputs & f_outputs --> binary_classifier["keras.Model(f_inputs, f_outputs)"]
    end
    
    subgraph "Subclassed Model"
        MyModel["class MyModel(keras.Model)"]
        dense["self.dense = layers.Dense(64, activation='relu')"]
        classifier["self.classifier = binary_classifier"]
        
        MyModel --> dense
        MyModel --> classifier
    end
    
    classDef default stroke-width:1px;
```

Sources: [chapter07_working-with-keras.ipynb:724-739]()

### Choosing the Right Approach

| Approach | Flexibility | Ease of Use | Visualization | Use Cases |
|----------|-------------|-------------|--------------|-----------|
| Sequential | Low | High | Good | Simple linear stacks of layers |
| Functional | Medium | Medium | Good | Complex models with multiple inputs/outputs, layer sharing |
| Subclassing | High | Low | Limited | Custom forward passes, dynamic architectures, research |

Sources: [chapter07_working-with-keras.ipynb:749-750]()

## Using Built-in Training and Evaluation Loops

Keras provides a high-level API for training, evaluating, and making predictions with models.

### Standard Workflow

```mermaid
flowchart LR
    compile["model.compile()\nConfigure optimizer,\nloss, and metrics"] --> fit["model.fit()\nTrain the model"]
    fit --> evaluate["model.evaluate()\nEvaluate performance"]
    evaluate --> predict["model.predict()\nMake predictions"]
    
    classDef default stroke-width:1px;
```

Sources: [chapter07_working-with-keras.ipynb:766-767](), [chapter07_working-with-keras.ipynb:794-802]()

### Writing Custom Metrics

For specialized evaluation needs, you can define custom metrics by subclassing the `keras.metrics.Metric` class:

```mermaid
classDiagram
    class Metric {
        +__init__()
        +update_state()
        +result()
        +reset_state()
    }
    
    class RootMeanSquaredError {
        -mse_sum
        -total_samples
        +__init__(name="rmse")
        +update_state(y_true, y_pred)
        +result()
        +reset_state()
    }
    
    Metric <|-- RootMeanSquaredError
```

Sources: [chapter07_working-with-keras.ipynb:820-821](), [chapter07_working-with-keras.ipynb:832-853]()

### Using Callbacks

Callbacks provide a way to execute code at various stages of the training process, such as at the beginning/end of an epoch or during model saving.

```mermaid
flowchart TD
    subgraph "Available Callbacks"
        early_stopping["EarlyStopping\nStop training when a metric\nhas stopped improving"]
        model_checkpoint["ModelCheckpoint\nSave the model at certain intervals"]
        tensorboard["TensorBoard\nVisualize metrics during training"]
        custom["Custom Callbacks\nImplement specific behaviors"]
    end
    
    subgraph "Training Process"
        begin_training["on_train_begin"]
        begin_epoch["on_epoch_begin"]
        begin_batch["on_batch_begin"]
        end_batch["on_batch_end"]
        end_epoch["on_epoch_end"]
        end_training["on_train_end"]
    end
    
    begin_training --> begin_epoch
    begin_epoch --> begin_batch
    begin_batch --> end_batch
    end_batch --> begin_batch
    end_batch --> end_epoch
    end_epoch --> begin_epoch
    end_epoch --> end_training
    
    classDef default stroke-width:1px;
```

Sources: [chapter07_working-with-keras.ipynb:879-881](), [chapter07_working-with-keras.ipynb:908-927](), [chapter07_working-with-keras.ipynb:968-984]()

#### Model Checkpointing and Early Stopping

```mermaid
sequenceDiagram
    participant Model
    participant EarlyStopping
    participant ModelCheckpoint

    loop Each Epoch
        Model->>Model: Train for one epoch
        Model->>EarlyStopping: Check if validation metric improved
        alt Validation metric stopped improving
            EarlyStopping->>Model: Stop training (patience exceeded)
        end
        Model->>ModelCheckpoint: Check if model should be saved
        alt Better validation loss
            ModelCheckpoint->>Model: Save model weights
        end
    end
    
    classDef default stroke-width:1px;
```

Sources: [chapter07_working-with-keras.ipynb:908-927](), [chapter07_working-with-keras.ipynb:937-938]()

#### Creating Custom Callbacks

You can create custom callbacks by subclassing the `keras.callbacks.Callback` class and implementing methods for the events you want to handle:

```mermaid
classDiagram
    class Callback {
        +on_train_begin()
        +on_train_end()
        +on_epoch_begin()
        +on_epoch_end()
        +on_batch_begin()
        +on_batch_end()
    }
    
    class LossHistory {
        -per_batch_losses
        +on_train_begin()
        +on_batch_end()
        +on_epoch_end()
    }
    
    Callback <|-- LossHistory
```

Sources: [chapter07_working-with-keras.ipynb:968-984](), [chapter07_working-with-keras.ipynb:994-1001]()

### Monitoring with TensorBoard

TensorBoard provides a suite of visualization tools to help understand, debug, and optimize your model:

```mermaid
flowchart LR
    subgraph "Model Training"
        model["model.fit()"] --> tensorboard["TensorBoard callback"]
        tensorboard --> logs["Log directory"]
    end
    
    subgraph "TensorBoard Interface"
        logs --> scalars["Scalar metrics\n(loss, accuracy)"]
        logs --> graphs["Model graph"]
        logs --> histograms["Weight distributions"]
        logs --> profiles["Performance profiling"]
    end
    
    classDef default stroke-width:1px;
```

Sources: [chapter07_working-with-keras.ipynb:1011-1012](), [chapter07_working-with-keras.ipynb:1026-1032](), [chapter07_working-with-keras.ipynb:1043-1044]()

## Writing Custom Training and Evaluation Loops

For more control over the training process, you can implement custom training and evaluation loops.

### Low-Level Usage of Metrics

Metrics in Keras can be used in a standalone way:

```mermaid
flowchart TD
    create["Create metric instance\nmetric = keras.metrics.SparseCategoricalAccuracy()"] --> update["Update state with batches\nmetric.update_state(targets, predictions)"]
    update --> result["Get current result\nmetric.result()"]
    result --> reset["Reset metric state\nmetric.reset_state()"]
    
    classDef default stroke-width:1px;
```

Sources: [chapter07_working-with-keras.ipynb:1072-1073](), [chapter07_working-with-keras.ipynb:1082-1088](), [chapter07_working-with-keras.ipynb:1098-1103]()

### Complete Training Loop Example

A complete custom training loop typically involves:

```mermaid
flowchart TD
    setup["Setup model, optimizer, loss, metrics"] --> train_step["Define train_step function"]
    train_step --> reset["Define reset_metrics function"]
    reset --> loop["Implement training loop"]
    loop --> eval["Implement evaluation loop"]
    
    classDef default stroke-width:1px;
```

Sources: [chapter07_working-with-keras.ipynb:1120-1121](), [chapter07_working-with-keras.ipynb:1131-1152](), [chapter07_working-with-keras.ipynb:1172-1176](), [chapter07_working-with-keras.ipynb:1195-1205](), [chapter07_working-with-keras.ipynb:1224-1245]()

#### Training Step Function

The training step function performs the forward pass, calculates the loss, computes gradients, and updates the model weights:

```mermaid
sequenceDiagram
    participant Model
    participant GradientTape as "tf.GradientTape"
    participant Optimizer
    participant Metrics

    note over Model,Metrics: train_step function
    activate GradientTape
    GradientTape->>Model: Forward pass (training=True)
    Model->>GradientTape: Record predictions
    GradientTape->>GradientTape: Calculate loss
    GradientTape->>GradientTape: Compute gradients
    deactivate GradientTape
    GradientTape->>Optimizer: Apply gradients to model weights
    Model->>Metrics: Update metrics
    Metrics->>Model: Return updated metrics values
    
    classDef default stroke-width:1px;
```

Sources: [chapter07_working-with-keras.ipynb:1138-1152]()

### Using tf.function for Performance

Adding the `@tf.function` decorator to your training and evaluation step functions can significantly improve performance by creating a graph-based execution:

```mermaid
flowchart TD
    function["@tf.function\ndef train_step(...)"] --> compilation["TensorFlow compiles function to graph"]
    compilation --> execution["Faster execution\nOptimized operations"]
    
    classDef default stroke-width:1px;
```

Sources: [chapter07_working-with-keras.ipynb:1262-1263](), [chapter07_working-with-keras.ipynb:1273-1294]()

### Custom Training with Built-in fit()

You can customize the training process while still using the built-in `fit()` method by subclassing `keras.Model` and overriding the `train_step` method:

```mermaid
classDiagram
    class Model {
        +compile()
        +fit()
        +evaluate()
        +predict()
        +train_step()
    }
    
    class CustomModel {
        +train_step(data)
        +metrics
    }
    
    Model <|-- CustomModel
    
    note for CustomModel "Override train_step to customize\nhow each batch is processed"
```

Sources: [chapter07_working-with-keras.ipynb:1313-1314](), [chapter07_working-with-keras.ipynb:1326-1341](), [chapter07_working-with-keras.ipynb:1351-1359]()

This approach allows you to customize the training logic while still leveraging Keras features like callbacks, data handling, and progress reporting.

## Summary of Model Building Approaches

```mermaid
flowchart LR
    start["Choose Model Building Approach"] --> use_case{"Consider Use Case"}
    
    use_case -->|"Simple stack\nof layers"| sequential["Sequential API"]
    use_case -->|"Complex architecture with\nmultiple inputs/outputs"| functional["Functional API"]
    use_case -->|"Need complete control\nover forward pass"| subclass["Model Subclassing"]
    
    sequential --> standard["Standard Training Loop\ncompile() + fit()"]
    functional --> standard
    subclass --> decision{"Need custom training?"}
    
    decision -->|"No"| standard
    decision -->|"Yes"| custom["Custom Training Loop\nor Override train_step()"]
    
    classDef default stroke-width:1px;
```

Sources: [chapter07_working-with-keras.ipynb:1407-1408]()

---

# Page: Custom Training Loops

# Custom Training Loops

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter03_introduction-to-keras-and-tf.ipynb](chapter03_introduction-to-keras-and-tf.ipynb)
- [chapter07_working-with-keras.ipynb](chapter07_working-with-keras.ipynb)

</details>



## Purpose and Scope

This page documents the implementation and usage of custom training loops in TensorFlow/Keras, which provide granular control over the training process. Unlike the standard `.fit()` method in Keras, custom training loops allow you to explicitly define how gradients are computed, weights are updated, and metrics are tracked during model training. This approach is particularly useful for advanced research, complex training regimens, or custom learning algorithms.

For standard model training using the built-in APIs, see [Working with Keras Models](#2.1).

## Custom Training Loop Architecture

```mermaid
flowchart TB
    subgraph "Custom Training Loop Components"
        gradTape["tf.GradientTape"]
        forward["Model Forward Pass"]
        loss["Loss Computation"]
        gradients["Gradient Calculation"]
        optimizer["Optimizer Update"]
        metrics["Metrics Tracking"]
    end

    data["Input Data"] --> forward
    forward --> loss
    gradTape --> |"Records operations"| forward
    gradTape --> |"Records operations"| loss
    loss --> gradients
    gradTape --> |"tape.gradient()"| gradients
    gradients --> optimizer
    forward --> metrics
    
    subgraph "Control Flow"
        batchLoop["Batch Loop"]
        epochLoop["Epoch Loop"]
        metricReset["Metrics Reset"]
    end

    epochLoop --> batchLoop
    epochLoop --> metricReset
    batchLoop --> data
```

Sources: [chapter07_working-with-keras.ipynb:1124-1153](), [chapter07_working-with-keras.ipynb:1198-1204]()

## Core Components

### GradientTape

At the heart of a custom training loop is `tf.GradientTape`, which records operations for automatic differentiation. The tape "watches" variables during the forward pass and loss calculation, then computes gradients.

```mermaid
flowchart LR
    subgraph "GradientTape Workflow"
        watch["tape.watch(variables)"]
        recordOps["Record Operations"]
        calcGrads["Calculate Gradients"]
    end
    
    watch --> recordOps
    recordOps --> calcGrads
    
    subgraph "In Custom Training"
        tapeContext["with tf.GradientTape() as tape"]
        forwardPass["predictions = model(inputs)"]
        lossCalc["loss = loss_fn(targets, predictions)"]
        gradCalc["gradients = tape.gradient(loss, model.trainable_weights)"]
    end
    
    tapeContext --> forwardPass
    forwardPass --> lossCalc
    lossCalc --> gradCalc
```

Sources: [chapter07_working-with-keras.ipynb:1138-1143](), [chapter03_introduction-to-keras-and-tf.ipynb:349-354]()

### Metrics Tracking

Custom training loops require manual management of metrics. Keras provides low-level metric APIs that can be used directly.

| Metric Type | Purpose | Usage in Custom Loop |
|-------------|---------|---------------------|
| Accuracy Metrics | Measure prediction correctness | `metric.update_state(targets, predictions)` |
| Loss Metrics | Track loss values | `loss_tracker.update_state(loss)` |
| Custom Metrics | Application-specific measurements | Implement custom calculations |

Sources: [chapter07_working-with-keras.ipynb:1146-1151](), [chapter07_working-with-keras.ipynb:1172-1175]()

## Implementing Custom Training Loops

### Basic Training Step Function

The training step is the core of a custom training loop, implementing a single update iteration:

1. Record operations with `GradientTape`
2. Compute predictions and loss
3. Calculate gradients
4. Apply gradients using optimizer
5. Update metrics
6. Return logs of metrics

Sources: [chapter07_working-with-keras.ipynb:1138-1152]()

### Complete Training Loop

A complete training loop consists of:

1. Preparing the dataset (typically as a `tf.data.Dataset`)
2. Defining the optimizer, loss function, and metrics
3. Creating the training step function
4. Implementing the epoch loop
5. Handling metrics reset between epochs
6. Optional validation loop

```mermaid
flowchart TD
    subgraph "Custom Training Loop Implementation"
        defineModel["Define Model"]
        defineLoss["Define Loss Function"]
        defineOptimizer["Define Optimizer"]
        defineMetrics["Define Metrics"]
        prepareData["Prepare Dataset"]
        
        epochLoop["for epoch in range(epochs)"]
        resetMetrics["Reset Metrics"]
        batchLoop["for inputs, targets in dataset"]
        trainStep["Execute Training Step"]
        logMetrics["Log Metrics"]
        
        validateModel["Validate Model"]
    end
    
    defineModel --> defineLoss
    defineLoss --> defineOptimizer
    defineOptimizer --> defineMetrics
    defineMetrics --> prepareData
    prepareData --> epochLoop
    
    epochLoop --> resetMetrics
    resetMetrics --> batchLoop
    batchLoop --> trainStep
    trainStep --> batchLoop
    batchLoop --> logMetrics
    logMetrics --> epochLoop
    
    epochLoop --> validateModel
```

Sources: [chapter07_working-with-keras.ipynb:1195-1204](), [chapter07_working-with-keras.ipynb:1237-1244]()

## Evaluation Loop

Evaluation follows a similar pattern to training but without gradient calculation or weight updates:

```python
def test_step(inputs, targets):
    predictions = model(inputs, training=False)
    loss = loss_fn(targets, predictions)
    
    logs = {}
    for metric in metrics:
        metric.update_state(targets, predictions)
        logs["val_" + metric.name] = metric.result()
    
    loss_tracking_metric.update_state(loss)
    logs["val_loss"] = loss_tracking_metric.result()
    return logs
```

Sources: [chapter07_working-with-keras.ipynb:1224-1235]()

## Optimizing Custom Training Loops

### Using tf.function for Performance

Adding the `@tf.function` decorator to training and evaluation steps can significantly improve performance by converting Python code to optimized TensorFlow graph operations:

```python
@tf.function
def train_step(inputs, targets):
    # Implementation
```

This can lead to significant speedups for large models or datasets.

Sources: [chapter07_working-with-keras.ipynb:1273-1285]()

## Integration with Keras APIs

### Subclassing Model with Custom train_step

Keras allows integrating custom training behavior with the standard `fit()` API by overriding the `train_step` method in a custom model:

```mermaid
flowchart LR
    subgraph "CustomModel Class"
        trainStep["train_step(data)"]
        modelFit["model.fit()"]
        metricsProperty["metrics property"]
    end
    
    trainStep --> |"Defines custom training behavior"| modelFit
    metricsProperty --> |"Exposes metrics to fit()"| modelFit
    
    subgraph "Implementation Components"
        tapeFn["GradientTape recording"]
        lossCalc["Loss calculation"]
        gradCalc["Gradient computation"]
        optStep["Optimizer step"]
        metricUpdate["Metric updates"]
    end
    
    trainStep --> tapeFn
    tapeFn --> lossCalc
    lossCalc --> gradCalc
    gradCalc --> optStep
    optStep --> metricUpdate
```

This approach combines the flexibility of custom training with the convenience of Keras callbacks, history tracking, and other built-in features.

Sources: [chapter07_working-with-keras.ipynb:1326-1340](), [chapter07_working-with-keras.ipynb:1369-1378]()

## Comparison with Standard Training

| Feature | Standard `.fit()` | Custom Training Loop |
|---------|-------------------|---------------------|
| Implementation Complexity | Low (high-level API) | Higher (explicit implementation) |
| Flexibility | Limited to built-in options | Full control over training process |
| Performance Optimization | Automatic | Manual (requires `@tf.function`) |
| Callback Support | Built-in | Must be manually implemented |
| Distributed Training | Simplified API | Requires manual implementation |
| Use Case | Standard model training | Research, custom algorithms, debugging |

Sources: [chapter07_working-with-keras.ipynb:757-766](), [chapter07_working-with-keras.ipynb:1124-1153]()

## Custom Training Loop vs CustomModel.train_step()

```mermaid
flowchart TB
    subgraph "Approach 1: Fully Custom Training Loop"
        customLoop["Manual Training Loop"]
        explicitGradTape["Explicit GradientTape"]
        manualMetrics["Manual Metrics Tracking"]
        noCallbacks["No Built-in Callbacks"]
    end
    
    subgraph "Approach 2: CustomModel with train_step"
        customModel["Subclass keras.Model"]
        overrideTrainStep["Override train_step()"]
        useCompiled["Use compiled_loss/metrics"]
        useFit["Call model.fit()"]
        getCallbacks["Get Callbacks Support"]
    end
    
    customLoop --> explicitGradTape
    explicitGradTape --> manualMetrics
    manualMetrics --> noCallbacks
    
    customModel --> overrideTrainStep
    overrideTrainStep --> useCompiled
    useCompiled --> useFit
    useFit --> getCallbacks
```

Sources: [chapter07_working-with-keras.ipynb:1326-1340](), [chapter07_working-with-keras.ipynb:1369-1378]()

## When to Use Custom Training Loops

Custom training loops are particularly useful when:

1. Implementing non-standard training algorithms
2. Applying different optimizers to different parts of a model
3. Using complex loss functions or regularization techniques
4. Debugging the training process step by step
5. Implementing custom learning rate schedules
6. Performing gradient clipping or other gradient manipulations
7. Needing fine-grained control over when and how variables are updated

Sources: [chapter07_working-with-keras.ipynb:1053-1112]()

---

# Page: Neural Network Fundamentals

# Neural Network Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter02_mathematical-building-blocks.ipynb](chapter02_mathematical-building-blocks.ipynb)
- [chapter04_getting-started-with-neural-networks.ipynb](chapter04_getting-started-with-neural-networks.ipynb)

</details>



This page documents the core mathematical and computational building blocks of neural networks in the Deep Learning with Python repository. We focus on explaining tensors, operations on tensors, gradient-based optimization, and how these elements combine to form functional neural networks. For specific model architectures and training techniques, see [Working with Keras Models](#2.1) and [Custom Training Loops](#2.2).

## Core Concepts Overview

Neural networks are computational systems built from simple processing units arranged in layers. They process data represented as tensors, transform these tensors through mathematical operations, and learn by adjusting their internal parameters using gradient-based optimization.

```mermaid
flowchart LR
    subgraph "Neural Network Fundamentals"
        direction TB
        A["Tensors"] --> B["Operations"]
        B --> C["Gradient-Based Optimization"]
        C --> D["Neural Network Layers"]
        D --> E["Training Process"]
    end
```

Sources: [chapter02_mathematical-building-blocks.ipynb:18-20]()

## Tensors: The Foundation of Neural Networks

Tensors are the primary data structure used in neural networks. They are multi-dimensional arrays that generalize scalars, vectors, and matrices to higher dimensions.

### Tensor Hierarchy by Rank

```mermaid
flowchart TD
    subgraph "Tensor Ranks"
        direction TB
        scalar["Scalar (Rank 0)"] --> vector["Vector (Rank 1)"]
        vector --> matrix["Matrix (Rank 2)"]
        matrix --> tensor3["Tensor (Rank 3+)"]
    end
```

Sources: [chapter02_mathematical-building-blocks.ipynb:289-407]()

### Types of Tensors by Rank

| Tensor Type | Rank | Shape Example | NumPy Creation | Description |
|-------------|------|---------------|----------------|-------------|
| Scalar      | 0    | `()` | `np.array(12)` | Single value, zero dimensions |
| Vector      | 1    | `(5,)` | `np.array([12, 3, 6, 14, 7])` | 1D array of values |
| Matrix      | 2    | `(3, 5)` | `np.array([[5, 78, 2, 34, 0], [6, 79, 3, 35, 1], [7, 80, 4, 36, 2]])` | 2D array of values |
| Tensor      | 3+   | `(3, 3, 5)` | (Multi-dimensional array) | Higher-dimensional array |

Sources: [chapter02_mathematical-building-blocks.ipynb:302-407]()

### Key Tensor Attributes

```python
# Example of tensor attributes (using MNIST dataset images)
train_images.ndim     # Number of dimensions (rank)
train_images.shape    # Shape of tensor (dimensions)
train_images.dtype    # Data type of tensor elements
```

Sources: [chapter02_mathematical-building-blocks.ipynb:415-461]()

### Tensor Manipulation

Tensors can be manipulated through operations such as slicing, reshaping, and indexing:

```python
# Slicing examples
my_slice = train_images[10:100]                # First axis slice
my_slice = train_images[10:100, :, :]          # Equivalent explicit
my_slice = train_images[:, 14:, 14:]           # Right and bottom portions
my_slice = train_images[:, 7:-7, 7:-7]         # Center portion (excluding 7 pixels from edges)

# Reshaping
x = np.array([[0., 1.], [2., 3.], [4., 5.]])   # 3×2 matrix
x = x.reshape((6, 1))                          # Reshape to 6×1 vector
```

Sources: [chapter02_mathematical-building-blocks.ipynb:503-542](), [chapter02_mathematical-building-blocks.ipynb:918-956]()

### Data Batching

Neural networks typically process data in batches for computational efficiency:

```python
batch = train_images[:128]                     # First batch of 128 samples
batch = train_images[128:256]                  # Second batch
batch = train_images[128 * n:128 * (n + 1)]    # Nth batch
```

Sources: [chapter02_mathematical-building-blocks.ipynb:570-605]()

## Tensor Operations in Neural Networks

Neural networks transform input tensors through various operations. Here are the fundamental operations:

### Element-wise Operations

```mermaid
flowchart LR
    subgraph "Element-wise Operations"
        direction LR
        A["Input Tensor"] --> B["Operation (e.g., ReLU)"]
        B --> C["Output Tensor"]
        note["Applied to each element independently"]
    end
```

Element-wise operations apply a function to each element of a tensor independently:

```python
# ReLU function implemented naively
def naive_relu(x):
    assert len(x.shape) == 2
    x = x.copy()
    for i in range(x.shape[0]):
        for j in range(x.shape[1]):
            x[i, j] = max(x[i, j], 0)
    return x

# Efficient NumPy implementation
z = np.maximum(x, 0)
```

Sources: [chapter02_mathematical-building-blocks.ipynb:667-738]()

### Broadcasting

Broadcasting allows operations between tensors of different shapes by virtually expanding the smaller tensor:

```mermaid
flowchart LR
    subgraph "Broadcasting Example"
        direction TB
        A["Matrix (32×10)"] --> C["Addition"]
        B["Vector (10,)"] --> B1["Broadcast to (32×10)"]
        B1 --> C
        C --> D["Result (32×10)"]
    end
```

Sources: [chapter02_mathematical-building-blocks.ipynb:746-816]()

### Tensor Product (Dot Product)

The dot product is a crucial operation in neural networks, particularly for the weighted sum computation in dense layers:

```python
# Vector dot product (naive implementation)
def naive_vector_dot(x, y):
    assert len(x.shape) == 1
    assert len(y.shape) == 1
    assert x.shape[0] == y.shape[0]
    z = 0.
    for i in range(x.shape[0]):
        z += x[i] * y[i]
    return z

# Matrix-vector dot product
def naive_matrix_vector_dot(x, y):
    assert len(x.shape) == 2
    assert len(y.shape) == 1
    assert x.shape[1] == y.shape[0]
    z = np.zeros(x.shape[0])
    for i in range(x.shape[0]):
        for j in range(x.shape[1]):
            z[i] += x[i, j] * y[j]
    return z

# Matrix-matrix dot product
def naive_matrix_dot(x, y):
    assert len(x.shape) == 2
    assert len(y.shape) == 2
    assert x.shape[1] == y.shape[0]
    z = np.zeros((x.shape[0], y.shape[1]))
    for i in range(x.shape[0]):
        for j in range(y.shape[1]):
            row_x = x[i, :]
            column_y = y[:, j]
            z[i, j] = naive_vector_dot(row_x, column_y)
    return z
```

Sources: [chapter02_mathematical-building-blocks.ipynb:823-910]()

## Gradient-Based Optimization

Neural networks learn by adjusting weights through gradient-based optimization.

### The Learning Process

```mermaid
flowchart TB
    subgraph "Gradient-Based Learning"
        direction TB
        A["Input Data"] --> B["Forward Pass"]
        B --> C["Compute Loss"]
        C --> D["Backward Pass (Gradients)"]
        D --> E["Update Weights"]
        E --> B
    end
```

Sources: [chapter02_mathematical-building-blocks.ipynb:995-1004]()

### Derivatives and Gradients

The gradient is a vector of partial derivatives that indicates the direction of steepest increase of a function. In neural networks, we use the negative gradient to find the direction of steepest decrease of the loss function.

### Computing Gradients with TensorFlow

TensorFlow provides the GradientTape API for automatic differentiation:

```python
# Simple gradient computation
import tensorflow as tf
x = tf.Variable(0.)
with tf.GradientTape() as tape:
    y = 2 * x + 3
grad_of_y_wrt_x = tape.gradient(y, x)  # Result: 2.0

# Computing gradients for a neural network layer
W = tf.Variable(tf.random.uniform((2, 2)))
b = tf.Variable(tf.zeros((2,)))
x = tf.random.uniform((2, 2))
with tf.GradientTape() as tape:
    y = tf.matmul(x, W) + b
grad_of_y_wrt_W_and_b = tape.gradient(y, [W, b])
```

Sources: [chapter02_mathematical-building-blocks.ipynb:1049-1104]()

### Backpropagation Algorithm

Backpropagation applies the chain rule of calculus to efficiently compute gradients through the network:

```mermaid
flowchart LR
    subgraph "Backpropagation"
        direction LR
        A["Input"] --> B["Layer 1"]
        B --> C["Layer 2"]
        C --> D["Output/Loss"]
        
        D -- "∂Loss/∂Output" --> C
        C -- "∂Loss/∂Layer2" --> B
        B -- "∂Loss/∂Layer1" --> A
    end
```

Sources: [chapter02_mathematical-building-blocks.ipynb:1022-1048]()

## Neural Network Components

### Anatomy of a Neural Network Layer

```mermaid
flowchart LR
    subgraph "Dense Layer"
        direction LR
        A["Input (x)"] --> B["Matrix Multiply (W·x)"]
        B --> C["Add Bias (W·x + b)"]
        C --> D["Activation Function (σ)"]
        D --> E["Output"]
        
        W["Weights (W)"] --> B
        bias["Bias (b)"] --> C
    end
```

Sources: [chapter02_mathematical-building-blocks.ipynb:1112-1142](), [chapter02_mathematical-building-blocks.ipynb:1186-1214]()

### Implementing Neural Network Layers

The repository shows a simple implementation of a dense layer:

```python
class NaiveDense:
    def __init__(self, input_size, output_size, activation):
        self.activation = activation
        
        # Initialize weights and biases
        w_shape = (input_size, output_size)
        w_initial_value = tf.random.uniform(w_shape, minval=0, maxval=1e-1)
        self.W = tf.Variable(w_initial_value)
        
        b_shape = (output_size,)
        b_initial_value = tf.zeros(b_shape)
        self.b = tf.Variable(b_initial_value)
        
    def __call__(self, inputs):
        # Forward pass: multiply inputs by weights, add bias, apply activation
        return self.activation(tf.matmul(inputs, self.W) + self.b)
        
    @property
    def weights(self):
        return [self.W, self.b]
```

Sources: [chapter02_mathematical-building-blocks.ipynb:1186-1214]()

### Sequential Model Architecture

Neural networks commonly stack multiple layers in sequence:

```python
model = NaiveSequential([
    NaiveDense(input_size=28 * 28, output_size=512, activation=tf.nn.relu),
    NaiveDense(input_size=512, output_size=10, activation=tf.nn.softmax)
])
```

Sources: [chapter02_mathematical-building-blocks.ipynb:1223-1264]()

## Training Neural Networks

### The Training Loop

A complete training process involves:

```mermaid
flowchart TD
    subgraph "Neural Network Training"
        direction TB
        A["Prepare Data"] --> B["Initialize Model"]
        B --> C["For Each Epoch"]
        C --> D["For Each Batch"]
        D --> E["Forward Pass"]
        E --> F["Compute Loss"]
        F --> G["Compute Gradients"]
        G --> H["Update Weights"]
        H --> I{"More Batches?"}
        I -- "Yes" --> D
        I -- "No" --> J{"More Epochs?"}
        J -- "Yes" --> C
        J -- "No" --> K["Evaluate Model"]
    end
```

Sources: [chapter02_mathematical-building-blocks.ipynb:1316-1387]()

### Implementing a Training Step

```python
def one_training_step(model, images_batch, labels_batch):
    with tf.GradientTape() as tape:
        predictions = model(images_batch)
        per_sample_losses = tf.keras.losses.sparse_categorical_crossentropy(
            labels_batch, predictions)
        average_loss = tf.reduce_mean(per_sample_losses)
    gradients = tape.gradient(average_loss, model.weights)
    update_weights(gradients, model.weights)
    return average_loss

def update_weights(gradients, weights):
    optimizer = optimizers.SGD(learning_rate=1e-3)
    optimizer.apply_gradients(zip(gradients, weights))
```

Sources: [chapter02_mathematical-building-blocks.ipynb:1308-1358]()

### Complete Training Implementation

The complete training implementation includes:

1. Creating batches from the training data
2. Executing training steps for each batch
3. Repeating the process for multiple epochs
4. Evaluating the model on test data

```python
def fit(model, images, labels, epochs, batch_size=128):
    for epoch_counter in range(epochs):
        print(f"Epoch {epoch_counter}")
        batch_generator = BatchGenerator(images, labels)
        for batch_counter in range(batch_generator.num_batches):
            images_batch, labels_batch = batch_generator.next()
            loss = one_training_step(model, images_batch, labels_batch)
            if batch_counter % 100 == 0:
                print(f"loss at batch {batch_counter}: {loss:.2f}")
```

Sources: [chapter02_mathematical-building-blocks.ipynb:1376-1386]()

## From Theory to Practice: A Complete Example

The repository demonstrates a complete neural network implementation using the MNIST dataset:

```mermaid
flowchart TB
    subgraph "MNIST Classification Example"
        direction TB
        A["Load MNIST Data"] --> B["Preprocess Images"]
        B --> C["Create Model"]
        C --> D["Compile Model"]
        D --> E["Train Model"]
        E --> F["Evaluate Model"]
        F --> G["Make Predictions"]
    end
```

Sources: [chapter02_mathematical-building-blocks.ipynb:31-39](), [chapter02_mathematical-building-blocks.ipynb:159-164](), [chapter02_mathematical-building-blocks.ipynb:130-140](), [chapter02_mathematical-building-blocks.ipynb:197-205]()

### Data Preparation

```python
# Load the MNIST dataset
from tensorflow.keras.datasets import mnist
(train_images, train_labels), (test_images, test_labels) = mnist.load_data()

# Reshape and normalize images
train_images = train_images.reshape((60000, 28 * 28))
train_images = train_images.astype("float32") / 255
test_images = test_images.reshape((10000, 28 * 28))
test_images = test_images.astype("float32") / 255
```

Sources: [chapter02_mathematical-building-blocks.ipynb:47-49](), [chapter02_mathematical-building-blocks.ipynb:180-185]()

### Creating and Training the Model

```python
# Define the model
from tensorflow import keras
from tensorflow.keras import layers
model = keras.Sequential([
    layers.Dense(512, activation="relu"),
    layers.Dense(10, activation="softmax")
])

# Compile the model
model.compile(optimizer="rmsprop",
              loss="sparse_categorical_crossentropy",
              metrics=["accuracy"])

# Train the model
model.fit(train_images, train_labels, epochs=5, batch_size=128)
```

Sources: [chapter02_mathematical-building-blocks.ipynb:133-140](), [chapter02_mathematical-building-blocks.ipynb:158-161](), [chapter02_mathematical-building-blocks.ipynb:204-205]()

## Summary

Neural Network Fundamentals form the mathematical and computational basis for building and training deep learning models. The key components include:

1. **Tensors** - Multi-dimensional arrays that represent data
2. **Tensor Operations** - Mathematical operations that transform data
3. **Gradient-Based Optimization** - Learning mechanism that adjusts model parameters
4. **Neural Network Layers** - Building blocks that implement transformations
5. **Training Process** - Procedure for optimizing the model

Understanding these fundamentals provides the foundation for working with more complex architectures and techniques covered in [Working with Keras Models](#2.1) and [Custom Training Loops](#2.2).

---

# Page: Computer Vision with Deep Learning

# Computer Vision with Deep Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter08_intro-to-dl-for-computer-vision.ipynb](chapter08_intro-to-dl-for-computer-vision.ipynb)
- [chapter09_part01_image-segmentation.ipynb](chapter09_part01_image-segmentation.ipynb)
- [chapter09_part02_modern-convnet-architecture-patterns.ipynb](chapter09_part02_modern-convnet-architecture-patterns.ipynb)

</details>



This document provides a comprehensive overview of the computer vision capabilities within the deep-learning-with-python-notebooks repository. It covers fundamental concepts like convolutional neural networks (CNNs), as well as implementation techniques for image classification, segmentation, and advanced architectural patterns. 

For detailed information about specific topics, see the following related pages:
- For CNN fundamentals, see [Convolutional Neural Networks](#3.1)
- For advanced architectures like ResNet and Xception, see [Modern CNN Architectures](#3.2)
- For pixel-level predictions, see [Image Segmentation](#3.3)
- For understanding model interpretability, see [Interpreting CNN Outputs](#3.4)

## Computer Vision System Architecture

The computer vision components in this repository are organized into a layered architecture that builds from basic concepts to advanced applications.

### Diagram: Computer Vision System Architecture

```mermaid
flowchart TD
  subgraph "Core Computer Vision Components"
    convop["Convolution Operations"]
    pooling["Pooling Layers"]
    activation["Activation Functions"]
    basic_cnn["Basic CNN Implementation"]
  end

  subgraph "Image Processing Pipeline"
    img_load["Image Loading"]
    img_prep["Image Preprocessing"]
    img_aug["Data Augmentation"]
    dataset_api["tf.data.Dataset API"]
  end

  subgraph "Model Architectures"
    basic["Basic CNN"]
    residual["Residual Networks"]
    xception["Xception/Depthwise Networks"]
    pretrained["Pretrained Models (VGG16)"]
  end

  subgraph "Advanced Techniques"
    feat_extract["Feature Extraction"]
    fine_tune["Fine-tuning"]
    segment["Image Segmentation"]
  end

  convop --> basic_cnn
  pooling --> basic_cnn
  activation --> basic_cnn
  
  img_load --> img_prep
  img_prep --> img_aug
  img_aug --> dataset_api
  
  basic_cnn --> basic
  basic --> residual
  residual --> xception
  
  dataset_api --> feat_extract
  pretrained --> feat_extract
  pretrained --> fine_tune
  
  xception --> segment
  
  classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:27-166](), [chapter09_part01_image-segmentation.ipynb:36-251](), [chapter09_part02_modern-convnet-architecture-patterns.ipynb:36-144]()

## Convolutional Neural Networks Fundamentals

Convolutional Neural Networks (CNNs) form the foundation of modern computer vision with deep learning. The repository implements CNNs using TensorFlow and Keras, with examples ranging from basic to advanced architectures.

### Diagram: CNN Building Blocks

```mermaid
flowchart LR
  input["Input (28x28x1)"] --> conv1["Conv2D(32, 3x3)"]
  conv1 --> mp1["MaxPooling2D(2x2)"]
  mp1 --> conv2["Conv2D(64, 3x3)"]
  conv2 --> mp2["MaxPooling2D(2x2)"]
  mp2 --> conv3["Conv2D(128, 3x3)"]
  conv3 --> flat["Flatten()"]
  flat --> out["Dense(10, softmax)"]

  style input fill:#f9f9f9,stroke:#333
  style conv1 fill:#f9f9f9,stroke:#333
  style mp1 fill:#f9f9f9,stroke:#333
  style conv2 fill:#f9f9f9,stroke:#333
  style mp2 fill:#f9f9f9,stroke:#333
  style conv3 fill:#f9f9f9,stroke:#333
  style flat fill:#f9f9f9,stroke:#333
  style out fill:#f9f9f9,stroke:#333
```

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:47-57]()

### The Convolution Operation

The convolution operation is the core component of CNNs that performs feature extraction by applying filters (kernels) to input images. The repository implements convolution using Keras' `Conv2D` layer.

Key parameters for convolution:
- **filters**: Number of output filters (feature maps)
- **kernel_size**: Size of the convolution window
- **strides**: Step size of the convolution window
- **padding**: "valid" (no padding) or "same" (output has same dimensions)
- **activation**: Activation function applied to the convolution output

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:137-157]()

### The Max-Pooling Operation

Max-pooling reduces the spatial dimensions of feature maps while retaining the most important information. This helps with:
- Reducing computation
- Controlling overfitting
- Creating translation invariance

The repository implements max-pooling using the `MaxPooling2D` layer, typically with a pool size of 2×2 and stride of 2.

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:164-202]()

## Computer Vision Model Implementations

The repository contains implementations of several types of CNN architectures for different vision tasks.

| Model Type | Purpose | Key Components | Implementation Example |
|------------|---------|----------------|------------------------|
| Basic CNN | Classification | Conv2D + MaxPooling2D layers | [chapter08_intro-to-dl-for-computer-vision.ipynb:47-57]() |
| CNN with Data Augmentation | Small Dataset Classification | Data augmentation + Dropout | [chapter08_intro-to-dl-for-computer-vision.ipynb:692-706]() |
| Feature Extraction | Transfer Learning | Pretrained VGG16 + Custom Classifier | [chapter08_intro-to-dl-for-computer-vision.ipynb:801-804]() |
| Fine-tuned Model | Transfer Learning | Partial unfreezing of pretrained model | [chapter08_intro-to-dl-for-computer-vision.ipynb:1134-1136]() |
| Residual Networks | Classification | Skip connections | [chapter09_part02_modern-convnet-architecture-patterns.ipynb:60-64]() |
| Xception-like | Classification | Depthwise separable convolutions | [chapter09_part02_modern-convnet-architecture-patterns.ipynb:246-272]() |
| Segmentation Network | Pixel-level Classification | Encoder-decoder with transpose convolutions | [chapter09_part01_image-segmentation.ipynb:158-179]() |

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:47-57](), [chapter08_intro-to-dl-for-computer-vision.ipynb:692-706](), [chapter08_intro-to-dl-for-computer-vision.ipynb:801-804](), [chapter08_intro-to-dl-for-computer-vision.ipynb:1134-1136](), [chapter09_part02_modern-convnet-architecture-patterns.ipynb:60-64](), [chapter09_part02_modern-convnet-architecture-patterns.ipynb:246-272](), [chapter09_part01_image-segmentation.ipynb:158-179]()

## Image Processing Pipeline

The repository implements a comprehensive pipeline for processing images for deep learning models.

### Diagram: Image Processing Pipeline

```mermaid
flowchart TD
  raw["Raw Images"] --> load["image_dataset_from_directory()"]
  load --> resize["Resize (180x180)"]
  resize --> norm["Rescaling (1/255)"]
  
  subgraph "Data Augmentation"
    augment_in["Original Image"] --> flip["RandomFlip('horizontal')"]
    flip --> rotate["RandomRotation(0.1)"]
    rotate --> zoom["RandomZoom(0.2)"]
    zoom --> augment_out["Augmented Image"]
  end
  
  norm --> train_test["Train/Test Split"]
  train_test --> train["Training Dataset"]
  train_test --> val["Validation Dataset"]
  train_test --> test["Test Dataset"]
  
  train --> augment_in
  augment_out --> model["CNN Model"]
  val --> model
  
  style raw fill:#f9f9f9,stroke:#333
  style load fill:#f9f9f9,stroke:#333
  style resize fill:#f9f9f9,stroke:#333
  style norm fill:#f9f9f9,stroke:#333
  style train_test fill:#f9f9f9,stroke:#333
  style train fill:#f9f9f9,stroke:#333
  style val fill:#f9f9f9,stroke:#333
  style test fill:#f9f9f9,stroke:#333
  style augment_in fill:#f9f9f9,stroke:#333
  style flip fill:#f9f9f9,stroke:#333
  style rotate fill:#f9f9f9,stroke:#333
  style zoom fill:#f9f9f9,stroke:#333
  style augment_out fill:#f9f9f9,stroke:#333
  style model fill:#f9f9f9,stroke:#333
```

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:429-443](), [chapter08_intro-to-dl-for-computer-vision.ipynb:639-645]()

### Data Loading

The repository uses the `image_dataset_from_directory` utility to load images from directory structures where each subdirectory represents a class:

```python
train_dataset = image_dataset_from_directory(
    new_base_dir / "train",
    image_size=(180, 180),
    batch_size=32)
```

This creates a `tf.data.Dataset` object that yields batches of images and their corresponding labels.

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:429-443]()

### Data Augmentation

To prevent overfitting on small datasets, the repository implements data augmentation using Keras layers:

```python
data_augmentation = keras.Sequential([
    layers.RandomFlip("horizontal"),
    layers.RandomRotation(0.1),
    layers.RandomZoom(0.2),
])
```

This augmentation pipeline randomly flips, rotates, and zooms images during training, effectively increasing the diversity of the training data.

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:639-645]()

## Advanced Computer Vision Techniques

### Feature Extraction with Pretrained Models

The repository demonstrates how to use pretrained models like VGG16 for feature extraction:

1. Instantiate the base model without the top classifier:
```python
conv_base = keras.applications.vgg16.VGG16(
    weights="imagenet",
    include_top=False,
    input_shape=(180, 180, 3))
```

2. Freeze the base model weights:
```python
conv_base.trainable = False
```

3. Add a custom classifier on top:
```python
x = layers.Flatten()(conv_base.output)
x = layers.Dense(256)(x)
x = layers.Dropout(0.5)(x)
outputs = layers.Dense(1, activation="sigmoid")(x)
```

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:801-804](), [chapter08_intro-to-dl-for-computer-vision.ipynb:1009-1011](), [chapter08_intro-to-dl-for-computer-vision.ipynb:1040-1046]()

### Fine-tuning Pretrained Models

The repository demonstrates fine-tuning by selectively unfreezing and retraining the top layers of a pretrained model:

```python
conv_base.trainable = True
for layer in conv_base.layers[:-4]:
    layer.trainable = False
```

This technique allows the model to adapt to new datasets while preserving the general features learned from a larger dataset.

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:1134-1136]()

### Image Segmentation

The repository implements semantic segmentation using an encoder-decoder architecture:

```mermaid
flowchart TD
  input["Input Image"] --> down1["Downsampling Path (Encoder)"]
  down1 --> down2["Conv2D + Conv2D + MaxPooling2D..."]
  down2 --> bottleneck["Bottleneck Features"]
  bottleneck --> up1["Upsampling Path (Decoder)"]
  up1 --> up2["Conv2DTranspose..."]
  up2 --> segmap["Segmentation Map"]
  
  style input fill:#f9f9f9,stroke:#333
  style down1 fill:#f9f9f9,stroke:#333
  style down2 fill:#f9f9f9,stroke:#333
  style bottleneck fill:#f9f9f9,stroke:#333
  style up1 fill:#f9f9f9,stroke:#333
  style up2 fill:#f9f9f9,stroke:#333
  style segmap fill:#f9f9f9,stroke:#333
```

The encoder-decoder architecture uses:
- Encoder: Conv2D and MaxPooling2D layers to extract features
- Decoder: Conv2DTranspose layers to upsample and generate segmentation maps

Sources: [chapter09_part01_image-segmentation.ipynb:158-179]()

## Advanced Architectural Patterns

### Residual Connections

Residual connections (skip connections) allow gradients to flow more easily through deep networks by creating shortcuts:

```mermaid
flowchart LR
  input["Input"] --> conv1["Conv2D"]
  conv1 --> conv2["Conv2D"]
  input --> add["Add"]
  conv2 --> add
  add --> output["Output"]
  
  style input fill:#f9f9f9,stroke:#333
  style conv1 fill:#f9f9f9,stroke:#333
  style conv2 fill:#f9f9f9,stroke:#333
  style add fill:#f9f9f9,stroke:#333
  style output fill:#f9f9f9,stroke:#333
```

Implementation:
```python
residual = x
x = layers.Conv2D(filters, 3, activation="relu", padding="same")(x)
x = layers.Conv2D(filters, 3, activation="relu", padding="same")(x)
if filters != residual.shape[-1]:  # If dimensions change
    residual = layers.Conv2D(filters, 1)(residual)
x = layers.add([x, residual])
```

Sources: [chapter09_part02_modern-convnet-architecture-patterns.ipynb:60-64](), [chapter09_part02_modern-convnet-architecture-patterns.ipynb:104-114]()

### Depthwise Separable Convolutions

Depthwise separable convolutions factorize standard convolutions into:
1. A depthwise convolution (applied separately to each input channel)
2. A pointwise convolution (1×1 convolution) that mixes the channels

This drastically reduces parameters and computation while maintaining similar performance.

Implementation in the Xception-like model:
```python
x = layers.SeparableConv2D(size, 3, padding="same", use_bias=False)(x)
```

Sources: [chapter09_part02_modern-convnet-architecture-patterns.ipynb:257-261]()

## Training and Evaluation

The repository implements several approaches to training and evaluating computer vision models:

1. **Basic Training Loop**:
```python
model.compile(loss="binary_crossentropy",
              optimizer="rmsprop",
              metrics=["accuracy"])
history = model.fit(train_dataset, 
                   epochs=30,
                   validation_data=validation_dataset,
                   callbacks=callbacks)
```

2. **Callbacks for Model Checkpointing**:
```python
callbacks = [
    keras.callbacks.ModelCheckpoint(
        filepath="model.keras",
        save_best_only=True,
        monitor="val_loss")
]
```

3. **Performance Visualization**:
```python
plt.plot(epochs, accuracy, label="Training accuracy")
plt.plot(epochs, val_accuracy, label="Validation accuracy")
```

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:543-553](), [chapter08_intro-to-dl-for-computer-vision.ipynb:573-588]()

## Summary of Computer Vision Capabilities

The repository provides a comprehensive set of tools and examples for building computer vision applications with deep learning:

1. **Basic CNN Models**: Introductory examples for image classification
2. **Data Augmentation**: Techniques to improve model generalization with small datasets
3. **Transfer Learning**: Using pretrained models for feature extraction and fine-tuning
4. **Advanced Architectures**: Modern patterns like residual connections and depthwise separable convolutions
5. **Semantic Segmentation**: Pixel-level classification for detailed image understanding

These components can be combined and extended to address a wide range of computer vision tasks beyond the examples in the repository.

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:1192-1194]()

---

# Page: Convolutional Neural Networks

# Convolutional Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter08_intro-to-dl-for-computer-vision.ipynb](chapter08_intro-to-dl-for-computer-vision.ipynb)
- [chapter09_part01_image-segmentation.ipynb](chapter09_part01_image-segmentation.ipynb)

</details>



## Purpose and Scope

This document provides a technical overview of Convolutional Neural Networks (CNNs or ConvNets), which are specialized neural network architectures designed for processing grid-like data, particularly images. CNNs are the fundamental building blocks for computer vision tasks in deep learning, including image classification, object detection, and semantic segmentation.

For information about advanced CNN architectures like ResNet or Xception, see [Modern CNN Architectures](#3.2). For CNN-based image segmentation, see [Image Segmentation](#3.3).

## Core Concepts of Convolutional Neural Networks

CNNs are specialized neural networks that leverage spatial hierarchies and weight sharing to efficiently process image data. They are built around three key operations:

1. **Convolution**: Applies learned filters to input images to extract features
2. **Non-linear activation**: Typically ReLU, applied after convolution
3. **Pooling**: Reduces spatial dimensions while retaining important features

```mermaid
flowchart TD
    subgraph "CNN Architecture"
        input["Input Image\n(28x28x1)"] --> conv1["Conv2D Layer\n(32 filters, 3x3)"]
        conv1 --> relu1["ReLU\nActivation"]
        relu1 --> pool1["MaxPooling2D\n(2x2)"]
        pool1 --> conv2["Conv2D Layer\n(64 filters, 3x3)"]
        conv2 --> relu2["ReLU\nActivation"]
        relu2 --> pool2["MaxPooling2D\n(2x2)"]
        pool2 --> conv3["Conv2D Layer\n(128 filters, 3x3)"]
        conv3 --> relu3["ReLU\nActivation"]
        relu3 --> flatten["Flatten Layer"]
        flatten --> dense["Dense Layer\n(10 neurons)"]
        dense --> output["Output\n(Softmax)"]
    end
```

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:47-57]()

### The Convolution Operation

The convolution operation is the fundamental building block of CNNs. It works by sliding a small weight matrix (filter/kernel) across the input image and computing dot products at each position.

```mermaid
flowchart LR
    subgraph "Convolution Operation"
        direction LR
        subgraph "Input Feature Map"
            input["5x5 Grid"]
        end
        
        subgraph "Convolution Kernel"
            kernel["3x3 Filter"]
        end
        
        subgraph "Output Feature Map"
            output["3x3 Grid"]
        end
        
        input --"Sliding window\ndot product"--> output
        kernel --"Weights applied"--> output
    end
```

#### Padding and Strides

- **Padding**: Adding extra pixels (typically zeros) around the input to control spatial dimensions after convolution
  - **Valid padding**: No padding applied, output size is reduced
  - **Same padding**: Padding added to maintain same spatial dimensions

- **Strides**: Step size when sliding the filter over the input
  - Larger strides reduce spatial dimensions more quickly

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:132-156]()

### The Max-Pooling Operation

Max-pooling reduces the spatial dimensions of feature maps by selecting the maximum value from each window. This provides:
1. Spatial dimension reduction
2. Computational efficiency
3. Translation invariance
4. A form of regularization

```mermaid
flowchart LR
    subgraph "Max Pooling (2x2)"
        direction LR
        subgraph "Input Feature Map"
            input["4x4 Grid"]
        end
        
        subgraph "Output Feature Map"
            output["2x2 Grid"]
        end
        
        input --"Take maximum\nvalue in each\n2x2 window"--> output
    end
```

Without max-pooling, CNNs would have excessive parameters and be prone to overfitting, as demonstrated in the codebase by comparing correctly structured networks with networks missing pooling layers.

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:163-202]()

## Implementing CNNs with Keras

The codebase implements CNNs using TensorFlow's Keras API. A typical CNN implementation follows this pattern:

```mermaid
flowchart TD
    subgraph "Keras CNN Implementation"
        direction TD
        inputs["keras.Input(shape)"] --> conv1["layers.Conv2D(filters, kernel_size, activation)"]
        conv1 --> pooling1["layers.MaxPooling2D(pool_size)"]
        pooling1 --> conv2["layers.Conv2D(filters, kernel_size, activation)"]
        conv2 --> pooling2["layers.MaxPooling2D(pool_size)"]
        pooling2 --> flatten["layers.Flatten()"]
        flatten --> dense["layers.Dense(units, activation)"]
        dense --> outputs["Model Output"]
        inputs --> |"Model definition"| model["keras.Model(inputs, outputs)"]
        outputs --> |"Model definition"| model
    end
```

Here's a typical ConvNet structure for the MNIST dataset from the codebase:

```
inputs = keras.Input(shape=(28, 28, 1))
x = layers.Conv2D(filters=32, kernel_size=3, activation="relu")(inputs)
x = layers.MaxPooling2D(pool_size=2)(x)
x = layers.Conv2D(filters=64, kernel_size=3, activation="relu")(x)
x = layers.MaxPooling2D(pool_size=2)(x)
x = layers.Conv2D(filters=128, kernel_size=3, activation="relu")(x)
x = layers.Flatten()(x)
outputs = layers.Dense(10, activation="softmax")(x)
model = keras.Model(inputs=inputs, outputs=outputs)
```

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:47-57](), [chapter08_intro-to-dl-for-computer-vision.ipynb:351-367]()

## Training CNNs on Image Data

### Data Preprocessing

Before training a CNN, images typically need preprocessing:
1. Resizing to uniform dimensions
2. Normalization (rescaling pixel values, typically to [0,1])
3. Reshaping to match expected input dimensions
4. Data augmentation (optional but recommended for small datasets)

Example preprocessing from the codebase:

```python
# Load and preprocess MNIST dataset
train_images = train_images.reshape((60000, 28, 28, 1))
train_images = train_images.astype("float32") / 255
```

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:97-103]()

### Data Augmentation

For small datasets, data augmentation helps prevent overfitting by artificially expanding the training data with transformed versions of existing images:

```mermaid
flowchart LR
    subgraph "Data Augmentation Pipeline"
        original["Original Image"] --> flip["Random Flip"]
        flip --> rotate["Random Rotation"]
        rotate --> zoom["Random Zoom"]
        zoom --> augmented["Augmented Image"]
    end
```

Implementation example:

```python
data_augmentation = keras.Sequential([
    layers.RandomFlip("horizontal"),
    layers.RandomRotation(0.1),
    layers.RandomZoom(0.2),
])
```

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:632-646](), [chapter08_intro-to-dl-for-computer-vision.ipynb:665-672]()

### CNN Performance Considerations

Key factors affecting CNN performance:
1. **Network depth**: Deeper networks can learn more complex features but require more data
2. **Filter sizes and counts**: More filters capture more features but increase computation
3. **Regularization**: Techniques like dropout help prevent overfitting
4. **Learning rate**: Proper scheduling prevents convergence issues
5. **Batch size**: Affects training stability and memory requirements

The codebase demonstrates these principles in both simple MNIST classification and more complex tasks like pet image classification.

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:543-554](), [chapter08_intro-to-dl-for-computer-vision.ipynb:573-589]()

## Transfer Learning with Pretrained CNNs

For many practical applications, it's more efficient to use transfer learning with pretrained CNNs rather than training from scratch.

```mermaid
flowchart TD
    subgraph "Transfer Learning Approaches"
        direction TD
        pretrained["Pretrained CNN\n(e.g., VGG16)"] --> |"Feature Extraction"| freeze["Freeze Pretrained Layers"]
        freeze --> new_classifier["Add New Classifier Layers"]
        
        pretrained --> |"Fine-Tuning"| partial_freeze["Freeze Early Layers"]
        partial_freeze --> train_late["Train Later Layers"]
        
        new_classifier --> train_classifier["Train Only Classifier"]
        train_late --> train_full["Train Full Model"]
    end
```

The repository demonstrates two main transfer learning approaches:

1. **Feature extraction**: Using a pretrained model (with frozen weights) as a fixed feature extractor
   ```python
   conv_base = keras.applications.vgg16.VGG16(
       weights="imagenet",
       include_top=False)
   conv_base.trainable = False
   ```

2. **Fine-tuning**: Starting with a pretrained model but unfreezing some layers for retraining
   ```python
   conv_base.trainable = True
   for layer in conv_base.layers[:-4]:
       layer.trainable = False
   ```

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:801-805](), [chapter08_intro-to-dl-for-computer-vision.ipynb:973-977](), [chapter08_intro-to-dl-for-computer-vision.ipynb:1134-1137]()

## Common CNN Applications

CNNs form the foundation for numerous computer vision tasks:

| Task | Description | Network Characteristics |
|------|-------------|-------------------------|
| Image Classification | Assigning a label to an image | Standard CNN with softmax output |
| Object Detection | Locating and classifying objects | CNNs with region proposal or grid-based approaches |
| Image Segmentation | Pixel-level classification | Encoder-decoder architectures with transposed convolutions |
| Feature Extraction | Using CNN as a feature detector | Removing classification layers, using intermediate activations |
| Style Transfer | Applying visual style from one image to another | Using CNN feature representations to separate content and style |

The codebase illustrates the use of CNNs for classification (dog vs. cat) and provides a foundation for more advanced applications covered in subsequent sections.

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:772-785](), [chapter09_part01_image-segmentation.ipynb:27-37]()

## Conclusion

Convolutional Neural Networks are the cornerstone of deep learning for computer vision. Their specialized architecture leverages the grid-like structure of images through convolution operations and pooling layers, enabling efficient feature extraction. The codebase demonstrates how to implement, train, and deploy CNNs using Keras, from basic image classification to more advanced techniques like transfer learning and data augmentation.

For more advanced CNN architectures, refer to [Modern CNN Architectures](#3.2), and for applications in image segmentation, see [Image Segmentation](#3.3).

---

# Page: Modern CNN Architectures

# Modern CNN Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter09_part02_modern-convnet-architecture-patterns.ipynb](chapter09_part02_modern-convnet-architecture-patterns.ipynb)

</details>



## Purpose and Scope

This document describes advanced convolutional neural network (CNN) architecture patterns implemented in the "Deep Learning with Python" notebooks. It covers essential building blocks used in state-of-the-art computer vision models, including residual connections, batch normalization, and depthwise separable convolutions. The document culminates with an implementation of a mini Xception-like architecture that combines these techniques.

For basic CNN concepts, please refer to [Convolutional Neural Networks](#3.1). For techniques to interpret CNN outputs, see [Interpreting CNN Outputs](#3.4).

## Key CNN Architecture Patterns

### Modularity, Hierarchy, and Reuse

Modern CNN architectures rely on modular design patterns where smaller building blocks are combined and reused to create complex networks. These patterns improve model efficiency, make architecture design more manageable, and enable transfer learning applications.

```mermaid
flowchart TD
    subgraph "Modular Architecture Design"
        A["Basic Block (e.g., ResBlock)"] --> |"stacked"| B["Feature Extraction Module"]
        A --> |"parallel paths"| C["Multi-path Module"]
        B --> |"feeds into"| D["Final Classifier"]
        C --> |"feeds into"| D
    end
```

Sources: [chapter09_part02_modern-convnet-architecture-patterns.ipynb:26-29]()

### Residual Connections

Residual connections (or skip connections) address the degradation problem in deep networks by allowing information to flow past layers via identity mappings. These connections improve gradient flow during training, enabling much deeper networks.

```mermaid
flowchart LR
    subgraph "Residual Block"
        Input --> Conv1["Conv2D Layer 1"]
        Conv1 --> Conv2["Conv2D Layer 2"]
        Conv2 --> Add
        Input --> |"Identity/Skip Connection"| Add
        Add --> Output
    end
```

When the number of filters changes or spatial dimensions are reduced, a projection is applied to the residual path to match dimensions:

```mermaid
flowchart LR
    subgraph "Residual Block with Projection"
        Input --> Conv1["Conv2D(64, 3)"]
        Conv1 --> Conv2["Conv2D(64, 3)"]
        Conv2 --> Add
        Input --> |"Projection"| Proj["Conv2D(64, 1)"]
        Proj --> Add
        Add --> Output
    end
```

The repository includes implementations for both scenarios:
- Basic residual block: [chapter09_part02_modern-convnet-architecture-patterns.ipynb:59-64]()
- Residual block with max pooling: [chapter09_part02_modern-convnet-architecture-patterns.ipynb:84-90]()
- Reusable residual block function: [chapter09_part02_modern-convnet-architecture-patterns.ipynb:104-114]()

Sources: [chapter09_part02_modern-convnet-architecture-patterns.ipynb:36-124]()

### Batch Normalization

Batch normalization normalizes activations within a layer across a mini-batch, which helps stabilize and accelerate training. It allows higher learning rates, reduces sensitivity to weight initialization, and provides a regularization effect.

```mermaid
flowchart LR
    subgraph "Batch Normalization in CNN"
        Conv["Conv2D"] --> BN["BatchNormalization"]
        BN --> Activation["ReLU Activation"]
        Activation --> NextLayer["Next Layer"]
    end
```

In modern architectures, batch normalization is typically applied before activation functions (pre-activation design).

Sources: [chapter09_part02_modern-convnet-architecture-patterns.ipynb:132-134]()

### Depthwise Separable Convolutions

Depthwise separable convolutions factorize a standard convolution into a depthwise convolution followed by a pointwise convolution, dramatically reducing computation and parameter count while maintaining similar expressiveness.

```mermaid
flowchart TD
    subgraph "Standard vs Depthwise Separable Convolution"
        Input --> Standard["Standard Convolution<br>Full 3D Convolution"]
        Input --> DS["Depthwise Separable Convolution"]
        
        subgraph DS
            DW["Depthwise Convolution<br>Channel-wise spatial filters"] --> PW["Pointwise Convolution<br>1x1 filters across channels"]
        end
        
        Standard --> Output1["Output"]
        PW --> Output2["Output"]
    end
```

This technique is implemented in the Keras API through the `SeparableConv2D` layer, which is used extensively in the Xception-like model implementation.

Sources: [chapter09_part02_modern-convnet-architecture-patterns.ipynb:141-143]()

## Mini Xception-like Model

The repository implements a compact version of the Xception architecture that combines all the patterns above. The Xception (Extreme Inception) architecture builds upon the Inception architecture but replaces Inception modules with depthwise separable convolutions.

### Architecture Overview

```mermaid
flowchart TD
    Input["Input (180x180x3)"] --> DA["Data Augmentation"]
    DA --> Rescale["Rescaling (1/255)"]
    Rescale --> EntryFlow["Entry Flow<br>Conv2D(32, 5)"]
    
    EntryFlow --> Block1["Block 1 (32 filters)"]
    Block1 --> Block2["Block 2 (64 filters)"]
    Block2 --> Block3["Block 3 (128 filters)"]
    Block3 --> Block4["Block 4 (256 filters)"]
    Block4 --> Block5["Block 5 (512 filters)"]
    
    subgraph "Each Block Structure"
        BNR1["BatchNorm + ReLU"] --> SC1["SeparableConv2D"]
        SC1 --> BNR2["BatchNorm + ReLU"]
        BNR2 --> SC2["SeparableConv2D"]
        SC2 --> Pool["MaxPooling2D"]
        
        ResPath["Residual Path<br>Conv2D(1x1, stride=2)"]
        
        Pool --> AddRes["Add"]
        ResPath --> AddRes
    end
    
    Block5 --> GAP["Global Average Pooling"]
    GAP --> Dropout["Dropout(0.5)"]
    Dropout --> Output["Dense(1, sigmoid)"]
```

### Implementation Details

The model follows a pattern where each block consists of:
1. Batch normalization and ReLU activation
2. Depthwise separable convolution
3. Another batch normalization and ReLU activation 
4. Another depthwise separable convolution
5. Max pooling
6. Residual connection via 1x1 convolution with stride 2

The full implementation is available at [chapter09_part02_modern-convnet-architecture-patterns.ipynb:246-272]().

Key implementation components:
- Data augmentation using `RandomFlip`, `RandomRotation`, and `RandomZoom` [chapter09_part02_modern-convnet-architecture-patterns.ipynb:229-235]()
- Feature extraction blocks with increasing filter sizes (32, 64, 128, 256, 512) [chapter09_part02_modern-convnet-architecture-patterns.ipynb:252-267]()
- Global average pooling instead of flattening to reduce parameters [chapter09_part02_modern-convnet-architecture-patterns.ipynb:269]()
- Dropout for regularization [chapter09_part02_modern-convnet-architecture-patterns.ipynb:270]()
- Binary classification output using sigmoid activation [chapter09_part02_modern-convnet-architecture-patterns.ipynb:271]()

The model is compiled using binary cross-entropy loss, RMSprop optimizer, and accuracy metric, then trained for 100 epochs on the cats vs. dogs dataset.

Sources: [chapter09_part02_modern-convnet-architecture-patterns.ipynb:149-290]()

## Comparison of Architecture Patterns

The following table summarizes the key architecture patterns and their benefits:

| Pattern | Description | Benefits |
|---------|-------------|----------|
| Residual Connections | Skip connections that add input to layer outputs | Improves gradient flow, enables deeper networks |
| Batch Normalization | Normalizes layer activations in a mini-batch | Accelerates training, provides regularization |
| Depthwise Separable Convolutions | Factorized convolution operation | Reduces computation and parameters |
| Modular Design | Reusable building blocks | Simplifies architecture design, enables transfer learning |

Sources: [chapter09_part02_modern-convnet-architecture-patterns.ipynb:26-143]()

## Code Implementation Examples

### Residual Block Function

The codebase implements a reusable `residual_block` function that can handle different scenarios:

```python
def residual_block(x, filters, pooling=False):
    residual = x
    x = layers.Conv2D(filters, 3, activation="relu", padding="same")(x)
    x = layers.Conv2D(filters, 3, activation="relu", padding="same")(x)
    if pooling:
        x = layers.MaxPooling2D(2, padding="same")(x)
        residual = layers.Conv2D(filters, 1, strides=2)(residual)
    elif filters != residual.shape[-1]:
        residual = layers.Conv2D(filters, 1)(residual)
    x = layers.add([x, residual])
    return x
```

This function handles:
- Regular residual blocks with the same number of filters
- Blocks where the number of filters changes (using 1x1 convolution)
- Blocks with pooling (adjusting the residual path accordingly)

Sources: [chapter09_part02_modern-convnet-architecture-patterns.ipynb:104-114]()

---

# Page: Image Segmentation

# Image Segmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter08_intro-to-dl-for-computer-vision.ipynb](chapter08_intro-to-dl-for-computer-vision.ipynb)
- [chapter09_part01_image-segmentation.ipynb](chapter09_part01_image-segmentation.ipynb)

</details>



## Purpose and Scope

This document describes the image segmentation system implemented in the repository, focusing on semantic segmentation using convolutional neural networks. Image segmentation is a computer vision task that involves dividing an image into multiple segments by assigning a class label to each pixel. This allows for pixel-level understanding of image content, as opposed to image classification (covered in [Convolutional Neural Networks](#3.1)) which assigns a label to the entire image.

The implementation showcases a complete workflow for training a semantic segmentation model on the Oxford Pets dataset, demonstrating how to:
- Process segmentation mask data
- Build an encoder-decoder segmentation architecture
- Train the model and visualize results

Sources: [chapter09_part01_image-segmentation.ipynb:18-37]()

## Understanding Image Segmentation

### Comparison with Other Computer Vision Tasks

Image Segmentation vs Classification vs Object Detection

```mermaid
graph TD
    subgraph "Classification"
        IC["Input Image"] --> |"CNN"| ICO["Output: Single Label<br>'Cat'"]
    end
    
    subgraph "Object Detection"
        OD["Input Image"] --> |"Detection Model"| ODO["Output: Bounding Boxes + Labels<br>'Cat' at [x,y,w,h]"]
    end
    
    subgraph "Segmentation"
        IS["Input Image"] --> |"Segmentation Model"| ISO["Output: Pixel-wise Labels<br>Each pixel assigned a class"]
    end
```

Image segmentation is distinguished by its pixel-level precision:
- **Classification**: Assigns a single label to an entire image
- **Object Detection**: Identifies objects with bounding boxes
- **Segmentation**: Classifies each pixel into a semantic category

In the repository example, the segmentation task involves classifying each pixel into one of three classes: background, pet outline, or pet body.

Sources: [chapter09_part01_image-segmentation.ipynb:21-37]()

### Types of Image Segmentation

| Type | Description | Use Cases |
|------|-------------|-----------|
| **Semantic Segmentation** | Classifies each pixel into a predefined category without distinguishing between instances | Scene understanding, medical imaging |
| **Instance Segmentation** | Identifies individual object instances and their pixel-level boundaries | Object counting, robotics |
| **Panoptic Segmentation** | Combines semantic and instance segmentation | Complete scene understanding |

The repository implements semantic segmentation, which is sufficient for the pet segmentation task where instance separation is not required.

## Dataset: Oxford Pets

The Oxford Pets dataset contains images of cats and dogs along with segmentation masks:

- Input images: Color photos of pets (various breeds)
- Target masks: Trimap segmentation masks with 3 classes:
  1. Class 1: Pet outline/boundary
  2. Class 2: Pet body
  3. Class 3: Background

### Data Processing Pipeline

Data Processing for Image Segmentation

```mermaid
flowchart TD
    A["Oxford Pets Dataset"] --> B["Images (.jpg)"]
    A --> C["Annotations (.png)"]
    
    B --> D["path_to_input_image()"]
    C --> E["path_to_target()"]
    
    D --> |"Resize to 200x200"| F["input_imgs"]
    E --> |"Convert to class indices"| G["targets"]
    
    F --> H["Train/Validation Split"]
    G --> H
    
    H --> I["train_input_imgs"]
    H --> J["train_targets"]
    H --> K["val_input_imgs"]
    H --> L["val_targets"]
    
    I --> M["model.fit()"]
    J --> M
    K --> M
    L --> M
```

Key data preparation steps:
1. Download and extract the dataset files:
   ```python
   # Downloads images.tar.gz and annotations.tar.gz from Oxford website
   ```

2. Load and organize the image paths:
   ```python
   # Collect input image paths (.jpg) and target mask paths (.png)
   ```

3. Process images and masks to a standardized format:
   ```python
   # Convert to arrays and resize to 200x200 pixels
   # Normalize target masks (subtract 1 to get 0-based class indices)
   ```

4. Split data into training and validation sets

Sources: [chapter09_part01_image-segmentation.ipynb:47-145]()

## Segmentation Model Architecture

### Encoder-Decoder Structure

The segmentation model follows an encoder-decoder architecture, which is common for semantic segmentation tasks:

Segmentation Model Architecture

```mermaid
graph TD
    subgraph "get_model() Function"
        Input["inputs = keras.Input(shape=(200, 200, 3))"] --> Rescaling["x = layers.Rescaling(1./255)(inputs)"]
        
        subgraph "Encoder Path"
            Rescaling --> C1["Conv2D(64, strides=2)"]
            C1 --> C2["Conv2D(64)"]
            C2 --> C3["Conv2D(128, strides=2)"]
            C3 --> C4["Conv2D(128)"]
            C4 --> C5["Conv2D(256, strides=2)"]
            C5 --> C6["Conv2D(256)"]
        end
        
        subgraph "Decoder Path"
            C6 --> CT1["Conv2DTranspose(256)"]
            CT1 --> CT2["Conv2DTranspose(256, strides=2)"]
            CT2 --> CT3["Conv2DTranspose(128)"]
            CT3 --> CT4["Conv2DTranspose(128, strides=2)"]
            CT4 --> CT5["Conv2DTranspose(64)"]
            CT5 --> CT6["Conv2DTranspose(64, strides=2)"]
        end
        
        CT6 --> Output["outputs = Conv2D(num_classes=3, activation='softmax')"]
        Output --> Model["model = keras.Model(inputs, outputs)"]
    end
```

The architecture has:
1. **Encoder**: Downsamples the image using strided convolutions while increasing feature channel depth
   - Captures hierarchical features at different scales
   - Progressively reduces spatial dimensions (200×200 → 25×25)

2. **Decoder**: Upsamples feature maps using transposed convolutions to restore spatial resolution
   - Reconstructs detailed spatial information
   - Gradually increases spatial dimensions back to original size

3. **Output Layer**: A final convolution with softmax activation to produce class probabilities for each pixel

This architecture is similar to U-Net, though it lacks the skip connections that would directly connect encoder layers to corresponding decoder layers.

Sources: [chapter09_part01_image-segmentation.ipynb:158-183]()

### Model Implementation

```python
def get_model(img_size, num_classes):
    inputs = keras.Input(shape=img_size + (3,))
    x = layers.Rescaling(1./255)(inputs)

    # Encoder path
    x = layers.Conv2D(64, 3, strides=2, activation="relu", padding="same")(x)
    x = layers.Conv2D(64, 3, activation="relu", padding="same")(x)
    x = layers.Conv2D(128, 3, strides=2, activation="relu", padding="same")(x)
    x = layers.Conv2D(128, 3, activation="relu", padding="same")(x)
    x = layers.Conv2D(256, 3, strides=2, padding="same", activation="relu")(x)
    x = layers.Conv2D(256, 3, activation="relu", padding="same")(x)

    # Decoder path
    x = layers.Conv2DTranspose(256, 3, activation="relu", padding="same")(x)
    x = layers.Conv2DTranspose(256, 3, activation="relu", padding="same", strides=2)(x)
    x = layers.Conv2DTranspose(128, 3, activation="relu", padding="same")(x)
    x = layers.Conv2DTranspose(128, 3, activation="relu", padding="same", strides=2)(x)
    x = layers.Conv2DTranspose(64, 3, activation="relu", padding="same")(x)
    x = layers.Conv2DTranspose(64, 3, activation="relu", padding="same", strides=2)(x)

    # Output classification layer
    outputs = layers.Conv2D(num_classes, 3, activation="softmax", padding="same")(x)

    model = keras.Model(inputs, outputs)
    return model
```

The model is compiled with:
- **Loss function**: `sparse_categorical_crossentropy` (appropriate for multi-class segmentation)
- **Optimizer**: `rmsprop`

Sources: [chapter09_part01_image-segmentation.ipynb:158-194]()

## Training Process

Training is performed with the standard Keras training loop:

```python
model.compile(optimizer="rmsprop", loss="sparse_categorical_crossentropy")

callbacks = [
    keras.callbacks.ModelCheckpoint("oxford_segmentation.keras",
                                   save_best_only=True)
]

history = model.fit(train_input_imgs, train_targets,
                   epochs=50,
                   callbacks=callbacks,
                   batch_size=64,
                   validation_data=(val_input_imgs, val_targets))
```

Key training components:
- **Batch size**: 64 images per batch
- **Epochs**: 50 total training cycles
- **Callbacks**: ModelCheckpoint to save the best model based on validation loss
- **Validation**: Separate validation set to monitor performance

The training progress is visualized by plotting the training and validation loss curves.

Sources: [chapter09_part01_image-segmentation.ipynb:193-222]()

## Segmentation Prediction and Visualization

The trained model outputs a probability distribution across the three classes for each pixel. To visualize this:

1. Load the trained model:
   ```python
   model = keras.models.load_model("oxford_segmentation.keras")
   ```

2. Generate predictions for an image:
   ```python
   mask = model.predict(np.expand_dims(test_image, 0))[0]
   ```

3. Convert probabilities to class indices and visualize:
   ```python
   def display_mask(pred):
       mask = np.argmax(pred, axis=-1)  # Get class with highest probability
       mask *= 127  # Scale for better visualization
       plt.axis("off")
       plt.imshow(mask)
   ```

Segmentation Prediction and Visualization Process

```mermaid
flowchart LR
    A["Input Test Image"] --> B["model.predict()"]
    B --> |"Shape: (H, W, 3)<br>3 = num_classes"| C["Probability Mask"]
    C --> D["np.argmax(pred, axis=-1)"]
    D --> |"Shape: (H, W)<br>Values: 0, 1, 2"| E["Class Index Mask"]
    E --> F["Visualization"]
```

The final visualization shows the segmentation result with different tones representing each class (background, pet outline, pet body).

Sources: [chapter09_part01_image-segmentation.ipynb:233-250]()

## Use Cases and Limitations

### Use Cases
- Pet segmentation in images
- Could be extended to other segmentation tasks with similar architecture
- Useful for extracting foreground subjects from backgrounds

### Limitations
- Limited to semantic segmentation (doesn't distinguish between instances)
- Relatively simple architecture without skip connections
- Fixed input size (200×200 pixels)
- No data augmentation implemented (unlike classification examples)

## Conclusion

The image segmentation implementation demonstrates a complete pipeline from data preparation to model training and visualization. The encoder-decoder architecture effectively learns to segment pets from backgrounds in the Oxford Pets dataset, showing how convolutional neural networks can perform pixel-level classification tasks.

For more advanced convolutional network architectures, see [Modern CNN Architectures](#3.2).

---

# Page: Interpreting CNN Outputs

# Interpreting CNN Outputs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter09_part03_interpreting-what-convnets-learn.ipynb](chapter09_part03_interpreting-what-convnets-learn.ipynb)

</details>



## Purpose and Scope

This document explains techniques for visualizing and understanding what convolutional neural networks (CNNs) learn and how they make decisions. These interpretation methods help make the "black box" nature of deep neural networks more transparent, aiding in debugging, improvement, and explainability of computer vision models.

We cover three primary techniques for interpreting CNN outputs:
1. Visualizing intermediate activations
2. Visualizing CNN filters
3. Visualizing class activation heatmaps (Grad-CAM)

For general information about CNN architectures, see [Modern CNN Architectures](#3.2). For information about image segmentation with CNNs, see [Image Segmentation](#3.3).

## Visualizing Intermediate Activations

Intermediate activations (also called feature maps) are the outputs of various layers in a CNN as an image passes through the network. Visualizing these activations reveals what features each layer detects in the input image.

```mermaid
flowchart TB
    subgraph "Intermediate Activation Visualization Process"
        A["Input Image"] --> B["CNN Model"]
        B --> C["Extract Layer Outputs"]
        C --> D["Visualize Feature Maps"]
    end

    subgraph "Implementation Components"
        E["Activation Extraction Model"] --> |"Returns multiple layer outputs"| F["Layer Outputs"]
        F --> |"For each layer/channel"| G["Normalize & Display"]
    end

    A -.-> E
    D -.-> G
```

Sources: [chapter09_part03_interpreting-what-convnets-learn.ipynb:26-240]()

### How to Extract and Visualize Activations

The process involves:

1. **Load a trained CNN model**
2. **Create an activation model** that returns the outputs of target layers (typically conv and pooling layers)
3. **Process an input image** through this model
4. **Visualize the activation channels** by normalization and display

The code creates an activation model by extracting the outputs of convolutional and pooling layers:

```python
layer_outputs = []
layer_names = []
for layer in model.layers:
    if isinstance(layer, (layers.Conv2D, layers.MaxPooling2D)):
        layer_outputs.append(layer.output)
        layer_names.append(layer.name)
activation_model = keras.Model(inputs=model.input, outputs=layer_outputs)
```

When visualized, earlier layers typically show simple features like edges or textures, while deeper layers detect more complex patterns like object parts.

Sources: [chapter09_part03_interpreting-what-convnets-learn.ipynb:119-161]()

### Interpreting Activation Patterns

The activation visualization reveals several insights:

- **Channel specialization**: Different channels in the same layer detect different features
- **Hierarchical learning**: Deeper layers build upon features detected in earlier layers
- **Spatial information**: The spatial layout in activation maps corresponds to regions in the original image
- **Sparsity**: Usually only a small subset of neurons activates strongly for any given input

To better understand the patterns, the notebook suggests normalizing each channel individually:

```python
channel_image -= channel_image.mean()
channel_image /= channel_image.std()
channel_image *= 64
channel_image += 128
```

This preprocessing makes the activation patterns more visually interpretable by ensuring consistent brightness and contrast.

Sources: [chapter09_part03_interpreting-what-convnets-learn.ipynb:202-239]()

## Visualizing CNN Filters

While activation visualization shows what a network "sees" for a specific input, filter visualization reveals what patterns each filter in a convolutional layer is designed to detect, regardless of input.

```mermaid
flowchart LR
    subgraph "Filter Visualization Process"
        A["Random Image"] --> B["Apply Gradient Ascent"]
        B --> |"Maximize Filter Response"| C["Generated Pattern"]
        C --> D["Process for Visualization"]
    end

    subgraph "Implementation Details"
        E["Feature Extractor"] --> F["Compute Loss Function"]
        F --> G["Gradient Tape"]
        G --> H["Iterative Image Update"]
    end

    A -.-> E
    D -.-> H
```

Sources: [chapter09_part03_interpreting-what-convnets-learn.ipynb:246-498]()

### The Gradient Ascent Technique

Filter visualization uses gradient ascent to generate an input pattern that maximally activates a specific filter:

1. **Start with a random image**
2. **Calculate the gradient** of the filter activation with respect to the input image
3. **Update the image** in the direction that increases filter activation
4. **Repeat** the process for multiple iterations

The core of this technique is implemented using TensorFlow's GradientTape:

```python
@tf.function
def gradient_ascent_step(image, filter_index, learning_rate):
    with tf.GradientTape() as tape:
        tape.watch(image)
        loss = compute_loss(image, filter_index)
    grads = tape.gradient(loss, image)
    grads = tf.math.l2_normalize(grads)
    image += learning_rate * grads
    return image
```

Sources: [chapter09_part03_interpreting-what-convnets-learn.ipynb:359-380]()

### Patterns in Different Layers

Filter visualization typically shows:

- **Early layers**: Simple patterns like edges, colors, and textures
- **Middle layers**: Textures and patterns of increasing complexity
- **Late layers**: Object parts or class-specific features

The patterns generated can help identify what types of features the network has learned to recognize, providing insight into its internal representation.

The notebook generates a grid of filter patterns for a specific layer in the Xception network, showing the diversity of features detected:

```python
for filter_index in range(64):
    image = deprocess_image(generate_filter_pattern(filter_index))
    all_images.append(image)
```

Sources: [chapter09_part03_interpreting-what-convnets-learn.ipynb:469-498]()

## Visualizing Class Activation Heatmaps (Grad-CAM)

Grad-CAM (Gradient-weighted Class Activation Mapping) identifies which regions in an input image contribute most to a specific classification decision, helping to explain why the model made that decision.

```mermaid
flowchart TD
    subgraph "Grad-CAM Process"
        A["Input Image"] --> B["CNN Model"]
        B --> C["Extract Last Conv Layer Output"]
        C --> D["Compute Class Gradients"]
        D --> E["Weight Feature Maps by Gradients"]
        E --> F["Generate Heatmap"]
        F --> G["Overlay on Original Image"]
    end

    subgraph "Model Components"
        H["Last Conv Layer Model"] --> |"Extracts features"| I["Features"]
        J["Classifier Model"] --> |"Makes prediction"| K["Class Score"]
        L["GradientTape"] --> |"Computes"| M["Gradients"]
    end

    A -.-> H
    C -.-> I
    K -.-> D
    M -.-> E
```

Sources: [chapter09_part03_interpreting-what-convnets-learn.ipynb:505-745]()

### The Grad-CAM Technique

The Grad-CAM technique involves:

1. **Extract the output of the last convolutional layer** for an input image
2. **Calculate the gradient** of the predicted class score with respect to the feature maps
3. **Weight each channel** in the feature map by its average gradient
4. **Generate a heatmap** by summing the weighted feature maps
5. **Normalize and overlay** the heatmap on the original image

This process is implemented in the notebook with TensorFlow's GradientTape:

```python
with tf.GradientTape() as tape:
    last_conv_layer_output = last_conv_layer_model(img_array)
    tape.watch(last_conv_layer_output)
    preds = classifier_model(last_conv_layer_output)
    top_pred_index = tf.argmax(preds[0])
    top_class_channel = preds[:, top_pred_index]

grads = tape.gradient(top_class_channel, last_conv_layer_output)
```

Sources: [chapter09_part03_interpreting-what-convnets-learn.ipynb:649-660]()

### Channel-Importance Weighting

The gradient information is used to weight each feature map channel according to its importance:

```python
pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2)).numpy()
last_conv_layer_output = last_conv_layer_output.numpy()[0]
for i in range(pooled_grads.shape[-1]):
    last_conv_layer_output[:, :, i] *= pooled_grads[i]
heatmap = np.mean(last_conv_layer_output, axis=-1)
```

The resulting heatmap highlights regions that strongly influence the model's decision, making it clear which parts of the image the model is "looking at" to make its prediction.

Sources: [chapter09_part03_interpreting-what-convnets-learn.ipynb:677-684]()

### Heatmap Visualization

The final step is to visualize the heatmap overlaid on the original image:

1. **Normalize the heatmap** to 0-255 range
2. **Apply a colormap** (typically "jet" with red indicating high importance)
3. **Resize the heatmap** to match the original image dimensions
4. **Blend the heatmap** with the original image

This creates an intuitive visualization showing which image regions contributed most to the classification:

```python
heatmap = np.uint8(255 * heatmap)
jet = cm.get_cmap("jet")
jet_colors = jet(np.arange(256))[:, :3]
jet_heatmap = jet_colors[heatmap]
superimposed_img = jet_heatmap * 0.4 + img
```

Sources: [chapter09_part03_interpreting-what-convnets-learn.ipynb:725-744]()

## Practical Applications

The interpretation techniques described provide valuable insights for various practical applications:

| Technique | Primary Use Cases | Benefits |
|-----------|------------------|----------|
| Activation Visualization | Model debugging, Feature understanding | Identifies which features are detected at each layer |
| Filter Visualization | Pattern recognition, Architecture design | Shows what patterns each filter is designed to detect |
| Grad-CAM | Explainability, Bias detection | Highlights which image regions influence predictions |

### Workflow for CNN Interpretation

```mermaid
flowchart LR
    subgraph "CNN Interpretation Workflow"
        A["Train CNN Model"] --> B["Evaluate Performance"]
        B --> C{"Performance\nSatisfactory?"}
        C -->|"No"| D["Apply Interpretation Techniques"]
        D --> E["Identify Issues"]
        E --> F["Modify Architecture/Training"]
        F --> A
        C -->|"Yes"| G["Use Interpretation for Explainability"]
    end
```

Sources: [chapter09_part03_interpreting-what-convnets-learn.ipynb:18-755]()

### Common Use Cases

1. **Debugging CNN models**:
   - Identifying dead filters or layers
   - Detecting overfitting to irrelevant features
   - Finding data biases

2. **Model explainability**:
   - Providing visual explanations for predictions
   - Building trust with end-users
   - Meeting regulatory requirements for AI transparency

3. **Improving model architecture**:
   - Identifying redundant or unnecessary filters
   - Understanding feature hierarchy for better network design
   - Determining optimal depth and width of layers

By using these interpretation techniques, you can move beyond treating CNNs as black boxes and gain valuable insights into their internal workings and decision-making processes.

Sources: [chapter09_part03_interpreting-what-convnets-learn.ipynb:26-748]()

---

# Page: Sequence Processing

# Sequence Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter10_dl-for-timeseries.ipynb](chapter10_dl-for-timeseries.ipynb)
- [chapter11_part01_introduction.ipynb](chapter11_part01_introduction.ipynb)
- [chapter11_part02_sequence-models.ipynb](chapter11_part02_sequence-models.ipynb)

</details>



## Purpose and Scope

This document provides a technical overview of sequence processing techniques implemented in the Deep Learning with Python repository. Sequence processing refers to techniques for working with data where the order of elements matters, specifically time series and text data. The document covers data preparation, model architectures, and training methodologies for sequential data.

For computer vision approaches, see [Computer Vision with Deep Learning](#3), and for generative sequence models, see [Generative Deep Learning](#5).

## Overview of Sequence Data Types

The repository implements two main types of sequence processing:

1. **Time Series Data** - Numerical sequences ordered by time (e.g., temperature readings, sensor data)
2. **Text Data** - Sequences of words or tokens with semantic meaning

Both data types share common processing patterns but require specialized techniques to handle their unique characteristics.

```mermaid
flowchart TD
    subgraph "Sequence Processing Approaches"
        time["Time Series Processing"]
        text["Text Processing"]
    end

    subgraph "Time Series Components"
        ts_prep["Data Preparation"]
        ts_norm["Normalization"]
        ts_window["Window Creation"]
        ts_models["Sequential Models<br>RNN/LSTM/GRU/Conv1D"]
    end

    subgraph "Text Processing Components"
        text_prep["Text Preprocessing"]
        text_token["Tokenization"]
        text_vocab["Vocabulary Creation"]
        text_vector["TextVectorization"]
        text_embed["Word Embeddings"]
        text_models["Sequential Models<br>LSTM/Bidirectional"]
    end

    time --> ts_prep --> ts_norm --> ts_window --> ts_models
    text --> text_prep --> text_token --> text_vocab --> text_vector --> text_embed --> text_models
```

Sources: [chapter10_dl-for-timeseries.ipynb:12-28](), [chapter11_part01_introduction.ipynb:12-35]()

## Time Series Processing

Time series processing focuses on analyzing and predicting sequential numerical data with temporal dependencies.

### Data Preparation

The repository demonstrates time series processing with the Jena Climate dataset, which contains weather measurements recorded every 10 minutes over several years.

#### Loading and Preprocessing

The time series workflow begins with:
1. Loading raw data
2. Parsing into numerical arrays
3. Normalizing values
4. Creating windowed samples

```python
# Data normalization for time series
mean = raw_data[:num_train_samples].mean(axis=0)
raw_data -= mean
std = raw_data[:num_train_samples].std(axis=0)
raw_data /= std
```

Sources: [chapter10_dl-for-timeseries.ipynb:39-204]()

#### Windowing with TensorFlow's Dataset API

The repository uses `keras.utils.timeseries_dataset_from_array` to create windowed samples for training:

```mermaid
flowchart LR
    raw["Raw Time Series"]
    window["Windowed Samples"]
    batch["Dataset Batches"]
    model["Sequence Model"]

    subgraph "Windowing Process"
        direction TB
        inseq["Input Sequence<br>t-n to t-1"]
        target["Target Value<br>at time t+d"]
    end

    raw -->|"sampling_rate,<br>sequence_length"| window
    window -->|"batch_size"| batch
    batch --> model
    
    style inseq fill:#f9f9f9,stroke:#333
    style target fill:#f9f9f9,stroke:#333
```

Key parameters for time series windowing:
- `sampling_rate`: Interval between consecutive time steps
- `sequence_length`: Number of time steps in each input sequence
- `delay`: Prediction horizon (how far ahead to predict)

Sources: [chapter10_dl-for-timeseries.ipynb:213-277]()

### Time Series Model Architectures

The repository implements several architectures for time series forecasting:

| Model Type | Architecture | Features |
|------------|--------------|----------|
| Dense Network | Flattened input → Dense layers | Simple baseline |
| 1D Convolutional | Conv1D → MaxPooling → GlobalAveragePooling | Captures local patterns |
| SimpleRNN | Basic recurrent layer | Memory of past states |
| LSTM | Long Short-Term Memory cells | Better at capturing long-term dependencies |
| GRU | Gated Recurrent Units | Simplified gating mechanism |
| Stacked RNN | Multiple recurrent layers | Hierarchical feature extraction |
| Bidirectional | Forward + backward recurrent layers | Captures context from both directions |

Sources: [chapter10_dl-for-timeseries.ipynb:350-796]()

### Recurrent Neural Networks

Recurrent Neural Networks (RNNs) maintain internal state that gets updated with each element in a sequence, making them ideal for sequential data.

```mermaid
flowchart LR
    subgraph "Simple RNN Cell"
        direction TB
        input["Input x_t"] --> combine
        prev["Previous State h_t-1"] --> combine["Combine<br>tanh(Wx_t + Uh_t-1 + b)"]
        combine --> output["Output h_t"]
        output -.-> prev
    end
    
    subgraph "LSTM Cell"
        direction TB
        i_gate["Input Gate<br>i_t"]
        f_gate["Forget Gate<br>f_t"]
        o_gate["Output Gate<br>o_t"]
        c_tilde["Candidate<br>c̃_t"]
        c_t["Cell State<br>c_t"]
        h_t["Hidden State<br>h_t"]
    end
```

The repository includes a NumPy implementation of a simple RNN to demonstrate the core concept:

```python
# Core RNN computation (simplified)
output_t = np.tanh(np.dot(W, input_t) + np.dot(U, state_t) + b)
state_t = output_t  # Update state for next time step
```

Sources: [chapter10_dl-for-timeseries.ipynb:512-547]()

#### Advanced RNN Techniques

1. **Recurrent Dropout** - Regularization technique specific to recurrent connections
2. **Stacking RNN Layers** - Multiple layers for increased model capacity
3. **Bidirectional Processing** - Process sequences both forward and backward

```python
# Bidirectional LSTM example
inputs = keras.Input(shape=(sequence_length, raw_data.shape[-1]))
x = layers.Bidirectional(layers.LSTM(16))(inputs)
outputs = layers.Dense(1)(x)
```

Sources: [chapter10_dl-for-timeseries.ipynb:654-795]()

## Text Processing

Text processing requires special techniques to transform raw text into numerical formats suitable for deep learning models.

### Preprocessing Pipeline

```mermaid
flowchart LR
    raw["Raw Text"] --> clean["Text Cleaning<br>Standardization"]
    clean --> token["Tokenization<br>Words/Characters"]
    token --> vocab["Vocabulary Building"]
    vocab --> encoding["Integer Encoding"]
    encoding --> vectorize["TextVectorization"]
    vectorize --> ml["Machine Learning Model"]
```

Sources: [chapter11_part01_introduction.ipynb:36-250]()

### Text Standardization and Tokenization

Text standardization typically includes:
- Converting to lowercase
- Removing punctuation
- Handling special characters

Tokenization splits text into meaningful units:
- Words (most common)
- Characters
- Subword units

The repository uses TensorFlow's `TextVectorization` layer to handle these preprocessing steps:

```python
# TextVectorization configuration
text_vectorization = TextVectorization(
    max_tokens=20000,
    output_mode="int",
    output_sequence_length=max_length,
)
text_vectorization.adapt(text_only_train_ds)
```

Sources: [chapter11_part01_introduction.ipynb:83-146](), [chapter11_part02_sequence-models.ipynb:107-134]()

### Text Representation Approaches

The repository demonstrates two main approaches for text representation:

1. **Bag-of-Words (Set-based)** - Text as counts/presence of words, ignoring order
   - Binary encoding (word present/absent)
   - Count-based encoding (frequency of each word)
   - TF-IDF weighting (term frequency-inverse document frequency)

2. **Sequence Models** - Preserves word order for capturing contextual relationships
   - Integer sequences representing tokens
   - Word embeddings to capture semantic relationships

Sources: [chapter11_part01_introduction.ipynb:251-723](), [chapter11_part02_sequence-models.ipynb:18-164]()

### Word Embeddings

Word embeddings are dense vector representations of words that capture semantic relationships.

```mermaid
flowchart LR
    tokens["Integer Tokens<br>[4, 20, 63, 8]"] --> embed["Embedding Layer<br>Lookup Table"]
    embed --> vectors["Word Vectors<br>[4×256] Matrix"]
    
    subgraph "Embedding Space"
        direction TB
        word1["'king'"]
        word2["'queen'"]
        word3["'man'"]
        word4["'woman'"]
    end
    
    vectors --> rnn["RNN/LSTM Layer"]
```

The repository implements word embeddings in two ways:

1. **Learned embeddings** - Trained from scratch during model training
   ```python
   # Embedding layer with learned weights
   embedded = layers.Embedding(
       input_dim=max_tokens, 
       output_dim=256
   )(inputs)
   ```

2. **Pre-trained embeddings** - Using GloVe embeddings for transfer learning
   ```python
   # Using pre-trained GloVe embeddings
   embedding_layer = layers.Embedding(
       max_tokens,
       embedding_dim,
       embeddings_initializer=keras.initializers.Constant(embedding_matrix),
       trainable=False,
       mask_zero=True,
   )
   ```

Sources: [chapter11_part02_sequence-models.ipynb:198-229](), [chapter11_part02_sequence-models.ipynb:320-410]()

### Padding and Masking

Sequence models require inputs of uniform length, which is handled through:

1. **Padding** - Adding placeholder values (typically zeros) to shorter sequences
2. **Masking** - Telling the model to ignore padded values during computation

```python
# Embedding layer with masking enabled
embedded = layers.Embedding(
    input_dim=max_tokens, 
    output_dim=256, 
    mask_zero=True
)(inputs)
```

Sources: [chapter11_part02_sequence-models.ipynb:274-311]()

## Sequence Model Applications

The repository demonstrates sequence processing with two main applications:

### Temperature Forecasting

A time series forecasting task using the Jena Climate dataset to predict temperature based on previous measurements.

Models compared:
- Dense (baseline)
- 1D Convolutional
- Simple RNN
- LSTM
- GRU
- Stacked GRU with dropout
- Bidirectional LSTM

Sources: [chapter10_dl-for-timeseries.ipynb:35-796]()

### Sentiment Analysis

A text classification task using the IMDB movie reviews dataset to predict positive/negative sentiment.

Models implemented:
- One-hot encoded sequences with Bidirectional LSTM
- Learned word embeddings with LSTM
- Masked embedding layers for variable-length sequences
- Pre-trained GloVe embeddings with Bidirectional LSTM

Sources: [chapter11_part01_introduction.ipynb:267-723](), [chapter11_part02_sequence-models.ipynb:30-447]()

## Best Practices and Considerations

When working with sequence data, consider:

1. **Data Preprocessing**
   - Normalization is critical for time series
   - Text requires careful tokenization and vocabulary management
   - Sequence padding and masking for variable-length inputs

2. **Model Selection**
   - Simpler models (Dense, CNN) may work well for short-term patterns
   - LSTM/GRU better for capturing long-term dependencies
   - Bidirectional models improve performance when future context is available during training

3. **Regularization**
   - Recurrent dropout for RNNs (different from standard dropout)
   - Early stopping to prevent overfitting

4. **Training Efficiency**
   - Consider sequence length and batch size carefully
   - Use `cache()` for dataset efficiency

Sources: [chapter10_dl-for-timeseries.ipynb:657-701](), [chapter11_part02_sequence-models.ipynb:292-311]()

---

# Page: Sequence Models for Text

# Sequence Models for Text

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter11_part01_introduction.ipynb](chapter11_part01_introduction.ipynb)
- [chapter11_part02_sequence-models.ipynb](chapter11_part02_sequence-models.ipynb)

</details>



## Purpose and Scope

This document describes the implementation and application of sequence models for text processing in deep learning. It focuses on RNN-based architectures and word embedding techniques to capture sequential patterns in text data, particularly for sentiment analysis tasks. This page covers the specific implementations in the repository, including basic sequence models with one-hot encoding, word embeddings, and pre-trained embeddings.

For information about text preprocessing fundamentals and bag-of-words approaches, see [Sequence Processing](#4). For details on the more advanced Transformer architecture, see [Transformer Architecture](#4.2).

## Overview of Sequence Models for Text

Sequence models process text as ordered sequences of tokens, preserving word order information unlike bag-of-words approaches. This sequential nature is crucial for capturing language patterns where meaning depends on word order and context.

```mermaid
flowchart TD
    subgraph "Text Processing Pipeline"
        raw_text["Raw Text"] --> preprocessing["Text Preprocessing"]
        preprocessing --> tokenization["Tokenization"]
        tokenization --> vectorization["TextVectorization Layer"]
        vectorization --> sequence_rep["Sequence Representation"]
        sequence_rep --> sequence_model["Sequence Model (LSTM/GRU)"]
        sequence_model --> output["Task Output (e.g., Sentiment)"]
    end

    subgraph "Sequence Representation Methods"
        one_hot["One-hot Encoding"] --> sequence_rep
        embedding["Word Embeddings"] --> sequence_rep
        pretrained["Pre-trained Embeddings"] --> sequence_rep
    end
```

Sources: [chapter11_part02_sequence-models.ipynb:17-29](), [chapter11_part02_sequence-models.ipynb:137-142]()

## Sequence Model Architecture

The fundamental architecture used for text sequences in this repository is based on recurrent neural networks, specifically Bidirectional LSTM networks. These models can process variable-length text sequences and capture contextual information in both directions.

```mermaid
flowchart LR
    subgraph "Sequence Model Architecture"
        input["Input Sequence<br>(token indices)"] --> embed["Embedding Layer<br>or One-hot Encoding"]
        embed --> biLSTM["Bidirectional LSTM<br>Layer"]
        biLSTM --> dropout["Dropout<br>(0.5)"]
        dropout --> dense["Dense Layer<br>(sigmoid)"]
        dense --> output["Output<br>(Sentiment Score)"]
    end
```

Sources: [chapter11_part02_sequence-models.ipynb:142-164](), [chapter11_part02_sequence-models.ipynb:246-256]()

## Implementing Sequence Models

### Dataset Preparation

The examples use the IMDB movie reviews dataset for sentiment analysis, which contains positive and negative movie reviews.

```mermaid
flowchart TD
    subgraph "IMDB Dataset Preparation"
        download["Download IMDB Dataset"] --> split["Split Train/Val/Test"]
        split --> create_ds["Create TensorFlow Datasets"]
        create_ds --> text_only["Extract Text-Only Dataset"]
        text_only --> vectorize["Vectorize Text"]
    end
```

Sources: [chapter11_part02_sequence-models.ipynb:35-50](), [chapter11_part02_sequence-models.ipynb:58-94]()

### Text Vectorization

The `TextVectorization` layer converts raw text into integer sequences suitable for input to sequence models:

```python
max_length = 600
max_tokens = 20000
text_vectorization = layers.TextVectorization(
    max_tokens=max_tokens,
    output_mode="int",
    output_sequence_length=max_length,
)
```

This layer standardizes text, tokenizes it, and converts tokens to integer indices based on a vocabulary built from the training data.

Sources: [chapter11_part02_sequence-models.ipynb:102-134]()

### One-hot Encoding Approach

The first approach uses one-hot encoding to represent each token in the sequence:

```mermaid
flowchart TD
    subgraph "One-hot Encoded Sequence Model"
        inputs["Integer Inputs"] --> one_hot["tf.one_hot()"]
        one_hot --> biLSTM["Bidirectional LSTM"]
        biLSTM --> dropout["Dropout Layer"]
        dropout --> output["Dense Layer (sigmoid)"]
    end
```

Implementation:
```
inputs = keras.Input(shape=(None,), dtype="int64")
embedded = tf.one_hot(inputs, depth=max_tokens)
x = layers.Bidirectional(layers.LSTM(32))(embedded)
x = layers.Dropout(0.5)(x)
outputs = layers.Dense(1, activation="sigmoid")(x)
model = keras.Model(inputs, outputs)
```

This approach transforms each integer token into a one-hot vector with a size equal to the vocabulary size, resulting in a sparse representation.

Sources: [chapter11_part02_sequence-models.ipynb:142-164](), [chapter11_part02_sequence-models.ipynb:172-190]()

### Word Embeddings Approach

The second approach uses trainable word embeddings to represent tokens as dense vectors:

```mermaid
flowchart TD
    subgraph "Word Embedding Sequence Model"
        inputs["Integer Inputs"] --> embedding["Embedding Layer<br>(trainable)"]
        embedding --> biLSTM["Bidirectional LSTM"]
        biLSTM --> dropout["Dropout Layer"]
        dropout --> output["Dense Layer (sigmoid)"]
    end
```

Implementation:
```
inputs = keras.Input(shape=(None,), dtype="int64")
embedded = layers.Embedding(input_dim=max_tokens, output_dim=256)(inputs)
x = layers.Bidirectional(layers.LSTM(32))(embedded)
x = layers.Dropout(0.5)(x)
outputs = layers.Dense(1, activation="sigmoid")(x)
model = keras.Model(inputs, outputs)
```

Word embeddings learn to map tokens to dense vector representations that capture semantic relationships between words, often resulting in better model performance compared to one-hot encoding.

Sources: [chapter11_part02_sequence-models.ipynb:199-265]()

## Padding and Masking

When processing text sequences of variable lengths, padding and masking are used to handle the varying lengths efficiently:

```mermaid
flowchart LR
    subgraph "Padding and Masking"
        var_seq["Variable-length<br>Sequences"] --> pad["Add Padding<br>Tokens"]
        pad --> mask["Apply Mask<br>(mask_zero=True)"]
        mask --> embedding["Embedding Layer"]
        embedding --> lstm["LSTM Layer<br>(ignores masked tokens)"]
    end
```

By setting `mask_zero=True` in the Embedding layer, tokens with index 0 (padding tokens) are ignored during model training and inference:

```python
embedded = layers.Embedding(
    input_dim=max_tokens, output_dim=256, mask_zero=True)(inputs)
```

This allows the model to focus only on the actual content in each sequence, regardless of the sequence length.

Sources: [chapter11_part02_sequence-models.ipynb:273-312]()

## Using Pre-trained Word Embeddings

The repository demonstrates using pre-trained GloVe word embeddings to improve model performance:

```mermaid
flowchart TD
    subgraph "Pre-trained Embeddings Process"
        glove["Download GloVe<br>Embeddings"] --> parse["Parse GloVe File"]
        parse --> create_matrix["Create Embedding<br>Matrix"]
        create_matrix --> embedding_layer["Initialize Embedding<br>Layer with Matrix"]
        embedding_layer --> freeze["Freeze Embedding<br>Weights (trainable=False)"]
    end
```

The process involves:
1. Loading pre-trained GloVe embeddings
2. Creating an embedding matrix matching the model's vocabulary
3. Initializing the Embedding layer with this matrix
4. Setting `trainable=False` to keep the pre-trained weights fixed

```python
embedding_layer = layers.Embedding(
    max_tokens,
    embedding_dim,
    embeddings_initializer=keras.initializers.Constant(embedding_matrix),
    trainable=False,
    mask_zero=True,
)
```

Using pre-trained embeddings can improve model performance, especially with limited training data, as they incorporate semantic knowledge learned from large text corpora.

Sources: [chapter11_part02_sequence-models.ipynb:320-446]()

## Model Training and Evaluation

All sequence models are trained in a similar manner:

```python
model.compile(optimizer="rmsprop",
              loss="binary_crossentropy",
              metrics=["accuracy"])

callbacks = [
    keras.callbacks.ModelCheckpoint("model_name.keras",
                                    save_best_only=True)
]

model.fit(train_ds, validation_data=val_ds, epochs=10, callbacks=callbacks)
```

The binary crossentropy loss function is appropriate for the binary sentiment classification task. A ModelCheckpoint callback saves the best model version based on validation performance.

Sources: [chapter11_part02_sequence-models.ipynb:183-189](), [chapter11_part02_sequence-models.ipynb:258-264](), [chapter11_part02_sequence-models.ipynb:440-446]()

## Performance Comparison

The repository implements and compares several sequence model variants:

| Model Approach | Key Components | Advantages |
|----------------|----------------|------------|
| One-hot Encoding | Bidirectional LSTM, tf.one_hot | Simple implementation, no embedding parameters |
| Word Embeddings | Embedding layer, Bidirectional LSTM | More efficient, learns semantic relationships |
| Word Embeddings + Masking | Embedding(mask_zero=True), Bidirectional LSTM | Handles variable length efficiently |
| Pre-trained GloVe | Fixed pre-trained embeddings, Bidirectional LSTM | Leverages external semantic knowledge |

The pre-trained GloVe embeddings approach typically achieves the best performance by combining the benefits of dense embeddings with semantic information learned from large external datasets.

Sources: [chapter11_part02_sequence-models.ipynb:172-312](), [chapter11_part02_sequence-models.ipynb:429-446]()

---

# Page: Transformer Architecture

# Transformer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter11_part03_transformer.ipynb](chapter11_part03_transformer.ipynb)

</details>



## Purpose and Scope

This document provides a detailed technical overview of the Transformer architecture implementation in the Deep Learning with Python repository. It focuses on the core components of transformers including self-attention mechanisms, multi-head attention, and positional encoding. The document also covers the practical implementation of a Transformer encoder for text classification tasks.

For information about sequence-to-sequence learning with transformers, see [Sequence-to-Sequence Learning](#4.3). For transformer-based text generation, see [Text Generation](#5.1).

## Self-Attention Mechanism

The foundation of the Transformer architecture is the self-attention mechanism. Self-attention allows the model to weigh the importance of different words in a sequence when encoding each word, regardless of their positions. This solves the long-range dependency problem that traditional sequence models like RNNs struggle with.

### Query-Key-Value (QKV) Model

In the implementation, self-attention is generalized through the Query-Key-Value model:

```mermaid
flowchart LR
    subgraph "Self-Attention Mechanism"
        I["Input Sequence"] --> Q["Query Transformation"]
        I --> K["Key Transformation"]
        I --> V["Value Transformation"]
        Q & K --> S["Compute Attention Scores"]
        S & V --> W["Weighted Sum (Attention Output)"]
    end
```

The process works as follows:
1. The input sequence is projected into three different spaces: queries, keys, and values
2. Attention scores are computed by measuring the compatibility between queries and keys
3. These scores are normalized using softmax to get attention weights
4. The output is a weighted sum of values, where the weights are the attention scores

Sources: [chapter11_part03_transformer.ipynb:184-205]()

## Multi-Head Attention

The Transformer architecture uses multiple attention heads in parallel, allowing the model to focus on different aspects of the input sequence simultaneously.

```mermaid
flowchart TD
    subgraph "MultiHeadAttention Layer"
        I["Input Sequence"] --> SPLIT["Split into Multiple Heads"]
        SPLIT --> H1["Head 1"]
        SPLIT --> H2["Head 2"]
        SPLIT --> HN["..."]
        H1 & H2 & HN --> CAT["Concatenate"]
        CAT --> OUT["Output"]
    end
```

In the implementation, the `MultiHeadAttention` layer from Keras is used:

```mermaid
classDiagram
    class MultiHeadAttention {
        +num_heads
        +key_dim
        +call(query, key, value, attention_mask)
    }
    
    class TransformerEncoder {
        +embed_dim
        +dense_dim
        +num_heads
        +attention: MultiHeadAttention
        +dense_proj: Sequential
        +layernorm_1: LayerNormalization
        +layernorm_2: LayerNormalization
        +call(inputs, mask)
    }
    
    TransformerEncoder --> MultiHeadAttention: uses
```

In the code, multi-head attention is initialized with:
```python
self.attention = layers.MultiHeadAttention(
    num_heads=num_heads, key_dim=embed_dim)
```

Sources: [chapter11_part03_transformer.ipynb:184-192]()

## Transformer Encoder Architecture

The Transformer encoder combines multi-head self-attention with feed-forward neural networks, layer normalization, and residual connections.

```mermaid
flowchart TD
    subgraph "Transformer Encoder"
        I["Input"] --> MHA["Multi-Head Attention"]
        I --> ADD1["Add"]
        MHA --> ADD1
        ADD1 --> LN1["Layer Normalization"]
        LN1 --> FFN["Feed-Forward Network"]
        LN1 --> ADD2["Add"]
        FFN --> ADD2
        ADD2 --> LN2["Layer Normalization"]
        LN2 --> O["Output"]
    end
```

### Implementation in Keras

The `TransformerEncoder` is implemented as a custom layer in the codebase:

```mermaid
flowchart LR
    subgraph "TransformerEncoder Layer"
        direction TB
        inputs["inputs"] --> attn["self.attention(inputs, inputs, attention_mask)"]
        inputs --> add1["Add"]
        attn --> add1
        add1 --> ln1["self.layernorm_1"]
        ln1 --> dense["self.dense_proj"]
        ln1 --> add2["Add"]
        dense --> add2
        add2 --> ln2["self.layernorm_2"]
        ln2 --> outputs["outputs"]
    end
```

Key components:
1. Multi-head self-attention mechanism
2. Two feed-forward layers (`dense_proj`)
3. Layer normalization
4. Residual connections (adding the input to the output of a sub-layer)

Sources: [chapter11_part03_transformer.ipynb:184-216]()

## Positional Encoding

Since the attention mechanism doesn't inherently consider the position of tokens in a sequence, positional encoding is added to inject this information.

```mermaid
flowchart LR
    subgraph "PositionalEmbedding Layer"
        inputs["Token IDs"] --> token_emb["Token Embeddings"]
        pos["Position Indices"] --> pos_emb["Position Embeddings"]
        token_emb --> add["Add"]
        pos_emb --> add
        add --> outputs["Positional Embeddings"]
    end
```

The implementation creates a custom `PositionalEmbedding` layer that:
1. Embeds each token ID using a token embedding layer
2. Generates position indices (0, 1, 2, ...) based on sequence length
3. Embeds these positions using a position embedding layer
4. Adds the token embeddings and position embeddings

This layer also handles masking for padding tokens.

Sources: [chapter11_part03_transformer.ipynb:307-336]()

## Complete Transformer for Text Classification

The complete Transformer model for text classification combines all the components described above.

```mermaid
flowchart TD
    subgraph "Text Classification Transformer"
        inputs["Input Tokens"] --> pos_emb["PositionalEmbedding Layer"]
        pos_emb --> trans_enc["TransformerEncoder Layer"]
        trans_enc --> pool["GlobalMaxPooling1D"]
        pool --> drop["Dropout(0.5)"]
        drop --> dense["Dense Layer (sigmoid)"]
        dense --> outputs["Classification Output"]
    end
```

### Model Configuration

| Component | Parameter | Value |
|-----------|-----------|-------|
| Vocabulary | Size | 20,000 |
| Sequence | Length | 600 |
| Embedding | Dimension | 256 |
| Attention | Number of Heads | 2 |
| Feed-Forward | Dense Dimension | 32 |
| Output | Activation | sigmoid |

The model is compiled with:
- Optimizer: RMSprop
- Loss: Binary Cross-Entropy
- Metrics: Accuracy

Sources: [chapter11_part03_transformer.ipynb:364-392]()

## Implementation Workflow

The overall workflow for implementing and training the Transformer model for text classification follows these steps:

```mermaid
flowchart LR
    subgraph "Transformer Implementation Workflow"
        data["Prepare IMDb Dataset"] --> vector["TextVectorization"]
        vector --> pos_emb["PositionalEmbedding Layer"]
        pos_emb --> trans_enc["TransformerEncoder Layer"]
        trans_enc --> pool["GlobalPooling"]
        pool --> classifier["Classification Layers"]
        classifier --> train["Train Model"]
        train --> eval["Evaluate Performance"]
    end
```

Implementation details:
1. Data preparation: Loading and splitting the IMDb dataset
2. Text vectorization: Converting text to integer token sequences
3. Model definition: Creating the Transformer-based classification architecture
4. Training: Using binary cross-entropy loss and RMSprop optimizer
5. Evaluation: Testing on the held-out test set

Sources: [chapter11_part03_transformer.ipynb:66-120](), [chapter11_part03_transformer.ipynb:364-392]()

## Model Performance

The Transformer-based model achieves strong performance on the IMDb sentiment analysis task. The model with positional embeddings generally outperforms simpler text classification approaches, particularly for long or complex text sequences where understanding the relationships between words is important.

The model is evaluated on a test set with an accuracy metric, allowing comparison with other model architectures.

Sources: [chapter11_part03_transformer.ipynb:380-392]()

---

# Page: Sequence-to-Sequence Learning

# Sequence-to-Sequence Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter11_part04_sequence-to-sequence-learning.ipynb](chapter11_part04_sequence-to-sequence-learning.ipynb)

</details>



## Purpose and Scope

This document explains sequence-to-sequence (seq2seq) learning implementations in the Deep Learning with Python codebase. Seq2seq learning is a technique for handling tasks where both input and output are sequences that may have different lengths, such as machine translation, text summarization, and chatbots.

This page focuses specifically on:
- How seq2seq architectures are structured and implemented
- RNN-based seq2seq models using GRU units
- Transformer-based seq2seq models
- A practical machine translation example (English to Spanish)

For information about simpler sequence models, see [Sequence Models for Text](#4.1). For details on the Transformer architecture itself, see [Transformer Architecture](#4.2).

## Core Architecture Concepts

Sequence-to-sequence models typically follow an encoder-decoder architecture pattern where the encoder processes the input sequence into a representation that the decoder then uses to generate the output sequence.

### Sequence-to-Sequence Architecture

```mermaid
graph LR
    subgraph "Encoder-Decoder Architecture"
        subgraph "Encoder"
            input["Input Sequence"] --> enc["Encoder Processing"]
            enc --> rep["Internal Representation"]
        end
        
        subgraph "Decoder"
            rep --> dec["Decoder Processing"]
            start["[start] token"] --> dec
            dec --> output["Output Sequence"]
        end
    end
```

Sources: [chapter11_part04_sequence-to-sequence-learning.ipynb:227-230](), [chapter11_part04_sequence-to-sequence-learning.ipynb:250-256]()

## Machine Translation Dataset

The codebase demonstrates seq2seq learning using a Spanish-English translation dataset. The data preparation process involves:

1. Loading paired English-Spanish sentences
2. Adding special tokens to Spanish sentences (`[start]` and `[end]`)
3. Splitting data into train/validation/test sets
4. Vectorizing text using `TextVectorization` layers

```mermaid
flowchart TD
    data["Spanish-English Dataset"] --> load["Load text_pairs"]
    load --> add_tokens["Add [start]/[end] tokens"]
    add_tokens --> split["Train/Val/Test Split"]
    split --> vectorize["Text Vectorization"]
    vectorize --> format["Format Dataset for Training"]
    
    subgraph "Dataset Format"
        eng_vec["Tokenized English Text"]
        spa_vec["Tokenized Spanish Text"]
        target["Target (Shifted Spanish)"]
    end
```

Sources: [chapter11_part04_sequence-to-sequence-learning.ipynb:49-57](), [chapter11_part04_sequence-to-sequence-learning.ipynb:80-86](), [chapter11_part04_sequence-to-sequence-learning.ipynb:124-138](), [chapter11_part04_sequence-to-sequence-learning.ipynb:160-178]()

### Key Dataset Processing Details

| Component | Description |
|-----------|-------------|
| Special tokens | `[start]` and `[end]` added to target sequences |
| Text vectorization | Custom preprocessing and tokenization |
| Sequence format | Input: English text, Target: Spanish text (shifted by one position) |
| Vocabulary size | 15,000 tokens for both languages |
| Sequence length | 20 tokens for source, 21 for target (to account for end token) |

Sources: [chapter11_part04_sequence-to-sequence-learning.ipynb:112-138]()

## RNN-based Sequence-to-Sequence Model

The first implementation uses recurrent neural networks (specifically GRUs) for the encoder-decoder architecture.

```mermaid
graph TD
    subgraph "RNN-based Seq2Seq Model"
        subgraph "Encoder"
            source["source: Input(shape=(None,))"] --> embedding1["Embedding(vocab_size, embed_dim)"]
            embedding1 --> bidirectional["Bidirectional(GRU(latent_dim))"]
            bidirectional --> encoded_source["encoded_source: Context Vector"]
        end
        
        subgraph "Decoder"
            past_target["past_target: Input(shape=(None,))"] --> embedding2["Embedding(vocab_size, embed_dim)"]
            embedding2 --> decoder_gru["GRU(latent_dim, return_sequences=True)"]
            encoded_source -- "initial_state" --> decoder_gru
            decoder_gru --> dropout["Dropout(0.5)"]
            dropout --> dense["Dense(vocab_size, 'softmax')"]
            dense --> target_next_step["target_next_step: Token Predictions"]
        end
    end
```

Sources: [chapter11_part04_sequence-to-sequence-learning.ipynb:227-230](), [chapter11_part04_sequence-to-sequence-learning.ipynb:250-256]()

### RNN-based Model Architecture Details

The RNN-based model uses:
- Embedding dimensions: 256
- Latent dimensions: 1024
- Bidirectional GRU for encoder (with sum merge mode)
- Unidirectional GRU for decoder
- Dropout rate: 0.5
- Initial state transfer from encoder to decoder

Sources: [chapter11_part04_sequence-to-sequence-learning.ipynb:224-230](), [chapter11_part04_sequence-to-sequence-learning.ipynb:250-256]()

### Translation Inference Process (RNN)

For actual translation, the model generates target tokens one by one in an autoregressive manner:

```mermaid
flowchart TD
    input["English Input Sentence"] --> vectorize["Vectorize with source_vectorization"]
    vectorize --> init["Initialize with [start] token"]
    
    subgraph "Autoregressive Generation Loop"
        init --> loop["For i in range(max_length)"]
        loop --> current["Vectorize Current Spanish Sequence"]
        current --> predict["Predict Next Token with seq2seq_rnn"]
        predict --> select["Select Token with Highest Probability"]
        select --> append["Append Token to Decoded Sentence"]
        append --> check{"Is token [end]?"}
        check -- "No" --> loop
        check -- "Yes" --> final["Return Complete Translation"]
    end
```

Sources: [chapter11_part04_sequence-to-sequence-learning.ipynb:304-317]()

## Transformer-based Sequence-to-Sequence Model

The second implementation uses the Transformer architecture, which replaces recurrent connections with self-attention mechanisms.

```mermaid
graph TD
    subgraph "Transformer-based Seq2Seq Model"
        encoder_inputs["encoder_inputs: Input(...)"] --> pos_embed1["PositionalEmbedding"]
        pos_embed1 --> transformer_enc["TransformerEncoder"]
        transformer_enc --> encoder_outputs["encoder_outputs"]
        
        decoder_inputs["decoder_inputs: Input(...)"] --> pos_embed2["PositionalEmbedding"]
        pos_embed2 --> transformer_dec["TransformerDecoder"]
        encoder_outputs --> transformer_dec
        transformer_dec --> dropout["Dropout(0.5)"]
        dropout --> dense["Dense(vocab_size, 'softmax')"]
        dense --> decoder_outputs["decoder_outputs"]
    end
```

Sources: [chapter11_part04_sequence-to-sequence-learning.ipynb:454-483](), [chapter11_part04_sequence-to-sequence-learning.ipynb:502-515]()

### TransformerDecoder Implementation

The `TransformerDecoder` is a key custom component that implements the decoder portion of the Transformer architecture:

```mermaid
graph TD
    subgraph "TransformerDecoder.call Method Flow"
        inputs["decoder inputs"] --> mask["get_causal_attention_mask()"]
        mask --> self_attn["Self-Attention (attention_1)"]
        inputs --> self_attn
        self_attn --> add1["+ inputs (residual)"]
        add1 --> norm1["LayerNormalization (layernorm_1)"]
        
        norm1 --> cross_attn["Cross-Attention (attention_2)"]
        encoder_outputs["encoder_outputs"] --> cross_attn
        cross_attn --> add2["+ norm1 output (residual)"]
        add2 --> norm2["LayerNormalization (layernorm_2)"]
        
        norm2 --> ffn["Feed-Forward Network (dense_proj)"]
        ffn --> add3["+ norm2 output (residual)"]
        add3 --> norm3["LayerNormalization (layernorm_3)"]
        norm3 --> output["decoder output"]
    end
```

Sources: [chapter11_part04_sequence-to-sequence-learning.ipynb:362-425]()

### Key Transformer Components

| Component | Description |
|-----------|-------------|
| `PositionalEmbedding` | Combines token embeddings with position embeddings |
| `TransformerDecoder` | Implements masked self-attention and cross-attention with encoder |
| `get_causal_attention_mask()` | Creates a triangular mask to prevent looking at future tokens |
| Residual connections | Each sublayer has a residual (skip) connection |
| Layer normalization | Applied after each residual connection |

Sources: [chapter11_part04_sequence-to-sequence-learning.ipynb:362-425](), [chapter11_part04_sequence-to-sequence-learning.ipynb:454-482]()

### Model Architecture Details

The Transformer-based model uses:
- Embedding dimensions: 256
- Dense dimensions (FFN): 2048
- Number of attention heads: 8
- Dropout rate: 0.5

Sources: [chapter11_part04_sequence-to-sequence-learning.ipynb:502-515]()

### Translation Inference Process (Transformer)

The Transformer model uses a similar autoregressive process for translation, but with its own architecture:

```mermaid
flowchart TD
    input["English Input Sentence"] --> vectorize["Vectorize with source_vectorization"]
    vectorize --> init["Initialize with [start] token"]
    
    subgraph "Autoregressive Generation Loop"
        init --> loop["For i in range(max_length)"]
        loop --> current["Vectorize Current Spanish Sequence (excluding last token)"]
        current --> predict["Predict Next Token with transformer model"]
        predict --> select["Select Token with Highest Probability"]
        select --> append["Append Token to Decoded Sentence"]
        append --> check{"Is token [end]?"}
        check -- "No" --> loop
        check -- "Yes" --> final["Return Complete Translation"]
    end
```

Sources: [chapter11_part04_sequence-to-sequence-learning.ipynb:564-577]()

## Comparison of Approaches

| Feature | RNN-based Model | Transformer-based Model |
|---------|-----------------|-------------------------|
| Architecture | GRUs with state transfer | Self-attention mechanisms |
| Context handling | Fixed-length context vector | Direct attention to any input token |
| Parallelization | Sequential processing | Highly parallelizable |
| Training | Simpler, faster convergence | Requires more data but higher ceiling |
| Inference mechanism | Similar autoregressive process | Similar autoregressive process |

Sources: [chapter11_part04_sequence-to-sequence-learning.ipynb:304-317](), [chapter11_part04_sequence-to-sequence-learning.ipynb:564-577]()

## Usage Example

The sequence-to-sequence implementations are demonstrated through an English-to-Spanish translation task. The implementation allows for:

1. Loading and preprocessing paired translation data
2. Building and training both RNN and Transformer models
3. Using the trained models to translate new English sentences to Spanish

Both approaches follow a similar overall process but with their respective architectural differences in how information flows from encoder to decoder.

Sources: [chapter11_part04_sequence-to-sequence-learning.ipynb:49-70](), [chapter11_part04_sequence-to-sequence-learning.ipynb:276-324](), [chapter11_part04_sequence-to-sequence-learning.ipynb:535-585]()

---

# Page: Time Series Forecasting

# Time Series Forecasting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter10_dl-for-timeseries.ipynb](chapter10_dl-for-timeseries.ipynb)

</details>



## Purpose and Scope

This document explains time series forecasting techniques using deep learning as implemented in the Deep Learning with Python repository. It covers data processing for time series tasks, forecasting models including non-machine learning baselines, and advanced recurrent neural network approaches. This documentation focuses specifically on numeric time series prediction rather than sequential text processing, which is covered in [Sequence Models for Text](#4.1).

## Understanding Time Series Data and Tasks

Time series forecasting involves predicting future values based on historical data points collected over time. The repository implements several approaches to this problem using a weather dataset.

### Types of Time Series Tasks

```mermaid
flowchart LR
    subgraph "Time Series Problem Types"
        univariate["Univariate Forecasting\n(predict single value)"]
        multivariate["Multivariate Forecasting\n(predict multiple values)"]
        classification["Time Series Classification\n(categorize sequences)"]
        anomaly["Anomaly Detection\n(identify outliers)"]
    end

    data["Time Series Data"] --> univariate
    data --> multivariate
    data --> classification
    data --> anomaly

    univariate --> temperature["Temperature Prediction\n(Implementation Example)"]
```

The main example in the repository implements univariate forecasting using the Jena climate dataset, predicting future temperature values from historical weather measurements.

Sources: [chapter10_dl-for-timeseries.ipynb:26-37]()

## Time Series Data Processing Pipeline

The repository demonstrates a complete data processing pipeline for time series forecasting:

```mermaid
flowchart TD
    subgraph "Data Preparation Flow"
        raw["Raw Time Series Data"] --> load["Load Data\nfrom CSV"]
        load --> inspect["Inspect Data\nColumns & Size"]
        inspect --> normalize["Normalize Data\nmean & std"]
        normalize --> window["Create Windows\ntimeseries_dataset_from_array()"]
        window --> split["Split Data\nTrain/Val/Test"]
    end
    
    subgraph "Data Structure"
        features["Features\n(14 Weather Measurements)"] --> samples["Samples\n(sequence_length=120)"]
        samples --> targets["Targets\n(Temperature Value)"]
    end
```

Sources: [chapter10_dl-for-timeseries.ipynb:61-79](), [chapter10_dl-for-timeseries.ipynb:189-203](), [chapter10_dl-for-timeseries.ipynb:244-277]()

### Data Loading and Inspection

The repository uses the Jena Climate dataset, which contains 14 different weather measurements recorded every 10 minutes for several years. The data is loaded from a CSV file and parsed into NumPy arrays for processing.

Sources: [chapter10_dl-for-timeseries.ipynb:61-79](), [chapter10_dl-for-timeseries.ipynb:98-105]()

### Normalization

Time series data is normalized by subtracting the mean and dividing by the standard deviation, calculated from the training portion to prevent data leakage.

```python
mean = raw_data[:num_train_samples].mean(axis=0)
raw_data -= mean
std = raw_data[:num_train_samples].std(axis=0)
raw_data /= std
```

Sources: [chapter10_dl-for-timeseries.ipynb:189-203]()

### Window Creation and Sampling

The repository uses `keras.utils.timeseries_dataset_from_array()` to efficiently create time windows from the sequential data. This function handles:
- Creating sequence windows of specified length
- Applying the desired sampling rate
- Correctly matching input sequences with target values
- Batching the data for model training

Key parameters used in the implementation:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `sampling_rate` | 6 | Sample every hour (original data is every 10 minutes) |
| `sequence_length` | 120 | Use 5 days of data (120 hours) to make predictions |
| `delay` | 143 | Predict 24 hours into the future |
| `batch_size` | 256 | Number of samples per gradient update |

Sources: [chapter10_dl-for-timeseries.ipynb:244-277]()

## Forecasting Models

The repository implements a progression of increasingly sophisticated models for time series forecasting.

```mermaid
flowchart TD
    subgraph "Forecasting Models"
        baseline["Common-Sense Baseline\n(Previous Value)"]
        dense["Dense Neural Network"]
        conv["1D Convolutional Network"]
        rnn["Recurrent Neural Networks"]
    end
    
    baseline --> dense
    dense --> conv
    conv --> rnn
    
    subgraph "RNN Variations"
        simple["SimpleRNN"]
        lstm["LSTM"]
        gru["GRU"]
        bidirectional["Bidirectional"]
        stacked["Stacked RNNs"]
    end
    
    rnn --> simple
    rnn --> lstm
    rnn --> gru
    rnn --> bidirectional
    rnn --> stacked
```

Sources: [chapter10_dl-for-timeseries.ipynb:318-340](), [chapter10_dl-for-timeseries.ipynb:358-389](), [chapter10_dl-for-timeseries.ipynb:427-459](), [chapter10_dl-for-timeseries.ipynb:477-504]()

### Non-Machine Learning Baseline

A simple but effective baseline is to predict that the future temperature will be the same as the current temperature. This serves as a reference point for evaluating more complex models.

```python
def evaluate_naive_method(dataset):
    total_abs_err = 0.
    samples_seen = 0
    for samples, targets in dataset:
        preds = samples[:, -1, 1] * std[1] + mean[1]
        total_abs_err += np.sum(np.abs(preds - targets))
        samples_seen += samples.shape[0]
    return total_abs_err / samples_seen
```

Sources: [chapter10_dl-for-timeseries.ipynb:318-340]()

### Feed-Forward Neural Network Approach

A simple dense neural network can learn patterns in time series data. The implementation flattens the input sequence and processes it through dense layers.

```mermaid
flowchart LR
    input["Input\n(sequence_length, features)"] --> flatten["Flatten Layer"]
    flatten --> dense["Dense(16, relu)"]
    dense --> output["Dense(1)\nOutput"]
```

Sources: [chapter10_dl-for-timeseries.ipynb:358-389]()

### 1D Convolutional Network

Convolutional networks can effectively capture local patterns and features in time series data. The implementation uses a stack of 1D convolutions with progressively smaller filter sizes.

```mermaid
flowchart LR
    input["Input\n(sequence_length, features)"] --> conv1["Conv1D(8, 24, relu)"]
    conv1 --> pool1["MaxPooling1D(2)"]
    pool1 --> conv2["Conv1D(8, 12, relu)"]
    conv2 --> pool2["MaxPooling1D(2)"]
    pool2 --> conv3["Conv1D(8, 6, relu)"]
    conv3 --> gap["GlobalAveragePooling1D"]
    gap --> output["Dense(1)\nOutput"]
```

Sources: [chapter10_dl-for-timeseries.ipynb:427-459]()

## Recurrent Neural Networks for Time Series

The repository provides an in-depth exploration of recurrent neural networks for time series forecasting, starting with basic concepts and advancing to sophisticated architectures.

### RNN Fundamentals

The core idea behind RNNs is maintaining a state that is updated at each time step. The repository includes a NumPy implementation showing this process:

```python
state_t = np.zeros((output_features,))
for input_t in inputs:
    output_t = np.tanh(np.dot(W, input_t) + np.dot(U, state_t) + b)
    successive_outputs.append(output_t)
    state_t = output_t
```

Sources: [chapter10_dl-for-timeseries.ipynb:521-547]()

### RNN Implementation in Keras

The repository demonstrates several ways to use recurrent layers in Keras:

```mermaid
flowchart TD
    subgraph "Keras RNN Configuration Options"
        input_shape["Input shape:\n(None, features) or (steps, features)"]
        return_seq["return_sequences:\nTrue - return all steps\nFalse - return only last step"]
        cell_type["Cell type:\nSimpleRNN, LSTM, GRU"]
        stacking["Layer stacking:\nRequires return_sequences=True\nfor intermediate layers"]
    end
```

#### RNN Cell Types

| Cell Type | Properties | Use Case |
|-----------|------------|----------|
| SimpleRNN | Basic recurrent unit | Short-term dependencies |
| LSTM | Long Short-Term Memory | Long-term dependencies, prevents vanishing gradients |
| GRU | Gated Recurrent Unit | Similar to LSTM but fewer parameters |

Sources: [chapter10_dl-for-timeseries.ipynb:574-649]()

### Basic LSTM Model

The repository implements a simple LSTM-based model for time series forecasting:

```mermaid
flowchart LR
    input["Input\n(sequence_length, features)"] --> lstm["LSTM(16)"]
    lstm --> output["Dense(1)\nOutput"]
```

Sources: [chapter10_dl-for-timeseries.ipynb:477-504]()

## Advanced RNN Techniques

The repository explores several advanced techniques to improve RNN performance on time series forecasting.

### Recurrent Dropout

To combat overfitting, the repository implements recurrent dropout, which applies dropout to the recurrent connections within RNN cells:

```python
layers.LSTM(32, recurrent_dropout=0.25)
```

This approach offers more effective regularization for recurrent networks than standard dropout.

Sources: [chapter10_dl-for-timeseries.ipynb:674-701]()

### Stacked Recurrent Layers

Multiple RNN layers can be stacked to create deeper networks capable of learning more complex patterns:

```mermaid
flowchart LR
    input["Input\n(sequence_length, features)"] --> gru1["GRU(32, recurrent_dropout=0.5,\nreturn_sequences=True)"]
    gru1 --> gru2["GRU(32, recurrent_dropout=0.5)"]
    gru2 --> dropout["Dropout(0.5)"]
    dropout --> output["Dense(1)\nOutput"]
```

When stacking RNN layers, the intermediate layers must return their full sequence output (`return_sequences=True`), while the final recurrent layer typically returns only the last state.

Sources: [chapter10_dl-for-timeseries.ipynb:729-759]()

### Bidirectional RNNs

For problems where future context can improve predictions, bidirectional RNNs process the sequence in both forward and backward directions:

```mermaid
flowchart TD
    input["Input Sequence"] --> forward["Forward LSTM"]
    input --> backward["Backward LSTM"]
    forward --> concat["Concatenate"]
    backward --> concat
    concat --> output["Output"]
```

The repository implements this using the `Bidirectional` wrapper:

```python
layers.Bidirectional(layers.LSTM(16))
```

For time series forecasting, bidirectional processing is useful when:
- The entire sequence is available at prediction time
- Past and future context helps determine patterns
- The task is not strictly forecasting future values

Sources: [chapter10_dl-for-timeseries.ipynb:776-796]()

## Model Performance Comparison

The repository evaluates several model architectures on the temperature forecasting task. Here's a summary of the relative strengths of each approach:

| Model | Strengths | Weaknesses | Best For |
|-------|-----------|------------|----------|
| Baseline (Previous Value) | Simple, interpretable | Limited accuracy | Quick approximations |
| Dense Network | Learns global patterns | Less effective at sequence tasks | Small datasets, simple patterns |
| 1D CNN | Captures local patterns, faster training | Less effective for long-term dependencies | When local patterns dominate |
| Simple RNN | Maintains state across sequence | Struggles with long sequences | Short sequences |
| LSTM | Handles long-term dependencies | More parameters, slower training | Complex temporal relationships |
| GRU | Good performance with fewer parameters | Still computationally intensive | Balance of performance and efficiency |
| Bidirectional RNN | Uses full context | Not applicable for true forecasting | When entire context is available |

Sources: [chapter10_dl-for-timeseries.ipynb:318-340](), [chapter10_dl-for-timeseries.ipynb:358-389](), [chapter10_dl-for-timeseries.ipynb:427-459](), [chapter10_dl-for-timeseries.ipynb:477-504](), [chapter10_dl-for-timeseries.ipynb:674-701](), [chapter10_dl-for-timeseries.ipynb:729-759](), [chapter10_dl-for-timeseries.ipynb:776-796]()

## TimeSeries Dataset Creation

A critical component for time series tasks is the `timeseries_dataset_from_array` utility, which efficiently creates windowed datasets:

```mermaid
flowchart TD
    subgraph "timeseries_dataset_from_array Function"
        input_data["data: Input array"]
        targets["targets: Target values"]
        seq_length["sequence_length: Window size"]
        sampling_rate["sampling_rate: Step between windows"]
        batch_size["batch_size: Samples per batch"]
    end

    input_data --> window["Window Creation"]
    targets --> window
    seq_length --> window
    sampling_rate --> window
    
    window --> batch["Batch Creation"]
    batch_size --> batch
    
    batch --> dataset["TF Dataset Object"]
```

This function handles the complex process of creating sliding windows over sequential data and matching them with the appropriate target values, which is essential for time series forecasting.

Sources: [chapter10_dl-for-timeseries.ipynb:212-226](), [chapter10_dl-for-timeseries.ipynb:244-277]()

---

# Page: Generative Deep Learning

# Generative Deep Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [chapter12_part01_text-generation.ipynb](chapter12_part01_text-generation.ipynb)
- [chapter12_part02_deep-dream.ipynb](chapter12_part02_deep-dream.ipynb)

</details>



## Purpose and Scope

This document provides a technical overview of the generative deep learning techniques implemented in the codebase. Generative deep learning focuses on creating models that can generate new content such as text, images, or other data types based on patterns learned from training data. This page covers the general architecture and implementation details of various generative techniques including text generation, DeepDream, neural style transfer, variational autoencoders (VAEs), and generative adversarial networks (GANs).

For information about sequence processing techniques that support generative models, see [Sequence Processing](#4).

Sources: [README.md:27-33]()

## Overview of Generative Techniques

The repository implements several generative deep learning approaches, each with distinct architectures and applications:

```mermaid
flowchart TD
    subgraph "Generative Deep Learning Techniques"
        TextGen["Text Generation<br>(Transformer-based)"]
        DeepDream["DeepDream<br>(Feature Visualization)"]
        StyleTransfer["Neural Style Transfer<br>(Content+Style Fusion)"]
        VAE["Variational Autoencoders<br>(Probabilistic Encoding)"]
        GAN["Generative Adversarial Networks<br>(Adversarial Training)"]
    end

    subgraph "Input Data Types"
        Text["Text Data"]
        Images["Image Data"]
    end

    subgraph "Generation Process"
        FeatureExtraction["Feature Extraction/Encoding"]
        Sampling["Sampling/Decoding"]
        Generation["Content Generation"]
    end

    Text --> TextGen
    Images --> DeepDream
    Images --> StyleTransfer
    Images --> VAE
    Images --> GAN

    TextGen --> FeatureExtraction
    DeepDream --> FeatureExtraction
    StyleTransfer --> FeatureExtraction
    VAE --> FeatureExtraction
    GAN --> FeatureExtraction

    FeatureExtraction --> Sampling
    Sampling --> Generation
```

Sources: [README.md:28-33](), [chapter12_part01_text-generation.ipynb:18-19](), [chapter12_part02_deep-dream.ipynb:18-19]()

## Text Generation

Text generation in the codebase is implemented using transformer-based models that predict the next token in a sequence based on previous tokens. The implementation includes a temperature-controlled sampling strategy to balance creativity and coherence.

### Architecture and Implementation

```mermaid
flowchart TD
    subgraph "Text Generation Pipeline"
        TextInput["Raw Text Input"]
        TextVectorization["TextVectorization Layer<br>Tokenization & Encoding"]
        PositionalEmbedding["PositionalEmbedding<br>Add Position Information"]
        TransformerDecoder["TransformerDecoder<br>Self-Attention Mechanism"]
        DenseLayer["Dense Layer<br>Token Probability Distribution"]
        Sampling["Temperature-Based Sampling"]
        GeneratedText["Generated Text Output"]
    end

    TextInput --> TextVectorization
    TextVectorization --> PositionalEmbedding
    PositionalEmbedding --> TransformerDecoder
    TransformerDecoder --> DenseLayer
    DenseLayer --> Sampling
    Sampling --> GeneratedText
    
    subgraph "Key Components"
        prepare_lm_dataset["prepare_lm_dataset()<br>Creates x,y pairs for training"]
        reweight_distribution["reweight_distribution()<br>Applies temperature to probabilities"]
        sample_next["sample_next()<br>Samples next token"]
        TextGenerator["TextGenerator Callback<br>Generates text during training"]
    end

    prepare_lm_dataset --> TextVectorization
    DenseLayer --> reweight_distribution
    reweight_distribution --> sample_next
    sample_next --> TextGenerator
    TextGenerator --> GeneratedText
```

The model architecture consists of:

1. **Text preprocessing**: Uses `TextVectorization` to convert text to token indices
2. **Positional Embedding**: Adds position information to token embeddings
3. **Transformer Decoder**: Applies self-attention mechanisms
4. **Sampling Strategy**: Temperature-controlled sampling to influence output diversity

Key implementation details:

- Sequence data is prepared by creating input-target pairs where target is the same sequence shifted by one position
- Temperature parameter in sampling controls randomness (lower = more deterministic, higher = more diverse)
- Custom `TextGenerator` callback monitors generation during training

Sources: [chapter12_part01_text-generation.ipynb:27-62](), [chapter12_part01_text-generation.ipynb:74-79](), [chapter12_part01_text-generation.ipynb:219-313](), [chapter12_part01_text-generation.ipynb:371-421]()

### Sampling Process

The temperature-based sampling is a critical component that affects the quality of generated content:

| Temperature | Effect on Generation |
|-------------|---------------------|
| Low (0.2-0.5) | More predictable, conservative outputs |
| Medium (0.7-1.0) | Balanced creativity and coherence |
| High (>1.0) | More diverse but potentially less coherent outputs |

The implementation uses the `sample_next` function to select the next token based on the probability distribution modified by temperature:

```python
def sample_next(predictions, temperature=1.0):
    predictions = np.asarray(predictions).astype("float64")
    predictions = np.log(predictions) / temperature
    exp_preds = np.exp(predictions)
    predictions = exp_preds / np.sum(exp_preds)
    probas = np.random.multinomial(1, predictions, 1)
    return np.argmax(probas)
```

Sources: [chapter12_part01_text-generation.ipynb:354-362](), [chapter12_part01_text-generation.ipynb:376-382]()

## Image Generation Techniques

### DeepDream

DeepDream is a feature visualization technique that enhances patterns in images by amplifying the activations of specific layers in a pre-trained convolutional neural network.

```mermaid
flowchart TD
    subgraph "DeepDream Pipeline"
        InputImage["Input Image"]
        PreprocessImage["preprocess_image()<br>Normalize for InceptionV3"]
        InceptionV3["InceptionV3 Model<br>Pre-trained Feature Extractor"]
        FeatureExtractor["Feature Extractor Model<br>Outputs from Multiple Layers"]
        GradientAscent["gradient_ascent_loop()<br>Maximize Layer Activations"]
        OctaveProcessing["Multi-Octave Processing<br>Process at Different Scales"]
        DeprocessImage["deprocess_image()<br>Convert to Viewable Image"]
        OutputImage["Enhanced Dream Image"]
    end

    InputImage --> PreprocessImage
    PreprocessImage --> InceptionV3
    InceptionV3 --> FeatureExtractor
    FeatureExtractor --> GradientAscent
    GradientAscent --> OctaveProcessing
    OctaveProcessing --> DeprocessImage
    DeprocessImage --> OutputImage

    subgraph "Loss Calculation"
        compute_loss["compute_loss()<br>Calculate Activation Magnitude"]
        layer_settings["layer_settings<br>Weight Different Layers"]
    end

    FeatureExtractor --> compute_loss
    layer_settings --> compute_loss
    compute_loss --> GradientAscent
```

The DeepDream implementation consists of:

1. **Model Setup**: Uses a pre-trained InceptionV3 model with custom layer weighting
2. **Loss Computation**: Calculates loss based on the square of activations in selected layers
3. **Gradient Ascent**: Modifies the image to maximize the activation of specific layers
4. **Multi-Octave Processing**: Applies the technique at different resolution scales

Key implementation details:

- Layer contributions are weighted differently, with deeper layers having higher weights
- Gradient ascent applies small changes to maximize activation values
- The multi-octave approach preserves details while generating dream-like effects

Sources: [chapter12_part02_deep-dream.ipynb:63-107](), [chapter12_part02_deep-dream.ipynb:127-134](), [chapter12_part02_deep-dream.ipynb:154-174]()

### Other Generative Techniques

The codebase also includes implementations of:

1. **Neural Style Transfer**: Combines the content of one image with the style of another
2. **Variational Autoencoders (VAEs)**: Learn latent representations of data for generation
3. **Generative Adversarial Networks (GANs)**: Use competing networks to generate realistic content

These implementations follow similar patterns of leveraging pre-trained models, custom loss functions, and specialized sampling or generation techniques.

Sources: [README.md:30-33]()

## Core Components and Implementation Details

The following table outlines key components shared across various generative implementations:

| Component | Purpose | Used In |
|-----------|---------|---------|
| `PositionalEmbedding` | Adds position information to token embeddings | Text Generation |
| `TransformerDecoder` | Implements self-attention mechanisms | Text Generation |
| `TextGenerator` callback | Generates text samples during training | Text Generation |
| `gradient_ascent_step/loop` | Optimizes input to maximize activation | DeepDream |
| `compute_loss` | Calculates objective function to maximize | DeepDream |
| `preprocess_image/deprocess_image` | Handles image conversion for model input/output | DeepDream |

### Generative Model Training Architecture

```mermaid
flowchart TD
    subgraph "Generative Model Training"
        DataPreparation["Data Preparation<br>Text Vectorization/Image Processing"]
        ModelArchitecture["Model Architecture Definition<br>Transformer/CNN/GAN/VAE"]
        LossFunction["Custom Loss Function<br>Content/Adversarial/Reconstruction"]
        Optimization["Optimization Process<br>Gradient Descent/Ascent"]
        SamplingStrategy["Sampling Strategy<br>Temperature/Latent Space"]
        EvaluationMetrics["Evaluation<br>Manual Review/Metrics"]
    end

    DataPreparation --> ModelArchitecture
    ModelArchitecture --> LossFunction
    LossFunction --> Optimization
    Optimization --> ModelArchitecture
    ModelArchitecture --> SamplingStrategy
    SamplingStrategy --> EvaluationMetrics

    subgraph "Implementation Classes"
        PositionalEmbedding["PositionalEmbedding"]
        TransformerDecoder["TransformerDecoder"]
        TextGenerator["TextGenerator"]
        GradientTape["tf.GradientTape"]
        CustomLayers["Custom Layers"]
    end

    PositionalEmbedding --> ModelArchitecture
    TransformerDecoder --> ModelArchitecture
    GradientTape --> Optimization
    CustomLayers --> ModelArchitecture
    TextGenerator --> EvaluationMetrics
```

The generative models in the codebase follow common patterns:

1. **Data preparation**: Custom preprocessing for the specific data type (text/image)
2. **Model architecture**: Specialized architectures suited for generation tasks
3. **Custom loss functions**: Task-specific objectives that guide the generation process
4. **Optimization strategies**: Gradient-based methods to train or optimize the models
5. **Sampling techniques**: Methods to generate diverse and high-quality outputs

Sources: [chapter12_part01_text-generation.ipynb:219-313](), [chapter12_part01_text-generation.ipynb:333-343](), [chapter12_part02_deep-dream.ipynb:95-107](), [chapter12_part02_deep-dream.ipynb:154-174]()

## Relationship to Other System Components

Generative deep learning techniques build upon and interact with other components in the system:

1. They utilize foundation models from computer vision (InceptionV3) and NLP (Transformer)
2. They leverage advanced layer mechanisms like attention and convolution
3. They employ custom training loops and gradient-based optimization

For more information on the fundamental techniques supporting these generative methods, see [Keras and TensorFlow Fundamentals](#2).

Sources: [README.md:10-35]()

---

# Page: Text Generation

# Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter12_part01_text-generation.ipynb](chapter12_part01_text-generation.ipynb)

</details>



This document details the text generation system implemented in the Deep Learning with Python notebooks. The system uses a Transformer-based architecture to generate coherent text by predicting the next token in a sequence based on previous tokens.

## Purpose and Scope

This system demonstrates how to implement generative models for text using modern neural network architectures. It covers:

- Text data preparation for language modeling
- Implementation of a Transformer-based language model
- Temperature-controlled sampling for text generation
- A callback mechanism for generating text during model training

For information about classification-based text processing, refer to [Sequence Models for Text](#4.1). For other generative techniques like VAEs and GANs, see [Image Generation Techniques](#5.2).

## System Overview

The text generation system follows this general workflow:

```mermaid
flowchart TD
    subgraph "Data Preparation"
        A["Raw Text Data"] --> B["Text Vectorization"]
        B --> C["Language Model Dataset"]
    end
    
    subgraph "Model Components"
        D["PositionalEmbedding"] --> F["Model"]
        E["TransformerDecoder"] --> F
    end
    
    subgraph "Text Generation"
        G["Prompt Text"] --> H["TextGenerator Callback"]
        H --> I["Generated Text"]
    end
    
    C --> F
    F --> H
```

Sources: [chapter12_part01_text-generation.ipynb:18-450]()

## Data Preparation

The system prepares text data in three main steps:

### 1. Dataset Creation

The system uses the IMDB movie reviews dataset, loaded using Keras' text dataset utility:

```mermaid
flowchart LR
    A["IMDB Reviews Files"] --> B["keras.utils.text_dataset_from_directory()"]
    B --> C["Raw Text Dataset"]
    C --> D["Cleaned Dataset (HTML tags removed)"]
```

Sources: [chapter12_part01_text-generation.ipynb:109-142]()

### 2. Text Vectorization

A `TextVectorization` layer converts text sequences into integer token sequences:

```python
sequence_length = 100
vocab_size = 15000
text_vectorization = TextVectorization(
    max_tokens=vocab_size,
    output_mode="int",
    output_sequence_length=sequence_length,
)
text_vectorization.adapt(dataset)
```

Sources: [chapter12_part01_text-generation.ipynb:160-171]()

### 3. Language Model Dataset Setup

The dataset is transformed into input-target pairs where:
- Input: sequence of tokens (except the last one)
- Target: sequence of tokens (except the first one)

This structure enables the model to learn to predict the next token based on preceding tokens.

```mermaid
flowchart LR
    A["Vectorized Sequence: [a, b, c, d, e]"] --> B["prepare_lm_dataset()"]
    B --> C["x = [a, b, c, d]"]
    B --> D["y = [b, c, d, e]"]
```

Sources: [chapter12_part01_text-generation.ipynb:190-197]()

## Model Architecture

The text generation model uses a Transformer-based architecture with these key components:

### 1. Positional Embedding

```mermaid
classDiagram
    class PositionalEmbedding {
        +token_embeddings: Embedding
        +position_embeddings: Embedding
        +call(inputs)
        +compute_mask(inputs)
    }
```

This layer combines:
- Token embeddings: Convert token IDs to vectors
- Position embeddings: Encode position information

The combination allows the model to understand both token identity and sequence position.

Sources: [chapter12_part01_text-generation.ipynb:219-247]()

### 2. Transformer Decoder

```mermaid
classDiagram
    class TransformerDecoder {
        +attention_1: MultiHeadAttention
        +attention_2: MultiHeadAttention
        +dense_proj: Sequential
        +layernorm_1: LayerNormalization
        +layernorm_2: LayerNormalization
        +layernorm_3: LayerNormalization
        +call(inputs, encoder_outputs, mask)
        +get_causal_attention_mask(inputs)
    }
```

The `TransformerDecoder` layer implements:
- Self-attention mechanism with causal masking to prevent looking at future tokens
- Multi-head attention for capturing different relationship patterns
- Feed-forward neural network for further processing
- Layer normalization for stable training

Sources: [chapter12_part01_text-generation.ipynb:250-313]()

### 3. Complete Model Structure

The complete model architecture:

```mermaid
flowchart TD
    A["Input Tokens"] --> B["PositionalEmbedding"]
    B --> C["TransformerDecoder"]
    C --> D["Dense Layer (vocab_size units)"]
    D --> E["Softmax Activation"]
    E --> F["Output Probabilities"]
```

The model is compiled with:
- Loss: sparse categorical crossentropy
- Optimizer: RMSprop

Sources: [chapter12_part01_text-generation.ipynb:332-343]()

## Text Generation Process

### Temperature Sampling

The system uses temperature-controlled sampling to balance between deterministic and random text generation:

```mermaid
flowchart LR
    A["Model Predictions"] --> B["sample_next() Function"]
    B -- "Temperature < 1\n(More deterministic)" --> C["Conservative Text"]
    B -- "Temperature = 1\n(Balanced)" --> D["Balanced Text"]
    B -- "Temperature > 1\n(More random)" --> E["Creative/Random Text"]
```

Lower temperature values make the generation more deterministic (choosing highly probable tokens), while higher values increase randomness and creativity.

Sources: [chapter12_part01_text-generation.ipynb:63-78](), [chapter12_part01_text-generation.ipynb:372-382]()

### TextGenerator Callback

The system implements text generation through a custom Keras callback:

```mermaid
classDiagram
    class TextGenerator {
        +prompt: str
        +generate_length: int
        +model_input_length: int
        +temperatures: list
        +on_epoch_end(epoch, logs)
    }
```

The generation process follows these steps:

```mermaid
flowchart TD
    A["Initialize with Prompt Text"] --> B["Tokenize Current Text"]
    B --> C["Get Model Predictions"]
    C --> D["Sample Next Token with Temperature"]
    D --> E["Add Token to Generated Text"]
    E --> F{"Reached Target Length?"}
    F -- "No" --> B
    F -- "Yes" --> G["Return Generated Text"]
```

The callback runs at specified epoch intervals and generates text using multiple temperature values to showcase the effect of temperature on text generation.

Sources: [chapter12_part01_text-generation.ipynb:384-421]()

## Implementation and Usage

The system workflow consists of these steps:

1. **Data preparation**:
   ```python
   # Load and prepare dataset
   dataset = keras.utils.text_dataset_from_directory(...)
   text_vectorization = TextVectorization(...)
   lm_dataset = dataset.map(prepare_lm_dataset)
   ```

2. **Model creation**:
   ```python
   # Define model
   inputs = keras.Input(shape=(None,), dtype="int64")
   x = PositionalEmbedding(...)(inputs)
   x = TransformerDecoder(...)(x, x)
   outputs = layers.Dense(vocab_size, activation="softmax")(x)
   model = keras.Model(inputs, outputs)
   ```

3. **Training with text generation feedback**:
   ```python
   # Create text generation callback
   text_gen_callback = TextGenerator(
       prompt="This movie",
       generate_length=50,
       temperatures=(0.2, 0.5, 0.7, 1., 1.5)
   )
   
   # Train model
   model.fit(lm_dataset, epochs=200, callbacks=[text_gen_callback])
   ```

The model trains on the language modeling dataset while periodically generating text at different temperature values, allowing immediate feedback on the model's generative capabilities.

Sources: [chapter12_part01_text-generation.ipynb:415-440]()

## Key Takeaways

1. The Transformer architecture serves as an effective foundation for text generation tasks
2. Temperature sampling provides control over creativity/randomness in generated text
3. The system demonstrates how to:
   - Process raw text into a language modeling dataset
   - Implement a Transformer-based language model from scratch
   - Generate coherent text with temperature-controlled sampling

This text generation system represents an introduction to generative language models, which form the foundation for more advanced systems like larger transformer models used in modern AI applications.

---

# Page: Image Generation Techniques

# Image Generation Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter12_part02_deep-dream.ipynb](chapter12_part02_deep-dream.ipynb)

</details>



## Purpose and Scope

This document describes image generation and manipulation techniques implemented in the Deep Learning with Python repository, with a specific focus on DeepDream. This page covers the architecture, implementation details, and processing workflow for creating algorithmically generated images using convolutional neural networks. For information about other generative techniques like Variational Autoencoders (VAEs) or Generative Adversarial Networks (GANs), please refer to their respective documentation pages.

## DeepDream Overview

DeepDream is a computer vision technique developed by Google that uses convolutional neural networks to find and enhance patterns in images, creating a dream-like hallucinogenic appearance. It works by maximizing the activations of certain layers in a pre-trained CNN to enhance the patterns the network has learned to detect.

```mermaid
flowchart TD
    subgraph "DeepDream Process"
        img["Input Image"] --> preproc["Preprocess Image"]
        preproc --> octaves["Multi-octave Processing"]
        octaves --> grad["Gradient Ascent Loop"]
        grad --> deproc["Deprocess Image"]
        deproc --> out["Output Dream Image"]
    end

    subgraph "Network Components"
        cnn["InceptionV3 CNN"] --- feat["Feature Extractor"]
        feat --- layers["Selected Layers:<br>mixed4, mixed5, mixed6, mixed7"]
    end

    octaves --> cnn
    cnn --> grad
```

Sources: [chapter12_part02_deep-dream.ipynb:17-28](), [chapter12_part02_deep-dream.ipynb:57-76]()

## Implementation Architecture

The DeepDream implementation consists of several key components that work together to transform an input image:

### Model and Feature Extraction

The implementation uses a pre-trained InceptionV3 model with the following configuration:

1. The model is loaded with ImageNet weights
2. The top classification layer is excluded (`include_top=False`)
3. A feature extractor is created that outputs activations from specific intermediate layers

```mermaid
flowchart LR
    subgraph "Model Configuration"
        input["Input"] --> inceptionv3["InceptionV3<br>No Top Layer<br>ImageNet Weights"]
        inceptionv3 --> outputs["Layer Outputs:<br>mixed4, mixed5,<br>mixed6, mixed7"]
    end

    subgraph "Layer Contributions"
        mixed4["mixed4: 1.0"] 
        mixed5["mixed5: 1.5"]
        mixed6["mixed6: 2.0"]
        mixed7["mixed7: 2.5"]
    end

    outputs --> feature["Feature Extractor Model"]
```

Sources: [chapter12_part02_deep-dream.ipynb:64-107]()

The feature extractor model targets specific intermediate layers from the InceptionV3 network. Each layer is weighted differently to control its contribution to the final result:

| Layer Name | Contribution Weight |
|------------|---------------------|
| mixed4     | 1.0                 |
| mixed5     | 1.5                 |
| mixed6     | 2.0                 |
| mixed7     | 2.5                 |

Sources: [chapter12_part02_deep-dream.ipynb:79-107]()

### Loss Computation and Gradient Ascent

The core of DeepDream involves:

1. Defining a loss function that maximizes the activation of specific layers
2. Performing gradient ascent (not descent) to maximize this loss
3. Iteratively updating the image to enhance patterns

```mermaid
flowchart TD
    subgraph "Gradient Ascent Process"
        image["Input Image"] --> watch["GradientTape.watch(image)"]
        watch --> loss["Compute Loss"]
        loss --> grad["Calculate Gradients"]
        grad --> norm["Normalize Gradients"]
        norm --> update["Update Image:<br>image += learning_rate * grads"]
        update --> loop["Repeat for n Iterations"]
    end

    subgraph "Loss Computation"
        features["Extract Features"] --> layerLoop["For Each Layer"]
        layerLoop --> square["Square Activations"]
        square --> mean["Take Mean"]
        mean --> weight["Apply Layer Weight"]
        weight --> sum["Sum All Layer Losses"]
    end

    loss --> features
```

Sources: [chapter12_part02_deep-dream.ipynb:110-173]()

The loss function works by:
1. Extracting features from the target layers
2. Computing the mean of the squared activations for each layer
3. Weighting each layer's contribution according to the predefined coefficients
4. Summing all layer contributions

The gradient ascent process is implemented as a TensorFlow function that:
1. Watches the input image with a GradientTape
2. Computes the loss
3. Calculates gradients of the loss with respect to the image
4. Normalizes the gradients
5. Updates the image by adding the weighted gradients

Sources: [chapter12_part02_deep-dream.ipynb:126-173]()

### Multi-Octave Processing

To improve the quality and detail of the generated images, DeepDream uses a multi-octave approach:

```mermaid
flowchart TD
    subgraph "Multi-Octave Processing"
        original["Original Image"] --> scales["Calculate Successive Scales"]
        scales --> startSmall["Start with Smallest Scale"]
        startSmall --> process["Process Current Scale"]
        process --> upscale["Upscale Result"]
        upscale --> details["Add Lost Details"]
        details --> nextScale["Move to Next Scale"]
        nextScale -.-> process
    end

    subgraph "Detail Preservation"
        origScale["Original at Scale n"] --> shrunk["Shrunk Original at Scale n"]
        shrunk --> upscaled["Upscaled Shrunk Original"]
        origScale --> diff["Lost Detail = Original - Upscaled Shrunk"]
        diff --> addBack["Add Back to Processed Image"]
    end
```

Sources: [chapter12_part02_deep-dream.ipynb:232-267]()

The multi-octave process:

1. Starts with the input image at a small scale
2. Applies gradient ascent at that scale
3. Resizes the image to the next larger scale
4. Adds back details that were lost in the resizing process
5. Continues until reaching the original image size

Key implementation parameters:
- Number of octaves: 3
- Octave scale: 1.4
- Iterations per octave: 30
- Maximum loss limit: 15.0
- Learning rate (step size): 20.0

Sources: [chapter12_part02_deep-dream.ipynb:177-268]()

## Image Processing Utilities

The implementation includes utility functions for preprocessing and deprocessing images:

### Preprocessing
- Loads the image from path
- Converts to array format
- Adds batch dimension
- Applies InceptionV3-specific preprocessing

### Deprocessing
- Reshapes the processed tensor back to image dimensions
- Rescales values from the model's range back to 0-255
- Clips values to valid pixel range
- Converts to 8-bit unsigned integers

Sources: [chapter12_part02_deep-dream.ipynb:197-224]()

## Code Entities and Workflow

The following diagram shows the relationship between key code entities and their role in the DeepDream workflow:

```mermaid
flowchart TD
    subgraph "Code Entity Relationships"
        preprocess["preprocess_image()"] --> gradientLoop["gradient_ascent_loop()"]
        gradientLoop --> gradientStep["gradient_ascent_step()"]
        gradientStep --> computeLoss["compute_loss()"]
        computeLoss --> featureExtractor["feature_extractor Model"]
        gradientLoop --> deprocess["deprocess_image()"]
    end

    subgraph "Input/Output Flow"
        baseImage["base_image_path"] --> preprocess
        successiveShapes["successive_shapes"] --> octaveProcess["Octave Processing Loop"]
        octaveProcess --> resize["tf.image.resize()"]
        resize --> gradientLoop
        gradientLoop --> finalImage["dream.png"]
    end
```

Sources: [chapter12_part02_deep-dream.ipynb:147-267]()

## Implementation Parameters and Settings

The effectiveness of DeepDream is controlled by several key parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| step | 20.0 | Learning rate for gradient ascent |
| num_octave | 3 | Number of scales to process the image |
| octave_scale | 1.4 | Scaling factor between consecutive octaves |
| iterations | 30 | Number of gradient ascent steps per octave |
| max_loss | 15.0 | Maximum loss value before stopping gradient ascent |

These parameters control the trade-off between:
- Intensity of the dream-like effects
- Preservation of original image content
- Processing time
- Detail level in the final output

Sources: [chapter12_part02_deep-dream.ipynb:177-189]()