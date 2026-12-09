<!-- source: DeepWiki mcp.deepwiki.com · repo asteroid-team/asteroid · page 8 Model Sharing · fetched 2026-12-09 -->

# Model Sharing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.github/workflows/test_model_consistency.yml](.github/workflows/test_model_consistency.yml)
- [.github/workflows/test_torch_hub.yml](.github/workflows/test_torch_hub.yml)
- [asteroid/utils/hub_utils.py](asteroid/utils/hub_utils.py)
- [docs/source/_templates/theme_variables.jinja](docs/source/_templates/theme_variables.jinja)
- [egs/wham/DPTNet/utils/prepare_python_env.sh](egs/wham/DPTNet/utils/prepare_python_env.sh)
- [hubconf.py](hubconf.py)
- [tests/models/publish_test.py](tests/models/publish_test.py)
- [tests/utils/hub_utils_test.py](tests/utils/hub_utils_test.py)
- [tests/version_consistency/dummy_test.py](tests/version_consistency/dummy_test.py)

</details>



This document describes Asteroid's model sharing ecosystem, which enables users to publish their trained models and easily download pre-trained models from various repositories. This functionality is central to Asteroid's goal of promoting reproducible research in audio source separation. For information about model implementations themselves, see [Model Implementations](#2.2).

## Model Sharing Architecture

The model sharing functionality in Asteroid consists of two main components:
1. **Model Publishing** - Tools to package and upload trained models to repositories
2. **Model Consumption** - Methods to download and instantiate pretrained models

```mermaid
graph TD
    subgraph "Model Sharing System"
        A["Model Publishing"]
        B["Model Consumption"]
    end
    
    A --> C["save_publishable()"]
    A --> D["upload_publishable()"]
    
    B --> E["BaseModel.from_pretrained()"]
    B --> F["PyTorch Hub Integration"]
    B --> G["cached_download()"]
    
    C --> H["Local Model Package"]
    H --> D
    D --> I["Zenodo Repository"]
    
    E --> J["HuggingFace Hub"]
    E --> I
    E --> K["Direct URL"]
    E --> L["Local File"]
    
    F --> M["hubconf.py Functions"]
    M --> E
    
    G --> N["Model Cache"]
    J --> G
    I --> G
    K --> G
```

Sources: [asteroid/utils/hub_utils.py](), [hubconf.py](), [tests/models/publish_test.py]()

## Model Publishing

Asteroid provides tools to publish models to online repositories like Zenodo. This workflow allows researchers to share their trained models with the community.

### Publishing Process

```mermaid
sequenceDiagram
    participant User
    participant save_publishable
    participant upload_publishable
    participant Zenodo
    
    User->>save_publishable: "Call with model and metadata"
    Note over save_publishable: "Packages model weights,<br/>configuration and metadata"
    save_publishable->>User: "Returns local package directory"
    User->>upload_publishable: "Call with package directory"
    upload_publishable->>Zenodo: "Upload to Zenodo"
    Zenodo->>upload_publishable: "Return DOI and metadata"
    upload_publishable->>User: "Return upload confirmation"
```

Sources: [tests/models/publish_test.py]()

### Publishing a Model to Zenodo

To publish a model to Zenodo, you first need to create a publishable model package, then upload it:

1. **Create a publishable package**:
   ```python
   from asteroid.models import save_publishable
   
   # Prepare model configuration
   model_conf = model.serialize()
   model_conf.update(train_set.get_infos())
   
   # Save the publishable package
   save_publishable("publish_dir", model_conf, metrics={}, train_conf={})
   ```

2. **Upload to Zenodo**:
   ```python
   from asteroid.models import upload_publishable
   
   # Upload to Zenodo (requires an access token)
   zenodo, record = upload_publishable(
       "publish_dir",
       uploader="Your Name",
       affiliation="Your Institution",
       git_username="your-github-username"
   )
   ```

When uploading to Zenodo, the model is automatically tagged with `asteroid-models` to make it part of the Asteroid models community.

Sources: [tests/models/publish_test.py:18-56]()

## Consuming Pretrained Models

Asteroid makes it easy to use pretrained models from various sources:
- Hugging Face Model Hub
- Zenodo
- Direct URLs
- Local files

### Model Loading Architecture

```mermaid
classDiagram
    class BaseModel {
        +from_pretrained(pretrained_model_path_or_url)
        +load_state_dict(state_dict)
        +serialize()
    }
    
    class ConvTasNet {
        +from_pretrained(pretrained_model_path_or_url)
    }
    
    class DPRNNTasNet {
        +from_pretrained(pretrained_model_path_or_url)
    }
    
    class cached_download {
        +download_from_url(url)
        +download_from_hf_hub(model_id)
        +use_local_file(path)
    }
    
    BaseModel <|-- ConvTasNet
    BaseModel <|-- DPRNNTasNet
    BaseModel ..> cached_download : uses
```

Sources: [asteroid/utils/hub_utils.py:34-88](), [hubconf.py]()

### Loading Pretrained Models

There are two main ways to load pretrained models in Asteroid:

1. **Using the model's `from_pretrained` method**:
   ```python
   from asteroid.models import ConvTasNet
   
   # Load from Hugging Face Hub
   model = ConvTasNet.from_pretrained("julien-c/DPRNNTasNet-ks16_WHAM_sepclean")
   
   # Load from Zenodo (using model name in MODELS_URLS_HASHTABLE)
   model = ConvTasNet.from_pretrained("mpariente/ConvTasNet_WHAM!_sepclean")
   
   # Load from direct URL
   model = ConvTasNet.from_pretrained("https://zenodo.org/record/3862942/files/model.pth")
   
   # Load from local file
   model = ConvTasNet.from_pretrained("local/path/to/model.pth")
   ```

2. **Using PyTorch Hub**:
   ```python
   import torch
   
   # Load without pretrained weights (specify model parameters)
   model = torch.hub.load('asteroid-team/asteroid', 'conv_tasnet', n_src=2)
   
   # Load with pretrained weights
   model = torch.hub.load('asteroid-team/asteroid', 'conv_tasnet', 
                         'mpariente/ConvTasNet_WHAM!_sepclean')
   ```

Sources: [hubconf.py:33-57](), [asteroid/utils/hub_utils.py:34-88]()

## Model Identification and Resolution

When loading a pretrained model, Asteroid attempts to resolve the model identifier in the following order:

1. Check if it's a local file path
2. Check if it's a URL (starting with http:// or https://)
3. Check if it's a known model name in the `MODELS_URLS_HASHTABLE`
4. Try to find it on the Hugging Face Model Hub

```mermaid
flowchart TD
    A["cached_download(filename_or_url)"] --> B{"Is local file?"}
    B -->|Yes| C["Return local path"]
    B -->|No| D{"Is URL?"}
    D -->|Yes| E["Download from URL"]
    D -->|No| F{"In MODELS_URLS_HASHTABLE?"}
    F -->|Yes| G["Get URL from hashtable"]
    G --> E
    F -->|No| H["Try Hugging Face Hub"]
    H --> I{"Found on HF Hub?"}
    I -->|Yes| J["Download from HF Hub"]
    I -->|No| K["Error: Model not found"]
    E --> L["Cache and return path"]
    J --> C
```

Sources: [asteroid/utils/hub_utils.py:34-88]()

## Model Caching

Downloaded models are cached to avoid repeated downloads. The cache directory is determined by:

1. The environment variable `ASTEROID_CACHE` if set
2. Otherwise, defaults to `~/.cache/torch/asteroid`

This enables efficient reuse of pretrained models across different runs and projects.

Sources: [asteroid/utils/hub_utils.py:11-14](), [asteroid/utils/hub_utils.py:98-101]()

## Available Pretrained Models

Asteroid provides several ways to discover available pretrained models:

### Predefined Models

The `hub_utils.py` file contains a predefined list of models in the `MODELS_URLS_HASHTABLE` dictionary. These models are hosted on Zenodo and can be referenced by their identifiers.

```python
# Example models in MODELS_URLS_HASHTABLE
"mpariente/ConvTasNet_WHAM!_sepclean"
"mpariente/DPRNNTasNet_WHAM!_sepclean"
"Cosentino/ConvTasNet_LibriMix_sep_clean"
"r-sawata/XUMX_MUSDB18_music_separation"
```

Sources: [asteroid/utils/hub_utils.py:15-29]()

### Hugging Face Model Hub

You can list all models with the "asteroid" tag on the Hugging Face Model Hub:

```python
from asteroid.utils.hub_utils import model_list

# Get all models with "asteroid" tag (returns full metadata)
models = model_list()

# Get just the model identifiers
model_ids = model_list(name_only=True)
```

Sources: [asteroid/utils/hub_utils.py:104-115]()

## Integration with PyTorch Hub

Asteroid integrates with PyTorch Hub through the `hubconf.py` file at the root of the repository. This allows for easy loading of models directly through PyTorch's hub API:

```python
import torch

# List available models
available_models = torch.hub.list('asteroid-team/asteroid')

# Get help for a specific model
help_text = torch.hub.help('asteroid-team/asteroid', 'conv_tasnet')

# Load a model (without pretrained weights)
model = torch.hub.load('asteroid-team/asteroid', 'conv_tasnet', n_src=2)

# Load a model (with pretrained weights)
model = torch.hub.load('asteroid-team/asteroid', 'conv_tasnet', 
                      'mpariente/ConvTasNet_WHAM!_sepclean')
```

All model architectures supported by Asteroid are available through PyTorch Hub, including:
- ConvTasNet
- DPRNNTasNet
- LSTMTasNet
- DPTNet
- SuDORMRFNet
- SuDORMRFImprovedNet
- DeMask

Sources: [hubconf.py]()

## Common Use Cases

### Example: Loading a Model for Inference

```python
# Option 1: Direct model loading
from asteroid.models import ConvTasNet
model = ConvTasNet.from_pretrained("mpariente/ConvTasNet_WHAM!_sepclean")

# Option 2: PyTorch Hub
import torch
model = torch.hub.load('asteroid-team/asteroid', 'conv_tasnet', 
                      'mpariente/ConvTasNet_WHAM!_sepclean')

# Use the model for inference
import torch
# Load your audio (example)
mixture = torch.randn(1, 16000)  # Assuming 1 second of audio at 16kHz
# Separate sources
sources = model(mixture)
# sources.shape = (1, n_src, 16000)
```

### Example: Publishing Your Own Model

```python
from asteroid.models import save_publishable, upload_publishable

# After training your model
# ...

# Prepare model configuration
model_conf = model.serialize()
model_conf.update(train_set.get_infos())

# Save the publishable package
save_publishable("publish_dir", model_conf, metrics=my_metrics, train_conf=training_config)

# Upload to Zenodo (requires ZENODO_ACCESS_TOKEN environment variable)
zenodo, record = upload_publishable(
    "publish_dir",
    uploader="Your Name",
    affiliation="Your Institution",
    git_username="your-github-username"
)

print(f"Model published to Zenodo with DOI: {record.json()['doi']}")
```

Sources: [tests/models/publish_test.py:18-56]()

---

