<!-- source: DeepWiki mcp.deepwiki.com · repo fairlearn/fairlearn · extra page Adversarial Approach · fetched 2026-11-28 -->

# Adversarial Approach

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fairlearn/adversarial/_adversarial_mitigation.py](fairlearn/adversarial/_adversarial_mitigation.py)
- [fairlearn/adversarial/_constants.py](fairlearn/adversarial/_constants.py)
- [fairlearn/adversarial/_preprocessor.py](fairlearn/adversarial/_preprocessor.py)
- [fairlearn/adversarial/_pytorch_engine.py](fairlearn/adversarial/_pytorch_engine.py)
- [fairlearn/adversarial/_tensorflow_engine.py](fairlearn/adversarial/_tensorflow_engine.py)
- [test/unit/adversarial/helper.py](test/unit/adversarial/helper.py)
- [test/unit/adversarial/test_adversarial_mitigation.py](test/unit/adversarial/test_adversarial_mitigation.py)
- [test/unit/adversarial/test_preprocessing.py](test/unit/adversarial/test_preprocessing.py)

</details>



This page documents the adversarial debiasing approach in Fairlearn, which enables training machine learning models while mitigating unfairness through adversarial techniques. Fairlearn's adversarial approach implements the supervised learning method proposed in "Mitigating Unwanted Biases with Adversarial Learning" (Zhang et al., 2018).

## Overview

The adversarial approach uses neural networks and adversarial training to mitigate bias while maintaining predictive performance. It consists of two models: a predictor model that aims to predict the target variable, and an adversary model that tries to predict sensitive attributes from the predictor's output. By setting these models in opposition, the training procedure encourages the predictor to make fair predictions that don't reveal sensitive attributes.

```mermaid
flowchart TB
    subgraph "Adversarial Debiasing System"
        X["Features"] --> PredictorModel["Predictor Model"]
        PredictorModel --> Y_hat["Predicted Output"]
        Y_hat --> AdversaryModel["Adversary Model"]
        AdversaryModel --> SF_hat["Predicted Sensitive Features"]
        Y["Actual Labels"] --> PredictorLoss["Predictor Loss"]
        Y_hat --> PredictorLoss
        SF["Sensitive Features"] --> AdversaryLoss["Adversary Loss"]
        SF_hat --> AdversaryLoss
        PredictorLoss --> GradientAdjustment["Gradient Adjustment"]
        AdversaryLoss --> GradientAdjustment
        GradientAdjustment --> PredictorUpdate["Update Predictor"]
        AdversaryLoss --> AdversaryUpdate["Update Adversary"]
    end
```

Sources: [fairlearn/adversarial/_adversarial_mitigation.py:43-841]()

## System Architecture

Fairlearn's adversarial approach consists of multiple interrelated components:

```mermaid
classDiagram
    class _AdversarialFairness {
        +backend: str|BackendEngine
        +predictor_model
        +adversary_model
        +constraints: str
        +fit(X, y, sensitive_features)
        +predict(X)
        -_validate_backend()
        -_set_predictor_function()
    }
    
    class AdversarialFairnessClassifier {
        +predict_proba(X)
    }
    
    class AdversarialFairnessRegressor {
    }
    
    class BackendEngine {
        +train_step(X, Y, Z)
        +evaluate(X)
        +get_optimizer(optimizer, model)
        +get_loss(dist_type)
        +get_model(list_nodes)
    }
    
    class PytorchEngine {
        +train_step(X, Y, Z)
        +evaluate(X)
    }
    
    class TensorflowEngine {
        +train_step(X, Y, Z)
        +evaluate(X)
    }
    
    class FloatTransformer {
        +transformer: str|TransformerMixin
        +fit(X, y)
        +transform(X)
        +inverse_transform(y)
    }
    
    _AdversarialFairness <|-- AdversarialFairnessClassifier
    _AdversarialFairness <|-- AdversarialFairnessRegressor
    _AdversarialFairness --> BackendEngine: uses
    BackendEngine <|-- PytorchEngine
    BackendEngine <|-- TensorflowEngine
    _AdversarialFairness --> FloatTransformer: uses for preprocessing
```

Sources: 
- [fairlearn/adversarial/_adversarial_mitigation.py:43-211]()
- [fairlearn/adversarial/_adversarial_mitigation.py:843-881]()
- [fairlearn/adversarial/_pytorch_engine.py:11-229]()
- [fairlearn/adversarial/_tensorflow_engine.py:13-174]()
- [fairlearn/adversarial/_preprocessor.py:14-124]()

The architecture consists of:

1. **Base Estimator**: `_AdversarialFairness` implements the core algorithm for the adversarial debiasing approach.

2. **Specialized Estimators**:
   - `AdversarialFairnessClassifier`: For classification tasks
   - `AdversarialFairnessRegressor`: For regression tasks

3. **Backend Engines**: Implementing framework-specific operations
   - `PytorchEngine`: Handles PyTorch-specific operations
   - `TensorflowEngine`: Handles TensorFlow-specific operations

4. **Data Preprocessing**: `FloatTransformer` preprocesses features and sensitive attributes to a format suitable for neural networks.

Sources: [fairlearn/adversarial/_adversarial_mitigation.py:43-211](), [fairlearn/adversarial/_adversarial_mitigation.py:843-881]()

## How Adversarial Debiasing Works

The adversarial approach trains two neural networks simultaneously with competing objectives:

```mermaid
sequenceDiagram
    participant P as Predictor
    participant A as Adversary
    
    Note over P,A: Step 1: Train predictor to predict y
    P->>P: Calculate predictor loss LP
    P->>P: Compute gradients dW_LP
    
    Note over P,A: Step 2: Train adversary to predict sensitive features
    P->>A: Pass predicted y_hat
    A->>A: Calculate adversary loss LA
    A->>A: Compute gradients dU_LA
    A->>P: Compute gradients dW_LA for predictor
    
    Note over P,A: Step 3: Update predictor with adjusted gradients
    P->>P: Project dW_LA to dW_LP
    P->>P: Adjust predictor gradients using alpha
    P->>P: Update predictor parameters
    
    Note over P,A: Step 4: Update adversary with its gradients
    A->>A: Update adversary parameters
```

Sources: [fairlearn/adversarial/_pytorch_engine.py:72-118](), [fairlearn/adversarial/_tensorflow_engine.py:46-91]()

### Algorithm Details

1. The predictor model produces predictions `Y_hat` based on input features `X`.
   
2. The predictor is trained with a loss function appropriate for the task (binary cross-entropy for binary classification, categorical cross-entropy for multi-class, or mean squared error for regression).

3. The adversary model tries to predict sensitive features `A` from `Y_hat` (and also `Y` for equalized odds).

4. The adversary is trained with a loss function appropriate for the sensitive features.

5. The predictor's gradient is adjusted to balance between minimizing prediction error and preventing the adversary from predicting sensitive attributes.

The key parameter `alpha` controls the trade-off between task performance and fairness. Higher values prioritize fairness, while lower values prioritize task performance.

Sources: [fairlearn/adversarial/_adversarial_mitigation.py:43-96](), [fairlearn/adversarial/_adversarial_mitigation.py:155-160]()

### Fairness Constraints

The system supports two fairness constraints:

1. **Demographic Parity**: The adversary only receives the predictor's output. This encourages the predictor to make predictions independent of sensitive attributes.

2. **Equalized Odds**: The adversary receives both the predictor's output and the true labels. This encourages the predictor to have similar error rates across sensitive attribute groups.

The constraint is selected via the `constraints` parameter:

```python
# For demographic parity
mitigator = AdversarialFairnessClassifier(constraints="demographic_parity")

# For equalized odds
mitigator = AdversarialFairnessClassifier(constraints="equalized_odds")
```

Sources: [fairlearn/adversarial/_adversarial_mitigation.py:282-291]()

## Backend System

Fairlearn's adversarial approach supports two neural network frameworks: PyTorch and TensorFlow. The backend system provides an abstraction layer that allows using either framework with the same API.

```mermaid
graph TD
    subgraph "Adversarial System"
        AF["_AdversarialFairness"]
        AFC["AdversarialFairnessClassifier"]
        AFR["AdversarialFairnessRegressor"]
        
        AF --> AFC
        AF --> AFR
    end
    
    subgraph "Backend System"
        BE["BackendEngine"]
        PE["PytorchEngine"]
        TE["TensorflowEngine"]
        
        BE --> PE
        BE --> TE
    end
    
    AF --> BE
    
    subgraph "Neural Networks"
        PM["Predictor Model"]
        AM["Adversary Model"]
    end
    
    PE --> PM
    PE --> AM
    TE --> PM
    TE --> AM
```

Sources: 
- [fairlearn/adversarial/_adversarial_mitigation.py:716-796]()
- [fairlearn/adversarial/_pytorch_engine.py:11-229]()
- [fairlearn/adversarial/_tensorflow_engine.py:13-174]()

### Backend Selection

The backend can be automatically inferred from the provided models or explicitly specified:

```python
# Auto detect backend (default)
mitigator = AdversarialFairnessClassifier(backend="auto")

# Use PyTorch
mitigator = AdversarialFairnessClassifier(backend="torch")

# Use TensorFlow
mitigator = AdversarialFairnessClassifier(backend="tensorflow")
```

The backend system handles:

1. **Model Creation**: Converting model specifications to actual neural network models
2. **Optimization**: Setting up and using the appropriate optimizers
3. **Loss Functions**: Creating and applying appropriate loss functions
4. **Training Steps**: Implementing the adversarial training algorithm
5. **Prediction**: Handling model evaluation

Sources: [fairlearn/adversarial/_adversarial_mitigation.py:716-796]()

## Using Adversarial Fairness Estimators

### Basic Usage

```python
from fairlearn.adversarial import AdversarialFairnessClassifier

# Create a classifier with default settings
clf = AdversarialFairnessClassifier(
    constraints="demographic_parity",
    alpha=1.0
)

# Train the model
clf.fit(X_train, y_train, sensitive_features=sensitive_features_train)

# Make predictions
y_pred = clf.predict(X_test)
```

### Neural Network Models

Models can be specified in several ways:

1. **List Format**: A simple list where integers represent layer sizes and strings represent activation functions:

```python
# A network with two hidden layers (10 and 5 nodes) and ReLU activations
clf = AdversarialFairnessClassifier(
    predictor_model=[10, "ReLU", 5, "ReLU"],
    adversary_model=[5, "ReLU"]
)
```

2. **Framework-Specific Models**: Directly provide PyTorch or TensorFlow models:

```python
# PyTorch example
import torch.nn as nn

class PredictorNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Linear(input_dim, 10),
            nn.ReLU(),
            nn.Linear(10, 1),
            nn.Sigmoid()
        )
    
    def forward(self, x):
        return self.layers(x)

clf = AdversarialFairnessClassifier(
    predictor_model=PredictorNet(),
    adversary_model=[5, "ReLU"]
)
```

Sources: [fairlearn/adversarial/_adversarial_mitigation.py:97-116](), [fairlearn/adversarial/_adversarial_mitigation.py:844-939](), [test/unit/adversarial/test_adversarial_mitigation.py:31-56]()

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `backend` | Framework to use: "auto", "torch", or "tensorflow" | "auto" |
| `predictor_model` | Neural network model for prediction | `[]` (no hidden layers) |
| `adversary_model` | Neural network model for adversary | `[]` (no hidden layers) |
| `constraints` | Fairness constraint: "demographic_parity" or "equalized_odds" | "demographic_parity" |
| `alpha` | Trade-off parameter (higher values prioritize fairness) | 1.0 |
| `learning_rate` | Learning rate for optimization | 0.001 |
| `epochs` | Number of training epochs | 1 |
| `batch_size` | Batch size for training | 32 |
| `shuffle` | Whether to shuffle data before each epoch | False |
| `warm_start` | Whether to reuse the trained model for further training | False |

Sources: [fairlearn/adversarial/_adversarial_mitigation.py:212-238](), [fairlearn/adversarial/_adversarial_mitigation.py:88-210]()

## Data Preprocessing

The adversarial approach automatically preprocesses data using the `FloatTransformer` class:

```mermaid
flowchart LR
    subgraph "Data Preprocessing"
        Input["Input Data"]
        
        subgraph "Type Detection"
            YType["Target Type Detection"]
            SFType["Sensitive Feature Type Detection"]
        end
        
        subgraph "Transformation"
            Binary["Binary Data: OneHotEncoder"]
            Multiclass["Multiclass Data: OneHotEncoder"]
            Continuous["Continuous Data: No Change"]
        end
        
        Output["Transformed Data (2D float arrays)"]
        
        Input --> YType
        Input --> SFType
        YType --> Binary
        YType --> Multiclass
        YType --> Continuous
        SFType --> Binary
        SFType --> Multiclass
        SFType --> Continuous
        Binary --> Output
        Multiclass --> Output
        Continuous --> Output
    end
```

Sources: [fairlearn/adversarial/_preprocessor.py:14-124](), [test/unit/adversarial/test_preprocessing.py:64-72]()

The `FloatTransformer` handles:

1. **Automatic Type Detection**: Determines if data is binary, multiclass, or continuous
2. **One-Hot Encoding**: Applies one-hot encoding to categorical data
3. **Output Normalization**: Ensures all outputs are 2D float arrays suitable for neural networks
4. **Inverse Transformation**: Converts predictions back to the original format

This preprocessing system allows the adversarial approach to handle various types of features and sensitive attributes without manual preprocessing.

Sources: [fairlearn/adversarial/_preprocessor.py:36-48](), [fairlearn/adversarial/_preprocessor.py:79-102]()

## Optimizing Models for Fairness

The optimization process in the adversarial approach involves:

```mermaid
flowchart TB
    subgraph "Adversarial Training Loop"
        Initialization["Initialize Models & Optimizers"]
        ForEpoch["For each epoch"]
        ForBatch["For each batch"]
        
        subgraph "Forward Pass"
            PredictorForward["Predictor Forward Pass"]
            PredictorLoss["Calculate Predictor Loss LP"]
            AdversaryForward["Adversary Forward Pass"]
            AdversaryLoss["Calculate Adversary Loss LA"]
        end
        
        subgraph "Gradient Calculation"
            PredictorGradient["Calculate dW_LP"]
            AdversaryGradient["Calculate dW_LA"]
            ProjectGradient["Project dW_LA onto dW_LP"]
            AdjustGradient["Adjust Gradient: dW_LP - proj - alpha * dW_LA"]
        end
        
        subgraph "Update Step"
            UpdatePredictor["Update Predictor Weights"]
            UpdateAdversary["Update Adversary Weights"]
        end
        
        Initialization --> ForEpoch
        ForEpoch --> ForBatch
        ForBatch --> PredictorForward
        PredictorForward --> PredictorLoss
        PredictorLoss --> PredictorGradient
        PredictorGradient --> AdversaryForward
        AdversaryForward --> AdversaryLoss
        AdversaryLoss --> AdversaryGradient
        AdversaryGradient --> ProjectGradient
        ProjectGradient --> AdjustGradient
        AdjustGradient --> UpdatePredictor
        AdversaryGradient --> UpdateAdversary
        UpdatePredictor --> ForBatch
        UpdateAdversary --> ForBatch
    end
```

Sources: 
- [fairlearn/adversarial/_adversarial_mitigation.py:399-527]()
- [fairlearn/adversarial/_pytorch_engine.py:72-118]()
- [fairlearn/adversarial/_tensorflow_engine.py:46-91]()

The key part of the optimization is the gradient adjustment, which:

1. Calculates predictor loss gradients (`dW_LP`)
2. Calculates adversary loss gradients with respect to predictor parameters (`dW_LA`)
3. Projects `dW_LA` onto `dW_LP` to find the component in the same direction
4. Removes the projection and adds a weighted component of `dW_LA` controlled by `alpha`

The modified gradient update helps the predictor become simultaneously good at predicting the target variable while making it harder for the adversary to predict sensitive attributes.

Sources: [fairlearn/adversarial/_pytorch_engine.py:107-113](), [fairlearn/adversarial/_tensorflow_engine.py:76-82]()

## Summary

Fairlearn's adversarial approach provides a powerful technique for training fair models using neural networks. It:

1. Uses adversarial training to mitigate biases in model predictions
2. Supports both PyTorch and TensorFlow as backend frameworks
3. Handles classification and regression tasks
4. Implements both demographic parity and equalized odds fairness constraints
5. Provides flexibility in model specification and training parameters

This approach is most suitable when neural networks are the preferred model choice and when fine-grained control over the fairness-performance trade-off is desired.

For other fairness mitigation approaches in Fairlearn, see [Reductions Approach](#3.2.1), [Postprocessing with ThresholdOptimizer](#3.2.2), and [Preprocessing with CorrelationRemover](#3.2.4).

---

