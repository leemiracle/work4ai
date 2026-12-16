<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/disentanglement_lib · page 2 Installation and Setup · fetched 2026-11-24 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



This document provides detailed instructions for installing disentanglement_lib and setting up your environment to use the library. For information about using the library after installation, see [Core Concepts](#3) and [Command-Line Interface](#11).

## System Requirements

disentanglement_lib is designed to run on Linux systems with Python 3. While it may work on other platforms, the official support is for Linux environments such as Google Cloud Deep Learning VMs.

```mermaid
flowchart TD
    subgraph "System Requirements"
        OS["Linux OS"]
        PY["Python 3.x"]
        GPU["GPU (Optional)"]
    end
    
    OS --> INSTALL["Installation"]
    PY --> INSTALL
    GPU --> TFGPU["TensorFlow GPU"]
    TFGPU -.-> INSTALL
```

Sources: [README.md:17-18]()

## Installation Process

### Installing from GitHub

You can install disentanglement_lib directly from GitHub using pip:

1. Clone the repository:
   ```bash
   git clone https://github.com/google-research/disentanglement_lib.git
   ```

2. Navigate to the repository directory:
   ```bash
   cd disentanglement_lib
   ```

3. Install the package using pip:
   - For TensorFlow with GPU support:
     ```bash
     pip install .[tf_gpu]
     ```
   - For TensorFlow without GPU support:
     ```bash
     pip install .[tf]
     ```

```mermaid
flowchart TD
    subgraph "Installation Steps"
        CLONE["git clone repository"]
        CD["cd disentanglement_lib"]
        INSTALL["pip install .[tf_gpu/tf]"]
    end
    
    CLONE --> CD --> INSTALL
    INSTALL --> TEST["dlib_tests"]
```

Sources: [README.md:34-52](), [setup.py:50-70]()

### Dependencies

disentanglement_lib depends on the following packages, which are automatically installed when you install the library:

| Category | Packages |
|----------|----------|
| Core Libraries | future, gin-config, numpy, pandas, scipy, six |
| TensorFlow | tensorflow/tensorflow-gpu (v1.14), tensorflow_hub (≥0.2), tensorflow_probability (v0.7) |
| Data Processing | scikit-learn, imageio, pillow (≥5.0.0) |
| Visualization | matplotlib (≥1.5.2), seaborn |
| Utilities | simplejson |

```mermaid
flowchart TD
    subgraph "Dependencies Structure"
        CORE["Core Dependencies"]
        TF["TensorFlow Ecosystem"]
        VIZ["Visualization Tools"]
        DATA["Data Processing"]
    end
    
    CORE --> disentanglement_lib["disentanglement_lib"]
    TF --> disentanglement_lib
    VIZ --> disentanglement_lib
    DATA --> disentanglement_lib
    
    CORE --> GIN["gin-config"]
    CORE --> NP["numpy/pandas/scipy"]
    
    TF --> TFMain["tensorflow==1.14"]
    TF --> TFGPU["tensorflow-gpu==1.14"]
    TF --> TFHUB["tensorflow_hub>=0.2"]
    TF --> TFP["tensorflow_probability==0.7"]
    
    VIZ --> MPL["matplotlib>=1.5.2"]
    VIZ --> SNB["seaborn"]
    
    DATA --> SKL["scikit-learn"]
    DATA --> IMG["imageio"]
    DATA --> PIL["pillow>=5.0.0"]
```

Sources: [setup.py:50-70]()

### Verifying Installation

After installation, you can verify that everything works by running the test suite:

```bash
dlib_tests
```

This command will run all the tests included in the package to ensure that disentanglement_lib is properly installed and functioning.

Sources: [README.md:47-52]()

## Downloading Datasets

disentanglement_lib requires several datasets for training and evaluation. To download these datasets:

1. Navigate to the directory where you want to store the datasets:
   ```bash
   cd /path/to/data/directory
   ```

2. Download the data using the provided command-line tool:
   ```bash
   dlib_download_data
   ```

This will download all the required datasets (except for Shapes3D, which is not publicly released) to your current working directory.

```mermaid
flowchart TD
    subgraph "Datasets"
        DOWNLOAD["dlib_download_data"]
        DSPRITES["dSprites"]
        COLOR["Color-dSprites"]
        NOISY["Noisy-dSprites"]
        SCREAM["Scream-dSprites"]
        SMALLNORB["SmallNORB"]
        CARS3D["Cars3D"]
        MPI3D["MPI3D Toy"]
    end
    
    DOWNLOAD --> DSPRITES
    DOWNLOAD --> COLOR
    DOWNLOAD --> NOISY
    DOWNLOAD --> SCREAM
    DOWNLOAD --> SMALLNORB
    DOWNLOAD --> CARS3D
    DOWNLOAD --> MPI3D
    
    subgraph "Not Included"
        SHAPES3D["Shapes3D (not public)"]
    end
```

Sources: [README.md:54-68](), [README.md:214-218]()

## Setting Environment Variables

For convenience, it's recommended to set the environment variable `DISENTANGLEMENT_LIB_DATA` to point to your data directory:

1. Add the following line to your `.bashrc` file:
   ```bash
   export DISENTANGLEMENT_LIB_DATA=/path/to/your/data/directory
   ```

2. Reload your `.bashrc` file:
   ```bash
   source ~/.bashrc
   ```

If you don't set this environment variable, disentanglement_lib will look for the data in your current working directory.

```mermaid
flowchart LR
    subgraph "Environment Setup"
        ENV["DISENTANGLEMENT_LIB_DATA"]
        BASHRC[".bashrc file"]
        DATA["Data Directory"]
    end
    
    BASHRC -- "export" --> ENV
    ENV -- "points to" --> DATA
    
    subgraph "Library Components"
        LIB["disentanglement_lib"]
    end
    
    LIB -- "reads from" --> ENV
    ENV -- "fallback" --> CWD["Current Working Directory"]
```

Sources: [README.md:65-68]()

## Command-Line Tools

After installation, disentanglement_lib provides several command-line tools that you can use for various tasks. These tools are automatically added to your PATH during installation:

| Tool | Description |
|------|-------------|
| `dlib_download_data` | Downloads datasets |
| `dlib_tests` | Runs test suite |
| `dlib_train` | Trains disentanglement models |
| `dlib_postprocess` | Post-processes trained models |
| `dlib_evaluate` | Evaluates disentangled representations |
| `dlib_visualize_dataset` | Visualizes datasets |
| `dlib_visualize_model` | Visualizes trained models |
| `dlib_reproduce` | Reproduces experiments from papers |
| `dlib_aggregate_results` | Aggregates experimental results |
| `dlib_udr` | Runs Unsupervised Disentanglement Ranking |
| `dlib_train_semi_supervised` | Trains semi-supervised models |
| `dlib_train_weakly_supervised` | Trains weakly-supervised models |
| `dlib_reproduce_semi_supervised` | Reproduces semi-supervised experiments |
| `dlib_reproduce_weakly_supervised` | Reproduces weakly-supervised experiments |

```mermaid
flowchart LR
    subgraph "Command-Line Tools Architecture"
        SETUP["Installation"]
        SCRIPTS["bin/ directory"]
        PATH["System PATH"]
    end
    
    SETUP -- "installs" --> SCRIPTS
    SCRIPTS -- "added to" --> PATH
    
    subgraph "Available Commands"
        DATA["dlib_download_data"]
        TEST["dlib_tests"]
        TRAIN["dlib_train"]
        POST["dlib_postprocess"]
        EVAL["dlib_evaluate"]
        VIZ["dlib_visualize_*"]
        REP["dlib_reproduce*"]
        AGG["dlib_aggregate_results"]
        UDR["dlib_udr"]
    end
    
    PATH -- "provides access to" --> DATA
    PATH -- "provides access to" --> TEST
    PATH -- "provides access to" --> TRAIN
    PATH -- "provides access to" --> POST
    PATH -- "provides access to" --> EVAL
    PATH -- "provides access to" --> VIZ
    PATH -- "provides access to" --> REP
    PATH -- "provides access to" --> AGG
    PATH -- "provides access to" --> UDR
```

Sources: [setup.py:31-49]()

## Troubleshooting

### TensorFlow Version Compatibility

disentanglement_lib requires TensorFlow 1.14 and is not currently compatible with TensorFlow 2.x. Make sure you're installing the correct version as specified in the requirements.

### GPU Requirements

If you're using the GPU version (`pip install .[tf_gpu]`), ensure that:
- You have a compatible NVIDIA GPU
- You have installed the appropriate NVIDIA drivers
- You have installed CUDA and cuDNN compatible with TensorFlow 1.14

### Data Directory Issues

If the library can't find your datasets, check that:
1. You ran `dlib_download_data` successfully
2. Your `DISENTANGLEMENT_LIB_DATA` environment variable is correctly set
3. The data files exist in the expected directory

If you continue to experience issues with the installation or setup, consider checking the GitHub repository for known issues or creating a new issue.

Sources: [README.md:17-18](), [README.md:65-68](), [setup.py:67-70]()

---

