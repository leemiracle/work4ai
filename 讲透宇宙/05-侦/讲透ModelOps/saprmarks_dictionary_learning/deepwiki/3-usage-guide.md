<!-- source: DeepWiki mcp.deepwiki.com · repo saprmarks/dictionary_learning · page 3 Usage Guide · fetched 2026-11-28 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide explains how to use the dictionary learning system for training and utilizing sparse autoencoders (SAEs) on neural network activations. It provides step-by-step instructions for both using pretrained dictionaries and training custom ones. For installation instructions, see [Installation and Setup](#3.1); for detailed information on system architecture, see [System Architecture](#2).

## System Usage Overview

The dictionary learning system provides two primary workflows:

1. **Using pretrained dictionaries** - Load existing dictionaries to extract features from neural network activations or reconstruct activations from features.
2. **Training new dictionaries** - Configure and train custom sparse autoencoders on neural network activations.

```mermaid
flowchart LR
    A["Neural Network Activations"] --> B{"Usage Mode"}
    B -->|"1. Use Pretrained Dictionary"| C["Load with from_pretrained()"]
    B -->|"2. Train New Dictionary"| D["Configure & Train with trainSAE()"]
    C --> E["Extract Features (encode)"]
    C --> F["Reconstruct Activations (decode)"]
    D --> G["Trained Dictionary"]
    G --> E
    G --> F
```

Sources: [README.md:16-36](), [README.md:52-131]()

## Using Pretrained Dictionaries

Pretrained dictionaries can be loaded and used for feature extraction or activation reconstruction. The system provides the following interface for working with pretrained dictionaries:

```mermaid
classDiagram
    class AutoEncoder {
        +encode(activations)
        +decode(features)
        +forward(activations, output_features)
        +from_pretrained(path)
    }
    
    class JumpReluAutoEncoder {
        +encode(activations)
        +decode(features)
        +forward(activations, output_features)
        +from_pretrained(path, load_from_sae_lens, release, sae_id)
    }
    
    JumpReluAutoEncoder --|> AutoEncoder
```

Sources: [README.md:16-36]()

### Loading Dictionaries

To load a pretrained dictionary, use the `from_pretrained` method of the `AutoEncoder` class:

```python
from dictionary_learning import AutoEncoder

# Load autoencoder
ae = AutoEncoder.from_pretrained("path/to/dictionary/weights")
```

For JumpReLU SAEs from `sae_lens`, use:

```python
from dictionary_learning import JumpReluAutoEncoder

ae = JumpReluAutoEncoder.from_pretrained(
    load_from_sae_lens=True,
    release="your_release_name",
    sae_id="your_sae_id"
)
```

Sources: [README.md:16-24](), [README.md:38-48]()

### Using Dictionary Functions

Once loaded, dictionaries provide three main methods for working with activations:

1. **encode** - Extracts sparse features from neural network activations
2. **decode** - Reconstructs activations from sparse features
3. **forward** - Performs both encoding and decoding in a single step

Example usage:

```python
# Get features from activations
features = ae.encode(activations)

# Reconstruct activations from features
reconstructed_activations = ae.decode(features)

# Get reconstruction (encode & decode in one step)
reconstructed_activations = ae(activations)

# Get both features and reconstruction
reconstructed_activations, features = ae(activations, output_features=True)
```

Sources: [README.md:25-35]()

### Downloading Pretrained Dictionaries

The repository provides a script to download pretrained dictionaries:

```bash
./pretrained_dictionary_downloader.sh
```

This downloads dictionaries for various submodules of the Pythia-70m-deduped model, including MLP outputs, attention outputs, and residual streams.

Sources: [README.md:132-146]()

## Training Custom Dictionaries

Training your own dictionaries involves setting up an activation buffer, configuring a trainer, and running the training process.

```mermaid
sequenceDiagram
    participant D as "Data Source"
    participant M as "LanguageModel (nnsight)"
    participant B as "ActivationBuffer"
    participant T as "Trainer"
    participant A as "AutoEncoder"
    
    D->>M: Feed text data
    M->>B: Extract activations from submodule
    B->>T: Provide batched activations
    T->>A: Update weights (train_step)
    T->>A: Repeat until training completion
    Note over A: Trained Dictionary
```

Sources: [README.md:52-71](), [README.md:72-121]()

### Setting Up the Activation Buffer

The `ActivationBuffer` manages neural network activations for training. It requires:

1. A data source (iterator yielding text)
2. An `nnsight` `LanguageModel` object
3. A submodule from which to extract activations

```python
from nnsight import LanguageModel
from dictionary_learning import ActivationBuffer

model = LanguageModel(
    "EleutherAI/pythia-70m-deduped",
    device_map="cuda:0",
)
submodule = model.gpt_neox.layers[1].mlp  # layer 1 MLP
activation_dim = 512  # output dimension of the MLP

data = iter([...])  # Iterator yielding strings

buffer = ActivationBuffer(
    data=data,
    model=model,
    submodule=submodule,
    d_submodule=activation_dim,
    n_ctxs=3e4,  # Buffer capacity
    device="cuda:0",
)
```

Sources: [README.md:68-105]()

### Configuring Trainers

The system supports multiple trainer types for different autoencoder architectures:

```mermaid
graph TD
    subgraph "Trainer Classes"
        Tr["Trainer"] --> ST["StandardTrainer"]
        Tr --> GSAET["GatedSAETrainer"]
        Tr --> TKSAET["TopKSAETrainer"] 
        Tr --> BTKSAET["BatchTopKSAETrainer"]
        Tr --> JRT["JumpReluTrainer"]
        ST --> PAT["PAnnealTrainer"]
        GSAET --> GAT["GatedAnnealTrainer"]
    end
    
    subgraph "AutoEncoder Classes"
        AE["AutoEncoder"] --> GAE["GatedAutoEncoder"]
        AE --> AETK["AutoEncoderTopK"]
        AE --> JRAE["JumpReluAutoEncoder"]
    end
    
    ST -->|"trains"| AE
    GSAET -->|"trains"| GAE
    TKSAET -->|"trains"| AETK
    BTKSAET -->|"trains"| AETK
    JRT -->|"trains"| JRAE
    PAT -->|"trains with p-annealing"| AE
    GAT -->|"trains with p-annealing"| GAE
```

Sources: [README.md:56-67]()

To configure a trainer, create a dictionary with the trainer class, autoencoder class, and hyperparameters:

```python
trainer_cfg = {
    "trainer": StandardTrainer,
    "dict_class": AutoEncoder,
    "activation_dim": activation_dim,
    "dict_size": dictionary_size,
    "lr": 1e-3,
    "device": "cuda:0",
}
```

Sources: [README.md:107-115]()

### Running the Training Process

Use the `trainSAE` function to train your dictionary:

```python
from dictionary_learning.training import trainSAE

ae = trainSAE(
    data=buffer,  # ActivationBuffer or pytorch dataloader
    trainer_configs=[trainer_cfg],
)
```

Sources: [README.md:116-121]()

## Advanced Training Options

The system provides several advanced training options:

1. **Normalization** - Normalize activations to have unit mean squared norm
2. **Neuron Resampling** - Periodically resample dead neurons
3. **Learning Rate Scheduling** - Apply warmup, decay, etc.
4. **Sparsity Penalty Warmup** - Gradually increase the sparsity penalty

```mermaid
flowchart TD
    subgraph "Training Configuration Options"
        A["trainSAE()"] --> B["Normalization"]
        A --> C["Neuron Resampling"]
        A --> D["Learning Rate Scheduling"]
        A --> E["Sparsity Penalty Warmup"]
    end
    
    B -->|"normalize_activations=True"| F["Scale activations to unit mean squared norm"]
    C -->|"resample_steps=N"| G["Resample dead neurons every N steps"]
    D -->|"warmup_steps=N,\ndecay_start=M"| H["Linear warmup and decay"]
    E -->|"sparsity_warmup_steps=N"| I["Gradually increase sparsity penalty"]
```

Sources: [README.md:122-128]()

Here's a more comprehensive example with advanced options:

```python
ae = trainSAE(
    data=buffer,
    trainer_configs=[{
        "trainer": StandardTrainer,
        "dict_class": AutoEncoder,
        "activation_dim": activation_dim,
        "dict_size": dictionary_size,
        "lr": 1e-3,
        "device": "cuda:0",
        "resample_steps": 1000,  # Resample dead neurons every 1000 steps
        "warmup_steps": 100,     # Linear LR warmup for first 100 steps
        "decay_start": 5000,     # Start LR decay after 5000 steps
        "sparsity_warmup_steps": 500,  # Linear sparsity penalty warmup
    }],
    normalize_activations=True,  # Normalize activations
)
```

Sources: [README.md:122-128]()

## Evaluation and Analysis

Once a dictionary is trained, you can evaluate its performance using various metrics:

- **MSE loss** - Reconstruction quality (variance explained)
- **L1 loss** - Sparsity measure
- **L0** - Average number of active features per token
- **Percentage of neurons alive** - Fraction of features activated at least once
- **CE diff/recovery** - Impact on model's next token prediction

```mermaid
flowchart LR
    A["Trained Dictionary"] --> B["Evaluation Metrics"]
    B --> C["Reconstruction Quality\n(MSE loss/variance explained)"]
    B --> D["Sparsity Measures\n(L1 loss, L0)"]
    B --> E["Feature Utilization\n(% neurons alive)"]
    B --> F["Functional Performance\n(CE diff, % CE recovered)"]
```

Sources: [README.md:149-193]()

## Summary

This usage guide explained the key workflows for using the dictionary learning system:

1. Using pretrained dictionaries for feature extraction and activation reconstruction
2. Training custom dictionaries with various architectures and training protocols
3. Configuring advanced training options for improved performance
4. Evaluating dictionary quality with appropriate metrics

For more detailed examples and workflows, see [Example Workflows](#4.2).

---

