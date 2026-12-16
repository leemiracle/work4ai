<!-- source: DeepWiki mcp.deepwiki.com · repo Open-Reasoner-Zero/Open-Reasoner-Zero · page 6 Setup & Installation · fetched 2026-11-13 -->

# Setup & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)

</details>



This document provides detailed instructions for setting up the Open-Reasoner-Zero environment, including system requirements, installation methods, and configuration. For information about training specific models once installed, see [Training Pipeline](#3), and for deploying trained models, see [Deployment & Inference](#5).

## System Requirements

Before installing Open-Reasoner-Zero, ensure your system meets the following requirements:

### Hardware Requirements

The hardware requirements vary significantly depending on which model size you intend to train:

| Model Size | Minimum GPU Configuration | Recommended Setup |
|------------|--------------------------|-------------------|
| 0.5B       | Single A800/H800 GPU (80GB) | Single node with 8x A800/H800 GPUs |
| 1.5B       | 2x A800/H800 GPUs (80GB) | 2 nodes with 8x A800/H800 GPUs each |
| 7B         | 4x A800/H800 GPUs (80GB) | 4 nodes with 8x A800/H800 GPUs each |
| 32B        | 16x A800/H800 GPUs (80GB) | 16 nodes with 8x A800/H800 GPUs each |

### Software Requirements

- **Operating System**: Ubuntu 20.04 or newer
- **NVIDIA Drivers**: Version 535 or newer
- **CUDA**: Version 12.1 or newer
- **Python**: Version 3.10 or newer
- **Docker** (recommended): Version 24.0 or newer

Sources: [README.md:98-99](), [docker/Dockerfile:1]()

## Installation Methods

Open-Reasoner-Zero can be installed using either Docker (recommended) or pip. Docker provides a consistent environment with all dependencies pre-configured.

### Docker Installation (Recommended)

The Docker installation method ensures a consistent environment with all dependencies correctly configured.

#### Building the Docker Image

1. Clone the repository:
   ```bash
   git clone https://github.com/Open-Reasoner-Zero/Open-Reasoner-Zero.git
   cd Open-Reasoner-Zero
   ```

2. Build the Docker image:
   ```bash
   cd docker
   docker build -t open-reasoner-zero .
   ```

3. Run the container:
   ```bash
   docker run --gpus all -it --rm \
     -v $(pwd):/workspace \
     open-reasoner-zero
   ```

### Pip Installation

For development or when Docker is not available, you can install Open-Reasoner-Zero directly using pip:

1. Clone the repository:
   ```bash
   git clone https://github.com/Open-Reasoner-Zero/Open-Reasoner-Zero.git
   cd Open-Reasoner-Zero
   ```

2. Install the package:
   ```bash
   pip install -e .
   ```

3. Install required dependencies:
   ```bash
   pip install ray==2.40.0 deepspeed==0.16.0 vllm==0.6.5 transformers==4.48.1 peft
   ```

Sources: [README.md:100-103](), [docker/Dockerfile:19-28]()

## Docker Environment

The Docker environment provides a pre-configured setup with all necessary dependencies for Open-Reasoner-Zero.

### Docker Environment Architecture

```mermaid
flowchart TD
    subgraph "Docker Container"
        A["NVIDIA PyTorch Base Image<br>nvcr.io/nvidia/pytorch:24.02-py3"]
        B["System Dependencies<br>SSH, Build Tools, etc."]
        C["Python Libraries<br>ray, deepspeed, vllm, etc."]
        D["NCCL Configuration<br>/etc/nccl.conf"]
        E["DeepSpeed Patches<br>parameter_offload.py<br>partitioned_param_coordinator.py"]
        F["Open-Reasoner-Zero Code<br>Mounted from Host"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    subgraph "Host System"
        G["NVIDIA GPUs"]
        H["Host Filesystem"]
    end
    
    G -.-> A
    H -.-> F
```

The Docker container includes:

- NVIDIA PyTorch base image with CUDA support
- System dependencies for building and running the code
- Python libraries including Ray (2.40.0), DeepSpeed (0.16.0), and vLLM (0.6.5)
- Configurations for NCCL (for multi-GPU communication)
- Patches for DeepSpeed to fix bugs
- Mounted volume for the Open-Reasoner-Zero code

Sources: [docker/Dockerfile:1-44]()

## Distributed Training Setup

For models larger than 0.5B, distributed training across multiple nodes is required. The Open-Reasoner-Zero system uses Ray for distributed computing.

### Ray Cluster Architecture

```mermaid
flowchart TD
    subgraph "Ray Cluster Setup"
        A["Master Node<br>ray start --head"]
        B["Worker Node 1<br>ray start --address"]
        C["Worker Node 2<br>ray start --address"]
        D["Worker Node N<br>ray start --address"]
        
        A <--> B
        A <--> C
        A <--> D
    end
    
    subgraph "Training Components"
        E["PPO Training Controller<br>on Master Node"]
        F["Actor Processes<br>across nodes"]
        G["Critic Processes<br>across nodes"]
        H["Reference Model<br>across nodes"]
        I["vLLM Engines<br>for inference"]
    end
    
    A --> E
    E --> F
    E --> G
    E --> H
    E --> I
    
    F -.-> B
    F -.-> C
    F -.-> D
    G -.-> B
    G -.-> C
    G -.-> D
```

### Setting Up a Ray Cluster

1. On the master node, start the Ray head:
   ```bash
   ray start --head
   ```
   This will output information including an address in the format `<master-node-ip>:<master-node-port>`.

2. On each worker node, join the cluster:
   ```bash
   ray start --address='<master-node-ip>:<master-node-port>'
   ```
   Replace `<master-node-ip>:<master-node-port>` with the address from the head node.

3. Run the training script on the master node:
   ```bash
   python -m playground.orz_32b_ppo  # For 32B model
   # OR for other model sizes:
   # python -m playground.orz_7b_ppo       # For 7B model
   # python -m playground.orz_1p5b_ppo     # For 1.5B model
   # python -m playground.orz_0p5b_ppo     # For 0.5B model (multi-node)
   # python -m playground.orz_0p5b_ppo_1gpu # For 0.5B model (single GPU)
   ```

Sources: [README.md:106-170]()

## Model-Specific Setup Requirements

Different model sizes have different resource requirements and setup instructions.

### Model Size Requirements

| Model | Script Path | Nodes Required | GPUs Per Node | Minimum GPU Memory |
|-------|-------------|----------------|--------------|-------------------|
| 0.5B (single GPU) | `playground.orz_0p5b_ppo_1gpu` | 1 | 1 | 80GB |
| 0.5B (multi-GPU) | `playground.orz_0p5b_ppo` | 1 | 8 | 80GB |
| 1.5B | `playground.orz_1p5b_ppo` | 2 | 8 | 80GB |
| 7B | `playground.orz_7b_ppo` | 4 | 8 | 80GB |
| 32B | `playground.orz_32b_ppo` | 16 | 8 | 80GB |

### Training Script Architecture

```mermaid
graph TD
    subgraph "Training Scripts"
        A["playground.orz_0p5b_ppo_1gpu<br>Single GPU Training"]
        B["playground.orz_0p5b_ppo<br>Multi-GPU Training"]
        C["playground.orz_1p5b_ppo<br>Distributed Training (2 nodes)"]
        D["playground.orz_7b_ppo<br>Distributed Training (4 nodes)"]
        E["playground.orz_32b_ppo<br>Distributed Training (16 nodes)"]
    end
    
    subgraph "Required Base Models"
        F["Qwen/Qwen2.5-0.5B"]
        G["Qwen/Qwen2.5-1.5B"]
        H["Qwen/Qwen2.5-7B"]
        I["Qwen/Qwen2.5-32B"]
    end
    
    A --> F
    B --> F
    C --> G
    D --> H
    E --> I
    
    subgraph "System Components"
        J["Ray Controller"]
        K["Actor Processes"]
        L["Critic Processes"]
        M["vLLM Inference Engine"]
        N["DeepSpeed Training"]
    end
    
    A -.-> N
    B -.-> J
    B -.-> K
    B -.-> L
    B -.-> M
    B -.-> N
    
    C -.-> J
    C -.-> K
    C -.-> L
    C -.-> M
    C -.-> N
    
    D -.-> J
    D -.-> K
    D -.-> L
    D -.-> M
    D -.-> N
    
    E -.-> J
    E -.-> K
    E -.-> L
    E -.-> M
    E -.-> N
```

Sources: [README.md:105-170]()

## Debug Mode Setup

For development and debugging purposes, Open-Reasoner-Zero provides a debug mode that can be enabled using an environment variable.

### Setting Up Debug Mode

To run in debug mode, set the `DEBUG_MODE` environment variable to `True` before running the training script:

```bash
DEBUG_MODE=True python -m playground.orz_14m_ppo_mini  # Debug with small model
# OR
DEBUG_MODE=True python -m playground.orz_7b_ppo  # Debug with 7B model
```

Debug mode uses smaller batch sizes and fewer iterations, making it suitable for testing changes to the codebase without requiring the full computational resources.

Sources: [README.md:174-185]()

## Data Setup

Open-Reasoner-Zero requires specific datasets for training. These datasets are included in the repository under the `data` directory.

### Available Datasets

1. **Original 57k dataset**: `data/orz_math_57k_collected.json`
   - Collected from sources including AIME (up to 2023), MATH, Numina-Math, and Tulu3 MATH

2. **Extended 72k dataset**: `data/orz_math_72k_collection_extended.json`
   - Cleaned from OpenR1-Math-220k

3. **Hard 13k dataset**: `data/orz_math_13k_collection_hard.json`
   - Mined from the first stage of ORZ-32B training

These datasets are automatically loaded by the training scripts and do not require additional setup.

Sources: [README.md:87-95]()

## Verification

After installation, you can verify that the environment is set up correctly by running a simple test.

### Testing the Installation

1. Verify the Ray installation:
   ```bash
   python -c "import ray; ray.init()"
   ```

2. Verify the DeepSpeed installation:
   ```bash
   python -c "import deepspeed; print(deepspeed.__version__)"
   ```

3. Verify the vLLM installation:
   ```bash
   python -c "import vllm; print(vllm.__version__)"
   ```

4. Run a minimal training script:
   ```bash
   DEBUG_MODE=True python -m playground.orz_14m_ppo_mini
   ```

If all these steps complete without errors, your Open-Reasoner-Zero environment is correctly set up.

## Troubleshooting Common Issues

### CUDA/GPU Issues

- **Error**: "CUDA error: no kernel image is available for execution on the device"
  - **Solution**: Ensure your NVIDIA drivers are compatible with the CUDA version used in the Docker container. Update your drivers if necessary.

### Ray Cluster Issues

- **Error**: "ConnectionError: Failed to connect to the Redis instance"
  - **Solution**: Make sure the Ray head node is running and the address provided to worker nodes is correct.

- **Error**: "Connection refused" when workers try to connect to the head node
  - **Solution**: Check firewall settings to ensure the Ray ports (default 6379, 10001, and others) are open between nodes.

### Out of Memory Errors

- **Error**: "CUDA out of memory"
  - **Solution**: Reduce batch sizes or model sizes, or use more GPUs. For the 32B model, ensure you have the recommended number of nodes and GPUs.

## Next Steps

After setting up the Open-Reasoner-Zero environment, you can proceed to:

- Training models using the PPO pipeline, see [Training Pipeline](#3)
- Evaluating trained models, see [Evaluation](#4)
- Deploying models for inference, see [Deployment & Inference](#5)

---

