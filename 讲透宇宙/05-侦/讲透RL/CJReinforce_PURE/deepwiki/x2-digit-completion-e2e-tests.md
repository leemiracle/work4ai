<!-- source: DeepWiki mcp.deepwiki.com · repo CJReinforce/PURE · extra page Digit Completion E2E Tests · fetched 2026-12-07 -->

# Digit Completion E2E Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_digit_completion.yml](.github/workflows/e2e_digit_completion.yml)
- [.github/workflows/e2e_digit_completion_fire.yml](.github/workflows/e2e_digit_completion_fire.yml)

</details>



## Purpose and Scope

This document describes the end-to-end (E2E) testing workflows for digit completion training tasks. These tests validate the training pipeline using a simpler digit completion task, which serves as a faster validation mechanism for the training infrastructure before running more computationally intensive mathematical reasoning tasks.

Two workflows are provided:
- **Standard digit completion** (`e2e_digit_completion.yml`): Executes the standard training pipeline
- **Fire sampling variant** (`e2e_digit_completion_fire.yml`): Tests training with fire sampling enabled

For other E2E training tests, see [GSM8K E2E Tests](#4.2.1), [SFT & LoRA E2E Tests](#4.2.2), and [Megatron E2E Tests](#4.2.4). For overall testing architecture, see [Testing Strategy & Architecture](#4.1).

## Workflow Overview

Both digit completion workflows validate the VERL training infrastructure using a simplified digit completion task. The workflows execute on self-hosted hardware and run complete training cycles to ensure the system can successfully train models end-to-end.

```mermaid
graph TD
    Trigger["Workflow Trigger<br/>(Push/PR to main)"]
    
    Trigger --> Setup["Environment Setup<br/>l20-0 runner<br/>8x L20 GPUs"]
    
    Setup --> Container["Container Launch<br/>verlai/verl image<br/>--gpus all --shm-size=10g"]
    
    Container --> Checkout["Checkout Code<br/>actions/checkout@v4.2.2"]
    
    Checkout --> Install["Install Dependencies<br/>pip3 install hf_transfer<br/>pip3 install -e .[test]"]
    
    Install --> RayStop["Ray Cleanup<br/>ray stop --force"]
    
    RayStop --> Execute["Execute Training Script"]
    
    Execute --> Standard["Standard Variant<br/>run_ray_trainer.sh"]
    Execute --> Fire["Fire Sampling Variant<br/>run_ray_trainer_fire_sampling.sh"]
    
    Standard --> Validate["Training Validation<br/>Complete training cycle"]
    Fire --> Validate
    
    Validate --> Success["Test Success"]
```

**Sources:** [.github/workflows/e2e_digit_completion.yml:1-50](), [.github/workflows/e2e_digit_completion_fire.yml:1-47]()

## Workflow Configuration

### Standard Digit Completion Workflow

The standard workflow is defined in `e2e_digit_completion.yml` and executes the base digit completion training.

| Configuration | Value |
|--------------|-------|
| Workflow Name | `e2e_digit_completion` |
| Job Name | `e2e_digit_completion` |
| Runner | `[self-hosted, l20-0]` |
| Container Image | `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3` |
| GPU Access | `--gpus all` |
| Shared Memory | `10g` |
| Training Script | `tests/e2e/run_ray_trainer.sh` |

**Sources:** [.github/workflows/e2e_digit_completion.yml:1-50]()

### Fire Sampling Variant Workflow

The fire sampling variant is defined in `e2e_digit_completion_fire.yml` and tests training with fire sampling enabled.

| Configuration | Value |
|--------------|-------|
| Workflow Name | `e2e_digit_completion_fire` |
| Job Name | `e2e_digit_completion` |
| Runner | `[self-hosted, l20-0]` |
| Container Image | `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3` |
| GPU Access | `--gpus all` |
| Shared Memory | `10g` |
| Training Script | `tests/e2e/run_ray_trainer_fire_sampling.sh` |

**Sources:** [.github/workflows/e2e_digit_completion_fire.yml:1-47]()

## Environment Setup

Both workflows configure identical execution environments with proxy support and optimized file transfers.

### Environment Variables

```mermaid
graph LR
    subgraph "Environment Variables"
        HTTP["HTTP_PROXY<br/>secrets.PROXY_HTTP"]
        HTTPS["HTTPS_PROXY<br/>secrets.PROXY_HTTPS"]
        NO_PROXY["NO_PROXY<br/>localhost,127.0.0.1"]
        HF["HF_HUB_ENABLE_HF_TRANSFER<br/>1"]
    end
    
    HTTP --> Proxy["Network Proxy<br/>Configuration"]
    HTTPS --> Proxy
    NO_PROXY --> Proxy
    HF --> Transfer["Optimized HF<br/>Model Transfer"]
```

**Environment Variable Descriptions:**

| Variable | Value | Purpose |
|----------|-------|---------|
| `HTTP_PROXY` | `secrets.PROXY_HTTP` | HTTP proxy for external connections |
| `HTTPS_PROXY` | `secrets.PROXY_HTTPS` | HTTPS proxy for external connections |
| `NO_PROXY` | `localhost,127.0.0.1` | Bypass proxy for local connections |
| `HF_HUB_ENABLE_HF_TRANSFER` | `1` | Enable fast Hugging Face model transfers |

**Sources:** [.github/workflows/e2e_digit_completion.yml:30-34](), [.github/workflows/e2e_digit_completion_fire.yml:26-31]()

### Container Configuration

The workflows execute in a pre-configured Docker container with comprehensive ML dependencies:

```mermaid
graph TB
    Container["verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3"]
    
    Container --> PyTorch["PyTorch 2.4.0<br/>CUDA 12.4"]
    Container --> vLLM["vLLM 0.6.3<br/>Fast Inference"]
    Container --> Ray["Ray 2.10<br/>Distributed Computing"]
    Container --> TE["Transformer Engine 1.7<br/>Optimization"]
    
    Container --> Options["Container Options"]
    Options --> GPU["--gpus all<br/>Full GPU Access"]
    Options --> SHM["--shm-size=10g<br/>Shared Memory"]
```

**Sources:** [.github/workflows/e2e_digit_completion.yml:36-37](), [.github/workflows/e2e_digit_completion_fire.yml:33-34]()

## Installation Steps

Both workflows follow an identical installation sequence to prepare the test environment:

```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant Container as Docker Container
    participant Pip as pip3
    participant Ray as Ray Cluster
    
    GH->>Container: actions/checkout@v4.2.2
    Note over Container: Fetch depth: 0
    
    Container->>Pip: pip3 install hf_transfer
    Note over Pip: Install optimized HF transfers
    
    Container->>Pip: pip3 install -e .[test]
    Note over Pip: Install repository in editable mode<br/>with test dependencies
    
    Container->>Ray: ray stop --force
    Note over Ray: Clean up any existing Ray processes
    
    Container->>GH: Ready for test execution
```

| Step | Command | Purpose |
|------|---------|---------|
| 1. Checkout | `actions/checkout@v4.2.2` | Clone repository with full history (`fetch-depth: 0`) |
| 2. HF Transfer | `pip3 install hf_transfer` | Install optimized Hugging Face transfer library |
| 3. Install Repo | `pip3 install -e .[test]` | Install VERL in editable mode with test dependencies |
| 4. Ray Cleanup | `ray stop --force` | Force stop any existing Ray processes |

**Sources:** [.github/workflows/e2e_digit_completion.yml:39-49](), [.github/workflows/e2e_digit_completion_fire.yml:36-46]()

## Test Script Execution

The workflows diverge in their test script execution, testing different training configurations:

### Standard Training Script

The standard workflow executes `tests/e2e/run_ray_trainer.sh`, which runs the base digit completion training:

```bash
bash tests/e2e/run_ray_trainer.sh
```

**Sources:** [.github/workflows/e2e_digit_completion.yml:46-49]()

### Fire Sampling Training Script

The fire sampling variant executes `tests/e2e/run_ray_trainer_fire_sampling.sh`, which enables fire sampling during training:

```bash
bash tests/e2e/run_ray_trainer_fire_sampling.sh
```

**Sources:** [.github/workflows/e2e_digit_completion_fire.yml:43-46]()

### Script Comparison

```mermaid
graph TB
    subgraph "Standard Workflow"
        Standard["e2e_digit_completion"]
        StandardScript["run_ray_trainer.sh"]
        StandardConfig["Base Training Configuration"]
    end
    
    subgraph "Fire Sampling Workflow"
        Fire["e2e_digit_completion_fire"]
        FireScript["run_ray_trainer_fire_sampling.sh"]
        FireConfig["Fire Sampling Enabled"]
    end
    
    Standard --> StandardScript
    StandardScript --> StandardConfig
    
    Fire --> FireScript
    FireScript --> FireConfig
    
    StandardConfig --> Train["Ray Trainer Execution<br/>8x L20 GPUs"]
    FireConfig --> Train
```

**Sources:** [.github/workflows/e2e_digit_completion.yml:46-49](), [.github/workflows/e2e_digit_completion_fire.yml:43-46]()

## Trigger Conditions

The workflows have different trigger configurations for push and pull request events:

### Standard Workflow Triggers

The standard workflow monitors both `main` and `v0.2.x` branches:

```mermaid
graph TD
    Push["Push Event"]
    PR["Pull Request Event"]
    
    Push --> MainBranch["main branch"]
    Push --> V02Branch["v0.2.x branch"]
    
    PR --> MainBranchPR["main branch"]
    PR --> V02BranchPR["v0.2.x branch"]
    
    MainBranch --> PathFilter
    V02Branch --> PathFilter
    MainBranchPR --> PathFilter
    V02BranchPR --> PathFilter
    
    PathFilter["Path Filters"]
    PathFilter --> PyFiles["**/*.py"]
    PathFilter --> WorkflowFile[".github/workflows/e2e_digit_completion.yml"]
    PathFilter --> ConfigFiles["verl/trainer/config/*.yaml<br/>(PR only)"]
    PathFilter --> TestScripts["tests/e2e/*.sh<br/>(PR only)"]
```

**Monitored Paths (Push):**
- `**/*.py` - All Python files
- `.github/workflows/e2e_digit_completion.yml` - Workflow file itself

**Additional Monitored Paths (Pull Request):**
- `verl/trainer/config/*.yaml` - Training configuration files
- `tests/e2e/*.sh` - E2E test scripts

**Sources:** [.github/workflows/e2e_digit_completion.yml:3-21]()

### Fire Sampling Workflow Triggers

The fire sampling workflow only monitors the `main` branch:

```mermaid
graph TD
    Push["Push Event"]
    PR["Pull Request Event"]
    
    Push --> MainBranch["main branch only"]
    PR --> MainBranchPR["main branch only"]
    
    MainBranch --> PathFilter
    MainBranchPR --> PathFilter
    
    PathFilter["Path Filters"]
    PathFilter --> PyFiles["**/*.py"]
    PathFilter --> WorkflowFile[".github/workflows/e2e_digit_completion_fire.yml"]
    PathFilter --> TestScripts["tests/e2e/*.sh<br/>(PR only)"]
```

**Monitored Paths (Push):**
- `**/*.py` - All Python files
- `.github/workflows/e2e_digit_completion_fire.yml` - Workflow file itself

**Additional Monitored Paths (Pull Request):**
- `tests/e2e/*.sh` - E2E test scripts

**Sources:** [.github/workflows/e2e_digit_completion_fire.yml:3-18]()

### Trigger Comparison Table

| Aspect | Standard Workflow | Fire Sampling Workflow |
|--------|------------------|------------------------|
| Push Branches | `main`, `v0.2.x` | `main` only |
| PR Branches | `main`, `v0.2.x` | `main` only |
| Python Files | ✓ Monitored | ✓ Monitored |
| Workflow File | ✓ Monitored | ✓ Monitored |
| Config YAML (PR) | ✓ Monitored | ✗ Not monitored |
| Test Scripts (PR) | ✓ Monitored | ✓ Monitored |

**Sources:** [.github/workflows/e2e_digit_completion.yml:3-21](), [.github/workflows/e2e_digit_completion_fire.yml:3-18]()

## Security Configuration

Both workflows implement minimal permission models following security best practices:

```yaml
permissions: 
  contents: read
```

The workflows only request `read` access to repository contents, preventing unauthorized modifications during test execution.

**Sources:** [.github/workflows/e2e_digit_completion.yml:23-25](), [.github/workflows/e2e_digit_completion_fire.yml:20-22]()

## Hardware Requirements

Both workflows execute on the `l20-0` self-hosted runner with the following specifications:

| Resource | Specification |
|----------|--------------|
| Runner Label | `self-hosted, l20-0` |
| GPU Count | 8 |
| GPU Type | L20 |
| Shared Memory | 10GB |
| GPU Access Mode | All GPUs available |

The 8 L20 GPUs provide sufficient compute resources for distributed training validation in the digit completion task, which serves as a lighter-weight alternative to GSM8K testing.

**Sources:** [.github/workflows/e2e_digit_completion.yml:29](), [.github/workflows/e2e_digit_completion_fire.yml:26]()

---

