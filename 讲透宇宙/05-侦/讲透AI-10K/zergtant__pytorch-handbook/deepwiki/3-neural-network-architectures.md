<!-- source: DeepWiki mcp.deepwiki.com · repo zergtant/pytorch-handbook · page 3 Neural Network Architectures · fetched 2026-11-19 -->

# Neural Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter2/13.png](chapter2/13.png)
- [chapter2/2.3-deep-learning-neural-network-introduction.ipynb](chapter2/2.3-deep-learning-neural-network-introduction.ipynb)
- [chapter2/2.4-cnn.ipynb](chapter2/2.4-cnn.ipynb)
- [chapter2/2.5-rnn.ipynb](chapter2/2.5-rnn.ipynb)

</details>



This document provides a comprehensive overview of the fundamental neural network architectures used in deep learning with PyTorch. It explores the structure, components, and applications of different neural network types, bridging the basic concepts covered in [PyTorch Fundamentals](#2) with practical implementations shown in [Practical Examples](#4). This page serves as a central reference for understanding different network architectures before diving into the specific details of [Convolutional Neural Networks (CNNs)](#3.1) and [Recurrent Neural Networks (RNNs)](#3.2).

## Neural Network Architecture Overview

Neural networks come in various architectures, each designed for specific types of problems and data structures. Understanding these architectures is essential for choosing the right approach for a given task.

### Neural Network Architecture Classification

```mermaid
graph TD
    NNA["Neural Network Architectures"] --> FNN["Feedforward Neural Networks"]
    NNA --> CNN["Convolutional Neural Networks\n(Spatial data: images)"]
    NNA --> RNN["Recurrent Neural Networks\n(Sequential data: text, time series)"]
    
    FNN --> MLP["Multi-Layer Perceptron"]
    
    CNN --> LeNet["LeNet-5 (1998)"]
    CNN --> AlexNet["AlexNet (2012)"]
    CNN --> VGG["VGG (2014)"]
    CNN --> GoogLeNet["GoogLeNet/Inception (2014)"]
    CNN --> ResNet["ResNet (2015)"]
    
    RNN --> SimpleRNN["Simple RNN"]
    RNN --> LSTM["LSTM (Long Short-Term Memory)"]
    RNN --> GRU["GRU (Gated Recurrent Unit)"]
```

Sources: 
- chapter2/2.4-cnn.ipynb
- chapter2/2.5-rnn.ipynb

### Key Components Across Architectures

```mermaid
graph TD
    Input["Input Layer"] --> Hidden["Hidden Layer(s)"]
    Hidden --> Output["Output Layer"]
    
    subgraph "Common Components"
        Layer["Neural Layers\n(Dense, Conv2D, RNN)"]
        Activation["Activation Functions\n(ReLU, Sigmoid, Tanh)"]
        Loss["Loss Functions\n(CrossEntropy, MSE)"]
        Optimizer["Optimizers\n(SGD, Adam)"]
        Regularization["Regularization Techniques\n(Dropout, BatchNorm)"]
    end
```

Sources:
- chapter2/2.4-cnn.ipynb:46-96
- chapter2/2.5-rnn.ipynb:63-83

## Convolutional Neural Networks (CNNs)

Convolutional Neural Networks are specialized for processing data with grid-like topology, particularly images. They use convolutional layers to automatically extract spatial hierarchies of features.

### CNN Structure and Data Flow

```mermaid
graph LR
    Input["Input Image"] --> Conv["Convolutional Layers"]
    Conv --> Act["Activation Functions"]
    Act --> Pool["Pooling Layers"]
    Pool --> FC["Fully Connected Layers"]
    FC --> Output["Output"]
    
    subgraph "Feature Extraction"
        Conv
        Act
        Pool
    end
    
    subgraph "Classification"
        FC
    end
```

Sources:
- chapter2/2.4-cnn.ipynb:46-56

### Key Components of CNNs

#### Convolutional Layer
The convolutional layer applies filters to extract features from the input. Key parameters include:
- Filter/kernel size (f)
- Stride (s): Step size for filter movement
- Padding (p): Adding zeros around input to control output dimensions

The output size is calculated as: $\frac{n-f+2p}{s} + 1$ (rounded down)

#### Pooling Layer
Pooling reduces spatial dimensions while retaining important features:
- Max pooling: Takes maximum value in a region
- Average pooling: Takes average value in a region

The output size formula (with typically p=0): $\frac{n-f}{s} + 1$

#### Activation Function
Introduces non-linearity, typically ReLU in modern CNNs.

#### Dropout Layer
Randomly deactivates neurons during training to prevent overfitting, introduced in 2014 by Hinton.

#### Fully Connected Layer
Connects all neurons between layers, typically used in final layers for classification.

Sources:
- chapter2/2.4-cnn.ipynb:50-96

### Classic CNN Architectures

#### LeNet-5 (1998)
The pioneering CNN architecture by Yann LeCun for digit recognition.

```mermaid
graph LR
    Input["Input (32x32)"] --> Conv1["Conv1: 6 filters (5x5)"]
    Conv1 --> Pool1["Pool1: (2x2)"]
    Pool1 --> Conv2["Conv2: 16 filters (5x5)"]
    Conv2 --> Pool2["Pool2: (2x2)"]
    Pool2 --> Conv3["Conv3: 120 filters (5x5)"]
    Conv3 --> FC1["FC1: 120 neurons"]
    FC1 --> FC2["FC2: 84 neurons"]
    FC2 --> Output["Output: 10 classes"]
```

PyTorch Implementation:

```python
class LeNet5(nn.Module):
    def __init__(self):
        super(LeNet5, self).__init__()
        self.conv1 = nn.Conv2d(1, 6, 5)
        self.conv2 = nn.Conv2d(6, 16, 5)
        self.fc1 = nn.Linear(16 * 5 * 5, 120)
        self.fc2 = nn.Linear(120, 84)
        self.fc3 = nn.Linear(84, 10)

    def forward(self, x):
        x = F.max_pool2d(F.relu(self.conv1(x)), (2, 2))
        x = F.max_pool2d(F.relu(self.conv2(x)), 2)
        x = x.view(-1, self.num_flat_features(x))
        x = F.relu(self.fc1(x))
        x = F.relu(self.fc2(x))
        x = self.fc3(x)
        return x
```

Sources:
- chapter2/2.4-cnn.ipynb:110-134
- chapter2/2.4-cnn.ipynb:135-190

#### AlexNet (2012)
Won the ImageNet challenge and revolutionized deep learning with deeper networks.

Key innovations:
- ReLU activation instead of tanh/sigmoid
- Dropout to reduce overfitting
- Overlapping max pooling
- GPU implementation for faster training

```mermaid
graph LR
    Input["Input (227x227)"] --> Conv1["Conv1-ReLU-Pool-LRN"]
    Conv1 --> Conv2["Conv2-ReLU-Pool-LRN"]
    Conv2 --> Conv3["Conv3-ReLU"]
    Conv3 --> Conv4["Conv4-ReLU"]
    Conv4 --> Conv5["Conv5-ReLU-Pool"]
    Conv5 --> FC1["FC1-ReLU-Dropout"]
    FC1 --> FC2["FC2-ReLU-Dropout"]
    FC2 --> FC3["FC3 (1000)"]
```

Sources:
- chapter2/2.4-cnn.ipynb:196-227
- chapter2/2.4-cnn.ipynb:228-270

#### VGG (2014)
Emphasized network depth with simple, uniform architecture using small 3×3 filters.

Key features:
- Small 3×3 convolutional filters throughout
- Doubling channels after each pooling layer
- Regular, systematic increase in depth

```mermaid
graph LR
    Input["Input (224x224)"] --> Conv1["2x Conv3-64-ReLU\nPool"]
    Conv1 --> Conv2["2x Conv3-128-ReLU\nPool"]
    Conv2 --> Conv3["3x Conv3-256-ReLU\nPool"]
    Conv3 --> Conv4["3x Conv3-512-ReLU\nPool"]
    Conv4 --> Conv5["3x Conv3-512-ReLU\nPool"]
    Conv5 --> FC1["FC-4096-ReLU-Dropout"]
    FC1 --> FC2["FC-4096-ReLU-Dropout"]
    FC2 --> FC3["FC-1000"]
```

Sources:
- chapter2/2.4-cnn.ipynb:276-301
- chapter2/2.4-cnn.ipynb:302-359

#### GoogLeNet/Inception (2014)
Introduced the "Inception" module with parallel filter operations.

```mermaid
graph TD
    Input["Input"] --> Inception["Inception Module"]
    Inception --> More["Additional Inception Modules"]
    More --> Output["Output"]
    
    subgraph "Inception Module Structure"
        In["Module Input"] --> Conv1["1x1 Conv"]
        In --> Conv3_Pre["1x1 Conv"] --> Conv3["3x3 Conv"]
        In --> Conv5_Pre["1x1 Conv"] --> Conv5["5x5 Conv"]
        In --> Pool["MaxPool"] --> PoolProj["1x1 Conv"]
        
        Conv1 --> Concat["Filter Concatenation"]
        Conv3 --> Concat
        Conv5 --> Concat
        PoolProj --> Concat
    end
```

Sources:
- chapter2/2.4-cnn.ipynb:364-380
- chapter2/2.4-cnn.ipynb:381-813

#### ResNet (2015)
Addressed the degradation problem in very deep networks with residual connections.

```mermaid
graph LR
    Input["Input"] --> Conv1["Conv Layer"]
    Conv1 --> BN1["BatchNorm"]
    BN1 --> ReLU1["ReLU"]
    ReLU1 --> Conv2["Conv Layer"]
    Conv2 --> BN2["BatchNorm"]
    
    Input -- "Skip Connection" --> Add["Addition"]
    BN2 --> Add
    
    Add --> ReLU2["ReLU"]
    ReLU2 --> Output["Output"]
```

Sources:
- chapter2/2.4-cnn.ipynb:819-838
- chapter2/2.4-cnn.ipynb:839-927

### CNN Architecture Comparison

| Architecture | Year | Depth | Key Innovation | Top-5 Error (ImageNet) |
|--------------|------|-------|---------------|------------------------|
| AlexNet      | 2012 | 8     | ReLU, Dropout | 15.3%                  |
| VGG          | 2014 | 19    | Small filters | 7.3%                   |
| GoogLeNet    | 2014 | 22    | Inception modules | 6.7%               |
| ResNet       | 2015 | 152   | Residual connections | 3.6%            |

Sources:
- chapter2/2.4-cnn.ipynb

## Recurrent Neural Networks (RNNs)

Recurrent Neural Networks are designed for sequential data processing, maintaining a memory of previous inputs through recurrent connections.

### RNN Structure and Information Flow

```mermaid
graph LR
    X["Input x_t"] --> RNN["RNN Cell"]
    H_prev["Previous Hidden State h_(t-1)"] --> RNN
    RNN --> Y["Output y_t"]
    RNN --> H["New Hidden State h_t"]
    
    H -- "Feed to next time step" --> H_prev
```

Sources:
- chapter2/2.5-rnn.ipynb:63-83
- chapter2/13.png

### RNN Components and Variants

#### Basic RNN Cell
The fundamental equation of an RNN cell:

$h_t = \tanh(W_{ih} x_t + b_{ih} + W_{hh} h_{(t-1)} + b_{hh})$

Where:
- $h_t$ is the current hidden state
- $x_t$ is the input at time t
- $h_{(t-1)}$ is the previous hidden state
- $W_{ih}$, $W_{hh}$, $b_{ih}$, $b_{hh}$ are learnable parameters

Manual implementation in PyTorch:

```python
class RNN(object):
    def __init__(self, input_size, hidden_size):
        super().__init__()
        self.W_xh = torch.nn.Linear(input_size, hidden_size)
        self.W_hh = torch.nn.Linear(hidden_size, hidden_size)
        
    def step(self, x, hidden):
        h1 = self.W_hh(hidden)
        w1 = self.W_xh(x)
        out = torch.tanh(h1 + w1)
        hidden = self.W_hh.weight
        return out, hidden
```

Sources:
- chapter2/2.5-rnn.ipynb:110-154

#### LSTM (Long Short-Term Memory)
Addresses the vanishing gradient problem with additional gates.

```mermaid
graph LR
    X["Input x_t"] --> LSTM["LSTM Cell"]
    H_prev["Previous Hidden State h_(t-1)"] --> LSTM
    C_prev["Previous Cell State c_(t-1)"] --> LSTM
    
    LSTM --> Y["Output y_t"]
    LSTM --> H["New Hidden State h_t"]
    LSTM --> C["New Cell State c_t"]
    
    H -- "To next time step" --> H_prev
    C -- "To next time step" --> C_prev
    
    subgraph "LSTM Internal Structure"
        F["Forget Gate"]
        I["Input Gate"]
        C_tilde["Candidate Cell State"]
        O["Output Gate"]
    end
```

Sources:
- chapter2/2.5-rnn.ipynb:192-206
- chapter2/2.5-rnn.ipynb:207-229

#### GRU (Gated Recurrent Unit)
A simplified version of LSTM with fewer parameters.

```mermaid
graph LR
    X["Input x_t"] --> GRU["GRU Cell"]
    H_prev["Previous Hidden State h_(t-1)"] --> GRU
    
    GRU --> Y["Output y_t"]
    GRU --> H["New Hidden State h_t"]
    
    H -- "To next time step" --> H_prev
    
    subgraph "GRU Internal Structure"
        Z["Update Gate"]
        R["Reset Gate"]
        H_tilde["Candidate Hidden State"]
    end
```

Sources:
- chapter2/2.5-rnn.ipynb:235-241
- chapter2/2.5-rnn.ipynb:242-261

### BPTT (Backpropagation Through Time)
Training RNNs requires unrolling the network through time and applying backpropagation, known as BPTT.

```mermaid
graph LR
    X1["x_1"] --> RNN1["RNN"]
    H0["h_0"] --> RNN1
    RNN1 --> Y1["y_1"]
    RNN1 --> H1["h_1"]
    
    X2["x_2"] --> RNN2["RNN"]
    H1 --> RNN2
    RNN2 --> Y2["y_2"]
    RNN2 --> H2["h_2"]
    
    X3["x_3"] --> RNN3["RNN"]
    H2 --> RNN3
    RNN3 --> Y3["y_3"]
    RNN3 --> H3["h_3"]
    
    Y1 -- "Error" --> L1["Loss_1"]
    Y2 -- "Error" --> L2["Loss_2"]
    Y3 -- "Error" --> L3["Loss_3"]
    
    L1 -- "Backprop" --> RNN1
    L2 -- "Backprop" --> RNN2
    L3 -- "Backprop" --> RNN3
```

Sources:
- chapter2/2.5-rnn.ipynb:267-277

### Word Embeddings in RNNs
For NLP tasks, word embeddings convert discrete words into continuous vector representations.

```mermaid
graph LR
    Words["Word Tokens"] --> Embedding["nn.Embedding Layer"]
    Embedding --> Vectors["Word Vectors"]
    Vectors --> RNN["RNN/LSTM/GRU"]
```

Sources:
- chapter2/2.5-rnn.ipynb:284-297
- chapter2/2.5-rnn.ipynb:298-319

### RNN Applications and Techniques

| RNN Technique | Purpose | Used In |
|---------------|---------|---------|
| Word Embedding | Convert words to vectors | NLP tasks |
| Beam Search | Efficient sequence decoding | Machine translation, text generation |
| Attention Mechanism | Focus on relevant parts of input | Machine translation, image captioning |
| Bidirectional RNNs | Process sequences in both directions | Named entity recognition, POS tagging |

Sources:
- chapter2/2.5-rnn.ipynb:41-56
- chapter2/2.5-rnn.ipynb:327-349

## Implementation in PyTorch

PyTorch provides built-in modules for all major neural network architectures:

### CNN Implementation

```python
# Basic CNN blocks
conv_layer = nn.Conv2d(in_channels, out_channels, kernel_size)
pooling = nn.MaxPool2d(kernel_size, stride)
activation = nn.ReLU()
batch_norm = nn.BatchNorm2d(num_features)
dropout = nn.Dropout(p=0.5)
fully_connected = nn.Linear(in_features, out_features)

# Pre-trained models
alexnet = torchvision.models.alexnet(pretrained=True)
vgg16 = torchvision.models.vgg16(pretrained=True)
inception = torchvision.models.inception_v3(pretrained=True)
resnet = torchvision.models.resnet50(pretrained=True)
```

### RNN Implementation

```python
# Basic RNN modules
rnn = nn.RNN(input_size, hidden_size, num_layers)
lstm = nn.LSTM(input_size, hidden_size, num_layers)
gru = nn.GRU(input_size, hidden_size, num_layers)
embedding = nn.Embedding(num_embeddings, embedding_dim)

# Example usage
output, hidden = rnn(input_sequence, initial_hidden)
output, (hidden, cell) = lstm(input_sequence, (initial_hidden, initial_cell))
output, hidden = gru(input_sequence, initial_hidden)
```

Sources:
- chapter2/2.4-cnn.ipynb:135-190
- chapter2/2.5-rnn.ipynb:84-104
- chapter2/2.5-rnn.ipynb:207-229
- chapter2/2.5-rnn.ipynb:242-261

## Architecture Selection Guide

```mermaid
flowchart TD
    Start["Task Identification"] --> DataType{"What type of data?"}
    
    DataType -- "Images/Spatial Data" --> CNN["Use CNN"]
    DataType -- "Sequential Data" --> RNN["Use RNN/LSTM/GRU"]
    DataType -- "Tabular Data" --> MLP["Use MLP"]
    
    CNN --> CNNChoice{"Requirements?"}
    CNNChoice -- "Simple task\n(digit recognition)" --> LeNet["LeNet or simple CNN"]
    CNNChoice -- "Complex task\n(large-scale classification)" --> Complex["Deeper architectures\n(ResNet, VGG)"]
    CNNChoice -- "Limited compute\nbut high accuracy" --> Efficient["Efficient architectures\n(MobileNet, EfficientNet)"]
    
    RNN --> RNNChoice{"Memory requirements?"}
    RNNChoice -- "Short sequences" --> SimpleRNN["Simple RNN"]
    RNNChoice -- "Long dependencies" --> LSTM_GRU["LSTM or GRU"]
    RNNChoice -- "Bidirectional context" --> BiRNN["Bidirectional RNN/LSTM"]
```

Sources:
- chapter2/2.4-cnn.ipynb
- chapter2/2.5-rnn.ipynb:41-56

## Conclusion

Neural network architectures have evolved dramatically over time, with specialized designs for different types of data and tasks. CNNs excel at spatial data like images, while RNNs handle sequential data effectively. Understanding the strengths and weaknesses of each architecture is crucial for selecting the right approach for a specific problem.

For detailed implementations of specific architectures, refer to the subsequent sections:
- [Convolutional Neural Networks (CNNs)](#3.1) for spatial data processing
- [Recurrent Neural Networks (RNNs)](#3.2) for sequential data processing

PyTorch provides comprehensive support for all these architectures through its neural network modules, making implementation straightforward while allowing flexibility for customization.

---

