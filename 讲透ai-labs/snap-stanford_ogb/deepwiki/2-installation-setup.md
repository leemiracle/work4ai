<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/ogb · page 2 Installation & Setup · fetched 2026-11-19 -->

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ogb/utils/url.py](ogb/utils/url.py)
- [ogb/version.py](ogb/version.py)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing the Open Graph Benchmark (OGB) library and setting up your environment to work with graph machine learning tasks. OGB is a collection of benchmark datasets, data loaders, and evaluators that facilitate research and development in graph machine learning. For an overview of OGB and its components, see [Overview](#1).

## System Requirements

Before installing OGB, ensure your system meets the following requirements:

| Requirement | Minimum Version |
|-------------|-----------------|
| Python      | 3.6 or higher   |
| PyTorch     | 1.6 or higher   |
| Graph Library | DGL ≥ 0.5.0 OR PyTorch Geometric ≥ 2.0.2 |

OGB also depends on the following Python packages, which will be automatically installed during the installation process:

```
numpy >= 1.16.0
pandas >= 0.24.0
scikit-learn >= 0.20.0
tqdm >= 4.29.0
six >= 1.12.0
urllib3 >= 1.24.0
outdated >= 0.2.0
joblib >= 1.3.2
```

Sources: [README.md:38-47](), [setup.py:29-39]()

## Installation Methods

OGB provides two installation methods: using pip (recommended) or installing from source.

```mermaid
flowchart TD
    A["Choose Installation Method"]
    A --> B["pip install (Recommended)"]
    A --> C["Install from Source"]
    
    B --> D["pip install ogb"]
    C --> E["git clone https://github.com/snap-stanford/ogb"]
    E --> F["cd ogb"]
    F --> G["pip install -e ."]
    
    D --> H["Verify Installation"]
    G --> H
    
    H --> I["python -c 'import ogb; print(ogb.__version__)'"]
    
    I --> J["Version Check"]
    J --> K["Up to date"]
    J --> L["Outdated - Update with pip install -U ogb"]
```

### Pip Installation (Recommended)

The simplest way to install OGB is through pip:

```bash
pip install ogb
```

To update an existing installation to the latest version:

```bash
pip install -U ogb
```

Sources: [README.md:49-58]()

### Installation from Source

Installing from source is recommended if you want to contribute to OGB or need the latest development version:

```bash
git clone https://github.com/snap-stanford/ogb
cd ogb
pip install -e .
```

The `-e` flag installs the package in "editable" mode, allowing you to modify the source code and have the changes take effect immediately.

Sources: [README.md:61-67]()

## Verification

After installation, you can verify that OGB is installed correctly and check its version with:

```bash
python -c "import ogb; print(ogb.__version__)"
```

The output should display the current version (1.3.6 as of the latest release). If you see an older version, consider updating with `pip install -U ogb`.

Sources: [README.md:54-58](), [ogb/version.py:5]()

## OGB Architecture and Dependencies

Understanding OGB's architecture and dependencies can help you troubleshoot installation issues and optimize your workflow.

```mermaid
graph TD
    subgraph "OGB Package"
        A["ogb"] --> B["graphproppred"]
        A --> C["nodeproppred"]
        A --> D["linkproppred"]
        A --> E["utils"]
        A --> F["version"]
    end
    
    subgraph "Framework Dependencies"
        G["PyTorch ≥ 1.6.0"] --> A
        H["DGL ≥ 0.5.0 OR\nPyTorch Geometric ≥ 2.0.2"] --> A
    end
    
    subgraph "Python Dependencies"
        I["numpy ≥ 1.16.0"] --> A
        J["pandas ≥ 0.24.0"] --> A
        K["scikit-learn ≥ 0.20.0"] --> A
        L["urllib3 ≥ 1.24.0"] --> A
        M["outdated ≥ 0.2.0"] --> F
        N["tqdm ≥ 4.29.0"] --> E
        O["six ≥ 1.12.0"] --> E
        P["joblib ≥ 1.3.2"] --> A
    end
```

The diagram above shows OGB's main components and their dependencies. OGB requires either DGL or PyTorch Geometric as the underlying graph neural network framework.

Sources: [setup.py:29-39](), [README.md:38-47](), [ogb/version.py:1-27]()

## Dataset Management After Installation

Once OGB is installed, it provides utilities for downloading and managing datasets. The following diagram illustrates the dataset workflow:

```mermaid
flowchart TD
    A["Initialize Dataset Object"] --> B{"Dataset exists locally?"}
    B -->|"No"| C["Download Dataset"]
    B -->|"Yes"| D["Load Dataset"]
    
    C --> E["Extract Dataset"]
    E --> F["Process Dataset"]
    F --> D
    
    D --> G["Train/Val/Test Splits"]
    
    subgraph "Download Process"
        C -->|"URL Request"| H["Check Size"]
        H -->|"Size > 1GB"| I["User Confirmation"]
        H -->|"Size < 1GB OR confirmed"| J["Download with Progress Bar"]
        I -->|"Yes"| J
        I -->|"No"| K["Abort"]
    end
```

The OGB data loaders automatically:
1. Check if a dataset exists locally
2. Download it if necessary (with progress indication)
3. Extract and process the dataset
4. Provide the dataset with standardized train/validation/test splits

Sources: [ogb/utils/url.py:11-89](), [README.md:71-85]()

## First Steps After Installation

After installing OGB, you can start using it to load datasets and evaluate models. Here's a minimal example using PyTorch Geometric:

```python
from ogb.graphproppred import PygGraphPropPredDataset, Evaluator
from torch_geometric.loader import DataLoader

# Download and process data at './dataset/ogbg_molhiv/'
dataset = PygGraphPropPredDataset(name='ogbg-molhiv')

split_idx = dataset.get_idx_split() 
train_loader = DataLoader(dataset[split_idx['train']], batch_size=32, shuffle=True)
valid_loader = DataLoader(dataset[split_idx['valid']], batch_size=32, shuffle=False)
test_loader = DataLoader(dataset[split_idx['test']], batch_size=32, shuffle=False)

# Example evaluation
evaluator = Evaluator(name='ogbg-molhiv')
# input_dict = {'y_true': y_true, 'y_pred': y_pred}  # Replace with your model's predictions
# result_dict = evaluator.eval(input_dict)  # Returns metrics like 'rocauc'
```

Sources: [README.md:70-99]()

## Troubleshooting Common Issues

### Version Compatibility
OGB includes an automatic version checker that alerts you if your installation is outdated. This check runs in a separate thread when you import OGB.

```mermaid
flowchart TD
    A["Import ogb module"] --> B["Start version check thread"]
    B --> C{"Is OGB outdated?"}
    C -->|"Yes"| D["Log warning with current and latest version"]
    C -->|"No"| E["No action needed"]
    C -->|"Error in check"| F["Silent exception handling"]
```

If you see a warning about an outdated version, update OGB with `pip install -U ogb`.

Sources: [ogb/version.py:7-27]()

### Large Dataset Downloads
For datasets larger than 1GB, OGB will prompt for confirmation before downloading. You can monitor the download progress with the built-in progress bar.

### Missing Dependencies
If you encounter import errors, ensure all required dependencies are installed. You can install all dependencies manually with:

```bash
pip install torch>=1.6.0 numpy>=1.16.0 pandas>=0.24.0 scikit-learn>=0.20.0 urllib3>=1.24.0 tqdm>=4.29.0 six>=1.12.0 outdated>=0.2.0 joblib>=1.3.2
```

Additionally, install either PyTorch Geometric or DGL:

```bash
# For PyTorch Geometric
pip install torch-geometric>=2.0.2

# For DGL
pip install dgl>=0.5.0
```

Sources: [setup.py:29-39](), [README.md:38-47]()

## Next Steps

After successfully installing OGB, you can:

1. Explore available datasets in the [Dataset System](#3)
2. Learn about evaluation metrics in the [Evaluation System](#4)
3. Study example models in [Example Models & Baselines](#5)

The OGB documentation and examples provide comprehensive resources for using the library effectively for graph machine learning tasks.

---

