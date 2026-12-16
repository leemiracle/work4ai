<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_ppo_trainer.yml](.github/workflows/e2e_ppo_trainer.yml)
- [README.md](README.md)
- [docs/faq/faq.rst](docs/faq/faq.rst)
- [docs/index.rst](docs/index.rst)
- [docs/start/install.rst](docs/start/install.rst)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [uv.lock](uv.lock)

</details>



This page guides the installation and environment setup of `verl` for various use cases, deployment pipelines, and hardware targets. As a parent page, it provides a high-level architectural overview of dependencies and installation strategies, linking to specialized child pages for deep technical instructions.

Sources: [README.md:22-26](), [docs/start/install.rst:1-15]()

---

## What Gets Installed

`verl` is a modular RL framework that bridges training and inference engines, decoupling computation and data dependencies to integrate cleanly with frameworks like PyTorch FSDP, Megatron-LM, vLLM, and SGLang [README.md:32-33](), [docs/index.rst:4-14](). 

The core system consists of framework orchestration (`verl-core`), distributed execution via Ray [setup.py:38](), data exchange formatting via TensorDict [setup.py:40](), and optional accelerator-specific backends for training and rollout generation.

Title: "Verl Installation and Dependency Mapping"
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        UserIntent[""I want to set up verl training""]
        SetupGoal[""Install framework and dependencies""]
    end

    subgraph "Code_Entity_Space_verl"
        VerlPkg["verl_Package<br/>'pip install -e .'"]
        SetupPy["setup.py<br/>Defines_install_requires"]
        PyProject["pyproject.toml<br/>uv_workflow_configuration"]
        
        subgraph "Core_Dependencies"
            PyTorch["'torch'<br/>CUDA_runtime"]
            Ray["'ray[default]>=2.41.0'<br/>Distributed_runtime"]
            TensorDict["'tensordict>=0.8.0'<br/>Data_exchange_format"]
        end
        
        subgraph "Training_Engines"
            FSDPEngine["FSDPEngine<br/>PyTorch_Native"]
            MegatronEngine["MegatronEngine<br/>'megatron-bridge'_package"]
        end
        
        subgraph "Inference_Engines"
            vLLM["'vllm==0.32.0'<br/>Continuous_batching"]
            SGLang["'sglang==0.5.20'<br/>Radix_attention"]
        end
    end
    
    UserIntent --> VerlPkg
    VerlPkg --> SetupPy
    VerlPkg --> PyProject
    SetupPy --> PyTorch
    SetupPy --> Ray
    SetupPy --> TensorDict
    
    PyTorch --> FSDPEngine
    SetupPy -.->|"extras_require['megatron']"| MegatronEngine
    SetupPy -.->|"extras_require['vllm']"| vLLM
    SetupPy -.->|"extras_require['sglang']"| SGLang
```
Sources: [setup.py:26-77](), [pyproject.toml:33-172](), [requirements.txt:1-28]()

---

## 2.1. Standard Installation

Standard installation workflows leverage `uv` lockfile management [docs/start/install.rst:31-36]() or standard `pip` fallbacks via `setup.py` [setup.py:15-105](). The project defines shared core dependencies in `verl-core` alongside mutually exclusive backend extras such as `fsdp`, `megatron`, `vllm`, and `sglang` [pyproject.toml:33-172](). 

For comprehensive instructions covering pip/uv usage, `uv.lock` management, environment synchronization scripts, and core vs. extra package separation, see [Standard Installation](#2.1).

Sources: [docs/start/install.rst:31-140](), [pyproject.toml:13-172](), [setup.py:26-77]()

---

## 2.2. Hardware-Specific Installation

Different hardware backends require specialized configurations. While NVIDIA CUDA relies on standard PyTorch distributions and prebuilt container images [docs/start/install.rst:7-8](), alternative hardware architectures such as AMD ROCm and Huawei Ascend NPU (`CANN`, `torch_npu`, `MindSpeed`) utilize dedicated platform toolkits and custom container environments [docs/start/install.rst:57-61]().

For detailed instructions on vendor-specific drivers, container image tags, and specialized multi-chip configurations, see [Hardware-Specific Installation](#2.2).

Title: "Hardware and Deployment Target Architecture"
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NvidiaGoal[""Run on NVIDIA DGX cluster""]
        AmdGoal[""Run on AMD ROCm hardware""]
        AscendGoal[""Run on Huawei Ascend NPU""]
    end

    subgraph "Code_Entity_Space_verl"
        CudaWorkflow["docs/start/install.rst<br/>CUDA_uv_workflow"]
        DockerContainer["docker/Dockerfile.uv.cu130<br/>Prebuilt_CUDA_Image"]
        AmdDocs["amd_tutorial/index.rst<br/>ROCm_Integration"]
        AscendDocs["ascend_tutorial/index.rst<br/>CANN_MindSpeed"]
    end

    NvidiaGoal --> CudaWorkflow
    NvidiaGoal --> DockerContainer
    AmdGoal --> AmdDocs
    AscendGoal --> AscendDocs
```
Sources: [docs/start/install.rst:55-61](), [docs/index.rst:171-176]()

---

## Verification

After completing the setup, verify your environment by checking package imports and accelerator availability:

```bash
# Verify verl package installation
python3 -c "import verl; print('verl loaded successfully')"

# Verify PyTorch backend availability
python3 -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
```

Sources: [docs/start/install.rst:80-86]()

---

