<!-- source: DeepWiki mcp.deepwiki.com · repo datajuicer/data-juicer · page 10 Deployment · fetched 2026-11-28 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-docker-oss.yml](.github/workflows/publish-docker-oss.yml)
- [.github/workflows/publish-docker.yml](.github/workflows/publish-docker.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [Dockerfile](Dockerfile)
- [data_juicer/ops/common/prompt2prompt_pipeline.py](data_juicer/ops/common/prompt2prompt_pipeline.py)
- [data_juicer/ops/mapper/image_tagging_mapper.py](data_juicer/ops/mapper/image_tagging_mapper.py)
- [data_juicer/ops/mapper/video_captioning_from_audio_mapper.py](data_juicer/ops/mapper/video_captioning_from_audio_mapper.py)
- [data_juicer/ops/mapper/video_captioning_from_summarizer_mapper.py](data_juicer/ops/mapper/video_captioning_from_summarizer_mapper.py)
- [data_juicer/ops/mapper/video_tagging_from_frames_mapper.py](data_juicer/ops/mapper/video_tagging_from_frames_mapper.py)
- [data_juicer/utils/lazy_loader.py](data_juicer/utils/lazy_loader.py)
- [tests/utils/test_lazy_loader.py](tests/utils/test_lazy_loader.py)

</details>



This page provides an overview of deployment options for Data-Juicer in production environments, including Docker containers, PyPI packages, and CI/CD workflows. For detailed information on specific deployment topics, see the child pages:

- **[Docker Images](#10.1)**: Base and embodied Docker images, build process, layer structure.
- **[CI/CD Pipeline](#10.2)**: GitHub Actions workflows for testing, building, and publishing.
- **[Package Publishing](#10.3)**: PyPI and Docker Hub deployment, version management.
- **[Production Considerations](#10.4)**: Best practices for scaling, monitoring, and troubleshooting.
- **[Cluster Deployment (Slurm and DLC)](#10.5)**: Running on multi-node clusters using Slurm and Alibaba Cloud DLC.
- **[Third-party Integrations](#10.6)**: Integration with Megatron-LM, HELM, and specialized multimodal models.

---

## Deployment Architecture Overview

Data-Juicer supports multiple deployment pathways from development to production environments.

#### Deployment Architecture Diagram

```mermaid
graph TB
    subgraph ReleaseTriggers["Release Triggers"]
        GitHubRelease["GitHub Release<br/>types: [published]"]
        WorkflowDispatch["workflow_dispatch<br/>Manual trigger"]
    end
    
    subgraph CICDWorkflows["CI/CD Workflows"]
        PublishPyPI["publish-pypi.yml<br/>hatch build + PyPI upload"]
        PublishDocker["publish-docker.yml<br/>Docker build + push"]
        PublishOSS["publish-docker-oss.yml<br/>Aliyun OSS sync"]
    end
    
    subgraph DistributionChannels["Distribution Channels"]
        PyPI["PyPI<br/>pip install py-data-juicer"]
        DockerHub["Docker Hub<br/>datajuicer/data-juicer:latest"]
        AliyunOSS["Aliyun OSS<br/>data-juicer-latest.tar.gz"]
    end
    
    subgraph DeploymentTargets["Deployment Targets"]
        LocalEnv["Local Development<br/>uv pip install -e .[all]"]
        SingleNode["Single Node<br/>docker run --gpus all"]
        RayCluster["Ray Cluster<br/>ray start --head/--address"]
        SlurmCluster["Slurm Cluster<br/>srun run_slurm.sh"]
        DLC["Alibaba Cloud DLC<br/>run_on_dlc.sh"]
    end
    
    GitHubRelease --> PublishPyPI
    GitHubRelease --> PublishDocker
    WorkflowDispatch --> PublishPyPI
    WorkflowDispatch --> PublishDocker
    WorkflowDispatch --> PublishOSS
    
    PublishPyPI --> PyPI
    PublishDocker --> DockerHub
    PublishOSS --> AliyunOSS
    
    PyPI --> LocalEnv
    PyPI --> SingleNode
    DockerHub --> SingleNode
    DockerHub --> RayCluster
    AliyunOSS --> RayCluster
    LocalEnv --> SlurmCluster
    LocalEnv --> DLC
```

**Sources:** [.github/workflows/publish-pypi.yml:1-45](), [.github/workflows/publish-docker.yml:1-74](), [.github/workflows/publish-docker-oss.yml:1-42]()

---

## Distribution Channels

### PyPI Package
The `py-data-juicer` package is published to PyPI via the `publish-pypi.yml` workflow. It uses `hatch build` to create the wheel and validates the installation by checking the version and CLI availability before final upload. For details, see [Package Publishing](#10.3).

**Sources:** [.github/workflows/publish-pypi.yml:30-45]()

### Docker Hub Images
Pre-built Docker images are available as `datajuicer/data-juicer`. The `publish-docker.yml` workflow extracts the version from `data_juicer/__init__.py` and tags the image accordingly. For details, see [Docker Images](#10.1) and [Package Publishing](#10.3).

**Sources:** [.github/workflows/publish-docker.yml:58-74](), [Dockerfile:1-61]()

### Aliyun OSS Mirror
For environments with restricted access to Docker Hub, images are synced to Aliyun OSS weekly. This process exports the Docker image to a compressed tarball (`.tar.gz`) for direct download. For details, see [Package Publishing](#10.3).

**Sources:** [.github/workflows/publish-docker-oss.yml:26-37]()

---

## Cluster Deployment (Slurm and DLC)

Data-Juicer provides scripts for deploying on high-performance computing (HPC) clusters and cloud containers. For details, see [Cluster Deployment (Slurm and DLC)](#10.5).

### Multi-Node Partitioning Strategy
To execute across multiple nodes without Ray, Data-Juicer uses a data partitioning strategy. The `partition_data_dlc.py` script distributes video/data entries to specific hostnames based on total video size to ensure load balancing.

#### Cluster Execution Flow

```mermaid
graph LR
    subgraph MasterNode["Master Node"]
        PartitionScript["partition_data_dlc.py"]
        SlurmScript["run_slurm.sh"]
    end

    subgraph ComputeNodes["Compute Nodes"]
        Node1["Node 1<br/>run_on_dlc.sh"]
        Node2["Node 2<br/>run_on_dlc.sh"]
        NodeN["Node N<br/>run_on_dlc.sh"]
    end

    subgraph DataStorage["Shared Storage"]
        Dataset["Full Dataset<br/>.jsonl"]
        Config["Global Config<br/>.yaml"]
    end

    PartitionScript -- "Reads" --> Dataset
    PartitionScript -- "Creates host-specific" --> NodeFiles["dataset_node_hostname.jsonl"]
    SlurmScript -- "srun" --> Node1
    SlurmScript -- "srun" --> Node2
    
    Node1 -- "Updates config" --> LocalConfig1["config_node1.yaml"]
    LocalConfig1 -- "Runs" --> DJProcess1["tools/process_data.py"]
```

**Sources:** [scripts/run_slurm.sh:18-33](), [scripts/dlc/partition_data_dlc.py:23-52](), [scripts/dlc/run_on_dlc.sh:31-48]()

### Slurm Support
The `scripts/run_slurm.sh` script automates the process of identifying idle nodes via `sinfo`, partitioning the dataset, and launching parallel `srun` tasks. It uses `exclusive` mode to ensure dedicated resources for data-intensive processing.

**Sources:** [scripts/run_slurm.sh:1-10]()

### Alibaba Cloud DLC
The `scripts/dlc/run_on_dlc.sh` script handles the node-level configuration. It dynamically generates a new configuration file for each host by modifying the `dataset_path` and `export_path` to point to the host's specific data partition.

**Sources:** [scripts/dlc/run_on_dlc.sh:15-45]()

---

## Production Considerations

When deploying in production, consider the following components:

- **Docker Layer Structure**: The `Dockerfile` uses `uv` for high-speed dependency resolution and includes a full CUDA devel environment to support C++ and Cython extensions like `minhash.cpp`. For details, see [Docker Images](#10.1).
- **Embodied AI Workloads**: For robotics and simulation data, use `Dockerfile.embodied`, which integrates NVIDIA Isaac Sim and Isaac Lab. For details, see [Docker Images](#10.1).
- **Prompt2Prompt Pipelines**: Production deployments for image/video generation often utilize the `Prompt2PromptPipeline` (inheriting from `StableDiffusionXLPipeline`) for controlled data synthesis. This pipeline is defined in [data_juicer/ops/common/prompt2prompt_pipeline.py:32-68]() and leverages `LazyLoader` for its `diffusers` and `torch` dependencies [data_juicer/ops/common/prompt2prompt_pipeline.py:8-9]().
- **Lazy Loading of Dependencies**: Data-Juicer extensively uses `LazyLoader` [data_juicer/utils/lazy_loader.py:41-487]() to manage optional dependencies, ensuring that packages like `torch`, `transformers`, and `ram` are only loaded when needed. This reduces the initial memory footprint and startup time. The `LazyLoader.check_packages()` method [data_juicer/utils/lazy_loader.py:290-300]() is used by operators like `VideoCaptioningFromSummarizerMapper` [data_juicer/ops/mapper/video_captioning_from_summarizer_mapper.py:89-99]() and `VideoTaggingFromFramesMapper` [data_juicer/ops/mapper/video_tagging_from_frames_mapper.py:76-78]() to ensure necessary packages are installed before use.

For more details, see [Production Considerations](#10.4) and [Third-party Integrations](#10.6).

**Sources:** [Dockerfile:37-58](), [data_juicer/ops/common/prompt2prompt_pipeline.py:32-68](), [data_juicer/ops/common/prompt2prompt_pipeline.py:8-9](), [data_juicer/utils/lazy_loader.py:41-487](), [data_juicer/utils/lazy_loader.py:290-300](), [data_juicer/ops/mapper/video_captioning_from_summarizer_mapper.py:89-99](), [data_juicer/ops/mapper/video_tagging_from_frames_mapper.py:76-78](), [data_juicer/ops/mapper/image_tagging_mapper.py:42-44](), [data_juicer/ops/mapper/video_captioning_from_audio_mapper.py:37-45]()

---

