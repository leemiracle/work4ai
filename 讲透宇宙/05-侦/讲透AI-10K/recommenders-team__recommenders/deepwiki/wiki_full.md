# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE.md](.github/ISSUE_TEMPLATE.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/general-ask.md](.github/ISSUE_TEMPLATE/general-ask.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [AUTHORS.md](AUTHORS.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NEWS.md](NEWS.md)
- [README.md](README.md)
- [SETUP.md](SETUP.md)
- [recommenders/__init__.py](recommenders/__init__.py)

</details>



The Recommenders library is a comprehensive framework designed to assist researchers, developers, and enthusiasts in prototyping, experimenting with, and deploying recommendation systems. This document provides a high-level overview of the repository, its components, and how they work together to facilitate the development of recommendation algorithms.

For detailed installation instructions, see [Installation and Setup](#1.1).  
For information about the repository organization, see [Project Structure](#1.2).

Sources: [README.md:24-38]()

## Purpose and Scope

Recommenders is a project under the Linux Foundation of AI and Data that offers a collection of tools, algorithms, and example notebooks for building recommendation systems. The repository focuses on five key tasks in the recommendation workflow:

1. **Data Preparation**: Loading and preprocessing data for recommendation algorithms
2. **Model Building**: Implementing various classical and deep learning recommendation algorithms
3. **Evaluation**: Assessing algorithm performance with offline metrics
4. **Model Selection and Optimization**: Tuning hyperparameters for recommendation models
5. **Operationalization**: Deploying models in production environments

The library provides utilities for common tasks such as loading datasets, evaluating model outputs, and splitting training/test data. It also includes implementations of several state-of-the-art algorithms for self-study and customization.

Sources: [README.md:24-38](), [README.md:18-24]()

## System Architecture

The following diagram illustrates the high-level architecture of the Recommenders library:

```mermaid
graph TD
    subgraph "Core Components"
        A["Recommenders Library"] --> B["Algorithms"]
        A --> C["Evaluation"]
        A --> D["Data Utilities"]
        A --> E["Training Utilities"]
    end
    
    subgraph "Algorithms"
        B --> B1["Collaborative Filtering"]
        B --> B2["Content-Based Filtering"]
        B --> B3["Deep Learning"]
        B --> B4["Hybrid Models"]
    end
    
    subgraph "Evaluation"
        C --> C1["Rating Metrics"]
        C --> C2["Ranking Metrics"]
        C --> C3["Diversity Metrics"]
    end
    
    subgraph "Utilities"
        D --> D1["Data Loading"]
        D --> D2["Data Splitting"]
        D --> D3["Data Processing"]
        
        E --> E1["Model Selection"]
        E --> E2["Hyperparameter Tuning"]
        E --> E3["Operationalization"]
    end
```

Sources: [README.md:24-38]()

## Supported Algorithms

The Recommenders library includes a wide range of recommendation algorithms, from traditional approaches to state-of-the-art deep learning methods:

```mermaid
graph TD
    A["Recommendation Algorithms"] --> B["Collaborative Filtering"]
    A --> C["Content-Based Filtering"]
    A --> D["Sequential Recommendation"]
    
    B --> B1["Matrix Factorization"]
    B1 --> B1a["ALS - Alternating Least Squares"]
    B1 --> B1b["SVD - Singular Value Decomposition"]
    B1 --> B1c["BPR - Bayesian Personalized Ranking"]
    
    B --> B2["Neighborhood Methods"]
    B2 --> B2a["SAR - Simple Algorithm for Recommendation"]
    
    B --> B3["Graph-Based"]
    B3 --> B3a["LightGCN"]
    
    B --> B4["Neural Networks"]
    B4 --> B4a["NCF - Neural Collaborative Filtering"]
    B4 --> B4b["RBM - Restricted Boltzmann Machines"]
    B4 --> B4c["Multinomial VAE"]
    
    C --> C1["Feature-Based"]
    C1 --> C1a["LightGBM"]
    C1 --> C1b["Wide & Deep"]
    C1 --> C1c["xDeepFM"]
    
    C --> C2["Text-Based"]
    C2 --> C2a["TF-IDF"]
    C2 --> C2b["DKN - Deep Knowledge-Aware Network"]
    
    C --> C3["News Recommendation"]
    C3 --> C3a["LSTUR"]
    C3 --> C3b["NAML"]
    C3 --> C3c["NPA"]
    C3 --> C3d["NRMS"]
    
    D --> D1["Transformer-Based"]
    D1 --> D1a["SASRec"]
    D1 --> D1b["SSEPT"]
    
    D --> D2["RNN-Based"]
    D2 --> D2a["GRU"]
    D2 --> D2b["SLi-Rec"]
```

Sources: [README.md:80-118]()

## User Workflow

The typical workflow for using the Recommenders library follows these steps:

```mermaid
flowchart LR
    A["Install Library"] --> B{"Choose Environment"}
    B -->|"Basic CPU"| C1["Python Environment"]
    B -->|"GPU Acceleration"| C2["TensorFlow/PyTorch Environment"]
    B -->|"Distributed Computing"| C3["Spark Environment"]
    
    C1 & C2 & C3 --> D["Prepare Data"]
    D --> E["Build Model"]
    E --> F["Train Model"]
    F --> G["Evaluate Model"]
    G --> H{"Deploy Model?"}
    
    H -->|"No"| I["Analyze Results"]
    H -->|"Yes"| J["Operationalize"]
    
    I --> D
    J --> K["Monitor Performance"]
```

Sources: [README.md:44-69](), [SETUP.md:20-51]()

## Installation Options

The Recommenders library can be installed with different configurations depending on the user's needs:

| Configuration | Installation Command | Description |
|---------------|---------------------|-------------|
| Core Package | `pip install recommenders` | Basic functionality for CPU-only environments |
| GPU Support | `pip install recommenders[gpu]` | Adds support for GPU-accelerated algorithms |
| Spark Support | `pip install recommenders[spark]` | Adds support for distributed computing with Apache Spark |
| Development | `pip install recommenders[dev]` | Includes development tools for contributing to the library |
| All Features | `pip install recommenders[all]` | Combines all the above options |
| Experimental | `pip install recommenders[experimental]` | Includes experimental models with additional installation requirements |

Sources: [README.md:70-78](), [SETUP.md:12-18]()

## Repository Structure

The repository is organized into the following key directories:

```mermaid
graph TD
    A["recommenders-team/recommenders"] --> B["recommenders/"]
    A --> C["examples/"]
    A --> D["tests/"]
    A --> E["contrib/"]
    A --> F["scenarios/"]
    
    B --> B1["datasets/"]
    B --> B2["evaluation/"]
    B --> B3["models/"]
    B --> B4["utils/"]
    
    C --> C1["00_quick_start/"]
    C --> C2["01_prepare_data/"]
    C --> C3["02_model/"]
    C --> C4["03_evaluate/"]
    C --> C5["04_model_select_and_optimize/"]
    C --> C6["05_operationalize/"]
    C --> C7["06_benchmarks/"]
    
    C3 --> C3a["collaborative_filtering/"]
    C3 --> C3b["content_based_filtering/"]
    
    D --> D1["unit/"]
    D --> D2["integration/"]
    D --> D3["smoke/"]
```

Sources: [README.md:30-37](), [README.md:128-126]()

## Algorithm Comparison Benchmark

The repository includes benchmarking tools to compare different algorithms. Here's an example of performance metrics for various collaborative filtering algorithms on the MovieLens 100k dataset:

| Algorithm | MAP | nDCG@10 | Precision@10 | Recall@10 | RMSE | MAE |
|-----------|-----|---------|-------------|-----------|------|-----|
| ALS | 0.004732 | 0.044239 | 0.048462 | 0.017796 | 0.965038 | 0.753001 |
| BiVAE | 0.146126 | 0.475077 | 0.411771 | 0.219145 | N/A | N/A |
| BPR | 0.132478 | 0.441997 | 0.388229 | 0.212522 | N/A | N/A |
| FastAI | 0.025503 | 0.147866 | 0.130329 | 0.053824 | 0.943084 | 0.744337 |
| LightGCN | 0.088526 | 0.419846 | 0.379626 | 0.144336 | N/A | N/A |
| NCF | 0.107720 | 0.396118 | 0.347296 | 0.180775 | N/A | N/A |
| SAR | 0.110591 | 0.382461 | 0.330753 | 0.176385 | 1.253805 | 1.048484 |
| SVD | 0.012873 | 0.095930 | 0.091198 | 0.032783 | 0.938681 | 0.742690 |

Sources: [README.md:128-142]()

## Development and Contribution

The Recommenders project welcomes contributions and follows a structured development process:

```mermaid
flowchart TD
    A["Issue Identified/Feature Proposed"] --> B["Fork Repository"]
    B --> C["Create Branch from 'staging'"]
    C --> D["Install Dev Environment"]
    D --> E["Make Code Changes"]
    E --> F["Run Tests"]
    F -->|"Tests Pass"| G["Create Pull Request to 'staging'"]
    F -->|"Tests Fail"| E
    G --> H["Code Review"]
    H -->|"Approved"| I["Merge to 'staging'"]
    H -->|"Changes Requested"| E
    I --> J["Automated Tests on 'staging'"]
    J -->|"All Tests Pass"| K["Merge to 'main'"]
    J -->|"Tests Fail"| L["Fix Issues"]
    L --> J
    K --> M["Release"]
```

Sources: [CONTRIBUTING.md:23-38](), [README.md:143-147]()

## Testing Infrastructure

The project uses a comprehensive testing infrastructure to ensure code quality:

```mermaid
graph TD
    subgraph "Testing Types"
        A["Tests"] --> B["Unit Tests"]
        A --> C["Integration Tests"]
        A --> D["Smoke Tests"]
    end
    
    subgraph "Testing Environments"
        A --> E["Python CPU"]
        A --> F["Python GPU"]
        A --> G["PySpark"]
    end
    
    subgraph "CI/CD Pipeline"
        H["GitHub Actions"] --> I["PR Gate Tests"]
        H --> J["Nightly Builds"]
        
        I --> I1["Linux CPU Tests"]
        I --> I2["Code Style Checks"]
        I --> I3["Documentation Checks"]
        
        J --> J1["Linux CPU"]
        J --> J2["Linux GPU"]
        J --> J3["Linux Spark"]
    end
    
    K["AzureML Testing"] --> L["Distributed Test Execution"]
    L --> M["Test Reporting"]
```

Sources: [README.md:149-163](), [SETUP.md:233-239]()

## Project Status and Community

The Recommenders library is an active project under the Linux Foundation of AI and Data. It was formerly known as Microsoft Recommenders before joining LF AI & Data. The project has over 15,000 stars on GitHub and is maintained by a community of contributors.

The current version is 1.2.1 (released in December 2024), which includes bug fixes, security improvements, and library updates.

Sources: [README.md:18-28](), [recommenders/__init__.py:4-5](), [NEWS.md:8-12]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/azureml-test/action.yml](.github/actions/azureml-test/action.yml)
- [.github/actions/get-test-groups/action.yml](.github/actions/get-test-groups/action.yml)
- [.github/workflows/azureml-cpu-nightly.yml](.github/workflows/azureml-cpu-nightly.yml)
- [.github/workflows/azureml-gpu-nightly.yml](.github/workflows/azureml-gpu-nightly.yml)
- [.github/workflows/azureml-release-pipeline.yml](.github/workflows/azureml-release-pipeline.yml)
- [.github/workflows/azureml-spark-nightly.yml](.github/workflows/azureml-spark-nightly.yml)
- [.github/workflows/azureml-unit-tests.yml](.github/workflows/azureml-unit-tests.yml)
- [.github/workflows/sarplus.yml](.github/workflows/sarplus.yml)
- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NEWS.md](NEWS.md)
- [README.md](README.md)
- [SETUP.md](SETUP.md)
- [recommenders/__init__.py](recommenders/__init__.py)
- [setup.py](setup.py)
- [tests/ci/azureml_tests/post_pytest.py](tests/ci/azureml_tests/post_pytest.py)
- [tests/ci/azureml_tests/run_groupwise_pytest.py](tests/ci/azureml_tests/run_groupwise_pytest.py)
- [tests/ci/azureml_tests/submit_groupwise_azureml_pytest.py](tests/ci/azureml_tests/submit_groupwise_azureml_pytest.py)
- [tests/ci/azureml_tests/test_groups.py](tests/ci/azureml_tests/test_groups.py)
- [tests/security/test_dependency_security.py](tests/security/test_dependency_security.py)

</details>



This page provides comprehensive instructions for installing and setting up the Recommenders library in various environments. It covers the basic installation process as well as advanced configurations for GPU acceleration, Spark distributed computing, and other specialized setups.

## Overview of Installation Options

The Recommenders library can be installed with various optional dependencies to support different use cases. The installation options are organized as "extras" that can be selected based on your requirements.

```mermaid
flowchart TD
    A["Recommenders Package"] --> B["Core Package"]
    A --> C["Optional Extras"]
    
    C --> D["GPU [gpu]"]
    C --> E["Spark [spark]"]
    C --> F["Development [dev]"]
    C --> G["All [all]"]
    C --> H["Experimental [experimental]"]
    
    B --> B1["Base algorithms and utilities"]
    D --> D1["TensorFlow, PyTorch, fastai"]
    E --> E1["PySpark, PyArrow"]
    F --> F1["pytest, black, dev tools"]
    G --> G1["Combines [gpu], [spark], and [dev]"]
    H --> H1["xlearn, vowpalwabbit, etc."]
```

The package structure in `setup.py` defines these extras with their specific dependencies:

Sources: [setup.py:52-87]()

## System Requirements

### Python Compatibility

The Recommenders library is compatible with Python 3.8, 3.9, 3.10, and 3.11, as specified in the package classifiers:

```
Python Versions  | Status
----------------- | -------
Python 3.8        | Fully supported
Python 3.9        | Fully supported
Python 3.10       | Fully supported
Python 3.11       | Fully supported
```

Sources: [setup.py:113-117]()

### Operating System Compatibility

The library is primarily tested on Linux but also supports Windows and macOS with some platform-specific considerations.

Sources: [setup.py:118](), [SETUP.md:8-9]()

## Basic Installation

The basic installation provides the core functionality for CPU-based recommendation algorithms. Follow these steps to set up the basic environment:

```mermaid
flowchart LR
    A["Create conda environment"] --> B["Activate environment"]
    B --> C["Install recommenders package"]
    C --> D["Create Jupyter kernel"]
    D --> E["Clone repository"]
    E --> F["Run examples"]
```

### Step-by-Step Instructions

1. Create and activate a conda environment:
   ```bash
   conda create -n <environment_name> python=3.9
   conda activate <environment_name>
   ```

2. Install the core Recommenders package:
   ```bash
   pip install recommenders
   ```

3. Create a Jupyter kernel:
   ```bash
   python -m ipykernel install --user --name <environment_name> --display-name <kernel_name>
   ```

4. Clone the repository to access examples:
   ```bash
   git clone https://github.com/recommenders-team/recommenders.git
   ```

5. Run examples using the created kernel in VS Code or Jupyter.

Sources: [README.md:47-69]()

## GPU Setup

For GPU-accelerated algorithms, you need to have CUDA installed on your system. The GPU extras include TensorFlow, PyTorch, and other GPU-compatible libraries.

```bash
# Make sure CUDA is installed
pip install recommenders[gpu]
```

After installation, you can use notebooks that leverage GPU acceleration, such as `examples/00_quick_start/wide_deep_movielens.ipynb`.

Sources: [SETUP.md:24-36]()

## Spark Setup

For Spark-based recommendation algorithms, you need Java and appropriate Spark configuration:

```bash
# Install OpenJDK on Ubuntu
sudo apt-get install openjdk-11-jdk

# Install Recommenders with Spark dependencies
pip install recommenders[spark]
```

This enables running Spark-based algorithms like ALS (Alternating Least Squares) in notebooks such as `examples/00_quick_start/als_movielens.ipynb`.

Sources: [SETUP.md:38-51]()

## Databricks Setup

The Recommenders library can be used on Databricks with the following setup:

```mermaid
flowchart TD
    A["Databricks Cluster"] --> B["Install recommenders[examples]"]
    A --> C["Install dependencies"]
    C --> C1["numpy<2.0.0"]
    C --> C2["pandera<=0.18.3"]
    C --> C3["scipy<=1.13.1"]
    B --> D["Run notebooks"]
```

Installation steps:
1. Go to "Compute" tab and select your cluster
2. Click "Libraries" and "Install New"
3. Select "PyPI" as source and enter "recommenders[examples]"
4. Install additional required packages

For operationalization with Azure Cosmos DB, additional setup is required including the spark-cosmosdb connector.

Sources: [SETUP.md:53-110]()

## Experimental Features

Some algorithms are marked as experimental and may require additional setup:

```bash
pip install recommenders[experimental]
```

For example, the `xlearn` package depends on `cmake`, which must be installed separately:

```bash
# On Ubuntu
sudo apt-get install -y build-essential cmake
```

Sources: [SETUP.md:113-115](), [setup.py:77-87]()

## Platform-Specific Considerations

### Windows

For Spark features on Windows:
- Set environment variables: `JAVA_HOME`, `SPARK_HOME`, `HADOOP_HOME`
- Set `PYSPARK_PYTHON` and `PYSPARK_DRIVER_PYTHON` to the same Python executable

Sources: [SETUP.md:117-119]()

### macOS

For macOS:
- Use Homebrew to install dependencies
- For zsh, use single quotes: `pip install 'recommenders[<extras>]'`
- Set proper environment variables for Spark

Sources: [SETUP.md:121-128]()

## Developer Setup

If you want to contribute to the Recommenders library, follow these steps:

```mermaid
flowchart TD
    A["Clone repository"] --> B["Check out staging branch"]
    B --> C["Install in development mode"]
    C --> D1["GPU development"]
    C --> D2["Full development"]
    D1["pip install -e .[dev,gpu]"]
    D2["pip install -e .[all]"]
```

The development process is supported through:
1. Direct local development
2. VS Code Dev Containers
3. GitHub Codespaces

Sources: [SETUP.md:130-149](), [SETUP.md:150-230]()

## Testing Infrastructure

The repository includes a comprehensive testing infrastructure that verifies functionality across different environments:

```mermaid
flowchart LR
    A["GitHub Actions"] --> B["AzureML Testing"]
    B --> C1["CPU Tests"]
    B --> C2["GPU Tests"]
    B --> C3["Spark Tests"]
    C1 --> D1["Python 3.8-3.11"]
    C2 --> D2["Python 3.8-3.11"]
    C3 --> D3["Python 3.8-3.11"]
```

This infrastructure is used for continuous integration and ensures compatibility across Python versions and computing environments.

Sources: [.github/workflows/azureml-unit-tests.yml:1-81](), [tests/ci/azureml_tests/test_groups.py:1-368]()

## Installation Verification

To verify your installation, you can run the security test that checks critical dependency versions:

```python
# Verify critical dependencies meet security requirements
import requests
import numpy as np
import pandas as pd
from packaging.version import Version

assert Version(requests.__version__) >= Version("2.31.0")
assert Version(np.__version__) >= Version("1.13.3")
assert Version(pd.__version__) >= Version("1.0.3")
```

For GPU installations, additional checks can be performed:

```python
import tensorflow as tf
import torch

assert Version(tf.__version__) >= Version("2.8.4")
assert Version(torch.__version__) >= Version("1.13.1")
```

Sources: [tests/security/test_dependency_security.py:1-45]()

## Environment Management

The following diagram shows the relationship between the different installation components and how they interact with the Recommenders system:

```mermaid
graph TD
    subgraph "Environment Setup"
        A["pip install recommenders[extras]"] --> B["Core Package"]
        A --> C["Optional Components"]
        
        C --> D["GPU Support"]
        C --> E["Spark Support"]
        C --> F["Development Tools"]
        
        D --> D1["TensorFlow Models"]
        D --> D2["PyTorch Models"]
        
        E --> E1["Spark Models"]
        E --> E2["Distributed Computing"]
    end
    
    subgraph "Recommenders Package"
        G["recommenders"] --> H["algorithms"]
        G --> I["datasets"]
        G --> J["evaluation"]
        G --> K["models"]
        G --> L["utils"]
        
        H --> H1["collaborative filtering"]
        H --> H2["content-based filtering"]
        
        K --> K1["ALS"]
        K --> K2["SAR"]
        K --> K3["NCF"]
        K --> K4["DKN"]
    end
    
    B --> G
    D1 --> K3
    D1 --> K4
    E1 --> K1
```

This diagram illustrates how the installation options enable different components within the Recommenders package.

Sources: [setup.py:29-50](), [README.md:80-119]()

## Additional Resources

- Package version information: [recommenders/__init__.py:1-16]()
- Contribution guidelines: [CONTRIBUTING.md:1-121]()
- Test execution infrastructure: [tests/ci/azureml_tests/submit_groupwise_azureml_pytest.py:1-180]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/azureml-test/action.yml](.github/actions/azureml-test/action.yml)
- [.github/actions/get-test-groups/action.yml](.github/actions/get-test-groups/action.yml)
- [.github/workflows/azureml-cpu-nightly.yml](.github/workflows/azureml-cpu-nightly.yml)
- [.github/workflows/azureml-gpu-nightly.yml](.github/workflows/azureml-gpu-nightly.yml)
- [.github/workflows/azureml-release-pipeline.yml](.github/workflows/azureml-release-pipeline.yml)
- [.github/workflows/azureml-spark-nightly.yml](.github/workflows/azureml-spark-nightly.yml)
- [.github/workflows/azureml-unit-tests.yml](.github/workflows/azureml-unit-tests.yml)
- [.github/workflows/sarplus.yml](.github/workflows/sarplus.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NEWS.md](NEWS.md)
- [README.md](README.md)
- [SETUP.md](SETUP.md)
- [recommenders/__init__.py](recommenders/__init__.py)
- [setup.py](setup.py)
- [tests/ci/azureml_tests/post_pytest.py](tests/ci/azureml_tests/post_pytest.py)
- [tests/ci/azureml_tests/run_groupwise_pytest.py](tests/ci/azureml_tests/run_groupwise_pytest.py)
- [tests/ci/azureml_tests/submit_groupwise_azureml_pytest.py](tests/ci/azureml_tests/submit_groupwise_azureml_pytest.py)
- [tests/ci/azureml_tests/test_groups.py](tests/ci/azureml_tests/test_groups.py)
- [tests/security/test_dependency_security.py](tests/security/test_dependency_security.py)

</details>



This document provides an overview of the Recommenders repository organization, including key directories, components, and their relationships. It's designed to help users and contributors understand the codebase structure and navigate the repository efficiently.

## Repository Overview

The Recommenders repository is organized around a core Python package with supporting components for developing, testing, and deploying recommendation systems:

```mermaid
graph TD
    subgraph "Repository Structure"
        Repo["Recommenders Repository"] --> Core["recommenders/"]
        Repo --> Examples["examples/"]
        Repo --> Tests["tests/"]
        Repo --> Contrib["contrib/"]
        Repo --> Scenarios["scenarios/"]
        Repo --> Tools["tools/"]
        Repo --> Docs["Documentation Files"]
    end
```

Sources: [README.md:37-42](), [setup.py:126-129]()

## Core Package Structure

The `recommenders` package contains the implementation of algorithms, evaluation metrics, and utility functions for building recommendation systems:

```mermaid
graph TD
    subgraph "Core Package Structure"
        Core["recommenders/"] --> Datasets["datasets/"]
        Core --> Models["models/"]
        Core --> Evaluation["evaluation/"]
        Core --> Tuning["tuning/"]
        Core --> Utils["utils/"]
        
        Datasets --> DataLoading["Data Loading Utilities"]
        Datasets --> DataSplitting["Data Splitting Utilities"]
        Datasets --> DataProcessing["Data Processing Utilities"]
        
        Models --> AlgorithmTypes["Algorithm Implementations"]
        AlgorithmTypes --> Collaborative["Collaborative Filtering"]
        AlgorithmTypes --> ContentBased["Content-Based Filtering"]
        AlgorithmTypes --> DeepLearning["Deep Learning Models"]
        
        Collaborative --> ALS["ALS"]
        Collaborative --> SAR["SAR"]
        Collaborative --> LightGCN["LightGCN"]
        Collaborative --> BPR["BPR"]
        
        ContentBased --> TfIdf["TF-IDF"]
        ContentBased --> LightGBM["LightGBM"]
        ContentBased --> VW["Vowpal Wabbit"]
        
        DeepLearning --> NCF["Neural Collaborative Filtering"]
        DeepLearning --> BiVAE["BiVAE"]
        DeepLearning --> DeepRec["DeepRec Models"]
        
        Evaluation --> RatingMetrics["Rating Metrics"]
        Evaluation --> RankingMetrics["Ranking Metrics"]
        Evaluation --> DiversityMetrics["Diversity Metrics"]
        
        Tuning --> ModelSelection["Model Selection"]
        Tuning --> HyperparamTuning["Hyperparameter Tuning"]
        Tuning --> NNI["NNI Integration"]
        
        Utils --> GeneralUtils["General Utilities"]
        Utils --> NotebookUtils["Notebook Utilities"]
        Utils --> Timer["Timer"]
        Utils --> GPU["GPU Utilities"]
    end
```

Sources: [README.md:37-38](), [README.md:81-118]()

## Examples Organization

The `examples` directory contains Jupyter notebooks demonstrating the use of various recommendation algorithms and utilities:

```mermaid
graph TD
    subgraph "Examples Structure"
        Examples["examples/"] --> QuickStart["00_quick_start/"]
        Examples --> PrepareData["01_prepare_data/"]
        Examples --> ModelBuilding["02_model/"]
        Examples --> Evaluate["03_evaluate/"]
        Examples --> ModelSelect["04_model_select_and_optimize/"]
        Examples --> Operationalize["05_operationalize/"]
        Examples --> Benchmarks["06_benchmarks/"]
        
        ModelBuilding --> CollabFiltering["collaborative_filtering/"]
        ModelBuilding --> ContentFiltering["content_based_filtering/"]
        
        QuickStart --> ALS_QS["als_movielens.ipynb"]
        QuickStart --> SAR_QS["sar_movielens.ipynb"]
        QuickStart --> NCF_QS["ncf_movielens.ipynb"]
        QuickStart --> DKN_QS["dkn_MIND.ipynb"]
        
        PrepareData --> DataLoading["Data Loading Examples"]
        PrepareData --> DataSplitting["Data Splitting Examples"]
        
        Evaluate --> RatingMetricsEx["Rating Metrics Examples"]
        Evaluate --> RankingMetricsEx["Ranking Metrics Examples"]
        Evaluate --> DiversityMetricsEx["Diversity Metrics Examples"]
        
        Benchmarks --> MovieLens["movielens.ipynb"]
    end
```

Sources: [README.md:30-36](), [README.md:128-142]()

## Testing Framework

The repository uses a comprehensive testing framework to ensure code quality:

```mermaid
graph TD
    subgraph "Testing Structure"
        Tests["tests/"] --> Unit["unit/"]
        Tests --> Functional["functional/"]
        Tests --> Smoke["smoke/"]
        Tests --> Performance["performance/"]
        Tests --> CI["ci/"]
        Tests --> Security["security/"]
        Tests --> ResponsibleAI["responsible_ai/"]
        
        Unit --> UnitRecommenders["recommenders/"]
        Unit --> UnitExamples["examples/"]
        
        UnitRecommenders --> UnitDatasets["datasets/"]
        UnitRecommenders --> UnitModels["models/"]
        UnitRecommenders --> UnitEvaluation["evaluation/"]
        UnitRecommenders --> UnitUtils["utils/"]
        
        CI --> AzureML["azureml_tests/"]
        AzureML --> TestGroups["test_groups.py"]
        AzureML --> SubmitTests["submit_groupwise_azureml_pytest.py"]
        AzureML --> RunTests["run_groupwise_pytest.py"]
    end
```

Sources: [tests/ci/azureml_tests/test_groups.py:15-157](), [.github/workflows/azureml-unit-tests.yml:13-23]()

## CI/CD Pipeline

The repository uses GitHub Actions for continuous integration and deployment:

```mermaid
graph TD
    subgraph "CI/CD Pipeline"
        GitHub["GitHub Repository"] --> Actions["GitHub Actions"]
        
        Actions --> PRGate["PR Gate Tests"]
        Actions --> Nightly["Nightly Builds"]
        Actions --> TagPush["Tag Push"]
        
        PRGate --> UnitTests["Unit Tests"]
        
        Nightly --> CPUTests["CPU Tests"]
        Nightly --> GPUTests["GPU Tests"]
        Nightly --> SparkTests["Spark Tests"]
        
        TagPush --> ReleasePipeline["Release Pipeline"]
        
        ReleasePipeline --> RunAllTests["Run All Tests"]
        ReleasePipeline --> BuildPackage["Build Package"]
        ReleasePipeline --> CreateRelease["Create GitHub Release"]
    end
```

Sources: [.github/workflows/azureml-unit-tests.yml:7-81](), [.github/workflows/azureml-cpu-nightly.yml:6-91](), [.github/workflows/azureml-gpu-nightly.yml:6-91](), [.github/workflows/azureml-spark-nightly.yml:6-90](), [.github/workflows/azureml-release-pipeline.yml:4-69]()

## Package Installation Options

The Recommenders package can be installed with different options to suit various use cases:

```mermaid
flowchart LR
    subgraph "Installation Options"
        Install["pip install recommenders"] --> Core["Core Package"]
        
        CorePlus["pip install recommenders[...]"] --> GPU["GPU Support [gpu]"]
        CorePlus --> Spark["Spark Support [spark]"]
        CorePlus --> Dev["Development [dev]"]
        CorePlus --> All["All Features [all]"]
        CorePlus --> Experimental["Experimental Features [experimental]"]
    end
```

Sources: [README.md:44-78](), [SETUP.md:11-18]()

## Detailed Core Package Components

The following table provides a more detailed breakdown of the modules in the core package:

| Module | Description | Key Components |
|--------|-------------|----------------|
| datasets | Data loading and processing utilities | MovieLens, MIND, Criteo dataset loaders, data splitters, pandas utilities |
| models | Algorithm implementations | Collaborative filtering (ALS, SAR, NCF), content-based (DKN, LightGBM), deep learning (BiVAE, DeepRec) |
| evaluation | Evaluation metrics and utilities | Rating metrics (RMSE, MAE), ranking metrics (Precision@k, Recall@k), diversity metrics |
| tuning | Model selection and hyperparameter tuning | NNI integration, sweep utilities, model selection tools |
| utils | General utilities | Timer, notebook utilities, plot utilities, general helpers |

Sources: [README.md:38](), [README.md:81-118]()

## Algorithm Types

The repository implements a wide range of recommendation algorithms:

```mermaid
graph TD
    subgraph "Algorithm Types"
        Algorithms["Recommendation Algorithms"] --> MemoryBased["Memory-Based"]
        Algorithms --> ModelBased["Model-Based"]
        
        MemoryBased --> Neighborhood["Neighborhood Methods"]
        Neighborhood --> UserBased["User-Based"]
        Neighborhood --> ItemBased["Item-Based"]
        ItemBased --> SAR["SAR"]
        
        ModelBased --> MatrixFact["Matrix Factorization"]
        MatrixFact --> ALS["ALS"]
        MatrixFact --> SVD["SVD"]
        MatrixFact --> BPR["BPR"]
        
        ModelBased --> DeepLearning["Deep Learning"]
        DeepLearning --> NCF["Neural Collaborative Filtering"]
        DeepLearning --> GNN["Graph Neural Networks"]
        GNN --> LightGCN["LightGCN"]
        DeepLearning --> Sequential["Sequential Models"]
        Sequential --> SLiRec["SLi-Rec"]
        Sequential --> GRU4Rec["GRU4Rec"]
        DeepLearning --> KnowledgeAware["Knowledge-Aware"]
        KnowledgeAware --> DKN["DKN"]
        DeepLearning --> VAE["Variational Autoencoders"]
        VAE --> MultVAE["MultVAE"]
        
        ModelBased --> TreeBased["Tree-Based"]
        TreeBased --> LightGBM["LightGBM"]
        
        ModelBased --> Hybrid["Hybrid Methods"]
        Hybrid --> WideDeep["Wide & Deep"]
        Hybrid --> xDeepFM["xDeepFM"]
    end
```

Sources: [README.md:81-118]()

## Typical User Workflow

The typical workflow for using the Recommenders library is:

```mermaid
flowchart LR
    Install["1. Install Library"] --> PrepareData["2. Prepare Data"]
    PrepareData --> BuildModel["3. Build Model"]
    BuildModel --> TrainModel["4. Train Model"]
    TrainModel --> EvaluateModel["5. Evaluate Model"]
    EvaluateModel --> Deploy["6. Deploy Model (Optional)"]
```

Sources: [README.md:44-69]()

## Additional Components

### Contrib Directory

The `contrib` directory contains independent or incubating algorithms and utilities that may not easily fit into the core repository or need time to mature. Currently, it includes SARplus, an optimized implementation of SAR for Spark.

Sources: [README.md:122-127]()

### Scenarios Directory

The `scenarios` directory contains practical examples showing how recommendation systems can be applied to specific use cases, such as news recommendation.

Sources: [README.md:42]()

### Tools Directory

The `tools` directory contains utilities for repository management, including Docker configuration and installation scripts for different environments.

Sources: [SETUP.md:227-229]()

## Development and Testing

The repository supports development in several environments:

1. **Local Development**: Using pip with development dependencies
2. **VS Code Dev Containers**: Development in isolated Docker containers
3. **GitHub Codespaces**: Cloud-based development environment

For testing, the repository uses a mix of unit, functional, and integration tests, with the ability to run tests on different compute environments (CPU, GPU, Spark) using AzureML.

Sources: [SETUP.md:130-229](), [.github/workflows/azureml-unit-tests.yml:36-81]()

## Repository Version Control

The repository uses the following branch structure:
- `main`: Principal branch with stable code
- `staging`: Development branch where new features are integrated before merging to main

Contributors should create branches from the `staging` branch and submit pull requests back to `staging`.

Sources: [CONTRIBUTING.md:23-36]()

## Conclusion

The Recommenders repository is organized to facilitate the development, testing, and deployment of recommendation systems. The modular structure allows users to easily navigate the codebase and find the components they need for their specific use case. The comprehensive examples provide practical guidance on how to use the library, while the robust testing framework ensures code quality.

---

# Page: Algorithms

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NEWS.md](NEWS.md)
- [README.md](README.md)
- [SETUP.md](SETUP.md)
- [examples/00_quick_start/README.md](examples/00_quick_start/README.md)
- [examples/00_quick_start/sar_movielens.ipynb](examples/00_quick_start/sar_movielens.ipynb)
- [examples/00_quick_start/sar_movielens_with_azureml.ipynb](examples/00_quick_start/sar_movielens_with_azureml.ipynb)
- [examples/02_model_collaborative_filtering/baseline_deep_dive.ipynb](examples/02_model_collaborative_filtering/baseline_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/cornac_bivae_deep_dive.ipynb](examples/02_model_collaborative_filtering/cornac_bivae_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/cornac_bpr_deep_dive.ipynb](examples/02_model_collaborative_filtering/cornac_bpr_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/sar_deep_dive.ipynb](examples/02_model_collaborative_filtering/sar_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/surprise_svd_deep_dive.ipynb](examples/02_model_collaborative_filtering/surprise_svd_deep_dive.ipynb)
- [examples/02_model_content_based_filtering/vowpal_wabbit_deep_dive.ipynb](examples/02_model_content_based_filtering/vowpal_wabbit_deep_dive.ipynb)
- [examples/06_benchmarks/README.md](examples/06_benchmarks/README.md)
- [examples/06_benchmarks/benchmark_utils.py](examples/06_benchmarks/benchmark_utils.py)
- [examples/06_benchmarks/movielens.ipynb](examples/06_benchmarks/movielens.ipynb)
- [recommenders/__init__.py](recommenders/__init__.py)
- [recommenders/models/fastai/fastai_utils.py](recommenders/models/fastai/fastai_utils.py)
- [tests/smoke/examples/test_notebooks_gpu.py](tests/smoke/examples/test_notebooks_gpu.py)

</details>



This page provides an overview of the recommendation algorithms implemented in the Recommenders library. It covers various algorithm categories, their theoretical foundations, implementation details, and performance characteristics. For information about evaluating these algorithms, see [Evaluation](#3), and for examples of using them in practice, see [Examples and Notebooks](#4).

## Overview of Algorithm Categories

The Recommenders library implements a broad range of recommendation algorithms that can be categorized as follows:

```mermaid
graph TD
    A["Recommendation Algorithms"] --> B["Collaborative Filtering"]
    A --> C["Content-Based Filtering"]
    A --> D["Deep Learning Models"]
    A --> E["Hybrid Models"]
    
    B --> B1["Memory-Based"]
    B --> B2["Model-Based"]
    
    B1 --> B1a["Neighborhood Methods"]
    B1a --> B1a1["SAR"]
    
    B2 --> B2a["Matrix Factorization"]
    B2a --> B2a1["ALS"]
    B2a --> B2a2["SVD"]
    B2a --> B2a3["BPR"]
    B2a --> B2a4["LightFM"]
    
    B2 --> B2b["Neural Networks"]
    B2b --> B2b1["NCF"]
    B2b --> B2b2["FastAI"]
    B2b --> B2b3["LightGCN"]
    
    B2 --> B2c["Probabilistic Models"]
    B2c --> B2c1["RBM"]
    B2c --> B2c2["BiVAE"]
    
    B2 --> B2d["Sequential Models"]
    B2d --> B2d1["SLi-Rec"]
    B2d --> B2d2["GRU"]
    B2d --> B2d3["SASRec"]
    B2d --> B2d4["Caser"]
    
    C --> C1["TF-IDF"]
    C --> C2["Tree-Based Models"]
    C2 --> C2a["LightGBM"]
    C --> C3["Vowpal Wabbit"]
    C --> C4["Knowledge-Aware"]
    C4 --> C4a["DKN"]
    
    D --> D1["News Recommendation"]
    D1 --> D1a["NAML"]
    D1 --> D1b["NRMS"]
    D1 --> D1c["NPA"]
    D1 --> D1d["LSTUR"]
    
    D --> D2["Feature Interaction"]
    D2 --> D2a["xDeepFM"]
    D2 --> D2b["Wide & Deep"]
```

Sources: [README.md:80-118]()

## Algorithm Implementations and Code Structure

The following diagram shows the relationship between algorithm concepts and their implementation in the code repository:

```mermaid
classDiagram
    class CollaborativeFiltering {
        +recommenders.models
    }
    
    class MatrixFactorization {
        +ALS
        +SVD
        +BPR
    }
    
    class NeighborhoodMethods {
        +SAR
    }
    
    class DeepLearning {
        +NCF
        +BiVAE
        +LightGCN
    }
    
    class ContentBased {
        +DKN
        +LightGBM
        +VowpalWabbit
    }
    
    class NewsRecs {
        +NAML
        +NRMS
        +NPA
        +LSTUR
    }
    
    class AlternatingLeastSquares {
        +PySpark Implementation
        +recommenders.models.spark
    }
    
    class SingularValueDecomposition {
        +Surprise Implementation
        +recommenders.models.surprise
    }
    
    class SimpleAlgorithmForRecommendation {
        +Python Single-Node
        +recommenders.models.sar
    }
    
    class NeuralCollaborativeFiltering {
        +TensorFlow/PyTorch
        +recommenders.models.ncf
    }
    
    class LightGraphConvolutionNetwork {
        +TensorFlow
        +recommenders.models.deeprec.models.graphrec
    }
    
    CollaborativeFiltering --> MatrixFactorization
    CollaborativeFiltering --> NeighborhoodMethods
    CollaborativeFiltering --> DeepLearning
    
    MatrixFactorization --> AlternatingLeastSquares
    MatrixFactorization --> SingularValueDecomposition
    
    NeighborhoodMethods --> SimpleAlgorithmForRecommendation
    
    DeepLearning --> NeuralCollaborativeFiltering
    DeepLearning --> LightGraphConvolutionNetwork
```

Sources: [examples/06_benchmarks/movielens.ipynb:90-140](), [examples/06_benchmarks/benchmark_utils.py:10-67]()

## Collaborative Filtering Algorithms

Collaborative filtering algorithms make recommendations based on user behavior patterns without requiring additional features about users or items. These algorithms leverage collective preferences expressed through user-item interactions.

### Simple Algorithm for Recommendation (SAR)

SAR is a fast, scalable, memory-based neighborhood algorithm that generates personalized recommendations based on user transaction history. It works by:

1. Computing an item co-occurrence matrix based on user-item interactions
2. Calculating item similarity using metrics like Jaccard, lift, or count
3. Building a user affinity matrix that captures user-item relationships
4. Generating recommendations by multiplying the user affinity matrix with the item similarity matrix

Key features:
- Provides easily explainable recommendations
- Handles "cold items" and "semi-cold users"
- Supports time decay to prioritize recent interactions
- Fast training and inference

```python
# Example of SAR instantiation
model = SAR(
    col_user="userID",
    col_item="itemID",
    col_rating="rating",
    col_timestamp="timestamp",
    similarity_type="jaccard", 
    time_decay_coefficient=30, 
    timedecay_formula=True,
    normalize=True
)
```

Sources: [examples/00_quick_start/sar_movielens.ipynb:15-32](), [examples/02_model_collaborative_filtering/sar_deep_dive.ipynb:27-87]()

### Alternating Least Squares (ALS)

ALS is a matrix factorization algorithm that works by decomposing the user-item interaction matrix into low-rank user and item factor matrices. It alternates between fixing the user factors and solving for item factors, and then fixing item factors and solving for user factors.

Key features:
- Implemented using PySpark for distributed computing
- Handles sparse data efficiently
- Supports implicit feedback
- Regularization to prevent overfitting

```python
# Example of ALS parameters
als_params = {
    "rank": 10,
    "maxIter": 20,
    "implicitPrefs": False,
    "alpha": 0.1,
    "regParam": 0.05,
    "coldStartStrategy": "drop",
    "nonnegative": False,
    "userCol": "userID",
    "itemCol": "itemID",
    "ratingCol": "rating",
}
```

Sources: [examples/06_benchmarks/movielens.ipynb:266-276](), [examples/06_benchmarks/benchmark_utils.py:74-92]()

### Singular Value Decomposition (SVD)

SVD is a matrix factorization technique implemented in the Surprise library. Unlike ALS, Surprise's SVD additionally models user and item biases and uses stochastic gradient descent for optimization.

The prediction formula is:
```
r̂ui = μ + bu + bi + qiᵀpu
```

where:
- μ is the global average rating
- bu is the user bias
- bi is the item bias
- qi and pu are item and user factors

Key features:
- Models user and item biases
- Uses SGD for optimization
- Regularization to prevent overfitting
- Good for explicit feedback datasets

Sources: [examples/02_model_collaborative_filtering/surprise_svd_deep_dive.ipynb:16-60](), [examples/06_benchmarks/benchmark_utils.py:142-177]()

### Neural Collaborative Filtering (NCF)

NCF is a neural network-based approach that combines matrix factorization with multi-layer perceptrons to model user-item interactions. It can capture complex non-linear relationships that traditional matrix factorization might miss.

Key variants implemented:
- Generalized Matrix Factorization (GMF)
- Multi-Layer Perceptron (MLP)
- Neural Matrix Factorization (NeuMF)

```python
# Example of NCF parameters
ncf_params = {
    "model_type": "NeuMF",
    "n_factors": 4,
    "layer_sizes": [16, 8, 4],
    "n_epochs": 15,
    "batch_size": 1024,
    "learning_rate": 1e-3,
    "verbose": 10
}
```

Sources: [examples/06_benchmarks/movielens.ipynb:306-316](), [examples/06_benchmarks/benchmark_utils.py:253-299]()

### Bayesian Personalized Ranking (BPR)

BPR is a pairwise learning-to-rank approach designed for implicit feedback. Rather than predicting absolute ratings, it models the probability that a user prefers one item over another.

Key features:
- Optimized for ranking rather than rating prediction
- Uses a Bayesian pairwise ranking objective
- Implemented in the Cornac library
- Effective for implicit feedback scenarios

```python
# Example of BPR parameters
bpr_params = {
    "k": 200,
    "max_iter": 200,
    "learning_rate": 0.01,
    "lambda_reg": 1e-3,
    "seed": 42,
    "verbose": False
}
```

Sources: [examples/02_model_collaborative_filtering/cornac_bpr_deep_dive.ipynb:87-201](), [examples/06_benchmarks/movielens.ipynb:316-323]()

### Bilateral Variational Autoencoder (BiVAE)

BiVAE is a probabilistic generative model for collaborative filtering based on variational autoencoders. It models user-item interactions from both user and item perspectives.

Key features:
- Generative approach to collaborative filtering
- Handles both explicit and implicit feedback
- Robust to sparse data
- Implemented in the Cornac library

```python
# Example of BiVAE parameters
bivae_params = {
    "k": 100,
    "encoder_structure": [200],
    "act_fn": "tanh",
    "likelihood": "pois",
    "n_epochs": 500,
    "batch_size": 1024,
    "learning_rate": 0.001,
    "seed": 42,
    "use_gpu": True,
    "verbose": False
}
```

Sources: [examples/02_model_collaborative_filtering/cornac_bivae_deep_dive.ipynb:100-185](), [examples/06_benchmarks/movielens.ipynb:324-336]()

### Light Graph Convolution Network (LightGCN)

LightGCN is a graph neural network-based approach that simplifies graph convolution operations for collaborative filtering. It models the user-item interaction matrix as a bipartite graph and learns user and item embeddings through message passing.

Key features:
- Simplifies GCN design for recommendation
- Removes feature transformation and non-linear activation
- Captures higher-order user-item relationships
- Implemented using TensorFlow

```python
# Example of LightGCN parameters
lightgcn_param = {
    "model_type": "lightgcn",
    "n_layers": 3,
    "batch_size": 1024,
    "embed_size": 64,
    "decay": 0.0001,
    "epochs": 20,
    "learning_rate": 0.005,
    "eval_epoch": 5,
    "top_k": 10,
    "metrics": ["recall", "ndcg", "precision", "map"],
    "save_model": False,
    "MODEL_DIR": ".",
}
```

Sources: [examples/06_benchmarks/movielens.ipynb:338-351](), [examples/06_benchmarks/benchmark_utils.py:355-372]()

## Content-Based Filtering Algorithms

Content-based filtering algorithms make recommendations based on item features and user preferences, rather than relying solely on user-item interaction patterns.

### Deep Knowledge-Aware Network (DKN)

DKN is a deep learning model for news recommendation that incorporates knowledge graph information to enhance content understanding. It uses a CNN architecture to process text and entity features.

Key features:
- Integrates knowledge graph information
- Uses dual channels for words and entities
- Attention mechanism to model user interests
- Implemented using TensorFlow

Sources: [README.md:91-92]()

### LightGBM

LightGBM is a gradient boosting framework that uses tree-based learning algorithms. In recommendation systems, it can be used to predict user-item interactions based on features.

Key features:
- Efficient gradient-based optimization
- Handles numerical and categorical features
- Fast training and prediction
- Supports distributed computing

Sources: [README.md:94-95]()

### Vowpal Wabbit (VW)

Vowpal Wabbit is a fast online machine learning library that supports various algorithms for recommendation tasks. It's particularly useful for scenarios with constantly changing features.

Key features:
- Online learning capability
- Low memory footprint
- Fast training and inference
- Supports contextual bandits for exploration

Sources: [examples/02_model_content_based_filtering/vowpal_wabbit_deep_dive.ipynb:27-53]()

## Deep Learning Models for News Recommendation

The library includes several specialized deep learning models for news recommendation:

```mermaid
graph TD
    A["News Recommendation Models"] --> B["NAML"]
    A --> C["NRMS"]
    A --> D["NPA"]
    A --> E["LSTUR"]
    
    B["NAML: Neural News Recommendation with\nAttentive Multi-View Learning"] --> B1["Multi-view learning with attention"]
    
    C["NRMS: Neural News Recommendation with\nMulti-Head Self-Attention"] --> C1["Multi-head self-attention for news and user encoding"]
    
    D["NPA: Neural News Recommendation with\nPersonalized Attention"] --> D1["Personalized attention mechanism"]
    
    E["LSTUR: Neural News Recommendation with\nLong- and Short-term User Representations"] --> E1["Modeling both long and short-term user interests"]

    B1 --> F["TensorFlow Implementation"]
    C1 --> F
    D1 --> F
    E1 --> F
```

Sources: [README.md:100-104]()

## Benchmarking and Algorithm Comparison

The library provides benchmarking tools to compare algorithm performance on standard datasets. Below is a summary of performance metrics for different algorithms on the MovieLens 100k dataset:

| Algorithm | MAP | nDCG@k | Precision@k | Recall@k | RMSE | MAE | R² | Explained Variance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ALS | 0.004732 | 0.044239 | 0.048462 | 0.017796 | 0.965038 | 0.753001 | 0.255647 | 0.251648 |
| BiVAE | 0.146126 | 0.475077 | 0.411771 | 0.219145 | N/A | N/A | N/A | N/A |
| BPR | 0.132478 | 0.441997 | 0.388229 | 0.212522 | N/A | N/A | N/A | N/A |
| FastAI | 0.025503 | 0.147866 | 0.130329 | 0.053824 | 0.943084 | 0.744337 | 0.285308 | 0.287671 |
| LightGCN | 0.088526 | 0.419846 | 0.379626 | 0.144336 | N/A | N/A | N/A | N/A |
| NCF | 0.107720 | 0.396118 | 0.347296 | 0.180775 | N/A | N/A | N/A | N/A |
| SAR | 0.110591 | 0.382461 | 0.330753 | 0.176385 | 1.253805 | 1.048484 | -0.569363 | 0.030474 |
| SVD | 0.012873 | 0.095930 | 0.091198 | 0.032783 | 0.938681 | 0.742690 | 0.291967 | 0.291971 |

The evaluation metrics include:
- Rating metrics: RMSE, MAE, R², Explained Variance
- Ranking metrics: MAP, nDCG@k, Precision@k, Recall@k

```mermaid
classDiagram
    class EvaluationModule {
        +recommenders.evaluation
    }
    
    class PythonMetrics {
        +recommenders.evaluation.python_evaluation
        +rmse()
        +mae()
        +rsquared()
        +map_at_k()
        +ndcg_at_k()
        +precision_at_k()
        +recall_at_k()
    }
    
    class SparkMetrics {
        +recommenders.evaluation.spark_evaluation
        +SparkRatingEvaluation
        +SparkRankingEvaluation
    }
    
    EvaluationModule --> PythonMetrics
    EvaluationModule --> SparkMetrics
```

Sources: [README.md:130-142](), [examples/06_benchmarks/movielens.ipynb:375-466]()

## Algorithm Selection Guide

When selecting an algorithm for a specific recommendation task, consider:

1. **Data characteristics**:
   - For sparse data: ALS, SAR, BiVAE
   - For dense data: SVD, LightGBM, NCF

2. **Feedback type**:
   - Explicit feedback (ratings): ALS, SVD, FastAI
   - Implicit feedback (clicks, views): BPR, NCF, SAR, LightGCN

3. **Computational resources**:
   - Limited resources: SAR, SVD, VW
   - Distributed computing: ALS, LightGBM
   - GPU acceleration: NCF, BiVAE, LightGCN

4. **Domain-specific needs**:
   - News recommendation: DKN, NAML, NRMS, NPA, LSTUR
   - E-commerce: SAR, ALS, xDeepFM
   - Movie/product recommendation: NCF, LightGCN, SVD

5. **Explainability requirements**:
   - High explainability: SAR, LightGBM
   - Lower explainability: Deep learning models (NCF, BiVAE)

Sources: [examples/06_benchmarks/README.md:3-14](), [examples/00_quick_start/README.md:3-42]()

## Contributing New Algorithms

To contribute new algorithms to the repository, consider the following guidelines:

1. Don't add algorithms that are already implemented unless you're providing a more optimal implementation or migrating from TensorFlow to PyTorch
2. Prioritize minimal code over adding full libraries
3. Include a notebook demonstrating how to use the model
4. Add appropriate unit tests and functional tests
5. Consider adding both CPU and PySpark versions for metrics

For more detailed contribution guidelines, see the [Contribution Guidelines document](#5.3).

Sources: [CONTRIBUTING.md:47-72]()

---

# Page: Collaborative Filtering

# Collaborative Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/00_quick_start/als_movielens.ipynb](examples/00_quick_start/als_movielens.ipynb)
- [examples/00_quick_start/sar_movielens.ipynb](examples/00_quick_start/sar_movielens.ipynb)
- [examples/00_quick_start/sar_movielens_with_azureml.ipynb](examples/00_quick_start/sar_movielens_with_azureml.ipynb)
- [examples/02_model_collaborative_filtering/als_deep_dive.ipynb](examples/02_model_collaborative_filtering/als_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/baseline_deep_dive.ipynb](examples/02_model_collaborative_filtering/baseline_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/cornac_bivae_deep_dive.ipynb](examples/02_model_collaborative_filtering/cornac_bivae_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/cornac_bpr_deep_dive.ipynb](examples/02_model_collaborative_filtering/cornac_bpr_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/sar_deep_dive.ipynb](examples/02_model_collaborative_filtering/sar_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/surprise_svd_deep_dive.ipynb](examples/02_model_collaborative_filtering/surprise_svd_deep_dive.ipynb)
- [examples/02_model_content_based_filtering/mmlspark_lightgbm_criteo.ipynb](examples/02_model_content_based_filtering/mmlspark_lightgbm_criteo.ipynb)
- [examples/02_model_content_based_filtering/vowpal_wabbit_deep_dive.ipynb](examples/02_model_content_based_filtering/vowpal_wabbit_deep_dive.ipynb)
- [examples/03_evaluate/als_movielens_diversity_metrics.ipynb](examples/03_evaluate/als_movielens_diversity_metrics.ipynb)
- [examples/05_operationalize/als_movie_o16n.ipynb](examples/05_operationalize/als_movie_o16n.ipynb)
- [examples/06_benchmarks/README.md](examples/06_benchmarks/README.md)
- [examples/06_benchmarks/benchmark_utils.py](examples/06_benchmarks/benchmark_utils.py)
- [examples/06_benchmarks/movielens.ipynb](examples/06_benchmarks/movielens.ipynb)
- [recommenders/datasets/covid_utils.py](recommenders/datasets/covid_utils.py)
- [recommenders/datasets/criteo.py](recommenders/datasets/criteo.py)
- [recommenders/models/deeprec/models/base_model.py](recommenders/models/deeprec/models/base_model.py)
- [recommenders/models/deeprec/models/dkn.py](recommenders/models/deeprec/models/dkn.py)
- [recommenders/models/deeprec/models/graphrec/lightgcn.py](recommenders/models/deeprec/models/graphrec/lightgcn.py)
- [recommenders/models/deeprec/models/sequential/sequential_base_model.py](recommenders/models/deeprec/models/sequential/sequential_base_model.py)
- [recommenders/models/deeprec/models/sequential/sli_rec.py](recommenders/models/deeprec/models/sequential/sli_rec.py)
- [recommenders/models/deeprec/models/sequential/sum.py](recommenders/models/deeprec/models/sequential/sum.py)
- [recommenders/models/deeprec/models/sequential/sum_cells.py](recommenders/models/deeprec/models/sequential/sum_cells.py)
- [recommenders/models/deeprec/models/xDeepFM.py](recommenders/models/deeprec/models/xDeepFM.py)
- [recommenders/models/fastai/fastai_utils.py](recommenders/models/fastai/fastai_utils.py)
- [recommenders/models/lightfm/lightfm_utils.py](recommenders/models/lightfm/lightfm_utils.py)
- [recommenders/models/tfidf/tfidf_utils.py](recommenders/models/tfidf/tfidf_utils.py)
- [recommenders/models/vae/multinomial_vae.py](recommenders/models/vae/multinomial_vae.py)
- [recommenders/models/vae/standard_vae.py](recommenders/models/vae/standard_vae.py)
- [recommenders/tuning/nni/nni_utils.py](recommenders/tuning/nni/nni_utils.py)
- [recommenders/utils/notebook_memory_management.py](recommenders/utils/notebook_memory_management.py)
- [recommenders/utils/spark_utils.py](recommenders/utils/spark_utils.py)
- [tests/smoke/examples/test_notebooks_gpu.py](tests/smoke/examples/test_notebooks_gpu.py)
- [tools/databricks_install.py](tools/databricks_install.py)

</details>



Collaborative Filtering is a core recommendation technique implemented in the Recommenders library that makes suggestions based on user-item interaction patterns. Unlike content-based filtering, collaborative filtering doesn't require item or user features, relying instead on the collective behavior of users to find similarities and make recommendations.

This page covers the collaborative filtering algorithms available in the library, their implementations, key characteristics, and usage patterns. For content-based approaches, see [Content-Based Filtering](#2.2).

## Overview

Collaborative filtering works by identifying patterns in user-item interactions (such as ratings, views, or purchases) to make recommendations. The basic premise is that users who agreed in the past will likely agree in the future, and users tend to like items similar to ones they've already liked.

```mermaid
flowchart TD
    subgraph "Collaborative Filtering Approaches"
        CF["Collaborative Filtering"] --> Memory["Memory-Based Methods"]
        CF --> Model["Model-Based Methods"]
        
        Memory --> UserBased["User-Based"]
        Memory --> ItemBased["Item-Based"]
        ItemBased --> SAR["SAR"]
        
        Model --> MF["Matrix Factorization"]
        Model --> DL["Deep Learning"]
        
        MF --> ALS["ALS"]
        MF --> SVD["SVD"]
        MF --> BPR["BPR"]
        
        DL --> NCF["NCF"]
        DL --> GNN["Graph Neural Networks"]
        DL --> VAE["Variational Autoencoders"]
        
        GNN --> LightGCN["LightGCN"]
        VAE --> BiVAE["BiVAE"]
    end
```

Sources: [examples/06_benchmarks/movielens.ipynb:16-43](). [examples/02_model_collaborative_filtering/sar_deep_dive.ipynb:27-88]().

### Types of Collaborative Filtering Algorithms

The library supports two main approaches to collaborative filtering:

1. **Memory-Based Methods**: Use the entire user-item interaction matrix to calculate similarities directly
   - **SAR (Simple Algorithm for Recommendation)**: Neighborhood-based approach using item co-occurrence patterns

2. **Model-Based Methods**: Learn a compact model from user-item interactions
   - **Matrix Factorization**: Decompose the user-item matrix into latent factors
     - **ALS (Alternating Least Squares)**: Distributed matrix factorization using alternating optimization
     - **SVD (Singular Value Decomposition)**: Matrix factorization with user/item biases
     - **BPR (Bayesian Personalized Ranking)**: Optimization for implicit feedback ranking
   - **Deep Learning**: Neural network approaches
     - **NCF (Neural Collaborative Filtering)**: Neural networks for collaborative filtering
     - **LightGCN**: Graph neural network for recommendation
     - **BiVAE**: Bi-Variational Autoencoder for recommendation

## Memory-Based Methods

Memory-based methods directly use the user-item interaction matrix to calculate similarities and make recommendations. These methods are typically easier to implement and provide more explainable recommendations.

### SAR (Simple Algorithm for Recommendation)

SAR is a fast, scalable algorithm for personalized recommendations based on user transaction history. It produces easily explainable recommendations and can handle "cold item" and "semi-cold user" scenarios.

```mermaid
flowchart TD
    subgraph "SAR Algorithm"
        direction TB
        Data["User-Item Interactions"] --> Cooccurrence["Item Co-occurrence Matrix"]
        Cooccurrence --> Similarity["Item Similarity Matrix"]
        Data --> Affinity["User-Item Affinity Matrix"]
        Similarity & Affinity --> Multiply["Matrix Multiplication"]
        Multiply --> Recommendations["Recommendation Scores"]
        Recommendations --> TopK["Top-K Recommendations"]
    end
```

Sources: [examples/00_quick_start/sar_movielens.ipynb:16-32](). [examples/02_model_collaborative_filtering/sar_deep_dive.ipynb:16-45]().

SAR works by:
1. Computing an **item-to-item co-occurrence matrix** (how often items appear together in user histories)
2. Transforming this into a **similarity matrix** using methods like Jaccard similarity
3. Computing a **user-item affinity matrix** that captures user preferences
4. Multiplying the affinity and similarity matrices to generate recommendation scores

Key features:
- High accuracy with simple training
- Fast scoring through matrix multiplication
- Support for time decay (recency weighting)
- Various similarity metrics (Jaccard, lift, counts)

Sample usage:

```python
from recommenders.models.sar import SAR

# Initialize model
model = SAR(
    col_user="userID",
    col_item="itemID",
    col_rating="rating",
    col_timestamp="timestamp",
    similarity_type="jaccard", 
    time_decay_coefficient=30,
    timedecay_formula=True
)

# Train model
model.fit(train_df)

# Get recommendations
recommendations = model.recommend_k_items(test_df, top_k=10, remove_seen=True)
```

Sources: [examples/00_quick_start/sar_movielens.ipynb:322-331](). [examples/02_model_collaborative_filtering/sar_deep_dive.ipynb:140-163]().

## Model-Based Methods

Model-based methods learn a compact model from user-item interactions, which can then be used to make predictions. These methods are often more scalable and can handle larger datasets.

### Matrix Factorization

Matrix factorization methods decompose the user-item interaction matrix into lower-dimensional latent factor matrices that capture the underlying patterns in the data.

```mermaid
flowchart LR
    subgraph "Matrix Factorization"
        direction LR
        UserItemMatrix["User-Item Matrix
        R (n×m)"] --> Decomposition["Matrix Factorization"]
        Decomposition --> UserFactors["User Factors
        P (n×k)"]
        Decomposition --> ItemFactors["Item Factors
        Q (m×k)"]
        UserFactors & ItemFactors --> Prediction["Prediction
        R̂ = P·QT"]
    end
```

Sources: [examples/02_model_collaborative_filtering/als_deep_dive.ipynb:32-47](). [examples/06_benchmarks/movielens.ipynb:18-25]().

#### ALS (Alternating Least Squares)

ALS is a matrix factorization algorithm implemented in PySpark, specifically designed for large-scale distributed datasets.

The algorithm alternates between fixing the user factors and learning the item factors, and vice versa, which makes each step a convex optimization problem that can be solved efficiently.

Key features:
- Support for both explicit ratings and implicit feedback
- Distributed computation for scalability
- Regularization to prevent overfitting
- Configurable parameters for model tuning

Sample usage:

```python
from pyspark.ml.recommendation import ALS

# Initialize the ALS model
als = ALS(
    rank=10,
    maxIter=15,
    implicitPrefs=False,
    regParam=0.05,
    coldStartStrategy='drop',
    nonnegative=False,
    userCol="UserId",
    itemCol="MovieId",
    ratingCol="Rating"
)

# Train the model
model = als.fit(train_df)

# Make predictions
predictions = model.transform(test_df)
```

Sources: [examples/00_quick_start/als_movielens.ipynb:254-267](). [examples/06_benchmarks/movielens.ipynb:266-276]().

#### SVD (Singular Value Decomposition)

SVD is implemented using the Surprise library and extends basic matrix factorization by modeling user and item biases.

Key features:
- Models user and item biases explicitly
- Optimized using stochastic gradient descent
- Support for explicit rating prediction
- Regularization parameters to prevent overfitting

Sample usage:

```python
from surprise import SVD
from recommenders.models.surprise.surprise_utils import predict, compute_ranking_predictions

# Initialize the SVD model
model = SVD(
    n_factors=150,
    n_epochs=15,
    lr_all=0.005,
    reg_all=0.02
)

# Train the model
model.fit(trainset)

# Make rating predictions
predictions = predict(model, test_df, usercol='userID', itemcol='itemID')

# Get top-k recommendations
recommendations = compute_ranking_predictions(model, train_df, usercol='userID', itemcol='itemID')
```

Sources: [examples/06_benchmarks/movielens.ipynb:289-296](). [examples/02_model_collaborative_filtering/surprise_svd_deep_dive.ipynb:20-31]().

#### BPR (Bayesian Personalized Ranking)

BPR is implemented using the Cornac library and is specifically designed for implicit feedback scenarios where the goal is to rank items rather than predict ratings.

Key features:
- Optimized for ranking performance with implicit feedback
- Uses a different optimization criterion focused on pairwise ranking
- Efficient stochastic gradient descent implementation

Sample usage:

```python
import cornac
from recommenders.models.cornac.cornac_utils import predict_ranking

# Initialize the BPR model
model = cornac.models.BPR(
    k=200,
    max_iter=200,
    learning_rate=0.01,
    lambda_reg=1e-3,
    seed=42
)

# Train the model
model.fit(train_data)

# Get top-k recommendations
recommendations = predict_ranking(model, train_df, usercol='userID', itemcol='itemID')
```

Sources: [examples/06_benchmarks/movielens.ipynb:316-323](). [examples/02_model_collaborative_filtering/cornac_bpr_deep_dive.ipynb:78-114]().

### Deep Learning Methods

Deep learning approaches use neural networks to model complex patterns in user-item interactions that may not be captured by traditional matrix factorization methods.

#### NCF (Neural Collaborative Filtering)

NCF is a deep learning approach that generalizes matrix factorization using neural networks to model non-linear user-item interactions.

```mermaid
flowchart TB
    subgraph "Neural Collaborative Filtering"
        direction TB
        UserEmb["User Embedding"] --> MLP["Multi-Layer Perceptron"]
        ItemEmb["Item Embedding"] --> MLP
        UserEmb2["User Embedding"] --> GMF["Generalized Matrix Factorization"]
        ItemEmb2["Item Embedding"] --> GMF
        MLP --> Concat["Concatenation Layer"]
        GMF --> Concat
        Concat --> Output["Output Layer"]
        Output --> Prediction["Predicted Rating/Score"]
    end
```

Sources: [examples/06_benchmarks/movielens.ipynb:306-314]().

Key features:
- Combines generalized matrix factorization and neural networks
- Can capture complex non-linear relationships
- Multiple model variants (e.g., NeuMF)
- Support for implicit feedback

Sample usage:

```python
from recommenders.models.ncf.ncf_singlenode import NCF

# Initialize the NCF model
model = NCF(
    n_users=n_users,
    n_items=n_items,
    model_type="NeuMF",
    n_factors=4,
    layer_sizes=[16, 8, 4],
    n_epochs=15,
    batch_size=1024,
    learning_rate=1e-3
)

# Train the model
model.fit(train_data)

# Get recommendations
recommendations = model.predict(user_ids, item_ids, is_list=True)
```

Sources: [examples/06_benchmarks/movielens.ipynb:306-314]().

#### LightGCN (Light Graph Convolutional Network)

LightGCN is a simplified graph neural network approach specifically designed for recommendation tasks. It leverages the user-item interaction graph to learn user and item embeddings.

```mermaid
flowchart TB
    subgraph "LightGCN"
        direction TB
        Interactions["User-Item Interactions"] --> Graph["User-Item Graph"]
        Graph --> EmbInit["Initial Embeddings"]
        EmbInit --> GNNLayers["Graph Convolutional Layers"]
        GNNLayers --> FinalEmb["Final Embeddings"]
        FinalEmb --> UserEmb["User Embeddings"]
        FinalEmb --> ItemEmb["Item Embeddings"]
        UserEmb & ItemEmb --> InnerProduct["Inner Product"]
        InnerProduct --> Predictions["Recommendation Scores"]
    end
```

Sources: [recommenders/models/deeprec/models/graphrec/lightgcn.py:21-141]().

Key features:
- Simplified GCN architecture without feature transformation and non-linear activation
- Effective message passing on the user-item interaction graph
- Layer combination mechanism for better embeddings
- Efficient computation and strong performance

Sample usage:

```python
from recommenders.models.deeprec.models.graphrec.lightgcn import LightGCN
from recommenders.models.deeprec.DataModel.ImplicitCF import ImplicitCF

# Prepare data
data = ImplicitCF(train=train_df, test=test_df)

# Initialize and train the model
model = LightGCN(hparams, data)
model.fit()

# Get recommendations
recommendations = model.recommend_k_items(test_df, top_k=10, remove_seen=True)
```

Sources: [examples/06_benchmarks/movielens.ipynb:338-351](). [recommenders/models/deeprec/models/graphrec/lightgcn.py:164-263]().

#### BiVAE (Bi-Variational Autoencoder)

BiVAE is a collaborative filtering approach that uses variational autoencoders to model the distribution of user-item interactions.

Key features:
- Probabilistic generative model approach
- Can handle highly sparse data effectively
- Learns robust latent representations
- Support for various likelihood functions

Sample usage:

```python
import cornac
from recommenders.models.cornac.cornac_utils import predict_ranking

# Initialize the BiVAE model
model = cornac.models.BiVAECF(
    k=100,
    encoder_structure=[200],
    act_fn="tanh",
    likelihood="pois",
    n_epochs=500,
    batch_size=1024,
    learning_rate=0.001,
    seed=42,
    use_gpu=True
)

# Train the model
model.fit(train_data)

# Get recommendations
recommendations = predict_ranking(model, train_df, usercol='userID', itemcol='itemID')
```

Sources: [examples/06_benchmarks/movielens.ipynb:326-336](). [examples/02_model_collaborative_filtering/cornac_bivae_deep_dive.ipynb]().

## Evaluation and Benchmarking

The Recommenders library provides comprehensive utilities for evaluating and benchmarking collaborative filtering algorithms.

### Evaluation Metrics

Two main types of metrics are supported:

1. **Rating Metrics**: For evaluating explicit rating prediction
   - RMSE (Root Mean Square Error)
   - MAE (Mean Absolute Error)
   - R-squared
   - Explained Variance

2. **Ranking Metrics**: For evaluating recommendation ranking
   - Precision@k
   - Recall@k
   - NDCG@k (Normalized Discounted Cumulative Gain)
   - MAP@k (Mean Average Precision)

3. **Diversity Metrics**: For evaluating recommendation diversity
   - Catalog Coverage
   - Distributional Coverage
   - Novelty
   - Serendipity

```mermaid
flowchart TB
    subgraph "Evaluation and Benchmarking Framework"
        direction TB
        Models["Collaborative Filtering Models"] --> Evaluation["Evaluation"]
        Evaluation --> Rating["Rating Metrics"]
        Evaluation --> Ranking["Ranking Metrics"]
        Evaluation --> Diversity["Diversity Metrics"]
        
        Rating --> RMSE["RMSE"]
        Rating --> MAE["MAE"]
        Rating --> R2["R-squared"]
        Rating --> EV["Explained Variance"]
        
        Ranking --> Precision["Precision@k"]
        Ranking --> Recall["Recall@k"]
        Ranking --> NDCG["NDCG@k"]
        Ranking --> MAP["MAP@k"]
        
        Diversity --> Coverage["Catalog Coverage"]
        Diversity --> DistCoverage["Distributional Coverage"]
        Diversity --> Novelty["Novelty"]
        Diversity --> Serendipity["Serendipity"]
        
        Models --> Time["Time Performance"]
        Time --> TrainTime["Training Time"]
        Time --> PredTime["Prediction Time"]
    end
```

Sources: [examples/06_benchmarks/movielens.ipynb:46-61](). [examples/03_evaluate/als_movielens_diversity_metrics.ipynb:16-44]().

### Benchmarking Utilities

The library provides utilities for benchmarking different collaborative filtering algorithms in a standardized way:

```python
# Example of using benchmarking utilities
from benchmark_utils import (
    prepare_training_als, train_als, predict_als, recommend_k_als,
    rating_metrics_pyspark, ranking_metrics_pyspark
)

# Prepare data
train_data = prepare_training_als(train_df, test_df)

# Train model
model, train_time = train_als(als_params, train_data)

# Make predictions
predictions, predict_time = predict_als(model, test_df)

# Get recommendations
recommendations, recommend_time = recommend_k_als(model, test_df, train_df)

# Evaluate rating metrics
rating_results = rating_metrics_pyspark(test_df, predictions)

# Evaluate ranking metrics
ranking_results = ranking_metrics_pyspark(test_df, recommendations, k=10)
```

Sources: [examples/06_benchmarks/benchmark_utils.py:74-139](). [examples/06_benchmarks/movielens.ipynb:400-466]().

## Integration with Other Components

Collaborative filtering algorithms in the Recommenders library are designed to integrate seamlessly with other components such as data loading, preprocessing, and evaluation.

```mermaid
flowchart LR
    subgraph "Recommendation Pipeline"
        direction LR
        DataLoad["Data Loading
        recommenders.datasets"] --> DataPrep["Data Preparation
        python_splitters"]
        DataPrep --> Training["Model Training
        CF Algorithms"]
        Training --> Prediction["Prediction/Recommendation"]
        Prediction --> Evaluation["Evaluation
        python_evaluation"]
    end
```

Sources: [examples/00_quick_start/sar_movielens.ipynb:223-249](). [examples/06_benchmarks/movielens.ipynb:223-249]().

### Data Loading and Preprocessing

Collaborative filtering models typically require user-item interaction data, which can be loaded using the library's data utilities:

```python
from recommenders.datasets import movielens
from recommenders.datasets.python_splitters import python_stratified_split

# Load the MovieLens dataset
data = movielens.load_pandas_df(size="100k")

# Split into train and test sets
train, test = python_stratified_split(data, ratio=0.75, col_user="userID", col_item="itemID")
```

Sources: [examples/00_quick_start/sar_movielens.ipynb:223-249]().

### Model Training and Evaluation Pipeline

The library supports a consistent workflow for training and evaluating collaborative filtering models:

1. Load and preprocess data
2. Split data into training and test sets
3. Train the model on the training set
4. Generate recommendations for the test set
5. Evaluate using appropriate metrics

Example of a complete pipeline:

```python
# 1. Load and preprocess data
data = movielens.load_pandas_df(size="100k")

# 2. Split data
train, test = python_stratified_split(data, ratio=0.75)

# 3. Train model
model = SAR(col_user="userID", col_item="itemID", col_rating="rating")
model.fit(train)

# 4. Generate recommendations
recommendations = model.recommend_k_items(test, top_k=10, remove_seen=True)

# 5. Evaluate
eval_map = map_at_k(test, recommendations, k=10)
eval_ndcg = ndcg_at_k(test, recommendations, k=10)
eval_precision = precision_at_k(test, recommendations, k=10)
eval_recall = recall_at_k(test, recommendations, k=10)
```

Sources: [examples/00_quick_start/sar_movielens.ipynb:303-332](). [examples/06_benchmarks/movielens.ipynb:742-757]().

## Summary

Collaborative filtering is a core technique in the Recommenders library, offering a range of algorithms from simple memory-based approaches to advanced deep learning methods. The library provides comprehensive support for training, evaluating, and comparing different collaborative filtering algorithms, enabling users to build and deploy effective recommendation systems.

Sources: [examples/06_benchmarks/movielens.ipynb:16-43](). [examples/00_quick_start/sar_movielens.ipynb:16-32]().

---

# Page: Content-Based Filtering

# Content-Based Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/00_quick_start/README.md](examples/00_quick_start/README.md)
- [examples/00_quick_start/dkn_MIND.ipynb](examples/00_quick_start/dkn_MIND.ipynb)
- [examples/00_quick_start/fastai_movielens.ipynb](examples/00_quick_start/fastai_movielens.ipynb)
- [examples/00_quick_start/lightgbm_tinycriteo.ipynb](examples/00_quick_start/lightgbm_tinycriteo.ipynb)
- [examples/00_quick_start/lstur_MIND.ipynb](examples/00_quick_start/lstur_MIND.ipynb)
- [examples/00_quick_start/naml_MIND.ipynb](examples/00_quick_start/naml_MIND.ipynb)
- [examples/00_quick_start/npa_MIND.ipynb](examples/00_quick_start/npa_MIND.ipynb)
- [examples/00_quick_start/nrms_MIND.ipynb](examples/00_quick_start/nrms_MIND.ipynb)
- [examples/00_quick_start/rlrmc_movielens.ipynb](examples/00_quick_start/rlrmc_movielens.ipynb)
- [examples/00_quick_start/sequential_recsys_amazondataset.ipynb](examples/00_quick_start/sequential_recsys_amazondataset.ipynb)
- [examples/00_quick_start/tfidf_covid.ipynb](examples/00_quick_start/tfidf_covid.ipynb)
- [examples/00_quick_start/wide_deep_movielens.ipynb](examples/00_quick_start/wide_deep_movielens.ipynb)
- [examples/00_quick_start/xdeepfm_criteo.ipynb](examples/00_quick_start/xdeepfm_criteo.ipynb)
- [examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb](examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb)
- [examples/02_model_content_based_filtering/dkn_deep_dive.ipynb](examples/02_model_content_based_filtering/dkn_deep_dive.ipynb)
- [recommenders/datasets/covid_utils.py](recommenders/datasets/covid_utils.py)
- [recommenders/datasets/criteo.py](recommenders/datasets/criteo.py)
- [recommenders/models/deeprec/models/base_model.py](recommenders/models/deeprec/models/base_model.py)
- [recommenders/models/deeprec/models/dkn.py](recommenders/models/deeprec/models/dkn.py)
- [recommenders/models/deeprec/models/graphrec/lightgcn.py](recommenders/models/deeprec/models/graphrec/lightgcn.py)
- [recommenders/models/deeprec/models/sequential/sequential_base_model.py](recommenders/models/deeprec/models/sequential/sequential_base_model.py)
- [recommenders/models/deeprec/models/sequential/sli_rec.py](recommenders/models/deeprec/models/sequential/sli_rec.py)
- [recommenders/models/deeprec/models/sequential/sum.py](recommenders/models/deeprec/models/sequential/sum.py)
- [recommenders/models/deeprec/models/sequential/sum_cells.py](recommenders/models/deeprec/models/sequential/sum_cells.py)
- [recommenders/models/deeprec/models/xDeepFM.py](recommenders/models/deeprec/models/xDeepFM.py)
- [recommenders/models/lightfm/lightfm_utils.py](recommenders/models/lightfm/lightfm_utils.py)
- [recommenders/models/tfidf/tfidf_utils.py](recommenders/models/tfidf/tfidf_utils.py)
- [recommenders/models/vae/multinomial_vae.py](recommenders/models/vae/multinomial_vae.py)
- [recommenders/models/vae/standard_vae.py](recommenders/models/vae/standard_vae.py)
- [recommenders/tuning/nni/nni_utils.py](recommenders/tuning/nni/nni_utils.py)
- [recommenders/utils/notebook_memory_management.py](recommenders/utils/notebook_memory_management.py)
- [tools/databricks_install.py](tools/databricks_install.py)

</details>



This page provides an overview of the content-based filtering algorithms implemented in the Recommenders library. Content-based filtering is a recommendation approach that uses the characteristics of items and user preferences to make recommendations. Unlike collaborative filtering (see [Collaborative Filtering](#2.1)), which relies on patterns of user-item interactions, content-based filtering leverages features of the items themselves to find similarities and make personalized recommendations.

## Table of Contents
- [Overview of Content-Based Filtering](#overview-of-content-based-filtering)
- [TF-IDF Recommender](#tf-idf-recommender)
- [Deep Knowledge-Aware Network (DKN)](#deep-knowledge-aware-network-dkn)
- [LightGBM for Content-Based Filtering](#lightgbm-for-content-based-filtering)
- [Other Content-Based Models](#other-content-based-models)

## Overview of Content-Based Filtering

Content-based filtering recommends items by comparing the content of items with a user profile. The content of each item is represented as a set of descriptors or terms, typically the words that occur in a document. The user profile is represented with the same terms and built up by analyzing the content of items that have been seen by the user.

```mermaid
flowchart TD
    subgraph "Content-Based Filtering Approaches"
        A["Item Features"] --> B["Feature Extraction"]
        B --> C["Item Representation"]
        
        D["User Preferences"] --> E["User Profile Creation"]
        
        C --> F["Similarity Calculation"]
        E --> F
        
        F --> G["Ranked Recommendations"]
    end
```

In the Recommenders library, content-based filtering is implemented through several approaches:

1. **Text-based Models**: TF-IDF, DKN (Deep Knowledge-Aware Network)
2. **Tree-based Models**: LightGBM
3. **Other Content-Based Models**: Various news recommendation models (NAML, NRMS, LSTUR, NPA)

Sources: [recommenders/models/tfidf/tfidf_utils.py](), [examples/02_model_content_based_filtering/dkn_deep_dive.ipynb]()

## TF-IDF Recommender

TF-IDF (Term Frequency-Inverse Document Frequency) is a statistical measure used to evaluate the importance of a word in a document relative to a collection of documents. In the Recommenders library, the TF-IDF approach is implemented in the `TfidfRecommender` class.

```mermaid
flowchart TD
    subgraph "TF-IDF Recommender Workflow"
        A["Input Text Data"] --> B["Text Cleaning"]
        B --> C["Text Tokenization"]
        C --> D["TF-IDF Vectorization"]
        D --> E["Cosine Similarity Calculation"]
        E --> F["Recommendation Generation"]
    end
```

The `TfidfRecommender` class provides methods for:

1. **Text Cleaning**: Removing HTML tags, symbols, and punctuation from text
2. **Text Tokenization**: Converting text into tokens with various methods (none, NLTK, BERT, sciBERT)
3. **TF-IDF Computation**: Creating vector representations of documents
4. **Similarity Calculation**: Computing similarity between item vectors
5. **Recommendation Generation**: Producing recommendations based on content similarity

### Implementation

The TF-IDF recommender is implemented in `TfidfRecommender` class with the following key components:

```python
class TfidfRecommender:
    """Term Frequency - Inverse Document Frequency (TF-IDF) Recommender

    This class provides content-based recommendations using TF-IDF vectorization in combination with cosine similarity.
    """
    
    def __init__(self, id_col, tokenization_method="scibert"):
        # Initialize model parameters
        
    def clean_dataframe(self, df, cols_to_clean, new_col_name="cleaned_text"):
        # Clean text columns in the dataframe
        
    def tokenize_text(self, df_clean, text_col="cleaned_text", ngram_range=(1, 3), min_df=0.0):
        # Tokenize the cleaned text
        
    def fit(self, df, text_col="cleaned_text"):
        # Fit the TF-IDF model
        
    def recommend_items(self, item_ids, top_n=10):
        # Generate recommendations for items
```

The TF-IDF recommender supports multiple tokenization methods:
- `none`: No tokenization
- `nltk`: NLTK stemming-based tokenization
- `bert`: BERT tokenizer
- `scibert`: Scientific domain-specific BERT tokenizer

Sources: [recommenders/models/tfidf/tfidf_utils.py:17-318]()

## Deep Knowledge-Aware Network (DKN)

DKN is a deep learning model which incorporates information from a knowledge graph for better news recommendation. It uses a CNN framework, named KCNN, to combine entity embedding with word embedding and generate a final embedding vector for a news article. Click-Through Rate (CTR) prediction is made via an attention-based neural scorer.

```mermaid
flowchart TD
    subgraph "DKN Architecture"
        A["Candidate News Title"] --> K["Knowledge-aware CNN (KCNN)"]
        B["User's Historical Clicked News Titles"] --> K
        
        K --> C["Candidate News Embedding"]
        K --> D["User Clicked News Embeddings"]
        
        D --> E["Attention Network"]
        E --> F["User Embedding"]
        
        C --> G["Concatenation"]
        F --> G
        
        G --> H["DNN Layers"]
        H --> I["Click Probability"]
    end
```

### Key Properties of DKN

1. **Content-Based Approach**: DKN is a content-based deep model for CTR prediction rather than traditional ID-based collaborative filtering.
2. **Knowledge Graph Integration**: It makes use of knowledge entities and common sense in news content via joint learning from semantic-level and knowledge-level representations.
3. **Attention Mechanism**: DKN uses an attention module to dynamically calculate a user's aggregated historical representation.

### Data Format and Requirements

DKN requires specific formatted data:
- **Training/validation/test files**: Each line represents an instance with format `[label] [userid] [CandidateNews]%[impressionid]`
- **User history file**: Each line represents a user's click history with format `[Userid] [newsid1,newsid2...]`
- **Document feature file**: Contains word and entity features for news articles
- **Embedding files**: Word embedding, entity embedding, and context embedding files

### Implementation

The DKN model is implemented using TensorFlow and can be created with:

```python
from recommenders.models.deeprec.models.dkn import DKN
from recommenders.models.deeprec.io.dkn_iterator import DKNTextIterator
from recommenders.models.deeprec.deeprec_utils import prepare_hparams

# Prepare hyperparameters
hparams = prepare_hparams(yaml_file,
                          news_feature_file=news_feature_file,
                          user_history_file=user_history_file,
                          wordEmb_file=word_embeddings_file,
                          entityEmb_file=entity_embeddings_file)

# Create and train the model
model = DKN(hparams, DKNTextIterator)
model.fit(train_file, valid_file)
```

Sources: [examples/02_model_content_based_filtering/dkn_deep_dive.ipynb:16-205](), [examples/00_quick_start/dkn_MIND.ipynb:16-63](), [recommenders/models/deeprec/models/dkn.py]()

## LightGBM for Content-Based Filtering

LightGBM is a gradient boosting framework that uses tree-based learning algorithms. In the Recommenders library, it is used for content-based filtering tasks such as click-through rate prediction on advertisement data.

```mermaid
flowchart TD
    subgraph "LightGBM Workflow for CTR Prediction"
        A["Features\n(User, Item, Context)"] --> B["Feature Engineering"]
        B --> C["LightGBM Model"]
        C --> D["Training with\nBinary Classification Objective"]
        D --> E["CTR Prediction"]
    end
```

### Key Properties of LightGBM

1. **Fast Training Speed**: Optimized for efficiency and speed
2. **Lower Memory Usage**: Uses histogram-based algorithms
3. **Higher Accuracy**: Often provides better accuracy than other gradient boosting implementations
4. **Feature Importance**: Provides insights into which features are most relevant for recommendations
5. **Handling Categorical Features**: Built-in support for categorical features

### Implementation

LightGBM can be used for content-based filtering with the following approach:

```python
import lightgbm as lgb
from recommenders.models.lightgbm.lightgbm_utils import (
    create_param_set, 
    train_lgb, 
    extract_features
)

# Create parameters
params = create_param_set(
    objective="binary",
    metric="auc",
    boosting_type="gbdt",
    learning_rate=0.05,
    max_depth=10,
    num_leaves=31,
    num_iterations=200
)

# Train model
model = train_lgb(
    params,
    train_data,
    valid_data=validation_data,
    early_stopping_rounds=30
)

# Make predictions
predictions = model.predict(test_data)
```

Sources: [examples/00_quick_start/lightgbm_tinycriteo.ipynb:16-75]()

## Other Content-Based Models

The Recommenders library includes several other content-based filtering models, particularly for news recommendation:

### NAML (Neural News Recommendation with Attentive Multi-View Learning)

NAML is a multi-view news recommendation approach. It uses news title, body, category, and subcategory to create news representations and uses user historical behaviors to learn user representations. It applies additive attention to learn informative news and user representations by selecting important words and news.

```mermaid
flowchart TD
    subgraph "NAML Architecture"
        A["News Title"] --> B["Title Encoder (CNN)"]
        C["News Body"] --> D["Body Encoder (CNN)"]
        E["News Category"] --> F["Category Encoder"]
        G["News Subcategory"] --> H["Subcategory Encoder"]
        
        B --> I["Attention Network"]
        D --> I
        F --> I
        H --> I
        
        I --> J["News Representation"]
        
        K["User's Clicked News"] --> L["News Encoder"]
        L --> M["Attention Network"]
        M --> N["User Representation"]
        
        J --> O["Matching Layer"]
        N --> O
        O --> P["Click Prediction"]
    end
```

### NRMS (Neural News Recommendation with Multi-Head Self-Attention)

NRMS uses multi-head self-attention to learn news representations by modeling interactions between words and to learn user representations by capturing relationships between browsed news. It applies additive attention to select important words and news.

### LSTUR (Neural News Recommendation with Long- and Short-term User Representations)

LSTUR captures both long-term user preferences and short-term interests. It learns long-term user representations from embeddings of user IDs and short-term user representations from recently browsed news via GRU network.

### NPA (Neural News Recommendation with Personalized Attention)

NPA uses a CNN network to learn news representations and learns user representations based on clicked news articles. It employs word-level and news-level personalized attention to capture different informativeness for different users.

Sources: [examples/00_quick_start/naml_MIND.ipynb:16-63](), [examples/00_quick_start/nrms_MIND.ipynb:16-63](), [examples/00_quick_start/lstur_MIND.ipynb:16-63](), [examples/00_quick_start/npa_MIND.ipynb:16-63]()

## Summary

Content-based filtering in the Recommenders library provides multiple approaches for generating recommendations based on item content:

1. **TF-IDF**: A simple but effective method for text-based recommendation using vector similarity
2. **DKN**: A deep learning approach that incorporates knowledge graphs for enhanced news recommendation
3. **LightGBM**: A gradient boosting framework for prediction tasks like CTR estimation
4. **News Recommendation Models**: Specialized models (NAML, NRMS, LSTUR, NPA) for news recommendation based on content

Each approach has its strengths and is suitable for different use cases depending on the available data and specific requirements.

Sources: [recommenders/models/tfidf/tfidf_utils.py](), [examples/02_model_content_based_filtering/dkn_deep_dive.ipynb](), [examples/00_quick_start/lightgbm_tinycriteo.ipynb]()

---

# Page: Deep Learning Models

# Deep Learning Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/00_quick_start/README.md](examples/00_quick_start/README.md)
- [examples/00_quick_start/dkn_MIND.ipynb](examples/00_quick_start/dkn_MIND.ipynb)
- [examples/00_quick_start/fastai_movielens.ipynb](examples/00_quick_start/fastai_movielens.ipynb)
- [examples/00_quick_start/lightgbm_tinycriteo.ipynb](examples/00_quick_start/lightgbm_tinycriteo.ipynb)
- [examples/00_quick_start/lstur_MIND.ipynb](examples/00_quick_start/lstur_MIND.ipynb)
- [examples/00_quick_start/naml_MIND.ipynb](examples/00_quick_start/naml_MIND.ipynb)
- [examples/00_quick_start/npa_MIND.ipynb](examples/00_quick_start/npa_MIND.ipynb)
- [examples/00_quick_start/nrms_MIND.ipynb](examples/00_quick_start/nrms_MIND.ipynb)
- [examples/00_quick_start/rlrmc_movielens.ipynb](examples/00_quick_start/rlrmc_movielens.ipynb)
- [examples/00_quick_start/sequential_recsys_amazondataset.ipynb](examples/00_quick_start/sequential_recsys_amazondataset.ipynb)
- [examples/00_quick_start/tfidf_covid.ipynb](examples/00_quick_start/tfidf_covid.ipynb)
- [examples/00_quick_start/wide_deep_movielens.ipynb](examples/00_quick_start/wide_deep_movielens.ipynb)
- [examples/00_quick_start/xdeepfm_criteo.ipynb](examples/00_quick_start/xdeepfm_criteo.ipynb)
- [examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb](examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb)
- [examples/02_model_content_based_filtering/dkn_deep_dive.ipynb](examples/02_model_content_based_filtering/dkn_deep_dive.ipynb)

</details>



This section covers the deep learning-based recommendation models implemented in the Recommenders library. These models leverage neural networks to capture complex patterns in user-item interactions and provide state-of-the-art recommendation capabilities. For traditional matrix factorization approaches, see [Collaborative Filtering](#2.1), and for tree-based and feature-based models, see [Content-Based Filtering](#2.2).

## Overview of Deep Learning Models

The Recommenders library implements a comprehensive collection of deep learning models for various recommendation scenarios, including news recommendation, sequential recommendation, and general recommendation tasks. These models are primarily implemented using TensorFlow and can be customized for different datasets and requirements.

```mermaid
flowchart TD
    subgraph "Deep Learning Models"
        DL["Deep Learning Models"]
        DL --> News["News Recommendation Models"]
        DL --> Seq["Sequential Recommendation Models"]
        DL --> Graph["Graph Neural Network Models"]
        DL --> Gen["General Deep Learning Models"]
        
        News --> DKN["DKN - Deep Knowledge-Aware Network"]
        News --> NAML["NAML - Neural News Recommendation with Attentive Multi-View Learning"]
        News --> NRMS["NRMS - Neural News Recommendation with Multi-Head Self-Attention"]
        News --> NPA["NPA - Neural News Recommendation with Personalized Attention"]
        News --> LSTUR["LSTUR - Long- and Short-term User Representations"]
        
        Seq --> SLI["SLi-Rec - Long & Short-term Preferences"]
        Seq --> A2SVD["A2SVD - Asymmetric SVD"]
        Seq --> Caser["Caser - Convolutional Sequence Embedding"]
        Seq --> GRU["GRU - Gated Recurrent Unit"]
        Seq --> NextItNet["NextItNet - Convolutional Generative Network"]
        
        Graph --> LightGCN["LightGCN - Simplified Graph Convolutional Network"]
        
        Gen --> WD["Wide & Deep - Linear & DNN Model"]
        Gen --> xDeepFM["xDeepFM - eXtreme Deep Factorization Machine"]
        Gen --> NCF["NCF - Neural Collaborative Filtering"]
    end
```

Sources: 
- [examples/00_quick_start/README.md:8-27]()
- [examples/00_quick_start/dkn_MIND.ipynb:16-19]()
- [examples/00_quick_start/naml_MIND.ipynb:16-18]()
- [examples/00_quick_start/nrms_MIND.ipynb:16-18]()
- [examples/00_quick_start/npa_MIND.ipynb:16-18]()
- [examples/00_quick_start/lstur_MIND.ipynb:16-21]()
- [examples/00_quick_start/sequential_recsys_amazondataset.ipynb:16-21]()
- [examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb:16-18]()

## News Recommendation Models

The library includes several state-of-the-art deep learning models specifically designed for news recommendation, trained and evaluated on the MIND (Microsoft News Dataset).

### DKN (Deep Knowledge-Aware Network)

DKN is a content-based deep model for click-through rate (CTR) prediction that incorporates knowledge graph information to enhance news article representation.

```mermaid
flowchart TD
    subgraph "DKN Architecture"
        direction LR
        News["News Article"] --> KCNN["Knowledge-aware CNN (KCNN)"]
        KCNN --> NewsEmb["News Embedding"]
        
        WordEmb["Word Embedding"] --> KCNN
        EntityEmb["Entity Embedding"] --> KCNN
        ContextEmb["Context Embedding"] --> KCNN
        
        UserHistory["User Click History"] --> HistEmb["History Embeddings"]
        HistEmb --> Attention["Attention Module"]
        NewsEmb --> Attention
        
        Attention --> UserEmb["User Embedding"]
        
        NewsEmb --> Concat["Concatenation"]
        UserEmb --> Concat
        
        Concat --> DNN["Deep Neural Network"]
        DNN --> Prediction["CTR Prediction"]
    end
```

Key features of DKN:
- Incorporates knowledge graph entities into news representation
- Uses a knowledge-aware CNN (KCNN) to combine semantic and knowledge-level information
- Employs an attention mechanism to create dynamic user representations

Sources:
- [examples/02_model_content_based_filtering/dkn_deep_dive.ipynb:16-105]()
- [examples/00_quick_start/dkn_MIND.ipynb:16-25]()

### NAML (Neural News Recommendation with Attentive Multi-View Learning)

NAML is a multi-view news recommendation approach that learns news representations from different views (title, body, category, subcategory).

```mermaid
flowchart TD
    subgraph "NAML Architecture"
        Title["News Title"] --> TitleEnc["CNN-based Title Encoder"]
        Body["News Body"] --> BodyEnc["CNN-based Body Encoder"]
        Vert["News Category"] --> VertEnc["Category Encoder"]
        Subvert["News Subcategory"] --> SubvertEnc["Subcategory Encoder"]
        
        TitleEnc --> MultiView["Multi-view Attention Network"]
        BodyEnc --> MultiView
        VertEnc --> MultiView
        SubvertEnc --> MultiView
        
        MultiView --> NewsEmb["News Representation"]
        
        UserHistory["User Click History"] --> HistEmbs["History News Embeddings"]
        HistEmbs --> NewsAttention["Additive Attention"]
        
        NewsAttention --> UserEmb["User Representation"]
        
        NewsEmb --> DotProduct["Dot Product"]
        UserEmb --> DotProduct
        
        DotProduct --> Prediction["Click Prediction"]
    end
```

Key features of NAML:
- Multi-view representation learning from news title, body, category, and subcategory
- CNN-based encoders for text content
- Attention networks to select important information

Sources:
- [examples/00_quick_start/naml_MIND.ipynb:16-23]()

### NRMS (Neural News Recommendation with Multi-Head Self-Attention)

NRMS leverages multi-head self-attention mechanisms to learn news representations by modeling interactions between words and capturing relationships between browsed news.

```mermaid
flowchart TD
    subgraph "NRMS Architecture"
        Title["News Title"] --> WordEmb["Word Embedding"]
        WordEmb --> SelfAtt["Multi-Head Self-Attention"]
        SelfAtt --> AddAtt1["Additive Attention"]
        AddAtt1 --> NewsEmb["News Representation"]
        
        UserHistory["User Click History"] --> NewsEmbs["History News Embeddings"]
        NewsEmbs --> MultiHeadAtt["Multi-Head Self-Attention"]
        MultiHeadAtt --> AddAtt2["Additive Attention"]
        AddAtt2 --> UserEmb["User Representation"]
        
        NewsEmb --> DotProduct["Dot Product"]
        UserEmb --> DotProduct
        
        DotProduct --> Prediction["Click Prediction"]
    end
```

Key features of NRMS:
- Multi-head self-attention for capturing word interactions in news titles
- Self-attention mechanism to model relationships between browsed news articles
- Additive attention to select important words and news

Sources:
- [examples/00_quick_start/nrms_MIND.ipynb:16-23]()

### NPA (Neural News Recommendation with Personalized Attention)

NPA uses personalized attention mechanisms to capture user-specific interests at both word and news levels.

```mermaid
flowchart TD
    subgraph "NPA Architecture"
        Title["News Title"] --> WordEmb["Word Embedding"]
        WordEmb --> CNN["CNN Network"]
        
        UserID["User ID"] --> UserEmb["User Embedding"]
        UserEmb --> PersAtt1["Personalized Word Attention"]
        
        CNN --> PersAtt1
        PersAtt1 --> NewsEmb["News Representation"]
        
        UserHistory["User Click History"] --> NewsEmbs["History News Embeddings"]
        UserEmb --> PersAtt2["Personalized News Attention"]
        
        NewsEmbs --> PersAtt2
        PersAtt2 --> UserRep["User Representation"]
        
        NewsEmb --> DotProduct["Dot Product"]
        UserRep --> DotProduct
        
        DotProduct --> Prediction["Click Prediction"]
    end
```

Key features of NPA:
- CNN-based news representation learning
- Personalized attention mechanisms at both word and news levels
- User-specific interest modeling

Sources:
- [examples/00_quick_start/npa_MIND.ipynb:16-23]()

### LSTUR (Neural News Recommendation with Long- and Short-term User Representations)

LSTUR captures both long-term user preferences and short-term interests for news recommendation.

```mermaid
flowchart TD
    subgraph "LSTUR Architecture"
        Title["News Title"] --> WordEmb["Word Embedding"]
        WordEmb --> CNN["CNN Network"]
        CNN --> AttLayer["Attention Layer"]
        AttLayer --> NewsEmb["News Representation"]
        
        UserID["User ID"] --> LongTermEmb["Long-term User Embedding"]
        
        UserHistory["User Click History"] --> HistEmbs["History News Embeddings"]
        HistEmbs --> GRU["GRU Network"]
        LongTermEmb -- "Initialize" --> GRU
        
        GRU --> ShortTermEmb["Short-term User Embedding"]
        
        LongTermEmb --> Combine["Combination Module"]
        ShortTermEmb --> Combine
        
        Combine --> UserEmb["User Representation"]
        
        NewsEmb --> DotProduct["Dot Product"]
        UserEmb --> DotProduct
        
        DotProduct --> Prediction["Click Prediction"]
    end
```

Key features of LSTUR:
- Long-term user representation learning from user ID embeddings
- Short-term user representation learning from recently browsed news via GRU
- Two methods to combine long and short-term representations: GRU initialization and concatenation

Sources:
- [examples/00_quick_start/lstur_MIND.ipynb:16-26]()

## Sequential Recommendation Models

Sequential recommendation models capture temporal patterns in user behavior to predict future interactions.

### SLi-Rec (Adaptive User Modeling with Long and Short-Term Preferences)

SLi-Rec is designed to capture both long and short-term user preferences for precise recommendations.

```mermaid
flowchart TD
    subgraph "SLi-Rec Architecture"
        Input["User-Item Interaction Sequence"] --> Split["Long & Short-term Split"]
        
        Split --> LongTerm["Long-term Component"]
        Split --> ShortTerm["Short-term Component"]
        
        LongTerm --> ASVD["Attentive Asymmetric-SVD"]
        ShortTerm --> LSTM["Modified LSTM"]
        
        LSTM --> TimeIrreg["Time Irregularity Handling"]
        LSTM --> SemanticIrreg["Semantic Irregularity Handling"]
        
        ASVD --> Fusion["Attention-based Fusion"]
        TimeIrreg --> Fusion
        SemanticIrreg --> Fusion
        
        Fusion --> UserEmb["User Representation"]
        ItemEmb["Item Embedding"] --> DotProduct["Dot Product"]
        UserEmb --> DotProduct
        
        DotProduct --> Prediction["Interaction Prediction"]
    end
```

Key features of SLi-Rec:
- Attentive "Asymmetric-SVD" paradigm for long-term modeling
- Modified LSTM for short-term modeling, considering time and semantic irregularity
- Attention mechanism to dynamically fuse long and short-term components

Sources:
- [examples/00_quick_start/sequential_recsys_amazondataset.ipynb:16-26]()

Other sequential models implemented include:
- A2SVD (Asymmetric SVD)
- Caser (Convolutional Sequence Embedding)
- GRU (Gated Recurrent Unit)
- NextItNet (Convolutional Generative Network)

Sources:
- [examples/00_quick_start/sequential_recsys_amazondataset.ipynb:75-84]()

## Graph Neural Network Models

### LightGCN (Light Graph Convolution Network)

LightGCN is a simplified Graph Convolutional Network model for recommendation that focuses on learning user and item embeddings through neighborhood aggregation.

```mermaid
flowchart TD
    subgraph "LightGCN Architecture"
        UserEmb0["Initial User Embeddings"] --> Propagation["Light Graph Convolution"]
        ItemEmb0["Initial Item Embeddings"] --> Propagation
        
        Propagation --> UserEmb1["User Embeddings Layer 1"]
        Propagation --> ItemEmb1["Item Embeddings Layer 1"]
        
        UserEmb1 --> Propagation2["Light Graph Convolution"]
        ItemEmb1 --> Propagation2
        
        Propagation2 --> UserEmb2["User Embeddings Layer 2"]
        Propagation2 --> ItemEmb2["Item Embeddings Layer 2"]
        
        UserEmb2 --> UserEmbN["..."]
        ItemEmb2 --> ItemEmbN["..."]
        
        UserEmbN --> Combination["Layer Combination"]
        ItemEmbN --> Combination
        UserEmb0 --> Combination
        ItemEmb0 --> Combination
        
        Combination --> FinalUserEmb["Final User Embedding"]
        Combination --> FinalItemEmb["Final Item Embedding"]
        
        FinalUserEmb --> DotProduct["Dot Product"]
        FinalItemEmb --> DotProduct
        
        DotProduct --> Prediction["Interaction Prediction"]
    end
```

Key features of LightGCN:
- Simplified graph convolution without feature transformation, non-linear activation, and self-connection
- Layer combination to form the final embeddings
- Neighborhood aggregation to capture collaborative signals
- BPR (Bayesian Personalized Ranking) loss for optimization

Sources:
- [examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb:16-222]()

## General Deep Learning Models

### Wide & Deep Model

Wide & Deep combines the memorization power of a wide linear model with the generalization ability of deep neural networks.

```mermaid
flowchart TD
    subgraph "Wide & Deep Architecture"
        Input["Input Features"] --> Split["Feature Split"]
        
        Split --> Wide["Wide Component"]
        Split --> Deep["Deep Component"]
        
        Wide --> LinearModel["Linear Model"]
        
        Deep --> Embedding["Embedding Layer"]
        Embedding --> DNN["Deep Neural Network"]
        
        LinearModel --> Combine["Feature Combination"]
        DNN --> Combine
        
        Combine --> Output["Prediction"]
    end
```

Key features of Wide & Deep:
- Wide component for memorization of feature co-occurrences
- Deep component for generalization through low-dimensional dense embeddings
- Joint training of both components for better performance

Sources:
- [examples/00_quick_start/wide_deep_movielens.ipynb:16-28]()

### xDeepFM (eXtreme Deep Factorization Machine)

xDeepFM is designed to learn explicit and implicit feature interactions for precise recommendations.

```mermaid
flowchart TD
    subgraph "xDeepFM Architecture"
        Input["Input Features"] --> Embedding["Feature Embedding"]
        
        Embedding --> Linear["Linear Component"]
        Embedding --> FM["FM Component"]
        Embedding --> CIN["Compressed Interaction Network (CIN)"]
        Embedding --> DNN["Deep Neural Network (DNN)"]
        
        Linear --> Combine["Feature Combination"]
        FM --> Combine
        CIN --> Combine
        DNN --> Combine
        
        Combine --> Output["Prediction"]
    end
```

Key features of xDeepFM:
- CIN component that learns feature interactions explicitly at the vector-wise level
- DNN component that learns feature interactions implicitly at the bit-wise level
- Configurable architecture with enableable/disableable components
- Effective for CTR prediction tasks

Sources:
- [examples/00_quick_start/xdeepfm_criteo.ipynb:16-22]()

### NCF (Neural Collaborative Filtering)

NCF is a neural network-based approach for collaborative filtering that models user-item interactions with multi-layer perceptrons.

## Code Implementation

The deep learning models in the Recommenders library are implemented with a consistent architecture. Each model typically consists of:

1. **Model Class**: Implements the neural network architecture and training process
2. **Data Iterator**: Handles data loading and batching
3. **Utilities**: Functions for data preprocessing and evaluation

```mermaid
classDiagram
    class BaseModel {
        +__init__(hparams, iterator_creator)
        +fit(train_file, valid_file)
        +predict(test_file)
        +run_eval(valid_file)
    }
    
    class ModelImplementation {
        +_build_graph()
        +_build_embeddings()
        +_build_model()
        +_build_loss()
        +_build_train()
    }
    
    class DataIterator {
        +__init__(hparams)
        +load_data_from_file(file_path)
        +gen_feed_dict(batch_data)
        +load_train_data()
        +load_test_data()
    }
    
    BaseModel <|-- DKNModel
    BaseModel <|-- NAMLModel
    BaseModel <|-- NRMSModel
    BaseModel <|-- NPAModel
    BaseModel <|-- LSTURModel
    BaseModel <|-- SLiRECModel
    BaseModel <|-- LightGCNModel
    
    ModelImplementation <|-- DKNModel
    ModelImplementation <|-- NAMLModel
    ModelImplementation <|-- NRMSModel
    ModelImplementation <|-- NPAModel
    ModelImplementation <|-- LSTURModel
    ModelImplementation <|-- SLiRECModel
    ModelImplementation <|-- LightGCNModel
    
    DataIterator <|-- DKNIterator
    DataIterator <|-- MINDIterator
    DataIterator <|-- SequentialIterator
    DataIterator <|-- ImplicitCF
```

Sources:
- [examples/02_model_content_based_filtering/dkn_deep_dive.ipynb:143-147]()
- [examples/00_quick_start/naml_MIND.ipynb:106-111]()
- [examples/00_quick_start/sequential_recsys_amazondataset.ipynb:69-83]()
- [examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb:60-69]()

## Usage Examples

Most deep learning models in the library follow a consistent usage pattern:

1. **Prepare hyperparameters** using `prepare_hparams()` with a YAML configuration file
2. **Create a data iterator** specific to the model
3. **Initialize the model** with hyperparameters and iterator
4. **Train the model** using `fit()`
5. **Evaluate the model** using `run_eval()`

Example for DKN:

```python
# Prepare hyperparameters
hparams = prepare_hparams(yaml_file,
                          news_feature_file=news_feature_file,
                          user_history_file=user_history_file,
                          wordEmb_file=wordEmb_file,
                          entityEmb_file=entityEmb_file,
                          contextEmb_file=contextEmb_file,
                          epochs=EPOCHS,
                          history_size=HISTORY_SIZE,
                          batch_size=BATCH_SIZE)

# Create model with iterator
model = DKN(hparams, DKNTextIterator)

# Train the model
model.fit(train_file, valid_file)

# Evaluate the model
res = model.run_eval(test_file)
```

Sources:
- [examples/00_quick_start/dkn_MIND.ipynb:186-196]()
- [examples/00_quick_start/dkn_MIND.ipynb:216-309]()

Example for SLi-Rec:

```python
# Prepare hyperparameters
hparams = prepare_hparams(yaml_file,
                         train_file=train_file,
                         valid_file=valid_file,
                         test_file=test_file,
                         user_vocab=user_vocab,
                         item_vocab=item_vocab,
                         cate_vocab=cate_vocab,
                         epochs=EPOCHS,
                         batch_size=BATCH_SIZE)

# Create model
model = SeqModel(hparams, SequentialIterator)

# Train the model
model.fit()

# Evaluate the model
res = model.run_eval(test_file)
```

Sources:
- [examples/00_quick_start/sequential_recsys_amazondataset.ipynb:227-245]()
- [examples/00_quick_start/sequential_recsys_amazondataset.ipynb:261-278]()

## Datasets

The deep learning models in the Recommenders library are typically evaluated on several datasets:

1. **MIND (Microsoft News Dataset)**: Used for news recommendation models (DKN, NAML, NRMS, NPA, LSTUR)
2. **MovieLens**: Used for general recommendation models (LightGCN, Wide & Deep)
3. **Amazon Reviews**: Used for sequential recommendation models (SLi-Rec, A2SVD, Caser, GRU, NextItNet)
4. **Criteo**: Used for CTR prediction models (xDeepFM)

Each dataset has specific processing pipelines implemented in the library to convert raw data into the format required by different models.

Sources:
- [examples/00_quick_start/dkn_MIND.ipynb:47-53]()
- [examples/00_quick_start/sequential_recsys_amazondataset.ipynb:122-127]()
- [examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb:228-237]()
- [examples/00_quick_start/xdeepfm_criteo.ipynb:90-93]()

## Conclusion

The Recommenders library provides a comprehensive collection of deep learning models for various recommendation scenarios. These models leverage different neural network architectures to capture complex patterns in user-item interactions, from content-based approaches using CNN and attention mechanisms to graph-based methods using GNN and sequential patterns using RNN variants.

The implementation follows a consistent design pattern, making it easy to use and extend these models for custom recommendation tasks.

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update_documentation.yml](.github/workflows/update_documentation.yml)
- [docs/requirements-doc.txt](docs/requirements-doc.txt)
- [examples/00_quick_start/als_movielens.ipynb](examples/00_quick_start/als_movielens.ipynb)
- [examples/02_model_collaborative_filtering/als_deep_dive.ipynb](examples/02_model_collaborative_filtering/als_deep_dive.ipynb)
- [examples/02_model_content_based_filtering/mmlspark_lightgbm_criteo.ipynb](examples/02_model_content_based_filtering/mmlspark_lightgbm_criteo.ipynb)
- [examples/03_evaluate/als_movielens_diversity_metrics.ipynb](examples/03_evaluate/als_movielens_diversity_metrics.ipynb)
- [examples/05_operationalize/als_movie_o16n.ipynb](examples/05_operationalize/als_movie_o16n.ipynb)
- [recommenders/evaluation/python_evaluation.py](recommenders/evaluation/python_evaluation.py)
- [recommenders/evaluation/spark_evaluation.py](recommenders/evaluation/spark_evaluation.py)
- [recommenders/models/deeprec/models/sequential/rnn_cell_implement.py](recommenders/models/deeprec/models/sequential/rnn_cell_implement.py)
- [recommenders/models/rlrmc/RLRMCdataset.py](recommenders/models/rlrmc/RLRMCdataset.py)
- [recommenders/utils/constants.py](recommenders/utils/constants.py)
- [recommenders/utils/spark_utils.py](recommenders/utils/spark_utils.py)
- [tests/unit/recommenders/evaluation/test_spark_evaluation.py](tests/unit/recommenders/evaluation/test_spark_evaluation.py)

</details>



The Evaluation component in the Recommenders library provides comprehensive tools and metrics for assessing the performance of recommendation systems. This page describes the evaluation metrics available in the library, how to use them, and how they fit into the overall recommender system development workflow.

The Evaluation module includes both Python and Spark implementations of common evaluation metrics, supporting both small-scale and large-scale distributed evaluation scenarios. It covers a wide range of evaluation approaches, from traditional rating and ranking metrics to more advanced diversity and coverage metrics.

## Overview of Evaluation in Recommenders

Evaluation is a critical step in developing effective recommendation systems. The Recommenders library provides three main categories of evaluation metrics:

1. **Rating metrics**: Assess how accurately a model predicts user ratings
2. **Ranking metrics**: Evaluate how well a model ranks items for users
3. **Diversity metrics**: Measure properties beyond accuracy, such as coverage, novelty, and serendipity

```mermaid
flowchart TB
    subgraph "Evaluation Workflow"
        Train["Train Model"] --> Predict["Generate Predictions"]
        Predict --> Evaluate["Evaluate Performance"]
        Evaluate --> Refine["Refine Model"]
        Refine --> Train
    end

    subgraph "Evaluation Metrics"
        Evaluate --> RatingMetrics["Rating Metrics"]
        Evaluate --> RankingMetrics["Ranking Metrics"]
        Evaluate --> DiversityMetrics["Diversity Metrics"]

        RatingMetrics --> RMSE["RMSE"]
        RatingMetrics --> MAE["MAE"]
        RatingMetrics --> RSQ["R-squared"]
        RatingMetrics --> ExpVar["Explained Variance"]

        RankingMetrics --> Precision["Precision@k"]
        RankingMetrics --> Recall["Recall@k"]
        RankingMetrics --> NDCG["NDCG@k"]
        RankingMetrics --> MAP["MAP@k"]

        DiversityMetrics --> Coverage["Coverage"]
        DiversityMetrics --> Novelty["Novelty"]
        DiversityMetrics --> Diversity["Diversity"]
        DiversityMetrics --> Serendipity["Serendipity"]
    end
```

Sources: [recommenders/evaluation/python_evaluation.py](recommenders/evaluation/python_evaluation.py), [recommenders/evaluation/spark_evaluation.py](recommenders/evaluation/spark_evaluation.py), [examples/03_evaluate/als_movielens_diversity_metrics.ipynb](examples/03_evaluate/als_movielens_diversity_metrics.ipynb)

## Core Evaluation Classes and Functions

The evaluation module provides two main implementations: one for Python and one for Spark. Both implementations offer similar functionality but are optimized for different scales of data.

```mermaid
classDiagram
    class SparkRatingEvaluation {
        +rating_true: DataFrame
        +rating_pred: DataFrame
        +rmse()
        +mae()
        +rsquared()
        +exp_var()
    }

    class SparkRankingEvaluation {
        +rating_true: DataFrame
        +rating_pred: DataFrame
        +k: int
        +precision_at_k()
        +recall_at_k()
        +ndcg_at_k()
        +map()
        +map_at_k()
    }

    class SparkDiversityEvaluation {
        +train_df: DataFrame
        +reco_df: DataFrame
        +catalog_coverage()
        +distributional_coverage()
        +novelty()
        +diversity()
        +serendipity()
    }

    class PythonEvaluation {
        +rating_true: DataFrame
        +rating_pred: DataFrame
        +rmse()
        +mae()
        +rsquared()
        +precision_at_k()
        +recall_at_k()
        +ndcg_at_k()
        +map()
        +map_at_k()
    }
```

Sources: [recommenders/evaluation/python_evaluation.py:32-58](recommenders/evaluation/python_evaluation.py:32-58), [recommenders/evaluation/spark_evaluation.py:32-125](recommenders/evaluation/spark_evaluation.py:32-125), [recommenders/evaluation/spark_evaluation.py:169-346](recommenders/evaluation/spark_evaluation.py:169-346), [recommenders/evaluation/spark_evaluation.py:488-606](recommenders/evaluation/spark_evaluation.py:488-606)

## Rating Metrics

Rating metrics measure how accurately a model predicts the actual ratings users would give to items. These are particularly useful for explicit feedback scenarios where actual rating values are available.

| Metric | Description | Function | 
|--------|-------------|----------|
| RMSE | Root Mean Squared Error measures the square root of the average squared difference between predicted and actual ratings. Lower values indicate better performance. | `rmse()` |
| MAE | Mean Absolute Error measures the average absolute difference between predicted and actual ratings. Lower values indicate better performance. | `mae()` |
| R-squared | Coefficient of determination that measures how well the model explains variance in the data. Values range from 0 to 1, with higher values indicating better performance. | `rsquared()` |
| Explained Variance | Measures the proportion of variance in the data that is explained by the model. Values range from 0 to 1, with higher values indicating better performance. | `exp_var()` |

Sources: [recommenders/evaluation/python_evaluation.py:165-294](recommenders/evaluation/python_evaluation.py:165-294), [recommenders/evaluation/spark_evaluation.py:126-166](recommenders/evaluation/spark_evaluation.py:126-166)

## Ranking Metrics

Ranking metrics evaluate how well a model ranks items for users, which is particularly relevant for recommendation tasks where the goal is to present users with a ranked list of items.

| Metric | Description | Function |
|--------|-------------|----------|
| Precision@k | The proportion of recommended items in the top-k set that are relevant. | `precision_at_k()` |
| Recall@k | The proportion of relevant items that are present in the top-k recommendations. | `recall_at_k()` |
| R-precision@k | The precision at the R-th position, where R is the number of relevant items for a user. | `r_precision_at_k()` |
| NDCG@k | Normalized Discounted Cumulative Gain measures the ranking quality by giving higher weights to relevant items appearing higher in the recommendation list. | `ndcg_at_k()` |
| MAP@k | Mean Average Precision at k calculates the mean of average precision for each user. | `map_at_k()` |

Sources: [recommenders/evaluation/python_evaluation.py:448-835](recommenders/evaluation/python_evaluation.py:448-835), [recommenders/evaluation/spark_evaluation.py:304-357](recommenders/evaluation/spark_evaluation.py:304-357)

## Diversity Metrics

Diversity metrics go beyond accuracy to measure other qualities of recommendation systems that are important for user satisfaction, such as how diverse, novel, or surprising the recommendations are.

| Metric | Description | Function |
|--------|-------------|----------|
| Catalog Coverage | The proportion of items from the catalog that appear in recommendations to any user. | `catalog_coverage()` |
| Distributional Coverage | Measures how equally different items are recommended across all users. | `distributional_coverage()` |
| Novelty | Measures how "unpopular" or surprising recommended items are, based on the assumption that recommending less popular items can be more valuable. | `novelty()` |
| Diversity | Measures the dissimilarity between items in the recommendation list. | `diversity()` |
| Serendipity | Measures the "unexpectedness" of relevant recommendations. | `serendipity()` |

Sources: [examples/03_evaluate/als_movielens_diversity_metrics.ipynb:50-129](examples/03_evaluate/als_movielens_diversity_metrics.ipynb:50-129), [recommenders/evaluation/spark_evaluation.py:488-606](recommenders/evaluation/spark_evaluation.py:488-606)

## Python vs Spark Implementation

The library provides two separate implementations for evaluation metrics:

1. **Python Implementation** (`python_evaluation.py`): 
   - Suited for smaller datasets that fit in memory
   - Uses pandas DataFrames
   - Simple to use in standard Python environments

2. **Spark Implementation** (`spark_evaluation.py`):
   - Optimized for large-scale distributed processing
   - Uses Spark DataFrames
   - Leverages Spark's distributed computing capabilities
   - Particularly useful for enterprise-scale recommendation systems

```mermaid
flowchart LR
    Input["Input Data"] --> Decision{"Dataset Size?"}
    Decision -->|Small to Medium| Python["Python Evaluation"]
    Decision -->|Large| Spark["Spark Evaluation"]
    
    Python --> PythonMetrics["
        - rmse
        - mae
        - rsquared
        - precision_at_k
        - recall_at_k
        - ndcg_at_k
        - map_at_k
    "]
    
    Spark --> SparkClasses["
        - SparkRatingEvaluation
        - SparkRankingEvaluation
        - SparkDiversityEvaluation
    "]
```

Sources: [recommenders/evaluation/python_evaluation.py](recommenders/evaluation/python_evaluation.py), [recommenders/evaluation/spark_evaluation.py](recommenders/evaluation/spark_evaluation.py)

## Usage Examples

### Rating Evaluation (Spark)

```python
# Import the evaluator
from recommenders.evaluation.spark_evaluation import SparkRatingEvaluation

# Create evaluator instance
evaluator = SparkRatingEvaluation(
    rating_true=test_df,
    rating_pred=prediction_df,
    col_user=COL_USER,
    col_item=COL_ITEM,
    col_rating=COL_RATING,
    col_prediction="prediction"
)

# Calculate metrics
rmse = evaluator.rmse()
mae = evaluator.mae()
r2 = evaluator.rsquared()
exp_var = evaluator.exp_var()

print(f"RMSE: {rmse}")
print(f"MAE: {mae}")
print(f"R-squared: {r2}")
print(f"Explained variance: {exp_var}")
```

### Ranking Evaluation (Spark)

```python
# Import the evaluator
from recommenders.evaluation.spark_evaluation import SparkRankingEvaluation

# Create evaluator instance
evaluator = SparkRankingEvaluation(
    rating_true=test_df,
    rating_pred=top_k_df,
    k=TOP_K,
    relevancy_method="top_k",
    col_user=COL_USER,
    col_item=COL_ITEM,
    col_rating=COL_RATING,
    col_prediction="prediction"
)

# Calculate metrics
precision = evaluator.precision_at_k()
recall = evaluator.recall_at_k()
ndcg = evaluator.ndcg_at_k()
map_k = evaluator.map_at_k()

print(f"Precision@{TOP_K}: {precision}")
print(f"Recall@{TOP_K}: {recall}")
print(f"NDCG@{TOP_K}: {ndcg}")
print(f"MAP@{TOP_K}: {map_k}")
```

### Diversity Evaluation (Spark)

```python
# Import the evaluator
from recommenders.evaluation.spark_evaluation import SparkDiversityEvaluation

# Create evaluator instance
diversity_eval = SparkDiversityEvaluation(
    train_df=train_df,
    reco_df=top_k_reco,
    col_user=COL_USER,
    col_item=COL_ITEM
)

# Calculate metrics
catalog_cov = diversity_eval.catalog_coverage()
dist_cov = diversity_eval.distributional_coverage()
novelty = diversity_eval.novelty()
diversity = diversity_eval.diversity()
serendipity = diversity_eval.serendipity()

print(f"Catalog coverage: {catalog_cov}")
print(f"Distributional coverage: {dist_cov}")
print(f"Novelty: {novelty}")
print(f"Diversity: {diversity}")
print(f"Serendipity: {serendipity}")
```

Sources: [examples/03_evaluate/als_movielens_diversity_metrics.ipynb:574-672](examples/03_evaluate/als_movielens_diversity_metrics.ipynb:574-672), [examples/00_quick_start/als_movielens.ipynb:228-269](examples/00_quick_start/als_movielens.ipynb:228-269)

## Practical Considerations

When evaluating recommendation systems, it's important to consider the trade-offs between different metrics:

1. **Accuracy vs. Diversity**: Models optimized for prediction accuracy (like ALS) often recommend popular items, which can lead to lower diversity. Random recommenders typically score higher on diversity metrics but lower on accuracy metrics.

2. **Online vs. Offline Evaluation**: The metrics described here are for offline evaluation. In production, online metrics like click-through rates, conversion rates, and user engagement provide additional insights.

3. **Metric Selection**: The choice of metrics depends on the specific business goals:
   - E-commerce might prioritize conversion metrics
   - Media platforms might focus on engagement time
   - Subscription services might emphasize long-term retention

4. **Baseline Comparison**: Always compare your model against simple baselines (like popularity-based or random recommendations) to ensure your sophisticated model actually provides value.

Sources: [examples/03_evaluate/als_movielens_diversity_metrics.ipynb:16-43](examples/03_evaluate/als_movielens_diversity_metrics.ipynb:16-43)

## Integration with Recommenders Library

The Evaluation component integrates seamlessly with other components of the Recommenders library. This diagram shows how evaluation fits into the typical workflow:

```mermaid
flowchart LR
    Data["Data Utilities"] -->|Processed Data| Split["Data Splitting"]
    Split -->|Training Data| Train["Model Training"]
    Split -->|Test Data| Evaluate
    Train -->|Trained Model| Predict["Generate Predictions"]
    Predict -->|Predictions| Evaluate["Evaluation"]
    Evaluate -->|Metrics| Tune["Hyperparameter Tuning"]
    Tune --> Train
    Evaluate -->|Performance Results| Deploy["Model Deployment"]
```

The evaluation metrics provided by this module help in model selection, hyperparameter tuning, and making informed decisions about which models to deploy to production.

Sources: [examples/03_evaluate/als_movielens_diversity_metrics.ipynb](examples/03_evaluate/als_movielens_diversity_metrics.ipynb), [examples/00_quick_start/als_movielens.ipynb](examples/00_quick_start/als_movielens.ipynb)

---

# Page: Rating and Ranking Metrics

# Rating and Ranking Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update_documentation.yml](.github/workflows/update_documentation.yml)
- [docs/requirements-doc.txt](docs/requirements-doc.txt)
- [examples/00_quick_start/sar_movielens.ipynb](examples/00_quick_start/sar_movielens.ipynb)
- [examples/00_quick_start/sar_movielens_with_azureml.ipynb](examples/00_quick_start/sar_movielens_with_azureml.ipynb)
- [examples/02_model_collaborative_filtering/baseline_deep_dive.ipynb](examples/02_model_collaborative_filtering/baseline_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/cornac_bivae_deep_dive.ipynb](examples/02_model_collaborative_filtering/cornac_bivae_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/cornac_bpr_deep_dive.ipynb](examples/02_model_collaborative_filtering/cornac_bpr_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/sar_deep_dive.ipynb](examples/02_model_collaborative_filtering/sar_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/surprise_svd_deep_dive.ipynb](examples/02_model_collaborative_filtering/surprise_svd_deep_dive.ipynb)
- [examples/02_model_content_based_filtering/vowpal_wabbit_deep_dive.ipynb](examples/02_model_content_based_filtering/vowpal_wabbit_deep_dive.ipynb)
- [examples/06_benchmarks/README.md](examples/06_benchmarks/README.md)
- [examples/06_benchmarks/benchmark_utils.py](examples/06_benchmarks/benchmark_utils.py)
- [examples/06_benchmarks/movielens.ipynb](examples/06_benchmarks/movielens.ipynb)
- [recommenders/evaluation/python_evaluation.py](recommenders/evaluation/python_evaluation.py)
- [recommenders/evaluation/spark_evaluation.py](recommenders/evaluation/spark_evaluation.py)
- [recommenders/models/deeprec/models/sequential/rnn_cell_implement.py](recommenders/models/deeprec/models/sequential/rnn_cell_implement.py)
- [recommenders/models/fastai/fastai_utils.py](recommenders/models/fastai/fastai_utils.py)
- [recommenders/models/rlrmc/RLRMCdataset.py](recommenders/models/rlrmc/RLRMCdataset.py)
- [recommenders/utils/constants.py](recommenders/utils/constants.py)
- [tests/smoke/examples/test_notebooks_gpu.py](tests/smoke/examples/test_notebooks_gpu.py)
- [tests/unit/recommenders/evaluation/test_spark_evaluation.py](tests/unit/recommenders/evaluation/test_spark_evaluation.py)

</details>



This document provides an overview of the evaluation metrics used in the Recommenders library to assess the quality of recommendation systems. It covers both rating metrics, which measure how well a model predicts user ratings, and ranking metrics, which evaluate the quality of ranked recommendation lists. For information about diversity metrics in recommendation systems, see [Diversity Metrics](#3.2).

## Overview of Evaluation Metrics

Evaluation metrics are critical for understanding the performance of recommendation algorithms. The Recommenders library implements two categories of metrics:

1. **Rating Metrics**: These evaluate how accurately a model predicts explicit ratings given by users.
2. **Ranking Metrics**: These evaluate how well a model ranks items in recommendation lists.

The library provides implementations for both Python and Spark environments, enabling evaluation on both small and large-scale datasets.

```mermaid
flowchart TD
    A["Evaluation Metrics"] --> B["Rating Metrics"]
    A --> C["Ranking Metrics"]

    B --> B1["RMSE"]
    B --> B2["MAE"]
    B --> B3["R-squared"]
    B --> B4["Explained Variance"]

    C --> C1["Precision@k"]
    C --> C2["Recall@k"]
    C --> C3["NDCG@k"]
    C --> C4["MAP@k"]
    C --> C5["R-Precision@k"]
```

Sources: [recommenders/evaluation/python_evaluation.py:165-294](), [recommenders/evaluation/python_evaluation.py:448-834](), [recommenders/evaluation/spark_evaluation.py:32-166](), [recommenders/evaluation/spark_evaluation.py:169-346]()

## Rating Metrics

Rating metrics measure the accuracy of predicted ratings compared to the actual ratings provided by users. These metrics are used when the recommendation system is designed to predict explicit user feedback (e.g., 1-5 star ratings).

### Root Mean Squared Error (RMSE)

RMSE measures the square root of the average squared difference between predicted and actual ratings:

$$RMSE = \sqrt{\frac{1}{n}\sum_{i=1}^{n}(y_i - \hat{y}_i)^2}$$

Where:
- $y_i$ is the actual rating
- $\hat{y}_i$ is the predicted rating
- $n$ is the number of rating predictions

Lower RMSE values indicate better prediction accuracy.

### Mean Absolute Error (MAE)

MAE measures the average absolute difference between predicted and actual ratings:

$$MAE = \frac{1}{n}\sum_{i=1}^{n}|y_i - \hat{y}_i|$$

MAE is less sensitive to outliers than RMSE.

### R-squared (R²)

R-squared measures the proportion of variance in the actual ratings that is predictable from the model:

$$R^2 = 1 - \frac{\sum_{i=1}^{n}(y_i - \hat{y}_i)^2}{\sum_{i=1}^{n}(y_i - \bar{y})^2}$$

Where $\bar{y}$ is the mean of the actual ratings. R² ranges from 0 to 1, with higher values indicating better fit.

### Explained Variance

Explained variance measures how much of the variance in the actual ratings is explained by the model:

$$\text{Explained Variance} = 1 - \frac{\text{Var}(y - \hat{y})}{\text{Var}(y)}$$

It ranges from 0 to 1, with higher values indicating better performance.

```mermaid
graph LR
    Input["Input Data\n(rating_true, rating_pred)"] --> Process["Merge Ratings\n(merge_rating_true_pred)"]
    Process --> RMSE["Calculate RMSE"]
    Process --> MAE["Calculate MAE"]
    Process --> R2["Calculate R²"]
    Process --> EV["Calculate Explained Variance"]
    
    RMSE --> Output["Metric\nValue"]
    MAE --> Output
    R2 --> Output
    EV --> Output
```

Sources: [recommenders/evaluation/python_evaluation.py:165-294](), [recommenders/evaluation/spark_evaluation.py:32-166]()

## Ranking Metrics

Ranking metrics evaluate how well a model ranks items in a recommendation list. These metrics are particularly useful for scenarios where users interact with items implicitly (e.g., clicks, views) or when the goal is to present users with a ranked list of recommendations.

### Precision@k

Precision@k measures the proportion of recommended items in the top-k set that are relevant:

$$\text{Precision@k} = \frac{1}{|U|}\sum_{u \in U}\frac{|\text{relevant items} \cap \text{recommended items}|_u}{k}$$

Where $U$ is the set of users. Precision@k ranges from 0 to 1, with higher values indicating better performance.

### Recall@k

Recall@k measures the proportion of relevant items that are in the top-k recommended set:

$$\text{Recall@k} = \frac{1}{|U|}\sum_{u \in U}\frac{|\text{relevant items} \cap \text{recommended items}|_u}{|\text{relevant items}|_u}$$

Recall@k ranges from 0 to 1, with higher values indicating better performance.

### R-Precision@k

R-Precision can be defined as the precision@R for each user, where R is the number of relevant items for the query. It's equivalent to the recall at the R-th position:

$$\text{R-Precision} = \frac{1}{|U|}\sum_{u \in U}\frac{|\text{relevant items} \cap \text{top-R recommended items}|_u}{|\text{relevant items}|_u}$$

R-Precision provides a balance between precision and recall.

### Normalized Discounted Cumulative Gain (NDCG@k)

NDCG@k measures the ranking quality by assigning higher scores to relevant items that appear higher in the recommendation list:

$$\text{NDCG@k} = \frac{1}{|U|}\sum_{u \in U}\frac{\text{DCG@k}_u}{\text{IDCG@k}_u}$$

Where:
- DCG@k is the Discounted Cumulative Gain at k
- IDCG@k is the Ideal Discounted Cumulative Gain at k (best possible ranking)

The DCG@k is calculated as:

$$\text{DCG@k} = \sum_{i=1}^{k}\frac{rel_i}{\log_2(i+1)}$$

Where $rel_i$ is the relevance score of the item at position $i$.

NDCG@k ranges from 0 to 1, with higher values indicating better performance.

### Mean Average Precision (MAP and MAP@k)

MAP and MAP@k compute the mean of the Average Precision (AP) over all users:

$$\text{MAP} = \frac{1}{|U|}\sum_{u \in U}\frac{\sum_{k=1}^{n_u}(P(k) \times rel(k))}{|\text{relevant items}|_u}$$

Where:
- P(k) is the precision at cutoff k
- rel(k) is an indicator function equaling 1 if the item at rank k is relevant
- $n_u$ is the number of recommended items for user u

MAP@k is similar but limits the calculation to the top-k recommendations.

```mermaid
graph TD
    A["Input Data\n(rating_true, rating_pred)"] --> B["Merge Ranking Data\n(merge_ranking_true_pred)"]
    B --> C["Calculate Hits and Hit Counts"]
    
    C --> D1["Precision@k\n(hits/k)"]
    C --> D2["Recall@k\n(hits/relevant)"]
    C --> D3["NDCG@k\n(DCG/IDCG)"]
    C --> D4["MAP/MAP@k\n(Average Precision)"]
    C --> D5["R-Precision@k"]
    
    D1 --> E["Aggregate Across Users"]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E
    
    E --> F["Final Metric Value"]
```

Sources: [recommenders/evaluation/python_evaluation.py:377-834](), [recommenders/evaluation/spark_evaluation.py:169-346]()

## Python Implementation

The Recommenders library provides Python implementations of all metrics in the `recommenders.evaluation.python_evaluation` module. Here's an example of how to use these metrics:

```python
from recommenders.evaluation.python_evaluation import rmse, precision_at_k, recall_at_k, ndcg_at_k, map_at_k

# Calculate rating metrics
rmse_score = rmse(rating_true, rating_pred)
mae_score = mae(rating_true, rating_pred)

# Calculate ranking metrics
precision = precision_at_k(rating_true, rating_pred, k=10)
recall = recall_at_k(rating_true, rating_pred, k=10)
ndcg = ndcg_at_k(rating_true, rating_pred, k=10)
map_score = map_at_k(rating_true, rating_pred, k=10)
```

The Python implementation works with pandas DataFrames and is suitable for smaller datasets or when working in a standard Python environment.

Sources: [recommenders/evaluation/python_evaluation.py:1-890]()

## Spark Implementation

For large-scale datasets, the library provides Spark implementations in the `recommenders.evaluation.spark_evaluation` module. These implementations leverage Spark's distributed computing capabilities to efficiently calculate metrics on large datasets.

```python
from recommenders.evaluation.spark_evaluation import SparkRatingEvaluation, SparkRankingEvaluation

# Calculate rating metrics
rating_eval = SparkRatingEvaluation(rating_true, rating_pred)
rmse_score = rating_eval.rmse()
mae_score = rating_eval.mae()

# Calculate ranking metrics
ranking_eval = SparkRankingEvaluation(rating_true, rating_pred, k=10)
precision = ranking_eval.precision_at_k()
recall = ranking_eval.recall_at_k()
ndcg = ranking_eval.ndcg_at_k()
map_score = ranking_eval.map_at_k()
```

The Spark implementation uses Spark DataFrames and RDDs, allowing for parallel computation across a cluster.

Sources: [recommenders/evaluation/spark_evaluation.py:1-486]()

## Usage in Benchmarking

The Recommenders library uses these metrics in its benchmarking utilities to evaluate and compare different recommendation algorithms. The `examples/06_benchmarks` directory contains benchmark scripts that utilize these metrics.

```mermaid
flowchart TD
    A["Load Dataset"] --> B["Split Data\n(train/test)"]
    B --> C["Train Models"]
    C --> D["Generate Predictions"]
    D --> E["Evaluate Performance"]
    
    E --> F1["Rating Metrics"]
    E --> F2["Ranking Metrics"]
    
    F1 --> G1["RMSE"]
    F1 --> G2["MAE"]
    F1 --> G3["R²"]
    F1 --> G4["Explained Variance"]
    
    F2 --> H1["Precision@k"]
    F2 --> H2["Recall@k"]
    F2 --> H3["NDCG@k"]
    F2 --> H4["MAP@k"]
    
    G1 & G2 & G3 & G4 & H1 & H2 & H3 & H4 --> I["Compare Algorithms"]
```

The benchmark utilities provide wrapper functions to standardize the evaluation process across different algorithms and environments:

```python
# Rating metrics wrapper for Python
def rating_metrics_python(test, predictions):
    return {
        "RMSE": rmse(test, predictions, **COL_DICT),
        "MAE": mae(test, predictions, **COL_DICT),
        "R2": rsquared(test, predictions, **COL_DICT),
        "Explained Variance": exp_var(test, predictions, **COL_DICT),
    }

# Ranking metrics wrapper for Python
def ranking_metrics_python(test, predictions, k=DEFAULT_K):
    return {
        "MAP": map(test, predictions, k=k, **COL_DICT),
        "nDCG@k": ndcg_at_k(test, predictions, k=k, **COL_DICT),
        "Precision@k": precision_at_k(test, predictions, k=k, **COL_DICT),
        "Recall@k": recall_at_k(test, predictions, k=k, **COL_DICT),
    }
```

Similar wrappers exist for Spark implementations.

Sources: [examples/06_benchmarks/benchmark_utils.py:397-412](), [examples/06_benchmarks/movielens.ipynb:419-466]()

## Common Parameters

All evaluation metrics share some common parameters:

- `rating_true`: DataFrame containing true ratings or interactions
- `rating_pred`: DataFrame containing predicted ratings or recommendations
- `col_user`: Name of the user column (default: "userID")
- `col_item`: Name of the item column (default: "itemID")
- `col_rating`: Name of the rating column (default: "rating")
- `col_prediction`: Name of the prediction column (default: "prediction")
- `k`: Number of top items to consider for ranking metrics (default: 10)

Additional parameters specific to each metric are documented in the function docstrings.

Sources: [recommenders/utils/constants.py:1-38](), [recommenders/evaluation/python_evaluation.py:76-121]()

## Conclusion

The rating and ranking metrics implemented in the Recommenders library provide comprehensive tools to evaluate recommendation systems. By using both rating and ranking metrics, developers can gain insights into different aspects of their recommendation algorithms' performance.

For practical examples of how to use these metrics, refer to the quickstart notebooks in the `examples` directory, which demonstrate the evaluation of various recommendation algorithms on standard datasets.

---

# Page: Diversity Metrics

# Diversity Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update_documentation.yml](.github/workflows/update_documentation.yml)
- [docs/requirements-doc.txt](docs/requirements-doc.txt)
- [examples/00_quick_start/als_movielens.ipynb](examples/00_quick_start/als_movielens.ipynb)
- [examples/02_model_collaborative_filtering/als_deep_dive.ipynb](examples/02_model_collaborative_filtering/als_deep_dive.ipynb)
- [examples/02_model_content_based_filtering/mmlspark_lightgbm_criteo.ipynb](examples/02_model_content_based_filtering/mmlspark_lightgbm_criteo.ipynb)
- [examples/03_evaluate/als_movielens_diversity_metrics.ipynb](examples/03_evaluate/als_movielens_diversity_metrics.ipynb)
- [examples/05_operationalize/als_movie_o16n.ipynb](examples/05_operationalize/als_movie_o16n.ipynb)
- [recommenders/evaluation/python_evaluation.py](recommenders/evaluation/python_evaluation.py)
- [recommenders/evaluation/spark_evaluation.py](recommenders/evaluation/spark_evaluation.py)
- [recommenders/models/deeprec/models/sequential/rnn_cell_implement.py](recommenders/models/deeprec/models/sequential/rnn_cell_implement.py)
- [recommenders/models/rlrmc/RLRMCdataset.py](recommenders/models/rlrmc/RLRMCdataset.py)
- [recommenders/utils/constants.py](recommenders/utils/constants.py)
- [recommenders/utils/spark_utils.py](recommenders/utils/spark_utils.py)
- [tests/unit/recommenders/evaluation/test_spark_evaluation.py](tests/unit/recommenders/evaluation/test_spark_evaluation.py)

</details>



Diversity metrics are evaluative measurements that assess the variety and breadth of items being recommended to users by recommendation systems. Unlike traditional accuracy-based metrics (such as precision and recall covered in [Rating and Ranking Metrics](#3.1)), diversity metrics focus on the composition and characteristics of the recommendation sets in terms of item variety, uniqueness, and unexpectedness.

This page documents the diversity metrics available in the Recommenders library, explains their mathematical formulations, and provides guidance on how to use them to evaluate recommendation systems.

## Overview of Diversity Metrics

The Recommenders library implements several key diversity metrics to evaluate recommendation systems beyond accuracy:

```mermaid
graph TD
    DM["Diversity Metrics"] --> CC["Catalog Coverage"]
    DM --> DC["Distributional Coverage"]
    DM --> NV["Novelty"]
    DM --> DV["Diversity/Intra-list Similarity"]
    DM --> SP["Serendipity"]
    
    CC --> CC_DESC["Proportion of items from catalog<br>that appear in recommendations"]
    DC --> DC_DESC["How equally different items<br>are recommended to users"]
    NV --> NV_DESC["Inverse of popularity<br>of recommended items"]
    DV --> DV_DESC["Dissimilarity of items within<br>recommendation lists"]
    SP --> SP_DESC["Unexpectedness and relevance<br>of recommendations"]
```

Sources: [examples/03_evaluate/als_movielens_diversity_metrics.ipynb:16-44](). [recommenders/evaluation/spark_evaluation.py:488-560]().

## Mathematical Formulations

### Catalog Coverage

Catalog coverage measures the proportion of items from the catalog that appear in at least one user's recommendations:

$$\text{CatalogCoverage} = \frac{|N_r|}{|N_t|}$$

Where:
- $N_r$ is the set of items appearing in all recommendation lists
- $N_t$ is the set of all items in the historical data (catalog)

A higher value indicates that the recommender system exposes more items from the catalog.

Sources: [examples/03_evaluate/als_movielens_diversity_metrics.ipynb:50-67]().

### Distributional Coverage

Distributional coverage measures how equally different items are recommended across all users:

$$\text{DistributionalCoverage} = -\sum_{i \in N_t} p(i|R) \log_2 p(i|R)$$

Where:
- $p(i|R) = \frac{|M_r(i)|}{|\text{reco\_df}|}$ is the probability that item $i$ is observed among all recommendation lists
- $M_r(i)$ is the set of users who are recommended item $i$

This is essentially the entropy of the item distribution in the recommendations. Higher values indicate more balanced distribution.

Sources: [examples/03_evaluate/als_movielens_diversity_metrics.ipynb:50-67]().

### Novelty

Novelty measures how uncommon or unpopular the recommended items are:

$$p(i) = \frac{|M_t(i)|}{|\text{train\_df}|}$$

$$\text{novelty}(i) = -\log_2 p(i)$$

$$\text{novelty} = \sum_{i \in N_r} \frac{|M_r(i)|}{|\text{reco\_df}|} \text{novelty}(i)$$

Where:
- $M_t(i)$ is the set of users who have interacted with item $i$ in the historical data
- A higher value indicates that the recommender is suggesting more novel (less popular) items

Sources: [examples/03_evaluate/als_movielens_diversity_metrics.ipynb:98-115]().

### Diversity (Intra-list Similarity)

Diversity measures how dissimilar the items are within each user's recommendation list:

$$\text{Cosine Similarity}(i,j) = \frac{|M_t^{l(i,j)}|}{\sqrt{|M_t^{l(i)}|} \sqrt{|M_t^{l(j)}|}}$$

$$\text{IL} = \frac{1}{|M|} \sum_{u \in M} \frac{1}{\binom{N_r(u)}{2}} \sum_{i,j \in N_r(u),\, i<j} \text{Cosine Similarity}(i,j)$$

$$\text{diversity} = 1 - \text{IL}$$

Where:
- $M_t^{l(i)}$ denotes the set of users who liked item $i$
- $M_t^{l(i,j)}$ denotes the set of users who liked both items $i$ and $j$
- $M$ is the set of all users
- $N_r(u)$ is the set of recommendations for user $u$
- A higher value indicates greater diversity in recommendation lists

Sources: [examples/03_evaluate/als_movielens_diversity_metrics.ipynb:74-91]().

### Serendipity

Serendipity measures the "unexpectedness" or "surprise" of recommendations that are also relevant:

$$\text{expectedness}(i|u) = \frac{1}{|N_t(u)|} \sum_{j \in N_t(u)} \text{Cosine Similarity}(i,j)$$

$$\text{serendipity} = \frac{1}{|M|} \sum_{u \in M_r} \frac{1}{|N_r(u)|} \sum_{i \in N_r(u)} (1 - \text{expectedness}(i|u)) \cdot \text{relevance}(i)$$

Where:
- $N_t(u)$ is the set of items user $u$ has interacted with in the historical data
- $\text{relevance}(i)$ indicates whether the item is relevant to the user (often 0 or 1)
- A higher value indicates more serendipitous recommendations

Sources: [examples/03_evaluate/als_movielens_diversity_metrics.ipynb:117-134]().

## Implementation in Recommenders Library

The diversity metrics are implemented in the `SparkDiversityEvaluation` class, which works with Spark DataFrames.

```mermaid
classDiagram
    class SparkDiversityEvaluation {
        +train_df
        +reco_df
        +item_feature_df
        +item_sim_measure
        +col_user
        +col_item
        +col_relevance
        +catalog_coverage()
        +distributional_coverage()
        +historical_item_novelty()
        +novelty()
        +diversity()
        +user_diversity()
        +user_item_serendipity()
        +user_serendipity()
        +serendipity()
    }
```

Sources: [recommenders/evaluation/spark_evaluation.py:488-560]().

### Initialization Parameters

- `train_df`: DataFrame with historical user-item interactions
- `reco_df`: DataFrame with recommended items for each user
- `item_feature_df`: (Optional) DataFrame with item features for computing similarity
- `item_sim_measure`: Method for calculating item similarity ("item_cooccurrence_count" or "item_feature_vector")
- `col_user`: Column name for user IDs
- `col_item`: Column name for item IDs
- `col_relevance`: (Optional) Column indicating if recommendation is relevant

Sources: [recommenders/evaluation/spark_evaluation.py:488-607]().

## Usage Example

Below is the typical workflow for evaluating diversity metrics:

```mermaid
flowchart TD
    A["Load Data"] --> B["Split Data<br>into Train/Test Sets"]
    B --> C["Train Recommendation Model"]
    C --> D["Generate Recommendations"]
    D --> E["Create SparkDiversityEvaluation<br>Instance"]
    E --> F["Calculate Diversity Metrics"]
    
    F --> G1["catalog_coverage()"]
    F --> G2["distributional_coverage()"]
    F --> G3["novelty()"]
    F --> G4["diversity()"]
    F --> G5["serendipity()"]
    
    G1 & G2 & G3 & G4 & G5 --> H["Compare and Analyze Results"]
```

Sources: [examples/03_evaluate/als_movielens_diversity_metrics.ipynb:136-193](). [examples/03_evaluate/als_movielens_diversity_metrics.ipynb:564-682]().

### Code Example

To evaluate diversity metrics, you need:
1. A training dataset with user-item interactions
2. A recommendation dataset with predicted items for each user

```python
# Initialize diversity evaluator
diversity_eval = SparkDiversityEvaluation(
    train_df=train_df, 
    reco_df=reco_df,
    col_user="UserId", 
    col_item="MovieId"
)

# Calculate diversity metrics
catalog_cov = diversity_eval.catalog_coverage()
dist_cov = diversity_eval.distributional_coverage()
novelty = diversity_eval.novelty()
diversity = diversity_eval.diversity()
serendipity = diversity_eval.serendipity()
```

Sources: [examples/03_evaluate/als_movielens_diversity_metrics.ipynb:665-673]().

## Trade-offs Between Accuracy and Diversity

There's typically a trade-off between recommendation accuracy and diversity:

```mermaid
graph LR
    subgraph "Optimization Goals"
        A["Accuracy Metrics<br>- Precision@k<br>- Recall@k<br>- NDCG@k<br>- MAE"] 
        B["Diversity Metrics<br>- Catalog Coverage<br>- Distributional Coverage<br>- Novelty<br>- Diversity<br>- Serendipity"]
    end
    
    A <-->|"Trade-off"| B
    
    C["Popular Item<br>Recommenders"] --> A
    D["Random<br>Recommenders"] --> B
    E["Hybrid<br>Approaches"] --> F["Balanced Performance"]
```

Recommender systems often need to balance these competing objectives:

1. **Accuracy-focused systems** (like ALS) tend to recommend popular items that users are likely to interact with, leading to high accuracy but low diversity
2. **Diversity-focused systems** may recommend more varied and novel items, potentially at the expense of accuracy
3. **Business considerations** may influence which metrics to prioritize:
   - Content discovery platforms may favor diversity and serendipity
   - E-commerce sites may prioritize accuracy for immediate conversions

Sources: [examples/03_evaluate/als_movielens_diversity_metrics.ipynb:41-44]().

## Considerations for Using Diversity Metrics

- **Complementary evaluation**: Use diversity metrics alongside traditional accuracy metrics for a comprehensive evaluation
- **Context matters**: The relative importance of diversity metrics depends on the specific application and business goals
- **User experience**: While not directly measured by these metrics, the ultimate goal is to improve user satisfaction through a balanced recommendation approach
- **Long-tail promotion**: Diversity metrics can help evaluate strategies to promote long-tail items that might otherwise remain undiscovered

Sources: [examples/03_evaluate/als_movielens_diversity_metrics.ipynb:45-47](). [recommenders/evaluation/spark_evaluation.py:515-530]().

## Relation to Other Evaluation Components

The diversity metrics complement the rating and ranking metrics within the overall evaluation framework:

```mermaid
flowchart TD
    subgraph "Recommender Evaluation Framework"
        A["Rating Metrics<br>- RMSE<br>- MAE<br>- R-squared"]
        B["Ranking Metrics<br>- Precision@k<br>- Recall@k<br>- NDCG@k<br>- MAP@k"]
        C["Diversity Metrics<br>- Catalog Coverage<br>- Distributional Coverage<br>- Novelty<br>- Diversity<br>- Serendipity"]
    end
    
    D["Train/Test Data"] --> A & B & C
    E["Recommendation Algorithm"] --> A & B & C
    
    A & B & C --> F["Overall System Evaluation"]
```

Sources: [recommenders/evaluation/spark_evaluation.py]().

---

# Page: Examples and Notebooks

# Examples and Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NEWS.md](NEWS.md)
- [README.md](README.md)
- [SETUP.md](SETUP.md)
- [examples/00_quick_start/README.md](examples/00_quick_start/README.md)
- [recommenders/__init__.py](recommenders/__init__.py)

</details>



This page provides an overview of the examples and notebooks in the Recommenders repository, which demonstrate how to build, evaluate, and deploy recommendation systems using the library's tools and algorithms. These examples serve as practical guides for implementing various recommendation approaches, from quick start demonstrations to in-depth implementations.

For information on installation and setup requirements to run these examples, see [Installation and Setup](#1.1).

## Organization of Examples

The examples in the Recommenders repository are organized according to the typical workflow for building recommendation systems:

```mermaid
graph TD
    subgraph "Example Organization"
        A["Examples"] --> B["00_quick_start"]
        A --> C["01_prepare_data"]
        A --> D["02_model"]
        A --> E["03_evaluate"]
        A --> F["04_model_select_and_optimize"]
        A --> G["05_operationalize"]
        A --> H["06_benchmarks"]
        
        B --> B1["Simple end-to-end examples"]
        
        C --> C1["Data Loading"]
        C --> C2["Data Splitting"]
        C --> C3["Data Processing"]
        
        D --> D1["model_collaborative_filtering"]
        D --> D2["model_content_based_filtering"]
        
        E --> E1["Rating Metrics"]
        E --> E2["Ranking Metrics"]
        E --> E3["Diversity Metrics"]
        
        F --> F1["Hyperparameter Tuning"]
        F --> F2["Model Comparison"]
        
        G --> G1["AzureML Deployment"]
        G --> G2["Batch Scoring"]
        
        H --> H1["Algorithm Benchmarks"]
    end
```

Sources: [README.md:30-36]()

## Quick Start Examples

The Quick Start examples provide simple demonstrations of various algorithms, showing end-to-end recommendation pipelines with minimal code. These notebooks are ideal for users who want to quickly understand how to implement a specific algorithm.

The table below shows the main quick start examples available:

| Notebook | Algorithm | Dataset | Environment | Description |
|----------|-----------|---------|------------|-------------|
| als_movielens.ipynb | ALS | MovieLens | PySpark | Matrix factorization with Alternating Least Squares |
| sar_movielens.ipynb | SAR | MovieLens | Python CPU | Simple Algorithm for Recommendation |
| ncf_movielens.ipynb | NCF | MovieLens | Python CPU/GPU | Neural Collaborative Filtering |
| dkn_MIND.ipynb | DKN | MIND | Python CPU/GPU | Deep Knowledge-Aware Network for news recommendation |
| lightgbm_tinycriteo.ipynb | LightGBM | Criteo | Python CPU | Gradient Boosting Tree for prediction |
| xdeepfm_criteo.ipynb | xDeepFM | Criteo | Python CPU/GPU | Extreme Deep Factorization Machine |
| sequential_recsys_amazondataset.ipynb | A2SVD, Caser, GRU, NextItNet, SLi-Rec | Amazon | Python CPU/GPU | Sequential recommendation models |

Sources: [README.md:32-36](), [examples/00_quick_start/README.md:1-42]()

## Example Workflow Flow

The following diagram illustrates the typical workflow found in most examples, showing how components from the repository are used in each step:

```mermaid
flowchart LR
    subgraph "Example Workflow"
        A["Data Loading"] --> B["Data Splitting"]
        B --> C["Model Creation"]
        C --> D["Model Training"]
        D --> E["Evaluation"]
        E --> F["Hyperparameter Tuning"]
        F --> G["Operationalization"]
        
        A1["recommenders.datasets"] --> A
        B1["recommenders.evaluation.python_evaluation"] --> B
        C1["recommenders.models"] --> C
        D1["recommenders.models"] --> D
        E1["recommenders.evaluation"] --> E
        F1["recommenders.tuning"] --> F
        G1["recommenders.utils.notebook_utils"] --> G
    end
```

Sources: [README.md:30-38]()

## Mapping Algorithms to Example Notebooks

This diagram maps the main recommendation algorithms to their respective example notebooks:

```mermaid
graph TD
    subgraph "Algorithm to Notebook Mapping"
        A["Recommendation Algorithms"] --> B["Collaborative Filtering"]
        A --> C["Content-Based Filtering"]
        A --> D["Sequential Recommendation"]
        
        B --> B1["ALS"]
        B --> B2["SAR"]
        B --> B3["NCF"]
        B --> B4["SVD"]
        B --> B5["LightGCN"]
        
        C --> C1["DKN"]
        C --> C2["LightGBM"]
        C --> C3["TF-IDF"]
        
        D --> D1["SLi-Rec"]
        D --> D2["GRU4Rec"]
        D --> D3["SASRec"]
        D --> D4["Caser"]
        
        B1 --> B1a["examples/00_quick_start/als_movielens.ipynb"]
        B1 --> B1b["examples/02_model_collaborative_filtering/als_deep_dive.ipynb"]
        
        B2 --> B2a["examples/00_quick_start/sar_movielens.ipynb"] 
        B2 --> B2b["examples/02_model_collaborative_filtering/sar_deep_dive.ipynb"]
        
        B3 --> B3a["examples/00_quick_start/ncf_movielens.ipynb"]
        B3 --> B3b["examples/02_model_collaborative_filtering/ncf_deep_dive.ipynb"]
        
        B5 --> B5a["examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb"]
        
        C1 --> C1a["examples/00_quick_start/dkn_MIND.ipynb"]
        C1 --> C1b["examples/02_model_content_based_filtering/dkn_deep_dive.ipynb"]
        
        C2 --> C2a["examples/00_quick_start/lightgbm_tinycriteo.ipynb"]
        
        C3 --> C3a["examples/00_quick_start/tfidf_covid.ipynb"]
        
        D1 --> D1a["examples/00_quick_start/sequential_recsys_amazondataset.ipynb"]
    end
```

Sources: [README.md:80-118]()

## Example Categories

### Data Preparation Examples

The data preparation examples demonstrate how to load, process, and split data for recommendation systems:

- Loading datasets (MovieLens, Criteo, MIND, etc.)
- Data splitting strategies (random, chronological, stratified)
- Feature engineering techniques
- Data preprocessing and normalization

Sources: [README.md:32]()

### Model Building Examples

The model building examples are organized by algorithm type and show how to implement different recommendation approaches:

#### Collaborative Filtering

Examples that demonstrate algorithms using user-item interactions:

- Matrix Factorization approaches (ALS, SVD)
- Neural Collaborative Filtering (NCF)
- Graph-based methods (LightGCN)
- Memory-based methods (SAR)

#### Content-Based Filtering

Examples that use item or user features:

- Knowledge-aware methods (DKN)
- Tree-based methods (LightGBM)
- Text-based methods (TF-IDF)

#### Deep Learning Models

Examples showcasing advanced neural network architectures:

- News recommendation models (NAML, NRMS, LSTUR, NPA)
- Sequential recommendation models (SLi-Rec, GRU4Rec, SASRec)
- Hybrid models (Wide & Deep, xDeepFM)

Sources: [README.md:33-34](), [README.md:80-118]()

### Evaluation Examples

The evaluation examples demonstrate how to assess recommendation model performance:

- Rating prediction metrics (RMSE, MAE, R²)
- Ranking metrics (Precision@k, Recall@k, NDCG@k, MAP@k)
- Diversity metrics (coverage, novelty, serendipity)

Sources: [README.md:34]()

### Model Selection and Optimization Examples

These examples show how to tune and optimize recommendation models:

- Hyperparameter tuning techniques
- Model selection strategies
- Cross-validation approaches

Sources: [README.md:35]()

### Operationalization Examples

Examples demonstrating how to deploy recommendation models to production:

- Deployment on Azure Machine Learning
- Batch scoring pipelines
- Real-time recommendation APIs

Sources: [README.md:36]()

## Benchmarks

The benchmarks provide standardized comparisons of algorithm performance on common datasets:

```mermaid
graph TD
    subgraph "Benchmark Structure"
        A["Benchmarks"] --> B["Dataset Preparation"]
        B --> C["Algorithm Training"]
        C --> D["Performance Evaluation"]
        D --> E["Metric Comparison"]
        
        F["examples/06_benchmarks/movielens.ipynb"] -.-> A
        
        G["MovieLens Dataset"] -.-> B
        
        H["ALS, SAR, NCF, BiVAE, BPR, FastAI, LightGCN, SVD"] -.-> C
        
        I["MAP, nDCG@k, Precision@k, Recall@k, RMSE, MAE, R²"] -.-> D
    end
```

The [movielens benchmark notebook](examples/06_benchmarks/movielens.ipynb) evaluates multiple algorithms on the MovieLens dataset, allowing users to compare performance across different metrics.

Benchmark results for the MovieLens 100k dataset (as of repository version 1.2.1):

| Algorithm | MAP | nDCG@k | Precision@k | Recall@k | RMSE | MAE |
|-----------|-----|--------|-------------|----------|------|-----|
| ALS | 0.004732 | 0.044239 | 0.048462 | 0.017796 | 0.965038 | 0.753001 |
| BiVAE | 0.146126 | 0.475077 | 0.411771 | 0.219145 | N/A | N/A |
| BPR | 0.132478 | 0.441997 | 0.388229 | 0.212522 | N/A | N/A |
| FastAI | 0.025503 | 0.147866 | 0.130329 | 0.053824 | 0.943084 | 0.744337 |
| LightGCN | 0.088526 | 0.419846 | 0.379626 | 0.144336 | N/A | N/A |
| NCF | 0.107720 | 0.396118 | 0.347296 | 0.180775 | N/A | N/A |
| SAR | 0.110591 | 0.382461 | 0.330753 | 0.176385 | 1.253805 | 1.048484 |
| SVD | 0.012873 | 0.095930 | 0.091198 | 0.032783 | 0.938681 | 0.742690 |

Sources: [README.md:128-142]()

## Running the Examples

### Setup Requirements

To run the examples, you need to set up your environment with the necessary dependencies:

1. **Core Package** (CPU examples): `pip install recommenders`
2. **GPU Package** (GPU-accelerated examples): `pip install recommenders[gpu]`
3. **Spark Package** (Spark-based examples): `pip install recommenders[spark]`
4. **Experimental Features**: `pip install recommenders[experimental]`

For detailed setup instructions, refer to the [Setup Guide](SETUP.md).

Sources: [README.md:44-69](), [SETUP.md:11-18]()

### Environment Selection

Examples are designed to run in different environments based on the algorithm type:

```mermaid
flowchart TD
    subgraph "Environment Selection"
        A["Select Example"] --> B{"Determine Environment"}
        
        B -->|"ALS, SAR (PySpark)"| C["Spark Environment"]
        B -->|"NCF, DKN, xDeepFM (GPU accelerated)"| D["GPU Environment"]
        B -->|"SAR, SVD, LightGBM (CPU)"| E["CPU Environment"]
        
        C --> F["pip install recommenders[spark]"]
        D --> G["pip install recommenders[gpu]"]
        E --> H["pip install recommenders"]
        
        F & G & H --> I["Run Example"]
    end
```

When running examples, make sure to use the appropriate environment:

- **CPU Examples**: Core package with standard Python environment
- **GPU Examples**: GPU package with CUDA support
- **Spark Examples**: Spark package with a configured Spark environment

Sources: [README.md:56-69](), [SETUP.md:20-52]()

## Contributing New Examples

If you want to contribute new examples to the Recommenders repository, follow these guidelines:

1. Ensure the example demonstrates a useful recommendation technique
2. Make sure the notebook is well-documented with comments and markdown explanations
3. Include information about the dataset, algorithm, and expected outcomes
4. Add appropriate evaluation metrics for the recommendation task
5. Test the notebook to ensure it runs without errors

For more details on contributing, see the [Development and Contribution](#5) page.

Sources: [CONTRIBUTING.md:40-71]()

## Example Resources

The examples use several key resources from the Recommenders library:

1. **Datasets**: Standard recommendation datasets like MovieLens, Criteo, and MIND
2. **Evaluation Metrics**: Functions for measuring recommendation quality
3. **Algorithm Implementations**: Ready-to-use recommendation algorithms
4. **Utilities**: Helper functions for data processing and visualization

The examples serve as both educational resources for learning about recommendation systems and practical starting points for building custom recommendation solutions.

Sources: [README.md:38]()

---

# Page: Quick Start Examples

# Quick Start Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/00_quick_start/README.md](examples/00_quick_start/README.md)
- [examples/00_quick_start/als_movielens.ipynb](examples/00_quick_start/als_movielens.ipynb)
- [examples/00_quick_start/sar_movielens.ipynb](examples/00_quick_start/sar_movielens.ipynb)
- [examples/00_quick_start/sar_movielens_with_azureml.ipynb](examples/00_quick_start/sar_movielens_with_azureml.ipynb)
- [examples/02_model_collaborative_filtering/als_deep_dive.ipynb](examples/02_model_collaborative_filtering/als_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/baseline_deep_dive.ipynb](examples/02_model_collaborative_filtering/baseline_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/cornac_bivae_deep_dive.ipynb](examples/02_model_collaborative_filtering/cornac_bivae_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/cornac_bpr_deep_dive.ipynb](examples/02_model_collaborative_filtering/cornac_bpr_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/sar_deep_dive.ipynb](examples/02_model_collaborative_filtering/sar_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/surprise_svd_deep_dive.ipynb](examples/02_model_collaborative_filtering/surprise_svd_deep_dive.ipynb)
- [examples/02_model_content_based_filtering/mmlspark_lightgbm_criteo.ipynb](examples/02_model_content_based_filtering/mmlspark_lightgbm_criteo.ipynb)
- [examples/02_model_content_based_filtering/vowpal_wabbit_deep_dive.ipynb](examples/02_model_content_based_filtering/vowpal_wabbit_deep_dive.ipynb)
- [examples/03_evaluate/als_movielens_diversity_metrics.ipynb](examples/03_evaluate/als_movielens_diversity_metrics.ipynb)
- [examples/05_operationalize/als_movie_o16n.ipynb](examples/05_operationalize/als_movie_o16n.ipynb)
- [examples/06_benchmarks/README.md](examples/06_benchmarks/README.md)
- [examples/06_benchmarks/benchmark_utils.py](examples/06_benchmarks/benchmark_utils.py)
- [examples/06_benchmarks/movielens.ipynb](examples/06_benchmarks/movielens.ipynb)
- [recommenders/models/fastai/fastai_utils.py](recommenders/models/fastai/fastai_utils.py)
- [recommenders/utils/spark_utils.py](recommenders/utils/spark_utils.py)
- [tests/smoke/examples/test_notebooks_gpu.py](tests/smoke/examples/test_notebooks_gpu.py)

</details>



This page provides an overview of the quick start examples available in the Recommenders library. These examples are designed to demonstrate the basic usage of different recommendation algorithms with minimal setup, making them ideal for new users who want to quickly understand how to use the library's components. For more in-depth explanations of specific algorithms, see the [Deep Dive Notebooks](#4.2).

The quick start examples showcase how to build complete recommendation pipelines, including data preparation, model training, and evaluation using various algorithms implemented in the library.

## Available Quick Start Examples

The Recommenders library offers a variety of quick start examples covering different recommendation approaches and environments:

| Example | Algorithm Type | Dataset | Environment | Description |
|---------|---------------|---------|-------------|-------------|
| ALS | Collaborative Filtering | MovieLens | PySpark | Matrix factorization using Alternating Least Squares |
| SAR | Collaborative Filtering | MovieLens | Python CPU | Simple Algorithm for Recommendations |
| FastAI | Collaborative Filtering | MovieLens | Python CPU/GPU | Recommendation using FastAI's collaborative filtering |
| NCF | Collaborative Filtering | MovieLens | Python CPU/GPU | Neural Collaborative Filtering |
| LightGBM | Content-Based | Criteo | Python CPU | Gradient boosting for click-through rate prediction |
| DKN | Content-Based | MIND | Python CPU/GPU | Deep Knowledge-aware Network for news recommendation |
| NAML | Content-Based | MIND | Python CPU/GPU | Neural News Recommendation with Attentive Multi-View Learning |
| Wide & Deep | Hybrid | MovieLens | Python CPU/GPU | Wide linear models and deep neural networks |
| xDeepFM | Hybrid | Criteo | Python CPU/GPU | Extreme Deep Factorization Machine |

Sources:
- [examples/00_quick_start/README.md:1-42]()
- [examples/06_benchmarks/movielens.ipynb:15-61]()

## Typical Structure of Quick Start Examples

Most quick start examples follow a similar structure that demonstrates the core workflow for recommendation systems:

```mermaid
flowchart TD
    subgraph "Quick Start Workflow"
        A["1. Data Loading"] --> B["2. Data Preparation"]
        B --> C["3. Train-Test Split"]
        C --> D["4. Model Configuration"]
        D --> E["5. Model Training"]
        E --> F["6. Model Evaluation"]
        F --> G["7. Recommendation Generation"]
    end
```

Each example focuses on a specific algorithm but follows this general pattern, allowing users to understand both the algorithm's specifics and the overall recommendation workflow.

Sources:
- [examples/00_quick_start/sar_movielens.ipynb:94-116]()
- [examples/00_quick_start/als_movielens.ipynb:72-118]()

## Key Components of Quick Start Examples

```mermaid
graph TD
    subgraph "Recommenders Library Components Used in Quick Starts"
        A["Data Loading"] --> A1["recommenders.datasets.movielens.load_pandas_df()"]
        A["Data Loading"] --> A2["recommenders.datasets.movielens.load_spark_df()"]
        
        B["Data Splitting"] --> B1["recommenders.datasets.python_splitters.python_stratified_split()"]
        B["Data Splitting"] --> B2["recommenders.datasets.spark_splitters.spark_random_split()"]
        
        C["Model Implementation"] --> C1["recommenders.models.sar.SAR"]
        C["Model Implementation"] --> C2["PySpark ALS"]
        C["Model Implementation"] --> C3["recommenders.models.ncf.ncf_singlenode.NCF"]
        
        D["Model Evaluation"] --> D1["recommenders.evaluation.python_evaluation"]
        D["Model Evaluation"] --> D2["recommenders.evaluation.spark_evaluation"]
        
        E["Utilities"] --> E1["recommenders.utils.timer.Timer"]
        E["Utilities"] --> E2["recommenders.utils.spark_utils.start_or_get_spark()"]
    end
```

Sources:
- [examples/00_quick_start/sar_movielens.ipynb:58-88]()
- [examples/00_quick_start/als_movielens.ipynb:45-71]()
- [examples/06_benchmarks/benchmark_utils.py:22-66]()

### Example: Data Loading and Preparation

Most quick start examples begin with loading a dataset (typically MovieLens) and preparing it for the recommendation algorithm:

```mermaid
flowchart LR
    subgraph "Data Loading and Preparation"
        A["Load Dataset"] --> B["Define Schema"]
        B --> C["Train-Test Split"]
        C --> D["Prepare for Algorithm"]
    end
    
    A --> A1["load_pandas_df() for CPU algorithms"]
    A --> A2["load_spark_df() for Spark algorithms"]
    
    C --> C1["python_stratified_split() for CPU"]
    C --> C2["spark_random_split() for Spark"]
    
    D --> D1["Specific preparation for algorithm requirements"]
```

Sources:
- [examples/00_quick_start/sar_movielens.ipynb:181-249]()
- [examples/00_quick_start/als_movielens.ipynb:173-213]()
- [examples/06_benchmarks/benchmark_utils.py:74-208]()

## SAR Quick Start Example

The Simple Algorithm for Recommendation (SAR) quick start demonstrates a collaborative filtering approach that provides easily explainable recommendations based on similarity between items that users have interacted with.

### SAR Implementation Components

```mermaid
graph TD
    subgraph "SAR Algorithm Implementation"
        A["SAR Model"] --> B["Item Co-occurrence Matrix"]
        A --> C["User Affinity Matrix"]
        B --> D["Item Similarity Matrix"]
        C --> E["Recommendation Score"]
        D --> E
        E --> F["Top-K Recommendations"]
    end
    
    B --> B1["Matrix showing how often items appear together"]
    D --> D1["Similarity options: Jaccard, lift, counts"]
    C --> C1["User-item interactions with optional time decay"]
    E --> E1["Computed as: Affinity Matrix × Similarity Matrix"]
    F --> F1["Optional removal of already seen items"]
```

Sources:
- [examples/00_quick_start/sar_movielens.ipynb:16-33]()
- [examples/02_model_collaborative_filtering/sar_deep_dive.ipynb:26-87]()

### SAR Quick Start Workflow

```mermaid
flowchart TD
    A["Load MovieLens Data\n(movielens.load_pandas_df)"] --> B["Split Data\n(python_stratified_split)"]
    B --> C["Initialize SAR\n(recommenders.models.sar.SAR)"]
    C --> D["Train Model\n(model.fit)"]
    D --> E["Generate Recommendations\n(model.recommend_k_items)"]
    E --> F["Evaluate Model\n(precision_at_k, recall_at_k, etc.)"]
```

The SAR quick start example:
1. Loads the MovieLens dataset
2. Splits the data into training and test sets
3. Instantiates the SAR algorithm with parameters for similarity type and time decay
4. Trains the model on the training data
5. Generates top-k recommendations for each user
6. Evaluates the model using ranking metrics

Sources:
- [examples/00_quick_start/sar_movielens.ipynb:305-450]()

## ALS Quick Start Example

The Alternating Least Squares (ALS) quick start demonstrates a matrix factorization approach for collaborative filtering implemented in PySpark, which is suitable for large-scale distributed datasets.

### ALS Implementation Components

```mermaid
graph TD
    subgraph "ALS Algorithm Implementation"
        A["ALS Model"] --> B["Latent Factors Matrix for Users"]
        A --> C["Latent Factors Matrix for Items"]
        B --> D["Rating Prediction"]
        C --> D
        D --> E["Top-K Recommendations"]
    end
    
    A --> A1["pyspark.ml.recommendation.ALS"]
    B --> B1["User preferences in latent space"]
    C --> C1["Item characteristics in latent space"]
    D --> D1["Predicted rating: user_factor · item_factor"]
    E --> E1["Get highest predicted ratings for each user"]
```

Sources:
- [examples/00_quick_start/als_movielens.ipynb:16-28]()
- [examples/02_model_collaborative_filtering/als_deep_dive.ipynb:32-57]()

### ALS Quick Start Workflow

```mermaid
flowchart TD
    A["Set up Spark Context\n(start_or_get_spark)"] --> B["Load MovieLens Data\n(movielens.load_spark_df)"]
    B --> C["Split Data\n(spark_random_split)"]
    C --> D["Configure ALS Model\n(pyspark.ml.recommendation.ALS)"]
    D --> E["Train Model\n(als.fit)"]
    E --> F["Generate Predictions\n(model.transform)"]
    F --> G1["Evaluate Rating Metrics\n(SparkRatingEvaluation)"]
    F --> G2["Evaluate Ranking Metrics\n(SparkRankingEvaluation)"]
```

The ALS quick start example:
1. Sets up a Spark context
2. Loads the MovieLens dataset as a Spark DataFrame
3. Splits the data into training and test sets
4. Configures an ALS model with parameters like rank, iterations, and regularization
5. Trains the model on the training data
6. Generates predictions for the test data
7. Evaluates the model using both rating and ranking metrics

Sources:
- [examples/00_quick_start/als_movielens.ipynb:101-394]()

## Benchmarking the Quick Start Examples

The library includes benchmarking utilities that allow comparing the performance of different recommendation algorithms across metrics like accuracy, diversity, and execution time.

```mermaid
flowchart LR
    subgraph "Benchmarking Quick Start Examples"
        A["Prepare Algorithm Params"] --> B["Define Metrics"]
        B --> C["Run Benchmarks"]
        C --> D["Compare Results"]
    end
    
    A --> A1["Define algorithm-specific parameters"]
    B --> B1["Rating metrics: RMSE, MAE, etc."]
    B --> B2["Ranking metrics: MAP, NDCG, Precision, Recall"]
    C --> C1["Train and evaluate each algorithm"]
    D --> D1["Compare metrics and execution times"]
```

The benchmark utilities demonstrate how different algorithms from the quick start examples compare on the same datasets, helping users select the most appropriate algorithm for their specific use case.

Sources:
- [examples/06_benchmarks/movielens.ipynb:65-472]()
- [examples/06_benchmarks/benchmark_utils.py:68-412]()

## Using the Quick Start Examples

### Environment Setup

The quick start examples are designed to work in different environments:

1. **Python CPU Environment**: For algorithms like SAR that don't require specialized hardware
2. **Python GPU Environment**: For deep learning-based algorithms like NCF and FastAI
3. **PySpark Environment**: For distributed algorithms like ALS

Each example specifies the required environment in its header. Users should follow the setup instructions in the repository's [SETUP.md]() file to prepare the appropriate environment.

### Customization Options

Each quick start example provides various parameters that can be customized:

- **Data size**: Use different MovieLens dataset sizes (100K, 1M, 10M, 20M)
- **Algorithm parameters**: Tune hyperparameters specific to each algorithm
- **Evaluation metrics**: Select different metrics to evaluate recommendation quality
- **Top-K value**: Adjust the number of recommended items

These customization options allow users to experiment with different configurations and understand how they affect recommendation performance.

### Extending the Examples

The quick start examples can serve as templates for building recommendation systems with custom datasets. By replacing the MovieLens data loading with custom data loading code and adjusting the preprocessing steps, users can apply these algorithms to their own recommendation scenarios.

For more advanced usage and in-depth understanding of the algorithms, users should refer to the Deep Dive Notebooks that provide more detailed explanations and advanced features.

Sources:
- [examples/00_quick_start/README.md:1-42]()

## From Quick Start to Production

```mermaid
flowchart LR
    subgraph "Path to Production"
        A["Explore Quick Start Examples"] --> B["Dive Deeper with Algorithm Deep Dives"]
        B --> C["Benchmark Multiple Algorithms"]
        C --> D["Operationalize with Deployment Examples"]
    end

    A --> A1["Understand basic recommendation workflow"]
    B --> B1["Tune algorithm parameters"]
    C --> C1["Select best algorithm for use case"]
    D --> D1["Deploy as an API service"]
```

The quick start examples are just the beginning of the journey to building production recommendation systems. After understanding the basics from these examples, users can:

1. Explore the algorithm deep dives to understand the theoretical foundations and advanced features
2. Use the benchmarking utilities to compare and select the best algorithm for their specific use case
3. Learn how to operationalize models using the operationalization examples

Some quick starts, like the [SAR with AzureML example](examples/00_quick_start/sar_movielens_with_azureml.ipynb), already demonstrate how to move from experimentation to production deployment.

Sources:
- [examples/00_quick_start/sar_movielens_with_azureml.ipynb:16-41]()
- [examples/05_operationalize/als_movie_o16n.ipynb:14-42]()

---

# Page: Deep Dive Notebooks

# Deep Dive Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/00_quick_start/dkn_MIND.ipynb](examples/00_quick_start/dkn_MIND.ipynb)
- [examples/00_quick_start/fastai_movielens.ipynb](examples/00_quick_start/fastai_movielens.ipynb)
- [examples/00_quick_start/lightgbm_tinycriteo.ipynb](examples/00_quick_start/lightgbm_tinycriteo.ipynb)
- [examples/00_quick_start/lstur_MIND.ipynb](examples/00_quick_start/lstur_MIND.ipynb)
- [examples/00_quick_start/naml_MIND.ipynb](examples/00_quick_start/naml_MIND.ipynb)
- [examples/00_quick_start/npa_MIND.ipynb](examples/00_quick_start/npa_MIND.ipynb)
- [examples/00_quick_start/nrms_MIND.ipynb](examples/00_quick_start/nrms_MIND.ipynb)
- [examples/00_quick_start/rlrmc_movielens.ipynb](examples/00_quick_start/rlrmc_movielens.ipynb)
- [examples/00_quick_start/sar_movielens.ipynb](examples/00_quick_start/sar_movielens.ipynb)
- [examples/00_quick_start/sar_movielens_with_azureml.ipynb](examples/00_quick_start/sar_movielens_with_azureml.ipynb)
- [examples/00_quick_start/sequential_recsys_amazondataset.ipynb](examples/00_quick_start/sequential_recsys_amazondataset.ipynb)
- [examples/00_quick_start/tfidf_covid.ipynb](examples/00_quick_start/tfidf_covid.ipynb)
- [examples/00_quick_start/wide_deep_movielens.ipynb](examples/00_quick_start/wide_deep_movielens.ipynb)
- [examples/00_quick_start/xdeepfm_criteo.ipynb](examples/00_quick_start/xdeepfm_criteo.ipynb)
- [examples/02_model_collaborative_filtering/baseline_deep_dive.ipynb](examples/02_model_collaborative_filtering/baseline_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/cornac_bivae_deep_dive.ipynb](examples/02_model_collaborative_filtering/cornac_bivae_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/cornac_bpr_deep_dive.ipynb](examples/02_model_collaborative_filtering/cornac_bpr_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb](examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/sar_deep_dive.ipynb](examples/02_model_collaborative_filtering/sar_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/surprise_svd_deep_dive.ipynb](examples/02_model_collaborative_filtering/surprise_svd_deep_dive.ipynb)
- [examples/02_model_content_based_filtering/dkn_deep_dive.ipynb](examples/02_model_content_based_filtering/dkn_deep_dive.ipynb)
- [examples/02_model_content_based_filtering/vowpal_wabbit_deep_dive.ipynb](examples/02_model_content_based_filtering/vowpal_wabbit_deep_dive.ipynb)
- [examples/06_benchmarks/README.md](examples/06_benchmarks/README.md)
- [examples/06_benchmarks/benchmark_utils.py](examples/06_benchmarks/benchmark_utils.py)
- [examples/06_benchmarks/movielens.ipynb](examples/06_benchmarks/movielens.ipynb)
- [recommenders/models/fastai/fastai_utils.py](recommenders/models/fastai/fastai_utils.py)
- [tests/smoke/examples/test_notebooks_gpu.py](tests/smoke/examples/test_notebooks_gpu.py)

</details>



## Purpose and Scope

Deep Dive Notebooks provide comprehensive, in-depth explorations of recommendation algorithms and models implemented in the Recommenders library. Unlike the [Quick Start Examples](#4.1) which focus on basic usage patterns, Deep Dive Notebooks delve into theoretical foundations, mathematical formulations, implementation details, and extended usage examples. These notebooks serve as educational resources for understanding the inner workings of recommendation algorithms and as references for advanced usage scenarios.

For benchmark performance comparisons across algorithms, see [Benchmarks](#4.3).

Sources:
- [examples/02_model_content_based_filtering/dkn_deep_dive.ipynb:16-105](examples/02_model_content_based_filtering/dkn_deep_dive.ipynb:16-105)
- [examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb:16-211](examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb:16-211)
- [examples/06_benchmarks/README.md:1-15](examples/06_benchmarks/README.md:1-15)

## Deep Dive Notebooks Organization

The Deep Dive Notebooks are organized by algorithm type and recommendation approach. Each notebook is designed to provide a detailed exploration of a specific algorithm.

```mermaid
flowchart TD
    A["Deep Dive Notebooks"] --> B["Collaborative Filtering"]
    A --> C["Content-Based Filtering"]
    A --> D["Deep Learning Models"]
    
    B --> B1["SAR Deep Dive"]
    B --> B2["Surprise SVD Deep Dive"]
    B --> B3["LightGCN Deep Dive"]
    B --> B4["Cornac BPR Deep Dive"]
    B --> B5["Cornac BiVAE Deep Dive"]
    B --> B6["Baseline Estimation Deep Dive"]
    
    C --> C1["DKN Deep Dive"]
    
    D --> D1["Sequential Models\n(e.g., SLi-Rec)"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources:
- [examples/06_benchmarks/movielens.ipynb:16-60](examples/06_benchmarks/movielens.ipynb:16-60)
- [examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb:16-18](examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb:16-18)
- [examples/02_model_content_based_filtering/dkn_deep_dive.ipynb:16-21](examples/02_model_content_based_filtering/dkn_deep_dive.ipynb:16-21)
- [examples/02_model_collaborative_filtering/cornac_bpr_deep_dive.ipynb:16-20](examples/02_model_collaborative_filtering/cornac_bpr_deep_dive.ipynb:16-20)
- [examples/02_model_collaborative_filtering/cornac_bivae_deep_dive.ipynb:16-18](examples/02_model_collaborative_filtering/cornac_bivae_deep_dive.ipynb:16-18)
- [examples/02_model_collaborative_filtering/sar_deep_dive.ipynb:16-20](examples/02_model_collaborative_filtering/sar_deep_dive.ipynb:16-20)
- [examples/02_model_collaborative_filtering/surprise_svd_deep_dive.ipynb:16-19](examples/02_model_collaborative_filtering/surprise_svd_deep_dive.ipynb:16-19)
- [examples/02_model_collaborative_filtering/baseline_deep_dive.ipynb:16-19](examples/02_model_collaborative_filtering/baseline_deep_dive.ipynb:16-19)
- [examples/00_quick_start/sequential_recsys_amazondataset.ipynb:16-30](examples/00_quick_start/sequential_recsys_amazondataset.ipynb:16-30)

## Typical Structure of a Deep Dive Notebook

Deep Dive Notebooks generally follow a consistent structure, although the specific content may vary based on the algorithm being explored.

```mermaid
flowchart TD
    A["Deep Dive Notebook"] --> B["Introduction and Background"]
    B --> B1["Algorithm Overview"]
    B --> B2["Key Properties"]
    B --> B3["Mathematical Foundations"]
    
    A --> C["Implementation Details"]
    C --> C1["Data Preparation"]
    C --> C2["Model Architecture"]
    C --> C3["Training Procedure"]
    
    A --> D["Experimentation"]
    D --> D1["Hyperparameter Settings"]
    D --> D2["Training and Evaluation"]
    D --> D3["Results Analysis"]
    
    A --> E["Advanced Usage"]
    E --> E1["Custom Configurations"]
    E --> E2["Integration with Other Components"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources:
- [examples/02_model_content_based_filtering/dkn_deep_dive.ipynb:16-105](examples/02_model_content_based_filtering/dkn_deep_dive.ipynb:16-105)
- [examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb:106-221](examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb:106-221)
- [examples/02_model_collaborative_filtering/sar_deep_dive.ipynb:27-41](examples/02_model_collaborative_filtering/sar_deep_dive.ipynb:27-41)

## Key Deep Dive Notebooks

### Collaborative Filtering Models

#### LightGCN Deep Dive

The LightGCN Deep Dive notebook explores a simplified Graph Convolutional Network (GCN) for recommendation systems. It covers:

- Theoretical background on graph networks in recommendation systems
- Light Graph Convolution (LGC) operation
- Layer combination and model prediction methodology
- Matrix form of LightGCN operations
- Model training with Bayesian Personalized Ranking (BPR) loss
- Implementation using TensorFlow
- Performance evaluation on MovieLens dataset

Sources:
- [examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb:106-221](examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb:106-221)
- [examples/06_benchmarks/movielens.ipynb:337-349](examples/06_benchmarks/movielens.ipynb:337-349)

#### SAR Deep Dive

The SAR (Simple Algorithm for Recommendation) Deep Dive notebook provides a detailed explanation of:

- Item co-occurrence and similarity calculation
- User affinity computation
- Time decay application
- Recommendation score generation
- Algorithm implementation and optimization techniques
- Step-by-step walkthrough with code examples

```mermaid
flowchart TD
    subgraph "SAR Algorithm Components"
        A["Input Data"] --> B["Item Co-occurrence Matrix"]
        B --> C["Item Similarity Matrix"]
        A --> D["User Affinity Matrix"]
        C --> E["Recommendation Scores\n(Affinity × Similarity)"]
        D --> E
        E --> F["Top-K Recommendations"]
    end
    
    subgraph "SAR Parameters and Options"
        P1["Similarity Type\n(jaccard, lift, etc.)"]
        P2["Time Decay Coefficient"]
        P3["Threshold"]
        P4["Normalize"]
    end
    
    P1 --> C
    P2 --> D
    P3 --> E
    P4 --> E
```

Sources:
- [examples/02_model_collaborative_filtering/sar_deep_dive.ipynb:27-41](examples/02_model_collaborative_filtering/sar_deep_dive.ipynb:27-41)
- [examples/00_quick_start/sar_movielens.ipynb:16-32](examples/00_quick_start/sar_movielens.ipynb:16-32)

#### Surprise SVD Deep Dive

This notebook explores the Singular Value Decomposition (SVD) algorithm implemented in the Surprise library:

- Matrix factorization concepts and techniques
- Comparison with Alternating Least Squares (ALS)
- Stochastic Gradient Descent (SGD) for optimization
- Hyperparameter tuning considerations
- Implementation and usage with the Surprise package

Sources:
- [examples/02_model_collaborative_filtering/surprise_svd_deep_dive.ipynb:16-28](examples/02_model_collaborative_filtering/surprise_svd_deep_dive.ipynb:16-28)
- [examples/06_benchmarks/movielens.ipynb:286-295](examples/06_benchmarks/movielens.ipynb:286-295)

#### Baseline Deep Dive

The Baseline Deep Dive notebook discusses:

- Importance of establishing baseline performance
- Methods for estimating baseline performance in recommendation systems
- Baseline models for rating prediction and top-k recommendation
- Implementation of simple yet effective baseline approaches
- Interpretation of baseline results for model comparison

Sources:
- [examples/02_model_collaborative_filtering/baseline_deep_dive.ipynb:16-43](examples/02_model_collaborative_filtering/baseline_deep_dive.ipynb:16-43)

#### Cornac BPR and BiVAE Deep Dives

These notebooks explore matrix factorization with Bayesian Personalized Ranking (BPR) and Bilateral Variational Autoencoder (BiVAE) models:

- Theoretical foundations of the algorithms
- Mathematical formulations
- Implementation using the Cornac library
- Usage examples with implicit feedback datasets
- Performance evaluation and analysis

Sources:
- [examples/02_model_collaborative_filtering/cornac_bpr_deep_dive.ipynb:16-20](examples/02_model_collaborative_filtering/cornac_bpr_deep_dive.ipynb:16-20)
- [examples/02_model_collaborative_filtering/cornac_bivae_deep_dive.ipynb:16-18](examples/02_model_collaborative_filtering/cornac_bivae_deep_dive.ipynb:16-18)
- [examples/06_benchmarks/movielens.ipynb:324-336](examples/06_benchmarks/movielens.ipynb:324-336)

### Content-Based Filtering Models

#### DKN Deep Dive

The DKN (Deep Knowledge-aware Network) Deep Dive notebook covers:

- Integration of knowledge graph information for news recommendation
- KCNN (Knowledge-aware CNN) architecture for news representation
- Attention mechanism for user representation
- Data preparation for the MIND dataset
- Model training and evaluation
- Performance analysis and results interpretation

```mermaid
flowchart TD
    subgraph "DKN Architecture"
        I1["News Title"] --> E1["Word Embedding"]
        I1 --> E2["Entity Embedding"]
        E1 --> KCNN["KCNN"]
        E2 --> KCNN
        KCNN --> NE["News Embedding"]
        
        U["User's Click History"] --> UE["User Embeddings"]
        NE --> A["Attention Module"]
        UE --> A
        A --> UR["User Representation"]
        
        NE --> C["Concatenation"]
        UR --> C
        C --> DNN["DNN"]
        DNN --> P["Click Prediction"]
    end
```

Sources:
- [examples/02_model_content_based_filtering/dkn_deep_dive.ipynb:16-105](examples/02_model_content_based_filtering/dkn_deep_dive.ipynb:16-105)
- [examples/00_quick_start/dkn_MIND.ipynb:16-63](examples/00_quick_start/dkn_MIND.ipynb:16-63)

### Deep Learning Models

#### Sequential Recommendation Models

The repository includes several deep dive notebooks for sequential recommendation models, including:

- SLi-Rec (Adaptive User Modeling with Long and Short-Term Preferences)
- LSTM-based approaches for capturing temporal patterns
- Attention mechanisms for dynamic user preference modeling
- Implementation with TensorFlow
- Application to e-commerce datasets

Sources:
- [examples/00_quick_start/sequential_recsys_amazondataset.ipynb:16-30](examples/00_quick_start/sequential_recsys_amazondataset.ipynb:16-30)
- [examples/00_quick_start/lstur_MIND.ipynb:16-63](examples/00_quick_start/lstur_MIND.ipynb:16-63)

## Implementation Details and Integration

The Deep Dive Notebooks not only explain the theoretical aspects of algorithms but also demonstrate their practical implementation and integration with other components of the Recommenders library.

```mermaid
flowchart TD
    subgraph "Recommenders Library Components"
        A["Data Loading and Processing"] --> B["Algorithm Implementation"]
        B --> C["Model Training"]
        C --> D["Evaluation"]
        D --> E["Operationalization"]
    end
    
    subgraph "Deep Dive Integration Points"
        DD1["Data Preparation\nUtilities"]
        DD2["Model Training\nUtilities"]
        DD3["Evaluation\nMetrics"]
        DD4["Utility Functions"]
    end
    
    DD1 --> A
    DD2 --> B
    DD2 --> C
    DD3 --> D
    DD4 --> E
```

Key utility functions and components demonstrated in Deep Dive Notebooks include:

| Component | Description | Example Usage |
|-----------|-------------|---------------|
| `DataModel` classes | Data loading and processing utilities | `ImplicitCF` for LightGCN |
| Training utilities | Model training helper functions | `prepare_hparams` for deep learning models |
| Iterators | Data iteration mechanisms | `DKNTextIterator`, `SequentialIterator` |
| Evaluation metrics | Performance assessment | Rating metrics (RMSE, MAE) and ranking metrics (Precision@k, Recall@k) |
| GPU utilities | GPU acceleration | Model training with TensorFlow/PyTorch on GPU |

Sources:
- [examples/06_benchmarks/benchmark_utils.py:74-93](examples/06_benchmarks/benchmark_utils.py:74-93)
- [examples/06_benchmarks/benchmark_utils.py:286-300](examples/06_benchmarks/benchmark_utils.py:286-300)
- [recommenders/models/fastai/fastai_utils.py:15-30](recommenders/models/fastai/fastai_utils.py:15-30)
- [examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb:351-390](examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb:351-390)

## Environment Requirements

Deep Dive Notebooks often have specific environment requirements based on the algorithms they implement. The following table summarizes the common environments used by different algorithm types:

| Algorithm | Environment | Requirements |
|-----------|-------------|--------------|
| ALS | PySpark | Spark cluster or local Spark installation |
| SAR, SVD | Python CPU | Standard Python environment |
| NCF, LightGCN, BiVAE | Python GPU | CUDA-compatible GPU, TensorFlow/PyTorch |
| FastAI | Python GPU | CUDA-compatible GPU, PyTorch, FastAI |
| DKN, NAML, LSTUR, NRMS, NPA | Python GPU | CUDA-compatible GPU, TensorFlow |
| LightGBM | Python CPU | Standard Python environment |

Sources:
- [examples/06_benchmarks/movielens.ipynb:227-249](examples/06_benchmarks/movielens.ipynb:227-249)
- [examples/06_benchmarks/movielens.ipynb:110-121](examples/06_benchmarks/movielens.ipynb:110-121)
- [examples/02_model_content_based_filtering/dkn_deep_dive.ipynb:138-162](examples/02_model_content_based_filtering/dkn_deep_dive.ipynb:138-162)

## Conclusion

Deep Dive Notebooks provide comprehensive educational resources for understanding the inner workings of recommendation algorithms in the Recommenders library. They bridge the gap between theoretical concepts and practical implementation, offering detailed explanations, mathematical foundations, and code examples. Whether you're interested in collaborative filtering, content-based filtering, or deep learning approaches to recommendation, these notebooks serve as valuable references for advanced usage and model understanding.

To get started with Deep Dive Notebooks:

1. Ensure you have the appropriate environment set up based on the algorithm you want to explore
2. Begin with the corresponding Quick Start example for a simpler introduction
3. Move to the Deep Dive Notebook for a more comprehensive understanding
4. Experiment with different parameters and datasets to gain practical insights

Sources:
- [examples/06_benchmarks/README.md:1-15](examples/06_benchmarks/README.md:1-15)
- [examples/02_model_content_based_filtering/dkn_deep_dive.ipynb:16-105](examples/02_model_content_based_filtering/dkn_deep_dive.ipynb:16-105)
- [examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb:16-211](examples/02_model_collaborative_filtering/lightgcn_deep_dive.ipynb:16-211)

---

# Page: Benchmarks

# Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/00_quick_start/als_movielens.ipynb](examples/00_quick_start/als_movielens.ipynb)
- [examples/00_quick_start/sar_movielens.ipynb](examples/00_quick_start/sar_movielens.ipynb)
- [examples/00_quick_start/sar_movielens_with_azureml.ipynb](examples/00_quick_start/sar_movielens_with_azureml.ipynb)
- [examples/02_model_collaborative_filtering/als_deep_dive.ipynb](examples/02_model_collaborative_filtering/als_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/baseline_deep_dive.ipynb](examples/02_model_collaborative_filtering/baseline_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/cornac_bivae_deep_dive.ipynb](examples/02_model_collaborative_filtering/cornac_bivae_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/cornac_bpr_deep_dive.ipynb](examples/02_model_collaborative_filtering/cornac_bpr_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/sar_deep_dive.ipynb](examples/02_model_collaborative_filtering/sar_deep_dive.ipynb)
- [examples/02_model_collaborative_filtering/surprise_svd_deep_dive.ipynb](examples/02_model_collaborative_filtering/surprise_svd_deep_dive.ipynb)
- [examples/02_model_content_based_filtering/mmlspark_lightgbm_criteo.ipynb](examples/02_model_content_based_filtering/mmlspark_lightgbm_criteo.ipynb)
- [examples/02_model_content_based_filtering/vowpal_wabbit_deep_dive.ipynb](examples/02_model_content_based_filtering/vowpal_wabbit_deep_dive.ipynb)
- [examples/03_evaluate/als_movielens_diversity_metrics.ipynb](examples/03_evaluate/als_movielens_diversity_metrics.ipynb)
- [examples/05_operationalize/als_movie_o16n.ipynb](examples/05_operationalize/als_movie_o16n.ipynb)
- [examples/06_benchmarks/README.md](examples/06_benchmarks/README.md)
- [examples/06_benchmarks/benchmark_utils.py](examples/06_benchmarks/benchmark_utils.py)
- [examples/06_benchmarks/movielens.ipynb](examples/06_benchmarks/movielens.ipynb)
- [recommenders/models/fastai/fastai_utils.py](recommenders/models/fastai/fastai_utils.py)
- [recommenders/utils/spark_utils.py](recommenders/utils/spark_utils.py)
- [tests/smoke/examples/test_notebooks_gpu.py](tests/smoke/examples/test_notebooks_gpu.py)

</details>



The Recommenders library provides benchmarks to systematically compare the performance of different recommendation algorithms across various datasets, environments, and metrics. These benchmarks help users understand the strengths and weaknesses of different algorithms and make informed decisions when selecting an algorithm for their specific use case.

## Overview

The benchmarking infrastructure in Recommenders allows users to:

1. Compare multiple recommendation algorithms using standardized datasets
2. Evaluate performance across different computing environments (CPU, GPU, Spark)
3. Measure various metrics including rating accuracy, ranking quality, and diversity
4. Analyze computational efficiency through training and inference time measurements

```mermaid
flowchart TD
    A["Benchmark Process"] --> B["Load Dataset"]
    B --> C["Split Data"]
    C --> D["Train Algorithms"]
    D --> E["Generate Predictions"]
    E --> F["Evaluate Metrics"]
    F --> G["Compare Results"]
    
    subgraph "Metrics"
        F1["Rating Metrics"] 
        F2["Ranking Metrics"]
        F3["Diversity Metrics"]
        F4["Performance Metrics"]
    end
    
    F --> F1
    F --> F2
    F --> F3
    F --> F4
```

Sources: 
- [examples/06_benchmarks/movielens.ipynb:15-61]()
- [examples/06_benchmarks/README.md:1-14]()

## Benchmark Framework

The Recommenders library provides a flexible benchmarking framework with utility functions that make it easy to set up and run benchmarks for different algorithms. The framework abstracts away the complexities of data preparation, model training, prediction, and evaluation, allowing users to focus on analyzing the results.

```mermaid
graph TD
    subgraph "Benchmark Utilities"
        A1["Data Preparation"] -->  B1["Training Functions"]
        B1 --> C1["Prediction Functions"]
        C1 --> D1["Evaluation Functions"]
    end
    
    subgraph "Algorithms"
        A2["ALS"]
        B2["SVD"]
        C2["SAR"]
        D2["NCF"]
        E2["FastAI"]
        F2["BPR"]
        G2["BiVAE"]
        H2["LightGCN"]
    end
    
    subgraph "Environments"
        A3["Python CPU"]
        B3["Python GPU"]
        C3["PySpark"]
    end
    
    A1 -.-> A2
    A1 -.-> B2
    A1 -.-> C2
    A1 -.-> D2
    A1 -.-> E2
    A1 -.-> F2
    A1 -.-> G2
    A1 -.-> H2
    
    A2 -.-> C3
    B2 -.-> A3
    C2 -.-> A3
    D2 -.-> B3
    E2 -.-> B3
    F2 -.-> A3
    G2 -.-> B3
    H2 -.-> B3
```

Sources:
- [examples/06_benchmarks/benchmark_utils.py:1-413]()
- [examples/06_benchmarks/movielens.ipynb:62-181]()
- [examples/06_benchmarks/movielens.ipynb:226-262]()

### Utilities Structure

The benchmark utilities in `benchmark_utils.py` provide a comprehensive set of functions for each step of the benchmarking process:

1. **Data Preparation**: Functions to prepare training and testing data for each algorithm
2. **Model Training**: Functions to train each algorithm with appropriate parameters
3. **Prediction**: Functions to generate rating predictions and top-k recommendations
4. **Evaluation**: Functions to calculate rating and ranking metrics

These utilities ensure consistency across benchmarks and make it easier to add new algorithms to the comparison.

The main functions and their relationships are shown below:

```mermaid
classDiagram
    class DataPreparation {
        prepare_training_als()
        prepare_training_svd()
        prepare_training_sar()
        prepare_training_fastai()
        prepare_training_ncf()
        prepare_training_cornac()
        prepare_training_lightgcn()
    }
    
    class ModelTraining {
        train_als()
        train_svd()
        train_sar()
        train_fastai()
        train_ncf()
        train_bpr()
        train_bivae()
        train_lightgcn()
    }
    
    class Prediction {
        predict_als()
        predict_svd()
        predict_fastai()
        recommend_k_als()
        recommend_k_svd()
        recommend_k_sar()
        recommend_k_fastai()
        recommend_k_ncf()
        recommend_k_cornac()
        recommend_k_lightgcn()
    }
    
    class Evaluation {
        rating_metrics_pyspark()
        rating_metrics_python()
        ranking_metrics_pyspark()
        ranking_metrics_python()
    }
    
    DataPreparation --> ModelTraining
    ModelTraining --> Prediction
    Prediction --> Evaluation
```

Sources:
- [examples/06_benchmarks/benchmark_utils.py:69-413]()
- [examples/06_benchmarks/movielens.ipynb:370-467]()

## MovieLens Benchmark

The primary benchmark example provided in the library uses the [MovieLens dataset](https://grouplens.org/datasets/movielens/) to compare the performance of various collaborative filtering algorithms.

### Benchmark Setup

The MovieLens benchmark compares the following algorithms:

1. **ALS** (Alternating Least Squares): Matrix factorization implemented in Spark
2. **SVD** (Singular Value Decomposition): Matrix factorization from the Surprise library
3. **SAR** (Smart Adaptive Recommendations): Item-similarity based algorithm
4. **NCF** (Neural Collaborative Filtering): Deep learning-based algorithm
5. **FastAI**: Neural network implementation using the FastAI library
6. **BPR** (Bayesian Personalized Ranking): Ranking optimization algorithm from Cornac
7. **BiVAE** (Bilateral Variational Autoencoder): Generative model from Cornac
8. **LightGCN**: Graph neural network-based recommendation algorithm

The benchmark uses two sizes of the MovieLens dataset:
- **MovieLens 100k**: 100,000 ratings from 943 users on 1,682 items
- **MovieLens 1M**: 1 million ratings from 6,040 users on 3,706 items

```mermaid
flowchart TD
    subgraph "Benchmark Configuration"
        A["Dataset Selection"] --> A1["MovieLens 100k"]
        A --> A2["MovieLens 1M"]
        
        B["Algorithm Selection"] --> B1["ALS"]
        B --> B2["SVD"]
        B --> B3["SAR"]
        B --> B4["NCF"]
        B --> B5["FastAI"]
        B --> B6["BPR"]
        B --> B7["BiVAE"]
        B --> B8["LightGCN"]
        
        C["Environment Mapping"]
        B1 --> C1["PySpark"]
        B2 & B3 & B6 --> C2["Python CPU"]
        B4 & B5 & B7 & B8 --> C3["Python GPU"]
        
        D["Metric Selection"]
        D --> D1["Rating Metrics"]
        D --> D2["Ranking Metrics"]
        D1 --> D1a["RMSE"]
        D1 --> D1b["MAE"]
        D1 --> D1c["R2"]
        D1 --> D1d["Explained Variance"]
        D2 --> D2a["MAP"]
        D2 --> D2b["NDCG@k"]
        D2 --> D2c["Precision@k"]
        D2 --> D2d["Recall@k"]
    end
```

Sources:
- [examples/06_benchmarks/movielens.ipynb:14-61]()
- [examples/06_benchmarks/movielens.ipynb:217-262]()
- [examples/06_benchmarks/README.md:5-14]()

### Running the Benchmark

The benchmark follows these steps:

1. **Load data**: Load the MovieLens dataset of the specified size
2. **Split data**: Divide the data into training (75%) and test (25%) sets
3. **Train models**: Train each algorithm on the training set with pre-defined parameters
4. **Generate predictions**: Use the trained models to predict ratings or recommend items
5. **Evaluate performance**: Calculate metrics and compare algorithm performance

For each algorithm, the benchmark measures:
- **Training time**: Time taken to train the model
- **Prediction time**: Time taken to generate predictions or recommendations
- **Rating metrics**: RMSE, MAE, R², Explained Variance (for algorithms that predict ratings)
- **Ranking metrics**: MAP, NDCG@k, Precision@k, Recall@k (for algorithms that recommend items)

The benchmark configuration is controlled by these parameters:

```python
# Data sizes to benchmark
data_sizes = ["100k", "1m"]

# Algorithms to benchmark
algorithms = ["als", "svd", "sar", "ncf", "fastai", "bpr", "bivae", "lightgcn"]

# Environment mapping
environments = {
    "als": "pyspark",
    "sar": "python_cpu",
    "svd": "python_cpu",
    "fastai": "python_gpu",
    "ncf": "python_gpu",
    "bpr": "python_cpu",
    "bivae": "python_gpu",
    "lightgcn": "python_gpu",
}

# Metrics supported by each algorithm
metrics = {
    "als": ["rating", "ranking"],
    "sar": ["ranking"],
    "svd": ["rating", "ranking"],
    "fastai": ["rating", "ranking"],
    "ncf": ["ranking"],
    "bpr": ["ranking"],
    "bivae": ["ranking"],
    "lightgcn": ["ranking"]
}
```

Sources:
- [examples/06_benchmarks/movielens.ipynb:218-249]()
- [examples/06_benchmarks/movielens.ipynb:740-742]()

## Benchmark Metrics

The benchmarks evaluate algorithms using a comprehensive set of metrics to measure different aspects of recommendation quality:

### Rating Metrics

Rating metrics measure how well an algorithm can predict the exact rating a user would give to an item:

- **RMSE (Root Mean Squared Error)**: Measures the square root of the average squared differences between predicted and actual ratings
- **MAE (Mean Absolute Error)**: Measures the average absolute differences between predicted and actual ratings
- **R² (R-squared)**: Measures the proportion of variance in the ratings that is predictable from the model
- **Explained Variance**: Similar to R², measures how much of the variance in the data is explained by the model

### Ranking Metrics

Ranking metrics measure how well an algorithm can rank items in order of relevance to a user:

- **MAP (Mean Average Precision)**: Measures the average precision across all users
- **NDCG@k (Normalized Discounted Cumulative Gain)**: Measures the ranking quality with higher positions weighted more heavily
- **Precision@k**: Measures the proportion of recommended items that are relevant
- **Recall@k**: Measures the proportion of relevant items that are recommended

### Diversity Metrics

While not included in the primary benchmark, the library also provides diversity metrics to evaluate the variety and novelty of recommendations:

- **Catalog Coverage**: Measures the proportion of items from the catalog that appear in recommendations
- **Distributional Coverage**: Measures how equally different items are recommended
- **Novelty**: Measures how popular or unpopular the recommended items are
- **Diversity**: Measures the dissimilarity of items in the recommendations
- **Serendipity**: Measures the "unexpectedness" of relevant recommendations

```mermaid
graph TD
    A["Recommendation Metrics"] --> B["Rating Metrics"]
    A --> C["Ranking Metrics"]
    A --> D["Diversity Metrics"]
    
    B --> B1["RMSE"]
    B --> B2["MAE"]
    B --> B3["R²"]
    B --> B4["Explained Variance"]
    
    C --> C1["MAP"]
    C --> C2["NDCG@k"]
    C --> C3["Precision@k"]
    C --> C4["Recall@k"]
    
    D --> D1["Catalog Coverage"]
    D --> D2["Distributional Coverage"]
    D --> D3["Novelty"]
    D --> D4["Diversity"]
    D --> D5["Serendipity"]
    
    subgraph "Metric Formulas"
        B1 -- "√(Σ(ŷ - y)²/n)" --> B
        B2 -- "Σ|ŷ - y|/n" --> B
        C2 -- "DCG/IDCG" --> C
        C3 -- "TP/(TP+FP)" --> C
        C4 -- "TP/(TP+FN)" --> C
    end
```

Sources:
- [examples/06_benchmarks/movielens.ipynb:40-60]()
- [examples/03_evaluate/als_movielens_diversity_metrics.ipynb:50-135]()
- [examples/06_benchmarks/benchmark_utils.py:375-412]()

## Benchmark Results

The benchmark generates a comprehensive comparison of algorithm performance across different metrics. Results are organized in a table with the following columns:

- **Data**: Dataset used (MovieLens 100k or 1M)
- **Algo**: Algorithm name
- **K**: Number of top items recommended
- **Train time (s)**: Time taken to train the model
- **Predicting time (s)**: Time taken for rating prediction
- **RMSE, MAE, R2, Explained Variance**: Rating metrics
- **Recommending time (s)**: Time taken to generate top-k recommendations
- **MAP, nDCG@k, Precision@k, Recall@k**: Ranking metrics

The table allows users to compare algorithms based on both accuracy and computational efficiency. Below is an example of how benchmark results might be visualized:

| Data | Algo | Train time (s) | RMSE | MAE | Precision@k | Recall@k | MAP | nDCG@k |
|------|------|---------------|------|-----|-------------|----------|-----|--------|
| 100k | ALS | 6.85 | 0.935 | 0.737 | 0.361 | 0.196 | 0.122 | 0.418 |
| 100k | SAR | 0.33 | - | - | 0.330 | 0.176 | 0.112 | 0.395 |
| 100k | SVD | 4.09 | 0.944 | 0.741 | 0.319 | 0.172 | 0.104 | 0.383 |
| 100k | NCF | 66.83 | - | - | 0.325 | 0.176 | 0.108 | 0.388 |
| 100k | LightGCN | 16.23 | - | - | 0.361 | 0.196 | 0.122 | 0.418 |
| 1M | ALS | 7.04 | 0.878 | 0.692 | 0.375 | 0.176 | 0.108 | 0.414 |
| 1M | SAR | 3.23 | - | - | 0.339 | 0.158 | 0.097 | 0.376 |

Different algorithms show different strengths:

- **ALS** demonstrates good balance between accuracy and training time
- **SAR** has the fastest training time while maintaining competitive ranking metrics
- **SVD** provides good rating predictions but requires more time for recommendations
- **Neural models** (NCF, FastAI, LightGCN) typically require more training time but can achieve strong ranking performance
- **BPR** and **BiVAE** are optimized for ranking tasks and perform well on those metrics

The benchmark results can help users choose the most appropriate algorithm based on their specific requirements, such as:
- Accuracy requirements (rating prediction vs. ranking quality)
- Computational constraints (training time, memory usage)
- Available data (explicit vs. implicit feedback)
- Deployment environment (CPU, GPU, Spark)

Sources:
- [examples/06_benchmarks/movielens.ipynb:700-742]()
- [examples/06_benchmarks/movielens.ipynb:474-494]()

## Advanced Benchmarking

### Diversity Metrics Benchmarking

Beyond accuracy and ranking metrics, the library also provides tools for benchmarking the diversity of recommendations. This is particularly valuable because recommendation systems optimizing solely for accuracy often suffer from popularity bias, recommending only the most popular items.

The diversity metrics implementation compares recommendation algorithms based on:

1. **Coverage**: How well the algorithm covers the available item catalog
2. **Distributional Coverage**: How equally different items are recommended
3. **Novelty**: How unusual or non-obvious the recommendations are
4. **Diversity**: How dissimilar items are within recommendation lists
5. **Serendipity**: How surprising yet relevant the recommendations are

For example, comparing ALS with a random recommender shows an interesting trade-off:

| Algorithm | Precision@k | Recall@k | NDCG@k | MAP | Catalog Coverage | Distributional Coverage | Novelty | Diversity | Serendipity |
|-----------|-------------|----------|--------|-----|-----------------|-------------------------|---------|-----------|-------------|
| ALS | 0.361 | 0.196 | 0.418 | 0.122 | 0.124 | 6.472 | 4.623 | 0.612 | 0.042 |
| Random | 0.081 | 0.042 | 0.097 | 0.026 | 0.342 | 8.743 | 6.135 | 0.853 | 0.031 |

This shows that while ALS performs better on accuracy metrics, the random recommender provides more diverse and novel recommendations, highlighting the trade-off between accuracy and diversity.

Sources:
- [examples/03_evaluate/als_movielens_diversity_metrics.ipynb:40-135]()
- [examples/03_evaluate/als_movielens_diversity_metrics.ipynb:564-614]()

### Cross-Platform Benchmarking

The benchmark framework allows for evaluation across different computing platforms:

1. **Python CPU**: For algorithms like SAR, SVD, and BPR
2. **Python GPU**: For deep learning models like NCF, FastAI, BiVAE, and LightGCN
3. **PySpark**: For distributed computing algorithms like ALS

This cross-platform capability enables users to:
- Compare algorithm performance across different hardware setups
- Understand scaling behavior as data size increases
- Make informed decisions about deployment environments

The environment-specific implementations are abstracted away by the benchmark utilities, making it easy to run the same benchmarks across different platforms without changing the code.

Sources:
- [examples/06_benchmarks/movielens.ipynb:226-248]()
- [examples/06_benchmarks/benchmark_utils.py:14-16]()
- [examples/06_benchmarks/benchmark_utils.py:47-53]()

## Conclusion

The benchmarking framework in the Recommenders library provides a comprehensive way to compare recommendation algorithms across different datasets, metrics, and computing environments. By running these benchmarks, users can make informed decisions about which algorithms best suit their specific recommendation scenarios.

To start using the benchmarks:
1. Refer to the MovieLens benchmark notebook [examples/06_benchmarks/movielens.ipynb]()
2. Use the benchmark utilities in [examples/06_benchmarks/benchmark_utils.py]()
3. Adapt the benchmarks to your specific use case by modifying parameters or adding new algorithms

For more information on specific algorithms, refer to their respective quick start and deep dive notebooks:
- For SAR, see [SAR Quick Start Guide](#4.1)
- For ALS, see [ALS Quick Start Guide](#4.1)
- For diversity evaluation, see [Diversity Metrics Guide](#3.2)

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE.md](.github/ISSUE_TEMPLATE.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/general-ask.md](.github/ISSUE_TEMPLATE/general-ask.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [AUTHORS.md](AUTHORS.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NEWS.md](NEWS.md)
- [README.md](README.md)
- [SETUP.md](SETUP.md)
- [recommenders/__init__.py](recommenders/__init__.py)

</details>



This document provides information for developers who want to contribute to the Recommenders library. It covers how to set up a development environment, understanding the repository structure, the contribution process, pull request guidelines, and project governance. For specific details on testing mechanisms, see [Testing Infrastructure](#5.1), for information about continuous integration and deployment, see [CI/CD Pipeline](#5.2), and for detailed contribution rules and expectations, see [Contribution Guidelines](#5.3).

## Development Environment Setup

There are multiple ways to set up your development environment to contribute to the Recommenders library. This section covers the main approaches.

### Local Development

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Checkout staging Branch"]
    C --> D["Create Feature Branch"]
    D --> E["Install in Dev Mode"]
    E --> F["pip install -e .[dev]"]
    E --> G["pip install -e .[gpu]"]
    E --> H["pip install -e .[spark]"]
    E --> I["pip install -e .[all]"]
    F & G & H & I --> J["Make Changes"]
    J --> K["Run Tests"]
    K --> L["Sign Commits"]
    L --> M["Create PR to staging"]
```

To set up a local development environment:

1. Fork the repository on GitHub
2. Clone your fork locally:
   ```bash
   git clone https://github.com/your-username/recommenders.git
   cd recommenders
   ```
3. Create a branch from the `staging` branch (NOT from `main`):
   ```bash
   git checkout staging
   git pull origin staging
   git checkout -b username/feature-name
   ```
4. Install the package in development mode with the appropriate extras:
   ```bash
   # For basic development
   pip install -e .[dev]
   
   # For GPU development
   pip install -e .[dev,gpu]
   
   # For Spark development
   pip install -e .[dev,spark]
   
   # For all options
   pip install -e .[all]
   ```

Sources: [SETUP.md:131-146](), [CONTRIBUTING.md:23-38]()

### Container-Based Development

The repository supports development using VS Code Dev Containers and GitHub Codespaces.

```mermaid
flowchart TD
    subgraph "Dev Container Options"
        A["devcontainer.json"] --> B["VS Code Dev Containers"]
        A --> C["GitHub Codespaces"]
    end
    
    B --> D["Local Container Development"]
    C --> E["Cloud Development Environment"]
    
    D --> F["Docker"]
    D --> G["VS Code with Remote Extension"]
    E --> H["Web-based VS Code"]
    
    F & G --> I["Local Repository Clone"]
    I --> J["Automatic Container Build"]
    J --> K["Development in Container"]
    
    H --> L["Automatic Repository Clone"]
    L --> M["Automatic Container Build"]
    M --> N["Development in Browser"]
```

#### VS Code Dev Containers

Requirements:
- [Docker](https://docs.docker.com/get-started/get-docker/)
- [VS Code Remote Development Extension Pack](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.vscode-remote-extensionpack)

Steps:
1. Open the repository folder in VS Code
2. VS Code will detect the `.devcontainer/devcontainer.json` file and prompt to reopen in container
3. The container will be built with all required dependencies

#### GitHub Codespaces

1. Go to the [Recommenders repository](https://github.com/recommenders-team/recommenders)
2. Switch to the branch of interest
3. Click "Code" > "Codespaces" > "Create codespace on the branch"

Sources: [SETUP.md:147-231](), [.devcontainer/devcontainer.json]()

## Repository Structure

Understanding the repository structure is essential for effective contribution.

```mermaid
flowchart TD
    A["recommenders Repository"] --> B["recommenders/"]
    A --> C["examples/"]
    A --> D["tests/"]
    A --> E["contrib/"]
    A --> F["tools/"]
    
    B --> B1["__init__.py: Version Info"]
    B --> B2["models/: Algorithm Implementations"]
    B --> B3["datasets/: Data Loading Utilities"]
    B --> B4["evaluation/: Metrics Functions"]
    B --> B5["utils/: Helper Functions"]
    
    C --> C1["00_quick_start/: Basic Examples"]
    C --> C2["01_prepare_data/: Data Preparation"]
    C --> C3["02_model/: Model Implementation"]
    C --> C4["03_evaluate/: Evaluation Examples"]
    C --> C5["04_model_select_and_optimize/: Tuning"]
    C --> C6["05_operationalize/: Deployment"]
    
    D --> D1["unit/: Component Tests"]
    D --> D2["integration/: System Tests"]
    D --> D3["smoke/: Basic Functionality"]
```

| Directory | Purpose |
| --- | --- |
| `recommenders/` | Core package source code |
| `examples/` | Jupyter notebooks demonstrating usage |
| `tests/` | Unit, integration, and smoke tests |
| `contrib/` | Independent or incubating algorithms |
| `tools/` | Utility scripts for development and deployment |
| `.github/` | GitHub templates and workflow definitions |

Sources: [README.md:30-36](), [README.md:122-126]()

## Contribution Process

### Finding an Issue

```mermaid
flowchart TD
    A["Browse Issues"] --> B["existing-issue"]
    A --> C["Create New Issue"]
    C --> D["Issue Templates"]
    D --> E["Bug Report"]
    D --> F["Feature Request"]
    D --> G["General Ask"]
    E & F & G --> H["Issue Created"]
    H --> I["Self-Assign"]
    B --> I
    I --> J["Begin Development"]
```

Begin by finding an issue to work on or creating a new one if needed:
- Browse [open issues](https://github.com/recommenders-team/recommenders/issues)
- Create a new issue using the appropriate template for bugs, features, or questions
- For first-time contributors, look for issues labeled "good first issue"

Sources: [CONTRIBUTING.md:28-28](), [.github/ISSUE_TEMPLATE/bug_report.md](), [.github/ISSUE_TEMPLATE/feature_request.md](), [.github/ISSUE_TEMPLATE/general-ask.md]()

### Making Changes

1. Make your code changes following the project's coding guidelines
2. Add tests for new functionality
3. Update documentation as needed
4. Run tests locally:
   ```bash
   pytest
   ```
5. Sign your commits:
   ```bash
   git commit -s -m "Your commit message"
   ```

Sources: [CONTRIBUTING.md:32-34](), [README.md:143-147]()

### Pull Request Process

```mermaid
flowchart TD
    A["Developer Fork"] --> B["Feature Branch"]
    B --> C["Make Changes"]
    C --> D["Sign Commits"]
    D --> E["Push to Fork"]
    E --> F["Create PR to staging"]
    F --> G["PR Template"]
    G --> H["CI Checks Run"]
    H --> I["Maintainer Review"]
    I --> J["Address Feedback"]
    J --> K["Merge to staging"]
    K --> L["Eventually Merge to main"]
    L --> M["New Release"]
```

1. Push your changes to your fork
2. Create a pull request to the `staging` branch (NOT to `main`)
3. Fill out the pull request template with a description, related issues, and references
4. Ensure all CI checks pass
5. Address feedback from reviewers
6. Once approved, a maintainer will merge your PR

Key requirements for PRs:
- Target the `staging` branch, not `main`
- Include tests for new functionality
- Follow code style guidelines
- Sign all commits with `git commit -s`
- Include documentation updates if needed

Sources: [CONTRIBUTING.md:36-36](), [.github/PULL_REQUEST_TEMPLATE.md:1-23]()

## Testing Infrastructure

The Recommenders library uses a comprehensive testing framework to ensure code quality.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        A["pytest"] --> B["Unit Tests"]
        A --> C["Integration Tests"]
        A --> D["Smoke Tests"]
    end
    
    B --> E["tests/unit/"]
    C --> F["tests/integration/"]
    D --> G["tests/smoke/"]
    
    H["Local Testing"] --> I["Run All Tests: pytest"]
    H --> J["Run Unit Tests: pytest tests/unit"]
    H --> K["Run Integration Tests: pytest -m 'integration'"]
    H --> L["Run Smoke Tests: pytest -m 'smoke'"]
    
    M["CI Testing"] --> N["GitHub Actions"]
    N --> O["PR Gate Tests"]
    N --> P["Nightly Builds"]
    O --> Q["CPU Tests"]
    O --> R["GPU Tests"]
    O --> S["Spark Tests"]
```

For a detailed explanation of the testing infrastructure, see [Testing Infrastructure](#5.1).

Sources: [README.md:151-153](), [README.md:155-163]()

## Project Governance

The Recommenders library is governed by a community of maintainers and contributors.

```mermaid
flowchart TD
    A["Community"] --> B["Contributors"]
    B --> C["Issues"]
    B --> D["Pull Requests"]
    D --> E["Maintainers"]
    E --> F["Code Review"]
    F --> G["Merge Decision"]
    G --> H["staging Branch"]
    H --> I["Release Process"]
    I --> J["main Branch"]
    J --> K["PyPI Package"]
    K --> L["recommenders.__version__"]
```

### Roles and Responsibilities

| Role | Responsibilities |
| --- | --- |
| Contributors | Submit code, documentation, or other artifacts |
| Maintainers | Review PRs, make release decisions, guide project direction |

The maintainers team includes:
- Andreas Argyriou
- Jianxun Lian
- Jun Ki Min
- Miguel González-Fierro
- Scott Graham
- Simon Zhao
- Tao Wu

Sources: [AUTHORS.md:14-43](), [.github/CODEOWNERS:1-5](), [recommenders/__init__.py:1-9]()

## Release Process

The process for making a new release:

1. Ensure code in main passes all tests
2. Create a tag with the version number: `git tag -a x.y.z -m "Recommenders x.y.z"`
3. Push the tag: `git push origin x.y.z`
4. Release pipeline runs tests, generates wheel and tar.gz for GitHub release
5. Complete the draft release with changes
6. Publish to PyPI

Sources: [SETUP.md:241-255]()

## Code of Conduct

The Recommenders project adheres to a [Code of Conduct](CODE_OF_CONDUCT.md) to ensure a welcoming community:

- Be friendly and patient
- Be welcoming to all backgrounds
- Be respectful
- Understand disagreements constructively
- Remember that we're different

Additionally, the team adopts these behaviors:
- Do not point fingers
- Provide code feedback based on evidence
- Ask questions, don't give answers

Sources: [CODE_OF_CONDUCT.md:6-42](), [CONTRIBUTING.md:85-120]()

## Contribution Checklist

Before submitting a PR, ensure you've completed these steps:

| Step | Description |
| --- | --- |
| ✅ Branch | Created branch from `staging` (not `main`) |
| ✅ Code | Follows project style guidelines |
| ✅ Tests | Added tests for new functionality |
| ✅ Documentation | Updated relevant documentation |
| ✅ Signed Commits | Used `git commit -s` for all commits |
| ✅ PR Target | Targeting `staging` branch, not `main` |

Sources: [.github/PULL_REQUEST_TEMPLATE.md:15-22](), [CONTRIBUTING.md:32-36]()

## Getting Help

If you need assistance with the contribution process:
- Open an issue using the [general ask template](https://github.com/recommenders-team/recommenders/issues/new?template=general-ask.md)
- Join the [Recommenders Slack channel](https://join.slack.com/t/lfaifoundation/shared_invite/zt-2iyl7zyya-g5rOO5K518CBoevyi28W6w)
- Reach out to maintainers through GitHub discussions

Sources: [README.md:14-16](), [.github/ISSUE_TEMPLATE/general-ask.md]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/azureml-test/action.yml](.github/actions/azureml-test/action.yml)
- [.github/actions/get-test-groups/action.yml](.github/actions/get-test-groups/action.yml)
- [.github/workflows/azureml-cpu-nightly.yml](.github/workflows/azureml-cpu-nightly.yml)
- [.github/workflows/azureml-gpu-nightly.yml](.github/workflows/azureml-gpu-nightly.yml)
- [.github/workflows/azureml-release-pipeline.yml](.github/workflows/azureml-release-pipeline.yml)
- [.github/workflows/azureml-spark-nightly.yml](.github/workflows/azureml-spark-nightly.yml)
- [.github/workflows/azureml-unit-tests.yml](.github/workflows/azureml-unit-tests.yml)
- [.github/workflows/sarplus.yml](.github/workflows/sarplus.yml)
- [setup.py](setup.py)
- [tests/README.md](tests/README.md)
- [tests/ci/README.md](tests/ci/README.md)
- [tests/ci/azureml_tests/post_pytest.py](tests/ci/azureml_tests/post_pytest.py)
- [tests/ci/azureml_tests/run_groupwise_pytest.py](tests/ci/azureml_tests/run_groupwise_pytest.py)
- [tests/ci/azureml_tests/submit_groupwise_azureml_pytest.py](tests/ci/azureml_tests/submit_groupwise_azureml_pytest.py)
- [tests/ci/azureml_tests/test_groups.py](tests/ci/azureml_tests/test_groups.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/security/test_dependency_security.py](tests/security/test_dependency_security.py)
- [tests/smoke/examples/test_notebooks_pyspark.py](tests/smoke/examples/test_notebooks_pyspark.py)
- [tests/smoke/examples/test_notebooks_python.py](tests/smoke/examples/test_notebooks_python.py)
- [tests/unit/examples/test_notebooks_pyspark.py](tests/unit/examples/test_notebooks_pyspark.py)
- [tests/unit/examples/test_notebooks_python.py](tests/unit/examples/test_notebooks_python.py)

</details>



This page explains the testing infrastructure of the Recommenders library, including its architecture, organization, execution methods, and how to contribute new tests. The Recommenders library employs a sophisticated testing framework to ensure code quality and reliability across multiple environments (CPU, GPU, and Spark) and Python versions.

For information about the CI/CD pipeline, see [CI/CD Pipeline](#5.2). For guidelines on contributing to the project, see [Contribution Guidelines](#5.3).

## Overview of Testing Architecture

The testing infrastructure in the Recommenders library consists of several interconnected components, organized to support different test workflows and environments.

```mermaid
graph TD
    subgraph "Test Workflows"
        A["GitHub Events"] -->|"Triggers"| B["PR Gate"]
        A -->|"Triggers"| C["Nightly Builds"]
        B -->|"Quick Tests"| D["AzureML Service"]
        C -->|"Longer Tests"| D
    end
    
    subgraph "Test Execution"
        D -->|"Execute Tests"| E["Test Groups"]
        E --> F["CPU Tests"]
        E --> G["GPU Tests"]
        E --> H["Spark Tests"]
    end
    
    subgraph "Test Categories"
        F & G & H --> I["Unit Tests"]
        F & G & H --> J["Smoke Tests"]
        F & G & H --> K["Functional Tests"]
        F & G & H --> L["Integration Tests"]
        F & G & H --> M["Performance Tests"]
        F & G & H --> N["Security Tests"]
    end
    
    subgraph "Test Results"
        I & J & K & L & M & N --> O["Test Reports"]
        O --> P["GitHub Status Updates"]
    end
```

Sources: [tests/README.md:28-37](), [.github/workflows/azureml-unit-tests.yml:8-24]()

## Test Categories

The Recommenders testing infrastructure implements various test categories to ensure comprehensive testing of the codebase:

| Test Category | Purpose | Execution | Duration | Data Type |
|---------------|---------|-----------|----------|-----------|
| Data Validation | Validate schema and data availability | PR Gate | Fast | Any |
| Unit | Test individual functions and classes | PR Gate | < 5 min | Synthetic |
| Functional | Test correctness of components | Nightly | Hours | Real |
| Integration | Test component interactions | Varies | Varies | Any |
| Smoke | Quick validation for slow tests | Nightly | < 20 min | Any |
| Performance | Measure computation efficiency | Any | Varies | Synthetic |
| Responsible AI | Test fairness, explainability, etc. | Any | Varies | Any |
| Security | Test vulnerability protection | Any | Varies | Any |
| Regression | Test compatibility | Any | Varies | Any |

Sources: [tests/README.md:38-52](), [tests/security/test_dependency_security.py]()

## Test Group Organization

Tests are organized into groups to enable efficient parallel execution in AzureML. These groups are defined in `test_groups.py` with strict time limits to ensure tests complete within reasonable timeframes.

```mermaid
graph TD
    subgraph "Test Groups Definition"
        A["test_groups.py"] --> B["PR Gate Groups"]
        A --> C["Nightly Groups"]
    end
    
    subgraph "PR Gate (<15 min/group)"
        B --> D["group_cpu_001"]
        B --> E["group_notebooks_cpu_001"]
        B --> F["group_gpu_001"]
        B --> G["group_spark_001"]
        B --> H["group_notebooks_spark_001"]
        B --> I["group_notebooks_spark_002"]
    end
    
    subgraph "Nightly Builds (<45 min/group)"
        C --> J["group_cpu_001...003"]
        C --> K["group_gpu_001...007"]
        C --> L["group_spark_001"]
    end
```

Sources: [tests/ci/azureml_tests/test_groups.py:10-12](), [tests/ci/azureml_tests/test_groups.py:159-367]()

## AzureML Test Infrastructure

The testing infrastructure uses AzureML to run tests in parallel across different compute environments, which significantly reduces end-to-end execution time.

```mermaid
flowchart TD
    subgraph "GitHub Actions"
        A["Workflow Trigger"] --> B["azureml-unit-tests.yml"]
        A --> C["azureml-cpu-nightly.yml"]
        A --> D["azureml-gpu-nightly.yml"]
        A --> E["azureml-spark-nightly.yml"]
    end
    
    subgraph "AzureML Setup"
        B & C & D & E --> F["submit_groupwise_azureml_pytest.py"]
        F --> G["AzureML Job Creation"]
        G --> H1["CPU Cluster"]
        G --> H2["GPU Cluster"]
    end
    
    subgraph "Test Execution"
        H1 & H2 --> I["run_groupwise_pytest.py"]
        I --> J["Test Groups"]
        J --> K["pytest"]
    end
    
    subgraph "Results"
        K --> L["Log Collection"]
        L --> M["post_pytest.py"]
        M --> N["Workflow Status Update"]
    end
```

Sources: [tests/README.md:54-86](), [tests/ci/azureml_tests/submit_groupwise_azureml_pytest.py](), [tests/ci/azureml_tests/run_groupwise_pytest.py]()

## GitHub Actions Workflows

The repository implements several GitHub Actions workflows to orchestrate testing:

1. **PR Gate Tests (`azureml-unit-tests.yml`)**: Fast tests run when a pull request is created against the main or staging branch
2. **Nightly CPU Tests (`azureml-cpu-nightly.yml`)**: CPU-specific tests run on a schedule
3. **Nightly GPU Tests (`azureml-gpu-nightly.yml`)**: GPU-specific tests run on a schedule
4. **Nightly Spark Tests (`azureml-spark-nightly.yml`)**: Spark-specific tests run on a schedule
5. **Release Tests (`azureml-release-pipeline.yml`)**: Comprehensive tests run before creating a new release

Each workflow uses a matrix strategy to run tests across multiple Python versions (3.8, 3.9, 3.10, 3.11) and test groups in parallel.

Sources: [.github/workflows/azureml-unit-tests.yml](), [.github/workflows/azureml-cpu-nightly.yml](), [.github/workflows/azureml-gpu-nightly.yml](), [.github/workflows/azureml-spark-nightly.yml](), [.github/workflows/azureml-release-pipeline.yml]()

## Test Fixtures

The testing infrastructure utilizes pytest fixtures extensively to set up test environments and provide common test data. These fixtures are defined in `conftest.py` and are automatically discovered by pytest.

Key fixtures include:

- **Spark session** (`spark`): Creates a Spark session for Spark-based tests
- **Data fixtures** (`header`, `pandas_dummy`, `demo_usage_data`, etc.): Provide test data
- **Paths and outputs** (`output_notebook`, `notebooks`, etc.): Manage file paths for notebook tests

Sources: [tests/conftest.py:33-541]()

## Notebook Testing Framework

The Recommenders library includes a specialized framework for testing Jupyter notebooks, which is an essential part of the project as many examples and tutorials are provided as notebooks.

```mermaid
flowchart LR
    subgraph "Notebook Testing Flow"
        A["Source Notebook"] --> B["execute_notebook()"]
        B --> C["Executed Notebook"]
        D["Parameters"] --> B
        B --> E["store_metadata()"]
        C --> F["read_notebook()"]
        F --> G["Test Results"]
        G --> H["pytest Assertions"]
    end
```

The `notebook_utils.py` module provides key functions:
- `execute_notebook`: Runs a notebook and injects parameters
- `store_metadata`: Records variables from notebook execution
- `read_notebook`: Retrieves stored variables for validation

Notebooks are tested at different levels:
- **Unit tests**: Verify notebooks run without errors
- **Smoke tests**: Quick validation with small datasets
- **Functional tests**: Comprehensive validation with realistic data

Sources: [tests/README.md:122-196](), [tests/unit/examples/test_notebooks_python.py](), [tests/smoke/examples/test_notebooks_python.py](), [tests/unit/examples/test_notebooks_pyspark.py]()

## Contributing Tests

When contributing to the Recommenders library, you should include appropriate tests for your code. The process involves:

1. Creating tests for your library code
2. Creating tests for any notebooks (if applicable)
3. Adding the tests to the appropriate test group in `test_groups.py`

### Writing Library Tests

Library tests should follow these guidelines:

- Create small, focused tests rather than large monolithic tests
- Use `@pytest.fixture` for test data setup
- Follow the pattern `assert computation == value`
- Check boundary conditions
- Use mark `@pytest.mark.gpu` or `@pytest.mark.spark` for environment-specific tests
- Use clear assertions that validate specific outcomes

Example:
```python
@pytest.mark.gpu
def test_model_function():
    # Setup
    model = MyModel()
    data = generate_test_data()
    
    # Execute
    result = model.predict(data)
    
    # Assert
    assert result.shape == (100, 10)
    assert result.mean() == pytest.approx(0.5, abs=0.1)
```

Sources: [tests/README.md:98-117]()

### Writing Notebook Tests

Notebook tests utilize the notebook executor to run notebooks and verify their outputs:

1. Tag cells in the notebook with `parameters` to enable parameter injection
2. Use `store_metadata("variable_name", variable)` to record outputs for verification
3. Create test functions that:
   - Execute the notebook with appropriate parameters
   - Read the output variables
   - Assert expected values

Example:
```python
@pytest.mark.notebooks
def test_model_notebook(notebooks, output_notebook, kernel_name):
    notebook_path = notebooks["model_notebook"]
    execute_notebook(
        notebook_path,
        output_notebook,
        kernel_name=kernel_name,
        parameters=dict(DATASET_SIZE="small", EPOCHS=2)
    )
    results = read_notebook(output_notebook)
    
    assert results["accuracy"] == pytest.approx(0.75, rel=0.1)
```

Sources: [tests/README.md:122-196](), [tests/smoke/examples/test_notebooks_python.py:14-49]()

### Adding Tests to AzureML Pipeline

To add tests to the AzureML pipeline:

1. Find an appropriate test group in `test_groups.py` with available capacity
2. Add your test path to the group
3. Update the estimated execution time
4. If all groups are at capacity, create a new group

Example:
```python
"group_cpu_001": [  # Total group time: 571.13s
    "tests/data_validation/recommenders/datasets/test_movielens.py::test_load_spark_df",  # 4.33s+ 25.58s + 101.99s + 139.23s
    #
    "tests/path/to/your_test.py::test_new_function",  # 300s
],
```

Sources: [tests/README.md:198-223]()

## Running Tests Locally

You can run tests locally to verify your changes before submitting a pull request.

### CPU Tests

To run CPU tests for utilities:
```bash
pytest tests -m "not notebooks and not spark and not gpu" --durations 0 --disable-warnings
```

To run CPU tests for notebooks:
```bash
pytest tests -m "notebooks and not spark and not gpu" --durations 0 --disable-warnings
```

### GPU Tests

To run GPU tests for utilities:
```bash
pytest tests -m "not notebooks and not spark and gpu" --durations 0 --disable-warnings
```

To run GPU tests for notebooks:
```bash
pytest tests -m "notebooks and not spark and gpu" --durations 0 --disable-warnings
```

### Spark Tests

To run Spark tests for utilities:
```bash
pytest tests -m "not notebooks and spark and not gpu" --durations 0 --disable-warnings
```

To run Spark tests for notebooks:
```bash
pytest tests -m "notebooks and spark and not gpu" --durations 0 --disable-warnings
```

Sources: [tests/README.md:278-334]()

## Test Dependencies

The test infrastructure requires several key dependencies, which are defined in `setup.py`:

- `pytest`: Core testing framework
- `pytest-cov`: Coverage reporting
- `pytest-mock`: Provides mock fixtures
- Environment-specific dependencies (defined in `extras_require`)

Sources: [setup.py:67-73]()

## Summary

The Recommenders library testing infrastructure provides a robust framework for ensuring code quality across multiple environments and Python versions. By utilizing AzureML for parallel test execution, the system can efficiently run over a thousand tests as part of the CI/CD pipeline. When contributing to the project, it's essential to follow the established testing patterns and add your tests to the appropriate test groups to ensure they are executed in the CI/CD pipeline.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.codecov.yml](.github/.codecov.yml)
- [.github/actions/azureml-test/action.yml](.github/actions/azureml-test/action.yml)
- [.github/actions/get-test-groups/action.yml](.github/actions/get-test-groups/action.yml)
- [.github/workflows/azureml-cpu-nightly.yml](.github/workflows/azureml-cpu-nightly.yml)
- [.github/workflows/azureml-gpu-nightly.yml](.github/workflows/azureml-gpu-nightly.yml)
- [.github/workflows/azureml-release-pipeline.yml](.github/workflows/azureml-release-pipeline.yml)
- [.github/workflows/azureml-spark-nightly.yml](.github/workflows/azureml-spark-nightly.yml)
- [.github/workflows/azureml-unit-tests.yml](.github/workflows/azureml-unit-tests.yml)
- [.github/workflows/sarplus.yml](.github/workflows/sarplus.yml)
- [.github/workflows/update_documentation.yml](.github/workflows/update_documentation.yml)
- [docs/requirements-doc.txt](docs/requirements-doc.txt)
- [recommenders/evaluation/python_evaluation.py](recommenders/evaluation/python_evaluation.py)
- [recommenders/evaluation/spark_evaluation.py](recommenders/evaluation/spark_evaluation.py)
- [recommenders/models/deeprec/models/sequential/rnn_cell_implement.py](recommenders/models/deeprec/models/sequential/rnn_cell_implement.py)
- [recommenders/models/rlrmc/RLRMCdataset.py](recommenders/models/rlrmc/RLRMCdataset.py)
- [recommenders/utils/constants.py](recommenders/utils/constants.py)
- [setup.py](setup.py)
- [tests/ci/azureml_tests/post_pytest.py](tests/ci/azureml_tests/post_pytest.py)
- [tests/ci/azureml_tests/run_groupwise_pytest.py](tests/ci/azureml_tests/run_groupwise_pytest.py)
- [tests/ci/azureml_tests/submit_groupwise_azureml_pytest.py](tests/ci/azureml_tests/submit_groupwise_azureml_pytest.py)
- [tests/ci/azureml_tests/test_groups.py](tests/ci/azureml_tests/test_groups.py)
- [tests/security/test_dependency_security.py](tests/security/test_dependency_security.py)
- [tests/unit/recommenders/evaluation/test_spark_evaluation.py](tests/unit/recommenders/evaluation/test_spark_evaluation.py)

</details>



This document describes the Continuous Integration/Continuous Deployment (CI/CD) pipeline for the Recommenders library. It covers the GitHub Actions workflows, test organization, test execution process, and release pipeline. For information about writing tests or contributing to the codebase, see [Testing Infrastructure](#5.1) and [Contribution Guidelines](#5.3).

## Overview

The Recommenders library uses GitHub Actions for its CI/CD pipeline. The pipeline ensures code quality through automated testing, performs scheduled nightly tests for more comprehensive evaluation, and automates the release process. Tests are organized into groups and executed on Azure Machine Learning (AzureML) compute clusters, which support different runtime environments (CPU, GPU, Spark).

### Pipeline Architecture

```mermaid
flowchart TD
    subgraph "GitHub Events"
        PR["Pull Request"]
        Push["Push to Main/Staging"]
        Schedule["Scheduled Run"]
        Tag["Tag Push (Release)"]
    end

    subgraph "CI/CD Workflows"
        PRGate["PR Gate Tests"]
        Nightly["Nightly Tests"]
        Release["Release Pipeline"]
        DocUpdate["Documentation Update"]
    end

    subgraph "Test Infrastructure"
        AzureML["AzureML Execution"]
        TestGroups["Test Groups"]
    end

    subgraph "Deployment"
        GitHubRelease["GitHub Release"]
        DocumentationPage["Documentation Site"]
    end

    PR --> PRGate
    Push --> Nightly
    Push --> DocUpdate
    Schedule --> Nightly
    Tag --> Release

    PRGate --> AzureML
    Nightly --> AzureML
    
    AzureML --- TestGroups
    
    Release --> GitHubRelease
    DocUpdate --> DocumentationPage
```

Sources: [.github/workflows/azureml-unit-tests.yml](), [.github/workflows/azureml-cpu-nightly.yml](), [.github/workflows/azureml-release-pipeline.yml](), [.github/workflows/update_documentation.yml]()

## GitHub Workflows

The CI/CD pipeline is implemented through several GitHub Actions workflows:

| Workflow File | Purpose |
|---------------|---------|
| `azureml-unit-tests.yml` | Runs unit tests on Pull Requests to staging/main branches |
| `azureml-cpu-nightly.yml` | Runs CPU tests on a schedule and pushes to staging/main |
| `azureml-gpu-nightly.yml` | Runs GPU tests on a schedule and pushes to staging/main |
| `azureml-spark-nightly.yml` | Runs Spark tests on a schedule and pushes to staging/main |
| `update_documentation.yml` | Updates documentation site when pushed to main |
| `azureml-release-pipeline.yml` | Creates GitHub releases when tags are pushed |
| `sarplus.yml` | Tests and packages the sarplus component separately |

Each workflow is triggered by specific GitHub events, such as pull requests, pushes to branches, scheduled runs, or manual triggers.

Sources: [.github/workflows/azureml-unit-tests.yml](), [.github/workflows/azureml-cpu-nightly.yml](), [.github/workflows/azureml-gpu-nightly.yml](), [.github/workflows/azureml-spark-nightly.yml](), [.github/workflows/update_documentation.yml](), [.github/workflows/azureml-release-pipeline.yml](), [.github/workflows/sarplus.yml]()

## Test Organization

Tests are organized into groups based on the environment they run in (CPU, GPU, Spark) and their purpose. These groups are defined in `tests/ci/azureml_tests/test_groups.py`.

### Test Types

```mermaid
graph TD
    Tests["Tests"] --> UnitTests["Unit Tests"]
    Tests --> FunctionalTests["Functional Tests"]
    Tests --> SmokeTests["Smoke Tests"]
    Tests --> PerformanceTests["Performance Tests"]
    Tests --> DataValidation["Data Validation Tests"]
    Tests --> Security["Security Tests"]
    Tests --> ResponsibleAI["Responsible AI Tests"]
    Tests --> Regression["Regression Tests"]
    
    subgraph "Test Environments"
        CPU["CPU Environment"]
        GPU["GPU Environment"]
        Spark["Spark Environment"]
    end
    
    UnitTests --- CPU
    UnitTests --- GPU
    UnitTests --- Spark
    FunctionalTests --- CPU
    FunctionalTests --- GPU
    FunctionalTests --- Spark
    SmokeTests --- CPU
    SmokeTests --- GPU
    SmokeTests --- Spark
```

Sources: [tests/ci/azureml_tests/test_groups.py:10-456]()

### Test Groups

There are two main categories of test groups:

1. **PR Gate Test Groups**: Run when a PR is created to ensure code quality before merging
2. **Nightly Test Groups**: More comprehensive tests run on a schedule

Each group contains a specific set of tests targeting different components of the Recommenders library.

#### PR Gate Test Groups

| Group | Description |
|-------|-------------|
| `group_cpu_001` | Core unit tests for datasets, evaluation, models, and utilities |
| `group_notebooks_cpu_001` | Basic notebook tests for Python environment |
| `group_spark_001` | Core Spark evaluation tests |
| `group_notebooks_spark_001`, `group_notebooks_spark_002` | Notebook tests for Spark environment |
| `group_gpu_001`, `group_gpu_002` | Unit tests for GPU-based models |
| `group_notebooks_gpu_001`, `group_notebooks_gpu_002` | Notebook tests for GPU environment |

#### Nightly Test Groups

| Group | Description |
|-------|-------------|
| `group_cpu_001`, `group_cpu_002`, `group_cpu_003` | CPU-based algorithm tests |
| `group_gpu_001` to `group_gpu_007` | GPU-based deep learning model tests |
| `group_spark_001` | Spark-based algorithm tests |

Sources: [tests/ci/azureml_tests/test_groups.py:15-143](), [tests/ci/azureml_tests/test_groups.py:159-440]()

## Test Execution Process

Tests are executed on Azure Machine Learning compute clusters. The workflow submits the tests to AzureML, waits for completion, and collects the results.

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions"
    participant AzureML as "AzureML Service"
    participant Compute as "AzureML Compute Cluster"
    
    GH->>GH: Check out repository
    GH->>GH: Get test groups
    GH->>AzureML: Submit test job
    AzureML->>Compute: Create or start compute if needed
    AzureML->>Compute: Create environment
    AzureML->>Compute: Execute tests
    Compute->>Compute: Run pytest
    Compute-->>AzureML: Return test results
    AzureML-->>GH: Return job status
    GH->>AzureML: Download logs
    GH->>GH: Upload logs as artifacts
```

Sources: [.github/workflows/azureml-unit-tests.yml:36-81](), [.github/actions/azureml-test/action.yml:49-98](), [tests/ci/azureml_tests/submit_groupwise_azureml_pytest.py:132-179](), [tests/ci/azureml_tests/run_groupwise_pytest.py:42-58](), [tests/ci/azureml_tests/post_pytest.py:55-100]()

### Test Submission and Execution

The test execution process involves several steps:

1. GitHub Actions prepares the environment and determines which test groups to run
2. Tests are submitted to AzureML via the `submit_groupwise_azureml_pytest.py` script
3. Tests are executed on the appropriate compute target (CPU, GPU, or Spark)
4. Results are collected and logged
5. Test logs are uploaded as GitHub artifacts

```mermaid
graph TD
    subgraph "GitHub Actions"
        Checkout["Check out repository"]
        Setup["Setup Python"]
        InstallSDK["Install AzureML SDK"]
        Login["Login to Azure"]
        Submit["Submit tests to AzureML"]
        Download["Download test logs"]
        Upload["Upload logs as artifacts"]
    end
    
    subgraph "AzureML"
        Client["AzureML Client"]
        Compute["Create/Start Compute"]
        Environment["Setup Environment"]
        PytestRun["Run pytest"]
        CollectLogs["Collect logs"]
    end
    
    Checkout --> Setup
    Setup --> InstallSDK
    InstallSDK --> Login
    Login --> Submit
    Submit --> Client
    Client --> Compute
    Compute --> Environment
    Environment --> PytestRun
    PytestRun --> CollectLogs
    CollectLogs --> Download
    Download --> Upload
```

Sources: [.github/actions/azureml-test/action.yml:49-98](), [tests/ci/azureml_tests/submit_groupwise_azureml_pytest.py:36-179](), [tests/ci/azureml_tests/run_groupwise_pytest.py:9-58]()

## PR Gate Testing

When a Pull Request is created or updated, the PR gate tests are triggered to ensure code quality. The PR gate tests are configured to run only when there are changes to code files and not documentation.

```mermaid
flowchart TD
    PR["Pull Request Created/Updated"] --> PRCheck["PR Draft Check"]
    PRCheck -->|Not Draft| GetGroups["Get Test Groups"]
    PRCheck -->|Draft| Skip["Skip Tests"]
    
    GetGroups --> Matrix["Create Test Matrix"]
    Matrix --> Execute["Execute Tests"]
    
    Execute --> Results["Test Results"]
    Results -->|Pass| Approve["Ready for Review"]
    Results -->|Fail| Fixes["Needs Fixes"]
```

The PR gate tests run a subset of the tests focused on basic functionality to provide quick feedback to developers. These tests check for issues like:

- Syntax errors
- Unit test failures
- Integration issues
- Basic functionality

Sources: [.github/workflows/azureml-unit-tests.yml:1-81](), [tests/ci/azureml_tests/test_groups.py:159-440]()

## Nightly Builds

Nightly builds run more comprehensive tests on a schedule, typically every 5 days. These tests check the full functionality of the library across different environments.

```mermaid
flowchart TD
    Schedule["Scheduled Trigger"] --> GetGroups["Get Test Groups"]
    Push["Push to Staging/Main"] --> GetGroups
    
    GetGroups --> CPU["CPU Test Matrix"]
    GetGroups --> GPU["GPU Test Matrix"]
    GetGroups --> Spark["Spark Test Matrix"]
    
    CPU --> CPUExecute["Execute CPU Tests"]
    GPU --> GPUExecute["Execute GPU Tests"]
    Spark --> SparkExecute["Execute Spark Tests"]
    
    CPUExecute --> Results["Test Results"]
    GPUExecute --> Results
    SparkExecute --> Results
```

Nightly builds run tests in parallel on different environments:
- CPU tests: Basic recommendation algorithms
- GPU tests: Deep learning recommendation models
- Spark tests: Distributed recommendation algorithms

Sources: [.github/workflows/azureml-cpu-nightly.yml:1-90](), [.github/workflows/azureml-gpu-nightly.yml:1-91](), [.github/workflows/azureml-spark-nightly.yml:1-90](), [tests/ci/azureml_tests/test_groups.py:15-143]()

## Release Pipeline

The release pipeline is triggered when a tag starting with `0.*` or `1.*` is pushed. It runs all tests (PR gate and nightly) to ensure quality, then creates a GitHub release with the appropriate artifacts.

```mermaid
flowchart TD
    Tag["Tag Push (0.* or 1.*)"] --> Tests["Run All Tests"]
    Tests -->|Pass| BuildArtifacts["Build Distribution Artifacts"]
    BuildArtifacts --> CreateRelease["Create GitHub Draft Release"]
    CreateRelease --> UploadAssets["Upload Release Assets"]
```

The release pipeline:
1. Runs all unit and nightly tests
2. Creates wheel and source distribution packages
3. Creates a GitHub draft release
4. Uploads the packages as release assets

Sources: [.github/workflows/azureml-release-pipeline.yml:1-69]()

## Documentation Update

When changes are pushed to the main branch, the documentation is automatically updated. This process builds the documentation using Jupyter Book and publishes it to GitHub Pages.

```mermaid
flowchart TD
    Push["Push to Main Branch"] --> Checkout["Check out repository"]
    Checkout --> InstallDeps["Install dependencies"]
    InstallDeps --> BuildDocs["Build documentation"]
    BuildDocs --> ConfigGit["Configure Git"]
    ConfigGit --> SwitchBranch["Create/Switch to gh-pages"]
    SwitchBranch --> CopyDocs["Copy built documentation"]
    CopyDocs --> CommitPush["Commit and push to gh-pages"]
```

Sources: [.github/workflows/update_documentation.yml:1-68](), [docs/requirements-doc.txt:1-2]()

## Test Infrastructure Components

The test infrastructure consists of several key components:

### Test Group Definition

Test groups are defined in `tests/ci/azureml_tests/test_groups.py` and specify which tests should be run together.

### GitHub Actions Workflows

GitHub Actions workflows define when and how tests are triggered.

### Azure ML Integration

The Azure ML integration is handled by:
- `submit_groupwise_azureml_pytest.py`: Submits tests to Azure ML
- `run_groupwise_pytest.py`: Runs tests on Azure ML compute
- `post_pytest.py`: Collects test results

### Custom GitHub Actions

Custom GitHub Actions are used to simplify common tasks:
- `get-test-groups`: Gets test group names
- `azureml-test`: Submits tests to Azure ML

Sources: [tests/ci/azureml_tests/test_groups.py:10-456](), [.github/workflows/azureml-unit-tests.yml:1-81](), [tests/ci/azureml_tests/submit_groupwise_azureml_pytest.py:1-179](), [tests/ci/azureml_tests/run_groupwise_pytest.py:1-58](), [tests/ci/azureml_tests/post_pytest.py:1-100](), [.github/actions/get-test-groups/action.yml:1-34](), [.github/actions/azureml-test/action.yml:1-98]()

## Security Testing

Security testing is included in the PR gate tests to ensure dependencies are up-to-date and free from known vulnerabilities.

```mermaid
flowchart TD
    SecurityTests["Security Tests"] --> DependencyChecks["Dependency Version Checks"]
    DependencyChecks --> Requests["requests >= 2.31.0"]
    DependencyChecks --> NumPy["numpy >= 1.13.3"]
    DependencyChecks --> Pandas["pandas >= 1.0.3"]
    DependencyChecks --> TensorFlow["tensorflow >= 2.8.4"]
    DependencyChecks --> PyTorch["torch >= 1.13.1"]
```

Sources: [tests/security/test_dependency_security.py:1-46](), [setup.py:29-87]()

## Conclusion

The CI/CD pipeline of the Recommenders library provides comprehensive testing and automation to ensure code quality, compatibility across different environments, and smooth release processes. It leverages GitHub Actions and Azure ML to create a scalable and reliable testing infrastructure.

---

# Page: Contribution Guidelines

# Contribution Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE.md](.github/ISSUE_TEMPLATE.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/general-ask.md](.github/ISSUE_TEMPLATE/general-ask.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [AUTHORS.md](AUTHORS.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NEWS.md](NEWS.md)
- [README.md](README.md)
- [SETUP.md](SETUP.md)
- [recommenders/__init__.py](recommenders/__init__.py)

</details>



This document provides detailed instructions for contributing to the Recommenders project. It outlines the contribution process, coding standards, and best practices to ensure a smooth collaboration experience. For information about testing infrastructure, see [Testing Infrastructure](#5.1), and for details about continuous integration and deployment pipelines, see [CI/CD Pipeline](#5.2).

## Table of Contents
- [Contribution Process Overview](#contribution-process-overview)
- [Development Environment Setup](#development-environment-setup)
- [Types of Contributions](#types-of-contributions)
- [Pull Request Process](#pull-request-process)
- [Coding Standards](#coding-standards)
- [Community Guidelines](#community-guidelines)

## Contribution Process Overview

The Recommenders project follows a structured contribution process to maintain code quality and ensure smooth collaboration. All new features and fixes are integrated through the staging branch before being merged to the main branch.

### Contribution Workflow

```mermaid
flowchart TD
    A["Identify Issue/Feature"] --> B["Fork Repository"]
    B --> C["Create Branch from Staging"]
    C --> D["Make Changes"]
    D --> E["Run Tests Locally"]
    E --> F["Submit Pull Request to Staging"]
    F --> G["Code Review"]
    G --> H{"Review Passed?"}
    H -->|"No"| D
    H -->|"Yes"| I["Merge to Staging"]
    I --> J["CI/CD Validation"]
    J --> K["Merge to Main"]
    
    style C fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style I fill:#f9f9f9,stroke:#333
    style K fill:#f9f9f9,stroke:#333
```

Sources: [CONTRIBUTING.md:23-38](), [README.md:143-145]()

### Repository Structure for Contributors

```mermaid
flowchart TD
    subgraph "Repository Structure"
        A["Recommenders Repository"] --> B["recommenders/"]
        A --> C["examples/"]
        A --> D["tests/"]
        A --> E["contrib/"]
        A --> F["Configuration Files"]
        
        B --> B1["Core Package"]
        B --> B2["Utils"]
        
        C --> C1["Quick Start"]
        C --> C2["Model Examples"]
        C --> C3["Evaluation Examples"]
        
        D --> D1["Unit Tests"]
        D --> D2["Integration Tests"]
        D --> D3["Smoke Tests"]
        
        F --> F1[".github/"]
        F1 --> F1a["ISSUE_TEMPLATE/"]
        F1 --> F1b["PULL_REQUEST_TEMPLATE.md"]
        F1 --> F1c["CODEOWNERS"]
    end
```

Sources: [README.md:30-36](), [CONTRIBUTING.md:1-22]()

## Development Environment Setup

To set up your development environment for contributing to the Recommenders project, follow these steps:

1. Fork the repository on GitHub
2. Clone your fork locally
3. Check out the `staging` branch (all contributions must be based on staging, not main)
4. Install the package with development dependencies:

```bash
# For general development
pip install -e .[dev]

# For GPU-related contributions
pip install -e .[dev,gpu]

# For Spark-related contributions
pip install -e .[dev,spark]

# For all development dependencies
pip install -e .[all]
```

The repository also supports development using VS Code Dev Containers and GitHub Codespaces, which provide pre-configured development environments.

### Dev Container Support

The repository includes a `devcontainer.json` file and a `Dockerfile` to support development in isolated containers:

```mermaid
flowchart LR
    A["Local Repository"] --> B{"Choose Development Environment"}
    B -->|"Option 1"| C["VS Code + Dev Containers"]
    B -->|"Option 2"| D["GitHub Codespaces"]
    B -->|"Option 3"| E["Local Python Environment"]
    
    C --> F["Container with All Dependencies"]
    D --> F
    E --> G["Manual Installation"]
```

Sources: [SETUP.md:131-149](), [SETUP.md:154-231]()

## Types of Contributions

The Recommenders project welcomes various types of contributions, each with specific guidelines:

### Documentation Contributions

Documentation is a great way to start contributing, especially for newcomers. You can help improve:
- README files
- Notebooks documentation
- Code comments and docstrings

### Dataset Contributions

When contributing new datasets:
- Use the `requests` library instead of custom libraries when possible
- Ensure the dataset is publicly available with a license that allows redistribution
- Document the dataset source and license clearly

### Model Contributions

When contributing new recommendation models:
- Avoid adding models already implemented in the repository (exceptions for optimized implementations or migrations from TensorFlow to PyTorch)
- Prioritize minimal code over adding full libraries
- Include a notebook demonstrating model usage and training
- Add appropriate unit tests for the model
- Follow license requirements and give proper credit if adapting code from other sources

### Metrics Contributions

When adding new evaluation metrics:
- Consider optimizing existing metrics
- Add both CPU and PySpark versions when possible
- Test edge cases (e.g., ensure error metrics between identical datasets return zero)

Sources: [CONTRIBUTING.md:40-77]()

## Pull Request Process

The pull request process ensures contributions maintain quality standards and fit well with the existing codebase.

### Step 1: Create a Branch from Staging

All contributions must be based on the `staging` branch, not the `main` branch:

```bash
git checkout staging
git pull
git checkout -b username/descriptive_branch_name
```

### Step 2: Make Changes and Test

1. Make your code changes
2. Add appropriate tests
3. Run tests locally:
   ```bash
   pytest -xvs tests/path/to/specific_test.py
   ```
4. Sign all your commits:
   ```bash
   git commit -s -m "Your commit message"
   ```

### Step 3: Submit Pull Request

1. Push your branch to your fork
2. Create a pull request to the `staging` branch of the original repository
3. Fill out the pull request template:
   - Description of changes
   - Related issues
   - References
   - Checklist

### Step 4: Code Review Process

```mermaid
sequenceDiagram
    participant Contributor
    participant Reviewer
    participant CI as "CI/CD Pipeline"
    
    Contributor->>Reviewer: Submit PR to staging
    CI->>CI: Run PR Gate Tests
    Reviewer->>Contributor: Provide feedback
    loop Review Process
        Contributor->>Contributor: Make requested changes
        Contributor->>Reviewer: Update PR
        Reviewer->>Contributor: Approval/More feedback
    end
    Reviewer->>CI: Merge to staging
    CI->>CI: Run Nightly Builds
    Note over CI: Tests on multiple environments (CPU, GPU, Spark)
    CI->>CI: Merge to main (if passing)
```

Sources: [CONTRIBUTING.md:23-38](), [.github/PULL_REQUEST_TEMPLATE.md:1-23]()

## Coding Standards

The Recommenders project maintains high-quality code through consistent standards and practices.

### Python Style Guidelines

- Code follows [PEP 8](https://pep8.org/) style guidelines
- Project uses [Black](https://black.readthedocs.io/) for code formatting
- Docstrings follow [Google style](https://google.github.io/styleguide/pyguide.html)
- Maximum line length is 120 characters
- Classes should have clear, descriptive names
- Functions should do one thing and have clear names

### Documentation Standards

- Each public function and class must have a complete docstring
- Complex algorithms should include references to papers or source material
- Include examples in docstrings where helpful
- Update documentation when changing code functionality

### Test Requirements

All contributions should include appropriate tests:
- Unit tests for new functions or classes
- Integration tests for features that interact with other components
- Smoke tests for basic sanity checks

| Test Type | Purpose | Example Location |
|-----------|---------|------------------|
| Unit Tests | Test individual components | tests/unit/ |
| Integration Tests | Test interactions between components | tests/integration/ |
| Smoke Tests | Basic functionality tests | tests/smoke/ |

Sources: [CONTRIBUTING.md:79-83](), [README.md:151-153]()

## Community Guidelines

The Recommenders project maintains a welcoming and constructive environment through community guidelines.

### Code of Conduct Principles

The project adheres to a [Code of Conduct](CODE_OF_CONDUCT.md) that emphasizes:
- Being friendly and patient
- Being welcoming to all backgrounds and identities
- Being respectful in all interactions
- Understanding disagreements constructively
- Embracing diversity of perspectives

### Communication Guidelines for Contributors

The project encourages constructive communication through these principles:

1. **Focus on the code, not the person**: Direct comments to the code rather than the contributor.
2. **Provide evidence-based feedback**: Support feedback with references to documentation, standards, or examples.
3. **Ask questions rather than dictating solutions**: Use questions to guide contributors toward solutions.

```mermaid
graph TD
    A["Constructive Communication"] --> B["Focus on Code"]
    A --> C["Evidence-Based Feedback"]
    A --> D["Guiding Questions"]
    
    B --> B1["Bad: 'YOU forgot docstrings'"]
    B --> B2["Good: 'This method is missing docstrings'"]
    
    C --> C1["Bad: 'I prefer this style'"]
    C --> C2["Good: 'scikit-learn uses functions for metrics'"]
    
    D --> D1["Bad: 'Change this to X'"]
    D --> D2["Good: 'Have you considered X?'"]
```

Sources: [CONTRIBUTING.md:85-119](), [CODE_OF_CONDUCT.md:1-42]()

## How to Get Help

If you need assistance with your contribution:
- Open an issue with the "help wanted" label
- Join the Slack channel to ask questions
- Reach out to maintainers for guidance

Remember that the Recommenders community values all contributions and is committed to helping contributors succeed.

Sources: [README.md:14-15](), [CONTRIBUTING.md:40-44]()