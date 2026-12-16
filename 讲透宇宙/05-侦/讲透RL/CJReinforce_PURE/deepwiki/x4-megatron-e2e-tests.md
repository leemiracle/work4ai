<!-- source: DeepWiki mcp.deepwiki.com · repo CJReinforce/PURE · extra page Megatron E2E Tests · fetched 2026-12-07 -->

# Megatron E2E Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_gsm8k_megatron.yml](.github/workflows/e2e_gsm8k_megatron.yml)

</details>



## Purpose and Scope

This document covers the end-to-end (E2E) testing workflow for large-scale model training using Megatron-LM integration. The Megatron E2E tests validate that the PURE training system correctly integrates with NVIDIA's Megatron-LM core_r0.11.0 for distributed training of large language models on the GSM8K mathematical reasoning dataset.

The tests specifically cover:
- Deepseek model training with Megatron-LM backend
- Qwen model training with Megatron-LM backend
- Integration of Megatron-LM's tensor and pipeline parallelism features
- Compatibility with the VERL framework on 8 L20 GPUs

For general E2E test architecture, see [4.2](#4.2). For standard GSM8K E2E tests without Megatron, see [4.2.1](#4.2.1). For large-scale training configuration details, see [2.5](#2.5).

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:1-59]()

---

## Workflow Overview

The `e2e_gsm8k_megatron` workflow is a specialized E2E test suite that validates the integration between PURE's training system and NVIDIA's Megatron-LM framework for large-scale model training.

```mermaid
graph TB
    subgraph Trigger["Workflow Triggers"]
        PUSH["Push to main/v0.2.x<br/>Python files changed"]
        PR["Pull Request to main/v0.2.x<br/>Python/YAML/shell changed"]
    end
    
    subgraph Runner["Self-Hosted Infrastructure"]
        L20["l20-0 Runner<br/>8x L20 GPUs"]
        CONTAINER["Container:<br/>verl:vemlp-th2.4.0-cu124-<br/>vllm0.6.3-ray2.10-<br/>te2.0-megatron0.11.0"]
    end
    
    subgraph Tests["Test Execution"]
        SETUP["Setup Steps"]
        DATASET["Dataset Preparation"]
        DEEPSEEK["Deepseek+Megatron Test"]
        QWEN["Qwen+Megatron Test"]
    end
    
    PUSH --> L20
    PR --> L20
    L20 --> CONTAINER
    CONTAINER --> SETUP
    SETUP --> DATASET
    DATASET --> DEEPSEEK
    DEEPSEEK --> QWEN
    
    SETUP -.includes.-> CHECKOUT["actions/checkout@v4.2.2"]
    SETUP -.includes.-> INSTALL["pip install -e .[test]"]
    DATASET -.runs.-> GSM8K_PREP["examples/data_preprocess/gsm8k.py"]
    DEEPSEEK -.runs.-> DS_SCRIPT["tests/e2e/run_deepseek_megatron.sh"]
    QWEN -.runs.-> QW_SCRIPT["tests/e2e/run_qwen_megatron.sh"]
```

**Workflow Characteristics:**
- **Name:** `e2e_gsm8k_megatron`
- **Megatron Version:** core_r0.11.0
- **Runner:** `self-hosted, l20-0`
- **GPU Configuration:** 8x NVIDIA L20 GPUs with 10GB shared memory
- **Test Duration:** Full E2E training validation

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:1-59]()

---

## Container Environment

The Megatron E2E tests run in a specialized Docker container that includes all dependencies for large-scale distributed training.

### Container Specification

```mermaid
graph LR
    subgraph Container["Container Image"]
        IMAGE["whatcanyousee/verl:vemlp-th2.4.0-<br/>cu124-vllm0.6.3-ray2.10-<br/>te2.0-megatron0.11.0-v0.0.5"]
    end
    
    subgraph Components["Key Components"]
        TORCH["PyTorch 2.4.0"]
        CUDA["CUDA 12.4"]
        VLLM["vLLM 0.6.3"]
        RAY["Ray 2.10"]
        TE["Transformer Engine 2.0"]
        MEGATRON["Megatron-LM 0.11.0"]
    end
    
    subgraph Environment["Environment Setup"]
        PROXY["HTTP/HTTPS Proxy"]
        HF["HF_HUB_ENABLE_HF_TRANSFER=1"]
        PYTHONPATH["/opt/nvidia/Megatron-LM"]
    end
    
    IMAGE --> TORCH
    IMAGE --> CUDA
    IMAGE --> VLLM
    IMAGE --> RAY
    IMAGE --> TE
    IMAGE --> MEGATRON
    
    Container --> Environment
```

### Key Environment Variables

| Variable | Value | Purpose |
|----------|-------|---------|
| `HTTP_PROXY` | `${{ secrets.PROXY_HTTP }}` | Corporate proxy for HTTP |
| `HTTPS_PROXY` | `${{ secrets.PROXY_HTTPS }}` | Corporate proxy for HTTPS |
| `NO_PROXY` | `localhost,127.0.0.1` | Proxy bypass for local services |
| `HF_HUB_ENABLE_HF_TRANSFER` | `1` | Enable optimized Hugging Face transfers |
| `PYTHONPATH` | `$PYTHONPATH:/opt/nvidia/Megatron-LM` | Add Megatron-LM to Python path |

### Container Options

The container is configured with:
- **GPU Access:** `--gpus all` - Full access to all 8 L20 GPUs
- **Shared Memory:** `--shm-size=10g` - 10GB shared memory for distributed training

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:31-38](), [.github/workflows/e2e_gsm8k_megatron.yml:53](), [.github/workflows/e2e_gsm8k_megatron.yml:58]()

---

## Test Execution Pipeline

The Megatron E2E test suite follows a structured execution pipeline with setup, data preparation, and model-specific test phases.

```mermaid
graph TD
    subgraph Setup["Setup Phase"]
        CHECKOUT["actions/checkout@11bd71901<br/>fetch-depth: 0"]
        PIP_HF["pip3 install hf_transfer"]
        PIP_VERL["pip3 install -e .[test]"]
    end
    
    subgraph DataPrep["Data Preparation"]
        GSM8K["python3 examples/data_preprocess/gsm8k.py"]
    end
    
    subgraph DeepseekTest["Deepseek Test"]
        DS_STOP["ray stop --force"]
        DS_PATH["export PYTHONPATH=<br/>$PYTHONPATH:/opt/nvidia/Megatron-LM"]
        DS_RUN["bash tests/e2e/run_deepseek_megatron.sh"]
    end
    
    subgraph QwenTest["Qwen Test"]
        QW_STOP["ray stop --force"]
        QW_PATH["export PYTHONPATH=<br/>$PYTHONPATH:/opt/nvidia/Megatron-LM"]
        QW_RUN["bash tests/e2e/run_qwen_megatron.sh"]
    end
    
    CHECKOUT --> PIP_HF
    PIP_HF --> PIP_VERL
    PIP_VERL --> GSM8K
    GSM8K --> DS_STOP
    DS_STOP --> DS_PATH
    DS_PATH --> DS_RUN
    DS_RUN --> QW_STOP
    QW_STOP --> QW_PATH
    QW_PATH --> QW_RUN
```

### Setup Steps

**Step 1: Repository Checkout**
- Uses `actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683` (v4.2.2)
- Fetches full git history with `fetch-depth: 0`

**Step 2: Dependency Installation**
- Installs `hf_transfer` for optimized Hugging Face downloads
- Installs PURE repository with test dependencies: `pip3 install -e .[test]`

**Step 3: Dataset Preparation**
- Runs `examples/data_preprocess/gsm8k.py` to prepare the GSM8K dataset
- Processes dataset for mathematical reasoning training

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:40-49]()

---

## Deepseek Model Tests

The first major test validates training the Deepseek model with Megatron-LM backend.

### Test Configuration

**Test Name:** "Running gsm8k e2e training tests on 8 L20 GPUs with Megatron (Deepseek)"

**Execution Steps:**
1. **Ray Cleanup:** `ray stop --force` - Ensures clean Ray cluster state
2. **Path Configuration:** Sets `PYTHONPATH` to include `/opt/nvidia/Megatron-LM`
3. **Test Execution:** Runs `tests/e2e/run_deepseek_megatron.sh`

### Integration Points

```mermaid
graph LR
    subgraph Script["run_deepseek_megatron.sh"]
        SHELL["Bash Script"]
    end
    
    subgraph MegatronIntegration["Megatron-LM Integration"]
        MEGATRON_PATH["/opt/nvidia/Megatron-LM"]
        TENSOR_PARALLEL["Tensor Parallelism"]
        PIPELINE_PARALLEL["Pipeline Parallelism"]
        DISTRIBUTED["Distributed Training"]
    end
    
    subgraph VERLFramework["VERL Framework"]
        TRAINER["PRMTrainer"]
        CONFIG["Training Configuration"]
        DATA["GSM8K Dataset"]
    end
    
    SHELL --> MEGATRON_PATH
    MEGATRON_PATH --> TENSOR_PARALLEL
    MEGATRON_PATH --> PIPELINE_PARALLEL
    MEGATRON_PATH --> DISTRIBUTED
    
    SHELL --> TRAINER
    TRAINER --> CONFIG
    TRAINER --> DATA
```

**Key Validation Points:**
- Deepseek model initialization with Megatron backend
- Distributed training across 8 L20 GPUs
- Tensor and pipeline parallelism configuration
- Integration with VERL's training loop
- GSM8K dataset processing and training

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:50-54]()

---

## Qwen Model Tests

The second test validates training the Qwen model with Megatron-LM backend.

### Test Configuration

**Test Name:** "Running gsm8k e2e training tests on 8 L20 GPUs with Megatron (Qwen)"

**Execution Steps:**
1. **Ray Cleanup:** `ray stop --force` - Ensures clean Ray cluster state between tests
2. **Path Configuration:** Sets `PYTHONPATH` to include `/opt/nvidia/Megatron-LM`
3. **Test Execution:** Runs `tests/e2e/run_qwen_megatron.sh`

### Model-Specific Testing

```mermaid
graph TD
    subgraph Models["Model Coverage"]
        DEEPSEEK["Deepseek Model<br/>run_deepseek_megatron.sh"]
        QWEN["Qwen Model<br/>run_qwen_megatron.sh"]
    end
    
    subgraph CommonInfra["Shared Infrastructure"]
        MEGATRON["Megatron-LM core_r0.11.0"]
        RAY_CLUSTER["Ray Cluster<br/>8 L20 GPUs"]
        GSM8K_DATA["GSM8K Dataset"]
    end
    
    subgraph Validation["Validation Criteria"]
        INIT["Model Initialization"]
        PARALLEL["Parallelism Strategy"]
        TRAINING["Training Convergence"]
        CHECKPOINT["Checkpoint Saving"]
    end
    
    DEEPSEEK --> MEGATRON
    QWEN --> MEGATRON
    MEGATRON --> RAY_CLUSTER
    RAY_CLUSTER --> GSM8K_DATA
    
    DEEPSEEK --> INIT
    QWEN --> INIT
    INIT --> PARALLEL
    PARALLEL --> TRAINING
    TRAINING --> CHECKPOINT
```

**Key Differences from Deepseek Test:**
- Uses Qwen-specific model architecture
- May have different tokenization requirements
- Validates Megatron compatibility across multiple model families
- Ensures VERL framework model-agnostic design

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:55-59]()

---

## Trigger Conditions

The workflow is triggered by specific file changes to ensure relevant testing without unnecessary runs.

### Trigger Configuration

```mermaid
graph TD
    subgraph Events["GitHub Events"]
        PUSH["Push Event"]
        PR["Pull Request Event"]
    end
    
    subgraph Branches["Target Branches"]
        MAIN["main"]
        V02X["v0.2.x"]
    end
    
    subgraph PathFilters["Path Filters"]
        PY["**/*.py<br/>All Python files"]
        WORKFLOW[".github/workflows/<br/>e2e_gsm8k_megatron.yml"]
        YAML["verl/trainer/config/*.yaml<br/>Only for PR"]
        SHELL["tests/e2e/*.sh<br/>Only for PR"]
    end
    
    PUSH --> MAIN
    PUSH --> V02X
    PR --> MAIN
    PR --> V02X
    
    PUSH --> PY
    PUSH --> WORKFLOW
    
    PR --> PY
    PR --> YAML
    PR --> WORKFLOW
    PR --> SHELL
```

### Push Event Triggers

**Branches:** `main`, `v0.2.x`

**Path Filters:**
- `**/*.py` - Any Python file changes
- `.github/workflows/e2e_gsm8k_megatron.yml` - Workflow file itself

### Pull Request Triggers

**Branches:** `main`, `v0.2.x`

**Path Filters:**
- `**/*.py` - Any Python file changes
- `verl/trainer/config/*.yaml` - Training configuration changes
- `.github/workflows/e2e_gsm8k_megatron.yml` - Workflow file itself
- `tests/e2e/*.sh` - E2E test script changes

### Permissions

The workflow operates with minimal permissions:
- **Contents:** `read` - Only read access to repository contents

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:4-27]()

---

## Test Matrix Summary

The Megatron E2E test suite provides comprehensive validation of large-scale training capabilities.

| Test Aspect | Configuration | Validation |
|-------------|---------------|------------|
| **Models** | Deepseek, Qwen | Multi-architecture support |
| **Backend** | Megatron-LM 0.11.0 | Large-scale training framework |
| **Hardware** | 8x L20 GPUs | Distributed training capability |
| **Dataset** | GSM8K | Mathematical reasoning |
| **Parallelism** | Tensor + Pipeline | Megatron-LM features |
| **Container** | Custom VERL+Megatron image | Complete environment |
| **Ray Version** | 2.10 | Distributed coordination |
| **PyTorch** | 2.4.0 with CUDA 12.4 | GPU acceleration |

### Related Test Workflows

- **Standard GSM8K Tests:** [4.2.1](#4.2.1) - 9 configurations without Megatron
- **SFT Tests:** [4.2.2](#4.2.2) - Supervised fine-tuning validation
- **Infrastructure:** [5.1](#5.1) - Hardware configuration details
- **Container Details:** [5.2](#5.2) - Docker environment specifications

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:1-59]()

---

