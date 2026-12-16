<!-- source: DeepWiki mcp.deepwiki.com · repo oxwhirl/pymarl · page 6 Docker Support · fetched 2026-11-13 -->

# Docker Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [docker/build.sh](docker/build.sh)
- [run.sh](run.sh)
- [run_interactive.sh](run_interactive.sh)

</details>



## Purpose and Overview

This document describes the Docker support provided with PyMARL, which enables consistent and reproducible execution of multi-agent reinforcement learning experiments across different environments. Docker containerization isolates dependencies and configurations, ensuring that experiments run reliably regardless of the host system.

For information on running experiments without Docker, see [Running Experiments](#5).

## Docker Image Architecture

The PyMARL Docker image includes all necessary dependencies for running the framework, including CUDA support for GPU acceleration, Python libraries, and StarCraft II integration.

```mermaid
graph TD
    subgraph "PyMARL Docker Image"
        A["nvidia/cuda:9.2-cudnn7-devel-ubuntu16.04"] --> B["Ubuntu Dependencies"]
        B --> C["Python 3 + pip"]
        C --> D["Python Libraries"]
        D --> E["PyTorch"]
        D --> F["Sacred (OxWhirl Fork)"]
        D --> G["SMAC Library"]
        
        H["Host File System Mount"] -.-> I["/pymarl Directory"]
        J["StarCraftII"] -.-> K["/pymarl/3rdparty/StarCraftII"]
    end
    
    subgraph "Key Components"
        D --> D1["numpy, scipy, pyyaml"]
        D --> D2["matplotlib, imageio"]
        D --> D3["tensorboard-logger"]
        D --> D4["pygame, jsonpickle"]
    end
```

The Docker image is built on NVIDIA's CUDA 9.2 image with cuDNN7 support, providing GPU acceleration capabilities. The image includes all necessary Python libraries for training and evaluation, including PyTorch for neural network operations and SMAC for StarCraft II multi-agent environments.

Sources: [docker/Dockerfile:1-51]()

## Building the Docker Image

To build the PyMARL Docker image:

1. Navigate to the `docker` directory within the PyMARL repository
2. Run the `build.sh` script

```bash
cd docker
./build.sh
```

This creates a Docker image tagged as `pymarl:1.0`.

Sources: [docker/build.sh:1-4]()

## Running PyMARL with Docker

PyMARL provides two scripts for running Docker containers:

1. `run.sh` - For running commands in non-interactive mode
2. `run_interactive.sh` - For running an interactive shell

### Docker Container Workflow

```mermaid
flowchart LR
    A["Host System"] --> B["run.sh GPU_ID command"]
    A --> C["run_interactive.sh GPU_ID"]
    
    subgraph "Docker Container"
        D["PyMARL Codebase"]
        E["StarCraft II"]
        F["GPU Access"]
    end
    
    B --> D
    C --> D
    D <--> E
    D <--> F
```

Both scripts:
- Mount the current directory to `/pymarl` inside the container
- Use the specified GPU ID
- Generate a unique container name
- Run as the current user to avoid permission issues

Sources: [run.sh:1-20](), [run_interactive.sh:1-20]()

### Non-Interactive Mode

Use `run.sh` to execute specific commands:

```bash
./run.sh 0 python3 src/main.py --config=qmix --env-config=sc2 with env_args.map_name=2s3z
```

This command:
- Uses GPU 0
- Runs the PyMARL framework with QMIX algorithm on the 2s3z StarCraft II map

Sources: [run.sh:1-20]()

### Interactive Mode

Use `run_interactive.sh` to get a shell in the container:

```bash
./run_interactive.sh 0 bash
```

This launches a bash shell in the container with GPU 0 accessible, allowing you to run multiple commands interactively.

Sources: [run_interactive.sh:1-20]()

## GPU Support and Handling

PyMARL's Docker scripts automatically detect whether to use `nvidia-docker` or standard `docker` based on what's available on your system. The scripts use the `NV_GPU` environment variable to specify which GPU should be used by the container.

```mermaid
flowchart TD
    A["run.sh/run_interactive.sh"] --> B{"nvidia-docker available?"}
    B -->|Yes| C["Use nvidia-docker"]
    B -->|No| D["Use standard docker"]
    C --> E["Set NV_GPU environment variable"]
    E --> F["Launch container with GPU access"]
    D --> G["Launch container without GPU acceleration"]
```

GPU selection happens by providing the GPU ID as the first argument to the run scripts. For example, to use GPU 0:

```bash
./run.sh 0 command_to_run
```

Sources: [run.sh:9-13](), [run_interactive.sh:9-13]()

## Docker Image Contents

The PyMARL Docker image includes the following components:

| Component | Description |
|-----------|-------------|
| Base Image | NVIDIA CUDA 9.2 with cuDNN7 on Ubuntu 16.04 |
| System Libraries | Build tools, wget, curl, SSL, OpenBLAS, HDF5, protobuf |
| Python | Python 3 with pip |
| Numerical Libraries | NumPy, SciPy |
| Visualization | Matplotlib, Tensorboard-logger, PyGame |
| Deep Learning | PyTorch, torchvision |
| MARL Framework | SMAC (StarCraft Multi-Agent Challenge) |
| Experiment Management | Sacred (OxWhirl fork) |

The image is configured to use `/pymarl` as the working directory, which is mounted from the host when running containers.

Sources: [docker/Dockerfile:1-51]()

## Docker Environment Variables

The Docker image includes several environment variables:

| Variable | Value | Purpose |
|----------|-------|---------|
| CUDA_PATH | /usr/local/cuda | Path to CUDA installation |
| CUDA_INCLUDE_PATH | /usr/local/cuda/include | Path to CUDA header files |
| CUDA_LIBRARY_PATH | /usr/local/cuda/lib64 | Path to CUDA libraries |
| SC2PATH | /pymarl/3rdparty/StarCraftII | Path to StarCraft II installation |

Sources: [docker/Dockerfile:4-7](), [docker/Dockerfile:49]()

## Best Practices

### Resource Management

- Specify the GPU explicitly to avoid conflicts when running multiple experiments
- Use non-interactive mode for batch processing or running on remote servers
- Use interactive mode for debugging or development

### Data Persistence

- Results and logs are stored in the mounted directory, persisting after the container is stopped
- Model checkpoints are also saved to the mounted directory

### Container Cleanup

To remove containers after they complete:

```bash
docker rm $(docker ps -a -q --filter ancestor=pymarl:1.0 --filter status=exited)
```

This command removes all exited containers that were created from the PyMARL image.

---

