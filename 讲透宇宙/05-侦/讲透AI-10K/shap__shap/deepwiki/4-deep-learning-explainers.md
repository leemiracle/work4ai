<!-- source: DeepWiki mcp.deepwiki.com · repo shap/shap · page 4 Deep Learning Explainers · fetched 2026-11-19 -->

# Deep Learning Explainers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/genomic_examples/DeepExplainer Genomics Example.ipynb](notebooks/genomic_examples/DeepExplainer Genomics Example.ipynb)
- [notebooks/image_examples/image_classification/Explain MobilenetV2 using the Partition explainer (PyTorch).ipynb](notebooks/image_examples/image_classification/Explain MobilenetV2 using the Partition explainer (PyTorch).ipynb)
- [notebooks/image_examples/image_classification/Explain an Intermediate Layer of VGG16 on ImageNet (PyTorch).ipynb](notebooks/image_examples/image_classification/Explain an Intermediate Layer of VGG16 on ImageNet (PyTorch).ipynb)
- [notebooks/image_examples/image_classification/Explain an Intermediate Layer of VGG16 on ImageNet.ipynb](notebooks/image_examples/image_classification/Explain an Intermediate Layer of VGG16 on ImageNet.ipynb)
- [notebooks/image_examples/image_classification/Front Page DeepExplainer MNIST Example.ipynb](notebooks/image_examples/image_classification/Front Page DeepExplainer MNIST Example.ipynb)
- [notebooks/image_examples/image_classification/Multi-class ResNet50 on ImageNet (TensorFlow)-checkpoint.ipynb](notebooks/image_examples/image_classification/Multi-class ResNet50 on ImageNet (TensorFlow)-checkpoint.ipynb)
- [notebooks/image_examples/image_classification/Multi-class ResNet50 on ImageNet (TensorFlow).ipynb](notebooks/image_examples/image_classification/Multi-class ResNet50 on ImageNet (TensorFlow).ipynb)
- [notebooks/text_examples/sentiment_analysis/Keras LSTM for IMDB Sentiment Classification.ipynb](notebooks/text_examples/sentiment_analysis/Keras LSTM for IMDB Sentiment Classification.ipynb)
- [shap/explainers/_deep/__init__.py](shap/explainers/_deep/__init__.py)
- [shap/explainers/_deep/deep_pytorch.py](shap/explainers/_deep/deep_pytorch.py)
- [shap/explainers/_deep/deep_tf.py](shap/explainers/_deep/deep_tf.py)
- [shap/explainers/_deep/deep_utils.py](shap/explainers/_deep/deep_utils.py)
- [shap/explainers/_gradient.py](shap/explainers/_gradient.py)
- [tests/explainers/test_deep.py](tests/explainers/test_deep.py)
- [tests/explainers/test_gradient.py](tests/explainers/test_gradient.py)

</details>



Deep Learning Explainers are specialized components in the SHAP library designed to explain predictions from neural network models. These explainers enable attribution of output predictions to input features for models built with deep learning frameworks like TensorFlow/Keras and PyTorch. 

For model-agnostic explanation methods that can work with any model type (including deep learning models), see [Model-agnostic Explainers](#5). For explainers specific to tree-based models, see [Tree-based Explainers](#3).

Sources: [shap/explainers/_deep/__init__.py:7-164]()

## Theory and Key Concepts

Deep Learning Explainers implement an enhanced version of the DeepLIFT algorithm (Deep SHAP) to approximate SHAP values for neural networks. The approach combines insights from DeepLIFT (Shrikumar, Greenside, and Kundaje, 2017) with Shapley values sampling techniques to deliver explanations that sum up to the difference between the expected model output and the current model output.

Unlike standard DeepLIFT, Deep Explainers integrate over many background samples to better approximate conditional expectations, similar to how Kernel SHAP works. This results in more accurate Shapley values for deep learning models.

```mermaid
flowchart TD
    subgraph "Deep Learning Explanation Methods"
        DeepLIFT["DeepLIFT
        (Original Algorithm)"]
        ShapValues["Shapley Values
        (Theoretical Framework)"]
        IntegratedGradients["Integrated Gradients"]
        
        DeepLIFT --> DeepSHAP
        ShapValues --> DeepSHAP
        IntegratedGradients -.-> GradientExplainer
    end
    
    subgraph "SHAP Deep Learning Explainers"
        DeepSHAP["Deep SHAP
        (DeepExplainer)"]
        GradientExplainer
    end
    
    DeepSHAP -- "similar<br>concepts" --> GradientExplainer
    
    DeepSHAP --> AttributionValues["SHAP Values for
    Deep Learning Models"]
    GradientExplainer --> AttributionValues
```

Sources: [shap/explainers/_deep/__init__.py:8-16](), [shap/explainers/_gradient.py:23-32]()

## Architecture Overview

The Deep Learning Explainers consist of two main classes:

1. **DeepExplainer**: Implements DeepLIFT-based approach for approximating SHAP values. For details, see [DeepExplainer](#4.1).
2. **GradientExplainer**: Uses expected gradients (extension of integrated gradients) for attribution. For details, see [GradientExplainer](#4.2).

Both explainers detect the underlying framework (TensorFlow or PyTorch) and delegate computation to framework-specific implementations:

```mermaid
classDiagram
    class Explainer {
        <<Abstract Base Class>>
        +__call__(X)
        +shap_values(X)
    }
    
    class DeepExplainer {
        +__init__(model, data)
        +shap_values(X, ranked_outputs, output_rank_order)
        -explainer: TFDeep|PyTorchDeep
        -expected_value
    }
    
    class GradientExplainer {
        +__init__(model, data, session, batch_size, local_smoothing)
        +shap_values(X, nsamples, ranked_outputs)
        -explainer: _TFGradient|_PyTorchGradient
    }
    
    class TFDeep {
        -model_inputs
        -model_output
        -data
        -gradient(i)
    }
    
    class PyTorchDeep {
        -model
        -data
        -add_handles()
        -gradient(idx, inputs)
    }
    
    class _TFGradient {
        -model_inputs
        -model_output
        -gradient(i)
    }
    
    class _PyTorchGradient {
        -model
        -data
        -gradient(idx, inputs)
    }
    
    Explainer <|-- DeepExplainer
    Explainer <|-- GradientExplainer
    
    DeepExplainer --> TFDeep: TensorFlow
    DeepExplainer --> PyTorchDeep: PyTorch
    
    GradientExplainer --> _TFGradient: TensorFlow
    GradientExplainer --> _PyTorchGradient: PyTorch
```

The library automatically detects the framework based on the model's type and delegates to the appropriate implementation.

Sources: [shap/explainers/_deep/__init__.py:7-164](), [shap/explainers/_gradient.py:22-128]()

## Framework Integration

Deep Learning Explainers support both TensorFlow/Keras and PyTorch through specialized implementations that understand each framework's computational graph structure and gradient computation mechanisms.

```mermaid
flowchart TD
    subgraph "User API"
        DeepExplainer["DeepExplainer(model, data)"]
        GradientExplainer["GradientExplainer(model, data)"]
    end
    
    subgraph "Framework Detection"
        FrameworkCheck{"Framework Check"}
    end
    
    subgraph "TensorFlow Implementation"
        TFDeep["TFDeep"]
        TFGradient["_TFGradient"]
        TFOps["TF Op Handlers"]
        TFDeep --> TFOps
    end
    
    subgraph "PyTorch Implementation"
        PyTorchDeep["PyTorchDeep"]
        PyTorchGradient["_PyTorchGradient"]
        ForwardHooks["Forward Hooks"]
        BackwardHooks["Backward Hooks"]
        PyTorchDeep --> ForwardHooks
        PyTorchDeep --> BackwardHooks
    end
    
    DeepExplainer --> FrameworkCheck
    GradientExplainer --> FrameworkCheck
    
    FrameworkCheck -->|TensorFlow| TFDeep
    FrameworkCheck -->|PyTorch| PyTorchDeep
    FrameworkCheck -->|TensorFlow| TFGradient
    FrameworkCheck -->|PyTorch| PyTorchGradient
```

### Framework Detection

The explainers detect which framework is being used through a check of the model's API, specifically looking for `named_parameters()` which is characteristic of PyTorch `nn.Module` objects.

Sources: [shap/explainers/_deep/__init__.py:71-85](), [shap/explainers/_gradient.py:75-88]()

## DeepExplainer

`DeepExplainer` is an enhanced version of the DeepLIFT algorithm (Deep SHAP). It estimates SHAP values such that they sum up to the difference between the expected model output on the background samples and the current model output ($f(x) - E[f(x)]$).

It supports:
- **TensorFlow**: Uses `TFDeep` which handles graph and eager execution, including custom gradient recording via `custom_record_gradient` for specific operations like `ResourceGather`.
- **PyTorch**: Uses `PyTorchDeep` which utilizes forward and backward hooks to implement DeepLIFT rules. It supports explaining intermediate layers by passing a `(model, layer)` tuple.

For details, see [DeepExplainer](#4.1).

Sources: [shap/explainers/_deep/__init__.py:7-22](), [shap/explainers/_deep/deep_tf.py:25-49](), [shap/explainers/_deep/deep_pytorch.py:10-48]()

## Gradient Explainer

`GradientExplainer` implements Expected Gradients, which is an extension of Integrated Gradients. It reformulates the path integral as an expectation over background samples. This leads to attributions that converge to the difference between the expected model output and the current output.

Key features:
- **Local Smoothing**: Supports a `local_smoothing` parameter to add noise to the input, helping to smooth out local gradient fluctuations.
- **Path Sampling**: Samples reference values from the background dataset to approximate the expectation.

For details, see [GradientExplainer](#4.2).

Sources: [shap/explainers/_gradient.py:22-50]()

## Comparison of Deep Learning Explainers

| Feature | DeepExplainer | GradientExplainer |
|---------|---------------|-------------------|
| **Theoretical basis** | DeepLIFT / Deep SHAP | Expected Gradients |
| **Computation approach** | Modified backpropagation | Sampling and Gradient Integration |
| **Speed** | Generally Faster | Slower (requires multiple samples) |
| **Framework support** | TensorFlow, PyTorch | TensorFlow, PyTorch |
| **Intermediate layers** | Yes (via model/layer tuple) | Yes (via model/layer tuple) |

Sources: [shap/explainers/_deep/__init__.py:7-164](), [shap/explainers/_gradient.py:22-128]()

## Usage Examples

### TensorFlow/Keras Usage

```python
import shap
import tensorflow as tf

# Create a model and select background data
model = tf.keras.models.Sequential([...])
background = x_train[:100]

# Initialize and explain
explainer = shap.DeepExplainer(model, background)
shap_values = explainer.shap_values(x_test[:10])
```

Sources: [tests/explainers/test_deep.py:42-43](), [tests/explainers/test_gradient.py:98-99]()

### PyTorch Usage

```python
import shap
import torch

# Initialize with model and background tensor
explainer = shap.DeepExplainer(model, background_tensor)
shap_values = explainer.shap_values(test_tensor)

# Explaining an intermediate layer
explainer = shap.DeepExplainer((model, model.conv2), background_tensor)
```

Sources: [shap/explainers/_deep/__init__.py:41-46](), [shap/explainers/_deep/deep_pytorch.py:29-34]()

## Additivity Checking

Both explainers rely on the additivity property. The utility `_check_additivity` is used to verify that the sum of SHAP values (plus the expected value) matches the model's output within a specific tolerance ($10^{-2}$).

Sources: [shap/explainers/_deep/deep_utils.py:4-31]()

---

