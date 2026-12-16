# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

ML-From-Scratch is a comprehensive collection of machine learning algorithms implemented in Python without relying on high-level machine learning libraries. The repository focuses on transparency and accessibility of implementation rather than computational efficiency, making it an educational resource for understanding the inner workings of fundamental machine learning algorithms.

This overview document introduces the repository structure, implementation approach, and the types of algorithms included. For detailed information about specific implementation categories, please refer to their respective wiki pages.

Sources: [README.md:3-7]()

## Repository Organization

The repository is organized into four main categories of machine learning algorithms, plus utility functions that support these implementations.

```mermaid
graph TD
    A["ML-From-Scratch Repository"] --> B["Supervised Learning"]
    A --> C["Unsupervised Learning"]
    A --> D["Reinforcement Learning"]
    A --> E["Deep Learning"]
    A --> F["Utilities"]
    
    B --> B1["Regression Models"]
    B --> B2["Classification Models"]
    B --> B3["Ensemble Methods"]
    B --> B4["Neural Networks"]
    
    C --> C1["Clustering"]
    C --> C2["Dimensionality Reduction"]
    C --> C3["Association Analysis"]
    C --> C4["Generative Models"]
    
    D --> D1["Deep Q-Network"]
    
    E --> E1["Neural Network Base"]
    E --> E2["Layers"]
    E --> E3["Loss Functions"]
    E --> E4["Activation Functions"]
    
    F --> F1["Data Operations"]
    F --> F2["Math Utilities"]
```

Diagram: Repository Structure

Sources: [README.md:269-329]()

## Implementation Categories

### Supervised Learning

The supervised learning section contains algorithms that learn from labeled data, including:

| Category | Implementations |
|----------|----------------|
| Regression | Linear Regression, Polynomial Regression, Ridge/Lasso/ElasticNet, Bayesian Regression |
| Classification | Logistic Regression, K-Nearest Neighbors, Naive Bayes, Decision Trees, Support Vector Machine, Perceptron, Linear Discriminant Analysis |
| Ensemble Methods | Random Forest, Gradient Boosting, XGBoost, AdaBoost |
| Neural Networks | Multilayer Perceptron, Neuroevolution |

For detailed explanations, see [Supervised Learning](#3).

Sources: [README.md:270-291]()

### Unsupervised Learning

The unsupervised learning section includes algorithms that find patterns in unlabeled data:

| Category | Implementations |
|----------|----------------|
| Clustering | K-Means, DBSCAN, Partitioning Around Medoids |
| Dimensionality Reduction | Principal Component Analysis |
| Association Analysis | Apriori, FP-Growth |
| Generative Models | Autoencoder, Generative Adversarial Network, Restricted Boltzmann Machine |
| Other | Genetic Algorithm, Gaussian Mixture Model |

For detailed explanations, see [Unsupervised Learning](#4).

Sources: [README.md:293-305]()

### Reinforcement Learning

The reinforcement learning section contains implementations of algorithms that learn through interaction with an environment:

| Implementation | Description |
|----------------|-------------|
| Deep Q-Network | An implementation of deep Q-learning for solving reinforcement learning problems |

For detailed explanations, see [Reinforcement Learning](#5).

Sources: [README.md:306-307]()

### Deep Learning

The deep learning section provides a custom implementation of a neural network framework including:

| Component | Description |
|-----------|-------------|
| Neural Network | Base implementation for creating and training neural networks |
| Layers | Various layer types including Dense, Convolutional, RNN, Pooling, etc. |
| Activation Functions | Implementation of common activation functions |
| Model Types | Implementations of CNN, MLP, and RNN architectures |

For detailed explanations, see [Deep Learning Framework](#6).

Sources: [README.md:309-328]()

## Implementation Approach

```mermaid
flowchart LR
    subgraph "Implementation Philosophy"
        A["Mathematical Foundation"] --> B["NumPy-Based Implementation"]
        B --> C["Scikit-learn-like API"]
        C --> D["Example Usage"]
    end
```

Diagram: Implementation Approach

Each algorithm in ML-From-Scratch follows a similar implementation pattern:
1. **Mathematical Foundation**: Implementations are based on the core mathematical principles of each algorithm
2. **NumPy-Based**: Algorithms use NumPy for numerical operations but avoid higher-level ML libraries
3. **Consistent API**: Most implementations follow a scikit-learn-like API with `fit()` and `predict()` methods
4. **Example Scripts**: Each implementation includes example usage to demonstrate practical application

Sources: [README.md:3-7](), [README.md:36-267]()

## Code Structure and Components

```mermaid
graph TD
    subgraph "Code Organization"
        A["mlfromscratch/"] --> B["supervised_learning/"]
        A --> C["unsupervised_learning/"]
        A --> D["reinforcement_learning/"]
        A --> E["deep_learning/"]
        A --> F["utils/"]
        A --> G["examples/"]
    end
```

Diagram: Code Structure

The repository's Python package `mlfromscratch` contains the following main components:

1. **Algorithm Implementations**: Organized by learning paradigm in their respective directories
2. **Utility Functions**: Common functions for data manipulation and mathematical operations
3. **Example Scripts**: Demonstrations of how to use each implementation

Sources: [README.md:31-35]()

## Examples and Usage

The repository includes examples for each algorithm implementation. These examples demonstrate:

1. **Data Loading and Preprocessing**: How to prepare data for the algorithm
2. **Model Initialization and Training**: How to create and train models
3. **Evaluation and Visualization**: How to assess performance and visualize results

Here is the typical workflow for using the implementations:

```mermaid
flowchart TD
    A["Load Data"] --> B["Preprocess Data"]
    B --> C["Initialize Model"]
    C --> D["Train Model"]
    D --> E["Make Predictions"]
    E --> F["Evaluate Performance"]
    F --> G["Visualize Results"]
```

Diagram: Typical Usage Workflow

For detailed usage examples, see [Example Usage](#8).

Sources: [README.md:36-267]()

## Installation

The repository can be installed as a Python package using the following commands:

```
git clone https://github.com/eriklindernoren/ML-From-Scratch
cd ML-From-Scratch
python setup.py install
```

For detailed installation instructions and requirements, see [Installation and Requirements](#9).

Sources: [README.md:31-35]()

## Learning Path

For those new to machine learning or the repository, the following learning path is recommended:

1. Start with simple regression and classification algorithms in the supervised learning section
2. Explore clustering and dimensionality reduction in the unsupervised learning section
3. Study the neural network implementation and deep learning components
4. Examine more complex implementations like ensemble methods and generative models
5. Experiment with reinforcement learning implementations

This progression allows for a gradual understanding of concepts, from fundamental principles to more advanced techniques.

Sources: [README.md:269-329]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mlfromscratch/deep_learning/loss_functions.py](mlfromscratch/deep_learning/loss_functions.py)
- [mlfromscratch/deep_learning/neural_network.py](mlfromscratch/deep_learning/neural_network.py)
- [mlfromscratch/examples/perceptron.py](mlfromscratch/examples/perceptron.py)

</details>



This page describes the high-level design and architecture of the ML-From-Scratch library, including how different components interact to create a coherent system. For details about specific algorithm implementations, see the respective pages for [Supervised Learning](#3), [Unsupervised Learning](#4), and [Reinforcement Learning](#5).

## Overview

ML-From-Scratch is designed with a focus on transparency and education rather than computational efficiency. The architecture follows key principles:

1. **Modularity**: Each algorithm is implemented independently
2. **Educational Clarity**: Implementations prioritize readability over optimization
3. **Consistent API**: Most algorithms follow a scikit-learn-like interface with `fit()` and `predict()` methods
4. **Structured Organization**: The codebase is organized by machine learning paradigms

Sources: [README.md:3-7]()

## Repository Organization

The repository is structured according to machine learning paradigms:

```mermaid
graph TD
    A["ML-From-Scratch"] --> B["supervised_learning"]
    A --> C["unsupervised_learning"]
    A --> D["reinforcement_learning"]
    A --> E["deep_learning"]
    A --> F["utils"]
    A --> G["examples"]
    
    B --> B1["Regression Models"]
    B --> B2["Classification Models"]
    B --> B3["Ensemble Methods"]
    
    C --> C1["Clustering"]
    C --> C2["Dimensionality Reduction"]
    C --> C3["Association Analysis"]
    C --> C4["Generative Models"]
    
    D --> D1["Deep Q-Network"]
    
    E --> E1["neural_network.py"]
    E --> E2["layers.py"]
    E --> E3["loss_functions.py"]
    E --> E4["activation_functions.py"]
```

Sources: [README.md:269-329]()

## Core Components

The library is built around several core components that interact to implement various machine learning algorithms:

```mermaid
graph LR
    A["NeuralNetwork Class"] --> B["Layers"]
    A --> C["Loss Functions"]
    A --> D["Optimizers"]
    
    E["Algorithm Implementations"] --> A
    E --> F["Utils"]
    
    G["Example Scripts"] --> E
    G --> F
```

Sources: [mlfromscratch/deep_learning/neural_network.py:9-124](), [mlfromscratch/deep_learning/loss_functions.py:6-41]()

### Neural Network Framework

The central component of the library architecture is the `NeuralNetwork` class, which serves as the foundation for deep learning and many other algorithms. This class manages layers, forward/backward propagation, and the training process.

```mermaid
flowchart TD
    A["NeuralNetwork"] --> B["_forward_pass()"]
    A --> C["_backward_pass()"]
    A --> D["add()"]
    A --> E["fit()"]
    A --> F["predict()"]
    
    B --> B1["Layer 1.forward_pass()"]
    B1 --> B2["Layer 2.forward_pass()"]
    B2 --> B3["..."]
    B3 --> B4["Layer n.forward_pass()"]
    
    C --> C1["Layer n.backward_pass()"]
    C1 --> C2["..."]
    C2 --> C3["Layer 2.backward_pass()"]
    C3 --> C4["Layer 1.backward_pass()"]
```

Sources: [mlfromscratch/deep_learning/neural_network.py:9-124]()

Key methods in the `NeuralNetwork` class:
- `add()`: Adds a layer to the network
- `_forward_pass()`: Propagates input data through all layers
- `_backward_pass()`: Propagates gradients backward to update weights
- `train_on_batch()`: Performs a single gradient update on a batch
- `fit()`: Trains the model through multiple epochs
- `predict()`: Generates predictions with the trained model

### Loss Functions

Loss functions measure model performance and provide gradients for optimization:

```mermaid
graph TD
    A["Loss"] --> B["loss()"]
    A --> C["gradient()"]
    A --> D["acc()"]
    
    E["SquareLoss"] --> A
    F["CrossEntropy"] --> A
```

Sources: [mlfromscratch/deep_learning/loss_functions.py:6-41]()

The base `Loss` class defines the interface, and specific implementations like `SquareLoss` (for regression) and `CrossEntropy` (for classification) provide the actual calculations.

### Layers

Layers are the building blocks of neural networks. Each layer implements:
- `forward_pass()`: Transforms input data
- `backward_pass()`: Computes gradients and updates parameters

The library includes various layer types:
- Dense (Fully-Connected)
- Convolutional
- Pooling (Max and Average)
- Recurrent
- Batch Normalization
- Dropout
- Reshape/Flatten

Sources: [README.md:311-324]()

## Data Flow Architecture

The data flow in ML-From-Scratch follows a typical machine learning workflow:

```mermaid
flowchart LR
    A["Data Input"] --> B["Preprocessing"]
    B --> C["Model Initialization"]
    C --> D["Training"]
    D --> E["Evaluation"]
    E --> F["Prediction"]
    
    subgraph "Training Process"
        G["Forward Pass"] --> H["Loss Calculation"]
        H --> I["Backward Pass"]
        I --> J["Parameter Update"]
        J --> G
    end
    
    D --> G
```

Sources: [mlfromscratch/examples/perceptron.py:13-35](), [mlfromscratch/deep_learning/neural_network.py:73-88]()

### Example Data Flow Implementation

The perceptron example demonstrates this flow:
1. Load and preprocess data
2. Initialize the model with hyperparameters
3. Train the model (`fit()`)
4. Make predictions and evaluate performance

## Component Interactions

All components interact in a consistent pattern:

```mermaid
graph TD
    A["Example Script"] --> B["Algorithm Implementation"]
    B --> C["NeuralNetwork"]
    B --> D["Utils"]
    
    C --> E["Layers"]
    C --> F["Loss Functions"]
    C --> G["Optimizers"]
```

Sources: [mlfromscratch/examples/perceptron.py:1-42]()

## Class Structure and Hierarchy

The library follows a consistent class structure that encourages extensibility:

| Component | Base Class | Common Methods | Examples |
|-----------|------------|----------------|----------|
| Algorithms | Varies by type | `fit()`, `predict()` | `Perceptron`, `LinearRegression` |
| Neural Network | `NeuralNetwork` | `add()`, `fit()`, `predict()` | - |
| Layers | Layer (implicit) | `forward_pass()`, `backward_pass()` | `Dense`, `Dropout` |
| Loss Functions | `Loss` | `loss()`, `gradient()` | `SquareLoss`, `CrossEntropy` |

Sources: [mlfromscratch/deep_learning/neural_network.py:9-124](), [mlfromscratch/deep_learning/loss_functions.py:6-41]()

## Design for Extensibility

The modular architecture makes it straightforward to extend the library with new components:

1. **New algorithms**: Implement with consistent API methods (`fit()`, `predict()`)
2. **New layers**: Implement `forward_pass()` and `backward_pass()` methods
3. **New loss functions**: Extend the `Loss` class with specific implementations
4. **New optimizers**: Create new optimizer classes for different update rules

## Example Usage Architecture

The typical usage pattern bridges the library architecture to practical applications:

```mermaid
flowchart TD
    A["Import ML Algorithm"] --> B["Import Utils"]
    A --> C["Load Data"]
    B --> C
    C --> D["Preprocess Data"]
    D --> E["Initialize Model"]
    E --> F["Train Model"]
    F --> G["Make Predictions"]
    G --> H["Evaluate Results"]
    H --> I["Visualize Outcomes"]
```

Sources: [mlfromscratch/examples/perceptron.py:1-42]()

## Summary

The ML-From-Scratch architecture prioritizes educational clarity through:
- Clean separation of concerns across components
- Consistent APIs inspired by scikit-learn
- Transparent implementation of algorithms
- Modular design that makes extensions straightforward

This architecture enables users to understand machine learning algorithms by examining straightforward implementations that highlight the core mathematical and computational principles, rather than optimizing for performance.

Sources: [README.md:3-7](), [mlfromscratch/deep_learning/neural_network.py:9-124]()

---

# Page: Supervised Learning

# Supervised Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mlfromscratch/supervised_learning/__init__.py](mlfromscratch/supervised_learning/__init__.py)

</details>



## Purpose and Scope

This document provides an overview of the supervised learning algorithms implemented in the ML-From-Scratch repository. Supervised learning is a machine learning paradigm where models are trained on labeled data to make predictions on unseen data. This page covers the high-level organization, common interfaces, and relationships between different supervised learning algorithms in the codebase.

For detailed information about specific algorithm categories, see:
- [Regression Models](#3.1)
- [Classification Models](#3.2)
- [Ensemble Methods](#3.3)
- [Neural Network Models](#3.4)

For other learning paradigms, see:
- [Unsupervised Learning](#4)
- [Reinforcement Learning](#5)
- [Deep Learning Framework](#6)

Sources: [README.md:270-291](), [mlfromscratch/supervised_learning/__init__.py:1-17]()

## Supervised Learning Overview

Supervised learning models learn a mapping function from input variables (X) to output variables (y) using labeled training data. The goal is to approximate this function so well that when new input data is encountered, the model can predict the output variables accurately.

### Supervised Learning Process

```mermaid
flowchart LR
    A["Training Data\n(X, y)"] --> B["Data Preprocessing"]
    B --> C["Training Process"]
    C --> D["Model"]
    E["Test Data\n(X_test)"] --> F["Prediction"]
    D --> F
    F --> G["Predictions\n(y_pred)"]
    H["Actual Values\n(y_test)"] --> I["Evaluation"]
    G --> I
    I --> J["Performance Metrics"]
```

Sources: [README.md:4-7]()

### Types of Supervised Learning in ML-From-Scratch

The supervised learning algorithms in this repository can be categorized into four main groups:

```mermaid
graph TD
    A["Supervised Learning Algorithms"] --> B["Regression Models"]
    A --> C["Classification Models"]
    A --> D["Ensemble Methods"]
    A --> E["Neural Network Models"]
    
    B --> B1["LinearRegression"]
    B --> B2["PolynomialRegression"]
    B --> B3["RidgeRegression"]
    B --> B4["LassoRegression"]
    B --> B5["ElasticNet"]
    B --> B6["BayesianRegression"]
    
    C --> C1["LogisticRegression"]
    C --> C2["KNN"]
    C --> C3["NaiveBayes"] 
    C --> C4["ClassificationTree"]
    C --> C5["SupportVectorMachine"]
    C --> C6["Perceptron"]
    C --> C7["LDA"]
    C --> C8["MultiClassLDA"]
    
    D --> D1["RandomForest"]
    D --> D2["GradientBoosting"]
    D --> D3["XGBoost"]
    D --> D4["Adaboost"]
    
    E --> E1["Neuroevolution"]
    E --> E2["ParticleSwarmOptimizedNN"]
```

Sources: [mlfromscratch/supervised_learning/__init__.py:1-17](), [README.md:270-291]()

## Common Interface Pattern

Most supervised learning algorithms in this repository follow a scikit-learn inspired API with common methods such as `fit()`, `predict()`, and occasionally `score()`. This consistent interface makes it easier to use and swap different algorithms.

```mermaid
classDiagram
    class "SupervisedModel" {
        +fit(X, y)
        +predict(X)
        +score(X, y)
    }
    
    class "RegressionModel" {
        +predict(X): continuous values
    }
    
    class "ClassificationModel" {
        +predict(X): discrete classes
        +predict_proba(X)?: probabilities
    }
    
    class "LinearRegression" {
        +w: weights
        +b: bias
    }
    
    class "LogisticRegression" {
        +w: weights
        +b: bias
    }
    
    SupervisedModel <|-- RegressionModel
    SupervisedModel <|-- ClassificationModel
    RegressionModel <|-- LinearRegression
    ClassificationModel <|-- LogisticRegression
```

Sources: [README.md:4-7]()

## Algorithm Categories in Detail

### Regression Models

Regression models predict continuous values and are used for tasks like price prediction, time series forecasting, and quantitative analysis.

| Algorithm | Description | File Path |
|-----------|-------------|-----------|
| Linear Regression | Predicts target using linear combination of features | mlfromscratch/supervised_learning/regression.py |
| Polynomial Regression | Extends linear regression with polynomial features | mlfromscratch/supervised_learning/regression.py |
| Ridge Regression | Linear regression with L2 regularization | mlfromscratch/supervised_learning/regression.py |
| Lasso Regression | Linear regression with L1 regularization | mlfromscratch/supervised_learning/regression.py |
| Elastic Net | Combines L1 and L2 regularization | mlfromscratch/supervised_learning/regression.py |
| Bayesian Regression | Applies Bayesian inference to regression | mlfromscratch/supervised_learning/bayesian_regression.py |

Sources: [README.md:272-279](), [mlfromscratch/supervised_learning/__init__.py:7-8]()

### Classification Models

Classification models predict discrete class labels and are used for tasks like spam detection, sentiment analysis, and medical diagnosis.

| Algorithm | Description | File Path |
|-----------|-------------|-----------|
| Logistic Regression | Linear model with sigmoid function for binary classification | mlfromscratch/supervised_learning/logistic_regression.py |
| K-Nearest Neighbors | Classifies based on the closest training examples | mlfromscratch/supervised_learning/k_nearest_neighbors.py |
| Naive Bayes | Applies Bayes theorem with naive independence assumptions | mlfromscratch/supervised_learning/naive_bayes.py |
| Decision Tree | Tree-like model of decisions | mlfromscratch/supervised_learning/decision_tree.py |
| Support Vector Machine | Finds optimal hyperplane to separate classes | mlfromscratch/supervised_learning/support_vector_machine.py |
| Perceptron | Basic neural network unit for linear classification | mlfromscratch/supervised_learning/perceptron.py |
| LDA | Linear classifier using class-conditional densities | mlfromscratch/supervised_learning/linear_discriminant_analysis.py |
| Multi-class LDA | Extension of LDA for multiple classes | mlfromscratch/supervised_learning/multi_class_lda.py |

Sources: [README.md:273-283](), [mlfromscratch/supervised_learning/__init__.py:3-13]()

### Ensemble Methods

Ensemble methods combine multiple models to improve performance and robustness.

| Algorithm | Description | File Path |
|-----------|-------------|-----------|
| Random Forest | Ensemble of decision trees | mlfromscratch/supervised_learning/random_forest.py |
| Gradient Boosting | Ensemble technique building models sequentially | mlfromscratch/supervised_learning/gradient_boosting.py |
| XGBoost | Optimized gradient boosting implementation | mlfromscratch/supervised_learning/xgboost.py |
| AdaBoost | Adaptive boosting algorithm | mlfromscratch/supervised_learning/adaboost.py |

Sources: [README.md:271-290](), [mlfromscratch/supervised_learning/__init__.py:1-15]()

### Neural Network Models

Neural network models used in supervised learning context.

| Algorithm | Description | File Path |
|-----------|-------------|-----------|
| Neuroevolution | Evolutionary algorithm to optimize neural networks | mlfromscratch/supervised_learning/neuroevolution.py |
| Particle Swarm Optimization | Optimization of neural networks using particle swarm | mlfromscratch/supervised_learning/particle_swarm_optimization.py |

Sources: [README.md:284-285](), [mlfromscratch/supervised_learning/__init__.py:16-17]()

## Algorithm Selection Guide

This diagram provides guidance on selecting the appropriate supervised learning algorithm based on your use case:

```mermaid
flowchart TD
    A["Problem Type?"] -->|"Continuous Output"| B["Regression"]
    A -->|"Discrete Classes"| C["Classification"]
    
    B -->|"Simple Linear Relationship"| B1["LinearRegression"]
    B -->|"Non-linear Relationship"| B2["PolynomialRegression"]
    B -->|"Overfitting Concern"| B3["RidgeRegression or\nLassoRegression"]
    B -->|"Both L1 & L2 Regularization"| B4["ElasticNet"]
    B -->|"Uncertainty Estimation"| B5["BayesianRegression"]
    
    C -->|"Binary & Linear Separable"| C1["LogisticRegression/Perceptron"]
    C -->|"Multi-class & Linear Separable"| C2["MultiClassLDA"]
    C -->|"Non-linear Decision Boundary"| C3["Decision Tree/SVM"]
    C -->|"Similar Examples Pattern"| C4["KNN"]
    C -->|"Text/High-dimensional Features"| C5["NaiveBayes"]
    
    D["Need Better Performance?"] -->|"Yes"| E["Ensemble Methods"]
    C -->|"Complex Problem"| D
    B -->|"Complex Problem"| D
    
    E -->|"Regression"| E1["GradientBoostingRegressor/XGBoost"]
    E -->|"Classification"| E2["RandomForest/AdaBoost"]
    
    F["Neural Network Approach?"] -->|"Evolutionary Optimization"| F1["Neuroevolution"]
    F -->|"Particle-based Optimization"| F2["ParticleSwarmOptimizedNN"]
    D -->|"Even More Complex"| F
```

Sources: [mlfromscratch/supervised_learning/__init__.py:1-17](), [README.md:270-291]()

## Implementation Structure and Code Organization

The supervised learning algorithms are organized in the repository as follows:

```mermaid
graph TD
    A["mlfromscratch/supervised_learning/"] --> B["__init__.py"]
    A --> C["regression.py"]
    A --> D["decision_tree.py"]
    A --> E["logistic_regression.py"]
    A --> F["naive_bayes.py"]
    A --> G["k_nearest_neighbors.py"]
    A --> H["random_forest.py"]
    A --> I["support_vector_machine.py"]
    A --> J["adaboost.py"]
    A --> K["gradient_boosting.py"]
    A --> L["xgboost.py"]
    A --> M["perceptron.py"]
    A --> N["bayesian_regression.py"]
    A --> O["linear_discriminant_analysis.py"]
    A --> P["multi_class_lda.py"]
    A --> Q["neuroevolution.py"]
    A --> R["particle_swarm_optimization.py"]
    
    B -->|"imports"| C
    B -->|"imports"| D
    B -->|"imports"| E
    B -->|"imports"| F
    B -->|"imports"| G
    B -->|"imports"| H
    B -->|"imports"| I
    B -->|"imports"| J
    B -->|"imports"| K
    B -->|"imports"| L
    B -->|"imports"| M
    B -->|"imports"| N
    B -->|"imports"| O
    B -->|"imports"| P
    B -->|"imports"| Q
    B -->|"imports"| R
```

Sources: [mlfromscratch/supervised_learning/__init__.py:1-17]()

## Example Usage Pattern

Most supervised learning models in this repository follow this typical usage pattern:

```python
# Import the model
from mlfromscratch.supervised_learning import RandomForest

# Create model instance with hyperparameters
model = RandomForest(n_estimators=100, max_depth=10)

# Train the model
model.fit(X_train, y_train)

# Make predictions
y_pred = model.predict(X_test)

# Evaluate performance
accuracy = np.mean(y_pred == y_test)
```

This consistent interface makes it easy to switch between different algorithms for experimentation.

Sources: [README.md:4-7]()

---

# Page: Regression Models

# Regression Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlfromscratch/examples/decision_tree_regressor.py](mlfromscratch/examples/decision_tree_regressor.py)
- [mlfromscratch/examples/gradient_boosting_regressor.py](mlfromscratch/examples/gradient_boosting_regressor.py)
- [mlfromscratch/examples/lasso_regression.py](mlfromscratch/examples/lasso_regression.py)
- [mlfromscratch/supervised_learning/bayesian_regression.py](mlfromscratch/supervised_learning/bayesian_regression.py)
- [mlfromscratch/supervised_learning/decision_tree.py](mlfromscratch/supervised_learning/decision_tree.py)
- [mlfromscratch/supervised_learning/multi_class_lda.py](mlfromscratch/supervised_learning/multi_class_lda.py)
- [mlfromscratch/supervised_learning/regression.py](mlfromscratch/supervised_learning/regression.py)

</details>



## Purpose and Scope

This document details the regression models implemented in the ML-From-Scratch library. Regression models are supervised learning algorithms that predict continuous values by modeling the relationship between independent variables (X) and a dependent variable (y). The implementation includes various regression techniques from basic linear regression to more complex variants with regularization, as well as Bayesian approaches.

For information about classification models, see [Classification Models](#3.2). For neural network-based regression, see [Neural Network Models](#3.4).

## Overview of Regression Models

The ML-From-Scratch library implements the following regression models:

| Model | Description | Regularization | Key Features |
|-------|-------------|----------------|--------------|
| Linear Regression | Basic linear model | None | Supports both gradient descent and analytical solution |
| Polynomial Regression | Non-linear transformation of features | None | Allows modeling of non-linear relationships |
| Ridge Regression | Linear model with L2 regularization | L2 penalty | Reduces model complexity by shrinking coefficients |
| Lasso Regression | Linear model with L1 regularization | L1 penalty | Performs feature selection through coefficient sparsity |
| Elastic Net | Linear model with L1 and L2 regularization | Combined L1 and L2 | Combines advantages of Ridge and Lasso |
| Bayesian Regression | Bayesian approach to linear regression | Prior distributions | Provides uncertainty estimates |

Sources: [mlfromscratch/supervised_learning/regression.py:86-175](), [mlfromscratch/supervised_learning/regression.py:177-195](), [mlfromscratch/supervised_learning/regression.py:118-147](), [mlfromscratch/supervised_learning/regression.py:225-255](), [mlfromscratch/supervised_learning/bayesian_regression.py:8-116]()

## Regression Model Architecture

```mermaid
classDiagram
    class "Regression" {
        +n_iterations
        +learning_rate
        +initialize_weights()
        +fit(X, y)
        +predict(X)
    }
    
    class "LinearRegression" {
        +gradient_descent
        +fit(X, y)
    }
    
    class "PolynomialRegression" {
        +degree
        +fit(X, y)
        +predict(X)
    }
    
    class "RidgeRegression" {
        +regularization
    }
    
    class "LassoRegression" {
        +degree
        +regularization
        +fit(X, y)
        +predict(X)
    }
    
    class "PolynomialRidgeRegression" {
        +degree
        +regularization
        +fit(X, y)
        +predict(X)
    }
    
    class "ElasticNet" {
        +degree
        +regularization
        +fit(X, y)
        +predict(X)
    }
    
    class "BayesianRegression" {
        +n_draws
        +poly_degree
        +cred_int
        +fit(X, y)
        +predict(X, eti)
    }
    
    "Regression" <|-- "LinearRegression"
    "Regression" <|-- "PolynomialRegression"
    "Regression" <|-- "RidgeRegression"
    "Regression" <|-- "LassoRegression"
    "Regression" <|-- "PolynomialRidgeRegression"
    "Regression" <|-- "ElasticNet"
```

Sources: [mlfromscratch/supervised_learning/regression.py:44-84](), [mlfromscratch/supervised_learning/regression.py:86-116](), [mlfromscratch/supervised_learning/regression.py:149-175](), [mlfromscratch/supervised_learning/regression.py:177-195](), [mlfromscratch/supervised_learning/regression.py:196-223](), [mlfromscratch/supervised_learning/regression.py:118-147](), [mlfromscratch/supervised_learning/regression.py:225-255](), [mlfromscratch/supervised_learning/bayesian_regression.py:8-116]()

## Base Regression Class

The foundation of all regression models in the library is the `Regression` base class, which provides core functionality:

```mermaid
flowchart TD
    A["initialize_weights(n_features)"] --> B["fit(X, y)"]
    B --> C["predict(X)"]
    
    subgraph "Regression.fit"
        D["Insert constant ones for bias"] --> E["Initialize weights"]
        E --> F["For n_iterations"]
        F --> G["y_pred = X.dot(w)"]
        G --> H["Calculate loss"]
        H --> I["Calculate gradient"]
        I --> J["Update weights"]
        J --> K["Loop back to next iteration"]
    end
```

The base `Regression` class implements gradient descent optimization and handles:

1. Weights initialization
2. Feature transformations including bias term insertion
3. Iterative weight updates based on loss gradients
4. Prediction using trained weights

Sources: [mlfromscratch/supervised_learning/regression.py:44-84]()

## Regularization Techniques

Regularization helps prevent overfitting by adding a penalty term to the loss function. The library implements three types of regularization:

```mermaid
flowchart LR
    subgraph "Regularization"
        L1["l1_regularization"]
        L2["l2_regularization"]
        L1L2["l1_l2_regularization"]
    end
    
    L1 --> |"Used in"| Lasso["LassoRegression"]
    L2 --> |"Used in"| Ridge["RidgeRegression"]
    L2 --> |"Used in"| PolyRidge["PolynomialRidgeRegression"]
    L1L2 --> |"Used in"| EN["ElasticNet"]
```

1. **L1 Regularization (Lasso)**: Adds the sum of absolute values of coefficients to the loss function
   - Encourages sparsity (some coefficients become zero)
   - Performs feature selection
   - Implementation: `l1_regularization` class

2. **L2 Regularization (Ridge)**: Adds the sum of squared coefficients to the loss function
   - Shrinks coefficients towards zero but rarely to exactly zero
   - Helps with multicollinearity
   - Implementation: `l2_regularization` class

3. **L1+L2 Regularization (Elastic Net)**: Combines both L1 and L2 regularization
   - Balances feature selection and coefficient shrinkage
   - Controlled by `l1_ratio` parameter
   - Implementation: `l1_l2_regularization` class

Sources: [mlfromscratch/supervised_learning/regression.py:6-42]()

## Linear Regression

The `LinearRegression` class implements the standard linear regression model described by:

$y = w_0 + w_1x_1 + w_2x_2 + ... + w_nx_n$

Key features:
- Supports both gradient descent and analytical solution methods
- Uses mean squared error as the loss function
- No regularization applied

Implementation details:
- When `gradient_descent=False`, uses the analytical solution via Moore-Penrose pseudoinverse
- When `gradient_descent=True`, uses iterative gradient descent from the base class

Example usage:
```python
model = LinearRegression(n_iterations=100, learning_rate=0.001, gradient_descent=True)
model.fit(X_train, y_train)
y_pred = model.predict(X_test)
```

Sources: [mlfromscratch/supervised_learning/regression.py:86-116]()

## Polynomial Regression

The `PolynomialRegression` class extends linear regression by transforming input features into polynomial features:

$y = w_0 + w_1x + w_2x^2 + ... + w_nx^n$

Key features:
- Allows modeling non-linear relationships with linear model techniques
- Degree parameter controls complexity of the model
- No regularization applied

Implementation details:
- Uses `polynomial_features` utility to transform input data
- Relies on the base class gradient descent for optimization

Sources: [mlfromscratch/supervised_learning/regression.py:149-175]()

## Regularized Regression Models

### Ridge Regression

The `RidgeRegression` class implements linear regression with L2 regularization:

$\min_{w} \|y - Xw\|^2 + \alpha \|w\|^2$

Key features:
- Uses L2 regularization to reduce model complexity
- Shrinks coefficients towards zero but rarely to exactly zero
- Helps with multicollinearity

Sources: [mlfromscratch/supervised_learning/regression.py:177-195]()

### Lasso Regression

The `LassoRegression` class implements linear regression with L1 regularization:

$\min_{w} \|y - Xw\|^2 + \alpha \|w\|_1$

Key features:
- Uses L1 regularization that can drive coefficients to exactly zero
- Performs feature selection by eliminating less important features
- Can handle polynomial features for non-linear relationships

Sources: [mlfromscratch/supervised_learning/regression.py:118-147]()

### Elastic Net Regression

The `ElasticNet` class combines L1 and L2 regularization:

$\min_{w} \|y - Xw\|^2 + \alpha(\rho\|w\|_1 + \frac{1-\rho}{2}\|w\|^2)$

Key features:
- Balances between L1 and L2 regularization through `l1_ratio` parameter
- Combines feature selection (L1) and coefficient shrinkage (L2)
- Supports polynomial feature transformation

Sources: [mlfromscratch/supervised_learning/regression.py:225-255]()

## Bayesian Regression

The `BayesianRegression` class implements a Bayesian approach to regression:

```mermaid
flowchart TD
    A["fit(X, y)"] --> B["Transform features if polynomial"]
    B --> C["Calculate posterior parameters"]
    C --> D["Simulate parameter values"]
    D --> E["Calculate mean of simulations"]
    E --> F["Calculate credible intervals"]
    
    G["predict(X, eti)"] --> H["Transform features if polynomial"]
    H --> I["Get prediction using mean weights"]
    I --> J{"eti=True?"}
    J -->|Yes| K["Return prediction with credible intervals"]
    J -->|No| L["Return prediction only"]
```

Key features:
- Uses Bayesian inference with normal prior for weights
- Provides uncertainty estimates (credible intervals)
- Supports polynomial feature transformation
- Uses Markov Chain Monte Carlo (MCMC) for posterior sampling

Implementation details:
- Assumes Normal prior and likelihood for weights
- Assumes scaled inverse chi-squared prior and likelihood for variance
- Provides Equal-Tailed Interval (ETI) confidence bounds for predictions

Sources: [mlfromscratch/supervised_learning/bayesian_regression.py:8-116]()

## Regression Training Process

```mermaid
flowchart LR
    A["Input Data (X, y)"] --> B["Data Preprocessing"]
    B --> C["Feature Transformation"]
    C --> D["Model Initialization"]
    D --> E["Training Loop"]
    E --> F["Prediction"]
    F --> G["Evaluation"]
    
    subgraph "Feature Transformation"
        FT1["Polynomial Features"]
        FT2["Normalization"]
        FT3["Bias Term Addition"]
    end
    
    subgraph "Training Loop"
        TL1["Forward Pass"]
        TL2["Loss Calculation"]
        TL3["Gradient Computation"]
        TL4["Weight Update"]
    end
```

Sources: [mlfromscratch/supervised_learning/regression.py:63-78](), [mlfromscratch/examples/lasso_regression.py:26-30]()

## Example Usage

Here's an example of using `LassoRegression` from the repository examples:

1. Load and prepare temperature data
2. Split into training and test sets
3. Initialize and train the model
4. Make predictions and evaluate performance

The example code for Lasso Regression shows:
- Setting the polynomial degree to 15
- Using a regularization factor of 0.05
- Training for 4000 iterations with learning rate 0.001
- Plotting training errors over iterations
- Evaluating the model using mean squared error

Sources: [mlfromscratch/examples/lasso_regression.py:11-59]()

## Practical Comparison of Regression Models

| Model | Strengths | Weaknesses | Best Use Cases |
|-------|-----------|------------|----------------|
| Linear Regression | Simple, interpretable, fast | Limited to linear relationships | Linear data, baseline model |
| Polynomial Regression | Can model non-linear relationships | Prone to overfitting at high degrees | Non-linear data with clear patterns |
| Ridge | Handles multicollinearity well | Cannot produce sparse models | Many correlated features |
| Lasso | Feature selection capability | Unstable with correlated features | High-dimensional data needing feature selection |
| Elastic Net | Combines advantages of Ridge and Lasso | Requires tuning of extra parameter | General-purpose regularized regression |
| Bayesian Regression | Provides uncertainty estimates | Computationally intensive | When uncertainty estimates are important |

Sources: [mlfromscratch/supervised_learning/regression.py:86-255](), [mlfromscratch/supervised_learning/bayesian_regression.py:8-116]()

---

# Page: Classification Models

# Classification Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlfromscratch/deep_learning/layers.py](mlfromscratch/deep_learning/layers.py)
- [mlfromscratch/examples/naive_bayes.py](mlfromscratch/examples/naive_bayes.py)
- [mlfromscratch/supervised_learning/bayesian_regression.py](mlfromscratch/supervised_learning/bayesian_regression.py)
- [mlfromscratch/supervised_learning/decision_tree.py](mlfromscratch/supervised_learning/decision_tree.py)
- [mlfromscratch/supervised_learning/k_nearest_neighbors.py](mlfromscratch/supervised_learning/k_nearest_neighbors.py)
- [mlfromscratch/supervised_learning/logistic_regression.py](mlfromscratch/supervised_learning/logistic_regression.py)
- [mlfromscratch/supervised_learning/multi_class_lda.py](mlfromscratch/supervised_learning/multi_class_lda.py)
- [mlfromscratch/supervised_learning/naive_bayes.py](mlfromscratch/supervised_learning/naive_bayes.py)
- [mlfromscratch/supervised_learning/perceptron.py](mlfromscratch/supervised_learning/perceptron.py)

</details>



This page documents the classification model implementations in the ML-From-Scratch repository. Classification is a supervised learning task where the goal is to predict categorical class labels. This page covers the core classification algorithms implemented in the repository including Naive Bayes, Logistic Regression, Perceptron, K-Nearest Neighbors, and Decision Tree. For ensemble methods that use these classifiers, see [Ensemble Methods](#3.3).

## Overview of Classification Models

The ML-From-Scratch repository implements several standard classification algorithms from the ground up, using only NumPy. Each implementation follows a consistent interface pattern with `fit()` and `predict()` methods, similar to scikit-learn's API.

### Classification Models Hierarchy

```mermaid
graph TD
    CM["Classification Models"] --> NB["Naive Bayes"]
    CM --> P["Perceptron"]
    CM --> KNN["K-Nearest Neighbors"]
    CM --> LR["Logistic Regression"]
    CM --> DT["Decision Tree Classification"]
    
    NB --> |"Uses"| BAYES["Bayes Theorem"]
    P --> |"Uses"| ACT["Activation Functions"]
    KNN --> |"Uses"| DIST["Distance Metrics"]
    LR --> |"Uses"| SIGM["Sigmoid Function"]
    DT --> |"Uses"| IG["Information Gain"]
```

Sources: [mlfromscratch/supervised_learning/naive_bayes.py](), [mlfromscratch/supervised_learning/perceptron.py](), [mlfromscratch/supervised_learning/k_nearest_neighbors.py](), [mlfromscratch/supervised_learning/logistic_regression.py](), [mlfromscratch/supervised_learning/decision_tree.py]()

## Naive Bayes

The Naive Bayes classifier is a probabilistic classifier based on applying Bayes' theorem with strong (naive) independence assumptions between the features. The implementation in this repository follows the Gaussian Naive Bayes approach, which assumes features follow a normal distribution.

### Implementation Details

The `NaiveBayes` class implements:
- `fit(X, y)`: Calculates means and variances for each feature for each class
- `_calculate_likelihood(mean, var, x)`: Computes Gaussian likelihood
- `_calculate_prior(c)`: Computes class prior probabilities
- `predict(X)`: Classifies samples using Bayes rule

### Naive Bayes Workflow

```mermaid
graph TD
    FIT["fit(X, y)"] --> CLASSES["Store unique classes"]
    FIT --> PARAMS["Calculate parameters per class"]
    PARAMS --> MEAN["Mean of each feature"]
    PARAMS --> VAR["Variance of each feature"]
    
    PREDICT["predict(X)"] --> CLASSIFY["_classify() for each sample"]
    CLASSIFY --> PRIOR["Calculate prior P(Y)"]
    CLASSIFY --> LIKE["Calculate likelihood P(X|Y)"]
    CLASSIFY --> POST["Calculate posterior P(Y|X)"]
    POST --> MAX["Return class with max posterior"]
```

Sources: [mlfromscratch/supervised_learning/naive_bayes.py:7-70]()

### Example Usage

The algorithm can be used to classify digits from the digits dataset:

```python
# Load and normalize data
data = datasets.load_digits()
X = normalize(data.data)
y = data.target

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.4)

# Train and predict
clf = NaiveBayes()
clf.fit(X_train, y_train)
y_pred = clf.predict(X_test)

# Evaluate
accuracy = accuracy_score(y_test, y_pred)
```

Sources: [mlfromscratch/examples/naive_bayes.py:7-18]()

## Logistic Regression

Logistic Regression is a classification algorithm for binary classification problems. It uses the logistic (sigmoid) function to model the probability that an instance belongs to a particular class.

### Implementation Details

The `LogisticRegression` class implements:
- `_initialize_parameters(X)`: Initializes weights randomly
- `fit(X, y, n_iterations)`: Trains the model using gradient descent or batch optimization
- `predict(X)`: Makes binary predictions by applying sigmoid function and rounding

### Logistic Regression Workflow

```mermaid
graph TD
    INIT["_initialize_parameters(X)"] --> PARAMS["Initialize weights randomly"]
    
    FIT["fit(X, y, n_iterations)"] --> LOOP["For n iterations:"]
    LOOP --> PRED["Compute y_pred = sigmoid(X · params)"]
    PRED --> OPT["Optimization method:"]
    OPT --> GD["Gradient Descent"]
    OPT --> BO["Batch Optimization"]
    GD --> UPDATE_GD["params -= learning_rate * gradient"]
    BO --> UPDATE_BO["Compute optimal parameters analytically"]
    
    PREDICT["predict(X)"] --> SIG["Apply sigmoid(X · params)"]
    SIG --> ROUND["Round to 0 or 1"]
```

Sources: [mlfromscratch/supervised_learning/logistic_regression.py:8-49]()

## Perceptron

The Perceptron is a single-layer neural network and the simplest type of artificial neural network. It is a linear classifier used for binary classification.

### Implementation Details

The `Perceptron` class implements:
- `fit(X, y)`: Trains the perceptron using gradient descent with a specified loss function and activation function
- `predict(X)`: Makes predictions by applying the activation function to the weighted input

### Perceptron Architecture

```mermaid
graph LR
    X["Input X"] --> DOT["Weighted Sum X·W + w0"]
    DOT --> ACT["Activation Function"]
    ACT --> PRED["Prediction"]
    
    LOSS["Loss Function"] --> GRAD["Error Gradient"]
    GRAD --> UPDATE["Weight Update"]
    UPDATE --> DOT
```

Sources: [mlfromscratch/supervised_learning/perceptron.py:13-61]()

### Perceptron Parameters

| Parameter | Description |
|-----------|-------------|
| n_iterations | Number of training iterations |
| activation_function | Activation function class (Sigmoid, ReLU, etc.) |
| loss | Loss function class (SquareLoss, CrossEntropy) |
| learning_rate | Step size for gradient descent |

Sources: [mlfromscratch/supervised_learning/perceptron.py:16-28]()

## K-Nearest Neighbors

K-Nearest Neighbors (KNN) is a lazy learning algorithm that makes predictions based on the k closest training examples in the feature space.

### Implementation Details

The `KNN` class implements:
- `_vote(neighbor_labels)`: Determines the most common class among neighbors
- `predict(X_test, X_train, y_train)`: Classifies samples based on majority vote from k nearest neighbors

### KNN Classification Process

```mermaid
graph TD
    PREDICT["predict(X_test, X_train, y_train)"] --> FOREACH["For each test sample:"]
    FOREACH --> DIST["Calculate distance to all training samples"]
    DIST --> SORT["Sort by distance"]
    SORT --> KNEAREST["Select k nearest neighbors"]
    KNEAREST --> VOTE["_vote(): Find most common class"]
    VOTE --> ASSIGN["Assign class to test sample"]
```

Sources: [mlfromscratch/supervised_learning/k_nearest_neighbors.py:5-33]()

## Decision Tree

Decision Trees are non-parametric supervised learning methods used for classification and regression. The implementation supports classification through the `ClassificationTree` class.

### Implementation Details

The `ClassificationTree` class (inheriting from `DecisionTree`) implements:
- `_calculate_information_gain(y, y1, y2)`: Calculates information gain for potential splits
- `_majority_vote(y)`: Determines majority class for leaf nodes
- `fit(X, y)`: Builds the decision tree recursively
- `predict(X)`: Makes predictions by traversing the tree

### Decision Tree Construction

```mermaid
graph TD
    FIT["fit(X, y)"] --> BUILD["_build_tree(X, y)"]
    BUILD --> FEATURE["For each feature:"]
    FEATURE --> THRESHOLD["For each unique value:"]
    THRESHOLD --> SPLIT["Try splitting data"]
    SPLIT --> IG["Calculate information gain"]
    IG --> BEST["Select best split"]
    BEST --> RECURSIVE["Recursively build subtrees"]
    
    PREDICT["predict(X)"] --> TRAVERSE["Traverse tree based on features"]
    TRAVERSE --> LEAF["Reach leaf node"]
    LEAF --> CLASS["Return class prediction"]
```

Sources: [mlfromscratch/supervised_learning/decision_tree.py:34-281]()

## Classification Model Comparison

Below is a comparison of the key characteristics of each classification model:

| Model | Advantages | Limitations | Computational Complexity |
|-------|------------|-------------|--------------------------|
| Naive Bayes | Fast, works well with high-dimensional data | Assumes feature independence | Training: O(nd), Prediction: O(kd) |
| Logistic Regression | Probabilistic, easy to interpret | Limited to linearly separable data | Training: O(nd·iterations), Prediction: O(d) |
| Perceptron | Simple, foundation for neural networks | Only works for linearly separable data | Training: O(nd·iterations), Prediction: O(d) |
| KNN | Simple, no training phase, works with any decision boundary | Slow prediction phase, memory-intensive | Training: O(1), Prediction: O(nd) |
| Decision Tree | Handles non-linear relationships, interpretable | Prone to overfitting, unstable | Training: O(n²d), Prediction: O(depth) |

Where: n = number of samples, d = number of features, k = number of classes, depth = depth of tree

Sources: [mlfromscratch/supervised_learning/naive_bayes.py](), [mlfromscratch/supervised_learning/logistic_regression.py](), [mlfromscratch/supervised_learning/perceptron.py](), [mlfromscratch/supervised_learning/k_nearest_neighbors.py](), [mlfromscratch/supervised_learning/decision_tree.py]()

## Typical Classification Workflow

The following diagram illustrates the general workflow for using any classification model in this repository:

```mermaid
flowchart LR
    DATA["Input Data"] --> SPLIT["train_test_split()"]
    SPLIT --> TRAIN["X_train, y_train"]
    SPLIT --> TEST["X_test, y_test"]
    TRAIN --> FIT["classifier.fit(X_train, y_train)"]
    TEST --> PRED["classifier.predict(X_test)"]
    FIT --> PRED
    PRED --> EVAL["accuracy_score(y_test, y_pred)"]
```

Sources: [mlfromscratch/examples/naive_bayes.py:7-23]()

## Code Interface Patterns

All classification models follow a similar interface pattern, typically including:

1. An initialization method with hyperparameters
2. A `fit(X, y)` method for training
3. A `predict(X)` method for making predictions

This consistent interface makes it easy to swap one classifier for another or combine them into ensemble methods.

Sources: [mlfromscratch/supervised_learning/naive_bayes.py:9-70](), [mlfromscratch/supervised_learning/logistic_regression.py:8-49](), [mlfromscratch/supervised_learning/perceptron.py:13-61](), [mlfromscratch/supervised_learning/k_nearest_neighbors.py:5-33](), [mlfromscratch/supervised_learning/decision_tree.py:256-281]()

---

# Page: Ensemble Methods

# Ensemble Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlfromscratch/examples/decision_tree_regressor.py](mlfromscratch/examples/decision_tree_regressor.py)
- [mlfromscratch/examples/gradient_boosting_regressor.py](mlfromscratch/examples/gradient_boosting_regressor.py)
- [mlfromscratch/examples/lasso_regression.py](mlfromscratch/examples/lasso_regression.py)
- [mlfromscratch/examples/random_forest.py](mlfromscratch/examples/random_forest.py)
- [mlfromscratch/supervised_learning/gradient_boosting.py](mlfromscratch/supervised_learning/gradient_boosting.py)
- [mlfromscratch/supervised_learning/multilayer_perceptron.py](mlfromscratch/supervised_learning/multilayer_perceptron.py)
- [mlfromscratch/supervised_learning/random_forest.py](mlfromscratch/supervised_learning/random_forest.py)
- [mlfromscratch/supervised_learning/xgboost.py](mlfromscratch/supervised_learning/xgboost.py)

</details>



This document provides detailed explanations of the ensemble learning methods implemented in the ML-From-Scratch repository. Ensemble methods combine multiple machine learning models to improve prediction performance beyond what could be achieved by any individual model. The codebase implements three major ensemble techniques: Random Forest, Gradient Boosting, and XGBoost.

## Introduction to Ensemble Methods

Ensemble methods work by training multiple models and combining their predictions to achieve better overall performance. These techniques are particularly effective at reducing overfitting and improving generalization to new data.

The key principles behind ensemble methods are:

1. **Diversity** - Models should make different errors on different examples
2. **Independence** - Errors made by one model should not influence others
3. **Aggregation** - Combining predictions through voting or averaging

```mermaid
flowchart TB
    subgraph "Ensemble Methods in ML-From-Scratch"
        A["Input Data"] --> B["Model 1"]
        A --> C["Model 2"]
        A --> D["Model 3"]
        A --> E["..."]
        A --> F["Model N"]
        
        B --> G["Aggregation Mechanism"]
        C --> G
        D --> G
        E --> G
        F --> G
        
        G --> H["Final Prediction"]
    end
```

Sources: [mlfromscratch/supervised_learning/random_forest.py](), [mlfromscratch/supervised_learning/gradient_boosting.py](), [mlfromscratch/supervised_learning/xgboost.py]()

## Random Forest

Random Forest is an ensemble method that combines multiple decision trees trained on randomly sampled subsets of both data and features. The implementation in ML-From-Scratch creates a collection of `ClassificationTree` instances, each trained on different randomly selected subsets of data and features.

```mermaid
flowchart TB
    subgraph "RandomForest Implementation"
        A["Input Data (X, y)"] --> B["get_random_subsets()"]
        B --> C{"For each tree (n_estimators)"}
        
        C --> D["Select random features\nvia idx = np.random.choice()"]
        D --> E["Create ClassificationTree\nwith feature_indices = idx"]
        E --> F["Train tree on\nX_subset, y_subset"]
        
        F --> G["Store trained tree\nin self.trees list"]
        G --> C
        
        H["Prediction phase"] --> I["Each tree predicts on\nits feature subset"]
        I --> J["Combine via majority voting\nnp.bincount().argmax()"]
        J --> K["Final prediction"]
    end
```

The `RandomForest` class has the following key parameters:
- `n_estimators`: Number of trees in the forest (default: 100)
- `max_features`: Maximum number of features to consider when looking for the best split (default: sqrt(n_features))
- `min_samples_split`: Minimum number of samples required to split a node
- `min_gain`: Minimum information gain required to split
- `max_depth`: Maximum depth of each tree

During fitting, each tree is trained on a different bootstrap sample of the training data and a random subset of features. For prediction, each tree makes its own prediction and the final output is determined by majority voting.

Sources: [mlfromscratch/supervised_learning/random_forest.py:15-87](), [mlfromscratch/examples/random_forest.py:7-26]()

## Gradient Boosting

Gradient Boosting builds an ensemble of weak prediction models, typically decision trees, in a sequential manner. Each new model attempts to correct the errors made by the previous models. The ML-From-Scratch implementation provides both regression and classification variants.

```mermaid
flowchart TB
    subgraph "GradientBoosting Implementation"
        A["Input Data (X, y)"] --> B["Initialize prediction\ny_pred = mean(y)"]
        
        B --> C{"For each iteration\ni in n_estimators"}
        
        C --> D["Calculate gradient\nself.loss.gradient(y, y_pred)"]
        D --> E["Train tree on X and gradient"]
        E --> F["Get update values\nupdate = tree.predict(X)"]
        F --> G["Update prediction\ny_pred -= learning_rate * update"]
        
        G --> C
        
        H["Prediction phase"] --> I["Initial prediction = 0"]
        I --> J["For each tree, get update"]
        J --> K["Apply learning rate and subtract"]
        K --> L["Final prediction"]
        
        subgraph "Classification only"
            K --> M["Convert to probability\nvia Softmax"]
            M --> N["Get class with\nhighest probability"]
            N --> L
        end
    end
```

The implementation provides two classes:
1. `GradientBoostingRegressor`: For regression tasks using `SquareLoss`
2. `GradientBoostingClassifier`: For classification tasks using `CrossEntropy` loss

Key parameters include:
- `n_estimators`: Number of boosting stages (trees)
- `learning_rate`: Shrinks the contribution of each tree
- `min_samples_split`: Minimum samples required to split a node
- `min_impurity`: Minimum impurity required to split a node
- `max_depth`: Maximum depth of each tree

Sources: [mlfromscratch/supervised_learning/gradient_boosting.py:13-108](), [mlfromscratch/examples/gradient_boosting_regressor.py:14-54]()

## XGBoost

XGBoost (eXtreme Gradient Boosting) is an optimized implementation of gradient boosting. The ML-From-Scratch implementation focuses on the core algorithm while using a specialized loss function and tree structure.

```mermaid
flowchart TB
    subgraph "XGBoost Implementation"
        A["Input Data (X, y)"] --> B["Convert y to categorical\ny = to_categorical(y)"]
        
        B --> C["Initialize prediction array\ny_pred = np.zeros(np.shape(y))"]
        
        C --> D{"For each tree\ni in n_estimators"}
        
        D --> E["Concatenate y and y_pred\ny_and_pred = np.concatenate((y, y_pred), axis=1)"]
        E --> F["Train tree on X, y_and_pred"]
        F --> G["Get update values\nupdate_pred = tree.predict(X)"]
        G --> H["Update prediction\ny_pred -= learning_rate * update_pred"]
        
        H --> D
        
        I["Prediction phase"] --> J["Each tree provides\nupdate prediction"]
        J --> K["Apply learning rate\nand subtract updates"]
        K --> L["Apply Softmax transformation"]
        L --> M["Get class with highest probability\nnp.argmax(y_pred, axis=1)"]
    end
```

The XGBoost implementation uses the `LogisticLoss` for classification problems, which combines sigmoid activation with cross-entropy loss. Key features of this implementation include:

1. Use of second-order derivatives (Hessian) in the loss function for better optimization
2. Training trees on both target values and current predictions
3. Specialized tree model (`XGBoostRegressionTree`) for fitting

Key parameters:
- `n_estimators`: Number of boosting rounds
- `learning_rate`: Step size shrinkage to prevent overfitting
- `min_samples_split`: Minimum instances needed for a split
- `min_impurity`: Minimum loss reduction required for a split
- `max_depth`: Maximum depth of trees

Sources: [mlfromscratch/supervised_learning/xgboost.py:13-104]()

## Comparison of Ensemble Methods

The following table summarizes the key differences between the ensemble methods implemented in ML-From-Scratch:

| Feature | Random Forest | Gradient Boosting | XGBoost |
|---------|--------------|-------------------|---------|
| **Base estimator** | `ClassificationTree` | `RegressionTree` | `XGBoostRegressionTree` |
| **Training approach** | Parallel (independent trees) | Sequential (additive modeling) | Sequential (with second-order optimization) |
| **Diversity mechanism** | Bootstrap sampling + feature randomization | Gradient-based fitting | Gradient and hessian-based fitting |
| **Loss function** | N/A (voting-based) | `SquareLoss` or `CrossEntropy` | `LogisticLoss` |
| **Primary use case** | Classification | Regression and classification | Classification (as implemented) |
| **Prediction aggregation** | Majority voting | Weighted summation | Weighted summation with Softmax |

```mermaid
graph TD
    subgraph "Ensemble Methods Hierarchy"
        EM["Ensemble Methods"]
        
        EM --> RF["RandomForest\n(Bagging approach)"]
        EM --> GB["GradientBoosting\n(Boosting approach)"]
        EM --> XG["XGBoost\n(Advanced Boosting)"]
        
        RF --> RFI["ClassificationTree × n_estimators\nTrained in parallel on random subsets"]
        
        GB --> GBR["GradientBoostingRegressor\nSquareLoss"]
        GB --> GBC["GradientBoostingClassifier\nCrossEntropy"]
        
        GBR --> RT1["RegressionTree × n_estimators\nTrained sequentially"]
        GBC --> RT2["RegressionTree × n_estimators\nTrained sequentially"]
        
        XG --> XRT["XGBoostRegressionTree × n_estimators\nTrained sequentially with 2nd order optimization"]
    end
```

Sources: [mlfromscratch/supervised_learning/random_forest.py](), [mlfromscratch/supervised_learning/gradient_boosting.py](), [mlfromscratch/supervised_learning/xgboost.py]()

## Implementation Details

### Random Forest Implementation

The `RandomForest` class initializes a collection of `ClassificationTree` objects and trains each one on a different random subset of the data and features:

```python
# Initialize decision trees
self.trees = []
for _ in range(n_estimators):
    self.trees.append(
        ClassificationTree(
            min_samples_split=self.min_samples_split,
            min_impurity=min_gain,
            max_depth=self.max_depth))
```

Feature bagging is implemented by randomly selecting features for each tree:

```python
# Feature bagging (select random subsets of the features)
idx = np.random.choice(range(n_features), size=self.max_features, replace=True)
# Save the indices of the features for prediction
self.trees[i].feature_indices = idx
```

Prediction is performed by having each tree make a prediction and then selecting the most common class:

```python
# For each sample
for sample_predictions in y_preds:
    # Select the most common class prediction
    y_pred.append(np.bincount(sample_predictions.astype('int')).argmax())
```

Sources: [mlfromscratch/supervised_learning/random_forest.py:42-87]()

### Gradient Boosting Implementation

The `GradientBoosting` base class handles both regression and classification tasks, with specialized subclasses for each. The main algorithm follows these steps:

1. Initialize predictions with the mean of target values
2. For each boosting round:
   - Calculate the gradient of the loss function
   - Train a new tree to predict this gradient
   - Update the predictions by subtracting the learning-rate-scaled tree output

```python
y_pred = np.full(np.shape(y), np.mean(y, axis=0))
for i in self.bar(range(self.n_estimators)):
    gradient = self.loss.gradient(y, y_pred)
    self.trees[i].fit(X, gradient)
    update = self.trees[i].predict(X)
    # Update y prediction
    y_pred -= np.multiply(self.learning_rate, update)
```

The implementation uses `SquareLoss` for regression and `CrossEntropy` for classification:

```python
# Square loss for regression
# Log loss for classification
self.loss = SquareLoss()
if not self.regression:
    self.loss = CrossEntropy()
```

Sources: [mlfromscratch/supervised_learning/gradient_boosting.py:45-67](), [mlfromscratch/supervised_learning/gradient_boosting.py:60-90]()

### XGBoost Implementation

The `XGBoost` implementation uses a specialized loss function called `LogisticLoss` which includes both gradient and Hessian calculations:

```python
class LogisticLoss():
    def __init__(self):
        sigmoid = Sigmoid()
        self.log_func = sigmoid
        self.log_grad = sigmoid.gradient

    def loss(self, y, y_pred):
        y_pred = np.clip(y_pred, 1e-15, 1 - 1e-15)
        p = self.log_func(y_pred)
        return y * np.log(p) + (1 - y) * np.log(1 - p)

    # gradient w.r.t y_pred
    def gradient(self, y, y_pred):
        p = self.log_func(y_pred)
        return -(y - p)

    # w.r.t y_pred
    def hess(self, y, y_pred):
        p = self.log_func(y_pred)
        return p * (1 - p)
```

The key difference in the XGBoost training procedure is that it concatenates the targets and predictions before training each tree:

```python
y_and_pred = np.concatenate((y, y_pred), axis=1)
tree.fit(X, y_and_pred)
```

For prediction, it applies a Softmax transformation to get class probabilities:

```python
# Turn into probability distribution (Softmax)
y_pred = np.exp(y_pred) / np.sum(np.exp(y_pred), axis=1, keepdims=True)
# Set label to the value that maximizes probability
y_pred = np.argmax(y_pred, axis=1)
```

Sources: [mlfromscratch/supervised_learning/xgboost.py:13-33](), [mlfromscratch/supervised_learning/xgboost.py:77-104]()

## Usage Examples

### Random Forest Example

```python
# Load a dataset
data = datasets.load_digits()
X = data.data
y = data.target

# Split into training and test sets
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.4, seed=2)

# Create and train the model
clf = RandomForest(n_estimators=100)
clf.fit(X_train, y_train)

# Make predictions and evaluate
y_pred = clf.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
```

Sources: [mlfromscratch/examples/random_forest.py:7-20]()

### Gradient Boosting Example

```python
# Load data
data = pd.read_csv('mlfromscratch/data/TempLinkoping2016.txt', sep="\t")
time = np.atleast_2d(data["time"].values).T
temp = np.atleast_2d(data["temp"].values).T

X = time.reshape((-1, 1))
X = np.insert(X, 0, values=1, axis=1)
y = temp[:, 0]

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.5)

# Create and train model
model = GradientBoostingRegressor()
model.fit(X_train, y_train)

# Make predictions
y_pred = model.predict(X_test)
```

Sources: [mlfromscratch/examples/gradient_boosting_regressor.py:14-31]()

## Conclusion

The ensemble methods implemented in ML-From-Scratch provide powerful techniques for improving prediction performance through model combination. Each method has its strengths:

- **Random Forest**: Robust against overfitting, highly parallelizable, good for high-dimensional data
- **Gradient Boosting**: Often provides better accuracy than random forests, especially with careful tuning
- **XGBoost**: Offers advanced optimization techniques for improved performance and speed

These implementations serve as educational examples of how these algorithms work "from scratch," allowing users to understand the core principles behind ensemble learning methods.

---

# Page: Neural Network Models

# Neural Network Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlfromscratch/examples/neuroevolution.py](mlfromscratch/examples/neuroevolution.py)
- [mlfromscratch/examples/random_forest.py](mlfromscratch/examples/random_forest.py)
- [mlfromscratch/supervised_learning/gradient_boosting.py](mlfromscratch/supervised_learning/gradient_boosting.py)
- [mlfromscratch/supervised_learning/multilayer_perceptron.py](mlfromscratch/supervised_learning/multilayer_perceptron.py)
- [mlfromscratch/supervised_learning/neuroevolution.py](mlfromscratch/supervised_learning/neuroevolution.py)
- [mlfromscratch/supervised_learning/random_forest.py](mlfromscratch/supervised_learning/random_forest.py)
- [mlfromscratch/supervised_learning/xgboost.py](mlfromscratch/supervised_learning/xgboost.py)

</details>



This document details the neural network models implemented in the ML-From-Scratch repository, focusing on the supervised learning implementations. It covers the architecture, implementation details, and usage of the MultilayerPerceptron and Neuroevolution approaches. For information about the core deep learning framework that powers more complex neural network implementations, see [Deep Learning Framework](#6).

## Overview

The repository implements two primary neural network approaches under supervised learning:

1. **MultilayerPerceptron** - A fully-connected neural network with one hidden layer, implementing its own forward and backward pass
2. **Neuroevolution** - An evolutionary approach to optimize neural networks without using gradient-based optimization

## Neural Network Models in the Repository

The following diagram shows how neural network models relate to other components in the repository:

```mermaid
graph TD
    SupervisedLearning["Supervised Learning"] --> NeuralNetworkModels["Neural Network Models"]
    NeuralNetworkModels --> MLP["MultilayerPerceptron"]
    NeuralNetworkModels --> NE["Neuroevolution"]
    
    MLP --> DLComponents["Deep Learning Components"]
    NE --> DLComponents
    
    DLComponents --> ActivationFunctions["Activation Functions"]
    DLComponents --> LossFunctions["Loss Functions"]
    
    ActivationFunctions --> Sigmoid["Sigmoid"]
    ActivationFunctions --> Softmax["Softmax"]
    
    LossFunctions --> CrossEntropy["CrossEntropy"]
    
    MLP --> OwnImplementation["Implements own forward/backward pass"]
    NE --> UsesNNFramework["Uses Neural Network framework"]
    UsesNNFramework --> CreatesPopulation["Creates population of neural networks"]
    UsesNNFramework --> OptimizesEvolution["Optimizes through evolution"]
```

Sources: [mlfromscratch/supervised_learning/multilayer_perceptron.py:10-29](), [mlfromscratch/supervised_learning/neuroevolution.py:5-21]()

## MultilayerPerceptron

### Architecture and Implementation

The `MultilayerPerceptron` class implements a neural network with one hidden layer that uses gradient descent for optimization. It takes the following parameters:

| Parameter | Description |
|-----------|-------------|
| n_hidden | Number of neurons in the hidden layer |
| n_iterations | Number of training iterations |
| learning_rate | Step size for weight updates |

The architecture follows the classic multilayer perceptron design:

```mermaid
graph TD
    InputX["Input X"] --> HiddenLayer["Hidden Layer: X.dot(W) + w0"]
    HiddenLayer --> SigmoidActivation["Sigmoid Activation"]
    SigmoidActivation --> OutputLayer["Output Layer: hidden_output.dot(V) + v0"]
    OutputLayer --> SoftmaxActivation["Softmax Activation"]
    SoftmaxActivation --> Prediction["Prediction y_pred"]
```

Sources: [mlfromscratch/supervised_learning/multilayer_perceptron.py:10-29](), [mlfromscratch/supervised_learning/multilayer_perceptron.py:31-42]()

### Training Process

The training process involves these components:

1. **Weight Initialization**:
   - Hidden layer weights `W` initialized uniformly within `[-1/sqrt(n_features), 1/sqrt(n_features)]`
   - Output layer weights `V` initialized uniformly within `[-1/sqrt(n_hidden), 1/sqrt(n_hidden)]`
   - Bias terms `w0` and `v0` initialized as zeros

2. **Forward Pass**:
   - Compute hidden layer inputs and activations
   - Compute output layer inputs and activations (predictions)

3. **Backward Pass**:
   - Compute gradients for output layer weights
   - Compute gradients for hidden layer weights
   - Update all weights using gradient descent

```mermaid
graph TD
    ForwardPass["Forward Pass"] --> HiddenInput["Hidden Input = X.dot(W) + w0"]
    HiddenInput --> HiddenOutput["Hidden Output = sigmoid(Hidden Input)"]
    HiddenOutput --> OutputInput["Output Input = hidden_output.dot(V) + v0"]
    OutputInput --> Prediction["Prediction = softmax(Output Input)"]
    
    BackwardPass["Backward Pass"] --> OutputGrad["Output Gradient = loss.gradient * softmax.gradient"]
    OutputGrad --> HiddenGrad["Hidden Gradient = output_grad.dot(V.T) * sigmoid.gradient"]
    OutputGrad --> UpdateV["Update V and v0"]
    HiddenGrad --> UpdateW["Update W and w0"]
```

Sources: [mlfromscratch/supervised_learning/multilayer_perceptron.py:43-80]()

### Code Structure

The `MultilayerPerceptron` class contains these key methods:

```mermaid
graph TD
    MLPClass["MultilayerPerceptron class"] --> InitWeights["_initialize_weights method"]
    MLPClass --> FitMethod["fit method"]
    MLPClass --> PredictMethod["predict method"]
    
    InitWeights --> WeightsInit["Initialize W, w0, V, v0"]
    FitMethod --> Training["Training loop with forward/backward passes"]
    PredictMethod --> Inference["Forward pass for inference"]
```

Sources: [mlfromscratch/supervised_learning/multilayer_perceptron.py:10-89]()

### Example Usage

The MultilayerPerceptron can be used for classification tasks. The example in the codebase demonstrates digit classification:

```python
# Create and train the model
clf = MultilayerPerceptron(n_hidden=16, n_iterations=1000, learning_rate=0.01)
clf.fit(X_train, y_train)

# Make predictions
y_pred = np.argmax(clf.predict(X_test), axis=1)
```

Sources: [mlfromscratch/supervised_learning/multilayer_perceptron.py:92-115]()

## Neuroevolution

### Overview and Approach

Neuroevolution uses evolutionary algorithms to optimize neural networks rather than gradient-based methods. This approach is particularly useful when:
- The loss function is not differentiable
- The goal is to explore a wider range of architectures
- The problem requires avoiding local minima

### Implementation

The `Neuroevolution` class takes these parameters:

| Parameter | Description |
|-----------|-------------|
| population_size | Number of neural networks in the population |
| mutation_rate | Probability of a weight being mutated |
| model_builder | Function that returns a neural network instance |

```mermaid
graph TD
    NEClass["Neuroevolution class"] --> BuildModel["_build_model method"]
    NEClass --> InitPopulation["_initialize_population method"]
    NEClass --> Mutate["_mutate method"]
    NEClass --> Crossover["_crossover method"]
    NEClass --> CalcFitness["_calculate_fitness method"]
    NEClass --> Evolve["evolve method"]
```

Sources: [mlfromscratch/supervised_learning/neuroevolution.py:5-21](), [mlfromscratch/supervised_learning/neuroevolution.py:22-125]()

### Evolutionary Process

The evolutionary process follows these steps:

```mermaid
graph TD
    InitPopulation["Initialize Population"] --> EvaluateFitness["Evaluate Fitness"]
    EvaluateFitness --> SelectParents["Select Parents"]
    SelectParents --> PerformCrossover["Perform Crossover"]
    PerformCrossover --> MutateOffspring["Mutate Offspring"]
    MutateOffspring --> FormNewPopulation["Form New Population"]
    FormNewPopulation --> EvaluateFitness
```

Key aspects of the implementation:

1. **Population Initialization**:
   - Creates multiple neural networks using the provided model builder
   - Each neural network is assigned a unique ID and initialized fitness

2. **Fitness Calculation**:
   - Each network is evaluated on the training data
   - Fitness is calculated as `1/(loss + 1e-8)` - higher is better
   - Accuracy is also tracked for monitoring purposes

3. **Crossover**:
   - Exchanges neurons between two parent networks
   - For each layer, a random cutoff point is selected
   - Neurons' weights after the cutoff are swapped between parents

4. **Mutation**:
   - Adds Gaussian noise to weights with probability `mutation_rate`
   - Creates variations in the networks to explore the solution space

5. **Selection**:
   - The top 40% fittest individuals are directly selected for the next generation
   - Parents for crossover are selected with probability proportional to fitness

Sources: [mlfromscratch/supervised_learning/neuroevolution.py:38-48](), [mlfromscratch/supervised_learning/neuroevolution.py:58-76](), [mlfromscratch/supervised_learning/neuroevolution.py:85-125]()

### Usage Example

The Neuroevolution approach requires defining a model builder function that creates the neural network architecture to be optimized:

```python
# Define model builder function
def model_builder(n_inputs, n_outputs):    
    model = NeuralNetwork(optimizer=Adam(), loss=CrossEntropy)
    model.add(Dense(16, input_shape=(n_inputs,)))
    model.add(Activation('relu'))
    model.add(Dense(n_outputs))
    model.add(Activation('softmax'))
    return model

# Create and evolve the model
model = Neuroevolution(population_size=100, 
                      mutation_rate=0.01, 
                      model_builder=model_builder)
model = model.evolve(X_train, y_train, n_generations=3000)

# Use the evolved model
y_pred = model.predict(X_test)
```

Sources: [mlfromscratch/examples/neuroevolution.py:24-58]()

## Relationships to Other Components

Both neural network models integrate with other components in the repository:

1. **MultilayerPerceptron**:
   - Uses `Sigmoid` and `Softmax` from the activation functions module
   - Uses `CrossEntropy` from the loss functions module
   - Implements its own forward and backward passes

2. **Neuroevolution**:
   - Uses the `NeuralNetwork` class from the deep learning framework
   - Can work with any model created using the deep learning components
   - Optimizes models through evolution rather than through gradient-based methods

The MultilayerPerceptron serves as a standalone implementation, while Neuroevolution is a meta-algorithm that can optimize various neural network architectures.

```mermaid
graph TD
    MLP["MultilayerPerceptron"] --> UsesActivations["Uses Sigmoid, Softmax"]
    MLP --> UsesCrossEntropy["Uses CrossEntropy"]
    MLP --> ImplementsOwnBackprop["Implements own backpropagation"]
    
    NE["Neuroevolution"] --> UsesNNFramework["Uses NeuralNetwork class"]
    NE --> UsesAnyArchitecture["Can optimize any architecture"]
    NE --> NoBackprop["No backpropagation needed"]
    
    UsesActivations --> ActivationFunctions["Activation Functions Module"]
    UsesCrossEntropy --> LossFunctions["Loss Functions Module"]
    UsesNNFramework --> DeepLearningFramework["Deep Learning Framework"]
```

Sources: [mlfromscratch/supervised_learning/multilayer_perceptron.py:6-8](), [mlfromscratch/supervised_learning/neuroevolution.py:1-4](), [mlfromscratch/examples/neuroevolution.py:7-12]()

---

# Page: Unsupervised Learning

# Unsupervised Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mlfromscratch/deep_learning/activation_functions.py](mlfromscratch/deep_learning/activation_functions.py)
- [mlfromscratch/examples/demo.py](mlfromscratch/examples/demo.py)
- [mlfromscratch/unsupervised_learning/dcgan.py](mlfromscratch/unsupervised_learning/dcgan.py)
- [mlfromscratch/unsupervised_learning/generative_adversarial_network.py](mlfromscratch/unsupervised_learning/generative_adversarial_network.py)

</details>



## Introduction

This page documents the unsupervised learning algorithms implemented in the ML-From-Scratch repository. Unsupervised learning represents a category of machine learning techniques where algorithms learn patterns from unlabeled data. Unlike supervised learning (see [Supervised Learning](#3)), these algorithms don't require explicit target outputs during training.

The ML-From-Scratch repository provides transparent implementations of various unsupervised learning algorithms, focusing on educational clarity rather than computational efficiency. This page covers the architecture, implementation details, and usage of these algorithms.

## Taxonomy of Unsupervised Learning Algorithms

The repository implements several categories of unsupervised learning algorithms:

```mermaid
graph TD
    A["Unsupervised Learning"] --> B["Clustering"]
    A --> C["Dimensionality Reduction"]
    A --> D["Association Analysis"]
    A --> E["Generative Models"]
    
    B --> B1["K-Means"]
    B --> B2["DBSCAN"]
    B --> B3["Partitioning Around Medoids"]
    B --> B4["Gaussian Mixture Model"]
    
    C --> C1["Principal Component Analysis (PCA)"]
    
    D --> D1["Apriori"]
    D --> D2["FP-Growth"]
    
    E --> E1["Generative Adversarial Network (GAN)"]
    E --> E2["Deep Convolutional GAN (DCGAN)"]
    E --> E3["Restricted Boltzmann Machine (RBM)"]
    E --> E4["Autoencoder"]
    E --> E5["Genetic Algorithm"]
```

Sources: [README.md:293-305]()

## Clustering Algorithms

Clustering algorithms group data points based on similarity measures without prior labels. The repository implements:

| Algorithm | Description | File Path |
|-----------|-------------|-----------|
| K-Means | Partitions data into K clusters by minimizing within-cluster variances | mlfromscratch/unsupervised_learning/k_means.py |
| DBSCAN | Density-based clustering that finds clusters of arbitrary shape | mlfromscratch/unsupervised_learning/dbscan.py |
| Partitioning Around Medoids | More robust version of K-means using medoids instead of means | mlfromscratch/unsupervised_learning/partitioning_around_medoids.py |
| Gaussian Mixture Model | Probabilistic model assuming data is generated from a mixture of Gaussian distributions | mlfromscratch/unsupervised_learning/gaussian_mixture_model.py |

### DBSCAN Example

The DBSCAN implementation is showcased in the repository for clustering the moons dataset, as demonstrated in the README:

```mermaid
flowchart TD
    subgraph "DBSCAN Workflow"
        A["Load Dataset"] --> B["Initialize DBSCAN"]
        B --> C["Fit Model to Data"]
        C --> D["Identify Core Points"]
        D --> E["Expand Clusters"]
        E --> F["Assign Outliers"]
        F --> G["Visualize Clusters"]
    end
```

Sources: [README.md:86-94]()

## Dimensionality Reduction

The repository implements Principal Component Analysis (PCA) for dimensionality reduction:

```mermaid
flowchart LR
    subgraph "PCA Implementation"
        A["Input Data Matrix"] --> B["Compute Covariance Matrix"]
        B --> C["Eigendecomposition"]
        C --> D["Sort Eigenvectors by Eigenvalue"]
        D --> E["Project Data to Lower Dimension"]
    end
```

PCA is a fundamental preprocessing step in many machine learning pipelines, as demonstrated in the demo example, where it reduces digit data to 5 dimensions before classification:

```python
pca = PCA()
X = pca.transform(X, n_components=5) # Reduce to 5 dimensions
```

Sources: [mlfromscratch/examples/demo.py:44-45]()

## Association Analysis

Association analysis discovers relationships between variables in large datasets:

| Algorithm | Description | File Path |
|-----------|-------------|-----------|
| Apriori | Identifies frequent itemsets and generates association rules | mlfromscratch/unsupervised_learning/apriori.py |
| FP-Growth | More efficient algorithm for frequent pattern mining | mlfromscratch/unsupervised_learning/fp_growth.py |

The Apriori algorithm is demonstrated in the README with a simple transaction dataset, showing frequent itemsets and resulting rules:

```
Frequent Itemsets:
[1, 2, 3, 4, [1, 2], [1, 4], [2, 3], [2, 4], [3, 4], [1, 2, 4], [2, 3, 4]]
Rules:
1 -> 2 (support: 0.43, confidence: 1.0)
4 -> 2 (support: 0.57, confidence: 0.8)
[1, 4] -> 2 (support: 0.29, confidence: 1.0)
```

Sources: [README.md:246-267]()

## Generative Models

Generative models learn to generate new data samples that resemble the training data. The repository implements several types:

### Generative Adversarial Networks (GANs)

The repository implements both standard GANs and DCGANs (Deep Convolutional GANs). These networks consist of two competing neural networks:

```mermaid
flowchart LR
    subgraph "GAN Architecture"
        Z["Latent Space\n(Random Noise)"] --> G["Generator Network"]
        G --> F["Generated Images"]
        F --> D["Discriminator Network"]
        R["Real Images"] --> D
        D --> P["Probability\n(Real or Fake)"]
        P --> L["Training Loss"]
        L --> |"Update Generator"| G
        L --> |"Update Discriminator"| D
    end
```

The GAN implementation uses:
- A generator that transforms random noise into images
- A discriminator that classifies images as real or fake
- Adversarial training procedure where both networks improve together

Sources: [mlfromscratch/unsupervised_learning/generative_adversarial_network.py:16-79]()

#### GAN Implementation Details

The GAN implementation in the repository is specifically designed for generating MNIST handwritten digits:

```mermaid
classDiagram
    class GAN {
        +img_rows
        +img_cols
        +img_dim
        +latent_dim
        +discriminator
        +generator
        +combined
        +build_generator()
        +build_discriminator()
        +train()
        +save_imgs()
    }
    
    class Generator {
        +Dense(256)
        +LeakyReLU
        +BatchNormalization
        +Dense(512)
        +LeakyReLU
        +BatchNormalization
        +Dense(1024)
        +LeakyReLU
        +BatchNormalization
        +Dense(784)
        +Tanh
    }
    
    class Discriminator {
        +Dense(512)
        +LeakyReLU
        +Dropout
        +Dense(256)
        +LeakyReLU
        +Dropout
        +Dense(2)
        +Softmax
    }
    
    GAN --> Generator: creates
    GAN --> Discriminator: creates
```

Key components of the GAN implementation:
- **Generator**: Takes 100-dimensional random noise and produces 784-dimensional outputs (28×28 images)
- **Discriminator**: Binary classifier that distinguishes real images from generated ones
- **Training Process**: Alternating training of discriminator and generator networks

Sources: [mlfromscratch/unsupervised_learning/generative_adversarial_network.py:46-77]()

#### DCGAN Implementation Details

The DCGAN extends the standard GAN by using convolutional layers:

```mermaid
classDiagram
    class DCGAN {
        +img_rows
        +img_cols
        +channels
        +img_shape
        +latent_dim
        +discriminator
        +generator
        +combined
        +build_generator()
        +build_discriminator()
        +train()
        +save_imgs()
    }
    
    class Generator {
        +Dense(128*7*7)
        +LeakyReLU
        +Reshape(128,7,7)
        +BatchNormalization
        +UpSampling2D
        +Conv2D(128)
        +LeakyReLU
        +BatchNormalization
        +UpSampling2D
        +Conv2D(64)
        +LeakyReLU
        +BatchNormalization
        +Conv2D(1)
        +Tanh
    }
    
    class Discriminator {
        +Conv2D(32)
        +LeakyReLU
        +Dropout
        +Conv2D(64)
        +ZeroPadding2D
        +LeakyReLU
        +Dropout
        +BatchNormalization
        +Conv2D(128)
        +LeakyReLU
        +Dropout
        +BatchNormalization
        +Conv2D(256)
        +LeakyReLU
        +Dropout
        +Flatten
        +Dense(2)
        +Softmax
    }
    
    DCGAN --> Generator: creates
    DCGAN --> Discriminator: creates
```

The DCGAN offers several advantages over the standard GAN:
- Uses convolutional and upsampling layers for better image quality
- Handles the spatial structure of images explicitly
- Generally produces more stable and higher-quality results

Sources: [mlfromscratch/unsupervised_learning/dcgan.py:13-82]()

### Restricted Boltzmann Machine (RBM)

The repository implements an RBM that can be used for:
- Feature learning
- Dimensionality reduction
- Image reconstruction (as demonstrated in the README)

```mermaid
flowchart TD
    subgraph "RBM Architecture"
        V["Visible Layer\n(Input Data)"] <--> H["Hidden Layer\n(Feature Representation)"]
    end
```

Sources: [README.md:170-179]()

### Genetic Algorithm

The repository includes a genetic algorithm implementation that represents a different type of generative approach using evolutionary principles:

```mermaid
flowchart TD
    A["Initialize Population"] --> B["Evaluate Fitness"]
    B --> C["Selection"]
    C --> D["Crossover"]
    D --> E["Mutation"]
    E --> F["New Population"]
    F --> |"Next Generation"| B
```

The genetic algorithm is demonstrated in the README with a string matching problem, where it evolves candidates to match a target string ("Genetic Algorithm").

Sources: [README.md:216-244]()

## Training Process

The training process for generative models like GANs follows a specific workflow:

```mermaid
sequenceDiagram
    participant G as Generator
    participant D as Discriminator
    participant R as Real Data
    
    loop For each epoch
        D->>D: Set trainable
        R->>D: Feed real data
        G->>D: Generate fake data
        D->>D: Train on both (real=1, fake=0)
        D->>D: Set non-trainable
        G->>D: Generate fake data
        D->>G: Update to fool discriminator
    end
```

The implementation includes:

1. **Alternating training**: First the discriminator, then the generator
2. **Loss calculation**: Based on binary classification (real/fake)
3. **Visualization**: Periodic saving of generated samples

Sources: [mlfromscratch/unsupervised_learning/generative_adversarial_network.py:79-141](), [mlfromscratch/unsupervised_learning/dcgan.py:86-147]()

## Integration with Deep Learning Framework

The unsupervised learning algorithms, especially generative models, leverage the repository's deep learning framework:

```mermaid
flowchart TD
    subgraph "Unsupervised Learning Models"
        GAN["GAN"]
        DCGAN["DCGAN"]
        Autoencoder["Autoencoder"]
        RBM["RBM"]
    end
    
    subgraph "Deep Learning Framework"
        NN["Neural Network"]
        Layers["Layers"]
        Act["Activation Functions"]
        Loss["Loss Functions"]
        Opt["Optimizers"]
    end
    
    GAN --> NN
    DCGAN --> NN
    Autoencoder --> NN
    
    NN --> Layers
    NN --> Loss
    NN --> Opt
    Layers --> Act
```

Key components used:
- **Neural Network**: Base class for building networks ([mlfromscratch/deep_learning/neural_network.py]())
- **Layers**: Dense, Convolutional, Dropout, etc. ([mlfromscratch/deep_learning/layers.py]())
- **Activation Functions**: Sigmoid, TanH, ReLU, LeakyReLU ([mlfromscratch/deep_learning/activation_functions.py]())
- **Optimizers**: Adam optimizer is commonly used ([mlfromscratch/deep_learning/optimizers.py]())

Sources: [mlfromscratch/unsupervised_learning/generative_adversarial_network.py:10-13](), [mlfromscratch/deep_learning/activation_functions.py:6-74]()

## Example Usage

The repository provides example scripts to demonstrate the usage of these algorithms. For instance, to run the GAN example:

```bash
python mlfromscratch/unsupervised_learning/generative_adversarial_network.py
```

For DBSCAN clustering:

```bash
python mlfromscratch/examples/dbscan.py
```

The demo script also demonstrates using PCA for dimensionality reduction before classification:

```python
pca = PCA()
X = pca.transform(X, n_components=5)
```

Sources: [README.md:97-98](), [mlfromscratch/examples/demo.py:44-45]()

## Summary

The unsupervised learning implementations in ML-From-Scratch provide educational examples of algorithms that learn from unlabeled data. These include:

1. **Clustering algorithms**: Group similar data points together
2. **Dimensionality reduction techniques**: Reduce data to lower dimensions while preserving information
3. **Association rule learning**: Discover relationships between variables
4. **Generative models**: Learn to generate new samples resembling the training data

For more information on specific types of generative models, see [Generative Models](#4.1).

Sources: [README.md:293-305]()

---

# Page: Generative Models

# Generative Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlfromscratch/deep_learning/activation_functions.py](mlfromscratch/deep_learning/activation_functions.py)
- [mlfromscratch/examples/demo.py](mlfromscratch/examples/demo.py)
- [mlfromscratch/examples/gradient_boosting_classifier.py](mlfromscratch/examples/gradient_boosting_classifier.py)
- [mlfromscratch/examples/xgboost.py](mlfromscratch/examples/xgboost.py)
- [mlfromscratch/reinforcement_learning/deep_q_network.py](mlfromscratch/reinforcement_learning/deep_q_network.py)
- [mlfromscratch/unsupervised_learning/dcgan.py](mlfromscratch/unsupervised_learning/dcgan.py)
- [mlfromscratch/unsupervised_learning/generative_adversarial_network.py](mlfromscratch/unsupervised_learning/generative_adversarial_network.py)
- [mlfromscratch/unsupervised_learning/genetic_algorithm.py](mlfromscratch/unsupervised_learning/genetic_algorithm.py)

</details>



## Purpose and Scope

This document covers the generative models implemented in ML-From-Scratch. Generative models are a class of unsupervised learning algorithms that learn to generate new data that resembles the training data. The repository implements three main types of generative models:

1. Generative Adversarial Networks (GANs)
2. Deep Convolutional Generative Adversarial Networks (DCGANs)
3. Genetic Algorithms

These models differ from discriminative models, which learn boundaries between classes, as they focus on learning the distribution of the data itself.

Sources: [mlfromscratch/unsupervised_learning/generative_adversarial_network.py](), [mlfromscratch/unsupervised_learning/dcgan.py](), [mlfromscratch/unsupervised_learning/genetic_algorithm.py]()

## Overview of Implemented Models

The following diagram illustrates the generative models implemented in the repository and their relationships:

```mermaid
graph TD
    GM["Generative Models"]
    GAN["GAN Class"]
    DCGAN["DCGAN Class"]
    GA["GeneticAlgorithm Class"]
    
    GM --> GAN
    GM --> DCGAN
    GM --> GA
    
    GAN --> G1["Generator Neural Network"]
    GAN --> D1["Discriminator Neural Network"]
    GAN --> C1["Combined Model"]
    
    DCGAN --> G2["Conv Generator Network"]
    DCGAN --> D2["Conv Discriminator Network"]
    DCGAN --> C2["Combined Model"]
    
    GA --> INI["_initialize()"]
    GA --> FIT["_calculate_fitness()"]
    GA --> MUT["_mutate()"]
    GA --> CROSS["_crossover()"]
    GA --> RUN["run()"]
```

Sources: [mlfromscratch/unsupervised_learning/generative_adversarial_network.py:16-45](), [mlfromscratch/unsupervised_learning/dcgan.py:13-38](), [mlfromscratch/unsupervised_learning/genetic_algorithm.py:5-98]()

## Generative Adversarial Networks (GANs)

### Core Concepts

Generative Adversarial Networks consist of two competing neural networks:

1. **Generator**: Creates synthetic data samples from random noise
2. **Discriminator**: Attempts to distinguish between real and generated samples

These networks are trained adversarially, creating a minimax game where the generator tries to fool the discriminator, and the discriminator tries to correctly identify fake samples.

### Implementation Details

The GAN class in ML-From-Scratch is implemented with:

- MNIST handwritten digits as training data (28x28 images)
- Adam optimizer with learning rate 0.0002
- Cross-entropy loss function
- Latent dimension of 100 for noise input

```mermaid
flowchart TD
    subgraph "GAN Architecture"
        LD["Latent Dimension\n(100)"] --> GEN["Generator Network"]
        GEN --> GSO["Generated Samples\n(28x28 images)"]
        GSO --> DISC["Discriminator Network"]
        RS["Real Samples\n(MNIST digits)"] --> DISC
        DISC --> OUT["Classification\n(Real/Fake)"]
    end
    
    subgraph "Generator Components"
        GNA["Dense(256)"] --> GNLR["LeakyReLU"] 
        GNLR --> GNBN1["BatchNormalization"]
        GNBN1 --> GND2["Dense(512)"]
        GND2 --> GNLR2["LeakyReLU"]
        GNLR2 --> GNBN2["BatchNormalization"]
        GNBN2 --> GND3["Dense(1024)"]
        GND3 --> GNLR3["LeakyReLU"]
        GNLR3 --> GNBN3["BatchNormalization"]
        GNBN3 --> GND4["Dense(784)"]
        GND4 --> GNT["Tanh Activation"]
    end
    
    subgraph "Discriminator Components"
        DNA["Dense(512)"] --> DNLR["LeakyReLU"]
        DNLR --> DND["Dropout(0.5)"]
        DND --> DND2["Dense(256)"]
        DND2 --> DNLR2["LeakyReLU"]
        DNLR2 --> DND3["Dropout(0.5)"]
        DND3 --> DND4["Dense(2)"]
        DND4 --> DNS["Softmax"]
    end
```

The training process alternates between:
1. Training the discriminator to distinguish real and fake images
2. Training the generator to produce more realistic images by freezing the discriminator weights

Sources: [mlfromscratch/unsupervised_learning/generative_adversarial_network.py:16-78](), [mlfromscratch/unsupervised_learning/generative_adversarial_network.py:79-141]()

### GAN Training Process

```mermaid
sequenceDiagram
    participant G as Generator
    participant D as Discriminator
    
    Note over G,D: Each training epoch
    
    G->>G: Generate random noise
    G->>G: Create fake images
    
    Note over D: Train Discriminator
    D->>D: Set discriminator.set_trainable(True)
    D->>D: Select random real samples
    G->>D: Pass generated fake samples
    D->>D: Update weights based on classification error
    
    Note over G: Train Generator
    D->>D: Set discriminator.set_trainable(False)
    G->>G: Generate new noise
    G->>D: Pass new fake samples through combined model
    Note over G,D: Update generator weights to fool discriminator
```

Sources: [mlfromscratch/unsupervised_learning/generative_adversarial_network.py:79-141]()

## Deep Convolutional Generative Adversarial Networks (DCGANs)

### Key Differences from Standard GANs

DCGANs extend the GAN architecture by replacing fully-connected layers with convolutional and transposed convolutional layers, making them more effective for image generation. The DCGAN implementation in this repository incorporates:

- Convolutional and upsampling layers in the generator
- Convolutional layers with stride for downsampling in the discriminator
- Batch normalization and leaky ReLU activations

### Implementation Details

The DCGAN class in ML-From-Scratch has the following architecture:

```mermaid
flowchart TD
    subgraph "DCGAN Generator"
        LD["Latent Dimension\n(100)"] --> GD1["Dense(128*7*7)"]
        GD1 --> GLR["LeakyReLU"]
        GLR --> GR["Reshape(128,7,7)"]
        GR --> GBN1["BatchNormalization"]
        GBN1 --> GUP1["UpSampling2D"]
        GUP1 --> GC1["Conv2D(128, 3x3)"]
        GC1 --> GLR2["LeakyReLU"]
        GLR2 --> GBN2["BatchNormalization"]
        GBN2 --> GUP2["UpSampling2D"]
        GUP2 --> GC2["Conv2D(64, 3x3)"]
        GC2 --> GLR3["LeakyReLU"]
        GLR3 --> GBN3["BatchNormalization"]
        GBN3 --> GC3["Conv2D(1, 3x3)"]
        GC3 --> GT["Tanh Activation"]
    end
    
    subgraph "DCGAN Discriminator"
        I["Input Image\n(1,28,28)"] --> DC1["Conv2D(32, 3x3, stride=2)"]
        DC1 --> DLR1["LeakyReLU"]
        DLR1 --> DDO1["Dropout(0.25)"]
        DDO1 --> DC2["Conv2D(64, 3x3, stride=2)"]
        DC2 --> DZP["ZeroPadding2D"]
        DZP --> DLR2["LeakyReLU"]
        DLR2 --> DDO2["Dropout(0.25)"]
        DDO2 --> DBN1["BatchNormalization"]
        DBN1 --> DC3["Conv2D(128, 3x3, stride=2)"]
        DC3 --> DLR3["LeakyReLU"]
        DLR3 --> DDO3["Dropout(0.25)"]
        DDO3 --> DBN2["BatchNormalization"]
        DBN2 --> DC4["Conv2D(256, 3x3, stride=1)"]
        DC4 --> DLR4["LeakyReLU"]
        DLR4 --> DDO4["Dropout(0.25)"]
        DDO4 --> DF["Flatten"]
        DF --> DD["Dense(2)"]
        DD --> DS["Softmax"]
    end
```

The training process follows the same adversarial approach as standard GANs but benefits from the convolutional architecture for better image generation.

Sources: [mlfromscratch/unsupervised_learning/dcgan.py:13-84](), [mlfromscratch/unsupervised_learning/dcgan.py:86-147]()

## Genetic Algorithms

### Core Concepts

Genetic Algorithms are optimization techniques inspired by natural selection. Unlike GANs which use gradient-based optimization, genetic algorithms use:

1. **Selection**: Choosing the fittest individuals for reproduction
2. **Crossover**: Combining genetic information from parents
3. **Mutation**: Introducing random changes to maintain diversity

### Implementation Details

The `GeneticAlgorithm` class in ML-From-Scratch is designed to generate a target string through evolution:

```mermaid
flowchart TD
    subgraph "GeneticAlgorithm Class"
        INIT["__init__\nparameters: target_string,\npopulation_size, mutation_rate"]
        INIT --> INITIALIZE["_initialize()\nRandomly generate initial population"]
        INITIALIZE --> RUN["run(iterations)"]
        
        RUN --> |"Each iteration"| FITNESS["_calculate_fitness()\nCompute fitness of each individual"]
        FITNESS --> SELECT["Selection\nHigher fitness = higher probability"]
        SELECT --> CROSS["_crossover(parent1, parent2)\nCreate children with genetic material from both parents"]
        CROSS --> MUTATE["_mutate(individual)\nRandomly change characters"]
        MUTATE --> |"Next generation"| RUN
        
        RUN --> |"Target found or max iterations"| DONE["Return fittest individual"]
    end
```

The algorithm's unique features include:
- Fitness calculation based on alphabetical distance between characters
- Probability-based selection proportionate to fitness
- Single-point crossover mechanism
- Character-level mutation with configurable mutation rate

Sources: [mlfromscratch/unsupervised_learning/genetic_algorithm.py:5-98]()

## Training and Usage

### GAN and DCGAN Training

Both GAN and DCGAN in ML-From-Scratch share similar training methods:

1. Initialize the generator and discriminator networks
2. Load and preprocess the MNIST dataset
3. For each epoch:
   - Train the discriminator with real and fake samples
   - Freeze the discriminator and train the generator
4. Save generated images at specified intervals

Training parameters can be customized:
- Number of epochs
- Batch size
- Save interval for image generation

```python
# Example usage for GAN
gan = GAN()
gan.train(n_epochs=200000, batch_size=64, save_interval=400)

# Example usage for DCGAN
dcgan = DCGAN()
dcgan.train(epochs=200000, batch_size=64, save_interval=50)
```

Sources: [mlfromscratch/unsupervised_learning/generative_adversarial_network.py:79-166](), [mlfromscratch/unsupervised_learning/dcgan.py:86-171]()

### Genetic Algorithm Usage

The Genetic Algorithm implementation is used to evolve a population toward a target string:

```python
# Example usage
ga = GeneticAlgorithm(
    target_string="Hello World!",
    population_size=100,
    mutation_rate=0.1
)
ga.run(iterations=1000)
```

The algorithm outputs progress information showing the closest candidate and its fitness at each iteration.

Sources: [mlfromscratch/unsupervised_learning/genetic_algorithm.py:67-98]()

## Performance Considerations

| Model | Strengths | Limitations | Best Used For |
|-------|-----------|------------|--------------|
| GAN | Simple architecture, easier to train | Less effective for complex images | Simple image generation, proof of concept |
| DCGAN | Better image quality, preserved spatial relationships | More parameters, slower training | Higher quality image generation |
| Genetic Algorithm | No gradient requirements, handles discrete spaces | Slow convergence for large search spaces | Optimization problems, string generation, discrete problems |

Sources: [mlfromscratch/unsupervised_learning/generative_adversarial_network.py](), [mlfromscratch/unsupervised_learning/dcgan.py](), [mlfromscratch/unsupervised_learning/genetic_algorithm.py]()

## Relationship to Other Components

The generative models rely on components from the deep learning framework:

```mermaid
graph TD
    subgraph "Generative Models"
        GAN["GAN Class"]
        DCGAN["DCGAN Class"]
        GA["GeneticAlgorithm Class"]
    end
    
    subgraph "Deep Learning Framework"
        NN["NeuralNetwork Class"]
        Optimizers["Optimizers (Adam)"]
        Loss["Loss Functions (CrossEntropy)"]
        Layers["Layers (Dense, Conv2D, etc.)"]
        Activation["Activation Functions"]
    end
    
    GAN --> NN
    GAN --> Optimizers
    GAN --> Loss
    GAN --> Layers
    GAN --> Activation
    
    DCGAN --> NN
    DCGAN --> Optimizers
    DCGAN --> Loss
    DCGAN --> Layers
    DCGAN --> Activation
    
    GA --> |"No dependency"| NN
```

For more information about the neural network implementation used in GANs and DCGANs, see [Deep Learning Framework](#6) and its subsections.

Sources: [mlfromscratch/unsupervised_learning/generative_adversarial_network.py:10-13](), [mlfromscratch/unsupervised_learning/dcgan.py:7-10]()

---

# Page: Reinforcement Learning

# Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mlfromscratch/examples/gradient_boosting_classifier.py](mlfromscratch/examples/gradient_boosting_classifier.py)
- [mlfromscratch/examples/xgboost.py](mlfromscratch/examples/xgboost.py)
- [mlfromscratch/reinforcement_learning/deep_q_network.py](mlfromscratch/reinforcement_learning/deep_q_network.py)
- [mlfromscratch/unsupervised_learning/genetic_algorithm.py](mlfromscratch/unsupervised_learning/genetic_algorithm.py)

</details>



This document provides a technical overview of the reinforcement learning implementations in the ML-From-Scratch repository. This page focuses specifically on the Deep Q-Network (DQN) implementation, the primary reinforcement learning algorithm in the repository. For information about other machine learning paradigms, see [Supervised Learning](#3) or [Unsupervised Learning](#4).

## Overview of Reinforcement Learning

Reinforcement Learning (RL) is a machine learning paradigm where an agent learns to make decisions by interacting with an environment. The agent receives rewards or penalties based on its actions and learns to maximize cumulative rewards over time.

```mermaid
flowchart LR
    subgraph "Reinforcement Learning Process"
        A["Agent"] -->|"Action"| E["Environment"]
        E -->|"State"| A
        E -->|"Reward"| A
    end
```

Sources: [mlfromscratch/reinforcement_learning/deep_q_network.py:8-27]()

## Deep Q-Network Implementation

The repository implements a Deep Q-Network (DQN), a reinforcement learning algorithm that combines Q-learning with deep neural networks. The DQN implementation is located in the `deep_q_network.py` file.

### Architecture and Components

The `DeepQNetwork` class is the main implementation of the DQN algorithm in the repository.

```mermaid
classDiagram
    class DeepQNetwork {
        +epsilon: float
        +gamma: float
        +decay_rate: float
        +min_epsilon: float
        +memory_size: int
        +memory: list
        +env: gym.Env
        +n_states: int
        +n_actions: int
        +model: NeuralNetwork
        +set_model(model)
        -_select_action(state)
        -_memorize(state, action, reward, new_state, done)
        -_construct_training_set(replay)
        +train(n_epochs, batch_size)
        +play(n_epochs)
    }
```

The architecture includes:

1. **Environment Interface**: Uses OpenAI Gym for environment interaction
2. **Memory Replay Buffer**: Stores past experiences for batch learning
3. **Neural Network Model**: Predicts Q-values for state-action pairs
4. **Exploration Strategy**: Implements epsilon-greedy policy

Sources: [mlfromscratch/reinforcement_learning/deep_q_network.py:8-27](), [mlfromscratch/reinforcement_learning/deep_q_network.py:28-42]()

### DQN Learning Process

The DQN algorithm learns using the following process:

```mermaid
flowchart TD
    subgraph "DQN Learning Algorithm"
        A["Initialize environment<br>and memory buffer"] --> B["Select action<br>using ε-greedy policy"]
        B --> C["Execute action<br>in environment"]
        C --> D["Observe reward<br>and next state"]
        D --> E["Store experience<br>in memory buffer"]
        E --> F["Sample random batch<br>from memory"]
        F --> G["Predict current Q-values<br>and next state Q-values"]
        G --> H["Update Q-values<br>using Bellman equation"]
        H --> I["Train neural network<br>on updated Q-values"]
        I --> J["Decay epsilon value"]
        J --> K{"End of episode?"}
        K -->|"No"| B
        K -->|"Yes"| L{"End of training?"}
        L -->|"No"| B
        L -->|"Yes"| M["Finish training"]
    end
```

Key methods in the implementation:

1. **`_select_action`**: Implements epsilon-greedy policy for action selection
2. **`_memorize`**: Stores experiences in memory buffer
3. **`_construct_training_set`**: Builds training data from experiences
4. **`train`**: Main training loop that orchestrates the learning process

Sources: [mlfromscratch/reinforcement_learning/deep_q_network.py:44-52](), [mlfromscratch/reinforcement_learning/deep_q_network.py:54-58](), [mlfromscratch/reinforcement_learning/deep_q_network.py:60-87](), [mlfromscratch/reinforcement_learning/deep_q_network.py:89-130]()

### Q-Value Calculation

The core of the DQN algorithm is the Q-value update, which follows the Bellman equation:

```
Q(s,a) = r + γ * max(Q(s',a'))
```

Where:
- `Q(s,a)` is the expected utility of taking action `a` in state `s`
- `r` is the immediate reward
- `γ` (gamma) is the discount factor for future rewards
- `max(Q(s',a'))` is the maximum expected utility from the next state `s'`

In the implementation, this update is performed in the `_construct_training_set` method:

```mermaid
flowchart LR
    subgraph "Q-Value Update Process"
        A["Current state Q-values"] --> B["Select target Q-value<br>for executed action"]
        C["Reward"] --> D["Calculate target:<br>reward + gamma * max(next_Q)"]
        E["Next state Q-values"] --> D
        D --> F["Update target Q-value"]
        B --> F
        F --> G["Train neural network<br>on updated targets"]
    end
```

Sources: [mlfromscratch/reinforcement_learning/deep_q_network.py:60-87]()

### Memory Replay Mechanism

The DQN uses experience replay to improve learning stability and efficiency:

```mermaid
flowchart TD
    subgraph "Experience Replay Mechanism"
        A["Agent interacts<br>with environment"] --> B["Store experience tuple<br>(s, a, r, s', done)<br>in memory buffer"]
        B --> C["If memory exceeds size limit,<br>remove oldest experience"]
        D["Training phase"] --> E["Sample random batch<br>from memory buffer"]
        E --> F["Construct training data<br>from sampled experiences"]
        F --> G["Train neural network<br>on batch data"]
    end
```

The experience replay breaks the correlation between consecutive training samples, helping to stabilize the learning process.

Sources: [mlfromscratch/reinforcement_learning/deep_q_network.py:54-58]()

## Usage Example

The DQN implementation can be used to solve reinforcement learning problems like the CartPole environment from OpenAI Gym.

```mermaid
flowchart LR
    subgraph "DQN Usage Example"
        A["Initialize DQN"] --> B["Set neural network model"]
        B --> C["Train agent"]
        C --> D["Test agent performance"]
    end
```

Example usage from the repository:

```python
# Create DQN agent
dqn = DeepQNetwork(env_name='CartPole-v1', epsilon=1.0, gamma=0.9)

# Set neural network model
dqn.set_model(some_neural_network_model)

# Train the agent
dqn.train(n_epochs=500, batch_size=32)

# Watch the trained agent perform
dqn.play(n_epochs=10)
```

Sources: [mlfromscratch/reinforcement_learning/deep_q_network.py:28-144](), [README.md:147-168]()

## Implementation Details

### Parameters

The DQN implementation uses several parameters to control the learning process:

| Parameter | Description |
|-----------|-------------|
| `env_name` | Name of the OpenAI Gym environment |
| `epsilon` | Initial exploration rate for epsilon-greedy policy |
| `gamma` | Discount factor for future rewards |
| `decay_rate` | Rate at which epsilon decays during training |
| `min_epsilon` | Minimum value for epsilon |
| `memory_size` | Maximum size of the experience replay buffer |

Sources: [mlfromscratch/reinforcement_learning/deep_q_network.py:9-27](), [mlfromscratch/reinforcement_learning/deep_q_network.py:28-35]()

### Code Structure

The DQN implementation is organized into the following components:

1. **Initialization**: Set up the agent with environment and learning parameters
2. **Model Configuration**: Set the neural network architecture for Q-value prediction
3. **Action Selection**: Choose actions using epsilon-greedy policy
4. **Memory Management**: Store and retrieve experiences
5. **Training**: Update Q-values and train the neural network
6. **Evaluation**: Test the trained agent

Sources: [mlfromscratch/reinforcement_learning/deep_q_network.py:8-144]()

## Integration with Deep Learning Framework

The DQN implementation integrates with the repository's deep learning framework. The neural network model used for Q-value prediction is constructed using the framework's components.

```mermaid
flowchart TD
    subgraph "Repository Architecture"
        A["Reinforcement Learning"] --> B["DeepQNetwork"]
        C["Deep Learning"] --> D["Neural Network"]
        D --> E["Layers"]
        D --> F["Loss Functions"]
        D --> G["Optimizers"]
        B --> D
    end
```

When using the DQN, you can define a neural network model with the appropriate architecture for the problem. The model is passed to the DQN using the `set_model` method.

Sources: [mlfromscratch/reinforcement_learning/deep_q_network.py:41-42](), [README.md:306-307]()

## Practical Example: CartPole Environment

The DQN implementation is demonstrated using the CartPole-v1 environment from OpenAI Gym.

### CartPole Problem Description

In the CartPole environment:
- A pole is attached to a cart moving along a track
- The agent must balance the pole by applying forces to the cart
- Actions: Push the cart left or right
- States: Cart position, velocity, pole angle, and angular velocity
- Reward: +1 for each timestep the pole remains upright
- Episode ends when pole angle exceeds a threshold or cart moves out of bounds

### DQN Configuration for CartPole

```mermaid
flowchart TD
    subgraph "DQN Configuration for CartPole"
        A["Environment: CartPole-v1"] --> B["State Space: 4 dimensions<br>(cart position, velocity,<br>pole angle, angular velocity)"]
        A --> C["Action Space: 2 actions<br>(push left, push right)"]
        D["Neural Network Model"] --> E["Input Layer: 4 neurons"]
        D --> F["Hidden Layer: 64 neurons<br>with ReLU activation"]
        D --> G["Output Layer: 2 neurons<br>(Q-values for each action)"]
    end
```

Sources: [README.md:147-168](), [mlfromscratch/reinforcement_learning/deep_q_network.py:37-39]()

## Performance and Limitations

### Performance

- The DQN implementation can successfully learn to balance the CartPole after several hundred training episodes
- Learning is affected by the neural network architecture, hyperparameters, and random initialization

### Limitations

1. **Limited to discrete action spaces**: The current implementation only supports environments with discrete action spaces
2. **Simple neural network architecture**: The example shows a basic neural network; complex environments might require more sophisticated architectures
3. **Single algorithm implementation**: The repository only implements the original DQN algorithm, not more recent variants like Double DQN, Dueling DQN, or Prioritized Experience Replay

Sources: [mlfromscratch/reinforcement_learning/deep_q_network.py:8-144](), [README.md:306-307]()

## Conclusion

The reinforcement learning implementation in ML-From-Scratch provides a clean, understandable implementation of the Deep Q-Network algorithm. It demonstrates the core concepts of reinforcement learning, including:

1. Agent-environment interaction
2. Value function approximation with neural networks
3. Experience replay for stable learning
4. Exploration-exploitation balance with epsilon-greedy policy

The implementation is designed for educational purposes, prioritizing clarity and understandability over computational efficiency.

Sources: [mlfromscratch/reinforcement_learning/deep_q_network.py:8-27](), [README.md:3-7]()

---

# Page: Deep Learning Framework

# Deep Learning Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlfromscratch/deep_learning/layers.py](mlfromscratch/deep_learning/layers.py)
- [mlfromscratch/deep_learning/loss_functions.py](mlfromscratch/deep_learning/loss_functions.py)
- [mlfromscratch/deep_learning/neural_network.py](mlfromscratch/deep_learning/neural_network.py)
- [mlfromscratch/deep_learning/optimizers.py](mlfromscratch/deep_learning/optimizers.py)
- [mlfromscratch/examples/convolutional_neural_network.py](mlfromscratch/examples/convolutional_neural_network.py)
- [mlfromscratch/examples/multilayer_perceptron.py](mlfromscratch/examples/multilayer_perceptron.py)
- [mlfromscratch/examples/perceptron.py](mlfromscratch/examples/perceptron.py)
- [mlfromscratch/examples/recurrent_neural_network.py](mlfromscratch/examples/recurrent_neural_network.py)
- [mlfromscratch/supervised_learning/naive_bayes.py](mlfromscratch/supervised_learning/naive_bayes.py)

</details>



## Purpose and Scope

This document describes the Deep Learning Framework implemented in the ML-From-Scratch repository. The framework provides a modular, NumPy-based implementation of neural networks without relying on high-level libraries like TensorFlow or PyTorch. It serves educational purposes by exposing the inner workings of deep learning while maintaining a clean API.

For specific neural network types built using this framework, see:
- [Neural Network Models](#3.4)
- [Generative Models](#4.1)

## Architecture Overview

The framework is built around a core `NeuralNetwork` class that acts as a container for layers. It follows a sequential model architecture where layers are stacked in order, with each layer implementing forward and backward pass methods.

```mermaid
graph TD
    NN["NeuralNetwork"] --> |contains| Layers["Layers"]
    NN --> |uses| Optimizer["Optimizer"]
    NN --> |uses| Loss["Loss Function"]
    
    Layers --> Layer["Layer Base Class"]
    Layer --> Dense["Dense Layer"]
    Layer --> Conv2D["Conv2D Layer"]
    Layer --> RNN["RNN Layer"]
    Layer --> Pool["Pooling Layers"]
    Layer --> Utility["Utility Layers"]
    
    Dense --> |applies| Act["Activation Functions"]
    Conv2D --> |applies| Act
    RNN --> |applies| Act
    
    Act --> ReLU["ReLU"]
    Act --> Sigmoid["Sigmoid"]
    Act --> Softmax["Softmax"]
    Act --> TanH["TanH"]
    
    Optimizer --> SGD["StochasticGradientDescent"]
    Optimizer --> Adam["Adam"]
    Optimizer --> RMSprop["RMSprop"]
    
    Loss --> CE["CrossEntropy"]
    Loss --> SL["SquareLoss"]
```

Sources: [mlfromscratch/deep_learning/neural_network.py:9-123](), [mlfromscratch/deep_learning/layers.py:10-38]()

## Core Components

### Neural Network Base Class

The `NeuralNetwork` class serves as the foundation of the framework, managing:
- Layer assembly and initialization
- Forward and backward propagation
- Batch-based training process
- Performance tracking and model visualization

```mermaid
classDiagram
    class NeuralNetwork {
        +layers: List
        +optimizer: Optimizer
        +loss_function: Loss
        +errors: Dict
        +add(layer)
        +fit(X, y, n_epochs, batch_size)
        +train_on_batch(X, y)
        +test_on_batch(X, y)
        +predict(X)
        +summary(name)
        -_forward_pass(X, training)
        -_backward_pass(loss_grad)
    }
```

Key methods:
- `add()`: Appends a layer to the network and initializes its weights if needed
- `fit()`: Trains the model over multiple epochs with batch processing
- `_forward_pass()`: Propagates input through all layers
- `_backward_pass()`: Propagates gradients backward and updates weights

Sources: [mlfromscratch/deep_learning/neural_network.py:9-123]()

### Layer System

All network layers inherit from a base `Layer` class that defines a common interface:

```mermaid
classDiagram
    Layer <|-- Dense
    Layer <|-- Conv2D
    Layer <|-- RNN
    Layer <|-- PoolingLayer
    Layer <|-- BatchNormalization
    Layer <|-- Dropout
    Layer <|-- Flatten
    Layer <|-- Activation
    
    PoolingLayer <|-- MaxPooling2D
    PoolingLayer <|-- AveragePooling2D
    
    class Layer {
        +set_input_shape(shape)
        +layer_name()
        +parameters()
        +forward_pass(X, training)
        +backward_pass(accum_grad)
        +output_shape()
    }
    
    class Dense {
        -W: weights
        -w0: bias
        -layer_input
        +initialize(optimizer)
        +forward_pass(X, training)
        +backward_pass(accum_grad)
    }
```

Sources: [mlfromscratch/deep_learning/layers.py:10-641]()

#### Layer Types

1. **Dense Layer**: Fully-connected layer implementing:
   - Matrix multiplication (X·W + b) in forward pass
   - Gradient calculation and weight updates in backward pass

2. **Convolutional Layer (Conv2D)**: 
   - Performs 2D convolutions using efficient im2col operations
   - Supports different padding modes and strides

3. **Recurrent Layer (RNN)**:
   - Implements vanilla RNN with tunable truncated backpropagation 
   - Maintains internal state across time steps

4. **Utility Layers**:
   - `BatchNormalization`: Normalizes activations for improved training
   - `Dropout`: Randomly zeroes elements for regularization
   - `Flatten`: Converts multidimensional input to vectors
   - `MaxPooling2D`/`AveragePooling2D`: Downsampling operations
   - `Activation`: Applies non-linear activation functions

Sources: [mlfromscratch/deep_learning/layers.py:41-95](), [mlfromscratch/deep_learning/layers.py:98-196](), [mlfromscratch/deep_learning/layers.py:200-287](), [mlfromscratch/deep_learning/layers.py:290-641]()

### Activation Functions

Activation functions introduce non-linearity to the network. The framework includes:
- ReLU, LeakyReLU
- Sigmoid, TanH
- Softmax (for classification output)
- ELU, SELU, SoftPlus

All activation functions expose a consistent interface:
- Function call for forward computation
- `gradient()` method for backward computation

Sources: [mlfromscratch/deep_learning/layers.py:605-641]()

### Loss Functions

Loss functions measure prediction error and guide training:

```mermaid
classDiagram
    Loss <|-- SquareLoss
    Loss <|-- CrossEntropy
    
    class Loss {
        +loss(y_true, y_pred)
        +gradient(y, y_pred)
        +acc(y, y_pred)
    }
    
    class SquareLoss {
        +loss(y, y_pred)
        +gradient(y, y_pred)
    }
    
    class CrossEntropy {
        +loss(y, p)
        +gradient(y, p)
        +acc(y, p)
    }
```

- `CrossEntropy`: Used for classification tasks
- `SquareLoss`: Used for regression tasks

Sources: [mlfromscratch/deep_learning/loss_functions.py:6-39]()

### Optimizers

Optimizers adjust model weights to minimize the loss function:

```mermaid
classDiagram
    class Optimizer {
        +update(w, grad_wrt_w)
    }
    
    Optimizer <|-- StochasticGradientDescent
    Optimizer <|-- Adam
    Optimizer <|-- RMSprop
    Optimizer <|-- Adagrad
    Optimizer <|-- Adadelta
    
    class StochasticGradientDescent {
        +learning_rate
        +momentum
        +update(w, grad_wrt_w)
    }
    
    class Adam {
        +learning_rate
        +b1: decay_rate_1
        +b2: decay_rate_2
        +update(w, grad_wrt_w)
    }
```

The framework implements standard optimization algorithms:
- SGD with momentum
- Adam, RMSprop
- Adagrad, Adadelta

Each optimizer exposes an `update(w, grad_wrt_w)` method that returns updated weights.

Sources: [mlfromscratch/deep_learning/optimizers.py:8-130]()

## Training Process

The training process follows this flow:

```mermaid
sequenceDiagram
    participant User
    participant NN as "NeuralNetwork"
    participant Layer
    participant Optimizer
    participant Loss
    
    User->>NN: Initialize(optimizer, loss)
    User->>NN: Add Layers
    User->>NN: fit(X_train, y_train)
    
    loop For each epoch
        loop For each batch
            NN->>Layer: forward_pass(X_batch)
            Layer-->>NN: Output
            NN->>Loss: Calculate Loss & Acc
            Loss-->>NN: Loss Value & Gradient
            NN->>Layer: backward_pass(gradient)
            Layer->>Optimizer: Update Weights
        end
        
        opt If validation data provided
            NN->>NN: test_on_batch(X_val, y_val)
            NN->>NN: Record validation error
        end
    end
    
    User->>NN: predict(X_test)
    NN-->>User: Prediction Result
```

1. The forward pass propagates data through all layers
2. Loss and gradients are calculated
3. The backward pass updates weights in each layer
4. The process repeats for each batch in each epoch

Sources: [mlfromscratch/deep_learning/neural_network.py:73-88](), [mlfromscratch/deep_learning/neural_network.py:90-101]()

## Usage Examples

### Multilayer Perceptron

```python
# Create neural network with Adam optimizer and Cross Entropy loss
clf = NeuralNetwork(optimizer=Adam(),
                    loss=CrossEntropy,
                    validation_data=(X_test, y_test))

# Add layers
clf.add(Dense(512, input_shape=(n_features,)))
clf.add(Activation('leaky_relu'))
clf.add(Dense(512))
clf.add(Activation('leaky_relu'))
clf.add(Dropout(0.25))
clf.add(Dense(10))
clf.add(Activation('softmax'))

# Train
train_err, val_err = clf.fit(X_train, y_train, n_epochs=50, batch_size=256)
```

Sources: [mlfromscratch/examples/multilayer_perceptron.py:37-58]()

### Convolutional Neural Network

```python
# Create neural network
clf = NeuralNetwork(optimizer=Adam(),
                    loss=CrossEntropy,
                    validation_data=(X_test, y_test))

# Add convolutional layers
clf.add(Conv2D(n_filters=16, filter_shape=(3,3), input_shape=(1,8,8), padding='same'))
clf.add(Activation('relu'))
clf.add(Dropout(0.25))
clf.add(BatchNormalization())
clf.add(Conv2D(n_filters=32, filter_shape=(3,3), padding='same'))
clf.add(Activation('relu'))
clf.add(Flatten())
clf.add(Dense(10))
clf.add(Activation('softmax'))

# Train
train_err, val_err = clf.fit(X_train, y_train, n_epochs=50, batch_size=256)
```

Sources: [mlfromscratch/examples/convolutional_neural_network.py:42-65]()

### Recurrent Neural Network

```python
# Create neural network
clf = NeuralNetwork(optimizer=Adam(),
                    loss=CrossEntropy)

# Add RNN layer
clf.add(RNN(10, activation="tanh", bptt_trunc=5, input_shape=(10, 61)))
clf.add(Activation('softmax'))

# Train
train_err, _ = clf.fit(X_train, y_train, n_epochs=500, batch_size=512)
```

Sources: [mlfromscratch/examples/recurrent_neural_network.py:47-61]()

## Model Debugging and Visualization

The framework provides a `summary()` method that displays layer information:

```
+---------------------+
|    Model Summary    |
+---------------------+
Input Shape: (64,)
+----------------------+---------------+----------------+
|     Layer Type       |  Parameters   |  Output Shape  |
+----------------------+---------------+----------------+
| Dense                | 33280         | (512,)         |
| Activation (LeakyRe  | 0             | (512,)         |
| Dense                | 262656        | (512,)         |
| Activation (LeakyRe  | 0             | (512,)         |
| Dropout              | 0             | (512,)         |
| Dense                | 5130          | (10,)          |
| Activation (Softmax  | 0             | (10,)          |
+----------------------+---------------+----------------+
Total Parameters: 301066
```

Additionally, the framework tracks training and validation errors that can be plotted to visualize learning progress.

Sources: [mlfromscratch/deep_learning/neural_network.py:103-119]()

## Implementation Benefits

The framework offers several advantages:

1. **Educational Value**: Clear implementation shows how deep learning algorithms work
2. **Modularity**: Components can be mixed and matched to create different architectures
3. **Pythonic Interface**: API similar to higher-level frameworks but with transparent implementation
4. **Minimal Dependencies**: Relies primarily on NumPy for computation
5. **Extensibility**: Easy to add new layer types, activation functions, or optimizers

By using this framework, users can gain deeper understanding of neural network concepts while building functional models.

---

# Page: Layers

# Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlfromscratch/deep_learning/layers.py](mlfromscratch/deep_learning/layers.py)
- [mlfromscratch/supervised_learning/naive_bayes.py](mlfromscratch/supervised_learning/naive_bayes.py)
- [mlfromscratch/utils/data_operation.py](mlfromscratch/utils/data_operation.py)

</details>



## Purpose and Scope

This document provides a technical reference for the neural network layer implementations in the ML-From-Scratch deep learning framework. Layers are the fundamental building blocks that enable the construction of neural network architectures - from simple feed-forward networks to complex convolutional and recurrent networks. For information about the activation functions that can be applied to these layers, see [Activation Functions](#6.2), and for details on loss functions and optimizers used to train these layers, see [Loss Functions and Optimizers](#6.3).

## Layer Architecture

All layer implementations inherit from a base `Layer` class that defines the common interface all layers must implement.

### Layer Base Class

The abstract base `Layer` class serves as the foundation for all layer types:

```mermaid
classDiagram
    class Layer {
        +input_shape
        +set_input_shape(shape)
        +layer_name()
        +parameters()
        +forward_pass(X, training)*
        +backward_pass(accum_grad)*
        +output_shape()*
    }
    note for Layer "* Abstract methods that must be implemented by subclasses"
```

Sources: [mlfromscratch/deep_learning/layers.py:10-38]()

This interface ensures all layers:
- Track their input shape
- Can report their name for model summaries
- Report their parameter count
- Implement forward computation
- Implement backward gradient propagation
- Report their output shape

### Layer Inheritance Hierarchy

```mermaid
graph TD
    Layer["Layer (Abstract Base Class)"] --> Dense["Dense (Fully Connected)"]
    Layer --> RNN["RNN (Recurrent Neural Network)"]
    Layer --> Conv2D["Conv2D (2D Convolutional)"]
    Layer --> BatchNormalization["BatchNormalization"]
    Layer --> PoolingLayer["PoolingLayer (Abstract)"]
    Layer --> ConstantPadding2D["ConstantPadding2D"]
    Layer --> Flatten["Flatten"]
    Layer --> UpSampling2D["UpSampling2D"]
    Layer --> Reshape["Reshape"]
    Layer --> Dropout["Dropout"]
    Layer --> Activation["Activation"]
    
    PoolingLayer --> MaxPooling2D["MaxPooling2D"]
    PoolingLayer --> AveragePooling2D["AveragePooling2D"]
    
    ConstantPadding2D --> ZeroPadding2D["ZeroPadding2D"]
```

Sources: [mlfromscratch/deep_learning/layers.py]()

## Core Layer Implementations

### Dense Layer

The Dense layer implements a fully connected neural network layer that applies a linear transformation: `output = X·W + w0`.

```mermaid
graph LR
    X["Input [batch_size, in_features]"] --> Mul["Matrix Multiply"]
    W["Weights [in_features, n_units]"] --> Mul
    Mul --> Add["+"]
    w0["Bias [1, n_units]"] --> Add
    Add --> Out["Output [batch_size, n_units]"]
```

Sources: [mlfromscratch/deep_learning/layers.py:41-95]()

**Key Properties:**
- **Parameters**: Weight matrix `W` and bias vector `w0`
- **Initialization**: Weights initialized uniformly within `±1/sqrt(input_shape[0])`
- **Forward pass**: Matrix multiplication and bias addition
- **Backward pass**: Computes gradients for weights and inputs, updates weights using optimizers

**Usage example in neural networks**: Output layers for classification/regression, hidden layers in MLPs.

### Recurrent Neural Network (RNN)

The RNN layer implements a vanilla recurrent neural network that processes sequential data by maintaining a hidden state across time steps.

```mermaid
graph TD
    Xt["Input at time t [batch, features]"] --> Ul["U·X"]
    St1["State at t-1 [batch, n_units]"] --> Wl["W·S"]
    Ul --> Add["+"]
    Wl --> Add
    Add --> Act["Activation function"]
    Act --> St["State at time t [batch, n_units]"]
    St --> V["V·S"]
    V --> Ot["Output at time t [batch, features]"]
    
    subgraph "RNN Cell operations"
        Ul
        Wl
        Add
        Act
        V
    end
```

Sources: [mlfromscratch/deep_learning/layers.py:98-198]()

**Key Properties:**
- **Parameters**: Three weight matrices:
  - `U`: Input-to-hidden weights (n_units × input_dim)
  - `W`: Hidden-to-hidden weights (n_units × n_units)
  - `V`: Hidden-to-output weights (input_dim × n_units)
- **State management**: Maintains hidden state across time steps
- **Backpropagation**: Implements truncated backpropagation through time (BPTT)
- **Activation**: Configurable activation function for the hidden state

**Usage example**: Text processing, time series prediction, sequence modeling.

### Convolutional Layer (Conv2D)

The Conv2D layer implements 2D convolution for spatial data processing, such as images.

```mermaid
graph TD
    Input["Input [batch, channels, height, width]"] --> Pad["Apply padding if needed"]
    Pad --> ImCol["Transform to column format (image_to_column)"]
    ImCol --> MatMul["Matrix multiplication with filters"]
    WFilter["Filters [n_filters, channels, filter_height, filter_width]"] --> WReshape["Reshape to [n_filters, -1]"]
    WReshape --> MatMul
    MatMul --> BiasAdd["Add bias"]
    BiasAdd --> OutReshape["Reshape to output format"]
    OutReshape --> Output["Output [batch, n_filters, out_height, out_width]"]
```

Sources: [mlfromscratch/deep_learning/layers.py:200-287]()

**Key Properties:**
- **Parameters**: Filter weights and biases
- **Configurability**: Adjustable number of filters, filter size, stride, and padding
- **Implementation approach**: Uses im2col technique for efficient convolution
- **Output shape**: Determined by input dimensions, filter size, stride, and padding

**Usage example**: Feature extraction from images, CNNs for image classification/detection.

### BatchNormalization Layer

The BatchNormalization layer normalizes activations to have zero mean and unit variance, which helps stabilize and accelerate training.

```mermaid
graph LR
    Input["Input"] --> Sub["X - mean"]
    Sub --> Div["/ sqrt(var + eps)"]
    Div --> Scale["gamma · X_norm"]
    Scale --> Shift["+ beta"]
    Shift --> Output["Output"]
```

Sources: [mlfromscratch/deep_learning/layers.py:290-362]()

**Key Properties:**
- **Parameters**: Gamma (scale) and beta (shift)
- **Statistics tracking**: Maintains running mean and variance for inference
- **Training vs. inference**: Different behavior based on phase
- **Momentum**: Uses momentum to update running statistics

**Usage example**: Commonly placed after convolutional or dense layers to normalize activations.

### Pooling Layers

Pooling layers downsample spatial dimensions while preserving important features.

```mermaid
graph TD
    Input["Input [batch, channels, height, width]"] --> ImCol["Transform to column format"]
    ImCol --> Pool["Apply pooling operation"]
    Pool --> Reshape["Reshape to output format"]
    Reshape --> Output["Output [batch, channels, reduced_height, reduced_width]"]
    
    Pool --> |"MaxPooling2D"| Max["Take maximum value in each window"]
    Pool --> |"AveragePooling2D"| Avg["Take average value in each window"]
```

Sources: [mlfromscratch/deep_learning/layers.py:365-435]()

**Layer Types:**
- **MaxPooling2D**: Selects maximum value in each pooling window
- **AveragePooling2D**: Computes average value in each pooling window

**Key Properties:**
- **Configuration**: Adjustable pool size and stride
- **Parameter-free**: No learnable parameters
- **Dimension reduction**: Reduces spatial dimensions while retaining important features
- **Gradient propagation**: MaxPooling propagates gradients only to the maximum value in each window

**Usage example**: Commonly used in CNNs to reduce dimensionality between convolutional layers.

## Utility Layers

### Flatten Layer

Reshapes multi-dimensional data into vectors.

```mermaid
graph LR
    Input["Input [batch, channels, height, width]"] --> Reshape["Reshape to 2D"]
    Reshape --> Output["Output [batch, channels*height*width]"]
```

Sources: [mlfromscratch/deep_learning/layers.py:501-516]()

**Usage example**: Used to transition from convolutional layers to dense layers in CNNs.

### Reshape Layer

Transforms input to a specified shape.

```mermaid
graph LR
    Input["Input [batch, dimensions...]"] --> Reshape["Reshape to target shape"]
    Reshape --> Output["Output [batch, target_shape...]"]
```

Sources: [mlfromscratch/deep_learning/layers.py:550-572]()

**Usage example**: Used for reshaping data between layers with different dimensional requirements.

### Dropout Layer

Randomly sets a fraction of inputs to zero during training to prevent overfitting.

```mermaid
graph LR
    Input["Input"] --> GenMask["Generate random mask (training only)"]
    GenMask --> Apply["X * mask"]
    Apply --> Output["Output"]
```

Sources: [mlfromscratch/deep_learning/layers.py:575-603]()

**Key Properties:**
- **Regularization**: Helps prevent overfitting by promoting robustness
- **Training specificity**: Only active during training
- **Probability**: Configurable dropout probability

**Usage example**: Often applied after dense layers in deep networks to reduce overfitting.

### Activation Layer

Applies an activation function element-wise to the input.

```mermaid
graph LR
    Input["Input"] --> Apply["Apply activation function"]
    Apply --> Output["Output"]
```

Sources: [mlfromscratch/deep_learning/layers.py:616-641]()

**Key Properties:**
- **Function selection**: Uses activation functions from activation_functions module
- **Gradient computation**: Stores input for gradient calculation in backward pass
- **Available functions**: ReLU, Sigmoid, SELU, ELU, Softmax, LeakyReLU, TanH, SoftPlus

**Usage example**: Applied after linear transformations to introduce non-linearity.

## Layer Data Flow

The power of neural networks comes from stacking layers and propagating information forward and backward through them.

### Forward Pass

During the forward pass, data flows sequentially through the network's layers:

```mermaid
graph LR
    X["Input data X"] --> L1F["Layer 1 forward_pass(X, training)"]
    L1F --> L2F["Layer 2 forward_pass(output1, training)"]
    L2F --> L3F["Layer 3 forward_pass(output2, training)"]
    L3F --> Y["Final output Y"]
```

Sources: [mlfromscratch/deep_learning/layers.py]()

In each layer's `forward_pass` method:
1. The input is stored for use in the backward pass
2. The layer applies its specific transformation
3. The transformed output is returned

### Backward Pass

During the backward pass, gradients flow backward through the network:

```mermaid
graph RL
    dY["Gradient dY"] --> L3B["Layer 3 backward_pass(dY)"]
    L3B --> L2B["Layer 2 backward_pass(dL3)"]
    L2B --> L1B["Layer 1 backward_pass(dL2)"]
    L1B --> dX["Gradient dX"]
```

Sources: [mlfromscratch/deep_learning/layers.py]()

In each layer's `backward_pass` method:
1. Gradient with respect to parameters is computed (if trainable)
2. Parameters are updated using an optimizer (if trainable)
3. Gradient with respect to input is computed
4. This gradient is passed to the previous layer

## Helper Functions

The layers implementation includes specialized helper functions primarily for convolutional operations:

### Convolution Support Functions

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `determine_padding` | Calculates padding values based on filter shape and desired output type ("same" or "valid") | [mlfromscratch/deep_learning/layers.py:646-665]() |
| `get_im2col_indices` | Computes indices for efficient image-to-column transformation | [mlfromscratch/deep_learning/layers.py:668-686]() |
| `image_to_column` | Transforms image data to column format for efficient convolution | [mlfromscratch/deep_learning/layers.py:692-709]() |
| `column_to_image` | Transforms column data back to image format | [mlfromscratch/deep_learning/layers.py:716-733]() |

These functions implement the im2col approach, which converts convolution operations to efficient matrix multiplications.

## Integration with Neural Network Models

Layers are designed to be stacked together to form complete neural network models:

```mermaid
graph TD
    Input["Input Data"] --> L1["Layer 1 (e.g., Conv2D)"]
    L1 --> L2["Layer 2 (e.g., Activation)"]
    L2 --> L3["Layer 3 (e.g., MaxPooling2D)"]
    L3 --> L4["Layer 4 (e.g., Flatten)"]
    L4 --> L5["Layer 5 (e.g., Dense)"]
    L5 --> L6["Layer 6 (e.g., Activation)"]
    L6 --> Output["Network Output"]
    
    subgraph "Neural Network Model"
        L1
        L2
        L3
        L4
        L5
        L6
    end
```

Sources: [mlfromscratch/deep_learning/layers.py]()

The consistent interface ensures that:
1. Each layer's output shape matches the next layer's input shape
2. Gradients can flow backward through the entire network
3. Trainable parameters can be updated during backpropagation

## Summary

The Layers module provides a comprehensive set of neural network building blocks that follow a consistent interface. By combining these layers, users can construct virtually any neural network architecture, from basic feed-forward networks to complex convolutional and recurrent models. Each layer encapsulates both the forward computation for prediction and the backward computation for learning, making the implementation both educational and practical.

---

# Page: Activation Functions

# Activation Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlfromscratch/deep_learning/activation_functions.py](mlfromscratch/deep_learning/activation_functions.py)
- [mlfromscratch/examples/demo.py](mlfromscratch/examples/demo.py)
- [mlfromscratch/unsupervised_learning/dcgan.py](mlfromscratch/unsupervised_learning/dcgan.py)
- [mlfromscratch/unsupervised_learning/generative_adversarial_network.py](mlfromscratch/unsupervised_learning/generative_adversarial_network.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document covers the activation functions implemented in the ML-From-Scratch library. Activation functions are mathematical operations that introduce non-linearity into neural networks, allowing them to learn complex patterns. Without activation functions, neural networks would be limited to learning only linear relationships, regardless of their depth.

The activation function implementations in this codebase are found in the `activation_functions.py` file and are used throughout the deep learning models, including neural networks, GANs, and other architectures. 

For information about how these activation functions are used within neural network layers, see [Layers](#6.1). For details about how they work with loss functions and optimizers, see [Loss Functions and Optimizers](#6.3).

## Overview

Activation functions in ML-From-Scratch follow a consistent implementation pattern. Each activation function is implemented as a class with two primary methods:
- `__call__`: Implements the forward pass calculation
- `gradient`: Implements the derivative calculation needed for backpropagation

This design allows for easy application of activation functions to neural network outputs and straightforward computation of gradients during training.

```mermaid
classDiagram
    class "ActivationFunction" {
        +__call__(x): forward pass
        +gradient(x): derivative
    }
    "ActivationFunction" <|-- "Sigmoid"
    "ActivationFunction" <|-- "ReLU"
    "ActivationFunction" <|-- "Softmax"
    "ActivationFunction" <|-- "TanH"
    "ActivationFunction" <|-- "LeakyReLU"
    "ActivationFunction" <|-- "ELU"
    "ActivationFunction" <|-- "SELU"
    "ActivationFunction" <|-- "SoftPlus"
```

Sources: [mlfromscratch/deep_learning/activation_functions.py:1-76]()

## Data Flow Through Activation Functions

The following diagram illustrates how activation functions are positioned within the neural network's computational flow:

```mermaid
flowchart LR
    subgraph "NeuralNetwork"
        Input["Input Data"] --> Layer["Dense Layer\n(Linear Transformation)"]
        Layer --> Activation["Activation Function\n(__call__ method)"]
        Activation --> Output["Layer Output"]
        
        subgraph "Backpropagation"
            GradOutput["Gradient from next layer"] --> GradActivation["Activation Gradient\n(gradient method)"]
            GradActivation --> GradLayer["Layer Gradient"]
        end
    end
```

Sources: [mlfromscratch/deep_learning/activation_functions.py:1-76](), [mlfromscratch/examples/demo.py:66-71]()

## Available Activation Functions

The library implements the following activation functions:

### Sigmoid

Sigmoid squashes input values to the range (0, 1), making it useful for binary classification problems and gates in recurrent neural networks.

```mermaid
graph TD
    subgraph "Sigmoid"
        Func["Function: σ(x) = 1/(1 + e^-x)"]
        Grad["Gradient: σ'(x) = σ(x) * (1 - σ(x))"]
    end
```

Implementation:
```python
def __call__(self, x):
    return 1 / (1 + np.exp(-x))

def gradient(self, x):
    return self.__call__(x) * (1 - self.__call__(x))
```

Sources: [mlfromscratch/deep_learning/activation_functions.py:6-11]()

### Softmax

Softmax converts a vector of values to a probability distribution, ensuring all outputs sum to 1. It's commonly used in the output layer of multi-class classification models.

```mermaid
graph TD
    subgraph "Softmax"
        Func["Function: softmax(x)_i = e^(x_i) / Σ(e^(x_j))"]
        Grad["Gradient: softmax'(x)_i = softmax(x)_i * (1 - softmax(x)_i)"]
        Note["Note: Numerical stability trick:\nsubtract max(x) before exponentiation"]
    end
```

Implementation:
```python
def __call__(self, x):
    e_x = np.exp(x - np.max(x, axis=-1, keepdims=True))
    return e_x / np.sum(e_x, axis=-1, keepdims=True)

def gradient(self, x):
    p = self.__call__(x)
    return p * (1 - p)
```

Note: The implementation subtracts the maximum value before exponentiation to prevent numerical overflow.

Sources: [mlfromscratch/deep_learning/activation_functions.py:13-20]()

### TanH (Hyperbolic Tangent)

TanH squashes values to the range (-1, 1) and is zero-centered, often making it preferable to sigmoid for hidden layers.

```mermaid
graph TD
    subgraph "TanH"
        Func["Function: tanh(x) = 2/(1 + e^(-2x)) - 1"]
        Grad["Gradient: tanh'(x) = 1 - tanh(x)²"]
    end
```

Implementation:
```python
def __call__(self, x):
    return 2 / (1 + np.exp(-2*x)) - 1

def gradient(self, x):
    return 1 - np.power(self.__call__(x), 2)
```

Sources: [mlfromscratch/deep_learning/activation_functions.py:22-27]()

### ReLU (Rectified Linear Unit)

ReLU is one of the most widely used activation functions due to its computational efficiency and effectiveness in addressing the vanishing gradient problem.

```mermaid
graph TD
    subgraph "ReLU"
        Func["Function: ReLU(x) = max(0, x)"]
        Grad["Gradient: ReLU'(x) = 1 if x > 0, 0 otherwise"]
    end
```

Implementation:
```python
def __call__(self, x):
    return np.where(x >= 0, x, 0)

def gradient(self, x):
    return np.where(x >= 0, 1, 0)
```

Sources: [mlfromscratch/deep_learning/activation_functions.py:29-34]()

### LeakyReLU

LeakyReLU addresses the "dying ReLU" problem by allowing a small gradient when the unit is not active.

```mermaid
graph TD
    subgraph "LeakyReLU"
        Func["Function: LeakyReLU(x) = x if x > 0, αx otherwise"]
        Grad["Gradient: LeakyReLU'(x) = 1 if x > 0, α otherwise"]
        Alpha["Default α = 0.2"]
    end
```

Implementation:
```python
def __init__(self, alpha=0.2):
    self.alpha = alpha

def __call__(self, x):
    return np.where(x >= 0, x, self.alpha * x)

def gradient(self, x):
    return np.where(x >= 0, 1, self.alpha)
```

Sources: [mlfromscratch/deep_learning/activation_functions.py:36-44]()

### ELU (Exponential Linear Unit)

ELU provides smoother gradients for negative inputs compared to ReLU variants, potentially leading to faster learning.

```mermaid
graph TD
    subgraph "ELU"
        Func["Function: ELU(x) = x if x > 0, α(e^x - 1) otherwise"]
        Grad["Gradient: ELU'(x) = 1 if x > 0, ELU(x) + α otherwise"]
        Alpha["Default α = 0.1"]
    end
```

Implementation:
```python
def __init__(self, alpha=0.1):
    self.alpha = alpha 

def __call__(self, x):
    return np.where(x >= 0.0, x, self.alpha * (np.exp(x) - 1))

def gradient(self, x):
    return np.where(x >= 0.0, 1, self.__call__(x) + self.alpha)
```

Sources: [mlfromscratch/deep_learning/activation_functions.py:46-54]()

### SELU (Scaled Exponential Linear Unit)

SELU is designed to enable self-normalizing properties in neural networks, automatically maintaining mean 0 and standard deviation 1 across layers.

```mermaid
graph TD
    subgraph "SELU"
        Func["Function: SELU(x) = scale * x if x > 0,\nscale * α(e^x - 1) otherwise"]
        Grad["Gradient: SELU'(x) = scale if x > 0,\nscale * α * e^x otherwise"]
        Params["α = 1.6732632423543772848\nscale = 1.0507009873554804934"]
    end
```

Implementation:
```python
def __init__(self):
    self.alpha = 1.6732632423543772848170429916717
    self.scale = 1.0507009873554804934193349852946 

def __call__(self, x):
    return self.scale * np.where(x >= 0.0, x, self.alpha*(np.exp(x)-1))

def gradient(self, x):
    return self.scale * np.where(x >= 0.0, 1, self.alpha * np.exp(x))
```

Sources: [mlfromscratch/deep_learning/activation_functions.py:56-67]()

### SoftPlus

SoftPlus can be viewed as a smooth approximation of the ReLU function, with a softer transition at x = 0.

```mermaid
graph TD
    subgraph "SoftPlus"
        Func["Function: SoftPlus(x) = ln(1 + e^x)"]
        Grad["Gradient: SoftPlus'(x) = 1/(1 + e^(-x)) = sigmoid(x)"]
    end
```

Implementation:
```python
def __call__(self, x):
    return np.log(1 + np.exp(x))

def gradient(self, x):
    return 1 / (1 + np.exp(-x))
```

Sources: [mlfromscratch/deep_learning/activation_functions.py:69-74]()

## Usage in Neural Networks

Activation functions are applied to layer outputs in neural networks through the `Activation` layer class. The following diagram shows how activation functions are integrated into the neural network architecture:

```mermaid
graph TD
    Input["Input Data"] --> Dense1["Dense Layer\n(Linear Transformation)"]
    Dense1 --> Activation1["Activation Layer\n(e.g., ReLU, LeakyReLU)"]
    Activation1 --> Dense2["Dense Layer\n(Linear Transformation)"]
    Dense2 --> Activation2["Activation Layer\n(e.g., Softmax, Sigmoid)"]
    Activation2 --> Output["Output"]
```

### Example Usage

Here's an example of how activation functions are used in a neural network model from the ML-From-Scratch library:

```python
mlp = NeuralNetwork(optimizer=Adam(), loss=CrossEntropy)
mlp.add(Dense(input_shape=(n_features,), n_units=64))
mlp.add(Activation('relu'))
mlp.add(Dense(n_units=64))
mlp.add(Activation('relu'))
mlp.add(Dense(n_units=2))   
mlp.add(Activation('softmax'))
```

In this example, ReLU activation is used for hidden layers, while Softmax is used for the output layer (for classification tasks).

Sources: [mlfromscratch/examples/demo.py:64-71]()

### Common Usage Patterns

Different activation functions are typically used in different parts of a neural network:

| Layer Type | Common Activation Functions | Rationale |
|------------|----------------------------|-----------|
| Hidden Layers | ReLU, LeakyReLU, ELU, SELU | Fast computation, helps address vanishing gradient |
| Output Layer (Binary Classification) | Sigmoid | Outputs in range (0,1) for probability interpretation |
| Output Layer (Multi-class Classification) | Softmax | Outputs sum to 1 for probability distribution |
| Output Layer (Regression) | Linear (no activation) | Unbounded output for prediction |
| GANs (Generator final layer) | Tanh | Outputs in range (-1,1) for normalized image data |

The following examples from the codebase demonstrate these patterns:

1. In Generative Adversarial Networks:
```python
# Generator final layer uses tanh for normalized image output
model.add(Dense(self.img_dim))
model.add(Activation('tanh'))

# Discriminator output layer uses softmax for binary classification
model.add(Dense(2))
model.add(Activation('softmax'))
```

Sources: [mlfromscratch/unsupervised_learning/generative_adversarial_network.py:59-60](), [mlfromscratch/unsupervised_learning/generative_adversarial_network.py:74-75]()

## Integration with Deep Learning Framework

The following diagram illustrates how activation functions integrate with the broader deep learning framework in ML-From-Scratch:

```mermaid
graph TD
    subgraph "Deep Learning Framework"
        NN["NeuralNetwork Class"] --> Layers["Layer Classes"]
        Layers --> DenseLayer["Dense"]
        Layers --> ConvLayer["Conv2D"]
        Layers --> ActivationLayer["Activation"]
        
        ActivationLayer --> ActivationFuncs["Activation Functions"]
        ActivationFuncs --> Sigmoid["Sigmoid"]
        ActivationFuncs --> ReLU["ReLU"]
        ActivationFuncs --> LeakyReLU["LeakyReLU"]
        ActivationFuncs --> TanH["TanH"]
        ActivationFuncs --> Softmax["Softmax"]
        ActivationFuncs --> ELU["ELU"]
        ActivationFuncs --> SELU["SELU"]
        ActivationFuncs --> SoftPlus["SoftPlus"]
        
        NN --> Optimizers["Optimizers"]
        NN --> LossFunctions["Loss Functions"]
    end
```

Sources: [mlfromscratch/deep_learning/activation_functions.py:1-76](), [mlfromscratch/examples/demo.py:9-15]()

## Computational Graph of Forward and Backward Passes

This diagram shows how activation functions participate in both forward and backward passes during neural network training:

```mermaid
flowchart LR
    subgraph "Forward Pass"
        direction LR
        X["Input X"] --> W["Weight Matrix W"]
        W --> Z["Z = WX + b"]
        Z --> Act["Activation Function (e.g., ReLU)"]
        Act --> A["Activation A = act(Z)"]
        A --> NextLayer["Next Layer or Loss"]
    end
    
    subgraph "Backward Pass"
        direction RL
        dL_dA["dL/dA from next layer"] --> dA_dZ["dA/dZ (activation gradient)"]
        dA_dZ --> dL_dZ["dL/dZ = dL/dA * dA/dZ"]
        dL_dZ --> dZ_dW["dZ/dW"]
        dL_dZ --> dZ_db["dZ/db"]
        dZ_dW --> dL_dW["dL/dW = dL/dZ * dZ/dW"]
        dZ_db --> dL_db["dL/db = dL/dZ * dZ/db"]
        dL_dZ --> dZ_dX["dZ/dX"]
        dZ_dX --> dL_dX["dL/dX (to previous layer)"]
    end
```

Sources: [mlfromscratch/deep_learning/activation_functions.py:6-74]()

## Best Practices and Considerations

When selecting activation functions for a neural network, consider the following:

1. **Vanishing/Exploding Gradients**: ReLU and its variants (LeakyReLU, ELU, SELU) help mitigate vanishing gradient problems in deep networks.

2. **Training Speed**: ReLU typically trains faster than sigmoid and tanh due to computational simplicity.

3. **Dead Neurons**: Pure ReLU may suffer from "dead neurons" if learning rates are too high. LeakyReLU and ELU can help prevent this.

4. **Self-Normalizing Networks**: SELU is specifically designed for self-normalizing properties in feed-forward networks.

5. **Output Layer Activation**: Choose based on task type:
   - Regression: Linear (no activation)
   - Binary classification: Sigmoid
   - Multi-class classification: Softmax

6. **Initialization Considerations**: Activation functions interact with weight initialization strategies. For example, He initialization works well with ReLU.

Sources: [mlfromscratch/deep_learning/activation_functions.py:1-76](), [mlfromscratch/examples/demo.py:64-71](), [mlfromscratch/unsupervised_learning/generative_adversarial_network.py:46-62]()

---

# Page: Loss Functions and Optimizers

# Loss Functions and Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlfromscratch/deep_learning/loss_functions.py](mlfromscratch/deep_learning/loss_functions.py)
- [mlfromscratch/deep_learning/neural_network.py](mlfromscratch/deep_learning/neural_network.py)
- [mlfromscratch/deep_learning/optimizers.py](mlfromscratch/deep_learning/optimizers.py)
- [mlfromscratch/examples/convolutional_neural_network.py](mlfromscratch/examples/convolutional_neural_network.py)
- [mlfromscratch/examples/multilayer_perceptron.py](mlfromscratch/examples/multilayer_perceptron.py)
- [mlfromscratch/examples/perceptron.py](mlfromscratch/examples/perceptron.py)
- [mlfromscratch/examples/recurrent_neural_network.py](mlfromscratch/examples/recurrent_neural_network.py)
- [setup.py](setup.py)

</details>



This page documents the loss functions and optimizers implemented in the ML-From-Scratch repository. Loss functions quantify the error between predicted and actual values, while optimizers adjust model parameters to minimize this error. Together, they form the core training mechanism for deep learning models. For information about the neural network architecture that uses these components, see [Deep Learning Framework](#6).

## Overview

Loss functions and optimizers work together in the training process of neural networks:

1. The loss function evaluates model performance by calculating the difference between predictions and targets
2. The optimizer uses the gradient of the loss function to update model parameters

```mermaid
flowchart LR
    subgraph "Training Process"
        direction LR
        A["Forward Pass"] --> B["Loss Calculation"]
        B --> C["Backward Pass (Gradients)"]
        C --> D["Parameter Updates"]
        D --> A
    end
    
    subgraph "Loss Functions"
        direction TB
        L1["Loss"]
        L2["SquareLoss"]
        L3["CrossEntropy"]
        L1 --> L2
        L1 --> L3
    end
    
    subgraph "Optimizers"
        direction TB
        O1["StochasticGradientDescent"]
        O2["Adam"]
        O3["RMSprop"]
        O4["Adagrad"]
        O5["Adadelta"]
        O6["NesterovAcceleratedGradient"]
    end
    
    B -.- L1
    D -.- O1
    D -.- O2
    D -.- O3
    D -.- O4
    D -.- O5
    D -.- O6
```

Sources: [mlfromscratch/deep_learning/neural_network.py:9-124](), [mlfromscratch/deep_learning/loss_functions.py:1-42](), [mlfromscratch/deep_learning/optimizers.py:1-134]()

## Loss Functions

Loss functions in ML-From-Scratch are defined in the `loss_functions.py` file and inherit from the base `Loss` class. Each loss function implements three key methods:

- `loss()`: Calculates the loss value
- `gradient()`: Computes the gradient of the loss with respect to predictions
- `acc()`: Measures prediction accuracy (optional)

```mermaid
classDiagram
    class Loss {
        +loss(y_true, y_pred)
        +gradient(y, y_pred)
        +acc(y, y_pred)
    }
    
    class SquareLoss {
        +loss(y, y_pred)
        +gradient(y, y_pred)
    }
    
    class CrossEntropy {
        +loss(y, p)
        +gradient(y, p)
        +acc(y, p)
    }
    
    Loss <|-- SquareLoss
    Loss <|-- CrossEntropy
```

Sources: [mlfromscratch/deep_learning/loss_functions.py:6-42]()

### SquareLoss

The `SquareLoss` class implements Mean Squared Error (MSE), commonly used for regression problems.

**Mathematical Formulation:**
- **Loss**: L = 0.5 * (y - y_pred)²
- **Gradient**: ∂L/∂y_pred = -(y - y_pred)

**Implementation:**
```python
def loss(self, y, y_pred):
    return 0.5 * np.power((y - y_pred), 2)

def gradient(self, y, y_pred):
    return -(y - y_pred)
```

Sources: [mlfromscratch/deep_learning/loss_functions.py:16-23]()

### CrossEntropy

The `CrossEntropy` class implements binary cross-entropy loss, commonly used for classification problems.

**Mathematical Formulation:**
- **Loss**: L = -y * log(p) - (1-y) * log(1-p)
- **Gradient**: ∂L/∂p = -(y/p) + (1-y)/(1-p)

**Implementation:**
```python
def loss(self, y, p):
    # Avoid division by zero
    p = np.clip(p, 1e-15, 1 - 1e-15)
    return - y * np.log(p) - (1 - y) * np.log(1 - p)

def gradient(self, y, p):
    # Avoid division by zero
    p = np.clip(p, 1e-15, 1 - 1e-15)
    return - (y / p) + (1 - y) / (1 - p)
```

Sources: [mlfromscratch/deep_learning/loss_functions.py:25-39]()

## Optimizers

Optimizers adjust model parameters based on the computed gradients to minimize the loss function. Each optimizer implements an `update` method that determines how to modify the weights.

```mermaid
flowchart TB
    subgraph "Optimizers in ML-From-Scratch"
        direction TB
        SGD["StochasticGradientDescent
              - learning_rate
              - momentum"]
        NAG["NesterovAcceleratedGradient
             - learning_rate
             - momentum"]
        Adagrad["Adagrad
                 - learning_rate"]
        Adadelta["Adadelta
                  - rho
                  - eps"]
        RMSprop["RMSprop
                 - learning_rate
                 - rho"]
        Adam["Adam
              - learning_rate
              - b1 (beta1)
              - b2 (beta2)"]
    end
```

Sources: [mlfromscratch/deep_learning/optimizers.py:1-134]()

### StochasticGradientDescent (SGD)

The simplest optimization algorithm that updates parameters in the direction of the negative gradient.

**Parameters:**
- `learning_rate`: Step size for parameter updates (default: 0.01)
- `momentum`: Influence of previous updates (default: 0)

**Update Rule:**
```
w_updt = momentum * w_updt + (1 - momentum) * grad_wrt_w
w = w - learning_rate * w_updt
```

Sources: [mlfromscratch/deep_learning/optimizers.py:9-22]()

### NesterovAcceleratedGradient (NAG)

An improvement over standard momentum that calculates the gradient at an approximated future position.

**Parameters:**
- `learning_rate`: Step size for parameter updates (default: 0.001)
- `momentum`: Influence of previous updates (default: 0.4)

**Update Rule:**
```
approx_future_grad = grad_func(w - momentum * w_updt)
w_updt = momentum * w_updt + learning_rate * approx_future_grad
w = w - w_updt
```

Sources: [mlfromscratch/deep_learning/optimizers.py:24-39]()

### Adagrad

An adaptive learning rate method that gives different update rates to different parameters based on their historical gradients.

**Parameters:**
- `learning_rate`: Initial step size (default: 0.01)

**Update Rule:**
```
G += grad_wrt_w^2
w = w - learning_rate * grad_wrt_w / sqrt(G + eps)
```

Where `G` stores the sum of squares of gradients, and `eps` (1e-8) prevents division by zero.

Sources: [mlfromscratch/deep_learning/optimizers.py:41-54]()

### Adadelta

An extension of Adagrad that addresses its aggressively decreasing learning rates.

**Parameters:**
- `rho`: Decay rate for running averages (default: 0.95)
- `eps`: Small constant to avoid division by zero (default: 1e-6)

**Update Rule:**
```
E_grad = rho * E_grad + (1 - rho) * grad_wrt_w^2
RMS_delta_w = sqrt(E_w_updt + eps)
RMS_grad = sqrt(E_grad + eps)
adaptive_lr = RMS_delta_w / RMS_grad
w_updt = adaptive_lr * grad_wrt_w
E_w_updt = rho * E_w_updt + (1 - rho) * w_updt^2
w = w - w_updt
```

Sources: [mlfromscratch/deep_learning/optimizers.py:56-86]()

### RMSprop

An optimizer that adapts the learning rate for each parameter using a moving average of squared gradients.

**Parameters:**
- `learning_rate`: Step size for parameter updates (default: 0.01)
- `rho`: Decay rate for running average (default: 0.9)

**Update Rule:**
```
Eg = rho * Eg + (1 - rho) * grad_wrt_w^2
w = w - learning_rate * grad_wrt_w / sqrt(Eg + eps)
```

Sources: [mlfromscratch/deep_learning/optimizers.py:88-104]()

### Adam

A popular optimizer that combines ideas from RMSprop and momentum methods.

**Parameters:**
- `learning_rate`: Step size for parameter updates (default: 0.001)
- `b1`: Decay rate for first moment estimate (default: 0.9)
- `b2`: Decay rate for second moment estimate (default: 0.999)

**Update Rule:**
```
m = b1 * m + (1 - b1) * grad_wrt_w         # First moment
v = b2 * v + (1 - b2) * grad_wrt_w^2       # Second moment
m_hat = m / (1 - b1)                       # Bias correction
v_hat = v / (1 - b2)                       # Bias correction
w_updt = learning_rate * m_hat / (sqrt(v_hat) + eps)
w = w - w_updt
```

Sources: [mlfromscratch/deep_learning/optimizers.py:106-130]()

## Integration with Neural Networks

Loss functions and optimizers are integrated into the neural network training process through the `NeuralNetwork` class.

```mermaid
sequenceDiagram
    participant User
    participant NeuralNetwork
    participant Optimizer
    participant Loss
    
    User->>NeuralNetwork: create(optimizer, loss)
    User->>NeuralNetwork: fit(X, y, n_epochs, batch_size)
    
    loop For each epoch
        loop For each batch
            NeuralNetwork->>NeuralNetwork: _forward_pass(X_batch)
            NeuralNetwork->>Loss: loss(y_batch, y_pred)
            NeuralNetwork->>Loss: gradient(y_batch, y_pred)
            NeuralNetwork->>NeuralNetwork: _backward_pass(loss_grad)
            
            loop For each layer in reverse
                NeuralNetwork->>Optimizer: update(layer.weights, grad_wrt_w)
            end
        end
    end
    
    User->>NeuralNetwork: predict(X_test)
```

Sources: [mlfromscratch/deep_learning/neural_network.py:22-123]()

### Initialization

When creating a neural network, the optimizer and loss function are specified in the constructor:

```python
clf = NeuralNetwork(
    optimizer=optimizer,  # Instance of an optimizer (e.g., Adam())
    loss=CrossEntropy,    # Loss class, not instance
    validation_data=(X_test, y_test)  # Optional validation data
)
```

Sources: [mlfromscratch/examples/convolutional_neural_network.py:42-44](), [mlfromscratch/examples/multilayer_perceptron.py:37-39]()

### Training Loop

During training (`fit` method), the network:

1. Performs a forward pass to get predictions
2. Calculates the loss and its gradient
3. Propagates the gradient backward through the network
4. Updates model parameters using the optimizer

```python
# Inside train_on_batch method
y_pred = self._forward_pass(X)
loss = np.mean(self.loss_function.loss(y, y_pred))
loss_grad = self.loss_function.gradient(y, y_pred)
self._backward_pass(loss_grad=loss_grad)
```

Sources: [mlfromscratch/deep_learning/neural_network.py:61-71](), [mlfromscratch/deep_learning/neural_network.py:73-88]()

### Parameter Updates

During backpropagation, each layer's parameters are updated using the optimizer's `update` method:

```python
# Inside each layer's backward_pass method (not shown in provided code)
self.W = self.optimizer.update(self.W, grad_wrt_w)
```

The actual parameter update occurs in the `update` method of the selected optimizer.

## Choosing Loss Functions and Optimizers

Different problems require different combinations of loss functions and optimizers:

| Task Type | Loss Function | Common Optimizers |
|-----------|---------------|-------------------|
| Regression | SquareLoss | Adam, RMSprop, SGD |
| Binary Classification | CrossEntropy | Adam, RMSprop |
| Multi-class Classification | CrossEntropy | Adam, RMSprop |

### Example Usage

#### Convolutional Neural Network Example

```python
# Initialize optimizer
optimizer = Adam()

# Create neural network with CrossEntropy loss
clf = NeuralNetwork(
    optimizer=optimizer,
    loss=CrossEntropy,
    validation_data=(X_test, y_test)
)

# Add layers and train the network
# ...
```

Sources: [mlfromscratch/examples/convolutional_neural_network.py:27-44]()

#### Multilayer Perceptron Example

```python
# Initialize optimizer
optimizer = Adam()

# Create neural network with CrossEntropy loss
clf = NeuralNetwork(
    optimizer=optimizer,
    loss=CrossEntropy,
    validation_data=(X_test, y_test)
)

# Add layers and train the network
# ...
```

Sources: [mlfromscratch/examples/multilayer_perceptron.py:19-39]()

## Conclusion

The ML-From-Scratch implementation of loss functions and optimizers provides a clear, educational view of these essential components in deep learning. By implementing these algorithms from scratch, the library offers valuable insights into the underlying mathematics and computational processes that drive neural network training.

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlfromscratch/utils/data_manipulation.py](mlfromscratch/utils/data_manipulation.py)
- [mlfromscratch/utils/data_operation.py](mlfromscratch/utils/data_operation.py)

</details>



## Purpose and Scope

The Utilities module in ML-From-Scratch provides essential helper functions that support the implementation of machine learning algorithms throughout the library. These functions handle common tasks such as data preprocessing, mathematical operations, and performance evaluation that are used across various ML algorithms.

The utilities are organized into two main categories:
1. **Data Manipulation** - Functions for transforming, splitting, and batching datasets
2. **Data Operations** - Statistical measures, distance calculations, and evaluation metrics

For deep learning-specific utilities like activation functions and loss functions, see [Deep Learning Framework](#6).

## Overview of Utility Organization

```mermaid
graph TD
    U["Utilities"] --> DM["Data Manipulation"]
    U --> DO["Data Operations"]
    
    DM --> DT["Data Transformation"]
    DM --> DS["Data Splitting"]
    DM --> BP["Batch Processing"]
    
    DO --> SM["Statistical Measures"]
    DO --> DMS["Distance Metrics"]
    DO --> EM["Evaluation Metrics"]
```

Sources: [mlfromscratch/utils/data_manipulation.py](), [mlfromscratch/utils/data_operation.py]()

## Data Manipulation

The data manipulation utilities provide functions for preparing and transforming datasets for machine learning algorithms. These functions are contained in the `data_manipulation.py` file.

### Data Transformation Functions

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `polynomial_features` | Generates polynomial features from input data | `X`: input data, `degree`: polynomial degree |
| `normalize` | Normalizes dataset using L2 norm | `X`: input data, `axis`: axis along which to normalize |
| `standardize` | Standardizes dataset to zero mean and unit variance | `X`: input data |
| `to_categorical` | Converts nominal labels to one-hot encoded format | `x`: input labels, `n_col`: number of categories |
| `to_nominal` | Converts one-hot encoded data back to nominal values | `x`: one-hot encoded data |
| `make_diagonal` | Creates a diagonal matrix from a vector | `x`: input vector |

Sources: [mlfromscratch/utils/data_manipulation.py:43-167]()

### Data Splitting Functions

```mermaid
flowchart TD
    D["Dataset"] --> |"shuffle_data()"| SD["Shuffled Dataset"]
    SD --> |"train_test_split()"| TR["Training Data"]
    SD --> |"train_test_split()"| TE["Test Data"]
    SD --> |"k_fold_cross_validation_sets()"| KF["K-Fold CV Sets"]
    D --> |"divide_on_feature()"| F1["Feature Split 1"]
    D --> |"divide_on_feature()"| F2["Feature Split 2"]
```

These functions allow for various ways to split datasets for training and evaluation:

- `train_test_split`: Divides data into training and test sets with a specified ratio
- `k_fold_cross_validation_sets`: Creates k sets of training/test data for cross-validation
- `divide_on_feature`: Splits dataset based on threshold value for a specific feature

Sources: [mlfromscratch/utils/data_manipulation.py:28-145]()

### Batch Processing Functions

These functions help with creating batches for training or generating subsets of data:

- `batch_iterator`: Generates batches of data with specified batch size
- `shuffle_data`: Randomly shuffles data samples (with optional seed for reproducibility)
- `get_random_subsets`: Creates random subsets of data (with or without replacement)

Sources: [mlfromscratch/utils/data_manipulation.py:8-82]()

## Data Operations

The data operations utilities provide common mathematical and statistical functions used in machine learning algorithms. These functions are contained in the `data_operation.py` file.

### Statistical Measures

```mermaid
graph LR
    D["Dataset X"] --> V["calculate_variance()"]
    D --> S["calculate_std_dev()"]
    D --> C["calculate_covariance_matrix()"]
    D --> R["calculate_correlation_matrix()"]
    
    L["Labels y"] --> E["calculate_entropy()"]
```

These functions calculate various statistical properties of datasets:

- `calculate_entropy`: Computes entropy of label array (used in decision trees)
- `calculate_variance`: Computes variance of features in dataset
- `calculate_std_dev`: Computes standard deviation of features
- `calculate_covariance_matrix`: Computes covariance matrix for a dataset
- `calculate_correlation_matrix`: Computes correlation matrix for a dataset

Sources: [mlfromscratch/utils/data_operation.py:7-75]()

### Distance Metrics and Evaluation

| Function | Purpose | Use Case |
|----------|---------|----------|
| `euclidean_distance` | Calculates L2 distance between vectors | Used in KNN, K-Means |
| `mean_squared_error` | Calculates MSE between true and predicted values | Regression evaluation |
| `accuracy_score` | Computes classification accuracy | Classification evaluation |

Sources: [mlfromscratch/utils/data_operation.py:19-52]()

## Integration with ML Algorithms

The utility functions serve as building blocks for implementing the various machine learning algorithms in the repository. Here's how they connect to the different ML paradigms:

```mermaid
flowchart LR
    U["Utilities"] --> S["Supervised Learning"]
    U --> US["Unsupervised Learning"]
    U --> D["Deep Learning"]
    
    subgraph "Data Processing"
        SM["Data Splitting"] --> TTS["train_test_split()"]
        DT["Data Transformation"] --> STD["standardize()"]
        DT --> NORM["normalize()"]
        DT --> POLY["polynomial_features()"]
    end
    
    subgraph "Algorithm Operations"
        DIST["Distance Calculations"] --> EUCLID["euclidean_distance()"]
        STAT["Statistical Operations"] --> COV["calculate_covariance_matrix()"]
        STAT --> ENT["calculate_entropy()"]
        EVAL["Evaluation Metrics"] --> MSE["mean_squared_error()"]
        EVAL --> ACC["accuracy_score()"]
    end
    
    SM --> S
    DT --> S
    DT --> US
    DIST --> S
    DIST --> US
    STAT --> S
    STAT --> US
    EVAL --> S
```

Sources: [mlfromscratch/utils/data_manipulation.py](), [mlfromscratch/utils/data_operation.py]()

## Typical Data Flow Using Utilities

The following diagram shows a typical data processing pipeline using utility functions:

```mermaid
flowchart LR
    RD["Raw Data"] --> |"shuffle_data()"| SD["Shuffled Data"]
    SD --> |"train_test_split()"| TD["Training Data"]
    SD --> |"train_test_split()"| VD["Test Data"]
    
    TD --> |"standardize() or normalize()"| NTD["Normalized Training Data"]
    VD --> |"standardize() or normalize()"| NVD["Normalized Test Data"]
    
    NTD --> |"polynomial_features()"| FE["Feature Engineered Data"]
    FE --> |"batch_iterator()"| B["Batched Data"]
    
    B --> MT["Model Training"]
    NVD --> ME["Model Evaluation"]
    
    MT --> |"predict()"| P["Predictions"]
    P --> |"accuracy_score() or mean_squared_error()"| M["Performance Metrics"]
```

Sources: [mlfromscratch/utils/data_manipulation.py](), [mlfromscratch/utils/data_operation.py]()

## Use Cases in ML Algorithms

Different ML algorithms rely on specific utility functions:

| Algorithm Type | Key Utility Functions |
|----------------|----------------------|
| Decision Trees | `calculate_entropy`, `divide_on_feature` |
| K-Nearest Neighbors | `euclidean_distance` |
| Linear/Logistic Regression | `mean_squared_error`, `polynomial_features` |
| Clustering (K-Means) | `euclidean_distance` |
| Principal Component Analysis | `calculate_covariance_matrix` |
| Neural Networks | `batch_iterator`, `to_categorical` |
| Ensemble Methods | `get_random_subsets` |

Sources: [mlfromscratch/utils/data_manipulation.py](), [mlfromscratch/utils/data_operation.py]()

## Implementation Details

### Data Manipulation 

The data manipulation utilities implement common preprocessing tasks:

- `shuffle_data` ([mlfromscratch/utils/data_manipulation.py:8-14]()) uses NumPy's random functionality to shuffle datasets while maintaining correspondence between features and labels.

- `polynomial_features` ([mlfromscratch/utils/data_manipulation.py:43-58]()) generates polynomial features up to a specified degree using combinations with replacement, which is essential for algorithms like Polynomial Regression.

- `standardize` ([mlfromscratch/utils/data_manipulation.py:92-101]()) transforms features to have zero mean and unit variance, handling cases where standard deviation is zero to prevent division by zero errors.

### Data Operations

The data operations utilities implement statistical calculations:

- `calculate_entropy` ([mlfromscratch/utils/data_operation.py:7-16]()) calculates information entropy using the formula `-Σ(p * log2(p))`, which is a core component of decision tree algorithms.

- `calculate_covariance_matrix` ([mlfromscratch/utils/data_operation.py:55-62]()) computes the covariance matrix between features, essential for algorithms like PCA and Gaussian Mixture Models.

- `euclidean_distance` ([mlfromscratch/utils/data_operation.py:40-46]()) implements the L2 distance between vectors, which is fundamental for distance-based algorithms like K-Means and KNN.

Sources: [mlfromscratch/utils/data_manipulation.py](), [mlfromscratch/utils/data_operation.py]()

## Summary

The Utilities module provides a foundation of helper functions that support the implementation of machine learning algorithms throughout the ML-From-Scratch library. By centralizing common data manipulation and mathematical operations, these utilities ensure consistent behavior across different algorithms and reduce code duplication.

The functions can be broadly categorized into:
1. Data manipulation utilities for transforming and preparing datasets
2. Data operation utilities for performing mathematical calculations and evaluations

These utilities serve as the building blocks for implementing the various algorithms in the repository, from basic supervised learning methods to more complex neural networks and deep learning approaches.

---

# Page: Example Usage

# Example Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlfromscratch/deep_learning/optimizers.py](mlfromscratch/deep_learning/optimizers.py)
- [mlfromscratch/examples/convolutional_neural_network.py](mlfromscratch/examples/convolutional_neural_network.py)
- [mlfromscratch/examples/decision_tree_regressor.py](mlfromscratch/examples/decision_tree_regressor.py)
- [mlfromscratch/examples/gradient_boosting_regressor.py](mlfromscratch/examples/gradient_boosting_regressor.py)
- [mlfromscratch/examples/lasso_regression.py](mlfromscratch/examples/lasso_regression.py)
- [mlfromscratch/examples/multilayer_perceptron.py](mlfromscratch/examples/multilayer_perceptron.py)
- [mlfromscratch/examples/naive_bayes.py](mlfromscratch/examples/naive_bayes.py)
- [mlfromscratch/examples/neuroevolution.py](mlfromscratch/examples/neuroevolution.py)
- [mlfromscratch/examples/recurrent_neural_network.py](mlfromscratch/examples/recurrent_neural_network.py)
- [mlfromscratch/supervised_learning/k_nearest_neighbors.py](mlfromscratch/supervised_learning/k_nearest_neighbors.py)
- [mlfromscratch/supervised_learning/neuroevolution.py](mlfromscratch/supervised_learning/neuroevolution.py)

</details>



This page provides a comprehensive guide on using the example scripts included in the ML-From-Scratch repository. These examples demonstrate practical applications of the machine learning algorithms implemented in the library, serving as both educational resources and usage templates for your own projects.

For information on the general repository structure, see [Overview](#1). For details about installing the library, see [Installation and Requirements](#9).

## Example Script Structure

All example scripts in the ML-From-Scratch repository follow a consistent pattern that makes them easy to understand and adapt.

```mermaid
flowchart TD
    A["Data Acquisition"] --> B["Data Preprocessing"]
    B --> C["Train/Test Split"]
    C --> D["Model Initialization"]
    D --> E["Model Training"]
    E --> F["Model Evaluation"]
    F --> G["Result Visualization"]
```

Sources: [mlfromscratch/examples/multilayer_perceptron.py:16-76](), [mlfromscratch/examples/convolutional_neural_network.py:21-84](), [mlfromscratch/examples/naive_bayes.py:7-23]()

Each example script is structured as a standalone Python file that can be executed directly. The scripts typically:

1. Import necessary modules from the ML-From-Scratch library
2. Load or generate a dataset
3. Preprocess the data and split it into training and test sets
4. Initialize and configure a model
5. Train the model on the training data
6. Evaluate the model on the test data
7. Visualize the results

## Data Preparation

The examples demonstrate various approaches to acquiring and preparing data for machine learning tasks.

### Data Sources

Examples typically use one of the following data sources:

| Data Source | Description | Examples |
|-------------|-------------|----------|
| Scikit-learn datasets | Built-in datasets from scikit-learn | Digits, classification datasets |
| CSV files | External CSV data loaded with pandas | Temperature data |
| Generated data | Synthetic data created programmatically | Number sequences, multiplication series |

### Data Preprocessing

Common preprocessing steps demonstrated in the examples include:

```mermaid
flowchart LR
    A["Raw Data"] --> B["Normalization\nStandardization"]
    B --> C["Reshaping\nDimensionality Changes"]
    C --> D["Train/Test Split"]
    C --> E["One-hot Encoding"]
    E --> D
```

Sources: [mlfromscratch/examples/multilayer_perceptron.py:25-35](), [mlfromscratch/examples/convolutional_neural_network.py:28-40](), [mlfromscratch/examples/neuroevolution.py:16-46]()

## Model Initialization

Examples show how to initialize models with appropriate hyperparameters and configurations.

### Traditional ML Models

Traditional machine learning models are typically initialized with specific hyperparameters:

```python
# Example initialization patterns
model = KNN(k=5)
model = NaiveBayes()
model = GradientBoostingRegressor()
model = RegressionTree()
model = LassoRegression(degree=15, reg_factor=0.05, learning_rate=0.001, n_iterations=4000)
```

Sources: [mlfromscratch/supervised_learning/k_nearest_neighbors.py:14-15](), [mlfromscratch/examples/naive_bayes.py:14](), [mlfromscratch/examples/gradient_boosting_regressor.py:29](), [mlfromscratch/examples/decision_tree_regressor.py:25](), [mlfromscratch/examples/lasso_regression.py:26-29]()

### Neural Network Models

Neural network models require more complex initialization and architecture definition:

```mermaid
flowchart TD
    A["Initialize NeuralNetwork with Optimizer and Loss"] --> B["Add Layers"]
    B --> C["Add Activation Functions"]
    C --> D["Add Additional Layers"]
    D --> E["Optional: Add Regularization\n(Dropout, BatchNorm)"]
    E --> F["Add Output Layer"]
    F --> G["Add Output Activation"]
```

Sources: [mlfromscratch/examples/multilayer_perceptron.py:37-53](), [mlfromscratch/examples/convolutional_neural_network.py:42-60](), [mlfromscratch/examples/recurrent_neural_network.py:47-50]()

## Training Process

The examples demonstrate various training approaches depending on the model type.

### Traditional Models

Most traditional ML models use a simple `fit` method:

```python
model.fit(X_train, y_train)
```

Sources: [mlfromscratch/examples/naive_bayes.py:15](), [mlfromscratch/examples/gradient_boosting_regressor.py:30](), [mlfromscratch/examples/decision_tree_regressor.py:26]()

### Neural Networks

Neural network training is more complex, often including:
- Batch training
- Epoch configuration
- Training and validation error tracking

```python
train_err, val_err = model.fit(X_train, y_train, n_epochs=50, batch_size=256)
```

Sources: [mlfromscratch/examples/multilayer_perceptron.py:58](), [mlfromscratch/examples/convolutional_neural_network.py:65](), [mlfromscratch/examples/recurrent_neural_network.py:61]()

### Evolutionary Methods

Evolutionary algorithms use a different training paradigm:

```python
model = model.evolve(X_train, y_train, n_generations=n_generations)
```

Sources: [mlfromscratch/examples/neuroevolution.py:52](), [mlfromscratch/supervised_learning/neuroevolution.py:85-124]()

## Model Evaluation and Visualization

The examples show standard ways to evaluate model performance and visualize results.

### Performance Metrics

Common evaluation metrics demonstrated in the examples:

| Algorithm Type | Metrics |
|----------------|---------|
| Classification | Accuracy, Cross-Entropy Loss |
| Regression | Mean Squared Error (MSE) |
| Neural Networks | Training and Validation Loss/Error |

### Visualization Techniques

```mermaid
flowchart TD
    A["Model Predictions"] --> B["Performance Metrics"]
    A --> C["Visualization Methods"]
    C --> D["Error Plots"]
    C --> E["2D Projection\nusing PCA"]
    C --> F["Prediction vs\nActual Plots"]
```

Sources: [mlfromscratch/examples/multilayer_perceptron.py:60-75](), [mlfromscratch/examples/decision_tree_regressor.py:38-48](), [mlfromscratch/examples/lasso_regression.py:32-59]()

## Example Categories

The repository provides examples for various machine learning paradigms.

### Supervised Learning Examples

#### Classification Examples

- Naive Bayes: [mlfromscratch/examples/naive_bayes.py]()
- K-Nearest Neighbors: Uses KNN implementation to classify data
- Decision Trees: Classification using decision trees

#### Regression Examples

- Linear Regression: Basic linear regression on various datasets
- Lasso Regression: [mlfromscratch/examples/lasso_regression.py]()
- Decision Tree Regressor: [mlfromscratch/examples/decision_tree_regressor.py]()
- Gradient Boosting Regressor: [mlfromscratch/examples/gradient_boosting_regressor.py]()

### Deep Learning Examples

- Multilayer Perceptron: [mlfromscratch/examples/multilayer_perceptron.py]()
- Convolutional Neural Network: [mlfromscratch/examples/convolutional_neural_network.py]()
- Recurrent Neural Network: [mlfromscratch/examples/recurrent_neural_network.py]()
- Neuroevolution: [mlfromscratch/examples/neuroevolution.py]()

## Detailed Example Walkthrough: Multilayer Perceptron

Let's walk through a specific example to illustrate the typical workflow.

```mermaid
sequenceDiagram
    participant Data as "Data Handling"
    participant Model as "Model Definition"
    participant Train as "Training"
    participant Eval as "Evaluation"
    
    Data->>Data: Load digits dataset
    Data->>Data: Normalize data
    Data->>Data: Convert to one-hot encoding
    Data->>Data: Split into train/test
    Model->>Model: Initialize NeuralNetwork with Adam optimizer
    Model->>Model: Add Dense layer (input)
    Model->>Model: Add Activation (LeakyReLU)
    Model->>Model: Add multiple hidden layers with dropout
    Model->>Model: Add output layer and softmax
    Model->>Train: Print model summary
    Train->>Train: Fit model for 50 epochs
    Train->>Eval: Plot training and validation error
    Eval->>Eval: Test model accuracy
    Eval->>Eval: Visualize results in 2D
```

Sources: [mlfromscratch/examples/multilayer_perceptron.py:17-76]()

### Step-by-Step Explanation

1. **Data Preparation**
   ```python
   data = datasets.load_digits()
   X = data.data
   y = data.target
   y = to_categorical(y.astype("int"))
   X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.4, seed=1)
   ```

2. **Model Definition**
   ```python
   clf = NeuralNetwork(optimizer=optimizer, loss=CrossEntropy, validation_data=(X_test, y_test))
   clf.add(Dense(n_hidden, input_shape=(n_features,)))
   clf.add(Activation('leaky_relu'))
   # Add more layers...
   clf.add(Dense(10))
   clf.add(Activation('softmax'))
   ```

3. **Training**
   ```python
   train_err, val_err = clf.fit(X_train, y_train, n_epochs=50, batch_size=256)
   ```

4. **Evaluation and Visualization**
   ```python
   _, accuracy = clf.test_on_batch(X_test, y_test)
   y_pred = np.argmax(clf.predict(X_test), axis=1)
   Plot().plot_in_2d(X_test, y_pred, title="Multilayer Perceptron", accuracy=accuracy, legend_labels=range(10))
   ```

## Neural Network Examples

The neural network examples showcase the deep learning framework capabilities in the repository.

### Common Neural Network Components

```mermaid
flowchart TD
    A["NeuralNetwork Class"] --> B["Optimizer"]
    A --> C["Loss Function"]
    A --> D["Layers"]
    B --> B1["SGD"]
    B --> B2["Adam"]
    B --> B3["RMSprop"]
    B --> B4["Adagrad"]
    B --> B5["Adadelta"]
    C --> C1["CrossEntropy"]
    C --> C2["MSE"]
    D --> D1["Dense"]
    D --> D2["Conv2D"] 
    D --> D3["RNN"]
    D --> D4["Dropout"]
    D --> D5["BatchNormalization"]
    D --> D6["Activation"]
```

Sources: [mlfromscratch/deep_learning/optimizers.py:8-130](), [mlfromscratch/examples/convolutional_neural_network.py:9-17](), [mlfromscratch/examples/multilayer_perceptron.py:8-14]()

### Example: Convolutional Neural Network

The CNN example demonstrates how to construct more complex neural network architectures:

1. **Import necessary modules**
2. **Prepare digit data**
   ```python
   data = datasets.load_digits()
   X = data.data
   y = data.target
   y = to_categorical(y.astype("int"))
   X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.4, seed=1)
   X_train = X_train.reshape((-1,1,8,8))
   X_test = X_test.reshape((-1,1,8,8))
   ```

3. **Define model architecture**
   ```python
   clf = NeuralNetwork(optimizer=optimizer, loss=CrossEntropy, validation_data=(X_test, y_test))
   clf.add(Conv2D(n_filters=16, filter_shape=(3,3), stride=1, input_shape=(1,8,8), padding='same'))
   clf.add(Activation('relu'))
   # Add more layers...
   clf.add(Dense(10))
   clf.add(Activation('softmax'))
   ```

4. **Training and evaluation**
   Similar to other examples with error plotting and accuracy assessment

Sources: [mlfromscratch/examples/convolutional_neural_network.py:21-84]()

## Example: Neuroevolution

The neuroevolution example demonstrates evolutionary optimization of neural networks:

```mermaid
flowchart TD
    A["Initialize Population"] --> B["Evaluate Fitness"]
    B --> C["Selection"]
    C --> D["Crossover"]
    D --> E["Mutation"]
    E --> B
    E --> F["Final Model Selection"]
```

Sources: [mlfromscratch/examples/neuroevolution.py:14-62](), [mlfromscratch/supervised_learning/neuroevolution.py:5-126]()

### Implementation Details

1. **Model Builder Function**
   ```python
   def model_builder(n_inputs, n_outputs):    
       model = NeuralNetwork(optimizer=Adam(), loss=CrossEntropy)
       model.add(Dense(16, input_shape=(n_inputs,)))
       model.add(Activation('relu'))
       model.add(Dense(n_outputs))
       model.add(Activation('softmax'))
       return model
   ```

2. **Evolution Process**
   ```python
   model = Neuroevolution(population_size=population_size, 
                           mutation_rate=mutation_rate, 
                           model_builder=model_builder)
   model = model.evolve(X_train, y_train, n_generations=n_generations)
   ```

3. **Evaluation**
   ```python
   loss, accuracy = model.test_on_batch(X_test, y_test)
   ```

Sources: [mlfromscratch/examples/neuroevolution.py:24-58]()

## Running the Examples

To run any example script from the repository, navigate to the repository root directory and execute:

```bash
python -m mlfromscratch.examples.example_name
```

For instance, to run the multilayer perceptron example:

```bash
python -m mlfromscratch.examples.multilayer_perceptron
```

This will execute the entire script, printing progress information and displaying visualizations of the results.

---

# Page: Installation and Requirements

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page documents the installation process and requirements for the ML-From-Scratch library. It provides detailed instructions for setting up the environment needed to run the machine learning algorithm implementations. For information about the codebase structure and implemented algorithms, see [Overview](#1).

## System Requirements

ML-From-Scratch is implemented in Python with minimal system requirements, focusing on educational clarity rather than computational performance.

| Requirement | Details |
|-------------|---------|
| Python | Python 3.6 or higher |
| Package Manager | pip (Python package installer) |
| Version Control | Git (for cloning the repository) |

## Dependencies

The library relies on several Python packages listed in the requirements.txt file.

| Dependency | Purpose |
|------------|---------|
| numpy | Core numerical computations and array operations |
| matplotlib | Data visualization and plotting |
| sklearn | Dataset loading and utility functions |
| pandas | Data manipulation and analysis |
| cvxopt | Convex optimization (primarily for SVM implementation) |
| scipy | Scientific computing and optimization algorithms |
| progressbar33 | Progress bar visualization during training |
| terminaltables | Terminal-based table formatting for model summaries |
| gym | OpenAI Gym for reinforcement learning environments |

Additionally, the setup file specifies minimum versions for some core dependencies:
- numpy >= 1.10
- scipy >= 0.17

Sources: [requirements.txt:1-10](), [setup.py:27]()

## Installation Process

### Installation Workflow

```mermaid
flowchart TD
    A["Start Installation"] --> B{"Choose Installation Method"}
    B -->|"From GitHub Repository"| C["git clone repository"]
    B -->|"Using setup.py"| D["python setup.py install"]
    C --> E["cd ML-From-Scratch"]
    E --> D
    D --> F["Dependencies Auto-Installed"]
    F --> G["Verify Installation"]
    G --> H["Run Example Script"]
    H -->|"Success"| I["Installation Complete"]
    H -->|"Error"| J["Troubleshooting"]
```

Sources: [README.md:31-34](), [setup.py:16-29]()

### Method 1: Direct Installation from GitHub

The recommended installation method as specified in the README.md file:

```bash
git clone https://github.com/eriklindernoren/ML-From-Scratch
cd ML-From-Scratch
python setup.py install
```

This approach ensures you have the complete codebase including all example files and documentation.

Sources: [README.md:31-34]()

### Method 2: Installation Using setup.py

The repository includes a standard `setup.py` file that handles dependency management and package installation. The package is named `mlfromscratch` with version `0.0.4`.

```python
python setup.py install
```

This command reads the dependencies from `requirements.txt` and installs them automatically.

Sources: [setup.py:5](), [setup.py:10-14](), [setup.py:16-29]()

## Dependency Management

The repository uses a standard requirements.txt file for dependency management. Dependencies are automatically installed during the setup process, but can also be installed manually:

```bash
pip install -r requirements.txt
```

Sources: [requirements.txt:1-10](), [setup.py:10-14]()

## Package Architecture and Dependencies

```mermaid
flowchart TD
    subgraph "ML-From-Scratch Package"
        ML["mlfromscratch (v0.0.4)"]
        ML --> SL["supervised_learning"]
        ML --> UL["unsupervised_learning"]
        ML --> RL["reinforcement_learning"]
        ML --> DL["deep_learning"]
        ML --> EX["examples"]
    end
    
    subgraph "Dependencies Relationships"
        numpy["numpy >= 1.10"] --> |"Core numerics"| ML
        scipy["scipy >= 0.17"] --> |"Scientific computing"| ML
        matplotlib --> |"Visualization"| EX
        sklearn --> |"Utility functions"| ML
        pandas --> |"Data handling"| ML
        cvxopt --> |"Used by"| SVM["support_vector_machine.py"]
        gym --> |"Used by"| DQN["deep_q_network.py"]
        progressbar33 --> |"Training progress"| ML
        terminaltables --> |"Model summaries"| ML
    end
    
    SVM --> SL
    DQN --> RL
```

Sources: [setup.py:5-29](), [requirements.txt:1-10]()

## Verifying Installation

To verify that your installation was successful, you can run one of the example scripts:

```bash
python mlfromscratch/examples/polynomial_regression.py
```

A successful installation will execute the script and generate a polynomial regression visualization fitting temperature data.

Sources: [README.md:36-38]()

## Algorithm-Specific Dependencies

Different algorithms in ML-From-Scratch utilize different dependencies:

| Algorithm/Feature | Key Dependency | File Path |
|-------------------|----------------|-----------|
| Support Vector Machine | cvxopt | mlfromscratch/supervised_learning/support_vector_machine.py |
| Deep Q-Network | gym | mlfromscratch/reinforcement_learning/deep_q_network.py |
| Visualizations | matplotlib | Various example files |
| Model Summary Display | terminaltables | Various model implementations |
| Progress Tracking | progressbar33 | Various training implementations |

Sources: [requirements.txt:1-10]()

## Troubleshooting

### Common Installation Issues

| Issue | Error Message | Solution |
|-------|--------------|----------|
| Missing Dependencies | `ImportError: No module named X` | Install the missing dependency: `pip install X` |
| Version Conflicts | `X requires Y>=Z but you have Y==W` | Update the conflicting dependency: `pip install --upgrade Y` |
| Permission Issues | `Permission denied` | Use appropriate permissions: `sudo python setup.py install` (Linux/Mac) or run as administrator (Windows) |
| Python Version | Syntax errors or unexpected behavior | Ensure Python 3.6+ is being used |

Sources: [setup.py:27]()

## Conclusion

The ML-From-Scratch library is designed to be lightweight and educational, with straightforward installation requirements. Once installed, you can explore the various machine learning algorithms implemented from scratch. For details on the available algorithms and their usage, see [Core Architecture](#2).