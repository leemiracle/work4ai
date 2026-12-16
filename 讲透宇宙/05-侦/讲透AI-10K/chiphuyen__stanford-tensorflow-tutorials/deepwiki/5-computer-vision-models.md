<!-- source: DeepWiki mcp.deepwiki.com · repo chiphuyen/stanford-tensorflow-tutorials · page 5 Computer Vision Models · fetched 2026-11-19 -->

# Computer Vision Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assignments/02_style_transfer/style_transfer.py](assignments/02_style_transfer/style_transfer.py)
- [assignments/02_style_transfer/utils.py](assignments/02_style_transfer/utils.py)
- [examples/07_convnet_mnist_starter.py](examples/07_convnet_mnist_starter.py)
- [examples/kernels.py](examples/kernels.py)

</details>



This page documents the computer vision models and techniques implemented in the Stanford TensorFlow Tutorials repository. The focus is on convolutional neural networks for image classification and neural style transfer for artistic image generation. For natural language processing models, see [Natural Language Processing Models](#4).

## Overview

The repository contains two primary computer vision implementations:

1. **Convolutional Neural Network (CNN) for MNIST digit classification** - A starter implementation demonstrating how to build, train, and evaluate a CNN for handwritten digit recognition
2. **Neural Style Transfer** - An implementation of the Gatys et al. paper "A Neural Algorithm of Artistic Style" that transfers the artistic style from one image to the content of another

Additionally, the repository includes a collection of image processing kernels that can be used for various computer vision tasks.

```mermaid
graph TD
    subgraph "Computer Vision Models"
        CNN["CNN for MNIST
        examples/07_convnet_mnist_starter.py"]
        StyleTransfer["Neural Style Transfer
        assignments/02_style_transfer/"]
        Kernels["Image Processing Kernels
        examples/kernels.py"]
    end
    
    CNN --> Inference["Model Inference
    conv_relu → maxpool → fully_connected"]
    CNN --> Training["Model Training
    train_one_epoch() → eval_once()"]
    
    StyleTransfer --> VGGModel["VGG-19 Model
    load_vgg.py"]
    StyleTransfer --> Optimization["Image Optimization
    content_loss + style_loss"]
    
    Kernels --> BlurFilters["Blur Filters"]
    Kernels --> EdgeFilters["Edge Detection Filters"]
    Kernels --> SharpenFilters["Sharpen Filters"]
    Kernels --> SobelFilters["Sobel Filters"]
    Kernels --> EmbossFilters["Emboss Filters"]
```

Sources: [examples/07_convnet_mnist_starter.py](), [assignments/02_style_transfer/style_transfer.py](), [examples/kernels.py]()

## Convolutional Neural Network for MNIST

The MNIST CNN implementation demonstrates how to build a convolutional neural network for classifying handwritten digits from the MNIST dataset.

### Architecture and Components

```mermaid
flowchart TD
    subgraph "ConvNet Class Architecture"
        Input["Input Layer
        28x28x1 images"]
        Conv1["Convolutional Layers
        conv_relu()"]
        Pool["Max Pooling Layers
        maxpool()"]
        FC["Fully Connected Layers
        fully_connected()"]
        Output["Output Layer
        10 classes (digits 0-9)"]
    end
    
    Input --> Conv1
    Conv1 --> Pool
    Pool --> FC
    FC --> Output
    
    subgraph "Training Pipeline"
        GetData["get_data()
        MNIST dataset loading"]
        Build["build()
        Construct computation graph"]
        Train["train()
        n_epochs training"]
        TrainEpoch["train_one_epoch()
        Single epoch training"]
        Eval["eval_once()
        Model evaluation"]
    end
    
    GetData --> Build
    Build --> Train
    Train --> TrainEpoch
    TrainEpoch --> Eval
    Eval --> TrainEpoch
```

Sources: [examples/07_convnet_mnist_starter.py:41-183]()

### Key Functions

The CNN implementation relies on three main building block functions:

1. **`conv_relu`** - Applies convolution followed by ReLU activation
```
def conv_relu(inputs, filters, k_size, stride, padding, scope_name):
    # Convolution + ReLU implementation
```
Sources: [examples/07_convnet_mnist_starter.py:16-23]()

2. **`maxpool`** - Performs max pooling operation
```
def maxpool(inputs, ksize, stride, padding='VALID', scope_name='pool'):
    # Max pooling implementation
```
Sources: [examples/07_convnet_mnist_starter.py:25-30]()

3. **`fully_connected`** - Creates fully connected layer
```
def fully_connected(inputs, out_dim, scope_name='fc'):
    # Fully connected layer implementation
```
Sources: [examples/07_convnet_mnist_starter.py:32-39]()

### Training Process

The training process follows these steps:

1. Get the MNIST data using the `get_data()` method
2. Build the model architecture using the `inference()` method
3. Define loss function using the `loss()` method
4. Define optimization algorithm using the `optimize()` method
5. Train the model for specified number of epochs using the `train()` method, which alternates between:
   - Training one epoch with `train_one_epoch()`
   - Evaluating model performance with `eval_once()`

The model uses TensorFlow's dataset API to efficiently handle the MNIST data, as seen in the `get_data()` method.

Sources: [examples/07_convnet_mnist_starter.py:52-63](), [examples/07_convnet_mnist_starter.py:127-162](), [examples/07_convnet_mnist_starter.py:163-183]()

## Neural Style Transfer

The Neural Style Transfer implementation follows the approach described in "A Neural Algorithm of Artistic Style" by Gatys et al. (2016). It uses a pre-trained VGG-19 model to transfer the style from one image to the content of another.

### Architecture and Components

```mermaid
graph TD
    subgraph "StyleTransfer Class Components"
        Input["Input Images
        Content and Style"]
        VGG["VGG-19 Model
        Pre-trained layers"]
        Loss["Loss Functions
        Content + Style"]
        Optimize["Optimization Process
        Minimize total loss"]
        Output["Generated Image
        Stylized content"]
    end
    
    Input --> VGG
    VGG --> Loss
    Loss --> Optimize
    Optimize --> Output
    
    subgraph "Loss Calculation"
        ContentFeatures["Content Features
        VGG intermediate layer"]
        StyleFeatures["Style Features
        Multiple VGG layers"]
        GramMatrix["Gram Matrix
        _gram_matrix()"]
        ContentLoss["Content Loss
        _content_loss()"]
        StyleLoss["Style Loss
        _style_loss()"]
        TotalLoss["Total Loss
        content_w * content_loss + style_w * style_loss"]
    end
    
    ContentFeatures --> ContentLoss
    StyleFeatures --> GramMatrix
    GramMatrix --> StyleLoss
    ContentLoss --> TotalLoss
    StyleLoss --> TotalLoss
```

Sources: [assignments/02_style_transfer/style_transfer.py:25-169]()

### Key Methods and Workflow

The `StyleTransfer` class includes these important methods:

1. **Initialization and setup**
   - `__init__()` - Initializes with content and style images
   - `create_input()` - Creates a variable for the generated image
   - `load_vgg()` - Loads the pre-trained VGG-19 model
   
2. **Loss functions**
   - `_content_loss()` - Calculates content loss between generated and content images
   - `_gram_matrix()` - Creates gram matrix for style representation
   - `_single_style_loss()` - Calculates style loss at a particular layer
   - `_style_loss()` - Calculates total style loss across all style layers
   - `losses()` - Combines content and style losses with weights

3. **Optimization and training**
   - `optimize()` - Creates optimizer to minimize total loss
   - `build()` - Builds the complete computational graph
   - `train()` - Runs the optimization process for specified iterations

The workflow proceeds as follows:
1. Load content and style images
2. Generate initial noise image
3. Feed images through VGG-19 network to extract features
4. Calculate content and style losses
5. Update generated image to minimize total loss
6. Repeat until satisfied with the result

Sources: [assignments/02_style_transfer/style_transfer.py:25-227]()

### Utility Functions

The implementation includes several utility functions in `utils.py`:

| Function | Purpose |
|----------|---------|
| `download()` | Downloads pre-trained VGG-19 model |
| `get_resized_image()` | Resizes input images to desired dimensions |
| `generate_noise_image()` | Creates initial noise image for optimization |
| `save_image()` | Saves generated image to disk |
| `safe_mkdir()` | Creates directory if it doesn't exist |

Sources: [assignments/02_style_transfer/utils.py:20-61]()

## Image Processing Kernels

The repository includes a collection of image processing kernels defined in `kernels.py`. These kernels are TensorFlow constants that can be used for various image manipulation tasks or as part of convolutional layers.

### Types of Kernels

```mermaid
graph TD
    Kernels["Image Processing Kernels
    examples/kernels.py"] --> Formats["Format Types"]
    Formats --> RGB["RGB Format
    3-channel images"]
    Formats --> Grayscale["Grayscale Format
    1-channel images"]
    
    Kernels --> Operations["Kernel Operations"]
    Operations --> Blur["Blur Kernels
    BLUR_FILTER, BLUR_FILTER_RGB"]
    Operations --> Sharpen["Sharpen Kernels
    SHARPEN_FILTER, SHARPEN_FILTER_RGB"]
    Operations --> Edge["Edge Detection
    EDGE_FILTER, EDGE_FILTER_RGB"]
    Operations --> Sobel["Sobel Gradients
    TOP_SOBEL, TOP_SOBEL_RGB"]
    Operations --> Emboss["Emboss Effect
    EMBOSS_FILTER, EMBOSS_FILTER_RGB"]
```

Sources: [examples/kernels.py]()

### Kernel Definitions

The following table shows the available kernels and their purposes:

| Kernel Name | Dimensions | Purpose |
|-------------|------------|---------|
| `BLUR_FILTER_RGB` | 3×3×3×3 | Gaussian blur for RGB images |
| `BLUR_FILTER` | 3×3×1×1 | Gaussian blur for grayscale images |
| `SHARPEN_FILTER_RGB` | 3×3×3×3 | Sharpening filter for RGB images |
| `SHARPEN_FILTER` | 3×3×1×1 | Sharpening filter for grayscale images |
| `EDGE_FILTER_RGB` | 3×3×3×3 | Edge detection for RGB images |
| `EDGE_FILTER` | 3×3×1×1 | Edge detection for grayscale images |
| `TOP_SOBEL_RGB` | 3×3×3×3 | Sobel filter for horizontal edges in RGB images |
| `TOP_SOBEL` | 3×3×1×1 | Sobel filter for horizontal edges in grayscale |
| `EMBOSS_FILTER_RGB` | 3×3×3×3 | Emboss effect for RGB images |
| `EMBOSS_FILTER` | 3×3×1×1 | Emboss effect for grayscale images |

These kernels can be used with TensorFlow's `tf.nn.conv2d` function to apply the filters to images.

Sources: [examples/kernels.py:15-120]()

## Integration with TensorFlow

Both the CNN and Neural Style Transfer implementations follow similar patterns for integration with TensorFlow:

1. **Graph Construction**
   - Define placeholders or variables for inputs
   - Build the computational graph using TensorFlow operations
   - Define loss functions and optimizers

2. **Training Loop**
   - Initialize variables
   - Feed data through the graph
   - Apply gradient updates
   - Save checkpoints periodically

3. **Evaluation**
   - Restore model checkpoints
   - Run inference on test data
   - Compute metrics or generate outputs

### Common TensorFlow Patterns

Both implementations make use of these TensorFlow features:

- TensorFlow variables for model parameters
- TensorFlow sessions for executing computations
- TensorFlow optimizers (particularly Adam optimizer)
- TensorFlow's checkpoint system for saving and restoring models
- TensorBoard for visualization and monitoring

Sources: [examples/07_convnet_mnist_starter.py:163-183](), [assignments/02_style_transfer/style_transfer.py:177-226]()

## Conclusion

The computer vision models in the Stanford TensorFlow Tutorials repository demonstrate important techniques in image processing and deep learning. The CNN implementation shows how to build a basic image classifier, while the Neural Style Transfer implementation demonstrates a more complex application combining features from multiple images. The included kernels provide additional tools for image preprocessing and feature extraction.

These implementations serve as educational examples but can also be extended for more complex computer vision tasks.

---

