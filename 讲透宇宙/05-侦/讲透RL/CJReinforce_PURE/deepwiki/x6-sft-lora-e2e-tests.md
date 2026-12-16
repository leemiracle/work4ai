<!-- source: DeepWiki mcp.deepwiki.com · repo CJReinforce/PURE · extra page SFT & LoRA E2E Tests · fetched 2026-12-07 -->

# SFT & LoRA E2E Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_lora.yml](.github/workflows/e2e_lora.yml)
- [.github/workflows/e2e_sft.yml](.github/workflows/e2e_sft.yml)

</details>



## Purpose and Scope

This document covers the end-to-end (E2E) testing workflows for Supervised Fine-Tuning (SFT) and LoRA (Low-Rank Adaptation) training pipelines. These tests validate complete training workflows from dataset preparation through model checkpointing on production-grade hardware.

The SFT E2E tests (`e2e_sft.yml`) validate standard supervised fine-tuning with various optimization strategies including sequence parallelism and Liger kernel integration. The LoRA E2E tests (`e2e_lora.yml`) validate parameter-efficient fine-tuning using PEFT (Parameter-Efficient Fine-Tuning) techniques.

For comprehensive GSM8K-specific testing with multiple RL configurations, see [GSM8K E2E Tests](#4.2.1). For Megatron-LM large-scale training tests, see [Megatron E2E Tests](#4.2.4).

**Sources:** [.github/workflows/e2e_sft.yml:1-66](), [.github/workflows/e2e_lora.yml:1-53]()

## Workflow Architecture

Both workflows follow a similar structure but execute different training strategies. The following diagram shows how these workflows fit into the testing hierarchy:

```mermaid
graph TB
    subgraph "GitHub Actions Triggers"
        Push["Push Events<br/>(main, v0.2.x branches)"]
        PR["Pull Request Events<br/>(main, v0.2.x branches)"]
    end
    
    subgraph "Workflow Files"
        SFT_WF["e2e_sft.yml<br/>Supervised Fine-Tuning"]
        LORA_WF["e2e_lora.yml<br/>LoRA/PEFT Training"]
    end
    
    subgraph "Runner Infrastructure"
        L20_1["self-hosted runner: l20-1<br/>8x L20 GPUs"]
        Container["verlai/verl container<br/>PyTorch 2.4.0, CUDA 12.4<br/>vLLM 0.6.3, Ray 2.10"]
    end
    
    subgraph "Test Execution"
        DataPrep["Dataset Preparation<br/>examples/data_preprocess/gsm8k.py"]
        SFT_Tests["SFT Test Scripts<br/>tests/sft/run_sft*.sh"]
        LORA_Tests["LoRA Test Scripts<br/>tests/sft/run_sft_qwen05_peft.sh"]
    end
    
    Push --> SFT_WF
    Push --> LORA_WF
    PR --> SFT_WF
    PR --> LORA_WF
    
    SFT_WF --> L20_1
    LORA_WF --> L20_1
    
    L20_1 --> Container
    
    Container --> DataPrep
    DataPrep --> SFT_Tests
    DataPrep --> LORA_Tests
    
    SFT_Tests --> CKPT["Checkpoints<br/>$HOME/ckpts/"]
    LORA_Tests --> CKPT
```

**Sources:** [.github/workflows/e2e_sft.yml:3-28](), [.github/workflows/e2e_lora.yml:3-28]()

## SFT E2E Workflow (`e2e_sft.yml`)

The SFT E2E workflow validates supervised fine-tuning with multiple optimization strategies. It runs four distinct test configurations to ensure robustness across different training settings.

### Trigger Configuration

The workflow triggers on Python file changes and workflow file modifications:

| Trigger Type | Branches | Paths |
|-------------|----------|-------|
| Push | `main`, `v0.2.x` | `**/*.py`, `.github/workflows/e2e_sft.yml` |
| Pull Request | `main`, `v0.2.x` | `**/*.py`, `.github/workflows/e2e_sft.yml`, `tests/e2e/*.sh` |

**Sources:** [.github/workflows/e2e_sft.yml:3-20]()

### Container Environment

The workflow executes in a containerized environment with the following specifications:

```mermaid
graph LR
    subgraph "Container Configuration"
        Image["verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3"]
        Options["--gpus all<br/>--shm-size=10g"]
    end
    
    subgraph "Environment Variables"
        Proxy["HTTP_PROXY, HTTPS_PROXY<br/>(corporate proxy)"]
        NoProxy["NO_PROXY<br/>localhost,127.0.0.1"]
        HFTransfer["HF_HUB_ENABLE_HF_TRANSFER=1<br/>(optimized downloads)"]
    end
    
    subgraph "Installation Steps"
        HFLib["pip3 install hf_transfer"]
        Repo["pip3 install -e .[test,gpu]"]
    end
    
    Image --> Options
    Proxy --> Image
    NoProxy --> Image
    HFTransfer --> Image
    
    Image --> HFLib
    HFLib --> Repo
```

**Sources:** [.github/workflows/e2e_sft.yml:29-44]()

### Test Execution Sequence

The SFT workflow executes four test stages sequentially:

```mermaid
graph TD
    Start["Checkout Repository<br/>actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683"]
    
    Install["Install Dependencies<br/>hf_transfer + repository [test,gpu]"]
    
    DataPrep["Prepare GSM8K Dataset<br/>ray stop --force<br/>python3 examples/data_preprocess/gsm8k.py"]
    
    Test1["Test 1: SFT with rmpad<br/>ray stop --force<br/>bash tests/sft/run_sft.sh"]
    
    Test2["Test 2: Sequence Parallelism<br/>ray stop --force<br/>bash examples/sft/gsm8k/run_qwen_05_sp2.sh 8 $HOME/ckpts/"]
    
    Test3["Test 3: Loss Matching SP vs Default<br/>ray stop --force<br/>bash tests/sft/run_sft_sp_loss_match.sh"]
    
    Test4["Test 4: SP + Liger Kernel<br/>ray stop --force<br/>bash tests/sft/run_sft_qwen05_sp2_liger.sh 8 $HOME/ckpts/<br/>rm -rf $HOME/ckpts/"]
    
    Start --> Install
    Install --> DataPrep
    DataPrep --> Test1
    Test1 --> Test2
    Test2 --> Test3
    Test3 --> Test4
```

**Sources:** [.github/workflows/e2e_sft.yml:38-66]()

### Test Configuration Details

Each test stage validates specific training configurations:

| Test Stage | Script | Configuration | Purpose |
|-----------|--------|---------------|---------|
| Test 1 | `tests/sft/run_sft.sh` | Standard SFT with rmpad | Validate basic SFT training with padding optimization |
| Test 2 | `examples/sft/gsm8k/run_qwen_05_sp2.sh` | Sequence parallelism (sp=2) | Validate distributed training with sequence parallelism |
| Test 3 | `tests/sft/run_sft_sp_loss_match.sh` | Loss matching verification | Ensure sequence parallel implementation matches default loss values |
| Test 4 | `tests/sft/run_sft_qwen05_sp2_liger.sh` | SP + Liger kernel | Validate GPU-optimized training with sequence parallelism |

**Sources:** [.github/workflows/e2e_sft.yml:49-66]()

### Ray Cluster Management

Each test stage explicitly stops Ray before execution to ensure clean state:

```mermaid
graph LR
    PreTest["Before Each Test"]
    RayStop["ray stop --force"]
    TestExec["Execute Test Script"]
    
    PreTest --> RayStop
    RayStop --> TestExec
```

This pattern prevents resource conflicts and ensures each test runs in an isolated Ray cluster environment.

**Sources:** [.github/workflows/e2e_sft.yml:47-64]()

## LoRA E2E Workflow (`e2e_lora.yml`)

The LoRA E2E workflow validates parameter-efficient fine-tuning using PEFT techniques. It focuses on a single comprehensive test that validates LoRA training with the Qwen-0.5B model.

### Trigger Configuration

The LoRA workflow uses identical trigger patterns to SFT:

| Trigger Type | Branches | Paths |
|-------------|----------|-------|
| Push | `main`, `v0.2.x` | `**/*.py`, `.github/workflows/e2e_lora.yml` |
| Pull Request | `main`, `v0.2.x` | `**/*.py`, `.github/workflows/e2e_lora.yml`, `tests/e2e/*.sh` |

**Sources:** [.github/workflows/e2e_lora.yml:3-20]()

### Dependency Installation

The LoRA workflow requires additional PEFT library installation:

```mermaid
graph LR
    Base["Base Installation"]
    HF["pip3 install hf_transfer"]
    PEFT["pip3 install peft"]
    Repo["pip3 install -e .[test]"]
    
    Base --> HF
    Base --> PEFT
    HF --> Repo
    PEFT --> Repo
```

Note that the LoRA workflow installs `.[test]` without the `[gpu]` extra, but includes the `peft` package for parameter-efficient fine-tuning support.

**Sources:** [.github/workflows/e2e_lora.yml:41-44]()

### Test Execution

The LoRA workflow executes a single comprehensive test:

```mermaid
graph TD
    Start["Checkout Repository<br/>actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683"]
    
    Install["Install Dependencies<br/>hf_transfer, peft + repository [test]"]
    
    DataPrep["Prepare GSM8K Dataset<br/>ray stop --force<br/>python3 examples/data_preprocess/gsm8k.py"]
    
    LoRATest["LoRA Training Test<br/>ray stop --force<br/>bash tests/sft/run_sft_qwen05_peft.sh 8 $HOME/ckpts/<br/>rm -rf $HOME/ckpts/*"]
    
    Start --> Install
    Install --> DataPrep
    DataPrep --> LoRATest
```

**Sources:** [.github/workflows/e2e_lora.yml:38-53]()

### LoRA Test Script

The test executes `tests/sft/run_sft_qwen05_peft.sh` with the following parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| GPU Count | `8` | Number of L20 GPUs to use |
| Checkpoint Directory | `$HOME/ckpts/` | Output directory for model checkpoints |

After successful execution, the workflow cleans up checkpoints using `rm -rf $HOME/ckpts/*`.

**Sources:** [.github/workflows/e2e_lora.yml:49-53]()

## Common Infrastructure

Both workflows share common infrastructure components:

### Hardware Configuration

```mermaid
graph TB
    subgraph "Self-Hosted Runner"
        Runner["l20-1"]
        GPUs["8x NVIDIA L20 GPUs"]
    end
    
    subgraph "Container Resources"
        GPUAccess["--gpus all<br/>(full GPU access)"]
        SharedMem["--shm-size=10g<br/>(10GB shared memory)"]
    end
    
    Runner --> GPUs
    GPUs --> GPUAccess
    GPUs --> SharedMem
```

Both workflows run on the `l20-1` self-hosted runner with 8 L20 GPUs and 10GB shared memory allocation for efficient inter-process communication.

**Sources:** [.github/workflows/e2e_sft.yml:28-36](), [.github/workflows/e2e_lora.yml:28-36]()

### Network Configuration

Both workflows configure proxy settings for corporate network environments:

| Environment Variable | Purpose |
|---------------------|---------|
| `HTTP_PROXY` | Corporate HTTP proxy (from secrets) |
| `HTTPS_PROXY` | Corporate HTTPS proxy (from secrets) |
| `NO_PROXY` | Bypass proxy for localhost and 127.0.0.1 |
| `HF_HUB_ENABLE_HF_TRANSFER` | Enable optimized Hugging Face Hub downloads |

**Sources:** [.github/workflows/e2e_sft.yml:29-33](), [.github/workflows/e2e_lora.yml:29-33]()

### Dataset Preparation

Both workflows use identical dataset preparation steps:

```bash
ray stop --force
python3 examples/data_preprocess/gsm8k.py
```

This ensures Ray clusters are clean before data preprocessing and prepares the GSM8K dataset for training.

**Sources:** [.github/workflows/e2e_sft.yml:45-48](), [.github/workflows/e2e_lora.yml:45-48]()

## Comparison: SFT vs LoRA Workflows

The following table highlights the key differences between the two workflows:

| Aspect | SFT Workflow | LoRA Workflow |
|--------|-------------|---------------|
| **Workflow File** | `.github/workflows/e2e_sft.yml` | `.github/workflows/e2e_lora.yml` |
| **Job Name** | `e2e_sft` | `e2e_lora` |
| **Test Count** | 4 tests | 1 test |
| **Dependencies** | `hf_transfer`, `.[test,gpu]` | `hf_transfer`, `peft`, `.[test]` |
| **Test Scripts** | `run_sft.sh`, `run_qwen_05_sp2.sh`, `run_sft_sp_loss_match.sh`, `run_sft_qwen05_sp2_liger.sh` | `run_sft_qwen05_peft.sh` |
| **Configurations Tested** | Standard, Sequence Parallel, Loss Matching, SP+Liger | LoRA/PEFT only |
| **GPU Extras** | `[gpu]` extras installed | No `[gpu]` extras |
| **PEFT Library** | Not required | Required (`pip3 install peft`) |
| **Checkpoint Cleanup** | Only in final test | After test execution |

**Sources:** [.github/workflows/e2e_sft.yml:1-66](), [.github/workflows/e2e_lora.yml:1-53]()

## Test Script Organization

Both workflows rely on shell scripts in the `tests/sft/` directory:

```mermaid
graph TB
    subgraph "Test Script Directory Structure"
        TestDir["tests/sft/"]
        
        SFT1["run_sft.sh<br/>(Standard SFT with rmpad)"]
        SFT2["run_sft_sp_loss_match.sh<br/>(Loss matching validation)"]
        SFT3["run_sft_qwen05_sp2_liger.sh<br/>(SP + Liger kernel)"]
        LoRA1["run_sft_qwen05_peft.sh<br/>(LoRA/PEFT training)"]
    end
    
    subgraph "Example Scripts"
        ExampleDir["examples/sft/gsm8k/"]
        Example1["run_qwen_05_sp2.sh<br/>(Sequence parallelism)"]
    end
    
    TestDir --> SFT1
    TestDir --> SFT2
    TestDir --> SFT3
    TestDir --> LoRA1
    
    ExampleDir --> Example1
```

The test scripts are organized by functionality, with standard SFT tests in `tests/sft/` and reference implementations in `examples/sft/gsm8k/`.

**Sources:** [.github/workflows/e2e_sft.yml:52-64](), [.github/workflows/e2e_lora.yml:52]()

## Permissions and Security

Both workflows declare read-only content permissions:

```yaml
permissions: 
  contents: read
```

This follows the principle of least privilege, ensuring the workflows cannot modify repository contents during test execution.

**Sources:** [.github/workflows/e2e_sft.yml:22-24](), [.github/workflows/e2e_lora.yml:22-24]()

## Checkpoint Management

The workflows handle checkpoints differently:

### SFT Workflow Checkpoint Strategy

```mermaid
graph LR
    Test1["Test 1: run_sft.sh<br/>(no cleanup)"]
    Test2["Test 2: run_qwen_05_sp2.sh<br/>outputs to $HOME/ckpts/"]
    Test3["Test 3: run_sft_sp_loss_match.sh<br/>(no cleanup)"]
    Test4["Test 4: run_sft_qwen05_sp2_liger.sh<br/>outputs to $HOME/ckpts/<br/>rm -rf $HOME/ckpts/"]
    
    Test1 --> Test2
    Test2 --> Test3
    Test3 --> Test4
```

Only the final test (Test 4) performs checkpoint cleanup using `rm -rf $HOME/ckpts/`.

**Sources:** [.github/workflows/e2e_sft.yml:49-66]()

### LoRA Workflow Checkpoint Strategy

```mermaid
graph LR
    LoRATest["LoRA Test: run_sft_qwen05_peft.sh<br/>outputs to $HOME/ckpts/<br/>rm -rf $HOME/ckpts/*"]
```

The LoRA workflow cleans up checkpoints immediately after the single test execution.

**Sources:** [.github/workflows/e2e_lora.yml:49-53]()

## Integration with CI/CD Pipeline

These E2E workflows integrate into the broader testing hierarchy:

```mermaid
graph TB
    subgraph "Pre-Commit Checks"
        Format["Code Formatting"]
        Sanity["Sanity Tests"]
    end
    
    subgraph "Unit Tests"
        Dataset["Dataset Tests"]
        Ray["Ray Tests"]
        Model["Model Tests"]
    end
    
    subgraph "E2E Training Tests"
        SFT["e2e_sft.yml<br/>(4 configurations)"]
        LoRA["e2e_lora.yml<br/>(1 configuration)"]
        GSM8K["e2e_gsm8k.yml<br/>(9 configurations)"]
    end
    
    Format --> Sanity
    Sanity --> Dataset
    Dataset --> Ray
    Ray --> Model
    Model --> SFT
    Model --> LoRA
    Model --> GSM8K
```

The SFT and LoRA E2E tests execute after successful completion of pre-commit checks and unit tests, providing comprehensive validation before code merges to main branches.

**Sources:** [.github/workflows/e2e_sft.yml:3-20](), [.github/workflows/e2e_lora.yml:3-20]()

---

