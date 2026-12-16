<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/knowledge-neurons · page 6 Installation and Setup · fetched 2026-11-18 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides instructions for installing and configuring the knowledge-neurons library, a tool for identifying and manipulating knowledge neurons in transformer models. For information about what knowledge neurons are and how they work, see [Core Concepts](#2).

## System Requirements

The knowledge-neurons library has the following requirements:

- Python versions: 3.6, 3.7, 3.8, 3.9, 3.10
- Operating systems: Cross-platform (Windows, macOS, Linux)

Sources:
- [setup.py:24-30]()

## Installation Methods

### Using pip (Recommended)

```bash
pip install knowledge-neurons
```

### From source (For development or latest updates)

```bash
git clone https://github.com/EleutherAI/knowledge-neurons.git
cd knowledge-neurons
pip install -e .
```

Sources:
- [setup.py:6-16]()

## Dependencies

The knowledge-neurons library relies on the following dependencies that will be automatically installed:

| Dependency | Purpose | Used by Components |
|------------|---------|-------------------|
| transformers | Access to transformer models and tokenizers | KnowledgeNeurons class |
| einops | Tensor manipulation utilities | Neuron analysis and manipulation |
| numpy | Numerical computation | Data processing and analysis |
| torch | Deep learning framework | Model operations and gradients |
| seaborn | Data visualization for results | Result analysis and plots |

### Dependency Flow Diagram

```mermaid
graph TD
    knpkg["knowledge-neurons package"]
    
    subgraph "Core Dependencies"
        tf["transformers"]
        eo["einops"]
        np["numpy"]
        pt["torch"]
        sb["seaborn"]
    end
    
    knpkg --> tf
    knpkg --> eo
    knpkg --> np
    knpkg --> pt
    knpkg --> sb
```

Sources:
- [setup.py:18-22]()
- [requirements.txt:1-5]()

## Package Structure

The following diagram illustrates the key components of the knowledge-neurons package that get installed:

```mermaid
graph TD
    knroot["knowledge-neurons (root package)"]
    knpkg["knowledge_neurons (module)"]
    
    knroot --> knpkg
    knroot --> setup["setup.py"]
    
    knpkg --> knpy["knowledge_neurons.py (main implementation)"]
    knpkg --> init["__init__.py (exports)"]
    knpkg --> datpy["data.py (dataset handling)"]
    knpkg --> patpy["patch.py (neuron patching)"]
```

Sources:
- Package structure inferred from repository overview

## Installation to Code Mapping

This diagram shows how the installed package components map to the core functionalities:

```mermaid
flowchart LR
    subgraph "Installation Process"
        pip["pip install knowledge-neurons"]
        setup["setup.py"]
    end
    
    subgraph "Imported Modules"
        kn_module["knowledge_neurons module"]
        KN["KnowledgeNeurons class"]
    end
    
    subgraph "Core Functionality"
        identify["get_scores()"]
        refine["get_refined_neurons()"]
        manipulate["suppress_knowledge()/enhance_knowledge()"]
    end
    
    pip --> setup
    setup --> kn_module
    kn_module --> KN
    KN --> identify
    KN --> refine
    KN --> manipulate
```

Sources:
- Installation flow based on package structure

## Verification and First Use

After installation, you can verify that the library is installed correctly by importing the main class:

```python
from knowledge_neurons import KnowledgeNeurons

# Initialize with a model (will download if not present)
kn = KnowledgeNeurons(model_name="bert-base-uncased")
```

### Installation to Usage Flow

```mermaid
flowchart LR
    install["pip install knowledge-neurons"]
    import["from knowledge_neurons import KnowledgeNeurons"]
    initialize["KnowledgeNeurons(model_name='bert-base-uncased')"]
    download["Download model (first time only)"]
    ready["Library ready for use"]
    
    install --> import
    import --> initialize
    initialize --> download
    download --> ready
```

Sources:
- Installation flow based on package usage pattern

## Common Setup Scenarios

### Basic Research Setup

For basic research with knowledge neurons:

```python
from knowledge_neurons import KnowledgeNeurons

# Initialize with default settings
kn = KnowledgeNeurons(model_name="bert-base-uncased")

# Example prompt and ground truth
prompt = "The capital of France is [MASK]."
ground_truth = "Paris"

# Find knowledge neurons
refined_neurons = kn.get_refined_neurons(
    prompts=[prompt], 
    ground_truth=ground_truth
)
```

### GPU Acceleration Setup

If you have a CUDA-compatible GPU:

```python
import torch
from knowledge_neurons import KnowledgeNeurons

# Check if CUDA is available
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Using device: {device}")

# Initialize with device specified
kn = KnowledgeNeurons(
    model_name="bert-base-uncased",
    device=device
)
```

## Installation Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Version conflicts | Create a virtual environment: `python -m venv kn_env` |
| Missing dependencies | Manually install: `pip install transformers einops numpy torch seaborn` |
| GPU not detected | Ensure proper CUDA installation and compatible PyTorch version |
| Model download fails | Check internet connection or manually download from Hugging Face |

### Virtual Environment Setup

Creating a dedicated virtual environment is recommended to avoid dependency conflicts:

```bash
# Create virtual environment
python -m venv knowledge_neurons_env

# Activate on Windows
knowledge_neurons_env\Scripts\activate

# Activate on macOS/Linux
source knowledge_neurons_env/bin/activate

# Install the package
pip install knowledge-neurons
```

Sources:
- Common Python package installation practices

## Model and Data Storage

When using the knowledge-neurons library, transformer models are downloaded from Hugging Face and cached locally. The default storage locations are:

- **Windows**: `C:\Users\username\.cache\huggingface\transformers`
- **Linux/macOS**: `~/.cache/huggingface/transformers`

If you want to use a custom cache directory, set the environment variable:

```bash
# Linux/macOS
export TRANSFORMERS_CACHE="/path/to/custom/directory"

# Windows (PowerShell)
$env:TRANSFORMERS_CACHE="C:\path\to\custom\directory"
```

Sources:
- Hugging Face Transformers library default behavior

---

