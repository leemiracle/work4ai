# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main_python.yml](.github/workflows/main_python.yml)
- [README.md](README.md)
- [dcgan/main.py](dcgan/main.py)
- [dcgan/requirements.txt](dcgan/requirements.txt)
- [gat/requirements.txt](gat/requirements.txt)
- [gcn/requirements.txt](gcn/requirements.txt)
- [imagenet/requirements.txt](imagenet/requirements.txt)
- [language_translation/README.md](language_translation/README.md)
- [language_translation/main.py](language_translation/main.py)
- [language_translation/requirements.txt](language_translation/requirements.txt)
- [language_translation/src/data.py](language_translation/src/data.py)
- [language_translation/src/model.py](language_translation/src/model.py)
- [mnist/requirements.txt](mnist/requirements.txt)
- [mnist_forward_forward/requirements.txt](mnist_forward_forward/requirements.txt)
- [mnist_hogwild/requirements.txt](mnist_hogwild/requirements.txt)
- [mnist_rnn/requirements.txt](mnist_rnn/requirements.txt)
- [run_python_examples.sh](run_python_examples.sh)
- [siamese_network/README.md](siamese_network/README.md)
- [siamese_network/main.py](siamese_network/main.py)
- [siamese_network/requirements.txt](siamese_network/requirements.txt)

</details>



The PyTorch Examples repository is a collection of concise, high-quality examples that demonstrate how to use PyTorch for various machine learning tasks. It serves as a reference resource for developers looking to implement specific models or techniques in PyTorch.

For information about how to contribute new examples, see the [Contributing](#9) page.

## Purpose and Scope

This repository contains standalone examples that are:
- Brief and focused on demonstrating specific techniques
- Written with minimal dependencies
- Well-documented and easy to understand
- Substantially different from each other to cover a wide range of use cases

The examples span multiple domains including computer vision, natural language processing, reinforcement learning, generative models, and distributed training, providing a comprehensive overview of PyTorch's capabilities.

Sources: [README.md:7-13]()

## Repository Organization

The examples are organized by domain and application type, with each example residing in its own directory. Most examples follow a common structure:

| File | Purpose |
| ---- | ------- |
| `main.py` | Primary implementation with model definition, training, and evaluation code |
| `README.md` | Documentation explaining the example and how to run it |
| `requirements.txt` | Dependencies required beyond PyTorch itself |

### Example Categories

```mermaid
graph TD
    PyTorch["PyTorch Examples Repository"] --> CV["Computer Vision Examples"]
    PyTorch --> NLP["Natural Language Processing Examples"]
    PyTorch --> RL["Reinforcement Learning Examples"]
    PyTorch --> GEN["Generative Models"]
    PyTorch --> DIST["Distributed Training"]
    PyTorch --> CPP["C++ Frontend Examples"]
    PyTorch --> GNN["Graph Neural Networks"]
    
    CV --> ImageNet["ImageNet Classification (imagenet/)"]
    CV --> MNIST["MNIST Classification (mnist/)"]
    CV --> SuperRes["Super Resolution (super_resolution/)"]
    CV --> NST["Neural Style Transfer (fast_neural_style/)"]
    CV --> SiameseNet["Siamese Network (siamese_network/)"]
    
    NLP --> WLM["Word Language Model (word_language_model/)"]
    NLP --> LT["Language Translation (language_translation/)"]
    NLP --> SNLI["SNLI Classification (snli/)"]
    
    RL --> AC["Actor-Critic (reinforcement_learning/actor_critic.py)"]
    RL --> REINFORCE["REINFORCE (reinforcement_learning/reinforce.py)"]
    
    GEN --> VAE["Variational Autoencoder (vae/)"]
    GEN --> DCGAN["Deep Convolutional GAN (dcgan/)"]
    
    DIST --> DDP["DistributedDataParallel"]
    DIST --> RPC["Remote Procedure Call"]
    DIST --> FSDP["Fully Sharded Data Parallel"]
    
    GNN --> GCN["Graph Convolutional Networks (gcn/)"]
    GNN --> GAT["Graph Attention Networks (gat/)"]
```

Sources: [README.md:16-33](), [run_python_examples.sh:33-158]()

## Testing and Running Examples

The repository includes comprehensive testing infrastructure to ensure examples remain functional. The main entry point is the `run_python_examples.sh` script, which executes each example with minimal epochs to verify functionality.

```mermaid
graph TD
    RunScripts["Run Scripts"] --> Python["run_python_examples.sh"]
    RunScripts --> CPP["run_cpp_examples.sh"]
    RunScripts --> Dist["run_distributed_examples.sh"]
    
    Python --> ExampleFuncs["Example Functions"]
    ExampleFuncs --> DCGAN["dcgan()"]
    ExampleFuncs --> MNIST["mnist()"]
    ExampleFuncs --> VAE["vae()"]
    ExampleFuncs --> RL["reinforcement_learning()"]
    ExampleFuncs --> IMAGENET["imagenet()"]
    
    Python --> RunAll["run_all()"]
    RunAll --> ExampleFuncs
    
    CI["CI/CD Workflows"] --> Python
    CI --> CPP
    CI --> Dist
```

Each example function in `run_python_examples.sh` executes the corresponding example with appropriate parameters. For instance, the DCGAN example is run with:

```bash
python main.py --dataset fake $CUDA_FLAG --mps --dry-run
```

where `$CUDA_FLAG` is set to `--cuda` if CUDA is available, and `--dry-run` indicates a single training cycle to verify functionality.

Sources: [run_python_examples.sh:33-148](), [.github/workflows/main_python.yml:1-42]()

## Common Model Architectures

The repository demonstrates a wide variety of model architectures across different domains:

```mermaid
graph TD
    Models["Model Architectures"] --> CNN["Convolutional Neural Networks"]
    Models --> RNN["Recurrent Neural Networks"]
    Models --> TF["Transformer Models"]
    Models --> GAN["Generative Adversarial Networks"]
    Models --> AE["Autoencoders"]
    Models --> PGM["Policy Gradient Methods"]
    Models --> SNN["Siamese Networks"]
    
    CNN --> MNIST_Net["MNIST Network"]
    CNN --> ImagenetModels["ImageNet Models (ResNet, AlexNet, VGG)"]
    CNN --> SuperRes["Super Resolution Network"]
    
    RNN --> LSTM["LSTM (word_language_model)"]
    RNN --> GRU["GRU (word_language_model)"]
    
    TF --> Translator["Translator (language_translation/src/model.py:28-98)"]
    
    GAN --> DCGAN_G["Generator (dcgan/main.py:133-165)"]
    GAN --> DCGAN_D["Discriminator (dcgan/main.py:175-206)"]
    
    AE --> VAE_Model["VAE Model"]
    
    PGM --> AC_Model["Actor-Critic Model"]
    PGM --> REINFORCEModel["REINFORCE Model"]
    
    SNN --> SiameseNetwork["SiameseNetwork (siamese_network/main.py:16-78)"]
```

Sources: [dcgan/main.py:133-206](), [siamese_network/main.py:16-78](), [language_translation/src/model.py:28-98]()

## Example Implementations

### DCGAN

The DCGAN example (`dcgan/main.py`) implements a Deep Convolutional Generative Adversarial Network with a Generator that transforms random noise into images and a Discriminator that distinguishes between real and generated images.

Key components include:
- `Generator` class: Transforms latent vectors into images using transposed convolutions
- `Discriminator` class: Classifies images as real or fake using convolutional layers
- Training loop that alternates between optimizing the discriminator and generator

```python
# Generator architecture
self.main = nn.Sequential(
    # input is Z, going into a convolution
    nn.ConvTranspose2d(nz, ngf * 8, 4, 1, 0, bias=False),
    nn.BatchNorm2d(ngf * 8),
    nn.ReLU(True),
    # state size. (ngf*8) x 4 x 4
    nn.ConvTranspose2d(ngf * 8, ngf * 4, 4, 2, 1, bias=False),
    nn.BatchNorm2d(ngf * 4),
    nn.ReLU(True),
    # Additional layers omitted for brevity
)
```

Sources: [dcgan/main.py:33-284]()

### Siamese Network

The Siamese Network example (`siamese_network/main.py`) implements a network architecture for comparing image similarity, particularly useful for tasks like face recognition or signature verification.

Key components include:
- `SiameseNetwork` class: Uses shared weights to process two input images and compare their features
- `APP_MATCHER` dataset: Creates training pairs of similar/dissimilar MNIST images
- Training loop that optimizes for binary classification (same/different class)

```python
def forward(self, input1, input2):
    # get two images' features
    output1 = self.forward_once(input1)
    output2 = self.forward_once(input2)

    # concatenate both images' features
    output = torch.cat((output1, output2), 1)

    # pass the concatenation to the linear layers
    output = self.fc(output)

    # pass the out of the linear layers to sigmoid layer
    output = self.sigmoid(output)
    
    return output
```

Sources: [siamese_network/main.py:16-78](), [siamese_network/main.py:190-209]()

### Language Translation

The Language Translation example (`language_translation/main.py`) implements a Transformer-based neural machine translation system.

Key components include:
- `Translator` class: Implements encoder-decoder architecture with self-attention
- `PositionalEncoding` class: Adds position information to token embeddings
- Training/inference loops that handle sequence generation

```python
def forward(self, src, trg, src_mask, tgt_mask, src_padding_mask, tgt_padding_mask, memory_key_padding_mask):
    src_emb = self.pos_enc(self.src_embedding(src))
    tgt_emb = self.pos_enc(self.tgt_embedding(trg))

    outs = self.transformer(
        src_emb,
        tgt_emb,
        src_mask,
        tgt_mask,
        None,
        src_padding_mask,
        tgt_padding_mask,
        memory_key_padding_mask
    )

    return self.ff(outs)
```

Sources: [language_translation/main.py:1-307](), [language_translation/src/model.py:28-98]()

## Common Data Flow Pattern

Most examples follow a similar data flow pattern, though with variations specific to their domain:

```mermaid
graph LR
    Data["Data Loading"] --> Transform["Transformations"]
    Transform --> DataLoader["DataLoader"]
    DataLoader --> Model["Model"]
    Model --> Loss["Loss Function"]
    Loss --> Optimizer["Optimizer"]
    Optimizer --> Model
    
    subgraph Training Loop
        DataLoader --> Batch["Batch Processing"]
        Batch --> Forward["Forward Pass"]
        Forward --> Loss
        Loss --> Backward["Backward Pass"]
        Backward --> Optimizer
        Optimizer --> Update["Parameter Update"]
    end
    
    subgraph Distributed Training
        Model --> DDP["DistributedDataParallel Wrapper"]
        DDP --> GradSync["Gradient Synchronization"]
        GradSync --> Optimizer
    end
```

For the DCGAN example, the data flow involves alternating between training the discriminator on real and fake images, and then training the generator to produce more realistic images:

```
1. Load a batch of real images
2. Train discriminator on real images (target = real)
3. Generate fake images from random noise
4. Train discriminator on fake images (target = fake)
5. Train generator with fake images (target = real)
6. Update both networks and repeat
```

Sources: [dcgan/main.py:228-283](), [siamese_network/main.py:190-235](), [language_translation/main.py:109-150]()

## Getting Started

To run a specific example, navigate to its directory and execute the main script with appropriate arguments. Most examples include a `requirements.txt` file listing the dependencies beyond PyTorch itself.

```bash
# Clone the repository
git clone https://github.com/pytorch/examples

# Navigate to an example directory
cd examples/mnist

# Install dependencies
pip install -r requirements.txt

# Run the example
python main.py
```

The repository is continuously tested through GitHub Actions workflows to ensure all examples remain functional with the latest PyTorch release.

Sources: [mnist/requirements.txt:1-3](), [dcgan/requirements.txt:1-4](), [.github/workflows/main_python.yml:1-42]()

---

# Page: Computer Vision Examples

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

# Page: ImageNet Classification

# ImageNet Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imagenet/README.md](imagenet/README.md)
- [imagenet/main.py](imagenet/main.py)

</details>



## Purpose and Scope

This document describes the ImageNet classification example in the PyTorch Examples repository. It covers the system for training popular deep learning models (such as ResNet, AlexNet, and VGG) on the ImageNet dataset. The focus is on the implementation details, data preprocessing, model architectures, distributed training capabilities, and evaluation metrics.

For information about other Computer Vision examples like MNIST classification, see [MNIST Classification](#2.2).

Sources: [imagenet/README.md:1-3]()

## System Overview

The ImageNet classification example provides a complete implementation for training and evaluating image classification models on the ImageNet dataset. It supports various model architectures, single and multi-GPU training, distributed training across multiple nodes, and comprehensive performance tracking.

```mermaid
flowchart TD
    data[/"ImageNet Dataset"/] --> preprocess["Data Preprocessing & Augmentation"]
    preprocess --> dataloader["DataLoader (train_loader/val_loader)"]
    dataloader --> training["Training Loop (train())"]
    dataloader --> validation["Validation Loop (validate())"]
    
    modelarch["Model Architecture Selection (models.__dict__)"] --> model["Neural Network Model"]
    
    training --> model
    model --> loss["Loss Calculation (CrossEntropyLoss)"]
    loss --> backprop["Backpropagation"]
    backprop --> optimizer["Optimizer (SGD)"]
    optimizer --> scheduler["Learning Rate Scheduler (StepLR)"]
    scheduler --> model
    
    validation --> model
    model --> metrics["Performance Metrics (Acc@1, Acc@5)"]
    metrics --> checkpoint["Model Checkpointing (save_checkpoint())"]
    
    subgraph "Distributed Training Support"
        distInit["DistributedDataParallel Initialization"]
        distSampler["DistributedSampler"]
        gradSync["Gradient Synchronization"]
    end
    
    distInit --> model
    distSampler --> dataloader
    model --> gradSync
```

Sources: [imagenet/main.py:84-123](), [imagenet/main.py:126-184](), [imagenet/main.py:304-347](), [imagenet/main.py:350-409]()

## Core Components

### Model Architecture

The example supports a wide range of model architectures from torchvision, with the model selection handled through command-line arguments:

```mermaid
graph TD
    modelSelection["Model Selection (args.arch)"] --> pretrained{"Pretrained?"}
    pretrained -->|"Yes"| pretrainedModel["models.__dict__[args.arch](pretrained=True)"]
    pretrained -->|"No"| newModel["models.__dict__[args.arch]()"]
    
    pretrainedModel --> device{"Device Type"}
    newModel --> device
    
    device -->|"Distributed"| ddp["DistributedDataParallel Wrapper"]
    device -->|"Single GPU"| cuda["model.cuda()"]
    device -->|"Multiple GPUs\n(non-distributed)"| dataParallel["DataParallel Wrapper"]
    device -->|"MPS"| mps["model.to('mps')"]
    device -->|"CPU"| cpu["model on CPU"]
```

The system supports many model architectures including:
- ResNet (18, 34, 50, 101, 152)
- AlexNet
- VGG (11, 13, 16, 19, with and without batch normalization)
- Inception v3
- DenseNet
- MobileNet
- EfficientNet
- Vision Transformer (ViT)

Sources: [imagenet/main.py:24-26](), [imagenet/main.py:143-183](), [imagenet/README.md:72-77]()

### Data Loading and Preprocessing

The system uses the ImageNet dataset and applies standard preprocessing techniques:

| Stage | Train Transforms | Validation Transforms |
|-------|-----------------|----------------------|
| Resize | RandomResizedCrop(224) | Resize(256), CenterCrop(224) |
| Augmentation | RandomHorizontalFlip() | None |
| Conversion | ToTensor() | ToTensor() |
| Normalization | Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]) | Same normalization |

For faster experimentation, the system also supports using dummy data with `FakeData` from torchvision.

Sources: [imagenet/main.py:228-255](), [imagenet/main.py:264-270]()

## Training Process

### Training Loop

The training process follows the standard deep learning pattern:

```mermaid
flowchart LR
    load["Load Batch\n(images, target)"] --> device["Move to Device"]
    device --> forward["Forward Pass\n(model(images))"]
    forward --> loss["Calculate Loss\n(criterion(output, target))"]
    loss --> accuracy["Measure Accuracy\n(accuracy(output, target))"]
    accuracy --> backward["Backward Pass\n(loss.backward())"]
    backward --> optimize["Optimizer Step\n(optimizer.step())"]
    optimize --> track["Track Metrics\n(AverageMeter)"]
```

The system tracks several key metrics during training:
- Batch processing time
- Data loading time
- Loss
- Top-1 accuracy (Acc@1)
- Top-5 accuracy (Acc@5)

Sources: [imagenet/main.py:304-347](), [imagenet/main.py:304-347](), [imagenet/main.py:496-510]()

### Validation and Metrics

During validation, the model is switched to evaluation mode (`model.eval()`) and the same metrics are tracked but without gradient calculations. The best model based on top-1 accuracy is saved for future use.

Sources: [imagenet/main.py:350-409](), [imagenet/main.py:412-415]()

### Optimization and Learning Rate Scheduling

The system uses SGD optimization with momentum and weight decay:

```python
optimizer = torch.optim.SGD(model.parameters(), args.lr,
                           momentum=args.momentum,
                           weight_decay=args.weight_decay)
```

Learning rate scheduling is implemented using `StepLR`, which reduces the learning rate by a factor of 0.1 every 30 epochs:

```python
scheduler = StepLR(optimizer, step_size=30, gamma=0.1)
```

Sources: [imagenet/main.py:197-202]()

## Distributed Training Capabilities

The system offers comprehensive support for distributed training:

```mermaid
flowchart TD
    start["Start Training"] --> distributed{"Distributed?"}
    
    distributed -->|"No"| singleNode["Single Node\nTraining"]
    
    distributed -->|"Yes"| mpd{"Multi-processing\nDistributed?"}
    
    mpd -->|"No"| simpleDistributed["Simple Distributed\nTraining"]
    mpd -->|"Yes"| spawn["torch.multiprocessing.spawn\n(main_worker)"]
    
    spawn --> processGroup["Initialize Process Group\n(dist.init_process_group)"]
    simpleDistributed --> processGroup
    
    processGroup --> ddpModel["DistributedDataParallel\nModel Wrapper"]
    ddpModel --> distSampler["DistributedSampler\nfor train and val datasets"]
    
    subgraph "Multi-Node Setup"
        node0["Node 0 (rank 0)"]
        node1["Node 1 (rank 1)"]
        nodeN["Node N (rank N)"]
        
        node0 <--> node1
        node1 <--> nodeN
        nodeN <--> node0
    end
    
    distSampler --> training["Training Loop"]
    training --> allReduce["All-Reduce for\nMetrics Synchronization"]
```

The system supports several distributed training configurations:
1. **Single node, multiple GPUs** using `torch.nn.DataParallel`
2. **Single node, multiple GPUs with DDP** using `torch.nn.parallel.DistributedDataParallel`
3. **Multiple nodes** with process groups coordinated across machines

Sources: [imagenet/main.py:106-123](), [imagenet/main.py:133-141](), [imagenet/main.py:257-262](), [imagenet/main.py:443-453](), [imagenet/README.md:36-56]()

## Configuration Options

The system provides extensive configuration options through command-line arguments:

| Category | Key Parameters | Description |
|----------|---------------|-------------|
| Model | `-a, --arch` | Model architecture to use |
| | `--pretrained` | Use pre-trained model |
| Data | `-j, --workers` | Number of data loading workers |
| | `-b, --batch-size` | Mini-batch size |
| | `--dummy` | Use fake data for benchmarking |
| Training | `--epochs` | Number of total epochs to run |
| | `--lr` | Initial learning rate |
| | `--momentum` | Momentum factor |
| | `--wd` | Weight decay |
| Distributed | `--world-size` | Number of nodes for distributed training |
| | `--rank` | Node rank for distributed training |
| | `--dist-url` | URL used to set up distributed training |
| | `--dist-backend` | Distributed backend (nccl, gloo) |
| | `--multiprocessing-distributed` | Use multi-processing distributed training |
| Hardware | `--gpu` | Specific GPU ID to use |
| Utility | `--resume` | Path to latest checkpoint for resuming training |
| | `-e, --evaluate` | Evaluate model on validation set |
| | `--seed` | Seed for initializing training |

Sources: [imagenet/main.py:28-79](), [imagenet/README.md:61-104]()

## Data Flow from Input to Output

This diagram illustrates the complete data flow from input images to trained model:

```mermaid
flowchart TD
    inputData["Input ImageNet Dataset"] --> dataPrep["Data Preparation"]
    dataPrep --> trainDir["Train Directory"]
    dataPrep --> valDir["Validation Directory"]
    
    trainDir --> trainTransforms["Training Transforms\n(RandomResizedCrop, etc.)"]
    valDir --> valTransforms["Validation Transforms\n(Resize, CenterCrop, etc.)"]
    
    trainTransforms --> trainDataset["ImageFolder Dataset (train_dataset)"]
    valTransforms --> valDataset["ImageFolder Dataset (val_dataset)"]
    
    trainDataset --> trainSampler{"Distributed?"}
    valDataset --> valSampler{"Distributed?"}
    
    trainSampler -->|"Yes"| distTrainSampler["DistributedSampler (train_sampler)"]
    trainSampler -->|"No"| noTrainSampler["No Sampler (train_sampler=None)"]
    
    valSampler -->|"Yes"| distValSampler["DistributedSampler (val_sampler)"]
    valSampler -->|"No"| noValSampler["No Sampler (val_sampler=None)"]
    
    distTrainSampler --> trainLoader["DataLoader (train_loader)"]
    noTrainSampler --> trainLoader
    distValSampler --> valLoader["DataLoader (val_loader)"]
    noValSampler --> valLoader
    
    modelInit["Model Initialization (model)"] --> criterion["Loss Function (criterion)"]
    modelInit --> optimizer["Optimizer (optimizer)"]
    optimizer --> scheduler["LR Scheduler (scheduler)"]
    
    trainLoader --> trainLoop["Training Loop (train())"]
    criterion --> trainLoop
    optimizer --> trainLoop
    modelInit --> trainLoop
    
    trainLoop --> modelUpdate["Updated Model"]
    modelUpdate --> valLoop["Validation Loop (validate())"]
    valLoader --> valLoop
    criterion --> valLoop
    
    valLoop --> metrics["Metrics (Acc@1, Acc@5)"]
    metrics --> checkpoint["Model Checkpoint\n(save_checkpoint())"]
    checkpoint --> bestModel["Best Model (model_best.pth.tar)"]
```

Sources: [imagenet/main.py:228-270](), [imagenet/main.py:276-301](), [imagenet/main.py:304-347](), [imagenet/main.py:350-409](), [imagenet/main.py:412-415]()

## Usage Examples

### Basic Training

To train a ResNet-18 model on the ImageNet dataset:

```bash
python main.py -a resnet18 [path-to-imagenet]
```

### Using Pretrained Models

To fine-tune a pretrained model:

```bash
python main.py -a resnet50 --pretrained [path-to-imagenet]
```

### Distributed Training

For multi-GPU training on a single node:

```bash
python main.py -a resnet50 --dist-url 'tcp://127.0.0.1:FREEPORT' --dist-backend 'nccl' --multiprocessing-distributed --world-size 1 --rank 0 [path-to-imagenet]
```

For multi-node training (example with 2 nodes):

```bash
# On Node 0
python main.py -a resnet50 --dist-url 'tcp://IP_OF_NODE0:FREEPORT' --dist-backend 'nccl' --multiprocessing-distributed --world-size 2 --rank 0 [path-to-imagenet]

# On Node 1
python main.py -a resnet50 --dist-url 'tcp://IP_OF_NODE0:FREEPORT' --dist-backend 'nccl' --multiprocessing-distributed --world-size 2 --rank 1 [path-to-imagenet]
```

Sources: [imagenet/README.md:14-56]()

## Performance Monitoring

The system provides comprehensive performance monitoring through the `AverageMeter` and `ProgressMeter` classes, which track and display metrics during training:

```
Epoch: [0][10/1251]   Time 1.892 (2.171)     Data 0.930 (1.209)     Loss 6.9949e+00 (7.0155e+00)    Acc@1 0.00 (0.31)   Acc@5 0.39 (1.41)
```

The final validation results are displayed in a summary format:

```
 * Acc@1 56.032 Acc@5 79.120
```

Sources: [imagenet/main.py:423-472](), [imagenet/main.py:475-494]()

## Conclusion

The ImageNet classification example provides a complete and flexible system for training image classification models on the ImageNet dataset. It supports various model architectures, training configurations, and performance optimization techniques. The example serves as a reference implementation for training state-of-the-art image classification models in PyTorch.

---

# Page: MNIST Classification

# MNIST Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mnist/main.py](mnist/main.py)
- [mnist_hogwild/main.py](mnist_hogwild/main.py)
- [mnist_hogwild/train.py](mnist_hogwild/train.py)

</details>



## Purpose and Scope

This document provides a detailed explanation of the MNIST digit classification examples in the PyTorch Examples repository. These examples demonstrate how to build, train, and evaluate convolutional neural networks for classifying handwritten digits from the MNIST dataset. Two implementations are covered:

1. Basic MNIST classification - A standard sequential training approach
2. Hogwild! MNIST classification - A parallel training implementation using lock-free SGD

For other computer vision examples like ImageNet classification, see [ImageNet Classification](#2.1). For generative models using MNIST, see [Variational Autoencoder](#4.1) and [Deep Convolutional GAN](#4.2).

## MNIST Dataset Overview

The MNIST (Modified National Institute of Standards and Technology) dataset consists of 60,000 training images and 10,000 test images of handwritten digits (0-9). Each image is a 28×28 grayscale image.

Key characteristics:
- Image size: 28×28 pixels (1 channel)
- 10 classes (digits 0-9)
- 60,000 training examples
- 10,000 test examples

In both implementations, the dataset is normalized with mean 0.1307 and standard deviation 0.3081.

Sources: [mnist/main.py:119-126](), [mnist_hogwild/main.py:70-77]()

## Standard MNIST Implementation

### Model Architecture

The standard implementation uses a convolutional neural network defined in the `Net` class:

```mermaid
flowchart TD
    subgraph "Data Flow"
        Input["Input (1×28×28)"] --> Conv1["Conv1 (32 filters, 3×3)"]
        Conv1 --> ReLU1["ReLU"]
        ReLU1 --> Conv2["Conv2 (64 filters, 3×3)"]
        Conv2 --> ReLU2["ReLU"]
        ReLU2 --> MaxPool["MaxPool (2×2)"]
        MaxPool --> Dropout1["Dropout (0.25)"]
        Dropout1 --> Flatten["Flatten"]
        Flatten --> FC1["Fully Connected (9216→128)"]
        FC1 --> ReLU3["ReLU"]
        ReLU3 --> Dropout2["Dropout (0.5)"]
        Dropout2 --> FC2["Fully Connected (128→10)"]
        FC2 --> LogSoftmax["LogSoftmax"]
        LogSoftmax --> Output["Output (10)"]
    end
```

The network consists of:
- Two convolutional layers with ReLU activations
- MaxPooling for dimension reduction
- Two dropout layers for regularization (rates 0.25 and 0.5)
- Two fully connected layers
- LogSoftmax output function for generating class probabilities

Sources: [mnist/main.py:10-33]()

### Training Process

The standard implementation uses a straightforward training loop:

```mermaid
flowchart LR
    subgraph "Training Loop"
        LoadData["Load Batch"] --> Forward["Forward Pass"]
        Forward --> ComputeLoss["Compute NLL Loss"]
        ComputeLoss --> Backward["Backward Pass"]
        Backward --> UpdateParams["Update Parameters"]
        UpdateParams --> NextBatch["Next Batch"]
        NextBatch --> LoadData
    end
```

Key components:
- **Optimizer**: Adadelta with configurable learning rate (default 1.0)
- **Loss Function**: Negative Log-Likelihood Loss (NLL)
- **Learning Rate Scheduler**: StepLR with gamma 0.7 (reduces learning rate each epoch)
- **Training Duration**: 14 epochs by default

Sources: [mnist/main.py:36-50](), [mnist/main.py:130-137]()

### Testing Process

The testing function evaluates model performance using:
- Average loss calculation
- Accuracy computation (percentage of correct predictions)

The model is set to evaluation mode (`model.eval()`) during testing to disable dropout.

Sources: [mnist/main.py:53-69]()

### Command-Line Options

The standard implementation supports various command-line arguments for configuration:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--batch-size` | int | 64 | Training batch size |
| `--test-batch-size` | int | 1000 | Testing batch size |
| `--epochs` | int | 14 | Number of training epochs |
| `--lr` | float | 1.0 | Learning rate |
| `--gamma` | float | 0.7 | Learning rate decay factor |
| `--no-cuda` | flag | False | Disable CUDA training |
| `--no-mps` | flag | False | Disable macOS GPU training |
| `--dry-run` | flag | False | Run only one batch for testing |
| `--seed` | int | 1 | Random seed |
| `--log-interval` | int | 10 | Batches between logging updates |
| `--save-model` | flag | False | Save the trained model |

Sources: [mnist/main.py:72-96]()

### Execution Flow

The overall execution flow of the standard implementation:

```mermaid
flowchart TD
    subgraph "Standard MNIST Implementation"
        ParseArgs["Parse Command Arguments"] --> SetDevice["Set Device (CPU/CUDA/MPS)"]
        SetDevice --> LoadData["Load and Transform MNIST Data"]
        LoadData --> CreateModel["Create Model Instance"]
        CreateModel --> SetupOptimizer["Setup Optimizer"]
        SetupOptimizer --> SetupScheduler["Setup Learning Rate Scheduler"]
        SetupScheduler --> TrainingLoop["Training Loop (Epochs)"]
        TrainingLoop --> TestModel["Test Model"]
        TestModel --> SaveModel["Save Model (Optional)"]
    end
```

Sources: [mnist/main.py:72-140]()

## Hogwild! MNIST Implementation

### Overview of Hogwild!

Hogwild! is a parallel stochastic gradient descent algorithm that allows multiple CPU cores to train the same model simultaneously without locking. The key insight is that SGD can tolerate inconsistent reads and writes for sparse optimization problems.

### Model Architecture

The Hogwild! implementation uses a slightly different network architecture:

```mermaid
flowchart TD
    subgraph "Hogwild Model"
        Input["Input (1×28×28)"] --> Conv1["Conv1 (10 filters, 5×5)"]
        Conv1 --> ReLU1["ReLU + MaxPool(2×2)"]
        ReLU1 --> Conv2["Conv2 (20 filters, 5×5)"]
        Conv2 --> Dropout["Conv2_drop (Dropout2d)"]
        Dropout --> ReLU2["ReLU + MaxPool(2×2)"]
        ReLU2 --> Flatten["Flatten"]
        Flatten --> FC1["Fully Connected (320→50)"]
        FC1 --> ReLU3["ReLU"]
        ReLU3 --> Dropout2["Dropout"]
        Dropout2 --> FC2["Fully Connected (50→10)"]
        FC2 --> LogSoftmax["LogSoftmax"]
    end
```

Key differences from the standard implementation:
- Different filter sizes and counts in convolutional layers
- Different fully connected layer dimensions
- Use of Dropout2d in convolutional layers

Sources: [mnist_hogwild/main.py:39-55]()

### Parallel Processing Approach

The Hogwild! implementation uses PyTorch's multiprocessing capabilities to create multiple training processes:

```mermaid
flowchart TD
    subgraph "Hogwild Parallel Training"
        CreateModel["Create Shared Model"] --> ShareMemory["Share Model Memory"]
        ShareMemory --> SpawnProcess["Spawn Training Processes"]
        SpawnProcess --> P1["Process 1\nTrain on Dataset Subset"]
        SpawnProcess --> P2["Process 2\nTrain on Dataset Subset"]
        SpawnProcess --> PN["Process N\nTrain on Dataset Subset"]
        P1 --> SharedParams["Shared Parameters\n(No Locks)"]
        P2 --> SharedParams
        PN --> SharedParams
        SharedParams --> JoinProcesses["Join Processes"]
        JoinProcesses --> TestModel["Test Final Model"]
    end
```

Key components:
- Model parameters are shared in memory across processes
- Each process updates parameters without locks
- Updates can overwrite each other, but convergence is still achieved

Sources: [mnist_hogwild/main.py:86-105]()

### Training Process (Per Process)

Each training process performs:
1. Data loading with its own random seed
2. Model training using SGD optimizer
3. Parameter updates to the shared model

The training function in each process uses standard SGD with configurable learning rate and momentum.

Sources: [mnist_hogwild/train.py:7-14](), [mnist_hogwild/train.py:25-39]()

### Testing Process

After all training processes complete, the final model is evaluated on the test dataset. The testing process is similar to the standard implementation.

Sources: [mnist_hogwild/train.py:17-22](), [mnist_hogwild/train.py:42-56]()

### Command-Line Options

The Hogwild! implementation supports additional options:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--num-processes` | int | 2 | Number of training processes |
| `--momentum` | float | 0.5 | SGD momentum |
| `--cuda` | flag | False | Enable CUDA training |
| `--mps` | flag | False | Enable macOS GPU training |

Other options (batch size, epochs, etc.) are similar to the standard implementation.

Sources: [mnist_hogwild/main.py:13-37]()

### Execution Flow

```mermaid
flowchart TD
    subgraph "Hogwild MNIST Implementation"
        ParseArgs["Parse Command Arguments"] --> SetDevice["Set Device (CPU/CUDA/MPS)"]
        SetDevice --> PrepareData["Prepare Dataset"]
        PrepareData --> CreateModel["Create Shared Model"]
        CreateModel --> ShareMemory["Share Model Memory"]
        ShareMemory --> SpawnProcesses["Spawn Training Processes"]
        SpawnProcesses --> WaitProcesses["Wait for Completion"]
        WaitProcesses --> SaveModel["Save Model (Optional)"]
        SaveModel --> TestModel["Test Final Model"]
    end
```

Sources: [mnist_hogwild/main.py:58-105]()

## Comparison of Implementations

| Feature | Standard Implementation | Hogwild! Implementation |
|---------|-------------------------|--------------------------|
| Training Method | Sequential | Parallel (lock-free) |
| Optimizer | Adadelta | SGD with momentum |
| Model Parameters | ~1.2M (larger model) | ~0.4M (smaller model) |
| LR Scheduler | StepLR | None |
| Parallelization | None | Multi-process |
| Use Case | General purpose | Faster training on multi-core CPUs |

Sources: [mnist/main.py](), [mnist_hogwild/main.py](), [mnist_hogwild/train.py]()

## Key Takeaways

1. The standard MNIST implementation demonstrates a straightforward approach to training a CNN classifier using PyTorch.

2. The Hogwild! implementation showcases parallel training using shared memory, which can accelerate training on multi-core CPUs without requiring multiple GPUs.

3. Both implementations follow the same general pattern of model definition, data loading, training, and evaluation, but with different approaches to optimization.

4. The examples demonstrate PyTorch's flexibility in supporting both traditional single-process training and advanced parallel training techniques.

---

# Page: Super Resolution

# Super Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dcgan/README.md](dcgan/README.md)
- [fast_neural_style/README.md](fast_neural_style/README.md)
- [fast_neural_style/neural_style/neural_style.py](fast_neural_style/neural_style/neural_style.py)
- [legacy/snli/train.py](legacy/snli/train.py)
- [regression/README.md](regression/README.md)
- [regression/main.py](regression/main.py)
- [super_resolution/README.md](super_resolution/README.md)
- [super_resolution/data.py](super_resolution/data.py)
- [super_resolution/main.py](super_resolution/main.py)
- [super_resolution/model.py](super_resolution/model.py)
- [super_resolution/super_resolve.py](super_resolution/super_resolve.py)
- [vae/README.md](vae/README.md)
- [vae/main.py](vae/main.py)

</details>



## Purpose and Scope

This document explains the Super Resolution example implementation in the PyTorch Examples repository. The example demonstrates how to use efficient sub-pixel convolutional neural networks to enhance image resolution. The implementation is based on the paper ["Real-Time Single Image and Video Super-Resolution Using an Efficient Sub-Pixel Convolutional Neural Network" by Shi et al.](https://arxiv.org/abs/1609.05158).

This page covers the model architecture, data pipeline, training process, and inference procedure for image super-resolution. For other image transformation techniques like Neural Style Transfer, see section [2.4](#2.4).

Sources: [super_resolution/README.md:1-3]()

## System Overview

Super resolution is a technique that increases the resolution of an image or video while preserving important visual details. This implementation trains a convolutional neural network on the BSD300 dataset to learn the mapping from low-resolution to high-resolution images.

```mermaid
graph TD
    subgraph "Super Resolution System"
        Input["Input Low-Res Image"] --> Preprocess["Preprocessing\n(YCbCr conversion)"]
        Preprocess --> Model["Super Resolution Network\n(Net class)"]
        Model --> Postprocess["Postprocessing\n(Channel merging)"]
        Postprocess --> Output["Output High-Res Image"]
    end
    
    subgraph "Training Pipeline"
        DataLoader["DatasetFromFolder"] --> TrainLoader["Training DataLoader"]
        DataLoader --> TestLoader["Testing DataLoader"]
        TrainLoader --> TrainLoop["Train Function"]
        TestLoader --> TestLoop["Test Function"]
        TrainLoop --> ModelCheckpoint["Checkpoint\nmodel_epoch_*.pth"]
    end
```

Sources: [super_resolution/README.md](), [super_resolution/main.py:42-92]()

## Model Architecture

The model architecture is a straightforward CNN designed specifically for super-resolution tasks. It uses convolutional layers followed by a pixel shuffle layer that efficiently rearranges elements in a tensor to increase spatial resolution.

```mermaid
graph LR
    subgraph "Net Model Architecture"
        Input["Input\n(1 channel)"] --> Conv1["Conv1\n1→64, 5×5"]
        Conv1 --> ReLU1["ReLU"]
        ReLU1 --> Conv2["Conv2\n64→64, 3×3"]
        Conv2 --> ReLU2["ReLU"]
        ReLU2 --> Conv3["Conv3\n64→32, 3×3"]
        Conv3 --> ReLU3["ReLU"]
        ReLU3 --> Conv4["Conv4\n32→upscale_factor²"]
        Conv4 --> Shuffle["PixelShuffle\n(upscale_factor)"]
        Shuffle --> Output["Output\n(1 channel, upscaled)"]
    end
```

The model consists of four convolutional layers with ReLU activations. The key component is the `PixelShuffle` layer which performs the actual upscaling:

1. The first layer expands the input to 64 feature maps with 5×5 kernels
2. The second layer maintains 64 feature maps with 3×3 kernels
3. The third layer reduces to 32 feature maps with 3×3 kernels
4. The final layer outputs `upscale_factor²` feature maps
5. The `PixelShuffle` layer rearranges these feature maps to produce the upscaled output

All convolution weights are initialized with orthogonal initialization to improve training stability.

Sources: [super_resolution/model.py:1-31]()

## Data Pipeline

The example uses the BSD300 dataset, which contains 300 natural images (200 for training, 100 for testing).

```mermaid
graph TD
    subgraph "Data Pipeline"
        Download["download_bsd300()"] --> ImageDir["BSD300 Image Directory"]
        ImageDir --> |"Training Images"| TrainDir["Train Directory"]
        ImageDir --> |"Testing Images"| TestDir["Test Directory"]
        
        TrainDir --> |"calculate_valid_crop_size()"| TrainCrop["Valid Crop Size"]
        TrainCrop --> |"input_transform()"| TrainInputTransform["Low-Res Input"]
        TrainCrop --> |"target_transform()"| TrainTargetTransform["High-Res Target"]
        
        TestDir --> |"calculate_valid_crop_size()"| TestCrop["Valid Crop Size"]
        TestCrop --> |"input_transform()"| TestInputTransform["Low-Res Input"]
        TestCrop --> |"target_transform()"| TestTargetTransform["High-Res Target"]
        
        TrainInputTransform --> TrainDataset["DatasetFromFolder (Train)"]
        TrainTargetTransform --> TrainDataset
        TestInputTransform --> TestDataset["DatasetFromFolder (Test)"]
        TestTargetTransform --> TestDataset
    end
```

The data pipeline includes:

1. **Dataset Download**: If not already available, the BSD300 dataset is downloaded automatically
2. **Crop Size Calculation**: A valid crop size is calculated based on the upscale factor
3. **Input Transformation**: Creates low-resolution images by:
   - Center cropping to a valid size
   - Resizing down by the upscale factor
   - Converting to tensor format
4. **Target Transformation**: Creates high-resolution targets by:
   - Center cropping to the same valid size
   - Converting to tensor format without resizing

This creates paired low-resolution and high-resolution images for training the model.

Sources: [super_resolution/data.py:10-70]()

## Training Process

The training process uses the Mean Squared Error (MSE) loss between the super-resolved image and the original high-resolution image.

```mermaid
graph TD
    subgraph "Training Process"
        Params["Parameters\n- upscale_factor\n- batch_size\n- epochs\n- learning_rate"] --> Initialize["Initialize Model\nand Optimizer"]
        Initialize --> LoadData["Load Training\nand Test Data"]
        LoadData --> TrainingLoop["Training Loop\n(for each epoch)"]
        TrainingLoop --> |"Forward Pass"| Predict["Model Prediction"]
        Predict --> |"Calculate Loss"| MSELoss["MSE Loss"]
        MSELoss --> |"Backward Pass"| Backprop["Backpropagation"]
        Backprop --> |"Update Weights"| Update["Parameter Update"]
        Update --> |"Next Batch"| TrainingLoop
        
        TrainingLoop --> |"For each epoch"| Test["Evaluate Model"]
        Test --> |"Calculate PSNR"| PSNR["Peak Signal-to-Noise Ratio"]
        PSNR --> |"Save Model"| Checkpoint["Save Checkpoint"]
    end
```

Key aspects of the training process:

1. **Initialization**: The model is created with the specified upscale factor
2. **Loss Function**: MSE loss measures pixel-wise differences
3. **Optimizer**: Adam optimizer with configurable learning rate
4. **Training Loop**: For each epoch:
   - Process batches of low-res/high-res image pairs
   - Compute MSE loss
   - Backpropagate gradients
   - Update model parameters
5. **Evaluation**: After each epoch:
   - Calculate PSNR (Peak Signal-to-Noise Ratio) on the test set
   - PSNR is calculated as `10 * log10(1 / MSE)`
6. **Checkpointing**: Save model after each epoch

Sources: [super_resolution/main.py:55-92]()

## Command-Line Parameters

The implementation provides command-line arguments for customizing training and inference:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--upscale_factor` | Super resolution upscale factor | Required |
| `--batchSize` | Training batch size | 64 |
| `--testBatchSize` | Testing batch size | 10 |
| `--nEpochs` | Number of epochs to train | 2 |
| `--lr` | Learning rate | 0.01 |
| `--cuda` | Use CUDA for GPU acceleration | False |
| `--mps` | Enable macOS GPU training | False |
| `--threads` | Number of threads for data loader | 4 |
| `--seed` | Random seed | 123 |

Sources: [super_resolution/README.md:5-23](), [super_resolution/main.py:12-23]()

## Inference Process

After training, the model can be used to super-resolve new images using the `super_resolve.py` script.

```mermaid
graph LR
    subgraph "Inference Process"
        Input["Input Image"] --> YCbCr["Convert to YCbCr"]
        YCbCr --> |"Y Channel"| InputTensor["Create Input Tensor"]
        InputTensor --> Model["Load & Run Model"]
        Model --> |"Y Channel Output"| ProcessOutput["Process Output"]
        YCbCr --> |"Cb, Cr Channels"| Resize["Bicubic Resize"]
        ProcessOutput --> Merge["Merge Channels"]
        Resize --> Merge
        Merge --> |"Convert to RGB"| OutputImage["Output Image"]
    end
```

The inference process:

1. **Input Processing**:
   - Converts the input image to YCbCr color space
   - Extracts Y (luminance), Cb and Cr (chrominance) channels
2. **Model Application**:
   - Applies the model to the Y channel only
   - This reduces computational requirements while preserving most visual details
3. **Channel Recombination**:
   - Resizes Cb and Cr channels using bicubic interpolation
   - Merges the super-resolved Y channel with the resized Cb and Cr channels
   - Converts back to RGB color space
4. **Output**: Saves the resulting high-resolution image

Sources: [super_resolution/super_resolve.py:1-42]()

## Usage Examples

### Training a New Model

To train a super-resolution model with an upscale factor of 3:

```
python main.py --upscale_factor 3 --batchSize 4 --testBatchSize 100 --nEpochs 30 --lr 0.001
```

This will:
- Use an upscale factor of 3x
- Use batch sizes of 4 for training and 100 for testing
- Train for 30 epochs
- Use a learning rate of 0.001

### Super-Resolving an Image

To apply a trained model to a new image:

```
python super_resolve.py --input_image dataset/BSDS300/images/test/16077.jpg --model model_epoch_500.pth --output_filename out.png
```

This will:
- Load the input image
- Apply the trained model
- Save the super-resolved output image

Sources: [super_resolution/README.md:28-36]()

## Performance Evaluation

The model's performance is evaluated using the Peak Signal-to-Noise Ratio (PSNR), which is a common metric for image quality assessment. Higher PSNR values indicate better image quality.

The PSNR is calculated as:
```
PSNR = 10 * log10(1 / MSE)
```

Where MSE is the Mean Squared Error between the super-resolved image and the original high-resolution image.

During testing, the average PSNR across all test images is reported to evaluate the model's overall performance.

Sources: [super_resolution/main.py:71-81]()

---

# Page: Neural Style Transfer

# Neural Style Transfer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dcgan/README.md](dcgan/README.md)
- [fast_neural_style/README.md](fast_neural_style/README.md)
- [fast_neural_style/neural_style/neural_style.py](fast_neural_style/neural_style/neural_style.py)
- [legacy/snli/train.py](legacy/snli/train.py)
- [super_resolution/README.md](super_resolution/README.md)
- [super_resolution/main.py](super_resolution/main.py)
- [vae/README.md](vae/README.md)
- [vae/main.py](vae/main.py)

</details>



Neural Style Transfer (NST) is a technique for applying the artistic style of one image to the content of another image. This page explains the fast neural style transfer implementation in the PyTorch Examples repository, which provides an efficient method for stylizing images in real-time using a trained feed-forward network.

## Overview

The implementation in this repository is based on the paper ["Perceptual Losses for Real-Time Style Transfer and Super-Resolution"](https://arxiv.org/abs/1603.08155) along with [Instance Normalization](https://arxiv.org/pdf/1607.08022.pdf). Unlike the original neural style transfer approach that optimizes an image directly for each style-content pair, this method trains a feed-forward network to apply a specific style, enabling real-time stylization of new images.

## System Architecture

### Neural Style Transfer Architecture

```mermaid
graph TD
    subgraph "Training"
        ContentImage["Content Image"] --> Transform["Transformer Network"]
        Transform --> StylizedImage["Stylized Image"]
        
        StyleImage["Style Image"] --> VGG["VGG16 Network"]
        ContentImage --> VGG
        StylizedImage --> VGG
        
        VGG --> ContentFeatures["Content Features"]
        VGG --> StyleFeatures["Style Features"]
        
        ContentFeatures --> ContentLoss["Content Loss"]
        StyleFeatures --> GramMatrix["Gram Matrix"]
        GramMatrix --> StyleLoss["Style Loss"]
        
        ContentLoss --> TotalLoss["Total Loss"]
        StyleLoss --> TotalLoss
        
        TotalLoss --> Optimizer["Adam Optimizer"]
        Optimizer --> Transform
    end
    
    subgraph "Inference"
        NewContent["New Content Image"] --> TrainedTransform["Trained Transformer"]
        TrainedTransform --> OutputImage["Stylized Output Image"]
    end
```

Sources: [fast_neural_style/neural_style/neural_style.py:31-124]()

### Key Components

The system consists of several main components:

1. **Transformer Network**: A convolutional neural network that transforms content images into stylized images.
2. **VGG16 Network**: A pre-trained network used as a feature extractor to compute perceptual losses.
3. **Loss Functions**:
   - Content Loss: Measures the difference between content features of the input and stylized images
   - Style Loss: Measures the difference between style features (represented as Gram matrices) of the style and stylized images

## Training Process

### Training Workflow

```mermaid
sequenceDiagram
    participant User as "User"
    participant Main as "neural_style.py"
    participant Training as "train() function"
    participant VGG as "Vgg16 class"
    participant TNet as "TransformerNet class"
    
    User->>Main: "python neural_style.py train --dataset <path> --style-image <path>"
    Main->>Training: "Call train() with arguments"
    Training->>TNet: "Initialize transformer network"
    Training->>VGG: "Initialize VGG16 network"
    
    Training->>VGG: "Extract style features from style image"
    VGG-->>Training: "Return style features"
    Training->>Training: "Compute Gram matrices"
    
    loop "For each epoch"
        loop "For each batch"
            Training->>TNet: "Forward pass with content images"
            TNet-->>Training: "Return stylized images"
            Training->>VGG: "Extract features from content and stylized images"
            VGG-->>Training: "Return features"
            Training->>Training: "Compute content loss and style loss"
            Training->>TNet: "Backpropagate and update parameters"
        end
        Training->>Training: "Save checkpoint (if specified)"
    end
    
    Training->>TNet: "Save final model"
```

Sources: [fast_neural_style/neural_style/neural_style.py:31-124]()

### Training Command Arguments

The training process accepts the following key arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `--dataset` | Path to training dataset | Required |
| `--style-image` | Path to style image | Required |
| `--save-model-dir` | Directory to save trained model | Required |
| `--epochs` | Number of training epochs | 2 |
| `--batch-size` | Training batch size | 4 |
| `--content-weight` | Weight for content loss | 1e5 |
| `--style-weight` | Weight for style loss | 1e10 |
| `--lr` | Learning rate | 1e-3 |
| `--cuda` | Use CUDA (GPU) | 0 (CPU) |

Sources: [fast_neural_style/neural_style/neural_style.py:187-221](), [fast_neural_style/README.md:33-46]()

### Training Implementation Details

During training, the system:

1. Loads a dataset of content images
2. Loads a single style image and extracts its features using VGG16
3. Computes Gram matrices for the style features
4. For each batch of content images:
   - Passes them through the transformer network
   - Extracts features from the original and transformed images using VGG16
   - Computes content loss and style loss
   - Updates the transformer network parameters
5. Periodically saves checkpoints and logs training progress
6. Saves the final trained model

The content loss is calculated as the Mean Squared Error (MSE) between the content features (typically from layer relu2_2 of VGG16) of the input and stylized images. The style loss is calculated as the MSE between the Gram matrices of the style features of the style image and the stylized image.

Sources: [fast_neural_style/neural_style/neural_style.py:31-124]()

## Stylization Process

### Stylization Workflow

```mermaid
sequenceDiagram
    participant User as "User"
    participant Main as "neural_style.py"
    participant Stylize as "stylize() function"
    participant TNet as "TransformerNet class"
    
    User->>Main: "python neural_style.py eval --content-image <path> --model <path>"
    Main->>Stylize: "Call stylize() with arguments"
    Stylize->>Stylize: "Load content image"
    Stylize->>TNet: "Load pre-trained model"
    Stylize->>TNet: "Forward pass with content image"
    TNet-->>Stylize: "Return stylized image"
    Stylize->>Stylize: "Save output image"
```

Sources: [fast_neural_style/neural_style/neural_style.py:127-158]()

### Stylization Command Arguments

The stylization process accepts the following key arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `--content-image` | Path to content image to stylize | Required |
| `--model` | Path to pre-trained model | Required |
| `--output-image` | Path to save output image | Required |
| `--content-scale` | Factor for scaling content image | None |
| `--cuda` | Use CUDA (GPU) | 0 (CPU) |

Sources: [fast_neural_style/neural_style/neural_style.py:223-236](), [fast_neural_style/README.md:19-30]()

### Stylization Implementation Details

During stylization, the system:

1. Loads a content image and applies transformations
2. Loads a pre-trained transformer network
3. Passes the content image through the transformer network
4. Saves the resulting stylized image

The stylization process is very fast since it only requires a single forward pass through the transformer network, with no optimization needed at inference time.

Sources: [fast_neural_style/neural_style/neural_style.py:127-158]()

## Code Structure

### Key Files and Their Roles

```mermaid
graph TD
    subgraph "fast_neural_style package"
        Main["neural_style/neural_style.py"]
        TransformerNet["transformer_net.py"]
        VGG["vgg.py"]
        Utils["utils.py"]
        
        Main --> TransformerNet
        Main --> VGG
        Main --> Utils
    end
```

1. **neural_style/neural_style.py**: Main script containing the training and stylization functionality
2. **transformer_net.py**: Contains the TransformerNet model definition
3. **vgg.py**: Contains the Vgg16 feature extractor definition
4. **utils.py**: Contains utility functions for image loading, preprocessing, and Gram matrix calculation

Sources: [fast_neural_style/neural_style/neural_style.py:1-257](), [fast_neural_style/README.md:1-67]()

## Usage Examples

### Training a New Style Model

To train a new style model, you need a dataset of content images and a style image:

```bash
python neural_style/neural_style.py train --dataset </path/to/dataset> \
                                         --style-image </path/to/style/image> \
                                         --save-model-dir </path/to/save/model> \
                                         --epochs 2 \
                                         --cuda 1
```

For optimal results, you may need to tune the `--content-weight` and `--style-weight` parameters.

### Stylizing Images with a Pre-trained Model

To stylize a new image using a pre-trained model:

```bash
python neural_style/neural_style.py eval --content-image </path/to/content/image> \
                                        --model </path/to/model> \
                                        --output-image </path/to/output/image> \
                                        --cuda 0
```

If memory is an issue, you can use the `--content-scale` parameter to scale down the content image.

Sources: [fast_neural_style/README.md:31-46](), [fast_neural_style/neural_style/neural_style.py:187-257]()

## Example Results

The repository includes several pre-trained style models, including mosaic, candy, rain-princess, and udnie styles. When applied to the same content image, these models produce distinctly different stylistic results while preserving the content of the original image.

Sources: [fast_neural_style/README.md:49-66]()

---

# Page: Natural Language Processing Examples

# Natural Language Processing Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [language_translation/README.md](language_translation/README.md)
- [language_translation/main.py](language_translation/main.py)
- [language_translation/src/data.py](language_translation/src/data.py)
- [language_translation/src/model.py](language_translation/src/model.py)
- [word_language_model/README.md](word_language_model/README.md)
- [word_language_model/data.py](word_language_model/data.py)
- [word_language_model/generate.py](word_language_model/generate.py)
- [word_language_model/main.py](word_language_model/main.py)
- [word_language_model/model.py](word_language_model/model.py)

</details>



This document provides an overview of the Natural Language Processing (NLP) examples in the PyTorch Examples repository. It covers the core NLP implementations demonstrated in the repository, focusing on language modeling and translation use cases. 

## Table of Contents
- [Overview](#overview)
- [Word Language Modeling](#word-language-modeling)
- [Language Translation](#language-translation)
- [Additional NLP Examples](#additional-nlp-examples)

## Overview

The PyTorch Examples repository includes several implementations showcasing NLP tasks using various architectures. The main examples covered in this document are:

1. **Word Language Modeling** - Training language models on the Wikitext-2 dataset using RNN, LSTM, GRU, and Transformer architectures
2. **Language Translation** - Neural machine translation using Transformer models

These examples demonstrate how to implement common NLP tasks in PyTorch, from data preprocessing to model architecture and training.

### NLP Examples Architecture

```mermaid
graph TD
    subgraph "NLP Examples"
        WLM["Word Language Model"]
        LT["Language Translation"]
        SNLI["SNLI Classification"]
    end
    
    subgraph "Model Architectures"
        RNN_MODELS["RNN/LSTM/GRU Models"]
        TRANSFORMER["Transformer Models"]
    end
    
    subgraph "Data Processing"
        TOKENIZATION["Tokenization"]
        BATCHING["Batching"]
        VOCAB["Vocabulary Management"]
    end
    
    WLM --> RNN_MODELS
    WLM --> TRANSFORMER
    LT --> TRANSFORMER
    
    WLM --> TOKENIZATION
    WLM --> BATCHING
    WLM --> VOCAB
    
    LT --> TOKENIZATION
    LT --> BATCHING
    LT --> VOCAB
```

Sources: [README.md:18-25](), [word_language_model/README.md:1-4](), [language_translation/README.md:1-3]()

## Word Language Modeling

The Word Language Model example demonstrates how to train a language model to predict the next word in a sequence. This is a fundamental NLP task that underpins many applications like text generation, auto-completion, and machine translation.

### Model Architectures

The implementation supports multiple model architectures:

- **RNN with Tanh activation**
- **RNN with ReLU activation**
- **LSTM (Long Short-Term Memory)**
- **GRU (Gated Recurrent Unit)**
- **Transformer**

### Implementation Flow

```mermaid
flowchart TD
    subgraph "Data Processing"
        CORPUS["Corpus/Dictionary"]
        BATCHIFY["batchify()"]
        GET_BATCH["get_batch()"]
    end
    
    subgraph "Model Architecture"
        EMBED["Embedding Layer"]
        RNN_LAYER["RNN/LSTM/GRU/Transformer"]
        DROPOUT["Dropout Layer"]
        DECODER["Linear Decoder"]
        SOFTMAX["Log Softmax"]
    end
    
    subgraph "Training Process"
        TRAIN["train()"]
        EVALUATE["evaluate()"]
        REPACKAGE["repackage_hidden()"]
    end
    
    TEXT_DATA["Raw Text Data"] --> CORPUS
    CORPUS --> BATCHIFY
    BATCHIFY --> GET_BATCH
    
    GET_BATCH --> EMBED
    EMBED --> DROPOUT
    DROPOUT --> RNN_LAYER
    RNN_LAYER --> DROPOUT
    DROPOUT --> DECODER
    DECODER --> SOFTMAX
    
    GET_BATCH --> TRAIN
    TRAIN --> RNN_LAYER
    RNN_LAYER --> EVALUATE
    TRAIN --> REPACKAGE
```

Sources: [word_language_model/main.py:1-260](), [word_language_model/model.py:1-145]()

### Model Architecture Details

The `RNNModel` class encapsulates the core language modeling architecture:

```mermaid
classDiagram
    class RNNModel {
        +encoder: Embedding
        +rnn: RNN/LSTM/GRU
        +decoder: Linear
        +dropout: Dropout
        +init_weights()
        +forward(input, hidden)
        +init_hidden(batch_size)
    }
    
    class TransformerModel {
        +input_emb: Embedding
        +pos_encoder: PositionalEncoding
        +encoder: TransformerEncoder
        +decoder: Linear
        +init_weights()
        +forward(src, has_mask)
    }
    
    class PositionalEncoding {
        +pe: Buffer
        +dropout: Dropout
        +forward(x)
    }
    
    RNNModel --> "1" nn.Embedding : embedding
    RNNModel --> "1" nn.RNN : rnn_variant
    RNNModel --> "1" nn.Linear : decoder
    
    TransformerModel --> "1" nn.Embedding : embedding
    TransformerModel --> "1" PositionalEncoding : pos_encoder
    TransformerModel --> "1" nn.Linear : decoder
```

Sources: [word_language_model/model.py:6-63](), [word_language_model/model.py:65-145]()

### Data Processing

The language model uses a custom data processing pipeline:

1. **Corpus Creation**: Builds a vocabulary from the text corpus
2. **Dictionary**: Maps words to indices and vice versa
3. **Batchify**: Arranges data into batches for efficient processing
4. **get_batch**: Extracts sequence chunks for sequential processing

```mermaid
graph TD
    subgraph "data.py"
        Dictionary["Dictionary Class"]
        Corpus["Corpus Class"]
    end
    
    subgraph "main.py"
        Batchify["batchify() Function"]
        GetBatch["get_batch() Function"]
    end
    
    RAW_DATA["Text Files"] --> Corpus
    Corpus --> Dictionary
    Corpus --> TOKENIZED["Tokenized Data"]
    TOKENIZED --> Batchify
    Batchify --> BATCH_DATA["Batched Data"]
    BATCH_DATA --> GetBatch
    GetBatch --> MODEL_INPUT["Sequence Data for Model"]
```

Sources: [word_language_model/data.py:1-48](), [word_language_model/main.py:79-144]()

### Usage Examples

The Word Language Model can be trained with various configurations:

```
# Train a LSTM model on Wikitext-2
python main.py --cuda --epochs 6

# Train a tied LSTM model
python main.py --cuda --epochs 6 --tied

# Train a Transformer model
python main.py --cuda --epochs 6 --model Transformer --lr 5

# Generate text from a trained model
python generate.py
```

Key parameters include:
- `--model`: Model architecture (RNN_TANH, RNN_RELU, LSTM, GRU, or Transformer)
- `--emsize`: Size of word embeddings
- `--nhid`: Number of hidden units
- `--nlayers`: Number of layers
- `--tied`: Option to tie embedding and output weights

Sources: [word_language_model/README.md:6-46](), [word_language_model/main.py:13-54]()

## Language Translation

The Language Translation example demonstrates how to implement a neural machine translation system using Transformer models. This example is based on the "Attention is All You Need" paper.

### Translator Model Architecture

```mermaid
flowchart TD
    subgraph "Data Pipeline"
        SRC_TKN["Source Tokenizer"]
        TGT_TKN["Target Tokenizer"]
        SRC_VOCAB["Source Vocabulary"]
        TGT_VOCAB["Target Vocabulary"]
    end
    
    subgraph "Translator Model"
        SRC_EMB["Source Embedding"]
        TGT_EMB["Target Embedding"]
        POS_ENC["Positional Encoding"]
        TRANSFORMER["nn.Transformer"]
        FF["Linear Layer"]
    end
    
    subgraph "Processing Flow"
        ENCODE["encode() Method"]
        DECODE["decode() Method"]
        FORWARD["forward() Method"]
    end
    
    SRC_INPUT["Source Sentence"] --> SRC_TKN
    SRC_TKN --> SRC_VOCAB
    SRC_VOCAB --> SRC_TOKENS["Source Tokens"]
    
    TGT_INPUT["Target Sentence"] --> TGT_TKN
    TGT_TKN --> TGT_VOCAB
    TGT_VOCAB --> TGT_TOKENS["Target Tokens"]
    
    SRC_TOKENS --> SRC_EMB
    SRC_EMB --> POS_ENC
    POS_ENC --> TRANSFORMER
    
    TGT_TOKENS --> TGT_EMB
    TGT_EMB --> POS_ENC
    
    TRANSFORMER --> FF
    FF --> OUTPUT["Output Probabilities"]
    
    SRC_TOKENS --> ENCODE
    ENCODE --> MEMORY["Encoder Memory"]
    MEMORY --> DECODE
    TGT_TOKENS --> DECODE
    
    SRC_TOKENS --> FORWARD
    TGT_TOKENS --> FORWARD
    FORWARD --> OUTPUT
```

Sources: [language_translation/src/model.py:28-98]()

### Translation Data Processing

The translation example uses the Multi30k dataset and processes it with torchtext:

```mermaid
graph TD
    subgraph "Data Preparation"
        DATASET["Multi30k Dataset"]
        SRC_TKN["Source Tokenizer (Spacy)"]
        TGT_TKN["Target Tokenizer (Spacy)"]
        BUILD_VOCAB["build_vocab_from_iterator()"]
        TRANSFORM["Transform Functions"]
    end
    
    subgraph "Data Loading"
        DATALOADER["DataLoader"]
        COLLATE["collate_fn()"]
        PAD_SEQ["pad_sequence()"]
    end
    
    subgraph "Masking"
        SRC_MASK["Source Mask"]
        TGT_MASK["Target Mask (Causal)"]
        PAD_MASK["Padding Masks"]
    end
    
    DATASET --> SRC_TKN
    DATASET --> TGT_TKN
    SRC_TKN --> BUILD_VOCAB
    TGT_TKN --> BUILD_VOCAB
    BUILD_VOCAB --> SRC_VOCAB["Source Vocabulary"]
    BUILD_VOCAB --> TGT_VOCAB["Target Vocabulary"]
    
    SRC_VOCAB --> TRANSFORM
    TGT_VOCAB --> TRANSFORM
    TRANSFORM --> COLLATE
    COLLATE --> PAD_SEQ
    PAD_SEQ --> DATALOADER
    
    DATALOADER --> SRC_MASK
    DATALOADER --> TGT_MASK
    DATALOADER --> PAD_MASK
```

Sources: [language_translation/src/data.py:1-118]()

### Training and Inference

The translation model includes both training and inference:

```mermaid
flowchart TD
    subgraph "Training"
        TRAIN_FUNC["train() Function"]
        VALIDATE["validate() Function"]
        MAIN["main() Function"]
        OPTIM["Adam Optimizer"]
        LOSS["CrossEntropyLoss"]
    end
    
    subgraph "Inference"
        INFERENCE["inference() Function"]
        GREEDY["greedy_decode() Function"]
    end
    
    GET_DATA["get_data() Function"] --> TRAIN_FUNC
    GET_DATA --> VALIDATE
    GET_DATA --> INFERENCE
    
    TRAIN_FUNC --> MODEL["Translator Model"]
    VALIDATE --> MODEL
    MODEL --> LOSS
    LOSS --> OPTIM
    OPTIM --> MODEL
    
    TRAIN_FUNC --> MAIN
    VALIDATE --> MAIN
    MAIN --> SAVE["Save Model"]
    
    INFERENCE --> GREEDY
    GREEDY --> MODEL
    GREEDY --> OUTPUT["Translated Output"]
```

Sources: [language_translation/main.py:17-307]()

### Usage Examples

The Language Translation example can be used as follows:

```
# Train a German to English translation model
python main.py

# Train with custom language pair
python main.py --src en --tgt fr  # English to French

# Run inference with a trained model
python main.py --inference --model_path <path-to-model>
```

Key parameters include:
- `--src`: Source language code
- `--tgt`: Target language code
- `--attn_heads`: Number of attention heads
- `--enc_layers`: Number of encoder layers
- `--dec_layers`: Number of decoder layers

Sources: [language_translation/README.md:37-49](), [language_translation/main.py:252-302]()

## Additional NLP Examples

The repository also includes a Natural Language Inference (SNLI) example with GloVe vectors, LSTMs, and torchtext. This implementation demonstrates how to classify the relationships between sentence pairs (entailment, contradiction, or neutral).

While detailed files for this example were not provided, it's mentioned in the repository's README, and it showcases another important NLP task beyond language modeling and translation.

Sources: [README.md:25]()

## Relationship Between Components

```mermaid
graph TD
    subgraph "NLP Tasks"
        LM["Language Modeling"]
        MT["Machine Translation"]
        NLI["Natural Language Inference"]
    end
    
    subgraph "Core Components"
        VOCAB["Vocabulary Management"] 
        TOKEN["Tokenization"]
        EMBED["Word Embeddings"]
        BATCH["Batching & Masking"]
    end
    
    subgraph "Model Architectures"
        RNN["RNNModel"]
        TRANSFORMER["TransformerModel"]
        TRANSLATOR["Translator"]
    end
    
    LM --> RNN
    LM --> TRANSFORMER
    MT --> TRANSLATOR
    
    VOCAB --> LM
    VOCAB --> MT
    VOCAB --> NLI
    
    TOKEN --> VOCAB
    
    EMBED --> RNN
    EMBED --> TRANSFORMER
    EMBED --> TRANSLATOR
    
    BATCH --> LM
    BATCH --> MT
    BATCH --> NLI
```

Sources: [word_language_model/model.py:6-145](), [language_translation/src/model.py:28-98](), [README.md:18-25]()

This diagram shows how the various NLP examples share common components while implementing different tasks with appropriate architectures.

---

# Page: Word Language Modeling

# Word Language Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [word_language_model/README.md](word_language_model/README.md)
- [word_language_model/data.py](word_language_model/data.py)
- [word_language_model/generate.py](word_language_model/generate.py)
- [word_language_model/main.py](word_language_model/main.py)
- [word_language_model/model.py](word_language_model/model.py)

</details>



## Overview

This document describes the Word Language Modeling system implemented in the PyTorch Examples repository. The system provides implementations of both recurrent neural network (RNN) based models and Transformer models for word-level language modeling. It demonstrates how to train language models on text data and generate new text samples from trained models. For generative models using other architectures, see [Generative Models](#4).

Sources: [word_language_model/README.md:1-17]()

## System Architecture

The Word Language Modeling system consists of several interrelated components that handle data processing, model definition, training, and text generation.

```mermaid
graph TD
    subgraph "Data Processing"
        RAW["Raw Text Data"] --> CORPUS["Corpus"]
        CORPUS --> DICT["Dictionary"]
        CORPUS --> TOKEN["Tokenized Data"]
        TOKEN --> TRAIN["Training Set"]
        TOKEN --> VALID["Validation Set"]
        TOKEN --> TEST["Test Set"]
    end
    
    subgraph "Model Components"
        EMB["Encoder/Embedding"]
        RNN["RNN/LSTM/GRU"]
        POS["PositionalEncoding"]
        TF["Transformer"]
        DEC["Decoder"]
    end
    
    subgraph "Runtime Flows"
        TRAIN --> BATCH["batchify"]
        BATCH --> SEQ["get_batch"]
        SEQ --> MODEL["Model (RNN/Transformer)"]
        MODEL --> LOSS["Loss Calculation"]
        LOSS --> BACK["Backpropagation"]
        BACK --> CLIP["Gradient Clipping"]
        CLIP --> UPDATE["Parameter Update"]
        MODEL --> EVAL["Model Evaluation"]
        MODEL --> GEN["Text Generation"]
    end
    
    DICT -.-> EMB
    EMB --> RNN --> DEC
    EMB --> POS --> TF --> DEC
```

The system supports two main model architectures:
1. **RNN-based models** - Including vanilla RNN, LSTM, and GRU variants
2. **Transformer models** - Based on the transformer encoder architecture

Sources: [word_language_model/model.py:6-145](), [word_language_model/main.py:11-113]()

## Data Processing

The data processing pipeline converts raw text into tokenized sequences for training and evaluation.

```mermaid
graph LR
    subgraph "data.py"
        TEXT["Text File"] --> TOKENIZE["Corpus.tokenize"]
        TOKENIZE --> WORD2IDX["Dictionary.word2idx"]
        TOKENIZE --> IDS["Token IDs"]
        WORD2IDX -.-> IDX2WORD["Dictionary.idx2word"]
    end
    
    subgraph "main.py"
        IDS --> BATCHIFY["batchify"]
        BATCHIFY --> BATCHED["Batched Data"]
        BATCHED --> GETBATCH["get_batch"]
        GETBATCH --> INPUT["Input Sequences"]
        GETBATCH --> TARGET["Target Sequences"]
    end
```

### Dictionary Class

The `Dictionary` class maintains two mappings:
- `word2idx`: Maps words to their corresponding indices
- `idx2word`: Maps indices back to words

This bidirectional mapping enables both model training and text generation.

### Corpus Class

The `Corpus` class handles data loading and tokenization:
- Creates a dictionary from the training data
- Tokenizes training, validation, and test datasets
- Converts words to indices using the dictionary

### Data Batching

The system uses two key functions for data preparation:
- `batchify`: Arranges tokenized data into batches
- `get_batch`: Extracts sequences of specified length from batched data, along with their targets

Sources: [word_language_model/data.py:5-48](), [word_language_model/main.py:79-144]()

## Model Architectures

The system implements two main model architectures for language modeling:

### RNN-based Models

```mermaid
graph TD
    subgraph "RNNModel"
        INPUT["Input Tokens"] --> EMBEDDING["Encoder/Embedding"]
        EMBEDDING --> DROPOUT1["Dropout"]
        DROPOUT1 --> RNN_LAYER["RNN/LSTM/GRU Layers"]
        RNN_LAYER --> DROPOUT2["Dropout"]
        DROPOUT2 --> LINEAR["Decoder Linear Layer"]
        LINEAR --> OUTPUT["Output Probabilities"]
        HIDDEN["Hidden State"] --> RNN_LAYER
        RNN_LAYER --> NEW_HIDDEN["New Hidden State"]
    end
```

The `RNNModel` class implements recurrent neural network-based language models with the following components:
- **Encoder**: Word embedding layer that converts token indices to dense vectors
- **RNN Layer**: Recurrent layer that can be configured as vanilla RNN, LSTM, or GRU
- **Decoder**: Linear layer that maps hidden states to vocabulary distribution
- **Optional weight tying**: Option to tie encoder and decoder weights for better performance

The model supports various RNN types:
- `RNN_TANH`: RNN with tanh activation
- `RNN_RELU`: RNN with ReLU activation
- `LSTM`: Long Short-Term Memory network
- `GRU`: Gated Recurrent Unit network

Sources: [word_language_model/model.py:6-62]()

### Transformer Model

```mermaid
graph TD
    subgraph "TransformerModel"
        INPUT["Input Tokens"] --> EMBEDDING["Input Embedding"]
        EMBEDDING --> SCALE["Scaling"]
        SCALE --> POS["Positional Encoding"]
        POS --> MASK["Masked Self-Attention"]
        MASK --> ENCODER["Transformer Encoder"]
        ENCODER --> LINEAR["Decoder Linear Layer"]
        LINEAR --> OUTPUT["Output Probabilities"]
    end
```

The `TransformerModel` class implements a transformer-based language model with the following components:
- **Input Embedding**: Converts token indices to dense vectors
- **Positional Encoding**: Adds information about token positions in the sequence
- **Transformer Encoder**: Performs self-attention and feed-forward operations
- **Decoder**: Linear layer that maps encoder outputs to vocabulary distribution

The model includes a masked self-attention mechanism to prevent looking at future tokens during training.

Sources: [word_language_model/model.py:64-144]()

## Training Process

```mermaid
graph TD
    subgraph "Training Loop"
        EPOCH["Epoch Loop"] --> BATCH["Batch Loop"]
        BATCH --> GETDATA["Get Batch Data"]
        GETDATA --> FORWARD["Forward Pass"]
        FORWARD --> LOSS["Calculate Loss"]
        LOSS --> BACKWARD["Backward Pass"]
        BACKWARD --> CLIP["Gradient Clipping"]
        CLIP --> UPDATE["Update Parameters"]
        UPDATE --> BATCH
        BATCH --> VALIDATE["Validation"]
        VALIDATE --> SAVE["Save Best Model"]
        SAVE --> ANNEALING["Learning Rate Annealing"]
        ANNEALING --> EPOCH
    end
```

The training process involves:

1. **Data preparation**:
   - Loading and tokenizing the corpus
   - Batching the data for efficient processing

2. **Model initialization**:
   - Creating the appropriate model type (RNN or Transformer)
   - Initializing model parameters

3. **Training loop**:
   - Forward pass through the model
   - Loss calculation using negative log-likelihood
   - Backward pass for gradient computation
   - Gradient clipping to prevent explosion
   - Parameter updates

4. **Validation and optimization**:
   - Evaluating the model on validation data
   - Saving the best model based on validation loss
   - Learning rate annealing when no improvement is seen

Sources: [word_language_model/main.py:167-239]()

## Text Generation

```mermaid
graph TD
    subgraph "Generation Process"
        LOAD["Load Trained Model"] --> SEED["Initialize Seed Input"]
        SEED --> GLOOP["Generation Loop"]
        GLOOP --> FORWARD["Forward Pass"]
        FORWARD --> TEMP["Apply Temperature"]
        TEMP --> SAMPLE["Sample Next Word"]
        SAMPLE --> UPDATE["Update Input Sequence"]
        UPDATE --> GLOOP
    end
```

The text generation process uses a trained model to produce new text by:

1. **Model initialization**:
   - Loading a trained model
   - Initializing with a random token or seed text

2. **Generation loop**:
   - Forward pass to get next token probabilities
   - Applying temperature to control randomness
   - Sampling the next token from the distribution
   - Updating the input sequence
   - Repeating until desired length is reached

The implementation handles both RNN-based and Transformer models differently:
- For RNN models, it maintains and updates the hidden state
- For Transformer models, it extends the input sequence with each new token

Sources: [word_language_model/generate.py:60-86]()

## Usage Examples

### Training a Model

The following command trains an LSTM model on the WikiText-2 dataset:

```bash
python main.py --cuda --epochs 6
```

For a Transformer model:

```bash
python main.py --cuda --epochs 6 --model Transformer --lr 5
```

### Advanced Model Configuration

For better performance, you can adjust model parameters:

```bash
python main.py --cuda --emsize 650 --nhid 650 --dropout 0.5 --epochs 40 --tied
```

### Generating Text

To generate text using a trained model:

```bash
python generate.py --words 1000 --temperature 1.2
```

Sources: [word_language_model/README.md:6-56]()

## Command-Line Arguments

### Training Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--data` | Location of the data corpus | `./data/wikitext-2` |
| `--model` | Model type (RNN_TANH, RNN_RELU, LSTM, GRU, Transformer) | `LSTM` |
| `--emsize` | Word embedding size | 200 |
| `--nhid` | Number of hidden units per layer | 200 |
| `--nlayers` | Number of layers | 2 |
| `--lr` | Initial learning rate | 20 |
| `--clip` | Gradient clipping | 0.25 |
| `--epochs` | Maximum number of epochs | 40 |
| `--batch_size` | Batch size | 20 |
| `--bptt` | Sequence length | 35 |
| `--dropout` | Dropout rate | 0.2 |
| `--tied` | Tie word embedding and softmax weights | False |
| `--nhead` | Number of attention heads (Transformer only) | 2 |

### Generation Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--checkpoint` | Path to the model checkpoint | `./model.pt` |
| `--outf` | Output file for generated text | `generated.txt` |
| `--words` | Number of words to generate | 1000 |
| `--temperature` | Temperature for sampling (higher = more diverse) | 1.0 |

Sources: [word_language_model/main.py:13-53](), [word_language_model/generate.py:12-31]()

## Implementation Details

### Weight Tying

The model supports weight tying between the input embedding and output projection layers, as described in research papers:
- "Using the Output Embedding to Improve Language Models" (Press & Wolf 2016)
- "Tying Word Vectors and Word Classifiers: A Loss Framework for Language Modeling" (Inan et al. 2016)

This technique shares parameters between the input embedding and output projection matrices, typically improving model performance.

### Backpropagation Through Time

For RNN-based models, the system uses truncated backpropagation through time (BPTT) to manage computational requirements. The `bptt` parameter controls the sequence length used during training.

The `repackage_hidden` function is used to detach hidden states from their computation history, preventing backpropagation beyond the current sequence:

```python
def repackage_hidden(h):
    if isinstance(h, torch.Tensor):
        return h.detach()
    else:
        return tuple(repackage_hidden(v) for v in h)
```

Sources: [word_language_model/model.py:25-34](), [word_language_model/main.py:121-127]()

## File Structure

The implementation consists of the following key files:

| File | Purpose |
|------|---------|
| `data.py` | Data processing utilities (Dictionary and Corpus classes) |
| `model.py` | Model definitions (RNNModel and TransformerModel) |
| `main.py` | Training script |
| `generate.py` | Text generation script |

Sources: [word_language_model/data.py:1-48](), [word_language_model/model.py:1-145](), [word_language_model/main.py:1-262](), [word_language_model/generate.py:1-87]()

---

# Page: Language Translation

# Language Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [language_translation/README.md](language_translation/README.md)
- [language_translation/main.py](language_translation/main.py)
- [language_translation/src/data.py](language_translation/src/data.py)
- [language_translation/src/model.py](language_translation/src/model.py)

</details>



## Purpose and Scope

This document details the language translation system implemented in the PyTorch Examples repository. The system demonstrates how to build and use transformer-based neural networks for machine translation tasks. It follows an architecture similar to the one presented in the "Attention is All You Need" paper, showcasing a practical implementation of the transformer model for sequence-to-sequence tasks.

The language translation example specifically covers:
- Building a transformer-based translation model
- Processing parallel text data for machine translation
- Training sequence-to-sequence models
- Performing inference for text translation

For other NLP examples like word language modeling, see [Word Language Modeling](#3.1).

Sources: [language_translation/README.md:1-4]()

## System Overview

The language translation system consists of three main components: the data processing pipeline, the transformer model, and the training/inference infrastructure.

### System Architecture

```mermaid
flowchart TD
    subgraph "Data Processing"
        DATA["get_data()"] --> TOK["Tokenizers (spaCy)"]
        TOK --> VOC["Vocabulary Building"]
        VOC --> TFM["Text Transformations"]
        TFM --> DL["DataLoader Creation"]
    end

    subgraph "Model Architecture"
        EMB["Embeddings"] --> POS["PositionalEncoding"]
        POS --> TR["Transformer"]
        TR --> FF["Linear Output Layer"]
    end

    subgraph "Training & Inference"
        TRAIN["train()"] --> MODEL["Translator Model"]
        VAL["validate()"] --> MODEL
        MODEL --> INF["inference()"]
        INF --> GD["greedy_decode()"]
    end

    DATA --> TRAIN
    DATA --> VAL
    DATA --> INF
    MODEL --- EMB
```

Sources: [language_translation/main.py:9-13](), [language_translation/src/model.py:28-98](), [language_translation/src/data.py:19-96]()

## Data Processing Pipeline

The system uses the Multi30k dataset, which contains parallel text data in multiple languages. By default, it's set up for German to English translation, but it can be configured for other language pairs supported by spaCy.

### Data Flow

```mermaid
flowchart LR
    subgraph "Data Source"
        MULTI["Multi30k Dataset"]
    end

    subgraph "Text Processing"
        TOK["Language Tokenizers"]
        VOCAB["Vocabulary Objects"]
        SPECIAL["Special Tokens (<bos>, <eos>, etc.)"]
        TRANS["Text Transformations"]
    end

    subgraph "Batch Processing"
        PAD["Padding Sequences"]
        MASK["Mask Creation"]
        BATCH["Batch Collation"]
    end

    MULTI --> TOK
    TOK --> VOCAB
    SPECIAL --> VOCAB
    VOCAB --> TRANS
    TRANS --> PAD
    PAD --> BATCH
    SPECIAL --> MASK
    BATCH --> TRAIN["Training Pipeline"]
```

The data processing includes:

1. **Dataset Loading**: The Multi30k dataset is loaded through torchtext
2. **Tokenization**: Language-specific tokenizers from spaCy
3. **Vocabulary Building**: Creating mappings between tokens and indices
4. **Special Token Handling**: Adding `<bos>`, `<eos>`, `<pad>`, and `<unk>` tokens
5. **Batch Processing**: Padding sequences and creating attention masks

Sources: [language_translation/src/data.py:19-96](), [language_translation/src/data.py:98-117]()

### Key Data Processing Functions

| Function | Purpose |
|----------|---------|
| `get_data()` | Loads dataset, creates tokenizers, builds vocabularies, and prepares DataLoaders |
| `_yield_tokens()` | Helper function to yield tokenized data |
| `create_mask()` | Creates various masks needed for the transformer architecture |
| `generate_square_subsequent_mask()` | Generates causal masks for decoder self-attention |

Sources: [language_translation/src/data.py:19-96](), [language_translation/src/data.py:98-117]()

## Model Architecture

The translation model is built on the transformer architecture, which uses self-attention mechanisms instead of recurrent connections.

### Translator Model Structure

```mermaid
flowchart TD
    subgraph "Encoder Side"
        SRC["Source Tokens"] --> SRCEMB["Source Embedding"]
        SRCEMB --> POSENC["Positional Encoding"]
        POSENC --> ENC["Transformer Encoder"]
        ENC --> MEM["Memory"]
    end

    subgraph "Decoder Side"
        TGT["Target Tokens"] --> TGTEMB["Target Embedding"]
        TGTEMB --> POSDEC["Positional Encoding"]
        POSDEC --> DEC["Transformer Decoder"]
        MEM --> DEC
        DEC --> FFOUT["Feed-Forward Output Layer"]
        FFOUT --> PROB["Probability Distribution"]
    end
```

The model consists of:

1. **Embeddings**: Converting token indices to vectors for both source and target languages
2. **Positional Encoding**: Adding position information to the embedding vectors
3. **Transformer**: Multi-head attention and feed-forward layers 
4. **Output Layer**: Linear layer that produces logits over the target vocabulary

Sources: [language_translation/src/model.py:28-98]()

### Model Components

| Component | Purpose |
|-----------|---------|
| `Translator` | Main model class that integrates all components |
| `PositionalEncoding` | Adds positional information to token embeddings |
| `nn.Transformer` | PyTorch's implementation of the transformer architecture |
| `forward()` | Full forward pass for training |
| `encode()` | Encodes source sequences into representations |
| `decode()` | Decodes target sequences using encoded representations |

The model uses separate methods for encoding and decoding to support the inference process, where decoding happens token by token.

Sources: [language_translation/src/model.py:7-27](), [language_translation/src/model.py:28-98]()

## Training Process

The training process follows the standard sequence-to-sequence training approach:

1. **Data Preparation**: Source and target sequences are processed and masked
2. **Forward Pass**: Sequences are passed through the model to get predictions
3. **Loss Calculation**: Cross-entropy loss is computed, ignoring padding tokens
4. **Backpropagation**: Gradients are calculated and used to update model parameters
5. **Validation**: Model is evaluated on a validation set after each epoch

### Training Flow

```mermaid
flowchart TD
    DATA["Data Loading"] --> EPOCH["For Each Epoch"]
    EPOCH --> BATCH["For Each Batch"]
    BATCH --> PREP["Prepare Inputs/Masks"]
    PREP --> FWD["Forward Pass"]
    FWD --> LOSS["Calculate Loss"]
    LOSS --> BACK["Backpropagation"]
    BACK --> OPT["Optimizer Step"]
    OPT --> NEXT["Next Batch"]
    NEXT --> |"Loop"| BATCH
    NEXT --> |"End of Epoch"| VAL["Validation"]
    VAL --> SAVE["Save Model if Best"]
    SAVE --> NEXTEP["Next Epoch"]
    NEXTEP --> |"Loop"| EPOCH
```

The training loop handles:
- Creation of appropriate masks for the transformer
- Tracking and logging of training and validation losses
- Saving the best model based on validation performance

Sources: [language_translation/main.py:108-150](), [language_translation/main.py:153-181](), [language_translation/main.py:184-248]()

## Inference Process

The inference process uses a greedy decoding strategy to generate translations:

1. **Encode Input**: The source sentence is encoded using the encoder
2. **Iterative Decoding**: Starting with a `<bos>` token, the decoder generates one token at a time
3. **Token Selection**: At each step, the token with the highest probability is selected
4. **Termination**: The process continues until an `<eos>` token is generated or max length is reached

### Inference Flow

```mermaid
flowchart TD
    INPUT["User Input"] --> TOK["Tokenize Input"]
    TOK --> ENC["Encode Source Sequence"]
    ENC --> INIT["Initialize with <bos> Token"]
    INIT --> LOOP["Decoding Loop"]
    LOOP --> MASK["Create Decoder Mask"]
    MASK --> DEC["Decode Current Sequence"]
    DEC --> PROB["Get Token Probabilities"]
    PROB --> SELECT["Select Highest Probability Token"]
    SELECT --> ADD["Add Token to Output Sequence"]
    ADD --> CHECK["Check if <eos> or Max Length"]
    CHECK --> |"Not Done"| LOOP
    CHECK --> |"Done"| DETOK["Detokenize Output"]
    DETOK --> CLEAN["Remove Special Tokens"]
    CLEAN --> OUTPUT["Return Translation"]
```

The `greedy_decode()` function implements this process, generating translations one token at a time.

Sources: [language_translation/main.py:17-50](), [language_translation/main.py:53-107]()

## Usage Guide

### Requirements and Setup

The system requires:
- PyTorch
- torchtext
- spaCy language models for desired languages

Installation steps:
```bash
pip install -r requirements.txt
python -m spacy download en  # For English
python -m spacy download de  # For German
```

Sources: [language_translation/README.md:5-26]()

### Training a Model

To train a translation model with default settings (German to English):
```bash
python main.py
```

To train for a different language pair:
```bash
python main.py --src en --tgt fr  # English to French
```

Key training parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--src` | Source language | `de` |
| `--tgt` | Target language | `en` |
| `--epochs` | Number of training epochs | 30 |
| `--batch` | Batch size | 128 |
| `--lr` | Learning rate | 1e-4 |
| `--enc_layers` | Encoder layers | 5 |
| `--dec_layers` | Decoder layers | 5 |
| `--embed_size` | Embedding dimension | 512 |
| `--attn_heads` | Attention heads | 8 |

Sources: [language_translation/main.py:252-298](), [language_translation/README.md:28-41]()

### Running Inference

To translate sentences with a trained model:
```bash
python main.py --inference --model_path /path/to/model
```

This opens an interactive interface where you can type sentences to translate.

Sources: [language_translation/main.py:53-107](), [language_translation/README.md:43-49]()

## Implementation Details

### Key Files

| File | Purpose |
|------|---------|
| `main.py` | Contains training and inference logic |
| `src/model.py` | Defines the transformer-based translation model |
| `src/data.py` | Handles data loading and preprocessing |

Sources: [language_translation/main.py:1-306](), [language_translation/src/model.py:1-98](), [language_translation/src/data.py:1-135]()

---

# Page: Generative Models

# Generative Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dcgan/README.md](dcgan/README.md)
- [dcgan/main.py](dcgan/main.py)
- [fast_neural_style/README.md](fast_neural_style/README.md)
- [fast_neural_style/neural_style/neural_style.py](fast_neural_style/neural_style/neural_style.py)
- [legacy/snli/train.py](legacy/snli/train.py)
- [run_python_examples.sh](run_python_examples.sh)
- [siamese_network/README.md](siamese_network/README.md)
- [siamese_network/main.py](siamese_network/main.py)
- [super_resolution/README.md](super_resolution/README.md)
- [super_resolution/main.py](super_resolution/main.py)
- [vae/README.md](vae/README.md)
- [vae/main.py](vae/main.py)

</details>



## Purpose and Scope

This document provides an overview of the generative model implementations available in the PyTorch Examples repository. Generative models are machine learning methods that learn to generate new data samples resembling their training data. This page covers the two primary generative model implementations in the repository:

1. Variational Autoencoder (VAE)
2. Deep Convolutional Generative Adversarial Network (DCGAN)

For information about related techniques like neural style transfer, see [Neural Style Transfer](#2.4).

## Overview of Included Models

The repository includes carefully implemented versions of two fundamental generative modeling approaches:

| Model | Architecture | Training Method | Primary Use Case | Implementation |
|-------|-------------|-----------------|------------------|----------------|
| VAE | Encoder-Decoder | Maximum likelihood with KL regularization | Image generation, anomaly detection | [vae/main.py]() |
| DCGAN | Generator-Discriminator | Adversarial training | Realistic image synthesis | [dcgan/main.py]() |

Both models demonstrate different approaches to learning data distributions and generating new samples from these distributions.

Sources: [vae/main.py](), [dcgan/main.py](), [vae/README.md](), [dcgan/README.md]()

## Generative Model Architectures

### Overall System Architecture

```mermaid
graph TB
    subgraph "VAE System"
        Data1["MNIST Dataset"] --> VAEModel["VAE Model"]
        VAEModel --> ReconLoss["Reconstruction Loss"]
        VAEModel --> KLLoss["KL Divergence Loss"]
        ReconLoss --> TotalLoss1["Total VAE Loss"]
        KLLoss --> TotalLoss1
        TotalLoss1 --> VAEOptimizer["Adam Optimizer"]
        VAEOptimizer --> VAEModel
    end

    subgraph "DCGAN System"
        Data2["Image Dataset"] --> DModel["Discriminator"]
        DModel --> DLoss["Discriminator Loss"]
        RandNoise["Random Noise"] --> GModel["Generator"]
        GModel --> FakeImg["Fake Images"]
        FakeImg --> DModel
        FakeImg --> GLoss["Generator Loss"]
        DLoss --> DOptimizer["Adam Optimizer (D)"]
        GLoss --> GOptimizer["Adam Optimizer (G)"]
        DOptimizer --> DModel
        GOptimizer --> GModel
    end
```

Sources: [vae/main.py:47-73](), [vae/main.py:81-90](), [dcgan/main.py:133-165](), [dcgan/main.py:175-206](), [run_python_examples.sh:33-36](), [run_python_examples.sh:135-138]()

## Variational Autoencoder (VAE)

The VAE implementation trains a model that learns a compressed probabilistic representation of the MNIST dataset of handwritten digits.

### Architecture and Implementation

```mermaid
graph LR
    subgraph "VAE"
        Input["Input x<br/>(784)"] --> Encoder["Encoder Network"]
        Encoder --> Mu["fc21: μ<br/>(20)"]
        Encoder --> LogVar["fc22: logvar<br/>(20)"]
        Mu --> Reparam["reparameterize()"]
        LogVar --> Reparam
        Reparam --> Z["Latent z<br/>(20)"]
        Z --> Decoder["Decoder Network"]
        Decoder --> Output["Output x'<br/>(784)"]
    end
```

The VAE's neural network architecture is implemented in [vae/main.py:47-73]() with the following key components:

1. **Encoder**: Converts input images to parameters (μ, logvar) of a distribution in latent space
   - fc1: Linear(784, 400) with ReLU activation
   - fc21: Linear(400, 20) for mean (μ)
   - fc22: Linear(400, 20) for log variance (logvar)

2. **Reparameterization**: Samples from the distribution using the reparameterization trick
   - z = μ + σ * ε, where σ = exp(0.5 * logvar) and ε is random noise

3. **Decoder**: Maps samples from latent space back to image space
   - fc3: Linear(20, 400) with ReLU activation
   - fc4: Linear(400, 784) with Sigmoid activation

### Loss Function and Training

The VAE is trained using a combination of reconstruction loss and KL divergence:

```
loss = BCE(recon_x, x) + KLD(μ, logvar)
```

Where:
- BCE is binary cross-entropy measuring reconstruction quality
- KLD is Kullback-Leibler divergence, regularizing the latent space distribution to approximate a standard normal distribution

The training loop processes batches of MNIST data, performs forward and backward passes, and updates model parameters using the Adam optimizer with a learning rate of 1e-3.

### Sample Generation and Usage

To generate new samples, the VAE samples random vectors from the latent space and passes them through the decoder:

```python
sample = torch.randn(64, 20)  # Sample from standard normal distribution
generated_images = model.decode(sample)
```

To run the VAE example:
```bash
python vae/main.py --epochs 10
```

Sources: [vae/main.py:47-73](), [vae/main.py:81-90](), [vae/main.py:93-111](), [vae/main.py:132-140](), [run_python_examples.sh:135-138]()

## Deep Convolutional GAN (DCGAN)

The DCGAN implementation generates realistic images through an adversarial training process between two networks.

### Architecture and Implementation

#### Generator Architecture

```mermaid
graph TB
    Noise["Noise z<br/>(nz×1×1)"] --> ConvT1["ConvTranspose2d<br/>(nz→ngf*8, 4×4)"]
    ConvT1 --> BN1["BatchNorm2d + ReLU"]
    BN1 --> ConvT2["ConvTranspose2d<br/>(ngf*8→ngf*4, 4×4)"]
    ConvT2 --> BN2["BatchNorm2d + ReLU"]
    BN2 --> ConvT3["ConvTranspose2d<br/>(ngf*4→ngf*2, 4×4)"]
    ConvT3 --> BN3["BatchNorm2d + ReLU"]
    BN3 --> ConvT4["ConvTranspose2d<br/>(ngf*2→ngf, 4×4)"]
    ConvT4 --> BN4["BatchNorm2d + ReLU"]
    BN4 --> ConvT5["ConvTranspose2d<br/>(ngf→nc, 4×4)"]
    ConvT5 --> Tanh["Tanh"]
    Tanh --> Image["Output Image<br/>(nc×64×64)"]
```

#### Discriminator Architecture

```mermaid
graph TB
    Image["Input Image<br/>(nc×64×64)"] --> Conv1["Conv2d<br/>(nc→ndf, 4×4)"]
    Conv1 --> LReLU1["LeakyReLU(0.2)"]
    LReLU1 --> Conv2["Conv2d<br/>(ndf→ndf*2, 4×4)"]
    Conv2 --> BN1["BatchNorm2d + LeakyReLU(0.2)"]
    BN1 --> Conv3["Conv2d<br/>(ndf*2→ndf*4, 4×4)"]
    Conv3 --> BN2["BatchNorm2d + LeakyReLU(0.2)"]
    BN2 --> Conv4["Conv2d<br/>(ndf*4→ndf*8, 4×4)"]
    Conv4 --> BN3["BatchNorm2d + LeakyReLU(0.2)"]
    BN3 --> Conv5["Conv2d<br/>(ndf*8→1, 4×4)"]
    Conv5 --> Sigmoid["Sigmoid"]
    Sigmoid --> Output["Output<br/>(Real/Fake)"]
```

Where:
- nc: number of image channels (1 for grayscale, 3 for RGB)
- nz: size of the latent vector (100 by default)
- ngf: number of generator filters (64 by default)
- ndf: number of discriminator filters (64 by default)

### Training Process

The DCGAN training process involves alternating between two key steps:

1. **Training the Discriminator**:
   - First on real images to maximize log(D(x))
   - Then on fake images to maximize log(1-D(G(z)))

2. **Training the Generator**:
   - To maximize log(D(G(z))) (to fool the discriminator)

This adversarial process is implemented in [dcgan/main.py:228-283]().

### Multi-Dataset Support and Usage

The DCGAN implementation supports multiple datasets:
- CIFAR10
- LSUN
- MNIST
- ImageNet
- Custom folders

To run the DCGAN example:
```bash
python dcgan/main.py --dataset cifar10 --dataroot ./data --cuda
```

For quick testing, use the fake dataset option:
```bash
python dcgan/main.py --dataset fake --dry-run
```

Sources: [dcgan/main.py:133-165](), [dcgan/main.py:175-206](), [dcgan/main.py:228-283](), [dcgan/README.md:1-50](), [run_python_examples.sh:33-36]()

## Comparison and Use Cases

Both generative models serve different purposes and have different strengths:

| Characteristic | VAE | DCGAN |
|----------------|-----|-------|
| Training Stability | More stable | Can be unstable (mode collapse) |
| Image Quality | Generally blurrier | Usually sharper |
| Latent Space | Structured, continuous | Less structured |
| Sampling Control | Interpolation possible | Less control over specific features |
| Architecture | Fully connected in example | Convolutional |
| Training Speed | Faster | Slower (requires balancing G & D) |

### When to Use Each Model

**Use VAE when:**
- You need a structured latent space for interpolation or controlled generation
- Training stability is a priority
- You're interested in both generation and anomaly detection
- Computational resources are limited

**Use DCGAN when:**
- You need higher quality image generation
- Maximum visual fidelity is required
- You have sufficient computational resources
- You're working with complex image datasets

Sources: [vae/main.py](), [dcgan/main.py](), [run_python_examples.sh:33-36](), [run_python_examples.sh:135-138]()

## Integration with PyTorch Examples Repository

The generative models are integrated into the PyTorch Examples repository's testing infrastructure through the `run_python_examples.sh` script. This ensures that the implementations remain functional as PyTorch evolves.

```mermaid
graph LR
    subgraph "Testing Infrastructure"
        RunScript["run_python_examples.sh"] --> VAEFunc["vae() function"]
        RunScript --> DCGANFunc["dcgan() function"]
        VAEFunc --> VAEExec["python main.py --epochs 1"]
        DCGANFunc --> DCGANExec["python main.py --dataset fake --cuda --mps --dry-run"]
    end
    
    subgraph "Examples Repository"
        VAEExec --> VAEDir["vae/"]
        DCGANExec --> DCGANDir["dcgan/"]
    end
```

The integration ensures that:
- Both generative models can be tested quickly
- Tests run on available hardware (CPU, CUDA, MPS)
- Both implementations remain compatible with the latest PyTorch versions

Sources: [run_python_examples.sh:33-36](), [run_python_examples.sh:135-138](), [run_python_examples.sh:190-209]()

## Related Examples

For more examples related to generative modeling and image processing in the repository:

- [Variational Autoencoder](#4.1) - Detailed explanation of the VAE implementation
- [Deep Convolutional GAN](#4.2) - Detailed explanation of the DCGAN implementation
- [Neural Style Transfer](#2.4) - Another generative approach for applying artistic styles to images
- [Super Resolution](#2.3) - Technique for increasing image resolution using neural networks
- [Computer Vision Examples](#2) - Additional examples for image processing and analysis

---

# Page: Variational Autoencoder

# Variational Autoencoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dcgan/README.md](dcgan/README.md)
- [fast_neural_style/README.md](fast_neural_style/README.md)
- [fast_neural_style/neural_style/neural_style.py](fast_neural_style/neural_style/neural_style.py)
- [legacy/snli/train.py](legacy/snli/train.py)
- [super_resolution/README.md](super_resolution/README.md)
- [super_resolution/main.py](super_resolution/main.py)
- [vae/README.md](vae/README.md)
- [vae/main.py](vae/main.py)

</details>



## Purpose and Scope

This document describes the implementation and functionality of the Variational Autoencoder (VAE) example in the PyTorch examples repository. It focuses on the basic VAE model that demonstrates unsupervised learning on the MNIST dataset. The implementation follows the concepts presented in the paper "Auto-Encoding Variational Bayes" by Kingma and Welling, with modifications to improve convergence speed.

For information about other generative models like GANs, see [Deep Convolutional GAN](#4.2).

## Overview

The VAE implementation demonstrates how to build a generative model that learns a compressed latent representation of input data while enabling both reconstruction of original samples and generation of new samples. This example uses a fully-connected neural network architecture to encode MNIST digit images to a low-dimensional latent space and decode them back to pixel space.

### High-Level System Architecture

```mermaid
graph TD
    subgraph "VAE Architecture"
        I["Input Image (28x28)"] --> E["Encoder"]
        E --> MU["mu Layer"]
        E --> LOGVAR["logvar Layer"]
        MU --> R["Reparameterization"]
        LOGVAR --> R
        R --> Z["Latent Vector z (20D)"]
        Z --> D["Decoder"]
        D --> O["Output Image (28x28)"]
    end
    
    subgraph "Training Process"
        L1["BCE Loss"] --> LOSS["Total Loss"]
        L2["KL Divergence"] --> LOSS
        LOSS --> OPT["Adam Optimizer"]
    end
```

Sources: [vae/main.py:47-73](), [vae/main.py:80-90]()

## Model Implementation

The VAE is implemented as a PyTorch module that consists of an encoder, a reparameterization mechanism, and a decoder.

### VAE Class Structure

```mermaid
classDiagram
    class VAE {
        +fc1 : nn.Linear(784, 400)
        +fc21 : nn.Linear(400, 20)
        +fc22 : nn.Linear(400, 20)
        +fc3 : nn.Linear(20, 400)
        +fc4 : nn.Linear(400, 784)
        +encode(x)
        +reparameterize(mu, logvar)
        +decode(z)
        +forward(x)
    }
    note for VAE "Maps 28x28 MNIST images\nto/from 20D latent space"
```

Sources: [vae/main.py:47-73]()

### Encoder

The encoder transforms the input image into two vectors of size 20: one representing the mean (μ) and the other representing the log-variance (log σ²) of the latent space distribution.

```
Input (784) → fc1 (400) → ReLU → fc21 (20, μ)
                         ↘ fc22 (20, log σ²)
```

The encoder implementation consists of:
- A shared fully connected layer (`fc1`) that maps the flattened 784-dimensional input (28×28 image) to a 400-dimensional hidden representation
- Two parallel fully connected layers (`fc21` and `fc22`) that map the hidden representation to the mean and log-variance of the latent distribution

Sources: [vae/main.py:51-53](), [vae/main.py:57-59]()

### Reparameterization Trick

The reparameterization trick enables backpropagation through the sampling operation by expressing the random sampling as a deterministic function of the mean, standard deviation, and an auxiliary noise variable.

```mermaid
graph LR
    MU["μ"] --> ADD["+ (Add)"]
    STD["σ"] --> MUL["× (Multiply)"]
    EPS["ε ~ N(0,1)"] --> MUL
    MUL --> ADD
    ADD --> Z["z (Latent Vector)"]
```

In code, this is performed by:
1. Computing the standard deviation from log-variance: `std = exp(0.5 * logvar)`
2. Sampling random noise from a standard normal distribution: `eps = randn_like(std)`
3. Computing the latent vector: `z = mu + eps * std`

Sources: [vae/main.py:61-64]()

### Decoder

The decoder transforms the latent vector back to the original image space:

```
Latent (20) → fc3 (400) → ReLU → fc4 (784) → Sigmoid → Output (784)
```

The decoder consists of:
- A fully connected layer (`fc3`) that maps the 20-dimensional latent vector to a 400-dimensional hidden representation
- A fully connected layer (`fc4`) that maps the hidden representation to the 784-dimensional output
- A sigmoid activation function to ensure pixel values are between 0 and 1

Sources: [vae/main.py:54-55](), [vae/main.py:66-68]()

## Loss Function

The VAE loss function consists of two components:

1. **Reconstruction Loss (Binary Cross-Entropy)**: Measures how well the decoder reconstructs the input image
2. **Kullback-Leibler Divergence**: Ensures the learned latent distribution is close to a standard normal distribution

```mermaid
graph TD
    X["Input x"] --> MODEL["VAE Model"]
    MODEL --> RECON_X["Reconstructed x"]
    MODEL --> MU["μ"]
    MODEL --> LOGVAR["log σ²"]
    
    X --> BCE["Binary Cross-Entropy"]
    RECON_X --> BCE
    
    MU --> KLD["KL Divergence"]
    LOGVAR --> KLD
    
    BCE --> LOSS["Total Loss = BCE + KLD"]
    KLD --> LOSS
```

The mathematical formula for the KL divergence term is:
```
KLD = -0.5 * sum(1 + log(σ²) - μ² - σ²)
```

Sources: [vae/main.py:80-90]()

## Training Process

The training process consists of the following steps:

1. **Data Loading**: The MNIST dataset is loaded and transformed to tensors
2. **Model Initialization**: The VAE model and Adam optimizer are initialized
3. **Training Loop**: For each epoch, the model processes batches of images and updates parameters

### Data Loading

```mermaid
graph LR
    MNIST["MNIST Dataset"] --> TRANSFORM["ToTensor Transform"]
    TRANSFORM --> LOADER["DataLoader"]
    LOADER --> BATCH["Training Batches"]
```

Sources: [vae/main.py:37-44]()

### Training Loop

For each epoch, the model:
1. Processes each batch of images
2. Computes the forward pass to get reconstructions, means, and log-variances
3. Calculates the loss function
4. Performs backpropagation and parameter updates
5. Logs training progress at regular intervals

The training function implementation tracks and displays the average loss per epoch and per batch.

Sources: [vae/main.py:93-111]()

## Testing and Evaluation

During testing, the model:
1. Processes test batches to calculate test loss
2. Generates reconstructions of test images
3. Saves comparison images showing original and reconstructed samples

```mermaid
graph TD
    TEST_DATA["Test Data"] --> MODEL["VAE Model"]
    MODEL --> RECON["Reconstructed Images"]
    MODEL --> MU["μ"]
    MODEL --> LOGVAR["log σ²"]
    
    TEST_DATA --> LOSS_CALC["Loss Calculation"]
    RECON --> LOSS_CALC
    MU --> LOSS_CALC
    LOGVAR --> LOSS_CALC
    
    LOSS_CALC --> TEST_LOSS["Test Loss"]
    
    TEST_DATA --> VIZ["Visualization"]
    RECON --> VIZ
    VIZ --> SAVE["Save Comparison Images"]
```

The test function saves reconstructed images to the `results` directory as `reconstruction_{epoch}.png`.

Sources: [vae/main.py:114-130]()

## Generating New Samples

After training, the model can generate new samples by:
1. Sampling random vectors from a standard normal distribution in the latent space
2. Passing these vectors through the decoder to generate new images

```mermaid
graph LR
    RANDN["Random Normal Samples"] --> DECODER["Decoder"]
    DECODER --> SAMPLES["Generated Samples"]
    SAMPLES --> SAVE["Save Generated Images"]
```

Generated images are saved to the `results` directory as `sample_{epoch}.png`.

Sources: [vae/main.py:136-140]()

## Command-Line Interface

The example provides several command-line arguments to customize the training process:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--batch-size` | int | 128 | Input batch size for training |
| `--epochs` | int | 10 | Number of epochs to train |
| `--no-cuda` | flag | False | Disables CUDA training |
| `--no-mps` | flag | False | Disables macOS GPU training |
| `--seed` | int | 1 | Random seed |
| `--log-interval` | int | 10 | Batches to wait before logging status |

Sources: [vae/main.py:11-23](), [vae/README.md:14-20]()

## Usage

To run the example:

1. Install the required dependencies:
```bash
pip install -r requirements.txt
```

2. Run the training script:
```bash
python main.py
```

3. To customize training parameters, use the command-line arguments:
```bash
python main.py --batch-size 64 --epochs 20 --log-interval 20
```

The training process will generate:
- Loss statistics during training
- Reconstruction images showing original vs. reconstructed samples
- Generated samples from random points in the latent space

Sources: [vae/README.md:6-20]()

## Code Mapping

```mermaid
graph TD
    subgraph "Source Code Organization"
        MAIN["vae/main.py"] --> MODEL["VAE Class"]
        MAIN --> LOSS["loss_function()"]
        MAIN --> TRAIN["train()"]
        MAIN --> TEST["test()"]
        MAIN --> GEN["Sample Generation"]
    end
    
    MODEL --> ENC["encode()"]
    MODEL --> REP["reparameterize()"]
    MODEL --> DEC["decode()"]
    MODEL --> FWD["forward()"]
```

Sources: [vae/main.py]()

---

# Page: Deep Convolutional GAN

# Deep Convolutional GAN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/.clang-format](cpp/.clang-format)
- [cpp/dcgan/README.md](cpp/dcgan/README.md)
- [cpp/dcgan/dcgan.cpp](cpp/dcgan/dcgan.cpp)
- [cpp/dcgan/display_samples.py](cpp/dcgan/display_samples.py)
- [cpp/mnist/README.md](cpp/mnist/README.md)
- [cpp/mnist/mnist.cpp](cpp/mnist/mnist.cpp)
- [cpp/tools/download_mnist.py](cpp/tools/download_mnist.py)
- [dcgan/README.md](dcgan/README.md)
- [dcgan/main.py](dcgan/main.py)
- [fast_neural_style/README.md](fast_neural_style/README.md)
- [fast_neural_style/neural_style/neural_style.py](fast_neural_style/neural_style/neural_style.py)
- [legacy/snli/train.py](legacy/snli/train.py)
- [run_python_examples.sh](run_python_examples.sh)
- [siamese_network/README.md](siamese_network/README.md)
- [siamese_network/main.py](siamese_network/main.py)
- [super_resolution/README.md](super_resolution/README.md)
- [super_resolution/main.py](super_resolution/main.py)
- [vae/README.md](vae/README.md)
- [vae/main.py](vae/main.py)

</details>



## Purpose and Scope

This document describes the Deep Convolutional Generative Adversarial Network (DCGAN) implementation in the PyTorch Examples repository. DCGAN is an architecture that uses convolutional neural networks in a generative adversarial framework to generate realistic images. This implementation follows the architecture guidelines from the paper ["Unsupervised Representation Learning with Deep Convolutional Generative Adversarial Networks"](https://arxiv.org/abs/1511.06434).

For information about other generative models in this codebase, such as Variational Autoencoders, see [Variational Autoencoder](#4.1).

## System Architecture

### DCGAN Overview

The DCGAN consists of two main components: a Generator and a Discriminator, which are trained adversarially. The Generator creates images from random noise vectors, while the Discriminator attempts to distinguish between real images (from a dataset) and fake images (created by the Generator).

```mermaid
graph TD
    Z["Random Noise Vector"] --> G["Generator Network"]
    G --> FAKE["Generated Images"]
    FAKE --> D1["Discriminator Network"]
    REAL["Real Images"] --> D2["Discriminator Network"]
    D1 --> P1["Probability: Real or Fake"]
    D2 --> P2["Probability: Real or Fake"]
    G <-.-> D1
    subgraph "Adversarial Training"
        ADV1["Generator aims to maximize D(G(z))"]
        ADV2["Discriminator aims to maximize D(x) and minimize D(G(z))"]
    end
```

Sources: [dcgan/main.py:133-166](), [dcgan/main.py:175-207](), [dcgan/README.md:1-10]()

### Network Architectures

#### Generator Architecture

The Generator transforms a random noise vector into an image through a series of transposed convolutions (also known as deconvolutions).

```mermaid
graph TD
    Input["Input: Noise Vector (nz×1×1)"] --> TCONV1["ConvTranspose2d(nz, ngf*8, 4, 1, 0)"]
    TCONV1 --> BN1["BatchNorm2d(ngf*8)"]
    BN1 --> RELU1["ReLU"]
    RELU1 --> TCONV2["ConvTranspose2d(ngf*8, ngf*4, 4, 2, 1)"]
    TCONV2 --> BN2["BatchNorm2d(ngf*4)"]
    BN2 --> RELU2["ReLU"]
    RELU2 --> TCONV3["ConvTranspose2d(ngf*4, ngf*2, 4, 2, 1)"]
    TCONV3 --> BN3["BatchNorm2d(ngf*2)"]
    BN3 --> RELU3["ReLU"]
    RELU3 --> TCONV4["ConvTranspose2d(ngf*2, ngf, 4, 2, 1)"]
    TCONV4 --> BN4["BatchNorm2d(ngf)"]
    BN4 --> RELU4["ReLU"]
    RELU4 --> TCONV5["ConvTranspose2d(ngf, nc, 4, 2, 1)"]
    TCONV5 --> TANH["Tanh Activation"]
    TANH --> Output["Output: Image (nc×64×64)"]
```

Sources: [dcgan/main.py:133-166]()

#### Discriminator Architecture

The Discriminator processes an image through a series of convolutional layers to determine if the image is real or generated.

```mermaid
graph TD
    Input["Input: Image (nc×64×64)"] --> CONV1["Conv2d(nc, ndf, 4, 2, 1)"]
    CONV1 --> LRELU1["LeakyReLU(0.2)"]
    LRELU1 --> CONV2["Conv2d(ndf, ndf*2, 4, 2, 1)"]
    CONV2 --> BN1["BatchNorm2d(ndf*2)"]
    BN1 --> LRELU2["LeakyReLU(0.2)"]
    LRELU2 --> CONV3["Conv2d(ndf*2, ndf*4, 4, 2, 1)"]
    CONV3 --> BN2["BatchNorm2d(ndf*4)"]
    BN2 --> LRELU3["LeakyReLU(0.2)"]
    LRELU3 --> CONV4["Conv2d(ndf*4, ndf*8, 4, 2, 1)"]
    CONV4 --> BN3["BatchNorm2d(ndf*8)"]
    BN3 --> LRELU4["LeakyReLU(0.2)"]
    LRELU4 --> CONV5["Conv2d(ndf*8, 1, 4, 1, 0)"]
    CONV5 --> SIGMOID["Sigmoid Activation"]
    SIGMOID --> Output["Output: Probability (0-1)"]
```

Sources: [dcgan/main.py:175-207]()

## Implementation Details

### Python Implementation

The Python implementation consists of the following key components:

#### Network Classes

1. **Generator Class**: Implements the architecture for generating images from noise vectors.
   - Custom weights initialization with normal distribution (mean=0, std=0.02)
   - Sequential architecture with transposed convolutions, batch normalization, and ReLU activations
   - Final Tanh activation to produce image values in the range [-1, 1]

2. **Discriminator Class**: Implements the architecture for classifying images as real or fake.
   - Custom weights initialization matching the Generator
   - Sequential architecture with convolutions, batch normalization, and LeakyReLU activations
   - Final Sigmoid activation to produce probability in the range [0, 1]

#### Training Process

The training process follows the standard GAN training procedure:

```mermaid
graph TD
    subgraph "For each epoch and batch"
        START["Start Iteration"] --> TRAIND["Train Discriminator"]
        TRAIND --> TRAING["Train Generator"]
        
        subgraph "Train Discriminator"
            D1["1. Zero Discriminator gradients"] --> D2["2. Process real images"]
            D2 --> D3["3. Compute real loss: BCE(D(real), 1)"]
            D3 --> D4["4. Backpropagate real loss"]
            D4 --> D5["5. Generate fake images"]
            D5 --> D6["6. Compute fake loss: BCE(D(fake), 0)"]
            D6 --> D7["7. Backpropagate fake loss"]
            D7 --> D8["8. Update Discriminator: optimizer.step()"]
        end
        
        subgraph "Train Generator"
            G1["1. Zero Generator gradients"] --> G2["2. Use fake images again"]
            G2 --> G3["3. Compute Generator loss: BCE(D(fake), 1)"]
            G3 --> G4["4. Backpropagate Generator loss"]
            G4 --> G5["5. Update Generator: optimizer.step()"]
        end
        
        TRAING --> SAVE["Save samples and checkpoints periodically"]
        SAVE --> NEXT["Next iteration"]
    end
```

Sources: [dcgan/main.py:228-283]()

### C++ Implementation

The repository also includes a C++ implementation of DCGAN using the PyTorch C++ frontend. It follows the same general architecture and training procedure but is adapted for C++ usage.

```mermaid
graph TD
    MAIN["main()"] --> INIT["Initialize Models and Optimizers"]
    INIT --> TRAIN["Training Loop"]
    TRAIN --> TD["Train Discriminator"]
    TRAIN --> TG["Train Generator"]
    TD --> SAVE["Save Checkpoints"]
    TG --> SAVE
    SAVE --> SAMPLE["Generate Sample Images"]
```

Sources: [cpp/dcgan/dcgan.cpp:31-215]()

## Parameter Configuration

The DCGAN implementation provides various parameters that can be configured through command-line arguments:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `--dataset` | Dataset type (cifar10, lsun, mnist, imagenet, folder, lfw, fake) | Required |
| `--dataroot` | Path to dataset | Required (except for fake) |
| `--workers` | Number of data loading workers | 2 |
| `--batchSize` | Input batch size | 64 |
| `--imageSize` | Height/width of input image to network | 64 |
| `--nz` | Size of latent z vector | 100 |
| `--ngf` | Number of generator filters | 64 |
| `--ndf` | Number of discriminator filters | 64 |
| `--niter` | Number of epochs to train for | 25 |
| `--lr` | Learning rate | 0.0002 |
| `--beta1` | Beta1 parameter for Adam optimizer | 0.5 |
| `--cuda` | Enable CUDA | False |
| `--mps` | Enable macOS GPU training | False |
| `--ngpu` | Number of GPUs to use | 1 |
| `--netG` | Path to generator checkpoint (to continue training) | '' |
| `--netD` | Path to discriminator checkpoint (to continue training) | '' |
| `--outf` | Folder to output images and checkpoints | '.' |
| `--manualSeed` | Manual random seed | None |
| `--classes` | Comma-separated list of LSUN classes | 'bedroom' |

Sources: [dcgan/main.py:16-36](), [dcgan/README.md:11-50]()

## Dataset Handling

The implementation supports multiple datasets with appropriate transformations:

```mermaid
graph TD
    DATASET["Dataset Selection"] --> IMAGENET["ImageNet/Folder/LFW"]
    DATASET --> LSUN["LSUN"]
    DATASET --> CIFAR["CIFAR10"]
    DATASET --> MNIST["MNIST"]
    DATASET --> FAKE["FakeData"]
    
    IMAGENET --> T1["Resize(imageSize)"]
    T1 --> T2["CenterCrop(imageSize)"]
    T2 --> T3["ToTensor()"]
    T3 --> T4["Normalize(0.5, 0.5)"]
    
    LSUN --> T5["Same transforms as ImageNet"]
    CIFAR --> T6["Resize(imageSize) + ToTensor() + Normalize"]
    MNIST --> T7["Resize(imageSize) + ToTensor() + Normalize(0.5)"]
    FAKE --> T8["FakeData with ToTensor()"]
```

Sources: [dcgan/main.py:63-104]()

## Training Process Details

### Initialization

1. Random seed initialization for reproducibility
2. Device selection (CUDA, MPS, or CPU)
3. Model initialization with custom weights
4. Adam optimizer initialization for both networks

### Training Loop

For each epoch and batch:

1. **Train Discriminator**:
   - Forward pass with real images
   - Compute loss for real images using BCE loss
   - Generate fake images from noise
   - Compute loss for fake images using BCE loss
   - Combine losses and update discriminator

2. **Train Generator**:
   - Forward pass with fake images through discriminator
   - Compute generator loss (trick the discriminator)
   - Update generator

3. **Visualization and Checkpointing**:
   - Periodically save sample real and fake images
   - Save model checkpoints after each epoch

Sources: [dcgan/main.py:228-283]()

## Integration with Example Framework

The DCGAN example is integrated into the PyTorch Examples repository testing framework, which allows for easy execution and verification:

```mermaid
graph TD
    RUN["run_python_examples.sh"] --> DCGAN_FUNC["dcgan() function"]
    DCGAN_FUNC --> EXEC["Execute: python main.py --dataset fake --cuda/--mps --dry-run"]
    EXEC --> CHECK["Check execution status"]
    CHECK --> LOG["Log success/failure"]
```

Sources: [run_python_examples.sh:33-36](), [run_python_examples.sh:190]()

## Usage Examples

### Basic Training

```bash
python main.py --dataset cifar10 --dataroot ./data --cuda
```

### Resume Training from Checkpoint

```bash
python main.py --dataset lsun --dataroot ./data --classes bedroom --netG ./checkpoints/netG_epoch_10.pth --netD ./checkpoints/netD_epoch_10.pth --cuda
```

### Custom Model Parameters

```bash
python main.py --dataset mnist --dataroot ./data --imageSize 32 --nz 50 --ngf 32 --ndf 32 --niter 50 --lr 0.0001
```

### Using FakeData for Testing

```bash
python main.py --dataset fake --dry-run
```

Sources: [dcgan/README.md:20-50](), [run_python_examples.sh:33-36]()

## Outputs and Artifacts

During training, the model produces several outputs:

1. **Sample Images**:
   - Real samples: `real_samples.png`
   - Fake samples for each epoch: `fake_samples_epoch_XXX.png`

2. **Model Checkpoints**:
   - Generator model after each epoch: `netG_epoch_X.pth`
   - Discriminator model after each epoch: `netD_epoch_X.pth`

3. **Training Logs**:
   - Loss values for Discriminator and Generator
   - Discriminator accuracy metrics (D(x), D(G(z)))

Sources: [dcgan/main.py:267-277](), [dcgan/main.py:282-283](), [dcgan/README.md:7-10]()

---

# Page: Reinforcement Learning Examples

# Reinforcement Learning Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/doc-build.yml](.github/workflows/doc-build.yml)
- [distributed/rpc/batch/reinforce.py](distributed/rpc/batch/reinforce.py)
- [distributed/rpc/rl/README.md](distributed/rpc/rl/README.md)
- [distributed/rpc/rl/main.py](distributed/rpc/rl/main.py)
- [distributed/rpc/rl/requirements.txt](distributed/rpc/rl/requirements.txt)
- [reinforcement_learning/README.md](reinforcement_learning/README.md)
- [reinforcement_learning/actor_critic.py](reinforcement_learning/actor_critic.py)
- [reinforcement_learning/reinforce.py](reinforcement_learning/reinforce.py)
- [reinforcement_learning/requirements.txt](reinforcement_learning/requirements.txt)
- [super_resolution/dataset.py](super_resolution/dataset.py)

</details>



This document provides a detailed overview of the reinforcement learning (RL) implementations available in the PyTorch Examples repository. It covers both basic policy gradient methods and distributed reinforcement learning approaches. For information about other machine learning paradigms, refer to [Computer Vision Examples](#2), [Natural Language Processing Examples](#3), and [Generative Models](#4).

## Overview

The repository contains implementations of two fundamental reinforcement learning algorithms:

1. **REINFORCE Algorithm** - A classic Monte Carlo policy gradient method
2. **Actor-Critic Method** - A hybrid approach combining policy and value-based methods

Additionally, it demonstrates distributed reinforcement learning using PyTorch's RPC (Remote Procedure Call) framework with multiple observers and a single agent.

All examples use the CartPole-v1 environment from OpenAI Gym, where the goal is to balance a pole on a moving cart.

## Basic Policy Gradient Methods

### REINFORCE Algorithm

The REINFORCE algorithm, also known as Monte Carlo policy gradient, learns a policy by directly optimizing the expected return using gradient ascent.

```mermaid
flowchart TD
    subgraph "REINFORCE Algorithm Flow"
        A["Environment: CartPole-v1"] --> B["Agent: Policy Network"]
        B --> C["Action Selection"]
        C --> D["Environment Step"]
        D --> E["Record Reward"]
        E --> F["Episode Complete?"]
        F -->|"No"| B
        F -->|"Yes"| G["Calculate Returns"]
        G --> H["Policy Gradient Update"]
        H --> I["New Episode"]
        I --> A
    end
```

Sources: [reinforcement_learning/reinforce.py]()

Key components of the implementation:

1. **Policy Network**: A simple neural network that maps states to action probabilities
   ```python
   class Policy(nn.Module):
       def __init__(self):
           super(Policy, self).__init__()
           self.affine1 = nn.Linear(4, 128)
           self.dropout = nn.Dropout(p=0.6)
           self.affine2 = nn.Linear(128, 2)
   ```

2. **Action Selection**: Stochastically selects actions according to the policy
   - Converts raw network outputs to action probabilities via softmax
   - Uses `Categorical` distribution to sample actions

3. **Episode Processing**: After each episode, calculates discounted returns and updates the policy
   - Computes advantage as the discounted return
   - Updates policy by maximizing the product of log probabilities and advantages

Sources: [reinforcement_learning/reinforce.py:30-78]()

### Actor-Critic Method

The Actor-Critic method combines policy-based and value-based approaches by maintaining two function approximators:
- An **actor** that determines which actions to take
- A **critic** that evaluates the value of each state

```mermaid
flowchart TD
    subgraph "Actor-Critic Architecture"
        A["Input State"] --> B["Shared Feature Extractor\n(affine1 + ReLU)"]
        B --> C["Actor Network\n(action_head)"]
        B --> D["Critic Network\n(value_head)"]
        C --> E["Action Probabilities"]
        D --> F["State Value"]
        E --> G["Action Selection"]
        F --> H["Value for TD Learning"]
        G --> I["Environment Step"]
        I --> J["Reward"]
        J --> K["Advantage Calculation"]
        H --> K
        K --> L["Policy & Value Updates"]
        L --> M["New State"]
        M --> A
    end
```

Sources: [reinforcement_learning/actor_critic.py]()

Implementation details:

1. **Combined Network**: The `Policy` class implements both actor and critic in a single model
   ```python
   class Policy(nn.Module):
       def __init__(self):
           super(Policy, self).__init__()
           self.affine1 = nn.Linear(4, 128)
           # actor's layer
           self.action_head = nn.Linear(128, 2)
           # critic's layer
           self.value_head = nn.Linear(128, 1)
   ```

2. **Forward Pass**: Computes both action probabilities and state value estimates
   ```python
   def forward(self, x):
       x = F.relu(self.affine1(x))
       # actor: action probabilities
       action_prob = F.softmax(self.action_head(x), dim=-1)
       # critic: state value
       state_values = self.value_head(x)
       return action_prob, state_values
   ```

3. **Training Process**: Uses the critic's value estimate to reduce variance in policy updates
   - Computes TD advantage using the critic's estimate
   - Updates both networks simultaneously

Sources: [reinforcement_learning/actor_critic.py:35-134]()

## Distributed Reinforcement Learning with RPC

The repository includes a distributed implementation that uses PyTorch's RPC framework to parallelize reinforcement learning across multiple processes.

```mermaid
flowchart TD
    subgraph "Distributed RL Architecture"
        A["Agent\n(rank 0)"] -- "select_action(state)" --> B["Observer 1\n(rank 1)"]
        A -- "select_action(state)" --> C["Observer 2\n(rank 2)"]
        A -- "select_action(state)" --> D["Observer N\n(rank N)"]
        
        B -- "report_reward(reward)" --> A
        C -- "report_reward(reward)" --> A
        D -- "report_reward(reward)" --> A
        
        B --- E["Environment 1"]
        C --- F["Environment 2"]
        D --- G["Environment N"]
        
        A --- H["Policy Network"]
        A --- I["Optimizer"]
    end
```

Sources: [distributed/rpc/rl/main.py]()

Key components:

1. **Agent Class**: Coordinates training and maintains the policy
   - Manages connections to all observers
   - Selects actions based on states received from observers
   - Aggregates rewards for policy updates

2. **Observer Class**: Manages an individual environment
   - Sends state observations to the agent
   - Applies actions received from the agent
   - Reports rewards back to the agent

3. **RPC Communication**:
   - Uses `rpc_sync` for synchronous remote calls
   - Remote method invocation via `_remote_method` helper

Sources: [distributed/rpc/rl/main.py:72-208]()

### Batch Processing with RPC

The repository also demonstrates an optimized version using batch processing to improve computational efficiency:

```mermaid
flowchart TD
    subgraph "Batch Processing Flow"
        A["Observers"] -- "Send States" --> B["Agent"]
        B -- "Batch States" --> C["Policy Network"]
        C -- "Batch Forward Pass" --> D["Action Distribution"]
        D -- "Sample Actions" --> E["Return Actions to Observers"]
        A -- "Apply Actions" --> F["Environments"]
        F -- "Return Rewards" --> A
        A -- "Report Rewards" --> B
        B -- "Batch Update" --> C
    end
```

Sources: [distributed/rpc/batch/reinforce.py]()

Key optimizations:

1. **Batched Action Selection**: Waits for states from all observers and processes them together
   ```python
   @staticmethod
   @rpc.functions.async_execution
   def select_action_batch(agent_rref, ob_id, state):
       # Accumulate states and process them together
   ```

2. **Async Execution**: Uses `rpc.functions.async_execution` to parallelize processing
   - Reduces latency in the distributed system
   - Optimizes GPU utilization by batching CUDA operations

3. **Performance Comparison**: Includes functionality to compare batched vs. non-batched approaches

Sources: [distributed/rpc/batch/reinforce.py:137-175]()

## Running the Examples

### Basic RL Examples

To run the basic reinforcement learning examples:

```bash
# Install requirements
pip install -r reinforcement_learning/requirements.txt

# Run REINFORCE algorithm
python reinforcement_learning/reinforce.py

# Run Actor-Critic method
python reinforcement_learning/actor_critic.py
```

Command-line options:
- `--gamma`: Discount factor (default: 0.99)
- `--seed`: Random seed (default: 543) 
- `--render`: Flag to render the environment
- `--log-interval`: Interval between training status logs (default: 10)

Sources: [reinforcement_learning/README.md](), [reinforcement_learning/requirements.txt]()

### Distributed RL Example

To run the distributed reinforcement learning example:

```bash
# Install requirements
pip install -r distributed/rpc/rl/requirements.txt

# Run distributed RL
python distributed/rpc/rl/main.py
```

Additional command-line options:
- `--world-size`: Number of processes (1 agent + N-1 observers)

Sources: [distributed/rpc/rl/README.md](), [distributed/rpc/rl/requirements.txt]()

## Implementation Details

### Policy Network Architecture

Both REINFORCE and Actor-Critic use neural network policies with the following structure:

```mermaid
flowchart LR
    subgraph "REINFORCE Policy"
        A1["Input (4)"] --> B1["Linear (128)"] --> C1["Dropout (0.6)"] --> D1["ReLU"] --> E1["Linear (2)"] --> F1["Softmax"] --> G1["Action Probabilities"]
    end
    
    subgraph "Actor-Critic Policy"
        A2["Input (4)"] --> B2["Linear (128)"] --> C2["ReLU"]
        C2 --> D2["Action Head\nLinear (2)"] --> E2["Softmax"] --> F2["Action Probabilities"]
        C2 --> G2["Value Head\nLinear (1)"] --> H2["State Value"]
    end
```

Sources: [reinforcement_learning/reinforce.py:30-45](), [reinforcement_learning/actor_critic.py:35-69]()

### Training Process Comparison

| Algorithm | Update Frequency | Variance Reduction | Network Architecture |
|-----------|------------------|---------------------|---------------------|
| REINFORCE | Episode-based    | Baseline subtraction | Single policy network |
| Actor-Critic | Episode-based | Critic value estimation | Dual-head network |
| Distributed RL | Episode-based | Averaging across observers | Shared policy network |

Sources: [reinforcement_learning/reinforce.py:62-78](), [reinforcement_learning/actor_critic.py:94-134](), [distributed/rpc/rl/main.py:171-207]()

### Environment Interaction

All examples interact with the CartPole-v1 environment from OpenAI Gym, which provides:
- 4-dimensional state space (cart position, cart velocity, pole angle, pole angular velocity)
- 2 possible actions (move left or right)
- Reward of +1 for each timestep the pole remains upright
- Episode termination when the pole falls beyond a certain angle or the cart moves too far

Sources: [reinforcement_learning/actor_critic.py:27-29](), [reinforcement_learning/reinforce.py:25-27]()

The distributed implementation adds a layer of abstraction where observers manage environment instances and communicate with a central agent through RPC.

Sources: [distributed/rpc/rl/main.py:72-111]()

---

# Page: Actor-Critic Methods

# Actor-Critic Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reinforcement_learning/README.md](reinforcement_learning/README.md)
- [reinforcement_learning/actor_critic.py](reinforcement_learning/actor_critic.py)
- [reinforcement_learning/reinforce.py](reinforcement_learning/reinforce.py)
- [reinforcement_learning/requirements.txt](reinforcement_learning/requirements.txt)
- [super_resolution/dataset.py](super_resolution/dataset.py)

</details>



## Purpose and Scope

This document explains the Actor-Critic method implementation in the PyTorch Examples repository. Actor-Critic is a fundamental reinforcement learning algorithm that combines policy-based and value-based methods to train agents. In this example, we specifically focus on a simple Actor-Critic implementation for the CartPole environment from OpenAI Gym.

For information about the REINFORCE algorithm (another policy gradient method), see [REINFORCE Algorithm](#5.2).

## What are Actor-Critic Methods?

Actor-Critic methods are hybrid approaches that combine two components:

1. **Actor**: Learns the policy (which actions to take)
2. **Critic**: Evaluates the policy by estimating value functions

This architecture leverages the strengths of both policy-based and value-based methods while addressing their individual limitations. The critic provides a baseline for the actor's updates, reducing variance and potentially accelerating learning.

```mermaid
graph TD
    subgraph "Actor-Critic Framework"
        Environment["Environment"] -->|"State s_t"| ActorCritic
        subgraph ActorCritic["Actor-Critic Agent"]
            Actor["Actor (Policy π)"] -->|"Action a_t"| Environment
            Critic["Critic (Value Function V)"] -->|"Value Estimates"| Actor
        end
        Environment -->|"Reward r_t"| ActorCritic
    end
```

Sources: [reinforcement_learning/actor_critic.py:35-70]()

## Implementation Architecture

The implementation in this repository uses a single neural network with shared feature extraction layers and separate output heads for the actor and critic components.

```mermaid
graph TD
    subgraph "Policy Neural Network"
        Input["Input State"]
        SharedLayer["Shared Features (Linear + ReLU)"]
        ActorHead["Actor Head (Action Probabilities)"]
        CriticHead["Critic Head (State Value)"]
        
        Input --> SharedLayer
        SharedLayer --> ActorHead
        SharedLayer --> CriticHead
    end
```

Sources: [reinforcement_learning/actor_critic.py:35-70]()

## Core Components

### 1. Policy Network

The `Policy` class implements a neural network that serves both as actor and critic:

```mermaid
classDiagram
    class Policy {
        +affine1: Linear(4, 128)
        +action_head: Linear(128, 2)
        +value_head: Linear(128, 1)
        +saved_actions: List
        +rewards: List
        +forward(x): Tuple
    }
```

The network takes a 4-dimensional state as input (CartPole state) and produces:
- Action probabilities through the actor head
- State value estimate through the critic head

Sources: [reinforcement_learning/actor_critic.py:35-70]()

### 2. Action Selection

The `select_action` function handles the process of choosing actions based on the current policy:

1. Converts state observation to a PyTorch tensor
2. Passes the state through the model to get action probabilities and state value
3. Creates a categorical distribution based on action probabilities
4. Samples an action from this distribution
5. Stores the log probability and state value for later training

Sources: [reinforcement_learning/actor_critic.py:77-91]()

### 3. Training Process

The `finish_episode` function implements the training loop that updates both actor and critic:

```mermaid
graph TD
    Start["Start Training"] --> ComputeReturns["Compute Returns"]
    ComputeReturns --> NormalizeReturns["Normalize Returns"]
    NormalizeReturns --> ComputeAdvantage["Compute Advantage = Return - Value"]
    ComputeAdvantage --> ActorLoss["Calculate Actor Loss: -log_prob * advantage"]
    ComputeAdvantage --> CriticLoss["Calculate Critic Loss: smooth_l1_loss(value, return)"]
    ActorLoss --> CombineLoss["Combine Losses"]
    CriticLoss --> CombineLoss
    CombineLoss --> Backprop["Perform Backpropagation"]
    Backprop --> ResetBuffers["Reset Action and Reward Buffers"]
```

Sources: [reinforcement_learning/actor_critic.py:94-134]()

## Detailed Implementation

### Policy Class

The `Policy` class [reinforcement_learning/actor_critic.py:35-70]() implements both actor and critic in a single neural network:

- **Initialization**: Creates a shared feature extraction layer (`affine1`), an actor head (`action_head`), and a critic head (`value_head`)
- **Forward Pass**: Processes input through shared layer, then independently through actor and critic heads
- **Memory**: Maintains buffers for saving actions and rewards during an episode

### Training Algorithm

The Actor-Critic algorithm in this implementation follows these steps:

1. **Data Collection**: 
   - Interact with the environment using the current policy
   - Store actions, log probabilities, values, and rewards

2. **Return Calculation**:
   - Compute discounted returns by working backward from the end of the episode
   ```
   R_t = r_t + γ × R_{t+1}
   ```

3. **Advantage Calculation**:
   - Compute the advantage as the difference between the return and the value estimate
   ```
   A_t = R_t - V(s_t)
   ```

4. **Loss Computation**:
   - Actor loss: `-log_prob * advantage`
   - Critic loss: `smooth_l1_loss(value, return)`
   - Total loss: Sum of actor and critic losses

5. **Policy Update**:
   - Perform gradient descent on the combined loss
   - Reset action and reward buffers

Sources: [reinforcement_learning/actor_critic.py:94-134]()

### Main Training Loop

The `main` function [reinforcement_learning/actor_critic.py:137-180]() orchestrates the entire training process:

```mermaid
graph TD
    Start["Start Training"] --> InitReward["Initialize Running Reward"]
    InitReward --> Loop["For Each Episode"]
    Loop --> ResetEnv["Reset Environment"]
    ResetEnv --> InnerLoop["For Each Step in Episode"]
    InnerLoop --> SelectAction["Select Action"]
    SelectAction --> TakeAction["Take Action in Environment"]
    TakeAction --> StoreReward["Store Reward"]
    StoreReward --> CheckDone{"Episode Done?"}
    CheckDone -->|"No"| SelectAction
    CheckDone -->|"Yes"| UpdateReward["Update Running Reward"]
    UpdateReward --> TrainModel["Train Model (finish_episode)"]
    TrainModel --> LogProgress["Log Progress"]
    LogProgress --> CheckSolved{"Environment Solved?"}
    CheckSolved -->|"No"| Loop
    CheckSolved -->|"Yes"| End["End Training"]
```

- The training continues until the agent achieves an average reward above the environment's threshold
- The running reward is calculated using an exponential moving average
- Progress is logged at regular intervals

Sources: [reinforcement_learning/actor_critic.py:137-180]()

## Running the Example

To run the Actor-Critic example:

1. Install required dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Run the script:
   ```
   python actor_critic.py
   ```

Command line arguments allow customization:
- `--gamma`: Discount factor (default: 0.99)
- `--render`: Render the environment
- `--log-interval`: Interval between training status logs

Sources: [reinforcement_learning/README.md:1-10](), [reinforcement_learning/actor_critic.py:15-23]()

## Comparison with REINFORCE

| Feature | Actor-Critic | REINFORCE |
|---------|-------------|-----------|
| Network Architecture | Dual output (actor + critic) | Single output (actor only) |
| Training Signal | Advantage (R - V) | Full return |
| Value Function | Uses critic to estimate state values | No value function |
| Variance | Reduced due to value baseline | Higher variance |
| Update Frequency | Can update at each step | Typically updates after episodes |
| Implementation | [actor_critic.py]() | [reinforce.py]() |

The Actor-Critic implementation addresses a key limitation of REINFORCE by using a critic to reduce the variance of policy gradient updates, potentially leading to more stable and efficient learning.

Sources: [reinforcement_learning/actor_critic.py](), [reinforcement_learning/reinforce.py]()

## Data Flow

```mermaid
graph LR
    subgraph "Environment (CartPole)"
        State["State (4D vector)"]
        Reward["Reward"]
        Done["Episode Termination"]
    end
    
    subgraph "Actor-Critic Agent"
        ActorNetwork["Actor Network"]
        CriticNetwork["Critic Network"]
        ActionSelection["Action Selection"]
        AdvantageCalc["Advantage Calculation"]
        PolicyLoss["Policy Loss"]
        ValueLoss["Value Loss"]
        Optimizer["Adam Optimizer"]
    end
    
    State -->|"Input"| ActorNetwork
    State -->|"Input"| CriticNetwork
    ActorNetwork -->|"Action Probabilities"| ActionSelection
    ActionSelection -->|"Action"| Environment
    Environment -->|"Next State"| State
    Environment -->|"Reward Signal"| Reward
    Environment -->|"Done Signal"| Done
    
    Reward -->|"Accumulated"| AdvantageCalc
    CriticNetwork -->|"Value Estimate"| AdvantageCalc
    AdvantageCalc -->|"Advantage"| PolicyLoss
    Reward -->|"Discounted Return"| ValueLoss
    CriticNetwork -->|"Value Prediction"| ValueLoss
    
    PolicyLoss -->|"Combined Loss"| Optimizer
    ValueLoss -->|"Combined Loss"| Optimizer
    Optimizer --> ActorNetwork
    Optimizer --> CriticNetwork
```

Sources: [reinforcement_learning/actor_critic.py]()

---

# Page: REINFORCE Algorithm

# REINFORCE Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reinforcement_learning/README.md](reinforcement_learning/README.md)
- [reinforcement_learning/actor_critic.py](reinforcement_learning/actor_critic.py)
- [reinforcement_learning/reinforce.py](reinforcement_learning/reinforce.py)
- [reinforcement_learning/requirements.txt](reinforcement_learning/requirements.txt)
- [super_resolution/dataset.py](super_resolution/dataset.py)

</details>



## Purpose and Scope

This document describes the implementation of the REINFORCE algorithm in the PyTorch Examples repository. The REINFORCE algorithm is a policy gradient method used for reinforcement learning tasks. This implementation demonstrates how to use PyTorch to train an agent to solve the CartPole-v1 environment from OpenAI Gym. For information about other reinforcement learning approaches such as Actor-Critic methods, see [Actor-Critic Methods](#5.1).

Sources: [reinforcement_learning/reinforce.py:1-108]()

## Algorithm Overview

REINFORCE is a Monte Carlo policy gradient method that optimizes a parameterized policy directly without using a value function. It aims to maximize expected rewards by adjusting policy parameters in the direction of greater cumulative reward.

```mermaid
flowchart TD
    subgraph "REINFORCE Algorithm"
        A["Initialize Policy Network"] --> B["Sample Trajectory"]
        B --> C["Calculate Returns"]
        C --> D["Update Policy Parameters"]
        D --> E["Reset Episode Buffers"]
        E --> |"Next Episode"| B
    end
```

Sources: [reinforcement_learning/reinforce.py:62-78]()

## Implementation Architecture

The implementation consists of several key components working together to train a reinforcement learning agent:

```mermaid
flowchart LR
    subgraph "Code Architecture"
        Policy["Policy Class\n(Neural Network)"] <--> SelectAction["select_action()\nFunction"]
        SelectAction --> Environment["CartPole-v1\nEnvironment"]
        Environment --> Rewards["Rewards"]
        Rewards --> FinishEpisode["finish_episode()\nFunction"]
        FinishEpisode --> Policy
    end
```

Sources: [reinforcement_learning/reinforce.py:30-45](), [reinforcement_learning/reinforce.py:53-59](), [reinforcement_learning/reinforce.py:62-78]()

### Policy Network

The policy is represented by a neural network defined in the `Policy` class:

```mermaid
flowchart LR
    subgraph "Policy Network Architecture"
        Input["Input Layer\n(State: 4)"] --> Hidden["Hidden Layer\n(128 neurons)"]
        Hidden --> Dropout["Dropout Layer\n(p=0.6)"]
        Dropout --> ReLU["ReLU Activation"]
        ReLU --> Output["Output Layer\n(2 actions)"]
        Output --> Softmax["Softmax\n(Action Probabilities)"]
    end
```

The network takes a 4-dimensional state as input (representing the CartPole state) and outputs probabilities for 2 possible actions (move left or right).

Sources: [reinforcement_learning/reinforce.py:30-45]()

## Key Components

### Policy Class

The `Policy` class defines the neural network that represents the policy:

- `affine1`: First linear layer that transforms the 4-dimensional state into a 128-dimensional hidden representation
- `dropout`: Dropout layer with probability 0.6 to prevent overfitting
- `affine2`: Second linear layer that transforms the hidden representation into 2 action scores
- `saved_log_probs`: Storage for log probabilities of selected actions in an episode
- `rewards`: Storage for rewards received in an episode

The forward pass applies these layers and a final softmax to output action probabilities.

Sources: [reinforcement_learning/reinforce.py:30-45]()

### Action Selection

The `select_action` function implements the action selection process:

1. Convert state to tensor and pass through policy network
2. Create a categorical distribution from the action probabilities
3. Sample an action from this distribution
4. Save the log probability of the selected action
5. Return the selected action

Sources: [reinforcement_learning/reinforce.py:53-59]()

### Episode Completion and Policy Update

The `finish_episode` function handles the update to the policy parameters after each episode:

1. Compute discounted returns for each time step
2. Normalize returns for stable training
3. Compute policy loss using returns and saved log probabilities
4. Backpropagate the loss to update policy parameters
5. Clear saved rewards and log probabilities

Sources: [reinforcement_learning/reinforce.py:62-78]()

## Algorithm Workflow

```mermaid
sequenceDiagram
    participant Main as "main() Function"
    participant Environment as "CartPole Environment"
    participant Policy as "Policy Network"
    participant SelectAction as "select_action() Function"
    participant FinishEpisode as "finish_episode() Function"
    
    Main->>Environment: Reset environment
    loop For each step in episode
        Main->>SelectAction: Get action for current state
        SelectAction->>Policy: Forward pass to get action probabilities
        SelectAction-->>Policy: Store log probability of selected action
        SelectAction->>Main: Return selected action
        Main->>Environment: Take action in environment
        Environment->>Main: Return next state, reward, done
        Main-->>Policy: Store reward
    end
    Main->>FinishEpisode: Update policy based on episode results
    FinishEpisode->>Policy: Compute returns and policy loss
    FinishEpisode->>Policy: Update parameters via backpropagation
    FinishEpisode->>Policy: Clear saved rewards and log probabilities
```

Sources: [reinforcement_learning/reinforce.py:81-104]()

## Implementation Details

### Return Calculation

The implementation calculates discounted returns for each time step:

1. Start with R = 0
2. For each reward r, moving backward in time:
   - R = r + gamma * R (where gamma is the discount factor)
   - Store R in the returns queue

This gives us the discounted sum of future rewards from each time step.

### Return Normalization

Returns are normalized by subtracting the mean and dividing by the standard deviation (with a small epsilon to prevent division by zero):

```
returns = (returns - returns.mean()) / (returns.std() + eps)
```

This normalization helps reduce the variance of policy updates and stabilizes training.

Sources: [reinforcement_learning/reinforce.py:63-70]()

### Policy Loss

The policy loss is calculated as the negative sum of log probabilities of selected actions multiplied by their corresponding returns:

```
policy_loss.append(-log_prob * R)
```

This loss function encourages actions that led to good returns and discourages actions that led to bad returns.

Sources: [reinforcement_learning/reinforce.py:71-74]()

## Usage Instructions

To run the REINFORCE algorithm on the CartPole-v1 environment:

1. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Run the script:
   ```
   python reinforce.py
   ```

### Command-line Arguments

The implementation supports several command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `--gamma` | Discount factor for future rewards | 0.99 |
| `--seed` | Random seed for reproducibility | 543 |
| `--render` | Render the environment (visualization) | False |
| `--log-interval` | Interval between training status logs | 10 |

Example with custom parameters:
```
python reinforce.py --gamma 0.95 --render
```

Sources: [reinforcement_learning/README.md:1-9](), [reinforcement_learning/reinforce.py:13-21]()

## Training Process

The training process in the `main` function follows these steps:

1. Initialize the running reward
2. For each episode:
   - Reset the environment and get initial state
   - For each step in the episode:
     - Select an action based on the current policy
     - Execute the action in the environment
     - Record the reward
   - Update the running reward (with 0.05 weighting for the new episode)
   - Update the policy parameters
   - Log progress at specified intervals
   - Check if the environment is solved (running reward > threshold)

The CartPole-v1 environment is considered solved when the average reward over 100 consecutive episodes exceeds 475.

Sources: [reinforcement_learning/reinforce.py:81-104]()

## Comparison with Actor-Critic

While REINFORCE updates the policy only at the end of each episode (Monte Carlo approach), the Actor-Critic method in this repository updates at each step using a value function (Temporal Difference approach). This leads to some differences:

| Aspect | REINFORCE | Actor-Critic |
|--------|-----------|-------------|
| Update frequency | End of episode | Every step |
| Value function | No | Yes |
| Network architecture | Single network | Shared network with two heads |
| Variance of updates | Higher | Lower |
| Sample efficiency | Lower | Higher |

For more details on the Actor-Critic implementation, see [Actor-Critic Methods](#5.1).

Sources: [reinforcement_learning/reinforce.py:62-78](), [reinforcement_learning/actor_critic.py:94-134]()

## Conclusion

The REINFORCE implementation in the PyTorch Examples repository provides a clear demonstration of a fundamental policy gradient method for reinforcement learning. It showcases how to use PyTorch's automatic differentiation capabilities to directly optimize a policy network for maximizing expected rewards.

The implementation is intentionally simple and focused on educational clarity, making it a good starting point for understanding policy gradient methods before moving on to more advanced techniques like Actor-Critic methods.

---

# Page: Distributed Training Examples

# Distributed Training Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distributed/ddp-tutorial-series/README.md](distributed/ddp-tutorial-series/README.md)
- [distributed/ddp-tutorial-series/datautils.py](distributed/ddp-tutorial-series/datautils.py)
- [distributed/ddp-tutorial-series/multigpu.py](distributed/ddp-tutorial-series/multigpu.py)
- [distributed/ddp-tutorial-series/multigpu_torchrun.py](distributed/ddp-tutorial-series/multigpu_torchrun.py)
- [distributed/ddp-tutorial-series/multinode.py](distributed/ddp-tutorial-series/multinode.py)
- [distributed/ddp-tutorial-series/requirements.txt](distributed/ddp-tutorial-series/requirements.txt)
- [distributed/ddp-tutorial-series/single_gpu.py](distributed/ddp-tutorial-series/single_gpu.py)
- [distributed/ddp/README.md](distributed/ddp/README.md)
- [distributed/ddp/example.py](distributed/ddp/example.py)
- [distributed/ddp/main.py](distributed/ddp/main.py)
- [distributed/ddp/requirements.txt](distributed/ddp/requirements.txt)
- [distributed/minGPT-ddp/mingpt/trainer.py](distributed/minGPT-ddp/mingpt/trainer.py)
- [distributed/rpc/parameter_server/README.md](distributed/rpc/parameter_server/README.md)
- [distributed/rpc/parameter_server/rpc_parameter_server.py](distributed/rpc/parameter_server/rpc_parameter_server.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of distributed training examples in the PyTorch repository. It covers different distributed training approaches implemented in the codebase, including DistributedDataParallel (DDP) and Parameter Server with Remote Procedure Call (RPC). The examples demonstrate both single-node multi-GPU and multi-node distributed training configurations using various PyTorch distributed communication primitives.

For information about applying distributed training to specific domains, see [Computer Vision Examples](#2) or [Natural Language Processing Examples](#3).

## Distributed Training Approaches in PyTorch

The repository showcases two primary distributed training paradigms:

```mermaid
graph TD
    DT["Distributed Training"] --> DP["Data Parallelism"]
    DT --> MP["Model Parallelism"]
    
    DP --> DDP["DistributedDataParallel"]
    DP --> PS["Parameter Server"]
    
    DDP --> SN["Single-Node Multi-GPU"]
    DDP --> MN["Multi-Node Training"]
    
    PS --> RPC_PS["RPC Parameter Server"]
    
    SN --> MP_Spawn["torch.multiprocessing.spawn"]
    SN --> TR_SN["torchrun (Single Node)"]
    
    MN --> TR_MN["torchrun (Multi-Node)"]
```

Sources:
- distributed/ddp/README.md
- distributed/rpc/parameter_server/README.md
- distributed/ddp-tutorial-series/README.md

## DistributedDataParallel (DDP) Framework

DistributedDataParallel is PyTorch's recommended approach for multi-GPU and multi-node training. It implements data parallelism at the module level, where each process trains with a subset of data and gradients are synchronized across processes.

### DDP Architecture

```mermaid
graph TD
    subgraph "Process 0 (Rank 0)"
        P0D["DistributedSampler"] --> P0B["Data Batch 0"]
        P0B --> P0M["Model Copy 0"]
        P0M --> P0L["Local Gradients"]
    end
    
    subgraph "Process 1 (Rank 1)"
        P1D["DistributedSampler"] --> P1B["Data Batch 1"]
        P1B --> P1M["Model Copy 1"]
        P1M --> P1L["Local Gradients"]
    end
    
    subgraph "Process 2 (Rank 2)"
        P2D["DistributedSampler"] --> P2B["Data Batch 2"]
        P2B --> P2M["Model Copy 2"]
        P2M --> P2L["Local Gradients"]
    end
    
    P0L <--> P1L
    P0L <--> P2L
    P1L <--> P2L
    
    P0L --> P0U["Update Model 0"]
    P1L --> P1U["Update Model 1"]
    P2L --> P2U["Update Model 2"]
```

Sources:
- distributed/ddp/example.py
- distributed/ddp-tutorial-series/multigpu.py

### DDP Implementation Components

DDP examples in the repository follow this general pattern:

1. **Process Group Initialization**: Establish communication between processes
2. **Data Distribution**: Partition dataset across processes using `DistributedSampler`
3. **Model Wrapping**: Wrap models with `DistributedDataParallel`
4. **Gradient Synchronization**: Automatically handled by DDP during backward pass
5. **Checkpointing**: Save and load model state for fault tolerance

The key components are implemented as follows:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Process Initialization | `init_process_group()` | Set up communication backend (NCCL, Gloo) |
| Data Partitioning | `DistributedSampler` | Partition dataset among processes |
| Model Wrapping | `DistributedDataParallel` | Distribute model and sync gradients |
| Device Assignment | `torch.cuda.set_device()` | Assign process to specific GPU |
| Checkpointing | Custom snapshot functions | Save/load training state |

Sources:
- distributed/ddp/example.py
- distributed/ddp-tutorial-series/multigpu.py
- distributed/ddp-tutorial-series/multinode.py

## DDP Training Progression Examples

The repository provides a series of examples demonstrating the progression from single-GPU to multi-node distributed training:

### Single GPU Training (Baseline)

The [single_gpu.py](distributed/ddp-tutorial-series/single_gpu.py) example establishes a baseline with a simple training loop on a single GPU:

```mermaid
graph LR
    DS["Dataset"] --> DL["DataLoader"]
    DL --> M["Model on GPU 0"]
    M --> L["Loss"]
    L --> B["Backward"]
    B --> O["Optimizer.step()"]
    O --> M
```

Key implementation in the `Trainer` class handles:
- Model placement on a single GPU
- Standard forward-backward pass
- Parameter updates
- Checkpoint saving

Sources:
- distributed/ddp-tutorial-series/single_gpu.py

### Multi-GPU Single Node Training

The [multigpu.py](distributed/ddp-tutorial-series/multigpu.py) example extends to multiple GPUs on a single node using `torch.multiprocessing.spawn`:

Key components:
- `ddp_setup()`: Initializes process group with NCCL backend
- `prepare_dataloader()`: Creates data loader with `DistributedSampler`
- `Trainer` class: Wraps model with DDP and handles device placement

```python
def main(rank: int, world_size: int, save_every: int, total_epochs: int, batch_size: int):
    ddp_setup(rank, world_size)
    dataset, model, optimizer = load_train_objs()
    train_data = prepare_dataloader(dataset, batch_size)
    trainer = Trainer(model, train_data, optimizer, rank, save_every)
    trainer.train(total_epochs)
    destroy_process_group()
```

`torch.multiprocessing.spawn` is used to launch multiple processes:

```python
world_size = torch.cuda.device_count()
mp.spawn(main, args=(world_size, args.save_every, args.total_epochs, args.batch_size), nprocs=world_size)
```

Sources:
- distributed/ddp-tutorial-series/multigpu.py

### Multi-GPU Training with Torchrun

The [multigpu_torchrun.py](distributed/ddp-tutorial-series/multigpu_torchrun.py) example uses `torchrun` (formerly `launch.py`), PyTorch's launcher utility:

With torchrun, process initialization is simplified:
```python
def ddp_setup():
    torch.cuda.set_device(int(os.environ["LOCAL_RANK"]))
    init_process_group(backend="nccl")
```

Environment variables like `LOCAL_RANK` and `RANK` are automatically set by torchrun, eliminating the need for explicit process spawning.

Sources:
- distributed/ddp-tutorial-series/multigpu_torchrun.py
- distributed/ddp/README.md

### Multi-Node Distributed Training

The [multinode.py](distributed/ddp-tutorial-series/multinode.py) example extends the torchrun approach to multiple nodes:

```mermaid
graph TD
    subgraph "Node 0"
        N0P0["Process 0 (Global Rank 0)"] --> N0GPU0["GPU 0"]
        N0P1["Process 1 (Global Rank 1)"] --> N0GPU1["GPU 1"]
    end
    
    subgraph "Node 1"
        N1P0["Process 2 (Global Rank 2)"] --> N1GPU0["GPU 0"]
        N1P1["Process 3 (Global Rank 3)"] --> N1GPU1["GPU 1"]
    end
    
    N0P0 <--> N0P1
    N0P0 <--> N1P0
    N0P0 <--> N1P1
    N0P1 <--> N1P0
    N0P1 <--> N1P1
    N1P0 <--> N1P1
```

Additional considerations in multi-node training:
- Proper snapshot management for fault tolerance
- Using both local and global rank information
- Network communication considerations

The example implements robust checkpointing:

```python
def _save_snapshot(self, epoch):
    snapshot = {
        "MODEL_STATE": self.model.module.state_dict(),
        "EPOCHS_RUN": epoch,
    }
    torch.save(snapshot, self.snapshot_path)
    print(f"Epoch {epoch} | Training snapshot saved at {self.snapshot_path}")
```

Sources:
- distributed/ddp-tutorial-series/multinode.py

## Basic DDP Example Walkthrough

The [example.py](distributed/ddp/example.py) provides a concise demonstration of DDP's core functionality:

1. **Process Group Initialization:**
```python
def spmd_main(local_world_size, local_rank):
    # Initialize process group
    dist.init_process_group(backend="nccl")
    # ...
```

2. **Device Setup and Model Creation:**
```python
def demo_basic(local_world_size, local_rank):
    # Setup devices for this process
    n = torch.cuda.device_count() // local_world_size
    device_ids = list(range(local_rank * n, (local_rank + 1) * n))
    model = ToyModel().cuda(device_ids[0])
    ddp_model = DDP(model, device_ids)
    # ...
```

3. **Training Step Execution:**
```python
    # Forward pass, loss computation, backward pass
    optimizer.zero_grad()
    outputs = ddp_model(torch.randn(20, 10))
    labels = torch.randn(20, 5).to(device_ids[0])
    loss_fn(outputs, labels).backward()
    optimizer.step()
```

Sources:
- distributed/ddp/example.py

## Parameter Server with RPC

PyTorch also supports parameter server architecture using Remote Procedure Calls (RPC) as demonstrated in [rpc_parameter_server.py](distributed/rpc/parameter_server/rpc_parameter_server.py):

```mermaid
graph TD
    PS["ParameterServer (Rank 0)"] --> M["Model Parameters"]
    
    T1["Trainer 1 (Rank 1)"] --> D1["Data Batch 1"]
    T2["Trainer 2 (Rank 2)"] --> D2["Data Batch 2"]
    
    T1 -- "RPC: forward()" --> PS
    T2 -- "RPC: forward()" --> PS
    
    PS -- "Return output" --> T1
    PS -- "Return output" --> T2
    
    T1 -- "RPC: dist_autograd" --> PS
    T2 -- "RPC: dist_autograd" --> PS
    
    T1 -- "RPC: optimizer.step()" --> PS
    T2 -- "RPC: optimizer.step()" --> PS
```

Key components:
- **ParameterServer class**: Hosts the model and handles RPC requests
- **TrainerNet class**: Client-side wrapper that communicates with server
- **DistributedOptimizer**: Optimizes parameters across RPC boundaries
- **Remote methods**: Enables method calls on remote objects

Implementation features:
- Centralized model parameters on the parameter server
- Distributed autograd for gradient computation
- Remote parameter references for optimization

Sources:
- distributed/rpc/parameter_server/rpc_parameter_server.py
- distributed/rpc/parameter_server/README.md

## Advanced Features in Distributed Training

### Checkpointing and Recovery

The examples demonstrate robust checkpoint handling:
- Only rank 0 saves checkpoints to avoid file conflicts
- State dictionaries obtained via `model.module.state_dict()` when using DDP
- Proper mapping of model weights to devices when loading

```python
# From multinode.py
def _load_snapshot(self, snapshot_path):
    loc = f"cuda:{self.local_rank}"
    snapshot = torch.load(snapshot_path, map_location=loc)
    self.model.load_state_dict(snapshot["MODEL_STATE"])
    self.epochs_run = snapshot["EPOCHS_RUN"]
```

### Mixed Precision Training

The minGPT-ddp example demonstrates integrating AMP (Automatic Mixed Precision):

```python
# From trainer.py in minGPT-ddp
with torch.set_grad_enabled(train), torch.amp.autocast(device_type="cuda", dtype=torch.float16, enabled=(self.config.use_amp)):
    _, loss = self.model(source, targets)

if self.config.use_amp: 
    self.scaler.scale(loss).backward()
    torch.nn.utils.clip_grad_norm_(self.model.parameters(), self.config.grad_norm_clip)
    self.scaler.step(self.optimizer)
    self.scaler.update()
```

Sources:
- distributed/minGPT-ddp/mingpt/trainer.py

## Running the Examples

### DDP Examples

1. Basic example with `torch.multiprocessing.spawn`:
```
python distributed/ddp-tutorial-series/multigpu.py <total_epochs> <save_every> --batch_size <batch_size>
```

2. Using torchrun for single-node:
```
torchrun --nproc_per_node=<num_gpus> distributed/ddp-tutorial-series/multigpu_torchrun.py <total_epochs> <save_every> --batch_size <batch_size>
```

3. Using torchrun for multi-node:
```
torchrun --nnodes=<num_nodes> --node_rank=<node_rank> --master_addr=<master_ip> --master_port=<port> --nproc_per_node=<gpus_per_node> distributed/ddp-tutorial-series/multinode.py <total_epochs> <save_every> --batch_size <batch_size>
```

### Parameter Server Example

```
# For parameter server (rank 0):
python distributed/rpc/parameter_server/rpc_parameter_server.py --world_size=<total_processes> --rank=0 --num_gpus=<num_gpus>

# For trainers (rank > 0):
python distributed/rpc/parameter_server/rpc_parameter_server.py --world_size=<total_processes> --rank=<rank> --num_gpus=<num_gpus>
```

Sources:
- distributed/ddp/README.md
- distributed/rpc/parameter_server/README.md
- distributed/ddp-tutorial-series/README.md

## Summary

The distributed training examples in the PyTorch repository provide comprehensive demonstrations of different approaches to scaling model training across multiple GPUs and nodes. The examples progress from single GPU training to sophisticated multi-node configurations, offering templates that can be adapted for various use cases.

Key takeaways:
- DDP is the recommended approach for data parallel training in PyTorch
- `torchrun` simplifies launching distributed training jobs
- Parameter server with RPC offers an alternative architecture for distributed training
- Proper checkpointing is essential for fault tolerance in distributed settings
- Advanced features like mixed precision can be integrated with distributed training

Sources:
- All files referenced in this document

---

# Page: DistributedDataParallel (DDP)

# DistributedDataParallel (DDP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distributed/ddp-tutorial-series/README.md](distributed/ddp-tutorial-series/README.md)
- [distributed/ddp-tutorial-series/datautils.py](distributed/ddp-tutorial-series/datautils.py)
- [distributed/ddp-tutorial-series/multigpu.py](distributed/ddp-tutorial-series/multigpu.py)
- [distributed/ddp-tutorial-series/multigpu_torchrun.py](distributed/ddp-tutorial-series/multigpu_torchrun.py)
- [distributed/ddp-tutorial-series/multinode.py](distributed/ddp-tutorial-series/multinode.py)
- [distributed/ddp-tutorial-series/requirements.txt](distributed/ddp-tutorial-series/requirements.txt)
- [distributed/ddp-tutorial-series/single_gpu.py](distributed/ddp-tutorial-series/single_gpu.py)
- [distributed/ddp/README.md](distributed/ddp/README.md)
- [distributed/ddp/example.py](distributed/ddp/example.py)
- [distributed/ddp/main.py](distributed/ddp/main.py)
- [distributed/ddp/requirements.txt](distributed/ddp/requirements.txt)
- [distributed/minGPT-ddp/mingpt/trainer.py](distributed/minGPT-ddp/mingpt/trainer.py)

</details>



## Purpose and Scope

This document provides a technical overview of PyTorch's DistributedDataParallel (DDP) implementation, focusing on the example code in the PyTorch examples repository. DDP enables data parallel training across multiple GPUs and compute nodes by creating replicas of a model on different devices and automatically synchronizing gradients during backpropagation. 

This guide covers single-node multi-GPU training as well as multi-node distributed training using DDP. For other distributed training approaches like Parameter Server with RPC or Fully Sharded Data Parallel (FSDP), see [Parameter Server with RPC](#6.2) and [Advanced Distributed Training](#6.3).

## DDP Concept and Architecture

DDP implements data parallelism at the module level. It works by:
1. Creating model replicas on each specified device (GPU)
2. Handling input distribution to these replicas
3. Automatically synchronizing gradients during backpropagation using an AllReduce operation
4. Maintaining model parameter consistency across all replicas

### Distributed Training Architecture

```mermaid
graph TD
    A["Model Definition"] --> B["DDP Wrapper"]
    B --> C1["Model Replica<br/>Process 0, GPU 0"]
    B --> C2["Model Replica<br/>Process 1, GPU 1"]
    B --> C3["Model Replica<br/>Process N, GPU N"]
    D["Dataset"] --> E["DistributedSampler"]
    E --> F1["Data Shard 0"]
    E --> F2["Data Shard 1"]
    E --> F3["Data Shard N"]
    F1 --> C1
    F2 --> C2
    F3 --> C3
    C1 --> G1["Local Gradients"]
    C2 --> G2["Local Gradients"]
    C3 --> G3["Local Gradients"]
    G1 --> H["AllReduce<br/>Synchronization"]
    G2 --> H
    G3 --> H
    H --> I1["Updated Model 0"]
    H --> I2["Updated Model 1"]
    H --> I3["Updated Model N"]
    I1 --> C1
    I2 --> C2
    I3 --> C3
```

Sources: 
- distributed/ddp/example.py
- distributed/ddp-tutorial-series/multigpu.py

## Process Group Initialization

Before using DDP, a process group must be initialized to enable communication between processes. This is done through PyTorch's `init_process_group()` function.

### Single-Node Initialization

```mermaid
graph TD
    A["Process spawning<br/>mp.spawn()"] --> B["ddp_setup(rank, world_size)"]
    B --> C["Set environment variables:<br/>MASTER_ADDR='localhost'<br/>MASTER_PORT='12355'"]
    C --> D["Set GPU device:<br/>torch.cuda.set_device(rank)"]
    D --> E["Initialize process group:<br/>init_process_group(backend='nccl',<br/>rank=rank, world_size=world_size)"]
    E --> F["Create and wrap model:<br/>model = Model().to(rank)<br/>ddp_model = DDP(model, device_ids=[rank])"]
```

Sources:
- distributed/ddp-tutorial-series/multigpu.py:13-22
- distributed/ddp-tutorial-series/multigpu.py:86-92

### Multi-Node Initialization with torchrun

When using `torchrun` or `python -m torch.distributed.launch`, environment variables are automatically set:

```mermaid
graph TD
    A["torchrun execution"] --> B["Environment variables set:<br/>LOCAL_RANK, RANK, WORLD_SIZE,<br/>MASTER_ADDR, MASTER_PORT"]
    B --> C["ddp_setup()"]
    C --> D["Set GPU device:<br/>torch.cuda.set_device(int(os.environ['LOCAL_RANK']))"]
    D --> E["Initialize process group:<br/>init_process_group(backend='nccl')"]
    E --> F["Create and wrap model:<br/>model = Model().to(local_rank)<br/>ddp_model = DDP(model, device_ids=[local_rank])"]
```

Sources:
- distributed/ddp-tutorial-series/multigpu_torchrun.py:13-15
- distributed/ddp-tutorial-series/multinode.py:13-15

## Data Loading with DistributedSampler

For efficient data-parallel training, each process should work on different data samples. The `DistributedSampler` class ensures data is properly partitioned:

```mermaid
graph TD
    A["Dataset"] --> B["DistributedSampler(dataset)<br/>sampler=DistributedSampler(dataset)"]
    B --> C["DataLoader(dataset,<br/>batch_size=batch_size,<br/>sampler=sampler,<br/>shuffle=False)"]
    C --> D["Training Loop"]
    E["Before each epoch"] --> F["sampler.set_epoch(epoch_num)"]
    F --> B
```

Sources:
- distributed/ddp-tutorial-series/multigpu.py:76-83
- distributed/ddp-tutorial-series/multigpu_torchrun.py:84-91
- distributed/ddp-tutorial-series/multinode.py:85-92

## Implementation Examples

### Basic Single-Node Multi-GPU Example

This example demonstrates the key components needed for a DDP implementation on a single node with multiple GPUs:

```mermaid
sequenceDiagram
    participant MP as Main Process
    participant P0 as Process 0 (GPU 0)
    participant P1 as Process 1 (GPU 1)
    participant PN as Process N (GPU N)
    
    MP->>MP: world_size = torch.cuda.device_count()
    MP->>MP: mp.spawn(main, args=(world_size,), nprocs=world_size)
    MP->>P0: Spawn process
    MP->>P1: Spawn process
    MP->>PN: Spawn process
    
    par Setup process groups
        P0->>P0: ddp_setup(rank=0, world_size)
        P1->>P1: ddp_setup(rank=1, world_size)
        PN->>PN: ddp_setup(rank=N, world_size)
    end
    
    par Load model and data
        P0->>P0: model = Model().to(0)
        P0->>P0: ddp_model = DDP(model, device_ids=[0])
        P0->>P0: Configure data loader with DistributedSampler
        
        P1->>P1: model = Model().to(1)
        P1->>P1: ddp_model = DDP(model, device_ids=[1])
        P1->>P1: Configure data loader with DistributedSampler
        
        PN->>PN: model = Model().to(N)
        PN->>PN: ddp_model = DDP(model, device_ids=[N])
        PN->>PN: Configure data loader with DistributedSampler
    end
    
    par Training loop
        P0->>P0: train_data.sampler.set_epoch(epoch)
        P0->>P0: For each batch: compute loss, backward(), optimizer.step()
        
        P1->>P1: train_data.sampler.set_epoch(epoch)
        P1->>P1: For each batch: compute loss, backward(), optimizer.step()
        
        PN->>PN: train_data.sampler.set_epoch(epoch)
        PN->>PN: For each batch: compute loss, backward(), optimizer.step()
    end
    
    par Cleanup
        P0->>P0: destroy_process_group()
        P1->>P1: destroy_process_group()
        PN->>PN: destroy_process_group()
    end
```

Sources:
- distributed/ddp-tutorial-series/multigpu.py

The example implementation in the repository includes these key components:

1. Process initialization: [distributed/ddp-tutorial-series/multigpu.py:13-22]()
2. DDP model wrapper: [distributed/ddp-tutorial-series/multigpu.py:34-38]()
3. Training loop: [distributed/ddp-tutorial-series/multigpu.py:40-66]()
4. Data loading: [distributed/ddp-tutorial-series/multigpu.py:76-83]()
5. Main function: [distributed/ddp-tutorial-series/multigpu.py:86-92]()
6. Process spawning: [distributed/ddp-tutorial-series/multigpu.py:104]()

### Multi-Node Training with torchrun

For multi-node training, the repository provides examples using `torchrun` (formerly `torch.distributed.launch`):

1. Process initialization: [distributed/ddp-tutorial-series/multinode.py:13-15]()
2. DDP model wrapper: [distributed/ddp-tutorial-series/multinode.py:38]()
3. Training loop: [distributed/ddp-tutorial-series/multinode.py:47-75]()
4. Data loading: [distributed/ddp-tutorial-series/multinode.py:85-92]()
5. Main function: [distributed/ddp-tutorial-series/multinode.py:95-101]()

Key differences from single-node implementation:
- Environment variables are set by `torchrun` rather than manually
- Uses `LOCAL_RANK` and `RANK` environment variables for local and global process identification
- Requires specifying master node address and port when launching

## Saving and Loading Checkpoints

When working with DDP models, special care is needed for checkpoint handling:

1. Only save checkpoints from one process (typically rank 0) to avoid file conflicts
2. Access the underlying model via `.module` when saving state dictionaries
3. Use proper device mapping when loading checkpoints

```mermaid
graph TD
    A["DDP Model<br/>ddp_model"] --> B["Underlying Model<br/>ddp_model.module"]
    
    C["Save Checkpoint"] --> D{"Is rank 0?"}
    D -->|Yes| E["snapshot = {<br/>MODEL_STATE: model.module.state_dict(),<br/>EPOCHS_RUN: epoch<br/>}"]
    E --> F["torch.save(snapshot, path)"]
    D -->|No| G["Skip saving"]
    
    H["Load Checkpoint"] --> I["loc = f'cuda:{local_rank}'"]
    I --> J["snapshot = torch.load(path, map_location=loc)"]
    J --> K["model.load_state_dict(snapshot['MODEL_STATE'])"]
```

Sources:
- distributed/ddp-tutorial-series/multigpu_torchrun.py:39-45, 62-68
- distributed/ddp-tutorial-series/multinode.py:40-45, 63-69

Implementation example:

```python
# Save checkpoint (only process 0)
def _save_snapshot(self, epoch):
    snapshot = {
        "MODEL_STATE": self.model.module.state_dict(),  # Access underlying model
        "EPOCHS_RUN": epoch,
    }
    torch.save(snapshot, self.snapshot_path)
    print(f"Epoch {epoch} | Training snapshot saved at {self.snapshot_path}")

# Load checkpoint
def _load_snapshot(self, snapshot_path):
    loc = f"cuda:{self.local_rank}"  # Load to correct device
    snapshot = torch.load(snapshot_path, map_location=loc)
    self.model.load_state_dict(snapshot["MODEL_STATE"])
    self.epochs_run = snapshot["EPOCHS_RUN"]
    print(f"Resuming training from snapshot at Epoch {self.epochs_run}")
```

## Typical DDP Training Structure

A typical DDP training implementation has the following structure:

```mermaid
graph TD
    A["Initialize Process Group"] --> B["Prepare Model"]
    B --> C["Wrap Model with DDP"]
    C --> D["Configure Data Loader<br/>with DistributedSampler"]
    D --> E["Run Training Loop"]
    E --> F1["For each epoch"]
    F1 --> F2["Set sampler epoch"]
    F2 --> F3["Process batches"]
    F3 --> F4["Forward/Backward/Update"]
    F4 --> G{"Rank == 0?"}
    G -->|Yes| H["Save checkpoint"]
    G -->|No| F1
    H --> F1
    E --> I["Destroy Process Group"]
```

Sources:
- distributed/ddp-tutorial-series/multigpu_torchrun.py:94-100
- distributed/ddp-tutorial-series/multinode.py:95-101
- distributed/ddp/example.py:25-48

## Launching DDP Applications

Launching DDP applications differs between single-node and multi-node scenarios:

### Single-Node Launch with torch.multiprocessing

```python
# In the main script
if __name__ == "__main__":
    world_size = torch.cuda.device_count()
    mp.spawn(main, args=(world_size, args.save_every, args.total_epochs, args.batch_size), 
             nprocs=world_size)
```

Sources:
- distributed/ddp-tutorial-series/multigpu.py:104

### Multi-Node Launch with torchrun

On command line:
```bash
# Single-node multiple GPUs
torchrun --nproc_per_node=NUM_GPUS script.py [args]

# Multi-node
# Node 0:
torchrun --nnodes=2 --node_rank=0 --nproc_per_node=NUM_GPUS 
         --master_addr=MASTER_IP --master_port=PORT script.py [args]

# Node 1:
torchrun --nnodes=2 --node_rank=1 --nproc_per_node=NUM_GPUS 
         --master_addr=MASTER_IP --master_port=PORT script.py [args]
```

Your script should handle the environment variables set by torchrun:
```python
def ddp_setup():
    torch.cuda.set_device(int(os.environ["LOCAL_RANK"]))
    init_process_group(backend="nccl")
```

Sources:
- distributed/ddp/README.md:157-162
- distributed/ddp-tutorial-series/multigpu_torchrun.py:13-15

## Best Practices

1. **Backend Selection**: Use `nccl` backend for GPU training, `gloo` for CPU training or Windows platforms
2. **Checkpoint Management**: Save checkpoints from a single process (rank 0) to avoid file conflicts
3. **Data Sampling**: Always use `DistributedSampler` and call `set_epoch()` before each epoch to ensure proper data distribution
4. **Resource Allocation**: Typically assign one GPU per process for optimal performance
5. **Error Handling**: Add proper error handling since an error in one process can cause deadlocks
6. **Clean Shutdown**: Always call `destroy_process_group()` at the end to properly clean up resources

Sources:
- distributed/ddp/README.md:39-51
- distributed/ddp-tutorial-series/multigpu.py:13-22
- distributed/ddp-tutorial-series/multinode.py:13-15

## Example Code Walkthrough

Let's examine the simplest complete example from the repository:

```python
# Initialize DDP
def ddp_setup():
    torch.cuda.set_device(int(os.environ["LOCAL_RANK"]))
    init_process_group(backend="nccl")

# Main function
def main(save_every, total_epochs, batch_size):
    ddp_setup()
    dataset, model, optimizer = load_train_objs()
    train_data = prepare_dataloader(dataset, batch_size)
    trainer = Trainer(model, train_data, optimizer, save_every, snapshot_path)
    trainer.train(total_epochs)
    destroy_process_group()

# Entry point
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='simple distributed training job')
    parser.add_argument('total_epochs', type=int, help='Total epochs to train the model')
    parser.add_argument('save_every', type=int, help='How often to save a snapshot')
    parser.add_argument('--batch_size', default=32, type=int, help='Input batch size on each device (default: 32)')
    args = parser.parse_args()
    
    main(args.save_every, args.total_epochs, args.batch_size)
```

Sources:
- distributed/ddp-tutorial-series/multigpu_torchrun.py:13-15, 94-111

This design follows a modular approach where:
1. Process group initialization is separated from model setup
2. Training logic is encapsulated in a Trainer class
3. Data loading is handled by helper functions
4. Main function orchestrates the overall flow

## Conclusion

PyTorch's DistributedDataParallel (DDP) provides an efficient way to scale model training across multiple GPUs and nodes. The examples in the repository show how to implement DDP for both single-node and multi-node scenarios, with different approaches for process initialization and launching. By following these patterns, you can implement distributed training that scales effectively with your available hardware.

---

# Page: Parameter Server with RPC

# Parameter Server with RPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distributed/rpc/parameter_server/README.md](distributed/rpc/parameter_server/README.md)
- [distributed/rpc/parameter_server/rpc_parameter_server.py](distributed/rpc/parameter_server/rpc_parameter_server.py)

</details>



## Purpose and Overview

This document describes the parameter server implementation using PyTorch's Remote Procedure Call (RPC) framework within the PyTorch examples repository. The system demonstrates how to perform distributed training using a central parameter server architecture, where model parameters are hosted on a dedicated server while multiple trainers perform computation with their local data.

For information about standard distributed data parallel training, see [DistributedDataParallel (DDP)](#6.1).

## Parameter Server Architecture Concept

The parameter server architecture is a distributed computing paradigm where:

1. A central server hosts and maintains model parameters
2. Multiple worker nodes (trainers) perform computations using local data batches
3. Workers communicate with the server for parameter updates rather than with each other
4. The server aggregates and applies updates from all workers

```mermaid
flowchart TD
    subgraph "Parameter Server"
        PS["ParameterServer Class"] --> Model["Neural Network Model"]
        Model --> Parameters["Model Parameters"]
    end
    
    subgraph "Trainer 1"
        T1["TrainerNet"] --> Data1["Local Data Batch"]
        T1 --> Compute1["Forward/Backward Pass"]
    end
    
    subgraph "Trainer 2"
        T2["TrainerNet"] --> Data2["Local Data Batch"]
        T2 --> Compute2["Forward/Backward Pass"]
    end
    
    subgraph "Trainer N"
        TN["TrainerNet"] --> DataN["Local Data Batch"]
        TN --> ComputeN["Forward/Backward Pass"]
    end
    
    Parameters <--> T1
    Parameters <--> T2
    Parameters <--> TN
```

Sources: [distributed/rpc/parameter_server/rpc_parameter_server.py:82-114](), [distributed/rpc/parameter_server/rpc_parameter_server.py:149-165]()

## PyTorch RPC Framework

The implementation leverages PyTorch's RPC (Remote Procedure Call) framework to enable distributed communication:

1. **RRef (Remote Reference)**: References to objects that exist on a remote worker
2. **RPC Primitives**:
   - `rpc.rpc_sync`: Synchronous remote procedure call
   - `rpc.remote`: Asynchronous remote function execution returning an RRef
3. **Distributed Autograd**: Automatic gradient computation across processes
4. **Distributed Optimizer**: Optimizes parameters that may be distributed across multiple workers

```mermaid
flowchart LR
    subgraph "Local Process"
        LocalCode["Python Code"] --> RPC["RPC API"]
    end
    
    subgraph "Remote Process"
        RemoteFunction["Remote Function"]
        RemoteObject["Remote Object"]
    end
    
    RPC -- "rpc_sync()" --> RemoteFunction
    RPC -- "remote()" --> RemoteObject
    RemoteObject -- "RRef" --> LocalCode
```

Sources: [distributed/rpc/parameter_server/rpc_parameter_server.py:64-78](), [distributed/rpc/parameter_server/rpc_parameter_server.py:6-12]()

## System Components

### Parameter Server

The parameter server is responsible for:
- Hosting the neural network model and its parameters
- Processing forward passes requested by trainers
- Storing parameter gradients computed through distributed autograd
- Providing parameter references to the distributed optimizer

```python
class ParameterServer(nn.Module):
    # Hosts and manages the model parameters
    # Provides methods for forward pass and gradient access
    # Wraps parameters in RRefs for remote access
```

Sources: [distributed/rpc/parameter_server/rpc_parameter_server.py:82-114]()

### Trainer Nodes

Trainer nodes are responsible for:
- Loading and preprocessing local data batches
- Requesting forward passes from the parameter server
- Computing gradients using distributed autograd
- Initiating optimization steps using the distributed optimizer

```python
class TrainerNet(nn.Module):
    # Maintains a reference to the parameter server
    # Forwards data to the parameter server for processing
    # Participates in distributed autograd computation
```

Sources: [distributed/rpc/parameter_server/rpc_parameter_server.py:149-165]()

### Helper Functions for Remote Operations

The system includes utility functions to simplify RPC operations:

1. `call_method`: Invokes a method on a local value referenced by an RRef
2. `remote_method`: Executes a method on a remote object via RPC

These functions enable a natural Python-like interface for remote operations.

Sources: [distributed/rpc/parameter_server/rpc_parameter_server.py:64-78]()

## Implementation Details

### Neural Network Model

The example uses a convolutional neural network for MNIST digit classification:

```mermaid
flowchart LR
    Input["Input: 1x28x28"] --> Conv1["Conv1: 32 filters"]
    Conv1 --> ReLU1["ReLU"]
    ReLU1 --> Conv2["Conv2: 64 filters"]
    Conv2 --> MaxPool["Max Pool"]
    MaxPool --> Dropout1["Dropout 0.25"]
    Dropout1 --> Flatten["Flatten"]
    Flatten --> FC1["FC1: 9216->128"]
    FC1 --> ReLU2["ReLU"]
    ReLU2 --> Dropout2["Dropout 0.5"]
    Dropout2 --> FC2["FC2: 128->10"]
    FC2 --> LogSoftmax["Log Softmax"]
    LogSoftmax --> Output["Output: 10 classes"]
```

The model supports optional GPU usage and can distribute layers across multiple GPUs if available.

Sources: [distributed/rpc/parameter_server/rpc_parameter_server.py:18-56]()

### Distributed Training Flow

The distributed training process follows these steps:

```mermaid
sequenceDiagram
    participant Trainer
    participant PS as Parameter Server
    
    Note over Trainer,PS: Initialization Phase
    Trainer->>PS: Get parameter references (RRefs)
    Trainer->>Trainer: Create DistributedOptimizer with RRefs
    
    loop For each batch
        Note over Trainer,PS: Forward Phase
        Trainer->>Trainer: Load data batch
        Trainer->>PS: Forward pass request
        PS->>PS: Run model
        PS->>Trainer: Return predictions
        
        Note over Trainer,PS: Backward Phase
        Trainer->>Trainer: Compute loss
        Trainer->>PS: Backward pass (via dist_autograd)
        PS->>PS: Store gradients
        
        Note over Trainer,PS: Optimization Phase
        Trainer->>PS: Optimization step
        PS->>PS: Update parameters
    end
```

Sources: [distributed/rpc/parameter_server/rpc_parameter_server.py:168-193](), [distributed/rpc/parameter_server/rpc_parameter_server.py:214-224]()

## Setup and Execution

### Process Structure

The implementation uses Python's multiprocessing to create separate processes for the parameter server and trainers:

```mermaid
flowchart TD
    Main["Main Process"] --> PS["Parameter Server Process"]
    Main --> T1["Trainer Process 1"]
    Main --> T2["Trainer Process 2"]
    Main --> TN["Trainer Process N"]
    
    PS -- "RPC" --> T1
    PS -- "RPC" --> T2
    PS -- "RPC" --> TN
```

Sources: [distributed/rpc/parameter_server/rpc_parameter_server.py:229-306]()

### RPC Initialization

Each process initializes its RPC environment with a unique name, rank, and the total world size:

```python
# On parameter server
rpc.init_rpc(name="parameter_server", rank=rank, world_size=world_size)

# On trainer
rpc.init_rpc(name=f"trainer_{rank}", rank=rank, world_size=world_size)
```

Sources: [distributed/rpc/parameter_server/rpc_parameter_server.py:131-141](), [distributed/rpc/parameter_server/rpc_parameter_server.py:215-219]()

### Training Process

1. **Parameter Server Creation**:
   - Instantiates the neural network model
   - Waits for RPC requests from trainers

2. **Trainer Initialization**:
   - Connects to the parameter server via RPC
   - Obtains remote references to model parameters
   - Creates a distributed optimizer

3. **Training Loop**:
   - Trainers load data batches
   - Creates a distributed autograd context
   - Requests forward pass from parameter server
   - Computes loss and initiates backward pass
   - Triggers optimization step
   - Evaluates model accuracy

Sources: [distributed/rpc/parameter_server/rpc_parameter_server.py:168-193](), [distributed/rpc/parameter_server/rpc_parameter_server.py:196-210]()

## GPU Support

The implementation supports using up to 2 GPUs for model execution:

1. The model can be partitioned across GPUs:
   - First two convolutional layers on first GPU
   - Remaining layers on second GPU (if available)

2. Data transfer between device memory is handled automatically during forward passes

3. Tensors are moved to CPU before being transmitted over RPC (limitation of PyTorch 1.5.0)

Sources: [distributed/rpc/parameter_server/rpc_parameter_server.py:19-50](), [distributed/rpc/parameter_server/rpc_parameter_server.py:90-96]()

## Usage Guide

To run the example:

1. **Start the Parameter Server**:
```
python rpc_parameter_server.py --world_size=N --rank=0 [--num_gpus=G]
```

2. **Start Trainer Processes** (in separate terminal windows):
```
python rpc_parameter_server.py --world_size=N --rank=R [--num_gpus=G]
```

Where:
- `N` is the total number of processes (parameter server + trainers)
- `R` is the rank of the current process (1 to N-1 for trainers)
- `G` is the number of GPUs to use (0-2)

Additional configuration options:
- `--master_addr`: Address of the master node (default: localhost)
- `--master_port`: Port for the master node (default: 29500)

Sources: [distributed/rpc/parameter_server/README.md:1-11](), [distributed/rpc/parameter_server/rpc_parameter_server.py:229-266]()

## Key Advantages and Limitations

### Advantages
- Centralizes parameter management
- Allows heterogeneous worker nodes
- Simplifies model architecture changes
- Flexible communication patterns
- Works with limited GPU resources

### Limitations
- As of PyTorch 1.5.0, RPC only supports CPU tensors
- May have higher communication overhead than DDP
- Limited to 0-2 GPUs in this example implementation
- Less efficient for models with many parameters

Sources: [distributed/rpc/parameter_server/rpc_parameter_server.py:93-95](), [distributed/rpc/parameter_server/README.md:8-10]()

---

# Page: Advanced Distributed Training

# Advanced Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main_distributed.yaml](.github/workflows/main_distributed.yaml)
- [distributed/FSDP/T5_training.py](distributed/FSDP/T5_training.py)
- [distributed/FSDP/model_checkpointing/checkpoint_handler.py](distributed/FSDP/model_checkpointing/checkpoint_handler.py)
- [distributed/FSDP/requirements.txt](distributed/FSDP/requirements.txt)
- [distributed/FSDP/summarization_dataset.py](distributed/FSDP/summarization_dataset.py)
- [distributed/FSDP/utils/train_utils.py](distributed/FSDP/utils/train_utils.py)
- [distributed/tensor_parallelism/README.md](distributed/tensor_parallelism/README.md)
- [distributed/tensor_parallelism/fsdp_tp_example.py](distributed/tensor_parallelism/fsdp_tp_example.py)
- [distributed/tensor_parallelism/llama2_model.py](distributed/tensor_parallelism/llama2_model.py)
- [distributed/tensor_parallelism/requirements.txt](distributed/tensor_parallelism/requirements.txt)
- [run_distributed_examples.sh](run_distributed_examples.sh)
- [utils.sh](utils.sh)

</details>



This document covers advanced distributed training techniques in PyTorch beyond basic data parallelism. It focuses on Fully Sharded Data Parallel (FSDP), Tensor Parallelism (TP), and hybrid approaches that combine multiple parallelism strategies for training large models efficiently. For basic DistributedDataParallel (DDP) implementations, see [DistributedDataParallel (DDP)](#6.1). For parameter server implementations with RPC, see [Parameter Server with RPC](#6.2).

## 1. Advanced Parallelism Strategies

Modern large-scale models often exceed the memory capacity of a single GPU. Advanced distributed training techniques allow efficient scaling by using different approaches to split model and data across multiple devices.

```mermaid
graph TD
    subgraph "Distributed Training Techniques"
        DP["Data Parallelism"]
        MP["Model Parallelism"]
        TP["Tensor Parallelism"]
        SP["Sequence Parallelism"]
        FSDP["Fully Sharded Data Parallel"]
        Hybrid["Hybrid Parallelism"]
    end
    
    DP --> DDP["DistributedDataParallel"]
    DP --> FSDP
    MP --> TP
    MP --> SP
    TP --> Megatron["Megatron-LM Style"]
    Hybrid --> FSDP_TP["FSDP + TP"]
    Hybrid --> FSDP_TP_SP["FSDP + TP + SP"]
    
    DDP ----> |"Replicated Model,\nSharded Data"| ModelReplication
    FSDP ----> |"Sharded Model,\nSharded Data"| ParameterSharding
    TP ----> |"Split Layer Matrices"| MatrixSharding
    SP ----> |"Split Sequence Dimension"| SequenceSharding
    
    class FSDP,TP,FSDP_TP,SP,FSDP_TP_SP important
```

Sources: 
- [distributed/tensor_parallelism/fsdp_tp_example.py:32-61]()
- [distributed/FSDP/T5_training.py:114-128]()

## 2. Fully Sharded Data Parallel (FSDP)

FSDP is an advanced form of data parallelism that shards model parameters, gradients, and optimizer states across data parallel workers, dramatically reducing memory requirements per GPU.

### 2.1 Key Features

- **Parameter Sharding**: Each GPU stores only a portion of the model parameters
- **Memory Efficiency**: Reduces memory footprint compared to standard DDP
- **Activation Checkpointing**: Can be combined with activation checkpointing for additional memory savings
- **Mixed Precision Support**: Works with various precision policies (FP16, BF16)
- **Flexible Sharding Strategies**: Supports different levels of sharding granularity

### 2.2 FSDP Implementation Example

The following diagram shows how FSDP is implemented for a T5 model in the examples repository:

```mermaid
flowchart TD
    subgraph "Model Setup"
        Model["T5ForConditionalGeneration"] --> FSDP["FSDP Wrapped Model"]
    end
    
    subgraph "Policy Configuration"
        MP["Mixed Precision Policy"] --> |"Applied to"| FSDP
        WP["T5 Auto Wrap Policy"] --> |"Applied to"| FSDP
        SS["Sharding Strategy"] --> |"Applied to"| FSDP
        AC["Activation Checkpointing"] --> |"Optional"| FSDP
    end
    
    subgraph "Training Loop"
        FSDP --> Forward["Forward Pass"]
        Forward --> Loss["Loss Calculation"]
        Loss --> Backward["Backward Pass"]
        Backward --> AllGather["All-Gather (hidden)"]
        AllGather --> Optimizer["Optimizer Step"]
        Optimizer --> FSDP
    end
    
    subgraph "Checkpointing"
        FSDP --> |"Save"| FSD["Full State Dict"]
        FSDP --> |"Save"| SSD["Sharded State Dict"]
    end
```

Sources:
- [distributed/FSDP/T5_training.py:114-128]()
- [distributed/FSDP/T5_training.py:147-192]()
- [distributed/FSDP/model_checkpointing/checkpoint_handler.py:41-120]()

## 3. Tensor Parallelism

Tensor Parallelism divides individual tensors (weights) within layers across multiple devices, allowing model parts to be computed in parallel.

### 3.1 Core Concepts

Tensor Parallelism splits layer operations across devices:
- **Columnwise Parallel**: Splits the output dimension of linear layers
- **Rowwise Parallel**: Splits the input dimension of linear layers 
- **Attention Head Parallelism**: Distributes attention heads across devices

```mermaid
graph LR
    subgraph "Linear Layer Parallelism"
        Input["Input Tensor\n(batch, seq_len, dim)"] --> |"Split across dim"| RowParallel["Rowwise Parallel"]
        Input --> ColParallel["Columnwise Parallel"]
        RowParallel --> |"Partial results"| AllReduce["AllReduce"]
        ColParallel --> |"Partial results"| AllGather["AllGather"]
        AllReduce --> Output["Output Tensor"]
        AllGather --> Output
    end
    
    subgraph "Attention Parallelism"
        Attention["Attention Module"] --> QHeads["Query Heads"]
        Attention --> KVHeads["Key-Value Heads"]
        QHeads --> |"Distributed Across GPUs"| ParallelHeads["Parallel Computation"]
        KVHeads --> |"Distributed Across GPUs"| ParallelHeads
        ParallelHeads --> |"Results Combined"| AttentionOutput["Attention Output"]
    end
```

Sources:
- [distributed/tensor_parallelism/fsdp_tp_example.py:107-151]()
- [distributed/tensor_parallelism/llama2_model.py:145-151]()

### 3.2 Sequence Parallelism

Sequence Parallelism splits the sequence dimension across devices, complementing Tensor Parallelism for improved efficiency with long sequences.

```mermaid
flowchart LR
    subgraph "Without Sequence Parallelism"
        Seq1["Full Sequence\n(batch, seq_len, dim)"] --> |"Process on GPU 1"| Out1["Output on GPU 1"]
    end
    
    subgraph "With Sequence Parallelism"
        Seq2["Sequence\n(batch, seq_len, dim)"] --> SeqSplit["Split Sequence"]
        SeqSplit --> |"Shard 1"| GPU1["GPU 1 Process"]
        SeqSplit --> |"Shard 2"| GPU2["GPU 2 Process"]
        SeqSplit --> |"..."| GPUDots["..."]
        SeqSplit --> |"Shard N"| GPUN["GPU N Process"]
        GPU1 --> |"Partial Result"| AllGatherSeq["All-Gather"]
        GPU2 --> |"Partial Result"| AllGatherSeq
        GPUDots --> |"Partial Result"| AllGatherSeq
        GPUN --> |"Partial Result"| AllGatherSeq
        AllGatherSeq --> Out2["Complete Output"]
    end
```

Sources:
- [distributed/tensor_parallelism/fsdp_tp_example.py:112-113]()
- [distributed/tensor_parallelism/fsdp_tp_example.py:122-138]()

## 4. 2D Parallelism: Combining FSDP and Tensor Parallelism

The examples repository demonstrates a hybrid approach combining FSDP with Tensor Parallelism, creating a 2D parallelism strategy for extreme scale.

### 4.1 Architecture Overview

```mermaid
graph TD
    subgraph "2D Parallelism (FSDP + TP)"
        DP["Data Parallel (DP)"] --- |"Across Hosts"| FSDP["FSDP Shards"]
        TP["Tensor Parallel (TP)"] --- |"Within Host"| GPUs["GPU Cluster"]
    end
    
    subgraph "Deployment Structure"
        Host1["Host 1\n8 GPUs\n(TP Group)"] --- FSDP_Groups["FSDP Communication Groups"]
        Host2["Host 2\n8 GPUs\n(TP Group)"] --- FSDP_Groups
        HostN["Host N\n8 GPUs\n(TP Group)"] --- FSDP_Groups
    end
    
    subgraph "Device Mesh Implementation"
        DeviceMesh["2D Device Mesh\n(dp_size, tp_size)"] --> DPDim["DP Dimension"]
        DeviceMesh --> TPDim["TP Dimension"]
        DPDim --> FSDPModel["FSDP Model Wrapping"]
        TPDim --> TPModel["Tensor Parallel Model"]
    end
```

Sources:
- [distributed/tensor_parallelism/fsdp_tp_example.py:32-61]()
- [distributed/tensor_parallelism/fsdp_tp_example.py:78-87]()

### 4.2 Implementation Details

In the 2D approach, the parallelization happens across two dimensions:

1. **Data Parallel (DP) Dimension**: Uses FSDP for parameter sharding across different hosts/nodes
2. **Tensor Parallel (TP) Dimension**: Splits tensor operations within each host

The implementation creates a device mesh and applies the appropriate parallelization strategy to each module:

```mermaid
flowchart TD
    subgraph "Device Mesh Setup"
        Init["init_device_mesh"] --> DeviceMesh["Device Mesh\n(dp_size, tp_size)"]
        DeviceMesh --> DPMesh["DP Mesh"]
        DeviceMesh --> TPMesh["TP Mesh"]
    end
    
    subgraph "Model Parallelization"
        Model["Llama2 Model"] --> |"parallelize_module"| ParallelizedModules["Parallelized Module Components"]
        ParallelizedModules --> |"Apply TP"| TPComponents["TP Components\n- Embedding\n- Attention\n- FFN"]
        ParallelizedModules --> |"Wrap with FSDP"| FSDPModel["FSDP Wrapped Model"]
    end
    
    subgraph "Training"
        FSDPModel --> Forward["Forward Pass"]
        Forward --> Backward["Backward Pass"]
        Backward --> OptStep["Optimizer Step"]
    end
```

Sources:
- [distributed/tensor_parallelism/fsdp_tp_example.py:78-87]()
- [distributed/tensor_parallelism/fsdp_tp_example.py:104-151]()
- [distributed/tensor_parallelism/fsdp_tp_example.py:154-178]()

## 5. Distributed Checkpointing

Efficient checkpoint management is crucial for distributed training. The repository provides several strategies for saving and loading models in distributed settings.

### 5.1 Checkpoint Types

Three main state dictionary types are supported:

1. **Full State Dict**: Complete model on rank 0 (traditional approach)
2. **Sharded State Dict**: Shards distributed across ranks (storage-efficient)
3. **Local State Dict**: Maintains original sharded format (fast saving/loading)

```mermaid
flowchart LR
    subgraph "Checkpoint Types"
        FSDP["FSDP Model"] --> FSD["Full State Dict\n(Consolidated)"]
        FSDP --> SSD["Sharded State Dict\n(Distributed Storage)"]
        FSDP --> LSD["Local State Dict\n(FSDP Internal Format)"]
    end
    
    subgraph "Saving Process"
        FSD --> SaveFSD["Save to Single File\n(Rank 0 Only)"]
        SSD --> SaveSSD["Save to Distributed Files\n(All Ranks)"]
        LSD --> SaveLSD["Save Local Shards\n(All Ranks)"]
    end
    
    subgraph "Loading Process"
        SaveFSD --> LoadFSD["Load on Rank 0\nBroadcast to Others"]
        SaveSSD --> LoadSSD["Each Rank Loads\nRelevant Shards"]
        SaveLSD --> LoadLSD["Each Rank Loads\nExact Same Shard"]
    end
```

Sources:
- [distributed/FSDP/model_checkpointing/checkpoint_handler.py:41-120]()
- [distributed/FSDP/model_checkpointing/checkpoint_handler.py:121-156]()
- [distributed/FSDP/model_checkpointing/checkpoint_handler.py:242-307]()

### 5.2 Checkpoint Implementation

The example repository provides utilities for saving and loading models with different checkpoint strategies. This is particularly important for large models that can't fit on a single GPU.

```mermaid
flowchart TD
    subgraph "Checkpoint Workflow"
        Train["Training Loop"] --> |"Best Validation"| SaveCheck["Save Checkpoint"]
        SaveCheck --> CheckType{"Checkpoint\nType?"}
        CheckType --> |"FULL_STATE_DICT"| SaveFull["save_model_checkpoint"]
        CheckType --> |"SHARDED_STATE_DICT"| SaveSharded["save_model_and_optimizer_sharded"]
        SaveFull --> |"Next Epoch"| Train
        SaveSharded --> |"Next Epoch"| Train
        
        subgraph "Optimizer State"
            SaveFull --> |"If save_optimizer=True"| SaveOptim["save_optimizer_checkpoint"]
            SaveSharded --> |"If save_optimizer=True"| SaveOptimSharded["Include in Sharded Checkpoint"]
        end
    end
```

Sources:
- [distributed/FSDP/T5_training.py:173-187]()
- [distributed/FSDP/model_checkpointing/checkpoint_handler.py:82-120]()
- [distributed/FSDP/model_checkpointing/checkpoint_handler.py:121-185]()

## 6. Performance Optimization Techniques

Several techniques are used to optimize performance in advanced distributed training.

### 6.1 Mixed Precision Training

Using lower precision formats (FP16 or BF16) can significantly reduce memory usage and increase training speed.

```mermaid
flowchart TD
    subgraph "Mixed Precision Configuration"
        Config["Training Config"] --> |"Check mixed_precision"| MPCheck{"mixed_precision\nenabled?"}
        MPCheck --> |"No"| FP32["Use FP32"]
        MPCheck --> |"Yes"| BFCheck{"bfloat16\navailable?"}
        BFCheck --> |"Yes"| BF16["Use BF16 Policy"]
        BFCheck --> |"No"| FPCheck{"use_fp16\nenabled?"}
        FPCheck --> |"Yes"| FP16["Use FP16 Policy"]
        FPCheck --> |"No"| FP32
    end
    
    subgraph "Application to Model"
        BF16 --> |"Apply to"| FSDP["FSDP Model"]
        FP16 --> |"Apply to"| FSDP
        FP32 --> |"Apply to"| FSDP
    end
```

Sources:
- [distributed/FSDP/T5_training.py:47-73]()
- [distributed/FSDP/T5_training.py:114-123]()

### 6.2 Activation Checkpointing

Activation checkpointing trades computation for memory by recomputing activations during the backward pass instead of storing them.

```mermaid
flowchart LR
    subgraph "Without Activation Checkpointing"
        FwdNoCheck["Forward Pass"] --> |"Store All\nActivations"| Memory["Large Memory\nFootprint"]
        Memory --> BwdNoCheck["Backward Pass"]
    end
    
    subgraph "With Activation Checkpointing"
        FwdCheck["Forward Pass"] --> |"Store Selected\nCheckpoints"| ReducedMem["Reduced Memory\nFootprint"]
        ReducedMem --> |"Recompute\nActivations"| BwdCheck["Backward Pass"]
    end
```

Sources:
- [distributed/FSDP/T5_training.py:125-127]()

## 7. Example Implementations

### 7.1 T5 Training with FSDP

The repository includes a complete example of training a T5 model using FSDP for text summarization.

```mermaid
flowchart TD
    subgraph "T5 Training Setup"
        Config["Training Config"] --> DataLoad["Load WikiHow\nDataset"]
        DataLoad --> Tokenize["Tokenize Data"]
        Tokenize --> DLoader["DistributedDataLoader"]
        
        ModelSetup["T5ForConditionalGeneration"] --> Policy["Get FSDP Policies"]
        Policy --> WrapFSDP["Wrap Model with FSDP"]
        WrapFSDP --> OptSetup["AdamW Optimizer"]
    end
    
    subgraph "Training Loop"
        OptSetup --> Epoch["For Each Epoch"]
        Epoch --> BatchIter["Iterate Batches"]
        BatchIter --> Forward["Forward Pass"]
        Forward --> Loss["Calculate Loss"]
        Loss --> Backward["Backward Pass"]
        Backward --> OptStep["Optimizer Step"]
        OptStep --> ValidationCheck{"Run\nValidation?"}
        ValidationCheck --> |"Yes"| Validate["Validate Model"]
        ValidationCheck --> |"No"| NextEpoch["Next Epoch"]
        Validate --> NextEpoch
        NextEpoch --> CheckpointCheck{"Best\nValidation?"}
        CheckpointCheck --> |"Yes"| SaveModel["Save Checkpoint"]
        CheckpointCheck --> |"No"| Epoch
        SaveModel --> Epoch
    end
```

Sources:
- [distributed/FSDP/T5_training.py:76-128]()
- [distributed/FSDP/T5_training.py:147-192]()
- [distributed/FSDP/utils/train_utils.py:35-96]()

### 7.2 FSDP + Tensor Parallelism for Llama2

The repository demonstrates how to combine FSDP with Tensor Parallelism for training large models like Llama2.

```mermaid
flowchart TD
    subgraph "Model Configuration"
        ModelArgs["Llama2 ModelArgs"] --> LlamaModel["Transformer Model"]
        LlamaModel --> Parallelize["Apply Parallelization Plan"]
    end
    
    subgraph "Parallelization Strategy"
        Parallelize --> EmbeddingPlan["Embedding Layer: RowwiseParallel"]
        Parallelize --> AttentionPlan["Attention Layers:\n- WQ, WK, WV: ColwiseParallel\n- WO: RowwiseParallel"]
        Parallelize --> FFNPlan["Feed Forward Network:\n- W1, W3: ColwiseParallel\n- W2: RowwiseParallel"]
        Parallelize --> NormPlan["Layer Norms: SequenceParallel"]
        
        EmbeddingPlan --> ApplyFSDP["Apply FSDP Wrapping"]
        AttentionPlan --> ApplyFSDP
        FFNPlan --> ApplyFSDP
        NormPlan --> ApplyFSDP
    end
    
    subgraph "Training Process"
        ApplyFSDP --> FwdPass["Forward Pass"]
        FwdPass --> CalcLoss["Calculate Loss"]
        CalcLoss --> BwdPass["Backward Pass"]
        BwdPass --> OptimizerStep["Update Weights"]
    end
```

Sources:
- [distributed/tensor_parallelism/fsdp_tp_example.py:96-151]()
- [distributed/tensor_parallelism/fsdp_tp_example.py:154-178]()
- [distributed/tensor_parallelism/llama2_model.py:348-462]()

## 8. Conclusion

Advanced distributed training techniques are essential for efficiently training large neural network models. By combining strategies like FSDP, Tensor Parallelism, and Sequence Parallelism, you can scale training to very large models across multiple GPUs and nodes.

The PyTorch examples repository demonstrates these techniques with practical implementations that can be adapted to various model architectures and tasks.

| Technique | Key Benefit | Best Use Case | Implementation Complexity |
|-----------|-------------|---------------|---------------------------|
| FSDP | Memory efficiency through parameter sharding | Large models that don't fit on a single GPU | Medium |
| Tensor Parallelism | Distributes computation within layers | Models with large individual layers | High |
| Sequence Parallelism | Distributes sequence dimension | Long sequence models | High |
| 2D Parallelism | Combines benefits of FSDP and TP | Very large models with long sequences | Very High |

Sources:
- [distributed/tensor_parallelism/fsdp_tp_example.py:32-61]()
- [distributed/FSDP/T5_training.py:114-128]()
- [run_distributed_examples.sh:33-38]()

---

# Page: Graph Neural Networks

# Graph Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/source/index.rst](docs/source/index.rst)
- [gat/README.md](gat/README.md)
- [gat/main.py](gat/main.py)
- [gcn/README.md](gcn/README.md)
- [gcn/main.py](gcn/main.py)

</details>



## Purpose and Scope

This document provides an overview of Graph Neural Network (GNN) implementations available in the PyTorch examples repository. It covers the theoretical foundations, architectures, implementation details, and usage of Graph Convolutional Networks (GCN) and Graph Attention Networks (GAT) for semi-supervised node classification on graph-structured data. The examples demonstrate how to use PyTorch to implement state-of-the-art graph neural network architectures for learning on graph data.

## Introduction to Graph Neural Networks

Graph Neural Networks are deep learning models designed to process data represented as graphs. Unlike traditional neural networks that operate on regular grid-like structures (e.g., images) or sequences (e.g., text), GNNs can directly operate on graph-structured data, where entities (nodes) have complex relationships (edges) with each other.

```mermaid
graph TD
    subgraph "Graph Neural Network Types"
        GNN["Graph Neural Networks"] --> GCN["Graph Convolutional Networks"]
        GNN --> GAT["Graph Attention Networks"]
        GNN --> GraphSAGE["GraphSAGE (Not Implemented)"]
        GNN --> GIN["Graph Isomorphism Networks (Not Implemented)"]
    end
    
    subgraph "Applications"
        GNN --> NodeClass["Node Classification"]
        GNN --> LinkPred["Link Prediction (Not Implemented)"]
        GNN --> GraphClass["Graph Classification (Not Implemented)"]
    end
    
    subgraph "Available Implementations"
        GCN --> CoraGCN["GCN on Cora Dataset"]
        GAT --> CoraGAT["GAT on Cora Dataset"]
    end
```

Sources: [gat/README.md:1-15](), [gcn/README.md:1-6]()

## Common Components

### Cora Dataset

Both GCN and GAT implementations use the Cora dataset, a standard benchmark for graph-based machine learning tasks. The dataset consists of scientific publications, where:
- Nodes represent papers
- Edges represent citation relationships
- Each paper has a feature vector (binary word attributes)
- Each paper belongs to one of seven classes

The dataset is automatically downloaded, preprocessed, and ready to use in both examples.

```mermaid
graph LR
    subgraph "Cora Dataset Structure"
        Papers["Papers (Nodes)"] -->|"has"| Features["Binary Word Features"]
        Papers -->|"belongs to"| Classes["7 Classes"]
        Papers -->|"cites"| Papers
    end
    
    subgraph "Dataset Loading Process"
        Download["Download from\nlinqs-data.soe.ucsc.edu"] --> Extract["Extract .tgz File"]
        Extract --> ParseContent["Parse cora.content\n(Node Features & Labels)"]
        Extract --> ParseCites["Parse cora.cites\n(Edge Information)"]
        ParseContent --> CreateFeatures["Create Feature Matrix"]
        ParseCites --> CreateAdjMat["Create Adjacency Matrix"]
        CreateFeatures --> Normalize["Normalize Features"]
        CreateAdjMat --> AddSelfLoops["Add Self-Loops"]
        AddSelfLoops --> NormalizeAdj["Normalize Adjacency Matrix"]
    end
```

Sources: [gcn/main.py:115-166](), [gat/main.py:209-250]()

### Data Processing and Training

Both implementations follow a similar procedure for data processing and model training:

1. The adjacency matrix is normalized using the renormalization trick: Â = D^(-1/2) * (A + I) * D^(-1/2), where A is the adjacency matrix, I is the identity matrix (self-loops), and D is the degree matrix.
2. The dataset is split into training, validation, and test sets.
3. The model is trained using the Adam optimizer with weight decay for regularization.
4. The model is evaluated on the validation set during training and on the test set after training.

| Component | GCN | GAT |
|-----------|-----|-----|
| Default Hidden Dimensions | 16 | 64 |
| Default Learning Rate | 0.01 | 0.005 |
| Default Weight Decay | 5e-4 | 5e-4 |
| Default Dropout | 0.5 | 0.6 |
| Default Training Epochs | 200 | 300 |
| Activation Function | ReLU | ELU |

Sources: [gcn/main.py:200-263](), [gat/main.py:256-285](), [gat/main.py:289-375]()

## Graph Convolutional Networks (GCN)

### Architecture Overview

Graph Convolutional Networks apply convolutional operations on graph-structured data by aggregating information from neighboring nodes to update node representations. The GCN implementation follows the architecture described in "Semi-Supervised Classification with Graph Convolutional Networks" by Kipf and Welling.

```mermaid
graph TD
    subgraph "GCN Architecture"
        InputFeatures["Input Node Features\n(h⁰)"] --> GC1["GraphConv Layer 1"]
        AdjMatrix["Normalized Adjacency Matrix\n(Â)"] --> GC1
        GC1 --> ReLU["ReLU Activation"]
        ReLU --> Dropout["Dropout"]
        Dropout --> GC2["GraphConv Layer 2"]
        AdjMatrix --> GC2
        GC2 --> LogSoftmax["Log Softmax"]
        LogSoftmax --> Output["Output Class Probabilities"]
    end
    
    subgraph "GraphConv Layer Operation"
        H["Node Features\n(h^l)"] --> MatMul1["Matrix Multiplication\nWith Weight (W)"]
        MatMul1 --> Support["Support\n(h^l·W)"]
        ÂMatrix["Normalized Adjacency Matrix\n(Â)"] --> MatMul2["Sparse Matrix Multiplication\nWith Support"]
        Support --> MatMul2
        MatMul2 --> AddBias["Add Bias (Optional)"]
        AddBias --> NewFeatures["New Node Features\n(h^(l+1))"]
    end
```

Sources: [gcn/main.py:14-65](), [gcn/main.py:67-112]()

### Implementation Details

The GCN model is implemented with two main classes:

1. `GraphConv`: Implements the graph convolution operation
   - Takes node features and normalized adjacency matrix as input
   - Applies the transformation: H' = Â * H * W
   - Optionally adds a bias term

2. `GCN`: Implements the complete GCN model
   - Contains two `GraphConv` layers
   - First layer followed by ReLU activation and dropout
   - Second layer followed by log-softmax activation for classification

The core message-passing equation in GCN is:

H^(l+1) = σ(D^(-1/2) * (A + I) * D^(-1/2) * H^(l) * W^(l))

Where:
- H^(l) is the node feature matrix at layer l
- A is the adjacency matrix
- I is the identity matrix (self-loops)
- D is the degree matrix
- W^(l) is the learnable weight matrix at layer l
- σ is the activation function (ReLU)

Sources: [gcn/main.py:14-112]()

### Usage Example

To train and evaluate the GCN model on the Cora dataset:

```bash
python main.py --epochs 200 --lr 0.01 --l2 5e-4 --dropout-p 0.5 --hidden-dim 16 --val-every 20
```

The implementation achieves approximately 82.5% classification accuracy on the test set after 200 epochs of training.

Sources: [gcn/README.md:27-34]()

## Graph Attention Networks (GAT)

### Architecture Overview

Graph Attention Networks extend GCNs by introducing an attention mechanism that allows nodes to weigh the importance of their neighbors differently. Unlike GCNs which use a fixed weighting scheme based on the graph structure, GATs learn adaptive weights through self-attention.

```mermaid
graph TD
    subgraph "GAT Architecture"
        InputFeatures["Input Node Features\n(h⁰)"] --> GA1["GraphAttention Layer 1\n(8 Attention Heads)"]
        AdjMatrix["Adjacency Matrix"] --> GA1
        GA1 --> ELU["ELU Activation"]
        ELU --> GA2["GraphAttention Layer 2\n(1 Attention Head)"]
        AdjMatrix --> GA2
        GA2 --> LogSoftmax["Log Softmax"]
        LogSoftmax --> Output["Output Class Probabilities"]
    end
    
    subgraph "GraphAttention Layer Operation"
        H["Node Features\n(h^l)"] --> Transform["Linear Transformation\n(W·h)"]
        Transform --> MultiHead["Multi-Head Attention"]
        MultiHead --> AttentionScores["Attention Scores\n(LeakyReLU(a^T[W·h_i||W·h_j]))"]
        AttentionScores --> MaskNonNeighbors["Mask Non-Neighbors\n(-9e16 for non-edges)"]
        MaskNonNeighbors --> Softmax["Softmax Over Neighbors"]
        Softmax --> WeightedAgg["Weighted Aggregation\n(Σ_j α_ij·W·h_j)"]
        WeightedAgg --> ConcatOrAvg["Concatenate or Average\nAttention Heads"]
    end
```

Sources: [gat/main.py:18-137](), [gat/main.py:143-203]()

### Implementation Details

The GAT model is implemented with two main classes:

1. `GraphAttentionLayer`: Implements the graph attention mechanism
   - Computes attention coefficients between nodes
   - Applies masked softmax to focus only on existing edges
   - Aggregates neighbor features using learned attention weights
   - Supports multi-head attention with concatenation or averaging

2. `GAT`: Implements the complete GAT model
   - Contains two `GraphAttentionLayer` layers
   - First layer with 8 attention heads followed by ELU activation
   - Second layer with a single attention head followed by log-softmax activation for classification

The core attention mechanism in GAT is defined by:

e_ij = LeakyReLU(a^T [W h_i || W h_j])
α_ij = softmax_j(e_ij) = exp(e_ij) / Σ_k(exp(e_ik))
h_i' = σ(Σ_j(α_ij W h_j))

Where:
- h_i is the feature vector of node i
- W is a learnable weight matrix
- a is a learnable attention vector
- α_ij is the attention coefficient from node i to node j
- σ is the activation function (ELU)

Sources: [gat/main.py:18-137](), [gat/main.py:143-203]()

### Usage Example

To train and evaluate the GAT model on the Cora dataset:

```bash
python main.py --epochs 300 --lr 0.005 --l2 5e-4 --dropout-p 0.6 --num-heads 8 --hidden-dim 64 --val-every 20
```

The implementation achieves approximately 81.25% classification accuracy on the test set after 300 epochs of training.

Sources: [gat/README.md:63-94](), [gat/README.md:99-100]()

## Comparison Between GCN and GAT

```mermaid
graph LR
    subgraph "Message Passing Comparison"
        subgraph "GCN"
            GCN_Node["Node i"] -->|"Fixed Weights\n(Based on Degree)"| GCN_Agg["Aggregation"]
            GCN_Agg --> GCN_Update["Updated\nRepresentation"]
        end
        
        subgraph "GAT"
            GAT_Node["Node i"] -->|"Learned Attention\nWeights"| GAT_Agg["Aggregation"]
            GAT_Agg --> GAT_Update["Updated\nRepresentation"]
        end
    end
```

| Aspect | GCN | GAT |
|--------|-----|-----|
| Message Passing | Equally weights neighbors based on degree | Uses learned attention weights for neighbors |
| Complexity | O(E) (E = number of edges) | O(E × F) (F = number of features) |
| Parameters | Fewer parameters | More parameters (attention mechanism) |
| Inductive Learning | Limited capability | Better capability through attention |
| Architecture | Two Graph Convolution layers | Two Graph Attention layers with multi-head attention |
| Implementation | `GraphConv` class | `GraphAttentionLayer` class |
| Default Performance | ~82.5% on Cora | ~81.25% on Cora |

Sources: [gcn/main.py:14-112](), [gat/main.py:18-203]()

## Running the Examples

Both GCN and GAT examples can be run directly from the command line with customizable hyperparameters. The examples will:
1. Automatically download the Cora dataset
2. Preprocess the data
3. Train the model
4. Evaluate on validation and test sets

### GCN Example

```bash
cd gcn
python main.py --epochs 200 --lr 0.01 --l2 5e-4 --dropout-p 0.5 --hidden-dim 16
```

### GAT Example

```bash
cd gat
python main.py --epochs 300 --lr 0.005 --l2 5e-4 --dropout-p 0.6 --num-heads 8 --hidden-dim 64
```

Sources: [gcn/main.py:200-263](), [gat/main.py:289-375]()

---

# Page: Graph Convolutional Networks (GCN)

# Graph Convolutional Networks (GCN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/source/index.rst](docs/source/index.rst)
- [gat/README.md](gat/README.md)
- [gat/main.py](gat/main.py)
- [gcn/README.md](gcn/README.md)
- [gcn/main.py](gcn/main.py)

</details>



## Purpose and Scope

This document explains the Graph Convolutional Network (GCN) implementation in the PyTorch Examples repository. It covers the mathematical foundation, architecture, implementation details, and usage of GCNs for semi-supervised node classification on graph-structured data. This implementation is based on the paper "Semi-Supervised Classification with Graph Convolutional Networks" by Thomas N. Kipf and Max Welling.

For information about Graph Attention Networks (GAT), which are a related but different approach to graph neural networks, see [Graph Attention Networks (GAT)](#7.2).

Sources: [gcn/README.md:1-7]()

## Mathematical Foundation

Graph Convolutional Networks perform message passing between nodes in a graph by leveraging the graph structure to aggregate information from neighboring nodes. The core operation in GCNs is the graph convolution, which can be mathematically described as:

```
H' = f(D^(-1/2) * A * D^(-1/2) * H * W)
```

Where:
- H: Input feature matrix with shape (N, F_in), where N is the number of nodes and F_in is the number of input features per node
- A: Adjacency matrix of the graph with shape (N, N), representing the relationships between nodes
- D: Degree matrix of the graph
- W: Learnable weight matrix with shape (F_in, F_out), where F_out is the number of output features per node
- f: Activation function (typically ReLU)

The term D^(-1/2) * A * D^(-1/2) is a symmetric normalization of the adjacency matrix, often referred to as the "renormalization trick".

Sources: [gcn/main.py:14-64]()

## Model Architecture

```mermaid
graph TD
    subgraph "GCN Architecture"
        Input["Input Features (N×F_in)"] --> GC1["Graph Convolution Layer 1"]
        Adj["Adjacency Matrix (N×N)"] --> GC1
        GC1 --> ReLU["ReLU Activation"]
        ReLU --> Dropout["Dropout"]
        Dropout --> GC2["Graph Convolution Layer 2"]
        Adj --> GC2
        GC2 --> LogSoftmax["Log Softmax"]
        LogSoftmax --> Output["Output (N×F_out)"]
    end
```

The GCN implementation consists of two main components:

1. **GraphConv Layer**: Implements a single graph convolutional operation that transforms node features by aggregating information from neighboring nodes.

2. **GCN Model**: Stacks multiple GraphConv layers with non-linear activations to form the complete network. The implemented GCN has two GraphConv layers with ReLU activation and dropout regularization between them.

Sources: [gcn/main.py:67-112]()

## Implementation Details

### Graph Convolutional Layer

The `GraphConv` class implements a single graph convolutional layer:

```mermaid
graph LR
    subgraph "GraphConv Layer"
        H["Input Features (H)"] --> MulKernel["× Kernel (W)"]
        MulKernel --> Support["Support (H×W)"]
        AdjMat["Normalized Adjacency Matrix"] --> SpMM["× Support"]
        Support --> SpMM
        SpMM --> BiasAdd["+ Bias (optional)"]
        BiasAdd --> Output["Output Features (H')"]
    end
```

Key components of the `GraphConv` layer:
- **Kernel (W)**: Learnable weight matrix that transforms input features
- **Support**: Result of multiplying input features by the weight matrix
- **Sparse Matrix Multiplication**: Operation that aggregates transformed features from neighboring nodes
- **Bias (optional)**: Learnable bias vector added to the output

The implementation of the forward pass is:
1. Matrix multiplication between input features and kernel: `support = torch.mm(input_tensor, self.kernel)`
2. Sparse matrix multiplication with the normalized adjacency matrix: `output = torch.spmm(adj_mat, support)`
3. Optional bias addition: `output = output + self.bias`

Sources: [gcn/main.py:14-64]()

### GCN Model

The `GCN` class implements the complete Graph Convolutional Network:

```mermaid
graph TD
    subgraph "GCN Model Implementation"
        Input["Input Features"] --> GC1["gc1: GraphConv Layer (input_dim -> hidden_dim)"]
        AdjMat["Adjacency Matrix"] --> GC1
        GC1 --> ReLU["ReLU Activation"]
        ReLU --> Dropout["Dropout (p=dropout_p)"]
        Dropout --> GC2["gc2: GraphConv Layer (hidden_dim -> output_dim)"]
        AdjMat --> GC2
        GC2 --> LogSoftmax["Log Softmax (dim=1)"]
        LogSoftmax --> Output["Output (Class Probabilities)"]
    end
```

The `GCN` model follows this sequence in its forward pass:
1. First graph convolution layer: `x = self.gc1(input_tensor, adj_mat)`
2. ReLU activation: `x = F.relu(x)`
3. Dropout regularization: `x = self.dropout(x)`
4. Second graph convolution layer: `x = self.gc2(x, adj_mat)`
5. Log softmax for classification: `return F.log_softmax(x, dim=1)`

Sources: [gcn/main.py:67-112]()

## Data Processing and Dataset

### Cora Dataset

The implementation uses the Cora citation network dataset, which consists of scientific publications as nodes and citation relationships as edges. Each publication is represented by a binary word vector (indicating the presence of words from a dictionary) and is classified into one of seven categories.

The dataset is automatically downloaded from 'https://linqs-data.soe.ucsc.edu/public/lbc/cora.tgz' when running the example.

### Data Processing

```mermaid
graph TD
    subgraph "Cora Dataset Processing"
        Download["Download Dataset"] --> LoadContent["Load cora.content (Node Features & Labels)"]
        Download --> LoadCites["Load cora.cites (Edge Information)"]
        LoadContent --> ProcessFeatures["Process Features (Scale & Normalize)"]
        LoadContent --> ProcessLabels["Process Labels (Convert to Indices)"]
        LoadCites --> CreateAdjMat["Create Adjacency Matrix"]
        CreateAdjMat --> NormalizeAdjMat["Normalize Adjacency Matrix (D^(-1/2) * A * D^(-1/2))"]
        ProcessFeatures --> ReturnData["Return Processed Data"]
        ProcessLabels --> ReturnData
        NormalizeAdjMat --> ReturnData
    end
```

The key steps in data processing are:

1. **Feature Processing**:
   - Features are scaled by dividing each row by its sum
   - Handles cases where a row sum is zero

2. **Adjacency Matrix Normalization** (the "renormalization trick"):
   - Add self-loops to the adjacency matrix: `adj_mat = torch.eye(V) + adj_mat`
   - Compute degree matrix: `degree_mat = torch.sum(adj_mat, dim=1)`
   - Compute inverse square root: `degree_mat = torch.sqrt(1 / degree_mat)`
   - Normalize adjacency matrix: `adj_mat = degree_mat @ adj_mat @ degree_mat`

3. **Train/Validation/Test Split**:
   - Randomly shuffle the indices and divide them into sets for testing, validation, and training

Sources: [gcn/main.py:115-166](), [gcn/main.py:242-252]()

## Training and Evaluation

### Training Loop

```mermaid
graph TD
    subgraph "Training and Evaluation Process"
        Init["Initialize Model, Optimizer, Loss Function"] --> TrainLoop["Training Loop (epoch=1 to epochs)"]
        TrainLoop --> Forward["Forward Pass"]
        Forward --> ComputeLoss["Compute Loss"]
        ComputeLoss --> Backward["Backward Pass"]
        Backward --> UpdateParams["Update Parameters"]
        UpdateParams --> Evaluate["Evaluate on Train/Val Sets"]
        Evaluate --> NextEpoch["Move to Next Epoch"]
        NextEpoch --> |Repeat|TrainLoop
        TrainLoop --> |End of Training|FinalTest["Test on Test Set"]
    end
```

The implementation provides functions for training and evaluation:

1. **Training Function** (`train_iter`):
   - Performs a forward pass through the model
   - Computes the loss on the training set
   - Performs backpropagation and parameter updates
   - Evaluates performance on training and validation sets

2. **Testing Function** (`test`):
   - Performs a forward pass through the model in evaluation mode
   - Computes the loss and accuracy on the specified set
   - Returns loss and accuracy metrics

3. **Main Training Loop**:
   - Iterates through epochs
   - Calls the training function for each epoch
   - Evaluates on the test set after training

Sources: [gcn/main.py:169-198](), [gcn/main.py:257-263]()

## Configuration and Usage

The implementation supports various command-line arguments for customization:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `--epochs` | Number of training epochs | 200 |
| `--lr` | Learning rate | 0.01 |
| `--l2` | Weight decay (L2 regularization) | 5e-4 |
| `--dropout-p` | Dropout probability | 0.5 |
| `--hidden-dim` | Dimension of hidden representations | 16 |
| `--val-every` | Epochs between validation evaluations | 20 |
| `--include-bias` | Whether to use bias in convolutions | False |
| `--seed` | Random seed | 42 |

To run the GCN example:

1. Clone the repository:
   ```
   git clone https://github.com/pytorch/examples.git
   cd examples/gcn
   ```

2. Run the main script:
   ```
   python main.py --epochs 200 --lr 0.01 --hidden-dim 16
   ```

Sources: [gcn/main.py:204-227](), [gcn/README.md:27-31]()

## Performance and Results

With the default configuration (200 epochs, learning rate of 0.01, weight decay of 5e-4, dropout of 0.5, and 16 hidden units), the GCN model achieves approximately 82.5% classification accuracy on the test set of the Cora dataset. This result is comparable to the performance reported in the original paper.

The performance can vary due to the randomness in the dataset splitting and initialization. You can control reproducibility by setting the random seed.

Sources: [gcn/README.md:33-38]()

## Comparison with GAT

While both GCN and Graph Attention Networks (GAT) are designed for semi-supervised node classification on graphs, they differ in how they aggregate information from neighboring nodes:

- **GCN**: Uses a fixed weighting scheme based on the graph structure (normalized adjacency matrix)
- **GAT**: Uses a learned attention mechanism to weight the importance of different neighbors

For more details on GAT, refer to [Graph Attention Networks (GAT)](#7.2).

```mermaid
graph TD
    subgraph "Graph Neural Network Approaches"
        GNN["Graph Neural Networks"] --> GCN["Graph Convolutional Networks (GCN)"]
        GNN --> GAT["Graph Attention Networks (GAT)"]
        
        GCN --> FixedWeights["Fixed Neighbor Weights\n(Normalized Adjacency Matrix)"]
        GAT --> LearnedAttention["Learned Attention Weights\n(Multi-head Attention Mechanism)"]
        
        FixedWeights --> NodeRep1["Node Representations"]
        LearnedAttention --> NodeRep2["Node Representations"]
    end
```

Sources: [gat/README.md:1-10](), [gat/main.py:18-32]()

---

# Page: Graph Attention Networks (GAT)

# Graph Attention Networks (GAT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/source/index.rst](docs/source/index.rst)
- [gat/README.md](gat/README.md)
- [gat/main.py](gat/main.py)
- [gcn/README.md](gcn/README.md)
- [gcn/main.py](gcn/main.py)

</details>



## Purpose and Scope

This document provides a technical overview of the Graph Attention Networks (GAT) implementation in the PyTorch Examples repository. It covers the architecture, key components, implementation details, and usage of GAT for node classification tasks on graph-structured data. For information about Graph Convolutional Networks (GCN), which is a related but different graph neural network architecture, see [Graph Convolutional Networks (GCN)](#7.1).

Sources: [gat/README.md:1-15]()

## Introduction

Graph Attention Networks (GAT) are specialized graph neural networks designed to learn representations on graph-structured data by leveraging multi-head attention mechanisms. Unlike earlier graph neural networks that treat all neighboring nodes equally important, GAT adaptively weights the importance of each neighbor during the message passing process using self-attention.

The implementation in this repository is based on the paper ["Graph Attention Networks" by Velickovic et al.](https://arxiv.org/abs/1710.10903v3) and demonstrates the application of GAT on the Cora citation network dataset for node classification tasks.

Sources: [gat/README.md:3-15](), [gat/main.py:13-17]()

## Architecture Overview

### GAT Architecture

```mermaid
flowchart TD
    subgraph "GAT_Model"
        InputFeatures["Input Features (h)"] --> GATLayer1["GraphAttentionLayer 1"]
        AdjacencyMatrix["Adjacency Matrix (adj_mat)"] --> GATLayer1
        GATLayer1 --> ELUActivation["ELU Activation"]
        ELUActivation --> GATLayer2["GraphAttentionLayer 2"]
        AdjacencyMatrix --> GATLayer2
        GATLayer2 --> LogSoftmax["Log Softmax"]
        LogSoftmax --> Output["Output (Node Classifications)"]
    end

    subgraph "GAT_Forward"
        X1["input_tensor"] --> |"First pass"| GAT1["gat1"]
        A1["adj_mat"] --> |"First pass"| GAT1
        GAT1 --> |"F.elu"| X2["Hidden Representation"]
        X2 --> |"Second pass"| GAT2["gat2"]
        A1 --> |"Second pass"| GAT2
        GAT2 --> |"F.log_softmax"| Y["Final Output"]
    end
```

The GAT architecture consists of two graph attention layers. The first layer transforms the input node features using multiple attention heads, followed by an Exponential Linear Unit (ELU) activation. The second layer performs the final classification using a single attention head, followed by a log-softmax activation for producing class probabilities.

Following the original paper implementation, the first layer uses 8 attention heads, each computing 8 features (for a total of 64 features). The second layer uses a single attention head to produce the final class probabilities.

Sources: [gat/README.md:37-44](), [gat/main.py:143-203]()

### Attention Mechanism

```mermaid
flowchart LR
    subgraph "GraphAttentionLayer"
        H["Node Features (h)"] --> |"Linear Transformation"| WhTransformed["Wh - Transformed Features"]
        WhTransformed --> |"Compute Attention\nScores"| E["e_ij - Attention Scores"]
        A["Adjacency Matrix (adj_mat)"] --> |"Mask Non-existent Edges"| E
        E --> |"Softmax"| Alpha["α_ij - Attention Coefficients"]
        Alpha --> |"Weighted Aggregation"| HPrime["h' - Updated Node Features"]
        WhTransformed --> HPrime
    end
```

The attention mechanism in GAT allows the model to assign different importance to different neighboring nodes during feature aggregation. For each node pair (i,j), an attention score e_ij is computed based on their features, which is then normalized using softmax to obtain attention coefficients α_ij. These coefficients are used to weight the features of neighboring nodes during aggregation.

Sources: [gat/main.py:17-137]()

## Key Components

### 1. GraphAttentionLayer

The `GraphAttentionLayer` class implements the core attention mechanism of GAT. It performs the following operations:

1. Linear transformation of node features
2. Computation of attention scores between nodes
3. Masking non-existent edges using the adjacency matrix
4. Normalization of attention scores using softmax
5. Weighted aggregation of neighbor features based on attention coefficients

Key parameters of this layer include:
- `n_heads`: Number of attention heads
- `concat`: Whether to concatenate or average the outputs from multiple heads
- `dropout`: Dropout rate for regularization

Sources: [gat/main.py:18-137]()

### 2. Multi-head Attention

```mermaid
flowchart TD
    H["Input Features"] --> H1["Head 1"]
    H --> H2["Head 2"]
    H --> H3["..."]
    H --> HN["Head N"]
    
    H1 --> |"Attention\nMechanism"| Out1["Output 1"]
    H2 --> |"Attention\nMechanism"| Out2["Output 2"]
    H3 --> |"Attention\nMechanism"| Out3["..."]
    HN --> |"Attention\nMechanism"| OutN["Output N"]
    
    Out1 --> Combine["Concatenate/Average"]
    Out2 --> Combine
    Out3 --> Combine
    OutN --> Combine
    
    Combine --> FinalOutput["Final Output"]
```

Multi-head attention is a key feature of GAT that allows the model to jointly attend to information from different representation subspaces. Each attention head has its own set of learnable parameters and computes attention independently. The outputs from all heads can be either concatenated (for intermediate layers) or averaged (for the final layer).

In the implementation, the first GAT layer uses 8 attention heads (default configuration), while the final layer uses a single head for classification.

Sources: [gat/main.py:32-36](), [gat/main.py:67-90](), [gat/README.md:39-43]()

### 3. Main GAT Network

The `GAT` class combines two `GraphAttentionLayer` instances to form the complete network:

```mermaid
classDiagram
    class GAT {
        +gat1: GraphAttentionLayer
        +gat2: GraphAttentionLayer
        +forward(input_tensor, adj_mat)
    }
    
    class GraphAttentionLayer {
        +W: Parameter
        +a: Parameter
        +n_heads: int
        +concat: bool
        +dropout: float
        +leakyrelu: LeakyReLU
        +softmax: Softmax
        +forward(h, adj_mat)
        +_get_attention_scores(h_transformed)
    }
    
    GAT *-- GraphAttentionLayer : contains
```

The `GAT` class follows the architecture described in the original paper, with:
- First layer (`gat1`): Multiple attention heads with ELU activation
- Second layer (`gat2`): Single attention head with log-softmax activation for classification

Sources: [gat/main.py:143-203]()

## Implementation Details

### Attention Score Calculation

The attention score between nodes i and j is computed as:

```
e_ij = LeakyReLU(a^T [Wh_i || Wh_j])
```

Where:
- W is a learnable weight matrix for linear transformation
- a is a learnable attention vector
- h_i and h_j are the feature vectors of nodes i and j
- || denotes concatenation
- LeakyReLU is the leaky rectified linear unit activation

This is implemented in the `_get_attention_scores` method, which computes attention scores for all node pairs in parallel.

Sources: [gat/main.py:67-90]()

### Forward Pass in GraphAttentionLayer

The forward pass in the `GraphAttentionLayer` consists of the following steps:

1. Apply linear transformation to node features: `h_transformed = torch.mm(h, self.W)`
2. Apply dropout for regularization
3. Reshape the transformed features for multi-head processing
4. Compute attention scores between node pairs: `e = self._get_attention_scores(h_transformed)`
5. Mask non-existent edges by setting their scores to a large negative value
6. Normalize scores using softmax to get attention coefficients: `attention = F.softmax(e, dim=-1)`
7. Apply dropout to attention coefficients
8. Compute weighted sum of neighbor features: `h_prime = torch.matmul(attention, h_transformed)`
9. Combine multiple heads by concatenation or averaging

Sources: [gat/main.py:92-137]()

### Key Hyperparameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `hidden_dim` | 64 | Dimension of the hidden representation |
| `num_heads` | 8 | Number of attention heads in first layer |
| `dropout_p` | 0.6 | Dropout probability for regularization |
| `lr` | 0.005 | Learning rate for optimizer |
| `l2` | 5e-4 | Weight decay (L2 regularization) |
| `concat_heads` | False | Whether to concatenate attention heads or average them |

Sources: [gat/main.py:293-317](), [gat/README.md:69-94]()

## Dataset and Data Processing

The implementation uses the Cora dataset, a standard benchmark for graph neural networks consisting of scientific publications (nodes) and citation relationships (edges). Each publication is represented by a binary feature vector indicating the presence of certain words and belongs to one of seven classes.

The data processing pipeline includes:
1. Downloading the dataset
2. Extracting features from the content file
3. Extracting labels from the content file
4. Building the adjacency matrix from citation relationships
5. Adding self-loops to the adjacency matrix
6. Splitting the dataset into training, validation, and test sets

Sources: [gat/main.py:209-250](), [gat/README.md:34-36]()

## Usage Guide

### Running the Example

To run the GAT example on the Cora dataset:

1. Clone the PyTorch examples repository:
```
git clone https://github.com/pytorch/examples.git
cd examples/gat
```

2. Install the required dependencies:
```
pip install -r requirements.txt
```

3. Run the main script:
```
python main.py
```

Sources: [gat/README.md:47-65]()

### Command-line Arguments

The script supports several command-line arguments for customizing the model and training process:

| Argument | Description | Default |
|----------|-------------|---------|
| `--epochs` | Number of training epochs | 300 |
| `--lr` | Learning rate | 0.005 |
| `--l2` | Weight decay | 5e-4 |
| `--dropout-p` | Dropout probability | 0.6 |
| `--hidden-dim` | Hidden dimension size | 64 |
| `--num-heads` | Number of attention heads | 8 |
| `--concat-heads` | Whether to concatenate heads | False |
| `--val-every` | Validation frequency (epochs) | 20 |
| `--no-cuda` | Disable CUDA | False |
| `--seed` | Random seed | 13 |

Example custom configuration:
```
python main.py --epochs 300 --lr 0.005 --l2 5e-4 --dropout-p 0.6 --num-heads 8 --hidden-dim 64 --val-every 20
```

Sources: [gat/README.md:69-94](), [gat/main.py:293-317]()

### Expected Results

With the default hyperparameters, after training for 300 epochs, the GAT model typically achieves around 81.25% classification accuracy on the test split of the Cora dataset. Results may vary due to the randomness in the train/validation/test split and network initialization.

Sources: [gat/README.md:98-99]()

## Comparison with GCN

While both GAT and GCN are graph neural networks for node classification tasks, they differ in how they aggregate information from neighboring nodes:

| Feature | Graph Attention Networks (GAT) | Graph Convolutional Networks (GCN) |
|---------|-------------------------------|-----------------------------------|
| Aggregation Mechanism | Attention-based weighted aggregation | Fixed, structure-based aggregation |
| Neighbor Importance | Learned adaptively via attention | Equal or predetermined by graph structure |
| Layer Operation | e_ij = LeakyReLU(a^T [Wh_i \|\| Wh_j]), α_ij = softmax(e_ij), h_i' = σ(Σ_j(α_ij W h_j)) | H' = σ(D^(-1/2) A D^(-1/2) H W) |
| Activation | ELU for hidden layer, Softmax for output | ReLU for hidden layer, Softmax for output |
| Key Advantage | Can focus on most relevant neighbors | Computationally simpler |

GAT's attention mechanism allows it to assign different weights to different neighbors, potentially capturing more complex patterns in the graph structure compared to GCN.

Sources: [gat/main.py:13-17](), [gcn/main.py:14-112]()

---

# Page: C++ Frontend Examples

# C++ Frontend Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main_cpp.yml](.github/workflows/main_cpp.yml)
- [cpp/.clang-format](cpp/.clang-format)
- [cpp/autograd/CMakeLists.txt](cpp/autograd/CMakeLists.txt)
- [cpp/custom-dataset/CMakeLists.txt](cpp/custom-dataset/CMakeLists.txt)
- [cpp/dcgan/CMakeLists.txt](cpp/dcgan/CMakeLists.txt)
- [cpp/dcgan/README.md](cpp/dcgan/README.md)
- [cpp/dcgan/dcgan.cpp](cpp/dcgan/dcgan.cpp)
- [cpp/dcgan/display_samples.py](cpp/dcgan/display_samples.py)
- [cpp/mnist/CMakeLists.txt](cpp/mnist/CMakeLists.txt)
- [cpp/mnist/README.md](cpp/mnist/README.md)
- [cpp/mnist/mnist.cpp](cpp/mnist/mnist.cpp)
- [cpp/regression/CMakeLists.txt](cpp/regression/CMakeLists.txt)
- [cpp/tools/download_mnist.py](cpp/tools/download_mnist.py)
- [cpp/transfer-learning/CMakeLists.txt](cpp/transfer-learning/CMakeLists.txt)
- [run_cpp_examples.sh](run_cpp_examples.sh)

</details>



This page provides detailed documentation on the C++ frontend examples included in the PyTorch Examples repository. These examples demonstrate how to use PyTorch's C++ API (LibTorch) to define, train, and deploy machine learning models using C++ instead of Python.

## Overview

The PyTorch C++ frontend (LibTorch) allows users to build, train, and deploy models in C++ with an API that closely resembles the Python API. The examples in this section demonstrate various use cases including image classification, generative models, automatic differentiation, and custom dataset handling.

```mermaid
graph TD
    subgraph "C++_Frontend_Examples"
        CPP["C++ Examples"] --> MNIST["MNIST\nImage Classification"]
        CPP --> DCGAN["DCGAN\nGenerative Model"]
        CPP --> REGRESSION["Regression\nSimple Regression"]
        CPP --> AUTOGRAD["Autograd\nAutomatic Differentiation"]
        CPP --> CUSTOM["Custom Dataset\nData Loading"]
    end

    LIBTORCH["LibTorch C++ API"] --> CPP
    BUILD["CMake Build System"] --> CPP
    RUNNER["run_cpp_examples.sh\nIntegration Test"] --> CPP
    CPP --> CI["CI/CD Workflows"]
```

Sources: [run_cpp_examples.sh:1-184](), [.github/workflows/main_cpp.yml:1-56]()

## Example Categories

The repository contains five main C++ examples, each demonstrating different aspects of the PyTorch C++ API:

| Example | Description | Key Features |
|---------|-------------|--------------|
| MNIST | Digit classification | CNN model, training and evaluation loop |
| DCGAN | Generative adversarial network | Generator and discriminator networks, image generation |
| Regression | Linear regression | Simple neural network, basic optimization |
| Autograd | Automatic differentiation | Gradient computation, backpropagation |
| Custom Dataset | Data handling | Custom dataset loading, preprocessing with OpenCV |

Sources: [run_cpp_examples.sh:156-163]()

## Build System and Dependencies

The C++ examples use CMake as the build system and depend on LibTorch (the C++ distribution of PyTorch). Each example includes a `CMakeLists.txt` file that configures the build.

```mermaid
graph LR
    subgraph "Build_Process"
        LIBTORCH["LibTorch\nC++ API"] --> CMAKE["CMake\nBuild Configuration"]
        CMAKE --> MAKE["Make\nCompilation"]
        MAKE --> EXECUTABLE["Executable\n.cpp to Binary"]
    end
    
    subgraph "Dependencies"
        LIBTORCH
        OPENCV["OpenCV\nFor Image Processing"]
        ARGPARSE["argparse\nCommand Line Parser"]
    end
    
    EXECUTABLE --> RUN["Run Example"]
```

Sources: [cpp/mnist/CMakeLists.txt:1-31](), [cpp/dcgan/CMakeLists.txt:1-30](), [cpp/regression/CMakeLists.txt:1-22](), [cpp/autograd/CMakeLists.txt:1-22](), [cpp/custom-dataset/CMakeLists.txt:1-31]()

### Common CMake Configuration

Each example follows a similar CMake configuration pattern:

1. Set minimum CMake version and C++ standard (typically C++17)
2. Find the LibTorch package
3. Add executable target
4. Link against LibTorch libraries
5. Special handling for MSVC (Windows) to copy DLLs

Example from regression CMakeLists.txt:
```
cmake_minimum_required(VERSION 3.5)
project(regression)
set(CMAKE_CXX_STANDARD 17)
find_package(Torch REQUIRED)
add_executable(${PROJECT_NAME} "regression.cpp")
target_link_libraries(${PROJECT_NAME} "${TORCH_LIBRARIES}")
```

Some examples like `custom-dataset` require additional dependencies like OpenCV:
```
find_package(OpenCV REQUIRED COMPONENTS core imgproc imgcodecs)
target_link_libraries(${PROJECT_NAME} "${OpenCV_LIBS}")
```

Sources: [cpp/regression/CMakeLists.txt:1-22](), [cpp/custom-dataset/CMakeLists.txt:1-31]()

## MNIST Example

The MNIST example demonstrates image classification with a convolutional neural network using the PyTorch C++ API.

```mermaid
graph TD
    subgraph "MNIST_Example_Architecture"
        DATA["MNIST Dataset\ntorch::data::datasets::MNIST"] --> LOADER["Data Loader"]
        LOADER --> MODEL["Neural Network\nNet Class"]
        MODEL --> TRAIN["Train Function"]
        MODEL --> TEST["Test Function"]
        TRAIN --> OPTIMIZER["SGD Optimizer"]
        OPTIMIZER --> MODEL
    end
    
    subgraph "Model_Structure"
        CONV1["Conv2d Layer 1"] --> POOL1["Max Pool"]
        POOL1 --> CONV2["Conv2d Layer 2"]
        CONV2 --> POOL2["Max Pool"]
        POOL2 --> FC1["Linear Layer 1"]
        FC1 --> DROPOUT["Dropout"]
        DROPOUT --> FC2["Linear Layer 2"]
        FC2 --> SOFTMAX["Log Softmax"]
    end
```

Key components:

1. **Model Definition**: A `Net` class that inherits from `torch::nn::Module`
2. **Training Loop**: The `train` function that handles batch processing, loss calculation, and optimization
3. **Evaluation**: The `test` function that evaluates model accuracy
4. **Data Loading**: Using `torch::data::datasets::MNIST` and transforms

Sources: [cpp/mnist/mnist.cpp:1-155](), [cpp/mnist/CMakeLists.txt:1-31]()

## DCGAN Example

The DCGAN example implements a Deep Convolutional Generative Adversarial Network for generating MNIST-like digit images.

```mermaid
graph TD
    subgraph "DCGAN_Architecture"
        NOISE["Noise Vector"] --> GENERATOR["DCGANGenerator"]
        GENERATOR --> FAKE["Fake Images"]
        FAKE --> DISCRIMINATOR["Discriminator"]
        REAL["Real MNIST Images"] --> DISCRIMINATOR
        DISCRIMINATOR --> LOSS["Loss Calculation"]
        LOSS --> UPDATE["Update Models"]
        UPDATE --> GENERATOR
        UPDATE --> DISCRIMINATOR
    end
    
    subgraph "Generator_Structure"
        CONV_T1["ConvTranspose2d 1"] --> BN1["BatchNorm2d 1"]
        BN1 --> RELU1["ReLU"]
        RELU1 --> CONV_T2["ConvTranspose2d 2"]
        CONV_T2 --> BN2["BatchNorm2d 2"]
        BN2 --> RELU2["ReLU"]
        RELU2 --> CONV_T3["ConvTranspose2d 3"]
        CONV_T3 --> BN3["BatchNorm2d 3"]
        BN3 --> RELU3["ReLU"]
        RELU3 --> CONV_T4["ConvTranspose2d 4"]
        CONV_T4 --> TANH["Tanh"]
    end
```

Key components:

1. **Generator**: The `DCGANGeneratorImpl` class that transforms noise into fake images
2. **Discriminator**: A sequential model that classifies images as real or fake
3. **Adversarial Training**: Alternating training of generator and discriminator
4. **Checkpointing**: Periodic saving of model state and generated samples

Sources: [cpp/dcgan/dcgan.cpp:1-218](), [cpp/dcgan/CMakeLists.txt:1-30](), [cpp/dcgan/README.md:1-67]()

## Common C++ API Patterns

Across the examples, several common patterns emerge for using the PyTorch C++ API:

### 1. Model Definition

Models are typically defined by creating a struct or class that inherits from `torch::nn::Module`:

```cpp
struct Net : torch::nn::Module {
  Net() : conv1(...), conv2(...), fc1(...), fc2(...) {
    register_module("conv1", conv1);
    register_module("conv2", conv2);
    // ...
  }
  
  torch::Tensor forward(torch::Tensor x) {
    x = torch::relu(torch::max_pool2d(conv1->forward(x), 2));
    // ...
    return x;
  }
  
  torch::nn::Conv2d conv1;
  torch::nn::Conv2d conv2;
  // ...
};
```

Alternatively, for simpler models, the `torch::nn::Sequential` API can be used:

```cpp
nn::Sequential create_discriminator() {
  return nn::Sequential(
    nn::Conv2d(...),
    nn::LeakyReLU(...),
    // ...
  );
}
```

### 2. Training Loop

The training loop follows a consistent pattern:

```cpp
// Set model to training mode
model.train();

// Iterate over batches
for (auto& batch : data_loader) {
  // Move data to device
  auto data = batch.data.to(device);
  auto targets = batch.target.to(device);
  
  // Zero gradients
  optimizer.zero_grad();
  
  // Forward pass
  auto output = model.forward(data);
  
  // Calculate loss
  auto loss = torch::loss_function(output, targets);
  
  // Backward pass
  loss.backward();
  
  // Update weights
  optimizer.step();
}
```

### 3. Device Management

Examples handle device selection (CPU/CUDA) with a common pattern:

```cpp
torch::Device device(torch::kCPU);
if (torch::cuda::is_available()) {
  device = torch::Device(torch::kCUDA);
  // Move model to GPU
  model->to(device);
}
```

Sources: [cpp/mnist/mnist.cpp:24-54](), [cpp/dcgan/dcgan.cpp:31-71](), [cpp/dcgan/dcgan.cpp:75-92]()

## Running the Examples

The repository includes a script `run_cpp_examples.sh` that automates the process of downloading LibTorch, building, and running all the C++ examples. This script is also used in the CI/CD pipeline to ensure examples continue to work.

```mermaid
graph TD
    START["Start run_cpp_examples.sh"] --> GET["get_libtorch\nDownload LibTorch"]
    GET --> EXAMPLES["Run C++ Examples"]
    
    EXAMPLES --> AUTOGRAD["autograd"]
    EXAMPLES --> CUSTOM["custom-dataset"]
    EXAMPLES --> REGRESSION["regression"]
    EXAMPLES --> DCGAN["dcgan"]
    EXAMPLES --> MNIST["mnist"]
    
    subgraph "Example_Build_And_Run"
        BUILD["mkdir build\ncmake\nmake"] --> RUN["Run Executable"]
    end
    
    AUTOGRAD --> BUILD
    CUSTOM --> BUILD
    REGRESSION --> BUILD
    DCGAN --> BUILD
    MNIST --> BUILD
    
    RUN --> CHECK["Check Success"]
    CHECK -->|Success| NEXT["Next Example"]
    CHECK -->|Failure| ERROR["Report Error"]
    
    NEXT --> CLEAN["clean\nRemove build files"]
    ERROR --> EXIT["Exit with Error"]
    CLEAN --> END["End"]
```

To run a specific example:

```bash
./run_cpp_examples.sh "mnist"
```

To run all examples:

```bash
./run_cpp_examples.sh "run_all"
```

Sources: [run_cpp_examples.sh:1-184](), [.github/workflows/main_cpp.yml:52-55]()

## CI/CD Integration

The C++ examples are integrated into the repository's CI/CD workflow via GitHub Actions. The workflow:

1. Sets up the environment with required dependencies
2. Installs CMake, g++, and other build tools
3. Installs OpenCV and argparse
4. Runs all C++ examples via `run_cpp_examples.sh`

This ensures that all C++ examples remain functional as the codebase evolves.

Sources: [.github/workflows/main_cpp.yml:1-56]()

## Building Your Own C++ Frontend Applications

To build your own applications using the PyTorch C++ API, follow these general steps:

1. Download LibTorch from the [PyTorch website](https://pytorch.org/get-started/locally/)
2. Set up a CMake project similar to the examples
3. Create your model by inheriting from `torch::nn::Module`
4. Implement the training and inference code
5. Build with CMake:

```bash
mkdir build
cd build
cmake -DCMAKE_PREFIX_PATH=/path/to/libtorch ..
make
```

The examples in this repository serve as templates that can be adapted for your specific use cases.

Sources: [cpp/mnist/README.md:1-36](), [cpp/dcgan/README.md:1-67]()

## Conclusion

The C++ frontend examples demonstrate how to use PyTorch's C++ API to define, train, and deploy machine learning models. While the Python API remains more common for model development and experimentation, the C++ API offers advantages for deployment, performance-critical applications, and integration with larger C++ codebases.

For more information about specific application domains and techniques, refer to the following related pages:
- [C++ Model Building and Training](#8.1)
- [C++ Distributed Training](#8.2)

---

# Page: C++ Model Building and Training

# C++ Model Building and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/.clang-format](cpp/.clang-format)
- [cpp/autograd/CMakeLists.txt](cpp/autograd/CMakeLists.txt)
- [cpp/dcgan/CMakeLists.txt](cpp/dcgan/CMakeLists.txt)
- [cpp/dcgan/README.md](cpp/dcgan/README.md)
- [cpp/dcgan/dcgan.cpp](cpp/dcgan/dcgan.cpp)
- [cpp/dcgan/display_samples.py](cpp/dcgan/display_samples.py)
- [cpp/mnist/CMakeLists.txt](cpp/mnist/CMakeLists.txt)
- [cpp/mnist/README.md](cpp/mnist/README.md)
- [cpp/mnist/mnist.cpp](cpp/mnist/mnist.cpp)
- [cpp/regression/CMakeLists.txt](cpp/regression/CMakeLists.txt)
- [cpp/tools/download_mnist.py](cpp/tools/download_mnist.py)
- [cpp/transfer-learning/CMakeLists.txt](cpp/transfer-learning/CMakeLists.txt)

</details>



This document explains how to build and train neural network models using the PyTorch C++ frontend (LibTorch). It covers model definition, training loops, optimization, and common patterns illustrated in the PyTorch examples repository. For information about distributed training with C++, see [C++ Distributed Training](#8.2).

## Overview of PyTorch C++ Frontend

The PyTorch C++ frontend provides the essential functionality of PyTorch in a C++ API, allowing developers to define, train, and deploy models entirely in C++ without Python dependencies. This is particularly useful for:

- Production environments where Python runtime may be unavailable
- Performance-critical applications
- Integration with existing C++ codebases
- Deployment on embedded systems

```mermaid
graph TD
    subgraph "PyTorch C++ Frontend"
        M["Model Definition"] --> T["Training Loop"]
        T --> O["Optimization"]
        T --> E["Evaluation"]
        M --> D["Device Management"]
        D --> C["CPU/CUDA Support"]
    end
    
    subgraph "Supporting Components"
        DL["Data Loading"] --> BT["Batch Training"]
        CP["Checkpointing"] --> MS["Model Serialization"]
        TS["TorchScript"] --> Deploy["Deployment"]
    end
    
    M -.-> DL
    T -.-> BT
    E -.-> CP
    CP -.-> TS
```

Sources: [cpp/dcgan/dcgan.cpp](), [cpp/mnist/mnist.cpp]()

## Setting Up the Development Environment

Before building C++ models with PyTorch, you need to set up your development environment properly.

### Prerequisites

- **CMake** (≥ 3.5): Required for building the examples
- **C++ Compiler**: Supporting C++17 standard
- **LibTorch**: The PyTorch C++ library

### Building with CMake

All examples follow a similar pattern for configuring CMake:

```mermaid
graph LR
    subgraph "CMake Configuration Flow"
        CM["CMakeLists.txt"] --> FP["find_package(Torch)"]
        FP --> AE["add_executable()"]
        AE --> TL["target_link_libraries(${TORCH_LIBRARIES})"]
        TL --> B["Build Process"]
        B --> E["Executable"]
    end
```

Sources: [cpp/mnist/CMakeLists.txt](), [cpp/dcgan/CMakeLists.txt](), [cpp/regression/CMakeLists.txt]()

A typical CMake configuration includes:

1. Setting minimum CMake version
2. Defining the C++ standard (usually C++17)
3. Finding the Torch package
4. Creating executable targets
5. Linking against Torch libraries

Example from MNIST:

```
cmake_minimum_required(VERSION 3.5)
project(mnist)
set(CMAKE_CXX_STANDARD 17)

find_package(Torch REQUIRED)

add_executable(mnist mnist.cpp)
target_link_libraries(mnist ${TORCH_LIBRARIES})
```

Sources: [cpp/mnist/CMakeLists.txt:1-21]()

## Model Definition Approaches

The PyTorch C++ frontend offers multiple approaches to define neural network models, each with different levels of flexibility and complexity.

### Approach 1: Custom Module Classes

Define a class that inherits from `torch::nn::Module` to create custom network architectures:

```mermaid
classDiagram
    class "torch::nn::Module" {
        +parameters()
        +forward(Tensor)
        +train()
        +eval()
    }
    
    class "CustomNetworkImpl" {
        -nn::Conv2d conv1
        -nn::Conv2d conv2
        -nn::Linear fc1
        -nn::Linear fc2
        +CustomNetworkImpl()
        +Tensor forward(Tensor x)
    }
    
    "torch::nn::Module" <|-- "CustomNetworkImpl"
    
    class "TORCH_MODULE(CustomNetwork)" {
        <<Macro>>
    }
    
    "CustomNetworkImpl" -- "TORCH_MODULE(CustomNetwork)"
```

Sources: [cpp/mnist/mnist.cpp:24-53]()

Key elements of this approach:

1. Create a struct/class that inherits from `torch::nn::Module`
2. Define layers as member variables
3. Register modules in the constructor using `register_module()`
4. Implement the `forward()` method
5. Use the `TORCH_MODULE()` macro to create a wrapper class (optional)

Example from MNIST:

```cpp
struct Net : torch::nn::Module {
  Net()
      : conv1(torch::nn::Conv2dOptions(1, 10, /*kernel_size=*/5)),
        conv2(torch::nn::Conv2dOptions(10, 20, /*kernel_size=*/5)),
        fc1(320, 50),
        fc2(50, 10) {
    register_module("conv1", conv1);
    register_module("conv2", conv2);
    register_module("conv2_drop", conv2_drop);
    register_module("fc1", fc1);
    register_module("fc2", fc2);
  }

  torch::Tensor forward(torch::Tensor x) {
    x = torch::relu(torch::max_pool2d(conv1->forward(x), 2));
    x = torch::relu(
        torch::max_pool2d(conv2_drop->forward(conv2->forward(x)), 2));
    x = x.view({-1, 320});
    x = torch::relu(fc1->forward(x));
    x = torch::dropout(x, /*p=*/0.5, /*training=*/is_training());
    x = fc2->forward(x);
    return torch::log_softmax(x, /*dim=*/1);
  }

  torch::nn::Conv2d conv1;
  torch::nn::Conv2d conv2;
  torch::nn::Dropout2d conv2_drop;
  torch::nn::Linear fc1;
  torch::nn::Linear fc2;
};
```

Sources: [cpp/mnist/mnist.cpp:24-53]()

### Approach 2: Sequential Models

For simpler architectures, use `nn::Sequential` to stack layers in order:

```mermaid
graph TD
    subgraph "nn::Sequential Model"
        L1["Layer 1: Conv2d"] --> L2["Layer 2: BatchNorm"]
        L2 --> L3["Layer 3: LeakyReLU"]
        L3 --> L4["Layer 4: Conv2d"]
        L4 --> L5["..."]
        L5 --> L6["Layer N: Sigmoid"]
    end
```

Sources: [cpp/dcgan/dcgan.cpp:75-92]()

Example from DCGAN discriminator:

```cpp
nn::Sequential create_discriminator() {
    return nn::Sequential(
     // Layer 1
     nn::Conv2d(nn::Conv2dOptions(1, 64, 4).stride(2).padding(1).bias(false)),
     nn::LeakyReLU(nn::LeakyReLUOptions().negative_slope(0.2)),
     // Layer 2
     nn::Conv2d(nn::Conv2dOptions(64, 128, 4).stride(2).padding(1).bias(false)),
     nn::BatchNorm2d(128),
     nn::LeakyReLU(nn::LeakyReLUOptions().negative_slope(0.2)),
     // Layer 3
     nn::Conv2d(
         nn::Conv2dOptions(128, 256, 4).stride(2).padding(1).bias(false)),
     nn::BatchNorm2d(256),
     nn::LeakyReLU(nn::LeakyReLUOptions().negative_slope(0.2)),
     // Layer 4
     nn::Conv2d(nn::Conv2dOptions(256, 1, 3).stride(1).padding(0).bias(false)),
     nn::Sigmoid());
}
```

Sources: [cpp/dcgan/dcgan.cpp:75-92]()

### Approach 3: Module with Macro

For more complex models, you can combine custom module classes with the `TORCH_MODULE` macro:

```mermaid
graph TD
    subgraph "TORCH_MODULE Pattern"
        I["Implementation Class<br>DCGANGeneratorImpl"] --> M["TORCH_MODULE Macro<br>TORCH_MODULE(DCGANGenerator)"]
        M --> W["Wrapper Class<br>DCGANGenerator"]
        W --> U["Usage<br>DCGANGenerator generator(kNoiseSize)"]
    end
```

Sources: [cpp/dcgan/dcgan.cpp:31-73]()

Example from DCGAN generator:

```cpp
struct DCGANGeneratorImpl : nn::Module {
  DCGANGeneratorImpl(int kNoiseSize)
      : conv1(nn::ConvTranspose2dOptions(kNoiseSize, 256, 4)
                  .bias(false)),
        batch_norm1(256),
        // Additional layers...
  {
   // register_module() is needed if we want to use the parameters() method later on
   register_module("conv1", conv1);
   // Register other modules...
  }

  torch::Tensor forward(torch::Tensor x) {
   x = torch::relu(batch_norm1(conv1(x)));
   // Forward pass through other layers...
   return x;
  }

  nn::ConvTranspose2d conv1, conv2, conv3, conv4;
  nn::BatchNorm2d batch_norm1, batch_norm2, batch_norm3;
};

TORCH_MODULE(DCGANGenerator);
```

Sources: [cpp/dcgan/dcgan.cpp:31-73]()

## Data Loading and Batch Processing

PyTorch C++ provides utilities for loading and processing datasets:

```mermaid
graph LR
    subgraph "Data Loading Pipeline"
        D["Dataset<br>(e.g., MNIST)"] --> T["Transforms<br>(Normalize, Stack)"]
        T --> L["DataLoader"]
        L --> B["Batches"]
        B --> M["Model Training"]
    end
```

Sources: [cpp/mnist/mnist.cpp:131-145](), [cpp/dcgan/dcgan.cpp:128-136]()

Example of creating a data loader for MNIST:

```cpp
auto train_dataset = torch::data::datasets::MNIST(kDataRoot)
                         .map(torch::data::transforms::Normalize<>(0.1307, 0.3081))
                         .map(torch::data::transforms::Stack<>());

auto train_loader =
    torch::data::make_data_loader<torch::data::samplers::SequentialSampler>(
        std::move(train_dataset), kTrainBatchSize);
```

Sources: [cpp/mnist/mnist.cpp:131-137]()

## Training Loop Implementation

The training loop in C++ follows a pattern similar to PyTorch in Python:

```mermaid
graph TD
    subgraph "Training Loop"
        B["Begin Epoch"] --> FF["Forward Pass"]
        FF --> CL["Calculate Loss"]
        CL --> BP["Backward Pass"]
        BP --> OS["Optimizer Step"]
        OS --> NB["Next Batch"]
        NB --> |"More Batches"| FF
        NB --> |"End of Epoch"| EV["Evaluation"]
        EV --> |"More Epochs"| B
        EV --> |"Training Complete"| E["End"]
    end
```

Sources: [cpp/mnist/mnist.cpp:56-83](), [cpp/dcgan/dcgan.cpp:152-213]()

A typical training loop includes:

1. Iterating over epochs and batches
2. Moving data to the target device (CPU/GPU)
3. Zeroing gradients before the forward pass
4. Computing the forward pass
5. Calculating the loss
6. Backpropagating gradients
7. Updating model parameters with the optimizer
8. Optionally evaluating the model on a validation set

Example from MNIST:

```cpp
for (size_t epoch = 1; epoch <= kNumberOfEpochs; ++epoch) {
  model.train();
  for (auto& batch : *data_loader) {
    auto data = batch.data.to(device), targets = batch.target.to(device);
    optimizer.zero_grad();
    auto output = model.forward(data);
    auto loss = torch::nll_loss(output, targets);
    loss.backward();
    optimizer.step();
    
    // Logging, etc.
  }
  
  // Evaluation
  test(model, device, *test_loader, test_dataset_size);
}
```

Sources: [cpp/mnist/mnist.cpp:150-153](), [cpp/mnist/mnist.cpp:56-83]()

## Device Management

PyTorch C++ provides a simple way to manage devices (CPU/GPU):

```mermaid
graph TD
    subgraph "Device Management"
        C["Check CUDA<br>torch::cuda::is_available()"] --> |"Available"| G["GPU<br>torch::Device(torch::kCUDA)"]
        C --> |"Not Available"| CP["CPU<br>torch::Device(torch::kCPU)"]
        G --> M["Move Model to Device<br>model->to(device)"]
        CP --> M
        M --> D["Move Data to Device<br>data.to(device)"]
    end
```

Sources: [cpp/mnist/mnist.cpp:115-126](), [cpp/dcgan/dcgan.cpp:114-119]()

Example device management:

```cpp
torch::Device device(torch::kCPU);
if (torch::cuda::is_available()) {
  std::cout << "CUDA is available! Training on GPU." << std::endl;
  device = torch::Device(torch::kCUDA);
}

// Move model to device
model->to(device);

// Later, move data to the same device
auto data = batch.data.to(device);
```

Sources: [cpp/dcgan/dcgan.cpp:114-125](), [cpp/mnist/mnist.cpp:115-129]()

## Optimization

The C++ frontend offers the same optimizers as the Python API:

```mermaid
graph LR
    subgraph "Optimizers"
        P["Model Parameters<br>model->parameters()"] --> O["Optimizer<br>(SGD, Adam, etc.)"]
        O --> S["Step<br>optimizer.step()"]
        Z["Zero Gradients<br>optimizer.zero_grad()"] --> FP["Forward Pass"]
        FP --> BP["Backward Pass<br>loss.backward()"]
        BP --> S
    end
```

Sources: [cpp/mnist/mnist.cpp:147-148](), [cpp/dcgan/dcgan.cpp:138-141]()

Example of creating and using optimizers:

```cpp
// SGD optimizer (MNIST example)
torch::optim::SGD optimizer(
    model.parameters(), torch::optim::SGDOptions(0.01).momentum(0.5));

// Adam optimizer (DCGAN example)
torch::optim::Adam generator_optimizer(
    generator->parameters(), torch::optim::AdamOptions(2e-4).betas(std::make_tuple(0.5, 0.5)));
```

Sources: [cpp/mnist/mnist.cpp:147-148](), [cpp/dcgan/dcgan.cpp:138-141]()

## Model Saving and Loading

PyTorch C++ supports saving and loading models for checkpointing and deployment:

```mermaid
graph LR
    subgraph "Model Persistence"
        T["Training"] --> S["Save Model<br>torch::save(model, path)"]
        S --> L["Load Model<br>torch::load(model, path)"]
        L --> I["Inference/Resuming Training"]
    end
```

Sources: [cpp/dcgan/dcgan.cpp:143-148](), [cpp/dcgan/dcgan.cpp:199-204]()

Example of saving and loading models:

```cpp
// Saving models and optimizer states
torch::save(generator, "generator-checkpoint.pt");
torch::save(generator_optimizer, "generator-optimizer-checkpoint.pt");

// Loading models and optimizer states
torch::load(generator, "generator-checkpoint.pt");
torch::load(generator_optimizer, "generator-optimizer-checkpoint.pt");
```

Sources: [cpp/dcgan/dcgan.cpp:199-204](), [cpp/dcgan/dcgan.cpp:143-148]()

## Examples in the Repository

The PyTorch examples repository includes several C++ examples demonstrating different model types and training approaches:

| Example | Description | Key Features |
|---------|-------------|--------------|
| MNIST | Digit classification | CNN architecture, SGD optimizer, training/testing loops |
| DCGAN | Generative adversarial network | Generator/discriminator architecture, Adam optimizer, image generation |
| Regression | Linear regression | Simple model building, optimization |

Sources: [cpp/mnist/mnist.cpp](), [cpp/dcgan/dcgan.cpp]()

### MNIST Example

The MNIST example demonstrates a simple convolutional neural network for digit classification:

```mermaid
graph LR
    subgraph "MNIST Example Architecture"
        I["Input (28x28)"] --> C1["Conv2d (1→10)"]
        C1 --> MP1["MaxPool2d"]
        MP1 --> C2["Conv2d (10→20)"]
        C2 --> D["Dropout2d"]
        D --> MP2["MaxPool2d"]
        MP2 --> F["Flatten"]
        F --> FC1["Linear (320→50)"]
        FC1 --> FC2["Linear (50→10)"]
        FC2 --> O["LogSoftmax"]
    end
```

Sources: [cpp/mnist/mnist.cpp:24-53]()

Key components:
- Custom `Net` class inheriting from `torch::nn::Module`
- Convolutional layers with max pooling
- Fully connected layers with dropout regularization
- Model evaluation function with accuracy reporting

Sources: [cpp/mnist/mnist.cpp]()

### DCGAN Example

The DCGAN example implements a generative adversarial network for generating MNIST-like digits:

```mermaid
graph TD
    subgraph "DCGAN Architecture"
        N["Noise Vector"] --> G["Generator"]
        G --> FI["Fake Images"]
        FI --> D["Discriminator"]
        RI["Real Images (MNIST)"] --> D
        D --> P["Probability<br>(Real or Fake)"]
    end
```

Sources: [cpp/dcgan/dcgan.cpp]()

Key components:
- Generator with transposed convolutions
- Discriminator with convolutional layers
- Adversarial training loop
- Periodic model checkpointing and sample generation

Sources: [cpp/dcgan/dcgan.cpp:31-213]()

## Conclusion

The PyTorch C++ frontend provides a comprehensive set of tools for building and training neural network models in C++. It offers the same flexibility and power as the Python API, with the added benefits of C++ performance and integration capabilities.

For building and running these examples, you'll need to:
1. Download and install LibTorch
2. Configure your CMake project
3. Build the example
4. Execute the resulting binary

For information about distributed training with the C++ frontend, see [C++ Distributed Training](#8.2).

Sources: [cpp/mnist/README.md](), [cpp/dcgan/README.md]()

---

# Page: C++ Distributed Training

# C++ Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/distributed/CMakeLists.txt](cpp/distributed/CMakeLists.txt)
- [cpp/distributed/dist-mnist.cpp](cpp/distributed/dist-mnist.cpp)

</details>



## Purpose and Scope

This document explains distributed training capabilities in PyTorch's C++ frontend, focusing on the implementation of multi-process training using MPI (Message Passing Interface). The example demonstrates how to perform data-parallel training of a neural network across multiple processes, with each process handling a subset of the training data.

For information about general C++ model building and training (non-distributed), see [C++ Model Building and Training](#8.1). For Python-based distributed training, see [DistributedDataParallel (DDP)](#6.1).

## Overview

The PyTorch C++ frontend includes support for distributed training through the `c10d` (Communication 10 Distributed) library. The example in this repository implements distributed training of a convolutional neural network on the MNIST dataset using MPI as the communication backend.

```mermaid
flowchart TB
    subgraph "System Architecture"
        A["PyTorch C++ Frontend"] --> B["c10d Library"]
        B --> C["ProcessGroupMPI"]
        C --> D["MPI Communication Backend"]
        A --> E["MNIST Training Application"]
        E --> C
    end
```

Sources: [cpp/distributed/dist-mnist.cpp:1-2](), [cpp/distributed/dist-mnist.cpp:51-56]()

## Key Components

The distributed training implementation consists of several key components:

```mermaid
flowchart LR
    subgraph "Distributed Training Components"
        A["ProcessGroupMPI"] --> B["DistributedRandomSampler"]
        A --> C["AllReduce for Gradients"]
        D["CNN Model"] --> C
        B --> E["DataLoader"]
        E --> F["Training Loop"]
        F --> C
        C --> G["Parameter Updates"]
    end
```

Sources: [cpp/distributed/dist-mnist.cpp:51-52](), [cpp/distributed/dist-mnist.cpp:67-77](), [cpp/distributed/dist-mnist.cpp:118-125]()

### Process Group

The MPI process group is the fundamental building block for distributed training. It handles the communication between different processes.

```cpp
auto pg = c10d::ProcessGroupMPI::createProcessGroupMPI();
auto numranks = pg->getSize();
auto rank = pg->getRank();
```

Sources: [cpp/distributed/dist-mnist.cpp:51-56]()

### Model Architecture

The example uses a convolutional neural network defined in the `Model` struct:

```mermaid
flowchart LR
    subgraph "Model Architecture"
        Input["Input (1 channel)"] --> Conv1["Conv1 (10 filters, 5×5)"]
        Conv1 --> ReLU1["ReLU"]
        ReLU1 --> Pool1["MaxPool2d"]
        Pool1 --> Conv2["Conv2 (20 filters, 5×5)"]
        Conv2 --> Dropout2d["Dropout2d"]
        Dropout2d --> ReLU2["ReLU"]
        ReLU2 --> Pool2["MaxPool2d"]
        Pool2 --> Reshape["Reshape (-1, 320)"]
        Reshape --> FC1["FC1 (320→50)"]
        FC1 --> ReLU3["ReLU"]
        ReLU3 --> Dropout["Dropout"]
        Dropout --> FC2["FC2 (50→10)"]
        FC2 --> LogSoftmax["LogSoftmax"]
    end
```

Sources: [cpp/distributed/dist-mnist.cpp:5-35]()

## Distributed Training Process

The distributed training implementation follows these steps:

1. Initialize the MPI process group
2. Prepare data with distributed sampling
3. Create and initialize the model
4. Training loop with gradient synchronization
5. Testing (performed only on rank 0)

```mermaid
sequenceDiagram
    participant P1 as "Process 1 (Rank 0)"
    participant P2 as "Process 2 (Rank 1)"
    participant P3 as "Process N (Rank N-1)"
    
    Note over P1, P3: 1. Initialize MPI Process Group
    P1->>P2: Establish communication
    P1->>P3: Establish communication
    
    Note over P1, P3: 2. Load & Partition Dataset
    P1->>P1: Load MNIST subset using DistributedRandomSampler
    P2->>P2: Load MNIST subset using DistributedRandomSampler
    P3->>P3: Load MNIST subset using DistributedRandomSampler
    
    Note over P1, P3: 3. Forward & Backward Pass
    P1->>P1: Forward pass & loss calculation
    P2->>P2: Forward pass & loss calculation
    P3->>P3: Forward pass & loss calculation
    P1->>P1: Backward pass (calculate gradients)
    P2->>P2: Backward pass (calculate gradients)
    P3->>P3: Backward pass (calculate gradients)
    
    Note over P1, P3: 4. Gradient Synchronization
    P1->>P2: AllReduce gradients
    P1->>P3: AllReduce gradients
    P2->>P1: AllReduce gradients
    P2->>P3: AllReduce gradients
    P3->>P1: AllReduce gradients
    P3->>P2: AllReduce gradients
    
    Note over P1, P3: 5. Update Model Parameters
    P1->>P1: Optimizer step
    P2->>P2: Optimizer step
    P3->>P3: Optimizer step
    
    Note over P1: 6. Testing (only on Rank 0)
    P1->>P1: Evaluate model on test set
```

Sources: [cpp/distributed/dist-mnist.cpp:50-184]()

### Data Distribution

The example uses `DistributedRandomSampler` to partition the dataset across processes:

```cpp
auto data_sampler = torch::data::samplers::DistributedRandomSampler(
    train_dataset.size().value(), numranks, rank, false);
```

This ensures each process works on a different subset of the data, with the entire dataset covered across all processes.

Sources: [cpp/distributed/dist-mnist.cpp:67-77]()

### Gradient Synchronization

After computing gradients locally, each process synchronizes its gradients with other processes using an `allreduce` operation:

```mermaid
flowchart LR
    subgraph "Gradient Synchronization Process"
        A["Local Gradients (Process 1)"] --> D["AllReduce Operation"]
        B["Local Gradients (Process 2)"] --> D
        C["Local Gradients (Process N)"] --> D
        D --> E["Averaged Gradients"]
        E --> F["Update Parameters"]
    end
```

The implementation iterates through each model parameter, performs an `allreduce` operation to average gradients across all processes, and then scales the averaged gradients by the number of ranks.

Sources: [cpp/distributed/dist-mnist.cpp:118-129]()

## Performance Considerations

The implementation includes an important note about potential performance differences compared to the Python DistributedDataParallel (DDP) implementation:

> Note: This may lag behind DistributedDataParallel (DDP) in performance since this synchronizes parameters after backward pass while DDP overlaps synchronizing parameters and computing gradients in backward pass

This shows that the C++ implementation performs gradient synchronization sequentially after the backward pass, while Python DDP overlaps computation and communication for better efficiency.

Sources: [cpp/distributed/dist-mnist.cpp:113-117]()

## Building and Running

The example uses CMake for building:

```mermaid
flowchart LR
    subgraph "Build Process"
        CMake["CMakeLists.txt"] --> FindTorch["find_package(Torch)"]
        CMake --> FindMPI["find_package(MPI)"]
        FindTorch --> Build["Build Executable"]
        FindMPI --> Build
        CMake --> LinkC10d["Link c10d Library"]
        LinkC10d --> Build
    end
```

The `CMakeLists.txt` file configures the build process, finding and linking necessary dependencies including:
- PyTorch C++ libraries
- MPI libraries
- c10d distributed communication library

Sources: [cpp/distributed/CMakeLists.txt:1-23]()

### Dependencies

The implementation requires:
1. PyTorch with C++ frontend
2. MPI installation (e.g., OpenMPI or MPICH)
3. c10d library (part of PyTorch)

Sources: [cpp/distributed/CMakeLists.txt:4-13]()

## Complete System Architecture

The following diagram shows the complete system architecture and how components interact during distributed training:

```mermaid
flowchart TB
    subgraph "C++ Distributed Training System"
        Data["MNIST Dataset"] --> Sampler["DistributedRandomSampler"]
        Sampler --> DataLoader["DataLoader"]
        
        subgraph "Process 1 (Rank 0)"
            DataLoader1["DataLoader Subset"] --> Model1["CNN Model Instance"]
            Model1 --> Forward1["Forward Pass"]
            Forward1 --> Loss1["Loss Calculation"]
            Loss1 --> Backward1["Backward Pass"]
            Backward1 --> Grads1["Local Gradients"]
        end
        
        subgraph "Process 2 (Rank 1)"
            DataLoader2["DataLoader Subset"] --> Model2["CNN Model Instance"]
            Model2 --> Forward2["Forward Pass"]
            Forward2 --> Loss2["Loss Calculation"]
            Loss2 --> Backward2["Backward Pass"]
            Backward2 --> Grads2["Local Gradients"]
        end
        
        PGMPI["ProcessGroupMPI"] <--> Process1Comm["Process 1 Communication"]
        PGMPI <--> Process2Comm["Process 2 Communication"]
        
        Grads1 --> AllReduce["AllReduce Operation"]
        Grads2 --> AllReduce
        AllReduce --> AvgGrads["Averaged Gradients"]
        
        AvgGrads --> UpdateParams1["Update Parameters (Process 1)"]
        AvgGrads --> UpdateParams2["Update Parameters (Process 2)"]
        
        UpdateParams1 --> Model1
        UpdateParams2 --> Model2
        
        Model1 --> Test["Testing (Rank 0 Only)"]
    end
```

Sources: [cpp/distributed/dist-mnist.cpp:5-184]()

## Implementation Details

### waitWork Function

The implementation includes a utility function `waitWork` to handle waiting for asynchronous communication operations to complete and to properly handle exceptions:

```cpp
void waitWork(
    std::shared_ptr<c10d::ProcessGroupMPI> pg,
    std::vector<std::shared_ptr<c10d::ProcessGroup::Work>> works) {
  for (auto& work : works) {
    try {
      work->wait();
    } catch (const std::exception& ex) {
      std::cerr << "Exception received: " << ex.what() << std::endl;
      pg->abort();
    }
  }
}
```

This function ensures that all processes wait for their collective operations to complete and handles any exceptions by aborting the process group, which helps prevent deadlocks.

Sources: [cpp/distributed/dist-mnist.cpp:37-48]()

### Batch Size Handling

The implementation calculates the per-process batch size to maintain the specified total batch size across all processes:

```cpp
auto total_batch_size = 64;
auto batch_size_per_proc = total_batch_size / numranks;
```

This ensures that the effective batch size remains constant regardless of the number of processes used.

Sources: [cpp/distributed/dist-mnist.cpp:73-75]()

---

# Page: Infrastructure and Testing

# Infrastructure and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main_cpp.yml](.github/workflows/main_cpp.yml)
- [.github/workflows/main_python.yml](.github/workflows/main_python.yml)
- [cpp/custom-dataset/CMakeLists.txt](cpp/custom-dataset/CMakeLists.txt)
- [dcgan/main.py](dcgan/main.py)
- [dcgan/requirements.txt](dcgan/requirements.txt)
- [gat/requirements.txt](gat/requirements.txt)
- [gcn/requirements.txt](gcn/requirements.txt)
- [imagenet/requirements.txt](imagenet/requirements.txt)
- [language_translation/requirements.txt](language_translation/requirements.txt)
- [mnist/requirements.txt](mnist/requirements.txt)
- [mnist_forward_forward/requirements.txt](mnist_forward_forward/requirements.txt)
- [mnist_hogwild/requirements.txt](mnist_hogwild/requirements.txt)
- [mnist_rnn/requirements.txt](mnist_rnn/requirements.txt)
- [run_cpp_examples.sh](run_cpp_examples.sh)
- [run_python_examples.sh](run_python_examples.sh)
- [siamese_network/README.md](siamese_network/README.md)
- [siamese_network/main.py](siamese_network/main.py)
- [siamese_network/requirements.txt](siamese_network/requirements.txt)

</details>



This document provides a detailed overview of the infrastructure and testing systems used in the PyTorch Examples repository. It covers the run scripts used for executing examples, continuous integration workflows, and how the repository ensures code quality through automated testing.

## Overview

The PyTorch Examples repository contains a comprehensive infrastructure for executing and testing the various machine learning examples. This infrastructure consists of shell scripts for running Python and C++ examples, continuous integration workflows, and standardized approaches for dependency management.

```mermaid
graph TD
    infra["Infrastructure & Testing"] --> RunScripts["Run Scripts"]
    infra --> CI["CI/CD Workflows"]
    infra --> DependencyMgmt["Dependency Management"]
    
    RunScripts --> PythonRun["run_python_examples.sh"]
    RunScripts --> CppRun["run_cpp_examples.sh"]
    
    PythonRun --> PythonExamples["MNIST, ImageNet, DCGAN, etc."]
    CppRun --> CppExamples["MNIST-CPP, Regression, etc."]
    
    CI --> GHActions["GitHub Actions"]
    GHActions --> PythonCI["main_python.yml"]
    GHActions --> CppCI["main_cpp.yml"]
    
    DependencyMgmt --> ReqFiles["requirements.txt files"]
    DependencyMgmt --> InstallDeps["install_deps function"]
```

Sources: [run_python_examples.sh](), [run_cpp_examples.sh](), [.github/workflows/main_python.yml](), [.github/workflows/main_cpp.yml](), [mnist/requirements.txt]()

## Run Scripts

The repository provides specialized scripts to run the examples in various languages and configurations. These scripts serve both as utilities for users and as the basis for automated testing.

### Python Examples Runner

The `run_python_examples.sh` script is the primary tool for executing Python-based examples. It serves as an integration test runner that executes each example with minimal iterations to verify functionality rather than achieve optimal training results.

```mermaid
flowchart TD
    start["Start run_python_examples.sh"] --> checkArgs["Parse Arguments"]
    checkArgs --> setupCUDA["Detect CUDA Availability"]
    setupCUDA --> runExamples["Run Selected Examples"]
    runExamples --> |"For each example"| exampleFunc["Example Function"]
    exampleFunc --> |"Execute with\n--dry-run or\nminimal epochs"| checkSuccess["Check Success"]
    checkSuccess --> |"Success"| nextExample["Next Example"]
    checkSuccess --> |"Failure"| recordError["Record Error"]
    nextExample --> |"More examples"| exampleFunc
    nextExample --> |"All done"| finish["Finish"]
    recordError --> nextExample
    finish --> |"No errors"| exitSuccess["Exit Success"]
    finish --> |"Has errors"| exitFailure["Exit Failure"]
```

Sources: [run_python_examples.sh:1-37](), [run_python_examples.sh:188-231]()

The script includes functions for each example type, which:
1. Navigate to the appropriate directory
2. Execute the example with appropriate arguments
3. Check for successful execution
4. Optionally handle data downloads or preprocessing

For example, the DCGAN example function:

```mermaid
flowchart LR
    dcganFunc["dcgan()"] --> start["start()"]
    start --> execPython["python main.py\n--dataset fake --cuda/--mps\n--dry-run"]
    execPython --> |"Success"| return["Return"]
    execPython --> |"Failure"| error["error()"]
```

Sources: [run_python_examples.sh:33-36](), [dcgan/main.py:16-36]()

### C++ Examples Runner

The `run_cpp_examples.sh` script handles C++ examples, which require compilation before execution. It manages the build process using CMake and handles LibTorch dependency installation.

```mermaid
flowchart TD
    start["Start run_cpp_examples.sh"] --> checkArgs["Parse Arguments"]
    checkArgs --> getLibTorch["Download LibTorch (if needed)"]
    getLibTorch --> runExamples["Run Selected Examples"]
    runExamples --> |"For each example"| exampleFunc["Example Function"]
    exampleFunc --> createBuild["Create build directory"]
    createBuild --> runCMake["Run CMake with LibTorch path"]
    runCMake --> runMake["Run make"]
    runMake --> |"Success"| execExample["Execute Compiled Example"]
    runMake --> |"Failure"| recordError["Record Error"]
    execExample --> |"Success"| nextExample["Next Example"]
    execExample --> |"Failure"| recordError
    nextExample --> |"More examples"| exampleFunc
    nextExample --> |"All done"| cleanup["Clean up builds (optional)"]
```

Sources: [run_cpp_examples.sh:1-60](), [run_cpp_examples.sh:156-183]()

Key features:
- Downloads and extracts LibTorch if not present
- Configures build environment with CMake
- Manages build artifacts
- Includes a clean-up function to remove temporary files

## Continuous Integration

The repository uses GitHub Actions for continuous integration to ensure examples remain functional as both PyTorch and the examples evolve.

### Python CI Workflow

```mermaid
flowchart TD
    start["GitHub Workflow: main_python.yml"] --> triggers["Triggers:\n- Push to main\n- Pull requests\n- Daily schedule"]
    triggers --> setup["Setup Environment:\n- Ubuntu Latest\n- Python 3.10"]
    setup --> installPyTorch["Install PyTorch (CPU)"]
    installPyTorch --> runTests["Run Tests:\n./run_python_examples.sh install_deps,run_all,clean"]
    runTests --> |"Success"| finish["Workflow Success"]
    runTests --> |"Failure"| check["Check if scheduled run"]
    check --> |"Yes"| createIssue["Create GitHub Issue"]
    check --> |"No"| failWorkflow["Workflow Failure"]
```

Sources: [.github/workflows/main_python.yml:1-42]()

Key aspects:
- Runs on Ubuntu latest with Python 3.10
- Installs CPU-only PyTorch to avoid CUDA dependency in CI
- Uses the same `run_python_examples.sh` script as users would
- Creates a GitHub issue on failures from scheduled runs to alert maintainers

### C++ CI Workflow

```mermaid
flowchart TD
    start["GitHub Workflow: main_cpp.yml"] --> triggers["Triggers:\n- Push to main\n- Pull requests\n- Daily schedule"]
    triggers --> setup["Setup Environment:\n- Ubuntu Latest\n- Python 3.11"]
    setup --> installDeps["Install Dependencies:\n- CMake\n- g++\n- MKL\n- OpenCV\n- argparse"]
    installDeps --> runTests["Run Tests:\n./run_cpp_examples.sh get_libtorch,run_all,clean"]
    runTests --> |"Success"| finish["Workflow Success"]
    runTests --> |"Failure"| failWorkflow["Workflow Failure"]
```

Sources: [.github/workflows/main_cpp.yml:1-56]()

Key aspects:
- Installs system dependencies required for C++ examples
- Downloads and builds necessary libraries like argparse
- Uses the same `run_cpp_examples.sh` script as users would

## Testing Approach

The repository employs a pragmatic testing approach focused on ensuring examples run without errors rather than validating specific training outcomes.

### Dry-Run Mode

Many examples support a `--dry-run` argument that enables quick testing without full training:

```mermaid
flowchart LR
    dryRun["--dry-run argument"] --> |"Added to"| exampleScript["Example script"]
    exampleScript --> |"Checks flag"| skipTrain["Skip full training loop"]
    skipTrain --> quickVal["Run minimal validation"]
```

Sources: [dcgan/main.py:25-29](), [run_python_examples.sh:71-72](), [siamese_network/main.py:254-255]()

Examples of dry-run implementation:
- DCGAN: Performs a single training iteration
- MNIST: Runs with a single epoch
- Siamese Network: Performs a single pass through data

### Minimal Epochs

For examples without dry-run support, minimal epochs (typically 1) are specified:

```mermaid
flowchart LR
    runScript["Run script"] --> |"Sets"| minEpochs["--epochs 1"]
    minEpochs --> exampleScript["Example script"]
    exampleScript --> quickTrain["Run minimal training"]
```

Sources: [run_python_examples.sh:59](), [run_python_examples.sh:146-147]()

## Dependency Management

Each example typically includes a `requirements.txt` file specifying its dependencies.

### Example Requirements Files

A standard pattern for requirements files across examples:

```
torch
torchvision==0.20.0
```

With additional dependencies as needed per example:
- language_translation: adds `torchtext`, `spacy`, `portalocker`
- gat/gcn: adds `requests`, `numpy<2`
- dcgan: adds `lmdb`

Sources: [mnist/requirements.txt](), [language_translation/requirements.txt](), [gat/requirements.txt](), [dcgan/requirements.txt]()

### Dependency Installation in CI

The CI workflow and run scripts support an `install_deps` function that installs requirements for all examples before running tests.

```mermaid
flowchart TD
    installDeps["install_deps function"] --> |"For each example"| checkReqs["Check for requirements.txt"]
    checkReqs --> |"Found"| pipInstall["pip install -r requirements.txt"]
    checkReqs --> |"Not found"| skipInstall["Skip installation"]
    pipInstall --> |"Special cases"| installSpacy["Install spacy models for NLP examples"]
```

Sources: [.github/workflows/main_python.yml:24-30](), [run_python_examples.sh:64-66](), [run_python_examples.sh:106-107]()

## Clean-up Functionality

Both run scripts include a `clean` function to remove generated artifacts after testing.

```mermaid
flowchart LR
    cleanFunc["clean() function"] --> removeArtifacts["Remove:\n- Generated models\n- Downloaded datasets\n- Output images\n- Temporary files"]
    removeArtifacts --> gitCheckout["Git checkout modified files"]
```

Sources: [run_python_examples.sh:160-186](), [run_cpp_examples.sh:145-154]()

This ensures:
- Repository remains clean after test runs
- Subsequent test runs start with a consistent state
- CI environments don't accumulate large artifacts

## Putting it All Together

The complete infrastructure system works as follows:

```mermaid
flowchart TD
    user["User or CI"] --> runScript["Run Script\n(run_python_examples.sh or run_cpp_examples.sh)"]
    runScript --> installDeps["Install Dependencies (optional)"]
    installDeps --> runExamples["Run Examples"]
    runExamples --> |"For each example"| setupExample["Setup Example Environment"]
    setupExample --> execExample["Execute with Minimal Settings"]
    execExample --> |"Success"| nextExample["Next Example"]
    execExample --> |"Failure"| recordError["Record Error"]
    nextExample --> |"More examples"| setupExample
    nextExample --> |"All examples done"| clean["Clean Up (optional)"]
    recordError --> nextExample
    clean --> report["Report Success/Failure"]
```

Sources: [run_python_examples.sh:212-232](), [run_cpp_examples.sh:166-183]()

This infrastructure enables:
- Efficient testing of all examples
- Consistent environment setup
- Regular validation through CI
- Easy extensibility when adding new examples

---

# Page: Running Examples

# Running Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main_cpp.yml](.github/workflows/main_cpp.yml)
- [cpp/custom-dataset/CMakeLists.txt](cpp/custom-dataset/CMakeLists.txt)
- [dcgan/main.py](dcgan/main.py)
- [run_cpp_examples.sh](run_cpp_examples.sh)
- [run_python_examples.sh](run_python_examples.sh)
- [siamese_network/README.md](siamese_network/README.md)
- [siamese_network/main.py](siamese_network/main.py)

</details>



This document provides a comprehensive guide for running the PyTorch examples in the repository. It covers both Python and C++ examples, explaining how to execute them using the provided scripts as well as individually. For information about continuous integration of these examples, see [Continuous Integration](#9.2).

## Overview

The PyTorch examples repository includes scripts to run the examples as integration tests or for learning purposes:

1. `run_python_examples.sh` - Executes Python-based examples
2. `run_cpp_examples.sh` - Executes C++-based examples

These scripts are designed to run with minimal configurations (typically one epoch) to verify functionality rather than to train production-ready models.

```mermaid
flowchart TD
    start["Start"] --> parse["Parse Arguments"]
    parse --> setup["Setup Environment"]
    setup --> examples["Run Examples"]
    examples --> report["Report Results"]
    examples --> errors{"Any Errors?"}
    errors -->|"Yes"| fail["Exit with Error Code"]
    errors -->|"No"| success["Exit Successfully"]
    
    examples --> clean["Optional: Clean Generated Files"]
    
    subgraph "Example Execution"
    ex_start["Enter Example Directory"] --> ex_deps["Install Dependencies (if needed)"]
    ex_deps --> ex_data["Prepare Data (if needed)"]
    ex_data --> ex_run["Run Example with Minimal Settings"]
    ex_run --> ex_check["Check for Success"]
    end
```

Sources: [run_python_examples.sh:12-32](), [run_cpp_examples.sh:10-14]()

## Running Python Examples

The `run_python_examples.sh` script automates running Python examples with minimal configurations.

### Usage

```bash
./run_python_examples.sh [EXAMPLES]
```

Where `EXAMPLES` is an optional comma-separated list of example functions to run. Special functions include:

- `install_deps` - Install dependencies
- `run_all` - Run all examples
- `clean` - Remove temporary and generated files

For example:
```bash
./run_python_examples.sh "install_deps,run_all,clean"
```

### Python Examples Workflow

```mermaid
flowchart TD
    script["run_python_examples.sh"] --> cuda["Detect CUDA/MPS Availability"]
    cuda --> functions["Initialize Example Functions"]
    functions --> check{"Specific Examples Requested?"}
    check -->|"No"| all["run_all() Function"]
    check -->|"Yes"| specified["Run Specified Functions"]
    
    all --> examples["dcgan(), fast_neural_style(), imagenet(), etc."]
    specified --> individual["Individual Example Functions"]
    
    subgraph "Example Function (e.g., dcgan())"
    start["start()"] --> run["Run with Minimal Settings"]
    run --> error_check{"Check for Errors"}
    end
```

Sources: [run_python_examples.sh:33-148](), [run_python_examples.sh:188-210]()

### Available Python Examples

The following table lists the Python examples that can be run with the script:

| Example Function | Directory | Description | Key Parameters |
|-----------------|-----------|-------------|----------------|
| `dcgan` | dcgan/ | Deep Convolutional GAN | `--dataset`, `--cuda`, `--mps`, `--dry-run` |
| `fast_neural_style` | fast_neural_style/ | Neural style transfer | `--content-image`, `--model`, `--output-image` |
| `imagenet` | imagenet/ | ImageNet classification | `--epochs` |
| `mnist` | mnist/ | MNIST digit classification | `--epochs`, `--dry-run` |
| `mnist_forward_forward` | mnist_forward_forward/ | MNIST using forward-forward algorithm | `--epochs`, `--no_mps`, `--no_cuda` |
| `mnist_hogwild` | mnist_hogwild/ | MNIST with Hogwild! training | `--epochs`, `--dry-run` |
| `mnist_rnn` | mnist_rnn/ | MNIST using RNN | `--epochs`, `--dry-run` |
| `regression` | regression/ | Linear regression | `--epochs` |
| `reinforcement_learning` | reinforcement_learning/ | RL algorithms (REINFORCE, Actor-Critic) | n/a |
| `siamese_network` | siamese_network/ | Siamese network for similarity learning | `--epochs`, `--dry-run` |
| `super_resolution` | super_resolution/ | Image super-resolution | `--upscale_factor`, `--batchSize`, `--nEpochs` |
| `vae` | vae/ | Variational Autoencoder | `--epochs` |
| `word_language_model` | word_language_model/ | Language modeling | `--epochs`, `--dry-run` |
| `fx` | fx/ | PyTorch FX examples | n/a |
| `gcn` | gcn/ | Graph Convolutional Network | `--epochs`, `--dry-run` |
| `gat` | gat/ | Graph Attention Network | `--epochs`, `--dry-run` |

Sources: [run_python_examples.sh:33-158](), [run_python_examples.sh:188-210]()

### Example: Running DCGAN

The DCGAN example demonstrates how to run a specific example with the script:

```bash
# Run just the DCGAN example
./run_python_examples.sh "dcgan"

# Alternative: run directly
cd dcgan
python main.py --dataset fake --dry-run
```

Sources: [run_python_examples.sh:33-36](), [dcgan/main.py:16-36]()

## Running C++ Examples

The `run_cpp_examples.sh` script handles building and running C++ examples.

### Prerequisites

To run C++ examples, you need:
- CMake
- C++ compiler (gcc/g++, clang, etc.)
- LibTorch (PyTorch C++ library)

The script can download LibTorch for you if you include the `get_libtorch` function.

### Usage

```bash
./run_cpp_examples.sh [EXAMPLES]
```

Where `EXAMPLES` is an optional comma-separated list of functions to run. Special functions include:

- `get_libtorch` - Download and extract LibTorch
- `run_all` - Run all examples
- `clean` - Remove temporary and generated files

For example:
```bash
./run_cpp_examples.sh "get_libtorch,run_all,clean"
```

### C++ Example Workflow

```mermaid
flowchart TD
    script["run_cpp_examples.sh"] --> check1{"LibTorch Available?"}
    check1 -->|"No"| download["get_libtorch()"]
    check1 -->|"Yes"| functions["Initialize Example Functions"]
    download --> functions
    functions --> check2{"Specific Examples Requested?"}
    check2 -->|"No"| all["run_all() Function"]
    check2 -->|"Yes"| specified["Run Specified Functions"]
    
    all --> examples["autograd(), custom-dataset(), etc."]
    
    subgraph "Example Function (e.g., mnist())"
    start["start()"] --> mkdir["Create Build Directory"]
    mkdir --> cmake["Run CMake"]
    cmake --> make["Run Make"]
    make --> run["Run Example"]
    run --> check["Check Success"]
    end
```

Sources: [run_cpp_examples.sh:22-37](), [run_cpp_examples.sh:113-143]()

### Available C++ Examples

The following table lists the C++ examples that can be run with the script:

| Example Function | Directory | Description |
|-----------------|-----------|-------------|
| `autograd` | cpp/autograd/ | Demonstrates autograd in C++ |
| `custom-dataset` | cpp/custom-dataset/ | Shows how to create a custom dataset |
| `dcgan` | cpp/dcgan/ | Deep Convolutional GAN implementation |
| `mnist` | cpp/mnist/ | MNIST digit classification |
| `regression` | cpp/regression/ | Linear regression implementation |

Sources: [run_cpp_examples.sh:55-143](), [run_cpp_examples.sh:156-162]()

### Example: Building a C++ Example

Each C++ example uses CMake for building. The CMakeLists.txt file defines how the example is built:

```mermaid
flowchart TD
    cmake["CMakeLists.txt"] --> find_torch["find_package(Torch)"]
    find_torch --> dependencies["Define Other Dependencies"]
    dependencies --> exe["Add Executable"]
    exe --> link["Link Libraries"]
    link --> configure["Copy Configuration Files"]
```

Sources: [cpp/custom-dataset/CMakeLists.txt:1-31]()

## Running Examples Individually

### Python Examples

Most Python examples follow a similar pattern and accept common command-line arguments.

#### Common Command-Line Options

| Option | Description | Used In |
|--------|-------------|---------|
| `--epochs` | Number of training epochs | Most examples |
| `--batch-size` or `--batchSize` | Batch size for training | Most examples |
| `--dry-run` | Run a single pass without full training | Many examples |
| `--cuda` | Enable CUDA (GPU) training | Most examples |
| `--no-cuda` | Disable CUDA | Some examples |
| `--mps` | Enable Apple Silicon GPU | Many examples |
| `--save-model` | Save the trained model | Many examples |
| `--seed` | Random seed for reproducibility | Most examples |

Sources: [dcgan/main.py:16-36](), [siamese_network/main.py:239-261]()

#### Example: Running Siamese Network

```bash
cd siamese_network
pip install -r requirements.txt
python main.py --epochs 1 --dry-run
```

The Siamese network example demonstrates image similarity learning using the MNIST dataset.

Sources: [siamese_network/README.md:1-7](), [siamese_network/main.py:16-128]()

### C++ Examples

Running C++ examples requires building them first:

```bash
cd cpp/example_name
mkdir build && cd build
cmake -DCMAKE_PREFIX_PATH=/path/to/libtorch ..
make
./example_name [OPTIONS]
```

Sources: [run_cpp_examples.sh:55-95]()

## Continuous Integration

The repository includes CI workflows to automatically run examples and verify they work. For C++ examples, the workflow:

1. Sets up the environment (Python, CMake, g++, MKL)
2. Installs dependencies (OpenCV, argparse)
3. Runs all C++ examples using the `run_cpp_examples.sh` script

Sources: [.github/workflows/main_cpp.yml:1-56]()

## Troubleshooting

### Common Issues

- **CUDA errors**: If you encounter CUDA-related errors, try running with `--no-cuda` or check your CUDA installation.
- **MPS errors**: For Apple Silicon users, if MPS errors occur, try using `--no-mps`.
- **Missing dependencies**: Some examples require additional dependencies. Check example READMEs or use the installation function in the scripts.
- **LibTorch not found**: For C++ examples, ensure LibTorch is properly downloaded and the path is correctly specified with `-DCMAKE_PREFIX_PATH`.

### Clean-up

After running examples, you might want to clean up generated files:

```bash
./run_python_examples.sh "clean"
# or
./run_cpp_examples.sh "clean"
```

This removes temporary files, downloaded datasets, and model checkpoints.

Sources: [run_python_examples.sh:160-186](), [run_cpp_examples.sh:145-154]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main_python.yml](.github/workflows/main_python.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [dcgan/requirements.txt](dcgan/requirements.txt)
- [distributed/rpc/batch/README.md](distributed/rpc/batch/README.md)
- [distributed/rpc/batch/parameter_server.py](distributed/rpc/batch/parameter_server.py)
- [distributed/rpc/batch/requirements.txt](distributed/rpc/batch/requirements.txt)
- [distributed/rpc/ddp_rpc/README.md](distributed/rpc/ddp_rpc/README.md)
- [distributed/rpc/ddp_rpc/main.py](distributed/rpc/ddp_rpc/main.py)
- [distributed/rpc/ddp_rpc/requirements.txt](distributed/rpc/ddp_rpc/requirements.txt)
- [gat/requirements.txt](gat/requirements.txt)
- [gcn/requirements.txt](gcn/requirements.txt)
- [imagenet/requirements.txt](imagenet/requirements.txt)
- [language_translation/requirements.txt](language_translation/requirements.txt)
- [mnist/requirements.txt](mnist/requirements.txt)
- [mnist_forward_forward/requirements.txt](mnist_forward_forward/requirements.txt)
- [mnist_hogwild/requirements.txt](mnist_hogwild/requirements.txt)
- [mnist_rnn/requirements.txt](mnist_rnn/requirements.txt)
- [siamese_network/requirements.txt](siamese_network/requirements.txt)

</details>



## Purpose and Scope

This page documents the Continuous Integration (CI) system used to automatically verify the functionality of examples in the PyTorch Examples repository. The CI system ensures that all examples remain compatible with the latest PyTorch releases and can be reliably executed by users.

For information about how to manually run examples, see [Running Examples](#9.1).

## CI Workflow Overview

The repository uses GitHub Actions for continuous integration, automatically testing all Python examples whenever code changes occur or on a scheduled basis. The workflow is defined in `.github/workflows/main_python.yml`.

### CI Workflow Architecture

```mermaid
graph TD
    Trigger["Trigger Events"] --> GHAction["GitHub Actions: main_python.yml"]
    
    GHAction --> Setup["actions/checkout@v4"]
    Setup --> Python["actions/setup-python@v5 (Python 3.10)"]
    Python --> PyTorch["pip install torch torchvision from nightly"]
    PyTorch --> RunScript["run_python_examples.sh 'install_deps,run_all,clean'"]
    RunScript --> Result{"Test Result"}
    
    Result -->|"Success"| Done["Done"]
    Result -->|"Failure on schedule"| CreateIssue["rishabhgupta/git-action-issue@v2"]
```

Sources: [.github/workflows/main_python.yml:1-42]()

## Workflow Triggers

The CI workflow is automatically triggered by three types of events:

1. **Push to main branch**: Runs whenever code is pushed directly to the main branch
2. **Pull Requests to main**: Runs on all PRs targeting the main branch
3. **Daily Schedule**: Runs daily at 3:00 AM UTC to catch any issues with PyTorch nightly builds

```yaml
on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]
  schedule:
    # Every day at 3:00am
    - cron: '0 3 * * *'
```

Sources: [.github/workflows/main_python.yml:3-10]()

## CI Environment Setup

The CI process uses the following environment configuration:

| Component | Configuration |
|-----------|---------------|
| Runner | Ubuntu Latest |
| Python | 3.10 |
| PyTorch | Nightly CPU build |
| Action | actions/checkout@v4 |

The setup process involves:
1. Checking out the repository code
2. Setting up Python 3.10
3. Installing PyTorch from nightly CPU builds
4. Running the test script with appropriate parameters

Sources: [.github/workflows/main_python.yml:16-30]()

## Test Execution Process

The core of the CI process is the `run_python_examples.sh` script, which handles running all Python examples in the repository with the following phases:

### Test Execution Flow

```mermaid
graph TD
    RunScript["run_python_examples.sh"] --> InstallDeps["install_deps: pip install -r requirements.txt"]
    InstallDeps --> RunAll["run_all: Execute Example Scripts"]
    RunAll --> Clean["clean: Remove Temporary Files"]
    
    InstallDeps --> ReqFiles["Process requirements.txt Files"]
    ReqFiles --> MNISTReq["mnist/requirements.txt: torch, torchvision"]
    ReqFiles --> DCGANReq["dcgan/requirements.txt: torch, torchvision, lmdb"]
    ReqFiles --> NLPReq["language_translation/requirements.txt: torch, torchtext, etc."]
    ReqFiles --> DistReq["distributed/rpc/*/requirements.txt"]
    
    RunAll --> Examples["Python Example Main Scripts"]
    Examples --> MNIST["mnist/main.py"]
    Examples --> DCGAN["dcgan/main.py"]
    Examples --> DistDDP["distributed/rpc/ddp_rpc/main.py"]
    Examples --> DistBatch["distributed/rpc/batch/parameter_server.py"]
```

Sources: 
- [.github/workflows/main_python.yml:31-33]()
- [CONTRIBUTING.md:43-44]()
- [mnist/requirements.txt:1-3]()
- [dcgan/requirements.txt:1-4]()
- [language_translation/requirements.txt:1-6]()
- [distributed/rpc/ddp_rpc/main.py:1-181]()
- [distributed/rpc/batch/parameter_server.py:1-145]()

### Example Dependencies

Each example in the repository specifies its dependencies in a `requirements.txt` file. The CI process installs these dependencies during the `install_deps` step. Common dependencies include:

```
torch
torchvision==0.20.0
```

Some examples have additional specialized dependencies:
- DCGAN: `lmdb`
- Language Translation: `torchtext`, `torchdata`, `spacy`, `portalocker`
- Distributed RPC: Version-specific requirements like `torch>=1.6.0`

Sources:
- [mnist/requirements.txt:1-3]()
- [dcgan/requirements.txt:1-4]()
- [language_translation/requirements.txt:1-6]()
- [distributed/rpc/batch/requirements.txt:1-5]()
- [distributed/rpc/ddp_rpc/requirements.txt:1-2]()

## Failure Handling

If a scheduled (daily) CI run fails, the workflow automatically creates a GitHub issue to alert maintainers:

```yaml
- name: Open issue on failure
  if: ${{ failure() && github.event_name == 'schedule' }}
  uses: rishabhgupta/git-action-issue@v2
  with:
    token: ${{ secrets.GITHUB_TOKEN }}
    title: Daily CI failed
    body: Commit ${{ github.sha }} daily scheduled [CI run](https://github.com/${{ github.repository }}/actions/runs/${{ github.run_id }}) failed, please check why
```

This ensures that issues arising from changes in PyTorch nightly builds are quickly identified and addressed.

Sources: [.github/workflows/main_python.yml:34-41]()

## Contributing and Local Testing

Contributors must test their changes locally before submitting pull requests, using the same test script that CI uses. This ensures that issues are caught early in the development process.

### Contribution Testing Workflow

```mermaid
graph TD
    Contrib["Contributor"] --> Fork["git fork"]
    Fork --> Branch["git checkout -b feature-branch"]
    Branch --> Change["Code Changes"]
    
    Change -->|"New Example"| AddTest["Update run_python_examples.sh"]
    Change -->|"Bug Fix"| TestLocally["Local Testing (GPU Machine)"]
    
    AddTest --> TestLocally
    TestLocally --> InstallDeps["./run_python_examples.sh 'install_deps'"]
    InstallDeps --> RunTests["./run_python_examples.sh"]
    RunTests --> PRReady{"Tests Pass?"}
    
    PRReady -->|Yes| CreatePR["git push & Create PR"]
    PRReady -->|No| FixIssues["Fix Issues"]
    FixIssues --> TestLocally
    
    CreatePR --> CIRuns["GitHub Actions: main_python.yml"]
    CIRuns --> Merge{"CI Passes?"}
    Merge -->|Yes| Ready["PR Review Ready"]
    Merge -->|No| FixMore["Fix Issues"]
    FixMore --> TestLocally
```

Sources: [CONTRIBUTING.md:12-46]()

### For New Examples

When adding a new example, contributors must:

1. Create a GitHub issue proposing the new example
2. Fork the repo and create a branch from `main`
3. Add the example code
4. Add tests to `run_python_examples.sh`
5. Create a README.md for the example
6. Ensure all tests pass locally
7. Submit a pull request

Sources: [CONTRIBUTING.md:12-37]()

### For Bug Fixes

When fixing bugs, contributors must:

1. Fork the repo and create a branch from `main`
2. Ensure they have a GPU-enabled machine (local or cloud)
   ```
   g4dn.4xlarge is a good starting point on AWS
   ```
3. Make code changes
4. Install dependencies: `./run_python_examples.sh "install_deps"`
5. Run all tests: `./run_python_examples.sh`
6. Submit a pull request

**Note**: While CI runs on CPU-only machines, contributors fixing bugs are encouraged to test on GPU-enabled machines for more thorough testing.

Sources: [CONTRIBUTING.md:38-46]()

## Examples of CI Testing Complex Models

The CI system tests various types of examples, including complex distributed training examples. For instance, the distributed RPC with DDP example combines Distributed DataParallel with the Distributed RPC Framework, featuring:

- A parameter server hosting a remote `nn.EmbeddingBag` module
- Multiple trainers using DDP for the dense part (`nn.Linear`)
- Distributed autograd for end-to-end gradient computation

This ensures that even advanced PyTorch features work together correctly.

Sources: 
- [distributed/rpc/ddp_rpc/main.py:19-35]() (HybridModel class)
- [distributed/rpc/ddp_rpc/main.py:38-106]() (Trainer functionality)
- [distributed/rpc/batch/parameter_server.py:26-62]() (BatchUpdateParameterServer class)

## Conclusion

The Continuous Integration system for the PyTorch Examples repository ensures that all examples remain functional as PyTorch evolves. By automatically testing examples on every code change and daily with the latest PyTorch nightly builds, the system helps maintain the quality and reliability of the examples. Contributors use the same testing tools locally to ensure their changes meet the repository's quality standards.