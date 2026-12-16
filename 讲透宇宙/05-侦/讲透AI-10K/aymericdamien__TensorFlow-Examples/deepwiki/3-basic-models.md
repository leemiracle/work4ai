<!-- source: DeepWiki mcp.deepwiki.com · repo aymericdamien/TensorFlow-Examples · page 3 Basic Models · fetched 2026-11-19 -->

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

