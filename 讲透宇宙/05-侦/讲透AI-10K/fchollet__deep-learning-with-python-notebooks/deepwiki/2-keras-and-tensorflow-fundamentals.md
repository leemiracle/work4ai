<!-- source: DeepWiki mcp.deepwiki.com · repo fchollet/deep-learning-with-python-notebooks · page 2 Keras and TensorFlow Fundamentals · fetched 2026-11-19 -->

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

