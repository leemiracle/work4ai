<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/morph-net · page 9 Examples · fetched 2026-11-24 -->

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/keras/Dockerfile](examples/keras/Dockerfile)
- [examples/keras/README.md](examples/keras/README.md)
- [examples/keras/main.py](examples/keras/main.py)
- [examples/keras/model.py](examples/keras/model.py)
- [examples/keras/test_configs.py](examples/keras/test_configs.py)
- [examples/keras/utils.py](examples/keras/utils.py)
- [examples/slim/BUILD](examples/slim/BUILD)
- [examples/slim/nets/resnet_v1_test.py](examples/slim/nets/resnet_v1_test.py)
- [morph_net/testing/BUILD](morph_net/testing/BUILD)

</details>



This page provides an overview of the example implementations included with MorphNet to help users get started with applying the framework to their own models. We cover two main integration paths: TF-Slim examples for TensorFlow's higher-level Slim API and Keras examples for the Keras API.

For information about the core concepts and regularization methods in MorphNet, see [Core Concepts](#2).

## Overview of MorphNet Examples

MorphNet provides examples for applying network structure learning to models built with two different TensorFlow high-level APIs:

1. **TF-Slim Examples** - For applying MorphNet to models built with the TF-Slim library
2. **Keras Examples** - For applying MorphNet to models built with the Keras API

Both examples demonstrate how to:
- Apply MorphNet regularization to existing models
- Configure different resource constraints (FLOPs, latency, model size)
- Use different regularization methods (Group Lasso, Gamma)
- Export and analyze the learned structure
- Retrain pruned models with the optimized structure

Sources: [examples/slim/BUILD](), [examples/keras/main.py](), [examples/keras/README.md]()

## MorphNet Example Workflow

```mermaid
flowchart TD
    subgraph "TF-Slim and Keras Examples"
        A["Original Pre-trained Model"] --> B["Apply MorphNet Regularizer"]
        B --> C["Train with Regularization"]
        C --> D["Export Learned Structure"]
        D --> E["Create New Model with Learned Structure"]
        E --> F["Train New Model from Scratch"]
    end

    subgraph "Configuration Options"
        R1["Resource Constraint: <br>FLOPs/Latency/Model Size"]
        R2["Regularization Method: <br>Group Lasso/Gamma"]
        R3["Regularization Strength"]
        R4["Threshold"]
    end

    R1 --> B
    R2 --> B
    R3 --> B
    R4 --> B
```

Sources: [examples/keras/model.py:61-69](), [examples/keras/main.py:70-97]()

## TF-Slim Example

The TF-Slim example demonstrates how to apply MorphNet to various image classification models available in the TF-Slim library, such as ResNet, Inception, MobileNet, and VGG.

### Key Components

```mermaid
classDiagram
    class SlimExample {
        train_image_classifier.py
        eval_image_classifier.py
        export_inference_graph.py
        nets_factory.py
        preprocessing_factory.py
    }

    class Models {
        resnet_v1.py
        inception_v3.py
        mobilenet_v1.py
        vgg.py
        ...
    }

    class MorphNetIntegration {
        network_regularizers
        structure_exporter
        cost_calculator
    }

    SlimExample --> Models: uses
    SlimExample --> MorphNetIntegration: integrates with
    Models --> MorphNetIntegration: regularized by
```

Sources: [examples/slim/BUILD:234-254](), [examples/slim/BUILD:750-799]()

### Using TF-Slim Example

The TF-Slim example leverages TensorFlow's Slim framework to define the base models and integrates MorphNet regularizers during the training process. The typical workflow involves:

1. Select a base model from TF-Slim's model zoo
2. Configure MorphNet regularization parameters
3. Train the model with the regularizer
4. Export the learned structure
5. Retrain a new model with the optimized structure

The Slim example provides several scripts for this workflow:
- `train_image_classifier.py` - For training with MorphNet regularization
- `eval_image_classifier.py` - For evaluating model performance
- `export_inference_graph.py` - For exporting the trained model

Sources: [examples/slim/BUILD:750-799]()

## Keras Example

The Keras example demonstrates applying MorphNet to various Keras models, including ResNet, MobileNet, DenseNet, and VGG, to optimize their structure during training.

### Components and Architecture

```mermaid
classDiagram
    class KerasExample {
        main.py
        model.py
        utils.py
    }

    class MorphNetModel {
        initialize_model()
        initialize_morphnet()
        initialize_training_instance()
        train()
        validate()
        export_model_config_with_inputs()
    }

    class BaseModels {
        ResNet50
        MobileNet
        VGG16
        DenseNet121
        ...
    }

    class MorphNetComponents {
        network_regularizers
        structure_exporter
    }

    KerasExample --> MorphNetModel: creates
    MorphNetModel --> BaseModels: uses
    MorphNetModel --> MorphNetComponents: integrates
```

Sources: [examples/keras/model.py:18-23](), [examples/keras/utils.py:16-68]()

### MorphNet Integration in Keras

The Keras example provides a clean interface for applying MorphNet to Keras models through the `MorphNetModel` class, which wraps the base model and adds MorphNet regularization. The regularization can target different resources (FLOPs, latency, model size) using different methods (Group Lasso, Gamma).

#### Key Files:

- `main.py` - Entry point script that handles command-line arguments and training workflow
- `model.py` - Contains the `MorphNetModel` class that integrates MorphNet with Keras models
- `utils.py` - Utility functions for model selection, training, and evaluation

Sources: [examples/keras/model.py](), [examples/keras/main.py](), [examples/keras/utils.py]()

### Using the Keras Example

To use the Keras example, you need to:

1. Select a base model from Keras applications
2. Configure MorphNet parameters:
   - Regularization algorithm (Group Lasso or Gamma)
   - Target cost (FLOPs, Latency, or Model Size)
   - Regularization strength
   - Threshold
3. Run training with MorphNet regularization
4. Export the optimized model structure

#### Example Command:

```
python main.py --base-model-name ResNet50 --morphnet-regularizer-algorithm GroupLasso --morphnet-target-cost FLOPs --morphnet-regularization-multiplier 1000.0
```

The example can be run with various configuration options through command-line arguments:

| Parameter | Description | Options |
|-----------|-------------|---------|
| base-model-name | Base model architecture | ResNet50, MobileNet, VGG16, etc. |
| morphnet-regularizer-algorithm | Regularization method | GroupLasso, Gamma |
| morphnet-target-cost | Resource constraint | FLOPs, Latency, ModelSize |
| morphnet-hardware | Hardware for latency estimates | V100, P100 |
| morphnet-regularizer-threshold | Threshold for pruning | Float value (default: 1e-2) |
| morphnet-regularization-multiplier | Regularization strength | Float value |

Sources: [examples/keras/main.py:19-117](), [examples/keras/README.md:60-111]()

## MorphNet Regularization Flow in Examples

```mermaid
flowchart TD
    subgraph "MorphNet Integration Flow"
        A["Create Network<br>TF-Slim/Keras Model"] --> B["Initialize Network Regularizer"]
        B --> C["Configure Regularization<br>Method and Target"]
        C --> D["Add Regularization Loss<br>to Training Objective"]
        D --> E["Train Model with<br>Regularization"]
        E --> F["Export Learned Structure<br>using StructureExporter"]
    end

    subgraph "Keras Implementation"
        K1["MorphNetModel.initialize_morphnet()"]
        K2["model.train()"]
        K3["model.export_model_config_with_inputs()"]
    end

    K1 -.- B
    K1 -.- C
    K2 -.- D
    K2 -.- E
    K3 -.- F
```

Sources: [examples/keras/model.py:107-182](), [examples/keras/model.py:317-351](), [examples/keras/model.py:388-398]()

## Example Outputs

Both examples export the learned network structure as JSON files that contain information about which neurons or filters should be kept or pruned. The output structure files map operation names to the number of "alive" neurons or filters.

### Example Output Format

```json
{
  "conv1_conv/Conv2D": 13,
  "conv2_block1_0_conv/Conv2D": 64,
  "conv2_block1_1_conv/Conv2D": 25,
  "conv2_block1_2_conv/Conv2D": 4,
  "conv2_block1_3_conv/Conv2D": 64,
  ...
}
```

This output shows the number of filters to keep for each layer in the network after MorphNet optimization.

Sources: [examples/keras/README.md:129-246]()

## Supported Models

The example implementations support a range of model architectures:

### Keras Example

| Model | Supported | Notes |
|-------|-----------|-------|
| ResNet | ✓ | ResNet50, ResNet101, ResNet152, ResNet50V2, ResNet101V2, ResNet152V2 |
| DenseNet | ✓ | DenseNet121, DenseNet169, DenseNet201 |
| MobileNet | ✓ | MobileNet, MobileNetV2 |
| VGG | ✓ | VGG16, VGG19 |
| Xception | ✓ | |
| Inception | ✗ | InceptionResNetV2, InceptionV3 |
| NASNet | ✗ | NASNetLarge, NASNetMobile |

### TF-Slim Example

Supports various models from the TF-Slim library, including:
- ResNet (V1, V2)
- Inception (V1, V2, V3, V4)
- MobileNet
- VGG
- NASNet

Sources: [examples/keras/README.md:329-328](), [examples/slim/BUILD:235-254]()

## Implementation Details

### Keras MorphNetModel Implementation

The `MorphNetModel` class in the Keras example encapsulates the integration between Keras models and MorphNet regularizers. Here's a breakdown of its core functionality:

1. **Initialization**: Creates a Keras model with the specified base architecture
2. **MorphNet Integration**: Adds MorphNet regularization to the model
3. **Training**: Provides methods for training with regularization and exporting results

#### Key Methods:

- `initialize_model()`: Creates the base model and adds necessary output layers
- `initialize_morphnet()`: Sets up the MorphNet regularizer with specified parameters
- `train()`: Trains the model with MorphNet regularization
- `export_model_config_with_inputs()`: Exports the learned structure to a JSON file

Sources: [examples/keras/model.py:82-98](), [examples/keras/model.py:107-182](), [examples/keras/model.py:317-351](), [examples/keras/model.py:388-398]()

### Multi-GPU Training Support

The Keras example includes support for multi-GPU training with a data parallelism approach:

```mermaid
flowchart TD
    subgraph "Multi-GPU Training"
        A["Batch of Training Data"] --> B["Split into N Mini-batches"]
        B --> C1["GPU 1"]
        B --> C2["GPU 2"]
        B --> C3["..."]
        B --> C4["GPU N"]
        C1 --> D["Average Gradients"]
        C2 --> D
        C3 --> D
        C4 --> D
        D --> E["Update Model Parameters"]
    end
```

Sources: [examples/keras/model.py:199-234](), [examples/keras/model.py:236-294]()

## Summary

The MorphNet examples demonstrate how to integrate the framework with both TF-Slim and Keras models to perform neural network structure learning. They provide a complete workflow from applying regularization to training models with the optimized structures.

Key takeaways:
- Examples are provided for both TF-Slim and Keras integration paths
- Various regularization methods and resource constraints can be configured
- The examples export the learned structure for creating optimized models
- Multi-GPU training is supported in the Keras example
- A wide range of model architectures are compatible with MorphNet

To get started with your own models, use the examples as templates and adapt them to your specific requirements.

---

