# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tensorflow_v2/README.md](tensorflow_v2/README.md)
- [tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb](tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb)
- [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb](tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb)
- [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb](tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb)

</details>



## Purpose and Scope

The TensorFlow-Examples repository is a comprehensive tutorial designed to help users learn TensorFlow through practical, clear, and concise examples. It provides a structured approach to understanding and implementing machine learning models using both TensorFlow v1 and v2.

This repository is particularly valuable for beginners who want to find clear examples about TensorFlow implementations, from basic operations to complex neural networks. The examples demonstrate various TensorFlow API practices including layers, estimators, datasets, and more.

For those looking for specific implementations, this overview provides a roadmap to navigate the repository effectively. For installation instructions, see [Prerequisites and Getting Started](#2).

Sources: [README.md:1-7]()

## Repository Structure

The repository is organized into two main sections: TensorFlow v1 and TensorFlow v2. As of May 2020, all default examples have been moved to TensorFlow 2, with TensorFlow v1 examples maintained in a separate directory for reference.

```mermaid
graph TD
    root["TensorFlow-Examples Repository"] --> v1["TensorFlow v1 Examples"]
    root --> v2["TensorFlow v2 Examples"]
    
    v1 --> v1_prereq["0 - Prerequisites"]
    v1 --> v1_intro["1 - Introduction"]
    v1 --> v1_basic["2 - Basic Models"]
    v1 --> v1_nn["3 - Neural Networks"]
    v1 --> v1_utils["4 - Utilities"]
    v1 --> v1_data["5 - Data Management"]
    v1 --> v1_gpu["6 - Multi GPU"]
    
    v2 --> v2_prereq["0 - Prerequisites"]
    v2 --> v2_intro["1 - Introduction"]
    v2 --> v2_basic["2 - Basic Models"]
    v2 --> v2_nn["3 - Neural Networks"]
    v2 --> v2_utils["4 - Utilities"]
    v2 --> v2_data["5 - Data Management"]
    v2 --> v2_hw["6 - Hardware"]
```

Each version follows a similar organizational structure, with examples categorized by complexity and purpose:

| Category | Purpose | Examples |
|----------|---------|----------|
| **0 - Prerequisites** | Introduction to ML concepts and datasets | ML introduction, MNIST dataset |
| **1 - Introduction** | Basic TensorFlow operations | Hello World, Basic operations |
| **2 - Basic Models** | Simple ML models | Linear regression, Logistic regression, Word2Vec |
| **3 - Neural Networks** | Complex neural architectures | CNN, RNN, LSTM, Autoencoders, GANs |
| **4 - Utilities** | Tools for models | Save/Restore, TensorBoard |
| **5 - Data Management** | Data pipelines | Dataset API, TFRecords |
| **6 - Hardware** | Hardware optimization | Multi-GPU training |

Sources: [README.md:9-52](), [tensorflow_v2/README.md:1-45]()

## Learning Path

The examples are organized to provide a progressive learning path, starting from fundamental concepts and gradually moving to more advanced implementations:

```mermaid
graph LR
    start["Prerequisites"] --> basic["Basic Operations"]
    basic --> linear["Linear Regression"]
    basic --> logistic["Logistic Regression"]
    logistic --> nn["Neural Networks"]
    logistic --> tree["Decision Trees"]
    logistic --> word["Word2Vec"]
    nn --> cnn["CNN"]
    nn --> rnn["RNN/LSTM"]
    nn --> autoenc["Autoencoders"]
    nn --> gan["GANs"]
    nn --> utils["Utilities"]
    utils --> tensorboard["TensorBoard"]
    utils --> save["Save/Restore"]
    nn --> data["Data Management"]
    data --> dataset["Dataset API"]
    data --> tfrecords["TFRecords"]
    nn --> hw["Hardware Optimization"]
    hw --> multigpu["Multi-GPU Training"]
```

This structured approach allows learners to gradually build their understanding, starting with foundational concepts and working up to state-of-the-art architectures.

Sources: [README.md:11-50]()

## Implementation Approaches

The repository demonstrates different approaches to implementing TensorFlow code:

```mermaid
graph TD
    tf["TensorFlow Implementation Approaches"] --> low["Low-level API"]
    tf --> high["High-level API"]
    tf --> eager["Eager Execution"]
    
    low --> ops["Basic Operations - tf.matmul, tf.add"]
    low --> vars["Variables - tf.Variable, tf.placeholder"]
    low --> sess["Session API - tf.Session()"]
    
    high --> layers["Layers API - tf.layers"]
    high --> est["Estimator API - tf.estimator"]
    high --> keras["Keras API - tf.keras"]
    
    eager --> eagerops["Immediate Execution - No tf.Session"]
    eager --> tfe["Auto-differentiation - tf.Variable"]
    eager --> eagergrad["Gradient Calculation - GradientTape"]
```

Each example is implemented in one or more of these approaches, allowing users to understand the different programming paradigms in TensorFlow.

Sources: [README.md:92-117]()

## Key Examples Overview

### Basic Models

The repository covers fundamental machine learning algorithms:

| Model | Description | Implementation |
|-------|-------------|----------------|
| **Linear Regression** | Predict continuous values | TF v1 & v2, with and without eager execution |
| **Logistic Regression** | Binary classification | TF v1 & v2, with and without eager execution |
| **Word2Vec** | Word embeddings | Using skip-gram model on Wikipedia data |
| **Gradient Boosted Trees** | Tree-based ensemble | Using `tf.estimator.BoostedTreesClassifier` |
| **Nearest Neighbor** | Distance-based classification | TF v1 implementation |
| **K-Means** | Clustering algorithm | TF v1 implementation |

The Word2Vec example demonstrates how to build word embeddings from text data, using techniques like skip-gram with negative sampling:

```mermaid
graph TD
    w2v["Word2Vec Example"] --> corpus["Wikipedia Text Corpus"]
    w2v --> embed["Embedding Creation - tf.Variable"]
    w2v --> train["Training Process"]
    
    corpus --> tokens["Text Tokenization"]
    tokens --> vocab["Vocabulary Building"]
    
    embed --> lookup["tf.nn.embedding_lookup"]
    
    train --> batch["Batch Generation - skip_window"]
    train --> loss["NCE Loss - tf.nn.nce_loss"]
    train --> optim["Optimization - tf.optimizers.SGD"]
```

Sources: [README.md:96-105](), [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb:1-700](), [tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb:1-604]()

### Neural Networks

More advanced examples showcase various neural network architectures:

```mermaid
graph TD
    nn["Neural Network Examples"] --> sup["Supervised Learning"]
    nn --> unsup["Unsupervised Learning"]
    
    sup --> mlp["Multilayer Perceptron - tf.keras.layers.Dense"]
    sup --> cnn["Convolutional Neural Network - tf.keras.layers.Conv2D"]
    sup --> rnn["Recurrent Neural Network - tf.keras.layers.LSTM"]
    sup --> birnn["Bidirectional RNN - tf.keras.layers.Bidirectional"]
    sup --> dynrnn["Dynamic RNN - Variable length sequences"]
    
    unsup --> ae["Autoencoder - Encoder-Decoder Architecture"]
    unsup --> vae["Variational Autoencoder - Probabilistic Encoder"]
    unsup --> gan["GAN - Generator-Discriminator"]
    unsup --> dcgan["DCGAN - Convolutional GAN"]
```

Many neural network examples use the MNIST dataset, with different architectures applied to the same classification problem:

```mermaid
graph TD
    mnist["MNIST Dataset"] --> lr["Linear Regression Example"]
    mnist --> logr["Logistic Regression Example"]
    mnist --> nn["Neural Network Example"]
    mnist --> cnn["CNN Example"]
    mnist --> rnn["RNN Example"]
    
    lr --> tf_lr["tf.estimator.LinearRegressor"]
    logr --> tf_logr["tf.nn.sigmoid + Cross Entropy"]
    nn --> tf_nn["tf.keras.layers.Dense"]
    cnn --> tf_cnn["tf.keras.layers.Conv2D + MaxPooling2D"]
    rnn --> tf_rnn["tf.keras.layers.LSTM"]
```

Sources: [README.md:107-123](), [tensorflow_v2/README.md:19-32]()

### Utilities and Optimization

The repository also covers important practical aspects:

| Utility | Purpose | Key Components |
|---------|---------|----------------|
| **TensorBoard** | Visualization & monitoring | Graph visualization, metrics tracking |
| **Save/Restore** | Model persistence | Checkpoints, SavedModel format |
| **Custom Layers** | Model customization | Building custom TF components |
| **Data Management** | Efficient data pipelines | tf.data API, TFRecords, Data augmentation |
| **Multi-GPU Training** | Hardware optimization | Data parallelism, Training speed improvement |

The Multi-GPU example demonstrates how to distribute training across multiple GPUs for faster model training:

```mermaid
graph TD
    multigpu["Multi-GPU Training Example"] --> data_split["Data Splitting"]
    multigpu --> model_rep["Model Replication"]
    multigpu --> grad_sync["Gradient Synchronization"]
    
    data_split --> tf_split["batch_x = x[i * gpu_batch_size: (i+1) * gpu_batch_size]"]
    model_rep --> tf_device["with tf.device('/gpu:%i' % i)"]
    grad_sync --> tf_grad["average_gradients(tower_grads)"]
    grad_sync --> tf_apply["optimizer.apply_gradients(zip(gradients, variables))"]
```

Sources: [README.md:125-139](), [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:1-347]()

## Getting Started

To begin using the examples, you'll need to have TensorFlow installed:

```
pip install tensorflow  # CPU version
pip install tensorflow_gpu  # GPU version
```

Many examples utilize the MNIST dataset, which will be automatically downloaded when running the examples. For an introduction to machine learning concepts, see [Prerequisites and Getting Started](#2). For details on the MNIST dataset, see [MNIST Dataset Introduction](#2.1).

Sources: [README.md:57-80]()

## Dataset Support

The repository primarily uses the MNIST dataset for many examples, but also includes examples using other datasets:

- **MNIST**: Handwritten digit classification (automatically downloaded)
- **CIFAR-10**: Small image classification dataset (used in multi-GPU example)
- **Wikipedia Text**: Used for Word2Vec example
- **Boston Housing**: Used for Gradient Boosted Decision Tree example

Sources: [README.md:57-61](), [tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb:18-29](), [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:26-34]()

---

# Page: Prerequisites and Getting Started

# Prerequisites and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tensorflow_v2/README.md](tensorflow_v2/README.md)
- [tensorflow_v2/notebooks/0_Prerequisite/ml_introduction.ipynb](tensorflow_v2/notebooks/0_Prerequisite/ml_introduction.ipynb)
- [tensorflow_v2/notebooks/0_Prerequisite/mnist_dataset_intro.ipynb](tensorflow_v2/notebooks/0_Prerequisite/mnist_dataset_intro.ipynb)
- [tensorflow_v2/notebooks/1_Introduction/basic_operations.ipynb](tensorflow_v2/notebooks/1_Introduction/basic_operations.ipynb)
- [tensorflow_v2/notebooks/1_Introduction/helloworld.ipynb](tensorflow_v2/notebooks/1_Introduction/helloworld.ipynb)
- [tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb](tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb)
- [tensorflow_v2/notebooks/2_BasicModels/linear_regression.ipynb](tensorflow_v2/notebooks/2_BasicModels/linear_regression.ipynb)
- [tensorflow_v2/notebooks/2_BasicModels/logistic_regression.ipynb](tensorflow_v2/notebooks/2_BasicModels/logistic_regression.ipynb)
- [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb](tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb)
- [tensorflow_v2/notebooks/3_NeuralNetworks/autoencoder.ipynb](tensorflow_v2/notebooks/3_NeuralNetworks/autoencoder.ipynb)
- [tensorflow_v2/notebooks/3_NeuralNetworks/convolutional_network.ipynb](tensorflow_v2/notebooks/3_NeuralNetworks/convolutional_network.ipynb)
- [tensorflow_v2/notebooks/3_NeuralNetworks/convolutional_network_raw.ipynb](tensorflow_v2/notebooks/3_NeuralNetworks/convolutional_network_raw.ipynb)
- [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb](tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb)

</details>



This page covers the essential requirements and setup instructions for running the TensorFlow examples in this repository. It provides information on how to install TensorFlow, understand the repository structure, and prepare your environment for experimenting with the examples.

For an introduction to machine learning concepts, see [Machine Learning Introduction](#2.1).
For a detailed overview of the MNIST dataset (used in many examples), see [MNIST Dataset Introduction](#2.1).

## System Requirements

Before diving into TensorFlow examples, ensure your system meets the necessary requirements:

### Hardware Requirements
- **CPU**: Any modern CPU will work for basic examples
- **RAM**: Minimum 4GB (8GB+ recommended)
- **GPU**: Optional but recommended for faster training
  - CUDA-compatible NVIDIA GPU (for GPU acceleration)
  - Appropriate CUDA drivers and cuDNN installed

### Software Requirements
- **Python**: Version 3.5+ (3.7 or 3.8 recommended)
- **Package Manager**: pip or conda

Sources: [README.md:63-81](). [tensorflow_v2/README.md:47-57]()

## TensorFlow Installation

The examples in this repository use TensorFlow 2.0+. TensorFlow installation is straightforward using pip:

```bash
# CPU version
pip install tensorflow==2.0.0

# GPU version 
pip install tensorflow_gpu==2.0.0
```

For the most up-to-date installation instructions or platform-specific guidance, refer to the [official TensorFlow installation guide](https://www.tensorflow.org/install/).

Sources: [tensorflow_v2/README.md:47-57](). [README.md:63-81]()

## Repository Structure

The TensorFlow Examples repository is organized into several sections based on complexity and TensorFlow version support.

### TensorFlow v1 vs v2

```mermaid
graph TB
    Root["TensorFlow-Examples Repository"] --> V1["TensorFlow v1"]
    Root --> V2["TensorFlow v2"]
    
    V1 --> V1Examples[/"Legacy Examples"/]
    V2 --> V2Examples[/"Current Examples"/]
    
    class Root,V1,V2 bold
```

The repository contains examples for both TensorFlow 1.x and 2.x. As of May 2020, all default examples have moved to TensorFlow 2.x. TensorFlow 1.x examples are maintained in a separate directory for reference.

### Example Organization

```mermaid
graph TD
    TFExamples["TensorFlow v2 Examples"] --> Prereq["0 - Prerequisite"]
    TFExamples --> Intro["1 - Introduction"]
    TFExamples --> Models["2 - Basic Models"]
    TFExamples --> NN["3 - Neural Networks"]
    TFExamples --> Utils["4 - Utilities"]
    TFExamples --> Data["5 - Data Management"]
    TFExamples --> HW["6 - Hardware"]
    
    Prereq --> ML["ML Introduction"]
    Prereq --> MNIST["MNIST Dataset Intro"]
    
    Intro --> Hello["Hello World"]
    Intro --> Basic["Basic Operations"]
    
    Models --> Linear["Linear Regression"]
    Models --> Logistic["Logistic Regression"]
    Models --> Word2Vec["Word2Vec"]
    Models --> GBDT["Gradient Boosted Trees"]
    
    NN --> Supervised["Supervised Learning"]
    NN --> Unsupervised["Unsupervised Learning"]
    
    Supervised --> SimpleNN["Simple Neural Network"]
    Supervised --> CNN["Convolutional Network"]
    Supervised --> RNN["Recurrent Network"]
    
    Unsupervised --> AutoEnc["Auto-Encoder"]
    Unsupervised --> DCGAN["DCGAN"]
    
    Utils --> SaveRestore["Save/Restore Model"]
    Utils --> CustomLayers["Custom Layers"]
    Utils --> TB["TensorBoard"]
    
    Data --> LoadData["Load Data"]
    Data --> TFRecords["TFRecords"]
    Data --> ImgTrans["Image Transformation"]
    
    HW --> MultiGPU["Multi-GPU Training"]
    
    class TFExamples bold
```

Examples are organized by complexity and functionality, starting from basic prerequisites through advanced neural network architectures.

Sources: [README.md:9-51](). [tensorflow_v2/README.md:5-45]()

## Dataset Overview

Many examples in this repository use standard datasets for training and testing. The most commonly used is the MNIST dataset.

### MNIST Dataset

The MNIST dataset contains 60,000 training images and 10,000 testing images of handwritten digits (0-9). Each image is a 28x28 pixel grayscale image.

- **Features**: 784 (28×28 pixels, flattened)
- **Classes**: 10 (digits 0-9)
- **Image Format**: Grayscale, normalized to [0,1]

```mermaid
graph LR
    Data["MNIST Dataset"] --> Train["Training Set (60,000 images)"]
    Data --> Test["Testing Set (10,000 images)"]
    Train --> Feature["28×28 pixel images\nflattened to 784 features"]
    Test --> Feature
    Feature --> Norm["Normalized pixel values (0-1)"]
```

The dataset is automatically downloaded when running examples that use it. No manual downloading is required.

Sources: [tensorflow_v2/notebooks/0_Prerequisite/mnist_dataset_intro.ipynb:7-28](). [README.md:57-61]()

## Running the Examples

The examples in this repository are provided in two formats:

### Using Jupyter Notebooks

1. Install Jupyter if you haven't already:
   ```bash
   pip install jupyter
   ```

2. Navigate to the repository directory:
   ```bash
   cd TensorFlow-Examples
   ```

3. Launch Jupyter Notebook:
   ```bash
   jupyter notebook
   ```

4. Browse to the desired example notebook (.ipynb file) and open it

### Running Python Scripts

For examples provided as Python scripts:

1. Navigate to the example directory:
   ```bash
   cd TensorFlow-Examples/tensorflow_v2/examples/
   ```

2. Run the Python script:
   ```bash
   python example_script.py
   ```

Sources: [README.md:65-70](). [tensorflow_v2/notebooks/1_Introduction/helloworld.ipynb:1-42]()

## Example Workflow Pattern

Most examples in the repository follow a similar structure and workflow:

```mermaid
flowchart TD
    A["1. Import Libraries"] --> B["2. Define Parameters"]
    B --> C["3. Load & Prepare Data"]
    C --> D["4. Define Model Architecture"]
    D --> E["5. Define Loss & Optimizer"]
    E --> F["6. Training Loop"]
    F --> G["7. Evaluate Model"]
    G --> H["8. Visualize Results (Optional)"]
```

This consistent pattern makes it easy to understand and modify the examples to suit your needs.

Sources: [tensorflow_v2/notebooks/2_BasicModels/linear_regression.ipynb:1-159](). [tensorflow_v2/notebooks/2_BasicModels/logistic_regression.ipynb:1-241]()

## Getting Started with TensorFlow Basics

If you're new to TensorFlow, we recommend starting with these introductory examples:

| Example | Description | Concepts Covered |
|---------|-------------|------------------|
| Hello World | Simple tensor creation and operation | Tensors, printing values |
| Basic Operations | Fundamental tensor operations | Arithmetic operations, matrix multiplication |
| Linear Regression | Implement a simple linear regression | Variables, gradients, optimization |
| Logistic Regression | Binary classification example | Classification, cross-entropy loss |

### Basic TensorFlow Concepts

```mermaid
graph TD
    TF["TensorFlow Core Concepts"] --> Tensors["Tensors\n(Multi-dimensional arrays)"]
    TF --> Variables["Variables\n(Mutable tensors)"]
    TF --> Ops["Operations\n(Computations on tensors)"]
    TF --> Graph["Computation Graph\n(Series of operations)"]
    TF --> GradTape["GradientTape\n(Automatic differentiation)"]
    TF --> Model["Models\n(Neural network architectures)"]
    
    Tensors --> D1["0D: Scalar"]
    Tensors --> D2["1D: Vector"]
    Tensors --> D3["2D: Matrix"]
    Tensors --> DN["ND: Tensor"]
```

Sources: [tensorflow_v2/notebooks/1_Introduction/basic_operations.ipynb:1-148](). [tensorflow_v2/notebooks/1_Introduction/helloworld.ipynb:1-42]()

## Next Steps

After going through the basic examples, proceed to more advanced topics:

1. **Neural Networks** - Explore different neural network architectures like Convolutional Neural Networks (CNNs) and Recurrent Neural Networks (RNNs)
2. **TensorFlow Utilities** - Learn how to save and restore models, use TensorBoard for visualization
3. **Data Management** - Understand efficient data loading and preprocessing with TensorFlow
4. **Multi-GPU Training** - Scale training across multiple GPUs for larger models

Sources: [README.md:25-51](). [tensorflow_v2/README.md:19-45]()

---

# Page: MNIST Dataset Introduction

# MNIST Dataset Introduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_v2/notebooks/0_Prerequisite/ml_introduction.ipynb](tensorflow_v2/notebooks/0_Prerequisite/ml_introduction.ipynb)
- [tensorflow_v2/notebooks/0_Prerequisite/mnist_dataset_intro.ipynb](tensorflow_v2/notebooks/0_Prerequisite/mnist_dataset_intro.ipynb)
- [tensorflow_v2/notebooks/1_Introduction/basic_operations.ipynb](tensorflow_v2/notebooks/1_Introduction/basic_operations.ipynb)
- [tensorflow_v2/notebooks/1_Introduction/helloworld.ipynb](tensorflow_v2/notebooks/1_Introduction/helloworld.ipynb)
- [tensorflow_v2/notebooks/2_BasicModels/linear_regression.ipynb](tensorflow_v2/notebooks/2_BasicModels/linear_regression.ipynb)
- [tensorflow_v2/notebooks/2_BasicModels/logistic_regression.ipynb](tensorflow_v2/notebooks/2_BasicModels/logistic_regression.ipynb)
- [tensorflow_v2/notebooks/3_NeuralNetworks/autoencoder.ipynb](tensorflow_v2/notebooks/3_NeuralNetworks/autoencoder.ipynb)
- [tensorflow_v2/notebooks/3_NeuralNetworks/convolutional_network.ipynb](tensorflow_v2/notebooks/3_NeuralNetworks/convolutional_network.ipynb)
- [tensorflow_v2/notebooks/3_NeuralNetworks/convolutional_network_raw.ipynb](tensorflow_v2/notebooks/3_NeuralNetworks/convolutional_network_raw.ipynb)

</details>



This document provides an overview of the MNIST dataset, which is used throughout the TensorFlow-Examples repository. It covers the dataset characteristics, loading methods, and common preprocessing steps necessary before using it in machine learning models.

## Dataset Overview

The MNIST (Modified National Institute of Standards and Technology) dataset is a collection of handwritten digits widely used for training and testing in the field of machine learning. It serves as a standard benchmark dataset for image classification tasks.

Key characteristics:
- 60,000 training images
- 10,000 testing images
- Images are 28x28 pixels grayscale
- Each image represents a digit from 0 to 9
- Images have been size-normalized and centered
- Values range from 0 to 1 (after normalization)

![MNIST Sample Digits](http://neuralnetworksanddeeplearning.com/images/mnist_100_digits.png)

Sources:
- [tensorflow_v2/notebooks/0_Prerequisite/mnist_dataset_intro.ipynb:9-16]()
- [tensorflow_v2/notebooks/2_BasicModels/logistic_regression.ipynb:21-29]()

## MNIST Data Structure

The MNIST dataset is organized to facilitate training and evaluation of machine learning models:

```mermaid
flowchart TB
    mnist["MNIST Dataset"] --> train["Training Set\n(60,000 samples)"]
    mnist --> test["Test Set\n(10,000 samples)"]
    
    train --> train_img["Images\n28×28 pixels\n784 features when flattened"]
    train --> train_lab["Labels\n0-9 digits"]
    
    test --> test_img["Images\n28×28 pixels\n784 features when flattened"]
    test --> test_lab["Labels\n0-9 digits"]
    
    train_img --> processed["Processed Images\n- Normalized (0-1)\n- Flattened to 1D arrays\n- Ready for model input"]
    test_img --> processed
```

Sources:
- [tensorflow_v2/notebooks/0_Prerequisite/mnist_dataset_intro.ipynb:9-16]()
- [tensorflow_v2/notebooks/3_NeuralNetworks/convolutional_network_raw.ipynb:21-34]()
- [tensorflow_v2/notebooks/3_NeuralNetworks/autoencoder.ipynb:26-34]()

## Loading the Dataset

In TensorFlow, there are two primary methods for loading the MNIST dataset:

### Method 1: Using TensorFlow Legacy Input Pipeline

```python
# Import MNIST
from tensorflow.examples.tutorials.mnist import input_data
mnist = input_data.read_data_sets("/tmp/data/", one_hot=True)

# Load data
X_train = mnist.train.images
Y_train = mnist.train.labels
X_test = mnist.test.images
Y_test = mnist.test.labels
```

### Method 2: Using Keras Datasets API (Modern Approach)

```python
# Prepare MNIST data
from tensorflow.keras.datasets import mnist
(x_train, y_train), (x_test, y_test) = mnist.load_data()
```

```mermaid
flowchart TD
    subgraph "MNIST Data Loading Flow"
        A["Import MNIST Module"] -->|"TF Legacy"| B["input_data.read_data_sets()"]
        A -->|"Modern Approach"| C["mnist.load_data()"]
        
        B --> D["mnist.train.images\nmnist.train.labels"]
        B --> E["mnist.test.images\nmnist.test.labels"]
        
        C --> F["(x_train, y_train)\n(x_test, y_test)"]
        
        D --> G["Model Training"]
        E --> H["Model Evaluation"]
        F --> I["Preprocessing"]
        I --> G
        I --> H
    end
```

Sources:
- [tensorflow_v2/notebooks/0_Prerequisite/mnist_dataset_intro.ipynb:27-41]()
- [tensorflow_v2/notebooks/2_BasicModels/logistic_regression.ipynb:67-75]()
- [tensorflow_v2/notebooks/3_NeuralNetworks/autoencoder.ipynb:75-83]()

## Preprocessing Steps

Before feeding the MNIST data into machine learning models, several preprocessing steps are typically applied:

1. **Type Conversion**: Convert images to float32
2. **Reshaping**: Flatten 28×28 images to 1D arrays of 784 features (if needed)
3. **Normalization**: Scale pixel values from [0, 255] to [0, 1]
4. **Batching and Shuffling**: Prepare data batches for efficient training

```python
# Convert to float32
x_train, x_test = np.array(x_train, np.float32), np.array(x_test, np.float32)

# Flatten images to 1-D vector of 784 features (28*28)
x_train, x_test = x_train.reshape([-1, num_features]), x_test.reshape([-1, num_features])

# Normalize images value from [0, 255] to [0, 1]
x_train, x_test = x_train / 255., x_test / 255.
```

```mermaid
flowchart LR
    subgraph "MNIST Preprocessing Pipeline"
        A["Raw MNIST Data"] --> B["Type Conversion\nnp.float32"]
        B --> C["Reshaping\n(if needed)"]
        C --> D["Normalization\nDivide by 255"]
        D --> E["Data Batching\nwith tf.data.Dataset"]
        E --> F["Shuffling\n& Prefetching"]
        F --> G["Ready for Model"]
    end
```

Sources:
- [tensorflow_v2/notebooks/2_BasicModels/logistic_regression.ipynb:67-75]()
- [tensorflow_v2/notebooks/3_NeuralNetworks/convolutional_network_raw.ipynb:67-75]()

## Batch Processing

For training efficiency, MNIST data is typically processed in batches:

### Legacy Method

```python
# Get the next 64 images array and labels
batch_X, batch_Y = mnist.train.next_batch(64)
```

### Modern Method with tf.data API

```python
# Use tf.data API to shuffle and batch data
train_data = tf.data.Dataset.from_tensor_slices((x_train, y_train))
train_data = train_data.repeat().shuffle(5000).batch(batch_size).prefetch(1)

# Iterate through batches during training
for step, (batch_x, batch_y) in enumerate(train_data.take(training_steps)):
    # Training operations here
```

Sources:
- [tensorflow_v2/notebooks/0_Prerequisite/mnist_dataset_intro.ipynb:56-58]()
- [tensorflow_v2/notebooks/2_BasicModels/logistic_regression.ipynb:84-86]()
- [tensorflow_v2/notebooks/3_NeuralNetworks/convolutional_network_raw.ipynb:90-92]()

## MNIST Usage in Repository Models

The MNIST dataset is used in numerous examples throughout the repository, with varying levels of complexity:

```mermaid
flowchart LR
    subgraph "MNIST Usage in Models"
        mnist["MNIST Dataset"] --> basic["Basic Models"]
        mnist --> nn["Neural Networks"]
        
        basic --> lr["Logistic Regression\nlogistic_regression.ipynb"]
        basic --> linreg["Linear Regression\nlinear_regression.ipynb"]
        basic --> knn["K-Nearest Neighbors\nnearest_neighbor.ipynb"]
        
        nn --> mlp["Multi-layer Perceptron\nneural_network.ipynb"]
        nn --> cnn["Convolutional Network\nconvolutional_network.ipynb"]
        nn --> ae["Autoencoder\nautoencoder.ipynb"]
        nn --> gan["GAN\ndcgan.ipynb"]
    end
```

| Model Type | Notebook | MNIST Implementation |
|------------|----------|----------------------|
| Logistic Regression | logistic_regression.ipynb | Binary classification with one-hot encoded labels |
| Neural Network | neural_network.ipynb | Basic multi-layer network for digit classification |
| Convolutional Network | convolutional_network.ipynb | CNN architecture for improved accuracy |
| Autoencoder | autoencoder.ipynb | Unsupervised learning for dimensionality reduction |

Sources:
- [tensorflow_v2/notebooks/2_BasicModels/logistic_regression.ipynb:7-14]()
- [tensorflow_v2/notebooks/3_NeuralNetworks/convolutional_network_raw.ipynb:7-15]()
- [tensorflow_v2/notebooks/3_NeuralNetworks/autoencoder.ipynb:7-13]()

## Visualizing MNIST Data

To visualize MNIST digits in your application, matplotlib can be used:

```python
import matplotlib.pyplot as plt

# Display a single image
plt.imshow(np.reshape(x_train[0], [28, 28]), cmap='gray')
plt.show()

# Display model prediction
print("Model prediction:", np.argmax(predictions[0]))
```

This produces grayscale images of the handwritten digits, which is useful for understanding what the model sees and how it makes predictions.

Sources:
- [tensorflow_v2/notebooks/3_NeuralNetworks/convolutional_network_raw.ipynb:298-404]()

## Additional Resources

For more information on the MNIST dataset, visit the official website: http://yann.lecun.com/exdb/mnist/

Sources:
- [tensorflow_v2/notebooks/0_Prerequisite/mnist_dataset_intro.ipynb:65]()
- [tensorflow_v2/notebooks/2_BasicModels/logistic_regression.ipynb:29]()

---

# Page: Basic Models

# Basic Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tensorflow_v2/README.md](tensorflow_v2/README.md)
- [tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb](tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb)
- [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb](tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb)
- [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb](tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb)

</details>



## Purpose and Scope

This document provides an overview of basic machine learning models implemented in the TensorFlow-Examples repository. These models represent fundamental machine learning algorithms that serve as building blocks for more complex architectures. This section covers regression models, classification models, tree-based models, and text processing models, all implemented using TensorFlow 2.0+.

For neural network implementations, see [Neural Networks](#4).

Sources: [README.md:19-23](), [tensorflow_v2/README.md:13-17]()

## Basic Models Overview

The following diagram illustrates the taxonomy of basic models available in the repository:

```mermaid
graph TD
    BasicModels["Basic Models"] --> LinearModels["Linear Models"]
    BasicModels --> TreeBasedModels["Tree-based Models"]
    BasicModels --> TextModels["Text Processing Models"]
    
    LinearModels --> LinearReg["Linear Regression"]
    LinearModels --> LogisticReg["Logistic Regression"]
    
    TreeBasedModels --> GBDT["Gradient Boosted Decision Trees"]
    
    TextModels --> Word2Vec["Word2Vec (Word Embedding)"]

    classDef model stroke:#333,stroke-width:1px;
    class LinearReg,LogisticReg,GBDT,Word2Vec model;
```

Sources: [README.md:19-23](), [tensorflow_v2/README.md:13-17]()

## Implementation Architecture

Basic models in the repository follow a consistent implementation architecture, making it easier to understand and compare different algorithms:

```mermaid
graph LR
    Data["Data Source"] --> Preprocess["Data Preprocessing"]
    Preprocess --> Train["Model Training"]
    Train --> Evaluate["Model Evaluation"]
    
    subgraph "Model Components"
        ModelDef["Model Definition"]
        Loss["Loss Function"]
        Opt["Optimizer"]
    end
    
    ModelDef --> Train
    Loss --> Train
    Opt --> Train
```

Sources: [tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb:36-46](), [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb:22-33]()

## Linear Models

### Linear Regression

Linear Regression is a fundamental algorithm that models the relationship between a dependent variable and one or more independent variables by fitting a linear equation to the observed data.

Key implementation aspects:
- Uses mean squared error as the loss function
- Typically uses gradient descent optimizer
- Predictions are continuous values

### Logistic Regression

Logistic Regression is a classification algorithm used when the dependent variable is categorical. It uses a logistic function to model the probability of a certain class.

Key implementation aspects:
- Uses cross-entropy as the loss function
- Outputs probability values between 0 and 1
- Primarily used for binary classification problems (can be extended for multi-class)

Sources: [README.md:20-21](), [tensorflow_v2/README.md:14-15]()

## Tree-based Models

### Gradient Boosted Decision Trees (GBDT)

GBDT is an ensemble learning technique that builds multiple decision trees sequentially, with each tree correcting errors made by the previous ones.

The repository implements GBDT for both classification and regression tasks using TensorFlow's Estimator API:

```mermaid
graph TD
    Data["Input Data"] --> FeatureColumns["Feature Columns"]
    FeatureColumns --> Estimator["TF Estimator API"]
    Estimator --> Models["GBDT Models"]
    
    Models --> Classifier["BoostedTreesClassifier"]
    Models --> Regressor["BoostedTreesRegressor"]
    
    Classifier --> Train1["train()"]
    Classifier --> Eval1["evaluate()"]
    
    Regressor --> Train2["train()"]
    Regressor --> Eval2["evaluate()"]
```

Key parameters for GBDT models include:
- Number of trees (`n_trees`)
- Maximum depth of trees (`max_depth`)
- Learning rate
- Regularization parameters (L1 and L2)

Sources: [tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb:36-70](), [tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb:144-153](), [tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb:428-436]()

## Text Processing Models

### Word2Vec (Word Embedding)

Word2Vec is a technique for natural language processing that represents words as vectors in a continuous vector space, where semantically similar words are mapped to nearby points.

The implementation in the repository:
- Uses Skip-gram architecture to predict context words from target words
- Applies Noise Contrastive Estimation (NCE) loss for efficient training
- Utilizes TensorFlow's embedding lookup functionality

```mermaid
graph TD
    Text["Text Corpus"] --> Preprocess["Preprocess Text"]
    Preprocess --> BuildVocabulary["Build Vocabulary"]
    BuildVocabulary --> SkipGram["Skip-gram Model"]
    SkipGram --> NCELoss["NCE Loss"]
    NCELoss --> Optimizer["Optimizer"]
    Optimizer --> WordEmbeddings["Word Embeddings"]
    
    WordEmbeddings --> Similarity["Compute Similarity"]
    Similarity --> Evaluation["Nearest Neighbors"]
```

Key components in the Word2Vec implementation:
- Word embeddings matrix (vocabulary size × embedding dimension)
- Context generation with skip window
- Negative sampling for efficient training
- Cosine similarity for word similarity evaluation

Sources: [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb:7-14](), [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb:51-57](), [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb:174-200]()

## Common Implementation Patterns

All basic models in the repository share several common implementation patterns:

1. **Data Processing**:
   - Loading and preprocessing data
   - Splitting data into training and testing sets
   - Converting to appropriate TensorFlow data formats

2. **Model Definition**:
   - Defining model architecture
   - Setting hyperparameters
   - Creating appropriate TensorFlow variables

3. **Training Loop**:
   - Defining loss functions
   - Setting up optimizers
   - Implementing batch training

4. **Evaluation**:
   - Computing metrics (accuracy, loss, etc.)
   - Visualizing results
   - Model performance assessment

| Model Type | Typical Loss Function | Common Optimizer | Output Type |
|------------|----------------------|------------------|-------------|
| Linear Regression | Mean Squared Error | SGD, Adam | Continuous values |
| Logistic Regression | Cross-Entropy | SGD, Adam | Probabilities (0-1) |
| GBDT | Various (depends on task) | Boosting | Class labels or values |
| Word2Vec | NCE Loss | SGD, Adam | Word vectors |

Sources: [tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb:108-120](), [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb:136-166]()

## Integration with TensorFlow 2.0+ Features

The basic models in this repository leverage several key TensorFlow 2.0+ features:

1. **Eager Execution**: Models use eager execution for immediate evaluation of operations
2. **tf.function Decorator**: Used for performance optimization where appropriate
3. **TensorFlow Datasets API**: Used for efficient data loading and preprocessing
4. **GradientTape API**: Used for automatic differentiation in optimization

```mermaid
graph LR
    TF2["TensorFlow 2.0+"] --> EagerExec["Eager Execution"]
    TF2 --> Function["tf.function"]
    TF2 --> DataAPI["tf.data API"]
    TF2 --> GradTape["GradientTape API"]
    
    EagerExec --> Models["Basic Models"]
    Function --> Models
    DataAPI --> Models
    GradTape --> Models
```

Sources: [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb:222-234](), [tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb:108-117]()

## Hardware Considerations

While most basic models can run efficiently on CPU, some implementations (particularly Word2Vec with large vocabularies) may benefit from GPU acceleration. The repository includes examples of running models on different hardware configurations, including multi-GPU setups for larger models.

The Gradient Boosted Decision Trees implementation specifically uses CPU-only operations, as noted in the code:

```python
# Ignore all GPUs (current TF GBDT does not support GPU).
import os
os.environ["CUDA_VISIBLE_DEVICES"] = ""
```

For examples of multi-GPU training for more complex models, see [Hardware Optimization](#7).

Sources: [tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb:39-42](), [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:7-26]()

## Relationship to Other Repository Sections

Basic Models serve as a foundation for understanding more complex neural network architectures covered in later sections. They also demonstrate fundamental TensorFlow concepts that are used throughout the repository.

```mermaid
graph TD
    Prerequisites["Prerequisites"] --> BasicModels["Basic Models"]
    BasicModels --> NeuralNetworks["Neural Networks"]
    BasicModels --> Utils["Utilities"]
    BasicModels --> Data["Data Management"]
    
    subgraph "Learning Flow"
        Prerequisites
        BasicModels
        NeuralNetworks
    end
```

Sources: [README.md:11-14](), [README.md:19-23](), [README.md:25-38]()

---

# Page: Linear Regression

# Linear Regression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/1_Introduction/basic_operations.py](examples/1_Introduction/basic_operations.py)
- [examples/1_Introduction/helloworld.py](examples/1_Introduction/helloworld.py)
- [examples/2_BasicModels/linear_regression.py](examples/2_BasicModels/linear_regression.py)
- [examples/2_BasicModels/linear_regression_eager_api.py](examples/2_BasicModels/linear_regression_eager_api.py)
- [notebooks/2_BasicModels/linear_regression.ipynb](notebooks/2_BasicModels/linear_regression.ipynb)

</details>



## Overview

This page describes the implementation of linear regression using TensorFlow in the codebase. Linear regression is a fundamental algorithm for predicting a continuous target variable based on one or more input features. The repository provides two implementations: a traditional graph-based approach and an implementation using TensorFlow's Eager API.

Sources:
- [examples/2_BasicModels/linear_regression.py]()
- [examples/2_BasicModels/linear_regression_eager_api.py]()

## Linear Regression Concept

Linear regression models the relationship between input variables and a continuous output variable by fitting a linear equation to the observed data. The hypothesis function for linear regression can be represented as:

```
y = W * x + b
```

Where:
- `y` is the predicted output
- `x` is the input feature
- `W` is the weight parameter
- `b` is the bias parameter

The model's goal is to find the optimal values for `W` and `b` that minimize the prediction error.

```mermaid
flowchart LR
    A["Input Data (x)"] --> B["Linear Model (y = W*x + b)"]
    B --> C["Predicted Output (y)"]
    D["Actual Output"] --> E["Calculate Error"]
    C --> E
    E --> F["Update Parameters (W, b)"]
    F --> B
```

Sources:
- [examples/2_BasicModels/linear_regression.py:36]()
- [examples/2_BasicModels/linear_regression_eager_api.py:35-37]()

## Dataset

Both implementations use the same dataset for training and testing. The training data consists of pairs of x and y values, where there is an underlying linear relationship with some noise.

```mermaid
graph LR
    A["Training Data"] --> B["X Values (Input)"]
    A --> C["Y Values (Output)"]
    B --> D["Model Training"]
    C --> D
    D --> E["Trained Model"]
    F["Test Data"] --> G["Model Evaluation"]
    E --> G
```

Sources:
- [examples/2_BasicModels/linear_regression.py:20-24]()
- [examples/2_BasicModels/linear_regression_eager_api.py:18-23]()

## Graph-Based Implementation

The traditional TensorFlow implementation defines a computational graph that is executed in a TensorFlow session.

### Key Components

1. **Placeholders for Input Data**:
   - `X`: Placeholder for input feature
   - `Y`: Placeholder for target value

2. **Model Parameters**:
   - `W`: Weight variable initialized with random value
   - `b`: Bias variable initialized with random value

3. **Model Definition**:
   - Linear equation: `pred = tf.add(tf.multiply(X, W), b)`

4. **Loss Function**:
   - Mean Squared Error: `cost = tf.reduce_sum(tf.pow(pred-Y, 2))/(2*n_samples)`

5. **Optimization**:
   - Gradient Descent: `optimizer = tf.train.GradientDescentOptimizer(learning_rate).minimize(cost)`

### Training Process

1. Initialize variables
2. For each epoch:
   - For each training example:
     - Update model parameters using gradient descent
   - Calculate and display cost
3. After training, show the final model parameters and visualize the results

```mermaid
graph TD
    A["Define Placeholders (X, Y)"] --> B["Define Variables (W, b)"]
    B --> C["Define Model (pred = W*X + b)"]
    C --> D["Define Loss Function (MSE)"]
    D --> E["Define Optimizer (Gradient Descent)"]
    E --> F["Initialize Variables"]
    F --> G["Training Loop"]
    G --> H["Update Parameters"]
    H --> G
    G --> I["Calculate Final Cost"]
    I --> J["Visualize Results"]
```

Sources:
- [examples/2_BasicModels/linear_regression.py:27-71]()

## Eager API Implementation

The Eager API implementation uses TensorFlow's Eager execution, which evaluates operations immediately without building a computational graph.

### Key Components

1. **Data Preparation**:
   - `train_X`: Input feature values
   - `train_Y`: Target values

2. **Model Parameters**:
   - `W`: Weight variable initialized with random value
   - `b`: Bias variable initialized with random value

3. **Model Definition**:
   - Function: `linear_regression(inputs) = inputs * W + b`

4. **Loss Function**:
   - Mean Square Error: `mean_square_fn(model_fn, inputs, labels)`

5. **Optimization**:
   - Gradient Descent with implicit gradients: `optimizer.apply_gradients(grad(linear_regression, train_X, train_Y))`

### Training Process

1. Enable Eager execution with `tf.enable_eager_execution()`
2. Initialize variables
3. Calculate initial cost
4. For each step:
   - Apply gradients to update model parameters
   - Display current cost and parameters
5. Visualize the results

```mermaid
graph TD
    A["Enable Eager Execution"] --> B["Initialize Variables (W, b)"]
    B --> C["Define Linear Regression Function"]
    C --> D["Define Mean Square Error Function"]
    D --> E["Define Optimizer and Gradients"]
    E --> F["Calculate Initial Cost"]
    F --> G["Training Loop"]
    G --> H["Apply Gradients to Update Parameters"]
    H --> G
    G --> I["Visualize Results"]
```

Sources:
- [examples/2_BasicModels/linear_regression_eager_api.py:14-69]()

## Comparison Between Implementations

| Feature | Graph-Based Approach | Eager API Approach |
|---------|---------------------|-------------------|
| Execution Model | Defines a computational graph, executed in a session | Immediate execution without graph building |
| Code Structure | Uses placeholders, variables, and operations | Uses functions and eager variables |
| Gradient Calculation | Automatically calculated by the optimizer | Uses implicit gradients with `tfe.implicit_gradients` |
| Debugging | More difficult due to graph abstraction | Easier with immediate evaluation |
| Training Loop | Requires session to run operations | Direct execution of operations |

## Implementation Details

### Graph-Based Approach

The graph-based approach follows these steps:

1. Define input placeholders:
   ```python
   X = tf.placeholder("float")
   Y = tf.placeholder("float")
   ```

2. Initialize model parameters:
   ```python
   W = tf.Variable(rng.randn(), name="weight")
   b = tf.Variable(rng.randn(), name="bias")
   ```

3. Define the linear model:
   ```python
   pred = tf.add(tf.multiply(X, W), b)
   ```

4. Define the loss function (Mean Squared Error):
   ```python
   cost = tf.reduce_sum(tf.pow(pred-Y, 2))/(2*n_samples)
   ```

5. Define the optimizer:
   ```python
   optimizer = tf.train.GradientDescentOptimizer(learning_rate).minimize(cost)
   ```

6. Initialize variables and run the training loop in a session:
   ```python
   with tf.Session() as sess:
       sess.run(init)
       for epoch in range(training_epochs):
           for (x, y) in zip(train_X, train_Y):
               sess.run(optimizer, feed_dict={X: x, Y: y})
   ```

7. Visualize the results:
   ```python
   plt.plot(train_X, train_Y, 'ro', label='Original data')
   plt.plot(train_X, sess.run(W) * train_X + sess.run(b), label='Fitted line')
   ```

Sources:
- [examples/2_BasicModels/linear_regression.py:28-72]()

### Eager API Approach

The Eager API approach follows these steps:

1. Enable Eager execution:
   ```python
   tf.enable_eager_execution()
   tfe = tf.contrib.eager
   ```

2. Initialize model parameters:
   ```python
   W = tfe.Variable(np.random.randn())
   b = tfe.Variable(np.random.randn())
   ```

3. Define the linear regression function:
   ```python
   def linear_regression(inputs):
       return inputs * W + b
   ```

4. Define the mean square error function:
   ```python
   def mean_square_fn(model_fn, inputs, labels):
       return tf.reduce_sum(tf.pow(model_fn(inputs) - labels, 2)) / (2 * n_samples)
   ```

5. Define the optimizer and gradients:
   ```python
   optimizer = tf.train.GradientDescentOptimizer(learning_rate=learning_rate)
   grad = tfe.implicit_gradients(mean_square_fn)
   ```

6. Run the training loop:
   ```python
   for step in range(num_steps):
       optimizer.apply_gradients(grad(linear_regression, train_X, train_Y))
   ```

7. Visualize the results:
   ```python
   plt.plot(train_X, train_Y, 'ro', label='Original data')
   plt.plot(train_X, np.array(W * train_X + b), label='Fitted line')
   ```

Sources:
- [examples/2_BasicModels/linear_regression_eager_api.py:15-68]()

## Visualization

Both implementations include visualization to show the original data points and the fitted regression line. After training, they also test the model on a separate test dataset to evaluate its performance.

```mermaid
graph LR
    A["Original Data Points"] --> B["Training Process"]
    B --> C["Fitted Regression Line"]
    D["Test Data"] --> E["Model Evaluation"]
    C --> E
    E --> F["Visualization of Test Results"]
```

Sources:
- [examples/2_BasicModels/linear_regression.py:68-89]()
- [examples/2_BasicModels/linear_regression_eager_api.py:65-68]()

## Key Parameters

| Parameter | Graph-Based | Eager API | Description |
|-----------|-------------|-----------|-------------|
| `learning_rate` | 0.01 | 0.01 | Step size for gradient descent |
| `training_epochs` | 1000 | N/A | Number of training iterations in graph-based approach |
| `num_steps` | N/A | 1000 | Number of training iterations in Eager API approach |
| `display_step` | 50 | 100 | How often to display training progress |

Sources:
- [examples/2_BasicModels/linear_regression.py:16-18]()
- [examples/2_BasicModels/linear_regression_eager_api.py:25-28]()

## Conclusion

The linear regression implementations in this repository demonstrate how to create, train, and evaluate a simple linear regression model using TensorFlow. The two approaches (graph-based and Eager API) show different programming paradigms in TensorFlow, with the Eager API offering a more intuitive, Pythonic interface for machine learning.

---

# Page: Logistic Regression

# Logistic Regression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/1_Introduction/basic_eager_api.py](examples/1_Introduction/basic_eager_api.py)
- [examples/2_BasicModels/logistic_regression.py](examples/2_BasicModels/logistic_regression.py)
- [examples/2_BasicModels/logistic_regression_eager_api.py](examples/2_BasicModels/logistic_regression_eager_api.py)
- [examples/3_NeuralNetworks/neural_network_eager_api.py](examples/3_NeuralNetworks/neural_network_eager_api.py)
- [notebooks/2_BasicModels/logistic_regression.ipynb](notebooks/2_BasicModels/logistic_regression.ipynb)

</details>



This document explains the logistic regression implementations in the TensorFlow-Examples repository. It covers both traditional graph-based TensorFlow and the Eager API approaches. For more complex neural network models that build upon these techniques, see [Neural Networks](#4).

## Overview

Logistic regression is a fundamental classification algorithm implemented in this repository to demonstrate basic TensorFlow concepts. The examples use the MNIST dataset to classify handwritten digits (0-9), showcasing how to build, train, and evaluate a simple classification model using TensorFlow.

Sources: [examples/2_BasicModels/logistic_regression.py](), [examples/2_BasicModels/logistic_regression_eager_api.py]()

## Implementations

The repository provides two distinct implementations of logistic regression:

1. **Graph-based implementation** - Uses TensorFlow's traditional graph-based API
2. **Eager API implementation** - Uses TensorFlow's imperative Eager execution mode

### Implementation Architecture

```mermaid
graph TD
    subgraph "Logistic Regression Implementations"
        A["Graph-based Implementation"]
        B["Eager API Implementation"]
    end
    
    subgraph "MNIST Dataset"
        C["input_data.read_data_sets"]
    end
    
    subgraph "Model Components"
        D["Model Definition (W, b)"]
        E["Loss Function (Cross Entropy)"]
        F["Optimization (Gradient Descent)"]
        G["Evaluation (Accuracy)"]
    end
    
    C --> A
    C --> B
    D --> A
    D --> B
    E --> A
    E --> B
    F --> A
    F --> B
    G --> A
    G --> B
```

Sources: [examples/2_BasicModels/logistic_regression.py](), [examples/2_BasicModels/logistic_regression_eager_api.py]()

## Graph-based Implementation

The graph-based implementation creates a static computational graph that is executed within a TensorFlow session.

### File Structure and Key Components

```mermaid
flowchart TD
    subgraph "logistic_regression.py"
        A["Import MNIST Data"] --> B["Define Parameters"]
        B --> C["Create Placeholders \n(x, y)"]
        C --> D["Define Model Variables \n(W, b)"]
        D --> E["Build Model \n(pred = softmax(Wx + b))"]
        E --> F["Define Loss Function \n(Cross Entropy)"]
        F --> G["Create Optimizer \n(Gradient Descent)"]
        G --> H["Initialize Variables"]
        H --> I["Training Loop"]
        I --> J["Evaluation"]
    end
```

Sources: [examples/2_BasicModels/logistic_regression.py:10-71]()

### Key Code Components

1. **Data Loading**: The MNIST dataset is loaded using TensorFlow's utility function.
   ```python
   from tensorflow.examples.tutorials.mnist import input_data
   mnist = input_data.read_data_sets("/tmp/data/", one_hot=True)
   ```

2. **Model Definition**: A simple linear model with softmax activation is defined.
   ```python
   W = tf.Variable(tf.zeros([784, 10]))
   b = tf.Variable(tf.zeros([10]))
   pred = tf.nn.softmax(tf.matmul(x, W) + b)
   ```

3. **Loss Function**: Cross-entropy loss for multi-class classification.
   ```python
   cost = tf.reduce_mean(-tf.reduce_sum(y*tf.log(pred), reduction_indices=1))
   ```

4. **Optimization**: Gradient descent for minimizing the loss.
   ```python
   optimizer = tf.train.GradientDescentOptimizer(learning_rate).minimize(cost)
   ```

5. **Training Loop**: The model is trained over multiple epochs with mini-batches.

6. **Evaluation**: The trained model is evaluated on test data to calculate accuracy.
   ```python
   correct_prediction = tf.equal(tf.argmax(pred, 1), tf.argmax(y, 1))
   accuracy = tf.reduce_mean(tf.cast(correct_prediction, tf.float32))
   ```

Sources: [examples/2_BasicModels/logistic_regression.py:15-71]()

## Eager API Implementation

The Eager API implementation uses TensorFlow's imperative execution mode, where operations are executed immediately as they are called from Python.

### File Structure and Key Components

```mermaid
flowchart TD
    subgraph "logistic_regression_eager_api.py"
        A["Enable Eager Execution"] --> B["Import MNIST Data"]
        B --> C["Define Parameters"]
        C --> D["Create Dataset Iterator"]
        D --> E["Define Model Variables \n(W, b)"]
        E --> F["Define Logistic Regression Function"]
        F --> G["Define Loss and Accuracy Functions"]
        G --> H["Create Optimizer"]
        H --> I["Define Gradient Computation"]
        I --> J["Training Loop"]
        J --> K["Evaluation"]
    end
```

Sources: [examples/2_BasicModels/logistic_regression_eager_api.py:10-105]()

### Key Code Components

1. **Enabling Eager Execution**: The Eager API is enabled at the beginning.
   ```python
   tf.enable_eager_execution()
   tfe = tf.contrib.eager
   ```

2. **Data Loading**: Similar to the graph-based implementation, but with a different approach for batching.
   ```python
   dataset = tf.data.Dataset.from_tensor_slices((mnist.train.images, mnist.train.labels))
   dataset = dataset.repeat().batch(batch_size).prefetch(batch_size)
   dataset_iter = tfe.Iterator(dataset)
   ```

3. **Model Variables**: Defined as eager variables.
   ```python
   W = tfe.Variable(tf.zeros([784, 10]), name='weights')
   b = tfe.Variable(tf.zeros([10]), name='bias')
   ```

4. **Logistic Regression Function**: Defined as a Python function.
   ```python
   def logistic_regression(inputs):
       return tf.matmul(inputs, W) + b
   ```

5. **Loss Function**: Using sparse softmax cross-entropy.
   ```python
   def loss_fn(inference_fn, inputs, labels):
       return tf.reduce_mean(tf.nn.sparse_softmax_cross_entropy_with_logits(
           logits=inference_fn(inputs), labels=labels))
   ```

6. **Gradient Computation**: Using implicit gradients.
   ```python
   grad = tfe.implicit_gradients(loss_fn)
   ```

7. **Training Loop**: Iterating through the dataset and applying gradients.
   ```python
   optimizer.apply_gradients(grad(logistic_regression, x_batch, y_batch))
   ```

Sources: [examples/2_BasicModels/logistic_regression_eager_api.py:15-87]()

## Data Flow and Model Architecture

The following diagram shows the data flow and architecture of the logistic regression model:

```mermaid
graph LR
    subgraph "Input"
        A["MNIST Images \n(28x28 pixels)"]
    end
    
    subgraph "Preprocessing"
        B["Flatten to 784 features"]
    end
    
    subgraph "Model"
        C["Linear Layer \n(W: 784x10, b: 10)"]
        D["Softmax Activation"]
    end
    
    subgraph "Loss"
        E["Cross Entropy Loss"]
    end
    
    subgraph "Optimization"
        F["Gradient Descent"]
    end
    
    subgraph "Evaluation"
        G["Accuracy Calculation"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F -->|"Update W, b"| C
    D --> G
```

Sources: [examples/2_BasicModels/logistic_regression.py:25-40](), [examples/2_BasicModels/logistic_regression_eager_api.py:34-54]()

## Training and Evaluation Process

The training and evaluation process differs slightly between the graph-based and eager implementations, but follows the same general pattern:

```mermaid
sequenceDiagram
    participant MNIST as "MNIST Dataset"
    participant Batch as "Batch Generator"
    participant Model as "Logistic Regression Model"
    participant Loss as "Loss Function"
    participant Opt as "Optimizer"
    participant Eval as "Evaluation Metrics"
    
    loop For each epoch
        loop For each batch
            MNIST->>Batch: Get next batch
            Batch->>Model: Forward inputs
            Model->>Loss: Calculate loss
            Loss->>Opt: Compute gradients
            Opt->>Model: Update weights
        end
        Batch->>Eval: Calculate training metrics
    end
    
    MNIST->>Model: Forward test data
    Model->>Eval: Calculate test accuracy
```

Sources: [examples/2_BasicModels/logistic_regression.py:50-71](), [examples/2_BasicModels/logistic_regression_eager_api.py:62-105]()

## Implementation Comparison

Below is a comparison of the key differences between the graph-based and eager implementations:

| Feature | Graph-based Implementation | Eager API Implementation |
|---------|----------------------------|--------------------------|
| Execution Model | Define-then-run (static graph) | Define-by-run (dynamic) |
| Variable Definition | `tf.Variable` | `tfe.Variable` |
| Model Definition | Part of computation graph | Python function |
| Gradient Calculation | Automatic in optimizer | Explicit via `tfe.implicit_gradients` |
| Training Loop | Run in session | Standard Python loop |
| Batching | `mnist.train.next_batch` | TensorFlow Dataset API |
| Loss Function | Manual cross-entropy | Function using `tf.nn.sparse_softmax_cross_entropy_with_logits` |

Sources: [examples/2_BasicModels/logistic_regression.py](), [examples/2_BasicModels/logistic_regression_eager_api.py]()

## Implementation Parameters

Both implementations share similar hyperparameters and model structures:

| Parameter | Graph-based Value | Eager API Value |
|-----------|-------------------|-----------------|
| Learning Rate | 0.01 | 0.1 |
| Batch Size | 100 | 128 |
| Training Iterations | 25 epochs | 1000 steps |
| Model Shape | 784 input, 10 output | 784 input, 10 output |
| Weight Initialization | Zeros | Zeros |
| Optimizer | Gradient Descent | Gradient Descent |

Sources: [examples/2_BasicModels/logistic_regression.py:19-22](), [examples/2_BasicModels/logistic_regression_eager_api.py:23-26]()

## Running the Examples

Both examples can be run directly with Python:

1. Graph-based implementation:
   ```
   python examples/2_BasicModels/logistic_regression.py
   ```

2. Eager API implementation:
   ```
   python examples/2_BasicModels/logistic_regression_eager_api.py
   ```

The examples will automatically download the MNIST dataset, train the logistic regression model, and display the accuracy on the test set.

## Related Examples

The logistic regression examples serve as a foundation for more complex models in the repository:

```mermaid
graph TD
    A["Linear Regression \n(3.1)"] --> B["Logistic Regression \n(3.2)"]
    B --> C["Nearest Neighbor \n(3.3)"]
    B --> D["Decision Trees \n(3.4)"]
    B --> E["Multilayer Perceptron \n(4.1)"]
    B --> F["Convolutional Neural Networks \n(4.2)"]
    B --> G["Recurrent Neural Networks \n(4.3)"]
```

Sources: [examples/2_BasicModels/logistic_regression.py](), [examples/2_BasicModels/logistic_regression_eager_api.py](), [examples/3_NeuralNetworks/neural_network_eager_api.py]()

## Key Differences from Linear Regression

While logistic regression builds on linear regression concepts, there are important differences:

1. **Output Activation**: Logistic regression uses softmax activation to output class probabilities
2. **Loss Function**: Cross-entropy loss is used instead of mean squared error
3. **Problem Type**: Classification rather than regression
4. **Output Shape**: Multiple output units (10 for MNIST) instead of a single output

Sources: [examples/2_BasicModels/logistic_regression.py:33-36](), [examples/2_BasicModels/logistic_regression_eager_api.py:39-40]()

## Conclusion

The logistic regression examples in the TensorFlow-Examples repository demonstrate how to implement basic classification models using both traditional graph-based TensorFlow and the more modern Eager API. These examples serve as a foundation for understanding more complex models and techniques in the repository.

---

# Page: Nearest Neighbor

# Nearest Neighbor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/2_BasicModels/nearest_neighbor.py](examples/2_BasicModels/nearest_neighbor.py)
- [notebooks/2_BasicModels/nearest_neighbor.ipynb](notebooks/2_BasicModels/nearest_neighbor.ipynb)

</details>



## Purpose and Scope

This document describes the implementation of the Nearest Neighbor algorithm in TensorFlow as demonstrated in the TensorFlow-Examples repository. The example showcases how to build a simple k-nearest neighbor classifier (with k=1) using TensorFlow's computational graph capabilities. This implementation performs handwritten digit classification using the MNIST dataset.

For information about other basic classification models like Logistic Regression, see [Logistic Regression](#3.2), or for more complex classifiers like Decision Trees, see [Decision Trees and Random Forest](#3.4).

## Introduction to Nearest Neighbor

The Nearest Neighbor algorithm is one of the simplest machine learning classification techniques. It classifies an unknown sample based on the class of its nearest neighbor in the feature space. In the k-nearest neighbors (KNN) algorithm, the k closest training examples are considered, but in this implementation k=1, meaning only the single closest example determines the classification.

The algorithm works by:
1. Storing all training samples with their labels
2. For each new sample, calculating the distance to all training samples
3. Finding the training sample with the smallest distance
4. Assigning the class of that training sample to the new sample

Sources: [examples/2_BasicModels/nearest_neighbor.py:1-8]()

## Implementation Overview

The implementation utilizes TensorFlow's computational graph to efficiently calculate distances between a test sample and all training samples. It then identifies the nearest neighbor and uses its label as the prediction.

```mermaid
flowchart TD
    A["MNIST Dataset"] --> B["Training Set (5000 samples)"]
    A --> C["Test Set (200 samples)"]
    
    B --> D["TensorFlow Graph"]
    C --> D
    
    D --> E["Calculate L1 Distance"]
    E --> F["Find Nearest Neighbor"]
    F --> G["Predict Class"]
    G --> H["Evaluate Accuracy"]
```

Sources: [examples/2_BasicModels/nearest_neighbor.py:16-17](), [examples/2_BasicModels/nearest_neighbor.py:20-21]()

## Data Preparation

The implementation uses the MNIST dataset, which contains 28×28 pixel grayscale images of handwritten digits (0-9). For efficiency, this example limits the dataset size:

- 5000 samples from the training set (serving as the reference database)
- 200 samples from the test set (for evaluation)

Each image is represented as a flattened 784-dimensional vector (28×28 = 784).

```python
# Import MNIST data
from tensorflow.examples.tutorials.mnist import input_data
mnist = input_data.read_data_sets("/tmp/data/", one_hot=True)

# In this example, we limit mnist data
Xtr, Ytr = mnist.train.next_batch(5000) # 5000 for training (nn candidates)
Xte, Yte = mnist.test.next_batch(200)   # 200 for testing
```

Sources: [examples/2_BasicModels/nearest_neighbor.py:16-21]()

## TensorFlow Graph Structure

The TensorFlow computational graph for this implementation is straightforward:

```mermaid
flowchart LR
    A["xtr: Training data 
    placeholder [None, 784]"] --> C["tf.add()"]
    B["xte: Test sample 
    placeholder [784]"] --> D["tf.negative()"]
    D --> C
    C --> E["tf.abs()"]
    E --> F["tf.reduce_sum() 
    (L1 Distance)"]
    F --> G["tf.arg_min() 
    (Find Nearest Neighbor)"]
```

The key components in the graph include:
- Two placeholders for input: one for the training data and one for a test sample
- Operations to compute the L1 distance between the test sample and all training samples
- An operation to find the index of the minimum distance (identifying the nearest neighbor)

Sources: [examples/2_BasicModels/nearest_neighbor.py:23-31]()

## L1 Distance Calculation

The L1 distance (Manhattan distance) is used to measure similarity between examples. For each test example, its distance to all training examples is calculated using the following TensorFlow operations:

```python
# tf Graph Input
xtr = tf.placeholder("float", [None, 784])
xte = tf.placeholder("float", [784])

# Nearest Neighbor calculation using L1 Distance
# Calculate L1 Distance
distance = tf.reduce_sum(tf.abs(tf.add(xtr, tf.negative(xte))), reduction_indices=1)
# Prediction: Get min distance index (Nearest neighbor)
pred = tf.arg_min(distance, 0)
```

This computes the sum of absolute differences between each training sample and the test sample across all 784 dimensions.

Sources: [examples/2_BasicModels/nearest_neighbor.py:23-31]()

## Prediction and Evaluation Process

The prediction process involves:
1. Running the TensorFlow session to find the nearest neighbor for each test sample
2. Extracting the class label from that nearest training sample
3. Comparing the predicted class with the actual class label
4. Calculating overall accuracy

```mermaid
flowchart TD
    A["For each test sample"] --> B["Run TensorFlow session 
    to find nearest neighbor index"]
    B --> C["Get class label of 
    nearest neighbor"]
    C --> D["Compare with true label"]
    D --> E["Update accuracy counter"]
    A --> |Next sample| B
    E --> F["Calculate final accuracy"]
```

Sources: [examples/2_BasicModels/nearest_neighbor.py:38-55]()

## Code Execution Flow

The execution flow of the algorithm is sequential:

1. Initialize TensorFlow variables
2. For each test sample:
   - Run the TensorFlow graph to find the nearest neighbor index
   - Extract the class label for that index
   - Compare with the true class label
   - Update the accuracy counter if correct
3. Calculate and display the final accuracy

The results are printed for each test sample, showing both the predicted and true class labels.

Sources: [examples/2_BasicModels/nearest_neighbor.py:38-55](), [notebooks/2_BasicModels/nearest_neighbor.ipynb:73-307]()

## Performance Characteristics

In the provided example, the nearest neighbor algorithm typically achieves approximately 92% accuracy on the MNIST dataset using only 5000 training samples. This is remarkable for such a simple algorithm but comes with limitations:

- **Computational Complexity**: The algorithm must compute distances to all training samples for each prediction, making it less efficient for large datasets
- **Memory Usage**: All training data must be stored and loaded into memory
- **No Training Phase**: Unlike many other algorithms, KNN doesn't have a separate training phase that builds a model

This implementation demonstrates a case where TensorFlow is used not for building a neural network, but for efficiently performing vector operations on a CPU or GPU.

Sources: [notebooks/2_BasicModels/nearest_neighbor.ipynb:285-286]()

## Practical Usage Considerations

The Nearest Neighbor algorithm as implemented here is useful for:

- Educational purposes to understand distance-based classification
- Benchmarking against more complex algorithms
- Small to medium-sized datasets with well-defined feature spaces

For production use on larger datasets, consider:
- Using more efficient implementations that leverage spatial data structures (e.g., KD-trees)
- Using a larger k value (k > 1) and voting schemes to reduce noise sensitivity
- Feature normalization to ensure all dimensions contribute equally to the distance measure

Sources: [examples/2_BasicModels/nearest_neighbor.py:1-8]()

## Summary

This TensorFlow implementation of the Nearest Neighbor algorithm provides a simple yet effective approach to classification tasks. It demonstrates how TensorFlow's computational graph can be used for operations beyond neural networks, showcasing the framework's versatility for general machine learning tasks.

---

# Page: Decision Trees and Random Forest

# Decision Trees and Random Forest

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/2_BasicModels/kmeans.py](examples/2_BasicModels/kmeans.py)
- [examples/2_BasicModels/random_forest.py](examples/2_BasicModels/random_forest.py)
- [examples/3_NeuralNetworks/convolutional_network_raw.py](examples/3_NeuralNetworks/convolutional_network_raw.py)
- [examples/3_NeuralNetworks/dcgan.py](examples/3_NeuralNetworks/dcgan.py)
- [notebooks/2_BasicModels/random_forest.ipynb](notebooks/2_BasicModels/random_forest.ipynb)

</details>



This document provides a comprehensive overview of the Decision Trees and Random Forest implementation in TensorFlow, with a focus on the example provided in the TensorFlow-Examples repository. This example demonstrates how to use TensorFlow's tensor_forest API to build and train a Random Forest model for image classification using the MNIST dataset.

For information about other basic models such as Linear Regression or Logistic Regression, see [Linear Regression](#3.1) and [Logistic Regression](#3.2) respectively.

## 1. Introduction to Decision Trees and Random Forest

Decision trees are supervised learning models that make predictions by following a series of binary decisions. Random Forests extend this concept by creating an ensemble of decision trees and averaging their predictions, which helps to reduce overfitting and improve accuracy.

The TensorFlow-Examples repository includes an implementation of Random Forest for image classification, specifically focusing on the MNIST handwritten digit dataset.

Sources: [examples/2_BasicModels/random_forest.py:1-9]()

## 2. Key Components of the Implementation

The implementation uses TensorFlow's contrib package, specifically the `tensor_forest` module to create and train a Random Forest model. The key components include:

1. **Data Loading**: The MNIST dataset is loaded using TensorFlow's built-in methods
2. **Model Configuration**: Forest hyperparameters are defined
3. **Model Building**: Random Forest graph is constructed
4. **Training**: The model is trained on batches of data
5. **Evaluation**: The trained model's accuracy is measured on test data

```mermaid
graph TD
    subgraph "Random Forest Implementation"
        A["Data Loading"] --> B["Model Configuration"]
        B --> C["Model Building"]
        C --> D["Training"]
        D --> E["Evaluation"]
    end
    
    A -- "Uses" --> F["MNIST Dataset"]
    B -- "Uses" --> G["ForestHParams"]
    C -- "Uses" --> H["RandomForestGraphs"]
    D -- "Uses" --> I["training_graph()"]
    E -- "Uses" --> J["inference_graph()"]
```

Sources: [examples/2_BasicModels/random_forest.py:11-57]()

## 3. Implementation Details

### 3.1 Environment Setup and Imports

The implementation begins by importing necessary libraries and disabling GPU usage, as random forests in TensorFlow don't benefit from GPU acceleration:

```python
import tensorflow as tf
from tensorflow.contrib.tensor_forest.python import tensor_forest
from tensorflow.python.ops import resources

# Ignore all GPUs, tf random forest does not benefit from it.
import os
os.environ["CUDA_VISIBLE_DEVICES"] = ""
```

Sources: [examples/2_BasicModels/random_forest.py:11-19]()

### 3.2 Data Preparation

The MNIST dataset is loaded with one-hot encoding set to `False` because the random forest implementation requires integer class labels:

```python
from tensorflow.examples.tutorials.mnist import input_data
mnist = input_data.read_data_sets("/tmp/data/", one_hot=False)
```

Sources: [examples/2_BasicModels/random_forest.py:21-23](), [notebooks/2_BasicModels/random_forest.ipynb:57-59]()

### 3.3 Model Parameters

The implementation defines several key parameters for the Random Forest model:

| Parameter | Value | Description |
|-----------|-------|-------------|
| num_steps | 500 | Total number of training steps |
| batch_size | 1024 | Number of samples per batch |
| num_classes | 10 | Number of output classes (digits 0-9) |
| num_features | 784 | Number of input features (28×28 pixel images) |
| num_trees | 10 | Number of decision trees in the forest |
| max_nodes | 1000 | Maximum number of nodes per tree |

Sources: [examples/2_BasicModels/random_forest.py:25-31]()

### 3.4 Model Setup

The model is set up in several steps:

1. **Defining input placeholders**:
```python
X = tf.placeholder(tf.float32, shape=[None, num_features])
Y = tf.placeholder(tf.int32, shape=[None])
```

2. **Configuring forest hyperparameters**:
```python
hparams = tensor_forest.ForestHParams(num_classes=num_classes,
                                      num_features=num_features,
                                      num_trees=num_trees,
                                      max_nodes=max_nodes).fill()
```

3. **Building the Random Forest**:
```python
forest_graph = tensor_forest.RandomForestGraphs(hparams)
train_op = forest_graph.training_graph(X, Y)
loss_op = forest_graph.training_loss(X, Y)
```

4. **Setting up evaluation metrics**:
```python
infer_op, _, _ = forest_graph.inference_graph(X)
correct_prediction = tf.equal(tf.argmax(infer_op, 1), tf.cast(Y, tf.int64))
accuracy_op = tf.reduce_mean(tf.cast(correct_prediction, tf.float32))
```

Sources: [examples/2_BasicModels/random_forest.py:33-53]()

## 4. Model Architecture

The decision trees and random forest architecture can be visualized as follows:

```mermaid
graph TD
    subgraph "Random Forest"
        A["Input Features"] --> B["Tree 1"]
        A --> C["Tree 2"]
        A --> D["..."]
        A --> E["Tree n"]
        
        B --> F["Prediction 1"]
        C --> G["Prediction 2"]
        D --> H["..."]
        E --> I["Prediction n"]
        
        F --> J["Majority Vote"]
        G --> J
        H --> J
        I --> J
        
        J --> K["Final Prediction"]
    end
    
    style A fill:#ffffff,stroke:#333
    style B fill:#ffffff,stroke:#333
    style C fill:#ffffff,stroke:#333
    style D fill:#ffffff,stroke:#333
    style E fill:#ffffff,stroke:#333
    style F fill:#ffffff,stroke:#333
    style G fill:#ffffff,stroke:#333
    style H fill:#ffffff,stroke:#333
    style I fill:#ffffff,stroke:#333
    style J fill:#ffffff,stroke:#333
    style K fill:#ffffff,stroke:#333
```

Sources: [examples/2_BasicModels/random_forest.py:38-48]()

### 4.1 Decision Tree Structure

Each individual decision tree in the forest can be represented as:

```mermaid
graph TD
    A["Root Node"] -->|"Feature x < threshold"| B["Internal Node"]
    A -->|"Feature x >= threshold"| C["Internal Node"]
    
    B -->|"Feature y < threshold"| D["Leaf Node: Class 1"]
    B -->|"Feature y >= threshold"| E["Leaf Node: Class 2"]
    
    C -->|"Feature z < threshold"| F["Internal Node"]
    C -->|"Feature z >= threshold"| G["Leaf Node: Class 3"]
    
    F -->|"Feature w < threshold"| H["Leaf Node: Class 4"]
    F -->|"Feature w >= threshold"| I["Leaf Node: Class 5"]
    
    style A fill:#ffffff,stroke:#333
    style B fill:#ffffff,stroke:#333
    style C fill:#ffffff,stroke:#333
    style D fill:#ffffff,stroke:#333
    style E fill:#ffffff,stroke:#333
    style F fill:#ffffff,stroke:#333
    style G fill:#ffffff,stroke:#333
    style H fill:#ffffff,stroke:#333
    style I fill:#ffffff,stroke:#333
```

Sources: [examples/2_BasicModels/random_forest.py:38-48]()

## 5. Training and Evaluation

### 5.1 Training Process

The model is trained by:

1. Initializing variables and resources
2. Running a training loop:
   - Fetching batches of MNIST data
   - Feeding the data through the training operation
   - Periodically measuring and reporting accuracy
3. Evaluating final performance on the test set

```mermaid
sequenceDiagram
    participant Main as "Main Program"
    participant Session as "TF Session"
    participant MNISTData as "MNIST Dataset"
    participant RF as "Random Forest"
    
    Main->>Session: Create session
    Main->>Session: Initialize variables
    
    loop for num_steps
        Main->>MNISTData: "Get next batch"
        MNISTData-->>Main: "Batch data and labels"
        Main->>Session: "Run train_op and loss_op"
        Session->>RF: "Forward and update"
        
        alt Every 50 steps
            Main->>Session: "Run accuracy_op"
            Session-->>Main: "Current accuracy"
            Main->>Main: "Print step, loss, accuracy"
        end
    end
    
    Main->>MNISTData: "Get test data"
    MNISTData-->>Main: "Test data and labels"
    Main->>Session: "Run accuracy_op on test data"
    Session-->>Main: "Test accuracy"
    Main->>Main: "Print test accuracy"
```

The code for this process is:

```python
# Initialize and start training
sess = tf.Session()
sess.run(init_vars)

# Training
for i in range(1, num_steps + 1):
    batch_x, batch_y = mnist.train.next_batch(batch_size)
    _, l = sess.run([train_op, loss_op], feed_dict={X: batch_x, Y: batch_y})
    if i % 50 == 0 or i == 1:
        acc = sess.run(accuracy_op, feed_dict={X: batch_x, Y: batch_y})
        print('Step %i, Loss: %f, Acc: %f' % (i, l, acc))

# Test Model
test_x, test_y = mnist.test.images, mnist.test.labels
print("Test Accuracy:", sess.run(accuracy_op, feed_dict={X: test_x, Y: test_y}))
```

Sources: [examples/2_BasicModels/random_forest.py:59-77]()

### 5.2 Results

The example typically achieves a test accuracy of around 92-93% on the MNIST dataset, which is impressive for a non-neural network approach. The training progress shows the accuracy improving during training:

| Step | Loss | Accuracy |
|------|------|----------|
| 1 | -0.000000 | 0.112305 |
| 50 | -123.800003 | 0.863281 |
| 100 | -274.200012 | 0.863281 |
| 150 | -425.399994 | 0.872070 |
| 200 | -582.799988 | 0.917969 |
| 250 | -740.200012 | 0.912109 |
| 300 | -895.799988 | 0.939453 |
| 350 | -998.000000 | 0.924805 |
| 400 | -998.000000 | 0.940430 |
| 450 | -998.000000 | 0.914062 |
| 500 | -998.000000 | 0.927734 |
| Test | - | 0.9204 |

Sources: [notebooks/2_BasicModels/random_forest.ipynb:140-152]()

## 6. Code-to-Concept Mapping

The following diagram shows how the TensorFlow API entities map to the conceptual components of a Random Forest:

```mermaid
graph LR
    subgraph "Conceptual Components"
        A1["Feature Data"] --- B1["Decision Trees"]
        B1 --- C1["Tree Predictions"]
        C1 --- D1["Ensemble Prediction"]
    end
    
    subgraph "TensorFlow Implementation"
        A2["tf.placeholder (X)"] --- B2["tensor_forest.RandomForestGraphs"]
        B2 --- C2["forest_graph.inference_graph()"]
        C2 --- D2["tf.argmax(infer_op, 1)"]
    end
    
    A1 -.-> A2
    B1 -.-> B2
    C1 -.-> C2
    D1 -.-> D2
```

Sources: [examples/2_BasicModels/random_forest.py:33-52]()

## 7. Relationship to Other Examples

The Random Forest example fits into the repository's overall structure of showcasing different machine learning models:

```mermaid
graph TD
    A["TensorFlow Examples"] --- B["Basic Operations"]
    A --- C["Basic Models"]
    A --- D["Neural Networks"]
    
    C --- E["Linear Regression"]
    C --- F["Logistic Regression"]
    C --- G["Nearest Neighbor"]
    C --- H["Random Forest"]
    C --- I["Word2Vec"]
    
    H --- J["tensor_forest.RandomForestGraphs"]
    H --- K["forest_graph.training_graph()"]
    H --- L["forest_graph.inference_graph()"]
    
    style A fill:#ffffff,stroke:#333
    style B fill:#ffffff,stroke:#333
    style C fill:#ffffff,stroke:#333
    style D fill:#ffffff,stroke:#333
    style E fill:#ffffff,stroke:#333
    style F fill:#ffffff,stroke:#333
    style G fill:#ffffff,stroke:#333
    style H fill:#ffffff,stroke:#333,stroke-width:2px
    style I fill:#ffffff,stroke:#333
    style J fill:#ffffff,stroke:#333
    style K fill:#ffffff,stroke:#333
    style L fill:#ffffff,stroke:#333
```

Sources: [examples/2_BasicModels/random_forest.py:1-9]()

## 8. Limitations and Considerations

There are a few important considerations when using the Random Forest implementation:

1. **GPU Usage**: The implementation explicitly disables GPU usage since TensorFlow's Random Forest implementation doesn't benefit from GPU acceleration.

2. **API Deprecation**: The `tensorflow.contrib.tensor_forest` module used in this example has been marked as deprecated in newer versions of TensorFlow. For production use, consider alternative implementations like scikit-learn's RandomForestClassifier or TensorFlow Decision Forests.

3. **Scalability**: While effective for moderate-sized datasets, this implementation may not scale as well to very large datasets compared to other methods.

4. **Label Format**: Unlike many other TensorFlow examples, this implementation requires integer class labels rather than one-hot encoded vectors, as noted in the code:
   ```python
   # For random forest, labels must be integers (the class id)
   Y = tf.placeholder(tf.int32, shape=[None])
   ```

Sources: [examples/2_BasicModels/random_forest.py:21-36]()

## 9. Summary

The Random Forest implementation in the TensorFlow-Examples repository demonstrates how to use TensorFlow's tensor_forest API to create, train, and evaluate a Random Forest model for image classification. The example achieves good accuracy on the MNIST dataset without using deep neural networks, showcasing an alternative approach to classification problems.

Key advantages of the Random Forest approach include:
- Interpretability of decision trees
- Ability to handle both classification and regression tasks
- Resistance to overfitting through ensemble methods
- Good performance with minimal hyperparameter tuning

This example serves as a valuable reference for implementing ensemble tree models in TensorFlow and provides a foundation for more complex applications of decision trees and random forests.

---

# Page: Word2Vec and Text Processing

# Word2Vec and Text Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/2_BasicModels/gradient_boosted_decision_tree.py](examples/2_BasicModels/gradient_boosted_decision_tree.py)
- [examples/2_BasicModels/word2vec.py](examples/2_BasicModels/word2vec.py)
- [examples/3_NeuralNetworks/neural_network.py](examples/3_NeuralNetworks/neural_network.py)
- [notebooks/2_BasicModels/gradient_boosted_decision_tree.ipynb](notebooks/2_BasicModels/gradient_boosted_decision_tree.ipynb)
- [tensorflow_v2/README.md](tensorflow_v2/README.md)
- [tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb](tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb)
- [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb](tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb)
- [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb](tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb)

</details>



## Purpose and Scope

This document describes the Word2Vec implementation in the TensorFlow-Examples repository, which demonstrates how to build word embeddings from text data. It covers both TensorFlow v1 and v2 implementations, focusing on how to convert words into vector representations that capture semantic relationships. This page focuses specifically on the Skip-gram model for word embeddings and does not cover other text processing techniques or models.

Sources:
- [examples/2_BasicModels/word2vec.py]()
- [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb]()

## Word2Vec Fundamentals

Word2Vec is a technique for learning word embeddings from large text corpora. The implementation in this repository uses the Skip-gram model variant, which predicts context words given a target word. This approach maps words to a dense vector space where semantically similar words are positioned closer together.

### Skip-gram Model Architecture

```mermaid
graph TD
    subgraph "Skip-gram Model"
        W["Input Word"] --> |"word2id"|E["Embedding Layer"]
        E --> V["Vector Representation"]
        V --> C["Context Prediction"]
        C --> |"NCE Loss"|L["Loss Calculation"]
    end

    subgraph "Implementation Components"
        vocab["vocabulary_size"] 
        embed_size["embedding_size (200)"]
        E -.- vocab
        E -.- embed_size
    end
```

The Skip-gram model in this implementation:
- Takes a word as input and projects it into a 200-dimensional embedding space
- Uses the embedding to predict surrounding context words
- Optimizes via Noise Contrastive Estimation (NCE) loss

Sources:
- [examples/2_BasicModels/word2vec.py:38-43]()
- [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb:41-57]()

## Implementation Details

### Data Processing Workflow

```mermaid
flowchart TD
    A["Download Wikipedia Data"] --> B["Text Tokenization"]
    B --> C["Build Vocabulary"]
    C --> D["Remove Low-frequency Words"]
    D --> E["Create word2id Dictionary"]
    E --> F["Convert Words to IDs"]
    F --> G["Generate Skip-gram Training Pairs"]
    
    subgraph "Code Entities"
        download["url = 'http://mattmahoney.net/dc/text8.zip'"]
        vocab_size["max_vocabulary_size = 50000"]
        min_occur["min_occurrence = 10"]
        next_batch["next_batch() function"]
        
        A -.- download
        C -.- vocab_size
        D -.- min_occur
        G -.- next_batch
    end
```

The implementation downloads a preprocessed fragment of Wikipedia articles and processes it through several steps:

1. **Text Downloading**: The code downloads the text8.zip dataset (Wikipedia fragment)
2. **Vocabulary Building**: 
   - Creates a dictionary of word counts 
   - Keeps only the most frequent words (up to 50,000)
   - Removes words with fewer than 10 occurrences
3. **ID Assignment**: Maps each word to a unique integer ID
4. **Training Data Generation**: The `next_batch` function generates training pairs using a sliding window

Sources:
- [examples/2_BasicModels/word2vec.py:47-84]()
- [examples/2_BasicModels/word2vec.py:93-120]()
- [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb:65-127]()
- [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb:136-165]()

### Training Process Comparison

| Component | TensorFlow v1 | TensorFlow v2 |
|-----------|---------------|---------------|
| Model Definition | Graph construction with placeholders | Functions with direct tensor operations |
| Training Loop | Session-based execution | Eager execution with GradientTape |
| Embedding Definition | `tf.Variable(tf.random_normal())` | `tf.Variable(tf.random.normal())` |
| Loss Function | `tf.nn.nce_loss` | `tf.nn.nce_loss` with GradientTape |
| Optimization | `GradientDescentOptimizer` | `optimizers.SGD` |
| Execution | In batches via `session.run()` | Direct function calls |

Sources:
- [examples/2_BasicModels/word2vec.py:124-139]() - TF v1 model definition
- [examples/2_BasicModels/word2vec.py:141-147]() - TF v1 loss
- [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb:173-213]() - TF v2 model definition
- [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb:222-234]() - TF v2 training step

### Skip-gram Training Architecture

```mermaid
graph TD
    subgraph "Neural Network Architecture"
        I["Input Word"] --> |"Embedding Lookup"|E["Embedding Layer"]
        E --> N["NCE Loss Layer"]
        C["Context Words"] --> N
        N --> L["Loss"]
        
        subgraph "Key Parameters"
            embedding_var["embedding (vocabulary_size x embedding_size)"]
            nce_w["nce_weights"]
            nce_b["nce_biases"]
            
            E -.- embedding_var
            N -.- nce_w
            N -.- nce_b
        end
    end
```

The architecture consists of:
1. **Embedding Layer**: A lookup table mapping word IDs to dense vectors
2. **NCE Loss Layer**: Implements noise contrastive estimation to efficiently approximate the full softmax
3. **Optimization**: Gradient descent to minimize the NCE loss

Sources:
- [examples/2_BasicModels/word2vec.py:130-138]()
- [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb:173-200]()

## Model Parameters

The Word2Vec implementation uses several key parameters that control model behavior and performance:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `embedding_size` | 200 | Dimension of the embedding vector |
| `max_vocabulary_size` | 50000 | Maximum number of words in vocabulary |
| `min_occurrence` | 10 | Minimum word frequency threshold |
| `skip_window` | 3 | Words to consider left and right of target |
| `num_skips` | 2 | Times to reuse an input to generate a label |
| `num_sampled` | 64 | Number of negative examples for NCE loss |
| `batch_size` | 128 | Training batch size |
| `learning_rate` | 0.1 | Gradient descent learning rate |

These parameters balance computational efficiency with embedding quality.

Sources:
- [examples/2_BasicModels/word2vec.py:28-43]()
- [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb:41-57]()

## Batch Generation Process

The `next_batch` function is critical for generating training data in the Skip-gram model:

```mermaid
flowchart TD
    A["Create Buffer"] --> B["Fill Buffer with Words"]
    B --> C["For Each Word in Batch"]
    C --> D["Select Context Words"]
    D --> E["Create Word-Context Pairs"]
    E --> F["Update Buffer"]
    F --> C

    subgraph "Code Entities"
        buffer["collections.deque(maxlen=span)"]
        span["span = 2 * skip_window + 1"]
        context["context_words = [w for w in range(span) if w != skip_window]"]
        sample["words_to_use = random.sample(context_words, num_skips)"]
    end
```

The batch generation:
1. Creates a buffer of words (target word plus context window)
2. For each target word, selects random context words within the window
3. Creates (target, context) word pairs for training
4. Slides the window through the text

Sources:
- [examples/2_BasicModels/word2vec.py:93-120]()
- [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb:136-165]()

## Evaluation and Visualization

The model evaluates embeddings by computing cosine similarity between word vectors, revealing semantic relationships:

```mermaid
graph LR
    subgraph "Evaluation Process"
        Input["Input Word Vector"] --> |"Normalize"|Norm["Normalized Vector"]
        Emb["All Word Embeddings"] --> |"Normalize"|NormEmb["Normalized Embeddings"]
        Norm --> |"Matrix Multiply"|Sim["Cosine Similarity"]
        NormEmb --> Sim
        Sim --> |"Top-K"|Near["Nearest Neighbors"]
    end

    subgraph "Code Implementation"
        cos_sim["cosine_sim_op = tf.matmul(X_embed_norm, embedding_norm, transpose_b=True)"]
        top_k["nearest = (-sim[i, :]).argsort()[1:top_k + 1]"]
    end
```

The evaluation demonstrates the quality of learned embeddings by showing:
1. Words with similar meaning appear close together in vector space
2. Word analogies can be solved using vector arithmetic
3. Semantic relationships are captured by the relative positioning of words

Example nearest neighbors from the implementation:
- "five" → "four", "three", "six", "seven", "two"
- "american" → "english", "french", "german", "canadian", "british"

These results show how the model captures semantic relationships between words.

Sources:
- [examples/2_BasicModels/word2vec.py:154-157]()
- [examples/2_BasicModels/word2vec.py:186-195]()
- [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb:203-210]()

## Code Structure Comparison: TF v1 vs TF v2

### TensorFlow v1 Implementation (Graph Mode)

```mermaid
graph TD
    A["Define Placeholders"] --> B["Build Graph"]
    B --> C["Create Session"]
    C --> D["Run Training Loop"]
    D --> E["Evaluate Model"]

    subgraph "Key Code Entities"
        placeholder["X = tf.placeholder(tf.int32, shape=[None])"]
        session["with tf.Session() as sess:"]
        run["sess.run([train_op, loss_op], feed_dict={X: batch_x, Y: batch_y})"]
    end
```

### TensorFlow v2 Implementation (Eager Mode)

```mermaid
graph TD
    A["Define Variables"] --> B["Create Functions"]
    B --> C["Define Optimization Functions"]
    C --> D["Run Training Loop"]
    D --> E["Evaluate Model"]

    subgraph "Key Code Entities"
        variables["embedding = tf.Variable(tf.random.normal([vocabulary_size, embedding_size]))"]
        gradtape["with tf.GradientTape() as g:"]
        optimization["optimizer.apply_gradients(zip(gradients, [embedding, nce_weights, nce_biases]))"]
    end
```

The key structural differences are:
1. **Execution Model**: TF v1 uses graph mode with explicit placeholders and sessions, while TF v2 uses eager execution
2. **API Style**: TF v2 uses a more function-oriented approach with automatic differentiation via GradientTape
3. **Code Organization**: TF v2 implementation is more modular and follows modern TensorFlow practices

Sources:
- [examples/2_BasicModels/word2vec.py:124-195]()
- [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb:173-234]()

## Integration with Other Models

The Word2Vec embeddings produced by this implementation can be used as input features for other models in the TensorFlow-Examples repository. The learned word vectors capture semantic relationships that improve performance in various NLP tasks:

1. Text classification models
2. Recurrent neural networks for sequence tasks
3. Machine translation systems
4. Text generation models

By providing high-quality vector representations of words, Word2Vec serves as a foundational component for more complex NLP systems.

Sources:
- [README.md:22-23]()
- [README.md:105]()
- [tensorflow_v2/README.md:16]()

## Conclusion

The Word2Vec implementation in this repository provides a clear example of learning word embeddings from text data using the Skip-gram model. The implementation demonstrates core concepts of:

1. Text preprocessing for NLP tasks
2. Neural embedding models
3. Efficient training via negative sampling
4. Evaluation of learned word representations

The code offers both TensorFlow v1 and v2 implementations, making it valuable for learning both the core algorithm and modern TensorFlow practices.

---

# Page: Neural Networks

# Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tensorflow_v2/README.md](tensorflow_v2/README.md)
- [tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb](tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb)
- [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb](tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb)
- [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb](tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb)

</details>



This page provides an overview of the neural network implementations included in the TensorFlow-Examples repository. It covers both the fundamental concepts of neural networks and how they are implemented using TensorFlow 2.0 and TensorFlow 1.0.

For information about basic machine learning models like Linear Regression, Logistic Regression, and Word2Vec, see [Basic Models](#3).

Sources: [README.md:25-38]()

## Overview of Neural Networks

Neural networks are computational models inspired by the human brain's structure and function. They consist of interconnected nodes (neurons) organized in layers that can learn patterns from data. The TensorFlow-Examples repository demonstrates several types of neural networks through practical implementations.

The neural networks in this repository are organized into two main categories:

1. **Supervised Learning** - Models trained on labeled data to predict outputs
   - Multilayer Perceptron (MLP)
   - Convolutional Neural Networks (CNN)
   - Recurrent Neural Networks (RNN)

2. **Unsupervised Learning** - Models that learn patterns without labeled data
   - Autoencoders
   - Generative Adversarial Networks (GAN)

```mermaid
graph TD
    NeuralNetworks["Neural Networks"] --> Supervised["Supervised Learning"]
    NeuralNetworks --> Unsupervised["Unsupervised Learning"]
    
    Supervised --> MLP["Multilayer Perceptron (MLP)"]
    Supervised --> CNN["Convolutional Neural Networks (CNN)"]
    Supervised --> RNN["Recurrent Neural Networks (RNN)"]
    
    RNN --> StandardRNN["Standard RNN"]
    RNN --> BiRNN["Bidirectional RNN"]
    RNN --> DynamicRNN["Dynamic RNN"]
    
    Unsupervised --> Autoencoder["Autoencoders"]
    Unsupervised --> GAN["Generative Adversarial Networks"]
    
    GAN --> DCGAN["Deep Convolutional GAN (DCGAN)"]
```

Sources: [README.md:25-38]()

## Implementation Approaches

The repository provides multiple implementation approaches for each neural network type:

1. **High-level API Implementation** - Using TensorFlow's Keras `layers` and `model` API for a clean, concise implementation
2. **Low-level Implementation** - Using core TensorFlow operations for more control and transparency

This dual approach helps users understand both the conceptual structure of the networks and the underlying mathematical operations.

```mermaid
graph LR
    NeuralNet["Neural Network Implementation"] --> HighLevel["High-level API\n(layers, model)"]
    NeuralNet --> LowLevel["Low-level\n(raw implementation)"]
    
    HighLevel --> KerasLayers["tf.keras.layers"]
    HighLevel --> KerasModel["tf.keras.Model"]
    
    LowLevel --> CoreOps["TensorFlow Core Operations"]
    LowLevel --> CustomGradients["Manual Gradient Computation"]
```

Sources: [README.md:28-31]()

## Supervised Neural Networks

### Multilayer Perceptron (MLP)

The Multilayer Perceptron is the fundamental neural network architecture consisting of an input layer, one or more hidden layers, and an output layer. The repository includes MLP implementations for classifying the MNIST digits dataset.

For more details, see [Multilayer Perceptron](#4.1).

```mermaid
graph LR
    Input["Input Layer\n(784 neurons)"] --> Hidden["Hidden Layer(s)\n(Dense Layers)"]
    Hidden --> Output["Output Layer\n(10 neurons)"]
    
    classDef layer stroke-width:2px;
    class Input,Hidden,Output layer;
```

Sources: [README.md:28-29]()

### Convolutional Neural Networks (CNN)

Convolutional Neural Networks are specialized for processing grid-like data such as images. They use convolutional layers to automatically learn spatial hierarchies of features. The repository demonstrates CNN implementations for image classification tasks.

For more details, see [Convolutional Neural Networks](#4.2).

```mermaid
graph LR
    Input["Input\n(Image)"] --> Conv1["Convolutional\nLayers"]
    Conv1 --> Pool1["Pooling\nLayers"]
    Pool1 --> Conv2["More Conv\nLayers"]
    Conv2 --> Pool2["More Pooling"]
    Pool2 --> Flat["Flatten"]
    Flat --> FC["Fully Connected\nLayers"]
    FC --> Output["Output\n(Classification)"]
```

Sources: [README.md:30-31]()

### Recurrent Neural Networks (RNN)

Recurrent Neural Networks are designed for sequential data processing, with connections that form directed cycles to maintain memory of previous inputs. The repository includes several RNN variants:

1. **Standard RNN/LSTM** - For basic sequence processing
2. **Bidirectional RNN** - Processing sequences from both directions
3. **Dynamic RNN** - Handling sequences of variable length

For more details, see [Recurrent Neural Networks](#4.3).

```mermaid
graph LR
    subgraph "RNN Cell Structure"
        Input["Input"] --> Cell["RNN/LSTM Cell"]
        Cell --> Output["Output"]
        Cell -->|"State"| Cell
    end
```

Sources: [README.md:32-34]()

## Unsupervised Neural Networks

### Autoencoders

Autoencoders are neural networks trained to reproduce their input at the output layer. They consist of an encoder that compresses the input and a decoder that reconstructs it. This forces the network to learn efficient representations of the data.

For more details, see [Autoencoders](#4.4).

```mermaid
graph LR
    Input["Input"] --> Encoder["Encoder\n(Compression)"]
    Encoder --> Bottleneck["Bottleneck\n(Latent Space)"]
    Bottleneck --> Decoder["Decoder\n(Reconstruction)"]
    Decoder --> Output["Output\n(Reconstruction)"]
    
    classDef component stroke-width:2px;
    class Input,Encoder,Bottleneck,Decoder,Output component;
```

Sources: [README.md:37]()

### Generative Adversarial Networks (GANs)

Generative Adversarial Networks consist of two competing neural networks: a generator that creates synthetic data and a discriminator that evaluates the data's authenticity. The repository includes a DCGAN implementation that generates synthetic images.

For more details, see [Generative Adversarial Networks](#4.5).

```mermaid
graph TD
    Noise["Random Noise"] --> Generator["Generator Network"]
    Generator --> FakeImages["Generated Images"]
    RealImages["Real Images"] --> Discriminator["Discriminator Network"]
    FakeImages --> Discriminator
    Discriminator --> RealOrFake["Real/Fake Classification"]
    
    Discriminator -->|"Feedback"| Generator
```

Sources: [README.md:38]()

## Common Datasets

The neural network examples primarily use the MNIST dataset of handwritten digits, consisting of 60,000 training images and 10,000 testing images of size 28x28 pixels. Some examples also use the CIFAR-10 dataset of 60,000 32x32 color images in 10 classes.

```mermaid
graph LR
    NeuralNetworks["Neural Network Models"] --> MNIST["MNIST Dataset"]
    NeuralNetworks --> CIFAR["CIFAR-10 Dataset"]
    
    MNIST --> MLP
    MNIST --> CNN
    MNIST --> RNN
    MNIST --> Autoencoder
    MNIST --> DCGAN
    
    CIFAR --> MultiGPU["Multi-GPU CNN Training"]
    
    classDef dataset fill:#f9f9f9,stroke-width:2px;
    classDef model stroke-width:1px;
    
    class MNIST,CIFAR dataset;
    class MLP,CNN,RNN,Autoencoder,DCGAN,MultiGPU model;
```

Sources: [README.md:57-61](), [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:26-33]()

## Implementation Patterns

The neural network implementations in the repository follow consistent patterns:

| Component | High-level API | Low-level Implementation |
|-----------|----------------|--------------------------|
| Model Definition | `tf.keras.Model` subclass | Custom forward pass functions |
| Layers | `tf.keras.layers` modules | Manual weight variables and operations |
| Loss Functions | Built-in losses (`categorical_crossentropy`) | Custom loss calculations |
| Optimization | `tf.keras.optimizers` | Custom gradient calculation and application |
| Training Loop | `model.fit()` | Manual batch processing and weight updates |

Sources: [README.md:28-38]()

## Hardware Optimization

The repository includes examples of using multiple GPUs to train neural networks more efficiently. The multi-GPU training approach uses data parallelism, where:

1. The training data is split across multiple GPUs
2. Each GPU computes forward and backward passes on its portion of data
3. Gradients from all GPUs are aggregated and averaged
4. Model weights are updated with the averaged gradients

```mermaid
graph TD
    Data["Training Data"] --> Split["Split Data"]
    
    Split --> GPU1["GPU 1\nData Batch 1"]
    Split --> GPU2["GPU 2\nData Batch 2"]
    Split --> GPU3["GPU 3\nData Batch 3"]
    Split --> GPU4["GPU 4\nData Batch 4"]
    
    GPU1 --> Gradients1["Gradients 1"]
    GPU2 --> Gradients2["Gradients 2"]
    GPU3 --> Gradients3["Gradients 3"]
    GPU4 --> Gradients4["Gradients 4"]
    
    Gradients1 --> Average["Average Gradients (CPU)"]
    Gradients2 --> Average
    Gradients3 --> Average
    Gradients4 --> Average
    
    Average --> Update["Update Model Weights"]
    Update -->|"Updated Weights"| GPU1
    Update -->|"Updated Weights"| GPU2
    Update -->|"Updated Weights"| GPU3
    Update -->|"Updated Weights"| GPU4
```

Sources: [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:18-26](), [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:227-264]()

## Code Structure and API Usage

The neural network implementations in the repository demonstrate the evolution of TensorFlow APIs and best practices:

```mermaid
graph TD
    TF["TensorFlow"] --> TFv1["TensorFlow v1.x"]
    TF --> TFv2["TensorFlow v2.x"]
    
    TFv1 --> SessionAPI["Session API"]
    TFv1 --> v1Layers["tf.layers"]
    TFv1 --> v1Estimator["tf.estimator"]
    
    TFv2 --> EagerExecution["Eager Execution"]
    TFv2 --> KerasAPI["Keras API"]
    TFv2 --> v2Layers["tf.keras.layers"]
    
    SessionAPI -->|"Used in"| LowLevelImpl["Low-level Implementations"]
    v1Layers -->|"Used in"| HighLevelImpl["High-level Implementations"]
    EagerExecution -->|"Default in"| TFv2Examples["TF 2.0 Examples"]
    KerasAPI -->|"Primary API in"| TFv2Examples
```

Sources: [README.md:7](), [README.md:28-38]()

The consistent pattern across neural network examples is:

1. Define model architecture (layers and connections)
2. Specify loss function and optimizer
3. Implement training loop with batch processing
4. Evaluate model performance

The examples are structured to demonstrate both fundamental concepts and practical implementation techniques, serving as a valuable resource for learning TensorFlow and neural network development.

---

# Page: Multilayer Perceptron

# Multilayer Perceptron

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/3_NeuralNetworks/multilayer_perceptron.py](examples/3_NeuralNetworks/multilayer_perceptron.py)
- [notebooks/2_BasicModels/logistic_regression_eager_api.ipynb](notebooks/2_BasicModels/logistic_regression_eager_api.ipynb)
- [notebooks/3_NeuralNetworks/neural_network_eager_api.ipynb](notebooks/3_NeuralNetworks/neural_network_eager_api.ipynb)

</details>



This page documents the implementation of a Multilayer Perceptron (MLP) neural network in TensorFlow. MLPs are fundamental feedforward neural networks consisting of an input layer, one or more hidden layers, and an output layer. In this repository, the MLP examples demonstrate how to create a neural network with two hidden layers to classify handwritten digits from the MNIST dataset.

For information about more advanced neural network architectures like Convolutional Neural Networks, see [Convolutional Neural Networks](#4.2). For information about basic machine learning models like Logistic Regression, see [Logistic Regression](#3.2).

Sources: [examples/3_NeuralNetworks/multilayer_perceptron.py:1-12]()

## Architecture Overview

A Multilayer Perceptron is a type of artificial neural network that consists of fully connected layers. In this implementation, the network has:

1. An input layer accepting flattened 28×28 MNIST images (784 features)
2. Two hidden layers with 256 neurons each and ReLU activation
3. An output layer with 10 neurons (one for each digit class)

**Multilayer Perceptron Architecture**

```mermaid
graph LR
    InputLayer["Input Layer<br>784 neurons"] --> HiddenLayer1["Hidden Layer 1<br>256 neurons<br>ReLU activation"]
    HiddenLayer1 --> HiddenLayer2["Hidden Layer 2<br>256 neurons<br>ReLU activation"]
    HiddenLayer2 --> OutputLayer["Output Layer<br>10 neurons"]
    
    classDef layer stroke:#333,stroke-width:1px;
    class InputLayer,HiddenLayer1,HiddenLayer2,OutputLayer layer;
```

Sources: [examples/3_NeuralNetworks/multilayer_perceptron.py:35-39](), [examples/3_NeuralNetworks/multilayer_perceptron.py:58-66](), [notebooks/3_NeuralNetworks/neural_network_eager_api.ipynb:126-147]()

## Implementations

The repository provides two different implementations of the Multilayer Perceptron:

1. **Graph-based implementation** (traditional TensorFlow v1 approach)
2. **Eager API implementation** (more imperative, Python-like approach)

**Implementation Comparison**

```mermaid
graph TD
    subgraph "Graph-Based Implementation"
        Define1["Define placeholders<br>for inputs and outputs"] --> 
        Graph["Build computational graph"] -->
        Init["Initialize variables"] -->
        Session["Create TensorFlow session"] -->
        Run["Run session for training<br>and evaluation"]
    end
    
    subgraph "Eager API Implementation"
        Enable["Enable eager execution"] -->
        Define2["Define model as a class<br>inheriting from tfe.Network"] -->
        Forward["Implement forward pass<br>in call method"] -->
        Train["Train directly without<br>explicit session"]
    end
    
    classDef implementation stroke:#333,stroke-width:1px;
    class Define1,Graph,Init,Session,Run,Enable,Define2,Forward,Train implementation;
```

Sources: [examples/3_NeuralNetworks/multilayer_perceptron.py:42-44](), [examples/3_NeuralNetworks/multilayer_perceptron.py:69-77](), [notebooks/3_NeuralNetworks/neural_network_eager_api.ipynb:55-57](), [notebooks/3_NeuralNetworks/neural_network_eager_api.ipynb:126-147]()

## Graph-Based Implementation

The graph-based implementation uses the traditional TensorFlow v1 approach with placeholders, variables, and explicit session creation.

### Network Definition

The network is defined using TensorFlow variables for weights and biases:

```mermaid
graph TD
    X["X (Input Placeholder)"] -->|"matmul(X, weights['h1']) + biases['b1']"| Layer1["Layer 1 (ReLU)"]
    Layer1 -->|"matmul(layer_1, weights['h2']) + biases['b2']"| Layer2["Layer 2 (ReLU)"]
    Layer2 -->|"matmul(layer_2, weights['out']) + biases['out']"| Logits["Output Logits"]
    Logits --> Softmax["Softmax (for prediction)"]
    
    Logits -->|"softmax_cross_entropy_with_logits"| Loss["Loss Calculation"]
    Y["Y (Label Placeholder)"] --> Loss
    Loss --> Optimizer["Adam Optimizer"]
    Optimizer --> TrainOp["Training Operation"]
    
    classDef component stroke:#333,stroke-width:1px;
    class X,Y,Layer1,Layer2,Logits,Softmax,Loss,Optimizer,TrainOp component;
```

### Key Components:

1. **Input Processing**: 
   - Input placeholder for flattened MNIST images (784 features)
   - Label placeholder for one-hot encoded labels (10 classes)

2. **Model Structure**:
   - Weights and biases stored in dictionaries for each layer
   - Two hidden layers with ReLU activation
   - Output layer without activation (activation applied later during prediction)

3. **Training Process**:
   - Cross-entropy loss function
   - Adam optimizer with learning rate 0.001
   - 15 training epochs
   - Batch size of 100

4. **Evaluation**:
   - Softmax applied to output logits
   - Accuracy calculated by comparing predicted classes with actual labels

Sources: [examples/3_NeuralNetworks/multilayer_perceptron.py:46-55](), [examples/3_NeuralNetworks/multilayer_perceptron.py:58-66](), [examples/3_NeuralNetworks/multilayer_perceptron.py:72-75](), [examples/3_NeuralNetworks/multilayer_perceptron.py:79-104]()

## Eager API Implementation

The Eager API implementation uses TensorFlow's eager execution mode which provides a more imperative, Python-like programming style.

### Network Definition

The network is defined as a class inheriting from `tfe.Network`:

```mermaid
graph TD
    Data["Dataset API"] -->|"batch and prefetch"| Iterator["Dataset Iterator"]
    Iterator -->|"next()"| Batch["Batch Data"]
    
    Batch -->|"Inputs"| Network["NeuralNet Class<br>(tfe.Network)"]
    Network -->|"layer1 (Dense, ReLU)"| HL1["Hidden Layer 1"]
    HL1 -->|"layer2 (Dense, ReLU)"| HL2["Hidden Layer 2"]
    HL2 -->|"out_layer (Dense)"| Output["Output Logits"]
    
    Output -->|"sparse_softmax_cross_entropy"| Loss["Loss Calculation"]
    Batch -->|"Labels"| Loss
    Loss -->|"implicit_gradients"| Gradients["Compute Gradients"]
    Gradients --> Optimizer["Adam Optimizer"]
    
    classDef component stroke:#333,stroke-width:1px;
    class Data,Iterator,Batch,Network,HL1,HL2,Output,Loss,Gradients,Optimizer component;
```

### Key Components:

1. **Eager Execution**:
   - Enabled with `tf.enable_eager_execution()`
   - Uses `tfe = tf.contrib.eager` namespace

2. **Data Handling**:
   - Uses `tf.data.Dataset` API for efficient data loading and batching
   - Dataset iterator for retrieving batches

3. **Model Structure**:
   - Defined as `NeuralNet` class inheriting from `tfe.Network`
   - Layers defined in `__init__` method using `tf.layers.Dense`
   - Forward pass defined in `call` method

4. **Training Process**:
   - Implicit gradient calculation with `tfe.implicit_gradients`
   - Adam optimizer with learning rate 0.001
   - 1000 training steps
   - Batch size of 128

5. **Evaluation**:
   - Directly compute accuracy on test dataset
   - No need for explicit session

Sources: [notebooks/3_NeuralNetworks/neural_network_eager_api.ipynb:55-57](), [notebooks/3_NeuralNetworks/neural_network_eager_api.ipynb:111-147](), [notebooks/3_NeuralNetworks/neural_network_eager_api.ipynb:158-176](), [notebooks/3_NeuralNetworks/neural_network_eager_api.ipynb:204-240](), [notebooks/3_NeuralNetworks/neural_network_eager_api.ipynb:257-262]()

## Implementation Details

### Graph-Based Implementation Details

The graph-based implementation follows these steps:

1. **Model Definition**:
   ```python
   def multilayer_perceptron(x):
       layer_1 = tf.add(tf.matmul(x, weights['h1']), biases['b1'])
       layer_2 = tf.add(tf.matmul(layer_1, weights['h2']), biases['b2'])
       out_layer = tf.matmul(layer_2, weights['out']) + biases['out']
       return out_layer
   ```

2. **Training Loop**:
   - Run training operation inside a TensorFlow session
   - Process mini-batches of data using `mnist.train.next_batch(batch_size)`
   - Calculate and display average cost for each epoch

3. **Evaluation**:
   - Apply softmax to network output
   - Compare predicted class with actual class
   - Calculate accuracy across test dataset

Sources: [examples/3_NeuralNetworks/multilayer_perceptron.py:58-66](), [examples/3_NeuralNetworks/multilayer_perceptron.py:79-97](), [examples/3_NeuralNetworks/multilayer_perceptron.py:99-104]()

### Eager API Implementation Details

The Eager API implementation follows these steps:

1. **Model Definition**:
   ```python
   class NeuralNet(tfe.Network):
       def __init__(self):
           super(NeuralNet, self).__init__()
           self.layer1 = self.track_layer(
               tf.layers.Dense(n_hidden_1, activation=tf.nn.relu))
           self.layer2 = self.track_layer(
               tf.layers.Dense(n_hidden_2, activation=tf.nn.relu))
           self.out_layer = self.track_layer(tf.layers.Dense(num_classes))

       def call(self, x):
           x = self.layer1(x)
           x = self.layer2(x)
           return self.out_layer(x)
   ```

2. **Loss and Optimizer**:
   - Define loss function using `sparse_softmax_cross_entropy_with_logits`
   - Define accuracy calculation function
   - Use Adam optimizer and implicit gradients

3. **Training Loop**:
   - Use dataset iterator to get batches
   - Calculate batch loss and accuracy
   - Apply gradients directly to update model parameters
   - Display average loss and accuracy periodically

4. **Evaluation**:
   - Directly apply accuracy function to test dataset

Sources: [notebooks/3_NeuralNetworks/neural_network_eager_api.ipynb:126-147](), [notebooks/3_NeuralNetworks/neural_network_eager_api.ipynb:158-176](), [notebooks/3_NeuralNetworks/neural_network_eager_api.ipynb:204-240](), [notebooks/3_NeuralNetworks/neural_network_eager_api.ipynb:257-262]()

## Performance and Usage

The MLP model demonstrates:

1. **Performance on MNIST**:
   - Graph-based implementation: Typically achieves ~95-98% accuracy
   - Eager API implementation: Typically achieves ~97-98% accuracy

2. **Key Advantages**:
   - Simple architecture that's easy to understand
   - Good baseline for more complex models
   - Efficient for small to medium-sized datasets with tabular data

3. **Limitations**:
   - Less effective than CNNs for image recognition tasks
   - May require more parameters than specialized models
   - Does not leverage spatial structure in image data

The MLP serves as an intermediate step between simple models like [Logistic Regression](#3.2) and more complex architectures like [Convolutional Neural Networks](#4.2).

Sources: [examples/3_NeuralNetworks/multilayer_perceptron.py:99-104](), [notebooks/3_NeuralNetworks/neural_network_eager_api.ipynb:257-262]()

## Parameter Comparison

| Parameter | Graph-Based Implementation | Eager API Implementation |
|-----------|---------------------------|--------------------------|
| Hidden Layer 1 | 256 neurons | 256 neurons |
| Hidden Layer 2 | 256 neurons | 256 neurons |
| Activation | ReLU | ReLU |
| Optimizer | Adam | Adam |
| Learning Rate | 0.001 | 0.001 |
| Batch Size | 100 | 128 |
| Training Steps | 15 epochs | 1000 steps |
| Loss Function | softmax_cross_entropy_with_logits | sparse_softmax_cross_entropy_with_logits |

Sources: [examples/3_NeuralNetworks/multilayer_perceptron.py:30-33](), [examples/3_NeuralNetworks/multilayer_perceptron.py:35-39](), [notebooks/3_NeuralNetworks/neural_network_eager_api.ipynb:90-100]()

---

# Page: Convolutional Neural Networks

# Convolutional Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/3_NeuralNetworks/convolutional_network.py](examples/3_NeuralNetworks/convolutional_network.py)
- [notebooks/3_NeuralNetworks/convolutional_network.ipynb](notebooks/3_NeuralNetworks/convolutional_network.ipynb)

</details>



This document provides a detailed overview of Convolutional Neural Networks (CNNs) implementation in the TensorFlow-Examples repository. CNNs are specialized neural networks designed primarily for image recognition and computer vision tasks. This page focuses on the implementation, architecture, and training of CNNs using TensorFlow's high-level APIs.

For basic neural networks implementation, see [Multilayer Perceptron](#4.1).

## CNN Architecture Overview

Convolutional Neural Networks differ from traditional neural networks through their use of specialized layers specifically designed for processing grid-like data such as images. The CNN implementation in this repository demonstrates these specialized layers using the MNIST handwritten digits dataset.

### General CNN Architecture

The following diagram illustrates the basic architecture of the CNN implemented in this repository:

```mermaid
graph LR
    input["Input Layer\n(28×28×1)"] --> conv1["Conv Layer 1\n(32 filters, 5×5 kernel)"]
    conv1 --> pool1["Max Pooling 1\n(2×2 stride)"]
    pool1 --> conv2["Conv Layer 2\n(64 filters, 3×3 kernel)"]
    conv2 --> pool2["Max Pooling 2\n(2×2 stride)"]
    pool2 --> flatten["Flatten Layer"]
    flatten --> fc["Fully Connected\n(1024 neurons)"]
    fc --> dropout["Dropout Layer\n(rate=0.25)"]
    dropout --> output["Output Layer\n(10 classes)"]
```

Sources: [notebooks/3_NeuralNetworks/convolutional_network.ipynb:88-65](), [examples/3_NeuralNetworks/convolutional_network.py:32-65]()

## Key Components of CNNs

### Convolutional Layers

Convolutional layers are the core building blocks of a CNN. They apply a convolution operation to the input, passing the result to the next layer. The convolution operation extracts features from the input image.

```mermaid
graph TD
    subgraph "Convolution Operation"
        input["Input Image"] --> filter["Convolutional Filter"]
        filter --> sliding["Sliding Window\nApplication"]
        sliding --> feature["Feature Map"]
    end
```

In the implementation, convolutional layers are created using `tf.layers.conv2d` with the following parameters:
- Input tensor
- Number of filters (output channels)
- Kernel size
- Activation function (ReLU)

Sources: [notebooks/3_NeuralNetworks/convolutional_network.ipynb:102-103](), [examples/3_NeuralNetworks/convolutional_network.py:45-46](), [notebooks/3_NeuralNetworks/convolutional_network.ipynb:106-107](), [examples/3_NeuralNetworks/convolutional_network.py:49-50]()

### Pooling Layers

Pooling layers reduce the spatial dimensions (width and height) of the input volume, making the network less computationally intensive and more robust to variations in feature positions.

```mermaid
graph LR
    subgraph "Max Pooling (2×2)"
        A["4×4 Feature Map"] --> B["2×2 Output\n(Maximum Value in Each Region)"]
    end
```

The implementation uses max pooling with `tf.layers.max_pooling2d`, which selects the maximum value from each window of the input tensor.

Sources: [notebooks/3_NeuralNetworks/convolutional_network.ipynb:104-104](), [examples/3_NeuralNetworks/convolutional_network.py:47-47](), [notebooks/3_NeuralNetworks/convolutional_network.ipynb:108-109](), [examples/3_NeuralNetworks/convolutional_network.py:51-52]()

### Fully Connected Layers

After the convolutional and pooling layers extract features, fully connected layers interpret these features for classification.

```mermaid
graph LR
    flatten["Flattened Features"] --> fc["Fully Connected Layer\n(1024 neurons)"]
    fc --> dropout["Dropout Layer\n(Regularization)"]
    dropout --> output["Output Layer\n(10 classes)"]
```

The implementation first flattens the output from the convolutional and pooling layers, then applies a dense layer with 1024 neurons, followed by dropout regularization.

Sources: [notebooks/3_NeuralNetworks/convolutional_network.ipynb:111-112](), [examples/3_NeuralNetworks/convolutional_network.py:54-55](), [notebooks/3_NeuralNetworks/convolutional_network.ipynb:114-118](), [examples/3_NeuralNetworks/convolutional_network.py:57-60]()

## Implementation Details

### Network Definition

The CNN architecture is defined in the `conv_net` function which specifies how the network transforms input data through various layers to produce output predictions.

| Layer Type | Configuration | Output Shape |
|------------|--------------|--------------|
| Input | MNIST images | [batch_size, 784] |
| Reshape | Transform to image format | [batch_size, 28, 28, 1] |
| Conv2D | 32 filters, 5×5 kernel, ReLU | [batch_size, 28, 28, 32] |
| MaxPool | 2×2 kernel, stride 2 | [batch_size, 14, 14, 32] |
| Conv2D | 64 filters, 3×3 kernel, ReLU | [batch_size, 14, 14, 64] |
| MaxPool | 2×2 kernel, stride 2 | [batch_size, 7, 7, 64] |
| Flatten | Convert to 1D | [batch_size, 7*7*64] |
| Dense | 1024 neurons, ReLU | [batch_size, 1024] |
| Dropout | rate=0.25 | [batch_size, 1024] |
| Dense | 10 neurons (classes) | [batch_size, 10] |

Sources: [examples/3_NeuralNetworks/convolutional_network.py:33-65](), [notebooks/3_NeuralNetworks/convolutional_network.ipynb:89-122]()

### Model Function

The model function (`model_fn`) follows the TensorFlow Estimator API pattern, defining how to:
1. Build the neural network
2. Calculate loss
3. Configure the optimizer
4. Define evaluation metrics

```mermaid
graph TD
    features["Input Features"] --> network["Build CNN Architecture"]
    network --> train_graph["Training Graph\n(with Dropout)"]
    network --> test_graph["Testing Graph\n(without Dropout)"]
    train_graph --> loss["Loss Function\n(Sparse Softmax Cross Entropy)"]
    loss --> optimizer["Adam Optimizer\n(lr=0.001)"]
    test_graph --> predictions["Predictions\n(Class Probabilities)"]
    predictions --> accuracy["Accuracy\nMetric"]
    optimizer --> specs["Estimator\nSpecification"]
    accuracy --> specs
```

The model function creates two computation graphs:
- One for training (with dropout)
- One for testing/prediction (without dropout)

Both graphs share the same weights but have different behavior during runtime.

Sources: [examples/3_NeuralNetworks/convolutional_network.py:69-105](), [notebooks/3_NeuralNetworks/convolutional_network.ipynb:133-168]()

## Training and Evaluation

The implementation uses TensorFlow's Estimator API to handle the training and evaluation workflow.

### Training Process

1. Build the estimator with the model function
2. Define the input function for training data
3. Train the model for a specified number of steps

The training hyperparameters include:
- Learning rate: 0.001
- Number of training steps: 2000
- Batch size: 128
- Dropout rate: 0.25

Sources: [examples/3_NeuralNetworks/convolutional_network.py:108-115](), [notebooks/3_NeuralNetworks/convolutional_network.ipynb:187-262]()

### Evaluation and Prediction

After training, the model is evaluated on the test set:

1. Define an input function for test data
2. Use the estimator's `evaluate` method to get accuracy

The example also demonstrates how to use the model for prediction on individual images, visualizing both the image and the model's prediction.

Sources: [examples/3_NeuralNetworks/convolutional_network.py:118-124](), [notebooks/3_NeuralNetworks/convolutional_network.ipynb:292-297](), [notebooks/3_NeuralNetworks/convolutional_network.ipynb:382-397]()

## MNIST Dataset

The CNN is implemented to work with the MNIST dataset, which contains handwritten digits and is commonly used for benchmarking machine learning algorithms.

### Dataset Overview

- Training set: 60,000 examples
- Test set: 10,000 examples
- Image size: 28×28 pixels (grayscale)
- Classes: 10 (digits 0-9)

The dataset is loaded using the TensorFlow API, which handles downloading and preprocessing:

```python
from tensorflow.examples.tutorials.mnist import input_data
mnist = input_data.read_data_sets("/tmp/data/", one_hot=False)
```

Sources: [notebooks/3_NeuralNetworks/convolutional_network.ipynb:54-56](), [examples/3_NeuralNetworks/convolutional_network.py:16-17](), [notebooks/3_NeuralNetworks/convolutional_network.ipynb:26-32]()

## Results and Performance

The CNN implementation achieves high accuracy on the MNIST dataset, typically around 99% after 2000 training steps. This high accuracy demonstrates the effectiveness of CNNs for image classification tasks, even with a relatively simple architecture.

```
INFO:tensorflow:Saving dict for global step 2000: accuracy = 0.9908, global_step = 2000, loss = 0.0382241
```

Sources: [notebooks/3_NeuralNetworks/convolutional_network.ipynb:277-277]()

## Advantages of CNNs for Image Processing

Convolutional Neural Networks have several advantages for image processing tasks:

1. **Parameter Sharing**: Reduces the number of parameters compared to fully connected networks
2. **Spatial Hierarchy**: Captures local patterns and builds up to more complex features
3. **Translation Invariance**: Can recognize patterns regardless of their position in the image
4. **Feature Extraction**: Automatically learns relevant features without manual feature engineering

These properties make CNNs particularly well-suited for image classification, object detection, and other computer vision tasks.

Sources: [notebooks/3_NeuralNetworks/convolutional_network.ipynb:22-32]()

## Conclusion

This implementation demonstrates a complete workflow for building, training, and evaluating a convolutional neural network using TensorFlow's high-level APIs. The CNN architecture efficiently processes the 2D structure of images through convolutional and pooling layers, followed by fully connected layers for classification.

The example serves as a foundation for more complex CNN architectures and can be adapted for other image-related tasks beyond digit recognition.

---

# Page: Recurrent Neural Networks

# Recurrent Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/3_NeuralNetworks/bidirectional_rnn.py](examples/3_NeuralNetworks/bidirectional_rnn.py)
- [examples/3_NeuralNetworks/dynamic_rnn.py](examples/3_NeuralNetworks/dynamic_rnn.py)
- [examples/3_NeuralNetworks/recurrent_network.py](examples/3_NeuralNetworks/recurrent_network.py)
- [notebooks/3_NeuralNetworks/bidirectional_rnn.ipynb](notebooks/3_NeuralNetworks/bidirectional_rnn.ipynb)
- [notebooks/3_NeuralNetworks/dynamic_rnn.ipynb](notebooks/3_NeuralNetworks/dynamic_rnn.ipynb)
- [notebooks/3_NeuralNetworks/recurrent_network.ipynb](notebooks/3_NeuralNetworks/recurrent_network.ipynb)

</details>



## Purpose and Scope

This document explains the implementation of Recurrent Neural Networks (RNNs) in the TensorFlow-Examples repository. It covers standard RNNs, Bidirectional RNNs, and Dynamic RNNs with a focus on practical implementation using TensorFlow. The examples primarily use the MNIST dataset, treating each image as a sequence of pixel rows for classification purposes.

For information about Convolutional Neural Networks, see [Convolutional Neural Networks](#4.2).
For information about Autoencoders, see [Autoencoders](#4.4).

## RNN Fundamentals

Recurrent Neural Networks are specialized neural networks designed to process sequential data by maintaining an internal state (memory). Unlike traditional feedforward networks, RNNs have connections that form directed cycles, allowing information to persist across timesteps.

### RNN Architecture

Below is the basic structure of a recurrent neural network:

```mermaid
graph LR
    X["Input x_t"] --> H["Hidden State h_t"]
    Hprev["Previous Hidden State h_(t-1)"] --> H
    H --> Y["Output y_t"]
    H --> Hnext["Next Hidden State h_(t+1)"]
```

In this architecture, at each timestep t:
- The current input (x_t) and previous hidden state (h_(t-1)) are combined to update the current hidden state (h_t)
- The current hidden state produces the output for this timestep (y_t)
- The hidden state is passed to the next timestep

Sources:
- [notebooks/3_NeuralNetworks/recurrent_network.ipynb:21-26]()

### LSTM Architecture

Long Short-Term Memory (LSTM) cells are a specialized form of RNN designed to better capture long-term dependencies. They address the vanishing gradient problem through a more complex gating mechanism.

```mermaid
graph TB
    X["Input x_t"] --> IG["Input Gate"]
    X --> FG["Forget Gate"]
    X --> OG["Output Gate"]
    X --> CG["Cell Gate"]
    
    H["Previous Hidden State h_(t-1)"] --> IG
    H --> FG
    H --> OG
    H --> CG
    
    C["Previous Cell State c_(t-1)"] --> FC["Forget Controller"]
    
    FG --> FC
    
    IC["Input Controller"] --> CN["New Cell State c_t"]
    IG --> IC
    CG --> IC
    
    FC --> CN
    CN --> C
    
    CN --> OC["Output Controller"]
    OG --> OC
    
    OC --> HN["New Hidden State h_t"]
    HN --> H
```

The LSTM architecture consists of:
- **Forget Gate**: Decides what information to discard from the cell state
- **Input Gate**: Decides what new information to store in the cell state
- **Cell Gate**: Creates candidate values to add to the state
- **Output Gate**: Controls what parts of the cell state are output

Sources:
- [examples/3_NeuralNetworks/recurrent_network.py:6-7]()
- [notebooks/3_NeuralNetworks/recurrent_network.ipynb:25-26]()

## Standard RNN Implementation

The standard RNN implementation in this repository uses LSTM cells to classify MNIST digits. It treats each 28×28 MNIST image as 28 sequences of 28 pixels.

```mermaid
graph TD
    Input["MNIST Image (28×28)"] --> Reshape["Reshape to 28 sequences of 28 pixels"]
    Reshape --> LSTM["LSTM Cell (128 units)"]
    LSTM --> Output["Last LSTM Output"]
    Output --> FC["Fully Connected Layer"]
    FC --> Class["10 Class Probabilities"]
```

### Network Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `num_input` | 28 | Input dimension (pixels per row) |
| `timesteps` | 28 | Number of timesteps (rows) |
| `num_hidden` | 128 | Number of LSTM hidden units |
| `num_classes` | 10 | Number of output classes (digits 0-9) |

Sources:
- [examples/3_NeuralNetworks/recurrent_network.py:30-39]()

### Implementation Structure

The standard RNN implementation follows this pattern:

1. **Data preparation**: Reshaping MNIST images into sequences
```python
# Reshape data to get 28 seq of 28 elements
batch_x = batch_x.reshape((batch_size, timesteps, num_input))
```

2. **RNN function**: Processes the input sequence using an LSTM cell

```mermaid
graph LR
    unstack["tf.unstack(x, timesteps, 1)"] --> lstm["rnn.BasicLSTMCell"]
    lstm --> static["rnn.static_rnn"]
    static --> output["outputs[-1]"]
    output --> fc["Linear Layer"]
```

3. **Training loop**: Batches data and updates model weights through backpropagation

The key component is the RNN function that defines the network architecture:

```python
def RNN(x, weights, biases):
    # Unstack to get a list of 'timesteps' tensors of shape (batch_size, n_input)
    x = tf.unstack(x, timesteps, 1)

    # Define a lstm cell with tensorflow
    lstm_cell = rnn.BasicLSTMCell(num_hidden, forget_bias=1.0)

    # Get lstm cell output
    outputs, states = rnn.static_rnn(lstm_cell, x, dtype=tf.float32)

    # Linear activation, using rnn inner loop last output
    return tf.matmul(outputs[-1], weights['out']) + biases['out']
```

Sources:
- [examples/3_NeuralNetworks/recurrent_network.py:54-70]()
- [notebooks/3_NeuralNetworks/recurrent_network.ipynb:118-134]()

## Bidirectional RNN Implementation

A Bidirectional RNN processes the input sequence in both forward and backward directions, allowing the network to capture dependencies from both past and future information.

```mermaid
graph TD
    Input["Input Sequence"] --> FW["Forward LSTM"]
    Input --> BW["Backward LSTM"]
    FW --> Concat["Concatenate Outputs"]
    BW --> Concat
    Concat --> FC["Fully Connected"]
    FC --> Output["Classification"]
```

### Architecture Differences

The bidirectional RNN uses the same basic parameters as the standard RNN, with these key differences:

1. **Two LSTM cells**: One for forward processing and one for backward processing
2. **Doubled output dimension**: The weight matrix for the output layer has twice the hidden size

| Parameter | Value | Description |
|-----------|-------|-------------|
| `weights['out']` | [256, 10] | Output weights dimension (2*128 hidden units) |

Sources:
- [notebooks/3_NeuralNetworks/bidirectional_rnn.ipynb:102-109]()
- [examples/3_NeuralNetworks/bidirectional_rnn.py:48-54]()

### Implementation Details

The bidirectional RNN implementation uses the `static_bidirectional_rnn` function:

```python
def BiRNN(x, weights, biases):
    # Unstack input
    x = tf.unstack(x, timesteps, 1)
    
    # Define forward and backward LSTM cells
    lstm_fw_cell = rnn.BasicLSTMCell(num_hidden, forget_bias=1.0)
    lstm_bw_cell = rnn.BasicLSTMCell(num_hidden, forget_bias=1.0)
    
    # Create bidirectional RNN
    outputs, _, _ = rnn.static_bidirectional_rnn(lstm_fw_cell, lstm_bw_cell, x,
                                          dtype=tf.float32)
    
    # Use the final output for classification
    return tf.matmul(outputs[-1], weights['out']) + biases['out']
```

This approach allows the model to incorporate both past and future context when making predictions for each element in the sequence, typically improving performance on many sequence tasks.

Sources:
- [notebooks/3_NeuralNetworks/bidirectional_rnn.ipynb:120-144]()
- [examples/3_NeuralNetworks/bidirectional_rnn.py:57-81]()

## Dynamic RNN Implementation

Dynamic RNNs process sequences of variable length, which is essential for tasks like text processing where sequences naturally vary in length. This implementation demonstrates how to handle variable-length sequences efficiently.

```mermaid
graph TD
    Input["Input Sequence"] --> Unstack["Unstack Sequence"]
    SeqLen["Sequence Lengths"] --> RNN["Dynamic RNN"]
    LSTM["LSTM Cell"] --> RNN
    Unstack --> RNN
    RNN --> Stack["Stack & Transpose"]
    Stack --> Index["Index by Sequence Length"]
    Index --> FC["Fully Connected"]
    FC --> Output["Classification"]
```

### Toy Dataset Generation

The dynamic RNN example uses a synthetic dataset with sequences of varying lengths:

```python
class ToySequenceData(object):
    # Generate two classes of sequences:
    # - Class 0: linear sequences (e.g., [0, 1, 2, 3, ...])
    # - Class 1: random sequences (e.g., [1, 3, 10, 7, ...])
    # Each sequence has a random length between min_seq_len and max_seq_len
```

Key components of the toy dataset:
- Each sequence has a random length
- Sequences are padded to a fixed maximum length for batch processing
- The actual sequence length is stored separately for each example

Sources:
- [examples/3_NeuralNetworks/dynamic_rnn.py:24-78]()
- [notebooks/3_NeuralNetworks/dynamic_rnn.ipynb:53-107]()

### Dynamic RNN Function

The critical aspect of the dynamic RNN implementation is its ability to process sequences of different lengths:

```python
def dynamicRNN(x, seqlen, weights, biases):
    # Unstack sequence data
    x = tf.unstack(x, seq_max_len, 1)
    
    # Define LSTM cell
    lstm_cell = tf.contrib.rnn.BasicLSTMCell(n_hidden)
    
    # Create RNN with dynamic sequence lengths
    outputs, states = tf.contrib.rnn.static_rnn(lstm_cell, x, dtype=tf.float32,
                                sequence_length=seqlen)
    
    # Pack outputs and reshape for indexing
    outputs = tf.stack(outputs)
    outputs = tf.transpose(outputs, [1, 0, 2])
    
    # Create indices to extract the last relevant output for each sequence
    batch_size = tf.shape(outputs)[0]
    index = tf.range(0, batch_size) * seq_max_len + (seqlen - 1)
    
    # Gather the appropriate outputs using the indices
    outputs = tf.gather(tf.reshape(outputs, [-1, n_hidden]), index)
    
    # Final classification layer
    return tf.matmul(outputs, weights['out']) + biases['out']
```

The key innovations in this implementation:
1. Providing the `sequence_length` parameter to `static_rnn`
2. Implementing custom indexing logic to extract the last relevant output for each sequence

Sources:
- [examples/3_NeuralNetworks/dynamic_rnn.py:114-151]()
- [notebooks/3_NeuralNetworks/dynamic_rnn.ipynb:159-196]()

## Performance Comparison

The different RNN architectures demonstrate varying performance on their respective tasks:

| RNN Type | Dataset | Typical Accuracy | Key Advantage |
|----------|---------|----------|-------|
| Standard RNN | MNIST | ~88% | Baseline for sequence processing |
| Bidirectional RNN | MNIST | ~89% | Leverages both past and future context |
| Dynamic RNN | Toy Sequences | ~95% | Efficiently handles variable-length sequences |

Sources:
- [examples/3_NeuralNetworks/recurrent_network.py:94-115]()
- [notebooks/3_NeuralNetworks/bidirectional_rnn.ipynb:179-236]()
- [examples/3_NeuralNetworks/dynamic_rnn.py:166-193]()

## Implementation Patterns

Across the different RNN implementations, several common patterns emerge:

```mermaid
graph TD
    Setup["Define Network Parameters"] --> Input["Prepare Input Tensors"]
    Input --> Cell["Create RNN Cell"]
    Cell --> Network["Build RNN"]
    Network --> Output["Connect to Output Layer"]
    Output --> Loss["Define Loss Function"]
    Loss --> Train["Create Training Operation"]
    Train --> Session["Run Training Session"]
```

1. **Data preparation**: Reshape inputs into the expected sequence format
2. **Cell creation**: Define the appropriate RNN cell (usually LSTM)
3. **RNN construction**: Build the RNN structure (standard, bidirectional, or dynamic)
4. **Output projection**: Connect the RNN outputs to the classification layer
5. **Training loop**: Process batches and update weights

## Summary

This page covered three primary RNN implementations in the TensorFlow-Examples repository:

1. **Standard RNN**: Basic LSTM implementation for fixed-length sequence processing
2. **Bidirectional RNN**: Enhanced model that processes sequences in both directions
3. **Dynamic RNN**: Advanced implementation that efficiently handles variable-length sequences

These implementations provide a foundation for understanding and building recurrent neural networks for various sequential data processing tasks, from image classification to natural language processing and time series analysis.

---

# Page: Autoencoders

# Autoencoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/3_NeuralNetworks/autoencoder.py](examples/3_NeuralNetworks/autoencoder.py)
- [notebooks/3_NeuralNetworks/autoencoder.ipynb](notebooks/3_NeuralNetworks/autoencoder.ipynb)

</details>



This page explains autoencoders as implemented in the TensorFlow-Examples repository. Autoencoders are neural networks that compress input data into a lower-dimensional representation and then reconstruct the original input from this compressed form. This document covers the architecture, implementation, and usage of the autoencoder example in the repository, which focuses on compressing and reconstructing MNIST digit images.

For information about other neural network architectures, see [Neural Networks](#4) or related pages such as [Convolutional Neural Networks](#4.2) and [Recurrent Neural Networks](#4.3).

## Autoencoder Overview

Autoencoders are a specific type of neural network architecture designed for unsupervised learning. They consist of two main components:

1. An **encoder** that compresses the input data into a lower-dimensional space (called the latent space)
2. A **decoder** that attempts to reconstruct the original input from this compressed representation

The network is trained to minimize the difference between the original input and its reconstruction, forcing it to learn an efficient encoding of the data.

**Diagram: Basic Autoencoder Architecture**

```mermaid
graph LR
    Input["Input Data"] --> Encoder
    Encoder --> LatentSpace["Latent Space\n(Compressed Representation)"]
    LatentSpace --> Decoder
    Decoder --> Output["Reconstructed Data"]
    
    classDef default stroke-width:2px;
```

Sources: [notebooks/3_NeuralNetworks/autoencoder.ipynb:17-21]()

## Implementation Details

The example implements a simple 2-layer autoencoder using TensorFlow to compress MNIST digit images. The original 784-dimensional input (28×28 pixels) is compressed to a 128-dimensional latent space.

### Network Architecture

The network follows this structure:
- Input layer: 784 neurons (28×28 image flattened)
- Encoder first hidden layer: 256 neurons with sigmoid activation
- Encoder second hidden layer (latent space): 128 neurons with sigmoid activation
- Decoder first hidden layer: 256 neurons with sigmoid activation
- Decoder second hidden layer (output): 784 neurons with sigmoid activation

**Diagram: Implementation-Specific Architecture**

```mermaid
graph TD
    X["X\nInput: 784 neurons"] --> E1["encoder_h1\n256 neurons"]
    E1 --> E2["encoder_h2\n128 neurons (latent space)"]
    E2 --> D1["decoder_h1\n256 neurons"]
    D1 --> D2["decoder_h2\n784 neurons"]
    D2 --> Y["y_pred\nReconstructed Output"]
    
    classDef default stroke-width:2px;
```

Sources: [notebooks/3_NeuralNetworks/autoencoder.ipynb:35-38](), [notebooks/3_NeuralNetworks/autoencoder.ipynb:43-54](), [notebooks/3_NeuralNetworks/autoencoder.ipynb:56-75]()

### Code Structure

The implementation defines these key components:

1. **Input placeholder and parameters setup**:
```python
X = tf.placeholder("float", [None, num_input])
```

2. **Network weights and biases**:
```python
weights = {
    'encoder_h1': tf.Variable(tf.random_normal([num_input, num_hidden_1])),
    'encoder_h2': tf.Variable(tf.random_normal([num_hidden_1, num_hidden_2])),
    'decoder_h1': tf.Variable(tf.random_normal([num_hidden_2, num_hidden_1])),
    'decoder_h2': tf.Variable(tf.random_normal([num_hidden_1, num_input])),
}
biases = {
    'encoder_b1': tf.Variable(tf.random_normal([num_hidden_1])),
    'encoder_b2': tf.Variable(tf.random_normal([num_hidden_2])),
    'decoder_b1': tf.Variable(tf.random_normal([num_hidden_1])),
    'decoder_b2': tf.Variable(tf.random_normal([num_input])),
}
```

3. **Encoder and decoder functions**:

The encoder function compresses the input data into the latent representation:
```python
def encoder(x):
    layer_1 = tf.nn.sigmoid(tf.add(tf.matmul(x, weights['encoder_h1']),
                                  biases['encoder_b1']))
    layer_2 = tf.nn.sigmoid(tf.add(tf.matmul(layer_1, weights['encoder_h2']),
                                  biases['encoder_b2']))
    return layer_2
```

The decoder function reconstructs the original input from the latent representation:
```python
def decoder(x):
    layer_1 = tf.nn.sigmoid(tf.add(tf.matmul(x, weights['decoder_h1']),
                                  biases['decoder_b1']))
    layer_2 = tf.nn.sigmoid(tf.add(tf.matmul(layer_1, weights['decoder_h2']),
                                  biases['decoder_b2']))
    return layer_2
```

4. **Model construction**:
```python
encoder_op = encoder(X)
decoder_op = decoder(encoder_op)
y_pred = decoder_op
y_true = X
```

5. **Loss function and optimizer**:
```python
loss = tf.reduce_mean(tf.pow(y_true - y_pred, 2))
optimizer = tf.train.RMSPropOptimizer(learning_rate).minimize(loss)
```

Sources: [notebooks/3_NeuralNetworks/autoencoder.ipynb:40-89](), [examples/3_NeuralNetworks/autoencoder.py:40-88]()

## Training Process

The training process involves:

1. Loading the MNIST dataset
2. Initializing model variables
3. Training for 30,000 steps with a batch size of 256
4. Using the RMSProp optimizer with a learning rate of 0.01
5. Computing the mean squared error loss between original images and reconstructions

**Diagram: Training Data Flow**

```mermaid
graph TD
    A["MNIST Dataset"] --> B["Batch of Images"]
    B --> C["Encoder"]
    C --> D["Latent Space"]
    D --> E["Decoder"]
    E --> F["Reconstructed Images"]
    
    G["Original Images"] --> H["Loss Calculation"]
    F --> H
    H --> I["Optimizer (RMSProp)"]
    I --> J["Parameter Updates"]
    J --> C
    J --> E
    
    classDef default stroke-width:2px;
```

The training code looks like this:

```python
for i in range(1, num_steps+1):
    # Get the next batch of MNIST data
    batch_x, _ = mnist.train.next_batch(batch_size)
    
    # Run optimization op (backprop) and cost op (to get loss value)
    _, l = sess.run([optimizer, loss], feed_dict={X: batch_x})
    
    # Display logs per step
    if i % display_step == 0 or i == 1:
        print('Step %i: Minibatch Loss: %f' % (i, l))
```

Sources: [notebooks/3_NeuralNetworks/autoencoder.ipynb:93-110](), [examples/3_NeuralNetworks/autoencoder.py:93-110]()

## Visualization and Results

After training, the model is used to encode and decode test images to visualize the reconstruction quality. The code creates two side-by-side visualizations:

1. Original MNIST test images
2. Their reconstructions through the autoencoder

This provides a qualitative assessment of how well the autoencoder has learned to compress and reconstruct the digit images.

**Table: Key Visualization Parameters**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| n | 4 | Number of test examples per row/column |
| canvas_orig | 28*n × 28*n | Canvas for original images |
| canvas_recon | 28*n × 28*n | Canvas for reconstructed images |

The visualization process:
1. Take a batch of test images
2. Pass them through the autoencoder
3. Display original and reconstructed images

Sources: [notebooks/3_NeuralNetworks/autoencoder.ipynb:112-285](), [examples/3_NeuralNetworks/autoencoder.py:112-142]()

## Applications and Extensions

Autoencoders have several important applications:

1. **Dimensionality reduction**: Compressing high-dimensional data into a lower-dimensional space while preserving important features
2. **Denoising**: Removing noise from data by learning to reconstruct clean versions from noisy inputs
3. **Anomaly detection**: Identifying anomalies by measuring reconstruction error
4. **Feature learning**: Extracting useful features for downstream tasks

Possible extensions to the basic autoencoder implemented in this example include:

**Diagram: Autoencoder Variations**

```mermaid
graph TD
    A["Basic Autoencoder"] --> B["Denoising Autoencoder"]
    A --> C["Sparse Autoencoder"]
    A --> D["Variational Autoencoder (VAE)"]
    A --> E["Convolutional Autoencoder"]
    
    B --> F["Adds noise to input\nLearns to recover clean data"]
    C --> G["Enforces sparsity in latent space"]
    D --> H["Probabilistic encoder\nGenerative capabilities"]
    E --> I["Uses CNN layers\nBetter for image data"]
    
    classDef default stroke-width:2px;
```

The current implementation could be extended by:
1. Adding noise to inputs to create a denoising autoencoder
2. Using convolutional layers instead of fully connected layers for image data
3. Implementing a variational autoencoder for generative capabilities
4. Adding sparsity constraints on the latent representation

Sources: [notebooks/3_NeuralNetworks/autoencoder.ipynb:6-13]()

## Conclusion

The autoencoder example in this repository demonstrates a simple yet effective implementation of an autoencoder using TensorFlow. It showcases the basic principles of encoding and decoding data through a neural network, with a practical application to MNIST digit images.

The architecture reduces 784-dimensional input to a 128-dimensional latent space before reconstructing it back to the original dimensions. This simple model serves as a foundation for understanding more complex autoencoder architectures and their applications in dimensionality reduction, feature learning, and generative modeling.

---

# Page: Generative Adversarial Networks

# Generative Adversarial Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/2_BasicModels/kmeans.py](examples/2_BasicModels/kmeans.py)
- [examples/2_BasicModels/random_forest.py](examples/2_BasicModels/random_forest.py)
- [examples/3_NeuralNetworks/convolutional_network_raw.py](examples/3_NeuralNetworks/convolutional_network_raw.py)
- [examples/3_NeuralNetworks/dcgan.py](examples/3_NeuralNetworks/dcgan.py)
- [notebooks/2_BasicModels/random_forest.ipynb](notebooks/2_BasicModels/random_forest.ipynb)

</details>



## Purpose and Scope

This document provides an overview of the Generative Adversarial Network (GAN) implementation in the TensorFlow-Examples repository. It specifically covers the Deep Convolutional GAN (DCGAN) example that demonstrates how to generate synthetic digit images resembling MNIST data. For information about other neural network architectures such as Convolutional Neural Networks or Autoencoders, please see [Convolutional Neural Networks](#4.2) and [Autoencoders](#4.4) respectively.

## Introduction to GANs

Generative Adversarial Networks are a class of deep learning models introduced by Ian Goodfellow in 2014. They consist of two neural networks that compete against each other in a zero-sum game framework: a generator that creates synthetic samples and a discriminator that evaluates them.

**GAN Principle**

```mermaid
graph LR
    A["Random Noise"] --> B["Generator"]
    B --> C["Generated Images"]
    C --> D["Discriminator"]
    E["Real Images"] --> D
    D --> F["Classification: Real or Fake"]
    F -- "Feedback" --> B
```

Sources: [examples/3_NeuralNetworks/dcgan.py:1-16]()

## DCGAN Implementation

The repository implements a Deep Convolutional GAN (DCGAN), which uses convolutional and convolutional-transpose layers in the discriminator and generator networks respectively. DCGANs are particularly effective for image generation tasks.

### Architecture Overview

```mermaid
graph TD
    A["noise_input<br>Noise Vector (200 dim)"] --> B["generator"]
    B --> C["gen_sample<br>Generated Images (28x28x1)"]
    C --> D["discriminator<br>(reuse=True)"]
    E["real_image_input<br>Real MNIST Images"] --> F["discriminator"]
    D --> G["disc_fake<br>Classification Logits"]
    F --> H["disc_real<br>Classification Logits"]
    G -- "Used for<br>Generator Loss" --> I["gen_loss"]
    subgraph "Discriminator Training"
        H -- "concat" --> J["disc_concat"]
        G -- "concat" --> J
        J --> K["disc_loss"]
    end
```

Sources: [examples/3_NeuralNetworks/dcgan.py:77-101]()

### Network Components

#### Generator Network

The generator transforms random noise into synthetic images:

```mermaid
graph LR
    A["Noise Input<br>(batch_size, 200)"] --> B["Dense Layer<br>(6*6*128)"]
    B --> C["tanh<br>Activation"]
    C --> D["Reshape<br>(batch, 6, 6, 128)"]
    D --> E["Conv2D Transpose<br>strides=2, filters=64"]
    E --> F["Conv2D Transpose<br>strides=2, filters=1"]
    F --> G["sigmoid<br>Activation"]
    G --> H["Output Image<br>(batch, 28, 28, 1)"]
```

Sources: [examples/3_NeuralNetworks/dcgan.py:39-56]()

#### Discriminator Network

The discriminator evaluates whether an image is real or generated:

```mermaid
graph LR
    A["Image Input<br>(batch, 28, 28, 1)"] --> B["Conv2D<br>64 filters"]
    B --> C["tanh<br>Activation"]
    C --> D["Average Pooling<br>pool_size=2"]
    D --> E["Conv2D<br>128 filters"]
    E --> F["tanh<br>Activation"]
    F --> G["Average Pooling<br>pool_size=2"]
    G --> H["Flatten"]
    H --> I["Dense<br>1024 units"]
    I --> J["tanh<br>Activation"]
    J --> K["Dense<br>2 units"]
    K --> L["Output<br>(Real/Fake Logits)"]
```

Sources: [examples/3_NeuralNetworks/dcgan.py:60-75]()

## Implementation Details

### Network Parameters

The DCGAN implementation uses the following key parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `num_steps` | 20000 | Total training iterations |
| `batch_size` | 32 | Number of samples per batch |
| `image_dim` | 784 | Size of MNIST images (28×28) |
| `noise_dim` | 200 | Dimension of random noise input |
| `gen_hidden_dim` | 256 | Generator hidden dimensions |
| `disc_hidden_dim` | 256 | Discriminator hidden dimensions |

Sources: [examples/3_NeuralNetworks/dcgan.py:28-36]()

### Generator Implementation

The generator function takes a noise vector and transforms it into a 28×28×1 image using transposed convolutions (also known as deconvolutions):

1. Dense layer expands noise vector to 6×6×128 dimensions
2. Reshape to 4D tensor for convolution operations
3. First transposed convolution upsamples to 14×14×64
4. Second transposed convolution upsamples to 28×28×1
5. Sigmoid activation ensures output values between 0 and 1

Sources: [examples/3_NeuralNetworks/dcgan.py:39-56]()

### Discriminator Implementation

The discriminator function takes an image and outputs a classification (real or fake):

1. First convolutional layer with 64 filters
2. Average pooling to reduce dimensions
3. Second convolutional layer with 128 filters
4. Average pooling to further reduce dimensions
5. Flatten and connect to dense layer with 1024 units
6. Output layer with 2 units (real and fake classes)

Sources: [examples/3_NeuralNetworks/dcgan.py:60-75]()

## Training Process

The GAN training process is adversarial, with the generator and discriminator networks training in tandem:

```mermaid
sequenceDiagram
    participant G as Generator
    participant D as Discriminator
    
    Note over G,D: For each training step
    
    G->>G: Generate batch of fake images from random noise
    Note right of D: Prepare real images from MNIST dataset
    
    D->>D: Train on real images (label=1)
    D->>D: Train on fake images (label=0)
    
    G->>G: Update to fool discriminator
    Note over G: Generator wants discriminator to<br>classify fake images as real
    
    Note over G,D: Track losses for both networks
```

Sources: [examples/3_NeuralNetworks/dcgan.py:122-151]()

### Loss Functions

The implementation uses sparse softmax cross-entropy loss for both networks:

1. **Discriminator Loss**: Measures how well the discriminator can distinguish between real and fake images
2. **Generator Loss**: Measures how well the generator can fool the discriminator

```python
disc_loss = tf.reduce_mean(tf.nn.sparse_softmax_cross_entropy_with_logits(
    logits=disc_concat, labels=disc_target))
gen_loss = tf.reduce_mean(tf.nn.sparse_softmax_cross_entropy_with_logits(
    logits=stacked_gan, labels=gen_target))
```

Sources: [examples/3_NeuralNetworks/dcgan.py:97-101]()

### Optimization

The implementation uses separate optimizers for the generator and discriminator, which only update their respective network variables:

```python
optimizer_gen = tf.train.AdamOptimizer(learning_rate=0.001)
optimizer_disc = tf.train.AdamOptimizer(learning_rate=0.001)

# Generator Network Variables
gen_vars = tf.get_collection(tf.GraphKeys.TRAINABLE_VARIABLES, scope='Generator')
# Discriminator Network Variables
disc_vars = tf.get_collection(tf.GraphKeys.TRAINABLE_VARIABLES, scope='Discriminator')

train_gen = optimizer_gen.minimize(gen_loss, var_list=gen_vars)
train_disc = optimizer_disc.minimize(disc_loss, var_list=disc_vars)
```

Sources: [examples/3_NeuralNetworks/dcgan.py:103-117]()

## Visualization and Results

After training, the implementation generates sample images by:

1. Generating random noise vectors
2. Passing them through the trained generator
3. Reshaping and visualizing the output as images

The code displays a 4×10 grid of generated images using matplotlib:

```python
f, a = plt.subplots(4, 10, figsize=(10, 4))
for i in range(10):
    z = np.random.uniform(-1., 1., size=[4, noise_dim])
    g = sess.run(gen_sample, feed_dict={noise_input: z})
    # Display images
```

Sources: [examples/3_NeuralNetworks/dcgan.py:153-167]()

## Training Challenges and Tips

GANs can be challenging to train due to their adversarial nature. Common issues include:

1. **Mode collapse**: Generator produces limited varieties of samples
2. **Non-convergence**: Oscillating behavior rather than convergence
3. **Discriminator overpowering**: Discriminator becomes too good, providing useless gradients to generator

The implementation addresses some of these issues by:
- Using tanh activation in intermediate layers
- Using appropriate learning rates (0.001)
- Separating variable collections for each network

Sources: [examples/3_NeuralNetworks/dcgan.py:103-117]()

## Conclusion

The DCGAN implementation in the TensorFlow-Examples repository provides a solid foundation for understanding and experimenting with Generative Adversarial Networks. It demonstrates how to build, train, and visualize results from a GAN using the MNIST dataset.

For more advanced neural network architectures, consider exploring other examples in the repository such as [Recurrent Neural Networks](#4.3) or extending this implementation to work with more complex datasets.

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tensorflow_v2/README.md](tensorflow_v2/README.md)
- [tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb](tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb)
- [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb](tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb)
- [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb](tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb)

</details>



## Overview

The Utilities section of the TensorFlow-Examples repository provides essential tools and functionality for model monitoring, saving, analysis, and extension. These utilities complement the model training and evaluation examples by adding capabilities that are critical for real-world machine learning workflows.

This page covers the key utility features demonstrated in the repository:
- TensorBoard visualization for monitoring training progress
- Model saving and restoration for deployment and continued training
- Building custom layers and modules to extend TensorFlow functionality

For data management utilities, see [Data Management](#6), and for hardware optimization utilities, see [Hardware Optimization](#7).

Sources: [README.md:40-43](). [tensorflow_v2/README.md:34-37]()

## Utility Components

The TensorFlow-Examples repository demonstrates three main utility categories that are essential for effective model development.

```mermaid
graph TD
    subgraph "TensorFlow Utility Components"
        A["Monitoring and Visualization"] --> A1["TensorBoard"]
        B["Model Persistence"] --> B1["Save/Restore Models"]
        C["Extensibility"] --> C1["Custom Layers & Modules"]
    end

    A1 -->|"Tracks"| M1["Model Performance"]
    A1 -->|"Visualizes"| M2["Computation Graph"]
    A1 -->|"Inspects"| M3["Model Weights"]

    B1 -->|"Enables"| S1["Model Deployment"]
    B1 -->|"Supports"| S2["Continued Training"]
    B1 -->|"Facilitates"| S3["Model Sharing"]

    C1 -->|"Allows"| E1["Specialized Layers"]
    C1 -->|"Enables"| E2["Custom Operations"]
    C1 -->|"Supports"| E3["Reusable Components"]
```

Sources: [README.md:40-43](). [tensorflow_v2/README.md:34-37]()

## TensorBoard Visualization

TensorBoard is a visualization toolkit that comes with TensorFlow, providing tools to monitor training, visualize model architectures, track metrics, and analyze performance.

### Key TensorBoard Features

```mermaid
graph LR
    subgraph "TensorBoard Components"
        TB["TensorBoard"]
        SCALAR["Scalar Dashboard"]
        GRAPH["Computation Graph"]
        DIST["Distribution Dashboard"]
        HIST["Histogram Dashboard"]
        PROJ["Embedding Projector"]
    end

    TB --- SCALAR
    TB --- GRAPH
    TB --- DIST
    TB --- HIST
    TB --- PROJ

    SCALAR -->|"Visualizes"| M1["Loss & Accuracy"]
    GRAPH -->|"Displays"| M2["Model Architecture"]
    DIST -->|"Shows"| M3["Parameter Distributions"]
    HIST -->|"Tracks"| M4["Weight Changes"]
    PROJ -->|"Visualizes"| M5["Embeddings"]
```

### Using TensorBoard with TensorFlow 2.0

In TensorFlow 2.0, TensorBoard is integrated through the `tf.summary` API and callbacks. The repository demonstrates how to integrate TensorBoard into model training workflows with minimal code modifications.

The general workflow for using TensorBoard involves:

1. Setting up a summary writer with a log directory
2. Using `tf.summary` to log metrics or using the Keras callback
3. Running TensorBoard to visualize the logged data

```mermaid
flowchart TD
    A["1. Create TensorBoard Log Directory"] --> B["2. Create Summary Writer"]
    B --> C["3. Log Metrics During Training"]
    C --> D["4. Run TensorBoard Server"]
    D --> E["5. Visualize & Analyze Results"]
```

Sources: [README.md:43](). [tensorflow_v2/README.md:37]()

## Save and Restore Models

Saving and restoring trained models is essential for deploying models to production, sharing models with others, and continuing training from checkpoints.

### Model Persistence Workflow

```mermaid
flowchart TD
    A["Train Model"] --> B["Save Model"]
    B --> C1["Saved Model Format"]
    B --> C2["HDF5 Format"]
    B --> C3["Checkpoint Format"]
    
    C1 --> D["Load Model"]
    C2 --> D
    C3 --> D
    
    D --> E1["Inference"]
    D --> E2["Transfer Learning"]
    D --> E3["Continue Training"]
```

### Saving and Loading Methods

TensorFlow 2.0 provides several methods for saving models:

| Method | Format | Best For | API |
|--------|--------|----------|-----|
| SavedModel | Directory containing protobuf and variables | Production deployment, TensorFlow Serving | `model.save()`, `tf.saved_model.save()` |
| HDF5 | Single HDF5 file | Keras models, Python-only applications | `model.save('model.h5')` |
| Checkpoints | Multiple files with weights only | Training checkpoints, resuming training | `model.save_weights()` |

The repository demonstrates these various saving and loading approaches with practical examples.

Sources: [README.md:41](). [tensorflow_v2/README.md:35]()

## Custom Layers and Modules

TensorFlow 2.0 allows developers to extend the framework's functionality by creating custom layers and modules. This is particularly useful when built-in layers don't provide the exact functionality needed.

### Custom Layer Implementation

```mermaid
graph TD
    subgraph "Custom Layer Creation Process"
        A["Inherit from tf.keras.layers.Layer"]
        B["Implement __init__()"]
        C["Implement build() method"] 
        D["Implement call() method"]
        E["Optional: get_config() for serialization"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
```

Creating custom layers involves:

1. Subclassing `tf.keras.layers.Layer`
2. Implementing the `__init__` method to define parameters
3. Implementing the `build` method to create trainable weights
4. Implementing the `call` method to define the forward pass computation
5. Optionally implementing `get_config` for serialization

### Integration with Models

Custom layers can be used just like built-in layers in model creation:

```mermaid
flowchart LR
    A["Define Custom Layer"] --> B["Create Model"]
    B --> C["Compile Model"]
    C --> D["Train Model"]
    D --> E["Save Model with Custom Layers"]
```

The repository provides examples of creating and using custom layers, showing how to extend TensorFlow's functionality for specialized use cases.

Sources: [README.md:42](). [tensorflow_v2/README.md:36]()

## Integration with Machine Learning Workflow

The utilities demonstrated in the TensorFlow-Examples repository integrate into the broader machine learning workflow, supporting model development from training through deployment.

```mermaid
graph TD
    subgraph "Machine Learning Workflow"
        A["Data Preparation"] 
        B["Model Development"]
        C["Model Training"] 
        D["Model Evaluation"]
        E["Model Deployment"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    
    subgraph "TensorFlow Utilities"
        U1["Custom Layers"]
        U2["TensorBoard"]
        U3["Save/Restore Models"]
    end
    
    U1 -->|"Enhances"| B
    U2 -->|"Monitors"| C
    U2 -->|"Analyzes"| D
    U3 -->|"Preserves"| C
    U3 -->|"Enables"| E
```

Sources: [README.md:40-43](). [tensorflow_v2/README.md:34-37]()

## Code Implementation Examples

### TensorBoard Integration

TensorBoard integration typically involves setting up summary writers and logging metrics:

1. Create a file writer for TensorBoard
2. Use summary operations to log metrics
3. Visualize the results with TensorBoard

For more complex models, TensorBoard can also visualize the computation graph, weight distributions, and embeddings.

### Model Saving and Loading

The examples in the repository demonstrate several approaches to model saving and loading:

1. Saving and loading entire models
2. Saving and loading model weights only
3. Handling custom objects when loading models

### Custom Layer Example

Custom layers allow extending TensorFlow with specialized functionality:

1. Define a new layer by subclassing `tf.keras.layers.Layer`
2. Implement the required methods (`__init__`, `build`, `call`)
3. Use the custom layer in models just like built-in layers

## Conclusion

The utility functions and tools demonstrated in the TensorFlow-Examples repository provide essential capabilities for effective model development, monitoring, and deployment. TensorBoard enables visualization of training progress and model architecture, saving and loading functions facilitate model deployment and continued training, and custom layers allow extending TensorFlow for specialized use cases.

These utilities are integral to the machine learning workflow, providing the necessary tools to monitor, analyze, and deploy models effectively.

---

# Page: TensorBoard Visualization

# TensorBoard Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/4_Utils/tensorboard_advanced.py](examples/4_Utils/tensorboard_advanced.py)
- [examples/4_Utils/tensorboard_basic.py](examples/4_Utils/tensorboard_basic.py)
- [notebooks/4_Utils/save_restore_model.ipynb](notebooks/4_Utils/save_restore_model.ipynb)
- [notebooks/4_Utils/tensorboard_advanced.ipynb](notebooks/4_Utils/tensorboard_advanced.ipynb)
- [notebooks/4_Utils/tensorboard_basic.ipynb](notebooks/4_Utils/tensorboard_basic.ipynb)
- [resources/img/tf2/tensorboard1.png](resources/img/tf2/tensorboard1.png)
- [resources/img/tf2/tensorboard2.png](resources/img/tf2/tensorboard2.png)
- [resources/img/tf2/tensorboard3.png](resources/img/tf2/tensorboard3.png)
- [resources/img/tf2/tensorboard4.png](resources/img/tf2/tensorboard4.png)
- [tensorflow_v2/notebooks/4_Utils/tensorboard.ipynb](tensorflow_v2/notebooks/4_Utils/tensorboard.ipynb)

</details>



TensorBoard is a visualization toolkit that comes with TensorFlow, allowing developers to track and analyze their machine learning experiments. This document explains how to implement TensorBoard visualizations in TensorFlow models, focusing on the examples provided in the repository. These examples demonstrate both basic and advanced visualization techniques for monitoring model training, inspecting model architecture, and analyzing model performance.

For information about saving and restoring models, see [Save and Restore Models](#5.2).

## Introduction to TensorBoard

TensorBoard helps in visualizing different aspects of machine learning models including:

- Model graph visualization
- Training metrics (loss, accuracy) monitoring
- Parameter (weights, biases) distributions
- Activation patterns
- Gradient flow

Using TensorBoard allows developers to gain deeper insights into their models during both development and training phases, which can help identify and debug issues, optimize performance, and better understand model behavior.

Sources:
- [notebooks/4_Utils/tensorboard_basic.ipynb:9-14]()
- [examples/4_Utils/tensorboard_basic.py:2-7]()
- [examples/4_Utils/tensorboard_advanced.py:2-7]()

## TensorBoard Workflow

Below is a diagram illustrating how TensorBoard integrates into the TensorFlow workflow:

```mermaid
graph LR
    A["TensorFlow Model"] --> B["TensorFlow Operations"]
    B --> C["Summary Operations"]
    C --> D["FileWriter/SummaryWriter"]
    D --> E["Log Files (.event)"]
    E --> F["TensorBoard Server"]
    F --> G["Web UI Visualizations"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style G fill:#f9f9f9,stroke:#333
```

Sources:
- [examples/4_Utils/tensorboard_basic.py:54-59]()
- [examples/4_Utils/tensorboard_basic.py:67-68]()
- [examples/4_Utils/tensorboard_advanced.py:93-104]()

## Basic TensorBoard Implementation

### Setting Up TensorBoard

To use TensorBoard, first define a directory where logs will be stored:

```python
logs_path = '/tmp/tensorflow_logs/example/'
```

This directory will contain event files that TensorBoard reads to generate visualizations.

Sources:
- [notebooks/4_Utils/tensorboard_basic.ipynb:42-47]()
- [examples/4_Utils/tensorboard_basic.py:23]()

### Structuring Your Model for TensorBoard

For effective visualization, it's recommended to organize your model operations into logical groups using `name_scope`:

```mermaid
graph TD
    A["Model"] --> B["Loss"]
    A --> C["SGD"]
    A --> D["Accuracy"]
    
    B --> B1["Cross Entropy"]
    C --> C1["Gradient Descent"]
    D --> D1["Prediction Accuracy"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style B1 fill:#f9f9f9,stroke:#333
    style C1 fill:#f9f9f9,stroke:#333
    style D1 fill:#f9f9f9,stroke:#333
```

Example implementation of structured model operations:

```python
with tf.name_scope('Model'):
    # Model logic here
    
with tf.name_scope('Loss'):
    # Loss calculation here
    
with tf.name_scope('SGD'):
    # Optimization here
    
with tf.name_scope('Accuracy'):
    # Accuracy calculation here
```

Sources:
- [notebooks/4_Utils/tensorboard_basic.ipynb:68-82]()
- [examples/4_Utils/tensorboard_basic.py:36-49]()

### Creating Summary Operations

To visualize specific metrics, you need to create summary operations:

```python
# Create a summary to monitor cost tensor
tf.summary.scalar("loss", cost)
# Create a summary to monitor accuracy tensor
tf.summary.scalar("accuracy", acc)
# Merge all summaries into a single op
merged_summary_op = tf.summary.merge_all()
```

These operations collect data during training which will be written to log files.

Sources:
- [notebooks/4_Utils/tensorboard_basic.ipynb:87-92]()
- [examples/4_Utils/tensorboard_basic.py:54-59]()

### Writing Summaries During Training

During training, you need to run the summary operations and write the results to log files:

```python
# Create summary writer
summary_writer = tf.summary.FileWriter(logs_path, graph=tf.get_default_graph())

# During training loop
for epoch in range(training_epochs):
    for i in range(total_batch):
        # Training operations
        _, c, summary = sess.run([optimizer, cost, merged_summary_op],
                                feed_dict={x: batch_xs, y: batch_ys})
        # Write logs at every iteration
        summary_writer.add_summary(summary, epoch * total_batch + i)
```

This writes both the model graph and the summary values to files that TensorBoard can read.

Sources:
- [notebooks/4_Utils/tensorboard_basic.ipynb:144-159]()
- [examples/4_Utils/tensorboard_basic.py:67-82]()

### Launching TensorBoard

After generating log files, you can launch TensorBoard from the command line:

```
tensorboard --logdir=/tmp/tensorflow_logs
```

Then open `http://localhost:6006/` in your web browser to view the visualizations.

Sources:
- [notebooks/4_Utils/tensorboard_basic.ipynb:172-174]()
- [examples/4_Utils/tensorboard_basic.py:95-97]()

## Advanced TensorBoard Features

### Visualizing Weights and Biases

For deeper insights into model behavior, you can visualize the distributions of weights and biases:

```python
# Create summaries to visualize weights
for var in tf.trainable_variables():
    tf.summary.histogram(var.name, var)
```

Sources:
- [examples/4_Utils/tensorboard_advanced.py:98-99]()

### Visualizing Gradients

Visualizing gradients can help diagnose issues like vanishing or exploding gradients:

```python
# Summarize all gradients
for grad, var in grads:
    tf.summary.histogram(var.name + '/gradient', grad)
```

Sources:
- [examples/4_Utils/tensorboard_advanced.py:100-102]()

### Visualizing Layer Activations

Monitoring activation patterns can help understand how your neural network is learning:

```python
# Create a summary to visualize the first layer ReLU activation
tf.summary.histogram("relu1", layer_1)
# Create another summary to visualize the second layer ReLU activation
tf.summary.histogram("relu2", layer_2)
```

Sources:
- [examples/4_Utils/tensorboard_advanced.py:44]()
- [examples/4_Utils/tensorboard_advanced.py:49]()

## TensorBoard Components

The following diagram illustrates the key components available in TensorBoard:

```mermaid
graph TD
    TB["TensorBoard"] --> S["Scalars"]
    TB --> G["Graphs"]
    TB --> H["Histograms"]
    TB --> D["Distributions"]
    TB --> P["Projector"]
    TB --> T["Text"]
    TB --> PR["Profiler"]
    
    S --> S1["Loss Visualization"]
    S --> S2["Accuracy Visualization"]
    G --> G1["Model Architecture"]
    H --> H1["Weights Distribution"]
    H --> H2["Activations Distribution"]
    D --> D1["Weights Change Over Time"]
    P --> P1["Embeddings Visualization"]
    
    style TB fill:#f9f9f9,stroke:#333
    style S fill:#f9f9f9,stroke:#333
    style G fill:#f9f9f9,stroke:#333
    style H fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style P fill:#f9f9f9,stroke:#333
    style T fill:#f9f9f9,stroke:#333
    style PR fill:#f9f9f9,stroke:#333
    style S1 fill:#f9f9f9,stroke:#333
    style S2 fill:#f9f9f9,stroke:#333
    style G1 fill:#f9f9f9,stroke:#333
    style H1 fill:#f9f9f9,stroke:#333
    style H2 fill:#f9f9f9,stroke:#333
    style D1 fill:#f9f9f9,stroke:#333
    style P1 fill:#f9f9f9,stroke:#333
```

Sources:
- [notebooks/4_Utils/tensorboard_basic.ipynb:181-193]()

## TensorBoard Visualizations in the Examples

The examples in this repository demonstrate different TensorBoard visualizations:

### Loss and Accuracy Visualization

The basic example shows how to track loss and accuracy metrics over time during training:

![Loss and Accuracy Visualization](../../resources/img/tensorboard_basic_1.png)

This visualization helps monitor training progress and identify issues like overfitting or underfitting.

Sources:
- [notebooks/4_Utils/tensorboard_basic.ipynb:181-183]()

### Graph Visualization

The graph visualization shows the computational graph of your model:

![Graph Visualization](../../resources/img/tensorboard_basic_2.png)

This visualization helps understand the model architecture and data flow between operations.

Sources:
- [notebooks/4_Utils/tensorboard_basic.ipynb:189-193]()

## TensorFlow v2 TensorBoard Integration

TensorFlow 2.x integrates TensorBoard slightly differently than TensorFlow 1.x. Below is a comparison of the key differences:

| Feature | TensorFlow 1.x | TensorFlow 2.x |
|---------|---------------|----------------|
| Summary API | `tf.summary.scalar`, `tf.summary.histogram` | `tf.summary.scalar`, `tf.summary.histogram` (similar) |
| Writing Logs | `tf.summary.FileWriter` | `tf.summary.create_file_writer` |
| Graph Tracing | Automatic | Requires `@tf.function` decorator |
| Merging Summaries | `tf.summary.merge_all()` | Not needed, summaries are written directly |
| Eager Execution | Not default | Default, changes how summaries work |

### TensorFlow 2.x TensorBoard Example

The TensorFlow 2.x example demonstrates modern TensorBoard integration:

```mermaid
graph TD
    A["Model Definition"] --> B["@tf.function Decorator"]
    B --> C["Summary Writer Creation"]
    C --> D["Training Loop"]
    D --> E["Writing Summaries"]
    E --> F["TensorBoard Visualization"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
```

Sources:
- [tensorflow_v2/notebooks/4_Utils/tensorboard.ipynb:111-129]()
- [tensorflow_v2/notebooks/4_Utils/tensorboard.ipynb:198-205]()

## Best Practices for TensorBoard

To get the most out of TensorBoard, consider the following best practices:

1. **Organize with name scopes** - Group related operations under meaningful name scopes for clearer graph visualization.
2. **Log at appropriate intervals** - Don't log at every step if you have millions of steps; choose a sensible interval.
3. **Use multiple runs** - Compare different hyperparameters by logging multiple runs to the same directory.
4. **Monitor the right metrics** - Choose metrics that provide meaningful insights for your specific problem.
5. **Log histograms selectively** - Histograms can generate a lot of data; only log what you need to analyze.
6. **Use consistent log directories** - Develop a consistent directory structure for your logs.

Sources:
- [examples/4_Utils/tensorboard_basic.py:36-49]()
- [examples/4_Utils/tensorboard_advanced.py:68-88]()

## Conclusion

TensorBoard is a powerful visualization tool that helps in understanding, debugging, and optimizing TensorFlow models. The examples in this repository demonstrate both basic and advanced usage patterns that you can adapt for your own projects. By visualizing various aspects of model training and structure, TensorBoard provides insights that would be difficult to obtain through other means.

For saving and continuing training with your visualized models, see [Save and Restore Models](#5.2).

---

# Page: Save and Restore Models

# Save and Restore Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/4_Utils/tensorboard_basic.py](examples/4_Utils/tensorboard_basic.py)
- [notebooks/4_Utils/save_restore_model.ipynb](notebooks/4_Utils/save_restore_model.ipynb)
- [notebooks/4_Utils/tensorboard_advanced.ipynb](notebooks/4_Utils/tensorboard_advanced.ipynb)
- [notebooks/4_Utils/tensorboard_basic.ipynb](notebooks/4_Utils/tensorboard_basic.ipynb)

</details>



## Purpose and Scope

This document explains how to save trained TensorFlow models to disk and later restore them for inference or continued training. Saving models is essential for preserving training progress, deploying models to production environments, and sharing pre-trained models with others. For related visualization utilities, see [TensorBoard Visualization](#5.1).

## Overview of Model Persistence in TensorFlow

TensorFlow provides a straightforward mechanism for saving and restoring model parameters through the `tf.train.Saver` class. This allows you to:

1. Save model weights after or during training
2. Restore previously trained models for inference
3. Resume training from a previously saved state
4. Deploy models in production environments

```mermaid
graph TD
    A["Model Training"] --> B["tf.train.Saver"]
    B --> C["Save Checkpoint (.ckpt files)"]
    D["New TensorFlow Session"] --> E["Restore Model"]
    C --> E
    E --> F["Continue Training"]
    E --> G["Model Inference"]
```

Sources: [notebooks/4_Utils/save_restore_model.ipynb:111-113](), [notebooks/4_Utils/save_restore_model.ipynb:165-167]()

## Creating and Using a Saver

### Creating a Saver Object

To save or restore a model, you first need to create a `tf.train.Saver` object after defining your model:

```mermaid
graph LR
    A["Define Model Variables"] --> B["Create tf.train.Saver()"]
    B --> C["Train Model"]
    C --> D["Save Model"]
    B --> E["Restore Model"]
```

In the example, a saver is created after defining the neural network model:

Sources: [notebooks/4_Utils/save_restore_model.ipynb:111-112]()

### Saving a Model

After training your model, you can save all variables using the saver's `save()` method. The method requires the current session and a file path where the model will be saved:

```mermaid
sequenceDiagram
    participant User
    participant Session as "TensorFlow Session"
    participant Saver as "tf.train.Saver"
    participant Disk as "Filesystem"
    
    User->>Session: Run training operations
    User->>Saver: saver.save(sess, path)
    Saver->>Session: Get variable values
    Session->>Saver: Current variable values
    Saver->>Disk: Write checkpoint files
    Disk-->>User: Confirmation (save path)
```

Sources: [notebooks/4_Utils/save_restore_model.ipynb:164-167]()

### Restoring a Model

To restore a model, you need to:
1. Create a new session
2. Initialize variables (typically calling `global_variables_initializer()`)
3. Use the saver's `restore()` method with the session and saved model path

Sources: [notebooks/4_Utils/save_restore_model.ipynb:194-202]()

## Save and Restore Process in Detail

### Checkpoint Files

When you save a model, TensorFlow creates several files:

| File Extension | Description |
|----------------|-------------|
| `.ckpt.meta`   | Graph structure |
| `.ckpt.index`  | Index file mapping variable names to tensor values |
| `.ckpt.data-00000-of-00001` | The actual values of variables |

### Code Walkthrough

The example in the repository demonstrates a complete save and restore workflow:

1. Define model architecture and create variables
2. Create a saver object
3. Train the model for a few epochs
4. Save the model to disk
5. Start a new session
6. Restore the model
7. Continue training from the saved state

#### Model Definition and Training

The example uses a multilayer perceptron for MNIST digit classification:

Sources: [notebooks/4_Utils/save_restore_model.ipynb:51-100]()

#### Saving the Model

After the initial training phase, the model is saved using:

Sources: [notebooks/4_Utils/save_restore_model.ipynb:165-167]()

#### Restoring and Continuing Training

A new session is created, the model is restored, and training continues:

Sources: [notebooks/4_Utils/save_restore_model.ipynb:194-227]()

## Common Patterns and Best Practices

### Save Frequency

For long training processes, it's recommended to save checkpoints periodically rather than just at the end. This helps recover from unexpected interruptions.

```mermaid
graph TD
    A["Start Training"] --> B["Train Batch"]
    B --> C{"Checkpoint Interval?"}
    C -->|"Yes"| D["Save Checkpoint"]
    C -->|"No"| B
    D --> B
    B --> E{"Training Complete?"}
    E -->|"No"| B
    E -->|"Yes"| F["Final Save"]
```

### Versioned Checkpoints

For production systems, maintain multiple checkpoint versions:

```mermaid
flowchart LR
    A["Training Process"] --> B1["model.ckpt-1000"]
    A --> B2["model.ckpt-2000"]
    A --> B3["model.ckpt-3000"]
    B1 & B2 & B3 --> C["Latest Checkpoint File"]
    C --> D["Restoration Process"]
```

### Model Structure Considerations

When restoring a model, the structure must match exactly what was saved. This includes:
- Variable names
- Graph structure
- Operation names

## Complete Example Workflow

The repository contains a complete example in [notebooks/4_Utils/save_restore_model.ipynb]():

1. The notebook creates a multilayer perceptron with two hidden layers
2. It trains the model for 3 epochs and reaches about 90.75% accuracy
3. The model is saved to `/tmp/model.ckpt`
4. A new session is created and the model is restored
5. Training continues for 7 more epochs, improving accuracy to 93.85%

This demonstrates how saving and restoring allows you to:
- Preserve training progress
- Continue training from where you left off
- Potentially improve model performance over time

Sources: [notebooks/4_Utils/save_restore_model.ipynb:135-227]()

## Integration with Other TensorFlow Features

### TensorBoard Integration

While saving models, you can also record summaries for TensorBoard visualization. For more details, see [TensorBoard Visualization](#5.1).

### Dataset API

When restoring models for continued training, you can combine with the Dataset API for efficient data loading and processing. See [TensorFlow Dataset API](#6.1) for more information.

## Conclusion

The save and restore functionality in TensorFlow is essential for practical machine learning workflows. It allows you to preserve your training investments, deploy models to production, and iteratively improve your models over time. The example in this repository provides a clear template for implementing this functionality in your own TensorFlow projects.

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tensorflow_v2/README.md](tensorflow_v2/README.md)
- [tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb](tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb)
- [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb](tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb)
- [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb](tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb)

</details>



## Purpose and Scope

This document covers the data management techniques and patterns used throughout the TensorFlow Examples repository. Efficient data handling is crucial for machine learning workflows as it directly impacts training speed, memory usage, and model performance.

The examples in this section demonstrate how to:
- Load and parse data from various sources (numpy arrays, images, CSV files, etc.)
- Create efficient data pipelines using TensorFlow's Dataset API
- Convert data to and from TFRecords format for optimized storage and retrieval
- Apply image transformation techniques (augmentation) to improve model generalization

For hardware optimization techniques like multi-GPU training that build on these data management concepts, see [Hardware Optimization](#7).

## Data Loading Patterns

TensorFlow Examples demonstrates several approaches to loading data for machine learning tasks, from built-in datasets to custom data loading pipelines.

### Data Loading Diagram

```mermaid
graph TD
    RawData["Raw Data"] --> DataLoader["Data Loading Methods"]
    DataLoader --> BuiltIn["Built-in Datasets"]
    DataLoader --> Custom["Custom Data Sources"]
    BuiltIn --> MNIST["tf.keras.datasets.mnist"]
    BuiltIn --> CIFAR["tf.keras.datasets.cifar10"]
    BuiltIn --> Boston["tf.keras.datasets.boston_housing"]
    Custom --> Files["Files (CSV, images, etc.)"]
    Custom --> APIs["Web APIs/URLs"]
    Custom --> Generated["Synthetic Data"]
    
    MNIST --> DataArrays["NumPy Arrays"]
    CIFAR --> DataArrays
    Boston --> DataArrays
    Files --> DataArrays
    APIs --> DataArrays
    Generated --> DataArrays
    
    DataArrays --> TFDataset["tf.data.Dataset"]
```

### Built-in Datasets

The repository frequently uses built-in datasets for examples:

```python
# Load CIFAR-10 dataset
from tensorflow.keras.datasets import cifar10
(x_train, y_train), (x_test, y_test) = cifar10.load_data()

# Load Boston Housing dataset
from tensorflow.keras.datasets import boston_housing
(x_train, y_train), (x_test, y_test) = boston_housing.load_data()
```

### External Data Sources

For datasets not included in TensorFlow, the examples demonstrate downloading and processing:

```python
# Download dataset from URL
url = 'http://mattmahoney.net/dc/text8.zip'
data_path = 'text8.zip'
if not os.path.exists(data_path):
    filename, _ = urllib.urlretrieve(url, data_path)
    
# Extract and process
with zipfile.ZipFile(data_path) as f:
    text_words = f.read(f.namelist()[0]).lower().split()
```

Sources: [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb:67-76]()

## Data Preprocessing

Before feeding data into models, preprocessing steps ensure data is in the right format and scale.

### Common Preprocessing Techniques

```mermaid
graph TD
    RawData["Raw Data"] --> TypeConversion["Type Conversion"]
    TypeConversion --> Normalization["Normalization"]
    Normalization --> Reshaping["Reshaping"]
    Reshaping --> FeatureEngineering["Feature Engineering"]
    
    TypeConversion --> Float32["np.array(data, np.float32)"]
    Normalization --> Range01["x_train / 255.0"]
    Reshaping --> FlattenReshape["np.reshape(y_train, (-1))"]
    FeatureEngineering --> CustomFn["Custom transformation functions"]
```

The examples demonstrate essential preprocessing steps:

1. **Type Conversion**:
   ```python
   # Convert to float32
   x_train = np.array(x_train, np.float32)
   ```

2. **Normalization**:
   ```python
   # Normalize image pixel values from [0,255] to [0,1]
   x_train = x_train / 255.
   ```

3. **Reshaping**:
   ```python
   # Flatten label arrays
   y_train = np.reshape(y_train, (-1))
   ```

4. **Custom Transformations**:
   ```python
   # Convert regression to binary classification 
   def to_binary_class(y):
       for i, label in enumerate(y):
           if label >= 23.0:
               y[i] = 1
           else:
               y[i] = 0
       return y
   ```

Sources: [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:84-88](), [tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb:82-92]()

## TensorFlow Dataset API

The `tf.data` API is a powerful tool for building efficient, scalable data pipelines. It allows for optimized loading, transformation, and batching of data.

### Dataset Pipeline Components

```mermaid
graph LR
    InputData["Input Data"] --> CreateDS["Create Dataset"]
    CreateDS --> Transform["Transform"]
    Transform --> Optimize["Optimize"]
    Optimize --> Iterate["Iterate"]
    
    CreateDS --> FromTensors["from_tensor_slices()"]
    CreateDS --> FromGenerator["from_generator()"]
    CreateDS --> FromTFRecord["TFRecordDataset()"]
    
    Transform --> Map["map()"]
    Transform --> Filter["filter()"]
    
    Optimize --> Shuffle["shuffle()"]
    Optimize --> Batch["batch()"]
    Optimize --> Cache["cache()"]
    Optimize --> Prefetch["prefetch()"]
    
    Iterate --> ForLoop["for x, y in dataset:"]
    Iterate --> Take["dataset.take()"]
```

### Creating a Dataset

The examples demonstrate creating datasets from in-memory tensors:

```python
# Create dataset from NumPy arrays
train_data = tf.data.Dataset.from_tensor_slices((x_train, y_train))
```

### Dataset Transformations

Datasets can be transformed through a chain of operations:

```python
# Apply a sequence of transformations
train_data = train_data.repeat()                  # Repeat dataset indefinitely
                       .shuffle(batch_size * 10)  # Shuffle with buffer
                       .batch(batch_size)         # Create batches
                       .prefetch(num_gpus)        # Prefetch for performance
```

The `prefetch` operation is particularly important as it prepares data in the background while the model is training, preventing data loading bottlenecks.

Sources: [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:97-99]()

## TFRecords

TFRecords is TensorFlow's optimized binary data format, designed for efficient storage and loading of complex datasets.

### TFRecord Workflow

```mermaid
graph LR
    Data["Original Data"] --> Serialize["Serialize to TFRecord"]
    Serialize --> Store["TFRecord Files"]
    Store --> Load["Load TFRecord Dataset"] 
    Load --> Parse["Parse Examples"]
    Parse --> Use["Use in Model"]
    
    Serialize --> Example["tf.train.Example"]
    Serialize --> Feature["tf.train.Feature"]
    Serialize --> Writer["tf.io.TFRecordWriter"]
    
    Load --> TFRecordDS["tf.data.TFRecordDataset"]
    Parse --> ParseFn["parse_function"]
    Parse --> MapParse["dataset.map(parse_function)"]
```

### Benefits of TFRecords

1. **Storage Efficiency**: Binary format is more compact than text-based formats
2. **I/O Efficiency**: Faster reading due to sequential access patterns
3. **Preprocessing**: Apply preprocessing once and store results
4. **Complex Data**: Can store varied data types (images, text, numerical) in one file

### Creating TFRecords

The process involves:
1. Converting data to protocol buffer format using `tf.train.Example`
2. Serializing examples and writing to a TFRecord file

### Reading TFRecords

Reading involves:
1. Creating a dataset from the TFRecord files
2. Defining a parsing function to extract features
3. Using `dataset.map()` to apply the parsing function

## Image Augmentation

Image augmentation is a technique to artificially expand the training dataset by applying transformations to existing images.

### Image Augmentation Pipeline

```mermaid
graph TD
    OrigImage["Original Image"] --> AugPipeline["Augmentation Pipeline"]
    AugPipeline --> Rotation["tf.image.rot90"]
    AugPipeline --> Flip["tf.image.random_flip_left_right"]
    AugPipeline --> Crop["tf.image.random_crop"]
    AugPipeline --> Color["Color Adjustments"]
    
    Color --> Brightness["tf.image.random_brightness"]
    Color --> Contrast["tf.image.random_contrast"]
    Color --> Hue["tf.image.random_hue"]
    Color --> Saturation["tf.image.random_saturation"]
    
    Rotation --> AugImages["Augmented Images"]
    Flip --> AugImages
    Crop --> AugImages
    Brightness --> AugImages
    Contrast --> AugImages
    Hue --> AugImages
    Saturation --> AugImages
    
    AugImages --> Training["Model Training"]
```

### Common Augmentation Techniques

1. **Geometric Transformations**:
   - Rotations, flips, crops, translations

2. **Color Modifications**:
   - Brightness, contrast, saturation, hue adjustments

3. **Noise Addition**:
   - Random noise to enhance robustness

4. **Mixing Images**:
   - Techniques like mixup that blend multiple images

### Benefits of Augmentation

- Reduces overfitting
- Improves model generalization
- Makes models robust to variations in real-world data

## Advanced Data Pipeline Optimization

Beyond basic dataset operations, TensorFlow provides several ways to optimize data pipelines for performance.

### Data Pipeline Optimization Techniques

```mermaid
graph TD
    Pipeline["Data Pipeline"] --> Parallelism["Parallelism"]
    Pipeline --> Caching["Caching"]
    Pipeline --> Prefetching["Prefetching"]
    Pipeline --> Vectorization["Vectorized Operations"]
    
    Parallelism --> InterOP["inter_op_parallelism_threads"]
    Parallelism --> IntraOP["intra_op_parallelism_threads"]
    Parallelism --> MapParallel["map(num_parallel_calls=tf.data.AUTOTUNE)"]
    
    Caching --> MemCache["dataset.cache()"]
    Caching --> DiskCache["dataset.cache(filename)"]
    
    Prefetching --> AutoTune["dataset.prefetch(tf.data.AUTOTUNE)"]
    Prefetching --> GPUUtil["Ensures GPU utilization"]
    
    Vectorization --> BatchMap["Batch before map for vectorization"]
    Vectorization --> VectorizedFns["Use vectorized NumPy/TF operations"]
```

### Key Optimization Strategies

1. **Parallelization**: Use multiple CPU cores for data processing
   ```python
   dataset = dataset.map(parse_fn, num_parallel_calls=tf.data.AUTOTUNE)
   ```

2. **Caching**: Cache processed data in memory or on disk
   ```python
   dataset = dataset.cache()  # Cache in memory
   ```

3. **Prefetching**: Prepare data ahead of time to prevent pipeline stalls
   ```python
   dataset = dataset.prefetch(tf.data.AUTOTUNE)  # Let TF determine optimal buffer size
   ```

4. **Batching Strategies**: Batch data efficiently for vectorization
   ```python
   # Process data in large batches for transformation efficiency
   dataset = dataset.batch(batch_size).map(transform_fn).prefetch(buffer_size)
   ```

In the multi-GPU training example, prefetching is used to ensure data is ready for each GPU:
```python
train_data = train_data.repeat().shuffle(batch_size * 10).batch(batch_size).prefetch(num_gpus)
```

Sources: [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:98-99]()

## Summary

Efficient data management is a cornerstone of successful machine learning implementations. The TensorFlow-Examples repository demonstrates best practices for:

- Loading data from various sources
- Preprocessing data appropriately for different model types
- Using the tf.data API to build efficient data pipelines
- Converting and using TFRecords for optimized data storage
- Applying image augmentation to improve model performance

By following these patterns, you can develop data pipelines that scale with dataset size and make effective use of available hardware resources.

Sources: [README.md:45-48](), [tensorflow_v2/README.md:39-42]()

---

# Page: TensorFlow Dataset API

# TensorFlow Dataset API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/5_DataManagement/tensorflow_dataset_api.py](examples/5_DataManagement/tensorflow_dataset_api.py)
- [notebooks/5_DataManagement/tensorflow_dataset_api.ipynb](notebooks/5_DataManagement/tensorflow_dataset_api.ipynb)

</details>



This document explains how to use the TensorFlow Dataset API for efficient data loading and preprocessing in machine learning workflows. The Dataset API implements an optimized data pipeline with queues that make data processing and training faster, especially on GPU.

For information about storing data in TFRecord format, see [TFRecords](#6.2).

## 1. Introduction to the Dataset API

The TensorFlow Dataset API (`tf.data`) provides a way to build complex and efficient input pipelines for TensorFlow models. It addresses several key challenges in data handling:

- Building efficient data pipelines to feed models during training
- Optimizing memory usage and accelerating training
- Standardizing data transformation operations
- Simplifying common data loading patterns

Key benefits include:
- Efficiency: Optimized performance, especially on GPU
- Flexibility: Support for various data sources and formats
- Scalability: Designed to handle large datasets with streaming
- Ease of use: Simplified data handling compared to older approaches

Sources: [examples/5_DataManagement/tensorflow_dataset_api.py:1-9]()

## 2. Dataset API Architecture

```mermaid
graph TD
    subgraph "Dataset Creation"
        A["tf.data.Dataset.from_tensor_slices()"] --> B["Dataset Object"]
        C["from_generator()"] --> B
        D["from_tensors()"] --> B
        E["TFRecord sources"] --> B
    end
    
    subgraph "Dataset Transformations"
        B --> F["repeat()"]
        F --> G["batch()"]
        G --> H["prefetch()"]
        H --> I["shuffle()"]
        I --> J["map()"]
    end
    
    subgraph "Iterator Creation & Use"
        J --> K["make_initializable_iterator()"]
        K --> L["iterator.initializer"]
        L --> M["iterator.get_next()"]
        M --> N["TensorFlow Graph"]
    end
```

Sources: [examples/5_DataManagement/tensorflow_dataset_api.py:32-47]()

## 3. Creating Datasets

The Dataset API supports creating datasets from various sources. The example demonstrates creating a dataset from in-memory tensors:

```mermaid
graph LR
    A["Input Data\n(NumPy Arrays)"] --> B["tf.data.Dataset.from_tensor_slices()"]
    B --> C["Dataset Object"]
    
    subgraph "Input Format"
        A1["mnist.train.images\n(Input features)"]
        A2["mnist.train.labels\n(Target values)"]
    end
    
    A1 --> A
    A2 --> A
```

### 3.1 Creating a Dataset from Tensors

The example creates a dataset from the MNIST training data (images and labels) using `from_tensor_slices()`:

```
dataset = tf.data.Dataset.from_tensor_slices(
    (mnist.train.images, mnist.train.labels))
```

This method creates a dataset whose elements are slices of the given tensors. The dataset contains elements that are tuples with the corresponding slices from each tensor.

Sources: [examples/5_DataManagement/tensorflow_dataset_api.py:32-33](), [notebooks/5_DataManagement/tensorflow_dataset_api.ipynb:63-64]()

### 3.2 Other Dataset Creation Methods

While not demonstrated in the example, the Dataset API supports other creation methods:

| Method | Description |
|--------|-------------|
| `from_tensors()` | Creates a dataset with a single element from tensors |
| `from_generator()` | Creates a dataset from a Python generator |
| `TextLineDataset()` | Creates a dataset from text files |
| `TFRecordDataset()` | Creates a dataset from TFRecord files |
| `list_files()` | Creates a dataset of filenames |

## 4. Dataset Transformations

The Dataset API provides methods to transform datasets for more efficient processing. These transformations create new dataset objects:

```mermaid
graph LR
    A["Original Dataset"] --> B["dataset.repeat()"]
    B["Repeated Dataset"] --> C["dataset.batch()"]
    C["Batched Dataset"] --> D["dataset.prefetch()"]
    D["Prefetched Dataset"] --> E["Final Pipeline"]
```

### 4.1 Common Transformations

The example demonstrates these key transformations:

| Transformation | Purpose | Example Usage |
|----------------|---------|--------------|
| `repeat()` | Repeats the dataset elements | `dataset = dataset.repeat()` |
| `batch(batch_size)` | Combines elements into batches | `dataset = dataset.batch(batch_size)` |
| `prefetch(buffer_size)` | Prefetches data for faster consumption | `dataset = dataset.prefetch(batch_size)` |

Sources: [examples/5_DataManagement/tensorflow_dataset_api.py:34-39](), [notebooks/5_DataManagement/tensorflow_dataset_api.ipynb:65-70]()

### 4.2 Explanation of Transformations

1. **repeat()**: Repeats dataset elements indefinitely (or a specified number of times). This is useful for training over multiple epochs. When called without arguments, it repeats indefinitely.

2. **batch(batch_size)**: Combines consecutive elements into batches of the specified size. This is essential for mini-batch training.

3. **prefetch(buffer_size)**: Prefetches a number of elements from the dataset and keeps them in a buffer. This allows the CPU to prepare the next batch while the GPU is processing the current one, reducing training time.

## 5. Working with Iterators

Iterators are used to access elements from a dataset. The example demonstrates using an initializable iterator:

```mermaid
graph TD
    A["dataset.make_initializable_iterator()"] --> B["iterator"]
    B --> C["sess.run(iterator.initializer)"]
    B --> D["X, Y = iterator.get_next()"]
    D --> E["Use X, Y in model definition"]
    E --> F["sess.run([train_op])"]
```

### 5.1 Creating and Using an Iterator

The example shows how to:

1. Create an initializable iterator: 
   ```
   iterator = dataset.make_initializable_iterator()
   ```

2. Initialize the iterator in a session:
   ```
   sess.run(iterator.initializer)
   ```

3. Get the next element:
   ```
   X, Y = iterator.get_next()
   ```

4. Use these tensors in the model definition and training loop

Sources: [examples/5_DataManagement/tensorflow_dataset_api.py:42-47](), [notebooks/5_DataManagement/tensorflow_dataset_api.ipynb:73-78]()

### 5.2 Iterator Types

While the example uses an initializable iterator, the Dataset API supports several types:

| Iterator Type | Description |
|---------------|-------------|
| One-shot | Simplest iterator, no explicit initialization required |
| Initializable | Needs explicit initialization, allows parameterization |
| Reinitializable | Can be initialized from different datasets |
| Feedable | Can switch between different iterators |

## 6. Integration with Training Pipeline

The example demonstrates how to integrate the Dataset API with a CNN model for MNIST classification:

```mermaid
graph TD
    A["Dataset Creation"] --> B["Iterator Creation"]
    B --> C["X, Y = iterator.get_next()"]
    C --> D["Model Definition\nconv_net()"]
    D --> E["Loss & Optimizer"]
    E --> F["Training Loop"]
    
    subgraph "Training Loop"
        F1["sess.run(train_op)"] --> F2["Calculate Loss & Accuracy"]
        F2 --> F3["Next Iteration"]
    end
    
    F --> F1
```

Key integration points:

1. The tensors `X` and `Y` from `iterator.get_next()` are used directly in the model definition
2. The training loop calls `sess.run(train_op)` which implicitly pulls data from the dataset
3. Each call to `sess.run()` consumes a new batch of data from the iterator

Sources: [examples/5_DataManagement/tensorflow_dataset_api.py:95-130](), [notebooks/5_DataManagement/tensorflow_dataset_api.ipynb:134-197]()

## 7. Best Practices

### 7.1 Performance Optimization

- **Prefetching**: Always use `prefetch()` to overlap data preprocessing and model execution
- **Batching**: Use `batch()` with an appropriate batch size for your hardware
- **Caching**: For small datasets, use `cache()` after preprocessing to avoid redundant computation
- **Parallel Processing**: Use `map(f, num_parallel_calls=...)` for parallel data transformation

### 7.2 Common Patterns

```mermaid
graph LR
    A["Raw Data"] --> B["Create Dataset"]
    B --> C["Transform\n(map, filter, etc.)"]
    C --> D["Performance Optimizations\n(cache, batch, prefetch)"]
    D --> E["Create Iterator"]
    E --> F["Training Loop"]
```

A typical data pipeline pattern follows these steps:
1. Create a dataset from your data source
2. Apply transformations to preprocess data
3. Apply performance optimizations
4. Create an iterator
5. Integrate with your training loop

## 8. Summary

The TensorFlow Dataset API provides an efficient and flexible way to build input pipelines for TensorFlow models. Key components include:

1. **Dataset Creation**: Multiple ways to create datasets from different sources
2. **Transformations**: Methods to transform, batch, and optimize datasets
3. **Iterators**: Ways to access dataset elements efficiently
4. **Integration**: Seamless integration with TensorFlow training loops

This API significantly improves data loading performance and simplifies the code required for data preprocessing and batching, making it an essential tool for efficient TensorFlow model training.

---

# Page: TFRecords

# TFRecords

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/5_DataManagement/image_transformation.ipynb](notebooks/5_DataManagement/image_transformation.ipynb)
- [notebooks/5_DataManagement/tfrecords.ipynb](notebooks/5_DataManagement/tfrecords.ipynb)

</details>



## Purpose and Scope

This document explains TFRecords, TensorFlow's binary data storage format designed for efficient data storage and retrieval. TFRecords provide a standardized way to convert and store various data types (like images, text, or numerical features) in a format optimized for TensorFlow pipelines. For information about the broader Dataset API for data loading, see [TensorFlow Dataset API](#6.1).

## What are TFRecords?

TFRecords are TensorFlow's native file format for storing sequences of binary records. They are particularly useful for:

- Storing data with mixed types (images, text, numerical features)
- Improving I/O efficiency during training
- Creating single-file datasets for easier distribution
- Optimizing data loading performance

TFRecords combine serialization with TensorFlow's efficient I/O operations to provide a streamlined data format for machine learning workflows.

```mermaid
graph TD
    subgraph "TFRecords Overview"
        A["Raw Data"] --> B["TFExample Format"]
        B --> C["Serialization"]
        C --> D["TFRecord File"]
        D --> E["TensorFlow Dataset"]
        E --> F["Model Training"]
    end
```

Sources: [notebooks/5_DataManagement/tfrecords.ipynb:6-14]()

## TFRecord Format Structure

TFRecords use Protocol Buffers (protobuf) for efficient binary serialization. The basic structure consists of:

```mermaid
graph TD
    subgraph "TFRecord File Structure"
        tf["TFRecord File"] --> record1["Record 1"]
        tf --> record2["Record 2"]
        tf --> recordn["Record N"]
        
        subgraph "Record Structure"
            record1 --> example1["TF Example"]
            example1 --> features1["Features Dictionary"]
            features1 --> f1["Feature 1: int64_list/float_list/bytes_list"]
            features1 --> f2["Feature 2: int64_list/float_list/bytes_list"]
            features1 --> fn["Feature N: int64_list/float_list/bytes_list"]
        end
    end
```

Each TFRecord file contains a sequence of serialized `tf.train.Example` protocol buffer messages. Each Example contains a Features dictionary mapping feature names to their values.

Sources: [notebooks/5_DataManagement/tfrecords.ipynb:91-118]()

## Converting Data to TFRecords

### Feature Creation

TensorFlow supports three primary data types in TFRecords:

| Data Type | TensorFlow Feature | Python Data Types |
|-----------|-------------------|-------------------|
| Integer | `tf.train.Int64List` | int, bool |
| Float | `tf.train.FloatList` | float |
| String/Bytes | `tf.train.BytesList` | str, bytes, encoded images |

The example code demonstrates helper functions to convert each data type to appropriate TF features:

Sources: [notebooks/5_DataManagement/tfrecords.ipynb:91-101]()

### Creating TF Examples

A `tf.train.Example` is a protocol buffer message that contains a Features map, where each feature is encoded as one of the three supported types.

The repository demonstrates creating a custom function to convert structured data (from the Titanic dataset) into TF Examples:

Sources: [notebooks/5_DataManagement/tfrecords.ipynb:104-118]()

### Writing TFRecords

The process to write TFRecords involves:
1. Opening/creating a TFRecord file using `tf.io.TFRecordWriter`
2. Converting each data point to a TF Example
3. Serializing the Example with `SerializeToString()`
4. Writing the serialized string to the TFRecord file

```mermaid
graph LR
    subgraph "TFRecord Creation Process"
        A["Raw Data (CSV)"] --> B["Parse Data"]
        B --> C["Convert to TF Example"]
        C --> D["Serialize Example"]
        D --> E["Write to TFRecord File"]
    end
```

Sources: [notebooks/5_DataManagement/tfrecords.ipynb:127-142]()

## Reading TFRecords

### Defining Feature Specifications

Before reading TFRecords, you need to define a feature specification that tells TensorFlow how to parse each feature. This must match the structure used when creating the TFRecords:

Sources: [notebooks/5_DataManagement/tfrecords.ipynb:158-169]()

### Building a Data Pipeline

The TensorFlow Dataset API provides efficient ways to read and process TFRecords:

```mermaid
graph TD
    subgraph "TFRecord Reading Pipeline"
        A["TFRecord Files"] --> B["tf.data.TFRecordDataset"]
        B --> C["Parse Records"]
        C --> D["Data Transformations"]
        D1["Repeat"] --> D
        D2["Shuffle"] --> D
        D3["Batch"] --> D
        D4["Prefetch"] --> D
        D --> E["Iterator"]
        E --> F["Model Training"]
    end
```

The pipeline typically includes these steps:
1. Create a `TFRecordDataset` from one or more TFRecord files
2. Apply a parsing function to each record using `.map()`
3. Apply data transformations (shuffle, batch, etc.)
4. Create an iterator to retrieve batches

Sources: [notebooks/5_DataManagement/tfrecords.ipynb:178-206]()

## Complete Example: Titanic Dataset

The example in the repository demonstrates the full TFRecords workflow using the Titanic dataset.

### Dataset Overview

The Titanic dataset contains passenger information and survival outcomes from the Titanic disaster:

| Feature | Description | Type |
|---------|-------------|------|
| survived | Survival (0=No, 1=Yes) | Integer |
| pclass | Passenger Class (1=1st, 2=2nd, 3=3rd) | Integer |
| name | Passenger Name | String |
| sex | Gender | String |
| age | Age | Float |
| sibsp | Number of Siblings/Spouses Aboard | Integer |
| parch | Number of Parents/Children Aboard | Integer |
| ticket | Ticket Number | String |
| fare | Passenger Fare | Float |

Sources: [notebooks/5_DataManagement/tfrecords.ipynb:21-50]()

### Workflow Implementation

The complete workflow involves:

1. Reading the CSV dataset
2. Converting each row to a TF Example
3. Writing serialized Examples to a TFRecord file
4. Reading the TFRecord file
5. Parsing records according to feature specifications
6. Building a data pipeline with transformations
7. Creating an iterator to access batches of data

```mermaid
graph TD
    subgraph "Titanic Dataset TFRecord Workflow"
        A["Titanic CSV"] --> B["Read CSV"]
        B --> C["For Each Row"]
        C --> D["Convert to TF Example"]
        D --> E["Write to TFRecord"]
        E --> F["TFRecord File"]
        F --> G["TFRecordDataset"]
        G --> H["Parse Records"]
        H --> I["Dataset Transformations"]
        I1["Repeat"] --> I
        I2["Shuffle"] --> I
        I3["Batch"] --> I
        I4["Prefetch"] --> I
        I --> J["Iterator"]
        J --> K["Data for Training"]
    end
```

Sources: [notebooks/5_DataManagement/tfrecords.ipynb:72-237]()

## Best Practices

When working with TFRecords:

1. **Consistent Feature Specifications**: Ensure the feature specification used when reading matches the format used when writing
2. **Use Appropriate Feature Types**: Int64List for integers, FloatList for floating-point values, BytesList for strings/binary data
3. **Optimize for Performance**:
   - Consider sharding large datasets into multiple TFRecord files
   - Use prefetching, batching, and shuffling for efficient training
   - Adjust buffer sizes based on available memory
4. **Compress When Appropriate**: Use TFRecord compression for large datasets, especially with redundant information

## Conclusion

TFRecords provide an efficient, standardized format for storing and retrieving data in TensorFlow. By serializing data into a binary format, TFRecords optimize I/O operations and create a streamlined data pipeline for training machine learning models. The example demonstrated with the Titanic dataset illustrates the complete workflow from raw data to a functional TensorFlow training pipeline.

---

# Page: Hardware Optimization

# Hardware Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tensorflow_v2/README.md](tensorflow_v2/README.md)
- [tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb](tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb)
- [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb](tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb)
- [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb](tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb)

</details>



## Introduction

This page covers techniques for optimizing TensorFlow performance on different hardware configurations. Understanding hardware optimization is crucial for efficiently training large-scale machine learning models, particularly when working with computationally intensive tasks such as deep neural networks.

The focus is on multi-GPU training techniques implemented in the TensorFlow-Examples repository, but also covers selective operation placement between CPU and GPU for optimal performance.

For information about specific multi-GPU implementations, see [Multi-GPU Training](#7.1).

Sources: [README.md:50-51](), [tensorflow_v2/README.md:44-45]()

## Hardware Considerations in TensorFlow

TensorFlow offers flexibility in how computations are distributed across available hardware. Understanding the capabilities and constraints of different hardware components is essential for optimal performance.

### Device Placement in TensorFlow

TensorFlow allows explicit placement of operations on specific devices using the `tf.device` context manager. This enables fine-grained control over which parts of the computation run on which hardware.

```mermaid
graph TD
    subgraph "TensorFlow Device Placement"
        A["User Code"] --> B["tf.device('/cpu:0')"]
        A --> C["tf.device('/gpu:0')"]
        A --> D["tf.device('/gpu:1')"]
        
        B --> E["CPU Operations"]
        C --> F["GPU 0 Operations"]
        D --> G["GPU 1 Operations"]
        
        E --> H["Variable Aggregation"]
        F --> H
        G --> H
        
        H --> I["Model Update"]
    end
```

Some operations are more efficiently executed on CPUs, while others benefit from GPU acceleration. TensorFlow also provides automatic placement of operations, but manual control often yields better performance for advanced applications.

Sources: [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:174-177](), [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:183-186](), [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:247-265]()

## Multi-GPU Training

### Data Parallelism Approach

The repository demonstrates data parallelism as the primary method for distributing training across multiple GPUs. In this approach:

1. Each GPU maintains a complete copy of the model
2. The input data is split into batches and distributed across GPUs
3. Each GPU computes gradients independently on its batch
4. Gradients from all GPUs are aggregated and averaged
5. Model weights are updated with the averaged gradients
6. The updated weights are distributed back to all GPUs

```mermaid
graph TD
    subgraph "Multi-GPU Training Pipeline"
        A["Input Data Batch"] --> B["Split Data"]
        
        B --> C["GPU 0 Batch"]
        B --> D["GPU 1 Batch"]
        B --> E["GPU N Batch"]
        
        C --> F["GPU 0 Forward Pass"]
        D --> G["GPU 1 Forward Pass"]
        E --> H["GPU N Forward Pass"]
        
        F --> I["GPU 0 Gradient Computation"]
        G --> J["GPU 1 Gradient Computation"]
        H --> K["GPU N Gradient Computation"]
        
        I --> L["Gradient Aggregation (CPU)"]
        J --> L
        K --> L
        
        L --> M["Model Weight Update"]
        
        M --> N["Distribute Updated Weights"]
        
        N --> F
        N --> G
        N --> H
    end
```

This approach allows processing much larger batches of data in parallel, significantly reducing training time.

Sources: [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:19-25](), [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:240-265]()

### Implementation in TensorFlow Examples

The TensorFlow-Examples repository provides a clear implementation of multi-GPU training with a convolutional neural network on the CIFAR-10 dataset. Key components include:

```mermaid
graph TD
    subgraph "TensorFlow Multi-GPU Implementation Components"
        A["ConvNet Model"] --> B["Gradient Computation"]
        B --> C["average_gradients Function"]
        
        D["Optimizer"] --> E["Weight Update"]
        
        C --> E
        
        F["run_optimization Function"] --> G["Data Splitting"]
        G --> H["Per-GPU Forward Pass"]
        H --> I["Per-GPU Gradient Computation"]
        I --> C
        
        E --> J["Training Loop"]
    end
```

1. **Data Pipeline**: Data is prepared using `tf.data.Dataset` with proper batching and prefetching for multiple GPUs.
2. **Model Definition**: A ConvNet class defines the network architecture.
3. **Loss and Optimization**: Cross-entropy loss and Adam optimizer are used.
4. **Gradient Computation**: The `backprop` function computes gradients for each GPU.
5. **Gradient Aggregation**: The `average_gradients` function combines gradients from all GPUs.
6. **Optimization Process**: The `run_optimization` function coordinates the entire process.

Sources: [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:97-164](), [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:172-218](), [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:240-265]()

### Code Analysis: Multi-GPU Training

The key function that orchestrates multi-GPU training is `run_optimization`:

1. It splits the input batch across available GPUs
2. Computes gradients on each GPU using `backprop`
3. Aggregates gradients with `average_gradients`
4. Updates the model with the optimizer

The CPU is used as the coordinator to aggregate results and update variables, while GPUs perform the computationally intensive forward and backward passes.

| Function | Purpose |
|----------|---------|
| `backprop` | Compute gradients for a single GPU |
| `average_gradients` | Aggregate gradients from all GPUs |
| `run_optimization` | Coordinate the training across multiple GPUs |

Sources: [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:240-265]()

## Selective Operation Placement

### CPU vs. GPU Considerations

Not all operations benefit equally from GPU acceleration. Some operations are more efficiently executed on the CPU:

```mermaid
graph TD
    subgraph "Operation Placement Strategy"
        A["TensorFlow Operations"]
        
        A --> B["GPU-Efficient Operations"]
        A --> C["CPU-Efficient Operations"]
        
        B --> D["Matrix Multiplications"]
        B --> E["Convolutions"]
        B --> F["Large Tensor Operations"]
        
        C --> G["Embedding Lookups"]
        C --> H["Variable Initialization"]
        C --> I["Random Operations"]
        C --> J["Small Tensor Operations"]
        
        D --> K["Place on GPU"]
        E --> K
        F --> K
        
        G --> L["Place on CPU"]
        H --> L
        I --> L
        J --> L
    end
```

The Word2Vec example in the repository demonstrates selective placement of operations:
- Embedding variable is placed on CPU
- Lookup operations are placed on CPU
- NCE loss computation is placed on CPU

Sources: [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb:174-214]()

### Hardware Constraints for Specific Algorithms

Some algorithms have specific hardware constraints. For example, the Gradient Boosted Decision Trees implementation in the repository explicitly disables GPUs:

```python
# Ignore all GPUs (current TF GBDT does not support GPU).
import os
os.environ["CUDA_VISIBLE_DEVICES"] = ""
```

This is because the current implementation of GBDT in TensorFlow does not support GPU acceleration, making it a CPU-only algorithm.

Sources: [tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb:39-42]()

## Best Practices for Hardware Optimization

### Memory Management

Proper memory management is crucial when working with GPUs:

1. **Batch Size Adjustment**: Scale batch size according to available GPU memory and number of GPUs.
2. **Prefetching**: Use `dataset.prefetch()` to ensure efficient data pipeline.
3. **Gradient Accumulation**: For very large models, consider gradient accumulation techniques.

| Strategy | Implementation |
|----------|---------------|
| Scale batch size with GPUs | `batch_size = base_batch_size * num_gpus` |
| Prefetch data | `dataset.prefetch(num_gpus)` |
| Memory monitoring | TensorBoard memory profiling |

Sources: [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:61-66](), [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:98-99]()

### Performance Measurement

The multi-GPU example demonstrates measuring training speed in examples per second:

```python
dt = time.time() - ts
speed = batch_size * display_step / dt
```

This allows quantifying the performance benefits of multi-GPU training compared to single-GPU training.

Sources: [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:340-342]()

## Conclusion

Hardware optimization in TensorFlow requires understanding both the capabilities of the hardware and the characteristics of the operations being performed. The TensorFlow-Examples repository demonstrates effective techniques for multi-GPU training through data parallelism and selective operation placement between CPU and GPU.

By applying these techniques, significant performance improvements can be achieved, enabling faster training of complex models and processing of larger datasets.

---

# Page: Multi-GPU Training

# Multi-GPU Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tensorflow_v2/README.md](tensorflow_v2/README.md)
- [tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb](tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb)
- [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb](tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb)
- [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb](tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb)

</details>



This document covers TensorFlow's approach to training neural networks across multiple GPU devices. It explains the data parallelism strategy used for distributed training, how to implement it in TensorFlow 2.0+, and the key components involved in the process.

## Overview

Multi-GPU training is a technique to accelerate neural network training by distributing the workload across multiple graphics processing units (GPUs). This approach enables processing larger batch sizes and can significantly reduce training time for complex models.

TensorFlow supports different strategies for multi-GPU training, with data parallelism being the most common approach. In data parallelism, each GPU maintains a complete copy of the model but processes different portions of the input data.

```mermaid
flowchart TD
    subgraph "Multi-GPU Training Flow"
        A["Input Data"] --> B["Split Batch"]
        B --> C1["GPU 1 Batch"]
        B --> C2["GPU 2 Batch"]
        B --> C3["..."]
        B --> C4["GPU N Batch"]
        
        C1 --> D1["Model Copy 1"]
        C2 --> D2["Model Copy 2"]
        C3 --> D3["..."]
        C4 --> D4["Model Copy N"]
        
        D1 --> E1["Gradients 1"]
        D2 --> E2["Gradients 2"]
        D3 --> E3["..."]
        D4 --> E4["Gradients N"]
        
        E1 --> F["Aggregate Gradients on CPU"]
        E2 --> F
        E3 --> F
        E4 --> F
        
        F --> G["Update Model Weights"]
        G --> H["Distribute Updated Weights"]
        
        H --> D1
        H --> D2
        H --> D3
        H --> D4
    end
```

Sources: [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:19-25]()

## Data Parallelism Implementation

The implementation in the TensorFlow Examples repository uses synchronous data parallelism, where:

1. Each GPU processes a subset of the batch data
2. Gradients are computed independently on each GPU
3. All gradients are aggregated and averaged on the CPU
4. Model weights are updated with the averaged gradients
5. Updated weights are distributed back to all GPUs

### Key Components

```mermaid
graph TD
    A["ConvNet Class"] --> B["Model Definition"]
    C["Optimization Process"] --> D["backprop Function"]
    C --> E["average_gradients Function"]
    C --> F["run_optimization Function"]
    
    D["backprop Function"] --> G["Compute Gradients"]
    E["average_gradients Function"] --> H["Aggregate Gradients"]
    F["run_optimization Function"] --> I["Orchestrate Training"]
    
    I --> J["Split Batch Data"]
    I --> K["Distribute to GPUs"]
    I --> L["Collect Gradients"]
    I --> M["Apply Updates"]
```

Sources: [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:108-164](), [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:204-218](), [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:241-264]()

## Code Structure and Implementation Details

### Model Definition

The example uses a CNN model defined as a custom class that inherits from `tf.keras.Model`. This model is created on the CPU but will be replicated across all available GPUs during training.

```python
with tf.device('/cpu:0'):
    # Build convnet.
    conv_net = ConvNet()
    # Stochastic gradient descent optimizer.
    optimizer = tf.optimizers.Adam(learning_rate)
```

Sources: [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:108-164](), [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:227-232]()

### Critical Functions

#### Gradient Computation

The `backprop` function computes gradients for a single batch on one GPU:

```python
@tf.function
def backprop(batch_x, batch_y, trainable_variables):
    # Wrap computation inside a GradientTape for automatic differentiation.
    with tf.GradientTape() as g:
        # Forward pass.
        pred = conv_net(batch_x, is_training=True)
        # Compute loss.
        loss = cross_entropy_loss(pred, batch_y)
        # Compute gradients.
        gradients = g.gradient(loss, trainable_variables)
    return gradients
```

Sources: [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:191-201]()

#### Gradient Aggregation

The `average_gradients` function aggregates and averages gradients from all GPUs:

```python
@tf.function
def average_gradients(tower_grads):
    avg_grads = []
    for tgrads in zip(*tower_grads):
        grads = []
        for g in tgrads:
            expanded_g = tf.expand_dims(g, 0)
            grads.append(expanded_g)
        
        grad = tf.concat(axis=0, values=grads)
        grad = tf.reduce_mean(grad, 0)
        
        avg_grads.append(grad)
        
    return avg_grads
```

Sources: [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:204-218]()

#### Training Orchestration

The `run_optimization` function orchestrates the multi-GPU training process:

1. Splits the batch data across GPUs
2. Calls `backprop` on each GPU to compute gradients
3. Aggregates gradients using `average_gradients`
4. Updates the model parameters with the averaged gradients

Sources: [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:241-264]()

## Configuration Parameters

The key parameters for multi-GPU training are:

| Parameter | Description |
|-----------|-------------|
| `num_gpus` | Number of GPUs to utilize for training |
| `batch_size` | Total batch size (will be divided among GPUs) |
| `learning_rate` | Learning rate for optimizer |
| `training_steps` | Number of training iterations |

The total batch size is distributed evenly across all GPUs. For example, with a batch size of 1024 and 4 GPUs, each GPU will process 256 examples per batch.

Sources: [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:56-73]()

## Implementation Workflow

```mermaid
sequenceDiagram
    participant CPU
    participant GPU1 as "GPU 1"
    participant GPU2 as "GPU 2"
    participant GPUn as "GPU n"
    
    Note over CPU,GPUn: Initialization Phase
    CPU->>CPU: Create model on CPU
    CPU->>CPU: Initialize optimizer
    
    Note over CPU,GPUn: Training Phase (Each Step)
    CPU->>CPU: Load batch data
    CPU->>CPU: Split batch for each GPU
    
    par Process on GPUs
        CPU->>GPU1: Send batch subset
        GPU1->>GPU1: Forward pass
        GPU1->>GPU1: Compute loss
        GPU1->>GPU1: Calculate gradients
        GPU1->>CPU: Return gradients
    and
        CPU->>GPU2: Send batch subset
        GPU2->>GPU2: Forward pass
        GPU2->>GPU2: Compute loss
        GPU2->>GPU2: Calculate gradients
        GPU2->>CPU: Return gradients
    and
        CPU->>GPUn: Send batch subset
        GPUn->>GPUn: Forward pass
        GPUn->>GPUn: Compute loss
        GPUn->>GPUn: Calculate gradients
        GPUn->>CPU: Return gradients
    end
    
    CPU->>CPU: Average gradients
    CPU->>CPU: Update model weights
    
    CPU->>GPU1: Distribute updated weights
    CPU->>GPU2: Distribute updated weights
    CPU->>GPUn: Distribute updated weights
```

Sources: [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:241-264](), [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:333-346]()

## Device Placement

TensorFlow operations are explicitly placed on specific devices using the `tf.device` context manager:

- Model initialization on CPU: `with tf.device('/cpu:0')`
- GPU-specific operations: `with tf.device('/gpu:%i' % i)`

The CPU coordinates the training process, while compute-intensive operations are distributed across GPUs.

Sources: [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:227-232](), [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:255-256]()

## Performance Considerations

### Batch Size

The batch size should be large enough to efficiently utilize all GPUs but not so large that it causes out-of-memory errors. The example sets a large batch size (1024 * number of GPUs) with a note to reduce it if OOM errors occur.

### GPU Communication Overhead

When using multiple GPUs, there is communication overhead for transferring data between devices. This overhead becomes less significant as the model complexity increases, making multi-GPU training more effective for larger models.

### Scaling Efficiency

Perfect linear scaling with the number of GPUs is rarely achieved due to:
- Communication overhead
- Synchronization points
- Hardware constraints

In the example, the speed is reported in examples/sec to help evaluate the training performance.

Sources: [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:64-66](), [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:340-345]()

## Example Implementation

The example in the repository trains a convolutional neural network on the CIFAR-10 dataset using multiple GPUs:

1. It defines a CNN model with multiple convolutional and fully connected layers
2. The model is trained across 4 GPUs using data parallelism
3. Performance is measured in examples processed per second

The complete training loop shows how to:
- Create the model on the CPU
- Split data across GPUs
- Compute and aggregate gradients
- Update model parameters
- Track training metrics

Sources: [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:108-164](), [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:333-346]()

## Alternative Approaches

While this example focuses on manual implementation of multi-GPU training with explicit device placement, TensorFlow also offers higher-level APIs for distributed training:

1. `tf.distribute.MirroredStrategy` - For synchronous training across multiple GPUs on a single machine
2. `tf.distribute.MultiWorkerMirroredStrategy` - For synchronous training across multiple machines
3. `tf.distribute.ParameterServerStrategy` - For asynchronous training

These strategies can simplify the implementation of multi-GPU training but may offer less control over the details of the distribution process.