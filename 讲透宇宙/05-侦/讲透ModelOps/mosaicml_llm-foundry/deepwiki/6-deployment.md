<!-- source: DeepWiki mcp.deepwiki.com · repo mosaicml/llm-foundry · page 6 Deployment · fetched 2026-11-28 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [mcli/mcli-1b-eval.yaml](mcli/mcli-1b-eval.yaml)
- [mcli/mcli-1b-max-seq-len-8k.yaml](mcli/mcli-1b-max-seq-len-8k.yaml)
- [mcli/mcli-1b.yaml](mcli/mcli-1b.yaml)
- [mcli/mcli-benchmark-mpt.yaml](mcli/mcli-benchmark-mpt.yaml)
- [mcli/mcli-convert-composer-to-hf.yaml](mcli/mcli-convert-composer-to-hf.yaml)
- [mcli/mcli-hf-eval.yaml](mcli/mcli-hf-eval.yaml)
- [mcli/mcli-hf-generate.yaml](mcli/mcli-hf-generate.yaml)
- [mcli/mcli-llama3-70b-instruct-finetune.yaml](mcli/mcli-llama3-70b-instruct-finetune.yaml)
- [mcli/mcli-openai-eval.yaml](mcli/mcli-openai-eval.yaml)
- [mcli/mcli-pretokenize-oci-upload.yaml](mcli/mcli-pretokenize-oci-upload.yaml)

</details>



## Purpose and Scope

This page provides an overview of deployment options and infrastructure for running LLM Foundry workloads. It covers Docker images, MCLI (MosaicML Cloud) workflows, and the CI/CD pipeline. For detailed information about specific workflows, see:
- [MCLI Workflows](#6.1) — Using MosaicML Cloud (MCLI) YAML configurations for training, evaluation, and inference at scale
- [Docker Images and CI/CD](#6.2) — Understanding the Docker image structure, available variants, and the CI/CD pipeline for testing and releases
- [MosaicML Platform Integration](#6.3) — Integrating with MosaicML platform features including logging, model registry, and analytics

For training configuration details, see [Training Configuration and Workflows](#4.1). For model conversion and export, see [Model Conversion and Export](#5.4).

## Deployment Options Overview

LLM Foundry supports three primary deployment approaches:

| Deployment Method | Use Case | Infrastructure Required |
|------------------|----------|------------------------|
| **MCLI Workflows** | Production training/eval at scale | MosaicML Cloud access |
| **Docker Containers** | Standardized environments, local or cloud | Docker runtime, GPU support |
| **Direct Installation** | Development and experimentation | Python environment, manual dependency management |

The recommended approach is using Docker containers with MCLI for production workloads, as this provides consistent environments and seamless cloud orchestration.

**Sources:** [setup.py:1-171]()

## Docker Image Architecture

```mermaid
graph TB
    subgraph "Base Images"
        PyTorchBase["mosaicml/pytorch:2.7.0_cu128<br/>-python3.12-ubuntu22.04"]
    end
    
    subgraph "LLM Foundry Dockerfile"
        DF["Dockerfile"]
        Install["pip install ./llm-foundry[DEP_GROUPS]"]
        Uninstall["Optional: pip uninstall llm-foundry"]
    end
    
    subgraph "LLM Foundry Images"
        FoundryStandard["mosaicml/llm-foundry:2.7.0_cu128-latest<br/>Dependencies: [all]"]
    end
    
    PyTorchBase --> DF
    DF --> Install
    Install --> Uninstall
    Uninstall --> FoundryStandard
```

**Docker Image Variants**

The `mosaicml/llm-foundry` images extend base PyTorch images with LLM Foundry dependencies installed. The build process uses arguments like `DEP_GROUPS` to specify which extras to include [Dockerfile:8]().

| Image | PyTorch | CUDA | Purpose |
|-------|---------|------|---------|
| `mosaicml/llm-foundry:2.7.0_cu128-latest` | 2.7.0 | 12.8 | Default production/CI image [mcli/mcli-1b.yaml:24]() |

**Important:** The `mosaicml/llm-foundry` images are often built to cache dependencies. In many MCLI workflows, the actual source code is re-installed from a specific git branch via the `integrations` block [mcli/mcli-1b.yaml:1-7]().

**Sources:** [Dockerfile:1-27](), [mcli/mcli-1b.yaml:24]()

## MCLI YAML Configuration Structure

```mermaid
graph TB
    subgraph "MCLI YAML File Structure"
        TopLevel["Top-Level Fields"]
        
        Name["name: run-identifier"]
        Image["image: mosaicml/llm-foundry:tag"]
        Compute["compute:<br/>gpus, gpu_type, cluster"]
        
        Integrations["integrations:<br/>- git_repo<br/>- pip_packages"]
        Command["command: |<br/>shell commands to execute"]
        Parameters["parameters:<br/>injected as /mnt/config/parameters.yaml"]
    end
    
    subgraph "Code Entity Mapping"
        GitRepo["git_repo: mosaicml/llm-foundry"]
        TrainScript["train/train.py"]
        EvalScript["eval/eval.py"]
        DataPrep["data_prep/convert_dataset_hf.py"]
    end
    
    TopLevel --> Name
    TopLevel --> Image
    TopLevel --> Compute
    TopLevel --> Integrations
    TopLevel --> Command
    TopLevel --> Parameters
    
    Integrations --> GitRepo
    Command --> TrainScript
    Command --> EvalScript
    Command --> DataPrep
```

**Common MCLI Configuration Pattern**

All MCLI YAML files follow a consistent structure where `parameters` are injected as a file at `/mnt/config/parameters.yaml` [mcli/mcli-hf-eval.yaml:21-22]().

```yaml
# Unique run identifier
name: my-run-name

# Docker image to use
image: mosaicml/llm-foundry:2.7.0_cu128-latest

# Compute resources
compute:
  gpus: 8

# Code and dependencies
integrations:
- integration_type: git_repo
  git_repo: mosaicml/llm-foundry
  git_branch: v0.21.0
  pip_install: .[gpu]

# Commands to execute
command: |
  cd llm-foundry/scripts
  composer train/train.py /mnt/config/parameters.yaml
```

**Sources:** [mcli/mcli-1b.yaml:1-38](), [mcli/mcli-hf-eval.yaml:1-56]()

## Workload Types and MCLI Templates

### Training and Data Preparation

Training workloads often combine data conversion and model training in a single command block.

```bash
# Data conversion command pattern
python data_prep/convert_dataset_hf.py \
  --dataset allenai/c4 --data_subset en \
  --out_root ./my-copy-c4 --splits train_small val_small \
  --concat_tokens 2048 --tokenizer EleutherAI/gpt-neox-20b

# Training command pattern
composer train/train.py /mnt/config/parameters.yaml
```

**Sources:** [mcli/mcli-1b-max-seq-len-8k.yaml:13-19](), [mcli/mcli-1b.yaml:13-23]()

### Evaluation Workloads

Evaluation workloads support three model sources:
1. **HuggingFace Hub models**: Using `meta-llama/Meta-Llama-3-8B` [mcli/mcli-hf-eval.yaml:31]().
2. **Composer checkpoints**: Using custom MPT architectures [mcli/mcli-1b-eval.yaml:29]().
3. **OpenAI API models**: Using `openai_chat` or `openai_causal_lm` [mcli/mcli-openai-eval.yaml:30-39]().

All evaluation configs use the `eval/eval.py` script [mcli/mcli-hf-eval.yaml:11]().

**Sources:** [mcli/mcli-hf-eval.yaml:1-56](), [mcli/mcli-1b-eval.yaml:1-60](), [mcli/mcli-openai-eval.yaml:1-47]()

### Inference and Conversion Workloads

```mermaid
graph LR
    subgraph "Inference Scripts"
        Convert["convert_composer_to_hf.py"]
        Generate["hf_generate.py"]
        Bench["benchmarking/benchmark.py"]
    end
    
    subgraph "MCLI YAMLs"
        MCLI_Conv["mcli-convert-composer-to-hf.yaml"]
        MCLI_Gen["mcli-hf-generate.yaml"]
        MCLI_Bench["mcli-benchmark-mpt.yaml"]
    end
    
    MCLI_Conv --> Convert
    MCLI_Gen --> Generate
    MCLI_Bench --> Bench
```

- **Conversion**: Converts Composer `.pt` checkpoints to HuggingFace format [mcli/mcli-convert-composer-to-hf.yaml:11-14]().
- **Generation**: Runs inference on HF-formatted models, supporting cloud storage (S3/OCI) downloads [mcli/mcli-hf-generate.yaml:12-36]().
- **Benchmarking**: Measures latency and throughput for MPT models [mcli/mcli-benchmark-mpt.yaml:21]().

**Sources:** [mcli/mcli-convert-composer-to-hf.yaml:1-25](), [mcli/mcli-hf-generate.yaml:1-47](), [mcli/mcli-benchmark-mpt.yaml:1-22]()

## Compute Resource Configuration

**GPU Requirements by Workload:**

| Workload | GPUs | Example MCLI Config |
|----------|------|----------|
| MPT-1B training | 8 | `mcli-1b.yaml` [mcli/mcli-1b.yaml:28]() |
| Llama-3-8B eval | 8 | `mcli-hf-eval.yaml` [mcli/mcli-hf-eval.yaml:15]() |
| Llama-3.1-70B finetune | 16 | `mcli-llama3-70b-instruct-finetune.yaml` [mcli/mcli-llama3-70b-instruct-finetune.yaml:18]() |
| Pre-tokenization | 8 | `mcli-pretokenize-oci-upload.yaml` [mcli/mcli-pretokenize-oci-upload.yaml:4]() |

**MCLI Compute Configuration:**

```yaml
compute:
  gpus: 8                    # Number of GPUs [mcli/mcli-1b.yaml:28]
  gpu_type: a100_80gb       # Optional: GPU type [mcli/mcli-1b.yaml:32]
```

**Sources:** [mcli/mcli-1b.yaml:28-32](), [mcli/mcli-llama3-70b-instruct-finetune.yaml:18-21]()

---

