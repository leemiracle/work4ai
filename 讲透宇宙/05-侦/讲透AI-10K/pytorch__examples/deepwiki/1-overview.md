<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/examples · page 1 Overview · fetched 2026-11-19 -->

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

