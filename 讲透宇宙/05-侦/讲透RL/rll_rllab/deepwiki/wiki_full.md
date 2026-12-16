# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



rllab is a framework for developing and evaluating reinforcement learning algorithms. It provides a comprehensive set of tools for implementing, testing, and comparing various reinforcement learning methods for continuous control tasks. This page introduces the purpose, architecture, and key components of the rllab codebase.

For installation instructions, see [Installation and Setup](#2).

## Purpose and Scope

rllab was developed to provide a standardized platform for reinforcement learning research, with particular emphasis on continuous control tasks. The framework offers:

- A flexible architecture for implementing and testing RL algorithms
- A collection of pre-implemented benchmark algorithms
- Integration with simulation environments
- Tools for running experiments locally or on cloud platforms
- Utilities for logging, serialization, and visualization

While rllab is no longer under active development, its architecture has been adopted by the maintained [garage](https://github.com/rlworkgroup/garage) project.

Sources: [README.md:12-32]()

## High-Level Architecture

rllab follows a modular design philosophy with several core subsystems that interact to implement the reinforcement learning workflow.

**Core System Architecture**

```mermaid
graph TD
    subgraph "Core Framework"
        ENV["Environment System"]
        POL["Policy System"]
        ALG["Algorithm System"]
        SMP["Sampling System"]
        EXP["Experiment System"]
        SER["Serialization System"]
    end
    
    ALG --> ENV
    ALG --> POL
    ALG --> SMP
    
    SMP --> ENV
    SMP --> POL
    
    EXP --> ALG
    EXP --> SER
    
    POL -.-> SER
    ALG -.-> SER
    ENV -.-> SER
```

Each component has a well-defined role and interface:

- **Environment System**: Provides standardized interfaces to simulation environments
- **Policy System**: Implements agent policies (neural networks and other parametric functions)
- **Algorithm System**: Contains reinforcement learning algorithm implementations
- **Sampling System**: Manages collecting experiences from environment interactions
- **Experiment System**: Coordinates experiment execution and results collection
- **Serialization System**: Handles saving and loading of trained models and experiment states

The modular architecture allows researchers to mix and match components, for example, testing a new algorithm with existing policies or environments.

Sources: [README.md:14-32]()

## Supported Algorithms

rllab implements a diverse set of reinforcement learning algorithms:

| Algorithm | Type | File Path |
|-----------|------|-----------|
| REINFORCE (VPG) | Policy Gradient | rllab/algos/vpg.py |
| Truncated Natural Policy Gradient (TNPG) | Policy Gradient | rllab/algos/tnpg.py |
| Trust Region Policy Optimization (TRPO) | Policy Gradient | rllab/algos/trpo.py |
| Reward-Weighted Regression (RWR) | Policy Search | rllab/algos/erwr.py |
| Relative Entropy Policy Search (REPS) | Policy Search | rllab/algos/reps.py |
| Cross Entropy Method (CEM) | Evolutionary | rllab/algos/cem.py |
| Covariance Matrix Adaptation ES (CMA-ES) | Evolutionary | rllab/algos/cma_es.py |
| Deep Deterministic Policy Gradient (DDPG) | Actor-Critic | rllab/algos/ddpg.py |

Many of these algorithms inherit from a common base class structure, allowing for code reuse and simplified implementation of new methods.

**Algorithm Hierarchy**

```mermaid
graph TD
    subgraph "Algorithm System"
        RLAlg["RLAlgorithm"]
        BatchPolopt["BatchPolopt\n(Batch Policy Optimization)"]
        
        TRPO["TRPO\n(Trust Region Policy Optimization)"]
        TNPG["TNPG\n(Truncated Natural Policy Gradient)"]
        VPG["VPG\n(Vanilla Policy Gradient)"]
        CEM["CEM\n(Cross-Entropy Method)"]
        CMAES["CMA-ES\n(Covariance Matrix Adaptation)"]
        DDPG["DDPG\n(Deep Deterministic Policy Gradient)"]
        
        RLAlg --> BatchPolopt
        BatchPolopt --> TRPO
        BatchPolopt --> TNPG
        BatchPolopt --> VPG
        RLAlg --> CEM
        RLAlg --> CMAES
        RLAlg --> DDPG
    end
```

Sources: [README.md:14-24]()

## Environment System

The environment system provides a standardized interface for reinforcement learning tasks. It supports both built-in environments and integrations with external simulation platforms.

**Environment System Architecture**

```mermaid
graph LR
    subgraph "Environment System"
        BaseEnv["Env\n(Base Environment)"]
        ProxyEnv["ProxyEnv\n(Environment Wrapper)"]
        GymEnv["GymEnv\n(OpenAI Gym Integration)"]
        MujocoEnv["MujocoEnv\n(MuJoCo Physics)"]
        NormEnv["NormalizedEnv\n(Observation/Reward Normalization)"]
        
        BaseEnv --> ProxyEnv
        ProxyEnv --> NormEnv
        BaseEnv --> GymEnv
        BaseEnv --> MujocoEnv
    end
```

Key features of the environment system:
- Common interface for all environments (observation/action spaces, step, reset)
- Environment wrappers to modify behavior (e.g., normalizing observations)
- Integration with OpenAI Gym environments
- Support for MuJoCo physics-based continuous control environments

Sources: [README.md:26]()

## Policy System

The policy system implements parametric policies that map observations to actions. These are typically neural networks with various architectures.

**Policy System Architecture**

```mermaid
graph TD
    subgraph "Policy System"
        BasePolicy["Policy\n(Base Policy)"]
        StochPolicy["StochasticPolicy"]
        DetPolicy["DeterministicPolicy"]
        
        MLPTypes["MLP Policy Types"]
        RNNTypes["Recurrent Policy Types"]
        
        GaussianMLP["GaussianMLPPolicy"]
        CategoricalMLP["CategoricalMLPPolicy"]
        GaussianLSTM["GaussianLSTMPolicy"]
        GaussianGRU["GaussianGRUPolicy"]
        DetMLP["DeterministicMLPPolicy"]
        
        BasePolicy --> StochPolicy
        BasePolicy --> DetPolicy
        
        StochPolicy --> MLPTypes
        StochPolicy --> RNNTypes
        DetPolicy --> MLPTypes
        
        MLPTypes --> GaussianMLP
        MLPTypes --> CategoricalMLP
        MLPTypes --> DetMLP
        RNNTypes --> GaussianLSTM
        RNNTypes --> GaussianGRU
    end
```

The policy system includes:
- Base classes for all policies
- Stochastic policies (outputting distributions over actions)
- Deterministic policies (outputting specific actions)
- Various neural network architectures (MLPs, LSTMs, GRUs)
- Support for continuous and discrete action spaces

Sources: [README.md:31-32]()

## Experiment System

The experiment system handles the logistics of running reinforcement learning experiments, including configuration, execution, and results collection.

**Experiment System Architecture**

```mermaid
graph TD
    subgraph "Experiment System"
        runExpLite["run_experiment_lite\n(Experiment Runner)"]
        VariantGen["VariantGenerator\n(Parameter Sweeps)"]
        Snapshot["Snapshot Management"]
        
        LocalExec["Local Execution"]
        DockerExec["Docker Execution"]
        EC2Exec["EC2 Execution"]
        
        runExpLite --> LocalExec
        runExpLite --> DockerExec
        runExpLite --> EC2Exec
        
        VariantGen --> runExpLite
        runExpLite --> Snapshot
    end
```

Key features:
- Support for local and distributed execution
- Parameter sweep generation for hyperparameter tuning
- Experiment snapshotting and resuming
- Integration with cloud platforms (EC2)
- Logging and results visualization

Sources: [README.md:30]()

## Framework Features

Beyond the core components, rllab provides several additional features:

1. **OpenAI Gym Integration**: Full compatibility with Gym environments
2. **EC2 Cluster Support**: Tools for running experiments on AWS EC2
3. **Visualization Tools**: Utilities for visualizing experiment results
4. **Theano Foundation**: Main modules use Theano as the underlying framework
5. **TensorFlow Support**: Alternative implementations in the sandbox directory

Sources: [README.md:26-32]()

## Technical Requirements

- Python 3.5+ (older Python 2 version available on a separate branch)
- Theano for main implementation
- TensorFlow support in sandbox/rocky/tf directory
- MuJoCo for physics-based environments

Sources: [README.md:28-32]()

## Current Status

It's important to note that rllab is no longer under active development. An alliance of researchers has adopted the codebase and continues to maintain it under the name [garage](https://github.com/rlworkgroup/garage). For new projects, it's recommended to use the garage codebase, which shares most of its code with rllab but includes additional features and improvements.

Sources: [README.md:1-5]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/user/installation.rst](docs/user/installation.rst)
- [environment.yml](environment.yml)
- [rllab/envs/gym_env.py](rllab/envs/gym_env.py)
- [scripts/setup_linux.sh](scripts/setup_linux.sh)
- [scripts/setup_osx.sh](scripts/setup_osx.sh)
- [scripts/submit_gym.py](scripts/submit_gym.py)

</details>



This document provides detailed instructions for installing and setting up the rllab reinforcement learning framework. It covers both automated and manual installation methods on Linux and Mac OS X systems, and guides you through all necessary configuration steps. For information about Docker and EC2 deployment options, see [Docker and EC2 Setup](#2.1).

## Prerequisites

Before installing rllab, ensure your system meets the following requirements:

- Python 3.5.2 (the framework is built specifically for this version)
- Anaconda Python distribution
- Git

### System Dependencies

Depending on your operating system, you'll need to install different system packages:

#### Linux
```bash
sudo apt-get update
sudo apt-get install -y python-pip python-dev swig cmake build-essential zlib1g-dev
sudo apt-get build-dep -y python-pygame
sudo apt-get build-dep -y python-scipy
```

#### Mac OS X
```bash
brew install swig sdl sdl_image sdl_mixer sdl_ttf portmidi
```

Sources: [scripts/setup_linux.sh:9-14](), [scripts/setup_osx.sh:15-18]()

## Installation Process Overview

```mermaid
flowchart TD
    subgraph "Installation Options"
        A["Express Install"] --> |"Linux"| B["./scripts/setup_linux.sh"]
        A --> |"Mac OS X"| C["./scripts/setup_osx.sh"]
        D["Manual Install"] --> E["Install System Dependencies"]
        E --> F["Create Conda Environment"]
    end
    
    subgraph "Configuration"
        G["Set PYTHONPATH"]
        H["Activate Conda Environment"]
        I["Optional: Setup MuJoCo"]
    end
    
    B --> G
    C --> G
    F --> G
    G --> H
    H --> I
```

Sources: [docs/user/installation.rst:10-47]()

## Express Installation (Recommended)

The quickest way to set up rllab is through the provided setup scripts.

### Linux Installation

1. Clone the repository
2. Run the setup script:
```bash
./scripts/setup_linux.sh
```
3. This will install all necessary system dependencies and create a conda environment called `rllab3`

### Mac OS X Installation

1. Clone the repository
2. Ensure Homebrew is installed
3. Run the setup script:
```bash
./scripts/setup_osx.sh
```
4. This will install all necessary system dependencies and create a conda environment called `rllab3`

Sources: [docs/user/installation.rst:17-33](), [scripts/setup_linux.sh](), [scripts/setup_osx.sh]()

## Manual Installation

If you prefer to have more control over the installation process, you can follow these steps instead:

### 1. Install Anaconda

Download and install Anaconda Python distribution (Python 3.5) from https://www.continuum.io/downloads

### 2. Install System Dependencies

Follow the system dependencies installation instructions for your operating system as detailed in the Prerequisites section.

### 3. Create Conda Environment

Create the conda environment directly from the provided environment file:

```bash
conda env create -f environment.yml
```

This will create a conda environment named `rllab3` with all required dependencies.

Sources: [docs/user/installation.rst:51-93]()

## Configuration

### Setting PYTHONPATH

To ensure rllab is in your Python path, you need to set the `PYTHONPATH` environment variable:

```bash
export PYTHONPATH=/path/to/rllab:$PYTHONPATH
```

Add this line to your `.bashrc` or `.bash_profile` to make it permanent.

### Activating the Conda Environment

Whenever you want to use rllab, you need to activate the conda environment:

```bash
source activate rllab3
```

Sources: [docs/user/installation.rst:8-16](), [docs/user/installation.rst:34-39]()

## Dependencies and Components

```mermaid
flowchart TD
    subgraph "rllab Environment"
        conda["Conda Environment (rllab3)"]
        
        subgraph "Core Libraries"
            numpy["NumPy 1.12.0"]
            scipy["SciPy"]
            matplotlib["Matplotlib"]
            theano["Theano"]
            lasagne["Lasagne"]
            tensorflow["TensorFlow"]
        end
        
        subgraph "RL Components"
            gym["OpenAI Gym v0.7.4"]
            mujoco["MuJoCo-py v0.5.7"]
            pytorch["PyTorch 0.1.9"]
        end
        
        subgraph "Utilities"
            joblib["Joblib 0.10.3"]
            h5py["h5py"]
            pandas["Pandas"]
            awscli["AWS CLI"]
        end
    end
    
    conda --> Core Libraries
    conda --> RL Components
    conda --> Utilities
```

Sources: [environment.yml]()

## Optional: MuJoCo Setup

To run experiments that depend on MuJoCo environments, additional setup is required:

1. Obtain a license for MuJoCo v1.31
2. Run the MuJoCo setup script:
```bash
./scripts/setup_mujoco.sh
```
3. Follow the instructions prompted by the script

The MuJoCo Python bindings are installed as part of the conda environment through:
```
git+https://github.com/inksci/mujoco-py-v0.5.7.git
```

Sources: [docs/user/installation.rst:41-47](), [environment.yml:41]()

## Optional: OpenAI Gym Integration

rllab provides integration with OpenAI Gym environments through the `GymEnv` class. The necessary packages are already installed in the conda environment, including:

```
git+https://github.com/openai/gym.git@v0.7.4#egg=gym
```

To submit your results to OpenAI Gym:

1. Register an account on https://gym.openai.com
2. Set the `OPENAI_GYM_API_KEY` environment variable with your API key
3. Use the provided script to submit results:
```bash
python scripts/submit_gym.py path/to/log_dir
```

Sources: [rllab/envs/gym_env.py](), [environment.yml:52](), [scripts/submit_gym.py]()

## Environment Contents

The rllab conda environment includes a comprehensive set of packages for reinforcement learning research:

| Category | Key Packages |
|----------|-------------|
| Core ML  | NumPy 1.12.0, SciPy, Theano, Lasagne, TensorFlow 1.0.1, PyTorch 0.1.9 |
| RL Tools | OpenAI Gym 0.7.4, MuJoCo-py 0.5.7, Chainer 1.18.0 |
| Visualization | Matplotlib, Plotly, Pygame |
| Utilities | Pandas, Joblib 0.10.3, Flask, Boto3, AWS CLI |
| Development | IPython, Jupyter, Nose2, IPDb |

Sources: [environment.yml]()

## Verification

To verify your installation:

1. Activate the conda environment:
```bash
source activate rllab3
```

2. Check that the PYTHONPATH is set:
```bash
echo $PYTHONPATH
```
Should include the path to rllab.

3. Try importing rllab in Python:
```python
python -c "import rllab; print('Installation successful!')"
```

## Troubleshooting

- **Import errors**: Ensure your PYTHONPATH includes the rllab directory
- **Missing dependencies**: Make sure you have activated the rllab3 conda environment
- **MuJoCo issues**: Verify that your MuJoCo license is properly installed
- **Gym environment errors**: Check that you have the correct version of OpenAI Gym (v0.7.4)

If you encounter issues with specific environments or algorithms, consult the relevant sections of the documentation for more detailed troubleshooting advice.

---

# Page: Docker and EC2 Setup

# Docker and EC2 Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/tester_Dockerfile](docker/tester_Dockerfile)
- [docs/user/cluster.rst](docs/user/cluster.rst)
- [docs/user/cluster_1.png](docs/user/cluster_1.png)
- [docs/user/cluster_2.png](docs/user/cluster_2.png)
- [docs/user/cluster_3.png](docs/user/cluster_3.png)
- [rllab/config_personal_template.py](rllab/config_personal_template.py)
- [scripts/setup_ec2_for_rllab.py](scripts/setup_ec2_for_rllab.py)

</details>



This page documents how to set up and use Docker containers and Amazon EC2 instances with rllab, enabling you to run experiments locally in isolated containers or distribute them across cloud computing resources. For general installation instructions, see [Installation and Setup](#2), and for information about distributed execution across multiple machines, see [Distributed Execution](#4.3).

## 1. Overview

rllab provides support for running experiments in Docker containers and on Amazon EC2 instances, which offers several advantages:

- Consistent environment across different machines
- Easy access to GPU resources
- Ability to run multiple experiments in parallel on cloud infrastructure
- Experiment snapshots and result storage on S3

```mermaid
flowchart TD
    subgraph "Experiment Execution Options"
        Local["Local Execution"]
        Docker["Docker Execution"]
        EC2["EC2 Execution"]
    end
    
    subgraph "AWS Resources"
        S3["S3 Bucket\nRLLAB_S3_BUCKET"]
        EC2Instances["EC2 Instances"]
        IAMRole["IAM Role\n'rllab'"]
    end
    
    runExpLite["run_experiment_lite()"]
    
    runExpLite --> Local
    runExpLite --> Docker
    runExpLite --> EC2
    
    EC2 --> EC2Instances
    EC2 --> S3
    EC2Instances --> S3
    IAMRole --- EC2Instances
```

Sources: [scripts/setup_ec2_for_rllab.py:317-321](), [docs/user/cluster.rst:8-16]()

## 2. Docker Setup

rllab provides Docker images with all dependencies pre-installed, allowing you to run experiments in a consistent environment.

### 2.1 Available Docker Images

The framework offers two main Docker images:

- `dementrock/rllab3-shared` - Standard image without GPU support
- `dementrock/rllab3-shared-gpu` - Image with GPU support via CUDA

These images are referenced in the configuration file and selected based on whether GPU support is needed.

```mermaid
flowchart LR
    subgraph "Docker Images"
        CPU["dementrock/rllab3-shared\n(CPU Only)"]
        GPU["dementrock/rllab3-shared-gpu\n(GPU Support)"]
    end
    
    Config["config_personal.py\nUSE_GPU setting"] -->|USE_GPU=False| CPU
    Config -->|USE_GPU=True| GPU
    
    CPU --> Experiment["Experiment Execution"]
    GPU --> Experiment
```

Sources: [scripts/setup_ec2_for_rllab.py:18-32](), [rllab/config_personal_template.py:3-5]()

### 2.2 Using Docker with rllab

When using Docker with rllab, the `run_experiment_lite` function manages the Docker container lifecycle. The process works as follows:

1. Your experiment script is executed locally until the `run_experiment_lite` function is called
2. The code and dependencies are mounted into a Docker container
3. The experiment runs inside the container
4. Results are saved to the specified log directory

The Docker log directory is configured in your personal configuration file, defaulting to `/tmp/expt`.

Sources: [scripts/setup_ec2_for_rllab.py:33](), [rllab/config_personal_template.py:9]()

## 3. EC2 Setup

Running rllab experiments on EC2 requires a one-time setup process to configure AWS resources and credentials.

### 3.1 Prerequisites

Before setting up EC2 for rllab, you need:

1. An AWS account with billing set up
2. AWS access key and secret key with administrator permissions
3. Python environment with boto3 installed

Sources: [docs/user/cluster.rst:10-11]()

### 3.2 AWS Credentials Configuration

Set up your AWS credentials by configuring the following environment variables:

```
AWS_ACCESS_KEY="your access key"
AWS_ACCESS_SECRET="your access secret"
RLLAB_S3_BUCKET="bucket-name-for-experiment-data"
```

You can add these to your `~/.bash_profile` or equivalent for permanent access.

Additionally, configure the AWS CLI by running `aws configure` or by creating `~/.aws/credentials` with:

```
[default]
aws_access_key_id = your-access-key
aws_secret_access_key = your-access-secret
```

Sources: [docs/user/cluster.rst:29-48](), [scripts/setup_ec2_for_rllab.py:11-13]()

### 3.3 Running the Setup Script

The `setup_ec2_for_rllab.py` script automates the AWS resource configuration process:

```bash
python scripts/setup_ec2_for_rllab.py
```

This script performs several key tasks:

1. Creates an S3 bucket for storing experiment data
2. Sets up IAM roles and policies for EC2 instances
3. Creates EC2 security groups and key pairs in multiple regions
4. Generates a personalized configuration file

Sources: [docs/user/cluster.rst:54](), [scripts/setup_ec2_for_rllab.py:317-321]()

```mermaid
flowchart TD
    subgraph "setup_ec2_for_rllab.py"
        setupS3["setup_s3()\nCreate S3 Bucket"]
        setupIAM["setup_iam()\nCreate IAM Role"]
        setupEC2["setup_ec2()\nCreate Security Groups & Keys"]
        writeConfig["write_config()\nCreate config_personal.py"]
    end
    
    Start["Start Script"] --> setupS3
    setupS3 --> setupIAM
    setupIAM --> setupEC2
    setupEC2 --> writeConfig
    writeConfig --> End["Setup Complete"]
    
    setupS3 -.-> S3["S3 Bucket\n(RLLAB_S3_BUCKET)"]
    setupIAM -.-> IAM["IAM Role & Policies\n(rllab)"]
    setupEC2 -.-> SG["Security Groups\n(rllab-sg)"]
    setupEC2 -.-> Keys["EC2 Key Pairs\n(rllab-region)"]
    writeConfig -.-> Config["config_personal.py"]
```

Sources: [scripts/setup_ec2_for_rllab.py:108-314]()

### 3.4 EC2 Configuration Details

Once setup is complete, a `config_personal.py` file is created with the following key settings:

| Setting | Description | Default Value |
|---------|-------------|---------------|
| USE_GPU | Whether to use GPU-enabled instances | False |
| AWS_REGION_NAME | AWS region to launch instances in | "us-west-1" |
| DOCKER_IMAGE | Docker image to use for experiments | "dementrock/rllab3-shared" or "dementrock/rllab3-shared-gpu" |
| AWS_S3_PATH | S3 path for storing experiment results | "s3://your-bucket/rllab/experiments" |
| AWS_CODE_SYNC_S3_PATH | S3 path for code synchronization | "s3://your-bucket/rllab/code" |
| AWS_INSTANCE_TYPE | EC2 instance type | "c4.2xlarge" or "g2.2xlarge" (with GPU) |
| AWS_SPOT | Whether to use spot instances | True |
| AWS_SPOT_PRICE | Maximum price for spot instances | "0.5" |

You can modify these settings in your `config_personal.py` file to customize your EC2 configuration.

Sources: [scripts/setup_ec2_for_rllab.py:18-105](), [rllab/config_personal_template.py:1-46]()

## 4. Running Experiments

### 4.1 Running Experiments on EC2

To run an experiment on EC2, use the `run_experiment_lite` function with the appropriate parameters:

```python
from rllab.misc.instrument import run_experiment_lite

# ... your experiment code ...

run_experiment_lite(
    stub_method_call=your_experiment_function,
    mode="ec2",
    # ... other parameters ...
)
```

When `mode="ec2"` is specified, rllab will:

1. Package your code and upload it to S3
2. Launch EC2 instances as specified in your configuration
3. Set up the environment and run your experiment on the instances
4. Save results to S3

Sources: [docs/user/cluster.rst:56-58]()

### 4.2 Downloading and Viewing Results

After your experiments are running (or have completed), you can download the results using:

```bash
python scripts/sync_s3.py your-experiment-name
```

This downloads the experiment data to `data/s3/your-experiment-name`. You can then view the results using:

```bash
python rllab/viskit/frontend.py data/s3/your-experiment-name
```

Navigate to http://localhost:5000 in your browser to view the results.

Sources: [docs/user/cluster.rst:58-59]()

## 5. EC2 Instance Architecture

When running experiments on EC2, rllab sets up a specific architecture to manage experiment execution and data storage.

```mermaid
flowchart LR
    subgraph "Local Machine"
        Code["Experiment Code"]
        Config["config_personal.py"]
        runExp["run_experiment_lite()"]
    end
    
    subgraph "AWS Resources"
        S3Code["S3 Code Bucket\n(AWS_CODE_SYNC_S3_PATH)"]
        S3Data["S3 Data Bucket\n(AWS_S3_PATH)"]
        
        subgraph "EC2 Instance"
            DockerCont["Docker Container\n(DOCKER_IMAGE)"]
            DockerLog["Docker Log Directory\n(DOCKER_LOG_DIR)"]
        end
    end
    
    Code -->|"Upload"| S3Code
    runExp -->|"Launch"| EC2Instance
    S3Code -->|"Download"| DockerCont
    DockerCont -->|"Execute Experiment"| DockerLog
    DockerLog -->|"Upload Results"| S3Data
    S3Data -->|"Download for Analysis"| LocalAnalysis["Local Analysis"]
```

Sources: [scripts/setup_ec2_for_rllab.py:35-38](), [rllab/config_personal_template.py:30-37]()

## 6. Advanced Configuration Options

The EC2 setup allows for several advanced configuration options:

### 6.1 Region and Instance Selection

You can configure which AWS region and instance types to use. The setup script supports multiple AWS regions and automatically selects appropriate AMIs:

| Region | Default AMI |
|--------|-------------|
| us-east-1 | ami-83f26195 |
| us-east-2 | ami-66614603 |
| us-west-1 | ami-576f4b37 |
| us-west-2 | ami-b8b62bd8 |
| ... | ... |

For GPU workloads, `g2.2xlarge` instances are used, while CPU-only workloads default to `c4.2xlarge`.

Sources: [scripts/setup_ec2_for_rllab.py:39-54](), [scripts/setup_ec2_for_rllab.py:56-59]()

### 6.2 Code Synchronization

You can control which files are synchronized to EC2 instances using the `FAST_CODE_SYNC_IGNORES` setting, which specifies patterns to exclude:

```python
FAST_CODE_SYNC_IGNORES = [
    ".git",
    "data/local",
    "data/s3",
    # ... other patterns ...
]
```

This helps reduce upload time by excluding unnecessary files.

Sources: [scripts/setup_ec2_for_rllab.py:81-102]()

## 7. Troubleshooting

### 7.1 Common Issues

1. **AWS Credential Issues**: Ensure your AWS credentials are correctly set up as environment variables or in `~/.aws/credentials`.

2. **S3 Bucket Name Conflicts**: S3 bucket names must be globally unique. If the setup script fails with a bucket already exists error, choose a different bucket name.

3. **Instance Launch Failures**: Check the EC2 console for error messages. Common issues include exceeding instance limits or spot instance price being too low.

4. **Code Sync Failures**: Large repositories may time out during synchronization. Consider adding more directories to `FAST_CODE_SYNC_IGNORES`.

Sources: [scripts/setup_ec2_for_rllab.py:216-226]()

### 7.2 IAM Permissions

The setup script creates an IAM role named `rllab` with the following permissions:

- Full S3 access
- Resource Groups and Tag Editor access
- EC2 instance termination
- EC2 tag creation

If your AWS account has restricted permissions, you may need to adjust these settings or have an administrator run the setup script.

Sources: [scripts/setup_ec2_for_rllab.py:148-205]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [rllab/core/serializable.py](rllab/core/serializable.py)
- [tests/test_serializable.py](tests/test_serializable.py)

</details>



This page provides an overview of the main components and systems that make up the rllab reinforcement learning framework. It covers the high-level architecture and explains how the various components interact with each other. For detailed information about specific components, please refer to their dedicated pages ([Environment System](#3.1), [Policy System](#3.2), [Algorithm System](#3.3), etc.).

## System Overview

rllab is structured as a modular framework composed of several core components that work together to enable reinforcement learning experimentation. These components include:

1. **Environment System** - Provides the interface for reinforcement learning environments
2. **Policy System** - Implements agent behaviors through various policy types
3. **Algorithm System** - Implements reinforcement learning algorithms
4. **Sampling System** - Handles collecting samples from environment interactions
5. **Experiment System** - Manages experiment execution and configuration
6. **Serialization System** - Enables saving and loading of components

### Core Components Architecture

The following diagram illustrates the main components of rllab and their relationships:

```mermaid
graph TD
    subgraph "Core Components"
        ENV["Environment System<br>(rllab/envs)"]
        POL["Policy System<br>(rllab/policies)"]
        ALG["Algorithm System<br>(rllab/algos)"]
        SMP["Sampling System<br>(rllab/sampler)"]
        EXP["Experiment System<br>(rllab/misc/instrument)"]
        SER["Serialization System<br>(rllab/core/serializable)"]
    end
    
    ALG --> ENV
    ALG --> POL
    ALG --> SMP
    
    SMP --> ENV
    SMP --> POL
    
    EXP --> ALG
    EXP --> SER
    
    POL -.-> SER["Serialization<br>(Serializable)"]
    ALG -.-> SER
    ENV -.-> SER
```

Sources: [README.md:14-30](). [rllab/core/serializable.py:5-65]()

## Component Interactions

The core components in rllab work together in a specific flow:

1. The **Experiment System** initializes and configures the experiment, setting up the algorithm, policy, and environment.
2. The **Algorithm System** implements the reinforcement learning logic, using:
   - The **Environment System** to provide the RL tasks
   - The **Policy System** to represent the agent's behavior
   - The **Sampling System** to collect training data
3. The **Serialization System** allows components to be saved, loaded, and cloned throughout the experiment lifecycle.

```mermaid
sequenceDiagram
    participant Experiment as "Experiment System"
    participant Algorithm as "Algorithm System"
    participant Sampling as "Sampling System"
    participant Environment as "Environment System"
    participant Policy as "Policy System"
    participant Serialization as "Serialization System"
    
    Experiment->>Algorithm: initialize
    Experiment->>Environment: initialize
    Experiment->>Policy: initialize
    
    loop Training
        Algorithm->>Sampling: collect_samples()
        Sampling->>Environment: step(action)
        Sampling->>Policy: get_action(observation)
        Sampling-->>Algorithm: return samples
        Algorithm->>Policy: update policy
        Algorithm->>Serialization: save snapshots
    end
    
    Experiment->>Serialization: save results
```

Sources: [README.md:14-30]()

## Serialization System

The Serialization System is a key infrastructure component that enables saving, loading, and cloning of rllab objects. It is implemented through the `Serializable` class.

### Serializable Class

The `Serializable` class provides a common interface for serialization across the framework. Any component that needs to be serialized (such as policies, environments, or algorithms) should inherit from this class.

Key features of the `Serializable` class include:

- **Quick initialization**: The `quick_init` method captures constructor arguments for later reconstruction
- **State management**: The `__getstate__` and `__setstate__` methods handle serialization and deserialization
- **Object cloning**: The `clone` method creates a new instance with optionally modified parameters

```mermaid
classDiagram
    class Serializable {
        +__init__(*args, **kwargs)
        +quick_init(locals_)
        +__getstate__()
        +__setstate__(d)
        +clone(obj, **kwargs)
    }
    
    class RLComponent {
        +specific_methods()
    }
    
    RLComponent --|> Serializable
```

Sources: [rllab/core/serializable.py:5-65](), [tests/test_serializable.py:7-36]()

### Using Serialization

Components that need to be serialized inherit from `Serializable` and call `quick_init` in their constructors. The example below demonstrates how this is done:

```
class Component(Serializable):
    def __init__(self, param1, param2, **kwargs):
        Serializable.quick_init(self, locals())
        # Rest of initialization
```

This enables:
- Saving experiment state for resuming later
- Cloning components with modified parameters
- Creating variants of experiments with different settings

Sources: [tests/test_serializable.py:7-36]()

## Environment System

The Environment System provides a standardized interface for reinforcement learning environments. It follows a design pattern similar to OpenAI Gym, supporting various simulation backends.

Key environment types include:
- **Base Environment** - Core interface for all environments
- **Proxy Environment** - Wrapper environments that modify behavior
- **Normalized Environment** - Standardizes observations and rewards
- **MuJoCo Environment** - Physics-based continuous control tasks
- **Gym Environment** - Integration with OpenAI Gym environments

For more details on specific environment implementations, see [Environment System](#3.1).

Sources: [README.md:26]()

## Policy System

The Policy System implements various agent behaviors. It includes different policy architectures:

- **Stochastic Policies** - Output distributions over actions
  - Gaussian MLP policies for continuous action spaces
  - Categorical MLP policies for discrete action spaces
- **Deterministic Policies** - Output specific actions
- **Recurrent Policies** - Policies with memory (LSTM, GRU)

For more details on specific policy implementations, see [Policy System](#3.2).

Sources: [README.md:17-24]()

## Algorithm System

The Algorithm System implements various reinforcement learning algorithms. rllab includes:

- Policy Gradient Methods:
  - Trust Region Policy Optimization (TRPO)
  - Truncated Natural Policy Gradient (TNPG)
  - REINFORCE (Vanilla Policy Gradient)
  - Reward-Weighted Regression (RWR)
  - Relative Entropy Policy Search (REPS)
- Other Methods:
  - Deep Deterministic Policy Gradient (DDPG)
  - Cross Entropy Method (CEM)
  - Covariance Matrix Adaptation Evolution Strategy (CMA-ES)

For more details on specific algorithm implementations, see [Algorithm System](#3.3).

```mermaid
graph TD
    subgraph "Algorithm System"
        RLAlgorithm["RLAlgorithm<br>(Base class)"]
        BatchPolopt["BatchPolopt<br>(Batch Policy Optimization)"]
        
        TRPO["TRPO<br>(Trust Region Policy Optimization)"]
        TNPG["TNPG<br>(Truncated Natural Policy Gradient)"]
        VPG["VPG<br>(Vanilla Policy Gradient)"]
        ERWR["ERWR<br>(Reward-Weighted Regression)"]
        REPS["REPS<br>(Relative Entropy Policy Search)"]
        CEM["CEM<br>(Cross-Entropy Method)"]
        CMAES["CMAES<br>(CMA Evolution Strategy)"]
        DDPG["DDPG<br>(Deep Deterministic Policy Gradient)"]
        
        RLAlgorithm --> BatchPolopt
        BatchPolopt --> TRPO
        BatchPolopt --> TNPG
        BatchPolopt --> VPG
        BatchPolopt --> ERWR
        BatchPolopt --> REPS
        RLAlgorithm --> CEM
        RLAlgorithm --> CMAES
        RLAlgorithm --> DDPG
    end
```

Sources: [README.md:17-24]()

## Sampling System

The Sampling System is responsible for collecting training data through environment interactions. It manages:

- Trajectory collection
- Sample organization and processing
- Parallelized sampling
- Batch handling

For more details on the sampling methods, see [Sampling System](#3.4).

## Experiment System

The Experiment System manages the setup, execution, and monitoring of reinforcement learning experiments. It includes:

- Experiment configuration
- Execution environments (local, Docker, EC2, Kubernetes)
- Variant generation for hyperparameter sweeps
- Logging and result management

For more information on running experiments, see [Running Experiments](#4).

Sources: [README.md:30]()

## Framework Integration

rllab is designed to integrate with other frameworks and tools:

- **OpenAI Gym**: Full compatibility with Gym environments
- **TensorFlow**: Support through sandbox implementation
- **Theano**: Main backend for computation
- **AWS EC2**: Support for running experiments on cloud infrastructure

This modular design allows users to leverage existing tools and environments while benefiting from rllab's experiment management capabilities.

Sources: [README.md:26-32]()

---

# Page: Environment System

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [environment.yml](environment.yml)
- [rllab/envs/base.py](rllab/envs/base.py)
- [rllab/envs/gym_env.py](rllab/envs/gym_env.py)
- [rllab/envs/mujoco/mujoco_env.py](rllab/envs/mujoco/mujoco_env.py)
- [rllab/envs/mujoco/swimmer_env.py](rllab/envs/mujoco/swimmer_env.py)
- [rllab/envs/normalized_env.py](rllab/envs/normalized_env.py)
- [rllab/envs/proxy_env.py](rllab/envs/proxy_env.py)
- [rllab/misc/logger.py](rllab/misc/logger.py)
- [sandbox/rocky/tf/samplers/batch_sampler.py](sandbox/rocky/tf/samplers/batch_sampler.py)
- [scripts/submit_gym.py](scripts/submit_gym.py)

</details>



The Environment System in rllab provides a standardized interface for reinforcement learning environments. This system defines how agents interact with environments, the structure of observations and actions, and integrates with external simulators like OpenAI Gym and MuJoCo. For algorithm implementations that use these environments, see [Algorithm System](#3.3).

## Environment System Architecture

The rllab environment system follows a modular design with a clear inheritance hierarchy. It consists of base classes that define the interface, wrapper classes for adding functionality, and concrete implementations for specific simulators.

### Environment Class Hierarchy

```mermaid
classDiagram
    class Env {
        +step(action)
        +reset()
        +action_space()
        +observation_space()
        +render()
        +terminate()
        +horizon()
    }
    
    class ProxyEnv {
        -_wrapped_env
        +wrapped_env()
    }
    
    class NormalizedEnv {
        -_scale_reward
        -_normalize_obs
        -_normalize_reward
        -_obs_mean
        -_obs_var
        +_apply_normalize_obs(obs)
        +_apply_normalize_reward(reward)
    }
    
    class GymEnv {
        -env
        -env_id
        -_observation_space
        -_action_space
        -_horizon
        -_log_dir
    }
    
    class MujocoEnv {
        -model
        -data
        -frame_skip
        -init_qpos
        -init_qvel
        +forward_dynamics(action)
        +reset_mujoco()
    }
    
    Env <|-- ProxyEnv
    ProxyEnv <|-- NormalizedEnv
    Env <|-- GymEnv
    Env <|-- MujocoEnv
    MujocoEnv <|-- SwimmerEnv
```

Sources: [rllab/envs/base.py](), [rllab/envs/proxy_env.py](), [rllab/envs/normalized_env.py](), [rllab/envs/gym_env.py](), [rllab/envs/mujoco/mujoco_env.py](), [rllab/envs/mujoco/swimmer_env.py]()

## Base Environment Interface

The `Env` class in rllab defines the core interface that all environment implementations must adhere to. This interface standardizes how agents interact with environments, regardless of the underlying implementation.

Key methods that all environments must implement:

| Method | Description |
|--------|-------------|
| `step(action)` | Executes an action in the environment and returns `Step(observation, reward, done, **info)` |
| `reset()` | Resets the environment to an initial state and returns the initial observation |
| `action_space()` | Returns a `Space` object that defines the format of valid actions |
| `observation_space()` | Returns a `Space` object that defines the format of observations |
| `render()` | Optional method to render the environment visually |
| `horizon()` | Returns the maximum number of timesteps in an episode, if applicable |
| `terminate()` | Cleans up resources when done using the environment |

Example of the `step` method interface:

```python
def step(self, action):
    """
    Run one timestep of the environment's dynamics.
    Returns a Step object with:
      - observation: agent's observation of the current environment
      - reward: amount of reward from the last action
      - done: whether the episode has ended
      - info: auxiliary diagnostic information
    """
    # Implementation
    return Step(observation, reward, done, **info)
```

Sources: [rllab/envs/base.py:7-82]()

## Environment Spaces

rllab defines space objects that formalize the structure of both actions and observations. These spaces are crucial for:
- Validating that actions are within valid ranges
- Properly formatting observations
- Enabling automatic space conversion between different frameworks

The environment system interfaces with rllab's space classes:

```mermaid
classDiagram
    class Space {
        +sample()
        +contains(x)
        +flatten(x)
        +unflatten(x)
        +flatten_n(xs)
        +unflatten_n(xs)
        +flat_dim
    }
    
    class Box {
        -low
        -high
        +shape
    }
    
    class Discrete {
        -n
    }
    
    class Product {
        -components
    }
    
    Space <|-- Box
    Space <|-- Discrete
    Space <|-- Product
    
    Env --> Space : "defines action_space"
    Env --> Space : "defines observation_space"
```

Sources: [rllab/envs/base.py:33-47](), [rllab/envs/gym_env.py:25-33]()

## Proxy Environments and Wrappers

rllab implements a pattern for environment wrappers that modify the behavior of existing environments. This is done through the `ProxyEnv` class, which delegates all methods to a wrapped environment while allowing subclasses to override specific behavior.

### Environment Wrapping Pattern

```mermaid
flowchart TD
    subgraph "Environment Wrapping"
        Agent["Agent"] --> ProxyEnv["ProxyEnv"]
        ProxyEnv --> WrappedEnv["Wrapped Environment"]
        
        subgraph "Examples"
            NormalizedEnv["NormalizedEnv\n- Normalizes observations\n- Scales rewards\n- Rescales actions"]
        end
        
        ProxyEnv -.-> NormalizedEnv
    end
```

The `NormalizedEnv` class is a key example of a proxy environment that:
1. Normalizes observations to zero mean and unit variance
2. Normalizes rewards to have unit variance
3. Rescales actions to be within a standard range

```python
# Example of how wrapping works
env = GymEnv('HalfCheetah-v2')  # Base environment
normalized_env = NormalizedEnv(env)  # Wrap with normalization
```

Sources: [rllab/envs/proxy_env.py:5-46](), [rllab/envs/normalized_env.py:11-103]()

## Integration with External Libraries

### OpenAI Gym Integration

The `GymEnv` class wraps OpenAI Gym environments to make them compatible with rllab's interface. This provides access to the full range of Gym environments.

```mermaid
flowchart LR
    subgraph "Gym Integration"
        GymEnv["GymEnv"] --> gym["OpenAI Gym"]
        
        subgraph "Space Conversion"
            convert_gym_space["convert_gym_space()"]
            gym_Box["gym.spaces.Box"] --> rllab_Box["rllab.spaces.Box"]
            gym_Discrete["gym.spaces.Discrete"] --> rllab_Discrete["rllab.spaces.Discrete"]
            gym_Tuple["gym.spaces.Tuple"] --> rllab_Product["rllab.spaces.Product"]
        end
        
        GymEnv --> convert_gym_space
    end
```

Key features of Gym integration:
1. Space conversion between Gym spaces and rllab spaces
2. Support for Gym monitoring and video recording
3. Different video recording schedules (cubic, fixed interval, none)

Example of space conversion:
```python
def convert_gym_space(space):
    if isinstance(space, gym.spaces.Box):
        return Box(low=space.low, high=space.high)
    elif isinstance(space, gym.spaces.Discrete):
        return Discrete(n=space.n)
    elif isinstance(space, gym.spaces.Tuple):
        return Product([convert_gym_space(x) for x in space.spaces])
    else:
        raise NotImplementedError
```

Sources: [rllab/envs/gym_env.py:1-134]()

### MuJoCo Integration

The `MujocoEnv` class provides integration with the MuJoCo physics engine, which is commonly used for continuous control tasks.

```mermaid
flowchart TD
    subgraph "MuJoCo Integration"
        MujocoEnv["MujocoEnv"] --> MjModel["MjModel"]
        MujocoEnv --> MjViewer["MjViewer"]
        
        subgraph "Specific Environments"
            SwimmerEnv["SwimmerEnv"]
            Walker2dEnv["Walker2dEnv"]
            HalfCheetahEnv["HalfCheetahEnv"]
            HopperEnv["HopperEnv"]
        end
        
        MujocoEnv --> SwimmerEnv
        MujocoEnv --> Walker2dEnv
        MujocoEnv --> HalfCheetahEnv
        MujocoEnv --> HopperEnv
    end
```

Key features of MuJoCo integration:
1. Loading and instantiating MuJoCo models
2. Rendering with MuJoCo's visualization tools
3. Handling frame skipping for simulation efficiency
4. Managing state through qpos, qvel, qacc, and ctrl

Sources: [rllab/envs/mujoco/mujoco_env.py:1-246](), [rllab/envs/mujoco/swimmer_env.py:1-63]()

## Environment Interaction Flow

The following diagram shows how agents interact with environments in the rllab framework:

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    participant EnvWrappers
    
    Agent->>Environment: reset()
    Environment-->>Agent: initial observation
    
    loop Until episode ends
        Agent->>Agent: select action
        Agent->>Environment: step(action)
        Environment->>Environment: compute dynamics
        Environment->>EnvWrappers: process observation/reward
        Environment-->>Agent: Step(observation, reward, done, info)
        
        opt If done
            Agent->>Environment: reset()
            Environment-->>Agent: initial observation
        end
    end
    
    Agent->>Environment: terminate()
```

Sources: [rllab/envs/base.py:7-23](), [rllab/envs/gym_env.py:105-116](), [rllab/envs/mujoco/mujoco_env.py:184-191]()

## Example Environment Usage

Here's an example of how to use different environment types in rllab:

```python
# Using a Gym environment
gym_env = GymEnv('CartPole-v1')  # Standard Gym environment
obs = gym_env.reset()
action = gym_env.action_space.sample()  # Random action
next_obs, reward, done, info = gym_env.step(action)

# Using a MuJoCo environment
mujoco_env = SwimmerEnv()  # Specific MuJoCo environment
obs = mujoco_env.reset()
action = mujoco_env.action_space.sample()  # Random action
next_obs, reward, done, info = mujoco_env.step(action)

# Using a wrapped environment
base_env = GymEnv('HalfCheetah-v2')
normalized_env = NormalizedEnv(
    env=base_env,
    normalize_obs=True,
    normalize_reward=True
)
obs = normalized_env.reset()
action = normalized_env.action_space.sample()
next_obs, reward, done, info = normalized_env.step(action)
```

Sources: [rllab/envs/gym_env.py:58-116](), [rllab/envs/normalized_env.py:11-92](), [rllab/envs/mujoco/swimmer_env.py:10-45]()

## Integration with the Broader rllab Framework

The Environment System is a fundamental component of rllab that interacts with other systems:

```mermaid
flowchart TD
    subgraph "rllab Core Systems"
        EnvSystem["Environment System"]
        AlgoSystem["Algorithm System"]
        PolicySystem["Policy System"]
        SamplerSystem["Sampling System"]
    end
    
    SamplerSystem --> EnvSystem : "collects samples from"
    SamplerSystem --> PolicySystem : "uses policies to act in"
    AlgoSystem --> SamplerSystem : "requests samples via"
    AlgoSystem --> PolicySystem : "updates"
    AlgoSystem --> EnvSystem : "configures"
```

The environment system is designed to be easily integrated with different algorithms and sampling methods. For more information on these systems, see the [Algorithm System](#3.3) and [Sampling System](#3.4) documentation.

Sources: [rllab/envs/base.py:5-82](), [sandbox/rocky/tf/samplers/batch_sampler.py:16-41]()

---

# Page: Gym Integration

# Gym Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user/experiments.rst](docs/user/experiments.rst)
- [docs/user/gym_integration.rst](docs/user/gym_integration.rst)
- [environment.yml](environment.yml)
- [rllab/envs/gym_env.py](rllab/envs/gym_env.py)
- [scripts/submit_gym.py](scripts/submit_gym.py)

</details>



## Purpose and Scope

This document describes how rllab integrates with OpenAI Gym environments, allowing rllab's reinforcement learning algorithms to be applied to the wide range of environments provided by OpenAI Gym. It covers the `GymEnv` wrapper class that makes this integration possible, how to use it, video monitoring capabilities, and submitting results to the OpenAI Gym scoreboard.

For information about MuJoCo-specific environments, see [MuJoCo Environments](#3.1.2).

## Integration Architecture

The integration between rllab and OpenAI Gym is achieved through a wrapper class that adapts Gym environments to be compatible with rllab's environment interface.

**Gym Integration Architecture**

```mermaid
graph TD
    subgraph "rllab Core"
        rllab_env["Env (Base Class)"]
        rllab_spaces["rllab Spaces"]
        rllab_step["Step Object"]
        rllab_algo["RL Algorithms"]
    end
    
    subgraph "Gym Integration"
        GymEnv["GymEnv Wrapper"]
        convert_space["convert_gym_space()"]
        video_schedules["Video Schedules"]
    end
    
    subgraph "OpenAI Gym"
        gym_env["gym.envs"]
        gym_spaces["gym.spaces"]
        gym_wrappers["gym.wrappers.Monitor"]
    end
    
    GymEnv -.-> rllab_env
    GymEnv --> gym_env
    GymEnv --> gym_wrappers
    
    convert_space --> gym_spaces
    convert_space --> rllab_spaces
    
    GymEnv --> convert_space
    
    rllab_algo --> GymEnv
    
    GymEnv --> video_schedules
    video_schedules --> gym_wrappers
```

Sources: [rllab/envs/gym_env.py:1-134]()

## GymEnv Wrapper Class

The `GymEnv` class is the core component that enables rllab to work with Gym environments. It wraps Gym environments to conform to rllab's `Env` interface.

**GymEnv Class Structure**

```mermaid
classDiagram
    class Env {
        <<abstract>>
        +observation_space
        +action_space
        +reset()
        +step(action)
        +render()
    }
    
    class Serializable {
        +quick_init()
    }
    
    class GymEnv {
        -env
        -env_id
        -monitoring
        -_observation_space
        -_action_space
        -_horizon
        -_log_dir
        -_force_reset
        +__init__(env_name, record_video, video_schedule, log_dir, record_log, force_reset)
        +observation_space()
        +action_space()
        +horizon()
        +reset()
        +step(action)
        +render()
        +terminate()
    }
    
    Env <|-- GymEnv
    Serializable <|-- GymEnv
```

Sources: [rllab/envs/gym_env.py:58-134]()

### Constructor Parameters

The `GymEnv` constructor accepts several parameters:

- `env_name`: Name of the Gym environment to load
- `record_video`: Whether to record videos of episodes (default: `True`)
- `video_schedule`: Schedule for when to record videos (default: `CappedCubicVideoSchedule`)
- `log_dir`: Directory to save logs and videos (default: uses rllab's snapshot directory)
- `record_log`: Whether to record logs (default: `True`)
- `force_reset`: Whether to force reset of environment between episodes (default: `False`)

Sources: [rllab/envs/gym_env.py:58-92]()

### Video Recording Schedules

The wrapper provides several video recording schedules:

1. `CappedCubicVideoSchedule`: Records videos with increasing frequency based on episode count
2. `FixedIntervalVideoSchedule`: Records videos at fixed intervals
3. `NoVideoSchedule`: Disables video recording

Sources: [rllab/envs/gym_env.py:36-56]()

### Space Conversion

A key aspect of the integration is the conversion between Gym spaces and rllab spaces. This is handled by the `convert_gym_space` function:

- `gym.spaces.Box` → `rllab.spaces.box.Box`
- `gym.spaces.Discrete` → `rllab.spaces.discrete.Discrete`
- `gym.spaces.Tuple` → `rllab.spaces.product.Product`

Sources: [rllab/envs/gym_env.py:25-33]()

## Using Gym Environments with rllab

### Basic Example

Here's how to use a Gym environment with rllab algorithms:

```python
from rllab.envs.gym_env import GymEnv
from rllab.envs.normalized_env import normalize

# Create a wrapped Gym environment
env = normalize(GymEnv("Pendulum-v0"))

# Use with any rllab algorithm
algo = TRPO(
    env=env,
    policy=policy,
    baseline=baseline,
    # other algorithm parameters
)
algo.train()
```

The `GymEnv` wrapper makes the Gym environment behave like a native rllab environment, allowing it to be used with any algorithm in rllab.

Sources: [docs/user/gym_integration.rst:12-61]()

### Workflow

**Gym Integration Workflow**

```mermaid
sequenceDiagram
    participant User
    participant GymEnv
    participant gym as OpenAI Gym
    participant algo as rllab Algorithm
    participant Monitor as gym.wrappers.Monitor
    
    User->>GymEnv: create(env_name)
    GymEnv->>gym: make(env_name)
    gym-->>GymEnv: env instance
    
    alt record_video or record_log
        GymEnv->>Monitor: wrap env with Monitor
        Monitor-->>GymEnv: monitored env
    end
    
    GymEnv->>GymEnv: convert spaces
    
    User->>algo: create(env=GymEnv, ...)
    User->>algo: train()
    
    loop for each iteration
        algo->>GymEnv: reset()
        GymEnv->>gym: reset()
        gym-->>GymEnv: initial observation
        GymEnv-->>algo: initial observation
        
        loop until episode end
            algo->>GymEnv: step(action)
            GymEnv->>gym: step(action)
            gym-->>GymEnv: next_obs, reward, done, info
            GymEnv-->>algo: Step(next_obs, reward, done, **info)
        end
    end
    
    User->>GymEnv: terminate()
    
    alt if monitoring enabled
        GymEnv->>Monitor: _close()
        GymEnv->>User: display submission instructions
    end
```

Sources: [rllab/envs/gym_env.py:94-134](), [docs/user/gym_integration.rst:62-79]()

## Submitting Results to OpenAI Gym

After running an experiment, you can submit the results to the OpenAI Gym scoreboard:

1. Register for an account on https://gym.openai.com
2. Set the environment variable `OPENAI_GYM_API_KEY` to your API key
3. Run the submission script: `python scripts/submit_gym.py <log_dir>`

The path to the log directory will be shown at the end of the experiment if recording was enabled.

Sources: [scripts/submit_gym.py:1-23](), [rllab/envs/gym_env.py:122-133]()

## Comparison with Native OpenAI Gym

| Feature | rllab | OpenAI Gym |
|---------|-------|------------|
| Environment Range | Limited built-in environments | Wide range of environments |
| Algorithm Implementations | Provides algorithm implementations | No algorithm implementations |
| Policy Implementations | Various policy types included | No policy implementations |
| Interface | Structured object-oriented framework | Simple functional interface |
| Online Scoreboard | Can submit via integration | Native support |
| Experiment Management | Full experiment infrastructure | Basic logging only |

The `GymEnv` wrapper gives you the best of both worlds: access to OpenAI Gym's diverse environments while leveraging rllab's algorithm implementations and experiment management tools.

Sources: [docs/user/gym_integration.rst:82-93]()

## Installation Requirements

OpenAI Gym is installed as a dependency of rllab. The specific version used is:

```
git+https://github.com/openai/gym.git@v0.7.4#egg=gym
```

Sources: [environment.yml:30-52]()

---

# Page: MuJoCo Environments

# MuJoCo Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllab/envs/base.py](rllab/envs/base.py)
- [rllab/envs/mujoco/mujoco_env.py](rllab/envs/mujoco/mujoco_env.py)
- [sandbox/rocky/tf/samplers/batch_sampler.py](sandbox/rocky/tf/samplers/batch_sampler.py)

</details>



## Purpose and Overview

This page documents the MuJoCo environment system in rllab, which provides physics-based simulation environments using the MuJoCo physics engine. These environments allow for training and testing reinforcement learning agents on a variety of robotic control tasks. For information about Gym integration, see [Gym Integration](#3.1.1).

Sources: [rllab/envs/mujoco/mujoco_env.py:36-245]()

## Architecture

MuJoCo environments in rllab are implemented through the `MujocoEnv` class, which inherits from the base `Env` class. The `MujocoEnv` class serves as a foundation for specific MuJoCo-based environments and handles the core interaction with the MuJoCo physics engine.

### Class Hierarchy

```mermaid
graph TD
    Env["Env (Base Class)"]
    MujocoEnv["MujocoEnv"]
    SpecificEnvs["Specific Environment Implementations<br>(HalfCheetah, Hopper, etc.)"]
    
    Env --> MujocoEnv
    MujocoEnv --> SpecificEnvs
```

Sources: [rllab/envs/base.py:6-101](), [rllab/envs/mujoco/mujoco_env.py:36-245]()

### Core Components

The `MujocoEnv` class consists of several key components that handle different aspects of the environment simulation:

```mermaid
graph TD
    subgraph "MujocoEnv Core Components"
        Model["MjModel<br>(Physics Model)"]
        Data["Model.data<br>(Simulation State)"]
        Viewer["MjViewer<br>(Visualization)"]
        ActionSpace["action_space<br>(Box Space)"]
        ObservationSpace["observation_space<br>(Box Space)"]
    end
    
    MujocoEnv["MujocoEnv"] --- Model
    Model --- Data
    MujocoEnv --- Viewer
    MujocoEnv --- ActionSpace
    MujocoEnv --- ObservationSpace
```

Sources: [rllab/envs/mujoco/mujoco_env.py:36-88](), [rllab/envs/mujoco/mujoco_env.py:90-103]()

## Environment Setup and Initialization

### Model Loading

The `MujocoEnv` class loads MuJoCo models from XML files. It supports two methods of model specification:

1. **Direct loading**: Load a model directly from an XML file
2. **Template-based generation**: Generate a model from a Mako template with customizable parameters

```mermaid
graph LR
    subgraph "Model Loading Process"
        Start["Initialization"]
        CheckPath["Check file_path"]
        LoadDirect["Load model directly<br>MjModel(file_path)"]
        Template["Template file<br>(.mako extension)"]
        Render["Render template<br>with custom args"]
        TempFile["Write to<br>temporary file"]
        LoadTemplate["Load model from<br>temporary file"]
        InitState["Initialize state<br>variables"]
    end
    
    Start --> CheckPath
    CheckPath -->|"file_path provided"| CheckType
    CheckPath -->|"file_path not provided"| DefaultPath
    DefaultPath["Use self.__class__.FILE<br>in MODEL_DIR"] --> CheckType
    
    CheckType{"Is template?<br>(.mako)"}
    CheckType -->|"Yes"| Template
    CheckType -->|"No"| LoadDirect
    
    Template --> Render
    Render --> TempFile
    TempFile --> LoadTemplate
    
    LoadDirect --> InitState
    LoadTemplate --> InitState
```

Sources: [rllab/envs/mujoco/mujoco_env.py:42-88]()

### Initialization Parameters

The `MujocoEnv` initialization accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `action_noise` | float | Noise added to controls, proportional to action bounds |
| `file_path` | string | Path to the MuJoCo XML model file (optional) |
| `template_args` | dict | Arguments for template rendering (if using a template) |

Sources: [rllab/envs/mujoco/mujoco_env.py:39-42]()

## Environment Interface

### Action and Observation Spaces

MuJoCo environments define the action and observation spaces as follows:

- **Action Space**: A Box space with bounds determined by the model's actuator control ranges
- **Observation Space**: A Box space with large bounds containing all possible observations

```python
@cached_property
@overrides
def action_space(self):
    bounds = self.model.actuator_ctrlrange
    lb = bounds[:, 0]
    ub = bounds[:, 1]
    return spaces.Box(lb, ub)

@cached_property
@overrides
def observation_space(self):
    shp = self.get_current_obs().shape
    ub = BIG * np.ones(shp)
    return spaces.Box(ub * -1, ub)
```

Sources: [rllab/envs/mujoco/mujoco_env.py:90-103]()

### Observation Composition

The default observation in MuJoCo environments is a comprehensive state vector that includes:

- Joint positions (`qpos`)
- Joint velocities (`qvel`)
- Inertia data (`cinert`)
- Velocity data (`cvel`)
- Actuator forces (`qfrc_actuator`)
- External forces (`cfrc_ext`)
- Constraint forces (`qfrc_constraint`)
- Contact distances (`cdists`)
- Center of mass velocity (`dcom`)

Sources: [rllab/envs/mujoco/mujoco_env.py:134-157]()

### Core Methods

The `MujocoEnv` class implements several core methods that define the environment's behavior:

```mermaid
graph TD
    subgraph "MujocoEnv Core Methods"
        Reset["reset()"]
        ResetMujoco["reset_mujoco()"]
        GetCurrentObs["get_current_obs()"]
        ForwardDynamics["forward_dynamics(action)"]
        Step["step(action)<br>(implemented by subclasses)"]
        Render["render()"]
    end
    
    Reset --> ResetMujoco
    Reset --> GetCurrentObs
    Step -->|"usually calls"| ForwardDynamics
    Step -->|"returns"| GetCurrentObs
    ForwardDynamics -->|"updates"| ModelData["model.data"]
```

Sources: [rllab/envs/mujoco/mujoco_env.py:126-191](), [rllab/envs/base.py:7-31]()

#### Reset Method

The `reset` method reinitializes the environment to a starting state:

1. Calls `reset_mujoco` to reset the MuJoCo simulation state
2. Updates the center of mass and its derivative
3. Returns the current observation

Sources: [rllab/envs/mujoco/mujoco_env.py:126-132]()

#### Forward Dynamics

The `forward_dynamics` method applies an action and advances the simulation:

1. Sets the control inputs with optional noise
2. Steps the simulation forward by `frame_skip` steps
3. Updates the center of mass velocity

Sources: [rllab/envs/mujoco/mujoco_env.py:184-191]()

## Rendering and Visualization

The `MujocoEnv` class provides methods for rendering the environment state:

### Rendering Methods

```mermaid
graph TD
    subgraph "Rendering System"
        GetViewer["get_viewer()"]
        Render["render(mode='human'|'rgb_array')"]
        StartViewer["start_viewer()"]
        StopViewer["stop_viewer()"]
    end
    
    Render -->|"mode='human'"| GetViewer
    Render -->|"mode='rgb_array'"| GetViewer
    StartViewer --> GetViewer
    StopViewer -->|"if viewer exists"| Viewer["viewer.finish()"]
    GetViewer -->|"if viewer is None"| CreateViewer["Create MjViewer"]
```

Sources: [rllab/envs/mujoco/mujoco_env.py:193-220]()

### Rendering Modes

The `render` method supports two modes:

1. **'human'**: Renders to a window for human viewing
2. **'rgb_array'**: Returns an RGB array of the rendered scene

Sources: [rllab/envs/mujoco/mujoco_env.py:200-211]()

## Advanced Features

### Action Noise Injection

The `inject_action_noise` method adds Gaussian noise to actions:

```python
def inject_action_noise(self, action):
    # generate action noise
    noise = self.action_noise * \
            np.random.normal(size=action.shape)
    # rescale the noise to make it proportional to the action bounds
    lb, ub = self.action_bounds
    noise = 0.5 * (ub - lb) * noise
    return action + noise
```

Sources: [rllab/envs/mujoco/mujoco_env.py:175-182]()

### Helper Methods for Model Interaction

The `MujocoEnv` class provides several helper methods for accessing model data:

| Method | Description |
|--------|-------------|
| `get_body_xmat(body_name)` | Get the rotation matrix of a body |
| `get_body_com(body_name)` | Get the center of mass of a body |
| `get_body_comvel(body_name)` | Get the center of mass velocity of a body |

Sources: [rllab/envs/mujoco/mujoco_env.py:228-238]()

## Integration with rllab

MuJoCo environments are designed to work with the broader rllab framework, particularly with the sampling and algorithm systems:

```mermaid
graph TD
    subgraph "Integration with rllab"
        MujocoEnv["MujocoEnv"]
        Policy["rllab Policy"]
        Algorithm["RL Algorithm"]
        BatchSampler["BatchSampler"]
        
        EnvParams["env.get_param_values()"]
        PolicyParams["policy.get_param_values()"]
    end
    
    BatchSampler -->|"obtain_samples()"| SamplePaths["sample_paths()"]
    SamplePaths --> PolicyParams
    SamplePaths --> EnvParams
    
    MujocoEnv -->|"provides"| EnvParams
    Policy -->|"provides"| PolicyParams
    
    Algorithm -->|"uses"| MujocoEnv
    Algorithm -->|"uses"| Policy
    Algorithm -->|"uses"| BatchSampler
```

Sources: [rllab/envs/mujoco/mujoco_env.py:84-245](), [sandbox/rocky/tf/samplers/batch_sampler.py:16-41]()

## Resource Management

The `MujocoEnv` class includes methods for proper resource management:

- `release()`: Releases MuJoCo resources to prevent memory leaks
- `stop_viewer()`: Properly terminates the viewer

Sources: [rllab/envs/mujoco/mujoco_env.py:213-226]()

## Summary

The MuJoCo environment system in rllab provides a flexible foundation for creating physics-based reinforcement learning environments. By leveraging the MuJoCo physics engine, these environments enable realistic simulation of robot dynamics, making them valuable for developing and testing control policies. Specific environment implementations (like HalfCheetah, Hopper, etc.) inherit from the `MujocoEnv` class and define task-specific dynamics and reward functions.

Sources: [rllab/envs/mujoco/mujoco_env.py:36-245]()

---

# Page: Policy System

# Policy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllab/core/parameterized.py](rllab/core/parameterized.py)
- [rllab/policies/categorical_conv_policy.py](rllab/policies/categorical_conv_policy.py)
- [rllab/policies/deterministic_mlp_policy.py](rllab/policies/deterministic_mlp_policy.py)
- [rllab/policies/gaussian_gru_policy.py](rllab/policies/gaussian_gru_policy.py)
- [rllab/policies/gaussian_mlp_policy.py](rllab/policies/gaussian_mlp_policy.py)
- [rllab/policies/uniform_control_policy.py](rllab/policies/uniform_control_policy.py)
- [rllab/regressors/categorical_mlp_regressor.py](rllab/regressors/categorical_mlp_regressor.py)
- [rllab/regressors/gaussian_mlp_regressor.py](rllab/regressors/gaussian_mlp_regressor.py)

</details>



The Policy System in rllab provides a framework for implementing agent behavior in reinforcement learning tasks. It defines how agents map observations to actions, serving as the core decision-making component in the RL loop. This document covers the policy architecture, available policy types, and their implementations in rllab. For information about using policies with specific algorithms, see [Algorithm System](#3.3).

## Policy Architecture Overview

The Policy System is structured as a hierarchy of policy classes, with base classes providing common functionality and specific implementations catering to different use cases.

```mermaid
graph TD
    subgraph "Policy Base Classes"
        A["Parameterized"] --> B["Policy"]
        B --> C["StochasticPolicy"]
        B --> D["DeterministicPolicy"]
    end

    subgraph "Stochastic Policies"
        C --> E["GaussianMLPPolicy"]
        C --> F["CategoricalConvPolicy"]
        C --> G["GaussianGRUPolicy"]
    end

    subgraph "Deterministic Policies"
        D --> H["DeterministicMLPPolicy"]
    end

    subgraph "Special Policies"
        B --> I["UniformControlPolicy"]
    end
```

Sources: [rllab/policies/gaussian_mlp_policy.py](), [rllab/policies/deterministic_mlp_policy.py](), [rllab/policies/uniform_control_policy.py](), [rllab/policies/gaussian_gru_policy.py](), [rllab/policies/categorical_conv_policy.py](), [rllab/core/parameterized.py]()

## Base Classes

The Policy System is built on a set of base classes that define the common interface and functionality for all policies.

### Parameterized

The `Parameterized` class serves as the foundation for all parameterized components in rllab, including policies. It provides mechanisms for:

- Parameter management (get/set parameter values)
- Serialization and deserialization
- Parameter caching for efficiency

Key methods include:
- `get_params(**tags)`: Retrieve parameters, filtered by tags
- `get_param_values(**tags)`: Get flattened parameter values
- `set_param_values(flattened_params, **tags)`: Set parameter values

Sources: [rllab/core/parameterized.py:15-85]()

### Policy

The `Policy` abstract base class defines the core interface that all policies must implement. It requires:

- `get_action(observation)`: Returns an action and agent info given an observation
- `get_actions(observations)`: Vectorized version for batch processing
- `distribution`: Returns the policy's action distribution

Sources: [rllab/policies/uniform_control_policy.py:8-36](), [rllab/policies/deterministic_mlp_policy.py:12-74]()

### StochasticPolicy

`StochasticPolicy` extends the base `Policy` class for policies that output probability distributions over actions. This is the base class for policies like Gaussian and Categorical policies.

Key additional methods:
- `dist_info_sym(obs_var, state_info_vars)`: Symbolic distribution information
- `dist_info(obs, state_infos)`: Non-symbolic distribution information
- `log_likelihood(actions, dist_info)`: Compute log likelihood of actions

Sources: [rllab/policies/gaussian_mlp_policy.py:20-161](), [rllab/policies/gaussian_gru_policy.py:17-159]()

## Policy Implementations

rllab provides several concrete policy implementations for different types of problems.

### Continuous Action Policies

```mermaid
graph TD
    subgraph "Continuous Action Policies"
        A["StochasticPolicy"] --> B["GaussianMLPPolicy"]
        A --> C["GaussianGRUPolicy"]
        D["DeterministicPolicy"] --> E["DeterministicMLPPolicy"]
    end

    subgraph "Distribution"
        F["DiagonalGaussian"]
        G["RecurrentDiagonalGaussian"]
    end

    B -.-> F
    C -.-> G
```

Sources: [rllab/policies/gaussian_mlp_policy.py](), [rllab/policies/deterministic_mlp_policy.py](), [rllab/policies/gaussian_gru_policy.py]()

#### GaussianMLPPolicy

The `GaussianMLPPolicy` implements a stochastic policy for continuous action spaces using a Multi-Layer Perceptron (MLP) to output Gaussian distribution parameters (mean and log standard deviation).

Key features:
- Outputs mean and standard deviation for a diagonal Gaussian distribution
- Configurable hidden layers and nonlinearities
- Options for adaptive standard deviation or fixed initial standard deviation
- Minimum standard deviation threshold to avoid numerical issues

Example initialization:
```python
policy = GaussianMLPPolicy(
    env_spec=env.spec,
    hidden_sizes=(32, 32),
    hidden_nonlinearity=NL.tanh,
    learn_std=True,
    init_std=1.0
)
```

The policy maps observations to actions by:
1. Computing mean and log standard deviation through the MLP
2. Sampling from the resulting Gaussian distribution
3. Returning the sampled action and distribution info

Sources: [rllab/policies/gaussian_mlp_policy.py:20-161]()

#### DeterministicMLPPolicy

The `DeterministicMLPPolicy` implements a deterministic policy for continuous action spaces using an MLP to directly output actions.

Key features:
- Directly outputs action values (no probability distribution)
- Configurable hidden layers, nonlinearities, and initializations
- Optional batch normalization

Sources: [rllab/policies/deterministic_mlp_policy.py:12-74]()

#### GaussianGRUPolicy

The `GaussianGRUPolicy` implements a recurrent policy for continuous action spaces using a Gated Recurrent Unit (GRU) network to maintain a state representation.

Key features:
- Maintains an internal hidden state that provides memory across timesteps
- Option to include previous action in state
- Uses a recurrent diagonal Gaussian distribution

Sources: [rllab/policies/gaussian_gru_policy.py:17-159]()

### Discrete Action Policies

```mermaid
graph TD
    subgraph "Discrete Action Policies"
        A["StochasticPolicy"] --> B["CategoricalConvPolicy"]
    end

    subgraph "Distribution"
        C["Categorical"]
    end

    B -.-> C
```

Sources: [rllab/policies/categorical_conv_policy.py]()

#### CategoricalConvPolicy

The `CategoricalConvPolicy` implements a stochastic policy for discrete action spaces using a convolutional neural network.

Key features:
- Designed for environments with image observations
- Outputs a categorical distribution over discrete actions
- Configurable convolutional layers and fully connected hidden layers

Sources: [rllab/policies/categorical_conv_policy.py:17-104]()

### Special Policies

#### UniformControlPolicy

The `UniformControlPolicy` implements a simple policy that randomly samples actions from the action space. It's useful for:

- Random exploration
- Baseline comparison
- Testing environment dynamics

Sources: [rllab/policies/uniform_control_policy.py:8-36]()

## Policy Interface and Usage

All policies in rllab follow a common interface that makes them interchangeable in the framework. The key methods for using policies are:

### Core Interface Methods

| Method | Purpose |
|--------|---------|
| `get_action(observation)` | Returns an action and agent info for a single observation |
| `get_actions(observations)` | Returns actions and agent info for a batch of observations |
| `get_param_values()` | Gets policy parameters (for saving/loading) |
| `set_param_values(params)` | Sets policy parameters (for loading saved policies) |

### Additional Methods for Stochastic Policies

| Method | Purpose |
|--------|---------|
| `dist_info(obs)` | Returns distribution parameters for given observations |
| `log_likelihood(actions, dist_info)` | Computes log likelihood of actions under the policy |
| `distribution` | Returns the probability distribution used by the policy |

### Example Policy Usage

```python
# Initialize policy
policy = GaussianMLPPolicy(env_spec=env.spec, hidden_sizes=(32, 32))

# Get single action
observation = env.reset()
action, agent_info = policy.get_action(observation)

# Apply action
next_observation, reward, done, env_info = env.step(action)

# Get batch of actions
observations = [env.reset() for _ in range(10)]
actions, agent_infos = policy.get_actions(observations)
```

Sources: [rllab/policies/gaussian_mlp_policy.py:124-137](), [rllab/policies/deterministic_mlp_policy.py:65-73]()

## Relationship with Other Components

```mermaid
graph TD
    subgraph "Policy System"
        A["Policy"]
        B["StochasticPolicy"]
        C["DeterministicPolicy"]
        D["Concrete Policy Implementations"]
    end

    subgraph "Environment System"
        E["Environment Space"]
        F["Observation Space"]
        G["Action Space"]
    end

    subgraph "Algorithm System"
        H["RL Algorithms"]
        I["Policy Optimization"]
    end

    subgraph "Sampling System"
        J["Samplers"]
    end

    E --> F
    E --> G
    F --> A
    G --> A
    A --> J
    H --> A
    I --> B
    I --> C
    A --> D
    B --> D
    C --> D
```

Sources: [rllab/policies/gaussian_mlp_policy.py](), [rllab/policies/deterministic_mlp_policy.py](), [rllab/policies/uniform_control_policy.py]()

The Policy System interacts closely with:

1. **Environment System**: Policies take observations from the environment and output actions that conform to the environment's action space.

2. **Algorithm System**: RL algorithms use policies to generate actions and update the policy parameters based on collected experience.

3. **Sampling System**: Samplers use policies to collect trajectories from the environment.

## Implementation Details

### Gaussian MLP Policy Implementation

The `GaussianMLPPolicy` is implemented using Lasagne neural networks and provides a flexible architecture:

```mermaid
graph TD
    subgraph "GaussianMLPPolicy Structure"
        A["Input Layer (Observations)"] --> B["Mean Network (MLP)"]
        A --> C["Log Std Network/Param"]
        B --> D["Mean Output"]
        C --> E["Log Std Output"]
        D --> F["Action Sampling"]
        E --> F
        F --> G["Actions"]
    end
```

Sources: [rllab/policies/gaussian_mlp_policy.py:60-116]()

Key implementation details:
- Mean is computed using an MLP network
- Standard deviation is either:
  - A learnable parameter vector (`learn_std=True`, `adaptive_std=False`)
  - Output from a separate MLP network (`adaptive_std=True`)
  - Fixed value (`learn_std=False`)
- Action sampling uses the reparameterization trick for efficient computation

Sources: [rllab/policies/gaussian_mlp_policy.py:126-137]()

### GRU Policy Implementation

The recurrent policy implementation uses the GRU architecture to maintain state information across time steps:

```mermaid
graph TD
    subgraph "GaussianGRUPolicy Structure"
        A["Observation"] --> B["Combine with Prev Action (Optional)"]
        B --> C["GRU Network"]
        D["Previous Hidden State"] --> C
        C --> E["Mean Output"]
        C --> F["New Hidden State"]
        A --> G["Log Std Param"]
        E --> H["Action Sampling"]
        G --> H
        H --> I["Action"]
        F --> J["Update Hidden State"]
    end
```

Sources: [rllab/policies/gaussian_gru_policy.py:45-96]()

The GRU policy maintains an internal state that allows it to make decisions based on historical information, not just the current observation.

---

# Page: MLP Policies

# MLP Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllab/policies/gaussian_gru_policy.py](rllab/policies/gaussian_gru_policy.py)
- [rllab/policies/gaussian_mlp_policy.py](rllab/policies/gaussian_mlp_policy.py)
- [rllab/regressors/categorical_mlp_regressor.py](rllab/regressors/categorical_mlp_regressor.py)
- [rllab/regressors/gaussian_mlp_regressor.py](rllab/regressors/gaussian_mlp_regressor.py)
- [sandbox/rocky/tf/policies/deterministic_mlp_policy.py](sandbox/rocky/tf/policies/deterministic_mlp_policy.py)
- [sandbox/rocky/tf/q_functions/__init__.py](sandbox/rocky/tf/q_functions/__init__.py)
- [sandbox/rocky/tf/q_functions/base.py](sandbox/rocky/tf/q_functions/base.py)
- [sandbox/rocky/tf/q_functions/continuous_mlp_q_function.py](sandbox/rocky/tf/q_functions/continuous_mlp_q_function.py)

</details>



## Purpose and Scope

This document describes Multilayer Perceptron (MLP) policies in rllab, which are neural network-based policies that map observations to actions using feedforward architectures. For information about recurrent neural network policies (LSTM/GRU), see [Recurrent Policies](#3.2.2).

MLP policies in rllab come in two main variants:
1. Stochastic policies (primarily Gaussian)
2. Deterministic policies

These policies form a core part of the rllab Policy System, providing the backbone for many reinforcement learning algorithms.

## MLP Policy Architecture

MLP policies implement a basic feedforward neural network architecture that transforms observations into actions. The implementation supports various configurations including different hidden layer sizes, activation functions, and output distributions.

### General Architecture

```mermaid
graph TD
    subgraph "MLP Policy Architecture"
        IN["Input Layer<br>(Observation Space)"] --> H1["Hidden Layer 1"]
        H1 --> H2["Hidden Layer 2"]
        H2 --> H3["..."]
        H3 --> OUT["Output Layer<br>(Action Space)"]
        
        subgraph "Stochastic Policy"
            OUT --> MEAN["Mean"]
            OUT --> STD["Log Standard Deviation"]
            MEAN --> DIST["Distribution"]
            STD --> DIST
            DIST --> SAMP["Sample Action"]
        end
        
        subgraph "Deterministic Policy"
            OUT --> ACTION["Action"]
        end
    end
```

Sources: [rllab/policies/gaussian_mlp_policy.py:20-112](), [sandbox/rocky/tf/policies/deterministic_mlp_policy.py:17-55]()

## Gaussian MLP Policy

The `GaussianMLPPolicy` is a stochastic policy that outputs a Gaussian distribution over actions. It inherits from `StochasticPolicy` and is implemented using Lasagne (Theano-based).

### Class Structure

```mermaid
classDiagram
    class StochasticPolicy {
        +get_action()
        +get_actions()
    }
    class LasagnePowered {
        +get_param_values()
        +set_param_values()
    }
    class GaussianMLPPolicy {
        -_mean_network
        -_l_log_std
        -_dist
        +get_action()
        +get_actions()
        +dist_info_sym()
        +log_diagnostics()
    }
    StochasticPolicy <|-- GaussianMLPPolicy
    LasagnePowered <|-- GaussianMLPPolicy
```

Sources: [rllab/policies/gaussian_mlp_policy.py:20-112]()

### Key Parameters

The `GaussianMLPPolicy` accepts various parameters to configure its behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `env_spec` | `EnvSpec` | required | Specification of the environment |
| `hidden_sizes` | tuple | `(32, 32)` | Sizes of hidden layers |
| `learn_std` | bool | `True` | Whether standard deviation is trainable |
| `init_std` | float | `1.0` | Initial standard deviation |
| `adaptive_std` | bool | `False` | Whether std is state-dependent |
| `std_share_network` | bool | `False` | Whether mean and std share network |
| `std_hidden_sizes` | tuple | `(32, 32)` | Sizes of std hidden layers |
| `min_std` | float | `1e-6` | Minimum standard deviation |
| `hidden_nonlinearity` | function | `tanh` | Activation for hidden layers |
| `output_nonlinearity` | function | `None` | Activation for output layer |

Sources: [rllab/policies/gaussian_mlp_policy.py:21-53]()

### Implementation Details

The policy uses a `MLP` (Multi-Layer Perceptron) network from the `rllab.core.network` module to map observations to action distribution parameters. For Gaussian policies, the network outputs:

1. **Mean vector**: The expected action values
2. **Log standard deviation vector**: Determines action variability

These outputs parameterize a `DiagonalGaussian` distribution, which is used to sample actions.

```mermaid
graph TD
    subgraph "GaussianMLPPolicy Internal Architecture"
        OBS["Observation"] --> FLAT["Flattened Observation"]
        FLAT --> MLP["Mean Network (MLP)"]
        
        subgraph "Standard Deviation Calculation"
            direction LR
            ADAPT{{"adaptive_std?"}}
            ADAPT -->|"Yes"| STD_NET["Std Network (MLP)"]
            ADAPT -->|"No"| PARAM["Parameter Layer<br>(Fixed or Trainable)"]
        end
        
        MLP --> MEAN["Mean Vector"]
        STD_NET --> LOG_STD["Log Std Vector"]
        PARAM --> LOG_STD
        
        MEAN --> SAMPLE["Sample Action"]
        LOG_STD --> SAMPLE
        
        RND["Random Normal"] --> SAMPLE
    end
```

Sources: [rllab/policies/gaussian_mlp_policy.py:60-102](), [rllab/policies/gaussian_mlp_policy.py:118-137]()

### Action Generation

The policy generates actions by:
1. Flattening the observation
2. Passing it through the neural network to get mean and log std
3. Sampling from the resulting Gaussian distribution:
   ```
   action = random_normal * exp(log_std) + mean
   ```

Sources: [rllab/policies/gaussian_mlp_policy.py:124-130]()

## Deterministic MLP Policy

The `DeterministicMLPPolicy` is implemented in TensorFlow and provides a deterministic mapping from observations to actions. It inherits from `Policy` and `LayersPowered`.

### Class Structure

```mermaid
classDiagram
    class Policy {
        +get_action()
        +get_actions()
    }
    class LayersPowered {
        +get_param_values()
        +set_param_values()
    }
    class Serializable {
        +quick_init()
    }
    class DeterministicMLPPolicy {
        -prob_network
        -_l_prob
        -_l_obs
        -_f_prob
        +get_action()
        +get_actions()
        +get_action_sym()
    }
    Policy <|-- DeterministicMLPPolicy
    LayersPowered <|-- DeterministicMLPPolicy
    Serializable <|-- DeterministicMLPPolicy
```

Sources: [sandbox/rocky/tf/policies/deterministic_mlp_policy.py:17-74]()

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | string | required | Name of the policy |
| `env_spec` | `EnvSpec` | required | Specification of the environment |
| `hidden_sizes` | tuple | `(32, 32)` | Sizes of hidden layers |
| `hidden_nonlinearity` | function | `tf.nn.relu` | Activation for hidden layers |
| `output_nonlinearity` | function | `tf.nn.tanh` | Activation for output layer |
| `prob_network` | `MLP` | `None` | Custom network (if provided) |
| `bn` | bool | `False` | Whether to use batch normalization |

Sources: [sandbox/rocky/tf/policies/deterministic_mlp_policy.py:18-26]()

### Implementation Details

The `DeterministicMLPPolicy` uses a TensorFlow implementation of `MLP` that directly outputs action values without a distribution layer. Key components include:

1. A probability network (`prob_network`) that maps observations to actions
2. Compiled TensorFlow functions for efficient action prediction

Actions are generated deterministically without sampling, making this policy suitable for algorithms like DDPG that require deterministic policies.

Sources: [sandbox/rocky/tf/policies/deterministic_mlp_policy.py:29-46](), [sandbox/rocky/tf/policies/deterministic_mlp_policy.py:61-71]()

## Usage Examples

### Creating a Gaussian MLP Policy

To create a Gaussian MLP policy for a continuous action space:

```python
from rllab.policies.gaussian_mlp_policy import GaussianMLPPolicy

policy = GaussianMLPPolicy(
    env_spec=env.spec,
    hidden_sizes=(64, 32),
    hidden_nonlinearity=tf.nn.relu,
    learn_std=True
)
```

### Creating a Deterministic MLP Policy (TensorFlow)

For algorithms requiring deterministic policies:

```python
from sandbox.rocky.tf.policies.deterministic_mlp_policy import DeterministicMLPPolicy

policy = DeterministicMLPPolicy(
    name="deterministic_policy",
    env_spec=env.spec,
    hidden_sizes=(64, 32),
    hidden_nonlinearity=tf.nn.relu,
    output_nonlinearity=tf.nn.tanh
)
```

## Integration with Q-Functions

MLP policies can be used alongside MLP Q-functions in algorithms like DDPG:

```mermaid
graph TD
    subgraph "Actor-Critic Architecture with MLPs"
        OBS["Observation"] --> POLICY["DeterministicMLPPolicy"]
        OBS --> QFUNC["ContinuousMLPQFunction"]
        ACTION["Action"] --> QFUNC
        POLICY --> ACTION
        QFUNC --> QVAL["Q-Value"]
    end
```

Sources: [sandbox/rocky/tf/q_functions/continuous_mlp_q_function.py:16-83]()

## Advanced Features

### Adaptive Standard Deviation

Gaussian MLP policies support adaptive standard deviation, where the standard deviation depends on the state rather than being a global parameter:

```mermaid
graph TD
    subgraph "Adaptive vs Fixed Standard Deviation"
        OBS["Observation"] --> MEAN_NET["Mean Network"]
        
        OBS -->|"adaptive_std=True"| STD_NET["Std Network"]
        MEAN_NET --> MEAN["Action Mean"]
        STD_NET --> LOG_STD["Log Std"]
        
        subgraph "Fixed Std (adaptive_std=False)"
            PARAM["Global Parameters<br>(learn_std=True/False)"] --> FIXED_STD["Fixed Log Std"]
        end
    end
```

Sources: [rllab/policies/gaussian_mlp_policy.py:77-94]()

### Customizing Output Distributions

While the default implementation uses `DiagonalGaussian`, the architecture supports alternative distributions through the `dist_cls` parameter:

```python
from rllab.distributions.categorical import Categorical

# For discrete action spaces
categorical_policy = GaussianMLPPolicy(
    env_spec=env.spec,
    hidden_sizes=(64, 32),
    dist_cls=Categorical
)
```

### Shared Parameter Networks

For more complex policy architectures, the `std_share_network` parameter allows the mean and standard deviation networks to share parameters, which can be useful for smaller models or when the policy needs to capture complex state-dependent variance.

Sources: [rllab/policies/gaussian_mlp_policy.py:28-36]()

---

# Page: Recurrent Policies

# Recurrent Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sandbox/rocky/tf/core/layers.py](sandbox/rocky/tf/core/layers.py)
- [sandbox/rocky/tf/policies/gaussian_gru_policy.py](sandbox/rocky/tf/policies/gaussian_gru_policy.py)
- [sandbox/rocky/tf/policies/gaussian_lstm_policy.py](sandbox/rocky/tf/policies/gaussian_lstm_policy.py)

</details>



This document explains recurrent policies in rllab, which are policy networks that maintain internal state across timesteps. Unlike feedforward policies (see [MLP Policies](#3.2.1)), recurrent policies can handle partially observable environments and tasks requiring memory by capturing temporal dependencies in observation sequences.

## Overview

Recurrent policies in rllab maintain hidden state information between timesteps, enabling them to effectively "remember" past observations and actions. This is implemented using recurrent neural networks (RNNs), specifically LSTM (Long Short-Term Memory) and GRU (Gated Recurrent Unit) architectures.

```mermaid
graph TD
    subgraph "Policy System Architecture"
        BasePolicy["StochasticPolicy"]
        RecurrentPolicies["Recurrent Policies"]
        LSTM["GaussianLSTMPolicy"]
        GRU["GaussianGRUPolicy"]
        
        BasePolicy --> RecurrentPolicies
        RecurrentPolicies --> LSTM
        RecurrentPolicies --> GRU
    end
```

Sources: `sandbox/rocky/tf/policies/gaussian_lstm_policy.py`, `sandbox/rocky/tf/policies/gaussian_gru_policy.py`

## Common Structure

All recurrent policies in rllab share these characteristics:

1. They inherit from `StochasticPolicy`
2. They maintain internal state across timesteps
3. They implement the `recurrent=True` property
4. They provide methods for resetting state
5. They use the `RecurrentDiagonalGaussian` distribution for action sampling

The following diagram illustrates the common architecture:

```mermaid
graph TD
    subgraph "Recurrent Policy Structure"
        Input["Input Layer<br>(Obs + Prev Action)"]
        Feature["Optional Feature Network"]
        RNN["RNN Network<br>(LSTM/GRU)"]
        Mean["Mean Network"]
        LogStd["Log Std Parameter"]
        Action["Action Sampling"]
        
        Input --> Feature
        Feature --> RNN
        RNN --> Mean
        Mean --> Action
        LogStd --> Action
    end
    
    Obs["Observation"] --> Input
    PrevA["Previous Action"] --> Input
    PrevState["Previous Hidden State"] --> RNN
    
    RNN --> NewState["New Hidden State"]
    Action --> OutputAction["Action"]
```

Sources: `sandbox/rocky/tf/policies/gaussian_lstm_policy.py:15-137`, `sandbox/rocky/tf/policies/gaussian_gru_policy.py:15-134`

## LSTM-Based Policies

### GaussianLSTMPolicy

The `GaussianLSTMPolicy` class provides an implementation of a policy that uses an LSTM network to compute action means and maintains both hidden and cell states across timesteps.

```mermaid
graph TD
    subgraph "GaussianLSTMPolicy Components"
        InputLayer["l_input<br>Shape=(None,None,input_dim)"]
        FeatureNetwork["feature_network<br>(Optional)"]
        MeanNetwork["mean_network<br>(LSTMNetwork)"]
        LogStdLayer["l_log_std"]
        RecurrentGaussian["RecurrentDiagonalGaussian"]
        
        InputLayer --> FeatureNetwork
        FeatureNetwork --> MeanNetwork
        MeanNetwork --> Action["Actions"]
        LogStdLayer --> Action
        Action --> RecurrentGaussian
    end
    
    subgraph "Internal State"
        PrevActions["prev_actions"]
        PrevHiddens["prev_hiddens"]
        PrevCells["prev_cells"]
    end
```

Key characteristics:
- Maintains three state components: previous actions, hidden states, and cell states
- Uses an `LSTMNetwork` to compute action means
- Has learnable or fixed standard deviation parameters
- Supports optional feature extraction before the LSTM layer

#### Implementation Details

The core implementation is in `GaussianLSTMPolicy` class with these key components:

1. **Initialization**: Sets up the network architecture, including optional feature extraction
   ```python
   # From constructor
   mean_network = LSTMNetwork(
       input_shape=(feature_dim,),
       input_layer=l_feature,
       output_dim=action_dim,
       hidden_dim=hidden_dim,
       hidden_nonlinearity=hidden_nonlinearity,
       output_nonlinearity=output_nonlinearity,
       lstm_layer_cls=lstm_layer_cls,
       name="mean_network"
   )
   ```

2. **State Management**: Maintains and resets internal state
   ```python
   # State reset method
   def reset(self, dones=None):
       if dones is None:
           dones = [True]
       dones = np.asarray(dones)
       if self.prev_actions is None or len(dones) != len(self.prev_actions):
           self.prev_actions = np.zeros((len(dones), self.action_space.flat_dim))
           self.prev_hiddens = np.zeros((len(dones), self.hidden_dim))
           self.prev_cells = np.zeros((len(dones), self.hidden_dim))
   ```

3. **Action Sampling**: Gets action based on observation and current state
   ```python
   # Action sampling method
   def get_actions(self, observations):
       # Process observations 
       # Update internal state
       # Sample actions
       means, log_stds, hidden_vec, cell_vec = self.f_step_mean_std(
           all_input, np.hstack([self.prev_hiddens, self.prev_cells]))
       rnd = np.random.normal(size=means.shape)
       actions = rnd * np.exp(log_stds) + means
   ```

Sources: `sandbox/rocky/tf/policies/gaussian_lstm_policy.py:14-229`

## GRU-Based Policies

### GaussianGRUPolicy

The `GaussianGRUPolicy` class is similar to `GaussianLSTMPolicy` but uses a GRU network instead of LSTM. GRU has a simpler architecture with only a hidden state (no separate cell state).

```mermaid
graph TD
    subgraph "GaussianGRUPolicy Components"
        InputLayer["l_input<br>Shape=(None,None,input_dim)"]
        FeatureNetwork["feature_network<br>(Optional)"]
        MeanNetwork["mean_network<br>(GRUNetwork)"]
        LogStdLayer["l_log_std"]
        RecurrentGaussian["RecurrentDiagonalGaussian"]
        
        InputLayer --> FeatureNetwork
        FeatureNetwork --> MeanNetwork
        MeanNetwork --> Action["Actions"]
        LogStdLayer --> Action
        Action --> RecurrentGaussian
    end
    
    subgraph "Internal State"
        PrevActions["prev_actions"]
        PrevHiddens["prev_hiddens"]
    end
```

Key characteristics:
- Maintains two state components: previous actions and hidden states
- Uses a `GRUNetwork` to compute action means
- Has learnable or fixed standard deviation parameters
- Generally more computationally efficient than LSTM

#### Implementation Details

The core implementation is in `GaussianGRUPolicy` class with these key components:

1. **Initialization**: Sets up the network architecture
   ```python
   # From constructor
   mean_network = GRUNetwork(
       input_shape=(feature_dim,),
       input_layer=l_feature,
       output_dim=action_dim,
       hidden_dim=hidden_dim,
       hidden_nonlinearity=hidden_nonlinearity,
       output_nonlinearity=output_nonlinearity,
       gru_layer_cls=gru_layer_cls,
       name="mean_network"
   )
   ```

2. **State Management**: Simpler than LSTM as it only maintains hidden state
   ```python
   # State reset method
   def reset(self, dones=None):
       if dones is None:
           dones = [True]
       dones = np.asarray(dones)
       if self.prev_actions is None or len(dones) != len(self.prev_actions):
           self.prev_actions = np.zeros((len(dones), self.action_space.flat_dim))
           self.prev_hiddens = np.zeros((len(dones), self.hidden_dim))
   ```

3. **Action Sampling**: Similar process to LSTM but with simpler state
   ```python
   # Action sampling method
   def get_actions(self, observations):
       # Process observations
       # Update internal state
       # Sample actions
       means, log_stds, hidden_vec = self.f_step_mean_std(
           all_input, self.prev_hiddens)
       rnd = np.random.normal(size=means.shape)
       actions = rnd * np.exp(log_stds) + means
   ```

Sources: `sandbox/rocky/tf/policies/gaussian_gru_policy.py:15-226`

## Underlying RNN Implementations

### LSTM Layer

The LSTM layer in rllab implements the standard LSTM update equations:

```
Incoming gate:     i(t) = σ(W_xi·x(t) + W_hi·h(t-1) + w_ci·c(t-1) + b_i)
Forget gate:       f(t) = σ(W_xf·x(t) + W_hf·h(t-1) + w_cf·c(t-1) + b_f)
Cell gate:         c(t) = f(t)·c(t-1) + i(t)·tanh(W_xc·x(t) + W_hc·h(t-1) + b_c)
Out gate:          o(t) = σ(W_xo·x(t) + W_ho·h(t-1) + w_co·c(t) + b_o)
New hidden state:  h(t) = o(t)·tanh(c(t))
```

The LSTM implementation supports optional peepholes (connections from the cell state to the gates) and layer normalization.

Sources: `sandbox/rocky/tf/core/layers.py:1341-1489`

### GRU Layer

The GRU layer implements these update equations:

```
Reset gate:        r(t) = σ(W_xr·x(t) + W_hr·h(t-1) + b_r)
Update gate:       u(t) = σ(W_xu·x(t) + W_hu·h(t-1) + b_u)
Cell gate:         c(t) = tanh(W_xc·x(t) + r(t)·(W_hc·h(t-1)) + b_c)
New hidden state:  h(t) = (1-u(t))·h(t-1) + u(t)·c(t)
```

GRU also supports layer normalization for improved training stability.

Sources: `sandbox/rocky/tf/core/layers.py:942-1147`

## Configuration and Usage

### Key Parameters

When initializing recurrent policies, these parameters are important:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `hidden_dim` | Dimension of hidden state | 32 |
| `feature_network` | Optional network for feature extraction | None |
| `state_include_action` | Whether to include previous action as input | True |
| `hidden_nonlinearity` | Nonlinearity for hidden layers | tf.tanh |
| `learn_std` | Whether std dev should be learned | True |
| `init_std` | Initial standard deviation | 1.0 |

### Using Recurrent Policies

To use recurrent policies:

1. **Initialization**:
   ```python
   policy = GaussianLSTMPolicy(
       name="policy",
       env_spec=env.spec,
       hidden_dim=32
   )
   ```

2. **State Reset**: Reset at the beginning of episodes
   ```python
   policy.reset()  # For single environment
   # or
   policy.reset(dones)  # For vectorized environments
   ```

3. **Action Sampling**:
   ```python
   action, agent_info = policy.get_action(observation)
   # or for vectorized environments
   actions, agent_info = policy.get_actions(observations)
   ```

## Choosing Between LSTM and GRU

When deciding which recurrent policy to use:

- **GRU** advantages:
  - Computationally more efficient (fewer parameters)
  - Often works well for shorter-term dependencies
  - Faster training and inference

- **LSTM** advantages:
  - Better at capturing long-term dependencies
  - More stable memory with separate cell state
  - Generally more powerful for complex sequential tasks

For most RL tasks, either architecture can work well, and the choice often comes down to empirical performance and computational constraints.

## Vectorized Execution

Both `GaussianLSTMPolicy` and `GaussianGRUPolicy` support vectorized execution for parallel environments:

1. Maintain internal state for each environment instance
2. Process batches of observations simultaneously
3. Track which environments have been reset
4. Return batches of actions

This vectorization enables efficient training with parallel environment instances.

Sources: `sandbox/rocky/tf/policies/gaussian_lstm_policy.py:162-210`, `sandbox/rocky/tf/policies/gaussian_gru_policy.py:159-203`

---

# Page: Algorithm System

# Algorithm System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllab/algos/batch_polopt.py](rllab/algos/batch_polopt.py)
- [rllab/algos/tnpg.py](rllab/algos/tnpg.py)
- [rllab/algos/trpo.py](rllab/algos/trpo.py)
- [rllab/sampler/base.py](rllab/sampler/base.py)
- [scripts/resume_training.py](scripts/resume_training.py)
- [scripts/run_experiment_lite.py](scripts/run_experiment_lite.py)

</details>



The Algorithm System in rllab provides a framework for implementing reinforcement learning algorithms. It serves as the central orchestration component that coordinates the interaction between environments, policies, and samplers to train reinforcement learning agents. This document describes the architecture, components, and workflow of the Algorithm System.

For information about specific algorithms like TRPO, TNPG, and evolutionary methods, see [TRPO and Policy Gradient Methods](#3.3.1), [DDPG](#3.3.2), and [Evolutionary Methods](#3.3.3).

## Algorithm Class Hierarchy

The Algorithm System is built around a hierarchical structure of algorithm classes, with the foundational components organized as follows:

```mermaid
graph TD
    subgraph "Algorithm System"
        RLAlgorithm["RLAlgorithm (Base)"]
        BatchPolopt["BatchPolopt"]
        PolicyOptAlgos["Policy Optimization Algorithms"]
        
        RLAlgorithm --> BatchPolopt
        BatchPolopt --> PolicyOptAlgos
    end
    
    subgraph "External Systems"
        ENV["Environment"]
        POL["Policy"]
        BASE["Baseline"]
        SMP["Sampler"]
        LOG["Logger"]
    end
    
    BatchPolopt --> ENV
    BatchPolopt --> POL
    BatchPolopt --> BASE
    BatchPolopt --> SMP
    BatchPolopt --> LOG
```

Sources: [rllab/algos/batch_polopt.py:1-2](), [rllab/algos/batch_polopt.py:37-42]()

## Core Components

### RLAlgorithm

The `RLAlgorithm` is the base class for all reinforcement learning algorithms in rllab. It defines the fundamental interface that all algorithm implementations must follow.

### BatchPolopt

The `BatchPolopt` class is the foundation for batch sampling-based policy optimization methods. It provides a common structure for algorithms like TRPO, TNPG, and VPG, encapsulating the shared workflow while leaving algorithm-specific optimization steps to be implemented by subclasses.

```mermaid
classDiagram
    class RLAlgorithm {
        <<abstract>>
    }
    class BatchPolopt {
        env
        policy
        baseline
        sampler
        batch_size
        max_path_length
        discount
        gae_lambda
        +train()
        +start_worker()
        +shutdown_worker()
        +init_opt()*
        +optimize_policy()*
        +get_itr_snapshot()*
    }
    RLAlgorithm <|-- BatchPolopt
    
    note for BatchPolopt "* Abstract methods that subclasses must implement"
```

Sources: [rllab/algos/batch_polopt.py:37-42](), [rllab/algos/batch_polopt.py:43-105]()

### BatchSampler

The `BatchSampler` is a specialized sampler for batch policy optimization algorithms. It handles the collection of samples (trajectories) from the environment using the current policy.

```mermaid
classDiagram
    class BaseSampler {
        algo
        +start_worker()
        +shutdown_worker()
        +obtain_samples()
        +process_samples()
    }
    class BatchSampler {
        algo
        +start_worker()
        +shutdown_worker()
        +obtain_samples()
    }
    BaseSampler <|-- BatchSampler
```

Sources: [rllab/algos/batch_polopt.py:9-34](), [rllab/sampler/base.py:10-39](), [rllab/sampler/base.py:41-182]()

## Training Process

The training process in BatchPolopt algorithms follows a consistent workflow:

```mermaid
sequenceDiagram
    participant Algorithm as BatchPolopt
    participant Sampler
    participant Policy
    participant Env as Environment
    participant Baseline
    
    Algorithm->>Algorithm: init_opt()
    Algorithm->>Sampler: start_worker()
    loop For each iteration
        Algorithm->>Sampler: obtain_samples(itr)
        Sampler->>Policy: get_param_values()
        Sampler->>Env: sample_paths()
        Sampler-->>Algorithm: paths
        Algorithm->>Sampler: process_samples(itr, paths)
        Sampler->>Baseline: predict(path)
        Sampler->>Sampler: compute advantages
        Sampler-->>Algorithm: samples_data
        Algorithm->>Algorithm: log_diagnostics(paths)
        Algorithm->>Algorithm: optimize_policy(itr, samples_data)
        Algorithm->>Algorithm: get_itr_snapshot(itr, samples_data)
        Algorithm->>Algorithm: save_itr_params(itr, params)
    end
    Algorithm->>Sampler: shutdown_worker()
```

Sources: [rllab/algos/batch_polopt.py:115-139]()

### Configuration Parameters

BatchPolopt algorithms accept several parameters that control the training process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| env | Environment for the agent to interact with | Required |
| policy | Policy defining the agent's behavior | Required |
| baseline | Baseline for advantage estimation | Required |
| n_itr | Number of iterations to train for | 500 |
| batch_size | Number of samples per iteration | 5000 |
| max_path_length | Maximum length of a single trajectory | 500 |
| discount | Discount factor for future rewards | 0.99 |
| gae_lambda | Lambda parameter for Generalized Advantage Estimation | 1 |
| center_adv | Whether to normalize advantages | True |
| positive_adv | Whether to shift advantages to be positive | False |
| whole_paths | Whether to collect whole trajectories regardless of batch_size | True |

Sources: [rllab/algos/batch_polopt.py:43-105]()

## Implementation Guide

To implement a new algorithm that inherits from `BatchPolopt`, you must implement three abstract methods:

1. `init_opt()`: Initialize the optimization procedure (e.g., declare variables, compile functions)
2. `optimize_policy(itr, samples_data)`: Optimize the policy based on collected samples
3. `get_itr_snapshot(itr, samples_data)`: Return data to be saved in the snapshot for the current iteration

Example implementations can be found in specific algorithm files:
- TRPO (Trust Region Policy Optimization): [rllab/algos/trpo.py]()
- TNPG (Truncated Natural Policy Gradient): [rllab/algos/tnpg.py]()

Sources: [rllab/algos/batch_polopt.py:146-161](), [rllab/algos/trpo.py:1-21](), [rllab/algos/tnpg.py:1-24]()

## Sample Processing

Sample processing is a critical step in the training workflow. The `BaseSampler.process_samples` method performs several key operations:

1. Obtains baseline predictions for each path
2. Computes advantages using Generalized Advantage Estimation (GAE)
3. Calculates discounted returns
4. Normalizes advantages if specified
5. Handles recurrent and non-recurrent policies differently
6. Records metrics such as average return and explained variance

The processed samples are organized into a structured dictionary containing observations, actions, rewards, returns, advantages, and other data needed for policy optimization.

Sources: [rllab/sampler/base.py:48-182]()

## Integration with Experiment System

The Algorithm System is designed to integrate seamlessly with the Experiment System through `run_experiment_lite.py`, which handles:

- Setting up the experiment environment
- Configuring parallel sampling
- Managing logging and snapshots
- Training or resuming algorithms

Training can be resumed from previous snapshots using `resume_training.py`, which loads saved algorithm state and continues the training process.

```mermaid
graph TD
    subgraph "Experiment System"
        RunExp["run_experiment_lite.py"]
        ResumeExp["resume_training.py"]
    end
    
    subgraph "Algorithm System"
        AlgoTrain["algorithm.train()"]
    end
    
    RunExp --> AlgoTrain
    ResumeExp --> |"load snapshot"| AlgoTrain
```

Sources: [scripts/run_experiment_lite.py:22-137](), [scripts/resume_training.py:19-59]()

## Summary

The Algorithm System in rllab provides a flexible and extensible framework for implementing and running reinforcement learning algorithms. By abstracting common functionality into base classes like `BatchPolopt`, the system enables researchers to focus on the algorithm-specific details while ensuring consistency in the training process. The integration with other systems allows for seamless experimentation across various environments and policies.

---

# Page: TRPO and Policy Gradient Methods

# TRPO and Policy Gradient Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/trpo_gym_cartpole.py](examples/trpo_gym_cartpole.py)
- [examples/trpo_gym_pendulum.py](examples/trpo_gym_pendulum.py)
- [examples/trpo_gym_tf_cartpole.py](examples/trpo_gym_tf_cartpole.py)
- [rllab/algos/batch_polopt.py](rllab/algos/batch_polopt.py)
- [rllab/algos/tnpg.py](rllab/algos/tnpg.py)
- [rllab/algos/trpo.py](rllab/algos/trpo.py)
- [rllab/sampler/base.py](rllab/sampler/base.py)
- [scripts/resume_training.py](scripts/resume_training.py)
- [scripts/run_experiment_lite.py](scripts/run_experiment_lite.py)

</details>



## Purpose

This document explains the implementation and usage of Trust Region Policy Optimization (TRPO) and related Policy Gradient methods in rllab. It covers the base architecture for batch policy optimization algorithms, details of the TRPO implementation, and how to use these algorithms in practice. For information about evolutionary methods like CEM and CMA-ES, see [Evolutionary Methods](#3.3.3), and for details about DDPG, see [DDPG](#3.3.2).

## Policy Gradient Methods Overview

Policy Gradient methods are a family of reinforcement learning algorithms that directly optimize a policy by estimating the gradient of expected return with respect to the policy parameters. In rllab, these methods are implemented through a common base class called `BatchPolopt` (Batch Policy Optimization).

```mermaid
graph TD
    subgraph "Policy Gradient Architecture"
        BatchPolopt["BatchPolopt (Batch Policy Optimization)"]
        NPO["NPO (Natural Policy Optimization)"]
        VPG["VPG (Vanilla Policy Gradient)"]
        TRPO["TRPO (Trust Region Policy Optimization)"]
        TNPG["TNPG (Truncated Natural Policy Gradient)"]
        
        BatchPolopt --> NPO
        BatchPolopt --> VPG
        NPO --> TRPO
        NPO --> TNPG
    end
    
    subgraph "Core Components Used"
        Policy["Policy (GaussianMLP, CategoricalMLP, etc.)"]
        Baseline["Baseline (LinearFeatureBaseline, etc.)"]
        Env["Environment (GymEnv, MujocoEnv, etc.)"]
        Sampler["BatchSampler"]
        CG["ConjugateGradientOptimizer"]
    end
    
    TRPO --> CG
    TNPG --> CG
    BatchPolopt --> Sampler
    BatchPolopt --> Policy
    BatchPolopt --> Baseline
    BatchPolopt --> Env
```

Sources:
- [rllab/algos/batch_polopt.py]()
- [rllab/algos/trpo.py]()
- [rllab/algos/tnpg.py]()

## Batch Policy Optimization

The `BatchPolopt` class is the foundation for implementing batch sampling-based policy optimization methods in rllab. It provides a structured workflow for collecting experience samples and updating policy parameters.

### Key Components of BatchPolopt

| Component | Description |
|-----------|-------------|
| Environment | The simulation environment the agent interacts with |
| Policy | Determines the agent's behavior (stochastic or deterministic) |
| Baseline | Used to reduce variance in policy gradient estimation |
| BatchSampler | Collects samples from the environment |
| Optimizer | Updates policy parameters based on collected samples |

### BatchPolopt Workflow

```mermaid
sequenceDiagram
    participant Driver as "Training Driver"
    participant BatchPolopt
    participant Sampler as "BatchSampler"
    participant Policy
    participant Baseline
    participant Environment

    Driver->>BatchPolopt: train()
    activate BatchPolopt
    BatchPolopt->>BatchPolopt: start_worker()
    BatchPolopt->>BatchPolopt: init_opt()
    
    loop For each iteration
        BatchPolopt->>Sampler: obtain_samples(itr)
        activate Sampler
        Sampler->>Policy: get_param_values()
        Sampler->>Environment: sample_paths()
        Sampler-->>BatchPolopt: return paths
        deactivate Sampler
        
        BatchPolopt->>Sampler: process_samples(itr, paths)
        activate Sampler
        Sampler->>Baseline: predict(paths)
        Sampler->>Sampler: calculate advantages and returns
        Sampler->>Baseline: fit(paths)
        Sampler-->>BatchPolopt: return samples_data
        deactivate Sampler
        
        BatchPolopt->>BatchPolopt: log_diagnostics(paths)
        BatchPolopt->>BatchPolopt: optimize_policy(itr, samples_data)
        BatchPolopt->>BatchPolopt: get_itr_snapshot(itr, samples_data)
        BatchPolopt->>BatchPolopt: save snapshot
    end
    
    BatchPolopt->>BatchPolopt: shutdown_worker()
    BatchPolopt-->>Driver: return
    deactivate BatchPolopt
```

The key method in `BatchPolopt` is `train()`, which implements the main training loop for policy optimization algorithms. The workflow is as follows:

1. Start workers (for parallel sampling if needed)
2. Initialize optimization procedure
3. For each iteration:
   - Collect samples using the current policy
   - Process samples to compute advantages, returns, etc.
   - Log diagnostics from environment, policy, and baseline
   - Optimize policy using collected samples
   - Save a snapshot of the current state
4. Shut down workers when training is complete

Sources:
- [rllab/algos/batch_polopt.py:37-165]()
- [rllab/sampler/base.py:41-182]()

## Trust Region Policy Optimization (TRPO)

TRPO is a policy optimization algorithm that improves upon standard policy gradient methods by limiting the size of policy updates to ensure stable learning. It uses a constraint on the KL divergence between the old and new policies to create a "trust region" in which the optimization is performed.

### TRPO Implementation

In rllab, TRPO inherits from the `NPO` (Natural Policy Optimization) class and uses a `ConjugateGradientOptimizer` to solve the constrained optimization problem efficiently.

```mermaid
classDiagram
    class RLAlgorithm {
        +train()
    }
    
    class BatchPolopt {
        +env
        +policy
        +baseline
        +sampler
        +batch_size
        +max_path_length
        +discount
        +train()
        +init_opt()
        +optimize_policy()
        +get_itr_snapshot()
    }
    
    class NPO {
        +optimizer
        +init_opt()
        +optimize_policy()
        +get_itr_snapshot()
    }
    
    class TRPO {
        +__init__(optimizer=ConjugateGradientOptimizer)
    }
    
    class ConjugateGradientOptimizer {
        +optimize()
    }
    
    RLAlgorithm <|-- BatchPolopt
    BatchPolopt <|-- NPO
    NPO <|-- TRPO
    TRPO --> ConjugateGradientOptimizer
```

TRPO's implementation in rllab is compact because most of the functionality is inherited from the `NPO` class. The main difference is that TRPO uses a `ConjugateGradientOptimizer` by default, which is specifically designed to efficiently solve the constrained optimization problem in TRPO.

Sources:
- [rllab/algos/trpo.py:1-21]()

### Related Algorithm: TNPG

Truncated Natural Policy Gradient (TNPG) is closely related to TRPO. Like TRPO, it also inherits from `NPO` and uses a `ConjugateGradientOptimizer`. The main difference is in the optimizer configuration:

- TNPG uses `max_backtracks=1` by default
- This makes TNPG more aggressive in its updates compared to TRPO

Sources:
- [rllab/algos/tnpg.py:1-24]()

## Using TRPO in rllab

### Basic Example

Here's how to use TRPO with a discrete action space environment (CartPole):

```mermaid
graph TD
    subgraph "TRPO CartPole Example Implementation"
        A["1. Create and normalize environment"]
        B["2. Create policy (CategoricalMLPPolicy)"]
        C["3. Create baseline (LinearFeatureBaseline)"]
        D["4. Configure TRPO algorithm"]
        E["5. Train the policy"]
        
        A --> B
        B --> C
        C --> D
        D --> E
    end
```

The key components in the example are:

1. **Environment**: GymEnv with normalization wrapper
2. **Policy**: CategoricalMLPPolicy for discrete action spaces
3. **Baseline**: LinearFeatureBaseline for variance reduction
4. **Algorithm**: TRPO with configured hyperparameters
5. **Runner**: run_experiment_lite for experiment management

For continuous action space environments (like Pendulum), the structure is similar but uses a GaussianMLPPolicy instead.

Sources:
- [examples/trpo_gym_cartpole.py:1-49]()
- [examples/trpo_gym_pendulum.py:1-48]()

### Key Configuration Parameters

When using TRPO, the following parameters are important to configure:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| batch_size | Number of samples to collect per iteration | 4000 |
| max_path_length | Maximum length of a single trajectory | env.horizon |
| n_itr | Number of iterations to train | 50 |
| discount | Discount factor for future rewards | 0.99 |
| step_size | Maximum KL divergence between old and new policy | 0.01 |
| gae_lambda | Lambda parameter for Generalized Advantage Estimation | 1 |
| center_adv | Whether to normalize advantages | True |

Sources:
- [examples/trpo_gym_cartpole.py:24-34]()
- [examples/trpo_gym_pendulum.py:23-33]()
- [rllab/algos/batch_polopt.py:43-84]()

## Sampling and Advantage Calculation

A critical component of policy gradient methods is how samples are collected and processed to compute advantage estimates.

### Sample Processing Workflow

```mermaid
flowchart TD
    subgraph "Sample Processing in BaseSampler"
        A["1. Collect trajectories (paths)"]
        B["2. Predict baselines for each path"]
        C["3. Calculate deltas (rewards + discounted next baseline - current baseline)"]
        D["4. Calculate advantages using GAE"]
        E["5. Calculate returns (discounted rewards)"]
        F["6. Process observations, actions, rewards, etc."]
        G["7. Center advantages (if center_adv=True)"]
        H["8. Shift advantages to positive (if positive_adv=True)"]
        I["9. Fit baseline using collected data"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
        G --> H
        H --> I
    end
```

The `BaseSampler.process_samples` method performs these operations:

1. Predicts baseline values for each path
2. Computes advantage estimates using Generalized Advantage Estimation (GAE)
3. Computes discounted returns
4. Normalizes advantages (if configured)
5. Fits the baseline to the collected data
6. Logs metrics like average return, entropy, etc.

Sources:
- [rllab/sampler/base.py:48-182]()

## Running Experiments with TRPO

The `run_experiment_lite` function provides a convenient way to run TRPO experiments with proper logging and snapshot management.

```mermaid
graph TD
    subgraph "TRPO Experiment Workflow"
        A["Define environment, policy, baseline"]
        B["Configure TRPO algorithm"]
        C["Create run_task function"]
        D["Call run_experiment_lite"]
        E["Training executes and logs results"]
        
        A --> B
        B --> C
        C --> D
        D --> E
    end
    
    subgraph "run_experiment_lite parameters"
        P1["n_parallel: Number of parallel workers"]
        P2["snapshot_mode: How to save snapshots"]
        P3["seed: Random seed for reproducibility"]
        P4["plot: Whether to generate plots"]
    end
    
    D --> P1
    D --> P2
    D --> P3
    D --> P4
```

The `run_experiment_lite` function handles:

1. Setting up logging directories
2. Managing random seeds
3. Parallel sampling (if configured)
4. Saving snapshots of the algorithm state
5. Generating plots (if enabled)

Sources:
- [examples/trpo_gym_cartpole.py:39-49]()
- [examples/trpo_gym_pendulum.py:38-48]()
- [scripts/run_experiment_lite.py:22-134]()

## TensorFlow Implementation

rllab also provides a TensorFlow implementation of TRPO in the `sandbox.rocky.tf.algos.trpo` module, which can be used with TensorFlow policies. The usage is similar to the theano version, but it requires wrapping environments in a `TfEnv`.

Sources:
- [examples/trpo_gym_tf_cartpole.py:1-42]()

## Resuming Training

If training is interrupted, it can be resumed from a saved snapshot using the `resume_from` parameter or the `resume_training.py` script.

Sources:
- [scripts/resume_training.py:1-59]()

---

# Page: DDPG

# DDPG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllab/algos/ddpg.py](rllab/algos/ddpg.py)

</details>



## Purpose and Scope

This document describes the Deep Deterministic Policy Gradient (DDPG) algorithm as implemented in rllab. DDPG is an off-policy actor-critic algorithm designed for continuous action spaces. This page covers the implementation details, algorithm components, usage, and training process. For information about other policy gradient methods such as TRPO, see [TRPO and Policy Gradient Methods](#3.3.1). For information about evolutionary methods, see [Evolutionary Methods](#3.3.3).

## Algorithm Overview

DDPG combines elements from Deep Q-Networks (DQN) and deterministic policy gradients to handle continuous action spaces effectively. It uses two neural networks:

1. **Actor (Policy)** - Determines actions given observations
2. **Critic (Q-function)** - Evaluates state-action pairs

A key characteristic of DDPG is the use of target networks for both actor and critic to improve training stability, and an experience replay buffer to break correlations between consecutive training samples.

### DDPG Architecture

```mermaid
graph TD
    Observation["Observation"] --> PolicyNetwork["Policy Network (Actor)"]
    PolicyNetwork --> Action["Action"]
    Observation --> QNetwork["Q Network (Critic)"]
    Action --> QNetwork
    QNetwork --> QValue["Q Value"]
    
    Observation --> TargetPolicyNetwork["Target Policy Network"]
    TargetPolicyNetwork --> TargetAction["Target Action"]
    Observation --> TargetQNetwork["Target Q Network"]
    TargetAction --> TargetQNetwork
    TargetQNetwork --> TargetQValue["Target Q Value"]
    
    PolicyNetwork -. "Soft Update τ" .-> TargetPolicyNetwork
    QNetwork -. "Soft Update τ" .-> TargetQNetwork
```

Sources: [rllab/algos/ddpg.py:268-329]()

## Implementation in rllab

The DDPG algorithm is implemented in the `DDPG` class which inherits from `RLAlgorithm`.

### Class Structure

```mermaid
graph TD
    RLAlgorithm["RLAlgorithm"] --> DDPG["DDPG"]
    DDPG --> SimpleReplayPool["SimpleReplayPool"]
    DDPG -- "uses" --> Environment["Environment"]
    DDPG -- "uses" --> Policy["Policy"]
    DDPG -- "uses" --> QFunction["Q Function"]
    DDPG -- "uses" --> ExplorationStrategy["Exploration Strategy"]
```

Sources: [rllab/algos/ddpg.py:84-87](), [rllab/algos/ddpg.py:144-147]()

### Key Components

1. **DDPG Class** - Main algorithm implementation that handles initialization, training, and evaluation
2. **SimpleReplayPool** - Experience replay buffer that stores observations, actions, rewards, and terminal flags
3. **Target Networks** - Copies of policy and Q-function networks that are slowly updated for stability

Sources: [rllab/algos/ddpg.py:25-82](), [rllab/algos/ddpg.py:269-272]()

## Usage Guide

### Required Components

To use DDPG, you need to provide:

1. **Environment** - The reinforcement learning environment
2. **Policy** - A deterministic policy network (actor)
3. **Q Function** - A Q-function network (critic)
4. **Exploration Strategy** - Strategy for exploring the environment (e.g., OrnsteinUhlenbeckActionNoise)

### Configuration Parameters

The `DDPG` class accepts numerous configuration parameters that control the algorithm's behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `batch_size` | Number of samples per minibatch | 32 |
| `n_epochs` | Number of training epochs | 200 |
| `epoch_length` | Timesteps per epoch | 1000 |
| `min_pool_size` | Minimum replay pool size to start training | 10000 |
| `replay_pool_size` | Size of experience replay pool | 1000000 |
| `discount` | Reward discount factor | 0.99 |
| `max_path_length` | Maximum path length | 250 |
| `soft_target_tau` | Interpolation parameter for soft target updates | 0.001 |
| `qf_learning_rate` | Learning rate for Q-function | 1e-3 |
| `policy_learning_rate` | Learning rate for policy | 1e-4 |
| `n_updates_per_sample` | Updates per new sample | 1 |

Sources: [rllab/algos/ddpg.py:89-143]()

## Training Process

The training process in DDPG follows these steps:

```mermaid
graph TD
    Init["Initialize networks and replay buffer"] --> StartWorker["Start worker (parallel sampler)"]
    StartWorker --> InitOpt["Initialize optimization variables"]
    InitOpt --> TrainingLoop["For each epoch"]
    
    TrainingLoop --> EpochLoop["For each timestep in epoch"]
    EpochLoop --> GetAction["Get action with exploration"]
    GetAction --> TakeAction["Take action in environment"]
    TakeAction --> Store["Store transition in replay buffer"]
    
    Store --> CheckSize{"Pool size >= min_pool_size?"}
    CheckSize -- "Yes" --> UpdateNetworks["Update networks"]
    CheckSize -- "No" --> NextStep["Next timestep"]
    UpdateNetworks --> NextStep
    
    NextStep -- "End of epoch" --> Evaluate["Evaluate policy"]
    Evaluate --> SaveParams["Save parameters"]
    SaveParams --> NextEpoch["Next epoch"]
    NextEpoch --> EpochLoop
```

Sources: [rllab/algos/ddpg.py:193-266]()

### Training Loop Details

The training loop in DDPG consists of alternating between:

1. **Data Collection** - Running the policy with exploration to collect experiences
2. **Policy/Q-function Updates** - Using minibatches from the replay buffer to update networks
3. **Target Updates** - Soft-updating target networks using the formula:
   ```
   target_params = (1 - τ) * target_params + τ * current_params
   ```

Sources: [rllab/algos/ddpg.py:212-258](), [rllab/algos/ddpg.py:355-360]()

## Implementation Details

### Experience Replay

The `SimpleReplayPool` class implements the experience replay buffer with the following methods:

1. `add_sample` - Adds a transition to the buffer
2. `random_batch` - Samples a random batch of transitions for training

The buffer uses a circular structure to maintain a fixed-size pool of the most recent experiences.

Sources: [rllab/algos/ddpg.py:25-82]()

### Network Updates

The DDPG implementation in rllab uses these update steps:

1. **Q-function Update**: Minimize the mean squared error between the current Q-value and the target:
   ```
   target = reward + discount * Q_target(next_observation, π_target(next_observation))
   ```

2. **Policy Update**: Maximize the expected Q-value by updating the policy in the direction of the Q-function gradient:
   ```
   maximize Q(observation, π(observation))
   ```

Sources: [rllab/algos/ddpg.py:292-322](), [rllab/algos/ddpg.py:331-366]()

### Soft Target Updates

The target networks are updated using soft updates with the parameter `soft_target_tau`:
```
target_policy.params = (1 - tau) * target_policy.params + tau * policy.params
target_qf.params = (1 - tau) * target_qf.params + tau * qf.params
```

These gradual updates help stabilize training.

Sources: [rllab/algos/ddpg.py:355-360]()

## Evaluation and Logging

After each epoch, DDPG evaluates the current policy by:

1. Collecting new trajectories with the current policy (without exploration noise)
2. Computing average returns, discounted returns, and other metrics
3. Logging results for monitoring and visualization

The evaluation metrics include:
- Average, standard deviation, max, and min returns
- Average Q losses and policy surrogate losses
- Average Q values and target values
- Parameter norms for regularization

Sources: [rllab/algos/ddpg.py:367-440]()

## Visualization

If plotting is enabled, DDPG can visualize policy performance after each evaluation. This is controlled by the `plot` and `pause_for_plot` parameters.

Sources: [rllab/algos/ddpg.py:442-444]()

---

# Page: Evolutionary Methods

# Evolutionary Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllab/algos/cem.py](rllab/algos/cem.py)
- [rllab/algos/cma_es.py](rllab/algos/cma_es.py)
- [rllab/policies/base.py](rllab/policies/base.py)
- [rllab/sampler/parallel_sampler.py](rllab/sampler/parallel_sampler.py)
- [rllab/viskit/core.py](rllab/viskit/core.py)

</details>



## Purpose and Scope

This document describes evolutionary algorithms implemented in rllab, specifically the Cross-Entropy Method (CEM) and Covariance Matrix Adaptation Evolution Strategy (CMA-ES). These algorithms offer derivative-free optimization approaches for reinforcement learning problems, in contrast to gradient-based methods covered in [TRPO and Policy Gradient Methods](#3.3.1).

## Overview of Evolutionary Methods

Evolutionary methods in rllab use population-based approaches to optimize policy parameters without requiring gradient information. These methods operate by:

1. Maintaining a distribution over policy parameters
2. Sampling parameter sets from this distribution
3. Evaluating the performance of policies with these parameters
4. Updating the distribution based on the best-performing samples

```mermaid
flowchart TD
    subgraph "Evolutionary Algorithm Iteration"
        A["Sample Parameters"] --> B["Evaluate Policies"]
        B --> C["Select Best Performers"]
        C --> D["Update Parameter Distribution"]
        D --> A
    end
```

Sources: [rllab/algos/cem.py:107-180](), [rllab/algos/cma_es.py:64-156]()

## Implemented Algorithms

Rllab includes two evolutionary algorithms:

```mermaid
classDiagram
    RLAlgorithm <|-- CEM
    RLAlgorithm <|-- CMAES
    
    class RLAlgorithm {
        +train()
    }
    
    class CEM {
        +env
        +policy
        +n_itr
        +max_path_length
        +discount
        +init_std
        +n_samples
        +batch_size
        +best_frac
        +extra_std
        +extra_decay_time
        +train()
    }
    
    class CMAES {
        +env
        +policy
        +n_itr
        +max_path_length
        +discount
        +sigma0
        +batch_size
        +train()
    }
```

Sources: [rllab/algos/cem.py:59-181](), [rllab/algos/cma_es.py:30-156]()

### Cross-Entropy Method (CEM)

CEM maintains a Gaussian distribution over policy parameters and iteratively updates it by:

1. Sampling multiple parameter sets from the current distribution
2. Evaluating each set by running the policy in the environment
3. Selecting the top-performing parameter sets (based on `best_frac`)
4. Updating the distribution mean and standard deviation using these elite samples

CEM includes an "extra standard deviation" mechanism that gradually decays over time, allowing for broader exploration in early iterations.

| Parameter | Description |
|-----------|-------------|
| `n_itr` | Number of iterations |
| `max_path_length` | Maximum trajectory length |
| `discount` | Reward discount factor |
| `init_std` | Initial standard deviation for parameter distribution |
| `n_samples` | Number of samples per iteration |
| `best_frac` | Fraction of best samples used to update distribution |
| `extra_std` | Additional standard deviation for exploration |
| `extra_decay_time` | Iterations over which extra_std decays |
| `n_evals` | Number of evaluations per sampled parameter set |

Sources: [rllab/algos/cem.py:59-106]()

### Covariance Matrix Adaptation Evolution Strategy (CMA-ES)

CMA-ES is a more sophisticated evolutionary algorithm that adapts a multivariate normal distribution. Unlike CEM, it updates not just means and standard deviations but also the full covariance matrix, capturing parameter relationships.

```mermaid
flowchart TD
    subgraph "CMA-ES Algorithm"
        A["Initialize CMA-ES Strategy"] --> B["Ask for Parameter Samples"]
        B --> C["Evaluate Fitness"]
        C --> D["Tell Strategy Results"]
        D --> E["Update Internal Parameters"]
        E -->|"Until Convergence\nor Max Iterations"| B
    end
```

CMA-ES in rllab is implemented using an external library (`cma_es_lib`), which handles the complex distribution updates. The rllab implementation focuses on integrating this with the reinforcement learning framework.

Sources: [rllab/algos/cma_es.py:30-156]()

## Implementation Details

### Parameter Sampling and Evaluation

Both evolutionary algorithms use rllab's parallel sampling infrastructure to efficiently evaluate multiple parameter sets:

```mermaid
flowchart LR
    A["Algorithm"] -->|"Sample Parameters"| B["Parallel Sampler"]
    B -->|"Distribute Jobs"| C["Worker 1"]
    B -->|"Distribute Jobs"| D["Worker 2"]
    B -->|"Distribute Jobs"| E["Worker N"]
    C --> F["Collect Results"]
    D --> F
    E --> F
    F --> G["Update Distribution"]
    G --> A
```

For each sampled parameter set:
1. The policy parameters are updated with the sampled values
2. The policy is executed in the environment to generate trajectories
3. Returns (discounted and undiscounted) are calculated
4. Results are aggregated across all samples

Sources: [rllab/algos/cem.py:29-56](), [rllab/algos/cma_es.py:16-27](), [rllab/sampler/parallel_sampler.py:98-155]()

### CEM Distribution Update

The CEM algorithm's key step is updating the parameter distribution based on elite samples:

```python
# Select best performers
best_inds = (-fs).argsort()[:n_best]
best_xs = xs[best_inds]

# Update distribution
cur_mean = best_xs.mean(axis=0)
cur_std = best_xs.std(axis=0)
```

The algorithm also incorporates an exploration mechanism:

```python
extra_var_mult = max(1.0 - itr / self.extra_decay_time, 0)
sample_std = np.sqrt(np.square(cur_std) + np.square(self.extra_std) * extra_var_mult)
```

Sources: [rllab/algos/cem.py:118-145]()

### Performance Metrics

Both algorithms track similar performance metrics:

| Metric | Description |
|--------|-------------|
| CurStdMean | Average of current standard deviations |
| AverageReturn | Mean of undiscounted returns |
| StdReturn | Standard deviation of returns |
| MaxReturn | Maximum return achieved |
| MinReturn | Minimum return achieved |
| AverageDiscountedReturn | Mean of discounted returns |
| AvgTrajLen | Average trajectory length |

Sources: [rllab/algos/cem.py:148-166](), [rllab/algos/cma_es.py:121-137]()

## Integration with rllab Framework

The evolutionary algorithms in rllab integrate with the core framework components:

```mermaid
flowchart TD
    subgraph "Core rllab Components"
        A["Policy System"] <--> B["Evolutionary Algorithms"]
        B <--> C["Environment System"]
        B <--> D["Sampling System"]
        B <--> E["Experiment System"]
    end
    
    subgraph "Evolutionary Algorithms"
        F["CEM"]
        G["CMA-ES"]
    end
    
    F --> B
    G --> B
```

Key integration points:

1. **Policy Interface**: Both algorithms interact with policies through the standard policy interface (getting and setting parameter values)
2. **Environment Interaction**: Policies are evaluated in environments using the standard rollout mechanism
3. **Parallel Sampling**: The algorithms leverage rllab's parallel sampling infrastructure
4. **Experiment System**: Evolutionary methods can be run using the same experiment framework as other algorithms

Sources: [rllab/algos/cem.py:93-106](), [rllab/algos/cma_es.py:53-63](), [rllab/policies/base.py:1-81]()

## Usage Example

To use evolutionary methods in rllab:

1. **Create Environment and Policy**: Set up your environment and define a policy with compatible parameter space
2. **Configure Algorithm**: Initialize either CEM or CMA-ES with appropriate parameters
3. **Train**: Call the `train()` method to run the optimization process

Here's a simplified structure of how to set up a CEM run:

```python
# Create environment and policy
env = ...  # Your environment
policy = ...  # Your policy

# Configure CEM algorithm
cem = CEM(
    env=env,
    policy=policy,
    n_itr=100,               # Number of iterations
    max_path_length=500,     # Maximum trajectory length
    discount=0.99,           # Discount factor
    init_std=1.0,            # Initial standard deviation
    n_samples=50,            # Samples per iteration
    best_frac=0.1,           # Fraction of samples to use for updates
    extra_std=1.0,           # Extra exploration std
    extra_decay_time=50,     # Decay schedule for extra std
)

# Train the policy
cem.train()
```

Sources: [rllab/algos/cem.py:59-106](), [rllab/algos/cma_es.py:30-63]()

## Comparison with Other RL Approaches

Evolutionary methods offer several distinct characteristics compared to other RL algorithms in rllab:

| Feature | Evolutionary Methods | Policy Gradient Methods |
|---------|---------------------|-------------------------|
| Gradient Requirement | No gradients needed | Requires policy gradients |
| Sample Efficiency | Generally less sample-efficient | More sample-efficient |
| Parallelization | Highly parallelizable | Less parallelizable |
| Exploration | Built-in parameter exploration | Requires explicit exploration strategies |
| Implementation Complexity | Simpler implementation | More complex implementation |
| Hyperparameters | Fewer hyperparameters | More hyperparameters |

Evolutionary methods are particularly useful when:
- The policy has a relatively small number of parameters
- The problem requires extensive exploration
- Gradient computation is difficult or expensive
- Parallel computation resources are available

Sources: [rllab/algos/cem.py:59-181](), [rllab/algos/cma_es.py:30-156]()

## Limitations

While evolutionary methods have advantages, they also have limitations:

1. **Scalability**: Performance deteriorates with increasing parameter dimensionality
2. **Sample Efficiency**: May require more samples than gradient-based methods
3. **Convergence**: Can be slower to converge to optimal solutions
4. **Memory Usage**: Storing information for many samples can be memory-intensive

These limitations should be considered when choosing between evolutionary methods and other approaches in rllab.

Sources: [rllab/algos/cem.py:107-180](), [rllab/algos/cma_es.py:64-156]()

---

# Page: Sampling System

# Sampling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllab/envs/base.py](rllab/envs/base.py)
- [rllab/envs/mujoco/mujoco_env.py](rllab/envs/mujoco/mujoco_env.py)
- [rllab/sampler/utils.py](rllab/sampler/utils.py)
- [sandbox/rocky/tf/samplers/batch_sampler.py](sandbox/rocky/tf/samplers/batch_sampler.py)
- [scripts/sim_policy.py](scripts/sim_policy.py)

</details>



## Purpose and Scope

The Sampling System in rllab is responsible for collecting experience samples by executing policies/agents in environments. These samples, consisting of observations, actions, rewards, and other information, form the dataset that reinforcement learning algorithms use to improve policies. This document covers the core architecture and functionality of the basic sampling system.

For more detailed information about batch sampling methods, see [Batch Sampling](#3.4.1).
For information about importance sampling techniques, see [Importance Sampling](#3.4.2).

## Architecture Overview

The Sampling System serves as a bridge between policies and environments, collecting trajectories (also called paths or rollouts) that are then used by algorithms for learning.

```mermaid
graph TD
    subgraph "Sampling System"
        rollout["rollout()"]
        BaseSampler["BaseSampler"]
        BatchSampler["BatchSampler"]
        ParallelSampler["parallel_sampler"]
    end

    subgraph "Environment System"
        Env["Env"]
        MujocoEnv["MujocoEnv"]
    end

    subgraph "Policy System"
        Policy["Policy"]
    end

    subgraph "Algorithm System"
        Algorithm["RLAlgorithm"]
    end

    Env -- "step(action) → observation, reward, done, info" --> rollout
    Policy -- "get_action(observation) → action, info" --> rollout
    rollout -- "returns path dict" --> Algorithm
    
    BaseSampler --> BatchSampler
    BatchSampler -- "uses" --> ParallelSampler
    ParallelSampler -- "calls" --> rollout
    Algorithm -- "uses" --> BatchSampler
```

Sources: [rllab/sampler/utils.py:6-43](), [sandbox/rocky/tf/samplers/batch_sampler.py:16-41]()

## Core Components

### Rollout Function

The fundamental building block of the sampling system is the `rollout()` function, which executes a single trajectory (episode) in an environment using a given policy.

```mermaid
sequenceDiagram
    participant Agent as "Agent/Policy"
    participant Rollout as "rollout()"
    participant Env as "Environment"
    
    Rollout->>Env: reset()
    Env-->>Rollout: initial_observation
    Rollout->>Agent: reset()
    
    loop Until termination or max_path_length
        Rollout->>Agent: get_action(observation)
        Agent-->>Rollout: action, agent_info
        Rollout->>Env: step(action)
        Env-->>Rollout: next_observation, reward, done, env_info
        Rollout->>Rollout: Store step data
        
        alt if done is True
            Rollout->>Rollout: Break loop
        end
    end
    
    Rollout->>Rollout: Process and stack collected data
    Rollout-->>Caller: Path dictionary
```

The rollout function returns a dictionary containing:
- `observations`: Flattened observations at each timestep
- `actions`: Flattened actions taken at each timestep
- `rewards`: Rewards received at each timestep
- `agent_infos`: Additional information from the agent/policy
- `env_infos`: Additional information from the environment

Sources: [rllab/sampler/utils.py:6-43]()

### Path Dictionary Structure

Each trajectory collected by the sampling system is represented as a dictionary with the following structure:

| Key | Description | Shape |
|-----|-------------|-------|
| `observations` | Flattened observations | (path_length, obs_dim) |
| `actions` | Flattened actions | (path_length, action_dim) |
| `rewards` | Scalar rewards | (path_length,) |
| `agent_infos` | Extra info from policy | Dictionary of arrays |
| `env_infos` | Extra info from environment | Dictionary of arrays |

Sources: [rllab/sampler/utils.py:37-43]()

### Batch Sampler

The `BatchSampler` class extends the base sampler to collect batches of trajectories, often in parallel. It interfaces with the policy and environment to collect samples efficiently.

Key methods:
- `start_worker()`: Initializes workers (including TensorFlow sessions if needed)
- `shutdown_worker()`: Cleans up resources
- `obtain_samples(itr)`: Collects trajectory data for the given iteration

Sources: [sandbox/rocky/tf/samplers/batch_sampler.py:16-41]()

## Sampling Process

### Environment Interaction

The sampling system interacts with environments through the standardized interface defined in `Env`:

```python
# Basic environment interface
observation = env.reset()  # Start a new episode
action = policy.get_action(observation)  # Get action from policy
next_observation, reward, done, info = env.step(action)  # Execute action
```

All environment implementations (such as `MujocoEnv`) must implement this interface for the sampling system to work correctly.

Sources: [rllab/envs/base.py:7-23](), [rllab/envs/mujoco/mujoco_env.py:126-132](), [rllab/envs/mujoco/mujoco_env.py:184-191]()

### Policy Interaction

The sampling system expects policies to implement a `get_action()` method that accepts an observation and returns an action along with optional agent information.

Sources: [rllab/sampler/utils.py:19]()

## Data Processing

The sampling system processes raw data from environment interactions into a standardized format for algorithms to consume:

1. **Flattening**: Observations and actions are flattened according to their respective spaces
2. **Stacking**: Lists of observations, actions, and rewards are converted to NumPy arrays
3. **Dict Stacking**: Dictionaries of agent_infos and env_infos are processed to maintain their structure

Sources: [rllab/sampler/utils.py:21-23](), [rllab/sampler/utils.py:37-43]()

## Usage Examples

### Basic Rollout

```python
from rllab.sampler.utils import rollout

# Collect a single trajectory
path = rollout(
    env=environment,
    agent=policy,
    max_path_length=1000,
    animated=False
)

# Use path data (e.g., for visualization or analysis)
observations = path['observations']
actions = path['actions']
rewards = path['rewards']
```

### Visualizing a Policy

The sampling system can also be used to visualize policies in action:

```python
# Animate a rollout
rollout(
    env=environment,
    agent=policy,
    max_path_length=1000,
    animated=True,
    speedup=1.0
)
```

Sources: [scripts/sim_policy.py:29-30]()

## Integration with Algorithms

The sampling system is designed to integrate seamlessly with rllab's algorithm implementations. Algorithms typically:

1. Request a batch of samples from the sampler
2. Process those samples (e.g., computing advantages)
3. Update the policy based on the processed samples
4. Repeat the process

This cycle forms the core of most reinforcement learning algorithms in rllab.

```mermaid
graph LR
    subgraph "Algorithm Loop"
        A["Request Samples"] --> B["Process Samples"]
        B --> C["Update Policy"]
        C --> A
    end
    
    subgraph "Sampling System"
        D["BatchSampler.obtain_samples()"]
        E["rollout()"]
    end
    
    A -- "calls" --> D
    D -- "calls" --> E
```

Sources: [sandbox/rocky/tf/samplers/batch_sampler.py:27-41]()

## Related Components

The basic sampling system described in this document is extended by specialized components:

- **Batch Sampling**: Methods for collecting batches of samples efficiently, often in parallel. See [Batch Sampling](#3.4.1) for more details.
- **Importance Sampling**: Techniques for reusing old samples with appropriate weighting. See [Importance Sampling](#3.4.2) for more details.

These extensions build upon the core sampling functionality to support different algorithm requirements and optimization techniques.

---

# Page: Batch Sampling

# Batch Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllab/algos/batch_polopt.py](rllab/algos/batch_polopt.py)
- [rllab/algos/tnpg.py](rllab/algos/tnpg.py)
- [rllab/algos/trpo.py](rllab/algos/trpo.py)
- [rllab/envs/base.py](rllab/envs/base.py)
- [rllab/envs/mujoco/mujoco_env.py](rllab/envs/mujoco/mujoco_env.py)
- [rllab/sampler/base.py](rllab/sampler/base.py)
- [sandbox/rocky/tf/samplers/batch_sampler.py](sandbox/rocky/tf/samplers/batch_sampler.py)
- [scripts/resume_training.py](scripts/resume_training.py)
- [scripts/run_experiment_lite.py](scripts/run_experiment_lite.py)

</details>



## Purpose and Overview

This document describes the batch sampling system in rllab, which is responsible for collecting samples (trajectories) from environments during policy optimization. Batch sampling is a core component that gathers the experience data needed for reinforcement learning algorithms, particularly batch policy optimization methods like TRPO, TNPG, and VPG. For details on the specific algorithms that use this sampling system, see [Algorithm System](#3.3) and its sub-pages.

The batch sampling system implements an efficient way to collect trajectories by executing a policy in an environment, optionally in parallel, and then processes these trajectories to compute advantages, returns, and other statistical quantities needed for policy updates.

## Sampler Architecture

The rllab framework implements a structured hierarchy of sampler classes that provide different functionalities for sample collection.

```mermaid
graph TD
    subgraph "Sampler Hierarchy"
        Sampler["Sampler\n(Interface)"]
        BaseSampler["BaseSampler\n(Base Implementation)"]
        BatchSampler["BatchSampler\n(Standard Implementation)"]
        TFBatchSampler["BatchSampler\n(TensorFlow Implementation)"]
        
        Sampler --> BaseSampler
        BaseSampler --> BatchSampler
        BaseSampler --> TFBatchSampler
    end
    
    subgraph "Related Components"
        BatchPolopt["BatchPolopt\n(Base Algorithm)"]
        ParallelSampler["parallel_sampler\n(Parallelization Utilities)"]
    end
    
    BatchSampler --> ParallelSampler
    TFBatchSampler --> ParallelSampler
    BatchPolopt --> BatchSampler
```

Sources: [rllab/sampler/base.py:10-40](), [rllab/algos/batch_polopt.py:9-34](), [sandbox/rocky/tf/samplers/batch_sampler.py:16-41]()

### Sampler Interface

The base `Sampler` interface defines the core methods that any sampler must implement:

1. `start_worker()`: Initializes the sampling workers (particularly important for parallel sampling)
2. `obtain_samples(itr)`: Collects samples for a specific iteration
3. `process_samples(itr, paths)`: Processes the collected samples
4. `shutdown_worker()`: Terminates the workers when done

Sources: [rllab/sampler/base.py:10-38]()

### BaseSampler Implementation

The `BaseSampler` class provides a concrete implementation of the `process_samples()` method while leaving the other methods to be implemented by subclasses. It handles:

- Computing path returns and advantages
- Applying Generalized Advantage Estimation (GAE)
- Fitting the baseline
- Logging diagnostic information
- Processing samples differently for recurrent and non-recurrent policies

Sources: [rllab/sampler/base.py:41-182]()

### BatchSampler Implementation

The `BatchSampler` class implements the remaining methods from the `Sampler` interface, specifically for batch collection of samples:

```mermaid
flowchart TD
    subgraph "BatchSampler Methods"
        start_worker["start_worker()"]
        obtain_samples["obtain_samples(itr)"]
        shutdown_worker["shutdown_worker()"]
    end
    
    subgraph "parallel_sampler Module"
        populate_task["populate_task()"]
        sample_paths["sample_paths()"]
        truncate_paths["truncate_paths()"]
        terminate_task["terminate_task()"]
    end
    
    start_worker --> populate_task
    obtain_samples --> sample_paths
    obtain_samples --> truncate_paths
    shutdown_worker --> terminate_task
```

Sources: [rllab/algos/batch_polopt.py:9-34]()

## Batch Sampling Process

### Initialization

The batch sampling process begins with initialization of the sampler and workers:

1. An algorithm (inheriting from `BatchPolopt`) creates a `BatchSampler` instance
2. When training starts, `sampler.start_worker()` is called
3. This initializes the parallel sampling infrastructure using `parallel_sampler.populate_task()`

Sources: [rllab/algos/batch_polopt.py:107-110](), [rllab/algos/batch_polopt.py:9-18]()

### Sample Collection

During each iteration of the algorithm, samples are collected as follows:

1. `sampler.obtain_samples(itr)` is called
2. Current policy parameters are retrieved with `policy.get_param_values()`
3. `parallel_sampler.sample_paths()` is used to collect trajectories up to `batch_size` samples
4. If `whole_paths=True` (default), complete trajectories are returned; otherwise, they're truncated to match `batch_size` exactly

The collected trajectories (paths) contain observations, actions, rewards, and other information from the environment-policy interaction.

Sources: [rllab/algos/batch_polopt.py:22-34](), [rllab/algos/batch_polopt.py:116-121]()

### Sample Processing

After collection, the samples are processed to prepare them for policy optimization:

```mermaid
flowchart TD
    subgraph "Sample Processing Flow"
        paths["Collected Paths"]
        predict["Predict Baselines"]
        compute_adv["Compute Advantages"]
        compute_return["Compute Returns"]
        concat["Concatenate Tensors"]
        center["Center Advantages (Optional)"]
        positive["Shift to Positive (Optional)"]
        fit["Fit Baseline"]
        log["Log Diagnostics"]
        samples["Processed Samples Data"]
    end
    
    paths --> predict
    predict --> compute_adv
    predict --> compute_return
    compute_adv --> concat
    compute_return --> concat
    concat --> center
    center --> positive
    positive --> fit
    fit --> log
    log --> samples
```

Key processing steps include:

1. Baseline prediction for each path
2. Advantage computation using GAE (Generalized Advantage Estimation)
3. Return computation using discounted cumulative rewards
4. Concatenation of tensor data from all paths
5. Optional normalization of advantages
6. Baseline fitting using the processed data
7. Logging of statistical information about the collected samples

Sources: [rllab/sampler/base.py:48-182]()

## Integration with Policy Optimization

The `BatchPolopt` class serves as the base for batch policy optimization algorithms that use the batch sampling system. The main training loop follows this pattern:

```python
def train(self):
    self.start_worker()
    self.init_opt()
    for itr in range(self.current_itr, self.n_itr):
        paths = self.sampler.obtain_samples(itr)
        samples_data = self.sampler.process_samples(itr, paths)
        self.log_diagnostics(paths)
        self.optimize_policy(itr, samples_data)
        # Save snapshot, log data, etc.
```

This pattern is followed by algorithms like TRPO, TNPG, and VPG, which implement the specific `optimize_policy()` method using the processed samples.

Sources: [rllab/algos/batch_polopt.py:115-139](), [rllab/algos/trpo.py](), [rllab/algos/tnpg.py]()

## Batch Sampler Configuration

The `BatchPolopt` class accepts several parameters that configure the batch sampling process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `batch_size` | Number of samples to collect per iteration | 5000 |
| `max_path_length` | Maximum length of a single trajectory | 500 |
| `whole_paths` | Whether to include only complete trajectories | True |
| `n_itr` | Number of iterations to run | 500 |
| `discount` | Discount factor for returns and advantages | 0.99 |
| `gae_lambda` | Lambda parameter for GAE | 1.0 |
| `center_adv` | Whether to normalize advantages | True |
| `positive_adv` | Whether to shift advantages to be positive | False |

These parameters influence how samples are collected and processed, affecting the learning dynamics of the algorithm.

Sources: [rllab/algos/batch_polopt.py:43-106]()

## Parallel Sampling

The batch sampling system supports parallel sample collection through the `parallel_sampler` module. This is configured in the `run_experiment_lite.py` script:

```mermaid
flowchart TD
    subgraph "Parallel Sampling Setup"
        run_exp["run_experiment_lite.py"]
        n_parallel["--n_parallel argument"]
        initialize["parallel_sampler.initialize()"]
        set_seed["parallel_sampler.set_seed()"]
        worker_pool["Singleton Pool of Workers"]
    end
    
    run_exp --> n_parallel
    n_parallel --> initialize
    initialize --> worker_pool
    n_parallel --> set_seed
```

When using TensorFlow, additional initialization is required to set up TensorFlow sessions for each worker:

```python
# Initialize TensorFlow in workers
singleton_pool.run_each(worker_init_tf)
# Initialize TensorFlow variables
singleton_pool.run_each(worker_init_tf_vars)
```

Sources: [scripts/run_experiment_lite.py:73-77](), [sandbox/rocky/tf/samplers/batch_sampler.py:7-22]()

## Special Considerations for Environment Types

Different environment types may require special handling during batch sampling. For instance, MuJoCo environments have specific initialization and cleanup procedures that the batch sampler needs to be aware of:

```python
# Reset MuJoCo environment
def reset(self, init_state=None):
    self.reset_mujoco(init_state)
    self.model.forward()
    self.current_com = self.model.data.com_subtree[0]
    self.dcom = np.zeros_like(self.current_com)
    return self.get_current_obs()
```

The batch sampler properly handles these environment-specific details, ensuring consistent behavior across different environment types.

Sources: [rllab/envs/mujoco/mujoco_env.py:126-132]()

## Summary

The batch sampling system in rllab provides a flexible and efficient mechanism for collecting samples from environments. It supports:

1. Standardized interfaces for different sampling strategies
2. Efficient processing of trajectories for policy optimization
3. Parallel sampling for improved throughput
4. Integration with various policy optimization algorithms
5. Support for different environment types and policy architectures

This system forms a core part of the reinforcement learning pipeline in rllab, connecting environment interaction with algorithm optimization.

---

# Page: Importance Sampling

# Importance Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/alexbeloi/examples/trpois_cartpole.py](contrib/alexbeloi/examples/trpois_cartpole.py)
- [contrib/alexbeloi/examples/vpgis_cartpole.py](contrib/alexbeloi/examples/vpgis_cartpole.py)
- [contrib/alexbeloi/is_sampler.py](contrib/alexbeloi/is_sampler.py)

</details>



## Purpose and Scope

This document describes the importance sampling functionality in rllab, which allows reinforcement learning algorithms to reuse past experience data more efficiently. Importance sampling is implemented as an alternative sampling strategy that can be integrated with various policy optimization algorithms. For information about the general sampling system, see [Batch Sampling](#3.4.1).

## Overview

Importance sampling (IS) is a variance reduction technique that enables more efficient sample reuse by reweighting rewards based on the likelihood ratio between the current policy and historical policies. In rllab, the `ISSampler` class implements this functionality by alternating between live sampling iterations and importance sampling iterations.

```mermaid
graph TD
    subgraph "Sampling Methods"
        BS["BatchSampler"]
        IS["ISSampler"]
        
        BS --> IS
    end
    
    subgraph "RL Algorithms"
        TRPO["TRPO"]
        VPG["VPG"]
        Other["Other BatchPolopt algorithms"]
    end
    
    IS --> TRPO
    IS --> VPG
    IS --> Other
    
    subgraph "Components"
        PH["Policy History"]
        ISW["IS Weighting"]
        VC["Variance Control"]
    end
    
    IS --> PH
    IS --> ISW
    IS --> VC
```

Diagram: ISSampler in rllab's Architecture

Sources: [contrib/alexbeloi/is_sampler.py:7-47]()

## ISSampler Class

The `ISSampler` class inherits from `BatchSampler` and provides functionality for interleaving live sampling with importance sampling iterations.

```mermaid
classDiagram
    class BatchSampler {
        +obtain_samples(itr)
    }
    
    class ISSampler {
        -_hist: list
        -_is_itr: int
        +n_backtrack: int
        +n_is_pretrain: int
        +skip_is_itrs: bool
        +hist_variance_penalty: float
        +max_is_ratio: float
        +ess_threshold: float
        +history: property
        +add_history(policy_distribution, paths)
        +get_history_list(n_past)
        +obtain_samples(itr)
        +obtain_is_samples(itr)
        +sample_isweighted_paths(policy, hist_policy_distribution, ...)
    }
    
    BatchSampler <|-- ISSampler
```

Diagram: ISSampler Class Structure

Sources: [contrib/alexbeloi/is_sampler.py:7-173]()

### Key Parameters

The `ISSampler` can be configured with the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `n_backtrack` | int or 'all' | Number of past policies to use for importance sampling |
| `n_is_pretrain` | int | Number of iterations to use importance sampling exclusively at the beginning |
| `init_is` | int | Whether to set initial iteration as an importance sampling iteration |
| `skip_is_itrs` | bool | Skip importance sampling iterations entirely (after pretrain) |
| `hist_variance_penalty` | float | Penalty applied to variance of historical policy |
| `max_is_ratio` | float | Maximum allowed importance sampling ratio |
| `ess_threshold` | float | Minimum effective sample size required |

Sources: [contrib/alexbeloi/is_sampler.py:12-47]()

## How Importance Sampling Works

The `ISSampler` alternates between collecting new samples using the standard sampling method and reusing historical samples through importance sampling.

```mermaid
flowchart TD
    Start["Iteration starts"] --> DecideMethod{"Importance sampling\niteration?"}
    
    DecideMethod -->|"Yes"| IS["Perform importance sampling"]
    DecideMethod -->|"No"| Live["Perform live sampling"]
    
    IS --> HistPolicy["Get historical policies\nand trajectories"]
    HistPolicy --> Reweight["Reweight trajectories\nusing IS ratio"]
    Reweight --> ThresholdCheck{"Check ESS threshold\nand max ratio"}
    ThresholdCheck --> Combine["Return sampled paths"]
    
    Live --> UpdateHistory["Add to history"]
    UpdateHistory --> Combine
    
    Combine --> ToggleFlag["Toggle IS iteration flag"]
    ToggleFlag --> End["End iteration"]
```

Diagram: Importance Sampling Process Flow

Sources: [contrib/alexbeloi/is_sampler.py:71-86](), [contrib/alexbeloi/is_sampler.py:89-109]()

### History Management

The `ISSampler` maintains a history of policy distributions and their corresponding sampled paths. This history is used during importance sampling iterations:

1. Each live sampling iteration stores the current policy distribution and collected paths
2. During IS iterations, samples are drawn from this history
3. The `n_backtrack` parameter controls how many past policies to sample from

Sources: [contrib/alexbeloi/is_sampler.py:49-69]()

### Importance Weight Calculation

The core of importance sampling is calculating the appropriate weights for historical samples based on the likelihood ratio between the current policy and the historical policy:

1. For each historical trajectory, the sampler computes:
   - Log-likelihood of actions under current policy
   - Log-likelihood of actions under historical policy
   - Importance sampling ratio as exp(current_loglike - historical_loglike)

2. This ratio is used to reweight the rewards in the trajectory

The formula for importance weight is:
```
is_ratio = exp(sum(loglike_current) - sum(loglike_historical))
```

Sources: [contrib/alexbeloi/is_sampler.py:111-166]()

## Variance Control Mechanisms

Importance sampling can introduce high variance, especially when the current policy is significantly different from historical policies. The `ISSampler` implements several mechanisms to control this variance:

### 1. Maximum IS Ratio

The `max_is_ratio` parameter caps the importance sampling ratio to prevent extremely large weights:

```python
if max_is_ratio > 0:
    is_ratio = min(is_ratio, max_is_ratio)
```

Sources: [contrib/alexbeloi/is_sampler.py:160-161]()

### 2. Historical Variance Penalty

The `hist_variance_penalty` parameter penalizes the variance of the historical policy by inflating its log standard deviation:

```python
if hist_variance_penalty > 0:
    hist_agent_infos['log_std'] += log(1.0 + hist_variance_penalty)
```

Sources: [contrib/alexbeloi/is_sampler.py:150-151]()

### 3. Effective Sample Size Thresholding

The `ess_threshold` parameter ensures that importance sampling only occurs when the effective sample size (ESS) is above a minimum threshold:

```python
if ess_threshold:
    if kong_ess(is_weights) < ess_threshold:
        return []
```

Where the Kong ESS formula is:
```python
def kong_ess(weights):
    return len(weights)/(1+var(weights))
```

Sources: [contrib/alexbeloi/is_sampler.py:168-175]()

## Usage Examples

The `ISSampler` can be used with various policy optimization algorithms by specifying it as the sampler class.

### Example with TRPO

```python
algo = TRPO(
    env=env,
    policy=policy,
    baseline=baseline,
    batch_size=4000,
    max_path_length=100,
    n_itr=200,
    discount=0.99,
    step_size=0.01,
    sampler_cls=ISSampler,
    sampler_args=dict(n_backtrack=1),
    optimizer_args=optimizer_args
)
```

Sources: [contrib/alexbeloi/examples/trpois_cartpole.py:30-42]()

### Example with VPG

```python
algo = VPG(
    env=env,
    policy=policy,
    baseline=baseline,
    batch_size=4000,
    max_path_length=100,
    n_itr=40,
    discount=0.99,
    step_size=0.01,
    sampler_cls=ISSampler,
    sampler_args=dict(n_backtrack=1),
)
```

Sources: [contrib/alexbeloi/examples/vpgis_cartpole.py:23-35]()

## Integration with rllab

The following diagram shows how the `ISSampler` integrates with the rest of the rllab framework:

```mermaid
graph TD
    subgraph "Algorithm System"
        BatchPolopt["BatchPolopt Algorithm"]
        TRPO["TRPO"]
        VPG["VPG"]
        BatchPolopt --> TRPO
        BatchPolopt --> VPG
    end
    
    subgraph "Sampling System"
        BatchSampler["BatchSampler"]
        ISSampler["ISSampler"]
        BatchSampler --> ISSampler
    end
    
    subgraph "Policy System"
        Policy["Policy"]
        PolicyDist["Policy Distribution"]
        Policy --> PolicyDist
    end
    
    BatchPolopt -- "uses" --> BatchSampler
    BatchPolopt -- "configures" --> ISSampler
    ISSampler -- "gets actions from" --> Policy
    ISSampler -- "stores" --> PolicyDist
    
    ISSampler -- "calculates IS weights using" --> PolicyDist
    
    subgraph "Data Management"
        History["Policy History\n_hist"]
        Paths["Sampled Paths"]
    end
    
    ISSampler -- "maintains" --> History
    History -- "contains" --> Paths
    History -- "contains" --> PolicyDist
```

Diagram: Integration of ISSampler in rllab

Sources: [contrib/alexbeloi/is_sampler.py:7-173](), [contrib/alexbeloi/examples/trpois_cartpole.py:1-44](), [contrib/alexbeloi/examples/vpgis_cartpole.py:1-36]()

## Best Practices

When using the `ISSampler` in your reinforcement learning experiments, consider the following best practices:

1. **Set appropriate `n_backtrack`**: The number of past policies to use depends on your update frequency and how quickly your policy changes.

2. **Tune variance control parameters**: Adjust `hist_variance_penalty`, `max_is_ratio`, and `ess_threshold` based on the stability of your training.

3. **Alternate with live sampling**: While pretraining can be done with IS only, for general training, alternating between live and IS iterations often yields the best results.

4. **Monitor sample efficiency**: Track your effective sample size to ensure that importance sampling is actually providing benefit.

Sources: [contrib/alexbeloi/is_sampler.py:7-173]()

## Limitations

Importance sampling has some inherent limitations to be aware of:

1. **Diminishing returns with policy divergence**: As your current policy diverges from historical policies, the variance in importance weights increases, reducing the effectiveness of IS.

2. **Computational overhead**: Computing importance weights adds computational cost, especially with complex policies.

3. **Parameter sensitivity**: The effectiveness of IS can be sensitive to the choice of variance control parameters.

Sources: [contrib/alexbeloi/is_sampler.py:148-171]()

---

# Page: Running Experiments

# Running Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user/experiments.rst](docs/user/experiments.rst)
- [docs/user/gym_integration.rst](docs/user/gym_integration.rst)
- [examples/cluster_gym_mujoco_demo.py](examples/cluster_gym_mujoco_demo.py)
- [rllab/config.py](rllab/config.py)
- [rllab/misc/instrument.py](rllab/misc/instrument.py)
- [tests/test_instrument.py](tests/test_instrument.py)

</details>



This document explains how to configure and run reinforcement learning experiments using rllab's experiment system. It covers both basic local execution and more advanced features like hyperparameter sweeping, distributed computation, and experiment logging. For information about specific algorithms, see [Algorithm System](#3.3).

## Experiment Workflow

The rllab experiment system provides a unified interface for running experiments locally or on remote computing resources. At its core, the system follows this workflow:

```mermaid
graph TD
    subgraph "Experiment Setup"
        ED["Environment Definition"] --> PD["Policy Definition"]
        PD --> BD["Baseline Definition"]
        BD --> AD["Algorithm Definition"]
        AD --> EC["Experiment Configuration"]
    end
    
    subgraph "Execution Options"
        EC --> LR["Local Runner"]
        EC --> DR["Docker Runner"]
        EC --> ER["EC2 Runner"]
        EC --> KR["Kubernetes Runner"]
    end
    
    subgraph "Results & Analysis"
        LR --> LS["Local Storage"]
        DR --> LS
        ER --> S3["S3 Storage"]
        KR --> S3
        LS --> VIS["Visualization"]
        S3 --> VIS
    end
```

Sources: [docs/user/experiments.rst:8-96](docs/user/experiments.rst:8-96)

## Basic Experiment Structure

rllab supports two main modes for running experiments:

1. **Regular mode**: Direct execution of experiment code
2. **Pickled mode**: Serialized experiment execution with more configuration options

### Regular Mode Example

In regular mode, you directly instantiate and run algorithm objects. This is straightforward but lacks support for distributed execution and other advanced features.

Sources: [docs/user/experiments.rst:8-98](docs/user/experiments.rst:8-98)

### Pickled Mode Example

The recommended way to run experiments is using "pickled" mode via the `run_experiment_lite` function. This approach separates configuration from execution and enables more advanced features.

The basic structure involves:
1. Defining a `run_task` function containing experiment logic
2. Calling `run_experiment_lite` with this function and execution parameters

```mermaid
graph TD
    subgraph "Pickled Experiment Flow"
        RT["run_task() function"] --> REL["run_experiment_lite()"]
        REL --> SER["Serialize Experiment"]
        SER --> MOD["Select Execution Mode"]
        MOD --> EXEC["Execute Experiment"]
        EXEC --> LOG["Log Results"]
    end
```

Sources: [docs/user/experiments.rst:99-156](docs/user/experiments.rst:99-156), [rllab/misc/instrument.py:338-602](rllab/misc/instrument.py:338-602)

## Using run_experiment_lite

The main entry point for running experiments is the `run_experiment_lite` function in [rllab/misc/instrument.py](rllab/misc/instrument.py).

### Key Parameters

- `stub_method_call`: The method or function to execute
- `batch_tasks`: For batch processing of multiple experiments
- `exp_prefix`: Prefix for experiment name (used in logging)
- `exp_name`: Specific name for the experiment
- `mode`: Execution mode (`local`, `local_docker`, `ec2`, or `lab_kube`)
- `use_gpu`: Whether to use GPU for computation
- `n_parallel`: Number of parallel workers for sampling
- `snapshot_mode`: When to save snapshots (`last`, `all`, `gap`, or `none`)
- `seed`: Random seed for reproducibility
- `variant`: Dictionary of experiment parameters

### Execution Modes

The system supports several execution modes:

| Mode | Description | Use Case |
|------|-------------|----------|
| `local` | Runs locally on your machine | Development, small experiments |
| `local_docker` | Runs in a Docker container locally | Isolating dependencies |
| `ec2` | Runs on Amazon EC2 instances | Large-scale experiments |
| `lab_kube` | Runs on Kubernetes cluster | Distributed computing environments |

Sources: [rllab/misc/instrument.py:338-602](rllab/misc/instrument.py:338-602)

## Hyperparameter Sweeps with VariantGenerator

For systematic exploration of hyperparameters, rllab provides the `VariantGenerator` class. This tool helps generate experiment variants with different parameter combinations.

### Basic Usage

```mermaid
graph LR
    subgraph "VariantGenerator Workflow"
        VG["VariantGenerator()"] --> ADD["Add Parameters"]
        ADD --> GV["Generate Variants"]
        GV --> RUN["Run Experiments"]
    end
```

The VariantGenerator can be used in two ways:

1. **Method-Based**: Add parameters directly with the `add` method
2. **Class-Based**: Create a subclass with `@variant` decorated methods

### Parameter Dependencies

VariantGenerator supports dependencies between parameters by defining parameters as functions of other parameters. This is useful when certain parameter combinations only make sense in specific contexts.

Sources: [rllab/misc/instrument.py:164-287](rllab/misc/instrument.py:164-287), [examples/cluster_gym_mujoco_demo.py:10-52](examples/cluster_gym_mujoco_demo.py:10-52)

## Example: Hyperparameter Sweep

Here's how to use VariantGenerator for a hyperparameter sweep:

```mermaid
graph TD
    subgraph "Hyperparameter Sweep Example"
        VGC["Define VariantGenerator Class"] --> SS["Specify Step Sizes"]
        SS --> SSEEDs["Specify Seeds"] 
        SSEEDs --> GV["Generate Variants"]
        GV --> LP["Loop Through Variants"]
        LP --> REL["Call run_experiment_lite"]
    end
```

The example in [examples/cluster_gym_mujoco_demo.py](examples/cluster_gym_mujoco_demo.py) demonstrates:
1. Creating a subclass of VariantGenerator
2. Defining parameters as decorated methods
3. Generating variants
4. Running experiments with different parameters

Sources: [examples/cluster_gym_mujoco_demo.py:1-72](examples/cluster_gym_mujoco_demo.py:1-72)

## Distributed Execution

rllab supports running experiments on cloud infrastructure, which is particularly valuable for large-scale experiments.

### EC2 Execution

When using `mode="ec2"`, experiments are executed on Amazon EC2 instances. The system handles:
- Instance creation
- Code synchronization
- Experiment execution
- Result synchronization to S3
- Instance termination (optional)

```mermaid
graph TD
    subgraph "EC2 Execution Flow"
        REL["run_experiment_lite()"] --> SYNC["Sync Code to S3"]
        SYNC --> LAUNCH["Launch EC2 Instance"]
        LAUNCH --> SETUP["Setup Environment"]
        SETUP --> RUN["Run Experiment"]
        RUN --> LOGS["Sync Logs to S3"]
        LOGS --> TERM["Terminate Instance"]
    end
```

Configuration parameters for EC2 are specified in `rllab/config.py` and can be overridden in your local `config_personal.py`.

Sources: [rllab/misc/instrument.py:743-921](rllab/misc/instrument.py:743-921), [rllab/config.py:20-48](rllab/config.py:20-48)

### Docker and Kubernetes

rllab also supports execution in Docker containers (locally or remotely) and on Kubernetes clusters. These modes provide isolated environments with controlled dependencies.

Sources: [rllab/misc/instrument.py:668-735](rllab/misc/instrument.py:668-735), [rllab/misc/instrument.py:548-602](rllab/misc/instrument.py:548-602)

## Logging and Result Management

Experiment results are saved according to the configuration:

1. **Local Mode**: Results are saved to a local directory specified by `log_dir`
2. **EC2/Kubernetes Mode**: Results are synced to S3 specified by `AWS_S3_PATH`

The system can be configured to sync logs periodically during execution and/or upon termination, which is useful for monitoring long-running experiments.

### Snapshot Management

The `snapshot_mode` parameter controls when experiment snapshots are saved:
- `last`: Save only the final state
- `all`: Save after each iteration
- `gap`: Save at specific intervals
- `none`: Don't save snapshots

Sources: [rllab/misc/instrument.py:461-476](rllab/misc/instrument.py:461-476), [rllab/misc/instrument.py:835-892](rllab/misc/instrument.py:835-892)

## OpenAI Gym Integration

rllab provides seamless integration with OpenAI Gym environments. You can use the `GymEnv` wrapper to run rllab algorithms on Gym environments and submit results to the Gym leaderboard.

Sources: [docs/user/gym_integration.rst:1-93](docs/user/gym_integration.rst:1-93)

## Example Workflow: From Definition to Execution

This diagram illustrates the complete workflow from defining an experiment to execution and result collection:

```mermaid
graph TD
    subgraph "Complete Experiment Workflow"
        ENV["Define Environment"] --> POL["Define Policy"]
        POL --> BASE["Define Baseline"]
        BASE --> ALGO["Define Algorithm"]
        
        ALGO --> TASK["Create run_task() Function"]
        
        VG["Create VariantGenerator"] --> ADD["Add Parameter Variants"]
        ADD --> VAR["Generate Variants"]
        
        TASK --> REL["Call run_experiment_lite()"]
        VAR --> REL
        
        REL --> MODE{"Select Mode"}
        MODE -->|"local"| LOCAL["Execute Locally"]
        MODE -->|"ec2"| EC2["Execute on EC2"]
        MODE -->|"docker"| DOCKER["Execute in Docker"]
        MODE -->|"kube"| KUBE["Execute on Kubernetes"]
        
        LOCAL --> RESULT["Collect Results"]
        EC2 --> RESULT
        DOCKER --> RESULT
        KUBE --> RESULT
    end
```

Sources: [docs/user/experiments.rst:99-156](docs/user/experiments.rst:99-156), [rllab/misc/instrument.py:338-602](rllab/misc/instrument.py:338-602)

---

# Page: Experiment Instrumentation

# Experiment Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cluster_gym_mujoco_demo.py](examples/cluster_gym_mujoco_demo.py)
- [rllab/config.py](rllab/config.py)
- [rllab/misc/instrument.py](rllab/misc/instrument.py)
- [tests/test_instrument.py](tests/test_instrument.py)

</details>



## Purpose and Scope

This document describes the experiment instrumentation system in rllab, which provides tools for configuring, executing, and monitoring reinforcement learning experiments across different computing environments. The system handles parameter variation for hyperparameter sweeps, serialization of experiment configurations, and execution in various environments (local, Docker, EC2, Kubernetes).

For information about running specific experiments, see [Running Experiments](#4). For details on generating experiment variants for hyperparameter tuning, see [Variant Generation](#4.2). For information about executing experiments across multiple machines, see [Distributed Execution](#4.3).

## System Architecture

The experiment instrumentation system in rllab consists of several key components that work together to provide a flexible and powerful framework for running reinforcement learning experiments.

### Experiment Instrumentation Architecture

```mermaid
graph TD
    subgraph "Parameter Generation"
        VG["VariantGenerator"]
        VAR["Experiment Variants"]
        VG --> VAR
    end

    subgraph "Method Serialization"
        STUB["Stub System"]
        SER["Serialized Methods"]
        STUB --> SER
    end

    subgraph "Experiment Execution"
        REL["run_experiment_lite"]
        LOCAL["Local Execution"]
        DOCKER["Docker Execution"]
        EC2["EC2 Execution"]
        KUBE["Kubernetes Execution"]
        
        REL --> LOCAL
        REL --> DOCKER
        REL --> EC2
        REL --> KUBE
    end

    VAR --> REL
    SER --> REL

    EC2 --> S3["AWS S3"]
    KUBE --> S3
```

Sources: [rllab/misc/instrument.py:163-287](), [rllab/misc/instrument.py:338-602]()

## Experiment Configuration and Execution

### Experiment Execution Flow

```mermaid
graph TD
    VG["VariantGenerator"] --> VARS["Experiment Variants"]
    VARS --> REL["run_experiment_lite"]
    FUNC["Task Function"] --> REL
    
    REL --> MODE{"Execution Mode"}
    
    MODE -- "local" --> LOCAL["Local Execution"]
    MODE -- "local_docker" --> DOCKER["Docker Execution"]
    MODE -- "ec2" --> S3_1["Sync Code to S3"]
    MODE -- "lab_kube" --> S3_2["Sync Code to S3"]
    
    S3_1 --> EC2["Launch EC2 Instance"]
    S3_2 --> KUBE["Create Kubernetes Pod"]
    
    EC2 --> EC2_EXEC["Execute on EC2"]
    KUBE --> KUBE_EXEC["Execute on Kubernetes"]
    
    EC2_EXEC --> S3_3["Sync Logs to S3"]
    KUBE_EXEC --> S3_4["Sync Logs to S3"]
```

Sources: [rllab/misc/instrument.py:338-602](), [rllab/misc/instrument.py:742-926](), [rllab/misc/instrument.py:1139-1201]()

## Key Components

### VariantGenerator

The `VariantGenerator` class allows users to define parameter variations for hyperparameter tuning. It supports both explicit parameter values and functions that compute parameter values based on other parameters.

#### Usage Patterns

There are two ways to use `VariantGenerator`:

1. Using the `add` method to define parameters and their values:
   ```python
   vg = VariantGenerator()
   vg.add("learning_rate", [0.01, 0.05, 0.1])
   vg.add("batch_size", [32, 64, 128])
   variants = vg.variants()
   ```

2. Using a subclass with the `@variant` decorator:
   ```python
   class MyVariantGenerator(VariantGenerator):
       @variant
       def learning_rate(self):
           return [0.01, 0.05, 0.1]
       
       @variant
       def batch_size(self):
           return [32, 64, 128]
   
   variants = MyVariantGenerator().variants()
   ```

#### Parameter Dependencies

The `VariantGenerator` supports parameter dependencies, allowing one parameter's values to depend on the values of another parameter:

```python
vg = VariantGenerator()
vg.add("param1", [1, 2, 3])
vg.add("param2", lambda param1: [param1 + 1, param1 + 2])
```

This will generate variants where `param2` depends on the value of `param1`.

#### VariantGenerator Component Structure

```mermaid
graph TD
    subgraph "VariantGenerator"
        ADD["add() Method"]
        DEC["@variant Decorator"]
        IVAR["ivariants() Method"]
        VAR["variants() Method"]
        
        ADD --> PARAM["Parameter Definitions"]
        DEC --> PARAM
        PARAM --> IVAR
        IVAR --> VAR
    end
    
    VAR --> COMB["Parameter Combinations"]
```

Sources: [rllab/misc/instrument.py:164-287](), [rllab/misc/instrument.py:279-287](), [tests/test_instrument.py:42-70]()

### Stub System

The stub system is used for serializing method calls so they can be executed in different environments. It replaces classes with stub versions that capture method calls instead of executing them immediately.

#### Stub System Class Hierarchy

```mermaid
graph TD
    SB["StubBase"] --> SA["StubAttr"]
    SB --> SMC["StubMethodCall"]
    SB --> SC["StubClass"]
    SC --> SO["StubObject"]
    
    subgraph "Serialization Process"
        SMC --> PKL["Pickle Serialization"]
        PKL --> B64["Base64 Encoding"]
        B64 --> SER["Serialized Method Call"]
    end
```

Sources: [rllab/misc/instrument.py:30-162](), [rllab/misc/instrument.py:290-297]()

The stub system works by replacing class definitions with `StubClass` instances. When methods are called on these stub objects, the calls are captured as `StubMethodCall` instances rather than being executed. These can then be serialized and sent to remote environments for execution.

### run_experiment_lite Function

The `run_experiment_lite` function is the main entry point for running experiments. It handles:

1. Serializing experiment configurations
2. Executing experiments in different environments
3. Syncing code and logs for remote execution
4. Managing experiment snapshots

#### Parameters

| Parameter | Description |
|-----------|-------------|
| `stub_method_call` | A stubbed method call to execute |
| `batch_tasks` | List of task configurations for batch execution |
| `exp_prefix` | Name prefix for experiments |
| `exp_name` | Name of the experiment |
| `log_dir` | Directory for storing logs |
| `mode` | Execution mode: "local", "local_docker", "ec2", "lab_kube" |
| `docker_image` | Docker image for container execution |
| `use_gpu` | Whether to use GPU for execution |
| `sync_s3_pkl` | Whether to sync pkl files during execution |
| `sync_s3_png` | Whether to sync png files during execution |
| `sync_s3_log` | Whether to sync log files during execution |
| `terminate_machine` | Whether to terminate EC2 instances after execution |

Sources: [rllab/misc/instrument.py:338-602]()

## Execution Modes

### Local Execution

Local execution runs the experiment directly on the local machine:

```python
run_experiment_lite(
    stub_method_call=task_function,
    exp_prefix="my_experiment",
    mode="local",
    variant=variant
)
```

The system constructs a command that executes the experiment using the local Python interpreter.

Sources: [rllab/misc/instrument.py:477-498](), [rllab/misc/instrument.py:642-665]()

### Docker Execution

Docker execution runs the experiment in a Docker container:

```python
run_experiment_lite(
    stub_method_call=task_function,
    exp_prefix="my_experiment",
    mode="local_docker",
    docker_image="my_docker_image",
    variant=variant
)
```

The system creates a Docker container with appropriate volume mappings and executes the experiment inside the container.

Sources: [rllab/misc/instrument.py:499-527](), [rllab/misc/instrument.py:668-735]()

### EC2 Execution

EC2 execution launches an EC2 instance on AWS and runs the experiment there:

```python
run_experiment_lite(
    stub_method_call=task_function,
    exp_prefix="my_experiment",
    mode="ec2",
    docker_image="my_docker_image",
    variant=variant
)
```

The system:
1. Syncs the code to S3
2. Launches an EC2 instance
3. Downloads the code from S3 to the instance
4. Executes the experiment inside a Docker container
5. Syncs logs back to S3

Sources: [rllab/misc/instrument.py:528-547](), [rllab/misc/instrument.py:742-926]()

### Kubernetes Execution

Kubernetes execution creates a pod on a Kubernetes cluster and runs the experiment there:

```python
run_experiment_lite(
    stub_method_call=task_function,
    exp_prefix="my_experiment",
    mode="lab_kube",
    docker_image="my_docker_image",
    variant=variant
)
```

The system:
1. Syncs the code to S3
2. Creates a Kubernetes pod definition
3. Submits the pod to the Kubernetes cluster
4. The pod downloads code from S3 and executes the experiment
5. Logs are synced back to S3

Sources: [rllab/misc/instrument.py:548-602](), [rllab/misc/instrument.py:1139-1201]()

## Code Synchronization

For remote execution modes (EC2, Kubernetes), the system syncs code from the local machine to S3, and then from S3 to the remote machine:

```mermaid
graph LR
    LOCAL["Local Machine"] -- "s3_sync_code()" --> S3["AWS S3"]
    S3 -- "Download" --> REMOTE["Remote Machine"]
```

Sources: [rllab/misc/instrument.py:1032-1123]()

### Fast Code Sync

The system supports a "fast code sync" mode, which tars the code directory and uploads it as a single file:

```python
# In config.py
FAST_CODE_SYNC = True
FAST_CODE_SYNC_IGNORES = [".git", "data", ".pods"]
```

Sources: [rllab/config.py:55-57](), [rllab/misc/instrument.py:1039-1084]()

## Example Usage

Here's a complete example of using the experiment instrumentation system:

```python
from rllab.misc.instrument import run_experiment_lite, VariantGenerator

# Define parameter variations
vg = VariantGenerator()
vg.add("learning_rate", [0.01, 0.05, 0.1])
vg.add("batch_size", [32, 64, 128])
variants = vg.variants()

# Define experiment function
def run_task(variant):
    learning_rate = variant["learning_rate"]
    batch_size = variant["batch_size"]
    # Run experiment with these parameters...

# Run experiments for each variant
for variant in variants:
    run_experiment_lite(
        run_task,
        exp_prefix="my_experiment",
        n_parallel=1,
        snapshot_mode="last",
        variant=variant,
        mode="local",  # Or "ec2", "local_docker", "lab_kube"
    )
```

Sources: [examples/cluster_gym_mujoco_demo.py:1-72]()

## Configuration

The experiment instrumentation system uses configuration settings from `config.py`. Key settings include:

| Setting | Description |
|---------|-------------|
| `LOG_DIR` | Directory for storing logs |
| `DOCKER_IMAGE` | Default Docker image for container execution |
| `AWS_S3_PATH` | S3 path for storing code and logs |
| `AWS_REGION_NAME` | AWS region for EC2 instances |
| `FAST_CODE_SYNC` | Whether to use fast code sync |
| `FAST_CODE_SYNC_IGNORES` | Files/directories to ignore in fast code sync |

Sources: [rllab/config.py:1-89]()

## Summary

The experiment instrumentation system in rllab provides a flexible and powerful framework for running reinforcement learning experiments across different computing environments. It handles parameter variation, serialization, execution, and log management, making it easy to run large-scale experiments and hyperparameter sweeps.

---

# Page: Variant Generation

# Variant Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cluster_gym_mujoco_demo.py](examples/cluster_gym_mujoco_demo.py)
- [rllab/config.py](rllab/config.py)
- [rllab/misc/instrument.py](rllab/misc/instrument.py)
- [tests/test_instrument.py](tests/test_instrument.py)

</details>



## Purpose and Overview

This document describes the variant generation system in rllab, which enables automated hyperparameter exploration through efficient generation of experiment variations. The variant generation system allows researchers to specify hyperparameter search spaces and their dependencies, then automatically handles experiment batch runs across these parameter combinations. For information about actually running the generated experiment variants, see [Running Experiments](#4) and [Distributed Execution](#4.3).

## Core Components

The variant generation system consists of two primary components:

1. The `VariantGenerator` class - for creating and managing parameter variations
2. The `variant` decorator - for class-based variant definition

These components work together to define experiment parameter spaces and efficiently generate all combinations of parameters for hyperparameter studies.

```mermaid
graph TD
    subgraph "Variant Generation System"
        VG["VariantGenerator"]
        VD["@variant decorator"]
        VI["variant_dict()"]
        VS["variants()"]
        IV["ivariants()"]
        
        VG --> VI
        VG --> VS
        VS --> IV
        VD --> VG
    end
    
    subgraph "Experiment System"
        REL["run_experiment_lite()"]
        VC["variant parameter"]
    end
    
    VG --> VC
    VC --> REL
```

Sources: [rllab/misc/instrument.py:173-277](), [rllab/misc/instrument.py:279-287](), [rllab/misc/instrument.py:338-602]()

## Using VariantGenerator

The `VariantGenerator` class offers a flexible way to define parameter spaces for experimentation. It supports both direct parameter addition and dependency-based parameter generation.

### Basic Usage Pattern

```mermaid
sequenceDiagram
    participant User
    participant VG as "VariantGenerator"
    participant REL as "run_experiment_lite"
    
    User->>VG: Create instance
    User->>VG: Add parameters via add() method
    User->>VG: Call variants() to get all combinations
    VG-->>User: List of parameter dictionaries 
    User->>REL: Pass variants to experiment runner
```

Sources: [rllab/misc/instrument.py:173-277]()

### Key Methods

The `VariantGenerator` class provides several important methods:

| Method | Purpose |
|--------|---------|
| `add(key, vals, **kwargs)` | Add a parameter with possible values |
| `variants(randomized=False)` | Get all parameter combinations as dictionaries |
| `ivariants()` | Internal generator for creating variants |
| `variant_dict(variant)` | Create a VariantDict from a variant |
| `to_name_suffix(variant)` | Generate name suffix from a variant |

Sources: [rllab/misc/instrument.py:173-277]()

### Direct Parameter Addition

The simplest way to define variants is through direct parameter addition:

```python
vg = VariantGenerator()
vg.add("learning_rate", [0.01, 0.001, 0.0001])
vg.add("batch_size", [32, 64, 128])
variants = vg.variants()  # Generates 9 variants (3×3)
```

Sources: [rllab/misc/instrument.py:173-277](), [tests/test_instrument.py:43-50]()

### Parameter Dependencies

A powerful feature of `VariantGenerator` is the ability to define dependencies between parameters. This allows certain parameter values to be determined by the values of other parameters:

```python
vg = VariantGenerator()
vg.add("optimizer", ["adam", "sgd"])
vg.add("learning_rate", lambda optimizer: [0.001, 0.0001] if optimizer == "adam" else [0.01, 0.001])
variants = vg.variants()  # Generates 4 variants with appropriate learning rates
```

The system automatically resolves dependencies using topological sorting to ensure parameters are generated in the correct order.

Sources: [rllab/misc/instrument.py:173-277](), [rllab/misc/instrument.py:224-268](), [tests/test_instrument.py:48-49]()

## Class-Based Variant Definition

The `variant` decorator provides an alternative, class-based approach to defining parameter spaces:

```mermaid
classDiagram
    class CustomVariantGenerator {
        +variants()
        +variant_dict()
        +ivariants()
    }
    
    class VariantGenerator {
        +add(key, vals, **kwargs)
        +variants(randomized)
        +variant_dict(variant)
        +ivariants()
        +to_name_suffix(variant)
        -_populate_variants()
        -_variants
        -_hidden_keys
    }
    
    CustomVariantGenerator --|> VariantGenerator : inherits
    
    class "Decorated Methods" {
        +@variant learning_rate()
        +@variant batch_size()
        +@variant optimizer()
    }
    
    CustomVariantGenerator --> "Decorated Methods" : contains
```

Sources: [rllab/misc/instrument.py:279-287](), [rllab/misc/instrument.py:200-206](), [tests/test_instrument.py:51-70]()

To use this approach:

1. Create a class that inherits from `VariantGenerator`
2. Define methods decorated with `@variant`
3. Each method should return or yield parameter values
4. Methods can accept other parameter names as arguments to create dependencies

Example:

```python
class VG(VariantGenerator):
    @variant
    def learning_rate(self):
        return [0.01, 0.001, 0.0001]
    
    @variant
    def batch_size(self):
        yield 32
        yield 64
        yield 128
        
    @variant(hide=True)  # Hide this parameter in experiment names
    def seed(self):
        return [1, 2, 3, 4, 5]
```

Sources: [rllab/misc/instrument.py:279-287](), [examples/cluster_gym_mujoco_demo.py:13-21]()

## Internal Implementation

The variant generation system uses several key mechanisms to efficiently generate parameter combinations:

### Topological Sort for Dependencies

When parameters depend on each other, the system uses a topological sort to determine the order in which parameters should be generated:

```mermaid
graph TD
    subgraph "Dependency Resolution"
        collect["Collect dependencies"]
        topo["Topological sort"]
        gen["Generate values in sorted order"]
        
        collect --> topo
        topo --> gen
    end
    
    subgraph "Parameter Value Generation"
        first["Generate first param values"]
        next["Generate next param values"]
        combine["Combine all variants"]
        
        first --> next
        next --> combine
    end
    
    gen --> first
```

Sources: [rllab/misc/instrument.py:224-252](), [rllab/misc/instrument.py:254-276]()

### Parameter Value Generation

For each parameter in the sorted order:

1. Generate all variants of previously processed parameters
2. For each existing variant:
   - If the current parameter is a function, call it with values from the existing variant
   - Otherwise, use the static list of values
   - Combine the existing variant with each new parameter value

Sources: [rllab/misc/instrument.py:254-276]()

## Integration with Experiment System

The variant generation system integrates with the experiment running system through the `run_experiment_lite` function:

```mermaid
graph TD
    subgraph "Variant Generation"
        VG["VariantGenerator"]
        variants["variants()"]
        variant_dicts["List of variant dictionaries"]
        
        VG --> variants
        variants --> variant_dicts
    end
    
    subgraph "Experiment System"
        REL["run_experiment_lite()"]
        task["task function"]
        batch_tasks["batch_tasks"]
        
        task --> REL
        batch_tasks --> REL
    end
    
    variant_dicts --> |"variant=..."| REL
    variant_dicts --> |"for each variant"| task
```

Sources: [rllab/misc/instrument.py:338-602](), [examples/cluster_gym_mujoco_demo.py:52-72]()

When a variant is passed to `run_experiment_lite`:

1. The variant is serialized and included in the experiment task
2. When the experiment runs, the variant is unpacked and passed to the task function
3. The experiment name can include parameter values from the variant for easy identification

## Practical Example

A complete example of using the variant generation system with experiments:

```python
# Define variant generator
class VG(VariantGenerator):
    @variant
    def learning_rate(self):
        return [0.01, 0.001]
    
    @variant
    def batch_size(self):
        return [64, 128]
    
    @variant
    def seed(self):
        return [1, 2, 3]

# Define experiment task function
def run_task(variant):
    learning_rate = variant['learning_rate']
    batch_size = variant['batch_size']
    seed = variant['seed']
    
    # Set up and run experiment with these parameters
    # ...

# Generate variants and run experiments
variants = VG().variants()
for variant in variants:
    run_experiment_lite(
        run_task,
        exp_prefix="experiment_name",
        variant=variant,
        seed=variant['seed'],
        # Other experiment parameters...
    )
```

Sources: [examples/cluster_gym_mujoco_demo.py:13-72]()

## Performance Considerations

When generating a large number of variants, consider:

1. Use the `randomized=True` parameter with `variants()` to shuffle the order of experiments
2. Use the `hide=True` option in `add()` or with the `@variant` decorator to exclude parameters from experiment names
3. Use parameter dependencies to reduce the total number of variants by excluding invalid combinations

Sources: [rllab/misc/instrument.py:208-212](), [rllab/misc/instrument.py:217-222]()

## VariantDict

The system uses a special `VariantDict` class to manage variants, which extends the `AttrDict` class to support both dictionary-style and attribute-style access to parameters:

```python
# Both of these work
learning_rate = variant['learning_rate']
learning_rate = variant.learning_rate
```

The `VariantDict` also supports hiding certain parameters from being displayed or used in experiment names.

Sources: [rllab/misc/instrument.py:164-171]()

---

# Page: Distributed Execution

# Distributed Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/tester_Dockerfile](docker/tester_Dockerfile)
- [docs/user/cluster.rst](docs/user/cluster.rst)
- [docs/user/cluster_1.png](docs/user/cluster_1.png)
- [docs/user/cluster_2.png](docs/user/cluster_2.png)
- [docs/user/cluster_3.png](docs/user/cluster_3.png)
- [examples/cluster_gym_mujoco_demo.py](examples/cluster_gym_mujoco_demo.py)
- [rllab/config.py](rllab/config.py)
- [rllab/misc/instrument.py](rllab/misc/instrument.py)
- [tests/test_instrument.py](tests/test_instrument.py)

</details>



This page documents rllab's distributed execution capabilities, which allow running reinforcement learning experiments across various computing platforms, from local machines to cloud resources like AWS EC2 and Kubernetes. These distributed execution features enable faster experimentation, efficient hyperparameter tuning, and scaling to larger experiments.

For information on experiment instrumentation and variant generation, see [Experiment Instrumentation](#4.1) and [Variant Generation](#4.2).

## Architecture

The distributed execution system is built around the `run_experiment_lite` function in `instrument.py`, which provides a unified interface for different execution environments. The system also includes components for variant generation, configuration, and data synchronization.

### Distributed Execution Architecture

```mermaid
graph TD
    subgraph "Distributed Execution System"
        RunExp["run_experiment_lite()"]
        Modes["Execution Modes"]
        LocalM["Local Mode<br>to_local_command()"]
        DockerM["Docker Mode<br>to_docker_command()"]
        EC2M["EC2 Mode<br>launch_ec2()"]
        KubeM["Kubernetes Mode<br>to_lab_kube_pod()"]
        Config["Configuration<br>config.py"]
        Sync["Data Synchronization<br>s3_sync_code()"]
        VariantGen["Variant Generation<br>VariantGenerator"]
    end

    RunExp --> Modes
    Modes --> LocalM
    Modes --> DockerM
    Modes --> EC2M
    Modes --> KubeM
    RunExp --> Config
    RunExp --> Sync
    RunExp --> VariantGen
```

Sources: [rllab/misc/instrument.py:338-602]()

## Execution Modes

rllab supports four execution modes for running experiments:

### Local Execution

Runs the experiment directly on the local machine. The `to_local_command` function converts the experiment parameters to a shell command that is executed locally.

Sources: [rllab/misc/instrument.py:477-498](), [rllab/misc/instrument.py:642-665]()

### Docker Execution

Runs the experiment in a Docker container on the local machine. The `to_docker_command` function converts the experiment parameters to a Docker command and executes it.

Sources: [rllab/misc/instrument.py:499-527](), [rllab/misc/instrument.py:668-735](), [docker/tester_Dockerfile]()

### EC2 Execution

Runs the experiment on an AWS EC2 instance. The `launch_ec2` function handles creating EC2 instances and running the experiment on them. This mode is particularly useful for running multiple experiments in parallel or for long-running experiments.

Sources: [rllab/misc/instrument.py:528-547](), [rllab/misc/instrument.py:743-923](), [docs/user/cluster.rst]()

### Kubernetes Execution

Runs the experiment on a Kubernetes cluster. The `to_lab_kube_pod` function creates a Kubernetes pod configuration for running the experiment.

Sources: [rllab/misc/instrument.py:548-602]()

## Configuration

rllab's distributed execution system is configured through parameters in `config.py`:

| Parameter | Description |
|-----------|-------------|
| `DOCKER_IMAGE` | Docker image for container-based execution |
| `AWS_S3_PATH` | S3 path for storing experiment results |
| `AWS_CODE_SYNC_S3_PATH` | S3 path for syncing code |
| `AWS_INSTANCE_TYPE` | EC2 instance type to use |
| `AWS_SPOT` | Whether to use spot instances |
| `AWS_SPOT_PRICE` | Maximum price for spot instances |
| `DOCKER_CODE_DIR` | Directory in Docker container for code |
| `DOCKER_LOG_DIR` | Directory in Docker container for logs |

Sources: [rllab/config.py:10-69]()

## Running Distributed Experiments

### Execution Flow

```mermaid
graph LR
    subgraph "Experiment Execution Flow"
        DefTask["Define Task<br>and Algorithm"]
        DefVar["Generate Variants<br>VariantGenerator"]
        RunExp["Run Experiment<br>run_experiment_lite()"]
        ExecTask["Execute Task<br>on Target Platform"]
        SyncRes["Sync Results<br>to S3/Local"]
    end

    DefTask --> DefVar
    DefVar --> RunExp
    RunExp --> ExecTask
    ExecTask --> SyncRes
```

Sources: [rllab/misc/instrument.py:338-602](), [examples/cluster_gym_mujoco_demo.py]()

### Using run_experiment_lite

The `run_experiment_lite` function is the main entry point for running experiments in rllab. It provides a unified interface for different execution environments:

```python
run_experiment_lite(
    stub_method_call=your_experiment_function,  # The function to run
    exp_prefix="experiment_name",               # Prefix for the experiment
    mode="local",                               # Execution mode (local, local_docker, ec2, lab_kube)
    docker_image=None,                          # Docker image to use
    aws_config=None,                            # AWS configuration
    variant=None,                               # Experiment parameters
    use_gpu=False,                              # Whether to use GPU
    sync_s3_pkl=False,                          # Whether to sync pickle files with S3
    terminate_machine=True,                     # Whether to terminate the machine after completion
    periodic_sync=True,                         # Whether to sync files periodically
    periodic_sync_interval=15,                  # Interval for periodic syncing in seconds
)
```

The function accepts a single experiment function or a batch of tasks, and runs them in the specified execution environment.

Sources: [rllab/misc/instrument.py:338-602]()

### Variant Generation

The `VariantGenerator` class helps generate variants of experiment parameters for hyperparameter tuning:

```python
class VG(VariantGenerator):
    @variant
    def step_size(self):
        return [0.01, 0.05, 0.1]

    @variant
    def seed(self):
        return [1, 11, 21, 31, 41]

variants = VG().variants()
for v in variants:
    run_experiment_lite(
        run_task,
        exp_prefix="experiment",
        seed=v["seed"],
        variant=v,
        mode="ec2",
    )
```

This will run all combinations of the specified parameters (3 step sizes × 5 seeds = 15 experiments).

Sources: [rllab/misc/instrument.py:173-286](), [tests/test_instrument.py:42-71]()

## Data Synchronization

Experiment code and results are synchronized between local, S3, and remote environments:

### Data Synchronization Flow

```mermaid
graph TD
    subgraph "Data Synchronization"
        LocalCode["Local Code Repository<br>PROJECT_PATH"]
        S3Code["S3 Code Bucket<br>AWS_CODE_SYNC_S3_PATH"]
        RemoteCode["Remote Code Directory<br>DOCKER_CODE_DIR"]
        LocalResults["Local Results Directory<br>LOG_DIR"]
        S3Results["S3 Results Bucket<br>AWS_S3_PATH"]
        RemoteResults["Remote Results Directory<br>DOCKER_LOG_DIR"]
    end

    LocalCode -- "s3_sync_code()" --> S3Code
    S3Code -- "aws s3 cp" --> RemoteCode
    RemoteResults -- "aws s3 cp" --> S3Results
    S3Results -- "sync_s3.py" --> LocalResults
```

Sources: [rllab/misc/instrument.py:803-914]()

### Code Synchronization

Before running an experiment remotely, the code is synchronized to S3 using the `s3_sync_code` function. The remote machine then downloads the code from S3 using the AWS CLI.

### Results Synchronization

Experiment results are uploaded from the remote machine to S3 using the AWS CLI. If `periodic_sync` is enabled (default is `True`), results are synchronized periodically during execution using the command `aws s3 sync`. After the experiment completes, all results are synchronized to S3, and can be downloaded locally using the `sync_s3.py` script.

The synchronization parameters include:

- `sync_s3_pkl`: Whether to sync pickle files during execution (default: `False`)
- `sync_s3_png`: Whether to sync PNG files during execution (default: `False`)
- `sync_s3_log`: Whether to sync log files during execution (default: `False`)
- `sync_log_on_termination`: Whether to sync logs when the instance terminates (default: `True`)
- `periodic_sync`: Whether to periodically sync files (default: `True`)
- `periodic_sync_interval`: Time interval between syncs in seconds (default: `15`)

Sources: [rllab/misc/instrument.py:845-892]()

## Example

Here's a complete example of running an experiment on EC2 from `examples/cluster_gym_mujoco_demo.py`:

```python
from rllab.baselines.linear_feature_baseline import LinearFeatureBaseline
from rllab.envs.normalized_env import normalize
from sandbox.rocky.tf.envs.base import TfEnv
from sandbox.rocky.tf.policies.gaussian_mlp_policy import GaussianMLPPolicy
from sandbox.rocky.tf.algos.trpo import TRPO
from rllab.misc.instrument import run_experiment_lite, VariantGenerator, variant
from rllab.envs.gym_env import GymEnv

class VG(VariantGenerator):
    @variant
    def step_size(self):
        return [0.01, 0.05, 0.1]

    @variant
    def seed(self):
        return [1, 11, 21, 31, 41]

def run_task(vv):
    env = TfEnv(normalize(GymEnv('HalfCheetah-v1', record_video=False, record_log=False)))
    policy = GaussianMLPPolicy(
        env_spec=env.spec,
        hidden_sizes=(32, 32),
        name="policy"
    )
    baseline = LinearFeatureBaseline(env_spec=env.spec)
    algo = TRPO(
        env=env,
        policy=policy,
        baseline=baseline,
        batch_size=4000,
        max_path_length=100,
        n_itr=40,
        discount=0.99,
        step_size=vv["step_size"],
    )
    algo.train()

variants = VG().variants()

for v in variants:
    run_experiment_lite(
        run_task,
        exp_prefix="first_exp",
        n_parallel=1,
        snapshot_mode="last",
        seed=v["seed"],
        mode="ec2",
        variant=v,
    )
```

This will run 15 experiments (3 step sizes × 5 seeds) on EC2 instances, with results stored in S3.

Sources: [examples/cluster_gym_mujoco_demo.py]()

## Setting Up AWS for EC2 Execution

To use EC2 execution mode, you need to set up AWS credentials and configure other parameters:

1. Create an AWS account and obtain access keys
2. Configure environment variables in your `~/.bash_profile`:
   ```bash
   export AWS_ACCESS_KEY="(your access key)"
   export AWS_ACCESS_SECRET="(your access secret)"
   export RLLAB_S3_BUCKET="(bucket name for experiment data)"
   ```
3. Install the AWS CLI and configure it with your credentials
4. Run the setup script: `python scripts/setup_ec2_for_rllab.py`

Once the experiments are running (or finished), use `python scripts/sync_s3.py experiment-name` to download results.

Sources: [docs/user/cluster.rst:8-58]()

---

# Page: TensorFlow Integration

# TensorFlow Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sandbox/rocky/tf/__init__.py](sandbox/rocky/tf/__init__.py)
- [sandbox/rocky/tf/core/layers.py](sandbox/rocky/tf/core/layers.py)
- [sandbox/rocky/tf/policies/gaussian_gru_policy.py](sandbox/rocky/tf/policies/gaussian_gru_policy.py)
- [sandbox/rocky/tf/policies/gaussian_lstm_policy.py](sandbox/rocky/tf/policies/gaussian_lstm_policy.py)
- [sandbox/rocky/tf/spaces/box.py](sandbox/rocky/tf/spaces/box.py)
- [sandbox/rocky/tf/spaces/discrete.py](sandbox/rocky/tf/spaces/discrete.py)
- [sandbox/rocky/tf/spaces/product.py](sandbox/rocky/tf/spaces/product.py)

</details>



This document covers the TensorFlow implementation in rllab, which provides an alternative to the default Theano backend. It explains how to use TensorFlow for building policies, defining spaces, and implementing reinforcement learning algorithms within the rllab framework. For information about specific TensorFlow algorithms, see [TensorFlow Algorithms](#5.3).

## Overview

rllab supports TensorFlow as an alternative backend for implementing reinforcement learning algorithms and policies. This integration lives in the `sandbox/rocky/tf` directory and provides TensorFlow-specific implementations of core rllab components.

```mermaid
graph TD
    subgraph "rllab Core"
        ENV["Environment System"]
        ALG["Algorithm System"]
        POL["Policy System"]
        SMP["Sampling System"]
    end
    
    subgraph "TensorFlow Integration"
        TF_SPACES["TF Spaces"]
        TF_POL["TF Policies"]
        TF_LAYERS["TF Layers"]
        TF_NET["TF Networks"]
        TF_DIST["TF Distributions"]
    end
    
    ENV --> TF_SPACES
    TF_SPACES --> TF_POL
    TF_LAYERS --> TF_POL
    TF_NET --> TF_POL
    TF_DIST --> TF_POL
    TF_POL --> ALG
    SMP --> TF_POL
```

*Diagram: TensorFlow Integration Architecture*

Sources: [sandbox/rocky/tf/__init__.py](), [sandbox/rocky/tf/policies/gaussian_lstm_policy.py](), [sandbox/rocky/tf/spaces/box.py]()

## TensorFlow Spaces

The TensorFlow integration provides TensorFlow-compatible versions of the standard rllab spaces. These spaces inherit from their Theano counterparts but implement TensorFlow-specific methods for tensor creation and manipulation.

```mermaid
classDiagram
    class Space {
        <<Abstract>>
        +sample()
        +contains(x)
        +flatten(x)
        +unflatten(x)
    }
    
    class TheanoBox {
        +new_tensor_variable()
    }
    
    class TFBox {
        +new_tensor_variable(name, extra_dims, flatten)
        +dtype: tf.float32
    }
    
    class TFDiscrete {
        +new_tensor_variable(name, extra_dims)
        +dtype: tf.uint8
    }
    
    class TFProduct {
        +new_tensor_variable(name, extra_dims)
        +components
    }
    
    Space <|-- TheanoBox
    TheanoBox <|-- TFBox
    Space <|-- TFDiscrete
    Space <|-- TFProduct
```

*Diagram: TensorFlow Space Classes*

Sources: [sandbox/rocky/tf/spaces/box.py](), [sandbox/rocky/tf/spaces/discrete.py](), [sandbox/rocky/tf/spaces/product.py]()

### Box Space

The TensorFlow `Box` space extends the Theano Box space and provides TensorFlow-specific methods for creating tensor variables:

```python
def new_tensor_variable(self, name, extra_dims, flatten=True):
    if flatten:
        return tf.placeholder(tf.float32, shape=[None] * extra_dims + [self.flat_dim], name=name)
    return tf.placeholder(tf.float32, shape=[None] * extra_dims + list(self.shape), name=name)
```

Sources: [sandbox/rocky/tf/spaces/box.py:7-9]()

### Discrete Space

The TensorFlow `Discrete` space implements a space for discrete actions (e.g., integers from 0 to n-1) and includes TensorFlow-specific tensor creation:

```python
def new_tensor_variable(self, name, extra_dims):
    return tf.placeholder(dtype=tf.uint8, shape=[None] * extra_dims + [self.flat_dim], name=name)
```

Sources: [sandbox/rocky/tf/spaces/discrete.py:59-61]()

### Product Space

The `Product` space allows combining multiple spaces into a single space, with TensorFlow-specific tensor handling:

```python
def new_tensor_variable(self, name, extra_dims):
    return tf.placeholder(
        dtype=self._common_dtype,
        shape=[None] * extra_dims + [self.flat_dim],
        name=name,
    )
```

Sources: [sandbox/rocky/tf/spaces/product.py:27-32]()

## TensorFlow Layers and Networks

The TensorFlow integration includes a comprehensive set of neural network layers implemented in TensorFlow, mirroring the functionality available in the Theano implementation.

```mermaid
graph TD
    subgraph "TF Layers"
        Layer["Layer (Base Class)"]
        InputLayer["InputLayer"]
        MergeLayer["MergeLayer"]
        DenseLayer["DenseLayer"]
        Conv2DLayer["Conv2DLayer"]
        LSTMLayer["LSTMLayer"]
        GRULayer["GRULayer"]
        ParamLayer["ParamLayer"]
        FlattenLayer["FlattenLayer"]
        ConcatLayer["ConcatLayer"]
    end
    
    Layer --> InputLayer
    Layer --> DenseLayer
    Layer --> Conv2DLayer
    Layer --> ParamLayer
    Layer --> FlattenLayer
    Layer --> LSTMLayer
    Layer --> GRULayer
    
    Layer --> MergeLayer
    MergeLayer --> ConcatLayer
```

*Diagram: TensorFlow Layer Hierarchy*

Sources: [sandbox/rocky/tf/core/layers.py:113-196](), [sandbox/rocky/tf/core/layers.py:377-404]()

Key layer implementations include:

- **Layer**: Base class for all layers
- **InputLayer**: Layer for input data
- **DenseLayer**: Fully connected layer
- **Conv2DLayer**: 2D convolutional layer
- **LSTMLayer**: Long Short-Term Memory recurrent layer
- **GRULayer**: Gated Recurrent Unit layer
- **ParamLayer**: Layer for trainable parameters
- **FlattenLayer**: Layer for flattening input dimensions
- **ConcatLayer**: Layer for concatenating multiple inputs

Sources: [sandbox/rocky/tf/core/layers.py]()

## TensorFlow Policies

The TensorFlow integration provides policy implementations that use TensorFlow for computation. These policies inherit from the base `StochasticPolicy` class and implement the necessary methods for action sampling and distribution handling.

```mermaid
classDiagram
    class StochasticPolicy {
        <<Abstract>>
        +get_action(observation)
        +get_actions(observations)
        +dist_info_sym(obs_var, state_info_vars)
    }
    
    class LayersPowered {
        +get_params(**tags)
    }
    
    class GaussianLSTMPolicy {
        +__init__(name, env_spec, hidden_dim, ...)
        +dist_info_sym(obs_var, state_info_vars)
        +get_action(observation)
        +get_actions(observations)
        +reset(dones)
        +recurrent: True
    }
    
    class GaussianGRUPolicy {
        +__init__(name, env_spec, hidden_dim, ...)
        +dist_info_sym(obs_var, state_info_vars)
        +get_action(observation)
        +get_actions(observations) 
        +reset(dones)
        +recurrent: True
    }
    
    StochasticPolicy <|-- GaussianLSTMPolicy
    LayersPowered <|-- GaussianLSTMPolicy
    StochasticPolicy <|-- GaussianGRUPolicy
    LayersPowered <|-- GaussianGRUPolicy
```

*Diagram: TensorFlow Policy Classes*

Sources: [sandbox/rocky/tf/policies/gaussian_lstm_policy.py](), [sandbox/rocky/tf/policies/gaussian_gru_policy.py]()

### GaussianLSTMPolicy

The `GaussianLSTMPolicy` implements a recurrent policy using LSTM cells:

- Takes observations as input and outputs a Gaussian distribution over actions
- Maintains internal state using LSTM memory cells
- Supports vectorized computation for batch processing

Key implementation details:

```python
def __init__(self, name, env_spec, hidden_dim=32, feature_network=None, state_include_action=True,
             hidden_nonlinearity=tf.tanh, learn_std=True, init_std=1.0, output_nonlinearity=None,
             lstm_layer_cls=L.LSTMLayer, use_peepholes=False):
    # Initialize policy with TensorFlow networks
    # ...
```

Sources: [sandbox/rocky/tf/policies/gaussian_lstm_policy.py:14-137]()

### GaussianGRUPolicy

The `GaussianGRUPolicy` implements a recurrent policy using GRU cells:

- Similar to `GaussianLSTMPolicy` but uses GRU instead of LSTM cells
- Generally simpler recurrent structure compared to LSTM
- Maintains internal state using GRU hidden units

Key implementation details:

```python
def __init__(self, name, env_spec, hidden_dim=32, feature_network=None, state_include_action=True,
             hidden_nonlinearity=tf.tanh, gru_layer_cls=L.GRULayer, learn_std=True, init_std=1.0,
             output_nonlinearity=None):
    # Initialize policy with TensorFlow networks
    # ...
```

Sources: [sandbox/rocky/tf/policies/gaussian_gru_policy.py:15-134]()

## Using TensorFlow Policies

TensorFlow policies can be used with rllab's algorithms just like Theano policies. The main difference is the backend used for computation.

### Policy Structure

```mermaid
graph TD
    subgraph "GaussianLSTMPolicy"
        InputLayer["Input Layer"]
        FeatureNetwork["Feature Network (Optional)"]
        MeanNetwork["LSTM Mean Network"]
        LogStdLayer["Log Std Parameter Layer"]
        OutputDist["Gaussian Distribution"]
    end
    
    InputLayer --> FeatureNetwork
    FeatureNetwork --> MeanNetwork
    InputLayer --> LogStdLayer
    MeanNetwork --> OutputDist
    LogStdLayer --> OutputDist
```

*Diagram: TensorFlow Policy Structure*

Sources: [sandbox/rocky/tf/policies/gaussian_lstm_policy.py:47-131]()

### Key Components

1. **Input Layer**: Accepts observations and previous actions (if `state_include_action=True`)
2. **Feature Network**: Optional network for feature extraction from raw inputs
3. **Mean Network**: LSTM/GRU network that outputs the mean of the action distribution
4. **Log Std Layer**: Parameter layer that outputs the log standard deviation of the action distribution
5. **Distribution**: Diagonal Gaussian distribution for continuous action spaces

### Example Usage

When using a TensorFlow policy, you would typically:

1. Import the appropriate policy class
2. Create an instance with the desired parameters
3. Connect it to an algorithm (like TRPO or PPO)
4. Run your experiment

## TensorFlow-Specific Features

The TensorFlow integration provides several features specific to TensorFlow:

1. **Computational Efficiency**: TensorFlow's graph-based computation can be more efficient for certain workloads
2. **GPU Acceleration**: TensorFlow provides built-in GPU support
3. **TensorBoard Integration**: Visualization of training progress and network architecture
4. **Larger Ecosystem**: Access to the broader TensorFlow ecosystem for additional tools and models

## Conclusion

The TensorFlow integration in rllab provides a comprehensive alternative to the Theano backend, with implementations of spaces, layers, networks, policies, and algorithms. It allows users to leverage TensorFlow's features while still working within the rllab framework.

For more information on specific TensorFlow algorithms, see [TensorFlow Algorithms](#5.3). For information on TensorFlow policies, see [TensorFlow Policies](#5.1).

Sources: [sandbox/rocky/tf/__init__.py](), [sandbox/rocky/tf/policies/gaussian_lstm_policy.py](), [sandbox/rocky/tf/policies/gaussian_gru_policy.py](), [sandbox/rocky/tf/spaces/box.py](), [sandbox/rocky/tf/spaces/discrete.py](), [sandbox/rocky/tf/spaces/product.py](), [sandbox/rocky/tf/core/layers.py]()

---

# Page: TensorFlow Policies

# TensorFlow Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sandbox/rocky/tf/core/layers.py](sandbox/rocky/tf/core/layers.py)
- [sandbox/rocky/tf/policies/deterministic_mlp_policy.py](sandbox/rocky/tf/policies/deterministic_mlp_policy.py)
- [sandbox/rocky/tf/policies/gaussian_gru_policy.py](sandbox/rocky/tf/policies/gaussian_gru_policy.py)
- [sandbox/rocky/tf/policies/gaussian_lstm_policy.py](sandbox/rocky/tf/policies/gaussian_lstm_policy.py)
- [sandbox/rocky/tf/q_functions/__init__.py](sandbox/rocky/tf/q_functions/__init__.py)
- [sandbox/rocky/tf/q_functions/base.py](sandbox/rocky/tf/q_functions/base.py)
- [sandbox/rocky/tf/q_functions/continuous_mlp_q_function.py](sandbox/rocky/tf/q_functions/continuous_mlp_q_function.py)

</details>



This page documents the TensorFlow-based policy implementations in rllab. These policies leverage TensorFlow's computational capabilities to define neural network architectures that map observations to actions in reinforcement learning tasks. The TensorFlow policy implementations include both deterministic and stochastic variants with support for feedforward and recurrent architectures.

For information about the overall policy system, see [Policy System](#3.2). For information about TensorFlow-specific spaces, see [TensorFlow Spaces](#5.2), and for TensorFlow algorithms, see [TensorFlow Algorithms](#5.3).

## Policy Architecture

TensorFlow policies in rllab follow a class hierarchy that extends base policy classes and implements the required methods using TensorFlow.

```mermaid
graph TD
    subgraph "Base Classes"
        Policy["Policy"]
        StochasticPolicy["StochasticPolicy"]
        LayersPowered["LayersPowered"]
        Serializable["Serializable"]
    end
    
    subgraph "TensorFlow Policies"
        DeterministicMLPPolicy["DeterministicMLPPolicy"]
        GaussianLSTMPolicy["GaussianLSTMPolicy"]
        GaussianGRUPolicy["GaussianGRUPolicy"]
    end
    
    subgraph "Networks"
        MLP["MLP"]
        LSTMNetwork["LSTMNetwork"]
        GRUNetwork["GRUNetwork"]
    end
    
    subgraph "Distributions"
        RecurrentDiagonalGaussian["RecurrentDiagonalGaussian"]
    end
    
    Policy --> StochasticPolicy
    Policy --> DeterministicMLPPolicy
    
    StochasticPolicy --> GaussianLSTMPolicy
    StochasticPolicy --> GaussianGRUPolicy
    
    LayersPowered --> GaussianLSTMPolicy
    LayersPowered --> GaussianGRUPolicy
    LayersPowered --> DeterministicMLPPolicy
    
    Serializable --> GaussianLSTMPolicy
    Serializable --> GaussianGRUPolicy
    Serializable --> DeterministicMLPPolicy
    
    MLP --> DeterministicMLPPolicy
    LSTMNetwork --> GaussianLSTMPolicy
    GRUNetwork --> GaussianGRUPolicy
    
    RecurrentDiagonalGaussian --> GaussianLSTMPolicy
    RecurrentDiagonalGaussian --> GaussianGRUPolicy
```

All TensorFlow policies inherit from the appropriate base policy class, as well as `LayersPowered` and `Serializable`. The `LayersPowered` class provides functionality for managing TensorFlow layers, while `Serializable` enables serialization and deserialization of the policy.

Sources: [sandbox/rocky/tf/policies/deterministic_mlp_policy.py:17-56](), [sandbox/rocky/tf/policies/gaussian_lstm_policy.py:14-138](), [sandbox/rocky/tf/policies/gaussian_gru_policy.py:15-135]()

## Policy Types

### Deterministic MLP Policy

The `DeterministicMLPPolicy` class implements a deterministic policy using a multi-layer perceptron (MLP) neural network. It directly outputs specific actions rather than probability distributions.

Key characteristics:
- Uses MLP network to map observations to actions
- Returns deterministic actions (no exploration noise)
- Configurable hidden layer sizes and activation functions
- Supports batch normalization (optional)

```mermaid
graph TD
    subgraph "DeterministicMLPPolicy"
        Input["Observation Input"]
        ProbNetwork["MLP Network"]
        Output["Action Output"]
        
        Input --> ProbNetwork
        ProbNetwork --> Output
    end
```

Sources: [sandbox/rocky/tf/policies/deterministic_mlp_policy.py:17-74]()

### Gaussian LSTM Policy

The `GaussianLSTMPolicy` class implements a stochastic policy using a long short-term memory (LSTM) network. It outputs a Gaussian distribution over actions, allowing for exploration.

Key characteristics:
- Uses LSTM network to model temporal dependencies
- Outputs Gaussian distribution over actions (mean and log standard deviation)
- Maintains recurrent state across timesteps
- Can include previous actions in the state

```mermaid
graph TD
    subgraph "GaussianLSTMPolicy"
        InputLayer["Input Layer<br>(obs + prev_action)"]
        FeatureNetwork["Feature Network<br>(optional)"]
        LSTMNetwork["LSTM Network<br>(mean)"]
        LogStdLayer["Log Std Layer"]
        Distribution["Gaussian Distribution"]
        
        InputLayer --> FeatureNetwork
        FeatureNetwork -- "optional" --> LSTMNetwork
        InputLayer -- "if no feature network" --> LSTMNetwork
        LSTMNetwork --> Distribution
        LogStdLayer --> Distribution
        
        Distribution --> Action["Sampled Action"]
    end
    
    subgraph "State Management"
        PrevAction["Previous Action"]
        PrevHidden["Previous Hidden State"]
        PrevCell["Previous Cell State"]
        
        PrevAction --> InputLayer
        PrevHidden --> LSTMNetwork
        PrevCell --> LSTMNetwork
        
        Action -- "updated at each step" --> PrevAction
        LSTMNetwork -- "updated at each step" --> PrevHidden
        LSTMNetwork -- "updated at each step" --> PrevCell
    end
    
    Observation["Environment Observation"] --> InputLayer
```

Sources: [sandbox/rocky/tf/policies/gaussian_lstm_policy.py:14-230]()

### Gaussian GRU Policy

The `GaussianGRUPolicy` class is similar to the Gaussian LSTM policy but uses gated recurrent units (GRUs) instead of LSTM cells. GRUs are simpler recurrent units with fewer parameters.

Key characteristics:
- Uses GRU network for temporal dependencies
- Outputs Gaussian distribution over actions
- Maintains recurrent state across timesteps
- Can include previous actions in the state

The implementation is similar to `GaussianLSTMPolicy` but with GRU cells and without the cell state (GRUs maintain only a hidden state).

Sources: [sandbox/rocky/tf/policies/gaussian_gru_policy.py:15-226]()

## Implementation Details

### Network Construction

TensorFlow policies use neural network architectures built with the `sandbox.rocky.tf.core.layers` module. This module provides TensorFlow implementations of various layer types:

```python
# Common layer types used in policy implementations
InputLayer    # Input layer for receiving data
DenseLayer    # Fully connected layer
LSTMLayer     # Long short-term memory layer
GRULayer      # Gated recurrent unit layer
ParamLayer    # Parameter layer (for policy standard deviations)
```

The policies use these layers to construct network architectures that map observations to actions or distributions over actions.

Sources: [sandbox/rocky/tf/core/layers.py:113-195](), [sandbox/rocky/tf/core/layers.py:337-356](), [sandbox/rocky/tf/policies/gaussian_lstm_policy.py:47-97]()

### Action Distribution Generation

Stochastic policies use probability distributions to model action selection:

1. The neural network outputs the mean of the action distribution
2. The standard deviation is either:
   - Learned as a parameter (if `learn_std=True`)
   - Fixed at a specified value (if `learn_std=False`)
3. Actions are sampled from the resulting Gaussian distribution

```python
# Example action sampling from GaussianLSTMPolicy
means, log_stds, hidden_vec, cell_vec = self.f_step_mean_std(
    all_input, np.hstack([self.prev_hiddens, self.prev_cells]))
rnd = np.random.normal(size=means.shape)
actions = rnd * np.exp(log_stds) + means
```

Sources: [sandbox/rocky/tf/policies/gaussian_lstm_policy.py:199-204](), [sandbox/rocky/tf/policies/gaussian_gru_policy.py:194-197]()

### State Management in Recurrent Policies

Recurrent policies (`GaussianLSTMPolicy` and `GaussianGRUPolicy`) maintain internal state across timesteps to capture temporal dependencies:

| Policy Type | State Components |
|-------------|------------------|
| GaussianLSTMPolicy | Previous actions, hidden states, cell states |
| GaussianGRUPolicy | Previous actions, hidden states |

The state is updated with each action and can be reset using the `reset()` method:

```python
# State reset example from GaussianLSTMPolicy
def reset(self, dones=None):
    if dones is None:
        dones = [True]
    dones = np.asarray(dones)
    if self.prev_actions is None or len(dones) != len(self.prev_actions):
        self.prev_actions = np.zeros((len(dones), self.action_space.flat_dim))
        self.prev_hiddens = np.zeros((len(dones), self.hidden_dim))
        self.prev_cells = np.zeros((len(dones), self.hidden_dim))

    self.prev_actions[dones] = 0.
    self.prev_hiddens[dones] = self.mean_network.hid_init_param.eval()
    self.prev_cells[dones] = self.mean_network.cell_init_param.eval()
```

Sources: [sandbox/rocky/tf/policies/gaussian_lstm_policy.py:166-177](), [sandbox/rocky/tf/policies/gaussian_gru_policy.py:163-172]()

### TensorFlow Function Compilation

TensorFlow policies use the `tensor_utils.compile_function` utility to compile TensorFlow operations into callable functions for efficiency:

```python
# Function compilation example from GaussianLSTMPolicy
self.f_step_mean_std = tensor_utils.compile_function(
    [
        flat_input_var,
        mean_network.step_prev_state_layer.input_var,
    ],
    L.get_output([
        mean_network.step_output_layer,
        l_step_log_std,
        mean_network.step_hidden_layer,
        mean_network.step_cell_layer
    ], {mean_network.step_input_layer: feature_var})
)
```

This creates a compiled function that can be called to compute the policy output without rebuilding the computational graph each time.

Sources: [sandbox/rocky/tf/policies/gaussian_lstm_policy.py:109-120](), [sandbox/rocky/tf/policies/gaussian_gru_policy.py:108-118]()

## Policy Usage

### Initialization

To initialize a TensorFlow policy, you need to provide:
- A name for the policy
- The environment specification (`env_spec`)
- Architecture-specific parameters (hidden dimensions, activation functions, etc.)

Example with `GaussianLSTMPolicy`:

```python
policy = GaussianLSTMPolicy(
    name="lstm_policy",
    env_spec=env.spec,
    hidden_dim=32,
    state_include_action=True,
    hidden_nonlinearity=tf.tanh,
    learn_std=True,
    init_std=1.0
)
```

Sources: [sandbox/rocky/tf/policies/gaussian_lstm_policy.py:14-37]()

### Action Generation

Once initialized, policies provide methods to get actions based on observations:

```python
# Get a single action
observation = env.reset()
action, agent_info = policy.get_action(observation)

# Get multiple actions (vectorized)
observations = [env.reset() for _ in range(n_envs)]
actions, agent_infos = policy.get_actions(observations)
```

For recurrent policies, it's important to reset the internal state when starting new episodes:

```python
# Reset at the beginning of an episode or for all done episodes
policy.reset()  # Reset all internal states
policy.reset(dones=[True, False, True])  # Reset only specified instances
```

Sources: [sandbox/rocky/tf/policies/gaussian_lstm_policy.py:183-211](), [sandbox/rocky/tf/policies/gaussian_gru_policy.py:179-203]()

### Serialization

All TensorFlow policies inherit from `Serializable`, enabling saving and loading of policy parameters:

```python
# Save a policy
import pickle
with open("policy.pkl", "wb") as f:
    pickle.dump(policy, f)

# Load a policy
with open("policy.pkl", "rb") as f:
    policy = pickle.load(f)
```

Sources: [sandbox/rocky/tf/policies/gaussian_lstm_policy.py:36](), [sandbox/rocky/tf/policies/deterministic_mlp_policy.py:27]()

## Integration with TensorFlow Algorithms

TensorFlow policies are designed to work with TensorFlow-based algorithms in rllab. The policies expose methods like `dist_info_sym()` that return symbolic TensorFlow expressions, allowing algorithms to compute gradients and update the policy parameters.

```python
# Example symbolic distribution info from GaussianLSTMPolicy
def dist_info_sym(self, obs_var, state_info_vars):
    n_batches = tf.shape(obs_var)[0]
    n_steps = tf.shape(obs_var)[1]
    obs_var = tf.reshape(obs_var, tf.stack([n_batches, n_steps, -1]))
    if self.state_include_action:
        prev_action_var = state_info_vars["prev_action"]
        all_input_var = tf.concat(axis=2, values=[obs_var, prev_action_var])
    else:
        all_input_var = obs_var
    if self.feature_network is None:
        means, log_stds = L.get_output(
            [self.mean_network.output_layer, self.l_log_std],
            {self.l_input: all_input_var}
        )
    else:
        # Feature network processing...
    return dict(mean=means, log_std=log_stds)
```

For more information on using TensorFlow policies with specific algorithms, see [TensorFlow Algorithms](#5.3).

Sources: [sandbox/rocky/tf/policies/gaussian_lstm_policy.py:139-160](), [sandbox/rocky/tf/policies/gaussian_gru_policy.py:136-157]()

---

# Page: TensorFlow Spaces

# TensorFlow Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sandbox/rocky/tf/__init__.py](sandbox/rocky/tf/__init__.py)
- [sandbox/rocky/tf/spaces/box.py](sandbox/rocky/tf/spaces/box.py)
- [sandbox/rocky/tf/spaces/discrete.py](sandbox/rocky/tf/spaces/discrete.py)
- [sandbox/rocky/tf/spaces/product.py](sandbox/rocky/tf/spaces/product.py)

</details>



This page documents the TensorFlow implementation of spaces in rllab. TensorFlow Spaces are essential components that define the structure of action and observation spaces used by TensorFlow-based policies and environments. For information about TensorFlow policies, see [TensorFlow Policies](#5.1), and for TensorFlow algorithms, see [TensorFlow Algorithms](#5.3).

## Overview

TensorFlow Spaces extend the base space abstractions in rllab with TensorFlow-specific functionality. They provide methods for creating TensorFlow-compatible placeholder tensors, managing data types, and handling tensor operations needed for reinforcement learning algorithms implemented in TensorFlow.

```mermaid
classDiagram
    class "Space" {
        +sample()
        +contains(x)
        +flatten(x)
        +unflatten(x)
        +flat_dim
    }
    class "Box" {
        +new_tensor_variable(name, extra_dims, flatten)
        +dtype: tf.float32
    }
    class "Discrete" {
        +n: int
        +new_tensor_variable(name, extra_dims)
        +dtype: tf.uint8
    }
    class "Product" {
        +components: tuple
        +new_tensor_variable(name, extra_dims)
        +common_dtype
    }
    
    "Space" <|-- "Box"
    "Space" <|-- "Discrete"
    "Space" <|-- "Product"
```

**Diagram Title: TensorFlow Space Classes**

Sources: [sandbox/rocky/tf/spaces/box.py](). [sandbox/rocky/tf/spaces/discrete.py](). [sandbox/rocky/tf/spaces/product.py]().

## Common Functionality

All TensorFlow Spaces implement the following key functionality:

| Method/Property | Purpose |
|-----------------|---------|
| `new_tensor_variable(name, extra_dims)` | Creates a TensorFlow placeholder for the space |
| `dtype` | Returns the TensorFlow data type for the space |
| `flat_dim` | Returns the flattened dimension of the space |
| `flatten(x)` | Flattens a point from the space into a vector |
| `unflatten(x)` | Unflattens a point from a vector to the original space |

Sources: [sandbox/rocky/tf/spaces/box.py:6-13](). [sandbox/rocky/tf/spaces/discrete.py:59-65](). [sandbox/rocky/tf/spaces/product.py:27-36]().

## Integration with rllab Architecture

```mermaid
graph TD
    subgraph "TensorFlow Components"
        TFSpaces["TensorFlow Spaces"]
        TFPolicies["TensorFlow Policies"]
        TFAlgorithms["TensorFlow Algorithms"]
    end
    
    subgraph "Core Components"
        Environments["Environments"]
        Sampling["Sampling System"]
        RLAlgorithms["RL Algorithms"]
    end
    
    TFSpaces -->|"defines structure for"| TFPolicies
    TFSpaces -->|"defines structure for"| TFAlgorithms
    TFPolicies -->|"used by"| TFAlgorithms
    Environments -->|"defines"| TFSpaces
    TFAlgorithms -->|"extends"| RLAlgorithms
    TFPolicies -->|"interacts with"| Sampling
```

**Diagram Title: TensorFlow Spaces Integration with rllab**

Sources: [sandbox/rocky/tf/spaces/box.py](). [sandbox/rocky/tf/spaces/discrete.py](). [sandbox/rocky/tf/spaces/product.py]().

## Box Space

Box represents a n-dimensional box that contains every point with coordinates lying between specified upper and lower bounds. Box spaces are commonly used for continuous observation and action spaces.

The TensorFlow implementation extends the Theano Box implementation with TensorFlow-specific functionality:

```python
class Box(TheanoBox):
    def new_tensor_variable(self, name, extra_dims, flatten=True):
        if flatten:
            return tf.placeholder(tf.float32, shape=[None] * extra_dims + [self.flat_dim], name=name)
        return tf.placeholder(tf.float32, shape=[None] * extra_dims + list(self.shape), name=name)

    @property
    def dtype(self):
        return tf.float32
```

Key characteristics:
- Uses `tf.float32` as its data type
- Creates placeholders with appropriate dimensions for batched inputs
- Supports both flattened and structured tensor variables

Sources: [sandbox/rocky/tf/spaces/box.py:5-13]().

## Discrete Space

Discrete space represents a finite set of items {0, 1, ..., n-1}. This space is commonly used for discrete action spaces, where an agent must select one from a finite set of possible actions.

Key characteristics:
- Uses `tf.uint8` as its data type
- Represents discrete options as one-hot encoded vectors
- Provides methods for weighted sampling from the discrete set
- Implemented as a full class rather than extending a Theano counterpart

```python
def new_tensor_variable(self, name, extra_dims):
    # needed for safe conversion to float32
    return tf.placeholder(dtype=tf.uint8, shape=[None] * extra_dims + [self.flat_dim], name=name)

@property
def dtype(self):
    return tf.uint8
```

Sources: [sandbox/rocky/tf/spaces/discrete.py:8-74]().

## Product Space

Product space represents the product of multiple component spaces. This is useful when dealing with complex observations or actions that combine different types of data.

Key characteristics:
- Takes multiple component spaces and represents their product
- Automatically determines a common data type based on component spaces
- Provides methods for flattening and unflattening across the component spaces
- Handles batched operations seamlessly

```python
def new_tensor_variable(self, name, extra_dims):
    return tf.placeholder(
        dtype=self._common_dtype,
        shape=[None] * extra_dims + [self.flat_dim],
        name=name,
    )
```

Sources: [sandbox/rocky/tf/spaces/product.py:6-68]().

## Usage Patterns

TensorFlow Spaces are typically used in the following contexts:

1. **Policy Inputs/Outputs**: Defining the structure of observation inputs and action outputs for TensorFlow policies.
2. **Environment Wrappers**: Creating TensorFlow-compatible interfaces to environments.
3. **Algorithm Implementation**: Building computational graphs for TensorFlow-based RL algorithms.

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant Space as "TF Space"
    participant Policy as "TF Policy"
    participant Alg as "TF Algorithm"
    
    Note over Env,Alg: Policy Initialization
    Env->>Space: Define observation/action spaces
    Space->>Policy: Create input/output placeholders
    Policy->>Alg: Provide policy interface
    
    Note over Env,Alg: Training Loop
    Env->>Space: Generate observations
    Space->>Policy: Flatten observations
    Policy->>Space: Generate actions
    Space->>Env: Unflatten actions
    Env->>Alg: Return rewards
    Alg->>Policy: Update policy
```

**Diagram Title: TensorFlow Spaces in the RL Training Loop**

Sources: [sandbox/rocky/tf/spaces/box.py](). [sandbox/rocky/tf/spaces/discrete.py](). [sandbox/rocky/tf/spaces/product.py]().

## Technical Details

### Tensor Variable Creation

The `new_tensor_variable` method is a crucial component of TensorFlow Spaces that creates placeholders used in TensorFlow computation graphs:

| Space Type | Placeholder Type | Dimensions | Use Case |
|------------|------------------|------------|----------|
| Box | `tf.float32` | `[None] * extra_dims + [flat_dim]` or `[None] * extra_dims + list(shape)` | Continuous spaces |
| Discrete | `tf.uint8` | `[None] * extra_dims + [flat_dim]` | Categorical spaces |
| Product | Determined by components | `[None] * extra_dims + [flat_dim]` | Composite spaces |

The `extra_dims` parameter typically represents batch dimensions, allowing for vectorized operations on multiple samples.

Sources: [sandbox/rocky/tf/spaces/box.py:6-9](). [sandbox/rocky/tf/spaces/discrete.py:59-61](). [sandbox/rocky/tf/spaces/product.py:27-32]().

### Data Type Handling

TensorFlow Spaces carefully manage data types to ensure compatibility with TensorFlow operations:

- Box spaces use `tf.float32` for continuous values
- Discrete spaces use `tf.uint8` for categorical values
- Product spaces determine a common data type based on their components using NumPy's type promotion rules

This type handling ensures efficient memory usage while maintaining numerical precision.

Sources: [sandbox/rocky/tf/spaces/box.py:11-13](). [sandbox/rocky/tf/spaces/discrete.py:63-65](). [sandbox/rocky/tf/spaces/product.py:12-15]().

## Summary

TensorFlow Spaces provide the essential interface between the core rllab space abstractions and TensorFlow's computational model. They enable the implementation of reinforcement learning algorithms using TensorFlow while maintaining compatibility with the broader rllab framework.

By providing consistent methods for tensor variable creation, data type handling, and flattening/unflattening operations, TensorFlow Spaces ensure that policies and algorithms can seamlessly interact with environments regardless of the underlying implementation details.

---

# Page: TensorFlow Algorithms

# TensorFlow Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sandbox/rocky/tf/algos/batch_polopt.py](sandbox/rocky/tf/algos/batch_polopt.py)
- [sandbox/rocky/tf/core/network.py](sandbox/rocky/tf/core/network.py)

</details>



## Purpose and Scope

This document provides a technical overview of the TensorFlow-based reinforcement learning algorithms implemented in rllab. It covers the architecture, available algorithms, and integration patterns for using TensorFlow with rllab's algorithm system. For information about TensorFlow policy implementations, see [TensorFlow Policies](#5.1), and for details on TensorFlow spaces, see [TensorFlow Spaces](#5.2).

Sources: [sandbox/rocky/tf/algos/batch_polopt.py:11-16]()

## Architecture Overview

TensorFlow algorithms in rllab follow a hierarchical design with a common base class that implements the core algorithm loop. Specialized algorithm implementations inherit from this base and provide specific optimization logic.

```mermaid
graph TD
    subgraph "TensorFlow Algorithm Hierarchy"
        BatchPolopt["BatchPolopt (Base Class)"]
        TRPO["TRPO"]
        VPG["VPG"]
        TNPG["TNPG"]
        PPO["PPO"]
        
        BatchPolopt --> TRPO
        BatchPolopt --> VPG
        BatchPolopt --> TNPG
        BatchPolopt --> PPO
    end

    BatchPolopt --> |"uses"| TFSampler["TF Samplers"]
    BatchPolopt --> |"optimizes"| TFPolicy["TF Policies"]
    BatchPolopt --> |"interacts with"| Environment["Environments"]
    
    TFPolicy --> |"powered by"| Networks["Neural Networks<br>(MLP, ConvNet, RNN)"]
```

Sources: [sandbox/rocky/tf/algos/batch_polopt.py:11-160]()

## The BatchPolopt Base Class

`BatchPolopt` serves as the foundation for batch sampling-based policy optimization methods in the TensorFlow implementation. This abstract class handles the common algorithm workflow while leaving specific optimization procedures to be defined by subclasses.

### Core Components

```mermaid
classDiagram
    class BatchPolopt {
        +__init__(env, policy, baseline, ...)
        +start_worker()
        +shutdown_worker()
        +obtain_samples(itr)
        +process_samples(itr, paths)
        +train(sess=None)
        +log_diagnostics(paths)
        #init_opt() [abstract]
        #optimize_policy(itr, samples_data) [abstract]
        #get_itr_snapshot(itr, samples_data) [abstract]
    }
    
    class RLAlgorithm {
        +train()
    }
    
    RLAlgorithm <|-- BatchPolopt
```

The class provides a full implementation of the `train()` method which:
1. Creates or uses a provided TensorFlow session
2. Initializes variables
3. Starts worker processes for sampling
4. For each iteration:
   - Collects samples from the environment
   - Processes those samples
   - Logs diagnostics
   - Optimizes the policy based on collected data
   - Saves iteration snapshots

Subclasses must implement three key methods:
- `init_opt()`: Initialize the optimization procedure (declare TensorFlow variables and compile functions)
- `optimize_policy()`: Update policy parameters using collected samples
- `get_itr_snapshot()`: Return data to be saved in snapshots for this iteration

Sources: [sandbox/rocky/tf/algos/batch_polopt.py:11-160]()

### Parameters

The `BatchPolopt` constructor accepts several parameters for configuring algorithm behavior:

| Parameter | Description |
|-----------|-------------|
| `env` | The environment to interact with |
| `policy` | The policy to optimize |
| `baseline` | Baseline estimator for advantage computation |
| `n_itr` | Number of iterations |
| `batch_size` | Number of samples per iteration |
| `max_path_length` | Maximum length of a single rollout |
| `discount` | Discount factor for returns |
| `gae_lambda` | Lambda parameter for Generalized Advantage Estimation |
| `center_adv` | Whether to normalize advantages |
| `positive_adv` | Whether to shift advantages to be positive |
| `sampler_cls` | The type of sampler to use (defaults to `VectorizedSampler` or `BatchSampler`) |

Sources: [sandbox/rocky/tf/algos/batch_polopt.py:17-86]()

## Training Process

The training process for TensorFlow algorithms follows these steps:

```mermaid
sequenceDiagram
    participant TB as "TensorFlow BatchPolopt"
    participant S as "Sampler"
    participant E as "Environment"
    participant P as "Policy"
    participant L as "Logger"

    TB->>TB: init_opt()
    TB->>S: start_worker()
    
    loop for each iteration
        TB->>S: obtain_samples(itr)
        S->>E: collect trajectories
        S->>P: get actions
        S-->>TB: return paths
        
        TB->>TB: process_samples(itr, paths)
        TB->>E: log_diagnostics(paths)
        TB->>P: log_diagnostics(paths)
        
        TB->>TB: optimize_policy(itr, samples_data)
        TB->>L: save_itr_params(itr, params)
        
        opt if plot is enabled
            TB->>E: rollout(animated=True)
        end
    end
    
    TB->>S: shutdown_worker()
```

Sources: [sandbox/rocky/tf/algos/batch_polopt.py:101-137]()

## Network Architecture Integration

TensorFlow algorithms in rllab can be used with various neural network architectures defined in the core network module. This modular design allows algorithm implementations to be policy-agnostic as long as the policy uses a compatible network.

### Available Network Types

The following network architectures are available for use with TensorFlow algorithms:

#### MLP (Multi-Layer Perceptron)

Basic feedforward networks for non-sequential tasks:

```mermaid
graph LR
    Input["Input Layer"] --> Hidden1["Hidden Layer 1"]
    Hidden1 --> Hidden2["Hidden Layer 2"]
    Hidden2 --> Output["Output Layer"]
```

Sources: [sandbox/rocky/tf/core/network.py:10-78]()

#### Convolutional Networks

For processing image or grid-based observations:

```mermaid
graph LR
    Input["Input Layer"] --> Conv1["Conv Layer 1"]
    Conv1 --> Conv2["Conv Layer 2"]
    Conv2 --> Flatten["Flatten Layer"]
    Flatten --> FC["Fully Connected"]
    FC --> Output["Output Layer"]
```

Sources: [sandbox/rocky/tf/core/network.py:81-184]()

#### Recurrent Networks (GRU and LSTM)

For tasks requiring memory or sequential processing:

```mermaid
graph LR
    Input["Input Layer"] --> Recurrent["Recurrent Layer<br>(GRU/LSTM)"]
    Recurrent --> FC["Fully Connected"]
    FC --> Output["Output Layer"]
```

Sources: [sandbox/rocky/tf/core/network.py:186-412]()

## Using TensorFlow Algorithms

To use a TensorFlow algorithm in rllab, you need to:

1. Create an environment
2. Create a TensorFlow policy with an appropriate network architecture
3. Create a baseline estimator
4. Initialize the algorithm with these components
5. Call the `train()` method

Example pseudocode:

```python
# Create environment
env = NormalizedEnv(GymEnv("CartPole-v0"))

# Create policy
policy = GaussianMLPPolicy(
    env_spec=env.spec,
    hidden_sizes=(32, 32)
)

# Create baseline
baseline = LinearFeatureBaseline(env_spec=env.spec)

# Create algorithm
algo = TRPO(
    env=env,
    policy=policy,
    baseline=baseline,
    batch_size=4000,
    max_path_length=100,
    n_itr=40,
    discount=0.99,
    step_size=0.01,
)

# Train the policy
algo.train()
```

To customize the TensorFlow algorithm, you may need to:

1. Choose an appropriate network architecture for your policy
2. Set the algorithm hyperparameters (e.g., batch size, discount factor)
3. Select a sampler class suitable for your environment

Sources: [sandbox/rocky/tf/algos/batch_polopt.py:11-160]()

## TensorFlow Session Management

TensorFlow algorithms in rllab manage the TensorFlow session in the `train()` method. By default, they create a new session if none is provided:

```python
def train(self, sess=None):
    created_session = True if (sess is None) else False
    if sess is None:
        sess = tf.Session()
        sess.__enter__()
    
    # Initialize variables and run the training loop
    
    if created_session:
        sess.close()
```

You can also pass an existing session if you need to coordinate multiple TensorFlow components:

```python
with tf.Session() as sess:
    # Set up other TensorFlow operations
    
    # Train the algorithm with the shared session
    algo.train(sess=sess)
    
    # Use the trained policy in the same session
```

Sources: [sandbox/rocky/tf/algos/batch_polopt.py:101-137]()

## Integration with Other Components

TensorFlow algorithms integrate with several other components in the rllab ecosystem:

1. **Samplers**: TensorFlow algorithms use `VectorizedSampler` or `BatchSampler` to collect samples from the environment using the current policy.

2. **Policies**: TensorFlow-specific policy implementations are used that interface with the TensorFlow computational graph.

3. **Baselines**: Used for estimating the advantage function needed by policy gradient algorithms.

4. **Loggers**: Training progress and diagnostics are recorded using rllab's logging system.

5. **Serialization**: TensorFlow algorithms can be serialized and deserialized for saving and loading.

These integrations are managed through the `BatchPolopt` base class, which provides the necessary interfaces for interacting with the rest of the rllab ecosystem.

Sources: [sandbox/rocky/tf/algos/batch_polopt.py:11-160]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllab/core/serializable.py](rllab/core/serializable.py)
- [tests/test_serializable.py](tests/test_serializable.py)

</details>



This document covers the advanced features and utilities available in rllab that extend the core functionality. These features provide essential capabilities for managing experiment objects, saving and restoring state, and monitoring experiment progress. For information about running experiments, see [Running Experiments](#4) and for TensorFlow-specific integrations, see [TensorFlow Integration](#5).

## 1. Serialization and Cloning

The rllab framework provides a robust system for serializing and cloning reinforcement learning components, allowing users to save, load, and duplicate experiment objects with minimal effort.

### 1.1 The Serializable Class

At the heart of rllab's serialization system is the `Serializable` class, which serves as a mixin that can be added to any component that needs serialization capabilities.

```mermaid
classDiagram
    class "Serializable" {
        +__init__(*args, **kwargs)
        +quick_init(locals_)
        +__getstate__()
        +__setstate__(d)
        +clone(obj, **kwargs)
    }
    
    "Serializable" <|-- "Algorithm"
    "Serializable" <|-- "Policy"
    "Serializable" <|-- "Environment"
    "Serializable" <|-- "Other Components"
```

**Diagram: Serializable class inheritance model in rllab**

Sources: [rllab/core/serializable.py:5-65]()

The `Serializable` class provides:
- Automatic constructor argument tracking
- Standard methods for serialization (`__getstate__` and `__setstate__`)
- Class method for cloning objects (`clone`)

### 1.2 How Serialization Works

The serialization process in rllab is designed to be transparent to the user while handling the complexity of recreating objects from serialized state.

```mermaid
sequenceDiagram
    participant "User Code" as User
    participant "Serializable Component" as Component
    participant "Serialization System" as System
    
    User->>Component: Create component with parameters
    Component->>Component: quick_init(locals())
    Component->>Component: Store constructor args
    
    User->>System: Save component
    System->>Component: __getstate__()
    Component-->>System: Return args and kwargs
    System-->>User: Serialized state
    
    User->>System: Load component
    System->>Component: Create new instance
    System->>Component: __setstate__(data)
    Component->>Component: Recreate with stored args
    Component-->>User: Restored component
```

**Diagram: Serialization flow in rllab**

Sources: [rllab/core/serializable.py:36-42]()

Key implementation details:
1. `quick_init(locals_)` captures constructor arguments by inspecting the local variables at instantiation time.
2. `__getstate__` returns a dictionary containing the constructor arguments.
3. `__setstate__` uses the stored constructor arguments to recreate the object.

### 1.3 Object Cloning

rllab's cloning functionality allows users to create modified copies of existing objects with specific parameter overrides.

```mermaid
flowchart TD
    A["Original Object"] --> B["Clone Method"]
    B --> C["Extract Constructor Args"]
    C --> D["Override Specified Parameters"]
    D --> E["Create New Instance"]
    E --> F["Copy State to New Object"]
    F --> G["Cloned Object"]
```

**Diagram: Object cloning process**

Sources: [rllab/core/serializable.py:43-65]()

The `clone` class method:
- Takes an original object and optional keyword arguments for overrides
- Extracts the original constructor arguments
- Updates these arguments with the provided overrides
- Creates a new instance using the updated arguments

Example usage:

```python
# Create original policy
policy = GaussianMLPPolicy(env_spec=env.spec, hidden_sizes=[32, 32])

# Clone with modified parameters
new_policy = Serializable.clone(policy, hidden_sizes=[64, 64])
```

### 1.4 Implementation in Components

To make a class serializable, it needs to:
1. Inherit from `Serializable`
2. Call `Serializable.quick_init(locals())` in its constructor

```mermaid
classDiagram
    class "Serializable" {
        +quick_init(locals_)
        +__getstate__()
        +__setstate__(d)
        +clone()
    }
    
    class "Simple" {
        -name: String
        -w: TensorVariable
        +__init__(name)
        +get_params_internal(**tags)
    }
    
    "Serializable" <|-- "Simple"
    "Parameterized" <|-- "Simple"
```

**Diagram: Example serializable class implementation**

Sources: [tests/test_serializable.py:7-14]()

## 2. Logging and Visualization

Rllab provides comprehensive logging and visualization tools to track experiment progress and inspect learned policies.

### 2.1 Experiment Logging

The experiment system in rllab includes robust logging capabilities that capture metrics, parameters, and progress information.

```mermaid
flowchart TD
    A["Experiment"] --> B["Logger"]
    B --> C{"Log Format"}
    C --> D["CSV Files"]
    C --> E["TensorBoard"]
    C --> F["Text Output"]
    D --> G["Analysis Tools"]
    E --> G
    F --> G
```

**Diagram: Logging system architecture**

Experiment logs typically include:
- Training metrics (rewards, losses, etc.)
- Hyperparameters
- Environment information
- Policy performance statistics

### 2.2 Policy Visualization

Rllab supports visualization of learned policies through various methods:

```mermaid
flowchart LR
    A["Trained Policy"] --> B["Visualization Tools"]
    B --> C["Trajectory Rendering"]
    B --> D["Parameter Histograms"]
    B --> E["Interactive Policy Testing"]
```

**Diagram: Policy visualization methods**

Policy visualization can be particularly helpful for:
- Debugging policy behavior
- Understanding learning progress
- Demonstrating results
- Comparing different algorithms

### 2.3 Integrating with External Tools

Rllab's logging system is designed to work with popular external visualization and analysis tools.

| Tool | Integration Method | Use Case |
|------|-------------------|----------|
| Matplotlib | Direct API calls | Custom plots and visualizations |
| TensorBoard | Log file export | Real-time training monitoring |
| Jupyter | Interactive sessions | Analysis and experimentation |
| MuJoCo Viewer | Environment rendering | Policy behavior visualization |

## 3. Other Advanced Features

### 3.1 Parallel Sampling

Rllab supports parallel sampling to accelerate the collection of environment interactions.

### 3.2 Environment Wrappers

The framework includes various environment wrappers that modify environment behavior:
- `NormalizedEnv` - Standardizes observations and rewards
- `ProxyEnv` - Base class for environment wrappers
- Custom wrappers for specific use cases

### 3.3 Hierarchical Policies

Rllab has support for implementing hierarchical policies where higher-level policies can coordinate lower-level behaviors.

### 3.4 Custom Distributions

The policy system can be extended with custom distribution types beyond the standard Gaussian and Categorical distributions.

## Summary

The advanced features in rllab extend its core functionality with robust serialization, comprehensive logging, and visualization capabilities. These features enable researchers to manage complex experiments, save and restore experiment state, and gain insights into learning behavior. The modular design makes it easy to integrate these features into custom implementations while maintaining compatibility with the broader framework.

---

# Page: Serialization and Cloning

# Serialization and Cloning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllab/core/serializable.py](rllab/core/serializable.py)
- [tests/test_serializable.py](tests/test_serializable.py)

</details>



This document explains rllab's serialization and cloning capabilities, which provide mechanisms for saving, loading, and duplicating objects in the reinforcement learning system. These features are fundamental to experiment reproducibility, hyperparameter tuning, and distributing computation across multiple machines.

## Overview

The serialization system in rllab enables objects (policies, environments, algorithms) to be serialized (saved) and deserialized (loaded) while preserving their initialization parameters. The cloning mechanism allows creating copies of objects with selectively modified parameters, which is particularly useful for hyperparameter studies.

```mermaid
graph TD
    subgraph "Serialization System"
        S["Serializable"] --> G["__getstate__()"]
        S --> ST["__setstate__()"]
        S --> C["clone()"]
        S --> Q["quick_init()"]
    end
    
    subgraph "Component Types"
        E["Environments"]
        P["Policies"] 
        A["Algorithms"]
    end
    
    E -->|inherits| S
    P -->|inherits| S
    A -->|inherits| S
    
    C -->|creates modified copy| NC["New Component"]
    G -->|enables| PK["Python Pickling"]
    PK -->|allows| SAV["Save/Load"]
```

Sources: [rllab/core/serializable.py:5-65]()

## The Serializable Class

The core of rllab's serialization system is the `Serializable` class, a mixin that can be added to any class to make its instances serializable and clonable.

### Key Features

1. **Parameter Recording**: Captures and stores all initialization parameters
2. **Pickling Support**: Implements Python's serialization protocol
3. **Object Cloning**: Enables creating modified copies of objects

```mermaid
classDiagram
    class Serializable {
        -__args: tuple
        -__kwargs: dict
        +__init__(*args, **kwargs)
        +quick_init(locals_)
        +__getstate__()
        +__setstate__(d)
        +clone(obj, **kwargs)*
    }
    
    note for Serializable "Mixin class that adds\nserializable capabilities"
```

Sources: [rllab/core/serializable.py:5-65]()

### How It Works Internally

The `Serializable` class works through several key mechanisms:

1. **Initialization Parameter Capture**: During object initialization, `quick_init()` uses Python's inspection capabilities to extract and store all parameters that were used to create the object.

2. **State Management**:
   - `__getstate__()` returns a dictionary containing the stored initialization parameters
   - `__setstate__()` reconstructs an object using those parameters

3. **Cloning Process**:
   - The `clone()` method gets the serialized state of an object
   - It selectively replaces specified parameters
   - It creates a new instance with the modified parameters

```mermaid
sequenceDiagram
    participant Client
    participant Serializable
    participant Obj as "Original Object"
    participant NewObj as "New Object"
    
    Client->>Serializable: clone(obj, param2=new_value)
    Serializable->>Obj: __getstate__()
    Obj-->>Serializable: {"__args": [...], "__kwargs": {...}}
    Note over Serializable: Update args/kwargs with new params
    Serializable->>NewObj: Create new instance
    Serializable->>NewObj: __setstate__(modified_state)
    NewObj-->>Client: Cloned object
```

Sources: [rllab/core/serializable.py:43-65]()

## Using Serializable

### Making a Class Serializable

To make a class serializable in rllab:

1. Inherit from `Serializable`
2. Call `Serializable.quick_init(self, locals())` at the beginning of your `__init__` method

```python
from rllab.core.serializable import Serializable

class MyComponent(Serializable):
    def __init__(self, param1, param2=None):
        Serializable.quick_init(self, locals())  # Must be called first
        self.param1 = param1
        self.param2 = param2
```

Sources: [rllab/core/serializable.py:11-34](), [tests/test_serializable.py:7-14]()

### Serializing and Deserializing Objects

Once a class inherits from `Serializable`, its instances can be serialized using Python's standard `pickle` module:

```python
import pickle

# Save an object
with open('component.pkl', 'wb') as f:
    pickle.dump(my_component, f)

# Load an object
with open('component.pkl', 'rb') as f:
    loaded_component = pickle.load(f)
```

Sources: [rllab/core/serializable.py:36-41]()

### Cloning Objects

The `clone` method creates copies of objects, optionally with modified parameters:

```python
# Create an original object
original = MyComponent(param1=10, param2=20)

# Clone with a modified parameter
cloned = Serializable.clone(original, param2=30)
```

This process doesn't require manually serializing and deserializing with pickle.

Sources: [rllab/core/serializable.py:43-65](), [tests/test_serializable.py:28-29]()

## Argument Handling

The `Serializable` class handles various types of arguments:

| Argument Type | Description | Handling Mechanism |
|---------------|-------------|-------------------|
| Positional arguments | Standard positional args | Stored in `__args` tuple |
| Keyword arguments | Named parameters | Stored in `__kwargs` dict |
| Variable arguments | `*args` | Appended to `__args` tuple |
| Keyword variable arguments | `**kwargs` | Added to `__kwargs` dict |

This flexibility ensures compatibility with virtually any Python class constructor.

Sources: [rllab/core/serializable.py:11-34](), [tests/test_serializable.py:17-23]()

## Integration with TensorFlow

`Serializable` works seamlessly with TensorFlow-based components. When a TensorFlow object is cloned, its variables are properly recreated under new variable scopes if needed.

```mermaid
graph TD
    A["TF Policy"] -->|serialize| B["Saved State"]
    B -->|deserialize| C["Restored TF Policy"]
    A -->|clone| D["New TF Policy"]
    
    subgraph "Original"
        A --> A1["TF Variables"]
    end
    
    subgraph "Cloned with new name"
        D --> D1["New TF Variables\nunder different scope"]
    end
```

Sources: [tests/test_serializable.py:7-14](), [tests/test_serializable.py:26-30]()

## Common Usage Patterns

### Experiment Continuation

```python
# Train an algorithm
algo.train()

# Save progress
with open('checkpoint.pkl', 'wb') as f:
    pickle.dump(algo, f)

# Later, resume training
with open('checkpoint.pkl', 'rb') as f:
    algo = pickle.load(f)
algo.train()  # Continue training
```

### Hyperparameter Tuning

```python
# Create base algorithm
base_algo = TRPO(env=env, policy=policy, batch_size=4000)

# Create variations
algos = [
    Serializable.clone(base_algo, batch_size=2000),
    Serializable.clone(base_algo, batch_size=8000),
    Serializable.clone(base_algo, batch_size=16000)
]

# Train each variant
for algo in algos:
    algo.train()
```

## Best Practices

1. **Call `quick_init` First**: Always call `Serializable.quick_init(self, locals())` at the very beginning of your `__init__` method.

2. **Handle Non-Serializable Resources**: Be careful with resources that can't be pickled (open files, database connections, etc.).

3. **Consistent Parameters**: Keep constructor arguments consistent when updating code to ensure older saved states can be loaded.

4. **Test Serialization**: Explicitly test that your serializable classes can be correctly saved and loaded.

Sources: [rllab/core/serializable.py:11-34]()

## Advanced Techniques

### Handling Special Cases

For classes with special serialization needs, you can override `__getstate__` and `__setstate__`:

```python
def __getstate__(self):
    state = Serializable.__getstate__(self)
    state['special_data'] = handle_special_data(self.special_resource)
    return state

def __setstate__(self, state):
    Serializable.__setstate__(self, state)
    self.special_resource = reconstruct_special_data(state['special_data'])
```

### Version Compatibility

When evolving classes, consider adding default parameters to maintain backward compatibility:

```python
def __init__(self, param1, param2=None, new_param=default_value):
    Serializable.quick_init(self, locals())
    # ...
```

---

# Page: Logging and Visualization

# Logging and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllab/envs/mujoco/swimmer_env.py](rllab/envs/mujoco/swimmer_env.py)
- [rllab/envs/normalized_env.py](rllab/envs/normalized_env.py)
- [rllab/envs/proxy_env.py](rllab/envs/proxy_env.py)
- [rllab/misc/logger.py](rllab/misc/logger.py)
- [rllab/sampler/utils.py](rllab/sampler/utils.py)
- [scripts/sim_policy.py](scripts/sim_policy.py)

</details>



This document describes the logging and visualization capabilities within rllab, which are essential for monitoring training progress, analyzing experimental results, and visualizing trained policies. The logging system enables tracking of metrics and experiment parameters, while visualization tools allow for rendering of environment and policy behavior.

For information about experiment configuration and instrumentation, see [Experiment Instrumentation](#4.1). For details on serialization capabilities, refer to [Serialization and Cloning](#6.1).

## 1. Logger System

The rllab logger system provides a flexible framework for recording both textual and tabular data during experiments. It is primarily implemented in the `logger.py` module.

```mermaid
flowchart TD
    subgraph "Logger System"
        logFunc["log()"]
        recordTabular["record_tabular()"]
        dumpTabular["dump_tabular()"]
        recordMiscStat["record_tabular_misc_stat()"]
        
        prefixContext["prefix() Context"]
        tabularContext["tabular_prefix() Context"]
        
        snapshotConfig["set_snapshot_mode()/set_snapshot_gap()"]
        saveParams["save_itr_params()"]
    end
    
    subgraph "Output Destinations"
        stdout["Standard Output"]
        textFiles["Text Log Files"]
        csvFiles["CSV Files"]
        snapshotFiles["Parameter Snapshots (.pkl)"]
    end
    
    logFunc --> stdout
    logFunc --> textFiles
    recordTabular --> dumpTabular
    dumpTabular --> stdout
    dumpTabular --> csvFiles
    recordMiscStat --> recordTabular
    
    prefixContext --> logFunc
    tabularContext --> recordTabular
    
    snapshotConfig --> saveParams
    saveParams --> snapshotFiles
```

Sources: [rllab/misc/logger.py:1-349]()

### 1.1 Text Logging

Text logging captures general messages, warnings, and debugging information. The primary function is `log()`:

```python
log(s, with_prefix=True, with_timestamp=True, color=None)
```

Key features:
- Automatic timestamp addition
- Support for nested prefixes
- Output to both console and configured log files
- Optional color formatting

Example usage:
```python
from rllab.misc import logger
logger.log("Starting training process")
```

To add prefixes for better log organization:

```python
with logger.prefix("TRPO|"):
    logger.log("Iteration 1 started")
```

Sources: [rllab/misc/logger.py:113-129]()

### 1.2 Tabular Logging

Tabular logging is used to record metrics and statistics in a structured format, typically for plotting performance curves and creating results tables.

```mermaid
flowchart LR
    subgraph "Tabular Logging Process"
        record["record_tabular()"]
        recordStat["record_tabular_misc_stat()"]
        dump["dump_tabular()"]
    end
    
    subgraph "Output Formats"
        console["Console Table"]
        csv["CSV Files"]
    end
    
    values["Metric Values"] --> record
    valueArrays["Arrays of Values"] --> recordStat
    recordStat --> record
    record --> dump
    dump --> console
    dump --> csv
```

Key functions:
- `record_tabular(key, val)`: Records a single key-value pair
- `record_tabular_misc_stat(key, values)`: Records statistical metrics (mean, min, max, etc.) for an array of values
- `dump_tabular()`: Outputs all recorded tabular data and clears the internal buffer

Example usage:
```python
logger.record_tabular("Iteration", 1)
logger.record_tabular("AverageReturn", 10.5)
logger.record_tabular_misc_stat("Returns", [10.1, 9.8, 11.6])
logger.dump_tabular()
```

Sources: [rllab/misc/logger.py:132-207](), [rllab/misc/logger.py:330-348]()

### 1.3 Snapshot System

The snapshot system saves algorithm parameters and policy weights during training, enabling checkpoint restoration and policy visualization after training.

```python
set_snapshot_dir(dir_name)       # Set directory for snapshots
set_snapshot_mode(mode)          # Set mode: 'all', 'last', 'gap', 'none'
set_snapshot_gap(gap)            # Set iteration gap between snapshots
save_itr_params(itr, params)     # Save parameters at iteration
```

Snapshot modes:
- `all`: Save parameters at every iteration
- `last`: Only keep the most recent parameters
- `gap`: Save parameters every N iterations
- `none`: Don't save any parameters

Sources: [rllab/misc/logger.py:80-232]()

## 2. Environment Diagnostics

Environments can implement custom diagnostic logging to track domain-specific metrics.

```mermaid
flowchart TD
    subgraph "Environment Diagnostics"
        logDiagnostics["env.log_diagnostics(paths)"]
        proxyEnvDiagnostics["ProxyEnv.log_diagnostics(paths)"]
        specificDiagnostics["SwimmerEnv.log_diagnostics(paths)"]
    end
    
    subgraph "Logged Metrics"
        metrics["Environment-specific Metrics"]
    end
    
    logDiagnostics --> proxyEnvDiagnostics
    proxyEnvDiagnostics --> specificDiagnostics
    specificDiagnostics --> metrics
```

Environments can implement the `log_diagnostics` method to calculate and record domain-specific metrics:

```python
def log_diagnostics(self, paths):
    # Calculate metrics from collected paths
    # Record them using logger.record_tabular()
```

Example from SwimmerEnv:
```python
@overrides
def log_diagnostics(self, paths):
    if len(paths) > 0:
        progs = [
            path["observations"][-1][-3] - path["observations"][0][-3]
            for path in paths
        ]
        logger.record_tabular('AverageForwardProgress', np.mean(progs))
        logger.record_tabular('MaxForwardProgress', np.max(progs))
        logger.record_tabular('MinForwardProgress', np.min(progs))
        logger.record_tabular('StdForwardProgress', np.std(progs))
```

Sources: [rllab/envs/mujoco/swimmer_env.py:47-62](), [rllab/envs/proxy_env.py:31-32]()

## 3. Policy Visualization

rllab provides tools for visualizing trained policies by simulating them in their environments.

```mermaid
flowchart TD
    subgraph "Policy Visualization System"
        simPolicy["sim_policy.py Script"]
        rolloutFunc["rollout() Function"]
        envRender["env.render()"]
    end
    
    policyFile["Saved Policy (.pkl)"] --> simPolicy
    simPolicy --> rolloutFunc
    rolloutFunc -- "When animated=True" --> envRender
    
    subgraph "Visualization Controls"
        maxPathLength["Max Path Length"]
        speedup["Animation Speedup"]
    end
    
    maxPathLength --> rolloutFunc
    speedup --> rolloutFunc
```

### 3.1 Rollout Function

The core of policy visualization is the `rollout()` function in the sampler utilities:

```python
def rollout(env, agent, max_path_length=np.inf, animated=False, speedup=1,
            always_return_paths=False):
    # Execute policy in environment
    # Optionally render each step
    # Return collected data
```

Parameters:
- `env`: The environment to simulate in
- `agent`: The policy to execute
- `max_path_length`: Maximum number of timesteps to simulate
- `animated`: Whether to render the environment
- `speedup`: Controls animation speed (higher values = faster)

Sources: [rllab/sampler/utils.py:6-43]()

### 3.2 Simulating Policies

The `sim_policy.py` script provides a convenient command-line interface for visualizing trained policies:

```bash
python scripts/sim_policy.py path/to/params.pkl --max_path_length 1000 --speedup 2
```

This script:
1. Loads a saved policy and environment
2. Repeatedly executes the policy with visualization
3. Allows the user to continue or stop after each rollout

Sources: [scripts/sim_policy.py:1-33]()

## 4. Integration with the Experiment System

The logging and visualization systems integrate with rllab's experiment system to provide a complete workflow from training to analysis.

```mermaid
flowchart TD
    subgraph "Experiment Execution"
        runExpLite["run_experiment_lite()"]
        algo["Algorithm.train()"]
        loggingCalls["Logging Calls"]
        snapshots["Parameter Snapshots"]
    end
    
    subgraph "Post-Training"
        analysis["Data Analysis"]
        visualization["Policy Visualization"]
    end
    
    runExpLite --> algo
    algo --> loggingCalls
    algo --> snapshots
    
    loggingCalls --> analysis
    snapshots --> visualization
```

During execution:
1. The algorithm records metrics via `logger.record_tabular()`
2. Environment-specific metrics are recorded via `env.log_diagnostics()`
3. Parameters are saved via `logger.save_itr_params()`

After training:
1. CSV logs can be analyzed for performance metrics
2. Saved policies can be visualized using `sim_policy.py`
3. Snapshots can be used to resume training or fine-tune policies

Sources: [rllab/misc/logger.py:216-232]()

## 5. Using Logging in Custom Environments

Custom environments should implement the `log_diagnostics` method to record environment-specific metrics that help evaluate policy performance.

Example template:

```python
def log_diagnostics(self, paths):
    """
    Log environment-specific metrics
    
    Args:
        paths: List of trajectories/rollouts collected during sampling
    """
    if len(paths) > 0:
        # Calculate metrics from paths
        metrics = [calculate_metric(path) for path in paths]
        
        # Log statistics about these metrics
        logger.record_tabular('MetricName', np.mean(metrics))
        logger.record_tabular_misc_stat('MetricName', metrics)
    else:
        # Handle case with no paths
        logger.record_tabular('MetricName', np.nan)
```

Sources: [rllab/envs/mujoco/swimmer_env.py:47-62]()

## 6. Normalized Environment Logging

The `NormalizedEnv` wrapper provides observation and reward normalization, which can help with training stability. It includes diagnostic logging capabilities that can track normalization statistics.

```mermaid
flowchart LR
    subgraph "NormalizedEnv Wrapper"
        normalize["NormalizedEnv"]
        obsStats["Observation Statistics"]
        rewardStats["Reward Statistics"]
        logDiag["log_diagnostics()"]
    end
    
    environment["Original Environment"] --> normalize
    normalize -- "Updates" --> obsStats
    normalize -- "Updates" --> rewardStats
    paths["Collected Paths"] --> logDiag
    logDiag -- "Records" --> obsStats
    logDiag -- "Records" --> rewardStats
```

The `NormalizedEnv` wrapper:
1. Tracks running statistics of observations and rewards
2. Normalizes values based on these statistics
3. Can log these statistics through its `log_diagnostics` method

Sources: [rllab/envs/normalized_env.py:1-103]()

## 7. Best Practices

Here are some recommended practices for using rllab's logging and visualization systems:

1. **Consistent Metrics**: Record the same metrics across experiments for easy comparison
2. **Use Statistical Logging**: Use `record_tabular_misc_stat()` to get detailed statistics
3. **Environment-Specific Diagnostics**: Implement `log_diagnostics` in custom environments
4. **Regular Snapshots**: Configure snapshot frequency based on experiment length
5. **Log Hyperparameters**: Record algorithm hyperparameters for reproducibility
6. **Use Prefixes**: Organize logs using the prefix context managers

Sources: [rllab/misc/logger.py:1-349](), [rllab/envs/mujoco/swimmer_env.py:47-62]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cluster_demo.py](examples/cluster_demo.py)
- [examples/ddpg_cartpole.py](examples/ddpg_cartpole.py)
- [examples/trpo_cartpole_recurrent.py](examples/trpo_cartpole_recurrent.py)
- [examples/trpo_gym_cartpole.py](examples/trpo_gym_cartpole.py)
- [examples/trpo_gym_pendulum.py](examples/trpo_gym_pendulum.py)
- [examples/trpo_gym_tf_cartpole.py](examples/trpo_gym_tf_cartpole.py)

</details>



This page provides a collection of practical examples and tutorials for using rllab in reinforcement learning tasks. These examples demonstrate how to implement different algorithms, work with various environments, and utilize rllab's experiment management features. For information on specific components like environments, policies, or algorithms, please refer to their respective documentation pages in the [Core Components](#3) section.

## Common Example Structure

Most examples in rllab follow a consistent structure with these key elements:

```mermaid
graph TD
    A["Import rllab components"] --> B["Define run_task function"]
    B --> C["Create and normalize environment"]
    B --> D["Initialize policy"]
    B --> E["Set up baseline"]
    C & D & E --> F["Configure algorithm"]
    F --> G["Train agent"]
    B --> H["Call run_experiment_lite"]
```

This structure allows for clean separation of experiment configuration from execution, enabling features like hyperparameter tuning and distributed execution.

Sources: [examples/trpo_gym_cartpole.py:1-49](), [examples/trpo_gym_pendulum.py:1-48]()

## Basic Algorithm Examples

### TRPO with Discrete Action Spaces (CartPole)

The CartPole example demonstrates using Trust Region Policy Optimization (TRPO) with an environment that has a discrete action space:

```mermaid
graph LR
    ENV["GymEnv (CartPole-v0)"] --> NORM["normalize()"]
    NORM --> TRPO["TRPO algorithm"]
    POL["CategoricalMLPPolicy"] --> TRPO
    BASE["LinearFeatureBaseline"] --> TRPO
    TRPO --> TRAIN["algo.train()"]
```

Key components:
- `GymEnv` for OpenAI Gym integration
- `normalize` wrapper for observation/reward normalization
- `CategoricalMLPPolicy` for discrete action spaces
- `LinearFeatureBaseline` for value function approximation

Sources: [examples/trpo_gym_cartpole.py:1-36]()

### TRPO with Continuous Action Spaces (Pendulum)

The Pendulum example demonstrates TRPO with a continuous action space environment:

```mermaid
graph LR
    ENV["GymEnv (Pendulum-v0)"] --> NORM["normalize()"]
    NORM --> TRPO["TRPO algorithm"]
    POL["GaussianMLPPolicy"] --> TRPO
    BASE["LinearFeatureBaseline"] --> TRPO
    TRPO --> TRAIN["algo.train()"]
```

Key components:
- `GaussianMLPPolicy` for continuous action spaces (instead of `CategoricalMLPPolicy`)
- Same baseline and algorithm structure as the discrete case

Sources: [examples/trpo_gym_pendulum.py:1-36]()

### Comparison of Policy Types

| Environment | Action Space | Policy Type | Example File |
|-------------|--------------|-------------|--------------|
| CartPole-v0 | Discrete | `CategoricalMLPPolicy` | trpo_gym_cartpole.py |
| Pendulum-v0 | Continuous | `GaussianMLPPolicy` | trpo_gym_pendulum.py |

### DDPG Example

Deep Deterministic Policy Gradient (DDPG) is an off-policy algorithm designed for continuous action spaces:

```mermaid
graph TD
    ENV["CartpoleEnv"] --> NORM["normalize()"]
    NORM --> DDPG["DDPG algorithm"]
    POL["DeterministicMLPPolicy"] --> DDPG
    QF["ContinuousMLPQFunction"] --> DDPG
    ES["OUStrategy"] --> DDPG
    DDPG --> TRAIN["algo.train()"]
```

Key components:
- `DeterministicMLPPolicy` instead of stochastic policies
- `OUStrategy` for exploration (Ornstein-Uhlenbeck process)
- `ContinuousMLPQFunction` for Q-value estimation

Sources: [examples/ddpg_cartpole.py:1-40]()

## Advanced Usage Examples

### Recurrent Policies

rllab supports recurrent neural network policies for environments with partial observability:

```mermaid
graph LR
    ENV["CartpoleEnv"] --> NORM["normalize()"]
    NORM --> TRPO["TRPO algorithm"]
    POL["GaussianGRUPolicy"] --> TRPO
    BASE["LinearFeatureBaseline"] --> TRPO
    OPT["ConjugateGradientOptimizer"] --> TRPO
    TRPO --> TRAIN["algo.train()"]
```

Key differences from standard examples:
- `GaussianGRUPolicy` instead of MLP policies
- Custom optimizer configuration with finite difference Hessian-vector product approach

Sources: [examples/trpo_cartpole_recurrent.py:1-37]()

### TensorFlow Integration

rllab provides TensorFlow integration through the `sandbox.rocky.tf` module:

```mermaid
graph TD
    GYM["GymEnv (CartPole-v0)"] --> NORM["normalize()"]
    NORM --> TFENV["TfEnv wrapper"]
    TFENV --> TRPO["TF TRPO algorithm"]
    POL["TF CategoricalMLPPolicy"] --> TRPO
    BASE["LinearFeatureBaseline"] --> TRPO
    TRPO --> TRAIN["algo.train()"]
```

Key differences:
- `TfEnv` wrapper for environments
- TensorFlow-specific policy implementation from `sandbox.rocky.tf.policies`
- TensorFlow-specific algorithm implementation from `sandbox.rocky.tf.algos`

Sources: [examples/trpo_gym_tf_cartpole.py:1-42]()

## Experiment Management

### Hyperparameter Sweeps

The `cluster_demo.py` example demonstrates how to run multiple experiments with different hyperparameters:

```mermaid
graph TD
    HP["Hyperparameter Loop"] --> EXP["run_experiment_lite"]
    TASK["run_task function"] --> EXP
    EXP -- "mode=ec2" --> CLOUD["EC2 Execution"]
    EXP -- "mode=local" --> LOCAL["Local Execution"]
    VARIANT["variant dictionary"] --> TASK
```

The example shows:
- Nested loops for hyperparameter combinations
- Passing parameters through the `variant` dictionary
- Configuring execution mode (local or EC2)

Sources: [examples/cluster_demo.py:10-54]()

### Common `run_experiment_lite` Parameters

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `n_parallel` | Number of parallel workers for sampling | 1, 4, 8 |
| `snapshot_mode` | When to save snapshots | "last", "all", "gap" |
| `seed` | Random seed for reproducibility | 1, 42, etc. |
| `mode` | Execution mode | "local", "ec2", "docker" |
| `variant` | Dictionary of experiment-specific parameters | `dict(step_size=0.01)` |
| `plot` | Enable plotting (commented out in examples) | True, False |

Sources: [examples/trpo_gym_cartpole.py:39-49](), [examples/cluster_demo.py:38-53]()

## Component Interaction in Examples

This diagram illustrates how the components interact in a typical rllab experiment:

```mermaid
graph TD
    ENV["Environment (GymEnv/CartpoleEnv)"]
    POL["Policy (GaussianMLPPolicy, etc.)"]
    BASE["Baseline (LinearFeatureBaseline)"]
    ALGO["Algorithm (TRPO, DDPG)"]
    SAMP["Sampler (inside algorithm)"]
    EXP["Experiment Runner (run_experiment_lite)"]

    ENV -- "observations" --> POL
    POL -- "actions" --> ENV
    ENV -- "rewards, next states" --> ALGO
    BASE -- "value estimates" --> ALGO
    ALGO -- "policy updates" --> POL
    ALGO -- "collect samples" --> SAMP
    SAMP -- "interacts with" --> ENV
    SAMP -- "executes" --> POL
    EXP -- "configures" --> ALGO
    EXP -- "executes" --> ALGO
```

This diagram shows the flow of information and control in a typical reinforcement learning experiment using rllab.

Sources: [examples/trpo_gym_cartpole.py:9-36](), [examples/ddpg_cartpole.py:10-40]()

## Example Code Workflow

The general workflow for an rllab example follows this pattern:

```mermaid
graph TD
    A["1. Define run_task function"] --> B["2. Create environment"]
    B --> C["3. Initialize policy"]
    C --> D["4. Create baseline"]
    D --> E["5. Configure algorithm"]
    E --> F["6. Train agent (algo.train())"]
    A --> G["7. Configure run_experiment_lite"]
    G --> H["8. Execute experiment"]
```

For more detailed information about specific components:
- For environments, see the [Environment System](#3.1) page
- For policies, see the [Policy System](#3.2) page
- For algorithms, see the [Algorithm System](#3.3) page
- For experiment execution, see the [Running Experiments](#4) page

Sources: [examples/trpo_gym_cartpole.py:1-49](), [examples/trpo_gym_pendulum.py:1-48](), [examples/ddpg_cartpole.py:1-52]()

---

# Page: Basic RL Algorithm Examples

# Basic RL Algorithm Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/trpo_gym_cartpole.py](examples/trpo_gym_cartpole.py)
- [examples/trpo_gym_pendulum.py](examples/trpo_gym_pendulum.py)
- [examples/trpo_gym_tf_cartpole.py](examples/trpo_gym_tf_cartpole.py)
- [rllab/algos/ddpg.py](rllab/algos/ddpg.py)

</details>



This page provides step-by-step explanations of the basic reinforcement learning algorithm examples included in the rllab repository. These examples demonstrate how to use core RL algorithms with different environments and action spaces. For more advanced usage patterns, see [Advanced Usage Examples](#7.2).

## Common RL Experiment Structure

All reinforcement learning experiments in rllab follow a similar structure that consists of environment setup, policy creation, baseline setup (if applicable), algorithm initialization, training, and experiment management with `run_experiment_lite`.

```mermaid
graph TD
    subgraph "RL Experiment Components"
        ENV["Environment Setup"]
        POL["Policy Creation"]
        BASE["Baseline Setup"]
        ALG["Algorithm Initialization"]
        TRAIN["Algorithm Training"]
        RUN["run_experiment_lite"]
    end
    
    ENV --> POL
    ENV --> BASE
    POL --> ALG
    BASE --> ALG
    ENV --> ALG
    ALG --> TRAIN
    TRAIN --> RUN
```

Sources: [examples/trpo_gym_cartpole.py](), [examples/trpo_gym_pendulum.py]()

## TRPO Examples

Trust Region Policy Optimization (TRPO) is a policy gradient method implemented in rllab. The repository includes several example scripts demonstrating how to use TRPO with different environments and action spaces.

### CartPole Example (Discrete Action Space)

The `trpo_gym_cartpole.py` example demonstrates using TRPO with the CartPole environment from OpenAI Gym, which has a discrete action space.

```mermaid
graph TD
    subgraph "TRPO CartPole Example"
        ENV["GymEnv('CartPole-v0')"]
        NORM["normalize()"]
        POL["CategoricalMLPPolicy"]
        BASE["LinearFeatureBaseline"]
        TRPO["TRPO Algorithm"]
        RUN["run_experiment_lite"]
    end
    
    ENV --> NORM
    NORM -->|"env_spec"| POL
    NORM -->|"env_spec"| BASE
    NORM -->|"env"| TRPO
    POL -->|"policy"| TRPO
    BASE -->|"baseline"| TRPO
    TRPO -->|"algo.train()"| RUN
```

Key components of the `trpo_gym_cartpole.py` example:

1. **Environment Setup**: Creates a normalized Gym CartPole environment
   ```python
   env = normalize(GymEnv("CartPole-v0"))
   ```

2. **Policy**: Uses a categorical MLP policy for discrete action spaces
   ```python
   policy = CategoricalMLPPolicy(
       env_spec=env.spec,
       hidden_sizes=(32, 32)
   )
   ```

3. **Baseline**: Uses a linear feature baseline for variance reduction
   ```python
   baseline = LinearFeatureBaseline(env_spec=env.spec)
   ```

4. **Algorithm**: Configures TRPO with appropriate parameters
   ```python
   algo = TRPO(
       env=env,
       policy=policy,
       baseline=baseline,
       batch_size=4000,
       max_path_length=env.horizon,
       n_itr=50,
       discount=0.99,
       step_size=0.01,
   )
   ```

5. **Training**: Calls the training function
   ```python
   algo.train()
   ```

6. **Experiment Management**: Uses `run_experiment_lite` to handle execution
   ```python
   run_experiment_lite(
       run_task,
       n_parallel=1,
       snapshot_mode="last",
       seed=1,
   )
   ```

Sources: [examples/trpo_gym_cartpole.py]()

### Pendulum Example (Continuous Action Space)

The `trpo_gym_pendulum.py` example demonstrates using TRPO with the Pendulum environment, which has a continuous action space.

```mermaid
graph TD
    subgraph "TRPO Pendulum Example"
        ENV["GymEnv('Pendulum-v0')"]
        NORM["normalize()"]
        POL["GaussianMLPPolicy"]
        BASE["LinearFeatureBaseline"]
        TRPO["TRPO Algorithm"]
        RUN["run_experiment_lite"]
    end
    
    ENV --> NORM
    NORM -->|"env_spec"| POL
    NORM -->|"env_spec"| BASE
    NORM -->|"env"| TRPO
    POL -->|"policy"| TRPO
    BASE -->|"baseline"| TRPO
    TRPO -->|"algo.train()"| RUN
```

The key difference from the CartPole example is the use of a `GaussianMLPPolicy` instead of a `CategoricalMLPPolicy`, which is appropriate for continuous action spaces:

```python
policy = GaussianMLPPolicy(
    env_spec=env.spec,
    hidden_sizes=(32, 32)
)
```

Sources: [examples/trpo_gym_pendulum.py]()

### TensorFlow TRPO Example

The `trpo_gym_tf_cartpole.py` example demonstrates the TensorFlow implementation of TRPO from the sandbox module.

```mermaid
graph TD
    subgraph "TF TRPO CartPole Example"
        ENV["GymEnv('CartPole-v0')"]
        NORM["normalize()"]
        TFENV["TfEnv()"]
        POL["CategoricalMLPPolicy (TF)"]
        BASE["LinearFeatureBaseline"]
        TRPO["TRPO Algorithm (TF)"]
        RUN["run_experiment_lite"]
    end
    
    ENV --> NORM
    NORM --> TFENV
    TFENV -->|"env_spec"| POL
    TFENV -->|"env_spec"| BASE
    TFENV -->|"env"| TRPO
    POL -->|"policy"| TRPO
    BASE -->|"baseline"| TRPO
    TRPO -->|"algo.train()"| RUN
```

Key differences from the standard implementation:

1. **TF Environment Wrapper**: Wraps the normalized environment in a `TfEnv`
   ```python
   env = TfEnv(normalize(GymEnv("CartPole-v0", force_reset=True)))
   ```

2. **TensorFlow Imports**: Uses TensorFlow-compatible policies and algorithms from the sandbox
   ```python
   from sandbox.rocky.tf.policies.categorical_mlp_policy import CategoricalMLPPolicy
   from sandbox.rocky.tf.algos.trpo import TRPO
   ```

Sources: [examples/trpo_gym_tf_cartpole.py]()

## DDPG Algorithm

The repository includes an implementation of the Deep Deterministic Policy Gradient (DDPG) algorithm in `rllab/algos/ddpg.py`. DDPG is designed for continuous action spaces and uses experience replay for off-policy learning.

```mermaid
graph TD
    subgraph "DDPG Architecture"
        ENV["Environment"]
        POL["Policy Network"]
        QF["Q-Function Network"]
        TARGET_POL["Target Policy"]
        TARGET_QF["Target Q-Function"]
        REPLAY["SimpleReplayPool"]
        ES["Exploration Strategy"]
    end
    
    ENV -->|"observation"| POL
    POL -->|"action"| ENV
    ENV -->|"reward"| QF
    
    REPLAY -->|"batch"| QF
    REPLAY -->|"batch"| POL
    
    QF -->|"soft update"| TARGET_QF
    POL -->|"soft update"| TARGET_POL
    
    ES -->|"exploration noise"| ENV
```

Key components of DDPG:

1. **Replay Buffer (`SimpleReplayPool`)**: Stores transitions (observation, action, reward, next observation) for off-policy learning

2. **Policy Network**: Determines actions based on observations

3. **Q-Function Network**: Estimates action values

4. **Target Networks**: Slowly updated copies of the policy and Q-function for stability

5. **Exploration Strategy**: Adds noise to actions for exploration

The DDPG algorithm is implemented in the `DDPG` class with the main training loop in the `train` method:

```python
algo = DDPG(
    env=env,
    policy=policy,
    qf=qf,
    es=es,
    batch_size=32,
    max_path_length=100,
    epoch_length=1000,
    min_pool_size=10000,
    replay_pool_size=1000000,
    n_epochs=500,
    discount=0.99,
    scale_reward=0.01,
    qf_learning_rate=1e-3,
    policy_learning_rate=1e-4,
)

algo.train()
```

Sources: [rllab/algos/ddpg.py]()

## Running the Examples

You can run any of the included examples using:

```bash
python examples/trpo_gym_cartpole.py
python examples/trpo_gym_pendulum.py
python examples/trpo_gym_tf_cartpole.py
```

## Common Parameters and Configuration

### Algorithm Parameters

| Parameter | Description |
|-----------|-------------|
| `env` | The environment to train in |
| `policy` | The policy to be optimized |
| `baseline` | Baseline for variance reduction (TRPO) |
| `qf` | Q-function (DDPG) |
| `batch_size` | Number of samples per batch/iteration |
| `max_path_length` | Maximum length of a single trajectory |
| `n_itr`/`n_epochs` | Number of iterations/epochs to train |
| `discount` | Discount factor for future rewards |
| `step_size` | Step size for updates (TRPO) |

Sources: [rllab/algos/ddpg.py:89-143](), [examples/trpo_gym_cartpole.py:24-35]()

### Experiment Management with `run_experiment_lite`

`run_experiment_lite` provides several options for running experiments:

| Parameter | Description |
|-----------|-------------|
| `n_parallel` | Number of parallel workers for sampling |
| `snapshot_mode` | When to save snapshots ('last', 'all', etc.) |
| `seed` | Random seed for reproducibility |
| `plot` | Whether to generate plots |

Sources: [examples/trpo_gym_cartpole.py:39-49](), [examples/trpo_gym_pendulum.py:38-48]()

### Matching Policy to Action Space

One of the key considerations when setting up an RL experiment is choosing the appropriate policy for the environment's action space:

| Action Space | Recommended Policy | Example Environment |
|--------------|-------------------|-------------------|
| Discrete | `CategoricalMLPPolicy` | CartPole-v0 |
| Continuous | `GaussianMLPPolicy` | Pendulum-v0 |
| Continuous (DDPG) | `DeterministicMLPPolicy` | Pendulum-v0 |

As noted in the example files:

> "Please note that different environments with different action spaces may require different policies. For example with a Discrete action space, a CategoricalMLPPolicy works, but for a Box action space may need to use a GaussianMLPPolicy."

Sources: [examples/trpo_gym_cartpole.py:10-13](), [examples/trpo_gym_pendulum.py:10-12]()

### Using Examples as Templates

To adapt the examples for your own experiments:

1. **Change the environment**: Replace the environment with your target environment
   ```python
   env = normalize(GymEnv("YourEnvironment-v0"))
   ```

2. **Adjust policy type**: Choose the appropriate policy type for your environment's action space
   ```python
   # For discrete action spaces
   policy = CategoricalMLPPolicy(env_spec=env.spec, hidden_sizes=(64, 64))
   
   # For continuous action spaces
   policy = GaussianMLPPolicy(env_spec=env.spec, hidden_sizes=(64, 64))
   ```

3. **Tune hyperparameters**: Adjust batch size, learning rate, etc., for your specific problem
   ```python
   algo = TRPO(
       # ...
       batch_size=8000,  # Adjust as needed
       n_itr=100,        # More iterations
       step_size=0.02,   # Different step size
       # ...
   )
   ```

4. **Enable plotting**: Uncomment the plot parameters to visualize training progress
   ```python
   algo = TRPO(
       # ...
       plot=True,
   )
   
   run_experiment_lite(
       # ...
       plot=True,
   )
   ```

---

# Page: Advanced Usage Examples

# Advanced Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/alexbeloi/examples/trpois_cartpole.py](contrib/alexbeloi/examples/trpois_cartpole.py)
- [contrib/alexbeloi/examples/vpgis_cartpole.py](contrib/alexbeloi/examples/vpgis_cartpole.py)
- [contrib/alexbeloi/is_sampler.py](contrib/alexbeloi/is_sampler.py)
- [examples/cluster_demo.py](examples/cluster_demo.py)
- [examples/ddpg_cartpole.py](examples/ddpg_cartpole.py)
- [examples/trpo_cartpole_recurrent.py](examples/trpo_cartpole_recurrent.py)

</details>



This document provides advanced examples and detailed walkthroughs for users who have mastered the basic functionality of rllab. These examples demonstrate more complex scenarios, advanced algorithms, and specialized techniques not covered in the basic examples. For basic reinforcement learning algorithm examples, see [Basic RL Algorithm Examples](#7.1).

## Distributed Experiment Execution

rllab supports running experiments across multiple instances, particularly on Amazon EC2. This functionality allows for efficient hyperparameter tuning and algorithm comparison.

### EC2 Cluster Example

The following diagram illustrates the workflow for running distributed experiments on EC2:

```mermaid
graph TD
    subgraph "Local Machine"
        A["run_experiment_lite"] --> B["experiment configuration"]
        B --> C["variant generation"]
        C --> D["launch instances"]
    end
    
    subgraph "AWS EC2"
        D --> E["EC2 instance 1"]
        D --> F["EC2 instance 2"]
        D --> G["EC2 instance n"]
        
        E --> H["experiment with variant 1"]
        F --> I["experiment with variant 2"]
        G --> J["experiment with variant n"]
        
        H --> K["results/snapshots"]
        I --> K
        J --> K
    end
    
    K --> L["S3 storage"]
    L --> M["analysis"]
```

The cluster demo example in `examples/cluster_demo.py` demonstrates how to run the same experiment with different hyperparameters across multiple EC2 instances. Key aspects include:

1. **Experiment Definition**: The `run_task` function defines the core experiment logic
2. **Parameter Variants**: Nested loops create variants for step sizes and random seeds
3. **Execution Mode**: The `mode="ec2"` parameter tells rllab to execute on EC2 instead of locally

```python
# Experiment configuration
for step_size in [0.01, 0.05, 0.1]:
    for seed in [1, 11, 21, 31, 41]:
        run_experiment_lite(
            run_task,
            exp_prefix="first_exp",
            n_parallel=1,
            snapshot_mode="last",
            seed=seed,
            mode="ec2",
            variant=dict(step_size=step_size, seed=seed)
        )
```

Sources: [examples/cluster_demo.py:36-54]()

## Importance Sampling

Importance sampling is an advanced technique that allows reuse of previously collected samples by reweighting them according to the current policy. This can improve sample efficiency significantly.

### How Importance Sampling Works

```mermaid
graph TD
    subgraph "Standard Sampling"
        A1["Current Policy"] --> B1["Environment Interaction"]
        B1 --> C1["New Samples"]
        C1 --> D1["Policy Update"]
        D1 --> A1
    end
    
    subgraph "Importance Sampling"
        A2["Current Policy"] --> B2["Sample Reweighting"]
        E["Historical Samples"] --> B2
        F["Historical Policy"] --> B2
        B2 --> C2["Weighted Samples"]
        C2 --> D2["Policy Update"]
        D2 --> G["Environment Interaction"]
        G --> H["New Samples"]
        H --> E
        D2 --> A2
    end
```

### ISSampler Implementation

The `ISSampler` extends the standard `BatchSampler` to alternate between conventional sampling and importance sampling iterations. This implementation allows for:

1. **Sample Reuse**: Leverages previous samples to reduce environment interactions
2. **Alternating Iterations**: Switches between standard and importance sampling
3. **Variance Control**: Parameters to control importance weights and effective sample size

Key configuration parameters include:

| Parameter | Description |
|-----------|-------------|
| `n_backtrack` | Number of past policies to update from |
| `n_is_pretrain` | Number of importance sampling iterations at beginning of training |
| `skip_is_itrs` | Flag to disable importance sampling iterations |
| `hist_variance_penalty` | Penalty to reduce variance in historical policy |
| `max_is_ratio` | Maximum allowed importance sampling ratio |
| `ess_threshold` | Minimum effective sample size required |

Sources: [contrib/alexbeloi/is_sampler.py:7-173]()

### Example Usage with TRPO and VPG

The importance sampling technique can be applied to various algorithms. Two examples are provided in the codebase:

1. **TRPO with Importance Sampling**:
```python
algo = TRPO(
    env=env,
    policy=policy,
    baseline=baseline,
    batch_size=4000,
    max_path_length=100,
    n_itr=200,
    discount=0.99,
    step_size=0.01,
    sampler_cls=ISSampler,
    sampler_args=dict(n_backtrack=1),
)
```

2. **VPG with Importance Sampling**:
```python
algo = VPG(
    env=env,
    policy=policy,
    baseline=baseline,
    batch_size=4000,
    max_path_length=100,
    n_itr=40,
    discount=0.99,
    step_size=0.01,
    sampler_cls=ISSampler,
    sampler_args=dict(n_backtrack=1),
)
```

These examples demonstrate how to configure an algorithm to use the importance sampling sampler by:
- Specifying `sampler_cls=ISSampler`
- Configuring sampler behavior with `sampler_args`

Sources: [contrib/alexbeloi/examples/trpois_cartpole.py:30-42](), [contrib/alexbeloi/examples/vpgis_cartpole.py:23-34]()

## Recurrent Policies

Recurrent neural networks can capture temporal dependencies in sequential decision-making problems. rllab provides implementations for recurrent policies like GRU and LSTM.

### Architecture of Recurrent Policies

```mermaid
graph TD
    subgraph "Standard MLP Policy"
        A1["Observation"] --> B1["Hidden Layer 1"]
        B1 --> C1["Hidden Layer 2"]
        C1 --> D1["Action Distribution Parameters"]
    end
    
    subgraph "Recurrent Policy"
        A2["Observation Sequence"] --> B2["GRU/LSTM Cell"]
        E["Previous Hidden State"] --> B2
        B2 --> F["New Hidden State"]
        F --> G["Action Distribution Parameters"]
        F -- "Next timestep" --> E
    end
```

### Example with GRU Policy

The example in `examples/trpo_cartpole_recurrent.py` demonstrates using a GRU-based policy with TRPO:

```python
policy = GaussianGRUPolicy(
    env_spec=env.spec,
)

algo = TRPO(
    env=env,
    policy=policy,
    baseline=baseline,
    batch_size=4000,
    max_path_length=100,
    n_itr=10,
    discount=0.99,
    step_size=0.01,
    optimizer=ConjugateGradientOptimizer(hvp_approach=FiniteDifferenceHvp(base_eps=1e-5))
)
```

Key considerations when using recurrent policies:
1. Recurrent policies maintain an internal state that tracks temporal information
2. Sequences of observations are processed rather than individual observations
3. The optimizer may need special configuration to handle the recurrent structure

Sources: [examples/trpo_cartpole_recurrent.py:10-30]()

## Deep Deterministic Policy Gradient (DDPG)

DDPG is an off-policy algorithm suitable for continuous action spaces, combining insights from DQN and deterministic policy gradients.

### DDPG Architecture

```mermaid
graph TD
    subgraph "DDPG Components"
        A["Environment"] --> B["Experience"]
        B --> C["Replay Buffer"]
        C --> D["Mini-batch Sampling"]
        D --> E["Critic Network\n(Q-function)"]
        D --> F["Actor Network\n(Policy)"]
        E --> G["Critic Update"]
        G --> E
        E --> H["Policy Gradient"]
        H --> F
        F --> I["Action Selection"]
        I --> A
        J["Exploration Strategy"] --> I
    end
```

### Implementation Components

The DDPG implementation in rllab requires several components:

1. **Deterministic Policy**: Uses `DeterministicMLPPolicy` instead of stochastic policies
2. **Q-Function**: Implemented as `ContinuousMLPQFunction`
3. **Exploration Strategy**: Uses `OUStrategy` (Ornstein-Uhlenbeck process) for exploration
4. **Experience Replay**: Collects experiences in a replay buffer

Example configuration:

```python
policy = DeterministicMLPPolicy(
    env_spec=env.spec,
    hidden_sizes=(32, 32)
)

es = OUStrategy(env_spec=env.spec)

qf = ContinuousMLPQFunction(env_spec=env.spec)

algo = DDPG(
    env=env,
    policy=policy,
    es=es,
    qf=qf,
    batch_size=32,
    max_path_length=100,
    epoch_length=1000,
    min_pool_size=10000,
    n_epochs=1000,
    discount=0.99,
    scale_reward=0.01,
    qf_learning_rate=1e-3,
    policy_learning_rate=1e-4,
)
```

DDPG-specific parameters:
- `batch_size`: Mini-batch size for training
- `epoch_length`: Steps per epoch
- `min_pool_size`: Minimum replay buffer size before training
- `scale_reward`: Factor to scale rewards (helps with stability)
- `qf_learning_rate` and `policy_learning_rate`: Separate learning rates for critic and actor

Sources: [examples/ddpg_cartpole.py:10-40]()

## Advanced Experiment Configuration

For complex experimental scenarios, rllab provides tools to generate parameter variants and manage experiment execution.

### Variant Generation

The variant generation system allows systematic exploration of hyperparameters:

```mermaid
graph LR
    subgraph "Variant Generation System"
        A["Parameter Ranges"] --> B["VariantGenerator"]
        B --> C["Variant 1"]
        B --> D["Variant 2"]
        B --> E["..."]
        B --> F["Variant N"]
        
        C --> G["run_experiment_lite"]
        D --> G
        E --> G
        F --> G
    end
```

In the cluster demo example, variants are manually generated with nested loops, but the `VariantGenerator` class provides a more flexible approach for complex parameter spaces.

Sources: [examples/cluster_demo.py:36-54]()

### Experiment Execution Modes

rllab supports multiple execution modes through the `run_experiment_lite` function:

| Mode | Description |
|------|-------------|
| `local` | Run on local machine |
| `ec2` | Run on Amazon EC2 instances |
| `docker` | Run in Docker containers |
| `kubernetes` | Run on Kubernetes cluster |

Each mode has specific configuration parameters. For example, EC2 mode can be configured with instance type, spot price, and region.

```python
run_experiment_lite(
    run_task,
    exp_prefix="experiment_name",
    n_parallel=1,
    snapshot_mode="last",
    seed=1,
    mode="ec2",
    # EC2-specific parameters
    # region="us-west-1",
    # instance_type="c4.xlarge",
    # spot_price=0.3,
)
```

Sources: [examples/cluster_demo.py:36-54]()