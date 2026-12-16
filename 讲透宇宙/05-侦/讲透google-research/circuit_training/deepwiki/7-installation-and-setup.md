<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/circuit_training · page 7 Installation and Setup · fetched 2026-11-24 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/PRETRAINING.md](docs/PRETRAINING.md)
- [tools/bootstrap_dreamplace_build.sh](tools/bootstrap_dreamplace_build.sh)
- [tools/build_dreamplace.sh](tools/build_dreamplace.sh)
- [tools/docker/ubuntu_ci](tools/docker/ubuntu_ci)
- [tools/docker/ubuntu_circuit_training](tools/docker/ubuntu_circuit_training)
- [tools/docker/ubuntu_dreamplace_build](tools/docker/ubuntu_dreamplace_build)
- [tox.ini](tox.ini)

</details>



This page provides detailed instructions for installing and configuring the Circuit Training environment. Circuit Training requires specific dependencies and can be installed using Docker (recommended) or locally. For instructions on how to run training after installation, see the [Training Pipeline](#4).

## System Requirements

- **Operating System**: Linux-based OS only
- **Python Version**: Python 3.9 or greater
- **Hardware Requirements**: 
  - For training: GPU recommended (CUDA compatible)
  - For inference: CPU is sufficient

## Installation Options

There are two methods for installing Circuit Training:

1. **Docker-based installation** (Highly Recommended): Provides a consistent environment with all dependencies pre-configured
2. **Local installation**: Direct installation on your system

Both methods are available for stable releases or development (HEAD) versions.

```mermaid
flowchart LR
    subgraph "Installation Methods"
        Docker["Docker\nInstallation"]
        Local["Local\nInstallation"]
    end
    
    subgraph "Version Choices"
        Stable["Stable Release"]
        HEAD["Development (HEAD)"]
    end
    
    User(["User"]) --> Docker
    User --> Local
    Docker --> Stable
    Docker --> HEAD
    Local --> Stable
    Local --> HEAD
    
    Stable --> Setup["Environment\nSetup"]
    HEAD --> Setup
    
    Setup --> Verify["Verification\n(Running Tests)"]
```

Sources: [README.md:79-99]()

## Docker-based Installation (Recommended)

The Docker-based installation provides a consistent environment with all dependencies pre-configured. This is the recommended approach to avoid compatibility issues.

### Preliminary Setup

Before proceeding with installation, set the following environment variables and clone the repository:

```bash
# For stable release
export CT_VERSION=0.0.4
export PYTHON_VERSION=python3.9
export DREAMPLACE_PATTERN=dreamplace_20231214_c5a83e5_${PYTHON_VERSION}.tar.gz
export TF_AGENTS_PIP_VERSION=tf-agents[reverb]

# Clone the repository
git clone https://github.com/google-research/circuit_training.git
git -C $(pwd)/circuit_training checkout r${CT_VERSION}
```

Sources: [README.md:106-119]()

### Building and Testing the Docker Image

```bash
export REPO_ROOT=$(pwd)/circuit_training

# Build the docker image
docker build --pull --no-cache --tag circuit_training:core \
    --build-arg tf_agents_version="${TF_AGENTS_PIP_VERSION}" \
    --build-arg dreamplace_version="${DREAMPLACE_PATTERN}" \
    --build-arg placement_cost_binary="plc_wrapper_main_${CT_VERSION}" \
    -f "${REPO_ROOT}"/tools/docker/ubuntu_circuit_training ${REPO_ROOT}/tools/docker/

# Run the end-to-end smoke test (takes 10-20 minutes)
mkdir -p ${REPO_ROOT}/logs
docker run --rm -v ${REPO_ROOT}:/workspace --workdir /workspace circuit_training:core \
    bash tools/e2e_smoke_test.sh --root_dir /workspace/logs
```

The Docker image builds with the following components:

```mermaid
flowchart TD
    subgraph "Circuit Training Docker Container"
        Base["Ubuntu 20.04 Base Image"]
        Python["Python 3.9"]
        TF["TensorFlow & TF-Agents"]
        DreamPlace["DREAMPlace Binary"]
        PLC["Placement Cost Binary"]
        PyDeps["Python Dependencies"]
    end
    
    Base --> Python
    Python --> PyDeps
    PyDeps --> TF
    PyDeps --> DreamPlace
    Base --> PLC
```

Sources: [README.md:129-141](), [tools/docker/ubuntu_circuit_training:1-112]()

### Using the Docker Container

To run the Circuit Training environment within the Docker container:

```bash
# Interactive shell
docker run -it --rm -v $(pwd)/circuit_training:/workspace --workdir /workspace circuit_training:core bash

# Running a specific script
docker run --rm -v $(pwd)/circuit_training:/workspace --workdir /workspace circuit_training:core \
    python3 -m circuit_training.script_name
```

For GPU support, build the Docker image with CUDA support:

```bash
docker build --build-arg base_image=nvidia/cuda:11.8.0-cudnn8-devel-ubuntu22.04 \
  --tag circuit_training:core -f "${REPO_ROOT}"/tools/docker/ubuntu_circuit_training ${REPO_ROOT}/tools/docker/
```

And run with GPU access:

```bash
docker run --gpus all --rm -v $(pwd)/circuit_training:/workspace --workdir /workspace circuit_training:core \
    python3 -m circuit_training.script_name
```

Sources: [tools/docker/ubuntu_circuit_training:1-17](), [README.md:129-141]()

## Local Installation

Local installation requires manually setting up all dependencies. This approach is more complex but provides more control over the environment.

### Installing DREAMPlace

DREAMPlace is a dependency used for standard cell placement in Circuit Training. Follow these steps to install the pre-compiled version:

```bash
# Set environment variables if not already set
export PYTHON_VERSION=python3.9
export DREAMPLACE_PATTERN=dreamplace_${PYTHON_VERSION}.tar.gz

# Create directory and download DREAMPlace
mkdir -p /dreamplace
curl https://storage.googleapis.com/rl-infra-public/circuit-training/dreamplace/dreamplace_python3.9.tar.gz -o /dreamplace/dreamplace.tar.gz

# Extract the package
tar xzf /dreamplace/dreamplace.tar.gz -C /dreamplace/

# Set PYTHONPATH to include DREAMPlace
export PYTHONPATH="${PYTHONPATH}:/dreamplace:/dreamplace/dreamplace"

# Install system dependencies
apt-get install -y \
    flex \
    libcairo2-dev \
    libboost-all-dev

# Install Python dependencies
pip install pyunpack>=0.1.2 \
    patool>=1.12 \
    timeout-decorator>=0.5.0 \
    matplotlib>=2.2.2 \
    cairocffi>=0.9.0 \
    pkgconfig>=1.4.0 \
    setuptools>=39.1.0 \
    scipy>=1.1.0 \
    numpy>=1.15.4 \
    torch==1.13.1 \
    shapely>=1.7.0
```

Sources: [README.md:274-322]()

### Installing TF-Agents and Placement Cost Binary

```bash
# Install TF-Agents
pip install tf-agents[reverb]
pip install tf-keras

# Using keras-2
export TF_USE_LEGACY_KERAS=1

# Download and install Placement Cost binary
sudo curl https://storage.googleapis.com/rl-infra-public/circuit-training/placement_cost/plc_wrapper_main_${CT_VERSION} \
    -o  /usr/local/bin/plc_wrapper_main
sudo chmod 555 /usr/local/bin/plc_wrapper_main
```

Sources: [README.md:164-174]()

### Verifying the Installation

To verify your installation, run the following basic test:

```bash
# Clone the repository if not already done
git clone https://github.com/google-research/circuit_training.git
cd circuit_training

# Install tox if not already installed
pip install tox

# Run a basic test
tox -e py39-stable -- circuit_training/grouping/grouping_test.py
```

If the test passes, your installation is working correctly.

Sources: [README.md:182-184]()

## Component Dependencies

The Circuit Training system has several key dependencies, with the following components requiring installation:

```mermaid
flowchart TB
    subgraph "Circuit Training System"
        PlcClient["PlacementCost (PLC)\nBinary"]
        TFAgents["TensorFlow Agents"]
        DreamPlace["DREAMPlace"]
        PyDeps["Python Dependencies"]
    end
    
    subgraph "Python Dependencies"
        TF["TensorFlow"]
        Reverb["Reverb\n(Replay Buffer)"]
        Torch["PyTorch\n(for DREAMPlace)"]
        SciPy["SciPy/NumPy"]
        Others["Other Dependencies"]
    end
    
    CircuitEnv["Circuit Environment"] --> PlcClient
    CircuitEnv --> DreamPlace
    
    Training["Training Pipeline"] --> TFAgents
    Training --> Reverb
    
    PlcClient --- OtherLibs["Boost, Cairo, etc."]
    DreamPlace --- Torch
    TFAgents --- TF
    TFAgents --- Reverb
    
    PyDeps --> TF
    PyDeps --> Reverb
    PyDeps --> Torch
    PyDeps --> SciPy
    PyDeps --> Others
```

Sources: [README.md:274-322](), [tox.ini:1-82]()

## Installing Multiple Python Versions (Advanced)

For development or testing purposes, you might need to install Circuit Training for multiple Python versions:

```bash
# Install multiple Python versions
apt-get install -y \
    python3.9-dev python3.9-distutils \
    python3.10-dev python3.10-distutils \
    python3.11-dev python3.11-distutils

# Install pip for each version
curl -O https://bootstrap.pypa.io/get-pip.py
python3.9 get-pip.py
python3.10 get-pip.py
python3.11 get-pip.py

# Install dependencies for each version
for py_ver in python3.9 python3.10 python3.11; do
    $py_ver -m pip install pytest tox tf-agents[reverb] tf-keras
done
```

The CI Docker image provides a reference for multi-Python setup:

Sources: [tools/docker/ubuntu_ci:1-73]()

## Building DREAMPlace from Source (Advanced)

If the pre-compiled DREAMPlace binaries don't work for your system, you can build it from source:

```bash
# Clone DREAMPlace repository
git clone --recursive --branch circuit_training https://github.com/esonghori/DREAMPlace.git

# Install build dependencies
apt-get install -y \
    build-essential \
    aria2 \
    libpng-dev \
    lsof \
    pkg-config \
    wget \
    git \
    libfreetype6-dev \
    libhdf5-serial-dev \
    libzmq3-dev \
    flex \
    bison \
    libcairo2-dev \
    libboost-all-dev

# Install cmake
wget https://cmake.org/files/v3.21/cmake-3.21.0-linux-x86_64.sh
mkdir -p /opt/cmake
sh cmake-3.21.0-linux-x86_64.sh --prefix=/opt/cmake --skip-license
ln -s /opt/cmake/bin/cmake /usr/local/bin/cmake

# Build DREAMPlace
mkdir -p DREAMPlace/build
cd DREAMPlace/build
cmake .. -DCMAKE_INSTALL_PREFIX=dreamplace_build -DPYTHON_EXECUTABLE=$(which python3.9)
make -j10
make install
```

The bootstrap script automates this process:

Sources: [tools/bootstrap_dreamplace_build.sh:1-45](), [tools/build_dreamplace.sh:1-45](), [tools/docker/ubuntu_dreamplace_build:1-48]()

## Troubleshooting

Here are some common issues and their solutions:

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| `ImportError: No module named dreamplace.Placer` | PYTHONPATH not set correctly | Export `PYTHONPATH="${PYTHONPATH}:/dreamplace:/dreamplace/dreamplace"` |
| `Segmentation fault` when running Placement Cost | Incompatible binary | Use the version-specific binary: `plc_wrapper_main_${CT_VERSION}` |
| DREAMPlace compilation fails | Missing dependencies | Install all required dependencies from the Docker files |
| CUDA-related errors | Incorrect CUDA/cuDNN version | For GPU support, use compatible CUDA versions (11.8.0 with cuDNN 8) |
| `tensorflow.python.framework.errors_impl.NotFoundError` | Missing shared libraries | Run `ldconfig` or check system library paths |

## Version Compatibility

Circuit Training is versioned to ensure compatibility with its dependencies:

| Release | Branch/Tag | TF-Agents | DREAMPlace Pattern | Placement Cost Binary |
|---------|-----------|-----------|---------------------|----------------------|
| 0.0.4 (Current) | r0.0.4 | tf-agents[reverb]~=0.19.0 | dreamplace_20231214_c5a83e5_python3.9.tar.gz | plc_wrapper_main_0.0.4 |
| 0.0.3 | r0.0.3 | tf-agents[reverb]~=0.16.0 | dreamplace_20230414_b31e8af_python3.9.tar.gz | plc_wrapper_main_0.0.3 |
| 0.0.2 | v0.0.2 | tf-agents[reverb]~=0.16.0 | - | - |
| HEAD | main | tf-agents-nightly[reverb] | dreamplace_python3.9.tar.gz | plc_wrapper_main |

Sources: [README.md:358-375]()

## Next Steps

After completing the installation and setup:

1. Run the [end-to-end smoke test](tools/e2e_smoke_test.sh)
2. Explore the [Ariane RISC-V example](docs/ARIANE.md)
3. For pre-training on multiple netlists, see the [Pre-Training guide](#8)

Sources: [README.md:324-335](), [docs/PRETRAINING.md:1-96]()

---

