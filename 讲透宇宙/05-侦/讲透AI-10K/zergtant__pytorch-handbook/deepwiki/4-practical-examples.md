<!-- source: DeepWiki mcp.deepwiki.com · repo zergtant/pytorch-handbook · page 4 Practical Examples · fetched 2026-11-19 -->

# Practical Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter3/3.2-mnist.ipynb](chapter3/3.2-mnist.ipynb)
- [chapter3/3.3-rnn.ipynb](chapter3/3.3-rnn.ipynb)
- [chapter3/readme.md](chapter3/readme.md)
- [chapter5/5.2-Structured-Data.ipynb](chapter5/5.2-Structured-Data.ipynb)
- [chapter5/5.3-Fashion-MNIST.ipynb](chapter5/5.3-Fashion-MNIST.ipynb)
- [chapter5/data/adult.csv](chapter5/data/adult.csv)
- [chapter5/readme.md](chapter5/readme.md)

</details>



This page provides hands-on examples of building and training different types of models with PyTorch. These examples demonstrate how to implement various neural network architectures for different data types and tasks. This section bridges the gap between theoretical understanding and practical implementation, showing how to apply PyTorch concepts to real-world problems.

For more advanced techniques like multi-GPU training and visualization tools, see [Advanced Techniques](#5). For fundamental concepts like tensors and autograd, see [PyTorch Fundamentals](#2).

## Overview of Practical Examples

This section covers a variety of practical examples that demonstrate the versatility of PyTorch for different machine learning tasks:

```mermaid
flowchart TD
    A["Practical Examples"] --> B["Logistic Regression"]
    A --> C["MNIST Digit Recognition"]
    A --> D["RNN: Sin to Cos Prediction"]
    A --> E["Fashion MNIST Classification"]
    A --> F["Structured Data Processing"]
    
    B --> B1["Binary Classification"]
    B --> B2["Simple Neural Network"]
    
    C --> C1["Convolutional Neural Network"]
    C --> C2["Image Classification"]
    
    D --> D1["Recurrent Neural Network"]
    D --> D2["Time Series Prediction"]
    
    E --> E1["Fashion Items Classification"]
    E --> E2["Custom Dataset Creation"]
    
    F --> F1["Tabular Data Processing"]
    F --> F2["Feature Engineering"]
```

Sources: [chapter3/readme.md](), [chapter5/readme.md]()

## Logistic Regression Example

The logistic regression example demonstrates implementing a basic binary classification model in PyTorch. This serves as an introduction to the PyTorch workflow, covering data preparation, model definition, training, and evaluation.

The example includes:
- Creating a simple neural network for binary classification
- Implementing loss functions and optimization
- Training the model and evaluating performance

Sources: [chapter3/readme.md:5-6]()

## MNIST Digit Recognition

This example demonstrates building a Convolutional Neural Network (CNN) for the classic MNIST handwritten digit recognition task. The MNIST dataset contains 60,000 training images and 10,000 test images of handwritten digits (0-9).

### Model Architecture

```mermaid
flowchart LR
    A["Input\n28×28 Image"] --> B["Conv1\n24×24×10"]
    B --> C["ReLU"]
    C --> D["MaxPool\n12×12×10"]
    D --> E["Conv2\n10×10×20"]
    E --> F["ReLU"]
    F --> G["Flatten"]
    G --> H["FC1\n2000→500"]
    H --> I["ReLU"]
    I --> J["FC2\n500→10"]
    J --> K["LogSoftmax"]
    K --> L["Output\n10 Classes"]
```

The model architecture consists of:
1. First convolutional layer with 10 output channels and a 5×5 kernel
2. ReLU activation followed by 2×2 max pooling
3. Second convolutional layer with 20 output channels and a 3×3 kernel
4. ReLU activation
5. Flattening operation
6. First fully connected layer reducing dimensions from 2000 to 500
7. ReLU activation
8. Second fully connected layer producing 10 outputs for classification
9. LogSoftmax activation for obtaining class probabilities

Sources: [chapter3/3.2-mnist.ipynb:133-155]()

### Training Process

The training process involves:

```mermaid
flowchart TD
    A["Data Loading\nMNIST Dataset"] --> B["Preprocessing\nNormalization"]
    B --> C["Model Initialization\nConvNet"]
    C --> D["Training Loop"]
    D --> E["Evaluation"]
    
    D --> F["Batch Processing"]
    F --> G["Forward Pass"]
    G --> H["Loss Calculation\nNLL Loss"]
    H --> I["Backward Pass"]
    I --> J["Optimizer Step"]
    J --> F
    
    E --> K["Model Testing"]
    K --> L["Accuracy Calculation"]
```

Key components:
- DataLoader for batching and shuffling data
- Adam optimizer for parameter updates
- Negative log-likelihood loss for classification
- Separate functions for training and testing

The example achieves approximately 99% accuracy with just a few epochs of training, demonstrating the effectiveness of CNNs for image classification tasks.

Sources: [chapter3/3.2-mnist.ipynb:190-234](), [chapter3/3.2-mnist.ipynb:376-378]()

## RNN Example: Sin to Cos Prediction

This example demonstrates using a Recurrent Neural Network (RNN) to predict cosine values from sine inputs, showcasing the power of RNNs for time series prediction.

### Data Generation and Model Architecture

```mermaid
flowchart TD
    A["Generate Data\nSin and Cos Values"] --> B["Prepare Sequences\nTime Steps"]
    B --> C["RNN Model"]
    
    C --> D["Input Layer\nSize=1"]
    D --> E["RNN Layer\nHidden Size=64"]
    E --> F["Output Layer\nSize=1"]
    
    G["Input Sequence\nSine Values"] --> D
    E --> H["Hidden State"]
    H --> E
    F --> I["Output Sequence\nPredicted Cosine Values"]
```

The implementation includes:
1. Data generation using NumPy to create sine and cosine values
2. A simple RNN model with one hidden layer of 64 units
3. Training the RNN to predict cosine values from sine inputs
4. Visualizing the predictions against actual values

Sources: [chapter3/3.3-rnn.ipynb:123-142](), [chapter3/3.3-rnn.ipynb:47-52]()

### Training and Prediction

The training process uses:
- Mean Squared Error (MSE) loss for regression
- Adam optimizer for parameter updates
- Time-step based prediction where each output depends on the previous hidden state

This example effectively demonstrates how RNNs maintain internal state to make sequential predictions, making them suitable for time series data.

Sources: [chapter3/3.3-rnn.ipynb:158-161]()

## Fashion MNIST Classification

This example demonstrates applying neural networks to the Fashion MNIST dataset, which contains 70,000 grayscale images of 10 different clothing items. It's more challenging than the classic MNIST digits dataset.

### Dataset Overview

The Fashion MNIST dataset includes 10 categories:
- 0: T-shirt/top
- 1: Trouser
- 2: Pullover
- 3: Dress
- 4: Coat
- 5: Sandal
- 6: Shirt
- 7: Sneaker
- 8: Bag
- 9: Ankle boot

### Custom Dataset Implementation

```mermaid
classDiagram
    class Dataset {
        <<interface>>
        __len__()
        __getitem__()
    }
    
    class FashionMNISTDataset {
        X: ndarray
        Y: ndarray
        len: int
        __init__(csv_file)
        __len__()
        __getitem__(idx)
    }
    
    Dataset <|-- FashionMNISTDataset
```

The example implements a custom dataset class that:
1. Loads data from CSV files
2. Reshapes the data into the proper format (28×28 images)
3. Provides methods for accessing individual samples
4. Enables easy integration with PyTorch's DataLoader

Sources: [chapter5/5.3-Fashion-MNIST.ipynb:966-982]()

## Structured Data Processing

This example demonstrates how to process structured (tabular) data with PyTorch, using an adult income prediction dataset as an example.

### Data Preprocessing Pipeline

```mermaid
flowchart TD
    A["Raw Data\nCSV File"] --> B["Data Loading\nPandas DataFrame"]
    B --> C["Feature Identification"]
    C --> D["Categorical Features"]
    C --> E["Numerical Features"]
    D --> F["Label Encoding"]
    E --> G["Normalization"]
    F --> H["Tensor Conversion"]
    G --> H
    H --> I["DataLoader Creation"]
    I --> J["Model Training"]
```

Key preprocessing steps include:
1. Loading data using pandas
2. Identifying categorical and numerical features
3. Handling missing values
4. Encoding categorical variables using LabelEncoder
5. Converting data to PyTorch tensors
6. Creating DataLoader objects for batching

Sources: [chapter5/5.2-Structured-Data.ipynb:426-433](), [chapter5/5.2-Structured-Data.ipynb:499-504]()

### Model Architecture for Tabular Data

The model architecture for structured data typically includes:
- Embedding layers for categorical features
- Concatenation with numerical features
- Multiple fully connected layers
- Output layer appropriate for the task (e.g., binary classification)

This example demonstrates how to translate traditional tabular data processing techniques into the PyTorch workflow, making it applicable to a wide range of real-world datasets beyond images and sequences.

Sources: [chapter5/5.2-Structured-Data.ipynb:683-690]()

## Implementation Workflow

Each practical example follows a common implementation workflow despite addressing different types of problems:

```mermaid
flowchart LR
    A["Data Preparation"] --> B["Model Definition"]
    B --> C["Loss & Optimizer Selection"]
    C --> D["Training Loop"]
    D --> E["Evaluation"]
    
    A --> A1["Load Dataset"]
    A --> A2["Preprocess Data"]
    A --> A3["Create DataLoader"]
    
    B --> B1["Define Architecture"]
    B --> B2["Initialize Weights"]
    
    C --> C1["Choose Loss Function"]
    C --> C2["Configure Optimizer"]
    
    D --> D1["Forward Pass"]
    D --> D2["Calculate Loss"]
    D --> D3["Backward Pass"]
    D --> D4["Update Parameters"]
    
    E --> E1["Measure Accuracy"]
    E --> E2["Visualize Results"]
```

This consistent workflow demonstrates the PyTorch development process that can be applied to various machine learning tasks, from simple classification to complex neural network architectures.

Sources: [chapter3/3.2-mnist.ipynb:190-234](), [chapter5/5.3-Fashion-MNIST.ipynb:966-982]()

## Summary

These practical examples showcase PyTorch's flexibility for various machine learning tasks:

| Example | Task Type | Model Architecture | Dataset |
|---------|-----------|-------------------|---------|
| Logistic Regression | Binary Classification | Simple Neural Network | Custom |
| MNIST Digit Recognition | Image Classification | Convolutional Neural Network | MNIST |
| Sin to Cos Prediction | Time Series | Recurrent Neural Network | Generated |
| Fashion MNIST | Image Classification | Convolutional Neural Network | Fashion MNIST |
| Structured Data | Tabular Data Classification | Multi-layer Perceptron | Adult Income |

By progressing through these examples, you can build a strong foundation in applying PyTorch to different types of problems and data structures, preparing you for more advanced applications covered in later sections.

---

