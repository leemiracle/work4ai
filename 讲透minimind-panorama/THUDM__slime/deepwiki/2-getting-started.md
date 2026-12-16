<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/slime · page 2 Getting Started · fetched 2026-11-26 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/quick_start.md](docs/en/get_started/quick_start.md)
- [docs/en/index.rst](docs/en/index.rst)
- [docs/zh/get_started/quick_start.md](docs/zh/get_started/quick_start.md)
- [docs/zh/index.rst](docs/zh/index.rst)

</details>



This page serves as the entry point for the `slime` LLM post-training framework [docs/en/index.rst:4-7](). It provides a high-level overview of initial setup, basic training execution, and checkpoint management. For detailed technical guides, implementation instructions, and troubleshooting, please refer to the respective child pages:
- [Installation and Environment Setup](#2.1) — Docker-based installation, dependencies, build system, environment config including patches
- [Quick Start Tutorial](#2.2) — Walk through a complete training example from data prep to training
- [Checkpoint Management and Conversion](#2.3) — Checkpoint formats, HF<->Megatron conversion pipeline, model weight management

---

## 2.1. Installation and Environment Setup

Setting up `slime` requires configuring a specialized environment that integrates Megatron-LM for high-performance training with SGLang for flexible data generation [docs/en/index.rst:4-7](). Because `slime` relies on precise kernel versions, custom patches, and deep integration frameworks (such as FlashAttention, DeepGEMM, and DeepEP), using the official Docker release (`slimerl/slime:latest` or `slimerl/slime:latest-cu130`) is strongly recommended over manual compilation [docs/en/get_started/quick_start.md:6-16](). 

The Docker environment pre-packs the correct versions of PyTorch, SGLang, and Megatron-LM, alongside versioned patch stacks [docs/en/get_started/quick_start.md:6-9](). Supported hardware configurations include NVIDIA H100/H200 and Blackwell B200/B300 using CUDA 13.0 images with forward-compatibility libraries [docs/en/get_started/quick_start.md:9-16](). For non-Docker or offline development workflows, an automated build script `build_conda.sh` is provided to construct a compatible conda environment from source [docs/en/get_started/quick_start.md:50-62](). Package installation is finalized via `pip install -e . --no-deps` within the `slime` directory [docs/en/get_started/quick_start.md:38-45]().

For full details on container startup commands (`docker run --rm --gpus all --ipc=host --shm-size=16g`), hardware platform support, dependency management, and patch application, see [Installation and Environment Setup](#2.1).

### Setup and Environment Architecture
Title: "Setup and Environment Architecture"
```mermaid
graph TB
    subgraph "EnvironmentSources"
        DockerImage["slimerl/slime:latest-cu130"]
        CondaScript["build_conda.sh"]
    end
    
    subgraph "CoreDependencies"
        MegatronLM["megatron.core"]
        SGLangEngine["sglang"]
        FlashAttention["flash_attn"]
        DeepGEMM["deep_gemm"]
    end
    
    subgraph "InstallationActions"
        SetupPy["pip install -e . --no-deps"]
    end
    
    DockerImage --> SetupPy
    CondaScript --> CoreDependencies
    CoreDependencies --> SetupPy
```
Sources: [docs/en/get_started/quick_start.md:6-45](), [docs/en/get_started/quick_start.md:50-62]()

---

## 2.2. Quick Start Tutorial

Once the environment is active, training a model follows an integrated rollout-train loop where data generation, reward calculation, and policy updates flow through a unified data buffer [docs/en/index.rst:4-7](), [docs/en/get_started/quick_start.md:75-79](). The quick start workflow guides users through downloading model weights, mounting experiment paths (`-v /shared/data:/data`), structuring configuration scripts, and executing training entry points [docs/en/get_started/quick_start.md:75-79]().

To maintain on-policy correctness, `slime` enforces strict batch sizing and path mounting constraints between data sampling and model parameter updates [docs/en/get_started/quick_start.md:75-79]().

For a complete walkthrough of data preparation, execution arguments, and monitoring, see [Quick Start Tutorial](#2.2).

### Training Loop Execution Flow
Title: "Training Loop Execution Flow"
```mermaid
graph LR
    subgraph "DataGeneration"
        PromptDataset["PromptDataset"] --> RolloutManager["RolloutManager"]
        RolloutManager --> SGLangEngine["SglangEngine"]
    end
    
    subgraph "TrainingBackend"
        SGLangEngine -->|"GeneratedSamples"| DataBuffer["DataBuffer"]
        DataBuffer --> MegatronTrainRayActor["MegatronTrainRayActor"]
        MegatronTrainRayActor -->|"WeightSync"| SGLangEngine
    end
```
Sources: [docs/en/index.rst:4-7](), [docs/en/get_started/quick_start.md:75-79]()

---

## 2.3. Checkpoint Management and Conversion

Because Megatron-LM manages weights using a parallel sharded layout (`torch_dist` format), standard Hugging Face checkpoints cannot be loaded directly by the Megatron training backend [docs/en/get_started/quick_start.md:75-79](). `slime` provides dedicated conversion utilities to bridge Hugging Face and Megatron formats in both directions [docs/en/get_started/quick_start.md:75-79]().

The conversion pipeline utilizes conversion scripts such as `tools/convert_hf_to_torch_dist.py` for transforming Hugging Face inputs into sharded actor and reference checkpoints, and `tools/convert_torch_dist_to_hf.py` for exporting trained Megatron iterations back into standard Hugging Face weights [docs/en/get_started/quick_start.md:75-79](). Proper vocabulary sizing and model configuration scripts must be supplied during conversion to prevent shape mismatches caused by Megatron embedding padding [docs/en/get_started/quick_start.md:75-79]().

For detailed instructions on bidirectional checkpoint conversion, format specifications, and weight management, see [Checkpoint Management and Conversion](#2.3).

### Checkpoint Conversion Pipeline
Title: "Checkpoint Conversion Pipeline"
```mermaid
graph LR
    subgraph "HuggingFaceSpace"
        HFCheckpoint["HF_Checkpoint"]
    end
    
    subgraph "ConversionUtilities"
        ScriptToTorchDist["tools/convert_hf_to_torch_dist.py"]
        ScriptToHF["tools/convert_torch_dist_to_hf.py"]
    end
    
    subgraph "MegatronSpace"
        TorchDistCheckpoint["torch_dist_Checkpoint"]
    end
    
    HFCheckpoint --> ScriptToTorchDist
    ScriptToTorchDist --> TorchDistCheckpoint
    TorchDistCheckpoint --> ScriptToHF
    ScriptToHF --> HFCheckpoint
```
Sources: [docs/en/get_started/quick_start.md:75-79]()

---

