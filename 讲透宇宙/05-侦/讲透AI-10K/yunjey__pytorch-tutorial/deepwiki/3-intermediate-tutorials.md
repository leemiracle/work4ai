<!-- source: DeepWiki mcp.deepwiki.com · repo yunjey/pytorch-tutorial · page 3 Intermediate Tutorials · fetched 2026-11-19 -->

# Intermediate Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [tutorials/02-intermediate/recurrent_neural_network/main.py](tutorials/02-intermediate/recurrent_neural_network/main.py)

</details>



## Purpose and Scope

This document provides technical documentation for the intermediate-level tutorials in the PyTorch Tutorials repository. These tutorials cover more advanced neural network architectures that build upon the fundamental concepts presented in the [PyTorch Basics](#2) section. The intermediate tutorials demonstrate implementations of various specialized neural network architectures for computer vision and sequence processing tasks.

The tutorials in this section assume familiarity with PyTorch basics including tensors, automatic differentiation, loss functions, and optimization techniques. 

Sources: [README.md:18-23]()

## Overview of Intermediate Tutorials

The Intermediate Tutorials section includes five key models:

1. Convolutional Neural Network (CNN)
2. Deep Residual Network (ResNet)
3. Recurrent Neural Network (RNN)
4. Bidirectional Recurrent Neural Network (BiRNN)
5. Language Model (RNN-LM)

Each tutorial provides a complete implementation of the respective model architecture with minimal code (typically less than 60 lines for the model definition), making it easier to understand the core concepts.

### Tutorial Architecture Relationships

```mermaid
flowchart LR
    FNN["Feedforward Neural Network"]
    CNN["Convolutional Neural Network"]
    ResNet["Deep Residual Network"]
    RNN["Recurrent Neural Network"]
    BiRNN["Bidirectional RNN"]
    RNNLM["Language Model (RNN-LM)"]
    
    FNN --> CNN
    FNN --> RNN
    CNN --> ResNet
    RNN --> BiRNN
    RNN --> RNNLM
```

This diagram illustrates the conceptual dependencies between the different model architectures. The Feedforward Neural Network from the basics section serves as the foundation for both CNNs and RNNs, which are then extended to more specialized architectures.

Sources: [README.md:18-23]()

## Convolutional Neural Network

The CNN tutorial demonstrates how to implement a convolutional neural network for image classification using the MNIST dataset. 

### CNN Architecture

```mermaid
flowchart LR
    subgraph "CNN Architecture"
        direction TB
        Input["Input Image\n28×28×1"] --> Conv1["Conv Layer 1\n16 filters"]
        Conv1 --> Pool1["MaxPool\n2×2"]
        Pool1 --> Conv2["Conv Layer 2\n32 filters"]
        Conv2 --> Pool2["MaxPool\n2×2"]
        Pool2 --> Flatten["Flatten Layer"]
        Flatten --> FC["Fully Connected\n7×7×32 → 10"]
        FC --> Output["Output\n10 classes"]
    end
```

The CNN implementation consists of convolutional layers followed by max pooling layers, a flatten operation, and finally a fully connected layer for classification.

Sources: [README.md:19]()

## Deep Residual Network

The Deep Residual Network (ResNet) tutorial demonstrates how to implement a deeper network architecture that uses skip connections to address the vanishing gradient problem in deep networks. The tutorial uses the CIFAR-10 dataset for image classification.

### ResNet Architecture

```mermaid
flowchart TD
    subgraph "ResNet Block"
        direction LR
        Input["Input"] --> Conv1["Conv Layer 1"]
        Conv1 --> BN1["Batch Norm"]
        BN1 --> ReLU1["ReLU"]
        ReLU1 --> Conv2["Conv Layer 2"]
        Conv2 --> BN2["Batch Norm"]
        Input -- "Skip Connection" --> Add
        BN2 --> Add["Add"]
        Add --> ReLU2["ReLU"]
        ReLU2 --> Output["Output"]
    end

    subgraph "ResNet Architecture"
        direction TD
        In["Input Image"] --> ConvInit["Initial Conv"]
        ConvInit --> Block1["ResBlock 1"]
        Block1 --> Block2["ResBlock 2"]
        Block2 --> Block3["ResBlock 3"]
        Block3 --> AvgPool["Average Pooling"]
        AvgPool --> FC["Fully Connected"]
        FC --> Out["Output\n10 classes"]
    end
```

The key innovation in ResNet is the residual block that allows gradients to flow through the network more effectively via skip connections, enabling the training of much deeper networks.

Sources: [README.md:20]()

## Recurrent Neural Network

The RNN tutorial implements a recurrent neural network for sequence classification using the MNIST dataset. In this context, each MNIST image is treated as a sequence of rows, with each row considered as a time step.

### RNN Architecture and Implementation

```mermaid
flowchart LR
    subgraph "RNN Architecture"
        direction TD
        Input["Input\nSequence"] --> LSTM["LSTM Layers\n(num_layers=2)"]
        LSTM --> LastHidden["Last Hidden State"]
        LastHidden --> FC["Fully Connected"]
        FC --> Output["Output\n10 classes"]
    end

    subgraph "Code Structure"
        direction TD
        RNNClass["RNN class"] --> InitMethod["__init__()\nDefines LSTM and FC"]
        RNNClass --> ForwardMethod["forward()\nProcesses sequence"]
        ForwardMethod --> InitHidden["Initialize hidden state"]
        ForwardMethod --> PropLSTM["Propagate LSTM"]
        PropLSTM --> DecodeState["Decode last state"]
    end
```

The RNN implementation uses LSTM (Long Short-Term Memory) cells to process sequential data, with the following key components:

1. Input layer that accepts sequences (e.g., rows of pixels)
2. LSTM layer with configurable hidden size and number of layers
3. Fully connected layer that maps the final hidden state to class scores

The model handles the MNIST dataset by reshaping each 28×28 image into a sequence of 28 rows, where each row has 28 features.

Sources: [tutorials/02-intermediate/recurrent_neural_network/main.py:39-58]()

### RNN Training and Evaluation

The RNN model is trained using:
- Cross-entropy loss function
- Adam optimizer
- Batch processing of images reshaped into sequences

```mermaid
flowchart TD
    subgraph "RNN Training Process"
        direction TD
        LoadData["Load MNIST data"] --> Reshape["Reshape images\nto sequences"]
        Reshape --> Forward["Forward pass"]
        Forward --> Loss["Calculate loss"]
        Loss --> Backward["Backward pass"]
        Backward --> Optimize["Update parameters"]
        Optimize --> Repeat["Repeat for epochs"]
    end
```

The implementation reshapes the standard MNIST images (28×28) into sequences of length 28, where each element in the sequence has 28 features. This transformation allows the RNN to process the image as a sequence, demonstrating how RNNs can be applied to structured data that isn't inherently sequential.

Sources: [tutorials/02-intermediate/recurrent_neural_network/main.py:67-85](), [tutorials/02-intermediate/recurrent_neural_network/main.py:87-100]()

## Bidirectional Recurrent Neural Network

The Bidirectional RNN tutorial extends the standard RNN by processing sequences in both forward and backward directions, capturing more context for each element in the sequence.

### Bidirectional RNN Architecture

```mermaid
flowchart TD
    subgraph "Bidirectional RNN"
        direction TD
        Input["Input Sequence"] --> Split["Split Processing"]
        Split --> Forward["Forward LSTM"]
        Split --> Backward["Backward LSTM"]
        Forward --> Concat["Concatenate\nHidden States"]
        Backward --> Concat
        Concat --> FC["Fully Connected"]
        FC --> Output["Output\n10 classes"]
    end
```

The key difference between standard RNN and bidirectional RNN is:
- Standard RNN processes sequences in one direction (typically left-to-right)
- Bidirectional RNN processes sequences in both directions simultaneously
- Hidden states from both directions are concatenated or combined
- This provides each time step with both past and future context

BiRNNs are particularly useful for tasks where context from both directions is important, such as natural language processing.

Sources: [README.md:22]()

## Language Model (RNN-LM)

The RNN Language Model tutorial demonstrates how to build a statistical language model using recurrent neural networks. Unlike the previous RNN examples that use image data, this tutorial works with text data.

### RNN-LM Architecture

```mermaid
flowchart TD
    subgraph "RNN Language Model"
        direction TD
        Input["Input Word\nEmbedding"] --> LSTM["LSTM Layers"]
        LSTM --> Hidden["Hidden State"]
        Hidden --> FC["Fully Connected"]
        FC --> Output["Output\nNext Word Probabilities"]
    end

    subgraph "Training Process"
        direction TD
        Corpus["Text Corpus"] --> Tokenize["Tokenize Text"]
        Tokenize --> Batches["Create Batches"]
        Batches --> InputSeq["Input Sequence\n(words 1..n-1)"]
        Batches --> TargetSeq["Target Sequence\n(words 2..n)"]
        InputSeq --> ForwardPass["Forward Pass"]
        ForwardPass --> Loss["Calculate Loss"]
        TargetSeq --> Loss
        Loss --> Backprop["Backpropagation"]
    end
```

The language model:
1. Takes a sequence of words as input
2. Embeds these words into a continuous vector space
3. Processes them through LSTM layers
4. Outputs probability distributions for the next word in the sequence

This implementation is trained on language data to learn the statistical patterns of language, allowing it to predict the next word given a sequence of previous words.

Sources: [README.md:23]()

## Common Implementation Patterns

Across the intermediate tutorials, several patterns emerge in the PyTorch implementations:

1. **Model Architecture Definition**:
   - Models are defined as classes that inherit from `nn.Module`
   - The `__init__` method defines the network layers
   - The `forward` method specifies the data flow through the network

2. **Data Processing**:
   - Data is loaded using PyTorch's `DataLoader` with appropriate transformations
   - Batch processing is used for efficient training
   - Data is moved to the appropriate device (CPU/GPU)

3. **Training Loop**:
   - Forward pass to compute predictions
   - Loss calculation using appropriate criterion
   - Backward pass to compute gradients
   - Parameter updates using an optimizer
   - Progress tracking and reporting

4. **Evaluation**:
   - Model is set to evaluation mode
   - Forward pass is performed without gradient calculation
   - Predictions are compared with ground truth
   - Accuracy metrics are calculated and reported

Sources: [tutorials/02-intermediate/recurrent_neural_network/main.py:39-58](), [tutorials/02-intermediate/recurrent_neural_network/main.py:67-100]()

## Summary Table of Intermediate Models

| Model Type | Architecture | Dataset | Primary Task | Key Features |
|------------|-------------|---------|--------------|--------------|
| CNN | Conv layers + MaxPool + FC | MNIST | Image Classification | Feature extraction with convolutions |
| ResNet | Residual blocks with skip connections | CIFAR-10 | Image Classification | Deep network with residual connections |
| RNN | LSTM + FC | MNIST as sequences | Sequence Classification | Processing sequential data with memory |
| BiRNN | Bidirectional LSTM + FC | MNIST as sequences | Sequence Classification | Context from both directions |
| RNN-LM | Word Embedding + LSTM + FC | Text corpus | Next Word Prediction | Statistical language modeling |

Sources: [README.md:18-23]()

## Next Steps

After completing the intermediate tutorials, users can proceed to the [Advanced Tutorials](#4) section, which covers more complex architectures and applications such as GANs, VAEs, Neural Style Transfer, and Image Captioning.

---

