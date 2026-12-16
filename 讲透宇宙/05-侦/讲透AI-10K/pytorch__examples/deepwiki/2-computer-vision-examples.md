<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/examples · page 2 Computer Vision Examples · fetched 2026-11-19 -->

# Computer Vision Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dcgan/README.md](dcgan/README.md)
- [fast_neural_style/README.md](fast_neural_style/README.md)
- [fast_neural_style/neural_style/neural_style.py](fast_neural_style/neural_style/neural_style.py)
- [imagenet/README.md](imagenet/README.md)
- [imagenet/main.py](imagenet/main.py)
- [legacy/snli/train.py](legacy/snli/train.py)
- [mnist/main.py](mnist/main.py)
- [mnist_hogwild/main.py](mnist_hogwild/main.py)
- [mnist_hogwild/train.py](mnist_hogwild/train.py)
- [super_resolution/README.md](super_resolution/README.md)
- [super_resolution/main.py](super_resolution/main.py)
- [vae/README.md](vae/README.md)
- [vae/main.py](vae/main.py)

</details>



This page provides an overview of the computer vision examples in the PyTorch Examples repository. These examples demonstrate implementation patterns for image classification, enhancement, and transformation tasks using PyTorch. For generative models that process images, see [Generative Models](#4).

## Overview of Computer Vision Examples

The PyTorch Examples repository includes several computer vision implementations that serve as reference implementations for common tasks. These examples demonstrate best practices for model structure, training loops, dataset handling, and evaluation metrics.

```mermaid
graph TD
    subgraph "Computer Vision Examples"
        ImgClass["Image Classification"] --> ImageNet["ImageNet Classification"]
        ImgClass --> MNIST["MNIST Classification"]
        ImgClass --> MNISTHogwild["MNIST Hogwild! \n(Parallel Training)"]
        
        ImgEnhance["Image Enhancement"] --> SuperRes["Super Resolution"]
        ImgEnhance --> NST["Neural Style Transfer"]
    end
    
    ImageNet --> ResNet["ResNet, AlexNet, VGG, etc."]
    MNIST --> ConvNet["Simple Convolutional Network"]
    MNISTHogwild --> ParallelTraining["Multi-Process Training"]
    SuperRes --> ESPCN["Efficient Sub-Pixel CNN"]
    NST --> VGGFeatures["VGG Feature Extraction"]
```

Sources: [imagenet/main.py](), [mnist/main.py](), [mnist_hogwild/main.py](), [super_resolution/main.py](), [fast_neural_style/neural_style/neural_style.py]()

## Image Classification Examples

### ImageNet Classification

The ImageNet example demonstrates training image classification models on the ImageNet dataset. It supports various architectures including ResNet, AlexNet, VGG, and more recent models like EfficientNet and Vision Transformers.

#### Key Features

- Supports many model architectures from `torchvision.models`
- Multi-GPU and distributed training with `DistributedDataParallel`
- Learning rate scheduling and checkpointing
- Performance tracking with top-1 and top-5 accuracy metrics

```mermaid
graph TD
    subgraph "ImageNet Training Pipeline"
        DataLoading["Data Loading"] --> ModelInit["Model Initialization"]
        ModelInit --> Training["Training Loop"]
        Training --> Validation["Validation"]
        Validation --> Checkpoint["Checkpointing"]
        
        DataLoading --> |"transforms.Compose"| Transforms["Image Transformations"]
        Transforms --> |"RandomResizedCrop\nRandomHorizontalFlip"| TrainAugmentation["Training Augmentation"]
        Transforms --> |"Resize\nCenterCrop"| ValPreprocessing["Validation Preprocessing"]
        
        ModelInit --> |"models.__dict__[args.arch]()"| Architecture["Model Architecture"]
        Architecture --> |"DataParallel or DDP"| ParallelModel["Parallel Model"]
    end
```

Sources: [imagenet/main.py:1-200](), [imagenet/main.py:200-301](), [imagenet/README.md]()

#### Usage Example

The ImageNet example can be run with various architectures and configuration options:

```bash
# Basic training
python main.py -a resnet18 /path/to/imagenet

# Distributed training
python main.py -a resnet50 --dist-url 'tcp://127.0.0.1:FREEPORT' --dist-backend 'nccl' --multiprocessing-distributed --world-size 1 --rank 0 /path/to/imagenet
```

The script supports numerous parameters for customizing training:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `-a, --arch` | Model architecture (e.g., resnet18, alexnet) | resnet18 |
| `--epochs` | Number of training epochs | 90 |
| `--batch-size` | Mini-batch size | 256 |
| `--lr` | Initial learning rate | 0.1 |
| `--momentum` | SGD momentum | 0.9 |
| `--weight-decay` | Weight decay | 1e-4 |
| `--pretrained` | Use pre-trained model | False |
| `--resume` | Resume from checkpoint | None |

Sources: [imagenet/main.py:28-79](), [imagenet/README.md:13-102]()

### MNIST Classification

The MNIST example provides a simpler implementation for digit classification using a convolutional neural network.

#### Model Architecture

```mermaid
graph LR
    subgraph "MNIST CNN Architecture"
        Input["Input (1x28x28)"] --> Conv1["Conv2d(1, 32, 3, 1)"]
        Conv1 --> ReLU1["ReLU"]
        ReLU1 --> Conv2["Conv2d(32, 64, 3, 1)"]
        Conv2 --> ReLU2["ReLU"]
        ReLU2 --> MaxPool["MaxPool2d(2)"]
        MaxPool --> Dropout1["Dropout(0.25)"]
        Dropout1 --> Flatten["Flatten"]
        Flatten --> FC1["Linear(9216, 128)"]
        FC1 --> ReLU3["ReLU"]
        ReLU3 --> Dropout2["Dropout(0.5)"]
        Dropout2 --> FC2["Linear(128, 10)"]
        FC2 --> LogSoftmax["LogSoftmax"]
    end
```

Sources: [mnist/main.py:10-33]()

#### Training Process

The MNIST example follows a standard training procedure:

1. Data loading with normalization (mean=0.1307, std=0.3081)
2. Model initialization and optimizer setup (Adadelta)
3. Training loop with learning rate scheduling
4. Evaluation on test set

```mermaid
graph TD
    subgraph "MNIST Training Flow"
        DataPrep["Data Preparation"] --> Training["Training Loop"]
        Training --> Evaluation["Test Evaluation"]
        
        DataPrep --> |"transforms.ToTensor()\ntransforms.Normalize"| Normalize["Normalization"]
        Training --> |"model.train()"| ForwardPass["Forward Pass"]
        ForwardPass --> Loss["NLL Loss"]
        Loss --> Backward["Backward Pass"]
        Backward --> Optimize["Optimizer Step"]
        
        Evaluation --> |"model.eval()"| TestDataPass["Test Data Pass"]
        TestDataPass --> Metrics["Accuracy Calculation"]
    end
```

Sources: [mnist/main.py:36-70](), [mnist/main.py:72-97]()

### MNIST Hogwild Parallel Training

The MNIST Hogwild example demonstrates asynchronous SGD using shared memory between multiple processes.

```mermaid
graph TD
    subgraph "Hogwild Parallel Training"
        Model["Shared Model"] --> |"share_memory()"| SharedMemory["Shared Memory"]
        SharedMemory --> Process1["Training Process 1"]
        SharedMemory --> Process2["Training Process 2"]
        SharedMemory --> ProcessN["Training Process N..."]
        
        Process1 --> |"Update Weights"| SharedMemory
        Process2 --> |"Update Weights"| SharedMemory 
        ProcessN --> |"Update Weights"| SharedMemory
        
        SharedMemory --> Evaluation["Model Evaluation"]
    end
```

Sources: [mnist_hogwild/main.py:39-106](), [mnist_hogwild/train.py:1-57]()

## Image Enhancement Examples

### Super Resolution

The Super Resolution example implements the efficient sub-pixel CNN described in the paper "Real-Time Single Image and Video Super-Resolution Using an Efficient Sub-Pixel Convolutional Neural Network" by Shi et al.

```mermaid
graph TD
    subgraph "Super Resolution Pipeline"
        Input["Low-Res Input"] --> Feature["Feature Extraction"]
        Feature --> Upscale["Sub-Pixel Upscaling"]
        Upscale --> Output["High-Res Output"]
        
        Training["Training"] --> |"MSE Loss"| LossCalc["Loss Calculation"]
        LossCalc --> Optimization["Adam Optimizer"]
        
        Evaluation["Evaluation"] --> |"PSNR Metric"| PerformanceMeasure["Performance Measurement"]
    end
```

Sources: [super_resolution/main.py:1-93](), [super_resolution/README.md:1-36]()

### Neural Style Transfer

The Neural Style Transfer example enables applying the artistic style from one image to the content of another using deep neural networks.

```mermaid
graph TD
    subgraph "Neural Style Transfer"
        StyleImg["Style Image"] --> |"VGG Features"| StyleFeatures["Style Features"]
        ContentImg["Content Image"] --> |"VGG Features"| ContentFeatures["Content Features"]
        
        StyleFeatures --> |"Gram Matrices"| StyleRepresentation["Style Representation"]
        
        TransformerNet["Transformer Network"] --> GeneratedImg["Generated Image"]
        GeneratedImg --> |"VGG Features"| GenFeatures["Generated Features"]
        
        GenFeatures --> |"Compare with ContentFeatures"| ContentLoss["Content Loss"]
        GenFeatures --> |"Compare with StyleRepresentation"| StyleLoss["Style Loss"]
        
        ContentLoss --> TotalLoss["Total Loss"]
        StyleLoss --> TotalLoss
        TotalLoss --> Optimization["Optimizer"]
        Optimization --> TransformerNet
    end
```

Sources: [fast_neural_style/neural_style/neural_style.py:31-125](), [fast_neural_style/README.md:1-67]()

## Common Patterns and Components

### Data Loading and Transformation

Most computer vision examples follow a similar pattern for data loading:

```mermaid
graph LR
    subgraph "Data Pipeline"
        DataSource["Dataset Source"] --> Transforms["Image Transforms"]
        Transforms --> DataLoader["DataLoader"]
        DataLoader --> BatchIterator["Batch Iterator"]
        
        Transforms --> |"Compose"| Operations["Transform Operations"]
        Operations --> |"Training"| TrainAug["Random Augmentations"]
        Operations --> |"Validation"| ValAug["Deterministic Transforms"]
    end
```

Common transformation patterns include:

| Phase | Common Transforms |
|-------|------------------|
| Training | RandomResizedCrop, RandomHorizontalFlip, ColorJitter, ToTensor, Normalize |
| Validation | Resize, CenterCrop, ToTensor, Normalize |

Sources: [imagenet/main.py:228-270](), [mnist/main.py:119-128](), [super_resolution/main.py:42-46]()

### Training Loop Structure

Most examples implement a consistent training loop pattern:

```mermaid
graph TD
    subgraph "Standard Training Loop"
        ModelMode["model.train()"] --> ZeroGrad["optimizer.zero_grad()"]
        ZeroGrad --> Forward["Forward Pass"]
        Forward --> LossCalc["Loss Calculation"]
        LossCalc --> Backward["loss.backward()"]
        Backward --> OptStep["optimizer.step()"]
        OptStep --> Metrics["Metrics Tracking"]
    end
    
    subgraph "Evaluation Loop"
        EvalMode["model.eval()"] --> NoGrad["torch.no_grad()"]
        NoGrad --> EvalForward["Forward Pass"]
        EvalForward --> EvalMetrics["Evaluation Metrics"]
    end
```

This pattern enables consistent progress tracking and checkpointing across examples.

Sources: [imagenet/main.py:304-347](), [mnist/main.py:36-69](), [vae/main.py:93-112]()

### Model Distribution Strategies

The ImageNet example in particular demonstrates several distribution strategies:

| Strategy | Implementation | Use Case |
|----------|---------------|----------|
| Single GPU | `model.cuda(args.gpu)` | Basic acceleration |
| DataParallel | `torch.nn.DataParallel(model)` | Single-node multi-GPU |
| DistributedDataParallel | `torch.nn.parallel.DistributedDataParallel(model)` | Multi-node training |
| Hogwild! | `model.share_memory()` with multiprocessing | Asynchronous SGD |

Sources: [imagenet/main.py:150-183](), [mnist_hogwild/main.py:86-99]()

## Summary

The computer vision examples in the PyTorch repository demonstrate implementation patterns for common computer vision tasks. They provide reference implementations for image classification (ImageNet, MNIST), image enhancement (Super Resolution), and style transfer (Neural Style Transfer).

These examples follow consistent patterns for:
- Model definition
- Data loading and transformation
- Training and evaluation loops
- Multi-GPU and distributed training
- Metrics tracking and model checkpointing

For more detailed information on specific examples, refer to the individual example pages:
- [ImageNet Classification](#2.1)
- [MNIST Classification](#2.2)
- [Super Resolution](#2.3)
- [Neural Style Transfer](#2.4)

---

