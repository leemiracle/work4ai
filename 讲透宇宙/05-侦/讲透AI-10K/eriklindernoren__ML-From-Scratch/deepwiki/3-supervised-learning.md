<!-- source: DeepWiki mcp.deepwiki.com · repo eriklindernoren/ML-From-Scratch · page 3 Supervised Learning · fetched 2026-11-19 -->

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

