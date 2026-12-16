<!-- source: DeepWiki mcp.deepwiki.com · repo vwxyzjn/cleanrl · page 8 Cloud Deployment · fetched 2026-11-19 -->

# Cloud Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitpod.Dockerfile](.gitpod.Dockerfile)
- [.gitpod.yml](.gitpod.yml)
- [Dockerfile](Dockerfile)
- [cloud/main.tf](cloud/main.tf)
- [cloud/modules/cleanrl/main.tf](cloud/modules/cleanrl/main.tf)
- [cloud/modules/cleanrl/setups.tf](cloud/modules/cleanrl/setups.tf)
- [cloud/modules/cleanrl/variables.tf](cloud/modules/cleanrl/variables.tf)

</details>



## Purpose and Scope

This document provides an overview of CleanRL's cloud deployment infrastructure, which enables large-scale distributed training and benchmarking of RL algorithms across multiple environments and seeds. Cloud deployment is essential for reproducing the benchmark results published at [benchmark.cleanrl.dev](https://benchmark.cleanrl.dev) and for running experiments that exceed local compute capacity.

The cloud infrastructure consists of two primary components:
- **AWS Batch compute environments** provisioned via Terraform for elastic GPU/CPU allocation.
- **Docker containers** that encapsulate CleanRL algorithms with all dependencies for reproducible execution.

For detailed instructions on configuring AWS Batch resources, see [AWS Batch Setup](#8.1). For Docker container specifications and development environments, see [Docker Containers](#8.2). For information on how to trigger cloud benchmarks from your local machine, see [Running Benchmarks](#7.1).

**Sources:** [cloud/main.tf:1-29](), [cloud/modules/cleanrl/main.tf:1-74]()

---

## Cloud Deployment Architecture

CleanRL's cloud deployment uses AWS Batch as the primary orchestration platform, with Terraform managing infrastructure as code. The system supports both cost-optimized spot instances and guaranteed on-demand instances, with automatic fallback strategies.

### High-Level Infrastructure Overview

```mermaid
graph TB
    subgraph "Local Development"
        DEV["Developer Machine"]
        BENCH_SCRIPT["benchmark/*.sh<br/>Shell scripts"]
    end
    
    subgraph "Terraform Infrastructure<br/>(cloud/)"
        MAIN_TF["cloud/main.tf<br/>Root configuration"]
        MODULE["cloud/modules/cleanrl/<br/>Reusable module"]
        VARS["variables.tf<br/>Instance types, vCPUs"]
        SETUPS["setups.tf<br/>IAM roles, VPC"]
    end
    
    subgraph "AWS Batch Resources"
        COMPUTE_ENV_SPOT["aws_batch_compute_environment<br/>Spot instances<br/>bid_percentage: 50%"]
        COMPUTE_ENV_DEMAND["aws_batch_compute_environment<br/>On-demand instances"]
        JOB_QUEUE_SPOT["aws_batch_job_queue<br/>Priority: 100<br/>Spot"]
        JOB_QUEUE_DEMAND["aws_batch_job_queue<br/>Priority: 100<br/>On-demand"]
    end
    
    subgraph "Compute Instances"
        GPU_LARGE["g4dn.4xlarge<br/>16 vCPU, 64GB, GPU<br/>$1.204/hr"]
        GPU_SMALL["g4dn.xlarge<br/>4 vCPU, 16GB, GPU<br/>$0.526/hr"]
        CPU_MEM["r5ad.large<br/>2 vCPU, 16GB<br/>$0.131/hr"]
        CPU_COMPUTE["c5a.large<br/>2 vCPU, 4GB<br/>$0.077/hr"]
        ARM["c6g.medium<br/>1 vCPU, 2GB<br/>$0.034/hr"]
    end
    
    subgraph "Docker Images"
        CUDA_BASE["nvidia/cuda:11.4.2-runtime-ubuntu20.04<br/>Base image"]
        CLEANRL_IMAGE["CleanRL Container<br/>Algorithm + deps"]
    end
    
    subgraph "Experiment Tracking"
        WANDB["Weights & Biases<br/>Cloud logging"]
    end
    
    DEV --> BENCH_SCRIPT
    BENCH_SCRIPT -.->|"Submit jobs"| JOB_QUEUE_SPOT
    BENCH_SCRIPT -.->|"Fallback"| JOB_QUEUE_DEMAND
    
    MAIN_TF --> MODULE
    MODULE --> VARS
    MODULE --> SETUPS
    VARS -->|"terraform apply"| COMPUTE_ENV_SPOT
    VARS -->|"terraform apply"| COMPUTE_ENV_DEMAND
    SETUPS -->|"IAM roles"| COMPUTE_ENV_SPOT
    SETUPS -->|"IAM roles"| COMPUTE_ENV_DEMAND
    
    COMPUTE_ENV_SPOT --> JOB_QUEUE_SPOT
    COMPUTE_ENV_DEMAND --> JOB_QUEUE_DEMAND
    
    JOB_QUEUE_SPOT --> GPU_LARGE
    JOB_QUEUE_SPOT --> GPU_SMALL
    JOB_QUEUE_SPOT --> CPU_MEM
    JOB_QUEUE_SPOT --> CPU_COMPUTE
    JOB_QUEUE_SPOT --> ARM
    
    JOB_QUEUE_DEMAND --> GPU_LARGE
    JOB_QUEUE_DEMAND --> GPU_SMALL
    
    CUDA_BASE --> CLEANRL_IMAGE
    CLEANRL_IMAGE -.->|"Runs on"| GPU_LARGE
    CLEANRL_IMAGE -.->|"Runs on"| GPU_SMALL
    CLEANRL_IMAGE -.->|"Runs on"| CPU_MEM
    
    GPU_LARGE --> WANDB
    GPU_SMALL --> WANDB
    CPU_MEM --> WANDB
```

**Diagram: CleanRL Cloud Deployment Architecture**

This architecture enables cost-efficient large-scale experimentation through:
1. **Dual provisioning strategy**: Spot instances (configured with `spot_bid_percentage = "50"`) with on-demand fallback [cloud/main.tf:19]().
2. **Instance diversity**: Multiple instance types ranging from ARM-based `c6g.medium` to GPU-accelerated `g4dn.4xlarge` [cloud/main.tf:20-28]().
3. **Infrastructure as code**: All AWS resources managed through Terraform for reproducibility [cloud/main.tf:1-15]().
4. **Containerized execution**: Docker ensures consistent environments across all instance types using a standard `Dockerfile` [Dockerfile:1-22]().

**Sources:** [cloud/main.tf:17-29](), [cloud/modules/cleanrl/main.tf:1-74](), [cloud/modules/cleanrl/variables.tf:25-36](), [Dockerfile:1-22]()

---

## Terraform Module Structure

The cloud infrastructure is organized as a reusable Terraform module that provisions AWS Batch compute environments and job queues. The module creates separate resources for spot and on-demand instances, each with dedicated job queues.

### Resource Provisioning Pattern

```mermaid
graph LR
    subgraph "Terraform Module Inputs<br/>(variables.tf)"
        VAR_INSTANCES["instance_types<br/>list(string)"]
        VAR_VCPUS["max_vcpus<br/>default: 2000"]
        VAR_SPOT_BID["spot_bid_percentage<br/>default: 50"]
        VAR_ALLOC["allocation_strategy<br/>BEST_FIT"]
    end
    
    subgraph "IAM Resources<br/>(setups.tf)"
        ROLE_ECS["aws_iam_role<br/>ecs_instance_role"]
        ROLE_BATCH["aws_iam_role<br/>aws_batch_service_role"]
        ROLE_SPOT["aws_iam_role<br/>AWS_EC2_spot_fleet_role"]
        PROFILE["aws_iam_instance_profile<br/>ecs_instance_role"]
    end
    
    subgraph "Network Resources<br/>(setups.tf)"
        VPC["aws_default_vpc<br/>sample"]
        SUBNETS["aws_subnet_ids<br/>all_default_subnets"]
        SG["aws_security_group<br/>sample"]
    end
    
    subgraph "Compute Environments<br/>(main.tf)"
        SPOT_ENV["aws_batch_compute_environment.spot<br/>count: length(instance_types)<br/>type: SPOT"]
        DEMAND_ENV["aws_batch_compute_environment.on_demand<br/>count: length(instance_types)<br/>type: EC2"]
    end
    
    subgraph "Job Queues<br/>(main.tf)"
        SPOT_QUEUE["aws_batch_job_queue.spot<br/>priority: 100"]
        DEMAND_QUEUE["aws_batch_job_queue.on_demand<br/>priority: 100"]
    end
    
    VAR_INSTANCES --> SPOT_ENV
    VAR_INSTANCES --> DEMAND_ENV
    VAR_VCPUS --> SPOT_ENV
    VAR_VCPUS --> DEMAND_ENV
    VAR_SPOT_BID --> SPOT_ENV
    
    ROLE_ECS --> PROFILE
    PROFILE --> SPOT_ENV
    PROFILE --> DEMAND_ENV
    ROLE_BATCH --> SPOT_ENV
    ROLE_BATCH --> DEMAND_ENV
    ROLE_SPOT --> SPOT_ENV
    
    VPC --> SUBNETS
    SUBNETS --> SPOT_ENV
    SUBNETS --> DEMAND_ENV
    SG --> SPOT_ENV
    SG --> DEMAND_ENV
    
    SPOT_ENV --> SPOT_QUEUE
    DEMAND_ENV --> DEMAND_QUEUE
```

**Diagram: Terraform Resource Dependencies**

The module creates resources in this order:
1. **IAM setup**: Three roles (`ecs_instance_role`, `aws_batch_service_role`, `aws_spot_fleet_service_role`) with appropriate policies [cloud/modules/cleanrl/setups.tf:1-75]().
2. **Network setup**: Default VPC with security group `aws_batch_compute_environment_security_group` allowing egress [cloud/modules/cleanrl/setups.tf:77-96]().
3. **Compute environments**: One per instance type for spot and on-demand [cloud/modules/cleanrl/main.tf:5-25, 41-63]().
4. **Job queues**: Linked to corresponding compute environments [cloud/modules/cleanrl/main.tf:27-35, 65-73]().

**Sources:** [cloud/modules/cleanrl/main.tf:1-74](), [cloud/modules/cleanrl/setups.tf:1-96](), [cloud/modules/cleanrl/variables.tf:1-37]()

---

## Instance Type Configuration

CleanRL's default configuration provisions several instance types optimized for different workloads. The Terraform module uses a `count` parameter to create parallel resources for each instance type.

### Instance Type Matrix

| Instance Type | vCPUs | Memory | GPU | Primary Use Case |
|--------------|-------|---------|-----|------------------|
| `g4dn.4xlarge` | 16 | 64 GB | NVIDIA T4 | Multi-GPU training, Atari with CNN [cloud/main.tf:21]() |
| `g4dn.xlarge` | 4 | 16 GB | NVIDIA T4 | Single-GPU training, MuJoCo [cloud/main.tf:22]() |
| `r5ad.large` | 2 | 16 GB | None | Memory-intensive CPU tasks [cloud/main.tf:23]() |
| `c5a.large` | 2 | 4 GB | None | Compute-optimized CPU tasks [cloud/main.tf:24]() |
| `c6g.medium` | 1 | 2 GB | None (ARM) | Lightweight testing, classic control [cloud/main.tf:26]() |
| `m6gd.medium` | 1 | 4 GB | None (ARM) | ARM-based development [cloud/main.tf:27]() |

Each instance type receives two compute environments (spot and on-demand) and two job queues, resulting in 12 total job queues for the default configuration [cloud/modules/cleanrl/main.tf:1-74]().

**Sources:** [cloud/main.tf:20-28](), [cloud/modules/cleanrl/variables.tf:25-36]()

---

## Docker and Environment Setup

The codebase includes comprehensive support for containerized execution and remote development environments.

### Docker Containerization
The primary `Dockerfile` uses `nvidia/cuda:11.4.2-runtime-ubuntu20.04` as a base [Dockerfile:1](). It installs essential system dependencies like `xvfb`, `ffmpeg`, and `python-opengl` for rendering environment frames [Dockerfile:6](). Python dependencies are managed using `uv` for high-performance installation [Dockerfile:11-14]().

### Gitpod Integration
For developers who prefer cloud-based IDEs, CleanRL provides a `.gitpod.yml` and `.gitpod.Dockerfile` [ .gitpod.yml:1-27](). This setup includes:
- **VNC Support**: Uses `workspace-full-vnc` for rendering GUI-based environments [ .gitpod.Dockerfile:1]().
- **Automated Setup**: Runs `uv pip install .` on initialization [ .gitpod.yml:5]().
- **MuJoCo Dependencies**: Pre-installs system libraries required for `mujoco_py` [ .gitpod.Dockerfile:16-20]().

For detailed specifications on the Docker build process and entrypoints, see [Docker Containers](#8.2).

**Sources:** [Dockerfile:1-22](), [ .gitpod.Dockerfile:1-21](), [ .gitpod.yml:1-27](), [.dockerignore:1-10]()

---

## Cost Optimization and Scaling

The cloud infrastructure implements several strategies to minimize costs:

1. **Spot Instances**: Leverages AWS Spot instances with a configurable `spot_bid_percentage` (default 50%) [cloud/modules/cleanrl/variables.tf:19-23]().
2. **Auto-scaling**: Compute environments are configured with `min_vcpus = 0` and `max_vcpus = 2000`, ensuring resources are only provisioned during active training [cloud/modules/cleanrl/variables.tf:1-5]().
3. **Allocation Strategies**: Supports `BEST_FIT` and `SPOT_CAPACITY_OPTIMIZED` to ensure jobs are placed on the most cost-effective or available hardware [cloud/modules/cleanrl/variables.tf:7-17]().

For a deep dive into configuring these AWS resources, see [AWS Batch Setup](#8.1).

**Sources:** [cloud/modules/cleanrl/main.tf:41-63](), [cloud/modules/cleanrl/variables.tf:1-23]()

---

