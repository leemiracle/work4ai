<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/examples · page 4 Generative Models · fetched 2026-11-19 -->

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

