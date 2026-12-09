<!-- source: DeepWiki mcp.deepwiki.com · repo decoderesearch/saelens · page 2 Getting Started · fetched 2026-11-28 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/migrating.md](docs/migrating.md)
- [docs/training_saes.md](docs/training_saes.md)
- [sae_lens/pretrained_saes.yaml](sae_lens/pretrained_saes.yaml)

</details>



This page provides a quick start guide for new users of SAE Lens. It covers installation, loading pretrained Sparse Autoencoders (SAEs), and basic usage patterns. For training your own SAEs, see [Training SAEs](#4). For understanding different SAE architectures, see [SAE Architectures](#3). For detailed information about what SAEs are, see [What are Sparse Autoencoders](#1.1).

## Installation

SAE Lens is distributed as a Python package via PyPI. Installation requires Python 3.8 or later.

### Basic Installation

```bash
pip install sae-lens
```

This installs the core SAE Lens library along with its dependencies, including TransformerLens for model integration and PyTorch for neural network operations.

### Verifying Installation

After installation, verify that SAE Lens is working correctly:

```python
from sae_lens import SAE
print("SAE Lens installed successfully")
```

**Sources:** [README.md:28-30](), [docs/index.md:26-30]()

---

## Loading Pretrained SAEs

The primary entry point for using SAE Lens is loading pretrained SAEs. SAE Lens provides a unified interface for loading SAEs from HuggingFace Hub, from disk, and from the SAE Lens pretrained registry.

### Loading from the SAE Lens Registry

The simplest method is loading SAEs from the SAE Lens pretrained registry using `SAE.from_pretrained()`. The registry maps release names to HuggingFace repositories and provides metadata about available SAEs.

```mermaid
graph LR
    User["User Code"]
    FromPretrained["SAE.from_pretrained()"]
    Registry["pretrained_saes.yaml"]
    HFHub["HuggingFace Hub"]
    SAEObj["SAE Instance"]
    
    User --> FromPretrained
    FromPretrained --> Registry
    Registry --> HFHub
    HFHub --> SAEObj
    SAEObj --> User
```

**Example: Loading a GPT-2 SAE**

```python
from sae_lens import SAE

sae = SAE.from_pretrained(
    release="gpt2-small-res-jb",
    sae_id="blocks.8.hook_resid_pre",
    device="cuda"
)
```

The `release` parameter specifies the SAE family (mapped in the registry), while `sae_id` identifies the specific SAE within that release. For GPT-2 models, the `sae_id` typically corresponds to a TransformerLens hook point.

**Sources:** [docs/index.md:32-44](), [README.md:27-30]()

### Loading Directly from HuggingFace

Any SAE trained with SAE Lens and uploaded to HuggingFace can be loaded by specifying the repository ID:

```python
from sae_lens import SAE

sae = SAE.from_pretrained(
    release="username/repo-name",
    sae_id="path/to/sae",
    device="cuda"
)
```

In this case, `release` is the HuggingFace repository identifier and `sae_id` is the path within the repository.

**Sources:** [docs/index.md:45-48]()

### Loading from Disk

SAEs saved locally during training can be loaded using `SAE.load_from_disk()`:

```python
from sae_lens import SAE

sae = SAE.load_from_disk(
    path="/path/to/your/sae",
    device="cuda"
)
```

**Sources:** [docs/index.md:50-58]()

### SAE Loading Architecture

```mermaid
graph TB
    subgraph "User Entry Points"
        FromPretrained["SAE.from_pretrained()"]
        LoadFromDisk["SAE.load_from_disk()"]
    end
    
    subgraph "Loading Layer"
        Registry["pretrained_saes.yaml<br/>Registry mappings"]
        HFLoader["PretrainedSaeHuggingfaceLoader"]
        DiskLoader["PretrainedSaeDiskLoader"]
    end
    
    subgraph "Data Sources"
        HFHub["HuggingFace Hub<br/>Model repos"]
        LocalDisk["Local Disk<br/>Checkpoint files"]
    end
    
    subgraph "SAE Classes"
        SAEConfig["SAEConfig<br/>Architecture params"]
        SAEInstance["SAE Instance<br/>(StandardSAE, TopKSAE, etc.)"]
    end
    
    FromPretrained --> Registry
    FromPretrained --> HFLoader
    LoadFromDisk --> DiskLoader
    
    Registry --> HFLoader
    HFLoader --> HFHub
    DiskLoader --> LocalDisk
    
    HFHub --> SAEConfig
    LocalDisk --> SAEConfig
    
    SAEConfig --> SAEInstance
```

The loading system abstracts the source and format of SAEs. The `PretrainedSaeHuggingfaceLoader` and `PretrainedSaeDiskLoader` classes handle format-specific loading logic, while the registry in `pretrained_saes.yaml` provides convenient access to commonly used SAE collections.

**Sources:** [sae_lens/pretrained_saes.yaml:1-1000](), [docs/index.md:60-62]()

---

## Basic SAE Usage

Once loaded, SAE instances provide methods for encoding activations into sparse feature representations and decoding them back.

### Forward Pass

The primary operation is the forward pass, which encodes input activations into features and reconstructs them:

```python
import torch

# Input activations (batch_size, d_in)
activations = torch.randn(32, 768, device="cuda")

# Forward pass returns reconstructed activations
reconstructed = sae(activations)

# Access the feature activations (sparse representation)
feature_acts = sae.encode(activations)
print(f"Feature shape: {feature_acts.shape}")  # (32, d_sae)
print(f"L0 (avg active features): {(feature_acts > 0).float().sum(dim=-1).mean()}")
```

### Key SAE Methods

| Method | Description | Returns |
|--------|-------------|---------|
| `sae(x)` | Full forward pass (encode + decode) | Reconstructed activations |
| `sae.encode(x)` | Encode activations to features | Feature activations (sparse) |
| `sae.decode(f)` | Decode features to activations | Reconstructed activations |

### SAE Architecture Variants

Different SAE architectures provide the same interface but use different sparsity mechanisms:

```mermaid
graph TB
    Input["Input Activations<br/>(batch, d_in)"]
    
    subgraph "SAE Forward Pass"
        Encode["encode()"]
        Features["Feature Activations<br/>(batch, d_sae)"]
        Decode["decode()"]
    end
    
    Output["Reconstructed Activations<br/>(batch, d_in)"]
    
    subgraph "Architecture Types"
        Standard["StandardSAE<br/>ReLU + L1"]
        TopK["TopKSAE<br/>TopK activation"]
        JumpReLU["JumpReLUSAE<br/>Learned thresholds"]
        Gated["GatedSAE<br/>Separate gating"]
    end
    
    Input --> Encode
    Encode --> Features
    Features --> Decode
    Decode --> Output
    
    Standard -.->|"implements"| Encode
    TopK -.->|"implements"| Encode
    JumpReLU -.->|"implements"| Encode
    Gated -.->|"implements"| Encode
```

All SAE variants inherit from the base `SAE` class and implement the same interface, allowing them to be used interchangeably once loaded.

**Sources:** Based on overall architecture understanding from high-level diagrams

---

## Verifying SAE Quality

After loading an SAE, you can quickly verify its reconstruction quality:

```python
import torch
from transformer_lens import HookedTransformer

# Load the model the SAE was trained on
model = HookedTransformer.from_pretrained("gpt2-small")

# Get some activations from the model
text = "The quick brown fox jumps over the lazy dog"
tokens = model.to_tokens(text)

# Run model and cache activations
_, cache = model.run_with_cache(tokens)
activations = cache["blocks.8.hook_resid_pre"]

# Test SAE reconstruction
reconstructed = sae(activations)
mse = (activations - reconstructed).pow(2).mean()
print(f"MSE: {mse.item():.4f}")

# Check sparsity
features = sae.encode(activations)
l0 = (features > 0).float().sum(dim=-1).mean()
print(f"L0 (average active features): {l0.item():.1f}")
```

**Typical quality metrics:**
- **MSE (Mean Squared Error)**: Lower is better. Good SAEs typically have MSE < 0.01 for residual stream SAEs.
- **L0 (Sparsity)**: Number of active features per token. Typical range: 50-200 active features.
- **Explained Variance**: Proportion of variance in activations captured by reconstruction. Good SAEs achieve > 90%.

For detailed evaluation methods, see [Evaluation and Analysis](#5).

**Sources:** Based on training documentation patterns from [docs/training_saes.md:370-373]()

---

## Common Loading Patterns

### Pattern 1: Loading Multiple SAEs from a Release

```python
from sae_lens import SAE

# Load SAEs from different layers
layer_8_sae = SAE.from_pretrained(
    release="gpt2-small-res-jb",
    sae_id="blocks.8.hook_resid_pre",
    device="cuda"
)

layer_10_sae = SAE.from_pretrained(
    release="gpt2-small-res-jb",
    sae_id="blocks.10.hook_resid_pre",
    device="cuda"
)
```

### Pattern 2: Loading with Configuration

For advanced use cases, load the SAE along with its configuration:

```python
from sae_lens import SAE

# Returns tuple: (sae, cfg_dict, sparsity_tensor)
sae, cfg, sparsity = SAE.from_pretrained_with_cfg_and_sparsity(
    release="gpt2-small-res-jb",
    sae_id="blocks.8.hook_resid_pre",
    device="cuda"
)

# Access training configuration
print(f"SAE width: {cfg['d_sae']}")
print(f"L1 coefficient: {cfg['l1_coefficient']}")
```

**Note:** As of SAE Lens v6, `SAE.from_pretrained()` returns only the SAE instance by default. The old behavior (returning a tuple) is deprecated but still supported with a warning.

**Sources:** [docs/migrating.md:13-20]()

### Pattern 3: Batch Processing

```python
import torch
from sae_lens import SAE

sae = SAE.from_pretrained(
    release="gpt2-small-res-jb",
    sae_id="blocks.8.hook_resid_pre",
    device="cuda"
)

# Process large batch of activations
batch_size = 1024
activations = torch.randn(batch_size, 768, device="cuda")

# Encode in chunks if needed for memory
chunk_size = 256
all_features = []

for i in range(0, batch_size, chunk_size):
    chunk = activations[i:i+chunk_size]
    features = sae.encode(chunk)
    all_features.append(features)

all_features = torch.cat(all_features, dim=0)
```

---

## Available Pretrained SAEs

SAE Lens provides access to numerous pretrained SAE collections via the registry. Major collections include:

| Release Name | Model | Description | SAE Count |
|--------------|-------|-------------|-----------|
| `gpt2-small-res-jb` | GPT-2 Small | Residual stream SAEs | 12 layers |
| `gemma-scope-*` | Gemma 2B/9B | Google's Gemma Scope SAEs | Multiple widths per layer |
| `gpt2-small-hook-z-kk` | GPT-2 Small | Attention output SAEs | 12 layers |

For a complete list of available SAEs, see [Pretrained SAE Directory](#9).

The registry is defined in `pretrained_saes.yaml`, which maps release names to HuggingFace repositories and provides metadata about each SAE collection.

**Sources:** [sae_lens/pretrained_saes.yaml:1-100](), [README.md:29]()

---

## Next Steps

After loading and verifying an SAE, common next steps include:

1. **Feature Analysis**: Examine what individual features represent using max activating examples. See [Feature Interpretation](#5.3).

2. **Model Steering**: Use SAE features as steering vectors to control model behavior. See [Model Steering with SAEs](#8.1).

3. **Training Your Own SAEs**: Train custom SAEs on specific models or layers. See [Training SAEs](#4).

4. **Neuronpedia Integration**: Upload features to Neuronpedia for interactive visualization. See [Neuronpedia Integration](#6).

5. **Evaluation**: Compute comprehensive metrics on SAE quality. See [Running Evaluations](#5.2).

---

## System Context: Loading Flow

```mermaid
graph TB
    subgraph "User Actions"
        InstallPip["pip install sae-lens"]
        ImportSAE["from sae_lens import SAE"]
        CallFromPretrained["SAE.from_pretrained()"]
    end
    
    subgraph "SAE Lens Core"
        PretrainedRegistry["pretrained_saes.yaml<br/>Release registry"]
        LoaderFactory["Loader Selection<br/>HF vs Disk"]
        ConfigLoader["Config Loading<br/>SAEConfig creation"]
        SAEFactory["SAE Factory<br/>Architecture selection"]
    end
    
    subgraph "Storage Systems"
        HuggingFace["HuggingFace Hub<br/>Model repos"]
        LocalFiles["Local Filesystem<br/>Checkpoint dirs"]
    end
    
    subgraph "Output"
        SAEInstance["SAE Instance<br/>Ready for inference"]
        W_enc["W_enc weights"]
        W_dec["W_dec weights"]
        Config["Architecture config"]
    end
    
    InstallPip --> ImportSAE
    ImportSAE --> CallFromPretrained
    CallFromPretrained --> PretrainedRegistry
    PretrainedRegistry --> LoaderFactory
    LoaderFactory --> HuggingFace
    LoaderFactory --> LocalFiles
    HuggingFace --> ConfigLoader
    LocalFiles --> ConfigLoader
    ConfigLoader --> SAEFactory
    SAEFactory --> SAEInstance
    
    SAEInstance --> W_enc
    SAEInstance --> W_dec
    SAEInstance --> Config
```

This diagram shows the complete flow from installation to having a loaded SAE ready for use. The system abstracts storage location (HuggingFace vs local disk) and SAE architecture (Standard, TopK, JumpReLU, etc.) behind a unified interface.

**Sources:** [docs/index.md:32-58](), [sae_lens/pretrained_saes.yaml:1-50]()

---

## Troubleshooting Common Issues

### Issue: CUDA Out of Memory

If you encounter OOM errors when loading SAEs:

```python
# Load SAE on CPU first, then move to GPU
sae = SAE.from_pretrained(
    release="gpt2-small-res-jb",
    sae_id="blocks.8.hook_resid_pre",
    device="cpu"
)
sae = sae.to("cuda")
```

### Issue: SAE Not Found in Registry

If a release or sae_id is not found:

```python
# Load directly from HuggingFace without registry
sae = SAE.from_pretrained(
    release="username/repo-name",  # Full HF repo path
    sae_id="sae_folder_name",
    device="cuda"
)
```

### Issue: Incompatible SAE Version

For SAEs trained with older versions of SAE Lens, custom loaders may be needed. See [Importing SAEs from other libraries](#importing-saes-from-other-libraries) in the documentation.

**Sources:** [docs/index.md:60-62]()

---

## Community Support

For questions and support:

- **Slack**: Join the [Open Source Mechanistic Interpretability Slack](https://join.slack.com/t/opensourcemechanistic/shared_invite/zt-375zalm04-GFd5tdBU1yLKlu_T_JSqZQ)
- **GitHub Issues**: Report bugs or request features at the [SAE Lens repository](https://github.com/decoderesearch/saelens)
- **Tutorials**: See the [tutorials directory](https://github.com/decoderesearch/SAELens/tree/main/tutorials) for Jupyter notebooks

**Sources:** [README.md:45-47](), [docs/index.md:70-76](), [.github/ISSUE_TEMPLATE/question.md:1-12]()

---

