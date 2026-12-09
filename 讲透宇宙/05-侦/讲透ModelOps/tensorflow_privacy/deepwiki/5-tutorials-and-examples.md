<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/privacy · page 5 Tutorials and Examples · fetched 2026-11-28 -->

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [WORKSPACE](WORKSPACE)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tensorflow_privacy/version.py](tensorflow_privacy/version.py)
- [tutorials/mnist_dpsgd_tutorial.py](tutorials/mnist_dpsgd_tutorial.py)
- [tutorials/mnist_dpsgd_tutorial_eager.py](tutorials/mnist_dpsgd_tutorial_eager.py)
- [tutorials/mnist_dpsgd_tutorial_keras.py](tutorials/mnist_dpsgd_tutorial_keras.py)
- [tutorials/mnist_dpsgd_tutorial_keras_model.py](tutorials/mnist_dpsgd_tutorial_keras_model.py)
- [tutorials/walkthrough/README.md](tutorials/walkthrough/README.md)

</details>



This page provides an overview of the available tutorials and examples in the TensorFlow Privacy repository. These educational resources demonstrate how to implement, train, and evaluate machine learning models with differential privacy guarantees using the TensorFlow Privacy library. For information about the theoretical aspects of differential privacy in machine learning, see [TensorFlow Privacy Overview](#1).

## Purpose and Scope

The tutorials and examples are designed to:

1. Introduce practical implementations of differentially private training techniques
2. Demonstrate how to measure privacy guarantees
3. Show how to integrate differential privacy with existing TensorFlow/Keras models
4. Provide a foundation for users to adapt these techniques to their own datasets and models

Sources: [README.md:83-96](), [tutorials/walkthrough/README.md:1-47]()

## Available Tutorials

TensorFlow Privacy provides several tutorials with different approaches to implementing differential privacy in machine learning models. The main tutorials focus on training a convolutional neural network on the MNIST dataset with different TensorFlow APIs.

```mermaid
flowchart TD
    subgraph "Tutorial Structure"
        Start["Start Here"] --> Walkthrough["Detailed Walkthrough<br>General DP Concepts"]
        Start --> MNIST_Basic["Basic MNIST Tutorial<br>TF Estimator API"]
        Start --> MNIST_Keras["MNIST with Keras<br>High-level API"]
        Start --> MNIST_Eager["MNIST with Eager Execution<br>Low-level API"]
        Start --> MNIST_KerasModel["MNIST with DP-Keras Model<br>Integrated Model Approach"]
        
        Walkthrough --> MNIST_Basic
        MNIST_Basic --> MNIST_Keras
        MNIST_Keras --> MNIST_KerasModel
        MNIST_Keras --> MNIST_Eager
    end
```

### Tutorial Comparison

Each tutorial demonstrates different aspects of privacy-preserving machine learning:

| Tutorial | API Style | Features | Best For |
|----------|-----------|----------|----------|
| Walkthrough | N/A | Conceptual introduction to DP-SGD | Beginners to differential privacy |
| mnist_dpsgd_tutorial.py | TF Estimator | Basic DP-SGD implementation | TensorFlow 1.x users |
| mnist_dpsgd_tutorial_keras.py | Keras Optimizer | Higher-level API | TensorFlow 2.x users |
| mnist_dpsgd_tutorial_eager.py | Eager Execution | Fine-grained control | Advanced users |
| mnist_dpsgd_tutorial_keras_model.py | DP Keras Model | Integrated privacy | Production applications |

Sources: [mnist_dpsgd_tutorial.py](), [mnist_dpsgd_tutorial_keras.py](), [mnist_dpsgd_tutorial_eager.py](), [mnist_dpsgd_tutorial_keras_model.py]()

## Detailed Walkthrough

The detailed walkthrough in the `tutorials/walkthrough` directory provides a comprehensive introduction to differential privacy concepts and their application in TensorFlow. This tutorial explains:

1. Fundamentals of differential privacy in machine learning
2. How DP-SGD (Differentially Private Stochastic Gradient Descent) works
3. Implementation details using TensorFlow Privacy
4. How to measure privacy guarantees

The walkthrough is an excellent starting point for users new to differential privacy and provides the theoretical foundation for the practical implementations in the other tutorials.

Sources: [tutorials/walkthrough/README.md:1-47]()

## MNIST with DP-SGD Tutorial

The core tutorial in TensorFlow Privacy demonstrates how to train a convolutional neural network on the MNIST dataset using DP-SGD. This tutorial is implemented in several variants, each using different TensorFlow APIs.

### Basic Implementation with TF Estimator API

The `mnist_dpsgd_tutorial.py` file demonstrates training with DP-SGD using the TensorFlow Estimator API. Key components include:

1. A CNN model defined for digit classification
2. Implementation of DP-SGD optimization
3. Privacy accounting to measure the epsilon value achieved

```mermaid
flowchart TB
    subgraph "MNIST DP-SGD Training Pipeline"
        data["MNIST Dataset"] --> input_fn["make_input_fn()"]
        input_fn --> Estimator["tf_estimator.Estimator"]
        
        subgraph "Model Function"
            model["CNN Model"] --> loss["vector_loss<br>Cross Entropy"]
            loss --> optimizer["DPGradientDescentGaussianOptimizer"]
            optimizer --> train_op["train_op"]
        end
        
        Estimator --> training["Training Loop"]
        training --> evaluation["Evaluation"]
        evaluation --> privacy["Compute Privacy Budget<br>compute_dp_sgd_privacy()"]
    end
```

Key parameters that control the privacy-utility tradeoff:

- `l2_norm_clip`: Maximum L2 norm of per-example gradients
- `noise_multiplier`: Amount of noise added to gradients
- `microbatches`: Number of microbatches per minibatch
- `learning_rate`: Learning rate for the optimizer
- `batch_size`: Size of training batches
- `epochs`: Number of training epochs

The tutorial also demonstrates how to compute the privacy guarantee (epsilon) achieved during training.

Sources: [mnist_dpsgd_tutorial.py:14-134]()

### Keras Implementation

For TensorFlow 2.x users, the `mnist_dpsgd_tutorial_keras.py` file demonstrates how to use differential privacy with the Keras API. This approach offers a more high-level interface:

```mermaid
sequenceDiagram
    participant User
    participant Model as "Keras Sequential Model"
    participant Optimizer as "DPKerasSGDOptimizer"
    participant DataLoader as "MNIST Data Loader"
    participant PrivacyAccounting as "DP Accounting"
    
    User->>DataLoader: load_mnist()
    DataLoader->>User: train_data, train_labels, test_data, test_labels
    User->>Model: Define CNN layers
    User->>Optimizer: Create with privacy parameters<br>(l2_norm_clip, noise_multiplier, microbatches)
    User->>Model: model.compile(optimizer=Optimizer, loss=loss)
    User->>Model: model.fit(training_data, epochs, batch_size)
    Model->>Optimizer: Process batches with DP
    User->>PrivacyAccounting: compute_epsilon(steps)
    PrivacyAccounting->>User: epsilon value
```

This implementation uses:
- `tf.keras.Sequential` model definition
- `DPKerasSGDOptimizer` for privacy-preserving training
- Categorical cross-entropy loss without reduction (to maintain per-example loss values)
- Privacy accounting with RDP Accountant

Sources: [mnist_dpsgd_tutorial_keras.py:14-146]()

### Eager Execution Implementation

For users who need more fine-grained control, the `mnist_dpsgd_tutorial_eager.py` file demonstrates how to use DP-SGD with TensorFlow's eager execution mode. This implementation:

1. Explicitly defines the gradient computation and application
2. Provides direct access to the gradient manipulation steps
3. Shows the lower-level implementation details of DP-SGD

Sources: [mnist_dpsgd_tutorial_eager.py:14-148]()

### DP Keras Model Implementation

The `mnist_dpsgd_tutorial_keras_model.py` file demonstrates an alternative approach using the `DPSequential` model from TensorFlow Privacy, which integrates differential privacy directly into the model:

```python
model = DPSequential(
    l2_norm_clip=FLAGS.l2_norm_clip,
    noise_multiplier=FLAGS.noise_multiplier,
    num_microbatches=FLAGS.microbatches,
    layers=layers,
)
```

This approach simplifies the implementation by handling the differential privacy mechanisms internally within the model, rather than through a custom optimizer.

Sources: [mnist_dpsgd_tutorial_keras_model.py:14-145]()

## Key Concepts Demonstrated in Tutorials

The tutorials collectively illustrate important concepts in differentially private machine learning:

### 1. Gradient Clipping and Noising

All tutorials demonstrate the two core modifications to standard SGD required for differential privacy:
- Gradient clipping to bound the influence of any single example
- Adding calibrated noise to the gradients to provide randomization

### 2. Privacy Accounting

The tutorials show how to compute privacy guarantees using privacy accounting techniques. This involves:
- Tracking the sampling probability
- Accounting for noise addition
- Computing the cumulative privacy expenditure (epsilon)

### 3. Microbatching

The concept of microbatching is demonstrated as a performance optimization technique for DP-SGD:
- Breaking minibatches into smaller microbatches
- Clipping gradients at the microbatch level
- Trading off performance and utility

## Running the Tutorials

To run any of the tutorials, you need to install TensorFlow Privacy:

```
pip install tensorflow-privacy
```

Or you can clone the repository and install it in editable mode:

```
git clone https://github.com/tensorflow/privacy
cd privacy
pip install -e .
```

Then you can run any tutorial with:

```
python tutorials/tutorial_file_name.py
```

For example, to run the basic MNIST tutorial:

```
python tutorials/mnist_dpsgd_tutorial.py --dpsgd=True --learning_rate=0.15 --noise_multiplier=1.1 --l2_norm_clip=1.0
```

Sources: [README.md:40-61](), [mnist_dpsgd_tutorial.py:27-39]()

## Recommended Parameters

Based on the tutorials, the following parameters provide a good starting point for training with differential privacy:

| Parameter | Recommended Value | Impact |
|-----------|------------------|--------|
| learning_rate | 0.15-0.25 | Controls step size in optimization |
| noise_multiplier | 0.1-1.3 | Higher values provide stronger privacy but may reduce accuracy |
| l2_norm_clip | 1.0-1.5 | Bounds the influence of individual examples |
| batch_size | 250-256 | Affects both training stability and privacy accounting |
| microbatches | Same as batch_size | When set to batch_size, provides per-example clipping |
| epochs | 15-60 | More epochs generally improve accuracy but increase privacy cost |

Sources: [mnist_dpsgd_tutorial.py:27-39](), [mnist_dpsgd_tutorial_keras.py:25-37](), [tutorials/walkthrough/README.md:290-297]()

## Privacy-Utility Tradeoff

The tutorials demonstrate the fundamental privacy-utility tradeoff in differentially private machine learning:

```mermaid
graph LR
    subgraph "Privacy-Utility Tradeoff"
        H["Higher Noise Multiplier"] --> S1["Stronger Privacy Guarantee<br>(Lower ε)"]
        H --> W1["Lower Model Accuracy"]
        
        L["Lower Noise Multiplier"] --> W2["Weaker Privacy Guarantee<br>(Higher ε)"]
        L --> S2["Higher Model Accuracy"]
        
        M["More Training Epochs"] --> W3["Weaker Privacy Guarantee<br>(Higher ε)"]
        M --> S3["Higher Model Accuracy"]
    end
```

The tutorials allow users to experiment with different parameter settings to find the right balance between privacy and utility for their specific use case.

Sources: [tutorials/walkthrough/README.md:321-330]()

## Interpreting Privacy Guarantees

The tutorials demonstrate how to compute and interpret the privacy guarantee (epsilon value) achieved during training:

1. A lower epsilon value indicates stronger privacy protection
2. Typical target values range from ε ≈ 1 (very strong privacy) to ε ≈ 10 (weaker privacy)
3. The delta parameter is typically set to be less than the inverse of the training set size

The computed epsilon value represents the worst-case privacy guarantee under the differential privacy definition.

Sources: [tutorials/walkthrough/README.md:367-380](), [mnist_dpsgd_tutorial.py:123-126]()

## Next Steps

After working through these tutorials, users can:

1. Apply the techniques to their own datasets and models
2. Experiment with different privacy parameter settings
3. Explore advanced techniques such as adaptive clipping and tree aggregation, covered in [Advanced Training Techniques](#5.2)
4. Learn about evaluating privacy properties with [Membership Inference Attacks](#4.1)

Sources: [README.md:83-96]()

---

