<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/Open-AgentRL · page 7 AWS Public Evaluation · fetched 2026-11-13 -->

# AWS Public Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md](OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md)

</details>



## Purpose and Scope

This page documents the AWS-based public evaluation platform for large-scale parallel execution of OSWorld benchmark tasks. The platform uses a Host-Client architecture where a central host instance manages multiple client instances that execute tasks in parallel, enabling completion of the full 369-task benchmark in under one hour with sufficient parallelization.

For general task execution information, see page 4. For VM provider configuration basics, see page 6. For non-AWS deployment options, see pages 6.1 (VMware), 6.2 (VirtualBox), and 6.3 (Docker with KVM).
</thinking>

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:1-11]()

## AWS Deployment Overview

Open-AgentRL supports two primary AWS deployment patterns:

1. **SageMaker Training Jobs**: Managed training using SageMaker Deep Learning Containers with pre-installed frameworks
2. **EC2 with EFA**: Self-managed EC2 instances (p4d.24xlarge, p5.48xlarge) with EFA networking for multi-node distributed training

Both patterns leverage specialized container builds that extend the base verl images with AWS-specific drivers and optimizations.

## Container Architecture for AWS

The AWS deployment strategy uses a layered container architecture that adds AWS-specific components on top of the base verl framework:

```mermaid
graph TB
    subgraph "Base Layer"
        AWS_DLC["AWS DLC Base<br/>763104351884.dkr.ecr.us-east-1.amazonaws.com/<br/>huggingface-pytorch-training:2.1.0<br/>Python 3.10, CUDA 12.1"]
        VERL_BASE["verlai/verl:app-verl0.5-sglang0.4.6.post5-mcore0.12.2"]
    end
    
    subgraph "AWS SageMaker Path"
        UNINSTALL_NV["Uninstall NV-PyTorch Fork<br/>pytorch-quantization<br/>torch-tensorrt<br/>transformer_engine"]
        INSTALL_TORCH["Install PyTorch 2.6.0<br/>vLLM 0.8.2<br/>flash-attn 2.7.4.post1"]
        INSTALL_VERL_SM["pip install verl[vllm] -U"]
        SAGEMAKER_IMAGE["SageMaker DLC Container<br/>Ready for training jobs"]
    end
    
    subgraph "EFA Extension Path"
        INSTALL_EFA["Install EFA Driver 1.40.0<br/>libfabric<br/>linux-image-generic"]
        INSTALL_OFI["Build AWS OFI NCCL 1.14.2<br/>--with-libfabric=/opt/amazon/efa<br/>--enable-platform-aws"]
        CONFIG_ENV["Configure Environment<br/>OMPI_MCA_pml=^cm,ucx<br/>FI_EFA_USE_HUGE_PAGE=0"]
        EFA_IMAGE["EFA-Enabled Container<br/>Ready for EC2 deployment"]
    end
    
    AWS_DLC --> UNINSTALL_NV
    UNINSTALL_NV --> INSTALL_TORCH
    INSTALL_TORCH --> INSTALL_VERL_SM
    INSTALL_VERL_SM --> SAGEMAKER_IMAGE
    
    VERL_BASE --> INSTALL_EFA
    INSTALL_EFA --> INSTALL_OFI
    INSTALL_OFI --> CONFIG_ENV
    CONFIG_ENV --> EFA_IMAGE
    
    SAGEMAKER_IMAGE -.can add.-> INSTALL_EFA
```

**Sources**: [docker/Dockerfile.ngc.vllm0.8.sagemaker:1-47](), [docker/Dockerfile.extention.awsefa:1-56]()

### SageMaker DLC Base Image

The SageMaker container starts from AWS's official Deep Learning Container base image, which provides a pre-configured environment:

| Component | Version | Purpose |
|-----------|---------|---------|
| Base Image | `763104351884.dkr.ecr.us-east-1.amazonaws.com/huggingface-pytorch-training:2.1.0` | AWS-maintained PyTorch environment |
| Python | 3.10 | Runtime environment |
| CUDA | 12.1 | GPU compute toolkit |
| Ubuntu | 20.04 | Operating system |

The build process removes incompatible NVIDIA-forked packages before installing compatible versions:

**Removed packages**: [docker/Dockerfile.ngc.vllm0.8.sagemaker:5-7]()
- `pytorch-quantization`
- `pytorch-triton`
- `torch-tensorrt`
- `transformer_engine` (replaced with compatible version)
- `flash_attn` (replaced with 2.7.4.post1)
- `apex`
- `megatron-core`

**Sources**: [docker/Dockerfile.ngc.vllm0.8.sagemaker:1-7]()

### EFA Extension Base Image

The EFA extension container starts from a verl application image and adds AWS networking components:

**Base image**: `verlai/verl:app-verl0.5-sglang0.4.6.post5-mcore0.12.2` [docker/Dockerfile.extention.awsefa:3]()

This approach allows the EFA extensions to be added to any verl application image, providing flexibility for different inference engines (vLLM vs SGLang) and verl versions.

**Sources**: [docker/Dockerfile.extention.awsefa:1-3]()

## Framework Installation Matrix

The following table shows the key framework versions installed in AWS containers:

| Framework | SageMaker DLC | EFA Extension | Notes |
|-----------|---------------|---------------|-------|
| PyTorch | 2.6.0 | Inherited from base | [docker/Dockerfile.ngc.vllm0.8.sagemaker:27]() |
| vLLM | 0.8.2 | Inherited from base | SageMaker-specific version |
| flash-attn | 2.7.4.post1 | Inherited from base | [docker/Dockerfile.ngc.vllm0.8.sagemaker:34]() |
| verl | Latest (pip install) | 0.5 | [docker/Dockerfile.ngc.vllm0.8.sagemaker:42]() |
| transformers | ≥4.49.0 | Inherited from base | [docker/Dockerfile.ngc.vllm0.8.sagemaker:28]() |
| EFA Driver | N/A | 1.40.0 | [docker/Dockerfile.extention.awsefa:10]() |
| AWS OFI NCCL | N/A | 1.14.2 | [docker/Dockerfile.extention.awsefa:11]() |

**Sources**: [docker/Dockerfile.ngc.vllm0.8.sagemaker:27-42](), [docker/Dockerfile.extention.awsefa:8-11]()

## AWS EFA Networking Architecture

Elastic Fabric Adapter (EFA) provides low-latency, high-throughput networking for multi-node distributed training on AWS EC2 instances. The integration involves three key components:

```mermaid
graph TB
    subgraph "Application Layer"
        VERL["verl Framework<br/>Distributed RL Training"]
        RAY["Ray<br/>Multi-node Coordination"]
    end
    
    subgraph "Communication Layer"
        NCCL["NCCL 2.25.1-1<br/>Collective Operations"]
        OFI_NCCL["AWS OFI NCCL 1.14.2<br/>libfabric plugin<br/>/opt/amazon/efa/lib/libnccl-net.so"]
    end
    
    subgraph "Fabric Layer"
        LIBFABRIC["Libfabric<br/>/opt/amazon/efa/lib/libfabric.so"]
        EFA_DRIVER["EFA Driver 1.40.0<br/>Kernel module bypass"]
    end
    
    subgraph "Hardware Layer"
        EFA_NIC["EFA Network Interface<br/>100 Gbps bandwidth<br/>Single-digit microsecond latency"]
    end
    
    VERL --> RAY
    RAY --> NCCL
    NCCL --> OFI_NCCL
    OFI_NCCL --> LIBFABRIC
    LIBFABRIC --> EFA_DRIVER
    EFA_DRIVER --> EFA_NIC
```

**Sources**: [docker/Dockerfile.extention.awsefa:8-51]()

### EFA Driver Installation Process

The EFA driver installation is automated through the `efa_installer.sh` script:

**Installation command**: [docker/Dockerfile.extention.awsefa:17-23]()
```bash
curl -O https://efa-installer.amazonaws.com/aws-efa-installer-${EFA_INSTALLER_VERSION}.tar.gz
tar -xf aws-efa-installer-${EFA_INSTALLER_VERSION}.tar.gz
cd aws-efa-installer
./efa_installer.sh -y -g --skip-kmod --skip-limit-conf --no-verify
```

**Key installation flags**:
- `-y`: Non-interactive installation
- `-g`: Install GPU-optimized libfabric
- `--skip-kmod`: Skip kernel module installation (handled by container host)
- `--skip-limit-conf`: Skip system limit configuration
- `--no-verify`: Skip package signature verification

**Sources**: [docker/Dockerfile.extention.awsefa:17-23]()

### AWS OFI NCCL Plugin Build

The AWS OFI NCCL plugin enables NCCL to communicate over libfabric, which provides the interface to EFA:

**Build configuration**: [docker/Dockerfile.extention.awsefa:26-39]()
```bash
./configure --prefix=/opt/amazon/efa \
    --with-libfabric=/opt/amazon/efa \
    --with-cuda=/usr/local/cuda \
    --enable-platform-aws \
    --with-mpi=/opt/amazon/openmpi
```

This configuration links the plugin to:
- EFA libfabric installation at `/opt/amazon/efa`
- CUDA toolkit at `/usr/local/cuda`
- AWS OpenMPI at `/opt/amazon/openmpi`

**Sources**: [docker/Dockerfile.extention.awsefa:26-39]()

## Environment Configuration

AWS deployments require specific environment variables to optimize networking and avoid conflicts with container networking:

### SageMaker Environment Variables

| Variable | Value | Purpose |
|----------|-------|---------|
| `MAX_JOBS` | 32 | Parallel compilation jobs [docker/Dockerfile.ngc.vllm0.8.sagemaker:10]() |
| `VLLM_WORKER_MULTIPROC_METHOD` | spawn | Process spawning method [docker/Dockerfile.ngc.vllm0.8.sagemaker:11]() |
| `HF_HUB_ENABLE_HF_TRANSFER` | 1 | Fast HuggingFace downloads [docker/Dockerfile.ngc.vllm0.8.sagemaker:14]() |
| `DEBIAN_FRONTEND` | noninteractive | Unattended package installation [docker/Dockerfile.ngc.vllm0.8.sagemaker:12]() |

**Sources**: [docker/Dockerfile.ngc.vllm0.8.sagemaker:10-14]()

### EFA Environment Variables

The EFA extension configures multiple environment variables for optimal networking performance:

**NCCL Configuration**: [docker/Dockerfile.extention.awsefa:8-13]()
```bash
NCCL_VERSION=2.25.1-1
FI_EFA_SET_CUDA_SYNC_MEMOPS=0
FI_PROVIDER=efa
```

**OpenMPI Configuration**: [docker/Dockerfile.extention.awsefa:46-49]()
```bash
OMPI_MCA_pml=^cm,ucx          # Exclude certain point-to-point layers
OMPI_MCA_btl=tcp,self         # Use TCP and loopback byte transport
OMPI_MCA_btl_tcp_if_exclude=lo,docker0,veth_def_agent
OPAL_PREFIX=/opt/amazon/openmpi
```

**Network Interface Configuration**: [docker/Dockerfile.extention.awsefa:50-51]()
```bash
NCCL_SOCKET_IFNAME=^docker,lo,veth_def_agent  # Exclude virtual interfaces
FI_EFA_USE_HUGE_PAGE=0                        # Disable huge pages (for compatibility)
```

These variables ensure that NCCL and MPI:
1. Use the physical EFA network interface (not Docker bridge or loopback)
2. Avoid virtual container networking interfaces
3. Configure memory operations appropriately for GPU-to-GPU transfers

**Sources**: [docker/Dockerfile.extention.awsefa:8-51]()

## Deployment Workflow

The following diagram shows the complete workflow for deploying training jobs on AWS:

```mermaid
graph TB
    subgraph "Container Registry"
        ECR["AWS ECR<br/>Store custom images<br/>763104351884.dkr.ecr.us-east-1.amazonaws.com"]
    end
    
    subgraph "Build Process"
        DOCKERFILE_SM["Dockerfile.ngc.vllm0.8.sagemaker<br/>Build SageMaker image"]
        DOCKERFILE_EFA["Dockerfile.extention.awsefa<br/>Build EFA extension"]
        BUILD_SM["docker build -t sm-verl:latest"]
        BUILD_EFA["docker build -t verl:awsefa"]
        PUSH["docker push to ECR"]
    end
    
    subgraph "Deployment Targets"
        SAGEMAKER["SageMaker Training Job<br/>Managed infrastructure<br/>Automatic logging to S3"]
        EC2_EFA["EC2 Cluster with EFA<br/>p4d.24xlarge or p5.48xlarge<br/>Multi-node setup"]
    end
    
    subgraph "Training Execution"
        DOCKER_RUN["docker run --ipc=host --privileged<br/>--gpus all --network=host<br/>--shm-size=1800gb"]
        VERL_TRAIN["verl Training Script<br/>Ray cluster coordination"]
    end
    
    DOCKERFILE_SM --> BUILD_SM
    DOCKERFILE_EFA --> BUILD_EFA
    BUILD_SM --> PUSH
    BUILD_EFA --> PUSH
    PUSH --> ECR
    
    ECR --> SAGEMAKER
    ECR --> EC2_EFA
    
    EC2_EFA --> DOCKER_RUN
    DOCKER_RUN --> VERL_TRAIN
```

**Sources**: [docker/Dockerfile.extention.awsefa:53-55](), [docker/Dockerfile.ngc.vllm0.8.sagemaker:1-47]()

### Docker Run Configuration for EFA

When deploying on EC2 instances with EFA, the container must be run with specific flags to access EFA interfaces and GPUs:

**Example command**: [docker/Dockerfile.extention.awsefa:55]()
```bash
docker run \
    --ipc=host \
    --privileged \
    --name verldev \
    --gpus all \
    --network=host \
    --shm-size=1800gb \
    -itd verl:awsefa
```

**Flag explanations**:
- `--ipc=host`: Share host IPC namespace for NCCL shared memory
- `--privileged`: Allow access to EFA network devices
- `--gpus all`: Expose all GPUs to container
- `--network=host`: Use host networking (required for EFA)
- `--shm-size=1800gb`: Large shared memory for model weights and gradients

**Sources**: [docker/Dockerfile.extention.awsefa:55]()

## Library Paths and Linking

The EFA installation modifies the dynamic linker configuration to ensure proper library loading:

**ld.so.conf updates**: [docker/Dockerfile.extention.awsefa:42-44]()
```bash
echo "/usr/local/lib" >> /etc/ld.so.conf.d/local.conf
echo "/opt/amazon/openmpi/lib" >> /etc/ld.so.conf.d/efa.conf
ldconfig
```

This configuration ensures:
1. `/usr/local/lib` is searched for custom-built libraries
2. `/opt/amazon/openmpi/lib` is searched for MPI libraries
3. `/opt/amazon/efa/lib` contains libfabric and OFI NCCL plugin

The complete library search path for NCCL over EFA:
```
/opt/amazon/efa/lib/libnccl-net.so → AWS OFI NCCL plugin
/opt/amazon/efa/lib/libfabric.so → Libfabric
/opt/amazon/openmpi/lib/libmpi.so → OpenMPI
```

**Sources**: [docker/Dockerfile.extention.awsefa:26-44]()

## Performance Considerations

AWS-specific optimizations improve training performance:

| Optimization | Impact | Configuration |
|-------------|--------|---------------|
| EFA bandwidth | 100 Gbps inter-node | Enabled via EFA driver |
| NCCL over EFA | Single-digit μs latency | `FI_PROVIDER=efa` |
| Huge pages disabled | Container compatibility | `FI_EFA_USE_HUGE_PAGE=0` |
| Host IPC | Reduced NCCL overhead | `--ipc=host` flag |
| Large shm | Support large models | `--shm-size=1800gb` |
| Network interface exclusion | Avoid routing conflicts | `NCCL_SOCKET_IFNAME` |

**Sources**: [docker/Dockerfile.extention.awsefa:46-51](), [docker/Dockerfile.extention.awsefa:55]()

## Version Compatibility Matrix

The AWS containers maintain specific version compatibility requirements:

| Component | SageMaker Version | EFA Version | Compatibility Notes |
|-----------|------------------|-------------|---------------------|
| EFA Installer | N/A | 1.40.0 | Latest stable release |
| AWS OFI NCCL | N/A | 1.14.2 | Compatible with EFA 1.40.0 |
| NCCL | Inherited | 2.25.1-1 | Must match NCCL version in base image |
| CUDA | 12.1 | 12.x | Must match host driver version |
| Python | 3.10 | 3.x | SageMaker requires 3.10+ |

**Sources**: [docker/Dockerfile.ngc.vllm0.8.sagemaker:2](), [docker/Dockerfile.extention.awsefa:8-11]()

---

