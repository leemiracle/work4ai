# Page: NNI Overview

# NNI Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/img/nni_arch_overview.png](docs/img/nni_arch_overview.png)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/experiment/overview.rst](docs/source/experiment/overview.rst)
- [docs/source/feature_engineering/overview.rst](docs/source/feature_engineering/overview.rst)
- [docs/source/hpo/hpo_benchmark.rst](docs/source/hpo/hpo_benchmark.rst)
- [docs/source/release.rst](docs/source/release.rst)
- [docs/source/sharings/efficientnet.rst](docs/source/sharings/efficientnet.rst)
- [docs/source/sharings/hpo_comparison.rst](docs/source/sharings/hpo_comparison.rst)
- [docs/source/sharings/nni_colab_support.rst](docs/source/sharings/nni_colab_support.rst)
- [docs/source/sharings/op_evo_examples.rst](docs/source/sharings/op_evo_examples.rst)
- [docs/source/sharings/rocksdb_examples.rst](docs/source/sharings/rocksdb_examples.rst)
- [docs/source/sharings/squad_evolution_examples.rst](docs/source/sharings/squad_evolution_examples.rst)
- [setup.py](setup.py)

</details>



Neural Network Intelligence (NNI) is an open-source automated machine learning toolkit designed to help researchers and engineers streamline the process of neural network optimization and deployment. NNI automates feature engineering, neural architecture search, hyperparameter tuning, and model compression while supporting multiple deep learning frameworks and training environments.

## System Architecture

The following diagram illustrates the high-level architecture of NNI:

```mermaid
graph TD
    User(User) --> |uses| CLI["nnictl CLI"]
    User --> |uses| WebUI["Web UI"]
    CLI --> |manages| NNIManager["NNI Manager"]
    WebUI --> |displays data from| NNIManager
    NNIManager --> |schedules| TS["Training Services"]
    TS --> |runs| Trials["Trial Jobs"]
    NNIManager <--> |communicates with| Tuner["Tuners/Assessors"]
    Tuner --> |suggests parameters| NNIManager
    Trials --> |report metrics| NNIManager
    
    subgraph "Core Components"
        NNIManager
        Tuner
        TS
    end
```

Sources: [README.md:1-48](https://github.com/microsoft/nni/blob/master/README.md)

### Core Components

1. **NNI Manager**: The central component orchestrating the entire experiment. It manages the experiment lifecycle, communicates with tuners/assessors, and schedules trials on training services.

2. **Tuners/Assessors**: Algorithms that explore the search space and provide parameter suggestions based on previous trial results. Tuners generate new configurations while assessors evaluate and filter them.

3. **Training Services**: Abstractions that execute trials on different environments, including local machines, remote servers, and cloud platforms.

4. **Trial Jobs**: Individual training runs with specific hyperparameter configurations or model architectures.

5. **Web UI**: A visual interface for monitoring experiments, visualizing results, and managing trials.

6. **Command Line Interface (nnictl)**: Command-line tools for managing experiments.

Sources: [README.md:42-131](https://github.com/microsoft/nni/blob/master/README.md)

## Experiment Lifecycle

```mermaid
flowchart LR
    subgraph "User Actions"
        Create["Create Experiment"]
        View["View Experiment"]
        Update["Update Experiment"]
        Resume["Resume Experiment"]
        Stop["Stop Experiment"]
    end
    
    subgraph "Experiment Lifecycle"
        Config["Experiment Config"]
        Manager["NNI Manager"]
        Trials["Trial Jobs"]
        Results["Results Collection"]
    end
    
    Create --> Config
    Config --> Manager
    Manager --> Trials
    Trials --> Results
    Results --> Manager
    
    View --> Manager
    Update --> Manager
    Resume --> Manager
    Stop --> Manager
```

Sources: [docs/source/experiment/overview.rst:1-14](https://github.com/microsoft/nni/blob/master/docs/source/experiment/overview.rst)

A typical NNI experiment follows this workflow:

1. **Experiment Creation**: The user provides a configuration file specifying the search space, tuner algorithm, training service, and trial code.

2. **Trial Execution**: The NNI Manager coordinates with tuners to generate parameter configurations and schedules trials on the specified training service.

3. **Result Collection**: Trials report metrics back to the NNI Manager, which forwards them to tuners to guide the search process.

4. **Visualization and Control**: Users can monitor progress, view results, and control the experiment through the Web UI or CLI.

## Key Features

NNI provides four main capabilities for machine learning automation:

### 1. Hyperparameter Optimization (HPO)

NNI supports a wide range of tuning algorithms for finding optimal hyperparameters:

| Category | Algorithms |
|----------|------------|
| Exhaustive search | Grid Search, Random |
| Heuristic search | Anneal, Evolution, Hyperband, PBT |
| Bayesian optimization | BOHB, DNGO, GP, Metis, SMAC, TPE |

Sources: [README.md:62-90](https://github.com/microsoft/nni/blob/master/README.md)

### 2. Neural Architecture Search (NAS)

For automating neural network design, NNI offers:

| Category | Strategies |
|----------|------------|
| Multi-trial | Grid Search, Random, Regularized Evolution, TPE, Policy-based RL |
| One-shot | DARTS, ENAS, FBNet, ProxylessNAS, SPOS |

Sources: [README.md:92-109](https://github.com/microsoft/nni/blob/master/README.md)

### 3. Model Compression

NNI includes tools for reducing model size and improving inference efficiency:

| Category | Techniques |
|----------|------------|
| Pruning | Level, L1 Norm, Taylor FO, Movement, AGP, Auto Compress |
| Quantization | Naive, QAT, LSQ, Observer, DoReFa, BNN |

Sources: [README.md:111-134](https://github.com/microsoft/nni/blob/master/README.md)

### 4. Feature Engineering

For tabular data, NNI provides feature selection methods:

- Gradient-based Feature Selector
- GBDT-based Feature Selector

Sources: [docs/source/feature_engineering/overview.rst:1-20](https://github.com/microsoft/nni/blob/master/docs/source/feature_engineering/overview.rst)

## Training Services

NNI abstracts the computation resources through various training services:

```mermaid
graph TD
    NNIManager["NNI Manager"] --> |dispatches trials to| TS["Training Services"]
    
    subgraph "Training Platforms"
        Local["Local Machine"]
        Remote["Remote SSH Servers"]
        AzureML["Azure Machine Learning"]
        Kubernetes["Kubernetes Cluster"]
        OpenPAI["OpenPAI Platform"]
    end
    
    TS --> Local
    TS --> Remote
    TS --> AzureML
    TS --> Kubernetes
    TS --> OpenPAI
```

Sources: [README.md:155-180](https://github.com/microsoft/nni/blob/master/README.md)

| Service Type | Description |
|--------------|-------------|
| Local | Run trials on the local machine |
| Remote | Run trials on remote SSH servers |
| Azure ML | Run trials on Azure Machine Learning |
| Kubernetes-based | Run trials on Kubernetes, OpenPAI, Kubeflow, etc. |
| Hybrid | Run trials across multiple training services |

## Supported Frameworks

NNI works with multiple machine learning frameworks:

| Framework | Support |
|-----------|---------|
| PyTorch | Full support for HPO, NAS, and Compression |
| TensorFlow | Full support for HPO, NAS, and Compression |
| Scikit-learn | Support for HPO |
| XGBoost | Support for HPO |
| LightGBM | Support for HPO |
| MXNet | Support for HPO |
| Caffe2 | Support for HPO |

Sources: [README.md:154-164](https://github.com/microsoft/nni/blob/master/README.md)

## Installation and Quick Start

Install NNI using pip:

```bash
pip install nni
```

A basic NNI experiment requires:

1. **Search space definition** (JSON format)
2. **Trial code** that uses NNI APIs to receive parameters and report results
3. **Experiment configuration** (YAML format)
4. **Launch command** using `nnictl create`

Sources: [setup.py:30-47](https://github.com/microsoft/nni/blob/master/setup.py), [README.md:30-41](https://github.com/microsoft/nni/blob/master/README.md)

## Web UI

NNI provides a comprehensive Web UI for experiment monitoring:

```mermaid
graph TD
    WebUI["Web UI"] --> Overview["Overview Dashboard"]
    WebUI --> Detail["Trial Details Page"]
    WebUI --> HyperParams["Hyperparameter Page"]
    WebUI --> Intermediate["Intermediate Results"]
    
    Overview --> TrialTable["Trial Table"]
    Overview --> MetricGraph["Metric Graphs"]
    Overview --> Status["Status Charts"]
    
    Detail --> Parameters["Trial Parameters"]
    Detail --> Metrics["Trial Metrics"]
    Detail --> Log["Trial Logs"]
```

The Web UI allows users to:
- Monitor experiment progress and results
- Compare different trials
- Analyze hyperparameter importance
- View intermediate metrics during training
- Manage trial execution (kill, modify, etc.)

Sources: [README.md:206](https://github.com/microsoft/nni/blob/master/README.md)

## Recent Developments

Recent major releases have focused on:

1. New Web UI with improved usability
2. Refactored NAS framework with enhanced debuggability and expressiveness
3. Improved model compression framework with support for multi-compression fusion
4. Enhanced training services with reduced latency and better fault tolerance

Sources: [docs/source/release.rst:8-127](https://github.com/microsoft/nni/blob/master/docs/source/release.rst)

## Resources and Community

NNI is an open-source project with active community development. Resources include:

- Documentation: https://nni.readthedocs.io/
- GitHub repository: https://github.com/microsoft/nni
- Examples and tutorials: Various quickstart guides for HPO, NAS, and compression
- Community discussions: GitHub issues and discussions

Sources: [README.md:208-227](https://github.com/microsoft/nni/blob/master/README.md)

---

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dependencies/recommended.txt](dependencies/recommended.txt)
- [dependencies/recommended_gpu.txt](dependencies/recommended_gpu.txt)
- [dependencies/recommended_gpu_legacy.txt](dependencies/recommended_gpu_legacy.txt)
- [dependencies/recommended_legacy.txt](dependencies/recommended_legacy.txt)
- [dependencies/required.txt](dependencies/required.txt)
- [docs/img/experiment_process.jpg](docs/img/experiment_process.jpg)
- [docs/source/compression/setting.rst](docs/source/compression/setting.rst)
- [examples/trials/sklearn/requirements.txt](examples/trials/sklearn/requirements.txt)
- [nni/compression/utils/deepspeed_config.py](nni/compression/utils/deepspeed_config.py)
- [nni/compression/utils/evaluator.py](nni/compression/utils/evaluator.py)
- [pipelines/templates/install-dependencies.yml](pipelines/templates/install-dependencies.yml)
- [setup.py](setup.py)

</details>



This guide provides detailed instructions for installing the Neural Network Intelligence (NNI) toolkit on various platforms. NNI is an automated machine learning toolkit designed for neural architecture search, hyperparameter tuning, model compression, and feature engineering.

## Overview

NNI can be installed through different methods depending on your needs:
- Pip installation (recommended for most users)
- Installation from source (for developers or customization)
- Docker-based installation (for containerized environments)

For information about deploying NNI in specialized environments like Kubernetes, see [Kubernetes Integration](#7.2).

```mermaid
flowchart TD
    start["Installation Options"]
    pip["Pip Installation"]
    source["From Source"]
    docker["Docker"]
    specialized["Specialized Environments"]
    
    start --> pip
    start --> source
    start --> docker
    start --> specialized
    
    pip --> standard["Standard\n(CPU Support)"]
    pip --> gpu["GPU Support\n(CUDA Dependencies)"]
    
    source --> dev["Development Mode\n(Editable Install)"]
    source --> build["Build & Install"]
    
    specialized --> k8s["Kubernetes"]
    specialized --> cloud["Cloud Platforms\n(Azure ML, etc.)"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px
```

Sources: [README.md:30-40](https://github.com/microsoft/nni/blob/master/README.md#L30-L40), [setup.py:14-27](https://github.com/microsoft/nni/blob/master/setup.py#L14-L27)

## System Requirements

### Python Version
NNI requires **Python 3.7 or later**.

### Operating Systems
NNI supports the following operating systems:
- Ubuntu/Debian
- macOS
- Windows
- CentOS

### Hardware Requirements
- **CPU installation**: No special requirements
- **GPU-accelerated features**: NVIDIA GPU with appropriate CUDA drivers

Sources: [setup.py:121](https://github.com/microsoft/nni/blob/master/setup.py#L121), [setup.py:103-109](https://github.com/microsoft/nni/blob/master/setup.py#L103-L109)

## Quick Installation

### Via Pip (Recommended)

For most users, the simplest installation method is using pip:

```bash
pip install nni
```

To update NNI to the latest version:

```bash
pip install --upgrade nni
```

Sources: [README.md:34-38](https://github.com/microsoft/nni/blob/master/README.md#L34-L38)

## Dependency Management

NNI manages dependencies in several categories:

```mermaid
flowchart TD
    nni["NNI Package"]
    required["Required Dependencies\n(Always Installed)"]
    recommended["Recommended Dependencies\n(Common Usage)"]
    extra["Extra Dependencies\n(Optional Features)"]
    gpu["GPU Dependencies\n(CUDA Support)"]
    
    nni --> required
    nni --> recommended
    nni --> extra
    nni --> gpu
    
    required --> base["Core Libraries\n(numpy, pandas, etc.)"]
    recommended --> frameworks["ML Frameworks\n(PyTorch, TensorFlow)"]
    extra --> fea["Feature-Specific\n(BOHB, SMAC, etc.)"]
    gpu --> cuda["CUDA-enabled\nML Frameworks"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px
```

Sources: [setup.py:122-131](https://github.com/microsoft/nni/blob/master/setup.py#L122-L131), [dependencies/required.txt](https://github.com/microsoft/nni/blob/master/dependencies/required.txt), [dependencies/recommended.txt](https://github.com/microsoft/nni/blob/master/dependencies/recommended.txt)

### Required Dependencies

NNI automatically installs required dependencies, which include:

- astor
- cloudpickle
- colorama
- json_tricks
- numpy
- pandas
- psutil
- scikit-learn
- scipy
- typing_extensions
- websockets

Sources: [dependencies/required.txt:1-24](https://github.com/microsoft/nni/blob/master/dependencies/required.txt#L1-L24)

### Recommended Dependencies

For full functionality, you may want to install recommended dependencies:

```bash
pip install -r dependencies/recommended.txt
```

These include popular ML frameworks like PyTorch, TensorFlow, and tools like LightGBM.

For GPU support (CUDA enabled):

```bash
pip install -r dependencies/recommended_gpu.txt
```

Sources: [dependencies/recommended.txt:1-24](https://github.com/microsoft/nni/blob/master/dependencies/recommended.txt#L1-L24), [dependencies/recommended_gpu.txt:1-26](https://github.com/microsoft/nni/blob/master/dependencies/recommended_gpu.txt#L1-L26)

### Optional Feature-Specific Dependencies

NNI offers optional tuners and features that require additional dependencies. Install them based on your needs:

```bash
# For Hyperopt-based tuners (TPE, Anneal)
pip install nni[Anneal]

# For SMAC tuner
pip install nni[SMAC]

# For BOHB tuner
pip install nni[BOHB]

# For PPO tuner
pip install nni[PPOTuner]

# For DNGO tuner
pip install nni[DNGO]

# For all optional tuners
pip install nni[all]
```

Sources: [setup.py:124-131](https://github.com/microsoft/nni/blob/master/setup.py#L124-L131)

## Installation from Source

Installing from source is recommended for developers or users who need the latest features.

### Clone the Repository

```bash
git clone https://github.com/microsoft/nni.git
cd nni
```

### Development Installation (Editable)

For development, install in editable mode:

```bash
# Install development dependencies
pip install -r dependencies/setup.txt
pip install -r dependencies/develop.txt

# Install NNI in development mode
python setup.py develop
```

### Build and Install

To build and install a non-editable package:

```bash
# Build TypeScript modules
python setup.py build_ts

# Install the package
python setup.py install
```

Sources: [setup.py:14-27](https://github.com/microsoft/nni/blob/master/setup.py#L14-L27), [setup.py:239-263](https://github.com/microsoft/nni/blob/master/setup.py#L239-L263)

## Platform-Specific Instructions

### Ubuntu/Debian

For some examples and features, you may need to install additional system packages:

```bash
sudo apt-get install swig3.0
sudo apt-get install libblas-dev liblapack-dev libatlas-base-dev gfortran
```

### Windows

On Windows, make sure you have installed:
1. Microsoft Visual C++ Build Tools
2. Microsoft Visual C++ Redistributable

For PyTorch and TensorFlow on Windows, refer to their official documentation for Windows-specific installation instructions.

### macOS

On macOS, some features might require installing dependencies via Homebrew:

```bash
brew install swig
```

Sources: [examples/trials/sklearn/requirements.txt:1-2](https://github.com/microsoft/nni/blob/master/examples/trials/sklearn/requirements.txt#L1-L2), [pipelines/templates/install-dependencies.yml:28-33](https://github.com/microsoft/nni/blob/master/pipelines/templates/install-dependencies.yml#L28-L33)

## Using PyTorch with CUDA Support

If you need to use NNI with CUDA-enabled PyTorch:

```bash
# For Linux/Windows with CUDA
pip install torch==2.0.0+cu117 torchvision==0.15.0+cu117 -f https://download.pytorch.org/whl/torch_stable.html

# For macOS (no CUDA support)
pip install torch==2.0.0 torchvision==0.15.0
```

Sources: [dependencies/recommended_gpu.txt:3-6](https://github.com/microsoft/nni/blob/master/dependencies/recommended_gpu.txt#L3-L6)

## Docker Installation

NNI provides Docker images for containerized environments. For detailed instructions on using NNI with Docker, see [Docker Deployment](#7.1).

## Verifying Installation

After installation, verify that NNI is properly installed:

```bash
nnictl --version
```

You can also run a simple example to ensure everything is working:

```bash
# Clone examples if you haven't already
git clone https://github.com/microsoft/nni.git
cd nni/examples/trials/mnist-pytorch

# Run a simple experiment
python3 -m nni.experiment.config.generator --config config.yml
```

## Uninstallation

To uninstall NNI:

```bash
pip uninstall nni
```

If you installed from source, you may want to clean up the build artifacts:

```bash
python setup.py clean --all
```

Sources: [setup.py:26-32](https://github.com/microsoft/nni/blob/master/setup.py#L26-L32), [setup.py:265-278](https://github.com/microsoft/nni/blob/master/setup.py#L265-L278)

## Troubleshooting

### Common Issues

#### Installation Fails with Dependency Errors

If you encounter dependency conflicts, try creating a new virtual environment:

```bash
python -m venv nni_env
source nni_env/bin/activate  # On Windows: nni_env\Scripts\activate
pip install nni
```

#### CUDA Compatibility Issues

For GPU support, ensure your CUDA drivers match the PyTorch/TensorFlow CUDA requirements:

1. Check your CUDA version: `nvidia-smi`
2. Install the matching PyTorch/TensorFlow version

#### TypeScript Build Errors

If you're installing from source and encounter TypeScript build errors:

```bash
# Clean existing build artifacts
python setup.py clean

# Rebuild TypeScript modules
python setup.py build_ts

# Reinstall
python setup.py install
```

### Getting Help

If you encounter issues not covered here:

1. Check the [GitHub issues](https://github.com/microsoft/nni/issues) for similar problems
2. Join the community discussions on [GitHub Discussions](https://github.com/microsoft/nni/discussions)
3. For usage questions, try [Stack Overflow](https://stackoverflow.com/questions/tagged/nni)

Sources: [README.md:219-227](https://github.com/microsoft/nni/blob/master/README.md#L219-L227)

## Next Steps

After installation, you may want to:
- Explore the [NNI Overview](#1) for key concepts
- Try out [Hyperparameter Optimization](#3.1) examples
- Learn about [Neural Architecture Search](#3.2)
- Experiment with [Model Compression](#3.3) techniques

Sources: [README.md:42-204](https://github.com/microsoft/nni/blob/master/README.md#L42-L204)

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/tuners/random_nas_tuner/random_nas_tuner.py](examples/tuners/random_nas_tuner/random_nas_tuner.py)
- [nni/experiment/config/base.py](nni/experiment/config/base.py)
- [nni/experiment/config/convert.py](nni/experiment/config/convert.py)
- [nni/experiment/config/experiment_config.py](nni/experiment/config/experiment_config.py)
- [nni/experiment/experiment.py](nni/experiment/experiment.py)
- [nni/experiment/launcher.py](nni/experiment/launcher.py)
- [nni/experiment/management.py](nni/experiment/management.py)
- [nni/runtime/log.py](nni/runtime/log.py)
- [nni/tools/nnictl/launcher.py](nni/tools/nnictl/launcher.py)
- [setup.py](setup.py)
- [test/ut/experiment/assets/trial_sklearn.py](test/ut/experiment/assets/trial_sklearn.py)
- [test/ut/experiment/test_config_base.py](test/ut/experiment/test_config_base.py)
- [test/ut/experiment/test_experiment.py](test/ut/experiment/test_experiment.py)

</details>



This page explains the fundamental concepts in Neural Network Intelligence (NNI), providing a clear understanding of how different components interact to enable automated machine learning experiments. For detailed implementation guides of specific features, please refer to [Feature Guides](#3).

## Overview of NNI's Core Concepts

NNI is an automated machine learning toolkit designed to help researchers and developers optimize neural networks through hyperparameter tuning, neural architecture search, and model compression. The toolkit is built around several key concepts that work together to automate the machine learning experimentation process.

### NNI Core Component Relationship

```mermaid
graph TD
    User("User") --> |creates| Experiment["Experiment"]
    Experiment --> |configures| Tuner["Tuner/Assessor"]
    Experiment --> |configures| TS["Training Service"]
    Experiment <--> |communicates with| Tuner
    Tuner --> |suggests parameters| Experiment
    Experiment --> |schedules| TS
    TS --> |runs| Trial["Trial Jobs"]
    Trial --> |reports metrics| TS
    TS --> |forwards metrics| Experiment
    Experiment --> |forwards metrics| Tuner
    User --> |monitors| WebUI["Web UI"]
    WebUI <--> |displays data from| Experiment
```

Sources: [nni/experiment/experiment.py:46-617](), [README.md:1-282]()

## Experiment

An experiment in NNI is a complete process of automated machine learning that coordinates all components to achieve the optimization goal. It serves as the central entity that manages the entire lifecycle from configuration to result analysis.

### Experiment Configuration

The experiment configuration defines all parameters needed to run an experiment, including:

- Search space definition
- Tuner/assessor settings
- Trial command and concurrency
- Training service configuration
- Resource allocation

Configuration can be specified either through a YAML file or programmatically using the Python API.

```python
# Example of experiment configuration through Python API
experiment = Experiment('local')
experiment.config.trial_command = 'python trial.py'
experiment.config.trial_code_directory = '.'
experiment.config.search_space = {...}
experiment.config.tuner.name = 'TPE'
experiment.config.trial_concurrency = 2
```

Sources: [nni/experiment/config/experiment_config.py:26-203](), [nni/experiment/experiment.py:46-105]()

### Experiment Lifecycle

```mermaid
flowchart TD
    Create["Create Experiment\nConfiguration"] --> Start["Start Experiment\nExperiment.start()"]
    Start --> Schedule["Schedule Trials\nbased on concurrency"]
    Schedule --> GetParams["Get Parameters\nfrom Tuner"]
    GetParams --> RunTrial["Run Trial Job"]
    RunTrial --> Report["Collect Results"]
    Report --> Tuner["Update Tuner"]
    Tuner --> More{"More Trials?"}
    More -->|"Yes"| GetParams
    More -->|"No"| End["End Experiment\nExperiment.stop()"]
    
    View["View Experiment\nExperiment.view()"] -.-> WebUI["Access Web UI\nthrough port"]
    Resume["Resume Experiment\nExperiment.resume()"] -.-> Start
```

Sources: [nni/experiment/experiment.py:140-236](), [nni/experiment/launcher.py:88-155]()

### Experiment Running Modes

NNI provides three running modes to control experiment lifecycle:

| Mode | Description | Usage Scenario |
|------|-------------|----------------|
| Background | Stop NNI manager when Python script exits; no NNI manager logs | Running in scripts |
| Foreground | Stop NNI manager when Python script exits; print NNI manager logs | Interactive debugging |
| Detach | NNI manager continues running after Python script exits | Long-running experiments |

Sources: [nni/experiment/experiment.py:30-44]()

## Trials

A trial is a single attempt within an experiment, using a specific set of hyperparameters or a specific neural network architecture. Trials are the basic units of experimentation in NNI.

### Trial Job Structure

```mermaid
graph TD
    subgraph "Trial Job"
        GetParams["Get Parameters\nnni.get_next_parameter()"] --> Training["Train Model\nwith Parameters"]
        Training --> Intermediate["Report Intermediate Results\nnni.report_intermediate_result()"]
        Intermediate --> Final["Report Final Result\nnni.report_final_result()"]
    end
    
    NNIManager["NNI Manager"] --> |provides parameters| GetParams
    Final --> |sends metrics| NNIManager
    Intermediate --> |sends metrics| NNIManager
```

Sources: [test/ut/experiment/assets/trial_sklearn.py:1-17]()

### Trial Job Lifecycle

```mermaid
stateDiagram-v2
    [*] --> WAITING: Trial created
    WAITING --> RUNNING: Resources allocated
    RUNNING --> SUCCEEDED: Completed successfully
    RUNNING --> FAILED: Error occurred
    RUNNING --> STOPPED: Manually stopped
    RUNNING --> EARLY_STOPPED: Stopped by assessor
    SUCCEEDED --> [*]
    FAILED --> [*]
    STOPPED --> [*]
    EARLY_STOPPED --> [*]
```

Sources: [nni/experiment/experiment.py:416-442]()

## Tuners and Assessors

Tuners and assessors are crucial components in NNI that guide the hyperparameter optimization process.

### Tuner

A tuner implements a search strategy to generate new hyperparameter configurations based on previous trial results. The tuner is responsible for:

1. Exploring the search space
2. Generating parameter configurations
3. Processing trial results to optimize future suggestions

```mermaid
flowchart TD
    subgraph "Tuner Workflow"
        Init["Initialize Tuner\nupdate_search_space()"] --> Generate["Generate Parameters\ngenerate_parameters()"]
        Generate --> RunTrial["Run Trial"]
        RunTrial --> Feedback["Receive Results\nreceive_trial_result()"]
        Feedback --> Update["Update Model"]
        Update --> Generate
    end
```

Sources: [examples/tuners/random_nas_tuner/random_nas_tuner.py:1-54](), [README.md:62-90]()

### Assessor

An assessor determines whether a trial should be early-stopped based on its intermediate results. This helps save computational resources by terminating trials that are unlikely to perform well.

### Built-in Tuners and Assessors

NNI provides various built-in tuning algorithms, including:

| Category | Algorithms |
|----------|------------|
| Exhaustive search | Grid Search, Random Search |
| Heuristic search | Anneal, Evolution, Hyperband, PBT |
| Bayesian optimization | BOHB, DNGO, GP, Metis, SMAC, TPE |

Sources: [README.md:62-90]()

## Training Services

Training services are responsible for executing trials on various platforms. They manage resource allocation, trial execution, and result collection.

### Supported Training Services

```mermaid
graph TD
    TS["Training Services"] --> Local["Local Machine"]
    TS --> Remote["Remote SSH Servers"]
    TS --> AML["Azure Machine Learning"]
    TS --> Kube["Kubernetes Based"]
    
    Kube --> OpenPAI["OpenPAI"]
    Kube --> Kubeflow["Kubeflow"]
    Kube --> FC["FrameworkController"]
    Kube --> AdaptDL["AdaptDL"]
    Kube --> PAIDLC["PAI DLC"]
    
    Local --> |runs trials on| LocalMachine["Single Machine\nCPU/GPU Resources"]
    Remote --> |runs trials on| RemoteServers["Multiple SSH-accessible\nServers"]
    AML --> |runs trials on| AzureCloud["Azure ML\nCloud Service"]
    OpenPAI --> |runs trials on| PAICluster["OpenPAI\nCluster"]
```

Sources: [README.md:154-180](), [nni/experiment/launcher.py:105-107]()

### Training Service Responsibilities

1. Start and stop trial jobs
2. Manage resources (CPU, GPU, memory)
3. Execute the trial command in the specified environment
4. Collect and return trial results and logs

## NNI Architecture

Understanding how these key concepts fit together in the overall NNI architecture:

```mermaid
graph TD
    subgraph "User Interface"
        CLI["nnictl CLI\n(Command Line Interface)"]
        WebUI["Web UI\n(Visualization & Control)"]
        API["Python API\n(Experiment Class)"]
    end
    
    subgraph "Core Components"
        NNIManager["NNI Manager\n(Experiment Coordinator)"]
        TunerAssessor["Tuners & Assessors\n(Optimization Algorithms)"]
        TrialDispatcher["Trial Dispatcher\n(Execution Coordinator)"]
    end
    
    subgraph "Training Infrastructure"
        TS["Training Services\n(Execution Environments)"]
        Trials["Trial Jobs\n(Model Training)"]
    end
    
    CLI --> NNIManager
    WebUI <--> NNIManager
    API --> NNIManager
    
    NNIManager <--> TunerAssessor
    NNIManager --> TrialDispatcher
    TrialDispatcher --> TS
    TS --> Trials
    Trials --> TS
    TS --> NNIManager
```

Sources: [nni/experiment/launcher.py:88-155](), [nni/experiment/experiment.py:46-617](), [nni/tools/nnictl/launcher.py:1-131]()

## How Components Interact

The interaction between components follows a specific pattern:

1. User creates an experiment through CLI, Python API, or WebUI
2. NNI Manager initializes the tuner and training service
3. Tuner generates hyperparameter configurations
4. NNI Manager schedules trials through the training service
5. Trials run on the specified platform and report metrics
6. Metrics flow back to the NNI Manager and tuner
7. Tuner uses results to generate new configurations
8. Process repeats until stopping criteria are met

This flow enables automated exploration of the hyperparameter space to find optimal configurations.

```mermaid
sequenceDiagram
    participant User
    participant Experiment as Experiment (Python API)
    participant NNIManager as NNI Manager
    participant Tuner
    participant TS as Training Service
    participant Trial
    
    User->>Experiment: create experiment
    Experiment->>NNIManager: start()
    NNIManager->>Tuner: initialize
    NNIManager->>TS: initialize
    
    loop Until max trials or duration
        NNIManager->>Tuner: request parameters
        Tuner->>NNIManager: provide parameters
        NNIManager->>TS: schedule trial
        TS->>Trial: run with parameters
        Trial-->>Trial: training process
        Trial->>TS: report metrics
        TS->>NNIManager: forward metrics
        NNIManager->>Tuner: update with metrics
    end
    
    User->>Experiment: stop()
    Experiment->>NNIManager: stop experiment
    NNIManager->>TS: stop trials
    NNIManager->>Tuner: stop
```

Sources: [nni/experiment/experiment.py:184-214](), [nni/experiment/launcher.py:88-155]()

## Summary

NNI's key concepts work together to create a powerful automated machine learning system:

- **Experiment**: Central coordinator that manages the entire process
- **Trial**: Individual training runs with specific configurations
- **Tuner/Assessor**: Algorithms that optimize parameter selection
- **Training Service**: Platforms where trials are executed

Understanding these core concepts provides a foundation for effectively using NNI to automate and optimize your machine learning experiments.

For more detailed information on using specific features, refer to the [Feature Guides](#3) section.

Sources: [README.md:42-204](), [nni/experiment/experiment.py:46-617]()

---

# Page: NNI Architecture

# NNI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nni/recoverable.py](nni/recoverable.py)
- [nni/runtime/command_channel/__init__.py](nni/runtime/command_channel/__init__.py)
- [nni/runtime/msg_dispatcher.py](nni/runtime/msg_dispatcher.py)
- [nni/tools/nnictl/legacy_launcher.py](nni/tools/nnictl/legacy_launcher.py)
- [nni/tuner.py](nni/tuner.py)
- [ts/nni_manager/.mocharc.json](ts/nni_manager/.mocharc.json)
- [ts/nni_manager/common/command_channel/http.ts](ts/nni_manager/common/command_channel/http.ts)
- [ts/nni_manager/common/command_channel/interface.ts](ts/nni_manager/common/command_channel/interface.ts)
- [ts/nni_manager/common/globals/arguments.ts](ts/nni_manager/common/globals/arguments.ts)
- [ts/nni_manager/common/globals/index.ts](ts/nni_manager/common/globals/index.ts)
- [ts/nni_manager/common/globals/rest.ts](ts/nni_manager/common/globals/rest.ts)
- [ts/nni_manager/common/globals/shutdown.ts](ts/nni_manager/common/globals/shutdown.ts)
- [ts/nni_manager/common/globals/unittest.ts](ts/nni_manager/common/globals/unittest.ts)
- [ts/nni_manager/common/log.ts](ts/nni_manager/common/log.ts)
- [ts/nni_manager/common/manager.ts](ts/nni_manager/common/manager.ts)
- [ts/nni_manager/common/shellUtils.ts](ts/nni_manager/common/shellUtils.ts)
- [ts/nni_manager/common/trial_keeper/main.ts](ts/nni_manager/common/trial_keeper/main.ts)
- [ts/nni_manager/common/utils.ts](ts/nni_manager/common/utils.ts)
- [ts/nni_manager/config/aml/amlUtil.py](ts/nni_manager/config/aml/amlUtil.py)
- [ts/nni_manager/core/nnimanager.ts](ts/nni_manager/core/nnimanager.ts)
- [ts/nni_manager/main.ts](ts/nni_manager/main.ts)
- [ts/nni_manager/package.json](ts/nni_manager/package.json)
- [ts/nni_manager/rest_server/index.ts](ts/nni_manager/rest_server/index.ts)
- [ts/nni_manager/rest_server/restHandler.ts](ts/nni_manager/rest_server/restHandler.ts)
- [ts/nni_manager/test/common/command_channel/http.test.ts](ts/nni_manager/test/common/command_channel/http.test.ts)
- [ts/nni_manager/test/common/command_channel/websocket.test.ts](ts/nni_manager/test/common/command_channel/websocket.test.ts)
- [ts/nni_manager/test/common/globals_arguments.test.ts](ts/nni_manager/test/common/globals_arguments.test.ts)
- [ts/nni_manager/test/common/globals_log_stream.test.ts](ts/nni_manager/test/common/globals_log_stream.test.ts)
- [ts/nni_manager/test/common/globals_shutdown.test.ts](ts/nni_manager/test/common/globals_shutdown.test.ts)
- [ts/nni_manager/test/common/logging.test.ts](ts/nni_manager/test/common/logging.test.ts)
- [ts/nni_manager/test/common/shell_utils.test.ts](ts/nni_manager/test/common/shell_utils.test.ts)
- [ts/nni_manager/test/core/nnimanager.test.ts](ts/nni_manager/test/core/nnimanager.test.ts)
- [ts/nni_manager/test/extensions/experimentManager.test.ts](ts/nni_manager/test/extensions/experimentManager.test.ts)
- [ts/nni_manager/test/mock/trainingService.ts](ts/nni_manager/test/mock/trainingService.ts)
- [ts/nni_manager/test/rest_server/nni_manager_handlers.test.ts](ts/nni_manager/test/rest_server/nni_manager_handlers.test.ts)
- [ts/nni_manager/test/rest_server/rest_server.test.ts](ts/nni_manager/test/rest_server/rest_server.test.ts)
- [ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts](ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts)
- [ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts](ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts)
- [ts/nni_manager/training_service/kubernetes/kubernetesJobRestServer.ts](ts/nni_manager/training_service/kubernetes/kubernetesJobRestServer.ts)
- [ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts](ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts)
- [ts/nni_manager/training_service/local/gpuScheduler.ts](ts/nni_manager/training_service/local/gpuScheduler.ts)
- [ts/nni_manager/training_service/local/localTrainingService.ts](ts/nni_manager/training_service/local/localTrainingService.ts)
- [ts/nni_manager/training_service/remote_machine/gpuScheduler.ts](ts/nni_manager/training_service/remote_machine/gpuScheduler.ts)
- [ts/nni_manager/training_service/reusable/aml/amlClient.ts](ts/nni_manager/training_service/reusable/aml/amlClient.ts)
- [ts/nni_manager/training_service/reusable/environments/amlEnvironmentService.ts](ts/nni_manager/training_service/reusable/environments/amlEnvironmentService.ts)
- [ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts](ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts)
- [ts/nni_manager/training_service/reusable/environments/localEnvironmentService.ts](ts/nni_manager/training_service/reusable/environments/localEnvironmentService.ts)
- [ts/nni_manager/training_service/reusable/environments/remoteEnvironmentService.ts](ts/nni_manager/training_service/reusable/environments/remoteEnvironmentService.ts)
- [ts/nni_manager/training_service/reusable/routerTrainingService.ts](ts/nni_manager/training_service/reusable/routerTrainingService.ts)
- [ts/nni_manager/training_service/reusable/trialDispatcher.ts](ts/nni_manager/training_service/reusable/trialDispatcher.ts)
- [ts/webui/package.json](ts/webui/package.json)
- [ts/webui/src/components/experiment/trialdetail/ChangeColumnComponent.tsx](ts/webui/src/components/experiment/trialdetail/ChangeColumnComponent.tsx)
- [ts/webui/src/components/experiment/trialdetail/table/tableFunction/CompareIndex.tsx](ts/webui/src/components/experiment/trialdetail/table/tableFunction/CompareIndex.tsx)
- [ts/webui/src/components/nav/slideNav/NNItabs.tsx](ts/webui/src/components/nav/slideNav/NNItabs.tsx)
- [ts/webui/src/index.tsx](ts/webui/src/index.tsx)
- [ts/webui/src/static/model/localStorage.ts](ts/webui/src/static/model/localStorage.ts)
- [ts/webui/src/static/model/searchspace.ts](ts/webui/src/static/model/searchspace.ts)
- [ts/webui/src/static/style/nav/slideNavBtns.scss](ts/webui/src/static/style/nav/slideNavBtns.scss)

</details>



This document provides a comprehensive overview of the architecture of Neural Network Intelligence (NNI), explaining how the system's components interact to enable automated machine learning experimentation. For detailed information on NNI features and usage, see [NNI Overview](#1), and for installation instructions, see [Installation Guide](#1.1).

## System Overview

NNI (Neural Network Intelligence) is an automated machine learning toolkit designed to help users automate feature engineering, neural architecture search, hyperparameter tuning, and model compression. The system uses a modular architecture that separates concerns between experiment management, hyperparameter tuning, and training execution.

```mermaid
graph TD
    User(["User"]) --> |"uses"| CLI["nnictl CLI"]
    User --> |"views"| WebUI["Web UI"]
    CLI --> |"manages"| NNIManager["NNI Manager"]
    WebUI --> |"REST API"| RestServer["REST Server"]
    RestServer --> |"forwards requests"| NNIManager
    NNIManager <--> |"command channel"| Tuner["Tuner/Assessor"]
    NNIManager --> |"submits jobs"| TrainingService["Training Service"]
    TrainingService --> |"executes"| Trials["Trial Jobs"]
    Trials --> |"report metrics"| NNIManager
    NNIManager --> |"stores data"| DataStore["Data Store"]
```

*System Architecture Overview*

Sources: [ts/nni_manager/core/nnimanager.ts:34-1403](). [ts/nni_manager/main.ts:1-87](). [ts/webui/src/index.tsx:1-41]().

## Core Components

### NNI Manager

The NNI Manager is the central controller that orchestrates the entire experiment lifecycle. It serves as the bridge between the user interface, tuning algorithms, and training platforms.

Key responsibilities:
- Managing experiment lifecycle (start, stop, resume)
- Communicating with tuners/assessors to get hyperparameter suggestions
- Scheduling and tracking trial jobs through training services
- Collecting metrics from trials and forwarding them to tuners
- Maintaining experiment state and configuration

The NNI Manager follows a state-driven approach, where the experiment transitions through various states: INITIALIZED → RUNNING → NO_MORE_TRIAL → DONE (or ERROR, STOPPED if terminated).

```mermaid
stateDiagram-v2
    [*] --> INITIALIZED: startExperiment
    INITIALIZED --> RUNNING: run
    RUNNING --> NO_MORE_TRIAL: maxTrialNum/Duration reached
    RUNNING --> TUNER_NO_MORE_TRIAL: tuner has no more suggestions
    NO_MORE_TRIAL --> DONE: all trials finished
    TUNER_NO_MORE_TRIAL --> DONE: all trials finished
    RUNNING --> STOPPING: stopExperiment
    STOPPING --> STOPPED: cleanUp completed
    RUNNING --> ERROR: error occurs
    NO_MORE_TRIAL --> ERROR: error occurs
    TUNER_NO_MORE_TRIAL --> ERROR: error occurs
```

*NNI Manager State Transitions*

Sources: [ts/nni_manager/core/nnimanager.ts:34-121](). [ts/nni_manager/core/nnimanager.ts:754-774]().

### Training Services

Training Services abstract the environments where trial jobs are executed. NNI supports multiple training platforms, including:

- **Local**: Runs trials on the local machine
- **Remote**: Executes trials on remote machines accessible via SSH
- **Kubeflow**: Deploys and manages trials on Kubernetes with Kubeflow
- **FrameworkController**: Uses FrameworkController on Kubernetes for trial management
- **AML (Azure Machine Learning)**: Leverages Azure ML for training
- **DLC (Deep Learning Container)**: Uses containerized environments

The Training Service is responsible for:
- Creating and managing execution environments
- Submitting trial jobs to the environments
- Monitoring trial job status and collecting results
- Cleaning up resources after trial completion

```mermaid
graph TD
    TrainingService["TrainingService Interface"] --> LocalTS["LocalTrainingService"]
    TrainingService --> RemoteTS["RemoteEnvironmentService"]
    TrainingService --> KubeflowTS["KubeflowTrainingService"]
    TrainingService --> FrameworkTS["FrameworkControllerTrainingService"]
    TrainingService --> AMLTS["AMLEnvironmentService"]
    TrainingService --> RouterTS["RouterTrainingService"]
    RouterTS --> TrialDispatcher["TrialDispatcher"]
    
    TrialDispatcher --> EnvironmentService["EnvironmentService"]
    EnvironmentService --> LocalEnv["LocalEnvironmentService"]
    EnvironmentService --> RemoteEnv["RemoteEnvironmentService"]
    EnvironmentService --> KubeflowEnv["KubeflowEnvironmentService"]
    EnvironmentService --> FCEnv["FrameworkControllerEnvironmentService"]
    EnvironmentService --> AMLEnv["AMLEnvironmentService"]
```

*Training Service Architecture*

Sources: [ts/nni_manager/training_service/local/localTrainingService.ts:36-498](). [ts/nni_manager/training_service/reusable/environments/remoteEnvironmentService.ts:19-300](). [ts/nni_manager/training_service/reusable/trialDispatcher.ts:38-1125](). [ts/nni_manager/training_service/reusable/routerTrainingService.ts:18-129](). [ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts:31-456](). [ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts:36-499](). [ts/nni_manager/training_service/reusable/environments/amlEnvironmentService.ts:21-132]().

### Trial Dispatcher

The Trial Dispatcher is a key component used in the reusable Training Service architecture. It:
- Manages allocation of environments to trials
- Schedules trials based on resource availability
- Handles GPU resource management for GPU-enabled trials
- Provides communication between the trials and the NNI Manager

```mermaid
graph TD
    NNIManager["NNI Manager"] --> |"submits trial"| TrialDispatcher["Trial Dispatcher"]
    TrialDispatcher --> |"allocates environment"| EnvService["Environment Service"]
    TrialDispatcher --> |"schedules GPUs"| GPUScheduler["GPU Scheduler"]
    EnvService --> |"manages"| Environments["Environments"]
    TrialDispatcher --> |"stores code"| StorageService["Storage Service"]
    TrialDispatcher <--> |"commands"| CommandChannel["Command Channel"]
    Environments <--> |"communicates"| CommandChannel
```

*Trial Dispatcher Architecture*

Sources: [ts/nni_manager/training_service/reusable/trialDispatcher.ts:38-1125](). [ts/nni_manager/training_service/reusable/environment.ts]().

### Communication Channels

NNI uses different communication channels between components:

1. **REST API**: Used between Web UI and NNI Manager
2. **Command Channel**: Used between NNI Manager and Tuner/Assessor
3. **Training Platform-specific channels**: Used between Training Service and Trial Jobs

The Command Channel is particularly important as it carries:
- Hyperparameter suggestions from Tuner to NNI Manager
- Trial metrics from NNI Manager to Tuner
- Control commands for experiment management

```mermaid
sequenceDiagram
    participant User
    participant WebUI
    participant NNIManager
    participant Tuner
    participant TrainingService
    participant Trial
    
    User->>WebUI: Start experiment
    WebUI->>NNIManager: REST API: create experiment
    NNIManager->>Tuner: Initialize with search space
    Tuner-->>NNIManager: Initialized
    NNIManager->>Tuner: Request trial parameters
    Tuner-->>NNIManager: Return parameters
    NNIManager->>TrainingService: Submit trial job
    TrainingService->>Trial: Launch trial
    Trial-->>NNIManager: Report metrics
    NNIManager->>Tuner: Forward metrics
    Tuner->>NNIManager: Generate next parameters
```

*Communication Flow in NNI*

Sources: [ts/nni_manager/core/nnimanager.ts:784-793](). [ts/nni_manager/core/ipcInterface.ts](). [ts/nni_manager/core/commands.ts]().

### Data Store

The Data Store is responsible for persisting experiment data, including:
- Experiment profiles and configurations
- Trial job details and status
- Trial metrics (intermediate and final)
- Event logs

NNI uses SQLite as its default database to store this information.

Sources: [ts/nni_manager/common/datastore.ts](). [ts/nni_manager/core/nniDataStore.ts](). [ts/nni_manager/core/sqlDatabase.ts]().

### Web UI and REST Server

The Web UI provides a graphical interface for:
- Monitoring experiment progress
- Visualizing trial results and metrics
- Managing experiment lifecycle (stopping trials, etc.)

The REST Server provides API endpoints for the Web UI and CLI to interact with the NNI Manager.

```mermaid
graph TD
    WebUI["Web UI"] --> |"API requests"| RestServer["REST Server"]
    RestServer --> |"route requests"| RestHandler["REST Handler"]
    RestHandler --> |"experiment management"| NNIManager["NNI Manager"]
    RestHandler --> |"experiment data"| DataStore["Data Store"]
    RestHandler --> |"tensorboard management"| TensorboardManager["Tensorboard Manager"]
```

*Web UI and REST Server Architecture*

Sources: [ts/nni_manager/rest_server/index.ts:35-174](). [ts/nni_manager/rest_server/restHandler.ts:24-405](). [ts/webui/src/index.tsx:1-41]().

## Initialization and Execution Flow

When an experiment starts, the system follows this initialization sequence:

1. **nnictl/launcher.py**: The experiment is created via CLI
2. **main.ts**: Initializes core NNI components:
   - Creates REST server
   - Binds dependency injection for core services
   - Initializes DataStore
   - Registers REST API routes
   - Initializes experiment manager

3. **NNIManager.startExperiment**: 
   - Creates experiment profile
   - Initializes TrainingService
   - Sets up Tuner and creates command channel
   - Transitions to RUNNING state
   - Starts management loops

```mermaid
graph TD
    Start["Start (main.ts)"] --> InitREST["Initialize REST Server"]
    InitREST --> BindDeps["Bind Dependencies\n(Database, DataStore, Manager)"]
    BindDeps --> InitDS["Initialize DataStore"]
    InitDS --> RegisterAPI["Register REST API Routes"]
    RegisterAPI --> InitExpMgr["Initialize Experiments Manager"]
    InitExpMgr --> StartExp["Start Experiment"]
    
    StartExp --> CreateProfile["Create Experiment Profile"]
    CreateProfile --> InitTS["Initialize Training Service"]
    InitTS --> SetupTuner["Setup Tuner"]
    SetupTuner --> StartRun["Start Run Loops"]
    
    StartRun --> UpdateDuration["Update Experiment Duration"]
    StartRun --> PingDispatcher["Ping Dispatcher"]
    StartRun --> ManageTrials["Manage Trials"]
    StartRun --> TrainingServiceRun["Run Training Service"]
```

*NNI Initialization Flow*

Sources: [ts/nni_manager/main.ts:42-82](). [ts/nni_manager/core/nnimanager.ts:207-236](). [ts/nni_manager/core/nnimanager.ts:754-774]().

## Trial Lifecycle

Each trial in NNI follows a specific lifecycle:

1. **Creation**: NNI Manager requests parameters from Tuner
2. **Submission**: Trial job is submitted to Training Service
3. **Execution**: Training Service runs the trial on the target platform
4. **Monitoring**: Trial status is tracked and metrics are collected
5. **Completion**: Trial finishes (success, failure, or cancellation)
6. **Cleanup**: Resources are released

```mermaid
stateDiagram-v2
    [*] --> WAITING: submitTrialJob
    WAITING --> RUNNING: TrainingService executes
    RUNNING --> SUCCEEDED: Trial completes successfully
    RUNNING --> FAILED: Trial fails
    RUNNING --> USER_CANCELED: User cancels
    RUNNING --> SYS_CANCELED: System cancels
    RUNNING --> EARLY_STOPPED: Assessor stops
```

*Trial Job State Transitions*

Sources: [ts/nni_manager/core/nnimanager.ts:607-662](). [ts/nni_manager/training_service/reusable/trialDispatcher.ts:161-296]().

## Component Interactions

Let's examine how the components interact during a typical experiment:

1. **Experiment Creation**:
   - User configures experiment through CLI or Web UI
   - NNI Manager initializes components
   - NNI Manager sets up Tuner with search space

2. **Trial Execution Cycle**:
   - NNI Manager requests parameters from Tuner
   - NNI Manager submits trial job to Training Service
   - Training Service launches trial job in target environment
   - Trial reports metrics back to NNI Manager
   - NNI Manager forwards metrics to Tuner/Assessor
   - Tuner generates next set of parameters

3. **Experiment Completion**:
   - When stopping criteria are met (max trials, max duration), NNI Manager stops requesting new trials
   - NNI Manager waits for running trials to complete
   - NNI Manager transitions to DONE state
   - Resources are cleaned up

```mermaid
graph TB
    User["User"] -->|"Configure Experiment"| NNIManager["NNI Manager"]
    
    subgraph "NNI Core"
        NNIManager -->|"Initialize"| Tuner["Tuner"]
        NNIManager -->|"Request Parameters"| Tuner
        Tuner -->|"Generate Parameters"| NNIManager
        NNIManager -->|"Submit Trial"| TrainingService["Training Service"]
        TrainingService -->|"Launch Trial"| TrialJob["Trial Job"]
        TrialJob -->|"Report Metrics"| NNIManager
        NNIManager -->|"Forward Metrics"| Tuner
    end
    
    NNIManager -->|"Store Data"| DataStore["Data Store"]
    NNIManager <-->|"REST API"| WebUI["Web UI"]
```

*Component Interactions in NNI*

Sources: [ts/nni_manager/core/nnimanager.ts:664-746](). [nni/runtime/msg_dispatcher.py:70-256]().

## Extensibility

NNI's architecture is designed for extensibility. Users can extend:

1. **Tuners/Assessors**: Implement custom algorithms for hyperparameter tuning
2. **Training Services**: Support new execution environments
3. **Trial Code**: Implement custom training logic with NNI SDK

The system uses dependency injection to swap implementations, making it easy to extend.

Sources: [ts/nni_manager/common/ioc_shim.ts](). [ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts:13-39]().

## Conclusion

NNI's architecture follows a modular design that separates concerns between experiment management, hyperparameter optimization, and trial execution. This design enables flexibility and extensibility, allowing NNI to support various tuning algorithms and training platforms.

Key architectural principles include:
- Clear separation of responsibilities between components
- Pluggable architecture for extensibility
- Event-driven communication between components
- Platform abstraction through the Training Service interface

For more details about specific components, refer to:
- [NNI Manager](#2.1)
- [Training Services](#2.2)
- [Web UI](#2.3)
- [Command Line Interface](#2.4)

---

# Page: NNI Manager

# NNI Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tuners/ga_customer_tuner/customer_tuner.py](examples/tuners/ga_customer_tuner/customer_tuner.py)
- [examples/tuners/weight_sharing/ga_customer_tuner/customer_tuner.py](examples/tuners/weight_sharing/ga_customer_tuner/customer_tuner.py)
- [nni/runtime/command_channel/__init__.py](nni/runtime/command_channel/__init__.py)
- [nni/tools/nnictl/legacy_launcher.py](nni/tools/nnictl/legacy_launcher.py)
- [ts/nni_manager/common/command_channel/http.ts](ts/nni_manager/common/command_channel/http.ts)
- [ts/nni_manager/common/command_channel/interface.ts](ts/nni_manager/common/command_channel/interface.ts)
- [ts/nni_manager/common/globals/arguments.ts](ts/nni_manager/common/globals/arguments.ts)
- [ts/nni_manager/common/globals/index.ts](ts/nni_manager/common/globals/index.ts)
- [ts/nni_manager/common/globals/rest.ts](ts/nni_manager/common/globals/rest.ts)
- [ts/nni_manager/common/globals/shutdown.ts](ts/nni_manager/common/globals/shutdown.ts)
- [ts/nni_manager/common/globals/unittest.ts](ts/nni_manager/common/globals/unittest.ts)
- [ts/nni_manager/common/log.ts](ts/nni_manager/common/log.ts)
- [ts/nni_manager/common/manager.ts](ts/nni_manager/common/manager.ts)
- [ts/nni_manager/common/trial_keeper/main.ts](ts/nni_manager/common/trial_keeper/main.ts)
- [ts/nni_manager/common/utils.ts](ts/nni_manager/common/utils.ts)
- [ts/nni_manager/core/nnimanager.ts](ts/nni_manager/core/nnimanager.ts)
- [ts/nni_manager/main.ts](ts/nni_manager/main.ts)
- [ts/nni_manager/rest_server/index.ts](ts/nni_manager/rest_server/index.ts)
- [ts/nni_manager/rest_server/restHandler.ts](ts/nni_manager/rest_server/restHandler.ts)
- [ts/nni_manager/test/common/command_channel/http.test.ts](ts/nni_manager/test/common/command_channel/http.test.ts)
- [ts/nni_manager/test/common/command_channel/websocket.test.ts](ts/nni_manager/test/common/command_channel/websocket.test.ts)
- [ts/nni_manager/test/common/globals_arguments.test.ts](ts/nni_manager/test/common/globals_arguments.test.ts)
- [ts/nni_manager/test/common/globals_log_stream.test.ts](ts/nni_manager/test/common/globals_log_stream.test.ts)
- [ts/nni_manager/test/common/globals_shutdown.test.ts](ts/nni_manager/test/common/globals_shutdown.test.ts)
- [ts/nni_manager/test/common/logging.test.ts](ts/nni_manager/test/common/logging.test.ts)
- [ts/nni_manager/test/rest_server/nni_manager_handlers.test.ts](ts/nni_manager/test/rest_server/nni_manager_handlers.test.ts)
- [ts/nni_manager/test/rest_server/rest_server.test.ts](ts/nni_manager/test/rest_server/rest_server.test.ts)

</details>



NNI Manager is the central orchestrating component of the Neural Network Intelligence (NNI) toolkit. It coordinates experiment lifecycle, manages trial jobs, communicates with tuners for hyperparameter suggestions, and provides interfaces for the Web UI and CLI. For information about NNI's overall architecture, see [NNI Architecture](#2).

## Purpose and Responsibilities

The NNI Manager serves as the core execution engine with the following responsibilities:

- Managing experiment configurations and profiles
- Coordinating with tuners/assessors to get hyperparameter suggestions
- Submitting and monitoring trial jobs to various training services
- Collecting and reporting metrics from trials
- Providing API endpoints for Web UI and CLI interaction
- Storing experiment data for persistence and recovery

## Architecture Overview

The NNI Manager sits at the center of the NNI system architecture, connecting users, tuners, and training services.

```mermaid
graph TD
    User["User"] -->|"uses"| CLI["nnictl CLI"]
    User -->|"uses"| WebUI["Web UI"]
    CLI -->|"manages"| NNIManager["NNI Manager"]
    WebUI -->|"displays data from"| NNIManager
    
    subgraph "NNI Manager Components"
        Core["NNIManager class"]
        RestHandler["RestHandler"]
        Dispatcher["IpcInterface Dispatcher"]
        DataStore["DataStore"]
        
        Core -->|"stores/loads data"| DataStore
        Core -->|"sends commands"| Dispatcher
        RestHandler -->|"forwards requests"| Core
    end
    
    NNIManager -->|"submits trials"| TS["Training Services"]
    TS -->|"runs"| Trials["Trial Jobs"]
    NNIManager <-->|"communicates with"| Tuner["Tuners/Assessors"]
    
    Trials -->|"report metrics"| NNIManager
    Tuner -->|"suggests parameters"| NNIManager
```

Sources: [ts/nni_manager/core/nnimanager.ts:34-77](), [ts/nni_manager/main.ts:40-63]()

## Core Components

### NNIManager Class

The `NNIManager` class implements the `Manager` interface and serves as the primary orchestrator for experiments. It maintains the state of experiments, manages trial jobs, and coordinates communication between tuners and training services.

```mermaid
classDiagram
    class Manager {
        <<interface>>
        +startExperiment(experimentConfig): Promise~string~
        +resumeExperiment(readonly): Promise~void~
        +getExperimentProfile(): Promise~ExperimentProfile~
        +updateExperimentProfile(profile, updateType): Promise~void~
        +importData(data): Promise~void~
        +getImportedData(): Promise~string[]~
        +exportData(): Promise~string~
        +addCustomizedTrialJob(hyperParams): Promise~number~
        +cancelTrialJobByUser(trialJobId): Promise~void~
        +listTrialJobs(status): Promise~TrialJobInfo[]~
        +getTrialJob(trialJobId): Promise~TrialJobInfo~
        +getMetricData(trialJobId, metricType): Promise~MetricDataRecord[]~
    }
    
    class NNIManager {
        -trainingService: TrainingService
        -dispatcher: IpcInterface
        -experimentProfile: ExperimentProfile
        -status: NNIManagerStatus
        -waitingTrials: TrialJobApplicationForm[]
        -trialJobs: Map~string, TrialJobDetail~
        -dataStore: DataStore
        +startExperiment(config): Promise~string~
        +resumeExperiment(readonly): Promise~void~
        +stopExperiment(): Promise~void~
        +run(): Promise~void~
        -requestTrialJobs(jobNum): void
        -manageTrials(): Promise~void~
        -setupTuner(): Promise~void~
    }
    
    Manager <|.. NNIManager
```

Sources: [ts/nni_manager/core/nnimanager.ts:34-77](), [ts/nni_manager/common/manager.ts:36-64]()

### Key State and Data Structures

The NNI Manager maintains several important data structures:

- **experimentProfile**: Contains experiment configuration, ID, start time, and other metadata
- **trialJobs**: A map of all trial jobs with their details and status
- **waitingTrials**: Queue of trials waiting to be submitted
- **status**: Current state of the experiment (RUNNING, STOPPED, etc.)

Sources: [ts/nni_manager/core/nnimanager.ts:34-77]()

### Communication Components

- **IpcInterface (Dispatcher)**: Facilitates communication with tuners/assessors
- **REST Interface**: Provides API endpoints for Web UI and CLI
- **Training Service Interface**: Abstracts interaction with different training environments

Sources: [ts/nni_manager/core/ipcInterface.ts](), [ts/nni_manager/rest_server/restHandler.ts:24-85]()

## Experiment Lifecycle

The NNI Manager controls the entire experiment lifecycle from start to completion.

```mermaid
sequenceDiagram
    participant User
    participant REST as "REST Server"
    participant NNIMgr as "NNI Manager"
    participant Tuner
    participant TS as "Training Service"
    
    User->>REST: POST /experiment
    REST->>NNIMgr: startExperiment(config)
    Note over NNIMgr: Create experiment profile
    NNIMgr->>TS: initTrainingService(config)
    NNIMgr->>NNIMgr: setupTuner(command)
    NNIMgr->>Tuner: INITIALIZE command
    
    par
        NNIMgr->>NNIMgr: periodicallyUpdateExecDuration()
        NNIMgr->>NNIMgr: pingDispatcher()
        NNIMgr->>TS: run()
        NNIMgr->>NNIMgr: manageTrials()
    end
    
    loop Trial Management
        NNIMgr->>Tuner: REQUEST_TRIAL_JOBS
        Tuner-->>NNIMgr: NEW_TRIAL_JOB
        NNIMgr->>TS: submitTrialJob(form)
        TS-->>NNIMgr: trial metrics
        NNIMgr->>Tuner: REPORT_METRIC_DATA
        
        alt Experiment end conditions met
            NNIMgr->>NNIMgr: setStatus('NO_MORE_TRIAL')
            NNIMgr->>NNIMgr: setStatus('DONE')
        end
    end
    
    User->>REST: DELETE /experiment
    REST->>NNIMgr: stopExperiment()
    NNIMgr->>Tuner: TERMINATE
    NNIMgr->>TS: cancelTrialJobs
    NNIMgr->>TS: cleanUp()
    NNIMgr->>NNIMgr: setStatus('STOPPED')
    NNIMgr->>DataStore: close()
```

Sources: [ts/nni_manager/core/nnimanager.ts:206-238](), [ts/nni_manager/core/nnimanager.ts:333-394](), [ts/nni_manager/core/nnimanager.ts:754-773]()

### Starting an Experiment

When `startExperiment` is called, the NNI Manager:

1. Creates an experiment profile with unique ID and configuration
2. Initializes the appropriate training service
3. Sets up the tuner/assessor process
4. Starts four concurrent processes:
   - Periodically updating experiment duration
   - Sending heartbeat pings to the tuner
   - Running the training service
   - Managing trial jobs

Sources: [ts/nni_manager/core/nnimanager.ts:206-238](), [ts/nni_manager/core/nnimanager.ts:754-773]()

### Managing Trial Jobs

The core of the NNI Manager's responsibilities is trial job management, handled by the `manageTrials` method:

1. Checks if trials have exceeded maximum duration and stops them if needed
2. Updates status of all running trial jobs
3. Requests new trial parameters from the tuner based on available concurrency
4. Submits new trials to the training service
5. Processes trial completions and reports results to the tuner

Sources: [ts/nni_manager/core/nnimanager.ts:664-745]()

### Stopping an Experiment

When stopping an experiment, the NNI Manager:

1. Sets status to "STOPPING"
2. Sends TERMINATE command to the tuner
3. Terminates the tuner process
4. Cancels all running trial jobs
5. Cleans up training service resources
6. Updates the experiment profile with end time
7. Sets status to "STOPPED"

Sources: [ts/nni_manager/core/nnimanager.ts:333-394]()

## Communication Mechanisms

### Tuner Communication

The NNI Manager communicates with tuners/assessors through a dispatcher:

```mermaid
graph LR
    NNIManager["NNI Manager"] -->|"sends commands"| Dispatcher["IpcInterface Dispatcher"]
    Dispatcher <-->|"WebSocket"| Tuner["Tuner/Assessor"]
    
    subgraph "Commands to Tuner"
        CMD1["INITIALIZE: Send search space"]
        CMD2["REQUEST_TRIAL_JOBS: Request parameters"]
        CMD3["REPORT_METRIC_DATA: Send trial metrics"]
        CMD4["TERMINATE: Stop tuner"]
        CMD5["UPDATE_SEARCH_SPACE: Update search space"]
        CMD6["IMPORT_DATA: Import previous trial data"]
        CMD7["TRIAL_END: Report trial completion"]
    end
    
    subgraph "Commands from Tuner"
        RCMD1["NEW_TRIAL_JOB: Send parameters"]
        RCMD2["NO_MORE_TRIAL_JOBS: End experiment"]
    end
```

Sources: [ts/nni_manager/core/nnimanager.ts:774-789](), [ts/nni_manager/core/nnimanager.ts:836-841]()

### REST API

The NNI Manager exposes its functionality through a REST API for the Web UI and CLI:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/experiment` | GET | Get experiment profile |
| `/experiment` | PUT | Update experiment parameters |
| `/experiment` | POST | Start or resume experiment |
| `/experiment` | DELETE | Stop experiment |
| `/trial-jobs` | GET | List trial jobs |
| `/trial-jobs/:id` | GET | Get specific trial job |
| `/trial-jobs/:id` | DELETE | Cancel a trial job |
| `/metric-data/:job_id` | GET | Get metrics for a trial job |
| `/metric-data-latest` | GET | Get latest metrics for all trials |

Sources: [ts/nni_manager/rest_server/restHandler.ts:35-85]()

## Advanced Features

### Experiment Resumption

NNI Manager supports resuming experiments that were previously stopped:

1. Loads the experiment profile from database
2. Recovers the state of training service
3. Restarts the tuner in resume mode
4. Recovers trial jobs that were running when the experiment stopped
5. Resumes the experiment loop

The resume feature can operate in two modes:
- Normal resume: Continue the experiment with new trials
- Read-only view: Just view results without running new trials

Sources: [ts/nni_manager/core/nnimanager.ts:241-297]()

### Customized Trial Jobs

Users can add custom trial jobs with specific hyperparameters, bypassing the tuner's suggestions:

```typescript
addCustomizedTrialJob(hyperParams: string): Promise<number>
```

This allows for incorporating domain knowledge or specific parameter combinations that users want to test.

Sources: [ts/nni_manager/core/nnimanager.ts:168-196]()

### Data Import/Export

The NNI Manager provides facilities to:
- Import data from previous experiments
- Export data for analysis or future use

This enables experiment reproducibility and continuation from previous work.

Sources: [ts/nni_manager/core/nnimanager.ts:105-125]()

## Error Handling and Robustness

The NNI Manager implements comprehensive error handling to ensure robustness:

- Uses the `criticalError` method to handle fatal errors
- Implements graceful shutdown procedures
- Employs promise-based error handling for asynchronous operations
- Logs errors at different levels (debug, info, error, critical)

Sources: [ts/nni_manager/common/log.ts:31-76](), [ts/nni_manager/common/globals/shutdown.ts:35-108]()

## Initialization and Setup

The NNI Manager is initialized as part of the NNI system startup:

1. Command-line arguments are parsed and global configuration set up
2. REST server is started to receive API requests
3. Database and data store are initialized
4. NNIManager is bound as the implementation of the Manager interface
5. Experiment operation begins based on the command (create, resume, view)

Sources: [ts/nni_manager/main.ts:42-81]()

## Summary

The NNI Manager is the central coordination component of the NNI system. It orchestrates experiments, manages trial jobs, communicates with tuners for hyperparameter suggestions, and provides interfaces for user interaction. Its robust design handles experiment lifecycle from initialization to completion, ensuring efficient and reliable execution of neural architecture search and hyperparameter optimization tasks.

---

# Page: Training Services

# Training Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/trials/benchmarking/automlbenchmark/nni/extensions/NNI/tuners.py](examples/trials/benchmarking/automlbenchmark/nni/extensions/NNI/tuners.py)
- [examples/trials/cifar10_pytorch/main.py](examples/trials/cifar10_pytorch/main.py)
- [examples/trials/mnist-tfv1/launch_hybrid.py](examples/trials/mnist-tfv1/launch_hybrid.py)
- [examples/trials/mnist-tfv2/config_hybrid.yml](examples/trials/mnist-tfv2/config_hybrid.yml)
- [examples/trials/mnist-tfv2/launch.py](examples/trials/mnist-tfv2/launch.py)
- [examples/trials/sklearn/classification/python_api_connect.ipynb](examples/trials/sklearn/classification/python_api_connect.ipynb)
- [examples/trials/sklearn/classification/python_api_start.ipynb](examples/trials/sklearn/classification/python_api_start.ipynb)
- [nni/experiment/__init__.py](nni/experiment/__init__.py)
- [nni/experiment/rest.py](nni/experiment/rest.py)
- [ts/nni_manager/common/shellUtils.ts](ts/nni_manager/common/shellUtils.ts)
- [ts/nni_manager/config/aml/amlUtil.py](ts/nni_manager/config/aml/amlUtil.py)
- [ts/nni_manager/test/common/shell_utils.test.ts](ts/nni_manager/test/common/shell_utils.test.ts)
- [ts/nni_manager/training_service/common/trialConfigMetadataKey.ts](ts/nni_manager/training_service/common/trialConfigMetadataKey.ts)
- [ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts](ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts)
- [ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts](ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts)
- [ts/nni_manager/training_service/kubernetes/kubernetesJobRestServer.ts](ts/nni_manager/training_service/kubernetes/kubernetesJobRestServer.ts)
- [ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts](ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts)
- [ts/nni_manager/training_service/local/gpuScheduler.ts](ts/nni_manager/training_service/local/gpuScheduler.ts)
- [ts/nni_manager/training_service/local/localTrainingService.ts](ts/nni_manager/training_service/local/localTrainingService.ts)
- [ts/nni_manager/training_service/remote_machine/gpuScheduler.ts](ts/nni_manager/training_service/remote_machine/gpuScheduler.ts)
- [ts/nni_manager/training_service/reusable/aml/amlClient.ts](ts/nni_manager/training_service/reusable/aml/amlClient.ts)
- [ts/nni_manager/training_service/reusable/environments/amlEnvironmentService.ts](ts/nni_manager/training_service/reusable/environments/amlEnvironmentService.ts)
- [ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts](ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts)
- [ts/nni_manager/training_service/reusable/environments/localEnvironmentService.ts](ts/nni_manager/training_service/reusable/environments/localEnvironmentService.ts)
- [ts/nni_manager/training_service/reusable/environments/remoteEnvironmentService.ts](ts/nni_manager/training_service/reusable/environments/remoteEnvironmentService.ts)
- [ts/nni_manager/training_service/reusable/routerTrainingService.ts](ts/nni_manager/training_service/reusable/routerTrainingService.ts)
- [ts/nni_manager/training_service/reusable/trialDispatcher.ts](ts/nni_manager/training_service/reusable/trialDispatcher.ts)

</details>



Training Services in NNI are responsible for executing trial jobs on various execution platforms. They provide an abstraction layer that allows users to run their experiments on different computing resources (local, remote, cloud, or Kubernetes-based) without changing their trial code. For information about other core components of NNI, see [NNI Architecture](#2).

## Architecture

Training Services are one of the core components in NNI's architecture, sitting between the NNI Manager and the Trial Jobs. The NNI Manager interacts with Training Services to schedule trials, and Training Services execute those trials on the specified platforms.

Training Services Architecture
```mermaid
graph TD
    User["User"] --> |"submits experiment"| NNIManager["NNI Manager"]
    NNIManager --> |"schedules trials"| TrainingService["Training Service"]
    TrainingService --> |"runs trials"| TrialJobs["Trial Jobs"]
    TrialJobs --> |"report metrics"| NNIManager
```

Sources: [ts/nni_manager/training_service/reusable/trialDispatcher.ts:13-36](). The training services communicate with the trial jobs using defined commands.

The Training Services architecture consists of the following key components:

Training Service Components
```mermaid
graph TD
    RouterTrainingService["RouterTrainingService\n(entry point)"] --> |"reusable mode"| TrialDispatcher["TrialDispatcher"]
    RouterTrainingService --> |"non-reusable mode"| SpecificTrainingService["Specific Training Service"]

    TrialDispatcher --> |"manages"| EnvironmentServiceList["Environment Service List"]
    EnvironmentServiceList --> LocalEnvironmentService["LocalEnvironmentService"]
    EnvironmentServiceList --> RemoteEnvironmentService["RemoteEnvironmentService"]
    EnvironmentServiceList --> AMLEnvironmentService["AMLEnvironmentService"]
    EnvironmentServiceList --> KubeflowEnvironmentService["KubeflowEnvironmentService"]
    EnvironmentServiceList --> FrameworkControllerEnvironmentService["FrameworkControllerEnvironmentService"]
    EnvironmentServiceList --> DlcEnvironmentService["DlcEnvironmentService"]

    SpecificTrainingService --> LocalTrainingService["LocalTrainingService"]
    SpecificTrainingService --> KubeflowTrainingService["KubeflowTrainingService"]
    SpecificTrainingService --> FrameworkControllerTrainingService["FrameworkControllerTrainingService"]
```

Sources: [ts/nni_manager/training_service/reusable/routerTrainingService.ts:13-32](), [ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts:13-39]()

1. **RouterTrainingService**: The top-level component that routes to either TrialDispatcher (for reusable mode) or specific training service implementations.
2. **TrialDispatcher**: Manages trial jobs and environments, dispatching trial jobs to available environments.
3. **EnvironmentService**: Manages specific execution environments (Local, Remote, AML, Kubernetes, etc.).
4. **GPUScheduler**: Schedules GPUs for trial jobs.

## Training Service Types

NNI supports various types of training services for different execution environments:

Training Service Platforms
```mermaid
graph TD
    TrainingService["Training Service"] --> Local["Local"]
    TrainingService --> Remote["Remote"]
    TrainingService --> AML["Azure Machine Learning"]
    TrainingService --> KubernetesClass["Kubernetes-based"]

    KubernetesClass --> Kubeflow["Kubeflow"]
    KubernetesClass --> FrameworkController["FrameworkController"]
    KubernetesClass --> DLC["Deep Learning Container"]
```

Sources: [ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts:13-39]()

### Local Mode

Local mode runs trial jobs on the local machine. It's suitable for small-scale experiments or when resources on the local machine are sufficient. The implementation is in the `LocalTrainingService` class, which manages local processes for trial execution.

Sources: [ts/nni_manager/training_service/local/localTrainingService.ts:79-512]()

### Remote Mode

Remote mode runs trial jobs on remote machines via SSH. It's useful for leveraging multiple machines for distributed experiments or when the local machine doesn't have sufficient resources. The implementation is in the `RemoteEnvironmentService` class, which handles SSH connections, file transfers, and command execution.

Sources: [ts/nni_manager/training_service/reusable/environments/remoteEnvironmentService.ts:19-300]()

### Cloud-based Mode

NNI supports cloud platforms like Azure Machine Learning (AML) for running trial jobs. This mode is suitable for cloud-based experiments, leveraging the scalability and flexibility of cloud resources. The implementation is in the `AMLEnvironmentService` class, which interacts with the Azure ML API.

Sources: [ts/nni_manager/training_service/reusable/environments/amlEnvironmentService.ts:21-132](), [ts/nni_manager/training_service/reusable/aml/amlClient.ts:7-160](), [ts/nni_manager/config/aml/amlUtil.py:10-79]()

### Kubernetes-based Mode

For users with Kubernetes clusters, NNI provides training services that work with Kubernetes-based platforms:

- **Kubeflow**: Integrated with Kubeflow for machine learning on Kubernetes. The implementation is in the `KubeflowTrainingService` class.
- **FrameworkController**: Uses FrameworkController for more flexible job management on Kubernetes. The implementation is in the `FrameworkControllerTrainingService` class.

Sources: [ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts:31-583](), [ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts:36-549]()

### Reusable Mode

Reusable mode is an approach that supports reusing environments for multiple trial jobs. This is more efficient for large experiments as it reduces the overhead of creating and destroying environments for each trial job. The implementation is in the `TrialDispatcher` class.

Sources: [ts/nni_manager/training_service/reusable/trialDispatcher.ts:38-774]()

## Available Environment Services

NNI provides environment services for the different execution environments:

### Local Environment Service

`LocalEnvironmentService` runs trial jobs on the local machine. It manages the execution environment locally, which includes:
- Setting up the trial working directory
- Managing trial job processes
- Monitoring trial job status
- Collecting metrics from trial jobs

Sources: [ts/nni_manager/training_service/reusable/environments/localEnvironmentService.ts:17-139]()

### Remote Environment Service

`RemoteEnvironmentService` runs trial jobs on remote machines via SSH. It handles:
- SSH connections to remote machines
- File transfers between local and remote machines
- Executing commands on remote machines
- Monitoring trial job status on remote machines

Sources: [ts/nni_manager/training_service/reusable/environments/remoteEnvironmentService.ts:19-300]()

### AML Environment Service

`AMLEnvironmentService` runs trial jobs on Azure Machine Learning. It interacts with the AML service to:
- Create and manage AML experiments
- Submit and monitor AML runs
- Collect metrics from AML runs

Sources: [ts/nni_manager/training_service/reusable/environments/amlEnvironmentService.ts:21-132](), [ts/nni_manager/training_service/reusable/aml/amlClient.ts:7-160]()

### Kubernetes-based Environment Services

NNI provides environment services for Kubernetes-based platforms:

- **KubeflowEnvironmentService**: Interacts with Kubeflow to run trial jobs on Kubernetes clusters.
- **FrameworkControllerEnvironmentService**: Uses FrameworkController to run trial jobs on Kubernetes clusters with more flexibility.

Sources: [ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts:29-403]()

## Trial Dispatcher

The Trial Dispatcher is a central component in the reusable training service model. It acts as a bridge between the NNI Manager and the various environment services, managing the lifecycle of trial jobs and environments.

Trial Dispatcher Workflow
```mermaid
sequenceDiagram
    NNIManager->>TrialDispatcher: Submit trial job
    Note over TrialDispatcher: Trial in waiting queue
    loop Trial Management Loop
        TrialDispatcher->>TrialDispatcher: Check waiting trials
        TrialDispatcher->>TrialDispatcher: Check environment availability
        alt Environment available
            TrialDispatcher->>GPUScheduler: Schedule GPUs (if needed)
            GPUScheduler->>TrialDispatcher: GPU allocation
            TrialDispatcher->>TrialDispatcher: Allocate environment for trial
            TrialDispatcher->>EnvironmentService: Start trial job in environment
            EnvironmentService->>TrialDispatcher: Trial job started
        else No environment available
            TrialDispatcher->>EnvironmentService: Request new environment
            EnvironmentService->>TrialDispatcher: New environment created
        end
    end
    Note over TrialDispatcher: Trial running
    EnvironmentService->>TrialDispatcher: Trial job completed
    TrialDispatcher->>TrialDispatcher: Release environment (available for reuse)
    TrialDispatcher->>NNIManager: Report trial metrics
```

Sources: [ts/nni_manager/training_service/reusable/trialDispatcher.ts:386-624]()

### Key Responsibilities

1. **Environment Management**: The Trial Dispatcher manages a pool of environments, creating new ones when needed and reusing existing ones when possible.
2. **Trial Job Dispatch**: It assigns trial jobs to available environments based on resource availability and constraints.
3. **GPU Scheduling**: For trial jobs requiring GPUs, it schedules GPUs using the GPU Scheduler to ensure efficient utilization.
4. **Lifecycle Management**: It handles the complete lifecycle of trial jobs and environments, from creation to termination.

Sources: [ts/nni_manager/training_service/reusable/trialDispatcher.ts:707-766]()

### Core Workflow

1. **Environment Initialization**: When the Trial Dispatcher starts, it initializes the environment services and prefetches environments if configured (`prefetchEnvironments` method).
2. **Trial Job Submission**: When a trial job is submitted, the Trial Dispatcher adds it to a queue if no suitable environment is immediately available.
3. **Environment Allocation**: When an environment becomes available, the Trial Dispatcher allocates it to a waiting trial job (`allocateEnvironment` method).
4. **Trial Job Execution**: The environment service runs the trial job in the allocated environment.
5. **Metric Collection**: The Trial Dispatcher collects metrics from the trial job and forwards them to the NNI Manager.
6. **Environment Reuse**: After a trial job completes, the environment can be reused for another trial job if reusable mode is enabled.

Sources: [ts/nni_manager/training_service/reusable/trialDispatcher.ts:642-650](), [ts/nni_manager/training_service/reusable/trialDispatcher.ts:708-756]()

## GPU Scheduling

NNI Training Services support GPU scheduling for trial jobs requiring GPU resources. The GPU Scheduler is responsible for managing GPU resources across execution environments.

### GPU Detection

The GPU Scheduler detects available GPUs on execution environments by:
1. Checking the GPU information reported by the environment service
2. Monitoring GPU usage and occupancy status
3. Tracking GPU allocations made by the scheduler itself

Sources: [ts/nni_manager/training_service/local/gpuScheduler.ts:29-41](), [ts/nni_manager/training_service/local/gpuScheduler.ts:87-98]()

### GPU Allocation

When a trial job requires GPUs, the GPU Scheduler:
1. Identifies environments with sufficient available GPUs
2. Allocates specific GPU indices to the trial job
3. Updates the GPU occupancy map to reflect the allocation

Sources: [ts/nni_manager/training_service/local/gpuScheduler.ts:44-57](), [ts/nni_manager/training_service/reusable/trialDispatcher.ts:522-588]()

### Constraints and Preferences

The GPU Scheduler considers various constraints and preferences when allocating GPUs:
1. **Trial Job Requirements**: Number of GPUs required by the trial job
2. **GPU Occupancy**: Current occupancy status of GPUs
3. **User Preferences**: User-specified constraints on GPU allocation (such as `useActiveGpu` setting)

Sources: [ts/nni_manager/training_service/local/gpuScheduler.ts:332-360]()

## Configuration Examples

Here are some examples of how to configure different training services in NNI:

### Local Training Service

```yaml
trainingService:
  platform: local
  useActiveGpu: true  # Use GPUs that are already active
  maxTrialNumberPerGpu: 1  # Maximum number of trials per GPU
```

Sources: [examples/trials/mnist-tfv2/launch.py:20-29]()

### Remote Training Service

```yaml
trainingService:
  platform: remote
  machineList:
    - host: 192.168.1.1
      user: username
      password: password  # Or use sshKeyPath
      port: 22
      gpuIndices: [0, 1]  # Optional, specify GPU indices to use
      maxTrialNumberPerGpu: 1  # Optional, maximum number of trials per GPU
      useActiveGpu: false  # Optional, whether to use GPUs that already have processes running
```

Sources: [examples/trials/mnist-tfv1/launch_hybrid.py:30-36]()

### AML Training Service

```yaml
trainingService:
  platform: aml
  subscriptionId: <subscription_id>
  resourceGroup: <resource_group>
  workspaceName: <workspace_name>
  computeTarget: <compute_target>
  dockerImage: <docker_image>  # Optional, the Docker image to use
```

Sources: [examples/trials/mnist-tfv2/config_hybrid.yml:18-23]()

### Kubeflow Training Service

```yaml
trainingService:
  platform: kubeflow
  kubeflowConfig:
    operator: tf-operator  # or pytorch-operator
    apiVersion: v1
    storage: azureStorage  # or nfs or pvc
    keyVault:  # For Azure Storage
      vaultName: <vault_name>
      name: <key_name>
    azureStorage:  # For Azure Storage
      accountName: <account_name>
      azureShare: <azure_share>
    nfs:  # For NFS
      server: <nfs_server>
      path: <nfs_path>
```

Sources: [examples/trials/mnist-tfv2/config_hybrid.yml:24-41]()

### FrameworkController Training Service

```yaml
trainingService:
  platform: frameworkcontroller
  frameworkcontrollerConfig:
    serviceAccountName: <service_account_name>
    storage: azureStorage  # or nfs or pvc
    keyVault:  # For Azure Storage
      vaultName: <vault_name>
      name: <key_name>
    azureStorage:  # For Azure Storage
      accountName: <account_name>
      azureShare: <azure_share>
    nfs:  # For NFS
      server: <nfs_server>
      path: <nfs_path>
```

Sources: [examples/trials/mnist-tfv2/config_hybrid.yml:42-61]()

### Hybrid Training Service

```yaml
trainingService:
  - platform: local
    useActiveGpu: true
  - platform: remote
    machineList:
      - host: 192.168.1.1
        user: username
        password: password
```

Sources: [examples/trials/mnist-tfv1/launch_hybrid.py:20-36]()

## Advanced Features

### Shared Storage

NNI supports shared storage for trial jobs, which is useful for sharing data between trial jobs. The shared storage can be configured in the experiment configuration:

```yaml
sharedStorage:
  storageType: nfs  # or azureStorage
  localMountPoint: /mnt/nfs  # The mount point on the local machine
  remoteMountPoint: /mnt/nfs  # The mount point on the remote machine
  nfsServer: <nfs_server>  # For NFS
  exportedDirectory: <exported_directory>  # For NFS
```

Sources: [ts/nni_manager/training_service/reusable/trialDispatcher.ts:133-135]()

### Log Collection

NNI can collect logs from trial jobs for debugging and monitoring purposes. The log collection feature can be configured in the experiment settings:

```yaml
trainingService:
  platform: ...
  logCollection: true  # Collect logs from trial jobs
```

Sources: [ts/nni_manager/training_service/reusable/trialDispatcher.ts:664]()

### Version Check

NNI performs version checks to ensure compatibility between the NNI manager and the trial job code. This feature can be disabled if needed:

```yaml
trainingService:
  platform: ...
  versionCheck: false  # Disable version check
```

Sources: [ts/nni_manager/training_service/reusable/trialDispatcher.ts:663]()

## Relation to Other NNI Components

The Training Service component interacts with other core components of NNI:

1. **NNI Manager**: The Training Service receives trial job requests from the NNI Manager and reports trial metrics back to it.
2. **Trial Jobs**: The Training Service creates and manages trial jobs on the specified execution platform.
3. **Tuners/Assessors**: The Training Service indirectly interacts with Tuners/Assessors through the NNI Manager, which uses the metrics reported by the Training Service to guide the tuning process.

Sources: [ts/nni_manager/training_service/reusable/trialDispatcher.ts:272-282]()

## Summary

Training Services in NNI provide a flexible abstraction layer for executing trial jobs on various platforms. They handle the details of resource allocation, job execution, and metric collection, allowing users to focus on their machine learning experiments without worrying about the underlying infrastructure.

The architecture supports multiple execution environments, from local machines to remote servers to cloud and Kubernetes-based platforms. The reusable mode with Trial Dispatcher improves efficiency by allowing environments to be reused for multiple trial jobs.

Advanced features like GPU scheduling, shared storage, and log collection enhance the capabilities of Training Services, making NNI a powerful platform for automated machine learning experiments.

---

# Page: Web UI

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/experiment/web_portal/web_portal.rst](docs/source/experiment/web_portal/web_portal.rst)
- [docs/source/experiment/web_portal/web_portal_zh.rst](docs/source/experiment/web_portal/web_portal_zh.rst)
- [nni/recoverable.py](nni/recoverable.py)
- [nni/runtime/msg_dispatcher.py](nni/runtime/msg_dispatcher.py)
- [nni/tuner.py](nni/tuner.py)
- [ts/nni_manager/.mocharc.json](ts/nni_manager/.mocharc.json)
- [ts/nni_manager/package.json](ts/nni_manager/package.json)
- [ts/nni_manager/test/core/nnimanager.test.ts](ts/nni_manager/test/core/nnimanager.test.ts)
- [ts/nni_manager/test/extensions/experimentManager.test.ts](ts/nni_manager/test/extensions/experimentManager.test.ts)
- [ts/nni_manager/test/mock/trainingService.ts](ts/nni_manager/test/mock/trainingService.ts)
- [ts/webui/package.json](ts/webui/package.json)
- [ts/webui/src/App.tsx](ts/webui/src/App.tsx)
- [ts/webui/src/components/common/PaginationTable.tsx](ts/webui/src/components/common/PaginationTable.tsx)
- [ts/webui/src/components/common/PanelMonacoEditor.tsx](ts/webui/src/components/common/PanelMonacoEditor.tsx)
- [ts/webui/src/components/experiment/overview/Overview.tsx](ts/webui/src/components/experiment/overview/Overview.tsx)
- [ts/webui/src/components/experiment/overview/count/Duration.tsx](ts/webui/src/components/experiment/overview/count/Duration.tsx)
- [ts/webui/src/components/experiment/overview/count/EditExperimentParam.tsx](ts/webui/src/components/experiment/overview/count/EditExperimentParam.tsx)
- [ts/webui/src/components/experiment/overview/table/DefaultMetric.tsx](ts/webui/src/components/experiment/overview/table/DefaultMetric.tsx)
- [ts/webui/src/components/experiment/overview/table/SuccessTable.tsx](ts/webui/src/components/experiment/overview/table/SuccessTable.tsx)
- [ts/webui/src/components/experiment/trialdetail/ChangeColumnComponent.tsx](ts/webui/src/components/experiment/trialdetail/ChangeColumnComponent.tsx)
- [ts/webui/src/components/experiment/trialdetail/TrialsDetail.tsx](ts/webui/src/components/experiment/trialdetail/TrialsDetail.tsx)
- [ts/webui/src/components/experiment/trialdetail/chart/DefaultMetricPoint.tsx](ts/webui/src/components/experiment/trialdetail/chart/DefaultMetricPoint.tsx)
- [ts/webui/src/components/experiment/trialdetail/chart/Duration.tsx](ts/webui/src/components/experiment/trialdetail/chart/Duration.tsx)
- [ts/webui/src/components/experiment/trialdetail/chart/Intermediate.tsx](ts/webui/src/components/experiment/trialdetail/chart/Intermediate.tsx)
- [ts/webui/src/components/experiment/trialdetail/chart/Para.tsx](ts/webui/src/components/experiment/trialdetail/chart/Para.tsx)
- [ts/webui/src/components/experiment/trialdetail/table/TableList.tsx](ts/webui/src/components/experiment/trialdetail/table/TableList.tsx)
- [ts/webui/src/components/experiment/trialdetail/table/tableFunction/CompareIndex.tsx](ts/webui/src/components/experiment/trialdetail/table/tableFunction/CompareIndex.tsx)
- [ts/webui/src/components/experiment/trialdetail/table/tableFunction/CustomizedTrial.tsx](ts/webui/src/components/experiment/trialdetail/table/tableFunction/CustomizedTrial.tsx)
- [ts/webui/src/components/experiment/trialdetail/table/tableFunction/search/Search.tsx](ts/webui/src/components/experiment/trialdetail/table/tableFunction/search/Search.tsx)
- [ts/webui/src/components/experiment/trialdetail/table/tableFunction/tensorboard/TensorboardUI.tsx](ts/webui/src/components/experiment/trialdetail/table/tableFunction/tensorboard/TensorboardUI.tsx)
- [ts/webui/src/components/experimentManagement/ExperimentManagerIndex.tsx](ts/webui/src/components/experimentManagement/ExperimentManagerIndex.tsx)
- [ts/webui/src/components/nav/Nav.tsx](ts/webui/src/components/nav/Nav.tsx)
- [ts/webui/src/components/nav/slideNav/ExperimentSummaryPanel.tsx](ts/webui/src/components/nav/slideNav/ExperimentSummaryPanel.tsx)
- [ts/webui/src/components/nav/slideNav/NNItabs.tsx](ts/webui/src/components/nav/slideNav/NNItabs.tsx)
- [ts/webui/src/components/nav/slideNav/TrialConfigPanel.tsx](ts/webui/src/components/nav/slideNav/TrialConfigPanel.tsx)
- [ts/webui/src/index.tsx](ts/webui/src/index.tsx)
- [ts/webui/src/static/const.ts](ts/webui/src/static/const.ts)
- [ts/webui/src/static/function.ts](ts/webui/src/static/function.ts)
- [ts/webui/src/static/interface.ts](ts/webui/src/static/interface.ts)
- [ts/webui/src/static/model/localStorage.ts](ts/webui/src/static/model/localStorage.ts)
- [ts/webui/src/static/model/searchspace.ts](ts/webui/src/static/model/searchspace.ts)
- [ts/webui/src/static/model/trial.ts](ts/webui/src/static/model/trial.ts)
- [ts/webui/src/static/model/trialmanager.ts](ts/webui/src/static/model/trialmanager.ts)
- [ts/webui/src/static/style/App.scss](ts/webui/src/static/style/App.scss)
- [ts/webui/src/static/style/common/trialStatus.css](ts/webui/src/static/style/common/trialStatus.css)
- [ts/webui/src/static/style/experiment/overview/basic.scss](ts/webui/src/static/style/experiment/overview/basic.scss)
- [ts/webui/src/static/style/experiment/overview/count.scss](ts/webui/src/static/style/experiment/overview/count.scss)
- [ts/webui/src/static/style/experiment/overview/overview.scss](ts/webui/src/static/style/experiment/overview/overview.scss)
- [ts/webui/src/static/style/experiment/overview/succTable.scss](ts/webui/src/static/style/experiment/overview/succTable.scss)
- [ts/webui/src/static/style/experiment/trialdetail/trialsDetail.scss](ts/webui/src/static/style/experiment/trialdetail/trialsDetail.scss)
- [ts/webui/src/static/style/logPanel.scss](ts/webui/src/static/style/logPanel.scss)
- [ts/webui/src/static/style/nav/nav.scss](ts/webui/src/static/style/nav/nav.scss)
- [ts/webui/src/static/style/nav/slideNavBtns.scss](ts/webui/src/static/style/nav/slideNavBtns.scss)

</details>



The Web UI component of Neural Network Intelligence (NNI) provides a visual interface for monitoring, managing, and analyzing machine learning experiments. It allows users to track experiment progress, visualize metrics, compare trials, manage experiment parameters, and troubleshoot issues through a browser-based dashboard.

This document explains the Web UI architecture, components, and features. For information about the underlying NNI Manager that powers the Web UI, see [NNI Manager](#2.1). For details about running experiments in different environments, see [Training Services](#2.2).

## Architecture Overview

The NNI Web UI is a React-based single-page application that communicates with the NNI Manager through a REST API. It provides visualizations, controls, and detailed information about experiments and trials.

```mermaid
graph TD
    User["User"] --> |"accesses"| WebUI["Web UI (React Application)"]
    WebUI --> |"REST API requests"| NNIManager["NNI Manager"]
    WebUI --> |"auto-refresh"| WebUI
    NNIManager --> |"experiment data"| WebUI
    NNIManager --> |"metrics data"| WebUI
    NNIManager --> |"trial status"| WebUI
    
    subgraph "Web UI Components"
        WebUI --> Nav["Navigation"]
        WebUI --> Overview["Overview Page"]
        WebUI --> TrialDetail["Trial Detail Page"]
        WebUI --> ExpManagement["Experiment Management"]
        Nav --> |"navigate to"| Overview
        Nav --> |"navigate to"| TrialDetail
        Nav --> |"navigate to"| ExpManagement
    end
    
    subgraph "Data Flow"
        TrialDetail --> MetricViz["Metric Visualizations"]
        TrialDetail --> TrialTable["Trial Table"]
        Overview --> ExpStats["Experiment Statistics"]
        Overview --> TopTrials["Top Trials View"]
    end
```

Sources: [ts/webui/src/App.tsx](/file-ts/webui/src/App.tsx), [ts/webui/src/components/nav/Nav.tsx](/file-ts/webui/src/components/nav/Nav.tsx), [ts/webui/src/index.tsx](/file-ts/webui/src/index.tsx)

## Key Components and Data Flow

The Web UI consists of several key components that work together to provide a seamless experience:

```mermaid
flowchart TD
    subgraph "Web UI Technical Components"
        Router["React Router"]
        Context["React Context API"]
        ChartLib["ECharts Visualization"]
        ReactComponents["React Components"]
        APIClient["Axios API Client"]
    end
    
    subgraph "Data Models"
        EXPERIMENT["EXPERIMENT Static Model"]
        TRIALS["TRIALS Static Model"]
    end
    
    subgraph "Pages"
        OverviewPage["Overview Page"]
        DetailPage["Trials Detail Page"]
        ExpManagementPage["Experiment Management Page"]
    end
    
    Router --> OverviewPage
    Router --> DetailPage
    Router --> ExpManagementPage
    
    Context --> |"provides state to"| ReactComponents
    ReactComponents --> |"renders"| ChartLib
    ReactComponents --> |"composes"| OverviewPage
    ReactComponents --> |"composes"| DetailPage
    ReactComponents --> |"composes"| ExpManagementPage
    
    APIClient --> |"updates"| EXPERIMENT
    APIClient --> |"updates"| TRIALS
    EXPERIMENT --> |"provides data to"| Context
    TRIALS --> |"provides data to"| Context
    
    AutoRefresh["Auto-refresh Timer"] --> |"triggers"| APIClient
```

Sources: [ts/webui/src/App.tsx](/file-ts/webui/src/App.tsx), [ts/webui/src/static/datamodel.ts](/file-ts/webui/src/static/datamodel.ts)

## User Interface Structure

The Web UI provides three main pages:

1. **Overview Page** - Summarizes experiment progress and top-performing trials
2. **Trials Detail Page** - Provides detailed information about all trials
3. **Experiment Management Page** - Lists and manages all experiments

### Navigation System

The Web UI features a dual navigation system:

- **Vertical Navigation Bar**: Located on the left side, provides icons for navigating between main pages
- **Horizontal Navigation Bar**: Located at the top, shows the current page title and provides additional options

```mermaid
graph TD
    subgraph "Navigation Structure"
        VerticalNav["Vertical Navigation Bar"]
        HorizontalNav["Horizontal Navigation Bar"]
        
        VerticalNav --> |"Navigate to"| Overview["Overview"]
        VerticalNav --> |"Navigate to"| TrialDetail["Trials Detail"]
        VerticalNav --> |"Navigate to"| ExperimentList["All Experiments"]
        
        HorizontalNav --> PageTitle["Current Page Title"]
        HorizontalNav --> Options["Control Options"]
        
        Options --> ExperimentSummary["Experiment Summary"]
        Options --> RefreshButton["Refresh"]
        Options --> AutoRefresh["Auto Refresh Settings"]
    end
```

Sources: [ts/webui/src/components/nav/Nav.tsx](/file-ts/webui/src/components/nav/Nav.tsx), [ts/webui/src/static/style/nav/nav.scss](/file-ts/webui/src/static/style/nav/nav.scss)

## Overview Page

The Overview page provides a high-level summary of the experiment:

### Basic Information

- Experiment name, ID, and status
- Search space and configuration access
- Start/end time and duration visualization
- Trial statistics (total, succeeded, running, etc.)

### Top Trials

- Chart visualization of best-performing trials
- Table of top trials with customizable metrics display
- Options to switch between maximize/minimize metric view

### Parameter Configuration

- Edit experiment parameters (max duration, trial concurrency, max trial number)
- Real-time updates to experiment settings

Sources: [ts/webui/src/components/experiment/overview/Overview.tsx](/file-ts/webui/src/components/experiment/overview/Overview.tsx), [ts/webui/src/components/experiment/overview/count/Duration.tsx](/file-ts/webui/src/components/experiment/overview/count/Duration.tsx), [ts/webui/src/components/experiment/overview/count/EditExperimentParam.tsx](/file-ts/webui/src/components/experiment/overview/count/EditExperimentParam.tsx)

## Trials Detail Page

The Trials Detail page provides comprehensive information about all trials:

### Visualization Tabs

1. **Default Metric** - Scatter plot of trials with their default metric values
2. **Hyper-parameter** - Parallel coordinates plot for parameter visualization
3. **Duration** - Bar chart showing trial durations
4. **Intermediate Result** - Line chart of intermediate metrics during training

### Trial Table

- Detailed table with all trials and their status
- Customizable columns
- Filtering and searching capabilities
- Operations for each trial (view metrics, kill job, customize)

### Comparison and Visualization

- Compare selected trials
- Visualize trial parameters and performance
- View intermediate results

Sources: [ts/webui/src/components/experiment/trialdetail/TrialsDetail.tsx](/file-ts/webui/src/components/experiment/trialdetail/TrialsDetail.tsx), [ts/webui/src/components/experiment/trialdetail/table/TableList.tsx](/file-ts/webui/src/components/experiment/trialdetail/table/TableList.tsx)

## Data Refresh Mechanism

The Web UI implements an auto-refresh mechanism to keep the displayed information up-to-date:

1. Default refresh interval is 10 seconds
2. Users can customize the refresh interval or disable auto-refresh
3. Manual refresh button is available for immediate updates

```mermaid
sequenceDiagram
    participant User
    participant UI as Web UI
    participant Manager as NNI Manager
    
    Note over UI: Initial load
    UI->>Manager: Request experiment data
    Manager-->>UI: Return experiment data
    UI->>Manager: Request trial data
    Manager-->>UI: Return trial data
    UI->>User: Display data
    
    loop Auto-refresh (interval)
        Note over UI: Timer triggers refresh
        UI->>Manager: Request updated experiment data
        Manager-->>UI: Return updated data
        UI->>Manager: Request updated trial data
        Manager-->>UI: Return updated trial data
        UI->>User: Update display
    end
    
    User->>UI: Click manual refresh
    UI->>Manager: Request latest data
    Manager-->>UI: Return latest data
    UI->>User: Update display
    
    User->>UI: Change refresh interval
    Note over UI: Update timer settings
```

Sources: [ts/webui/src/App.tsx:211-246](/file-ts/webui/src/App.tsx:211-246), [ts/webui/src/components/nav/Nav.tsx:92-126](/file-ts/webui/src/components/nav/Nav.tsx:92-126)

## API Integration

The Web UI communicates with the NNI Manager through a REST API:

### Key API Endpoints

| Endpoint | Purpose |
|----------|---------|
| `/experiment` | Get/update experiment information |
| `/trial-jobs` | Get trial jobs list and details |
| `/metrics` | Get metrics data for trials |
| `/trial-jobs/:id` | Operate on specific trials |
| `/tensorboard` | Launch/manage TensorBoard instances |

### Data Models

The Web UI uses two primary data models:

1. **EXPERIMENT** - Stores experiment configuration, parameters, and status
2. **TRIALS** - Stores trial data, metrics, and status information

Sources: [ts/webui/src/static/const.ts:13-17](/file-ts/webui/src/static/const.ts:13-17), [ts/webui/src/static/function.ts:26-37](/file-ts/webui/src/static/function.ts:26-37)

## Trial Visualization Features

### Default Metric Chart

- Scatter plot visualization of trial performance
- Options to view optimization curve
- Maximize/minimize metric modes

### Hyper-parameter Visualization

- Parallel coordinates plot for multi-dimensional parameter space
- Customizable axes selection
- Color coding based on performance
- Filtering to focus on top-performing trials

```mermaid
flowchart TD
    TrialData["Trial Data"] --> ParallelCoordinates["Parallel Coordinates Chart"]
    TrialData --> ScatterPlot["Scatter Plot Chart"]
    TrialData --> DurationChart["Duration Chart"]
    TrialData --> IntermediateChart["Intermediate Results Chart"]
    
    ParallelCoordinates --> |"Filter by"| TopPercentage["Top N% Filter"]
    ParallelCoordinates --> |"Add/Remove"| Axes["Parameter Axes"]
    ParallelCoordinates --> |"Color code by"| Metric["Default Metric"]
    
    ScatterPlot --> |"Toggle"| OptimizationCurve["Best Trials Curve"]
    ScatterPlot --> |"Switch between"| MetricMode["Maximize/Minimize Mode"]
```

Sources: [ts/webui/src/components/experiment/trialdetail/chart/Para.tsx](/file-ts/webui/src/components/experiment/trialdetail/chart/Para.tsx), [ts/webui/src/components/experiment/trialdetail/chart/DefaultMetricPoint.tsx](/file-ts/webui/src/components/experiment/trialdetail/chart/DefaultMetricPoint.tsx)

## Trial Table Features

The trial table provides a comprehensive view of all trials:

### Customizable Columns

- Add/remove columns to customize the table view
- Support for displaying hyperparameters and metrics
- Sort by different columns

### Search and Filter

- Search trials by ID or sequence number
- Filter by status, parameters, or metric values
- Advanced filtering options for numerical and categorical parameters

### Trial Operations

- View detailed metrics and intermediate results
- Kill running trials
- Create customized trials based on existing ones
- Launch TensorBoard for selected trials

Sources: [ts/webui/src/components/experiment/trialdetail/table/TableList.tsx](/file-ts/webui/src/components/experiment/trialdetail/table/TableList.tsx), [ts/webui/src/components/experiment/trialdetail/table/tableFunction/search/Search.tsx](/file-ts/webui/src/components/experiment/trialdetail/table/tableFunction/search/Search.tsx)

## TensorBoard Integration

The Web UI provides integration with TensorBoard for visualizing training metrics:

1. Select trials in the trial table
2. Launch TensorBoard with the selected trials
3. View detailed training metrics in TensorBoard UI

Sources: [ts/webui/src/components/experiment/trialdetail/table/tableFunction/tensorboard/TensorboardUI.tsx](/file-ts/webui/src/components/experiment/trialdetail/table/tableFunction/tensorboard/TensorboardUI.tsx)

## Experiment Management

The Experiment Management page lists all experiments and provides operations:

### Features

- List all experiments with their status and information
- Filter experiments by status, platform, or date range
- Navigate to specific experiment details
- View experiment logs and configurations

Sources: [ts/webui/src/components/experimentManagement/ExperimentManagerIndex.tsx](/file-ts/webui/src/components/experimentManagement/ExperimentManagerIndex.tsx)

## Technical Implementation

### React and FluentUI

The Web UI is built using:
- React for component-based UI development
- FluentUI (Microsoft's UI framework) for consistent styling
- React Router for page navigation
- Context API for state management

### State Management

The application uses React's Context API for state management:
- AppContext provides global state for the entire application
- NavContext handles navigation-specific state
- Various page-specific context providers for localized state

### Auto-refresh Implementation

The auto-refresh mechanism is implemented using:
- Window.setTimeout for timer management
- Configurable intervals (10s, 20s, 30s, 1min)
- Automatic termination when experiment status is final

Sources: [ts/webui/src/App.tsx:317-330](/file-ts/webui/src/App.tsx:317-330)

## Summary

The NNI Web UI provides a comprehensive interface for monitoring and managing machine learning experiments. Its key features include:

1. **Experiment monitoring** with real-time updates
2. **Trial visualization** through various charts and graphs
3. **Detailed trial information** in customizable tables
4. **Parameter editing** for on-the-fly experiment adjustments
5. **TensorBoard integration** for detailed metric visualization
6. **Multi-experiment management** for organizing multiple runs

The modular architecture allows for flexible extension and customization while maintaining a consistent user experience across different experiment types and environments.

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/trials/benchmarking/automlbenchmark/nni/extensions/NNI/tuners.py](examples/trials/benchmarking/automlbenchmark/nni/extensions/NNI/tuners.py)
- [examples/trials/mnist-tfv1/launch_hybrid.py](examples/trials/mnist-tfv1/launch_hybrid.py)
- [examples/trials/mnist-tfv2/config_hybrid.yml](examples/trials/mnist-tfv2/config_hybrid.yml)
- [examples/trials/mnist-tfv2/launch.py](examples/trials/mnist-tfv2/launch.py)
- [examples/trials/sklearn/classification/python_api_connect.ipynb](examples/trials/sklearn/classification/python_api_connect.ipynb)
- [examples/trials/sklearn/classification/python_api_start.ipynb](examples/trials/sklearn/classification/python_api_start.ipynb)
- [nni/experiment/__init__.py](nni/experiment/__init__.py)
- [nni/experiment/config/base.py](nni/experiment/config/base.py)
- [nni/experiment/config/convert.py](nni/experiment/config/convert.py)
- [nni/experiment/config/experiment_config.py](nni/experiment/config/experiment_config.py)
- [nni/experiment/experiment.py](nni/experiment/experiment.py)
- [nni/experiment/launcher.py](nni/experiment/launcher.py)
- [nni/experiment/management.py](nni/experiment/management.py)
- [nni/experiment/rest.py](nni/experiment/rest.py)
- [nni/runtime/log.py](nni/runtime/log.py)
- [nni/tools/nnictl/launcher.py](nni/tools/nnictl/launcher.py)
- [test/ut/experiment/assets/trial_sklearn.py](test/ut/experiment/assets/trial_sklearn.py)
- [test/ut/experiment/test_config_base.py](test/ut/experiment/test_config_base.py)
- [test/ut/experiment/test_experiment.py](test/ut/experiment/test_experiment.py)
- [ts/nni_manager/training_service/common/trialConfigMetadataKey.ts](ts/nni_manager/training_service/common/trialConfigMetadataKey.ts)

</details>



The Command Line Interface (CLI) of NNI, known as `nnictl`, is a command-line tool for creating, managing, and monitoring NNI experiments. It provides a comprehensive set of commands that allow users to control the entire experiment lifecycle, from creation to analysis of results. This document covers the usage and functionality of the `nnictl` command-line tool. For information about the Web UI for visualizing experiments, see [Web UI](#2.3).

## Overview of NNI Command Line Interface

The NNI Command Line Interface serves as the primary way to interact with NNI experiments from the command line. It wraps the Python API provided by the `Experiment` class and translates command-line arguments into method calls, which then communicate with the NNI Manager through REST API calls.

```mermaid
graph TD
    User["User"] --> |"uses"| CLI["nnictl CLI"]
    CLI --> |"invokes"| PythonAPI["Python Experiment API"]
    PythonAPI --> |"communicates with"| NNIManager["NNI Manager"]
    NNIManager --> |"schedules"| Trials["Trial Jobs"]
    NNIManager <--> |"uses"| Tuners["Tuners/Assessors"]
    PythonAPI --> |"uses"| REST["REST API Client"]
    REST --> |"HTTP requests"| NNIManager
    
    subgraph "Command Line Interface Layer"
        CLI
    end
    
    subgraph "Python API Layer"
        PythonAPI
        REST
    end
    
    subgraph "NNI Core Components"
        NNIManager
        Tuners
        Trials
    end
```

Sources: [nni/tools/nnictl/launcher.py](), [nni/experiment/experiment.py](), [nni/experiment/rest.py]()

## Command Structure and Basic Usage

The general syntax of `nnictl` commands is:

```
nnictl [command] [options]
```

### Main Commands Overview

```mermaid
graph LR
    nnictl["nnictl"] --> create["create: Create experiment"]
    nnictl --> resume["resume: Resume experiment"]
    nnictl --> view["view: View experiment"]
    nnictl --> stop["stop: Stop experiment"]
    nnictl --> update["update: Update parameters"]
    nnictl --> list["list: List experiments"]
    nnictl --> status["status: Check status"]
```

Sources: [nni/tools/nnictl/launcher.py](), [nni/experiment/experiment.py]()

## Experiment Lifecycle Management

The primary role of the CLI is to manage the experiment lifecycle. An experiment typically goes through the following stages:

```mermaid
stateDiagram-v2
    [*] --> Created: "nnictl create"
    Created --> Running: "Experiment starts"
    Running --> Stopped: "nnictl stop"
    Stopped --> Running: "nnictl resume"
    Stopped --> Viewed: "nnictl view"
    Viewed --> Stopped
    Running --> Completed: "Max trials reached/duration exceeded"
    Completed --> [*]
```

Sources: [nni/experiment/experiment.py:46-192]()

### Creating Experiments

```
nnictl create --config <config_file> [options]
```

Options:
- `--config <config_file>`: Path to the experiment configuration file (YAML/JSON)
- `--port <port>`: Port number for the NNI Manager and Web UI (default: 8080)
- `--debug`: Enable debug mode for more detailed logging
- `--foreground`: Run the experiment in foreground mode
- `--url-prefix <prefix>`: URL prefix for the Web UI

Example:
```
nnictl create --config examples/trials/mnist-tfv2/config.yml --port 8080
```

When you create an experiment, NNI will:
1. Parse and validate the configuration file
2. Convert legacy config format if needed
3. Start the NNI Manager process
4. Initialize the experiment
5. Schedule trials according to the configuration

Sources: [nni/tools/nnictl/launcher.py:19-85](), [nni/experiment/launcher.py:88-155]()

### Resuming Experiments

```
nnictl resume [options]
```

Options:
- `--id <experiment_id>`: ID of the experiment to resume
- `--port <port>`: Port number for the NNI Manager
- `--debug`: Enable debug mode
- `--foreground`: Run the experiment in foreground mode
- `--experiment_dir <dir>`: Directory of the experiment

Example:
```
nnictl resume --id abcd1234 --port 8080
```

Sources: [nni/tools/nnictl/launcher.py:86-109](), [nni/experiment/experiment.py:328-362]()

### Viewing Experiments

```
nnictl view [options]
```

Options:
- `--id <experiment_id>`: ID of the experiment to view
- `--port <port>`: Port number for the Web UI

Example:
```
nnictl view --id abcd1234 --port 8080
```

This command starts the NNI Manager in view mode, which allows you to examine the experiment results without running new trials.

Sources: [nni/tools/nnictl/launcher.py:111-130](), [nni/experiment/experiment.py:364-402]()

### Stopping Experiments

```
nnictl stop [options]
```

Options:
- `--id <experiment_id>`: ID of the experiment to stop
- `--all`: Stop all running experiments

Example:
```
nnictl stop --id abcd1234
```

Sources: [nni/experiment/experiment.py:181-192]()

## Experiment Information and Control

### Getting Experiment Status

```
nnictl status [options]
```

Options:
- `--id <experiment_id>`: ID of the experiment to check

Example:
```
nnictl status --id abcd1234
```

This command returns the current status of the experiment, which can be one of: `INITIALIZED`, `RUNNING`, `STOPPING`, `STOPPED`, `DONE`, `ERROR`, or `VIEWED`.

Sources: [nni/experiment/experiment.py:404-414]()

### Listing Experiment Information

The CLI provides several commands to retrieve information about experiments:

```
nnictl list [--all]                 # List all experiments
nnictl trial list --id <exp_id>     # List all trials of an experiment
nnictl trial info --id <trial_id>   # Get detailed information about a trial
```

Sources: [nni/experiment/experiment.py:433-443]()

### Retrieving Metrics and Results

```
nnictl metrics [options]
```

Options:
- `--id <experiment_id>`: ID of the experiment
- `--trial_id <trial_id>`: ID of a specific trial (optional)

Example:
```
nnictl metrics --id abcd1234
```

This command retrieves metrics reported by trials during the experiment.

Sources: [nni/experiment/experiment.py:457-480]()

### Exporting Experiment Data

```
nnictl export [options]
```

Options:
- `--id <experiment_id>`: ID of the experiment
- `--type <type>`: Type of data to export (default: all)
- `--filename <filename>`: File to save the exported data

Example:
```
nnictl export --id abcd1234 --filename results.json
```

This command exports the experiment results to a file, which can be used for further analysis.

Sources: [nni/experiment/experiment.py:521-531]()

## Updating Experiment Parameters

NNI allows you to update certain parameters of a running experiment:

```
nnictl update [parameter] [value] [options]
```

Available parameters:
- `--trial_concurrency <number>`: Number of trials to run concurrently
- `--max_experiment_duration <duration>`: Maximum duration of the experiment
- `--max_trial_number <number>`: Maximum number of trials
- `--search_space <file>`: Path to a new search space file

Example:
```
nnictl update --id abcd1234 --max_trial_number 100
```

Sources: [nni/experiment/experiment.py:543-604]()

## Configuration File Format

NNI experiments are configured using YAML or JSON files. Below is the structure of a typical configuration file:

```yaml
experimentName: Example Experiment
trialConcurrency: 2
maxTrialNumber: 10
maxExperimentDuration: 1h
searchSpace:
  parameter1:
    _type: choice
    _value: [value1, value2, value3]
  parameter2:
    _type: uniform
    _value: [0.1, 0.9]
trialCommand: python3 trial_code.py
trialCodeDirectory: .
tuner:
  name: TPE
  classArgs:
    optimize_mode: maximize
trainingService:
  platform: local
  useActiveGpu: true
```

NNI supports both v1 and v2 configuration formats. When using a v1 format, NNI automatically converts it to v2 format.

Sources: [nni/experiment/config/experiment_config.py](), [nni/experiment/config/convert.py](), [nni/experiment/config/base.py]()

## Run Modes and Output Redirection

The NNI CLI supports different run modes that control the lifecycle and output redirection of the NNI manager process:

| Run Mode | Description |
|----------|-------------|
| Background | Stops NNI manager when Python script exits; does not print NNI manager log (default) |
| Foreground | Stops NNI manager when Python script exits; prints NNI manager log to stdout |
| Detach | Does not stop NNI manager when Python script exits |

You can specify the run mode using the `--foreground` flag or programmatically through the Python API.

Sources: [nni/experiment/experiment.py:30-44]()

## Advanced Features

### Connecting to Running Experiments

You can connect to a running experiment using the experiment ID:

```python
from nni.experiment import Experiment
experiment = Experiment.connect(port=8080)
```

This allows you to control and query the experiment programmatically.

Sources: [nni/experiment/experiment.py:306-326](), [examples/trials/sklearn/classification/python_api_connect.ipynb]()

### Working with Hybrid Training Services

NNI supports using multiple training services simultaneously. This can be configured in the YAML file:

```yaml
trainingService:
  - platform: local
  - platform: remote
    machineList:
      - host: 10.1.1.1
        user: username
        password: password
```

The CLI automatically handles hybrid training services based on this configuration.

Sources: [examples/trials/mnist-tfv2/config_hybrid.yml](), [examples/trials/mnist-tfv1/launch_hybrid.py]()

## Mapping between CLI and Python API

The CLI commands directly map to methods in the Python `Experiment` class:

| CLI Command | Python API Method |
|-------------|-------------------|
| `nnictl create` | `experiment.start()` |
| `nnictl resume` | `experiment.resume()` |
| `nnictl view` | `experiment.view()` |
| `nnictl stop` | `experiment.stop()` |
| `nnictl status` | `experiment.get_status()` |
| `nnictl list trial` | `experiment.list_trial_jobs()` |
| `nnictl metrics` | `experiment.get_job_metrics()` |
| `nnictl export` | `experiment.export_data()` |
| `nnictl update --trial_concurrency` | `experiment.update_trial_concurrency()` |

This mapping means you can perform the same operations either through the CLI or programmatically using the Python API.

Sources: [nni/experiment/experiment.py](), [examples/trials/sklearn/classification/python_api_start.ipynb]()

## Troubleshooting

### Common Issues

1. **Port Already in Use**:
   ```
   Error: Port 8080 is not idle
   ```
   Solution: Use a different port with the `--port` option or free up the port that's in use.

2. **Invalid Configuration**:
   ```
   Error: You are using legacy config file with incorrect fields or values
   ```
   Solution: Update your configuration file to the v2 format. NNI will usually provide a converted version in the error message.

3. **Experiment Not Found**:
   ```
   Error: Id [experiment_id] not exist!
   ```
   Solution: Verify the experiment ID is correct and that the experiment exists.

4. **Cannot Resume Non-stopped Experiment**:
   ```
   Error: Only stopped experiments can be resumed!
   ```
   Solution: Make sure the experiment is in a stopped state before trying to resume it.

Sources: [nni/experiment/launcher.py:157-201](), [nni/tools/nnictl/launcher.py]()

## Performance Considerations

When running experiments with a large number of trials or complex tuning algorithms, consider:

1. Setting appropriate `trialConcurrency` based on your available resources
2. Using the `--debug` flag for detailed logging when troubleshooting
3. Setting reasonable experiment duration and maximum trial limits

Sources: [nni/experiment/experiment.py:139-164](), [nni/runtime/log.py]()

---

# Page: Feature Guides

# Feature Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/img/nni_arch_overview.png](docs/img/nni_arch_overview.png)
- [setup.py](setup.py)

</details>



This page provides an introduction to the main features of Neural Network Intelligence (NNI), a toolkit designed to automate various aspects of machine learning experimentation. NNI offers three primary capabilities that cater to different stages of the machine learning workflow:

1. Hyperparameter Optimization (HPO)
2. Neural Architecture Search (NAS)
3. Model Compression

For detailed implementation examples and advanced usage, see the specific guides for each capability: [Hyperparameter Optimization](#3.1), [Neural Architecture Search](#3.2), and [Model Compression](#3.3).

## Overview of NNI Features

The following diagram illustrates the main features of NNI and their related components:

```mermaid
graph TD
    subgraph "NNI Feature Ecosystem"
        NNI["NNI Toolkit"] --> HPO["Hyperparameter Optimization"]
        NNI --> NAS["Neural Architecture Search"]
        NNI --> MC["Model Compression"]
        
        HPO --> HPO_Algos["Tuning Algorithms"]
        HPO_Algos --> GridSearch["GridSearchTuner"]
        HPO_Algos --> Random["RandomTuner"]
        HPO_Algos --> TPE["TPETuner"]
        HPO_Algos --> Evolution["EvolutionTuner"]
        HPO_Algos --> MoreTuners["...more tuners"]
        
        NAS --> NAS_Approaches["Search Approaches"]
        NAS_Approaches --> MultiTrial["Multi-trial"]
        NAS_Approaches --> OneShot["One-shot"]
        
        MC --> MC_Techniques["Compression Techniques"]
        MC_Techniques --> Pruning["Pruning"]
        MC_Techniques --> Quantization["Quantization"]
    end
```

Sources: [README.md:42-204]()

## Hyperparameter Optimization

Hyperparameter optimization is the process of finding the optimal hyperparameters for a machine learning model. NNI provides various tuning algorithms to search through hyperparameter spaces efficiently.

### HPO Architecture

The following diagram shows the workflow and key components of the hyperparameter optimization process in NNI:

```mermaid
sequenceDiagram
    participant User
    participant NNIManager as "NNI Manager"
    participant Tuner
    participant TrialDispatcher as "Trial Dispatcher"
    participant Trial

    User->>NNIManager: Define search space
    User->>NNIManager: Configure tuner
    User->>NNIManager: Start experiment
    
    loop Tuning Process
        NNIManager->>Tuner: Request hyperparameters
        Tuner->>NNIManager: Suggest hyperparameters
        NNIManager->>TrialDispatcher: Create trial with parameters
        TrialDispatcher->>Trial: Run trial with parameters
        Trial->>NNIManager: Report metrics
        NNIManager->>Tuner: Update with metrics
    end
    
    NNIManager->>User: Return best hyperparameters
```

Sources: [README.md:42-90]()

### Supported Tuning Algorithms

NNI includes a rich collection of tuning algorithms categorized into the following groups:

| Category | Algorithms |
|----------|------------|
| **Exhaustive Search** | Grid Search, Random |
| **Heuristic Search** | Anneal, Evolution, Hyperband, PBT |
| **Bayesian Optimization** | BOHB, DNGO, GP, Metis, SMAC, TPE |

Sources: [README.md:67-90]()

## Neural Architecture Search

Neural Architecture Search (NAS) automates the design of neural network architectures. NNI supports both multi-trial methods (training each architecture separately) and one-shot methods (sharing parameters across architectures).

### NAS Architecture

```mermaid
graph TD
    subgraph "NAS Implementation Flow"
        User["User"] --> |"1. Define"| SearchSpace["Search Space (ModelSpace)"]
        User --> |"2. Select"| Strategy["Search Strategy"]
        
        SearchSpace --> NASFramework["NAS Framework"]
        Strategy --> NASFramework
        
        NASFramework --> |"For Multi-trial"| MultiTrial["Multi-trial Strategy"]
        NASFramework --> |"For One-shot"| OneShot["One-shot Strategy"]
        
        MultiTrial --> |"Generates & Evaluates"| CandidateArch["Candidate Architectures"]
        CandidateArch --> |"Metrics"| NASFramework
        
        OneShot --> |"Optimizes"| SuperNet["Supernet/Weight-sharing Network"]
        SuperNet --> |"Metrics"| NASFramework
        
        NASFramework --> |"Returns"| BestArch["Best Architecture"]
    end
```

Sources: [README.md:91-110]()

### NAS Strategies

NNI implements various NAS strategies:

| Approach | Strategies |
|----------|------------|
| **Multi-trial** | Grid Search, Random, Policy Based RL, Regularized Evolution, TPE |
| **One-shot** | DARTS, ENAS, FBNet, ProxylessNAS, SPOS |

Sources: [README.md:91-110]()

## Model Compression

Model compression techniques reduce model size and computational requirements, making deep neural networks more efficient for deployment on resource-constrained devices.

### Compression Architecture

```mermaid
graph TD
    subgraph "Model Compression Flow"
        User["User"] --> |"Provides"| Model["Original Model"]
        User --> |"Configures"| CompressionConfig["Compression Configuration"]
        
        Model --> Compressor["Model Compressor"]
        CompressionConfig --> Compressor
        
        Compressor --> |"Pruning"| Pruner["Pruner"]
        Compressor --> |"Quantization"| Quantizer["Quantizer"]
        
        Pruner --> SparseModel["Sparse Model"]
        Quantizer --> QuantModel["Quantized Model"]
        
        SparseModel --> |"Optional"| Speedup["Model Speedup"]
        QuantModel --> |"Optional"| Speedup
        
        SparseModel --> Evaluation["Performance Evaluation"]
        QuantModel --> Evaluation
        Speedup --> Evaluation
        
        Evaluation --> Results["Size/Speed/Accuracy Metrics"]
    end
```

Sources: [README.md:111-134]()

### Compression Techniques

NNI implements various model compression techniques:

#### Pruning Methods
- **Level Pruner**: Prunes weights at each layer based on absolute values
- **L1 Norm Pruner**: Prunes weights based on L1 norm
- **Taylor FO Weight Pruner**: Uses Taylor expansion to approximate weight importance
- **Movement Pruner**: Prunes weights based on their movement during training
- **AGP (Automated Gradual Pruner)**: Gradually increases sparsity during training
- **Auto Compress Pruner**: Automatically determines pruning ratios for different layers

#### Quantization Methods
- **Naive Quantizer**: Simple linear quantization
- **QAT (Quantization-Aware Training)**: Performs quantization during training
- **LSQ (Learned Step Size Quantization)**: Learns quantization step size during training
- **Observer Quantizer**: Determines parameters by observing tensor distributions
- **DoReFa Quantizer**: Applies different bit-widths to weights, activations, and gradients
- **BNN (Binary Neural Networks)**: Quantizes to binary values

Sources: [README.md:113-134]()

## Framework Integration and Supported Platforms

NNI works with many popular machine learning frameworks and can run on various platforms:

| Supported Frameworks | Training Platforms |
|---------------------|-------------------|
| PyTorch | Local machine |
| TensorFlow | Remote SSH servers |
| Scikit-learn | Azure Machine Learning |
| XGBoost | OpenPAI |
| LightGBM | Kubeflow |
| MXNet | FrameworkController |
| Caffe2 | AdaptDL |
| | PAI DLC |

Sources: [README.md:154-180]()

## Using NNI Features

To use any of the above features, follow these general steps:

1. **Install NNI**:
   ```
   pip install nni
   ```

2. **Define your experiment**: Configure a YAML file with your experiment settings, including:
   - The feature you want to use (HPO, NAS, or compression)
   - Algorithm-specific configurations
   - Trial code path
   - Resource requirements

3. **Prepare your model code**: Modify your model code to integrate with NNI's APIs.

4. **Start your experiment**:
   ```
   nnictl create --config your_config.yml
   ```

5. **Monitor and analyze results**: Use the NNI Web UI to track experiment progress and analyze results.

Detailed feature-specific examples and tutorials can be found in:
- [Hyperparameter Optimization Guide](#3.1)
- [Neural Architecture Search Guide](#3.2)
- [Model Compression Guide](#3.3)

Sources: [README.md:30-41](), [README.md:183-202]()

## Feature Comparison and Selection

The following table provides guidance on when to use each of NNI's main features:

| Feature | Use When You Need To |
|---------|----------------------|
| **Hyperparameter Optimization** | Find optimal hyperparameters for an existing model architecture |
| **Neural Architecture Search** | Discover novel neural network architectures or optimize existing ones |
| **Model Compression** | Reduce model size and inference time while maintaining acceptable accuracy |

For most machine learning workflows, you might start with HPO to optimize an existing model, then use NAS if you need better architectures, and finally apply model compression techniques to prepare for deployment.

Sources: [README.md:42-204]()

---

# Page: Hyperparameter Optimization

# Hyperparameter Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/trials/cifar10_pytorch/main.py](examples/trials/cifar10_pytorch/main.py)
- [examples/tuners/ga_customer_tuner/customer_tuner.py](examples/tuners/ga_customer_tuner/customer_tuner.py)
- [examples/tuners/random_nas_tuner/random_nas_tuner.py](examples/tuners/random_nas_tuner/random_nas_tuner.py)
- [examples/tuners/weight_sharing/ga_customer_tuner/customer_tuner.py](examples/tuners/weight_sharing/ga_customer_tuner/customer_tuner.py)

</details>



This document explains how to use NNI (Neural Network Intelligence) for hyperparameter optimization - the process of automatically finding the best hyperparameters for your machine learning models. It covers the hyperparameter optimization workflow, search space definition, built-in tuners, custom tuners, and integration with training code.

For neural architecture search capabilities, see [Neural Architecture Search](#3.2). For model compression techniques, see [Model Compression](#3.3).

## Hyperparameter Optimization Workflow

NNI implements hyperparameter optimization using a systematic workflow that connects several components to automate the search process.

### Hyperparameter Optimization Flow

```mermaid
graph TD
    User["User"] --> |"1. Define Search Space"| SearchSpace["Search Space Definition"]
    User --> |"2. Configure Tuner"| TunerConfig["Tuner Configuration"]
    User --> |"3. Implement Trial Code"| TrialCode["Trial Code"]
    User --> |"4. Launch Experiment"| NNIManager["NNI Manager"]
    
    SearchSpace --> NNIManager
    TunerConfig --> NNIManager
    TrialCode --> |"Used in"| Trial["Trial Jobs"]
    
    NNIManager --> |"Create"| Tuner["Tuner Algorithm"]
    NNIManager --> |"Schedule"| Trial
    
    Tuner --> |"5. Generate Parameters"| NNIManager
    NNIManager --> |"6. Dispatch Parameters"| Trial
    Trial --> |"7. Report Metrics"| NNIManager
    NNIManager --> |"8. Update Model"| Tuner
    
    subgraph "Optimization Loop"
        Tuner
        Trial
    end
    
    NNIManager --> |"9. Return Best Parameters"| Results["Optimization Results"]
    Results --> |"10. View in"| WebUI["Web UI"]
```

Sources:
- [examples/trials/cifar10_pytorch/main.py]()
- [examples/tuners/ga_customer_tuner/customer_tuner.py]()

## Defining Search Space

The search space defines the hyperparameters to be tuned and their possible values. NNI supports various types of search spaces for different parameter types.

### Search Space Types

```mermaid
graph TD
    SearchSpace["Search Space"] --> Choice["Choice"]
    SearchSpace --> Uniform["Uniform"]
    SearchSpace --> Quniform["Quniform"]
    SearchSpace --> Loguniform["Loguniform"]
    SearchSpace --> Qloguniform["Qloguniform"]
    SearchSpace --> Normal["Normal"]
    SearchSpace --> Qnormal["Qnormal"]
    SearchSpace --> Lognormal["Lognormal"]
    SearchSpace --> Qlognormal["Qlognormal"]
    
    Choice --> |"Discrete values"| Example1["e.g., optimizer = ['SGD', 'Adam', 'Adadelta']"]
    Uniform --> |"Continuous range"| Example2["e.g., learning_rate = [0.0001, 0.1]"]
    Quniform --> |"Discrete with step"| Example3["e.g., batch_size = [16, 128, 16]"]
    Loguniform --> |"Log scale range"| Example4["e.g., learning_rate = [0.0001, 0.1]"]
```

Sources:
- [examples/trials/cifar10_pytorch/main.py]()

### Search Space Example

Here's an example of a search space definition in JSON format:

```json
{
  "learning_rate": {"_type": "uniform", "_value": [0.0001, 0.1]},
  "optimizer": {"_type": "choice", "_value": ["SGD", "Adam", "Adadelta"]},
  "model": {"_type": "choice", "_value": ["vgg", "resnet18", "googlenet"]}
}
```

## Tuners in NNI

Tuners are algorithms that suggest hyperparameters to try. NNI provides several built-in tuners and supports custom tuner implementation.

### Tuner Architecture

```mermaid
graph TD
    Tuner["Tuner Interface"] --> TPE["TPE Tuner"]
    Tuner --> RandomSearch["Random Search Tuner"]
    Tuner --> Anneal["Anneal Tuner"]
    Tuner --> Evolution["Evolution Tuner"]
    Tuner --> SMAC["SMAC Tuner"]
    Tuner --> Batch["Batch Tuner"]
    Tuner --> Hyperband["Hyperband"]
    Tuner --> Metis["Metis Tuner"]
    Tuner --> BOHB["BOHB Tuner"]
    Tuner --> GP["GP Tuner"]
    Tuner --> CustomTuner["Custom Tuner"]
    
    CustomTuner --> GA["GA Customer Tuner"]
    CustomTuner --> RandomNAS["Random NAS Tuner"]
    CustomTuner --> WeightSharing["Weight Sharing GA Tuner"]
```

Sources:
- [examples/tuners/ga_customer_tuner/customer_tuner.py]()
- [examples/tuners/random_nas_tuner/random_nas_tuner.py]()
- [examples/tuners/weight_sharing/ga_customer_tuner/customer_tuner.py]()

### Tuner Interface

All tuners in NNI implement the `Tuner` interface, which requires three primary methods:

1. `update_search_space(search_space)`: Update the search space
2. `generate_parameters(parameter_id, **kwargs)`: Generate hyperparameters 
3. `receive_trial_result(parameter_id, parameters, value, **kwargs)`: Receive trial results

### Custom Tuner Example

NNI allows implementing custom tuners to use specialized search algorithms. Here's a simplified example from the genetic algorithm tuner:

```python
class CustomerTuner(Tuner):
    def __init__(self, optimize_mode, population_size = 32):
        self.optimize_mode = OptimizeMode(optimize_mode)
        self.population = init_population(population_size)
        
    def generate_parameters(self, parameter_id, **kwargs):
        # Generate hyperparameters based on GA
        # ...
        return hyperparameters
        
    def receive_trial_result(self, parameter_id, parameters, value, **kwargs):
        # Process trial results and update population
        # ...
        
    def update_search_space(self, search_space):
        # Update search space
        # ...
```

Sources:
- [examples/tuners/ga_customer_tuner/customer_tuner.py:73-133]()

## Integrating with Training Code

To use NNI for hyperparameter optimization, you need to modify your training code to receive hyperparameters from NNI and report results back.

### Trial Code Integration Pattern

```mermaid
graph TD
    TrainingCode["Training Code"] --> GetParams["Get Hyperparameters"]
    TrainingCode --> Train["Train Model"]
    TrainingCode --> ReportIntermediate["Report Intermediate Results"]
    TrainingCode --> ReportFinal["Report Final Results"]
    
    GetParams --> |"nni.get_next_parameter()"| Params["Hyperparameters"]
    Train --> |"Use Hyperparameters"| Model["Model Training"]
    Model --> Metrics["Performance Metrics"]
    Metrics --> ReportIntermediate
    Metrics --> ReportFinal
    
    ReportIntermediate --> |"nni.report_intermediate_result()"| NNI["NNI System"]
    ReportFinal --> |"nni.report_final_result()"| NNI
```

Sources:
- [examples/trials/cifar10_pytorch/main.py:188-201]()

### Code Integration Example

Here's a code example showing how to integrate NNI with a PyTorch training script:

```python
import nni

try:
    # Get hyperparameters from NNI
    params = nni.get_next_parameter()
    
    # Use the parameters in your model training
    prepare(params)  # Set up model with received hyperparameters
    
    # Training loop
    for epoch in range(start_epoch, start_epoch+args.epochs):
        train(epoch)
        acc, best_acc = test(epoch)
        # Report intermediate result after each epoch
        nni.report_intermediate_result(acc)
    
    # Report the final performance metric
    nni.report_final_result(best_acc)
except Exception as exception:
    # Handle any exceptions
    logger.exception(exception)
    raise
```

Sources:
- [examples/trials/cifar10_pytorch/main.py:188-203]()

## Experiment Configuration

To run a hyperparameter optimization experiment, you need to create a configuration file that specifies:

1. The search space
2. The tuner algorithm
3. The trial command and code directory
4. The training service platform
5. Experiment constraints (duration, trial concurrency, etc.)

Example configuration:

```yaml
authorName: default
experimentName: example_hpo
trialConcurrency: 2
maxExecDuration: 1h
maxTrialNum: 100
trainingServicePlatform: local
searchSpacePath: search_space.json

tuner:
  builtinTunerName: TPE
  classArgs:
    optimize_mode: maximize

trial:
  command: python main.py
  codeDir: .
  gpuNum: 0
```

## Advanced Features

### Weight Sharing

NNI supports weight sharing between trials to accelerate the hyperparameter optimization process, particularly useful in scenarios like neural architecture search.

```mermaid
graph TD
    Tuner["Weight Sharing Tuner"] --> |"Generate Parameters"| Trial1["Trial 1"]
    Trial1 --> |"Train Model"| SharedWeights["Shared Weight Repository"]
    Tuner --> |"Generate Parameters"| Trial2["Trial 2"]
    SharedWeights --> |"Initialize Weights"| Trial2
    Trial2 --> |"Continue Training"| SharedWeights
```

Sources:
- [examples/tuners/weight_sharing/ga_customer_tuner/customer_tuner.py:115-197]()

The weight sharing GA tuner demonstrates this approach by maintaining shared model components between trials, reducing the overall computation needed.

### Custom Optimization Goals

NNI supports both maximization and minimization optimization goals through the `OptimizeMode` enum:

```python
@unique
class OptimizeMode(Enum):
    Minimize = 'minimize'
    Maximize = 'maximize'
```

Sources:
- [examples/tuners/ga_customer_tuner/customer_tuner.py:32-35]()

When receiving trial results, tuners can convert metrics based on the optimization mode:

```python
def receive_trial_result(self, parameter_id, parameters, value, **kwargs):
    reward = extract_scalar_reward(value)
    if self.optimize_mode is OptimizeMode.Minimize:
        reward = -reward
    # Process the reward...
```

Sources:
- [examples/tuners/ga_customer_tuner/customer_tuner.py:112-129]()

## Conclusion

NNI provides a comprehensive framework for hyperparameter optimization, enabling automated discovery of optimal hyperparameters for machine learning models. Through its modular design, NNI supports various tuning algorithms, search space definitions, and integration with different training frameworks.

For experiment management details, see [Experiment Management](#4). For advanced tuner implementations, see [Tuners and Assessors](#5.1).

---

# Page: Neural Architecture Search

# Neural Architecture Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tuners/ga_customer_tuner/customer_tuner.py](examples/tuners/ga_customer_tuner/customer_tuner.py)
- [examples/tuners/weight_sharing/ga_customer_tuner/customer_tuner.py](examples/tuners/weight_sharing/ga_customer_tuner/customer_tuner.py)
- [nni/common/graph_utils.py](nni/common/graph_utils.py)
- [test/algo/compression/pruning/test_auto_conv.py](test/algo/compression/pruning/test_auto_conv.py)

</details>



This document describes NNI's Neural Architecture Search (NAS) capabilities, which enable automatic discovery of optimal neural network architectures. For information about hyperparameter optimization, see [Hyperparameter Optimization](#3.1). For model compression techniques, see [Model Compression](#3.3).

## Introduction to Neural Architecture Search

Neural Architecture Search (NAS) is a technique to automatically discover optimal neural network architectures for a specific task. While traditional deep learning involves manual design of neural network structures, NAS automates this process by defining a search space of possible architectures and using optimization strategies to find the most effective one.

NNI provides a comprehensive framework for NAS with the following components:

- Search space definition tools for specifying candidate architectures
- Search strategies (tuners) to efficiently explore the search space
- A unified interface for evaluating candidate architectures
- Weight sharing mechanisms to accelerate the search process

Sources: [nni/common/graph_utils.py:24-32](), [examples/tuners/ga_customer_tuner/customer_tuner.py:73-82]()

## NAS Architecture in NNI

NNI's NAS system integrates with the larger NNI framework to provide an end-to-end solution for neural architecture search.

### NAS Workflow Diagram

```mermaid
flowchart TD
    User["User"] -->|"defines"| SearchSpace["Search Space"]
    User -->|"implements"| TrialCode["Trial Code"]
    User -->|"selects"| Tuner["NAS Tuner"]
    User -->|"configures and runs"| NNIManager["NNI Manager"]
    
    NNIManager -->|"manages"| Tuner
    Tuner -->|"generates architecture"| NNIManager
    NNIManager -->|"dispatches architecture"| TS["Training Service"]
    TS -->|"runs"| TrialCode
    TrialCode -->|"builds and evaluates"| CandidateArch["Candidate Architecture"]
    CandidateArch -->|"reports metrics"| NNIManager
    NNIManager -->|"updates"| Tuner
    
    subgraph "NAS Components"
        SearchSpace
        Tuner
        CandidateArch
    end
```

Sources: [nni/common/graph_utils.py:259-269](), [examples/tuners/ga_customer_tuner/customer_tuner.py:64-79]()

### System Components

1. **Graph Representation**: NNI uses a graph-based representation for neural networks, which allows for easy manipulation and evaluation of different architectures.

2. **Search Strategies**: NNI supports various search strategies for NAS, including evolutionary algorithms, reinforcement learning, and gradient-based approaches.

3. **Trial Management**: The NNI Manager orchestrates the trial execution, managing the lifecycle of each candidate architecture evaluation.

4. **Weight Sharing**: NNI supports weight sharing between candidate architectures to accelerate the search process.

Sources: [nni/common/graph_utils.py:41-58](), [examples/tuners/weight_sharing/ga_customer_tuner/customer_tuner.py:43-67]()

## Neural Network Graph Representation

NNI provides utilities for building and manipulating neural network graphs, which is fundamental to NAS operations.

### Graph Construction Diagram

```mermaid
flowchart TD
    Model["PyTorch Model"] -->|"traced via"| JITTrace["JIT Tracing"]
    JITTrace -->|"builds"| TorchGraph["TorchGraph"]
    TorchGraph -->|"extends to"| TorchModuleGraph["TorchModuleGraph"]
    TorchModuleGraph -->|"contains"| NodeGroups["NodePyGroup(s)"]
    NodeGroups -->|"represent"| Modules["Neural Network Modules"]
    NodeGroups -->|"contain"| Operations["Neural Network Operations"]
    TorchModuleGraph -->|"provides"| GraphTraversal["Graph Traversal Methods"]
    GraphTraversal -->|"includes"| FindPred["find_predecessors()"]
    GraphTraversal -->|"includes"| FindSucc["find_successors()"]
```

Sources: [nni/common/graph_utils.py:41-58](), [nni/common/graph_utils.py:197-257]()

### Key Graph Classes

- **TorchGraph**: Base class for extracting PyTorch model topology through tracing
- **TorchModuleGraph**: Generates model graph where each node represents a module or operation in the network
- **NodePyGroup**: Represents a group of related operations as a single node in the graph

Sources: [nni/common/graph_utils.py:41-94](), [nni/common/graph_utils.py:197-257](), [nni/common/graph_utils.py:259-307]()

## Search Strategies for NAS

NNI supports multiple search strategies for exploring the architecture search space:

### Genetic Algorithm-based NAS

The genetic algorithm approach maintains a population of candidate architectures and evolves them over generations:

1. Initialize a population of random architectures
2. Evaluate each architecture by training and validation
3. Select the best architectures to survive
4. Create new architectures through mutation and crossover operations
5. Repeat until finding an optimal architecture

Sources: [examples/tuners/ga_customer_tuner/customer_tuner.py:38-49](), [examples/tuners/ga_customer_tuner/customer_tuner.py:73-129]()

### Weight Sharing NAS

Weight sharing accelerates NAS by allowing candidate architectures to share weights:

```mermaid
flowchart LR
    subgraph "Without Weight Sharing"
        A1["Architecture 1"] -->|"train from scratch"| E1["Evaluation 1"]
        A2["Architecture 2"] -->|"train from scratch"| E2["Evaluation 2"]
        A3["Architecture 3"] -->|"train from scratch"| E3["Evaluation 3"]
    end
    
    subgraph "With Weight Sharing"
        W1["Architecture 1"] -->|"train"| WE1["Evaluation 1"]
        W1 -->|"share weights"| W2["Architecture 2"]
        W2 -->|"fine-tune"| WE2["Evaluation 2"]
        W2 -->|"share weights"| W3["Architecture 3"]
        W3 -->|"fine-tune"| WE3["Evaluation 3"]
    end
```

Sources: [examples/tuners/weight_sharing/ga_customer_tuner/customer_tuner.py:43-67](), [examples/tuners/weight_sharing/ga_customer_tuner/customer_tuner.py:115-223]()

## Using NNI for Neural Architecture Search

### Basic Workflow

1. **Define your search space**: Specify the possible neural network architectures
2. **Create a tuner**: Select or implement a search strategy
3. **Implement trial code**: Define how to build, train, and evaluate candidate architectures
4. **Configure the experiment**: Set up NNI to orchestrate the search
5. **Launch and monitor**: Start the search and track progress through the web UI

### Configuration Example

Here's a sample configuration for a NAS experiment:

```yaml
experimentName: nas_example
trialConcurrency: 2
maxExperimentDuration: 24h
searchSpaceFile: search_space.json
tuner:
  builtinTunerName: CustomizedTuner
  classArgs:
    optimize_mode: maximize
trial:
  command: python3 trial.py
  codeDir: .
  gpuNum: 1
trainingService:
  platform: local
  useActiveGpu: true
```

### Trial Code Structure

Your trial code needs to:
1. Receive architecture parameters from the tuner
2. Build the model based on these parameters
3. Train and evaluate the model
4. Report metrics back to the tuner

```python
import nni

def main():
    # Get architecture parameters from tuner
    params = nni.get_next_parameter()
    
    # Build model based on the architecture
    model = build_model(params)
    
    # Train and evaluate
    trainer = Trainer(model)
    accuracy = trainer.train_and_evaluate()
    
    # Report metrics back to the tuner
    nni.report_final_result(accuracy)

if __name__ == "__main__":
    main()
```

## Advanced Features

### Custom Graph Operations

NNI allows you to define custom operations and integrate them into the search space:

```python
class CustomOperation(nn.Module):
    def __init__(self, params):
        super().__init__()
        # Initialize with parameters from search space
        
    def forward(self, x):
        # Implement custom forward pass
        return output
```

Sources: [nni/common/graph_utils.py:505-529](), [nni/common/graph_utils.py:420-474]()

### Mutation Operations for Architecture Evolution

NNI provides mechanisms to mutate network architectures during the search process:

```mermaid
flowchart TD
    OriginalArch["Original Architecture"] -->|"Layer Addition"| Arch1["Modified Architecture 1"]
    OriginalArch -->|"Layer Removal"| Arch2["Modified Architecture 2"]
    OriginalArch -->|"Connection Change"| Arch3["Modified Architecture 3"]
    OriginalArch -->|"Operation Change"| Arch4["Modified Architecture 4"]
```

Sources: [examples/tuners/ga_customer_tuner/customer_tuner.py:63-70](), [examples/tuners/weight_sharing/ga_customer_tuner/customer_tuner.py:58-66]()

## Example: Cell-based Neural Architecture Search

Cell-based NAS searches for optimal cell structures that can be stacked to form a complete network:

```mermaid
flowchart TB
    Input["Input"] --> NormalCell1["Normal Cell 1"]
    NormalCell1 --> NormalCell2["Normal Cell 2"]
    NormalCell2 --> ReductionCell["Reduction Cell"]
    ReductionCell --> NormalCell3["Normal Cell 3"]
    NormalCell3 --> NormalCell4["Normal Cell 4"]
    NormalCell4 --> Output["Output"]
    
    subgraph "Cell Internal Structure"
        CellInput["Cell Input"] --> Op1["Operation 1"]
        CellInput --> Op2["Operation 2"]
        Op1 --> Combine["Combination"]
        Op2 --> Combine
        Combine --> CellOutput["Cell Output"]
    end
```

Sources: [test/algo/compression/pruning/test_auto_conv.py:16-33](), [test/algo/compression/pruning/test_auto_conv.py:34-168]()

## Performance Considerations

- **Computation Efficiency**: NAS can be computationally intensive. Use weight sharing to reduce the training cost.
- **Search Space Design**: A well-designed search space can dramatically improve search efficiency.
- **Evaluation Strategy**: Consider using early stopping or partial training to accelerate evaluation.

## Conclusion

Neural Architecture Search in NNI provides a powerful framework for automatically discovering optimal neural network architectures. By leveraging NNI's modular design, you can define custom search spaces, implement specialized search strategies, and efficiently evaluate candidate architectures to find the best performing neural networks for your specific tasks.

---

# Page: Model Compression

# Model Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dependencies/recommended.txt](dependencies/recommended.txt)
- [dependencies/recommended_gpu.txt](dependencies/recommended_gpu.txt)
- [dependencies/recommended_gpu_legacy.txt](dependencies/recommended_gpu_legacy.txt)
- [dependencies/recommended_legacy.txt](dependencies/recommended_legacy.txt)
- [dependencies/required.txt](dependencies/required.txt)
- [docs/source/compression/setting.rst](docs/source/compression/setting.rst)
- [examples/concrete_tracer/concrete_trace_distilbert.py](examples/concrete_tracer/concrete_trace_distilbert.py)
- [examples/concrete_tracer/concrete_trace_yolov3.py](examples/concrete_tracer/concrete_trace_yolov3.py)
- [examples/concrete_tracer/concrete_trace_yolov5.py](examples/concrete_tracer/concrete_trace_yolov5.py)
- [nni/common/concrete_trace_utils/concrete_proxy.py](nni/common/concrete_trace_utils/concrete_proxy.py)
- [nni/common/concrete_trace_utils/concrete_tracer.py](nni/common/concrete_trace_utils/concrete_tracer.py)
- [nni/common/concrete_trace_utils/operator_patcher.py](nni/common/concrete_trace_utils/operator_patcher.py)
- [nni/common/concrete_trace_utils/utils.py](nni/common/concrete_trace_utils/utils.py)
- [nni/common/graph_utils.py](nni/common/graph_utils.py)
- [nni/compression/utils/deepspeed_config.py](nni/compression/utils/deepspeed_config.py)
- [nni/compression/utils/evaluator.py](nni/compression/utils/evaluator.py)
- [pipelines/templates/install-dependencies.yml](pipelines/templates/install-dependencies.yml)
- [test/algo/compression/pruning/test_auto_conv.py](test/algo/compression/pruning/test_auto_conv.py)
- [test/algo/compression/pruning/test_concrete_trace_dce.py](test/algo/compression/pruning/test_concrete_trace_dce.py)
- [test/algo/compression/pruning/test_concrete_trace_mix_trace.py](test/algo/compression/pruning/test_concrete_trace_mix_trace.py)
- [test/algo/compression/pruning/test_concrete_trace_mmdetection.py](test/algo/compression/pruning/test_concrete_trace_mmdetection.py)

</details>



Model Compression in NNI (Neural Network Intelligence) provides algorithms and tools to reduce the complexity and computational requirements of deep learning models while maintaining accuracy. This page documents the model compression functionalities available in NNI, including pruning, quantization, and knowledge distillation techniques.

For information about hyperparameter optimization, see [Hyperparameter Optimization](#3.1). For neural architecture search, see [Neural Architecture Search](#3.2).

## Overview of Model Compression

Neural networks often contain redundant parameters and computations that can be reduced without significantly impacting model performance. Model compression addresses this by:

1. **Reducing model size**: Decreasing memory requirements for storage and deployment
2. **Accelerating inference speed**: Enabling faster predictions
3. **Lowering computational requirements**: Making models deployable on resource-constrained devices

NNI's model compression toolkit offers three main approaches:

```mermaid
flowchart TD
    OrigModel["Original Model"]
    CompModel["Compressed Model"]
    
    OrigModel --> |"Compression"| CompModel
    
    subgraph "Compression Techniques"
        Pruning["Pruning: Remove redundant connections"]
        Quantization["Quantization: Reduce numerical precision"]
        Distillation["Knowledge Distillation: Transfer knowledge to smaller model"]
    end
    
    Pruning --> CompModel
    Quantization --> CompModel
    Distillation --> CompModel
```

Sources: `nni/compression/utils/evaluator.py`, `docs/source/compression/setting.rst`

## Model Compression Architecture

NNI's model compression module integrates with the overall NNI system architecture, focusing on optimizing model structures and parameters after training:

```mermaid
flowchart LR
    User["User"] --> |"configures"| Config["Compression Config"]
    
    subgraph "Model Compression Framework"
        Tracer["Concrete Tracer"]
        Algorithms["Compression Algorithms"]
        Settings["Compression Settings"]
        Evaluator["Evaluator"]
    end
    
    Config --> Algorithms
    Model["User Model"] --> Tracer
    Tracer --> Algorithms
    Settings --> Algorithms
    Algorithms --> CompressedModel["Compressed Model"]
    Evaluator --> |"evaluates"| CompressedModel
    
    CompressedModel --> |"results"| User
```

Sources: `nni/common/concrete_trace_utils/concrete_tracer.py`, `nni/compression/utils/evaluator.py`

## Compression Techniques

### Pruning

Pruning removes redundant weights, connections, or channels from a neural network. NNI provides various pruning strategies including:

1. **Fine-grained (weight) pruning**: Removes individual weights
2. **Channel/Filter pruning**: Removes entire channels or filters
3. **Pattern-based pruning**: Removes weights following specific patterns
4. **Structured pruning**: Removes weights in a structured manner to maintain hardware efficiency

NNI implements pruning using masks to simulate the effect before actually modifying the model structure. This allows for iterative pruning with retraining.

```mermaid
flowchart LR
    subgraph "Pruning Process"
        direction TB
        Config["Pruning Config"] --> Pruner["Pruner Module"]
        Pruner --> Masking["Mask Generation"]
        Masking --> SimulPrune["Simulated Pruning"]
        SimulPrune --> Retraining["Fine-tuning"]
        Retraining --> ModelSpeedup["Model Speedup"]
    end
    
    Original["Original Model"] --> Pruner
    ModelSpeedup --> PrunedModel["Pruned Model"]
```

Sources: `test/algo/compression/pruning/test_auto_conv.py`, `test/algo/compression/pruning/test_concrete_trace_mmdetection.py`

### Quantization

Quantization reduces the precision of weights, activations, and other computations in a model. NNI supports:

1. **Post-training quantization**: Directly quantizes a trained model
2. **Quantization-aware training**: Incorporates quantization effects during training
3. **Mixed-precision quantization**: Uses different bit-widths for different layers

Quantization can be applied at different granularity levels, from per-tensor to per-channel or even per-element.

```mermaid
flowchart LR
    subgraph "Quantization Process"
        direction TB
        Config["Quantization Config"] --> Quantizer["Quantizer Module"]
        Quantizer --> CalibData["Calibration Data Analysis"]
        CalibData --> QParam["Quantization Parameters"]
        QParam --> SimulQuant["Simulated Quantization"]
        SimulQuant --> Retraining["Fine-tuning (Optional)"]
    end
    
    Original["Original Model"] --> Quantizer
    Retraining --> QuantizedModel["Quantized Model"]
```

Sources: `docs/source/compression/setting.rst`

### Knowledge Distillation

Knowledge distillation transfers knowledge from a large model (teacher) to a smaller model (student). This technique leverages the "dark knowledge" in the teacher's output distributions to guide the student's training.

```mermaid
flowchart LR
    subgraph "Knowledge Distillation Process"
        direction TB
        TeacherModel["Teacher Model (Large)"] --> FeatureExtr["Feature Extraction"]
        StudentModel["Student Model (Small)"] --> StudentOutput["Student Output"]
        FeatureExtr --> TeacherOutput["Teacher Output/Features"]
        TeacherOutput --> DistillLoss["Distillation Loss"]
        StudentOutput --> DistillLoss
        DistillLoss --> Training["Student Training"]
    end
    
    Training --> FinalStudent["Compressed Student Model"]
```

Sources: `docs/source/compression/setting.rst`

## Key Components

### Concrete Tracer

The Concrete Tracer is a crucial component that captures the model's execution graph with concrete values instead of symbolic tracing. This enables accurate handling of complex control flows that depend on input values, making it possible to compress models with conditional logic.

```mermaid
classDiagram
    class ConcreteTracer {
        -scope: Scope
        -module_stack: OrderedDict
        -node_name_to_scope: Dict
        +trace(root, concrete_args)
        +create_proxy(kind, target, args, kwargs)
        +run_target(kind, target, args, kwargs)
    }
    
    class ConcreteProxy {
        -node: Node
        -value: Any
        -tracer: ConcreteTracer
        +__call__(*args, **kwargs)
        +__getattr__(k)
        +__bool__()
    }
    
    class OperatorPatcherContext {
        +patch_run(func, *args, **kwargs)
    }
    
    ConcreteTracer --> ConcreteProxy : creates
    ConcreteTracer --> OperatorPatcherContext : uses
```

Sources: `nni/common/concrete_trace_utils/concrete_tracer.py`, `nni/common/concrete_trace_utils/concrete_proxy.py`, `nni/common/concrete_trace_utils/operator_patcher.py`

The Concrete Tracer provides:

1. **Dynamic control flow support**: Can trace models with if-statements and loops
2. **Real value propagation**: Uses actual computation results during tracing
3. **Operator patching**: Transforms operators like `is`, `not`, and `in` to traceable functions
4. **Complex model support**: Demonstrated to work with modern architectures like YOLO, DistilBERT, etc.

### Compression Settings

Compression Settings are templates that describe how to apply compression techniques to different module types. NNI provides default settings for common modules and allows users to register custom settings.

```mermaid
flowchart TD
    Setting["Compression Setting"]
    Setting --> |"Defines for"| PruningSetting["Pruning Setting"]
    Setting --> |"Defines for"| QuantSetting["Quantization Setting"]
    Setting --> |"Defines for"| DistillSetting["Distillation Setting"]
    
    PruningSetting --> |"contains"| WeightConfig["Weight Configuration"]
    PruningSetting --> |"contains"| BiasConfig["Bias Configuration"]
    
    QuantSetting --> |"contains"| InputConfig["Input Configuration"]
    QuantSetting --> |"contains"| WeightConfigQ["Weight Configuration"]
    QuantSetting --> |"contains"| OutputConfig["Output Configuration"]
    
    ConfigList["Config List"] --> |"references"| Setting
    CustomSetting["Custom Module Setting"] --> |"registers to"| Setting
```

Sources: `docs/source/compression/setting.rst`

### Evaluator

The Evaluator is a package for the training & evaluation process during compression. It provides interfaces to intervene in the training process, collect intermediate information, and modify the training loop.

```mermaid
classDiagram
    class Evaluator {
        +bind_model(model, param_names_map)
        +unbind_model()
        +patch_loss(patch)
        +revert_loss()
        +patch_optimizer_step(before_step_tasks, after_step_tasks)
        +revert_optimizer_step()
        +register_hooks(hooks)
        +train(max_steps, max_epochs)
        +evaluate()
    }
    
    class LightningEvaluator {
        -trainer: pl.Trainer
        -data_module: pl.LightningDataModule
        -_dummy_input: Any
        +train(max_steps, max_epochs)
        +evaluate()
    }
    
    class Hook {
        +register()
        +remove()
    }
    
    Evaluator <|-- LightningEvaluator
    Evaluator --> Hook : manages
```

Sources: `nni/compression/utils/evaluator.py`

## Workflow for Model Compression

The typical workflow for applying model compression in NNI involves:

1. **Configure**: Define a compression configuration
2. **Create Compressor**: Initialize the appropriate compressor (pruner/quantizer)
3. **Apply Compression**: Execute the compression process
4. **Fine-tune**: Retrain the model to recover accuracy
5. **Speed-up**: Convert the model to an actual smaller structure

```mermaid
sequenceDiagram
    participant User
    participant Model as Model
    participant Tracer as ConcreteTracer
    participant Compressor as Compressor
    participant Evaluator as Evaluator
    
    User->>Model: Create model
    User->>Compressor: Configure compression
    Compressor->>Tracer: Trace model
    Tracer-->>Compressor: Return traced model
    
    Compressor->>Model: Apply masks/quantization
    User->>Evaluator: Initialize evaluator
    Evaluator->>Model: Fine-tune compressed model
    
    Compressor->>Model: Convert to actual compressed structure
    Model-->>User: Return compressed model
```

Sources: `test/algo/compression/pruning/test_auto_conv.py`, `examples/concrete_tracer/concrete_trace_distilbert.py`

## Usage Examples

### Basic Pruning Example

A simple example of applying L1-norm pruning to a CNN model:

```python
from nni.compression.pruning import L1NormPruner
from nni.compression.speedup import ModelSpeedup

# Define the model
model = YourModel()

# Define pruning configuration
config_list = [{
    'op_types': ['Conv2d'],  # Target layers to prune
    'sparsity': 0.5          # Target sparsity level
}]

# Create pruner
pruner = L1NormPruner(model=model, config_list=config_list)

# Apply pruning
pruned_model, masks = pruner.compress()

# Generate a smaller model
dummy_input = torch.rand(1, 3, 224, 224)  # Example input
speedup_model = ModelSpeedup(model, dummy_input, masks).speedup_model()
```

Sources: `test/algo/compression/pruning/test_auto_conv.py`

### Using Concrete Tracer with Complex Models

For models with complex control flow, using the Concrete Tracer ensures accurate model analysis:

```python
import torch
from nni.common.concrete_trace_utils import concrete_trace

# Load model
model = YourComplexModel()

# Create dummy input
dummy_input = torch.rand(16, 3, 224, 224)

# Trace the model with concrete values
traced_model = concrete_trace(model, {'x': dummy_input})

# Now you can apply compression to the traced model
```

Sources: `examples/concrete_tracer/concrete_trace_yolov5.py`, `examples/concrete_tracer/concrete_trace_distilbert.py`

## Advanced Topics

### Custom Compression Settings

For custom modules or special compression requirements, you can register custom compression settings:

```python
from nni.compression.base.setting import PruningSetting, QuantizationSetting

# Define custom pruning setting for a module type
customized_pruning_setting = {
    'weight': {
        'sparse_ratio': None,
        'granularity': 'out_channel',  # Prune by output channels
        'apply_method': 'mul',
    },
    'bias': {
        'align': {
            'module_name': None,
            'target_name': 'weight',
            'dims': [0],
        },
        'apply_method': 'mul',
    }
}

# Register the setting
PruningSetting.register('YourCustomModule', customized_pruning_setting)
```

Sources: `docs/source/compression/setting.rst`

### Integration with Deep Learning Frameworks

NNI's model compression supports integration with popular frameworks:

1. **PyTorch Lightning**: Through `LightningEvaluator` for training/evaluation during compression
2. **DeepSpeed**: For distributed training of compressed models
3. **Hugging Face Transformers**: For compressing transformer-based models

Sources: `nni/compression/utils/evaluator.py`, `nni/compression/utils/deepspeed_config.py`

## Dependencies for Model Compression

The model compression module has specific dependencies beyond NNI's core requirements:

- PyTorch (1.13.1+ or 2.0.0+)
- MMCV and MMDetection (for certain model types)
- ONNX and ONNX Runtime (for model export)
- Torchvision (for computer vision models)

GPU dependencies are defined separately for optimal performance with CUDA-enabled compression.

Sources: `dependencies/required.txt`, `dependencies/recommended_gpu.txt`, `dependencies/recommended_gpu_legacy.txt`

## Summary

NNI's model compression module provides a comprehensive toolkit for applying pruning, quantization, and knowledge distillation to deep learning models. The unique Concrete Tracer enables compression of complex models with dynamic control flow, while the flexible compression settings allow for customization across different module types.

By following the documented workflows and examples, users can effectively reduce model size, accelerate inference, and deploy models on resource-constrained devices while maintaining acceptable accuracy.

---

# Page: Experiment Management

# Experiment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nni/experiment/config/base.py](nni/experiment/config/base.py)
- [nni/experiment/config/convert.py](nni/experiment/config/convert.py)
- [nni/experiment/config/experiment_config.py](nni/experiment/config/experiment_config.py)
- [nni/experiment/experiment.py](nni/experiment/experiment.py)
- [nni/experiment/launcher.py](nni/experiment/launcher.py)
- [nni/experiment/management.py](nni/experiment/management.py)
- [nni/recoverable.py](nni/recoverable.py)
- [nni/runtime/log.py](nni/runtime/log.py)
- [nni/runtime/msg_dispatcher.py](nni/runtime/msg_dispatcher.py)
- [nni/tools/nnictl/launcher.py](nni/tools/nnictl/launcher.py)
- [nni/tuner.py](nni/tuner.py)
- [test/ut/experiment/assets/trial_sklearn.py](test/ut/experiment/assets/trial_sklearn.py)
- [test/ut/experiment/test_config_base.py](test/ut/experiment/test_config_base.py)
- [test/ut/experiment/test_experiment.py](test/ut/experiment/test_experiment.py)
- [ts/nni_manager/.mocharc.json](ts/nni_manager/.mocharc.json)
- [ts/nni_manager/package.json](ts/nni_manager/package.json)
- [ts/nni_manager/test/core/nnimanager.test.ts](ts/nni_manager/test/core/nnimanager.test.ts)
- [ts/nni_manager/test/extensions/experimentManager.test.ts](ts/nni_manager/test/extensions/experimentManager.test.ts)
- [ts/nni_manager/test/mock/trainingService.ts](ts/nni_manager/test/mock/trainingService.ts)
- [ts/webui/package.json](ts/webui/package.json)
- [ts/webui/src/components/experiment/trialdetail/ChangeColumnComponent.tsx](ts/webui/src/components/experiment/trialdetail/ChangeColumnComponent.tsx)
- [ts/webui/src/components/experiment/trialdetail/table/tableFunction/CompareIndex.tsx](ts/webui/src/components/experiment/trialdetail/table/tableFunction/CompareIndex.tsx)
- [ts/webui/src/components/nav/slideNav/NNItabs.tsx](ts/webui/src/components/nav/slideNav/NNItabs.tsx)
- [ts/webui/src/index.tsx](ts/webui/src/index.tsx)
- [ts/webui/src/static/model/localStorage.ts](ts/webui/src/static/model/localStorage.ts)
- [ts/webui/src/static/model/searchspace.ts](ts/webui/src/static/model/searchspace.ts)
- [ts/webui/src/static/style/nav/slideNavBtns.scss](ts/webui/src/static/style/nav/slideNavBtns.scss)

</details>



## Overview

This document covers the management of NNI experiments - the process of creating, configuring, running, monitoring, and controlling hyperparameter optimization experiments. Experiment management encompasses the full lifecycle of experiments from initialization to completion, including features like resuming interrupted experiments and visualizing results.

For information about specific training services, refer to [Training Services](#2.2).
For details on WebUI visualization, see [Web UI](#2.3).

## Experiment Lifecycle

```mermaid
flowchart TD
    subgraph "User Actions"
        Create["Create Experiment"]
        Configure["Configure Parameters"]
        Start["Start Experiment"]
        Monitor["Monitor Progress"]
        Update["Update Experiment"]
        Stop["Stop Experiment"]
        Resume["Resume Experiment"]
        View["View Results"]
    end

    subgraph "System States"
        Init["INITIALIZED"]
        Running["RUNNING"]
        NoMore["NO_MORE_TRIAL"]
        Stopping["STOPPING"]
        Stopped["STOPPED"]
        Viewing["VIEWED"]
        Error["ERROR"]
    end

    Create --> Configure
    Configure --> Start
    Start --> Init
    Init --> Running
    Running --> |"Max trials reached"| NoMore
    Running --> |"User stop"| Stopping
    NoMore --> Stopping
    Stopping --> Stopped
    Running --> |"Error occurs"| Error
    Stopped --> Resume
    Resume --> Running
    Stopped --> View
    View --> Viewing
```

The diagram above shows the lifecycle of an NNI experiment. Experiments can be created via Python API or command-line interface, configured with parameters, started, monitored, stopped, resumed, and viewed.

Sources: [nni/experiment/experiment.py:46-398](), [nni/tools/nnictl/launcher.py:19-130]()

## Key Components

```mermaid
graph TD
    subgraph "User Interface"
        PyAPI["Python API\n(Experiment class)"]
        CLI["Command Line Interface\n(nnictl)"]
    end

    subgraph "Core Components"
        ExpConfig["ExperimentConfig"]
        Launcher["Experiment Launcher"]
        NNIManager["NNI Manager"]
        MsgDispatcher["Message Dispatcher"]
    end

    subgraph "Execution Environment"
        TrainingService["Training Services"]
        Tuner["Tuner/Assessor"]
        Storage["Experiment Storage"]
        Trials["Trial Jobs"]
    end

    PyAPI --> ExpConfig
    CLI --> ExpConfig
    PyAPI --> Launcher
    CLI --> Launcher
    
    ExpConfig --> Launcher
    Launcher --> NNIManager
    NNIManager --> TrainingService
    NNIManager --> Tuner
    NNIManager --> MsgDispatcher
    
    TrainingService --> Trials
    Tuner --> MsgDispatcher
    MsgDispatcher --> Tuner
    NNIManager --> Storage
```

Sources: [nni/experiment/experiment.py:46-398](), [nni/experiment/launcher.py:87-156](), [nni/runtime/msg_dispatcher.py:69-257]()

## Experiment Configuration

NNI experiments are configured through the `ExperimentConfig` class, which specifies all settings for an experiment including:

| Parameter | Description |
|-----------|-------------|
| experiment_name | Name of the experiment (optional) |
| search_space | Search space definition for hyperparameters |
| trial_command | Command to execute for each trial |
| trial_code_directory | Directory containing the trial code |
| trial_concurrency | Number of trials to run simultaneously |
| trial_gpu_number | GPUs per trial (optional) |
| max_experiment_duration | Maximum experiment duration (e.g., "1h") |
| max_trial_number | Maximum number of trials to run |
| tuner | Tuner configuration |
| assessor | Assessor configuration (optional) |
| training_service | Training service (local, remote, etc.) |

Configuration can be provided either through YAML files or programmatically:

```python
# Example of programmatic configuration
experiment = Experiment('local')
experiment.config.trial_command = 'python trial.py'
experiment.config.trial_code_directory = '.'
experiment.config.search_space = {'lr': {'_type': 'uniform', '_value': [0.0001, 0.1]}}
experiment.config.tuner.name = 'TPE'
experiment.config.max_trial_number = 100
experiment.config.trial_concurrency = 2
```

Sources: [nni/experiment/config/experiment_config.py:26-203](), [nni/experiment/config/base.py:20-286]()

## Creating and Running Experiments

### Python API

```python
# Create experiment
experiment = Experiment('local')  # Or pass an ExperimentConfig object
experiment.config.trial_command = 'python trial.py'
experiment.config.trial_code_directory = '.'
experiment.config.search_space = {...}
experiment.config.tuner.name = 'Random'
experiment.config.max_trial_number = 10
experiment.config.trial_concurrency = 2

# Run experiment
experiment.run()  # Blocking call until experiment finishes
# Or
experiment.start()  # Non-blocking call
```

### Command Line Interface

```bash
# Create experiment
nnictl create --config config.yml

# Run in foreground
nnictl create --config config.yml --foreground
```

Sources: [nni/experiment/experiment.py:214-236](), [nni/tools/nnictl/launcher.py:19-85]()

## Experiment Storage Structure

NNI experiments are stored in the directory specified by `experiment_working_directory` (defaults to `~/nni-experiments`):

```mermaid
graph TD
    subgraph "Experiment Directory Structure"
        RootDir["~/nni-experiments/"]
        ExpDir["<experiment_id>/"]
        LogDir["log/"]
        DBDir["db/"]
        
        RootDir --> ExpDir
        ExpDir --> LogDir
        ExpDir --> DBDir
        
        LogDir --> ExpLog["experiment.log"]
        LogDir --> ManLog["nnimanager.log"]
        LogDir --> DispLog["dispatcher.log"]
        
        DBDir --> SQLiteDB["nni.sqlite"]
    end
```

The SQLite database stores experiment metadata, trial job information, and metrics. Log files record detailed information about the experiment execution.

Sources: [nni/experiment/launcher.py:106-113](), [nni/runtime/log.py:116-145]()

## Managing Running Experiments

Once an experiment is running, you can:

1. **Monitor progress** via Web UI or API:
   ```python
   # Get experiment status
   status = experiment.get_status()
   
   # Get trial jobs
   trial_jobs = experiment.list_trial_jobs()
   
   # Get job statistics
   stats = experiment.get_job_statistics()
   ```

2. **Update experiment parameters**:
   ```python
   # Update trial concurrency
   experiment.update_trial_concurrency(4)
   
   # Update max trial number
   experiment.update_max_trial_number(200)
   
   # Update search space
   experiment.update_search_space(new_search_space)
   ```

3. **Stop the experiment**:
   ```python
   experiment.stop()
   ```

Sources: [nni/experiment/experiment.py:404-617](), [nni/experiment/rest.py]()

## Resuming and Viewing Experiments

NNI allows resuming stopped experiments and viewing experiment results without continuing the experiment:

```python
# Resume an experiment - continue running more trials
experiment = Experiment(None, id='existing_experiment_id')
experiment.resume()

# View an experiment - examine results without running more trials
experiment = Experiment(None, id='existing_experiment_id')
experiment.view()
```

Via command line:

```bash
# Resume an experiment
nnictl resume <experiment_id>

# View an experiment
nnictl view <experiment_id>
```

The key difference:
- **Resume**: Restarts the NNI manager to continue running more trials
- **View**: Starts the manager in read-only mode, allowing access to results without running new trials

Sources: [nni/experiment/experiment.py:328-402](), [nni/tools/nnictl/launcher.py:86-130]()

## Checkpoint Mechanism

NNI implements a checkpoint mechanism to support resuming experiments:

1. **save_checkpoint()**: Called when stopping an experiment, preserves the experiment state
2. **load_checkpoint()**: Called when resuming an experiment, restores the experiment state
3. **has_checkpoint()**: Checks if a checkpoint exists for the experiment

When an experiment is resumed:
1. The experiment configuration is loaded from the checkpoint
2. The NNI manager is started with the restored state
3. The experiment continues from where it left off

Sources: [nni/experiment/experiment.py:251-267](), [nni/experiment/experiment.py:268-298](), [nni/recoverable.py:9-52]()

## Web UI Integration

Experiments can be monitored and managed through the Web UI, which provides:

1. **Overview**: Experiment status, trial statistics, top trials
2. **Trial Details**: Detailed information about each trial
3. **Visualization**: Graphs showing parameter relationships and performance

The Web UI is served at `http://<nni_manager_ip>:<port>` (default: http://localhost:8080).

```mermaid
graph LR
    subgraph "NNI Experiment Management"
        NNIManager["NNI Manager\n(ts/nni_manager)"]
        RESTServer["REST Server"]
        WebUI["Web UI\n(ts/webui)"]
        
        NNIManager --- RESTServer
        RESTServer --- WebUI
    end
    
    User["User"] --- |"http://localhost:8080"| WebUI
```

Through the Web UI, users can:
- View experiment status and progress
- Check trial details and performance
- Compare different trials
- Visualize hyperparameter importance
- Add customized trials manually

Sources: [ts/webui/src/index.tsx:1-41](), [ts/webui/package.json:1-116]()

## Summary

NNI's experiment management system provides a comprehensive set of features for the entire lifecycle of hyperparameter optimization experiments:

1. **Configuration**: Flexible experiment setup through YAML or Python API
2. **Execution**: Running trials on various platforms with customizable concurrency
3. **Monitoring**: Real-time tracking of experiment progress
4. **Control**: Updating parameters, adding trials, early stopping
5. **Persistence**: Checkpoint mechanism for resuming experiments
6. **Visualization**: Web UI for result analysis and comparison

By leveraging these capabilities, users can efficiently manage large-scale hyperparameter optimization experiments while maintaining full control over the process.

---

# Page: Creating Experiments

# Creating Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/trials/benchmarking/automlbenchmark/nni/extensions/NNI/tuners.py](examples/trials/benchmarking/automlbenchmark/nni/extensions/NNI/tuners.py)
- [examples/trials/mnist-tfv1/launch_hybrid.py](examples/trials/mnist-tfv1/launch_hybrid.py)
- [examples/trials/mnist-tfv2/config_hybrid.yml](examples/trials/mnist-tfv2/config_hybrid.yml)
- [examples/trials/mnist-tfv2/launch.py](examples/trials/mnist-tfv2/launch.py)
- [examples/trials/sklearn/classification/python_api_connect.ipynb](examples/trials/sklearn/classification/python_api_connect.ipynb)
- [examples/trials/sklearn/classification/python_api_start.ipynb](examples/trials/sklearn/classification/python_api_start.ipynb)
- [nni/experiment/__init__.py](nni/experiment/__init__.py)
- [nni/experiment/config/base.py](nni/experiment/config/base.py)
- [nni/experiment/config/convert.py](nni/experiment/config/convert.py)
- [nni/experiment/config/experiment_config.py](nni/experiment/config/experiment_config.py)
- [nni/experiment/experiment.py](nni/experiment/experiment.py)
- [nni/experiment/launcher.py](nni/experiment/launcher.py)
- [nni/experiment/management.py](nni/experiment/management.py)
- [nni/experiment/rest.py](nni/experiment/rest.py)
- [nni/runtime/log.py](nni/runtime/log.py)
- [nni/tools/nnictl/launcher.py](nni/tools/nnictl/launcher.py)
- [test/ut/experiment/assets/trial_sklearn.py](test/ut/experiment/assets/trial_sklearn.py)
- [test/ut/experiment/test_config_base.py](test/ut/experiment/test_config_base.py)
- [test/ut/experiment/test_experiment.py](test/ut/experiment/test_experiment.py)
- [ts/nni_manager/training_service/common/trialConfigMetadataKey.ts](ts/nni_manager/training_service/common/trialConfigMetadataKey.ts)

</details>



This page provides a comprehensive guide to creating experiments in NNI (Neural Network Intelligence). It explains the different approaches to create experiments, the essential configuration options, and how to start an experiment. For information about managing running experiments, see [Managing Experiments](#4.2).

## Experiment Creation Approaches

There are two main approaches to create experiments in NNI:

1. **Python API**: Programmatically create and configure experiments using the `Experiment` class
2. **Command-line Interface**: Create experiments using the `nnictl` command with a YAML configuration file

The following diagram illustrates the two approaches and their relationship to NNI's components:

```mermaid
flowchart TD
    subgraph "User Interfaces"
        pyAPI["Python API\n(Experiment class)"]
        cli["Command Line\n(nnictl create)"]
    end
    
    subgraph "Configuration"
        expConfig["ExperimentConfig"]
        yamlConfig["YAML Config File"]
    end
    
    subgraph "NNI Core"
        manager["NNI Manager"]
        tuner["Tuner/Assessor"]
        ts["Training Service"]
    end
    
    pyAPI --> expConfig
    cli --> yamlConfig
    yamlConfig --> |converted to| expConfig
    expConfig --> manager
    manager --> tuner
    manager --> ts
    
    style pyAPI fill:#f5f5f5,stroke:#333,stroke-width:1px
    style cli fill:#f5f5f5,stroke:#333,stroke-width:1px
    style expConfig fill:#f5f5f5,stroke:#333,stroke-width:1px
    style yamlConfig fill:#f5f5f5,stroke:#333,stroke-width:1px
    style manager fill:#f5f5f5,stroke:#333,stroke-width:1px
    style tuner fill:#f5f5f5,stroke:#333,stroke-width:1px
    style ts fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [nni/experiment/experiment.py:83-298](nni/experiment/experiment.py:83-298), [nni/tools/nnictl/launcher.py:19-84](nni/tools/nnictl/launcher.py:19-84)

## Creating Experiments with Python API

### Initializing the Experiment Object

To create an experiment using the Python API, first initialize an `Experiment` object:

```python
from nni.experiment import Experiment

# Create an experiment using a specific training service
experiment = Experiment('local')  # Use local training service

# Or create a hybrid experiment with multiple training services
experiment = Experiment(['local', 'remote'])

# Optionally specify an experiment ID (useful for resuming experiments)
experiment = Experiment('local', id='my_experiment_id')
```

The `Experiment` constructor takes two optional parameters:
- `config_or_platform`: Either an `ExperimentConfig` object or a string/list of strings specifying the training service platform(s)
- `id`: A unique identifier for the experiment (if not specified, a random ID will be generated)

Sources: [nni/experiment/experiment.py:83-112](nni/experiment/experiment.py:83-112)

### Configuring the Experiment

After initializing the experiment, you need to configure it by setting properties on the `experiment.config` object:

```python
# Set basic experiment properties
experiment.config.experiment_name = 'My NNI Experiment'
experiment.config.trial_concurrency = 2
experiment.config.max_trial_number = 10
experiment.config.max_experiment_duration = '1h'  # 1 hour

# Configure search space
experiment.config.search_space = {
    "learning_rate": {"_type": "uniform", "_value": [0.0001, 0.1]},
    "batch_size": {"_type": "choice", "_value": [16, 32, 64, 128]}
}
# Or load from file:
# experiment.config.search_space_file = 'search_space.json'

# Configure trial execution
experiment.config.trial_command = 'python3 trial.py'
experiment.config.trial_code_directory = './code'
experiment.config.trial_gpu_number = 1

# Configure tuner
experiment.config.tuner.name = 'TPE'  # Built-in tuner
experiment.config.tuner.class_args = {'optimize_mode': 'maximize'}

# Configure training service specific options
experiment.config.training_service.use_active_gpu = True  # For local training service
```

The following diagram shows the key elements of experiment configuration:

```mermaid
classDiagram
    class ExperimentConfig {
        experiment_name: str
        search_space: dict
        search_space_file: path
        trial_command: str
        trial_code_directory: path
        trial_concurrency: int
        trial_gpu_number: int
        max_experiment_duration: str
        max_trial_number: int
        tuner: AlgorithmConfig
        assessor: AlgorithmConfig
        training_service: TrainingServiceConfig
    }
    
    ExperimentConfig --> AlgorithmConfig
    ExperimentConfig --> TrainingServiceConfig
    
    class AlgorithmConfig {
        name: str
        class_args: dict
    }
    
    class TrainingServiceConfig {
        platform: str
    }
    
    class LocalConfig {
        platform: "local"
        use_active_gpu: bool
        max_trial_number_per_gpu: int
        gpu_indices: list
    }
    
    class RemoteConfig {
        platform: "remote"
        reuse_mode: bool
        machine_list: list[RemoteMachineConfig]
    }
    
    TrainingServiceConfig <|-- LocalConfig
    TrainingServiceConfig <|-- RemoteConfig
```

Sources: [nni/experiment/config/experiment_config.py:64-85](nni/experiment/config/experiment_config.py:64-85)

### Running the Experiment

After configuration, start the experiment using the `run()` method:

```python
# Start the experiment
experiment.run(8080)  # Use port 8080 for the NNI web UI
```

The `run()` method accepts the following parameters:

- `port` (int, default 8080): The port for the web UI and REST server
- `wait_completion` (bool, default True): Whether to block until the experiment finishes
- `debug` (bool, default False): Whether to start in debug mode with more verbose logging

If you set `wait_completion=False`, the method will return immediately and the experiment will continue running in the background:

```python
# Start experiment in background
experiment.run(8080, wait_completion=False)
```

Sources: [nni/experiment/experiment.py:214-236](nni/experiment/experiment.py:214-236)

## Creating Experiments with YAML Config

### Structure of a Configuration File

You can also create experiments using a YAML configuration file. The file should contain all necessary experiment parameters:

```yaml
# Basic experiment settings
experimentName: My NNI Experiment
trialConcurrency: 2
maxTrialNumber: 10
maxExperimentDuration: 1h

# Search space can be defined directly in YAML
searchSpace:
  learning_rate:
    _type: uniform
    _value: [0.0001, 0.1]
  batch_size:
    _type: choice
    _value: [16, 32, 64, 128]
# Or reference a file
# searchSpaceFile: search_space.json

# Trial execution settings
trialCommand: python3 trial.py
trialCodeDirectory: ./code
trialGpuNumber: 1

# Tuner configuration
tuner:
  name: TPE
  classArgs:
    optimize_mode: maximize

# Training service configuration
trainingService:
  platform: local
  useActiveGpu: true
```

Sources: [nni/experiment/config/experiment_config.py:64-85](nni/experiment/config/experiment_config.py:64-85), [examples/trials/mnist-tfv2/config_hybrid.yml:1-62](examples/trials/mnist-tfv2/config_hybrid.yml:1-62)

### Using nnictl create

After creating the YAML file, use the `nnictl create` command to start the experiment:

```bash
nnictl create --config config.yml --port 8080
```

Behind the scenes, NNI reads the YAML file, converts it to an `ExperimentConfig` object, and starts the experiment similar to the Python API approach.

Sources: [nni/tools/nnictl/launcher.py:19-84](nni/tools/nnictl/launcher.py:19-84)

## Experiment Creation Process

The following diagram illustrates what happens when you create an experiment:

```mermaid
sequenceDiagram
    participant User
    participant Experiment
    participant NNIManager
    participant TrainingService
    participant WebUI
    
    User->>Experiment: create(platform)
    User->>Experiment: config.set_parameters()
    User->>Experiment: run(port)
    Experiment->>Experiment: validate config
    Experiment->>Experiment: start_logging()
    Experiment->>NNIManager: start_nni_manager(port, debug)
    NNIManager-->>WebUI: start_web_server(port)
    NNIManager-->>Experiment: return process handle
    Experiment->>NNIManager: POST /experiment with config
    NNIManager->>TrainingService: setup()
    NNIManager->>User: Show Web UI URLs
    
    Note over User,WebUI: Experiment is now running
```

When you create and run an experiment, the following happens:

1. The `Experiment` object validates and canonicalizes the configuration
2. Experiment logging is set up in the experiment working directory
3. The NNI Manager process is started (a Node.js process)
4. The configuration is sent to the NNI Manager via REST API
5. The NNI Manager initializes the tuner/assessor and training service
6. The experiment is registered in the local database for later resuming
7. The Web UI is started for monitoring the experiment

Sources: [nni/experiment/experiment.py:140-164](nni/experiment/experiment.py:140-164), [nni/experiment/launcher.py:88-155](nni/experiment/launcher.py:88-155)

### Experiment Directory Structure

Each experiment creates a directory structure in the experiment working directory (default: `~/nni-experiments/<experiment_id>`):

```
~/nni-experiments/
└── <experiment_id>/
    ├── checkpoint/         # Checkpoint data for resuming
    ├── log/
    │   ├── experiment.log  # Experiment logs
    │   ├── nnictl_stderr.log
    │   └── nnictl_stdout.log
    └── trials/             # Trial execution results
```

Sources: [nni/experiment/launcher.py:88-155](nni/experiment/launcher.py:88-155), [nni/runtime/log.py:115-137](nni/runtime/log.py:115-137)

## Common Configuration Examples

### Local Training Service

For running experiments on the local machine:

```python
experiment = Experiment('local')
experiment.config.trial_command = 'python3 trial.py'
experiment.config.trial_code_directory = './code'
experiment.config.trial_concurrency = 2
experiment.config.max_trial_number = 10
experiment.config.search_space = {...}
experiment.config.tuner.name = 'TPE'
experiment.config.tuner.class_args = {'optimize_mode': 'maximize'}
experiment.config.training_service.use_active_gpu = True  # Use active GPUs
experiment.config.training_service.gpu_indices = [0, 1]  # Specify GPU indices
experiment.run(8080)
```

Sources: [examples/trials/mnist-tfv2/launch.py:10-31](examples/trials/mnist-tfv2/launch.py:10-31)

### Remote Training Service

For running experiments on remote machines:

```python
from nni.experiment import Experiment, RemoteMachineConfig

experiment = Experiment('remote')
experiment.config.trial_command = 'python3 trial.py'
experiment.config.trial_code_directory = './code'
experiment.config.trial_concurrency = 2
experiment.config.max_trial_number = 10
experiment.config.search_space = {...}
experiment.config.tuner.name = 'TPE'

# Configure remote machines
rm_conf = RemoteMachineConfig()
rm_conf.host = '10.1.1.1'
rm_conf.user = 'username'
rm_conf.password = 'password'  # Or use ssh_key_file
rm_conf.port = 22
rm_conf.gpu_indices = [0, 1]
experiment.config.training_service.machine_list = [rm_conf]

experiment.run(8080)
```

Sources: [examples/trials/mnist-tfv1/launch_hybrid.py:10-37](examples/trials/mnist-tfv1/launch_hybrid.py:10-37)

### Hybrid Training Services

For running experiments across multiple training services:

```python
from nni.experiment import Experiment, RemoteMachineConfig

experiment = Experiment(['local', 'remote'])
experiment.config.trial_command = 'python3 trial.py'
experiment.config.trial_code_directory = './code'
experiment.config.trial_concurrency = 3
experiment.config.max_trial_number = 10
experiment.config.search_space = {...}
experiment.config.tuner.name = 'TPE'

# Configure local training service
experiment.config.training_service[0].use_active_gpu = True

# Configure remote training service
rm_conf = RemoteMachineConfig()
rm_conf.host = '10.1.1.1'
rm_conf.user = 'username'
rm_conf.ssh_key_file = '~/.ssh/id_rsa'
rm_conf.port = 22
experiment.config.training_service[1].machine_list = [rm_conf]

experiment.run(8080)
```

Sources: [examples/trials/mnist-tfv1/launch_hybrid.py:10-37](examples/trials/mnist-tfv1/launch_hybrid.py:10-37)

## Converting Legacy Configs

If you have configuration files in the legacy format (NNI v1.x), NNI will automatically convert them to the new format. You'll see a warning message with the converted configuration:

```
You are using legacy config file, please update it to latest format:
================================================================================
experimentName: example
trialConcurrency: 2
...
================================================================================
```

Sources: [nni/tools/nnictl/launcher.py:46-61](nni/tools/nnictl/launcher.py:46-61), [nni/experiment/config/convert.py:9-267](nni/experiment/config/convert.py:9-267)

## Best Practices

1. **Use unique experiment names**: This makes it easier to identify experiments in the Web UI and logs.
2. **Set appropriate concurrency**: Set `trial_concurrency` based on your available resources.
3. **Set experiment limits**: Always set either `max_experiment_duration` or `max_trial_number` (or both) to ensure your experiment doesn't run indefinitely.
4. **Use relative paths**: Specify `trial_code_directory` as a relative path when possible for better portability.
5. **Validate configurations**: Call `experiment.config.validate()` to check for configuration errors before running.

Sources: [nni/experiment/experiment.py:170-193](nni/experiment/experiment.py:170-193), [nni/experiment/config/base.py:170-181](nni/experiment/config/base.py:170-181)

---

# Page: Managing Experiments

# Managing Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/experiment/web_portal/web_portal.rst](docs/source/experiment/web_portal/web_portal.rst)
- [docs/source/experiment/web_portal/web_portal_zh.rst](docs/source/experiment/web_portal/web_portal_zh.rst)
- [nni/experiment/config/base.py](nni/experiment/config/base.py)
- [nni/experiment/config/convert.py](nni/experiment/config/convert.py)
- [nni/experiment/config/experiment_config.py](nni/experiment/config/experiment_config.py)
- [nni/experiment/experiment.py](nni/experiment/experiment.py)
- [nni/experiment/launcher.py](nni/experiment/launcher.py)
- [nni/experiment/management.py](nni/experiment/management.py)
- [nni/runtime/command_channel/__init__.py](nni/runtime/command_channel/__init__.py)
- [nni/runtime/log.py](nni/runtime/log.py)
- [nni/tools/nnictl/launcher.py](nni/tools/nnictl/launcher.py)
- [nni/tools/nnictl/legacy_launcher.py](nni/tools/nnictl/legacy_launcher.py)
- [test/ut/experiment/assets/trial_sklearn.py](test/ut/experiment/assets/trial_sklearn.py)
- [test/ut/experiment/test_config_base.py](test/ut/experiment/test_config_base.py)
- [test/ut/experiment/test_experiment.py](test/ut/experiment/test_experiment.py)
- [ts/nni_manager/common/command_channel/http.ts](ts/nni_manager/common/command_channel/http.ts)
- [ts/nni_manager/common/command_channel/interface.ts](ts/nni_manager/common/command_channel/interface.ts)
- [ts/nni_manager/common/globals/arguments.ts](ts/nni_manager/common/globals/arguments.ts)
- [ts/nni_manager/common/globals/index.ts](ts/nni_manager/common/globals/index.ts)
- [ts/nni_manager/common/globals/rest.ts](ts/nni_manager/common/globals/rest.ts)
- [ts/nni_manager/common/globals/shutdown.ts](ts/nni_manager/common/globals/shutdown.ts)
- [ts/nni_manager/common/globals/unittest.ts](ts/nni_manager/common/globals/unittest.ts)
- [ts/nni_manager/common/log.ts](ts/nni_manager/common/log.ts)
- [ts/nni_manager/common/manager.ts](ts/nni_manager/common/manager.ts)
- [ts/nni_manager/common/trial_keeper/main.ts](ts/nni_manager/common/trial_keeper/main.ts)
- [ts/nni_manager/common/utils.ts](ts/nni_manager/common/utils.ts)
- [ts/nni_manager/core/nnimanager.ts](ts/nni_manager/core/nnimanager.ts)
- [ts/nni_manager/main.ts](ts/nni_manager/main.ts)
- [ts/nni_manager/rest_server/index.ts](ts/nni_manager/rest_server/index.ts)
- [ts/nni_manager/rest_server/restHandler.ts](ts/nni_manager/rest_server/restHandler.ts)
- [ts/nni_manager/test/common/command_channel/http.test.ts](ts/nni_manager/test/common/command_channel/http.test.ts)
- [ts/nni_manager/test/common/command_channel/websocket.test.ts](ts/nni_manager/test/common/command_channel/websocket.test.ts)
- [ts/nni_manager/test/common/globals_arguments.test.ts](ts/nni_manager/test/common/globals_arguments.test.ts)
- [ts/nni_manager/test/common/globals_log_stream.test.ts](ts/nni_manager/test/common/globals_log_stream.test.ts)
- [ts/nni_manager/test/common/globals_shutdown.test.ts](ts/nni_manager/test/common/globals_shutdown.test.ts)
- [ts/nni_manager/test/common/logging.test.ts](ts/nni_manager/test/common/logging.test.ts)
- [ts/nni_manager/test/rest_server/nni_manager_handlers.test.ts](ts/nni_manager/test/rest_server/nni_manager_handlers.test.ts)
- [ts/nni_manager/test/rest_server/rest_server.test.ts](ts/nni_manager/test/rest_server/rest_server.test.ts)
- [ts/webui/src/App.tsx](ts/webui/src/App.tsx)
- [ts/webui/src/components/common/PaginationTable.tsx](ts/webui/src/components/common/PaginationTable.tsx)
- [ts/webui/src/components/common/PanelMonacoEditor.tsx](ts/webui/src/components/common/PanelMonacoEditor.tsx)
- [ts/webui/src/components/experiment/overview/Overview.tsx](ts/webui/src/components/experiment/overview/Overview.tsx)
- [ts/webui/src/components/experiment/overview/count/Duration.tsx](ts/webui/src/components/experiment/overview/count/Duration.tsx)
- [ts/webui/src/components/experiment/overview/count/EditExperimentParam.tsx](ts/webui/src/components/experiment/overview/count/EditExperimentParam.tsx)
- [ts/webui/src/components/experiment/overview/table/DefaultMetric.tsx](ts/webui/src/components/experiment/overview/table/DefaultMetric.tsx)
- [ts/webui/src/components/experiment/overview/table/SuccessTable.tsx](ts/webui/src/components/experiment/overview/table/SuccessTable.tsx)
- [ts/webui/src/components/experiment/trialdetail/TrialsDetail.tsx](ts/webui/src/components/experiment/trialdetail/TrialsDetail.tsx)
- [ts/webui/src/components/experiment/trialdetail/chart/DefaultMetricPoint.tsx](ts/webui/src/components/experiment/trialdetail/chart/DefaultMetricPoint.tsx)
- [ts/webui/src/components/experiment/trialdetail/chart/Duration.tsx](ts/webui/src/components/experiment/trialdetail/chart/Duration.tsx)
- [ts/webui/src/components/experiment/trialdetail/chart/Intermediate.tsx](ts/webui/src/components/experiment/trialdetail/chart/Intermediate.tsx)
- [ts/webui/src/components/experiment/trialdetail/chart/Para.tsx](ts/webui/src/components/experiment/trialdetail/chart/Para.tsx)
- [ts/webui/src/components/experiment/trialdetail/table/TableList.tsx](ts/webui/src/components/experiment/trialdetail/table/TableList.tsx)
- [ts/webui/src/components/experiment/trialdetail/table/tableFunction/CustomizedTrial.tsx](ts/webui/src/components/experiment/trialdetail/table/tableFunction/CustomizedTrial.tsx)
- [ts/webui/src/components/experiment/trialdetail/table/tableFunction/search/Search.tsx](ts/webui/src/components/experiment/trialdetail/table/tableFunction/search/Search.tsx)
- [ts/webui/src/components/experiment/trialdetail/table/tableFunction/tensorboard/TensorboardUI.tsx](ts/webui/src/components/experiment/trialdetail/table/tableFunction/tensorboard/TensorboardUI.tsx)
- [ts/webui/src/components/experimentManagement/ExperimentManagerIndex.tsx](ts/webui/src/components/experimentManagement/ExperimentManagerIndex.tsx)
- [ts/webui/src/components/nav/Nav.tsx](ts/webui/src/components/nav/Nav.tsx)
- [ts/webui/src/components/nav/slideNav/ExperimentSummaryPanel.tsx](ts/webui/src/components/nav/slideNav/ExperimentSummaryPanel.tsx)
- [ts/webui/src/components/nav/slideNav/TrialConfigPanel.tsx](ts/webui/src/components/nav/slideNav/TrialConfigPanel.tsx)
- [ts/webui/src/static/const.ts](ts/webui/src/static/const.ts)
- [ts/webui/src/static/function.ts](ts/webui/src/static/function.ts)
- [ts/webui/src/static/interface.ts](ts/webui/src/static/interface.ts)
- [ts/webui/src/static/model/trial.ts](ts/webui/src/static/model/trial.ts)
- [ts/webui/src/static/model/trialmanager.ts](ts/webui/src/static/model/trialmanager.ts)
- [ts/webui/src/static/style/App.scss](ts/webui/src/static/style/App.scss)
- [ts/webui/src/static/style/common/trialStatus.css](ts/webui/src/static/style/common/trialStatus.css)
- [ts/webui/src/static/style/experiment/overview/basic.scss](ts/webui/src/static/style/experiment/overview/basic.scss)
- [ts/webui/src/static/style/experiment/overview/count.scss](ts/webui/src/static/style/experiment/overview/count.scss)
- [ts/webui/src/static/style/experiment/overview/overview.scss](ts/webui/src/static/style/experiment/overview/overview.scss)
- [ts/webui/src/static/style/experiment/overview/succTable.scss](ts/webui/src/static/style/experiment/overview/succTable.scss)
- [ts/webui/src/static/style/experiment/trialdetail/trialsDetail.scss](ts/webui/src/static/style/experiment/trialdetail/trialsDetail.scss)
- [ts/webui/src/static/style/logPanel.scss](ts/webui/src/static/style/logPanel.scss)
- [ts/webui/src/static/style/nav/nav.scss](ts/webui/src/static/style/nav/nav.scss)

</details>



This page explains how to monitor, control, and interact with NNI (Neural Network Intelligence) experiments after they have been created. For information about creating experiments, see [Creating Experiments](#4.1).

## Experiment Management Overview

NNI provides multiple ways to manage an experiment once it's running:

1. **Command Line Interface (`nnictl`)**: Terminal-based management
2. **Web UI**: Graphical interface accessible through a web browser
3. **Python API**: Programmatic control through the `Experiment` class

Through these interfaces, you can:
- Monitor experiment status and progress
- Update experiment parameters
- Manage trial jobs
- Control the experiment lifecycle (stop, resume, view)

The following diagram illustrates the components and interactions involved in experiment management:

```mermaid
flowchart TD
    User([User]) --> |uses| CLI["nnictl CLI"]
    User --> |views| WebUI["Web UI"]
    User --> |uses| PyAPI["Python API"]

    CLI --> |REST call| NNIManager["NNIManager"]
    WebUI --> |REST call| NNIManager
    PyAPI --> |REST call| NNIManager

    NNIManager --> |updates| Profile["ExperimentProfile"]
    NNIManager --> |manages| Trials["TrialJobs"]
    NNIManager --> |sends metrics to| DataStore["DataStore"]
    NNIManager --> |communicates with| TS["TrainingService"]
    
    TS --> |runs| RunningTrials["Trial Processes"]
```

Sources: [ts/nni_manager/core/nnimanager.ts:35-754](). [nni/experiment/experiment.py:46-618](), [ts/nni_manager/rest_server/restHandler.ts:24-622]()

## Experiment Lifecycle

An experiment goes through various states during its lifetime. The following diagram shows the possible states and transitions:

```mermaid
stateDiagram-v2
    [*] --> INITIALIZED: create experiment
    INITIALIZED --> RUNNING: start experiment
    RUNNING --> DONE: max trials/duration reached
    RUNNING --> NO_MORE_TRIAL: max trials reached
    RUNNING --> TUNER_NO_MORE_TRIAL: tuner decides
    RUNNING --> STOPPING: user stops
    STOPPING --> STOPPED: stop completed
    STOPPED --> VIEWED: view experiment
    STOPPED --> RUNNING: resume experiment
    NO_MORE_TRIAL --> DONE: all trials completed
    TUNER_NO_MORE_TRIAL --> DONE: all trials completed
    RUNNING --> ERROR: error occurs
    DONE --> [*]
    ERROR --> [*]
```

Sources: [ts/webui/src/static/const.ts:31-41](), [ts/nni_manager/core/nnimanager.ts:694-713]()

## Command Line Interface (nnictl)

The `nnictl` tool is the command-line interface for managing experiments.

### Viewing Experiment Information

```bash
# Show experiment information
nnictl experiment show [experiment_id]

# List all experiments
nnictl experiment list

# Check experiment status
nnictl experiment status [experiment_id]
```

### Updating Experiment Parameters

```bash
# Update trial concurrency
nnictl experiment update [experiment_id] --trial_concurrency [number]

# Update max trial number
nnictl experiment update [experiment_id] --max_trial_num [number]

# Update max experiment duration
nnictl experiment update [experiment_id] --max_duration [duration]

# Update search space
nnictl experiment update [experiment_id] --search_space [file_path]
```

### Managing Trial Jobs

```bash
# List all trial jobs
nnictl trial list [experiment_id]

# View trial job details
nnictl trial info [trial_id] --experiment_id [experiment_id]

# Kill a trial job
nnictl trial kill [trial_id] --experiment_id [experiment_id]
```

### Experiment Lifecycle Control

```bash
# Stop an experiment
nnictl stop [experiment_id]

# Resume a stopped experiment
nnictl resume [experiment_id]

# View a stopped experiment in read-only mode
nnictl view [experiment_id]
```

Sources: [nni/tools/nnictl/launcher.py:19-130](), [nni/experiment/launcher.py:88-109](), [nni/experiment/launcher.py:111-130]()

## Web UI

The Web UI provides a graphical interface for managing experiments, accessible at `http://localhost:[port]`.

### Navigation and Auto-refresh

The top navigation bar allows you to:
- Navigate between different views (Overview, Trials Detail)
- Control auto-refresh interval
- Manually refresh the page
- View experiment summary information

```mermaid
flowchart LR
    WebUI["Web UI Navigation"] --> NavBar["Navigation Bar"]
    NavBar --> Pages["Pages\n(Overview/Detail)"]
    NavBar --> RefreshCtrl["Refresh Controls"]
    NavBar --> Summary["Experiment Summary"]
    
    RefreshCtrl --> Auto["Auto Refresh\n(10s, 20s, 30s, 1min)"]
    RefreshCtrl --> Manual["Manual Refresh"]
```

Sources: [ts/webui/src/components/nav/Nav.tsx:37-203](), [ts/webui/src/App.tsx:75-331]()

### Monitoring Experiment Status

The Web UI Overview page displays:
- Experiment ID, name, and status
- Trial statistics (running, succeeded, failed, etc.)
- Best performing trials
- Experiment parameters (trial concurrency, duration, etc.)

### Updating Experiment Parameters

You can update certain experiment parameters directly from the Web UI:
- Trial concurrency
- Maximum number of trials
- Maximum experiment duration

### Managing Trial Jobs

The Trial Detail page allows you to:
- View all trial jobs in a table format
- See trial status, metrics, and parameters
- Compare multiple trials through visualizations
- Cancel running trials
- View detailed information for each trial

Sources: [ts/webui/src/components/experiment/trialdetail/TrialsDetail.tsx:24-60](), [ts/webui/src/components/experiment/trialdetail/table/TableList.tsx:38-305]()

## Python API

The Python API provides programmatic control over experiments through the `Experiment` class.

### Connecting to an Experiment

```python
from nni.experiment import Experiment

# Connect to a running experiment
experiment = Experiment.connect(port=8080)
```

### Getting Experiment Information

```python
# Get experiment status
status = experiment.get_status()

# Get experiment profile
profile = experiment.get_experiment_profile()

# List trial jobs
trials = experiment.list_trial_jobs()

# Get job statistics
statistics = experiment.get_job_statistics()
```

### Updating Experiment Parameters

```python
# Update trial concurrency
experiment.update_trial_concurrency(10)

# Update max trial number
experiment.update_max_trial_number(100)

# Update max experiment duration
experiment.update_max_experiment_duration('10h')

# Update search space
experiment.update_search_space({
    'learning_rate': {'_type': 'uniform', '_value': [0.0001, 0.1]}
})
```

### Managing Trial Jobs

```python
# Get trial job information
trial_job = experiment.get_trial_job(trial_job_id)

# Get trial metrics
metrics = experiment.get_job_metrics(trial_job_id)

# Kill a trial job
experiment.kill_trial_job(trial_job_id)
```

### Experiment Lifecycle Control

```python
# Stop the experiment
experiment.stop()

# Resume a stopped experiment
experiment = Experiment(None, id='existing_experiment_id')
experiment.resume()

# View a stopped experiment
experiment = Experiment(None, id='existing_experiment_id')
experiment.view()
```

Sources: [nni/experiment/experiment.py:305-617]()

## Updatable Experiment Parameters

The following parameters can be updated during an experiment:

| Parameter | Description | CLI Command | Web UI | Python API Method |
|-----------|-------------|------------|--------|-------------------|
| Trial Concurrency | Number of trials running concurrently | `--trial_concurrency` | ✓ | `update_trial_concurrency()` |
| Max Trial Number | Maximum number of trials | `--max_trial_num` | ✓ | `update_max_trial_number()` |
| Max Duration | Maximum experiment duration | `--max_duration` | ✓ | `update_max_experiment_duration()` |
| Search Space | Hyperparameter search space | `--search_space` | ✓ | `update_search_space()` |

Sources: [ts/nni_manager/core/nnimanager.ts:81-103](), [nni/experiment/experiment.py:532-604]()

## Experiment and Trial Status Codes

Understanding status codes helps in monitoring experiment progress.

### Experiment Status Codes

| Status | Description |
|--------|-------------|
| INITIALIZED | Experiment is initialized but not yet running |
| RUNNING | Experiment is running and processing trials |
| DONE | Experiment has completed successfully |
| ERROR | Experiment encountered an error |
| STOPPING | Experiment is in the process of stopping |
| STOPPED | Experiment has been stopped by the user |
| VIEWED | Experiment is being viewed in read-only mode |
| NO_MORE_TRIAL | Max trials reached, but existing trials still running |
| TUNER_NO_MORE_TRIAL | Tuner has decided not to generate more trials |

### Trial Job Status Codes

| Status | Description |
|--------|-------------|
| WAITING | Trial job is waiting for resources |
| RUNNING | Trial job is running |
| SUCCEEDED | Trial job has completed successfully |
| FAILED | Trial job has failed |
| USER_CANCELED | Trial job was canceled by the user |
| SYS_CANCELED | Trial job was canceled by the system |
| EARLY_STOPPED | Trial job was stopped early due to poor performance |

Sources: [ts/webui/src/static/const.ts:21-30](), [ts/webui/src/static/const.ts:31-41]()

## Implementation Details

### NNIManager

The `NNIManager` class is the core component responsible for managing experiments:

```mermaid
classDiagram
    class NNIManager {
        -experimentProfile: ExperimentProfile
        -trainingService: TrainingService
        -dataStore: DataStore
        -status: NNIManagerStatus
        -trialJobs: Map~string, TrialJobDetail~
        +updateExperimentProfile(profile, type): Promise~void~
        +resumeExperiment(readonly): Promise~void~
        +stopExperiment(): Promise~void~
        +getTrialJob(id): Promise~TrialJobInfo~
        +listTrialJobs(status): Promise~TrialJobInfo[]~
        +addCustomizedTrialJob(hyperParams): Promise~number~
        +cancelTrialJobByUser(trialJobId): Promise~void~
    }
```

The `updateExperimentProfile` method handles updates to experiment parameters:

```typescript
// In NNIManager class
public updateExperimentProfile(experimentProfile: ExperimentProfile, updateType: ProfileUpdateType): Promise<void> {
    // Handle different update types
    switch (updateType) {
        case 'TRIAL_CONCURRENCY':
            this.updateTrialConcurrency(experimentProfile.params.trialConcurrency);
            break;
        case 'MAX_EXEC_DURATION':
            this.experimentProfile.params.maxExperimentDuration = experimentProfile.params.maxExperimentDuration;
            break;
        case 'SEARCH_SPACE':
            this.updateSearchSpace(experimentProfile.params.searchSpace);
            break;
        case 'MAX_TRIAL_NUM':
            this.experimentProfile.params.maxTrialNumber = experimentProfile.params.maxTrialNumber;
            break;
        default:
            throw new Error('Error: unrecognized updateType');
    }
    // Store the updated profile
    return this.storeExperimentProfile();
}
```

Sources: [ts/nni_manager/core/nnimanager.ts:35-103]()

### REST API

The Web UI, CLI, and Python API interact with the NNI Manager through REST API endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/check-status` | GET | Check experiment status |
| `/experiment` | GET | Get experiment profile |
| `/experiment` | PUT | Update experiment profile |
| `/trial-jobs` | GET | List trial jobs |
| `/trial-jobs/:id` | GET | Get trial job |
| `/trial-jobs/:id` | DELETE | Cancel trial job |
| `/metric-data/:job_id` | GET | Get metric data |

The REST server is initialized in the main entry point:

```typescript
// Initialize REST server
const restServer = new RestServer(globals.args.port, globals.args.urlPrefix);
await restServer.start();

// Register REST handlers
globals.rest.registerExpressRouter('/api/v1/nni', createRestHandler());
```

Sources: [ts/nni_manager/main.ts:40-61](), [ts/nni_manager/rest_server/restHandler.ts:24-77](), [ts/nni_manager/rest_server/index.ts:43-68]()

## Best Practices

1. **Regular Monitoring**: Check experiment status and metrics regularly using the Web UI or CLI.

2. **Dynamic Resource Allocation**: Adjust trial concurrency based on available resources and trial performance.

3. **Early Stopping**: Kill poorly performing trials to save resources:
   ```python
   trial_metrics = experiment.get_job_metrics(trial_id)
   if trial_metrics['default'] < threshold:
       experiment.kill_trial_job(trial_id)
   ```

4. **Phased Approach**: Start with a small number of trials, analyze results, and then expand exploration by updating search space or increasing trial number.

5. **Resuming Long Experiments**: For long-running experiments, use the resume functionality to continue after interruptions:
   ```python
   experiment = Experiment(None, id='previous_experiment_id')
   experiment.resume()
   ```

By effectively managing your NNI experiments, you can optimize resource usage and improve the efficiency of your hyperparameter tuning process.

Sources: [nni/experiment/experiment.py:328-345](), [ts/nni_manager/core/nnimanager.ts:296-321]()

---

# Page: Visualizing Results

# Visualizing Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/experiment/web_portal/web_portal.rst](docs/source/experiment/web_portal/web_portal.rst)
- [docs/source/experiment/web_portal/web_portal_zh.rst](docs/source/experiment/web_portal/web_portal_zh.rst)
- [nni/recoverable.py](nni/recoverable.py)
- [nni/runtime/msg_dispatcher.py](nni/runtime/msg_dispatcher.py)
- [nni/tuner.py](nni/tuner.py)
- [ts/nni_manager/.mocharc.json](ts/nni_manager/.mocharc.json)
- [ts/nni_manager/package.json](ts/nni_manager/package.json)
- [ts/nni_manager/test/core/nnimanager.test.ts](ts/nni_manager/test/core/nnimanager.test.ts)
- [ts/nni_manager/test/extensions/experimentManager.test.ts](ts/nni_manager/test/extensions/experimentManager.test.ts)
- [ts/nni_manager/test/mock/trainingService.ts](ts/nni_manager/test/mock/trainingService.ts)
- [ts/webui/package.json](ts/webui/package.json)
- [ts/webui/src/App.tsx](ts/webui/src/App.tsx)
- [ts/webui/src/components/common/PaginationTable.tsx](ts/webui/src/components/common/PaginationTable.tsx)
- [ts/webui/src/components/common/PanelMonacoEditor.tsx](ts/webui/src/components/common/PanelMonacoEditor.tsx)
- [ts/webui/src/components/experiment/overview/Overview.tsx](ts/webui/src/components/experiment/overview/Overview.tsx)
- [ts/webui/src/components/experiment/overview/count/Duration.tsx](ts/webui/src/components/experiment/overview/count/Duration.tsx)
- [ts/webui/src/components/experiment/overview/count/EditExperimentParam.tsx](ts/webui/src/components/experiment/overview/count/EditExperimentParam.tsx)
- [ts/webui/src/components/experiment/overview/table/DefaultMetric.tsx](ts/webui/src/components/experiment/overview/table/DefaultMetric.tsx)
- [ts/webui/src/components/experiment/overview/table/SuccessTable.tsx](ts/webui/src/components/experiment/overview/table/SuccessTable.tsx)
- [ts/webui/src/components/experiment/trialdetail/ChangeColumnComponent.tsx](ts/webui/src/components/experiment/trialdetail/ChangeColumnComponent.tsx)
- [ts/webui/src/components/experiment/trialdetail/TrialsDetail.tsx](ts/webui/src/components/experiment/trialdetail/TrialsDetail.tsx)
- [ts/webui/src/components/experiment/trialdetail/chart/DefaultMetricPoint.tsx](ts/webui/src/components/experiment/trialdetail/chart/DefaultMetricPoint.tsx)
- [ts/webui/src/components/experiment/trialdetail/chart/Duration.tsx](ts/webui/src/components/experiment/trialdetail/chart/Duration.tsx)
- [ts/webui/src/components/experiment/trialdetail/chart/Intermediate.tsx](ts/webui/src/components/experiment/trialdetail/chart/Intermediate.tsx)
- [ts/webui/src/components/experiment/trialdetail/chart/Para.tsx](ts/webui/src/components/experiment/trialdetail/chart/Para.tsx)
- [ts/webui/src/components/experiment/trialdetail/table/TableList.tsx](ts/webui/src/components/experiment/trialdetail/table/TableList.tsx)
- [ts/webui/src/components/experiment/trialdetail/table/tableFunction/CompareIndex.tsx](ts/webui/src/components/experiment/trialdetail/table/tableFunction/CompareIndex.tsx)
- [ts/webui/src/components/experiment/trialdetail/table/tableFunction/CustomizedTrial.tsx](ts/webui/src/components/experiment/trialdetail/table/tableFunction/CustomizedTrial.tsx)
- [ts/webui/src/components/experiment/trialdetail/table/tableFunction/search/Search.tsx](ts/webui/src/components/experiment/trialdetail/table/tableFunction/search/Search.tsx)
- [ts/webui/src/components/experiment/trialdetail/table/tableFunction/tensorboard/TensorboardUI.tsx](ts/webui/src/components/experiment/trialdetail/table/tableFunction/tensorboard/TensorboardUI.tsx)
- [ts/webui/src/components/experimentManagement/ExperimentManagerIndex.tsx](ts/webui/src/components/experimentManagement/ExperimentManagerIndex.tsx)
- [ts/webui/src/components/nav/Nav.tsx](ts/webui/src/components/nav/Nav.tsx)
- [ts/webui/src/components/nav/slideNav/ExperimentSummaryPanel.tsx](ts/webui/src/components/nav/slideNav/ExperimentSummaryPanel.tsx)
- [ts/webui/src/components/nav/slideNav/NNItabs.tsx](ts/webui/src/components/nav/slideNav/NNItabs.tsx)
- [ts/webui/src/components/nav/slideNav/TrialConfigPanel.tsx](ts/webui/src/components/nav/slideNav/TrialConfigPanel.tsx)
- [ts/webui/src/index.tsx](ts/webui/src/index.tsx)
- [ts/webui/src/static/const.ts](ts/webui/src/static/const.ts)
- [ts/webui/src/static/function.ts](ts/webui/src/static/function.ts)
- [ts/webui/src/static/interface.ts](ts/webui/src/static/interface.ts)
- [ts/webui/src/static/model/localStorage.ts](ts/webui/src/static/model/localStorage.ts)
- [ts/webui/src/static/model/searchspace.ts](ts/webui/src/static/model/searchspace.ts)
- [ts/webui/src/static/model/trial.ts](ts/webui/src/static/model/trial.ts)
- [ts/webui/src/static/model/trialmanager.ts](ts/webui/src/static/model/trialmanager.ts)
- [ts/webui/src/static/style/App.scss](ts/webui/src/static/style/App.scss)
- [ts/webui/src/static/style/common/trialStatus.css](ts/webui/src/static/style/common/trialStatus.css)
- [ts/webui/src/static/style/experiment/overview/basic.scss](ts/webui/src/static/style/experiment/overview/basic.scss)
- [ts/webui/src/static/style/experiment/overview/count.scss](ts/webui/src/static/style/experiment/overview/count.scss)
- [ts/webui/src/static/style/experiment/overview/overview.scss](ts/webui/src/static/style/experiment/overview/overview.scss)
- [ts/webui/src/static/style/experiment/overview/succTable.scss](ts/webui/src/static/style/experiment/overview/succTable.scss)
- [ts/webui/src/static/style/experiment/trialdetail/trialsDetail.scss](ts/webui/src/static/style/experiment/trialdetail/trialsDetail.scss)
- [ts/webui/src/static/style/logPanel.scss](ts/webui/src/static/style/logPanel.scss)
- [ts/webui/src/static/style/nav/nav.scss](ts/webui/src/static/style/nav/nav.scss)
- [ts/webui/src/static/style/nav/slideNavBtns.scss](ts/webui/src/static/style/nav/slideNavBtns.scss)

</details>



## Purpose and Scope

This page documents the visualization capabilities provided by NNI's web user interface for viewing and analyzing experimental results. The document covers the different visualization types available in NNI, how to interact with and customize these visualizations, and the underlying architecture that supports them. This page focuses specifically on result visualization; for information about experiment creation and management, see [Creating Experiments](#4.1) and [Managing Experiments](#4.2).

## Overview of Visualization Features

NNI provides a comprehensive web-based user interface for visualizing experimental results. After starting an experiment, users can view various aspects of trial performance through different visualization tools accessible from both the Overview and Trials Detail pages.

The key visualization components include:

1. **Default Metric Chart**: Displays the performance of trials based on their default metrics
2. **Hyper-parameter Visualization**: Visualizes the relationship between hyper-parameters and performance
3. **Trial Duration Chart**: Shows the execution time of trials 
4. **Intermediate Results Chart**: Tracks the progression of metrics during trial execution
5. **Trial Detail Table**: Provides comprehensive information about all trials in tabular format

```mermaid
flowchart TD
    subgraph "NNI Web UI Visualization Components"
        DefaultMetric["Default Metric Chart"]
        HyperParam["Hyper-parameter Visualization"]
        Duration["Trial Duration Chart"]
        Intermediate["Intermediate Results Chart"]
        DetailTable["Trial Detail Table"]
    end

    Experiment -->|"generates results for"| DefaultMetric
    Experiment -->|"generates results for"| HyperParam
    Experiment -->|"generates results for"| Duration
    Experiment -->|"generates results for"| Intermediate
    Experiment -->|"generates results for"| DetailTable

    DefaultMetric -->|"shows"| BestTrials["Best Trial Performance"]
    HyperParam -->|"shows"| ParallelCoord["Parameter-Performance Relationships"]
    Duration -->|"shows"| TimeMetrics["Trial Execution Times"]
    Intermediate -->|"shows"| ProgressionMetrics["In-trial Metric Progression"]
    DetailTable -->|"shows"| ComprehensiveInfo["Comprehensive Trial Information"]
```

Sources:
- [ts/webui/src/components/experiment/trialdetail/TrialsDetail.tsx]()
- [ts/webui/src/components/experiment/overview/Overview.tsx]()

## Navigation and Layout

The NNI web UI is organized into two main views for visualizing results:

1. **Overview Page**: Summary view showing experiment status, duration, trial counts, and top-performing trials
2. **Trials Detail Page**: Detailed view with tabs for different visualization types

Users can navigate between these views using the navigation bar on the left side of the interface.

```mermaid
graph TD
    User["User"] -->|"visits"| WebUI["Web UI"]
    WebUI -->|"contains"| NavBar["Navigation Bar"]
    NavBar -->|"links to"| Overview["Overview Page"]
    NavBar -->|"links to"| TrialsDetail["Trials Detail Page"]
    
    subgraph "Overview Page"
        OBasicInfo["Experiment Information"]
        ODuration["Experiment Duration"]
        OTrialCount["Trial Counts"]
        OTopTrials["Top Trials Chart"]
        OTrialTable["Top Trials Table"]
    end
    
    subgraph "Trials Detail Page"
        TDDefaultMetric["Default Metric Tab"]
        TDHyperParameter["Hyper-parameter Tab"]
        TDDuration["Duration Tab"]
        TDIntermediate["Intermediate Result Tab"]
        TDTrialTable["Trial Detail Table"]
    end
    
    Overview --> OBasicInfo
    Overview --> ODuration
    Overview --> OTrialCount
    Overview --> OTopTrials
    Overview --> OTrialTable
    
    TrialsDetail --> TDDefaultMetric
    TrialsDetail --> TDHyperParameter
    TrialsDetail --> TDDuration
    TrialsDetail --> TDIntermediate
    TrialsDetail --> TDTrialTable
```

Sources:
- [ts/webui/src/components/nav/Nav.tsx]()
- [ts/webui/src/index.tsx]()
- [ts/webui/src/App.tsx]()

## Default Metric Visualization

The Default Metric visualization displays trial performance based on the primary optimization metric. This visualization is available in both the Overview page (showing top trials) and the Trials Detail page (showing all successful trials).

### Features

- **Scatter Plot**: Each point represents a trial, with the y-axis showing the metric value and the x-axis showing the trial number
- **Optimization Curve**: An optional curve showing the best metric value found so far (available in the Trials Detail view)
- **Maximize/Minimize Switching**: Users can switch between visualizing for maximization or minimization objectives
- **Tooltips**: Hovering over points shows detailed information including trial ID, parameter values, and metric value

### Interactive Components

| Component | Function |
|-----------|----------|
| Optimization Curve toggle | Show/hide the best-value curve |
| Maximize/Minimize dropdown | Switch between visualization modes |
| Final keys dropdown | Select which metric to display (for multi-metric results) |
| Point clicking | Expand the selected trial in the trial table |

```mermaid
sequenceDiagram
    participant User
    participant DefaultPoint as "DefaultPoint Component"
    participant TRIALS
    participant AppContext

    User->>DefaultPoint: Toggles Optimization Curve
    DefaultPoint->>DefaultPoint: Updates bestCurveEnabled state
    
    User->>DefaultPoint: Changes Maximize/Minimize setting
    DefaultPoint->>AppContext: Updates metricGraphMode
    AppContext->>DefaultPoint: Propagates updated mode
    DefaultPoint->>DefaultPoint: Regenerates graph

    User->>DefaultPoint: Clicks on trial point
    DefaultPoint->>AppContext: Calls changeExpandRowIDs
    AppContext->>TRIALS: Updates expanded trial in UI
```

Sources:
- [ts/webui/src/components/experiment/trialdetail/chart/DefaultMetricPoint.tsx]()
- [ts/webui/src/components/experiment/overview/Overview.tsx]()

## Hyper-parameter Visualization

The Hyper-parameter visualization shows the relationship between hyper-parameter values and the trial performance using parallel coordinates charts. This is one of the most powerful visualization tools for understanding the search space.

### Features

- **Parallel Coordinates Chart**: Visualizes multiple dimensions of data
- **Interactive Axes**: Each axis represents a hyper-parameter or metric
- **Filtering**: Filter trials by dragging on axes to select ranges
- **Top Performance Filtering**: Show only top performing trials (1%, 5%, 20%, or 100%)
- **Customizable Axes**: Add or remove axes from the visualization
- **Brushing**: Select subsets of trials by brushing on axes

### Using the Parallel Coordinates Chart

1. **Axes Setup**: Each vertical axis represents either a hyper-parameter or a metric
2. **Line Interpretation**: Each polyline represents a single trial
3. **Color Coding**: Lines are colored based on the default metric value (green for better, red for worse)
4. **Interaction**: 
   - Drag along an axis to filter trials to a specific range
   - Click and drag axis labels to reorder axes
   - Use the "Add/Remove axes" button to customize displayed parameters

```mermaid
flowchart LR
    subgraph "Parallel Coordinates Components"
        ParaComponent["Para Component"]
        Chart["Parallel Coordinates Chart"]
        AxesSelection["Add/Remove Axes Dialog"]
        FilterControls["Filter Controls"]
    end

    ParaComponent -->|"renders"| Chart
    ParaComponent -->|"controls"| FilterControls
    ParaComponent -->|"launches"| AxesSelection
    
    subgraph "User Interactions"
        direction TB
        UserFilter["Filter Top %"]
        UserAxes["Customize Axes"]
        UserBrush["Brush on Axes"]
        UserDrag["Reorder Axes"]
    end
    
    UserFilter -->|"triggers"| FilterControls
    UserAxes -->|"opens"| AxesSelection
    UserBrush -->|"interacts with"| Chart
    UserDrag -->|"interacts with"| Chart
    
    subgraph "Data Flow"
        TRIALS["TRIALS data"]
        SearchSpace["Search Space"]
        FilteredTrials["Filtered Trials"]
        ProcessedData["Processed Chart Data"]
    end
    
    TRIALS -->|"provides data"| ParaComponent
    SearchSpace -->|"provides structure"| ParaComponent
    ParaComponent -->|"processes"| FilteredTrials
    FilteredTrials -->|"formats for chart"| ProcessedData
    ProcessedData -->|"visualized in"| Chart
```

Sources:
- [ts/webui/src/components/experiment/trialdetail/chart/Para.tsx]()
- [ts/webui/src/components/experiment/ChangeColumnComponent.tsx]()

## Trial Duration Visualization

The Trial Duration visualization displays the execution time of each trial as a bar chart, helping users understand the time requirements of different trial configurations.

### Features

- **Bar Chart**: Shows trial durations with each bar representing a trial
- **Sorting**: Durations can be sorted by clicking on column headers
- **Interactive**: Hover over bars to see detailed information

```mermaid
graph TD
    User["User"] -->|"views"| DurationChart["Duration Chart Component"]
    DurationChart -->|"loads data from"| TrialsData["TRIALS Data"]
    DurationChart -->|"renders"| BarChart["Bar Chart"]
    BarChart -->|"displays"| TimeBars["Trial Time Bars"]
    User -->|"hovers over"| TimeBars
    TimeBars -->|"shows"| DetailTooltip["Detailed Time Info"]
```

Sources:
- [ts/webui/src/components/experiment/trialdetail/chart/Duration.tsx]()

## Intermediate Results Visualization

The Intermediate Results visualization shows how metrics evolve during each trial's execution. This is particularly useful for monitoring training progress and understanding learning patterns.

### Features

- **Line Chart**: Each line represents a trial's intermediate results over time
- **Point Selection**: Click on specific points to see detailed values
- **Filtering**: Filter trials by intermediate result values (specify point number and value range)
- **Interactive Tooltips**: Hover over lines to see detailed information

```mermaid
sequenceDiagram
    participant User
    participant IntermediateComponent
    participant TRIALS
    participant Chart

    User->>IntermediateComponent: Views Intermediate Results Tab
    IntermediateComponent->>TRIALS: Requests intermediate data
    TRIALS->>IntermediateComponent: Returns intermediate data array
    IntermediateComponent->>Chart: Creates visualization

    User->>IntermediateComponent: Sets filter conditions
    IntermediateComponent->>IntermediateComponent: Applies filters to data
    IntermediateComponent->>Chart: Updates visualization with filtered data

    User->>Chart: Hovers over data point
    Chart->>User: Displays tooltip with trial details
```

Sources:
- [ts/webui/src/components/experiment/trialdetail/chart/Intermediate.tsx]()

## Trial Detail Table

The Trial Detail Table provides comprehensive information about all trials in a tabular format. This is the most detailed view in the NNI web UI and is present in both the Overview page (showing top trials) and the Trials Detail page (showing all trials).

### Features

- **Comprehensive Data**: Displays trial ID, sequence number, status, parameters, metrics, duration, etc.
- **Sorting**: Sort by any column by clicking on column headers
- **Filtering**: Filter trials based on various criteria
- **Expandable Rows**: Click the expand icon to view more details about a trial
- **Customizable Columns**: Select which columns to display
- **Operations**: Perform actions like viewing intermediate results, killing jobs, or creating customized trials

### Table Columns

| Column | Description |
|--------|-------------|
| Trial No. | Sequential number of the trial |
| ID | Unique identifier for the trial |
| Duration | Time taken by the trial to execute |
| Status | Current status (RUNNING, SUCCEEDED, FAILED, etc.) |
| Default metric | Primary performance metric value |
| Parameter columns | Values of various hyperparameters |
| Operation | Action buttons for the trial |

```mermaid
flowchart TD
    TableList["TableList Component"] --> PaginationTable["Pagination Table"]
    TableList --> SearchComponent["Search Component"]
    TableList --> ColumnCustomization["Column Customization"]
    TableList --> CompareTrials["Compare Trials Feature"]
    TableList --> TensorboardUI["Tensorboard Integration"]
    TableList --> CustomizedTrial["Customized Trial Creation"]
    
    SearchComponent --> SearchFilters["Trial Filters"]
    SearchFilters --> IDFilter["ID Filter"]
    SearchFilters --> StatusFilter["Status Filter"]
    SearchFilters --> ParameterFilter["Parameter Filter"]
    SearchFilters --> MetricFilter["Metric Filter"]
    
    PaginationTable --> DetailsList["Details List"]
    DetailsList --> SortableColumns["Sortable Columns"]
    DetailsList --> ExpandableRows["Expandable Rows"]
    DetailsList --> TrialOperations["Trial Operations"]
    
    TrialOperations --> ViewIntermediate["View Intermediate Results"]
    TrialOperations --> KillJob["Kill Trial Job"]
    TrialOperations --> CopyTrial["Copy Trial Parameters"]
```

Sources:
- [ts/webui/src/components/experiment/trialdetail/table/TableList.tsx]()
- [ts/webui/src/components/common/PaginationTable.tsx]()
- [ts/webui/src/components/experiment/trialdetail/table/tableFunction/search/Search.tsx]()

## Customization Options

NNI provides several ways to customize visualizations to better suit specific needs.

### Column Customization

Users can customize which columns appear in trial tables:

1. Click the "Add/Remove columns" button
2. Select the columns to display from the dialog
3. Changes are saved to browser local storage for persistence

### Metric Display Options

Users can configure how metrics are displayed:

1. **Optimization Objective**: Toggle between Maximize and Minimize views
2. **Number of Top Trials**: Select how many top trials to display (10, 20, 30, 50, 100)
3. **Metric Keys**: For trials with multiple metrics, select which metric to display

### Parallel Coordinates Configuration

For the hyper-parameter visualization:

1. **Add/Remove Axes**: Customize which parameters and metrics to include
2. **Axis Reordering**: Drag axes to reorder them
3. **Top Performance Filtering**: Show only top 1%, 5%, 20%, or 100% of trials

```mermaid
graph TD
    User["User"] -->|"accesses"| CustomizationOptions["Customization Options"]
    
    subgraph "Customization Types"
        ColumnSelect["Column Selection"]
        MetricConfig["Metric Configuration"]
        ParaConfig["Parallel Coordinates Config"]
        RefreshSettings["Refresh Settings"]
    end
    
    CustomizationOptions --> ColumnSelect
    CustomizationOptions --> MetricConfig
    CustomizationOptions --> ParaConfig
    CustomizationOptions --> RefreshSettings
    
    ColumnSelect -->|"changes"| Storage["Local Storage"]
    ColumnSelect -->|"updates"| TableView["Table View"]
    
    MetricConfig -->|"updates"| AppContext["App Context"]
    AppContext -->|"affects"| DefaultPointChart["Default Point Chart"]
    
    ParaConfig -->|"updates"| ParaComponent["Para Component"]
    ParaComponent -->|"rerenders"| ParallelCoordChart["Parallel Coordinates Chart"]
    
    RefreshSettings -->|"sets"| RefreshInterval["Auto-refresh Interval"]
    RefreshInterval -->|"controls"| DataPolling["Data Polling Logic"]
```

Sources:
- [ts/webui/src/components/experiment/trialdetail/ChangeColumnComponent.tsx]()
- [ts/webui/src/components/nav/Nav.tsx]()
- [ts/webui/src/App.tsx]()

## Data Flow Architecture

Understanding how data flows through the NNI system is important for effectively using the visualization tools. The web UI retrieves data from the NNI backend and processes it for visualization.

### Key Data Flow Components

```mermaid
flowchart TD
    subgraph "NNI Backend"
        NNIManager["NNI Manager"]
        DataStore["NNI DataStore"]
        TrainingService["Training Service"]
    end
    
    subgraph "Web UI Frontend"
        WebServer["Web Server"]
        AppComponent["App Component"]
        EXPERIMENT["EXPERIMENT Data Model"]
        TRIALS["TRIALS Data Model"]
        VisualizationComponents["Visualization Components"]
    end
    
    TrainingService -->|"reports metrics"| NNIManager
    NNIManager -->|"stores data"| DataStore
    
    WebServer -->|"makes API requests"| NNIManager
    NNIManager -->|"returns experiment data"| WebServer
    WebServer -->|"serves data to"| AppComponent
    
    AppComponent -->|"initializes"| EXPERIMENT
    AppComponent -->|"initializes"| TRIALS
    
    EXPERIMENT -->|"provides experiment metadata"| VisualizationComponents
    TRIALS -->|"provides trial data"| VisualizationComponents
    
    AppComponent -->|"refreshes data"| WebServer
    AppComponent -->|"maintains refresh interval"| RefreshTimer["Refresh Timer"]
    RefreshTimer -->|"triggers refresh"| AppComponent
```

### Data Refresh Mechanism

The web UI automatically refreshes data from the backend to update visualizations:

1. **Auto-refresh**: Data is automatically polled from the backend at configurable intervals (10s, 20s, 30s, 60s)
2. **Manual refresh**: Users can trigger an immediate refresh by clicking the "Refresh" button
3. **Status-based refreshing**: Automatic refreshing stops when the experiment reaches a terminal state (DONE, ERROR, STOPPED, VIEWED)

Sources:
- [ts/webui/src/App.tsx]()
- [ts/webui/src/components/nav/Nav.tsx]()
- [ts/webui/src/static/function.ts]()
- [ts/webui/src/static/datamodel.ts]()

## Advanced Features

### Trial Comparison

The comparison feature allows users to select multiple trials and compare their performance:

1. Select multiple trials using the checkboxes in the trial detail table
2. Click the "Compare" button
3. View the side-by-side comparison of intermediate results and parameters

```mermaid
sequenceDiagram
    participant User
    participant TableList
    participant CompareComponent
    participant TRIALS

    User->>TableList: Selects multiple trials
    TableList->>AppContext: Updates selectedRowIds
    User->>TableList: Clicks "Compare" button
    TableList->>CompareComponent: Opens with selected trials
    CompareComponent->>TRIALS: Retrieves detailed trial data
    TRIALS->>CompareComponent: Returns trial data
    CompareComponent->>User: Displays comparison visualization
```

Sources:
- [ts/webui/src/components/experiment/trialdetail/table/tableFunction/CompareIndex.tsx]()
- [ts/webui/src/components/experiment/trialdetail/table/TableList.tsx]()

### Tensorboard Integration

NNI provides integration with Tensorboard for more advanced visualization:

1. Select one or more trials using the checkboxes
2. Click the Tensorboard button
3. NNI will start a Tensorboard instance with the selected trial data
4. View detailed Tensorboard visualizations for deeper analysis

### Customized Trials

Users can create new trials with customized parameters based on existing trials:

1. Click the copy button in the Operation column of a trial
2. Modify the parameters in the dialog
3. Submit the customized trial to the experiment

Sources:
- [ts/webui/src/components/experiment/trialdetail/table/tableFunction/tensorboard/TensorboardUI.tsx]()
- [ts/webui/src/components/experiment/trialdetail/table/tableFunction/CustomizedTrial.tsx]()

## Search and Filtering

The NNI web UI offers powerful search and filtering capabilities to help users find specific trials:

### Search Types

| Search Type | Description |
|-------------|-------------|
| Trial ID | Search for a specific trial by ID |
| Trial No. | Search by trial sequence number |
| Status | Filter by trial status (RUNNING, SUCCEEDED, FAILED, etc.) |
| Parameters | Filter by parameter values (range or choice) |
| Default metric | Filter by metric value range |

### Advanced Filtering

For more complex filtering scenarios, users can:

1. Click the search icon in the trial table
2. Select the filter type (Trial ID, Parameter, Status, etc.)
3. Configure filter conditions (equals, range, contains, etc.)
4. Add multiple filters that will be applied together

Sources:
- [ts/webui/src/components/experiment/trialdetail/table/tableFunction/search/Search.tsx]()
- [ts/webui/src/components/experiment/trialdetail/table/tableFunction/search/searchFunction.ts]()

## Troubleshooting Visualization Issues

If you encounter issues with visualizations:

1. **Empty charts**: Ensure trials have successfully completed and reported metrics
2. **Missing data points**: Check if trials have properly reported intermediate results
3. **Performance issues**: Consider reducing the number of displayed trials or columns
4. **Refresh issues**: Try manual refresh or adjust the refresh interval

For persistent issues, download experiment data from the Experiment Summary panel for offline analysis or bug reporting.

Sources:
- [ts/webui/src/components/nav/slideNav/ExperimentSummaryPanel.tsx]()
- [docs/source/experiment/web_portal/web_portal.rst]()

---

# Page: Advanced Components

# Advanced Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tuners/ga_customer_tuner/customer_tuner.py](examples/tuners/ga_customer_tuner/customer_tuner.py)
- [examples/tuners/weight_sharing/ga_customer_tuner/customer_tuner.py](examples/tuners/weight_sharing/ga_customer_tuner/customer_tuner.py)
- [nni/runtime/command_channel/__init__.py](nni/runtime/command_channel/__init__.py)
- [nni/tools/nnictl/legacy_launcher.py](nni/tools/nnictl/legacy_launcher.py)
- [ts/nni_manager/common/command_channel/http.ts](ts/nni_manager/common/command_channel/http.ts)
- [ts/nni_manager/common/command_channel/interface.ts](ts/nni_manager/common/command_channel/interface.ts)
- [ts/nni_manager/common/globals/arguments.ts](ts/nni_manager/common/globals/arguments.ts)
- [ts/nni_manager/common/globals/index.ts](ts/nni_manager/common/globals/index.ts)
- [ts/nni_manager/common/globals/rest.ts](ts/nni_manager/common/globals/rest.ts)
- [ts/nni_manager/common/globals/shutdown.ts](ts/nni_manager/common/globals/shutdown.ts)
- [ts/nni_manager/common/globals/unittest.ts](ts/nni_manager/common/globals/unittest.ts)
- [ts/nni_manager/common/log.ts](ts/nni_manager/common/log.ts)
- [ts/nni_manager/common/manager.ts](ts/nni_manager/common/manager.ts)
- [ts/nni_manager/common/trial_keeper/main.ts](ts/nni_manager/common/trial_keeper/main.ts)
- [ts/nni_manager/common/utils.ts](ts/nni_manager/common/utils.ts)
- [ts/nni_manager/core/nnimanager.ts](ts/nni_manager/core/nnimanager.ts)
- [ts/nni_manager/main.ts](ts/nni_manager/main.ts)
- [ts/nni_manager/rest_server/index.ts](ts/nni_manager/rest_server/index.ts)
- [ts/nni_manager/rest_server/restHandler.ts](ts/nni_manager/rest_server/restHandler.ts)
- [ts/nni_manager/test/common/command_channel/http.test.ts](ts/nni_manager/test/common/command_channel/http.test.ts)
- [ts/nni_manager/test/common/command_channel/websocket.test.ts](ts/nni_manager/test/common/command_channel/websocket.test.ts)
- [ts/nni_manager/test/common/globals_arguments.test.ts](ts/nni_manager/test/common/globals_arguments.test.ts)
- [ts/nni_manager/test/common/globals_log_stream.test.ts](ts/nni_manager/test/common/globals_log_stream.test.ts)
- [ts/nni_manager/test/common/globals_shutdown.test.ts](ts/nni_manager/test/common/globals_shutdown.test.ts)
- [ts/nni_manager/test/common/logging.test.ts](ts/nni_manager/test/common/logging.test.ts)
- [ts/nni_manager/test/rest_server/nni_manager_handlers.test.ts](ts/nni_manager/test/rest_server/nni_manager_handlers.test.ts)
- [ts/nni_manager/test/rest_server/rest_server.test.ts](ts/nni_manager/test/rest_server/rest_server.test.ts)

</details>



This document provides an in-depth look at the internal components of the Neural Network Intelligence (NNI) system for advanced users who need to understand or customize the platform. It covers the core management and orchestration components, communication channels, and extensibility mechanisms. For information about tuners and assessors, see [Tuners and Assessors](#5.1), and for information about the trial dispatcher system, see [Trial Dispatcher](#5.2).

## NNI Manager Architecture

The NNI Manager is the central component of the system, responsible for orchestrating experiments, managing trial jobs, and communicating with tuners and training services.

### NNI Manager Component Diagram

```mermaid
graph TD
    subgraph "NNIManager"
        constructor["constructor"]
        startExperiment["startExperiment"]
        resumeExperiment["resumeExperiment"]
        stopExperiment["stopExperiment"]
        run["run"]
        manageTrials["manageTrials"]
        requestTrialJobsStatus["requestTrialJobsStatus"]
        experimentProfile["experimentProfile"]
    end
    
    constructor --> |"initializes"| experimentProfile
    startExperiment --> |"creates"| dispatcher["dispatcher (IpcInterface)"]
    startExperiment --> |"initializes"| trainingService["trainingService"]
    run --> |"starts"| pingDispatcher["pingDispatcher"]
    run --> |"starts"| manageTrials
    run --> |"starts"| periodicallyUpdateExecDuration["periodicallyUpdateExecDuration"]
    manageTrials --> |"calls"| requestTrialJobsStatus
    requestTrialJobsStatus --> |"updates"| trialJobs["trialJobs (Map)"]
```

The `NNIManager` class implements the `Manager` interface and provides the core functionality for experiment management.

| Method | Description |
|--------|-------------|
| `startExperiment` | Initializes and starts a new experiment |
| `resumeExperiment` | Resumes a previously stopped experiment |
| `stopExperiment` | Stops the current experiment |
| `run` | The main loop that manages trials and communicates with the tuner |
| `manageTrials` | Manages trial job lifecycles |
| `requestTrialJobsStatus` | Updates the status of trial jobs |

Sources: 
- [ts/nni_manager/core/nnimanager.ts]()

## Command Channel System

The command channel system enables communication between different components of NNI, such as between the NNI Manager and tuners, or between the NNI Manager and training services.

### Command Channel Architecture

```mermaid
graph TD
    subgraph "Interfaces"
        CommandChannel["CommandChannel"]
        CommandChannelClient["CommandChannelClient"]
        CommandChannelServer["CommandChannelServer"]
    end
    
    subgraph "Implementations"
        WsChannel["WebSocket Channel"]
        HttpChannel["HTTP Channel"]
    end
    
    CommandChannel --> |"extends"| CommandChannelClient
    CommandChannel --> |"used by"| CommandChannelServer
    CommandChannelClient --> |"implemented by"| WsChannel
    CommandChannelServer --> |"implemented by"| WsChannel
    CommandChannelClient --> |"implemented by"| HttpChannel
    CommandChannelServer --> |"implemented by"| HttpChannel
```

The command channel supports various methods for communication:

| Interface Method | Description |
|------------------|-------------|
| `send` | Sends a command to the peer |
| `sendAsync` | Asynchronously sends a command, ensuring delivery |
| `onReceive` | Registers a callback for receiving commands |
| `onCommand` | Registers a callback for specific command types |
| `close` | Gracefully closes the channel |
| `terminate` | Forcefully closes the channel |

Sources:
- [ts/nni_manager/common/command_channel/interface.ts]()
- [ts/nni_manager/common/command_channel/http.ts]()
- [ts/nni_manager/test/common/command_channel/websocket.test.ts]()

## Shutdown System

The shutdown system ensures clean termination of NNI components, handling errors and resource cleanup.

### Shutdown System Workflow

```mermaid
graph TD
    ShutdownManager["ShutdownManager"] --> register["register(moduleName, callback)"]
    ShutdownManager --> initiate["initiate(reason)"]
    ShutdownManager --> criticalError["criticalError(moduleName, error)"]
    ShutdownManager --> notifyInitializeComplete["notifyInitializeComplete()"]
    
    initiate --> |"calls"| shutdown["shutdown() (private)"]
    criticalError --> |"may call"| shutdown
    
    shutdown --> |"invokes"| callbacks["Registered callbacks"]
    shutdown --> |"starts timeout"| timeoutTimer["Timeout timer"]
    timeoutTimer --> |"if callbacks not completed"| forceExit["Force exit"]
```

The shutdown system provides a graceful way to terminate NNI components:

| Method | Description |
|--------|-------------|
| `register` | Registers a module's cleanup callback |
| `initiate` | Starts the shutdown process |
| `criticalError` | Reports a critical error and initiates shutdown |
| `notifyInitializeComplete` | Marks initialization as complete |

Sources:
- [ts/nni_manager/common/globals/shutdown.ts]()
- [ts/nni_manager/test/common/globals_shutdown.test.ts]()

## REST Server System

The REST server provides HTTP APIs for managing experiments, trial jobs, and retrieving metrics.

### REST Server Architecture

```mermaid
graph TD
    RestServer["RestServer"] --> start["start()"]
    RestServer --> shutdown["shutdown()"]
    
    subgraph "Request Routing"
        mainRouter["mainRouter()"]
        fallbackRouter["fallbackRouter()"]
        netronProxy["netronProxy()"]
    end
    
    start --> |"initializes"| mainRouter
    start --> |"initializes"| fallbackRouter
    mainRouter --> |"includes"| netronProxy
    
    subgraph "REST Handler"
        NNIRestHandler["NNIRestHandler"]
        createRestHandler["createRestHandler()"]
    end
    
    NNIRestHandler --> createRestHandler
    createRestHandler --> |"creates"| router["Express Router"]
    router --> |"handles"| apiEndpoints["API Endpoints"]
```

The REST server exposes various endpoints for experiment management:

| Endpoint | Description |
|----------|-------------|
| `/experiment` | Get or update experiment profile |
| `/trial-jobs` | List trial jobs |
| `/trial-jobs/:id` | Get a specific trial job |
| `/metric-data` | Get metric data |
| `/check-status` | Check experiment status |

Sources:
- [ts/nni_manager/rest_server/index.ts]()
- [ts/nni_manager/rest_server/restHandler.ts]()
- [ts/nni_manager/test/rest_server/rest_server.test.ts]()

## Customizing Tuners

NNI allows advanced users to create custom tuners by implementing the Tuner interface.

### Custom Tuner Architecture

```mermaid
graph TD
    subgraph "Tuner Interface"
        generate_parameters["generate_parameters()"]
        receive_trial_result["receive_trial_result()"]
        update_search_space["update_search_space()"]
    end
    
    Tuner["Tuner Class"] --> |"implements"| generate_parameters
    Tuner --> |"implements"| receive_trial_result
    Tuner --> |"implements"| update_search_space
    
    CustomerTuner["CustomerTuner"] --> |"extends"| Tuner
    WeightSharingTuner["WeightSharingTuner"] --> |"extends"| Tuner
```

To create a custom tuner, implement these key methods:

| Method | Description |
|--------|-------------|
| `generate_parameters` | Generates hyperparameters for a trial |
| `receive_trial_result` | Processes trial results |
| `update_search_space` | Updates the search space |

Sources:
- [examples/tuners/ga_customer_tuner/customer_tuner.py]()
- [examples/tuners/weight_sharing/ga_customer_tuner/customer_tuner.py]()

## Experiment Lifecycle Flow

Understanding how NNI manages the lifecycle of an experiment is crucial for advanced users.

### Experiment Lifecycle Sequence

```mermaid
sequenceDiagram
    participant User
    participant NNIManager
    participant TrainingService
    participant Tuner
    
    User->>NNIManager: startExperiment(config)
    NNIManager->>NNIManager: storeExperimentProfile()
    NNIManager->>TrainingService: initTrainingService(config)
    NNIManager->>NNIManager: setupTuner(dispatcherCommand)
    NNIManager->>NNIManager: setStatus('RUNNING')
    NNIManager->>NNIManager: run()
    
    loop Experiment Running
        NNIManager->>Tuner: REQUEST_TRIAL_JOBS
        Tuner->>NNIManager: NEW_TRIAL_JOB
        NNIManager->>TrainingService: submitTrialJob(form)
        TrainingService->>NNIManager: onTrialJobMetrics
        NNIManager->>Tuner: REPORT_METRIC_DATA
    end
    
    User->>NNIManager: stopExperiment()
    NNIManager->>Tuner: TERMINATE
    NNIManager->>TrainingService: cancelTrialJob(id)
    NNIManager->>NNIManager: setStatus('STOPPED')
```

The experiment lifecycle involves these key phases:

| Phase | Description |
|-------|-------------|
| Initialization | Setting up the experiment profile, training service, and tuner |
| Running | Managing trials, collecting metrics, and adjusting hyperparameters |
| Termination | Stopping trials, releasing resources, and saving results |

Sources:
- [ts/nni_manager/core/nnimanager.ts:206-296]() (startExperiment method)
- [ts/nni_manager/core/nnimanager.ts:333-395]() (stopExperiment methods)
- [ts/nni_manager/core/nnimanager.ts:754-773]() (run method)

## Communication Between Components

NNI uses different communication mechanisms between its components.

### Component Communication Diagram

```mermaid
graph TD
    WebUI["Web UI"] <--> |"HTTP"| RestServer["REST Server"]
    RestServer <--> |"IPC"| NNIManager["NNI Manager"]
    NNIManager <--> |"WebSocket/HTTP"| Tuner["Tuner/Dispatcher"]
    NNIManager <--> |"Platform-specific"| TrainingService["Training Service"]
    TrainingService <--> |"Platform-specific"| TrialJobs["Trial Jobs"]
```

Communication channels used in NNI:

| Channel Type | Used Between | Protocol |
|--------------|--------------|----------|
| REST API | Web UI ↔ REST Server | HTTP |
| IPC Interface | REST Server ↔ NNI Manager | Direct function calls |
| Command Channel | NNI Manager ↔ Tuner | WebSocket or HTTP |
| Training Service API | NNI Manager ↔ Training Service | Platform-specific |

Sources:
- [ts/nni_manager/core/nnimanager.ts]()
- [ts/nni_manager/rest_server/index.ts]()
- [ts/nni_manager/common/command_channel/interface.ts]()

## Initialization Flow

The initialization flow of NNI involves setting up various components and establishing communication channels.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Main
    participant RestServer
    participant NNIManager
    participant TrainingService
    participant Dispatcher
    
    Main->>RestServer: new RestServer(port, urlPrefix)
    Main->>RestServer: start()
    Main->>NNIManager: startExperiment(config)
    NNIManager->>TrainingService: initTrainingService(config)
    NNIManager->>NNIManager: createCheckpointDir()
    NNIManager->>Dispatcher: setupTuner(command)
    NNIManager->>Dispatcher: init()
    NNIManager->>NNIManager: addEventListeners()
    NNIManager->>Dispatcher: sendCommand(INITIALIZE)
    NNIManager->>NNIManager: run()
```

The initialization process follows these steps:

| Step | Description |
|------|-------------|
| 1. Start REST Server | Initialize the REST server to handle API requests |
| 2. Initialize NNI Manager | Create and configure the NNI Manager |
| 3. Initialize Training Service | Set up the training service for the chosen platform |
| 4. Setup Tuner | Launch and connect to the tuner process |
| 5. Register Event Listeners | Set up event handlers for various components |
| 6. Initialize Tuner | Send initialization commands to the tuner |
| 7. Start Main Loop | Begin the main experiment management loop |

Sources:
- [ts/nni_manager/main.ts]()
- [ts/nni_manager/core/nnimanager.ts:206-239]() (startExperiment method)
- [ts/nni_manager/core/nnimanager.ts:754-773]() (run method)

## Logging System

NNI has a comprehensive logging system that allows components to log messages at different levels.

### Logging System Architecture

```mermaid
graph TD
    Logger["Logger Class"] --> trace["trace()"]
    Logger --> debug["debug()"]
    Logger --> info["info()"]
    Logger --> warning["warning()"]
    Logger --> error["error()"]
    Logger --> critical["critical()"]
    
    RobustLogger["RobustLogger"] --> |"extends"| Logger
    getLogger["getLogger()"] --> |"returns"| Logger
    getRobustLogger["getRobustLogger()"] --> |"returns"| RobustLogger
```

The logging system supports different log levels:

| Log Level | Function | Description |
|-----------|----------|-------------|
| `trace` | `logger.trace()` | Detailed debugging information |
| `debug` | `logger.debug()` | Debugging information |
| `info` | `logger.info()` | Normal operation information |
| `warning` | `logger.warning()` | Warning messages |
| `error` | `logger.error()` | Error messages |
| `critical` | `logger.critical()` | Critical errors |

Sources:
- [ts/nni_manager/common/log.ts]()
- [ts/nni_manager/test/common/logging.test.ts]()

## Global State Management

NNI uses global state management to share configuration and state across components.

### Global State Architecture

```mermaid
graph TD
    globals["globals Object"] --> args["args (NniManagerArgs)"]
    globals --> paths["paths (NniPaths)"]
    globals --> logStream["logStream (LogStream)"]
    globals --> rest["rest (RestManager)"]
    globals --> shutdown["shutdown (ShutdownManager)"]
    
    initGlobals["initGlobals()"] --> |"initializes"| globals
    parseArgs["parseArgs()"] --> |"creates"| args
    createPaths["createPaths()"] --> |"creates"| paths
    initLogStream["initLogStream()"] --> |"creates"| logStream
```

The global state includes these key components:

| Component | Description |
|-----------|-------------|
| `args` | Command-line arguments and configuration |
| `paths` | File system paths for logs, checkpoints, etc. |
| `logStream` | Stream for writing log messages |
| `rest` | REST server manager |
| `shutdown` | Shutdown manager for cleanup |

Sources:
- [ts/nni_manager/common/globals/index.ts]()
- [ts/nni_manager/common/globals/arguments.ts]()
- [ts/nni_manager/common/globals/unittest.ts]()
- [ts/nni_manager/test/common/globals_log_stream.test.ts]()

## Trial Management

While a dedicated Trial Dispatcher class is detailed in section [Trial Dispatcher](#5.2), the `NNIManager` also handles many trial management tasks through various methods.

### Trial Management Flow

```mermaid
graph TD
    NNIManager["NNIManager"] --> |"manages"| TrialJobApplicationForm["TrialJobApplicationForm"]
    NNIManager --> |"maintains"| trialJobs["trialJobs (Map)"]
    NNIManager --> |"maintains"| waitingTrials["waitingTrials (Array)"]
    
    subgraph "Trial Management"
        submitTrialJob["submitTrialJob()"]
        cancelTrialJob["cancelTrialJob()"]
        getTrialJob["getTrialJob()"]
        listTrialJobs["listTrialJobs()"]
    end
    
    NNIManager --> |"dispatches"| submitTrialJob
    NNIManager --> |"dispatches"| cancelTrialJob
    NNIManager --> |"dispatches"| getTrialJob
    NNIManager --> |"dispatches"| listTrialJobs
    
    submitTrialJob --> |"sends to"| TrainingService["TrainingService"]
```

The `NNIManager` handles trial job management through these operations:

| Operation | Description |
|-----------|-------------|
| Creating trial jobs | Creating trial job configurations from tuner suggestions |
| Submitting trials | Sending trial jobs to the training service |
| Monitoring trials | Tracking the status and results of trials |
| Cancelling trials | Stopping running trials when needed |

Sources:
- [ts/nni_manager/core/nnimanager.ts:664-746]() (manageTrials method)
- [ts/nni_manager/core/nnimanager.ts:607-662]() (requestTrialJobsStatus method)

---

# Page: Tuners and Assessors

# Tuners and Assessors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tuners/ga_customer_tuner/customer_tuner.py](examples/tuners/ga_customer_tuner/customer_tuner.py)
- [examples/tuners/random_nas_tuner/random_nas_tuner.py](examples/tuners/random_nas_tuner/random_nas_tuner.py)
- [examples/tuners/weight_sharing/ga_customer_tuner/customer_tuner.py](examples/tuners/weight_sharing/ga_customer_tuner/customer_tuner.py)

</details>



## Purpose and Scope

This document provides a detailed technical explanation of Tuners and Assessors, which are core components in NNI's hyperparameter optimization system. Tuners are responsible for suggesting hyperparameter configurations to try, while Assessors evaluate trial performance and make early stopping decisions. Together, they form the intelligence behind NNI's automated machine learning capabilities.

For information about using these components in experiments, see [Hyperparameter Optimization](#3.1). For details on how the NNI Manager coordinates with Tuners and Assessors, see [NNI Manager](#2.1).

## Overview of Tuners and Assessors in NNI Architecture

Tuners and Assessors play a critical role in the NNI system by guiding the exploration of the hyperparameter search space and optimizing resource usage.

```mermaid
flowchart TB
    subgraph "NNI Core System"
        NNIManager["NNI Manager"]
        MsgDispatcher["Message Dispatcher"]
        Tuners["Tuners"]
        Assessors["Assessors"]
        TrialJobs["Trial Jobs"]
    end
    
    User["User"] -->|"defines search space,\ntuner selection"| NNIManager
    NNIManager <-->|"passes metrics,\nreceives decisions"| MsgDispatcher
    MsgDispatcher <-->|"requests parameters"| Tuners
    MsgDispatcher <-->|"sends intermediate results,\nreceives early stopping decisions"| Assessors
    NNIManager -->|"launches with suggested parameters"| TrialJobs
    TrialJobs -->|"report metrics"| NNIManager
```

Sources: examples/tuners/ga_customer_tuner/customer_tuner.py, examples/tuners/random_nas_tuner/random_nas_tuner.py

## Tuner Component

### Tuner Interface and Lifecycle

A Tuner in NNI is responsible for generating hyperparameter configurations based on the search space and previous trial results. All tuners implement the base `Tuner` interface.

```mermaid
classDiagram
    class Tuner {
        +update_search_space(search_space)
        +generate_parameters(parameter_id, **kwargs)
        +receive_trial_result(parameter_id, parameters, value, **kwargs)
    }
    
    class TPETuner {
        +generate_parameters()
        +receive_trial_result()
    }
    
    class RandomTuner {
        +generate_parameters()
        +receive_trial_result()
    }
    
    class EvolutionTuner {
        +generate_parameters()
        +receive_trial_result()
    }
    
    class CustomTuner {
        +generate_parameters()
        +receive_trial_result()
    }
    
    Tuner <|-- TPETuner
    Tuner <|-- RandomTuner
    Tuner <|-- EvolutionTuner
    Tuner <|-- CustomTuner
```

Sources: examples/tuners/ga_customer_tuner/customer_tuner.py, examples/tuners/random_nas_tuner/random_nas_tuner.py

### Tuner Methods

The core Tuner interface consists of three key methods:

1. **update_search_space**: Initializes or updates the search space definition
2. **generate_parameters**: Generates a set of hyperparameters for a new trial
3. **receive_trial_result**: Processes the results from a completed trial

Here's how these methods interact in the optimization process:

```mermaid
sequenceDiagram
    participant User
    participant NNIManager as "NNI Manager"
    participant Tuner
    participant Trial
    
    User->>NNIManager: Create experiment with search space
    NNIManager->>Tuner: update_search_space(search_space)
    loop For each trial
        NNIManager->>Tuner: generate_parameters(parameter_id)
        Tuner-->>NNIManager: parameter configuration
        NNIManager->>Trial: Launch with parameters
        Trial-->>NNIManager: Report final result
        NNIManager->>Tuner: receive_trial_result(parameter_id, parameters, value)
    end
```

Sources: examples/tuners/ga_customer_tuner/customer_tuner.py:73-132, examples/tuners/random_nas_tuner/random_nas_tuner.py:32-54

### Built-in Tuners

NNI provides various built-in tuners implementing different optimization algorithms:

| Tuner | Algorithm Type | Use Case |
|-------|---------------|----------|
| Random | Random search | Baseline tuning, suitable for small search spaces |
| GridSearch | Grid search | Exhaustive search for small search spaces |
| TPE | Tree-structured Parzen Estimator | Good general-purpose tuner for various problems |
| SMAC | Sequential Model-based Algorithm Configuration | Good for discrete hyperparameters |
| Anneal | Simulated annealing | Good for search spaces with "peaks" and "valleys" |
| Evolution | Evolutionary algorithm | Suitable for complex search spaces |
| BatchTuner | User-defined search space | When exact configurations need to be tested |
| MetisTuner | Metis algorithm | Optimization with numerical hyperparameters |
| BOHB | Bayesian Optimization HyperBand | For expensive model evaluations |
| GP Tuner | Gaussian Process | For small search spaces with continuous parameters |
| Network Morphism | Network morphism-based search | Neural Architecture Search |
| PPO Tuner | PPO based tuner | Reinforcement learning based tuning |

Sources: examples/tuners/ga_customer_tuner/customer_tuner.py, examples/tuners/random_nas_tuner/random_nas_tuner.py

## Assessor Component

### Assessor Interface and Lifecycle

Assessors analyze intermediate results of trials to make early stopping decisions, saving computational resources by terminating unpromising trials.

```mermaid
classDiagram
    class Assessor {
        +assess_trial(trial_history)
        +trial_end(trial_history)
    }
    
    class MedianStopAssessor {
        +assess_trial()
        +trial_end()
    }
    
    class CurveStopAssessor {
        +assess_trial()
        +trial_end()
    }
    
    class CustomAssessor {
        +assess_trial()
        +trial_end()
    }
    
    Assessor <|-- MedianStopAssessor
    Assessor <|-- CurveStopAssessor
    Assessor <|-- CustomAssessor
```

### Assessor Methods

The Assessor interface primarily consists of two methods:

1. **assess_trial**: Assesses intermediate results to decide whether to early-stop a trial
2. **trial_end**: Processes information about a completed trial

## Tuner-Assessor Communication Flow

During an experiment, Tuners and Assessors interact with the NNI Manager and other components through a well-defined communication flow:

```mermaid
sequenceDiagram
    participant NNIManager as "NNI Manager"
    participant MsgDispatcher as "Message Dispatcher"
    participant Tuner
    participant Assessor
    participant Trial
    
    NNIManager->>MsgDispatcher: Initialize
    MsgDispatcher->>Tuner: Connect
    MsgDispatcher->>Assessor: Connect
    
    loop For each trial
        NNIManager->>MsgDispatcher: Request new parameters
        MsgDispatcher->>Tuner: Request parameters
        Tuner-->>MsgDispatcher: Return parameters
        MsgDispatcher-->>NNIManager: Return parameters
        NNIManager->>Trial: Launch with parameters
        
        loop During training
            Trial-->>NNIManager: Report intermediate result
            NNIManager->>MsgDispatcher: Forward intermediate result
            MsgDispatcher->>Assessor: Process intermediate result
            Assessor-->>MsgDispatcher: Early stopping decision
            MsgDispatcher-->>NNIManager: Early stopping decision
            alt If early stop
                NNIManager->>Trial: Terminate
            end
        end
        
        Trial-->>NNIManager: Report final result
        NNIManager->>MsgDispatcher: Forward final result
        MsgDispatcher->>Tuner: Update with final result
    end
```

Sources: examples/tuners/ga_customer_tuner/customer_tuner.py:199-223

## Custom Tuner Implementation

### Base Requirements

To implement a custom tuner, you need to:

1. Inherit from the `Tuner` base class
2. Implement the required interface methods
3. Handle hyperparameter generation based on your algorithm
4. Process trial results to inform future suggestions

Here's a simplified example of a custom tuner implementation:

```python
from nni.tuner import Tuner
from nni.utils import extract_scalar_reward

class CustomTuner(Tuner):
    def __init__(self, optimize_mode):
        self.optimize_mode = optimize_mode
        # Initialize your tuner-specific state

    def update_search_space(self, search_space):
        # Process and store the search space
        pass

    def generate_parameters(self, parameter_id, **kwargs):
        # Generate new hyperparameter configuration
        # Return a serializable object
        return {...}

    def receive_trial_result(self, parameter_id, parameters, value, **kwargs):
        # Process the trial result
        # Update internal model based on the feedback
        pass
```

Sources: examples/tuners/ga_customer_tuner/customer_tuner.py:73-132, examples/tuners/random_nas_tuner/random_nas_tuner.py:32-54

### Example: Genetic Algorithm Tuner

NNI provides examples of custom tuners, such as the GA (Genetic Algorithm) Customer Tuner:

```mermaid
flowchart TD
    subgraph "GA Customer Tuner"
        Init["Initialize Population"]
        Generate["Generate Parameters\n(Select individual or mutate)"]
        Receive["Receive Trial Result\n(Add to population)"]
        Optimize["Optimize Population\n(Evolution selection)"]
    end
    
    Init --> Generate
    Generate --> Receive
    Receive --> Optimize
    Optimize --> Generate
```

This tuner implements evolutionary search by:

1. Creating an initial population of hyperparameter configurations
2. Generating parameters by selecting from the population or mutating existing ones
3. Receiving trial results and incorporating them into the population
4. Using evolutionary principles to guide the search process

Sources: examples/tuners/ga_customer_tuner/customer_tuner.py:73-132, examples/tuners/weight_sharing/ga_customer_tuner/customer_tuner.py:69-225

### Example: Random NAS Tuner

The RandomNASTuner is a simpler example that implements random neural architecture search:

```mermaid
flowchart TD
    subgraph "Random NAS Tuner"
        UpdateSS["Update Search Space"]
        GenRand["Generate Random Architecture"]
        ReturnArch["Return Architecture"]
        RecvResult["Receive Trial Result (No-op)"]
    end
    
    UpdateSS --> GenRand
    GenRand --> ReturnArch
    ReturnArch --> RecvResult
```

This tuner:
1. Creates a random architecture by selecting random options from layer choices and input choices
2. Doesn't use trial results to inform future suggestions (pure random search)

Sources: examples/tuners/random_nas_tuner/random_nas_tuner.py:32-54

## Weight Sharing in Tuners

For more advanced scenarios like Neural Architecture Search, NNI supports weight sharing between trials to accelerate the search process.

The `CustomerTuner` in the weight sharing example implements:

1. A method to track shared layer IDs between trials
2. Mechanisms for loading previously trained weights
3. Synchronization between trials using events

```mermaid
flowchart TB
    subgraph "Weight Sharing Process"
        Init["Initialize Population"]
        Generate["Generate Parameters with Shared IDs"]
        Save["Save Trial Weights"]
        Restore["Restore Weights from Parent"]
        Receive["Receive Trial Result"]
    end
    
    Init --> Generate
    Generate --> Restore
    Restore --> Save
    Save --> Receive
    Receive --> Generate
```

This approach significantly reduces the training time for neural architecture search by reusing learned weights across trials.

Sources: examples/tuners/weight_sharing/ga_customer_tuner/customer_tuner.py:69-197

## Best Practices

When working with Tuners and Assessors in NNI, consider the following best practices:

1. **Tuner Selection**: Choose the appropriate tuner based on your search space characteristics and computational budget
2. **Search Space Design**: Design your search space carefully to help the tuner navigate efficiently
3. **Assessor Configuration**: Configure assessors with appropriate patience and threshold values
4. **Custom Implementation**: When implementing custom tuners, ensure thread safety and proper error handling
5. **Metrics Reporting**: Structure your trial code to report intermediate and final metrics consistently

## Integration with NNI Manager

The NNI Manager coordinates the execution of tuners and assessors through a well-defined interface:

1. The Manager initializes tuners and assessors based on experiment configuration
2. It routes parameter requests and trial results through the message dispatcher
3. It enforces the execution workflow and handles error conditions

Sources: examples/tuners/ga_customer_tuner/customer_tuner.py:73-132, examples/tuners/random_nas_tuner/random_nas_tuner.py:32-54

---

# Page: Trial Dispatcher

# Trial Dispatcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nni/runtime/command_channel/__init__.py](nni/runtime/command_channel/__init__.py)
- [nni/tools/nnictl/legacy_launcher.py](nni/tools/nnictl/legacy_launcher.py)
- [ts/nni_manager/common/command_channel/http.ts](ts/nni_manager/common/command_channel/http.ts)
- [ts/nni_manager/common/command_channel/interface.ts](ts/nni_manager/common/command_channel/interface.ts)
- [ts/nni_manager/common/globals/arguments.ts](ts/nni_manager/common/globals/arguments.ts)
- [ts/nni_manager/common/globals/index.ts](ts/nni_manager/common/globals/index.ts)
- [ts/nni_manager/common/globals/rest.ts](ts/nni_manager/common/globals/rest.ts)
- [ts/nni_manager/common/globals/shutdown.ts](ts/nni_manager/common/globals/shutdown.ts)
- [ts/nni_manager/common/globals/unittest.ts](ts/nni_manager/common/globals/unittest.ts)
- [ts/nni_manager/common/log.ts](ts/nni_manager/common/log.ts)
- [ts/nni_manager/common/manager.ts](ts/nni_manager/common/manager.ts)
- [ts/nni_manager/common/shellUtils.ts](ts/nni_manager/common/shellUtils.ts)
- [ts/nni_manager/common/trial_keeper/main.ts](ts/nni_manager/common/trial_keeper/main.ts)
- [ts/nni_manager/common/utils.ts](ts/nni_manager/common/utils.ts)
- [ts/nni_manager/config/aml/amlUtil.py](ts/nni_manager/config/aml/amlUtil.py)
- [ts/nni_manager/core/nnimanager.ts](ts/nni_manager/core/nnimanager.ts)
- [ts/nni_manager/main.ts](ts/nni_manager/main.ts)
- [ts/nni_manager/rest_server/index.ts](ts/nni_manager/rest_server/index.ts)
- [ts/nni_manager/rest_server/restHandler.ts](ts/nni_manager/rest_server/restHandler.ts)
- [ts/nni_manager/test/common/command_channel/http.test.ts](ts/nni_manager/test/common/command_channel/http.test.ts)
- [ts/nni_manager/test/common/command_channel/websocket.test.ts](ts/nni_manager/test/common/command_channel/websocket.test.ts)
- [ts/nni_manager/test/common/globals_arguments.test.ts](ts/nni_manager/test/common/globals_arguments.test.ts)
- [ts/nni_manager/test/common/globals_log_stream.test.ts](ts/nni_manager/test/common/globals_log_stream.test.ts)
- [ts/nni_manager/test/common/globals_shutdown.test.ts](ts/nni_manager/test/common/globals_shutdown.test.ts)
- [ts/nni_manager/test/common/logging.test.ts](ts/nni_manager/test/common/logging.test.ts)
- [ts/nni_manager/test/common/shell_utils.test.ts](ts/nni_manager/test/common/shell_utils.test.ts)
- [ts/nni_manager/test/rest_server/nni_manager_handlers.test.ts](ts/nni_manager/test/rest_server/nni_manager_handlers.test.ts)
- [ts/nni_manager/test/rest_server/rest_server.test.ts](ts/nni_manager/test/rest_server/rest_server.test.ts)
- [ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts](ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts)
- [ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts](ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts)
- [ts/nni_manager/training_service/kubernetes/kubernetesJobRestServer.ts](ts/nni_manager/training_service/kubernetes/kubernetesJobRestServer.ts)
- [ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts](ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts)
- [ts/nni_manager/training_service/local/gpuScheduler.ts](ts/nni_manager/training_service/local/gpuScheduler.ts)
- [ts/nni_manager/training_service/local/localTrainingService.ts](ts/nni_manager/training_service/local/localTrainingService.ts)
- [ts/nni_manager/training_service/remote_machine/gpuScheduler.ts](ts/nni_manager/training_service/remote_machine/gpuScheduler.ts)
- [ts/nni_manager/training_service/reusable/aml/amlClient.ts](ts/nni_manager/training_service/reusable/aml/amlClient.ts)
- [ts/nni_manager/training_service/reusable/environments/amlEnvironmentService.ts](ts/nni_manager/training_service/reusable/environments/amlEnvironmentService.ts)
- [ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts](ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts)
- [ts/nni_manager/training_service/reusable/environments/localEnvironmentService.ts](ts/nni_manager/training_service/reusable/environments/localEnvironmentService.ts)
- [ts/nni_manager/training_service/reusable/environments/remoteEnvironmentService.ts](ts/nni_manager/training_service/reusable/environments/remoteEnvironmentService.ts)
- [ts/nni_manager/training_service/reusable/routerTrainingService.ts](ts/nni_manager/training_service/reusable/routerTrainingService.ts)
- [ts/nni_manager/training_service/reusable/trialDispatcher.ts](ts/nni_manager/training_service/reusable/trialDispatcher.ts)

</details>



The Trial Dispatcher is a core component in NNI that manages the distribution of trials to various execution environments. It serves as a bridge between the NNI Manager and different training environments, handling the allocation of resources, environment provisioning, and trial execution. This page documents the Trial Dispatcher's architecture, workflow, and key components.

For information about training services implementation, see [Training Services](#2.2).

## Overview

Trial Dispatcher implements the `TrainingService` interface and acts as an intermediate layer that abstracts away the specifics of different execution environments. It enables trials to run across diverse platforms including local machines, remote machines, Azure ML, Kubernetes clusters, and others, while providing a consistent interface to the NNI Manager.

```mermaid
graph TD
    NNIManager["NNI Manager"] --> |"submits trials"| TrialDispatcher["Trial Dispatcher"]
    TrialDispatcher --> |"dispatches to"| EnvServices["Environment Services"]
    TrialDispatcher --> |"manages"| Storage["Storage Services"]
    TrialDispatcher --> |"schedules"| GPUScheduler["GPU Scheduler"]
    
    EnvServices --> LocalEnv["Local Environment"]
    EnvServices --> RemoteEnv["Remote Environment"]
    EnvServices --> AMLEnv["Azure ML Environment"]
    EnvServices --> K8sEnv["Kubernetes Environment"]
    
    TrialDispatcher --> |"collects metrics"| NNIManager
    
    class NNIManager,TrialDispatcher,EnvServices,Storage,GPUScheduler,LocalEnv,RemoteEnv,AMLEnv,K8sEnv node
```

Sources:
- [ts/nni_manager/training_service/reusable/trialDispatcher.ts:38-110](ts/nni_manager/training_service/reusable/trialDispatcher.ts:38-110)
- [ts/nni_manager/core/nnimanager.ts:467-494](ts/nni_manager/core/nnimanager.ts:467-494)
- [ts/nni_manager/training_service/reusable/routerTrainingService.ts:18-36](ts/nni_manager/training_service/reusable/routerTrainingService.ts:18-36)

## Components and Architecture

The Trial Dispatcher is composed of several key components that work together to manage trial execution:

```mermaid
classDiagram
    class TrialDispatcher {
        -metricsEmitter: EventEmitter
        -trials: Map<string, TrialDetail>
        -environments: Map<string, EnvironmentInformation>
        -environmentServiceList: EnvironmentService[]
        -commandChannelSet: Set<CommandChannel>
        -commandEmitter: EventEmitter
        -gpuScheduler: GpuScheduler
        +construct(config: ExperimentConfig): TrialDispatcher
        +submitTrialJob(form: TrialJobApplicationForm): Promise<TrialDetail>
        +cancelTrialJob(trialJobId: string): Promise<void>
        +run(): Promise<void>
        -trialManagementLoop(): Promise<void>
        -environmentMaintenanceLoop(): Promise<void>
        -selectEnvironmentService(): EnvironmentService
        -requestEnvironment(environmentService: EnvironmentService): Promise<void>
        -allocateEnvironment(trial: TrialDetail, environment: EnvironmentInformation): Promise<void>
        -getStorageService(environmentService: EnvironmentService): StorageService
    }
    
    class EnvironmentService {
        <<abstract>>
        +init(): Promise<void>
        +refreshEnvironmentsStatus(environments: EnvironmentInformation[]): Promise<void>
        +startEnvironment(environment: EnvironmentInformation): Promise<void>
        +stopEnvironment(environment: EnvironmentInformation): Promise<void>
        +getCommandChannel: CommandChannel
        +hasMoreEnvironments: boolean
        +hasStorageService: boolean
        +environmentMaintenceLoopInterval: number
    }
    
    class EnvironmentInformation {
        +id: string
        +status: string
        +isAlive: boolean
        +trackingUrl: string
        +runnerWorkingFolder: string
        +command: string
        +useSharedStorage: boolean
        +runningTrialCount: number
        +assignedTrialCount: number
    }
    
    class CommandChannel {
        <<interface>>
        +sendCommand(environment: EnvironmentInformation, command: string, data: any): Promise<void>
        +start(): Promise<void>
        +stop(): Promise<void>
    }
    
    class StorageService {
        <<interface>>
        +initialize(trialConfig: string, trialJobId: string): Promise<void>
        +copyDirectory(source: string, destination: string): Promise<string>
        +joinPath(baseDir: string, relPath: string): string
    }
    
    TrialDispatcher --> "0..*" EnvironmentService: manages
    TrialDispatcher --> "0..*" CommandChannel: communicates via
    TrialDispatcher --> "0..1" StorageService: utilizes
    EnvironmentService --> CommandChannel: provides
    TrialDispatcher --> "0..*" EnvironmentInformation: tracks
```

Sources:
- [ts/nni_manager/training_service/reusable/trialDispatcher.ts:38-226](ts/nni_manager/training_service/reusable/trialDispatcher.ts:38-226)
- [ts/nni_manager/training_service/reusable/environment.ts](ts/nni_manager/training_service/reusable/environment.ts)
- [ts/nni_manager/training_service/reusable/commandChannel.ts](ts/nni_manager/training_service/reusable/commandChannel.ts)
- [ts/nni_manager/training_service/reusable/storageService.ts](ts/nni_manager/training_service/reusable/storageService.ts)

### Key Components

1. **TrialDispatcher**: The main class that implements the TrainingService interface and coordinates the execution of trials across different environments.

2. **Environment Services**: These services manage specific execution environments like Local, Remote, AML, or Kubernetes. Each environment service is responsible for starting, stopping, and monitoring environments of its type.

3. **Command Channels**: Used for communication between the Trial Dispatcher and trial processes. They facilitate sending commands and receiving metrics.

4. **Storage Services**: Manage code transfer between the NNI manager and execution environments. They can be shared or environment-specific.

5. **GPU Scheduler**: Allocates GPU resources to trials when GPU scheduling is enabled.

Sources:
- [ts/nni_manager/training_service/reusable/trialDispatcher.ts:38-132](ts/nni_manager/training_service/reusable/trialDispatcher.ts:38-132)
- [ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts:13-39](ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts:13-39)

## Trial Dispatcher Workflow

The Trial Dispatcher follows a specific workflow to manage trials:

```mermaid
sequenceDiagram
    participant NNIManager as "NNI Manager"
    participant TrialDispatcher as "Trial Dispatcher"
    participant EnvService as "Environment Service"
    participant Environment as "Environment"
    participant Trial as "Trial Process"
    
    NNIManager->>TrialDispatcher: submitTrialJob(form)
    TrialDispatcher->>TrialDispatcher: Create TrialDetail
    TrialDispatcher->>TrialDispatcher: Add to waiting trials
    
    loop Trial Management Loop
        TrialDispatcher->>TrialDispatcher: Check for waiting trials
        TrialDispatcher->>TrialDispatcher: Select environment service
        TrialDispatcher->>EnvService: requestEnvironment()
        EnvService->>Environment: Create environment
        EnvService->>TrialDispatcher: Return environment
        
        TrialDispatcher->>TrialDispatcher: Schedule trial to environment
        TrialDispatcher->>TrialDispatcher: Prepare code and configuration
        TrialDispatcher->>EnvService: startEnvironment(environment)
        EnvService->>Environment: Start environment
        Environment->>Trial: Launch trial process
        
        Trial->>TrialDispatcher: Report metrics
        TrialDispatcher->>NNIManager: Forward metrics
        
        TrialDispatcher->>TrialDispatcher: Refresh environment status
        alt Trial Completes
            Trial->>Environment: Exit
            Environment->>EnvService: Update status
            EnvService->>TrialDispatcher: Report completion
            TrialDispatcher->>TrialDispatcher: Release environment
        else Cancel Trial
            NNIManager->>TrialDispatcher: cancelTrialJob(trialJobId)
            TrialDispatcher->>EnvService: stopEnvironment(environment)
            EnvService->>Environment: Stop environment
            Environment->>Trial: Terminate
            TrialDispatcher->>TrialDispatcher: Update trial status
        end
    end
```

Sources:
- [ts/nni_manager/training_service/reusable/trialDispatcher.ts:397-624](ts/nni_manager/training_service/reusable/trialDispatcher.ts:397-624)
- [ts/nni_manager/training_service/reusable/trialDispatcher.ts:161-205](ts/nni_manager/training_service/reusable/trialDispatcher.ts:161-205)
- [ts/nni_manager/core/nnimanager.ts:664-746](ts/nni_manager/core/nnimanager.ts:664-746)

### Trial Lifecycle

1. **Submission**: NNI Manager submits a trial job to the Trial Dispatcher.
2. **Waiting**: The trial is added to a waiting queue until an environment becomes available.
3. **Environment Allocation**: An environment is allocated for the trial, based on resource availability.
4. **Execution**: The trial code is transferred to the environment and executed.
5. **Metrics Collection**: The trial reports metrics back to the Trial Dispatcher, which forwards them to the NNI Manager.
6. **Completion/Termination**: The trial completes or is terminated, and the environment is either released or reused.

Sources:
- [ts/nni_manager/training_service/reusable/trialDispatcher.ts:161-169](ts/nni_manager/training_service/reusable/trialDispatcher.ts:161-169)
- [ts/nni_manager/training_service/reusable/trialDispatcher.ts:397-624](ts/nni_manager/training_service/reusable/trialDispatcher.ts:397-624)

## Environment Services

The Trial Dispatcher supports various environment services, each handling a specific type of execution environment:

### Local Environment Service

Manages the execution of trials on the local machine. It creates and manages local processes to run the trials.

Sources:
- [ts/nni_manager/training_service/reusable/environments/localEnvironmentService.ts:19-139](ts/nni_manager/training_service/reusable/environments/localEnvironmentService.ts:19-139)

### Remote Environment Service

Manages the execution of trials on remote machines. It uses SSH to connect to remote machines and run the trials.

Sources:
- [ts/nni_manager/training_service/reusable/environments/remoteEnvironmentService.ts:19-300](ts/nni_manager/training_service/reusable/environments/remoteEnvironmentService.ts:19-300)

### Azure ML Environment Service

Manages the execution of trials on Azure Machine Learning. It creates and manages Azure ML jobs to run the trials.

Sources:
- [ts/nni_manager/training_service/reusable/environments/amlEnvironmentService.ts:19-132](ts/nni_manager/training_service/reusable/environments/amlEnvironmentService.ts:19-132)
- [ts/nni_manager/training_service/reusable/aml/amlClient.ts:7-37](ts/nni_manager/training_service/reusable/aml/amlClient.ts:7-37)

### Kubernetes-based Environment Services

Manages the execution of trials on Kubernetes clusters. This includes Kubeflow and FrameworkController environment services.

Sources:
- [ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts:31-65](ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts:31-65)
- [ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts:36-97](ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts:36-97)

## Resource Scheduling

The Trial Dispatcher uses different strategies for resource scheduling depending on configuration:

### GPU Scheduling

When GPU scheduling is enabled (`enableGpuScheduler` is true), the Trial Dispatcher uses a GPU scheduler to allocate GPUs to trials. This allows multiple trials to share a GPU or use multiple GPUs.

```mermaid
flowchart TD
    TD["Trial Dispatcher"] --> CheckGPU{"GPU Scheduling Enabled?"}
    CheckGPU -->|"Yes"| GPUScheduler["GPU Scheduler"]
    CheckGPU -->|"No"| OneTrialPerEnv["One Trial Per Environment"]
    
    GPUScheduler --> FindEnv["Find Environment with Available GPUs"]
    FindEnv --> AllocateGPU["Allocate GPUs to Trial"]
    
    OneTrialPerEnv --> FindIdleEnv["Find Idle Environment"]
    FindIdleEnv --> AssignTrial["Assign Trial to Environment"]
    
    AllocateGPU --> LaunchTrial["Launch Trial"]
    AssignTrial --> LaunchTrial
```

Sources:
- [ts/nni_manager/training_service/reusable/trialDispatcher.ts:524-589](ts/nni_manager/training_service/reusable/trialDispatcher.ts:524-589)
- [ts/nni_manager/training_service/reusable/gpuScheduler.ts:26-72](ts/nni_manager/training_service/reusable/gpuScheduler.ts:26-72)

### Environment Selection

The Trial Dispatcher selects environment services for new trials using a simple strategy:

1. Identify valid environment services that have more environments available
2. Randomly select one of the valid environment services

Sources:
- [ts/nni_manager/training_service/reusable/trialDispatcher.ts:628-640](ts/nni_manager/training_service/reusable/trialDispatcher.ts:628-640)

## Storage Management

The Trial Dispatcher supports different storage options for transferring code and data:

### Mounted Storage Service

Used when an environment service does not have its own storage service. It creates a temporary directory on the local machine for trials.

### Shared Storage Service

Used to share storage across different environments. It can be configured to use NFS or Azure Blob storage.

Sources:
- [ts/nni_manager/training_service/reusable/trialDispatcher.ts:211-225](ts/nni_manager/training_service/reusable/trialDispatcher.ts:211-225)
- [ts/nni_manager/training_service/reusable/trialDispatcher.ts:134-135](ts/nni_manager/training_service/reusable/trialDispatcher.ts:134-135)

## Maintenance Loops

The Trial Dispatcher runs two main maintenance loops:

### Environment Maintenance Loop

Periodically refreshes the status of all environments and updates their isAlive status. This loop ensures that the Trial Dispatcher has up-to-date information about the availability and health of environments.

Sources:
- [ts/nni_manager/training_service/reusable/trialDispatcher.ts:329-394](ts/nni_manager/training_service/reusable/trialDispatcher.ts:329-394)

### Trial Management Loop

Manages the lifecycle of trials. It:
- Updates the status of running trials
- Allocates environments for waiting trials
- Requests new environments when needed
- Schedules trials to environments based on resource availability

Sources:
- [ts/nni_manager/training_service/reusable/trialDispatcher.ts:397-624](ts/nni_manager/training_service/reusable/trialDispatcher.ts:397-624)

## Integration with NNI Manager

The Trial Dispatcher integrates with the NNI Manager through the `TrainingService` interface. The NNI Manager can:

1. Submit trial jobs to the Trial Dispatcher
2. Update trial jobs (for multi-phase experiments)
3. Cancel trial jobs
4. Get information about trial jobs
5. Receive metrics from trial jobs

The RouterTrainingService class acts as an intermediary that selects between different training service implementations, including the Trial Dispatcher.

Sources:
- [ts/nni_manager/core/nnimanager.ts:467-494](ts/nni_manager/core/nnimanager.ts:467-494)
- [ts/nni_manager/training_service/reusable/routerTrainingService.ts:18-36](ts/nni_manager/training_service/reusable/routerTrainingService.ts:18-36)

## Conclusion

The Trial Dispatcher is a crucial component in the NNI system that enables the execution of trials across diverse environments. It provides a uniform interface to the NNI Manager while handling the complexities of different execution platforms. Its modular design with environment services, command channels, and storage services allows for extensibility and flexibility in supporting new environments and features.

---

# Page: Graph Generation

# Graph Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/concrete_tracer/concrete_trace_distilbert.py](examples/concrete_tracer/concrete_trace_distilbert.py)
- [examples/concrete_tracer/concrete_trace_yolov3.py](examples/concrete_tracer/concrete_trace_yolov3.py)
- [examples/concrete_tracer/concrete_trace_yolov5.py](examples/concrete_tracer/concrete_trace_yolov5.py)
- [nni/common/concrete_trace_utils/concrete_proxy.py](nni/common/concrete_trace_utils/concrete_proxy.py)
- [nni/common/concrete_trace_utils/concrete_tracer.py](nni/common/concrete_trace_utils/concrete_tracer.py)
- [nni/common/concrete_trace_utils/operator_patcher.py](nni/common/concrete_trace_utils/operator_patcher.py)
- [nni/common/concrete_trace_utils/utils.py](nni/common/concrete_trace_utils/utils.py)
- [nni/common/graph_utils.py](nni/common/graph_utils.py)
- [test/algo/compression/pruning/test_auto_conv.py](test/algo/compression/pruning/test_auto_conv.py)
- [test/algo/compression/pruning/test_concrete_trace_dce.py](test/algo/compression/pruning/test_concrete_trace_dce.py)
- [test/algo/compression/pruning/test_concrete_trace_mix_trace.py](test/algo/compression/pruning/test_concrete_trace_mix_trace.py)
- [test/algo/compression/pruning/test_concrete_trace_mmdetection.py](test/algo/compression/pruning/test_concrete_trace_mmdetection.py)

</details>



This page documents the graph generation systems in NNI, which create computational graph representations of neural network models. These graph representations are essential for model analysis, transformation, and optimization in NNI's model compression and neural architecture search (NAS) features. For information about using these graphs in specific tasks, see [Hyperparameter Optimization](#3.1), [Neural Architecture Search](#3.2), and [Model Compression](#3.3).

## Overview

Graph generation in NNI provides a way to extract the structure of a neural network model into a manipulable representation. This allows for:

1. Analysis of model architecture
2. Transformation of models for compression
3. Graph-based neural architecture search
4. Visualization of model structure

```mermaid
flowchart TD
    subgraph "Model Input"
        Model["PyTorch Model"]
        DummyInput["Dummy Input"]
    end
    
    subgraph "Graph Generation"
        TorchGraph["TorchGraph"]
        ConcreteTracer["ConcreteTracer"]
        
        Model --> TorchGraph
        DummyInput --> TorchGraph
        
        Model --> ConcreteTracer
        DummyInput --> ConcreteTracer
    end
    
    subgraph "Graph Representations"
        TModuleGraph["TorchModuleGraph"]
        TProtoGraph["TorchProtoGraph"]
        TracedGraph["Traced Graph Module"]
        
        TorchGraph --> TModuleGraph
        TorchGraph --> TProtoGraph
        ConcreteTracer --> TracedGraph
    end
    
    subgraph "Applications"
        NAS["Neural Architecture Search"]
        Compression["Model Compression"]
        Visualization["Model Visualization"]
        
        TModuleGraph --> NAS
        TModuleGraph --> Compression
        TProtoGraph --> Visualization
        TracedGraph --> Compression
    end
```

Sources: [nni/common/graph_utils.py:24-31](), [nni/common/concrete_trace_utils/concrete_tracer.py:138-144]()

## Graph Representation Methods

NNI provides two main approaches to generate model graphs:

### 1. TorchGraph-based Representations

The `TorchGraph` family of classes uses PyTorch's JIT tracing to extract model structure:

```mermaid
classDiagram
    class TorchGraph {
        +trace: jit.TopLevelTracedModule
        +_trace(model, dummy_input)
    }
    
    class TorchProtoGraph {
        +graph_def: GraphDef
        +stepstats: RunMetadata
        +parse(graph, trace, args)
    }
    
    class TorchModuleGraph {
        +name_to_node: Dict
        +input_to_node: Dict
        +output_to_node: Dict
        +_build_graph()
        +_extract_auxiliary_info()
    }
    
    class NodePyGroup {
        +name: str
        +unique_name: str
        +node_type: str
        +op_type: str
        +node_cpps: List
        +inputs: List
        +outputs: List
    }
    
    TorchGraph <|-- TorchProtoGraph
    TorchGraph <|-- TorchModuleGraph
```

Sources: [nni/common/graph_utils.py:41-95](), [nni/common/graph_utils.py:96-194](), [nni/common/graph_utils.py:197-257](), [nni/common/graph_utils.py:259-593]()

- **TorchGraph**: Base class that performs PyTorch JIT tracing on a model.
- **TorchProtoGraph**: Generates model graph in protobuf format for visualization (e.g., TensorBoard).
- **TorchModuleGraph**: Creates a module-level graph representation, grouping operations into logical modules.
- **NodePyGroup**: Represents a collection of operations as a single node in the graph.

### 2. Concrete Tracing

The concrete tracing system is a more advanced approach that executes the model with real values during tracing:

```mermaid
classDiagram
    class TracerBase {
        +create_proxy()
        +create_arg()
        +trace()
    }
    
    class ConcreteTracer {
        +scope: Scope
        +module_stack: OrderedDict
        +run_target(kind, target, args, kwargs)
        +create_proxy(kind, target, args, kwargs)
        +trace(root, autowrap_modules, ...)
    }
    
    class Proxy {
        +node: Node
        +tracer: TracerBase
    }
    
    class ConcreteProxy {
        +value: Any
        +tracer: ConcreteTracer
        +__bool__()
        +__len__()
        +__iter__()
    }
    
    class OperatorPatcher {
        +patch_inner(func)
        +patch_inner_helper(func)
    }
    
    TracerBase <|-- ConcreteTracer
    Proxy <|-- ConcreteProxy
    ConcreteTracer --> ConcreteProxy: creates
    ConcreteTracer --> OperatorPatcher: uses
```

Sources: [nni/common/concrete_trace_utils/concrete_tracer.py:138-682](), [nni/common/concrete_trace_utils/concrete_proxy.py:39-421](), [nni/common/concrete_trace_utils/operator_patcher.py:162-291]()

Concrete tracing offers several advantages over standard PyTorch tracing:

1. **Handling Control Flow**: Can correctly trace code with conditionals and loops because it executes with real values.
2. **Complex Language Constructs**: Handles Python constructs like list comprehensions and dictionary operations.
3. **Dynamic Operations**: Can trace operations whose behavior depends on the input values.

## Key Components of Concrete Tracing

### ConcreteTracer

The `ConcreteTracer` class extends PyTorch's `TracerBase` with execution capabilities:

- **Execution During Tracing**: Actually runs the model during tracing to capture real values.
- **Proxy Objects with Values**: Creates proxies that carry both symbolic nodes and real values.
- **Operator Patching**: Transforms problematic Python operators into traceable function calls.

```mermaid
flowchart TD
    subgraph "Concrete Tracing Process"
        Start["Start Tracing"] --> CreateArgs["Create Arguments\nwith Proxies"]
        CreateArgs --> RunModel["Run Model\nwith Proxied Inputs"]
        RunModel --> FunctionCall["Function Call\nEncountered"]
        FunctionCall --> PatchOperators["Patch Operators\nif Needed"]
        PatchOperators --> ExecuteFunc["Execute Function\nwith Real Values"]
        ExecuteFunc --> RecordOperation["Record Operation\nin Graph"]
        RecordOperation --> CheckMore["More Operations?"]
        CheckMore -- Yes --> FunctionCall
        CheckMore -- No --> FinishTracing["Finish Tracing"]
    end
```

Sources: [nni/common/concrete_trace_utils/concrete_tracer.py:259-299](), [nni/common/concrete_trace_utils/concrete_tracer.py:316-379](), [nni/common/concrete_trace_utils/concrete_tracer.py:640-682]()

### ConcreteProxy

The `ConcreteProxy` class is a key innovation in concrete tracing:

- Wraps PyTorch values while tracking operations for the graph
- Carries actual values during tracing (unlike symbolic tracing)
- Implements special handling for Python operations like:
  - Boolean evaluation (`__bool__`)
  - Length calculation (`__len__`)
  - Iteration (`__iter__`, `__next__`)
  - Indexing (`__getitem__`, `__setitem__`)

```python
# ConcreteProxy holds both the symbolic node and the actual value
def __init__(self, node: Node, value: Any, tracer: Optional[ConcreteTracer] = None):
    self.tracer = tracer
    self.value = value
    self.node = node
```

Sources: [nni/common/concrete_trace_utils/concrete_proxy.py:67-73]()

### Operator Patching

Many Python operators like `is`, `not`, `in` cannot be directly traced. `OperatorPatcher` solves this:

- Uses AST transformation to replace these operators with function calls
- Enables accurate tracing of code with conditionals like `if x is None`
- Maps Python operators to equivalent functions from the `operator` module

```mermaid
flowchart LR
    subgraph "Before Patching"
        Original["if x is None:
    y = 0
else:
    y = x"]
    end
    
    subgraph "After Patching"
        Patched["from operator import is_
if is_(x, None):
    y = 0
else:
    y = x"]
    end
    
    Original --> Transform["AST Transformation"] --> Patched
```

Sources: [nni/common/concrete_trace_utils/operator_patcher.py:31-159](), [nni/common/concrete_trace_utils/operator_patcher.py:162-264]()

## Real-World Applications

### Model Compression

In model compression, graph generation enables:

1. **Model Analysis**: Identify modules for pruning or quantization
2. **Dependency Tracking**: Understand relationships between layers
3. **Shape Inference**: Determine tensor shapes throughout the model
4. **Model Transformation**: Convert the model for faster inference after compression

Example from testing:
```python
# From test_auto_conv.py
model = TorchModel1()
dummy_input = torch.rand(3, 1, 28, 28)
config_list = [{'op_types': ['Conv2d'], 'sparsity': 0.5}]
pruner = L1NormPruner(model=model, config_list=config_list)
pruned_model, masks = pruner.compress()
pruner.unwrap_model()
# Use the generated graph to speed up the model
speedup_model = ModelSpeedup(model, dummy_input, masks).speedup_model()
```

Sources: [test/algo/compression/pruning/test_auto_conv.py:170-194]()

### Neural Architecture Search

In NAS, graph generation provides:

1. **Module Identification**: Find modules to include in the search space
2. **Architecture Mutation**: Modify the graph to create new architectures
3. **Architecture Evaluation**: Analyze performance of generated architectures

### Model Visualization and Analysis

Graph generation also enables model visualization and analysis:

1. **TensorBoard Integration**: Convert models to formats viewable in TensorBoard
2. **Module Hierarchy**: View the nested structure of complex models
3. **Shape Analysis**: Inspect tensor shapes at different points in the model

## Practical Usage

Here's how to use concrete tracing in a real-world scenario:

```python
# Example from concrete_trace_yolov5.py
import torch
from nni.common.concrete_trace_utils import concrete_trace

# Load a model
model = torch.hub.load('ultralytics/yolov5', 'yolov5s')
dummy_input = torch.rand(16, 3, 320, 320)

# Run once before trace (for model initialization)
out_a0 = model(dummy_input)

# Trace the model
traced_model = concrete_trace(model, {'ims': dummy_input})

# Traced model can be used like the original
out_a1 = traced_model(dummy_input)
```

Sources: [examples/concrete_tracer/concrete_trace_yolov5.py:10-34]()

## Additional Capabilities

### Handling Complex Models

Concrete tracing can handle complex models like:

- **YOLOv3/v5**: Object detection models with complex control flow
- **DistilBERT**: Transformer models for NLP tasks
- **MMDetection models**: Various object detection architectures

```python
# From test_concrete_trace_mmdetection.py
traced_model = concrete_trace(model, dummy_inputs,
                             use_operator_patch=True,
                             forward_function_name='forward',
                             autowrap_leaf_function={...},
                             autowrap_leaf_class={...},
                             leaf_module=(...),
                             fake_middle_class=(...))
```

Sources: [test/algo/compression/pruning/test_concrete_trace_mmdetection.py:233-257](), [examples/concrete_tracer/concrete_trace_distilbert.py:37-45]()

### Dead Code Elimination

Concrete tracing can perform dead code elimination to optimize the traced graph:

```python
# From test_concrete_trace_dce.py
# Trace without DCE
traced = concrete_trace(model, dummy_inputs, dce=False)
# Trace with DCE
traced_dce = concrete_trace(model, dummy_inputs, dce=True)
```

Sources: [test/algo/compression/pruning/test_concrete_trace_dce.py:61-67]()

## Conclusion

Graph generation in NNI provides powerful capabilities for model analysis, transformation, and optimization. The concrete tracing system offers a more robust alternative to standard PyTorch tracing, enabling the handling of complex models with dynamic control flow. These capabilities are fundamental to many of NNI's advanced features, including neural architecture search and model compression.

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [README.md](README.md)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/experiment/overview.rst](docs/source/experiment/overview.rst)
- [docs/source/feature_engineering/overview.rst](docs/source/feature_engineering/overview.rst)
- [docs/source/hpo/hpo_benchmark.rst](docs/source/hpo/hpo_benchmark.rst)
- [docs/source/release.rst](docs/source/release.rst)
- [docs/source/sharings/efficientnet.rst](docs/source/sharings/efficientnet.rst)
- [docs/source/sharings/hpo_comparison.rst](docs/source/sharings/hpo_comparison.rst)
- [docs/source/sharings/nni_colab_support.rst](docs/source/sharings/nni_colab_support.rst)
- [docs/source/sharings/op_evo_examples.rst](docs/source/sharings/op_evo_examples.rst)
- [docs/source/sharings/rocksdb_examples.rst](docs/source/sharings/rocksdb_examples.rst)
- [docs/source/sharings/squad_evolution_examples.rst](docs/source/sharings/squad_evolution_examples.rst)
- [pipelines/fast-test.yml](pipelines/fast-test.yml)
- [pipelines/full-test-compression.yml](pipelines/full-test-compression.yml)
- [pipelines/full-test-hpo.yml](pipelines/full-test-hpo.yml)
- [pipelines/full-test-nas.yml](pipelines/full-test-nas.yml)
- [pipelines/integration-test-aml.yml](pipelines/integration-test-aml.yml)
- [pipelines/integration-test-frameworkcontroller.yml](pipelines/integration-test-frameworkcontroller.yml)
- [pipelines/integration-test-hybrid.yml](pipelines/integration-test-hybrid.yml)
- [pipelines/integration-test-kubeflow.yml](pipelines/integration-test-kubeflow.yml)
- [pipelines/integration-test-local-linux.yml](pipelines/integration-test-local-linux.yml)
- [pipelines/integration-test-local-windows.yml](pipelines/integration-test-local-windows.yml)
- [pipelines/integration-test-openpai-linux.yml](pipelines/integration-test-openpai-linux.yml)
- [pipelines/integration-test-remote-l2l.yml](pipelines/integration-test-remote-l2l.yml)
- [pipelines/integration-test-remote-w2w.yml](pipelines/integration-test-remote-w2w.yml)
- [pipelines/release.yml](pipelines/release.yml)
- [pipelines/templates/stage-filter.yml](pipelines/templates/stage-filter.yml)
- [setup.py](setup.py)
- [test/vso_tools/ssl_patch.py](test/vso_tools/ssl_patch.py)

</details>



This guide provides essential information for developers who want to contribute to NNI (Neural Network Intelligence). It covers development setup, codebase structure, building and testing procedures, and contribution workflow.

## 1. Introduction and Prerequisites

This guide is meant for developers who want to contribute to the NNI codebase by fixing bugs, implementing new features, or enhancing existing functionality. If you're looking for usage documentation, please refer to [NNI Overview](#1).

### Prerequisites

- Python 3.7 or later
- Node.js and npm for TypeScript development
- Git for version control
- Basic understanding of machine learning, hyperparameter optimization, neural architecture search, or model compression (depending on which part you're working on)

## 2. System Architecture

NNI has a modular architecture consisting of several key components that work together to provide automated machine learning capabilities.

### 2.1 Overall System Architecture

```mermaid
graph TD
    User["Developer/User"] --> |uses| CLI["nnictl CLI"]
    User --> |views| WebUI["Web UI"]
    CLI --> |manages| NNIManager["NNI Manager"]
    WebUI --> |displays data from| NNIManager
    NNIManager --> |schedules| TS["Training Services"]
    TS --> |runs| Trials["Trial Jobs"]
    NNIManager <--> |communicates with| Tuner["Tuners/Assessors"]
    Tuner --> |suggests parameters| NNIManager
    Trials --> |report metrics| NNIManager
    
    subgraph "Core Components"
        NNIManager
        Tuner
        TS
    end
```

Sources: [README.md:1-144]()

This diagram shows the main components of NNI:
- **NNI Manager**: Central controller that orchestrates the entire experiment
- **Tuners/Assessors**: Generate hyperparameter suggestions and evaluate trial performance
- **Training Services**: Execute trials on various platforms (local, remote, cloud)
- **Web UI**: Visualization and control interface
- **nnictl CLI**: Command-line tool for managing experiments

### 2.2 Experiment Lifecycle

```mermaid
flowchart TD
    Start["Start Experiment"] --> Config["Parse Configuration"]
    Config --> Manager["Initialize NNI Manager"]
    Manager --> Services["Initialize Training Service"]
    Services --> Tuners["Initialize Tuner/Advisor"]
    Tuners --> Dispatcher["Start Message Dispatcher"]
    Dispatcher --> Loop["Run Experiment Loop"]
    
    Loop --> |"Generate Parameters"| Tuner["Call Tuner"]
    Tuner --> |"Return Parameters"| Loop
    Loop --> |"Submit Trial"| Service["Call Training Service"]
    Service --> |"Report Metrics"| Loop
    Loop --> |"Update Model"| Tuner
    
    Loop --> |"When Complete"| End["End Experiment"]
```

Sources: [README.md:1-144](), [docs/source/experiment/overview.rst:1-20]()

## 3. Development Environment Setup

Setting up your development environment correctly is essential for contributing to NNI.

### 3.1 Clone the Repository

```bash
git clone https://github.com/microsoft/nni.git
cd nni
```

### 3.2 Install Dependencies

```bash
# Install development dependencies
pip install -U -r dependencies/setup.txt
pip install -r dependencies/develop.txt
```

### 3.3 Install NNI in Development Mode

```bash
python setup.py develop
```

This command:
1. Builds TypeScript code (unless `--skip-ts` is specified)
2. Installs NNI in development mode, creating symlinks to source code
3. Creates a version file with a development version number

Sources: [setup.py:12-42](), [setup.py:239-263]()

## 4. Codebase Structure

Understanding the organization of the NNI codebase is crucial for effective development.

### 4.1 Python and TypeScript Components

NNI consists of both Python and TypeScript code:

```mermaid
graph TD
    subgraph "Python Code"
        nni["nni/"] --> algorithms["algorithms/"]
        algorithms --> hpo["hpo/: Hyperparameter Optimization"]
        algorithms --> nas["nas/: Neural Architecture Search"]
        algorithms --> compression["compression/: Model Compression"]
        
        nni --> runtime["runtime/: Core Experiment Runtime"]
        nni --> tools["tools/: CLI and Utilities"]
        tools --> nnictl["nnictl/: Command-line Interface"]
    end
    
    subgraph "TypeScript Code"
        ts["ts/"] --> nni_manager["nni_manager/: Experiment Manager"]
        ts --> webui["webui/: Web UI Frontend"]
        
        nni_manager --> core["core/: Core Management Logic"]
        nni_manager --> training_service["training_service/: Execution Platforms"]
        nni_manager --> rest_server["rest_server/: REST API"]
    end
```

Sources: [README.md:1-144](), [pipelines/fast-test.yml:97-115]()

### 4.2 Key Directories

| Directory | Description |
|-----------|-------------|
| `nni/algorithms/hpo/` | Hyperparameter tuning algorithms |
| `nni/algorithms/nas/` | Neural architecture search algorithms |
| `nni/algorithms/compression/` | Model compression algorithms |
| `nni/runtime/` | Core experiment runtime components |
| `nni/tools/nnictl/` | Command-line interface |
| `ts/nni_manager/` | Experiment manager (TypeScript) |
| `ts/nni_manager/training_service/` | Training service implementations |
| `ts/webui/` | Web UI frontend |
| `test/` | Test cases |

## 5. Build Process

NNI uses a custom build process that handles TypeScript compilation and Python packaging.

### 5.1 Building TypeScript Code

```bash
python setup.py build_ts
```

This command compiles TypeScript code in `ts/nni_manager/` and `ts/webui/`, placing the output in `nni_node/`.

Sources: [setup.py:212-225]()

### 5.2 Building the Python Package

```bash
python setup.py bdist_wheel
```

This builds a Python wheel package that can be installed with pip.

Sources: [setup.py:227-237]()

### 5.3 Cleaning Up

```bash
python setup.py clean [--all]
```

This removes generated files. With `--all`, it also removes the built wheel.

Sources: [setup.py:265-278]()

## 6. Testing

Thorough testing is essential for maintaining high code quality.

### 6.1 Unit Tests

#### Python Unit Tests

```bash
cd test
python -m pytest ut
```

For code coverage:
```bash
python -m pytest ut --cov-config=.coveragerc
```

Sources: [pipelines/fast-test.yml:143-150]()

#### TypeScript Unit Tests

```bash
cd ts/nni_manager
npm run test
npm run test_nnimanager
```

Sources: [pipelines/fast-test.yml:151-156]()

### 6.2 Integration Tests

```bash
cd test
python training_service/nnitest/run_tests.py --config training_service/config/pr_tests.yml
```

This runs basic integration tests that verify the end-to-end functionality.

Sources: [pipelines/fast-test.yml:171-174](), [pipelines/fast-test.yml:188-190]()

### 6.3 Continuous Integration

NNI uses Azure Pipelines for CI/CD with several pipeline configurations:

| Pipeline | Purpose | Configuration File |
|----------|---------|-------------------|
| Fast Test | Linting, unit tests | `pipelines/fast-test.yml` |
| Full HPO Test | Hyperparameter optimization | `pipelines/full-test-hpo.yml` |
| Full NAS Test | Neural architecture search | `pipelines/full-test-nas.yml` |
| Full Compression Test | Model compression | `pipelines/full-test-compression.yml` |
| Training Service Tests | Platform-specific tests | Various files in `pipelines/` |

Sources: [pipelines/fast-test.yml:1-261](), [pipelines/full-test-hpo.yml:1-58](), [pipelines/full-test-nas.yml:1-83](), [pipelines/full-test-compression.yml:1-63]()

## 7. Development Workflow

### 7.1 Creating a Feature or Bugfix

1. Create a branch for your feature or bugfix:
   ```bash
   git checkout -b feature/your-feature
   ```

2. Make your changes and write tests.

3. Run linting checks:
   ```bash
   # Python linting
   python -m pylint --rcfile pylintrc nni
   python -m flake8 nni
   python -m pyright nni
   
   # TypeScript linting
   cd ts/nni_manager
   npm run eslint
   ```

Sources: [pipelines/fast-test.yml:64-96](), [pipelines/fast-test.yml:105-109]()

### 7.2 Creating a Pull Request

1. Push your branch to your fork:
   ```bash
   git push origin feature/your-feature
   ```

2. Create a pull request on GitHub.

3. Fill out the pull request template with:
   - Description of the changes
   - Test options checked
   - Test cases and documentation
   - How to test the changes

Sources: [.github/pull_request_template.md:1-16]()

### 7.3 Code Review Process

All pull requests are reviewed by the NNI team. The review process checks:
- Code quality and style
- Test coverage
- Documentation
- Performance and compatibility

After approval and passing all tests, your PR will be merged.

Sources: [README.md:221-240]()

## 8. Release Process

NNI follows a structured release process to ensure quality.

### 8.1 Release Steps

1. Set the release version:
   ```bash
   export NNI_RELEASE=x.y.z
   ```

2. Build TypeScript code:
   ```bash
   NNI_RELEASE=x.y.z python setup.py build_ts
   ```

3. Build the wheel package:
   ```bash
   NNI_RELEASE=x.y.z python setup.py bdist_wheel
   ```

4. For official releases, the CI/CD pipeline:
   - Validates the version number
   - Builds wheels for multiple platforms
   - Uploads to PyPI
   - Builds and uploads Docker images

Sources: [pipelines/release.yml:1-142](), [setup.py:39-55]()

## 9. Troubleshooting

### 9.1 SSL Certificate Issues on Windows

```bash
python test/vso_tools/ssl_patch.py
```

This script patches SSL verification settings to fix certificate issues on Windows.

Sources: [test/vso_tools/ssl_patch.py:1-19](), [pipelines/integration-test-local-windows.yml:31-32]()

### 9.2 TypeScript Build Errors

If you encounter errors during TypeScript compilation:

1. Check Node.js and npm versions
2. Clean and rebuild:
   ```bash
   python setup.py clean
   python setup.py build_ts
   ```

3. Check for TypeScript errors in the console output

Sources: [setup.py:265-278]()

### 9.3 Test Failures

For debugging test failures:

1. Run the specific failing test with verbose output:
   ```bash
   cd test
   python -m pytest ut/path/to/test.py -v
   ```

2. Add print statements or use debugging tools
3. Check log files in `~/nni-experiments/` for experiment-related issues

## 10. Documentation

When making code changes, always update the relevant documentation:

1. In-code documentation (docstrings)
2. User guides in `docs/source/`
3. API references
4. Example code if applicable

The documentation is built with Sphinx:

```bash
cd docs
sphinx-build -W source build/html
```

Sources: [pipelines/fast-test.yml:33-44](), [docs/source/conf.py:1-426]()

## Conclusion

This guide covers the essential information needed to contribute to the NNI codebase. By following these practices, you'll be able to develop, test, and contribute new features or bug fixes to NNI effectively.

For detailed questions about specific components, please refer to the code or open an issue on GitHub.

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [examples/trials/benchmarking/automlbenchmark/nni/extensions/NNI/tuners.py](examples/trials/benchmarking/automlbenchmark/nni/extensions/NNI/tuners.py)
- [examples/trials/cifar10_pytorch/main.py](examples/trials/cifar10_pytorch/main.py)
- [examples/trials/mnist-tfv1/launch_hybrid.py](examples/trials/mnist-tfv1/launch_hybrid.py)
- [examples/trials/mnist-tfv2/config_hybrid.yml](examples/trials/mnist-tfv2/config_hybrid.yml)
- [examples/trials/mnist-tfv2/launch.py](examples/trials/mnist-tfv2/launch.py)
- [examples/trials/sklearn/classification/python_api_connect.ipynb](examples/trials/sklearn/classification/python_api_connect.ipynb)
- [examples/trials/sklearn/classification/python_api_start.ipynb](examples/trials/sklearn/classification/python_api_start.ipynb)
- [nni/experiment/__init__.py](nni/experiment/__init__.py)
- [nni/experiment/rest.py](nni/experiment/rest.py)
- [pipelines/fast-test.yml](pipelines/fast-test.yml)
- [pipelines/full-test-compression.yml](pipelines/full-test-compression.yml)
- [pipelines/full-test-hpo.yml](pipelines/full-test-hpo.yml)
- [pipelines/full-test-nas.yml](pipelines/full-test-nas.yml)
- [pipelines/integration-test-aml.yml](pipelines/integration-test-aml.yml)
- [pipelines/integration-test-frameworkcontroller.yml](pipelines/integration-test-frameworkcontroller.yml)
- [pipelines/integration-test-hybrid.yml](pipelines/integration-test-hybrid.yml)
- [pipelines/integration-test-kubeflow.yml](pipelines/integration-test-kubeflow.yml)
- [pipelines/integration-test-local-linux.yml](pipelines/integration-test-local-linux.yml)
- [pipelines/integration-test-local-windows.yml](pipelines/integration-test-local-windows.yml)
- [pipelines/integration-test-openpai-linux.yml](pipelines/integration-test-openpai-linux.yml)
- [pipelines/integration-test-remote-l2l.yml](pipelines/integration-test-remote-l2l.yml)
- [pipelines/integration-test-remote-w2w.yml](pipelines/integration-test-remote-w2w.yml)
- [pipelines/release.yml](pipelines/release.yml)
- [pipelines/templates/stage-filter.yml](pipelines/templates/stage-filter.yml)
- [test/vso_tools/ssl_patch.py](test/vso_tools/ssl_patch.py)
- [ts/nni_manager/training_service/common/trialConfigMetadataKey.ts](ts/nni_manager/training_service/common/trialConfigMetadataKey.ts)

</details>



This document details the Continuous Integration and Continuous Deployment (CI/CD) pipelines used in the NNI project. It covers how code changes are automatically tested, validated, and released using Azure DevOps pipelines.

## Pipeline Architecture Overview

NNI uses a comprehensive set of Azure DevOps pipelines to ensure code quality and automate the release process. These pipelines are triggered based on different events such as pull requests, scheduled runs, or manual triggers.

```mermaid
flowchart TD
    subgraph "Pipeline Types"
        FastTest["Fast Test Pipeline"]
        FullTests["Full Test Pipelines"]
        IntegrationTests["Integration Test Pipelines"]
        Release["Release Pipeline"]
    end

    subgraph "Triggers"
        PR["Pull Request"]
        Schedule["Daily Schedule"]
        Manual["Manual Trigger"]
    end

    subgraph "Stages"
        Lint["Lint & Static Analysis"]
        UnitTest["Unit Tests"]
        IntegrationStage["Integration Tests"]
        Build["Build Packages"]
        Publish["Publish Artifacts"]
    end

    PR --> FastTest
    Schedule --> FastTest
    Schedule --> FullTests
    Schedule --> IntegrationTests
    Manual --> Release

    FastTest --> Lint
    FastTest --> UnitTest
    
    FullTests --> UnitTest
    FullTests --> IntegrationStage
    
    IntegrationTests --> IntegrationStage
    
    Release --> Build
    Release --> Publish
```

Sources: [pipelines/fast-test.yml](), [pipelines/release.yml](), [pipelines/full-test-hpo.yml](), [pipelines/integration-test-local-linux.yml]()

## Pipeline File Structure

The pipeline configuration files are organized in the repository as follows:

```mermaid
flowchart LR
    subgraph "pipelines/"
        FastTest["fast-test.yml"]
        Release["release.yml"]
        
        subgraph "Full Test Pipelines"
            HPO["full-test-hpo.yml"]
            NAS["full-test-nas.yml"]
            Compression["full-test-compression.yml"]
        end
        
        subgraph "Integration Test Pipelines"
            Local["integration-test-local-*.yml"]
            Remote["integration-test-remote-*.yml"]
            Cloud["integration-test-aml.yml<br>integration-test-kubeflow.yml<br>integration-test-frameworkcontroller.yml<br>integration-test-openpai-linux.yml"]
            Hybrid["integration-test-hybrid.yml"]
        end
        
        subgraph "Templates"
            Templates["install-dependencies.yml<br>install-nni.yml<br>stage-filter.yml<br>etc..."]
        end
    end
    
    Templates --> FastTest
    Templates --> Release
    Templates --> HPO
    Templates --> NAS
    Templates --> Compression
    Templates --> Local
    Templates --> Remote
    Templates --> Cloud
    Templates --> Hybrid
```

Sources: File structure in the repository, particularly the `pipelines` directory.

## Fast Test Pipeline

The Fast Test pipeline (`fast-test.yml`) runs on every pull request and daily on the master branch. It performs quick checks to validate code quality and basic functionality.

### Structure and Stages

```mermaid
flowchart TD
    subgraph "fast-test.yml"
        LintStage["Stage: lint"]
        FilterStage["Stage: filter"]
        TestStage["Stage: test"]
    end
    
    subgraph "Jobs in lint stage"
        Copyright["Copyright check"]
        Docs["Documentation check"]
        Python["Python lint (pylint, flake8, pyright)"]
        TypeScript["TypeScript lint (ESLint)"]
    end
    
    subgraph "Jobs in test stage"
        UbuntuLatest["Ubuntu latest"]
        UbuntuLegacy["Ubuntu legacy (20.04)"]
        Windows["Windows"]
        MacOS["macOS"]
    end
    
    LintStage --> Copyright
    LintStage --> Docs
    LintStage --> Python
    LintStage --> TypeScript
    
    FilterStage --> TestStage
    
    TestStage --> UbuntuLatest
    TestStage --> UbuntuLegacy
    TestStage --> Windows
    TestStage --> MacOS
```

Sources: [pipelines/fast-test.yml:14-260]()

### Key Features

1. **Lint Checks**: Verifies code style and quality using pylint, flake8, pyright for Python, and ESLint for TypeScript.
2. **Documentation Checks**: Ensures documentation is valid and well-formatted.
3. **Cross-Platform Testing**: Tests on Ubuntu, Windows, and macOS to ensure compatibility.
4. **Unit Testing**: Runs Python and TypeScript unit tests.
5. **Simple Integration Tests**: Performs basic integration tests across platforms.
6. **PR Filtering**: Uses the `stage-filter.yml` template to conditionally run tests based on changed files.

Sources: [pipelines/fast-test.yml:15-116](), [pipelines/fast-test.yml:117-130](), [pipelines/fast-test.yml:131-260]()

## Full Test Pipelines

The full test pipelines run comprehensive tests for specific components of NNI. They are scheduled to run daily and can be manually triggered on pull requests.

### Types of Full Test Pipelines

1. **HPO (Hyperparameter Optimization)** - `full-test-hpo.yml`
2. **NAS (Neural Architecture Search)** - `full-test-nas.yml`
3. **Model Compression** - `full-test-compression.yml`

### Structure and Flow

```mermaid
flowchart TD
    subgraph "full-test-*.yml"
        Filter["Stage: filter"]
        Test["Stage: test"]
    end
    
    subgraph "filter stage"
        Check["Check changed files"]
        SkipDecision["Decide whether to skip tests"]
    end
    
    subgraph "test stage (example: NAS)"
        Linux["Job: linux (with GPU)"]
        Windows["Job: windows (with GPU)"]
        
        subgraph "Steps in linux job"
            CheckGPU["Check GPU status"]
            InstallDeps["Install dependencies"]
            InstallNNI["Install NNI"]
            DownloadTestData["Download test data"]
            PrepareNASBenchmark["Prepare NAS benchmark"]
            NASTest["Run NAS tests"]
        end
    end
    
    Filter --> Check
    Check --> SkipDecision
    
    SkipDecision -->|"condition: not skipped"| Test
    
    Test --> Linux
    Test --> Windows
    
    Linux --> CheckGPU
    CheckGPU --> InstallDeps
    InstallDeps --> InstallNNI
    InstallNNI --> DownloadTestData
    DownloadTestData --> PrepareNASBenchmark
    PrepareNASBenchmark --> NASTest
```

Sources: [pipelines/full-test-nas.yml](), [pipelines/full-test-hpo.yml](), [pipelines/full-test-compression.yml]()

### Key Features

1. **Component-Specific Tests**: Each pipeline focuses on testing a specific NNI component.
2. **GPU Testing**: Uses GPU-enabled agents for testing components that require GPU.
3. **File Change Filtering**: Only runs tests when relevant files are changed, using the `stage-filter.yml` template.
4. **Test Data Preparation**: Downloads or generates test data needed for comprehensive testing.

Sources: [pipelines/full-test-nas.yml:14-82](), [pipelines/full-test-hpo.yml:14-56](), [pipelines/full-test-compression.yml:14-63]()

## Integration Test Pipelines

Integration test pipelines verify that NNI works correctly with various training service platforms. These pipelines run daily on the master branch.

### Types of Integration Test Pipelines

1. **Local**: Tests on local training service
   - `integration-test-local-linux.yml`
   - `integration-test-local-windows.yml`

2. **Remote**: Tests on remote training service
   - `integration-test-remote-l2l.yml` (Linux to Linux)
   - `integration-test-remote-w2w.yml` (Windows to Windows)

3. **Cloud Services**: Tests on cloud platforms
   - `integration-test-aml.yml` (Azure Machine Learning)
   - `integration-test-kubeflow.yml`
   - `integration-test-frameworkcontroller.yml`
   - `integration-test-openpai-linux.yml`

4. **Hybrid**: Tests on hybrid training service
   - `integration-test-hybrid.yml`

### Structure and Components

```mermaid
flowchart TD
    subgraph "Integration Test Pipeline"
        Setup["Setup Environment"]
        Install["Install Dependencies & NNI"]
        DockerSetup["Setup Docker (if needed)"]
        GenerateConfig["Generate Test Configuration"]
        RunTests["Run Integration Tests"]
        SaveInfo["Save Crashed Info (if any)"]
    end
    
    Setup --> Install
    Install --> DockerSetup
    DockerSetup --> GenerateConfig
    GenerateConfig --> RunTests
    RunTests --> SaveInfo
```

Sources: [pipelines/integration-test-local-linux.yml](), [pipelines/integration-test-remote-l2l.yml](), [pipelines/integration-test-aml.yml](), [pipelines/integration-test-hybrid.yml]()

### Example: Hybrid Integration Test

The hybrid integration test verifies that NNI can run experiments across multiple platforms simultaneously.

```mermaid
flowchart TD
    subgraph "integration-test-hybrid.yml"
        InstallDeps["Install Dependencies"]
        InstallAML["Install AML Dependencies"]
        InstallNNI["Install NNI"]
        InstallTuner["Install Customized Tuner"]
        PrepareDocker["Prepare Docker Environment"]
        SetEnvVars["Set Environment Variables"]
        RunDocker["Start Docker Worker"]
        ConfigTests["Generate Test Config"]
        RunTests["Run Integration Tests"]
        SaveInfo["Save Crashed Info"]
    end
    
    InstallDeps --> InstallAML
    InstallAML --> InstallNNI
    InstallNNI --> InstallTuner
    InstallTuner --> PrepareDocker
    PrepareDocker --> SetEnvVars
    SetEnvVars --> RunDocker
    RunDocker --> ConfigTests
    ConfigTests --> RunTests
    RunTests --> SaveInfo
```

Sources: [pipelines/integration-test-hybrid.yml:9-77]()

## Release Pipeline

The release pipeline (`release.yml`) is responsible for building and publishing NNI packages and Docker images. It is triggered manually when preparing a new release.

### Structure and Flow

```mermaid
flowchart TD
    subgraph "release.yml"
        ValidateVersion["Job: validate_version_number"]
        Linux["Job: linux"]
        MacOS["Job: macos"]
        Windows["Job: windows"]
    end
    
    subgraph "Validation Steps"
        CheckVersion["Check version format"]
        MatchBranchTag["Match version with branch tag (for release)"]
        ValidatePrerelease["Validate prerelease version (for prerelease)"]
    end
    
    subgraph "Build & Publish Steps"
        ConfigVersion["Configure version"]
        BuildWheel["Build wheel package"]
        UploadWheel["Upload wheel to PyPI/TestPyPI"]
        BuildDocker["Build Docker image (Linux only)"]
        UploadDocker["Upload Docker image (Linux only)"]
    end
    
    ValidateVersion --> CheckVersion
    CheckVersion --> MatchBranchTag
    CheckVersion --> ValidatePrerelease
    
    ValidateVersion -->|"condition: succeeded()"| Linux
    ValidateVersion -->|"condition: succeeded()"| MacOS
    ValidateVersion -->|"condition: succeeded()"| Windows
    
    Linux --> ConfigVersion
    MacOS --> ConfigVersion
    Windows --> ConfigVersion
    
    ConfigVersion --> BuildWheel
    BuildWheel --> UploadWheel
    
    UploadWheel -->|"Linux only"| BuildDocker
    BuildDocker --> UploadDocker
```

Sources: [pipelines/release.yml:7-141]()

### Key Features

1. **Version Validation**: Ensures the version number follows semantic versioning and matches the branch tag for releases.
2. **Cross-Platform Builds**: Builds packages for Linux, macOS, and Windows.
3. **PyPI Publishing**: Uploads wheel packages to PyPI or TestPyPI based on build type.
4. **Docker Image Creation**: Builds and pushes Docker images to Docker Hub.
5. **Release Types**: Supports different release types (release, rc, prerelease) with appropriate handling.

Sources: [pipelines/release.yml:8-42](), [pipelines/release.yml:44-87](), [pipelines/release.yml:89-114](), [pipelines/release.yml:116-141]()

## PR Validation Flow

Pull requests go through a validation process to ensure code quality and prevent regressions. The process is controlled by the fast-test pipeline, which can be supplemented by full test pipelines when needed.

### PR Validation Process

```mermaid
flowchart LR
    PR["Pull Request"] --> FastTest["Fast Test Pipeline"]
    
    FastTest --> |"Required"| LintChecks["Lint & Static Analysis"]
    FastTest --> |"Required"| UnitTests["Unit Tests"]
    FastTest --> |"Required"| SimpleIntegration["Simple Integration Tests"]
    
    PR --> |"Optional based on PR body checkbox"| FullTestHPO["Full Test - HPO"]
    PR --> |"Optional based on PR body checkbox"| FullTestNAS["Full Test - NAS"]
    PR --> |"Optional based on PR body checkbox"| FullTestCompression["Full Test - Compression"]
    
    LintChecks --> |"Passed"| PRApproval["PR Ready for Review"]
    UnitTests --> |"Passed"| PRApproval
    SimpleIntegration --> |"Passed"| PRApproval
    
    FullTestHPO --> |"Passed (if triggered)"| PRApproval
    FullTestNAS --> |"Passed (if triggered)"| PRApproval
    FullTestCompression --> |"Passed (if triggered)"| PRApproval
```

Sources: [pipelines/fast-test.yml](), [.github/pull_request_template.md]()

### PR Template Options

The PR template includes a section for test options, allowing contributors to specify which full tests should be run:

```
#### Test Options ####
  - [ ] fast test
  - [ ] full test - HPO
  - [ ] full test - NAS
  - [ ] full test - compression
```

This selection determines which pipelines will be triggered for the PR.

Sources: [.github/pull_request_template.md:1-16]()

## Pipeline Filtering Mechanism

NNI pipelines use a filtering mechanism to determine whether a pipeline should run based on changed files or PR body content.

### File-Based Filtering

Each pipeline defines a list of file patterns that are relevant to its scope. The pipeline runs only if files matching these patterns have been modified.

For example, the NAS full test pipeline looks for changes in these patterns:
```
filter.modified.globs: 'examples/nas/**,nni/algorithms/nas/**,nni/nas/**,nni/retiarii/**,pipelines/full-test-nas.yml,test/ut/nas/**,test/algo/nas/**'
```

This mechanism is implemented using the `stage-filter.yml` template.

Sources: [pipelines/full-test-nas.yml:9-12](), [pipelines/full-test-hpo.yml:9-12](), [pipelines/full-test-compression.yml:9-19](), [pipelines/templates/stage-filter.yml]()

### PR Body Filtering

Pipelines can also look for specific options in the PR description:

```
filter.prbody.heading: '#### Test Options'
filter.prbody.optionIndex: 2  # Index of the option in the list (0-based)
```

This allows contributors to explicitly request certain tests to run.

Sources: [pipelines/full-test-nas.yml:11-12](), [.github/pull_request_template.md:3-7]()

## Testing Infrastructure

The pipelines use different agent pools based on their requirements:

1. **Standard Microsoft-hosted Agents**: For basic tests without special hardware requirements.
   - Example: `vmImage: ubuntu-latest`, `vmImage: windows-latest`, `vmImage: macOS-latest`

2. **Custom GPU-enabled Agents**: For tests that require GPU capabilities.
   - Example: `pool: nni-it-1es-11`, `pool: nni-it-1es-windows`

3. **Specialized Environment Agents**: For specific training services.
   - Example: `pool: NNI CI KUBE CLI`, `pool: NNI CI PAI LINUX CLI`

Sources: [pipelines/fast-test.yml:19-20](), [pipelines/full-test-nas.yml:27-28](), [pipelines/full-test-nas.yml:54-55](), [pipelines/integration-test-kubeflow.yml:15-16]()

## Continuous Deployment

### Package Deployment

For release builds, NNI packages are published to:

1. **PyPI**: Production Python packages are uploaded to the official Python Package Index.
2. **TestPyPI**: Pre-release packages are first published to the Test Python Package Index.
3. **Docker Hub**: Docker images are published to either `msranni/nni` (release) or `nnidev/nni-test` (pre-release).

The deployment is handled by the `release.yml` pipeline.

Sources: [pipelines/release.yml:61-69](), [pipelines/release.yml:71-87]()

### Docker Image Structure

The Docker image includes the NNI package and its dependencies, providing a ready-to-use environment for running NNI experiments.

```mermaid
flowchart TD
    subgraph "NNI Docker Image"
        BaseImage["Python Base Image"]
        NNIPackage["NNI Package"]
        Dependencies["Dependencies"]
        NNIFrameworks["ML Frameworks"]
    end
    
    BaseImage --> Dependencies
    Dependencies --> NNIPackage
    NNIPackage --> NNIFrameworks
```

Sources: [pipelines/release.yml:71-87](), [pipelines/integration-test-openpai-linux.yml:47-55]()

## Key Template Files

The pipelines use several reusable templates to standardize common tasks:

1. **install-dependencies.yml**: Installs Python and TypeScript dependencies.
2. **install-nni.yml**: Builds and installs the NNI package.
3. **stage-filter.yml**: Implements the filtering logic to determine if a pipeline should run.
4. **check-gpu-status.yml**: Verifies that GPU is available and properly configured.
5. **download-test-data.yml**: Downloads datasets needed for testing.
6. **save-crashed-info.yml**: Preserves diagnostic information in case of test failures.

These templates promote consistency across pipelines and reduce code duplication.

Sources: [pipelines/templates/stage-filter.yml](), References in various pipeline files.

## Conclusion

The CI/CD pipelines in the NNI project provide a comprehensive system for ensuring code quality, testing functionality across different environments, and automating the release process. They play a critical role in maintaining the reliability and stability of the NNI toolkit.

For information about how to contribute to NNI, see [Contributing to NNI](#6.2).

---

# Page: Contributing to NNI

# Contributing to NNI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [README.md](README.md)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/experiment/overview.rst](docs/source/experiment/overview.rst)
- [docs/source/feature_engineering/overview.rst](docs/source/feature_engineering/overview.rst)
- [docs/source/hpo/hpo_benchmark.rst](docs/source/hpo/hpo_benchmark.rst)
- [docs/source/release.rst](docs/source/release.rst)
- [docs/source/sharings/efficientnet.rst](docs/source/sharings/efficientnet.rst)
- [docs/source/sharings/hpo_comparison.rst](docs/source/sharings/hpo_comparison.rst)
- [docs/source/sharings/nni_colab_support.rst](docs/source/sharings/nni_colab_support.rst)
- [docs/source/sharings/op_evo_examples.rst](docs/source/sharings/op_evo_examples.rst)
- [docs/source/sharings/rocksdb_examples.rst](docs/source/sharings/rocksdb_examples.rst)
- [docs/source/sharings/squad_evolution_examples.rst](docs/source/sharings/squad_evolution_examples.rst)
- [pipelines/fast-test.yml](pipelines/fast-test.yml)
- [pipelines/full-test-compression.yml](pipelines/full-test-compression.yml)
- [pipelines/full-test-hpo.yml](pipelines/full-test-hpo.yml)
- [pipelines/full-test-nas.yml](pipelines/full-test-nas.yml)
- [pipelines/integration-test-aml.yml](pipelines/integration-test-aml.yml)
- [pipelines/integration-test-frameworkcontroller.yml](pipelines/integration-test-frameworkcontroller.yml)
- [pipelines/integration-test-hybrid.yml](pipelines/integration-test-hybrid.yml)
- [pipelines/integration-test-kubeflow.yml](pipelines/integration-test-kubeflow.yml)
- [pipelines/integration-test-local-linux.yml](pipelines/integration-test-local-linux.yml)
- [pipelines/integration-test-local-windows.yml](pipelines/integration-test-local-windows.yml)
- [pipelines/integration-test-openpai-linux.yml](pipelines/integration-test-openpai-linux.yml)
- [pipelines/integration-test-remote-l2l.yml](pipelines/integration-test-remote-l2l.yml)
- [pipelines/integration-test-remote-w2w.yml](pipelines/integration-test-remote-w2w.yml)
- [pipelines/release.yml](pipelines/release.yml)
- [pipelines/templates/stage-filter.yml](pipelines/templates/stage-filter.yml)
- [setup.py](setup.py)
- [test/vso_tools/ssl_patch.py](test/vso_tools/ssl_patch.py)

</details>



This document provides guidance for developers who want to contribute to the Neural Network Intelligence (NNI) project. NNI is an automated machine learning toolkit for hyperparameter optimization, neural architecture search, model compression, and feature engineering.

## System Architecture Overview

To effectively contribute to NNI, it's important to understand the system architecture. The following diagrams illustrate the key components and their relationships.

### Overall System Architecture

```mermaid
graph TD
    User["User"] --> |"uses"| CLI["nnictl CLI"]
    User --> |"uses"| WebUI["Web UI"]
    CLI --> |"manages"| NNIManager["NNI Manager"]
    WebUI --> |"displays data from"| NNIManager
    NNIManager --> |"schedules"| TS["Training Services"]
    TS --> |"runs"| Trials["Trial Jobs"]
    NNIManager <--> |"communicates with"| Tuner["Tuners/Assessors"]
    Tuner --> |"suggests parameters"| NNIManager
    Trials --> |"report metrics"| NNIManager
    
    subgraph "Core Components"
        NNIManager
        Tuner
        TS
    end
```

Sources: [README.md:1-282]()

### Development Pipeline

```mermaid
graph LR
    subgraph "Development"
        Code["Code Repository"]
        CI["CI/CD Pipelines"]
        Testing["Testing Framework"]
    end
    
    subgraph "Deployment"
        PyPI["PyPI Package"]
        Docker["Docker Images"]
        Conda["Conda Package"]
    end
    
    subgraph "Usage"
        LocalSetup["Local Setup"]
        CloudSetup["Cloud Setup"]
        ContainerSetup["Container Setup"]
    end
    
    Code --> CI
    CI --> Testing
    Testing --> PyPI
    Testing --> Docker
    Testing --> Conda
    
    PyPI --> LocalSetup
    PyPI --> CloudSetup
    Docker --> ContainerSetup
    Conda --> LocalSetup
```

Sources: [README.md:1-282](), [pipelines/release.yml:1-142]()

## Development Environment Setup

### Prerequisites

Before you start contributing, make sure you have:
- Python 3.7 or higher
- Git
- Node.js and npm (for UI and TypeScript components)

### Installation for Development

1. Fork and clone the NNI repository:
   ```
   git clone https://github.com/YOUR_USERNAME/nni.git
   cd nni
   ```

2. Install development dependencies:
   ```
   pip install -r dependencies/setup.txt
   pip install -r dependencies/develop.txt
   ```

3. Install NNI in development mode:
   ```
   python setup.py develop
   ```

4. For TypeScript development, compile the code:
   ```
   python setup.py build_ts
   ```

Sources: [setup.py:1-301]()

## Code Contribution Workflow

### Branching Strategy

Create a feature branch for your changes:
```
git checkout -b feature/your-feature-name
```

### Running Tests Locally

Before submitting your changes, run relevant tests:

1. Python unit tests:
   ```
   python -m pytest test/ut
   ```

2. TypeScript unit tests:
   ```
   npm --prefix ts/nni_manager run test
   npm --prefix ts/nni_manager run test_nnimanager
   ```

3. Simple integration test:
   ```
   cd test
   python training_service/nnitest/run_tests.py --config training_service/config/pr_tests.yml
   ```

Sources: [pipelines/fast-test.yml:136-175]()

### Code Style and Linting

NNI uses several tools to maintain code quality:

1. For Python:
   - Use `pylint` for code style checking
   - Use `flake8` to catch common errors
   - Use `pyright` for type checking

2. For TypeScript:
   - Use ESLint for code style checking
   - Run `npm --prefix ts/nni_manager run eslint`
   - For WebUI, run `npm --prefix ts/webui run sanity-check`

Sources: [pipelines/fast-test.yml:66-116]()

### Submitting Pull Requests

1. Commit your changes with clear messages
2. Push your branch to your fork
3. Create a pull request on GitHub
4. Fill in the PR template, selecting appropriate test options:
   - Fast test (basic checks)
   - Full test - HPO (hyperparameter optimization)
   - Full test - NAS (neural architecture search)
   - Full test - Compression (model compression)
5. Add test cases and documentation for your changes

Sources: [.github/pull_request_template.md:1-16]()

## Testing Infrastructure

NNI has a comprehensive testing system to ensure code quality. Understanding this system is important for contributors.

### Test Types

```mermaid
graph TD
    Tests["NNI Tests"] --> Unit["Unit Tests"]
    Tests --> Integration["Integration Tests"]
    Tests --> System["System Tests"]
    
    Unit --> PythonUT["Python Unit Tests<br>test/ut/"]
    Unit --> TypeScriptUT["TypeScript Unit Tests<br>ts/nni_manager/test/"]
    
    Integration --> HPO["HPO Tests<br>test/algo/hpo/"]
    Integration --> NAS["NAS Tests<br>test/algo/nas/"]
    Integration --> Compression["Compression Tests<br>test/algo/compression/"]
    
    System --> LocalTS["Local Training Service"]
    System --> RemoteTS["Remote Training Service"]
    System --> KubeflowTS["Kubeflow Training Service"]
    System --> PAITS["PAI Training Service"]
    System --> HybridTS["Hybrid Training Service"]
```

Sources: [pipelines/fast-test.yml:127-260](), [pipelines/full-test-compression.yml:1-63](), [pipelines/full-test-nas.yml:1-83](), [pipelines/full-test-hpo.yml:1-58](), [pipelines/integration-test-remote-l2l.yml:1-102](), [pipelines/integration-test-kubeflow.yml:1-70]()

### CI/CD Pipeline

NNI uses several pipelines for continuous integration and deployment:

1. Fast test (`fast-test.yml`): Runs linting and basic unit tests for quick feedback

2. Full tests:
   - `full-test-hpo.yml`: Tests hyperparameter optimization features
   - `full-test-nas.yml`: Tests neural architecture search features
   - `full-test-compression.yml`: Tests model compression features

3. Integration tests:
   - `integration-test-local-*.yml`: Tests on local machines
   - `integration-test-remote-*.yml`: Tests on remote machines
   - `integration-test-kubeflow.yml`: Tests on Kubernetes
   - `integration-test-openpai-*.yml`: Tests on OpenPAI platforms
   - `integration-test-hybrid.yml`: Tests hybrid training services
   - `integration-test-aml.yml`: Tests Azure Machine Learning service

4. Release pipeline (`release.yml`): Handles versioning, building, and publishing

Sources: [pipelines/fast-test.yml:1-260](), [pipelines/release.yml:1-142]()

## Documentation

Documentation updates should accompany code changes. NNI documentation is built with Sphinx.

### Documentation Guidelines

1. Documentation is written in reStructuredText (RST) format
2. Document files are located in `docs/source`
3. Build documentation locally to check formatting:
   ```
   cd docs
   sphinx-build -W --keep-going -T -q source build/html
   ```
4. For Chinese translation:
   ```
   cd docs
   python tools/translation_patch.py
   sphinx-build -W --keep-going -T -q -D language=zh source build/html_zh
   ```

Sources: [docs/source/conf.py:1-426](), [pipelines/fast-test.yml:25-65]()

## Release Process

NNI follows a structured release process:

1. Version numbers must follow semantic versioning (`x.y.z`)
2. For official releases, set environment variable `NNI_RELEASE` to the version number
3. For pre-releases, use format like `x.y.zaN` (alpha), `x.y.zbN` (beta), or `x.y.zrcN` (release candidate)
4. Build packages with:
   ```
   NNI_RELEASE=x.y.z python setup.py build_ts
   NNI_RELEASE=x.y.z python setup.py bdist_wheel
   ```

Sources: [pipelines/release.yml:1-142](), [setup.py:35-51]()

## Community Engagement

NNI has an active community where you can get support and feedback:

1. GitHub Issues: Report bugs and request features
2. GitHub Discussions: General questions and ideas
3. Stack Overflow: Specific use case questions (tag with `nni`)
4. Gitter/WeChat: Real-time communication channels

Sources: [README.md:221-234]()

## Contributing to Specific Components

### Hyperparameter Optimization (HPO)

Contribute to tuners, assessors, and benchmarks in `nni/algorithms/hpo` directory.

Sources: [pipelines/full-test-hpo.yml:1-58](), [docs/source/hpo/hpo_benchmark.rst:1-178]()

### Neural Architecture Search (NAS)

Contribute to search strategies, model evaluators, and benchmarks in `nni/algorithms/nas` and `nni/nas` directories.

Sources: [pipelines/full-test-nas.yml:1-83]()

### Model Compression

Contribute to pruning, quantization, and compression algorithms in `nni/algorithms/compression` and `nni/compression` directories.

Sources: [pipelines/full-test-compression.yml:1-63]()

### Training Services

Contribute to local, remote, and cloud training services in `nni/runtime/platform` directory.

Sources: [pipelines/integration-test-remote-l2l.yml:1-102](), [pipelines/integration-test-kubeflow.yml:1-70](), [pipelines/integration-test-frameworkcontroller.yml:1-70](), [pipelines/integration-test-hybrid.yml:1-77](), [pipelines/integration-test-aml.yml:1-54]()

## Conclusion

Contributing to NNI requires understanding the project architecture and following the established development practices. This guide provides the essential information needed to make successful contributions. For more detailed information about specific components, refer to the corresponding documentation pages.

---

# Page: Dependencies Management

# Dependencies Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dependencies/recommended.txt](dependencies/recommended.txt)
- [dependencies/recommended_gpu.txt](dependencies/recommended_gpu.txt)
- [dependencies/recommended_gpu_legacy.txt](dependencies/recommended_gpu_legacy.txt)
- [dependencies/recommended_legacy.txt](dependencies/recommended_legacy.txt)
- [dependencies/required.txt](dependencies/required.txt)
- [docs/img/experiment_process.jpg](docs/img/experiment_process.jpg)
- [docs/source/compression/setting.rst](docs/source/compression/setting.rst)
- [examples/trials/sklearn/requirements.txt](examples/trials/sklearn/requirements.txt)
- [nni/compression/utils/deepspeed_config.py](nni/compression/utils/deepspeed_config.py)
- [nni/compression/utils/evaluator.py](nni/compression/utils/evaluator.py)
- [pipelines/templates/install-dependencies.yml](pipelines/templates/install-dependencies.yml)

</details>



## Purpose and Scope

This document describes the dependency management system for the Neural Network Intelligence (NNI) toolkit. It covers how dependencies are organized, how different execution environments (CPU/GPU) are supported, and how dependencies are handled during installation and CI/CD processes. For information about contributing to the codebase, see [Contributing to NNI](#6.2).

## Overview

NNI uses a structured approach to manage its Python dependencies, separating them into required and recommended packages. This design allows users to install only what they need for their specific use case, reducing installation overhead and potential conflicts.

```mermaid
flowchart TD
    subgraph "Dependency Organization"
        Required["Required Dependencies"]
        Recommended["Recommended Dependencies"]
        GPU["GPU-specific Dependencies"]
        Legacy["Legacy Dependencies"]
    end

    User["User"] -->|"pip install nni"| Required
    User -->|"pip install nni[recommended]"| Recommended
    User -->|"pip install nni[gpu]"| GPU
    User -->|"pip install nni[legacy]"| Legacy

    Required -->|"Core functionality"| NNICore["NNI Core"]
    Recommended -->|"Extended features"| NNIFeatures["NNI Features"]
    GPU -->|"GPU acceleration"| NNIFeatures
    Legacy -->|"Backwards compatibility"| NNIFeatures
```

Sources: [dependencies/required.txt](), [dependencies/recommended.txt](), [dependencies/recommended_gpu.txt](), [dependencies/recommended_legacy.txt]()

## Dependency Categories

NNI organizes its dependencies into several categories, each serving a specific purpose:

### Required Dependencies

Required dependencies are essential for the core functionality of NNI. These packages are always installed with NNI and are needed for basic operations.

Key required dependencies include:

| Package | Purpose |
|---------|---------|
| numpy | Numerical operations |
| json_tricks | Enhanced JSON handling |
| scikit-learn | Machine learning algorithms |
| schema | Config validation |
| PythonWebHDFS | Distributed storage |
| websockets | Communication protocols |
| typeguard | Type checking |

Sources: [dependencies/required.txt]()

### Recommended Dependencies

Recommended dependencies are needed for specific features but not for the core functionality. These are organized into separate dependency files.

#### Standard Recommended Dependencies

These are needed for commonly used features but aren't essential for basic operation:

| Package | Purpose |
|---------|---------|
| tensorflow | Deep learning framework |
| torch | PyTorch deep learning framework |
| torchvision | Computer vision in PyTorch |
| pytorch-lightning | High-level PyTorch training |
| onnx/onnxruntime | Model interoperability |
| lightgbm | Gradient boosting |
| graphviz | Visualization |

Sources: [dependencies/recommended.txt]()

#### GPU-Specific Dependencies

These dependencies are optimized for GPU acceleration:

| Package | Purpose |
|---------|---------|
| torch (CUDA version) | GPU-accelerated PyTorch |
| torchvision (CUDA version) | GPU-accelerated vision libraries |
| onnxruntime-gpu | GPU acceleration for ONNX models |
| mmcv/mmdet | Vision models with CUDA support |

Sources: [dependencies/recommended_gpu.txt]()

#### Legacy Dependencies

These dependencies support older versions of frameworks for backward compatibility:

| Package | Purpose |
|---------|---------|
| torch == 1.9.1+cpu | Older PyTorch version |
| pytorch-lightning == 1.5 | Compatible PL version |
| tensorflow == 2.3 | Older TensorFlow |
| protobuf <= 3.20.1 | Version constraint for compatibility |

Sources: [dependencies/recommended_legacy.txt]()

## Dependency Management Architecture

The dependency management system is designed to handle different environments and use cases through a structured file organization and installation process.

```mermaid
flowchart TD
    subgraph "Dependency Files"
        required["required.txt"]
        recommended["recommended.txt"]
        recommended_gpu["recommended_gpu.txt"]
        recommended_legacy["recommended_legacy.txt"]
        recommended_gpu_legacy["recommended_gpu_legacy.txt"]
    end

    subgraph "Installation Process"
        pip["pip install"]
        setuptools["setuptools"]
        CI["CI/CD Pipeline"]
    end

    subgraph "Runtime Detection"
        ImportCheck["Optional Import Checks"]
        FeatureEnable["Feature Enablement"]
    end

    required --> pip
    recommended --> pip
    recommended_gpu --> pip
    recommended_legacy --> pip
    recommended_gpu_legacy --> pip

    pip --> NNI["NNI Package"]
    setuptools --> NNI
    CI --> |"Install appropriate dependencies"| NNI

    NNI --> ImportCheck
    ImportCheck --> FeatureEnable
```

Sources: [pipelines/templates/install-dependencies.yml]()

## Conditional Imports and Feature Detection

NNI uses conditional imports to handle optional dependencies, enabling features only when the required packages are available. This approach allows the core functionality to work without all dependencies while still supporting advanced features when the dependencies are present.

```mermaid
flowchart LR
    subgraph "Feature Modules"
        Compression["Compression Module"]
        NAS["Neural Architecture Search"]
        HPO["Hyperparameter Optimization"]
    end

    subgraph "Dependency Detection"
        TorchCheck["Check PyTorch"]
        TFCheck["Check TensorFlow"]
        LightningCheck["Check PyTorch Lightning"]
        DeepSpeedCheck["Check DeepSpeed"]
        TransformersCheck["Check Transformers"]
    end

    TorchCheck -->|"Available"| Compression
    TorchCheck -->|"Available"| NAS
    TFCheck -->|"Available"| HPO
    LightningCheck -->|"Available"| LightningEvaluator["Lightning Evaluator"]
    DeepSpeedCheck -->|"Available"| DeepSpeedSupport["DeepSpeed Support"]
    TransformersCheck -->|"Available"| TransformersEvaluator["Transformers Evaluator"]
```

Sources: [nni/compression/utils/evaluator.py:18-47]()

Example of conditional import pattern:

```python
try:
    import pytorch_lightning as pl
except ImportError:
    LIGHTNING_INSTALLED = False
else:
    LIGHTNING_INSTALLED = True

# Feature is only enabled if dependency is available
if LIGHTNING_INSTALLED:
    # Lightning-dependent code
```

This pattern is used throughout the codebase to handle optional dependencies gracefully.

## CI/CD Pipeline Integration

The dependency management system is integrated with the CI/CD pipeline to ensure consistent testing and deployment across different environments.

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        ConfigVersion["Config Version"]
        DownloadCache["Download Dependency Cache"]
        ActivateDependencies["Activate Appropriate Dependencies"]
        InstallDependencies["Install Dependencies"]
    end

    subgraph "Platform Detection"
        PlatformCheck["Check Platform"]
        IsLegacy["Check if Legacy"]
        IsGPU["Check if GPU"]
    end

    subgraph "Dependency Files"
        required["required.txt"]
        develop["develop.txt"]
        required_extra["required_extra.txt"]
        recommended["recommended.txt"]
    end

    PlatformCheck --> DownloadCache
    IsLegacy -->|"Yes"| ActivateLegacy["Activate Legacy Dependencies"]
    IsGPU -->|"Yes"| ActivateGPU["Activate GPU Dependencies"]
    
    ActivateLegacy --> ActivateDependencies
    ActivateGPU --> ActivateDependencies
    DownloadCache --> ActivateDependencies
    
    ActivateDependencies --> InstallDependencies
    
    required --> InstallDependencies
    develop --> InstallDependencies
    required_extra --> InstallDependencies
    recommended --> InstallDependencies
```

Sources: [pipelines/templates/install-dependencies.yml:22-98]()

The pipeline template handles:

1. Configuring the correct Python version
2. Downloading cached dependencies when available
3. Determining which dependency files to use based on the platform and build type
4. Installing dependencies in the correct order

## Usage in the Codebase

Dependencies are handled throughout the codebase to ensure features work correctly when the required packages are available. The following sections describe how dependencies are used in different parts of NNI.

### Evaluators and Framework Integration

NNI supports multiple deep learning frameworks and provides specialized evaluators for each:

```mermaid
flowchart TD
    subgraph "Evaluator Base Classes"
        Evaluator["Evaluator (Abstract Base)"]
    end

    subgraph "Framework-Specific Evaluators"
        TorchEvaluator["TorchEvaluator"]
        LightningEvaluator["LightningEvaluator"]
        TransformersEvaluator["TransformersEvaluator"]
    end

    subgraph "Dependency Checks"
        LIGHTNING_INSTALLED["LIGHTNING_INSTALLED Flag"]
        DEEPSPEED_INSTALLED["DEEPSPEED_INSTALLED Flag"]
        TRANSFORMERS_INSTALLED["TRANSFORMERS_INSTALLED Flag"]
    end

    Evaluator --> TorchEvaluator
    Evaluator --> LightningEvaluator
    Evaluator --> TransformersEvaluator

    LIGHTNING_INSTALLED -->|"Controls availability"| LightningEvaluator
    DEEPSPEED_INSTALLED -->|"Controls availability"| DeepSpeedConfig["DeepSpeed Integration"]
    TRANSFORMERS_INSTALLED -->|"Controls availability"| TransformersEvaluator
```

Sources: [nni/compression/utils/evaluator.py:154-940](), [nni/compression/utils/deepspeed_config.py]()

The evaluator system uses dependency flags to determine which features are available:

```python
# Example of conditional class implementation
if LIGHTNING_INSTALLED:
    # Real implementation for Lightning users
    class LightningEvaluator(Evaluator):
        # ...implementation...
else:
    # Placeholder that raises an error when used
    class LightningEvaluator:
        def __init__(self, *args, **kwargs):
            raise ImportError("pytorch_lightning is not installed")
```

## Managing Dependencies for Custom Extensions

When extending NNI with custom components, you may need to handle additional dependencies. The following approach is recommended:

1. Use the conditional import pattern for optional dependencies
2. Clearly document the required dependencies for your extension
3. For extensions that become part of NNI, add the dependencies to the appropriate dependency files

Example for a custom extension:

```python
# Check for optional dependency
try:
    import custom_library
    CUSTOM_LIBRARY_AVAILABLE = True
except ImportError:
    CUSTOM_LIBRARY_AVAILABLE = False

# Use the flag to enable/disable features
if CUSTOM_LIBRARY_AVAILABLE:
    # Implementation using the custom library
else:
    # Fallback implementation or warning
```

## Conclusion

NNI's dependency management system provides a flexible approach to handle different environments and use cases. By separating dependencies into required and recommended categories and using conditional imports, NNI can maintain a core set of functionality while enabling advanced features when the required dependencies are available.

This design allows NNI to work in various environments from minimal installations to fully-featured setups with GPU acceleration while minimizing installation overhead and potential conflicts.

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/img/experiment_process.jpg](docs/img/experiment_process.jpg)
- [examples/trials/sklearn/requirements.txt](examples/trials/sklearn/requirements.txt)
- [ts/nni_manager/common/shellUtils.ts](ts/nni_manager/common/shellUtils.ts)
- [ts/nni_manager/config/aml/amlUtil.py](ts/nni_manager/config/aml/amlUtil.py)
- [ts/nni_manager/test/common/shell_utils.test.ts](ts/nni_manager/test/common/shell_utils.test.ts)
- [ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts](ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts)
- [ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts](ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts)
- [ts/nni_manager/training_service/kubernetes/kubernetesJobRestServer.ts](ts/nni_manager/training_service/kubernetes/kubernetesJobRestServer.ts)
- [ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts](ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts)
- [ts/nni_manager/training_service/local/gpuScheduler.ts](ts/nni_manager/training_service/local/gpuScheduler.ts)
- [ts/nni_manager/training_service/local/localTrainingService.ts](ts/nni_manager/training_service/local/localTrainingService.ts)
- [ts/nni_manager/training_service/remote_machine/gpuScheduler.ts](ts/nni_manager/training_service/remote_machine/gpuScheduler.ts)
- [ts/nni_manager/training_service/reusable/aml/amlClient.ts](ts/nni_manager/training_service/reusable/aml/amlClient.ts)
- [ts/nni_manager/training_service/reusable/environments/amlEnvironmentService.ts](ts/nni_manager/training_service/reusable/environments/amlEnvironmentService.ts)
- [ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts](ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts)
- [ts/nni_manager/training_service/reusable/environments/localEnvironmentService.ts](ts/nni_manager/training_service/reusable/environments/localEnvironmentService.ts)
- [ts/nni_manager/training_service/reusable/environments/remoteEnvironmentService.ts](ts/nni_manager/training_service/reusable/environments/remoteEnvironmentService.ts)
- [ts/nni_manager/training_service/reusable/routerTrainingService.ts](ts/nni_manager/training_service/reusable/routerTrainingService.ts)
- [ts/nni_manager/training_service/reusable/trialDispatcher.ts](ts/nni_manager/training_service/reusable/trialDispatcher.ts)

</details>



This page describes the deployment options available in NNI (Neural Network Intelligence) for running experiments. NNI supports a range of environments from local machines to remote servers, cloud services, and container orchestration platforms. Understanding these deployment options will help you choose the most appropriate environment for your needs.

For detailed configuration of specific deployment options, see [Docker Deployment](#7.1) and [Kubernetes Integration](#7.2).

## Deployment Architecture Overview

NNI uses a flexible architecture to support multiple deployment environments. The system employs a modular approach where different training services can be used for various deployment targets.

### System Architecture

```mermaid
graph TD
    NNIManager["NNI Manager"] --> RouterTrainingService["RouterTrainingService"]
    RouterTrainingService --> TrialDispatcher["TrialDispatcher"]
    RouterTrainingService --> StandardTrainingServices["Standard Training Services"]
    TrialDispatcher --> EnvironmentServices["Environment Services"]
    
    StandardTrainingServices --> KubeflowTrainingService["KubeflowTrainingService"]
    StandardTrainingServices --> FrameworkControllerTrainingService["FrameworkControllerTrainingService"]
    
    EnvironmentServices --> LocalEnvironmentService["LocalEnvironmentService"]
    EnvironmentServices --> RemoteEnvironmentService["RemoteEnvironmentService"] 
    EnvironmentServices --> AMLEnvironmentService["AMLEnvironmentService"]
    EnvironmentServices --> KubeflowEnvironmentService["KubeflowEnvironmentService"]
    EnvironmentServices --> FrameworkControllerEnvironmentService["FrameworkControllerEnvironmentService"]
    
    LocalEnvironmentService --> LocalMachine["Local Machine"]
    RemoteEnvironmentService --> RemoteServers["Remote SSH Servers"]
    AMLEnvironmentService --> AzureML["Azure Machine Learning"]
    KubeflowEnvironmentService --> KubernetesCluster1["Kubernetes with Kubeflow"]
    FrameworkControllerEnvironmentService --> KubernetesCluster2["Kubernetes with FrameworkController"]
```

Sources:
- ts/nni_manager/training_service/reusable/routerTrainingService.ts
- ts/nni_manager/training_service/reusable/trialDispatcher.ts
- ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts

## Local Deployment

Local deployment runs experiments on your local machine. This is the simplest option to get started with NNI.

### Use Cases
- Quick experimentation and testing
- Small-scale experiments with limited resources
- Development and debugging of trials

### Configuration

```json
{
  "trainingService": {
    "platform": "local",
    "maxTrialNumberPerGpu": 1,
    "useActiveGpu": false,
    "gpuIndices": [0, 1]
  }
}
```

Key configuration options:
- `maxTrialNumberPerGpu`: Maximum number of trials per GPU
- `useActiveGpu`: Whether to use GPUs that already have processes running
- `gpuIndices`: Optional list of GPU indices to use

### Implementation

Local deployment uses these key components:
1. `LocalTrainingService`: Manages trial jobs on the local machine
2. `LocalEnvironmentService`: Handles environment setup 
3. `GPUScheduler`: Allocates GPU resources when needed

The local training service creates subprocesses to run trials and manages GPU allocation through the scheduler.

Sources:
- ts/nni_manager/training_service/local/localTrainingService.ts
- ts/nni_manager/training_service/reusable/environments/localEnvironmentService.ts
- ts/nni_manager/training_service/local/gpuScheduler.ts

## Remote Machine Deployment

Remote machine deployment runs experiments on remote servers accessible via SSH, allowing you to utilize more computational resources.

### Use Cases
- Experiments requiring more compute resources than available locally
- Distributed training across multiple machines
- Utilizing existing server infrastructure

### Configuration

```json
{
  "trainingService": {
    "platform": "remote",
    "machineList": [
      {
        "ip": "192.168.1.1",
        "port": 22,
        "username": "username",
        "passwd": "password",
        "useActiveGpu": false,
        "maxTrialNumberPerGpu": 1,
        "gpuIndices": [0, 1]
      },
      {
        "ip": "192.168.1.2",
        "port": 22,
        "username": "username",
        "sshKeyPath": "/path/to/sshkey"
      }
    ]
  }
}
```

Key configuration options:
- `machineList`: List of remote machines to use
- `useActiveGpu`: Whether to use GPUs with active processes
- `maxTrialNumberPerGpu`: Maximum number of trials per GPU
- `gpuIndices`: Optional list of GPU indices to use on each machine

### Implementation

Remote deployment uses:
1. `RemoteEnvironmentService`: Manages environments on remote machines
2. `ShellExecutor`: Executes commands via SSH
3. `ExecutorManager`: Manages SSH connections

The service establishes SSH connections to remote machines, transfers necessary files, and manages job execution through SSH commands.

Sources:
- ts/nni_manager/training_service/reusable/environments/remoteEnvironmentService.ts
- ts/nni_manager/training_service/remote_machine/gpuScheduler.ts

## Azure Machine Learning Deployment

Azure Machine Learning (AML) deployment allows you to run experiments on Azure ML compute clusters.

### Use Cases
- Cloud-based experiments requiring scalable resources
- Integration with Azure ecosystem
- Managed compute resources without infrastructure overhead

### Configuration

```json
{
  "trainingService": {
    "platform": "aml",
    "subscriptionId": "your-subscription-id",
    "resourceGroup": "your-resource-group",
    "workspaceName": "your-workspace-name",
    "computeTarget": "your-compute-target",
    "dockerImage": "your-docker-image",
    "maxTrialNumberPerGpu": 1
  }
}
```

Key configuration options:
- `subscriptionId`: Azure subscription ID
- `resourceGroup`: Azure resource group name
- `workspaceName`: AML workspace name
- `computeTarget`: AML compute target name
- `dockerImage`: Docker image for running trials

### Implementation

AML deployment uses:
1. `AMLEnvironmentService`: Manages environments on AML compute
2. `AMLClient`: Communicates with AML service via Python subprocess
3. `amlUtil.py`: Python script that interacts with the AML SDK

The AML environment service creates and manages jobs on Azure ML compute clusters using the AML Python SDK.

Sources:
- ts/nni_manager/training_service/reusable/environments/amlEnvironmentService.ts
- ts/nni_manager/training_service/reusable/aml/amlClient.ts
- ts/nni_manager/config/aml/amlUtil.py

## Kubernetes-based Deployments

NNI supports Kubernetes-based deployments through Kubeflow and FrameworkController options.

### Trial Dispatcher Architecture

```mermaid
graph TD
    TD["TrialDispatcher"] --> ES["EnvironmentServices"]
    TD --> CC["CommandChannels"]
    TD --> SS["StorageServices"]
    
    ES --> LEI["LocalEnvironmentInformation"]
    ES --> REI["RemoteEnvironmentInformation"]
    ES --> AMLEI["AMLEnvironmentInformation"]
    ES --> KEI["KubernetesEnvironmentInformation"]
    
    CC --> HTTP["HttpCommandChannel"]
    CC --> SSH["SshCommandChannel"]
    CC --> AML["AMLCommandChannel"]
    
    SS --> MountedSS["MountedStorageService"]
    SS --> NFSSharedSS["NFSSharedStorageService"]
    SS --> AzureBlobSS["AzureBlobSharedStorageService"]
    
    TD --> TJ["TrialDetail (job)"]
```

Sources:
- ts/nni_manager/training_service/reusable/trialDispatcher.ts
- ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts

### Kubeflow

Kubeflow is a machine learning toolkit for Kubernetes. NNI supports running trials with TensorFlow and PyTorch operators.

#### Configuration

```json
{
  "trainingService": {
    "platform": "kubeflow",
    "operator": "tf-operator",
    "apiVersion": "v1alpha2",
    "storage": "nfs",
    "nfs": {
      "server": "nfs-server-address",
      "path": "/path/to/nfs"
    },
    "namespace": "nni"
  }
}
```

Key configuration options:
- `operator`: Kubeflow operator type (`tf-operator` or `pytorch-operator`)
- `apiVersion`: API version of the operator
- `storage`: Storage type (`nfs` or `azureStorage`)
- `namespace`: Kubernetes namespace for jobs

#### Implementation

Kubeflow deployment uses:
1. `KubeflowTrainingService`: Manages Kubeflow jobs
2. `KubeflowJobInfoCollector`: Collects information about running jobs
3. `KubeflowOperatorClientFactory`: Creates clients for Kubeflow operators

The service creates Kubernetes custom resources for TensorFlow or PyTorch jobs using the Kubernetes API.

Sources:
- ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts
- ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts

### FrameworkController

FrameworkController is a general-purpose Kubernetes controller for orchestrating applications. It offers more flexibility than Kubeflow for custom frameworks.

#### Configuration

```json
{
  "trainingService": {
    "platform": "frameworkcontroller",
    "serviceAccountName": "frameworkcontroller-account",
    "storage": "nfs",
    "nfs": {
      "server": "nfs-server-address",
      "path": "/path/to/nfs"
    },
    "namespace": "nni"
  }
}
```

Key configuration options:
- `serviceAccountName`: Kubernetes service account name
- `storage`: Storage type (`nfs`, `azureStorage`, or `pvc`)
- `namespace`: Kubernetes namespace for jobs

#### Implementation

FrameworkController deployment uses:
1. `FrameworkControllerTrainingService`: Manages FrameworkController jobs
2. `FrameworkControllerJobInfoCollector`: Collects job information
3. `FrameworkControllerClientFactory`: Creates clients for FrameworkController

This service creates Kubernetes custom resources for FrameworkController with more customized pod specifications.

Sources:
- ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts
- ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts

## Reusable Training Service Workflow

The reusable training service infrastructure provides a common foundation for different deployment options.

```mermaid
sequenceDiagram
    participant TD as "TrialDispatcher"
    participant ES as "EnvironmentService"
    participant SS as "StorageService"
    participant CC as "CommandChannel"
    participant ENV as "EnvironmentInformation"
    
    TD->>ES: createEnvironmentInformation(envId, envName)
    ES-->>TD: environment
    
    TD->>SS: getStorageService(environmentService)
    SS-->>TD: storageService
    
    TD->>TD: setEnvironmentSetting(environment)
    
    TD->>ES: startEnvironment(environment)
    ES->>ENV: Prepare environment
    ES->>ENV: Launch runner
    ENV-->>ES: Environment started
    ES-->>TD: Environment ready
    
    TD->>CC: open(environment)
    CC-->>TD: Channel opened
    
    TD->>TD: allocateEnvironment(trial, environment)
    TD->>SS: Write parameter file
    
    TD->>CC: sendCommand(NEW_TRIAL_JOB, trial.settings)
    CC-->>TD: Command sent
```

Sources:
- ts/nni_manager/training_service/reusable/trialDispatcher.ts:673-756
- ts/nni_manager/training_service/reusable/trialDispatcher.ts:84-196

## Storage Options

NNI supports multiple storage options for code and data sharing:

1. **Local File System**: Used in local deployment
2. **SSH File Transfer**: Used in remote machine deployments
3. **NFS (Network File System)**: Used in Kubernetes-based deployments
4. **Azure Storage**: Used with AML and Azure-integrated Kubernetes clusters
5. **PVC (Persistent Volume Claim)**: Used in Kubernetes-based deployments

Sources:
- ts/nni_manager/training_service/reusable/trialDispatcher.ts:210-266
- ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts:279-308

## Comparison of Deployment Options

| Deployment Option | Best For | Key Advantages | Limitations |
|-------------------|----------|----------------|-------------|
| Local | Small-scale experiments, development | Simplest setup, no additional infrastructure | Limited by local resources |
| Remote Machine | Medium-scale experiments, distributed training | Uses existing server infrastructure | Requires SSH access to servers |
| Azure ML | Cloud-based experiments | Managed compute, scalable resources | Requires Azure subscription |
| Kubeflow | Large-scale TensorFlow/PyTorch training | Integration with Kubeflow ecosystem | Requires Kubernetes with Kubeflow |
| FrameworkController | Custom distributed training frameworks | Fine-grained control over Kubernetes resources | More complex configuration |

## Requirements for Different Deployment Options

### Local Deployment
- NNI installed on local machine
- Required Python packages for trials
- CUDA for GPU-based trials

### Remote Machine Deployment
- SSH access to remote machines
- NNI installed on the local machine
- Python and required packages on remote machines

### Azure ML Deployment
- Azure subscription
- Azure Machine Learning workspace
- Azure CLI and authentication
- Azure Machine Learning Python SDK

### Kubernetes-based Deployments
- Kubernetes cluster
- Kubeflow or FrameworkController installed
- Storage solution (NFS, Azure Storage, or PVC)
- Kubernetes service account with appropriate permissions

Sources:
- examples/trials/sklearn/requirements.txt
- ts/nni_manager/common/shellUtils.ts

## Conclusion

NNI provides flexible deployment options to accommodate various experimental environments, from local development to large-scale distributed training. The modular architecture allows for easy extension to support additional deployment environments, and the reusable components enable efficient resource utilization across different platforms.

By choosing the appropriate deployment option based on your specific requirements, you can optimize your machine learning experimentation workflow and make efficient use of available resources.

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dependencies/recommended.txt](dependencies/recommended.txt)
- [dependencies/recommended_gpu.txt](dependencies/recommended_gpu.txt)
- [dependencies/recommended_gpu_legacy.txt](dependencies/recommended_gpu_legacy.txt)
- [dependencies/recommended_legacy.txt](dependencies/recommended_legacy.txt)
- [dependencies/required.txt](dependencies/required.txt)
- [docs/img/experiment_process.jpg](docs/img/experiment_process.jpg)
- [docs/source/compression/setting.rst](docs/source/compression/setting.rst)
- [examples/trials/sklearn/requirements.txt](examples/trials/sklearn/requirements.txt)
- [nni/compression/utils/deepspeed_config.py](nni/compression/utils/deepspeed_config.py)
- [nni/compression/utils/evaluator.py](nni/compression/utils/evaluator.py)
- [pipelines/templates/install-dependencies.yml](pipelines/templates/install-dependencies.yml)

</details>



This page explains how to deploy NNI (Neural Network Intelligence) using Docker containers, which provides a consistent and isolated environment for running NNI experiments. For information about deploying NNI on Kubernetes, see [Kubernetes Integration](#7.2).

## Overview of Docker Deployment

Docker allows you to package NNI along with all its dependencies into a container image that can be run consistently across different environments. This is particularly useful for ensuring reproducibility of machine learning experiments and simplifying the setup process.

```mermaid
flowchart TB
    subgraph "Docker Host"
        subgraph "NNI Docker Container"
            NNIManager["NNI Manager"]
            WebUI["Web UI"]
            Tuner["Tuners/Assessors"]
            TrainingService["Training Service"]
            
            NNIManager <--> WebUI
            NNIManager <--> Tuner
            NNIManager <--> TrainingService
        end
        
        TrainingService <--> |"Optional: Local Trials"| LocalTrials["Trial Jobs"]
    end
    
    subgraph "External Resources"
        RemoteServer["Remote Servers"]
        CloudService["Cloud Services"]
    end
    
    TrainingService <--> |"Optional: Remote Trials"| RemoteServer
    TrainingService <--> |"Optional: Cloud Trials"| CloudService
```

Sources: [dependencies/required.txt](), [dependencies/recommended.txt](), [dependencies/recommended_gpu.txt]()

## Docker Deployment Options

NNI can be deployed with Docker in two primary ways:

1. **Basic Deployment**: All NNI components run within a single container
2. **Advanced Deployment**: Components are distributed across multiple containers (useful for scalability)

```mermaid
flowchart LR
    subgraph "Basic Deployment"
        Container1["Single Container"]
        Container1 --> |"contains"| AllComponents["All NNI Components"]
    end
    
    subgraph "Advanced Deployment"
        Container2["Manager Container"]
        Container3["Trial Container 1"]
        Container4["Trial Container 2"]
        Container5["Trial Container N"]
        
        Container2 --> |"orchestrates"| Container3
        Container2 --> |"orchestrates"| Container4
        Container2 --> |"orchestrates"| Container5
    end
```

Sources: [pipelines/templates/install-dependencies.yml]()

## Setting Up NNI with Docker

### Prerequisites

- Docker installed on your system
- Basic knowledge of Docker commands
- Access to Docker Hub or other container registry

### Using Official NNI Docker Images

NNI provides official Docker images that include all necessary dependencies. You can pull these images directly from Docker Hub:

```bash
# Pull the latest NNI image
docker pull msranni/nni:latest

# For GPU support
docker pull msranni/nni:latest-gpu
```

### Building Custom NNI Docker Images

You can create a custom Docker image with specific dependencies by using a Dockerfile:

```dockerfile
FROM python:3.8

# Install NNI
RUN pip install --no-cache-dir nni

# Install additional dependencies
COPY requirements.txt /tmp/
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# Set up working directory
WORKDIR /workspace

# Expose ports for Web UI and REST API
EXPOSE 8080 8081

# Command to run when starting the container
CMD ["nnictl", "create", "--config", "/workspace/config.yml"]
```

Sources: [dependencies/required.txt](), [dependencies/recommended.txt](), [dependencies/recommended_gpu.txt]()

## Running NNI Experiments in Docker

### Starting a Basic NNI Container

```bash
docker run -it --name nni-experiment \
  -p 8080:8080 -p 8081:8081 \
  -v $(pwd)/experiments:/workspace \
  msranni/nni:latest
```

### Container Configuration for Different Training Services

NNI supports various training services, which may require different container configurations:

#### Local Training Service

```mermaid
flowchart TB
    subgraph "Docker Host"
        Container["NNI Container"]
        Container --> |"runs trials in"| Container
    end
```

#### Remote Training Service

```mermaid
flowchart LR
    subgraph "Docker Host"
        Container["NNI Container"]
    end
    
    subgraph "Remote Machine 1"
        RemoteTrials1["Trial Jobs"]
    end
    
    subgraph "Remote Machine 2"
        RemoteTrials2["Trial Jobs"]
    end
    
    Container --> |"SSH Connection"| RemoteTrials1
    Container --> |"SSH Connection"| RemoteTrials2
```

For remote training services, the container needs SSH keys:

```bash
docker run -it --name nni-experiment \
  -p 8080:8080 -p 8081:8081 \
  -v $(pwd)/experiments:/workspace \
  -v ~/.ssh:/root/.ssh \
  msranni/nni:latest
```

Sources: [nni/compression/utils/evaluator.py]()

## GPU Support

To use GPUs within Docker containers, you need to use NVIDIA Container Toolkit and pass the GPU devices to the container:

```bash
docker run -it --name nni-experiment-gpu \
  --gpus all \
  -p 8080:8080 -p 8081:8081 \
  -v $(pwd)/experiments:/workspace \
  msranni/nni:latest-gpu
```

You can verify dependencies are correctly installed for GPU support by checking the installed packages match those in the recommended GPU dependencies file.

Sources: [dependencies/recommended_gpu.txt](), [dependencies/recommended_gpu_legacy.txt]()

## Multi-container Setup with Docker Compose

For more complex setups, Docker Compose provides a way to define and run multi-container Docker applications:

```yaml
# docker-compose.yml
version: '3'
services:
  nni-manager:
    image: msranni/nni:latest
    ports:
      - "8080:8080"
      - "8081:8081"
    volumes:
      - ./experiments:/workspace
    command: ["nnictl", "create", "--config", "/workspace/config.yml"]

  nni-trial:
    image: msranni/nni:latest
    depends_on:
      - nni-manager
    volumes:
      - ./experiments:/workspace
    # Trial containers can be scaled horizontally
    deploy:
      replicas: 3
```

To start this setup:

```bash
docker-compose up -d
```

Sources: [examples/trials/sklearn/requirements.txt]()

## Environment Variables and Configuration

NNI Docker containers recognize various environment variables to customize behavior:

| Environment Variable | Description | Default Value |
|----------------------|-------------|---------------|
| `NNI_PORT` | Port for NNI Web UI | 8080 |
| `NNI_HOST` | Host binding for NNI Web UI | 0.0.0.0 |
| `NNI_PLATFORM` | Training platform | local |
| `CUDA_VISIBLE_DEVICES` | GPUs available to container | all |

## Troubleshooting

### Common Issues

1. **Port conflicts**: If 8080 or 8081 is already in use, map to different host ports:
   ```bash
   docker run -it -p 9090:8080 -p 9091:8081 msranni/nni:latest
   ```

2. **Permission issues with mounted volumes**: Make sure the directories mounted have appropriate permissions.

3. **GPU not detected**: Ensure NVIDIA Container Toolkit is installed and GPUs are properly passed to the container.

### Debugging

To access a running container for debugging:

```bash
docker exec -it nni-experiment bash
```

## Integration with DeepSpeed

NNI provides integration with DeepSpeed for distributed training optimization. When using Docker, you need to ensure the correct dependencies are installed:

```bash
docker run -it --gpus all \
  -p 8080:8080 -p 8081:8081 \
  -v $(pwd)/experiments:/workspace \
  msranni/nni:latest-gpu \
  bash -c "pip install deepspeed && nnictl create --config /workspace/config.yml"
```

Sources: [nni/compression/utils/deepspeed_config.py]()

## Deployment Architecture Considerations

When deploying NNI with Docker, consider the following architecture patterns:

```mermaid
flowchart TB
    subgraph "Architecture Options"
        subgraph "Option 1: All-in-One Container"
            Single["Single Container for<br>NNI Manager and Trials"]
        end
        
        subgraph "Option 2: Separate Manager and Trials"
            Manager["NNI Manager Container"]
            Trial1["Trial Container 1"]
            Trial2["Trial Container 2"]
            Manager --> Trial1
            Manager --> Trial2
        end
        
        subgraph "Option 3: Distributed Setup"
            ManagerNode["Manager Node"]
            WorkerNode1["Worker Node 1"]
            WorkerNode2["Worker Node 2"]
            ManagerNode --> WorkerNode1
            ManagerNode --> WorkerNode2
        end
    end
```

Each option has trade-offs in terms of resource isolation, scalability, and ease of management:

| Deployment Option | Pros | Cons |
|-------------------|------|------|
| All-in-One | Simple setup, Good for small experiments | Limited scalability, Resource contention |
| Separate Manager and Trials | Better resource isolation, Flexible scaling | More complex configuration |
| Distributed Setup | Maximum scalability, Support for large experiments | Complex networking, Requires container orchestration |

Sources: [docs/source/compression/setting.rst]()

## Conclusion

Docker deployment of NNI provides flexibility, reproducibility, and simplified setup for machine learning experiments. By containerizing NNI and its dependencies, you can ensure consistent environments across different systems and simplify the distribution of your experiment configurations.

For large-scale experiments that require distribution across multiple nodes, consider using Kubernetes for orchestrating NNI containers. See [Kubernetes Integration](#7.2) for more details.

---

# Page: Kubernetes Integration

# Kubernetes Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/trials/benchmarking/automlbenchmark/nni/extensions/NNI/tuners.py](examples/trials/benchmarking/automlbenchmark/nni/extensions/NNI/tuners.py)
- [examples/trials/mnist-tfv1/launch_hybrid.py](examples/trials/mnist-tfv1/launch_hybrid.py)
- [examples/trials/mnist-tfv2/config_hybrid.yml](examples/trials/mnist-tfv2/config_hybrid.yml)
- [examples/trials/mnist-tfv2/launch.py](examples/trials/mnist-tfv2/launch.py)
- [examples/trials/sklearn/classification/python_api_connect.ipynb](examples/trials/sklearn/classification/python_api_connect.ipynb)
- [examples/trials/sklearn/classification/python_api_start.ipynb](examples/trials/sklearn/classification/python_api_start.ipynb)
- [nni/experiment/__init__.py](nni/experiment/__init__.py)
- [nni/experiment/rest.py](nni/experiment/rest.py)
- [ts/nni_manager/common/shellUtils.ts](ts/nni_manager/common/shellUtils.ts)
- [ts/nni_manager/config/aml/amlUtil.py](ts/nni_manager/config/aml/amlUtil.py)
- [ts/nni_manager/test/common/shell_utils.test.ts](ts/nni_manager/test/common/shell_utils.test.ts)
- [ts/nni_manager/training_service/common/trialConfigMetadataKey.ts](ts/nni_manager/training_service/common/trialConfigMetadataKey.ts)
- [ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts](ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts)
- [ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts](ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts)
- [ts/nni_manager/training_service/kubernetes/kubernetesJobRestServer.ts](ts/nni_manager/training_service/kubernetes/kubernetesJobRestServer.ts)
- [ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts](ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts)
- [ts/nni_manager/training_service/local/gpuScheduler.ts](ts/nni_manager/training_service/local/gpuScheduler.ts)
- [ts/nni_manager/training_service/local/localTrainingService.ts](ts/nni_manager/training_service/local/localTrainingService.ts)
- [ts/nni_manager/training_service/remote_machine/gpuScheduler.ts](ts/nni_manager/training_service/remote_machine/gpuScheduler.ts)
- [ts/nni_manager/training_service/reusable/aml/amlClient.ts](ts/nni_manager/training_service/reusable/aml/amlClient.ts)
- [ts/nni_manager/training_service/reusable/environments/amlEnvironmentService.ts](ts/nni_manager/training_service/reusable/environments/amlEnvironmentService.ts)
- [ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts](ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts)
- [ts/nni_manager/training_service/reusable/environments/localEnvironmentService.ts](ts/nni_manager/training_service/reusable/environments/localEnvironmentService.ts)
- [ts/nni_manager/training_service/reusable/environments/remoteEnvironmentService.ts](ts/nni_manager/training_service/reusable/environments/remoteEnvironmentService.ts)
- [ts/nni_manager/training_service/reusable/routerTrainingService.ts](ts/nni_manager/training_service/reusable/routerTrainingService.ts)
- [ts/nni_manager/training_service/reusable/trialDispatcher.ts](ts/nni_manager/training_service/reusable/trialDispatcher.ts)

</details>



The Kubernetes Integration module in NNI enables users to run and manage trial jobs in Kubernetes clusters. This integration leverages Kubernetes' robust container orchestration capabilities for scalable hyperparameter tuning, neural architecture search, and model compression experiments. This page covers how NNI interacts with Kubernetes clusters to schedule and run experiments.

For information about other deployment options like Docker, see [Docker Deployment](#7.1).

## Architecture Overview

NNI's Kubernetes integration is built on the training service architecture, supporting two Kubernetes-based implementations:

1. **Kubeflow**: Integration with Kubeflow's Training Operator
2. **FrameworkController**: Integration with Microsoft's FrameworkController

```mermaid
graph TD
    subgraph "NNI Core"
        NNIManager["NNI Manager"] -->|"dispatches trials"| TrialDispatcher["Trial Dispatcher"]
        TrialDispatcher -->|"creates and manages"| EnvServices["Environment Services"]
    end
    
    subgraph "Kubernetes Integration"
        EnvServices -->|"includes"| KubeService["Kubernetes Service"]
        KubeService -->|"variants"| KubeflowService["Kubeflow Environment Service"]
        KubeService -->|"variants"| FCService["FrameworkController Environment Service"]
        KubeflowService -->|"interacts with"| KubeAPI["Kubernetes API"]
        FCService -->|"interacts with"| KubeAPI
    end
    
    subgraph "Kubernetes Cluster"
        KubeAPI -->|"manages"| KubeCluster["Kubernetes Cluster"]
        KubeCluster -->|"runs"| TrialJobs["Trial Jobs (Pods)"]
    end
    
    TrialJobs -->|"reports metrics to"| KubeJobRestServer["Kubernetes Job Rest Server"]
    KubeJobRestServer -->|"forwards metrics to"| NNIManager
```

Sources: [ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts](), [ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts](), [ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts](), [ts/nni_manager/training_service/reusable/trialDispatcher.ts]()

## Key Components

The Kubernetes integration consists of several important components:

```mermaid
classDiagram
    class KubernetesTrainingService {
        #kubernetesCRDClient
        #kubernetesJobRestServer
        #genericK8sClient
        +run()
        +submitTrialJob()
        +cancelTrialJob()
        +getTrialJob()
        +listTrialJobs()
    }
    
    class KubeflowTrainingService {
        -kubeflowClusterConfig
        -kubeflowTrialConfig
        -kubeflowJobInfoCollector
        +submitTrialJob()
        +setClusterMetadata()
    }
    
    class FrameworkControllerTrainingService {
        -fcTrialConfig
        -fcJobInfoCollector
        +submitTrialJob()
        +setClusterMetadata()
    }
    
    class KubernetesJobRestServer {
        +start()
        +stop()
        +handleTrialMetrics()
    }
    
    class KubernetesCRDClient {
        +createKubernetesJob()
        +deleteKubernetesJob()
        +getKubernetesJob()
    }
    
    class EnvironmentService {
        +refreshEnvironmentsStatus()
        +startEnvironment()
        +stopEnvironment()
    }
    
    class KubeflowEnvironmentService {
        +refreshEnvironmentsStatus()
        +startEnvironment()
        +stopEnvironment()
    }
    
    class FrameworkControllerEnvironmentService {
        +refreshEnvironmentsStatus()
        +startEnvironment()
        +stopEnvironment()
    }
    
    KubernetesTrainingService <|-- KubeflowTrainingService
    KubernetesTrainingService <|-- FrameworkControllerTrainingService
    KubernetesTrainingService --> KubernetesJobRestServer
    EnvironmentService <|-- KubeflowEnvironmentService
    EnvironmentService <|-- FrameworkControllerEnvironmentService
```

Sources: [ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts](), [ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts](), [ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts](), [ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts]()

### Core Components

1. **KubernetesTrainingService**: Base class providing common functionality for Kubernetes-based training services
2. **KubeflowTrainingService**: Implementation for Kubeflow's Training Operator
3. **FrameworkControllerTrainingService**: Implementation for Microsoft's FrameworkController
4. **KubernetesJobRestServer**: Handles metrics reporting from trial jobs running in Kubernetes
5. **KubernetesCRDClient**: Client for interacting with Kubernetes Custom Resource Definitions
6. **EnvironmentService**: Abstract class for managing execution environments
7. **KubeflowEnvironmentService/FrameworkControllerEnvironmentService**: Specific implementations for different Kubernetes variants

## Configuration

To use Kubernetes with NNI, you need to configure your experiment with the appropriate training service settings:

```mermaid
graph TD
    ExpConfig["Experiment Config"] -->|"includes"| KubeConfig["Kubernetes Config"]
    KubeConfig -->|"can be"| KubeflowConfig["Kubeflow Config"]
    KubeConfig -->|"can be"| FCConfig["FrameworkController Config"]
    
    KubeflowConfig --> StorageConfig["Storage Configuration"]
    FCConfig --> StorageConfig
    
    StorageConfig -->|"options"| NFS["NFS Storage"]
    StorageConfig -->|"options"| Azure["Azure Storage"]
    StorageConfig -->|"options"| PVC["Persistent Volume Claim"]
    
    KubeflowConfig --> ResourceConfig["Resource Configuration"]
    FCConfig --> ResourceConfig
    
    ResourceConfig --> CPU["CPU Requests/Limits"]
    ResourceConfig --> Memory["Memory Requests/Limits"]
    ResourceConfig --> GPU["GPU Requirements"]
    
    KubeflowConfig --> ImageConfig["Container Configuration"]
    FCConfig --> ImageConfig
    
    ImageConfig --> Image["Docker Image"]
    ImageConfig --> Command["Trial Command"]
    ImageConfig --> RegistrySecret["Private Registry Auth"]
```

Sources: [ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts:192-260](), [ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts:198-237]()

### Storage Options

NNI supports multiple storage options for Kubernetes:

| Storage Type | Description | Configuration |
|--------------|-------------|---------------|
| NFS | Network File System shared storage | Server address and path |
| Azure Storage | Azure File Storage | Account name, share name, and authentication |
| PVC | Kubernetes Persistent Volume Claim | PVC name |

Sources: [ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts:278-324]()

## Workflow

Here's the sequence of events when running an experiment on Kubernetes:

```mermaid
sequenceDiagram
    participant User
    participant NNIManager as "NNI Manager"
    participant KubeTS as "Kubernetes Training Service"
    participant KubeAPI as "Kubernetes API"
    participant TrialJob as "Trial Job (Pod)"
    
    User->>NNIManager: Create experiment with Kubernetes config
    NNIManager->>KubeTS: Initialize
    KubeTS->>KubeTS: Load configuration
    KubeTS->>KubeAPI: Verify cluster access
    
    loop For each trial
        NNIManager->>KubeTS: Submit trial job
        KubeTS->>KubeTS: Prepare trial job config
        KubeTS->>KubeTS: Upload code to storage
        KubeTS->>KubeAPI: Create Kubernetes job
        KubeAPI->>TrialJob: Create and run pod
        TrialJob->>TrialJob: Run trial code
        TrialJob->>KubeTS: Report metrics via REST
        KubeTS->>NNIManager: Forward metrics
    end
    
    User->>NNIManager: Stop experiment
    NNIManager->>KubeTS: Clean up resources
    KubeTS->>KubeAPI: Delete Kubernetes jobs
```

Sources: [ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts:43-61](), [ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts:49-65]()

## Implementation Differences

### Kubeflow vs FrameworkController

| Feature | Kubeflow | FrameworkController |
|---------|----------|---------------------|
| CRD used | TFJob/PyTorchJob | Framework |
| Roles | Worker, PS (Parameter Server), Master | Generic task roles |
| Framework support | TensorFlow, PyTorch | Any framework |
| Configuration | Framework-specific (TF/PyTorch) | Generic and flexible |
| Resource allocation | Per role configuration | Task-role based configuration |

Sources: [ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts](), [ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts]()

## Trial Job Management

NNI manages the entire lifecycle of trial jobs in Kubernetes:

1. **Creation**: NNI creates Kubernetes resources based on trial configurations
2. **Monitoring**: NNI monitors trial status through Kubernetes API
3. **Metrics Collection**: Trial jobs report metrics through the REST API
4. **Termination**: NNI cleans up resources when trials complete or are cancelled

### Storage Implementation

The file transfer between NNI manager and Kubernetes pods is implemented through shared storage:

```mermaid
graph TD
    NNIManager["NNI Manager"] -->|"1. Uploads code to"| Storage["Shared Storage"]
    Storage -->|"2. Mounts to"| KubePods["Kubernetes Pods"]
    KubePods -->|"3. Reads code from"| Storage
    KubePods -->|"4. Writes results to"| Storage
    NNIManager -->|"5. Reads results from"| Storage
```

Sources: [ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts:278-308]()

## Example Configuration

### Kubeflow Configuration Example

```yaml
trainingService:
  platform: kubeflow
  kubeflowConfig:
    operator: tf-operator    # or pytorch-operator
    apiVersion: v1
    storage: nfs             # or azureStorage
    nfs:
      server: 192.168.0.1
      path: /nfs/path
  trialConfig:
    codeDir: /path/to/code
    worker:
      replicas: 1
      command: python main.py
      gpuNum: 1
      cpuNum: 2
      memoryMB: 8192
      image: tensorflow/tensorflow:latest-gpu
```

### FrameworkController Configuration Example

```yaml
trainingService:
  platform: frameworkcontroller
  frameworkcontrollerConfig:
    serviceAccountName: frameworkcontroller
    storage: nfs
    nfs:
      server: 192.168.0.1
      path: /nfs/path
  taskRoles:
    - name: worker
      taskNum: 1
      command: python main.py
      gpuNum: 1
      cpuNum: 2
      memoryMB: 8192
      image: tensorflow/tensorflow:latest-gpu
      frameworkAttemptCompletionPolicy:
        minFailedTaskCount: 1
        minSucceededTaskCount: 1
```

Sources: [ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts:309-313](), [ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts:358-376]()

## Error Handling and Recovery

NNI includes mechanisms to handle various failure scenarios in Kubernetes:

1. **Pod Failures**: NNI detects failed pods and marks trials as failed
2. **Network Issues**: The training service implements retries for communication with Kubernetes API
3. **Resource Constraints**: NNI schedules trials according to available resources in the cluster
4. **Storage Failures**: Storage operation failures are caught and reported

Sources: [ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts:52-59](), [ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts:58-63]()

## Conclusion

The Kubernetes integration in NNI enables efficient, scalable execution of hyperparameter optimization and neural architecture search in Kubernetes environments. By supporting both Kubeflow and FrameworkController, NNI offers flexibility in how you run your machine learning experiments on Kubernetes infrastructure.

Sources: [ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts](), [ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts](), [ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts](), [ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts]()