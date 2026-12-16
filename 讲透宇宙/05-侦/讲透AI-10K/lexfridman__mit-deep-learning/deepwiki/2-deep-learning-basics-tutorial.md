<!-- source: DeepWiki mcp.deepwiki.com · repo lexfridman/mit-deep-learning · page 2 Deep Learning Basics Tutorial · fetched 2026-11-19 -->

# Deep Learning Basics Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tutorial_deep_learning_basics/deep_learning_basics.ipynb](tutorial_deep_learning_basics/deep_learning_basics.ipynb)
- [tutorial_deep_learning_basics/images/mnist_dream.mp4](tutorial_deep_learning_basics/images/mnist_dream.mp4)

</details>



This tutorial provides an introduction to fundamental concepts in deep learning through practical implementations. It covers Feed Forward Neural Networks (FFNNs) for regression tasks and Convolutional Neural Networks (CNNs) for classification tasks. The tutorial is designed as a foundation for more advanced deep learning topics covered in other parts of the MIT Deep Learning repository. For more specialized topics like scene segmentation, GANs, or reinforcement learning, see the corresponding tutorials ([Driving Scene Segmentation Tutorial](#3), [GANs Tutorial](#4), and [DeepTraffic Competition](#4)).

## Repository Context

The Deep Learning Basics Tutorial is part of the MIT Deep Learning repository, which contains several tutorials and projects focused on different aspects of deep learning.

```mermaid
graph TD
    A["MIT Deep Learning Repository"] --> B["Deep Learning Basics Tutorial"]
    A --> C["Driving Scene Segmentation Tutorial"]
    A --> D["GANs Tutorial"]
    A --> E["DeepTraffic Competition"]
    
    B --> B1["Feed Forward Neural Networks"]
    B --> B2["Convolutional Neural Networks"]
    B --> B3["Boston Housing Price Prediction"]
    B --> B4["MNIST Classification"]
```

Sources: [README.md:5-43](), [tutorial_deep_learning_basics/deep_learning_basics.ipynb:39-59]()

## Deep Learning Concepts Overview

The tutorial introduces seven important types/concepts/approaches in deep learning, with practical implementations of the first two:

1. **Feed Forward Neural Networks (FFNNs)** - classification and regression based on features
2. **Convolutional Neural Networks (CNNs)** - image classification, object detection, etc.
3. **Recurrent Neural Networks (RNNs)** - language modeling, speech recognition, etc.
4. **Encoder Decoder Architectures** - semantic segmentation, machine translation, etc.
5. **Autoencoder** - unsupervised embeddings, denoising, etc.
6. **Generative Adversarial Networks (GANs)** - unsupervised generation of realistic images, etc.
7. **Deep Reinforcement Learning** - game playing, robotics, self-play, etc.

```mermaid
graph LR
    A["Deep Learning Models"] --> B["FFNN - Regression"]
    A --> C["CNN - Classification"]
    A --> D["RNN - Sequential Data"]
    A --> E["Encoder-Decoder - Translation/Segmentation"]
    A --> F["Autoencoder - Unsupervised Learning"]
    A --> G["GAN - Generative Models"]
    A --> H["Reinforcement Learning - Decision Making"]
```

Sources: [tutorial_deep_learning_basics/deep_learning_basics.ipynb:39-59]()

## Regression vs Classification

The tutorial covers two fundamental types of machine learning tasks: regression and classification, illustrated through practical examples:

```mermaid
graph TD
    A["Neural Network Tasks"] --> B["Regression"]
    A --> C["Classification"]
    B --> D["Predicts continuous values<br/>(e.g., house prices)"]
    C --> E["Predicts discrete classes<br/>(e.g., digit recognition)"]
```

Sources: [tutorial_deep_learning_basics/deep_learning_basics.ipynb:120-129]()

## Feed Forward Neural Networks for Regression

The first practical example demonstrates using a Feed Forward Neural Network (FFNN) for regression on the Boston Housing dataset to predict housing prices.

### Model Architecture

The FFNN model used for this task is relatively simple:

```mermaid
graph LR
    A["Input Layer<br/>(13 Features)"] --> B["Hidden Layer<br/>(20 Neurons, ReLU)"]
    B --> C["Output Layer<br/>(1 Neuron)"]
```

The model is defined with a single hidden layer containing 20 neurons and ReLU activation function.

Sources: [tutorial_deep_learning_basics/deep_learning_basics.ipynb:176-186]()

### Implementation Workflow

The implementation follows these steps:

```mermaid
flowchart LR
    A["Load Boston Housing Dataset"] --> B["Split Train/Test Data"]
    B --> C["Normalize Features"]
    C --> D["Build FFNN Model"]
    D --> E["Train with Early Stopping"]
    E --> F["Evaluate Performance (RMSE)"]
```

The Boston Housing dataset workflow involves:
1. Loading the dataset with 506 samples, each with 13 features
2. Splitting into training and testing sets
3. Normalizing features using mean and standard deviation
4. Building a simple FFNN model with one hidden layer
5. Training with early stopping to prevent overfitting
6. Evaluating using Root Mean Square Error (RMSE)

Sources: [tutorial_deep_learning_basics/deep_learning_basics.ipynb:139-327]()

### Key Code Components

The key components of the Boston Housing price prediction implementation include:

1. **Data loading and preprocessing**:
   - Loading the Boston Housing dataset
   - Normalizing features using mean and standard deviation

2. **Model definition**:
   ```python
   def build_model():
       model = keras.Sequential([
           Dense(20, activation=tf.nn.relu, input_shape=[len(train_features[0])]),
           Dense(1)
       ])
       model.compile(optimizer=tf.train.AdamOptimizer(), 
                    loss='mse',
                    metrics=['mae', 'mse'])
       return model
   ```

3. **Training with early stopping**:
   - Using early stopping callback to prevent overfitting
   - Using validation split to monitor model performance
   - Calculating RMSE (Root Mean Square Error) for evaluation

Sources: [tutorial_deep_learning_basics/deep_learning_basics.ipynb:176-186](), [tutorial_deep_learning_basics/deep_learning_basics.ipynb:232-251]()

## Convolutional Neural Networks for Classification

The second practical example demonstrates using a Convolutional Neural Network (CNN) for classification on the MNIST dataset to recognize handwritten digits.

### Model Architecture

The CNN architecture used for MNIST classification is more complex:

```mermaid
graph TD
    A["Input Layer<br/>(28x28x1)"] --> B["Conv2D<br/>(32 filters, 3x3, ReLU)"]
    B --> C["Conv2D<br/>(64 filters, 3x3, ReLU)"]
    C --> D["MaxPooling2D<br/>(2x2)"]
    D --> E["Dropout<br/>(0.25)"]
    E --> F["Flatten"]
    F --> G["Dense<br/>(128 neurons, ReLU)"]
    G --> H["Dropout<br/>(0.5)"]
    H --> I["Output<br/>(10 classes, Softmax)"]
```

This architecture incorporates convolutional layers, pooling, dropout regularization, and dense connections.

Sources: [tutorial_deep_learning_basics/deep_learning_basics.ipynb:482-498]()

### Implementation Workflow

The implementation follows these steps:

```mermaid
flowchart LR
    A["Load MNIST Dataset"] --> B["Reshape & Normalize Images"]
    B --> C["Build CNN Model"]
    C --> D["Train Model"]
    D --> E["Evaluate on Test Set"]
    E --> F["Make Predictions"]
```

The MNIST classification workflow involves:
1. Loading the dataset with 70,000 grayscale images (28x28 pixels) of handwritten digits
2. Reshaping images and normalizing pixel values to 0-1 range
3. Building a CNN model with convolutional, pooling, and dense layers
4. Training the model for 5 epochs
5. Evaluating accuracy on the test set
6. Testing the model on external high-resolution handwritten digits

Sources: [tutorial_deep_learning_basics/deep_learning_basics.ipynb:383-617]()

### Key Code Components

The key components of the MNIST classification implementation include:

1. **Data loading and preprocessing**:
   ```python
   (train_images, train_labels), (test_images, test_labels) = keras.datasets.mnist.load_data()
   train_images = train_images.reshape(train_images.shape[0], 28, 28, 1)
   test_images = test_images.reshape(test_images.shape[0], 28, 28, 1)
   train_images = preprocess_images(train_images)
   test_images = preprocess_images(test_images)
   ```

2. **CNN model definition**:
   ```python
   model = keras.Sequential()
   model.add(Conv2D(32, kernel_size=(3, 3), activation='relu', input_shape=(28, 28, 1)))
   model.add(Conv2D(64, (3, 3), activation='relu'))
   model.add(MaxPooling2D(pool_size=(2, 2)))
   model.add(Dropout(0.25))
   model.add(Flatten())
   model.add(Dense(128, activation='relu'))
   model.add(Dropout(0.5))
   model.add(Dense(10, activation='softmax'))
   ```

3. **Model compilation and training**:
   ```python
   model.compile(optimizer=tf.train.AdamOptimizer(), 
                loss='sparse_categorical_crossentropy',
                metrics=['accuracy'])
   history = model.fit(train_images, train_labels, epochs=5)
   ```

4. **Evaluation and prediction**:
   - Testing on the MNIST test dataset
   - Testing on external high-resolution "MNIST dreams" images

Sources: [tutorial_deep_learning_basics/deep_learning_basics.ipynb:482-498](), [tutorial_deep_learning_basics/deep_learning_basics.ipynb:383-387](), [tutorial_deep_learning_basics/deep_learning_basics.ipynb:525-527](), [tutorial_deep_learning_basics/deep_learning_basics.ipynb:575]()

## Prerequisites and Setup

The tutorial uses TensorFlow and Keras for implementing the neural networks. The required libraries include:

```python
# TensorFlow and tf.keras
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Dropout, Flatten, Dense

# Commonly used modules
import numpy as np
import os
import sys

# Images, plots, display, and visualization
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import cv2
import IPython
from six.moves import urllib
```

The tutorial recommends using Google Colab for running the code, as it simplifies the setup process.

Sources: [tutorial_deep_learning_basics/deep_learning_basics.ipynb:95-113](), [tutorial_deep_learning_basics/deep_learning_basics.ipynb:66-73]()

## Learning Path and Related Tutorials

This tutorial serves as a foundation for more advanced topics in the MIT Deep Learning repository. After understanding the basics covered in this tutorial, users can explore:

1. **[Driving Scene Segmentation Tutorial](#3)** - Applying CNNs to segment driving scenes
2. **[GANs Tutorial](#4)** - Creating generative models for image synthesis
3. **[DeepTraffic Competition](#4)** - Applying deep reinforcement learning to a traffic simulation

```mermaid
graph TD
    A["Deep Learning Basics Tutorial"] -->|Prerequisites for| B["Driving Scene Segmentation"]
    A -->|Prerequisites for| C["GANs Tutorial"]
    A -->|Prerequisites for| D["DeepTraffic Competition"]
    
    B -->|Applied Computer Vision| E["Autonomous Driving Applications"]
    C -->|Generative Models| F["Image Generation Applications"]
    D -->|Reinforcement Learning| G["Self-driving Algorithms"]
```

Sources: [README.md:7-43](), [tutorial_deep_learning_basics/deep_learning_basics.ipynb:51-57]()

## Summary

The Deep Learning Basics Tutorial provides a practical introduction to fundamental deep learning concepts through two hands-on examples:

1. **Feed Forward Neural Networks for Regression** - Boston Housing Price Prediction
   - Demonstrates predicting continuous values
   - Simple architecture with one hidden layer
   - Uses mean squared error loss function
   - Achieves RMSE of around 2.3-4.2 depending on the dataset split

2. **Convolutional Neural Networks for Classification** - MNIST Digit Recognition
   - Demonstrates classifying discrete categories (digits 0-9)
   - More complex architecture with convolutional layers
   - Uses categorical cross-entropy loss function
   - Achieves accuracy of around 99%

The tutorial serves as a foundation for understanding more complex deep learning applications covered in other tutorials within the MIT Deep Learning repository.

Sources: [README.md:7-16](), [tutorial_deep_learning_basics/deep_learning_basics.ipynb:39-59]()

---

