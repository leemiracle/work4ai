<!-- source: DeepWiki mcp.deepwiki.com · repo aymericdamien/TensorFlow-Examples · page 2 Prerequisites and Getting Started · fetched 2026-11-19 -->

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

