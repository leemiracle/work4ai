<!-- source: DeepWiki mcp.deepwiki.com · repo cleanlab/cleanlab · page 6 ML Framework Integration · fetched 2026-11-19 -->

# ML Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mypy.ini](.mypy.ini)
- [cleanlab/models/README.md](cleanlab/models/README.md)
- [docs/source/cleanlab/models/index.rst](docs/source/cleanlab/models/index.rst)
- [tests/test_frameworks.py](tests/test_frameworks.py)
- [tests/test_model_pytorch_cnn.py](tests/test_model_pytorch_cnn.py)

</details>



This page explains how cleanlab integrates with popular machine learning frameworks to provide data-centric AI capabilities. Cleanlab is designed to work with various ML frameworks through wrapper classes and interfaces that make models from these frameworks compatible with cleanlab's algorithms.

For detailed guidance on specific frameworks, see [TensorFlow and Keras](#6.1), [PyTorch](#6.2), and [Scikit-learn](#6.3).

## Overview

Cleanlab provides integration with machine learning frameworks to enable label issue detection, dataset health assessment, and robust training across various model types. The integration architecture follows a consistent pattern across frameworks to maintain compatibility with cleanlab's core algorithms.

```mermaid
flowchart TD
    subgraph "cleanlab"
        CL["CleanLearning"] --> |uses| LP["Label Issue Detection Algorithms"]
        DL["Datalab"] --> |uses| QS["Quality Scoring"]
    end
    
    subgraph "ML Frameworks"
        SK["scikit-learn"] --> |native compatibility| CL
        TF["TensorFlow/Keras"] --> |via wrapper| KW["KerasWrapperModel/\nKerasWrapperSequential"]
        PT["PyTorch"] --> |via skorch| SK["scikit-learn Compatible Interface"]
    end
    
    KW --> |implements| SKI["scikit-learn Interface"]
    SKI --> CL
```

Cleanlab is designed to work with any model that follows the scikit-learn interface (with `fit()`, `predict()`, and `predict_proba()` methods). For frameworks that don't natively follow this interface, cleanlab provides wrapper classes that implement the necessary methods.

Sources: [tests/test_frameworks.py:18-46](), [cleanlab/models/README.md:1-10]()

## Framework Compatibility Architecture

The following diagram shows how cleanlab's model integration architecture works with different ML frameworks:

```mermaid
flowchart LR
    subgraph "Your ML Model"
        TFM["TensorFlow Model"]
        PTM["PyTorch Model"]
        SKM["scikit-learn Model"]
    end
    
    subgraph "Wrapper Layer"
        KW["KerasWrapperSequential/\nKerasWrapperModel"]
        SK["skorch.NeuralNet"]
        NC["No Wrapper Needed"]
    end
    
    subgraph "cleanlab Interface"
        SLI["scikit-learn Interface\n- fit(X, y)\n- predict(X)\n- predict_proba(X)"]
    end
    
    subgraph "cleanlab Functionality"
        CL["CleanLearning"]
        PP["Cross-Validated\nPrediction Probabilities"]
        LID["Label Issue Detection"]
        RT["Robust Training"]
    end
    
    TFM --> KW
    PTM --> SK
    SKM --> NC
    
    KW --> SLI
    SK --> SLI
    NC --> SLI
    
    SLI --> CL
    CL --> PP
    PP --> LID
    LID --> RT
```

The wrapper layer ensures that models from different frameworks implement the scikit-learn interface that cleanlab expects, allowing seamless integration with cleanlab's data-centric AI capabilities.

Sources: [tests/test_frameworks.py:118-298](), [tests/test_model_pytorch_cnn.py:24-108]()

## scikit-learn Integration

Cleanlab is designed to work natively with scikit-learn models without requiring additional wrappers. Any scikit-learn estimator that implements the standard interface (`fit()`, `predict()`, and `predict_proba()`) can be used directly with cleanlab.

### Example Usage

```python
from sklearn.ensemble import RandomForestClassifier
from cleanlab.classification import CleanLearning

# Initialize a scikit-learn model
model = RandomForestClassifier(n_estimators=100, random_state=1)

# Wrap the model with CleanLearning
cl = CleanLearning(model)

# Train the model while automatically identifying and handling label issues
cl.fit(X_train, y_train)

# Make predictions
predictions = cl.predict(X_test)
```

Cleanlab can also work with scikit-learn's Pipeline and GridSearchCV, allowing for preprocessing steps and hyperparameter tuning.

Sources: [tests/test_frameworks.py:240-298]()

## TensorFlow and Keras Integration

Cleanlab provides two wrapper classes for TensorFlow/Keras models:

1. `KerasWrapperSequential`: For sequential models built with `tf.keras.Sequential`
2. `KerasWrapperModel`: For functional models built with `tf.keras.Model`

These wrappers implement the scikit-learn interface required by cleanlab.

### Architecture

```mermaid
classDiagram
    class BaseEstimator {
        +fit(X, y)
        +predict(X)
        +predict_proba(X)
    }
    
    class KerasWrapperBase {
        +fit(X, y, **kwargs)
        +predict(X)
        +predict_proba(X)
        +summary()
    }
    
    class KerasWrapperSequential {
        -sequential_model
        +fit(X, y, **kwargs)
        +predict(X)
        +predict_proba(X)
    }
    
    class KerasWrapperModel {
        -model_fn
        -model_kwargs
        +fit(X, y, **kwargs)
        +predict(X)
        +predict_proba(X)
    }
    
    BaseEstimator <|-- KerasWrapperBase
    KerasWrapperBase <|-- KerasWrapperSequential
    KerasWrapperBase <|-- KerasWrapperModel
```

### Sequential API Example

```python
from tensorflow import keras
from cleanlab.models.keras import KerasWrapperSequential
from cleanlab.classification import CleanLearning

# Create a sequential model
model = KerasWrapperSequential([
    keras.layers.Dense(128, input_shape=[num_features], activation="relu"),
    keras.layers.Dense(num_classes)
])

# Wrap the model with CleanLearning
cl = CleanLearning(model)

# Train the model while automatically handling label issues
cl.fit(X_train, y_train)
```

### Functional API Example

```python
from tensorflow import keras
from cleanlab.models.keras import KerasWrapperModel
from cleanlab.classification import CleanLearning

# Define model creation function
def make_model(num_features, num_classes):
    inputs = keras.Input(shape=(num_features,))
    x = keras.layers.Dense(128, activation="relu")(inputs)
    outputs = keras.layers.Dense(num_classes)(x)
    model = keras.Model(inputs=inputs, outputs=outputs)
    return model

# Create wrapped model
model = KerasWrapperModel(
    make_model, 
    model_kwargs={"num_features": num_features, "num_classes": num_classes}
)

# Wrap with CleanLearning
cl = CleanLearning(model)
cl.fit(X_train, y_train)
```

### TensorFlow Dataset Support

The Keras wrappers also support training with TensorFlow Datasets:

```python
dataset_tf = tf.data.Dataset.from_tensor_slices((X, y)).batch(32)
model = KerasWrapperSequential([...])
cl = CleanLearning(model)
cl.fit(dataset_tf, y)
```

Sources: [tests/test_frameworks.py:118-215](), [tests/test_frameworks.py:240-298]()

## PyTorch Integration

Cleanlab integrates with PyTorch through the `skorch` library, which wraps PyTorch models in a scikit-learn compatible interface.

### Architecture

```mermaid
flowchart TD
    subgraph "PyTorch Model"
        PM["torch.nn.Module"]
    end
    
    subgraph "skorch Wrapper"
        SW["skorch.NeuralNet"]
    end
    
    subgraph "cleanlab"
        CL["CleanLearning"]
    end
    
    PM --> SW
    SW --> |scikit-learn compatible interface| CL
```

### Example Usage

```python
import torch
import skorch
from cleanlab.classification import CleanLearning

# Define PyTorch model
class TorchNetwork(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = torch.nn.Sequential(
            torch.nn.Linear(num_features, 128),
            torch.nn.ReLU(),
            torch.nn.Linear(128, num_classes)
        )
        
    def forward(self, X):
        return self.layers(X)

# Create skorch wrapper
net = skorch.NeuralNet(
    TorchNetwork, 
    criterion=torch.nn.CrossEntropyLoss,
    optimizer=torch.optim.Adam
)

# Wrap with CleanLearning
cl = CleanLearning(net)
cl.fit(X_train, y_train)
```

### PyTorch Dataset Support

The skorch wrapper also supports training with PyTorch Datasets:

```python
dataset = torch.utils.data.TensorDataset(
    torch.from_numpy(X).float(), 
    torch.from_numpy(y)
)
net = skorch.NeuralNet(TorchNetwork, criterion=torch.nn.CrossEntropyLoss)
cl = CleanLearning(net)
cl.fit(dataset, y)
```

Sources: [tests/test_frameworks.py:301-359](), [tests/test_model_pytorch_cnn.py:1-109]()

## Best Practices

When integrating cleanlab with ML frameworks, consider the following best practices:

1. **Model Checkpointing**: Set up model checkpointing when working with deep learning models to save the best model during training.

2. **Learning Rate Schedule**: For neural networks, consider using a learning rate schedule to improve convergence.

3. **Cross-validation Strategy**: cleanlab uses cross-validation to obtain out-of-sample predictions. Ensure your model can train efficiently with multiple folds.

4. **GPU Memory Management**: For large models, manage GPU memory carefully, as cross-validation might increase memory requirements.

5. **Handling Rare Classes**: Add appropriate handling for rare classes to prevent issues with cross-validation.

6. **Preprocessing Pipeline**: Include preprocessing steps in your pipeline to ensure consistent data transformation.

## Summary

Cleanlab provides integration with major ML frameworks through a consistent interface:

| Framework | Integration Method | Required Interface | Example Class |
|-----------|-------------------|-------------------|---------------|
| scikit-learn | Native compatibility | `fit()`, `predict()`, `predict_proba()` | Any scikit-learn estimator |
| TensorFlow/Keras | Wrapper classes | Sequential or Functional API | `KerasWrapperSequential`, `KerasWrapperModel` |
| PyTorch | skorch wrapper | `torch.nn.Module` | `skorch.NeuralNet` |

This integration architecture allows cleanlab to work with models from different frameworks while maintaining a consistent interface for data-centric AI functionalities like label issue detection, dataset health assessment, and robust training.

Sources: [tests/test_frameworks.py:1-359](). [cleanlab/models/README.md:1-10]()

---

