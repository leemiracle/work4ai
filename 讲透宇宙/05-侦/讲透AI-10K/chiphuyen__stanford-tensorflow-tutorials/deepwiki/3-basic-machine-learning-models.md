<!-- source: DeepWiki mcp.deepwiki.com · repo chiphuyen/stanford-tensorflow-tutorials · page 3 Basic Machine Learning Models · fetched 2026-11-19 -->

# Basic Machine Learning Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2017/assignments/exercises/e01.py](2017/assignments/exercises/e01.py)
- [examples/03_linreg_dataset.py](examples/03_linreg_dataset.py)
- [examples/03_linreg_placeholder.py](examples/03_linreg_placeholder.py)
- [examples/03_linreg_starter.py](examples/03_linreg_starter.py)
- [examples/03_logreg_placeholder.py](examples/03_logreg_placeholder.py)
- [examples/03_logreg_starter.py](examples/03_logreg_starter.py)
- [examples/data/birth_life_2010.txt](examples/data/birth_life_2010.txt)

</details>



This document covers the fundamental machine learning models implemented in the Stanford TensorFlow Tutorials repository. We focus on linear regression and logistic regression - two cornerstone algorithms that serve as building blocks for more complex models. For information about more advanced models like convolutional neural networks or recurrent neural networks, see [Computer Vision Models](#5) and [Natural Language Processing Models](#4) respectively.

## Introduction to Basic Models

The repository implements two fundamental supervised learning algorithms:

1. **Linear Regression** - For predicting continuous values
2. **Logistic Regression** - For classification tasks

These implementations demonstrate both the mathematical concepts behind these models and how to efficiently implement them using TensorFlow's API patterns.

Sources: [examples/03_linreg_placeholder.py](), [examples/03_logreg_placeholder.py]()

## Implementation Approaches

The examples in this section demonstrate two different implementation approaches for both linear and logistic regression:

1. **Placeholder-based approach**: Using `tf.placeholder` to feed data into the model during graph execution
2. **Dataset API approach**: Using `tf.data.Dataset` to create efficient data pipelines

The table below summarizes the key files implementing these approaches:

| Model Type | Placeholder Approach | Dataset API Approach | Starter Template |
|------------|---------------------|---------------------|------------------|
| Linear Regression | `03_linreg_placeholder.py` | `03_linreg_dataset.py` | `03_linreg_starter.py` |
| Logistic Regression | `03_logreg_placeholder.py` | `03_logreg_starter.py` (includes Dataset API) | - |

Sources: [examples/03_linreg_placeholder.py](), [examples/03_linreg_dataset.py](), [examples/03_linreg_starter.py](), [examples/03_logreg_placeholder.py](), [examples/03_logreg_starter.py]()

## Linear Regression Implementation

Linear regression models the relationship between a dependent variable and one or more independent variables using a linear equation.

### Linear Regression Architecture

```mermaid
graph TD
    Data["Data Input
    (birth_life_2010.txt)"] --> ReadData["read_birth_life_data
    (utils.py)"]
    
    ReadData --> FeaturePlaceholder["X Placeholder
    (Birth Rate)"]
    ReadData --> LabelPlaceholder["Y Placeholder
    (Life Expectancy)"]
    
    FeaturePlaceholder --> Model["Linear Model
    Y_predicted = w * X + b"]
    LabelPlaceholder --> Loss["Loss Function
    (Squared Error)"]
    
    Model --> Loss
    
    Loss --> Optimizer["GradientDescentOptimizer
    (learning_rate=0.001)"]
    
    Optimizer --> Train["Training Loop
    (100 Epochs)"]
    
    Train --> OutputWeights["Output Parameters
    w_out, b_out"]
    
    OutputWeights --> Plot["Plot Results
    matplotlib visualization"]
```

Sources: [examples/03_linreg_placeholder.py:15-67](), [examples/data/birth_life_2010.txt]()

### Key Components of Linear Regression

1. **Data Input**: The model uses birth rate and life expectancy data from various countries.

2. **Model Definition**: The linear model is defined as:
   ```
   Y_predicted = w * X + b
   ```
   where `w` (weight) and `b` (bias) are trainable variables.
   
   In the code, this is implemented as:
   ```python
   Y_predicted = w * X + b
   ```
   Sources: [examples/03_linreg_placeholder.py:31]()

3. **Loss Function**: The model uses squared error loss:
   ```python
   loss = tf.square(Y - Y_predicted, name='loss')
   ```
   Sources: [examples/03_linreg_placeholder.py:35]()

4. **Optimizer**: Gradient descent with a learning rate of 0.001:
   ```python
   optimizer = tf.train.GradientDescentOptimizer(learning_rate=0.001).minimize(loss)
   ```
   Sources: [examples/03_linreg_placeholder.py:39]()

5. **Training Loop**: The model is trained for 100 epochs, with the loss calculated for each data point.
   Sources: [examples/03_linreg_placeholder.py:49-55]()

### Dataset API Implementation Differences

The Dataset API implementation (`03_linreg_dataset.py`) follows the same mathematical model but handles data differently:

```mermaid
graph LR
    Data["Data Array"] --> TFDataset["tf.data.Dataset.from_tensor_slices"]
    TFDataset --> Iterator["Iterator"]
    Iterator --> NextBatch["X, Y = iterator.get_next()"]
    NextBatch --> Model["Linear Model"]
    Model --> Loss["Loss"]
    Loss --> Optimizer["Optimizer"]
    
    subgraph "Training Loop"
        InitIterator["Initialize Iterator"] --> TryBlock["Try Block"]
        TryBlock --> RunOptimizer["Run Optimizer"]
        RunOptimizer --> |"Until OutOfRangeError"| CatchBlock["Catch Exception"]
    end
```

Key differences include:
- Use of `tf.data.Dataset` to create a dataset from tensors
- Creation of an iterator to fetch batches of data
- Using a try-except pattern to handle the end of the dataset

Sources: [examples/03_linreg_dataset.py:22-56]()

## Logistic Regression Implementation

Logistic regression extends linear regression to classification tasks by applying a sigmoid function to the linear output, producing probabilities.

### Logistic Regression Architecture for MNIST

```mermaid
graph TD
    MNISTData["MNIST Dataset
    (input_data.read_data_sets)"] --> ImagePlaceholder["X Placeholder
    [batch_size, 784]"]
    
    MNISTData --> LabelPlaceholder["Y Placeholder
    [batch_size, 10]"]
    
    ImagePlaceholder --> FlattenLayer["Flatten Images
    784 features"]
    
    FlattenLayer --> LinearLayer["Linear Layer
    logits = tf.matmul(X, w) + b"]
    
    LinearLayer --> SoftmaxLayer["Softmax Layer
    tf.nn.softmax"]
    
    SoftmaxLayer --> PredictedDigit["Predicted Digit
    tf.argmax(preds, 1)"]
    
    LabelPlaceholder --> CrossEntropy["Cross Entropy Loss
    softmax_cross_entropy_with_logits"]
    
    LinearLayer --> CrossEntropy
    
    CrossEntropy --> AdamOptimizer["Adam Optimizer
    (learning_rate=0.01)"]
    
    AdamOptimizer --> Train["Training Loop
    (30 Epochs)"]
    
    Train --> Evaluate["Evaluate Accuracy
    on Test Set"]
```

Sources: [examples/03_logreg_placeholder.py:19-91]()

### Key Components of Logistic Regression

1. **Data Input**: The MNIST dataset containing 28x28 pixel images of handwritten digits (0-9).
   Sources: [examples/03_logreg_placeholder.py:26]()

2. **Model Definition**:
   - Input: Flattened 28x28 images (784 features)
   - Weights matrix of shape [784, 10]
   - Bias vector of shape [1, 10]
   - Output: 10 class logits (one for each digit)
   ```python
   logits = tf.matmul(X, w) + b
   ```
   Sources: [examples/03_logreg_placeholder.py:48]()

3. **Loss Function**: Cross-entropy loss with softmax:
   ```python
   entropy = tf.nn.softmax_cross_entropy_with_logits(logits=logits, labels=Y, name='loss')
   loss = tf.reduce_mean(entropy)
   ```
   Sources: [examples/03_logreg_placeholder.py:52-53]()

4. **Optimizer**: Adam optimizer with learning rate of 0.01:
   ```python
   optimizer = tf.train.AdamOptimizer(learning_rate).minimize(loss)
   ```
   Sources: [examples/03_logreg_placeholder.py:58]()

5. **Accuracy Calculation**:
   ```python
   preds = tf.nn.softmax(logits)
   correct_preds = tf.equal(tf.argmax(preds, 1), tf.argmax(Y, 1))
   accuracy = tf.reduce_sum(tf.cast(correct_preds, tf.float32))
   ```
   Sources: [examples/03_logreg_placeholder.py:61-63]()

### Training and Evaluation Pattern

Both linear and logistic regression implementations follow a similar training and evaluation pattern:

```mermaid
flowchart TD
    subgraph "Setup Phase"
        A["Define Model Architecture"] --> B["Create Variables/Placeholders"]
        B --> C["Define Model Calculation"]
        C --> D["Define Loss Function"]
        D --> E["Create Optimizer"]
    end
    
    subgraph "Training Phase"
        E --> F["Initialize Variables"]
        F --> G["Training Loop"]
        G --> |"For n_epochs"| H["Get Batch"]
        H --> I["Run Optimizer"]
        I --> J["Calculate Loss"]
        J --> G
    end
    
    subgraph "Evaluation Phase"
        G --> K["Load Test Data"]
        K --> L["Calculate Predictions"]
        L --> M["Calculate Metrics"]
    end
```

Sources: [examples/03_linreg_placeholder.py:42-65](), [examples/03_logreg_placeholder.py:66-91]()

## Common Implementation Patterns

Both models demonstrate several common TensorFlow 1.x implementation patterns:

1. **Variable Creation and Initialization**:
   ```python
   w = tf.get_variable('weights', initializer=tf.constant(0.0))
   b = tf.get_variable('bias', initializer=tf.constant(0.0))
   ```
   Sources: [examples/03_linreg_placeholder.py:27-28]()

2. **Session Execution Pattern**:
   ```python
   with tf.Session() as sess:
       sess.run(tf.global_variables_initializer())
       # Training code
       # Evaluation code
   ```
   Sources: [examples/03_linreg_placeholder.py:43-61]()

3. **Feed Dictionary Pattern** (for placeholder approach):
   ```python
   _, l = sess.run([optimizer, loss], feed_dict={X: x, Y: y})
   ```
   Sources: [examples/03_linreg_placeholder.py:53]()

4. **TensorBoard Integration**:
   ```python
   writer = tf.summary.FileWriter('./graphs/linear_reg', tf.get_default_graph())
   # Later
   writer.close()
   ```
   Sources: [examples/03_linreg_placeholder.py:43-58]()

## Conclusion

The basic machine learning models in this repository serve as foundational examples for understanding:

1. How to implement simple models in TensorFlow
2. Different approaches to feeding data into models
3. Standard patterns for defining, training, and evaluating models

These examples also provide a starting point for more complex models like neural networks, which build upon the same patterns but with more layers and complex architectures.

---

