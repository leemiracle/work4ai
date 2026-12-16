<!-- source: DeepWiki mcp.deepwiki.com · repo CJReinforce/PURE · page 4 CI/CD & Testing Infrastructure · fetched 2026-12-07 -->

# CI/CD & Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dataset.yml](.github/workflows/dataset.yml)
- [.github/workflows/e2e_gsm8k.yml](.github/workflows/e2e_gsm8k.yml)
- [.github/workflows/sanity.yml](.github/workflows/sanity.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)

</details>



## Purpose and Scope

This document describes the comprehensive CI/CD and testing infrastructure that validates the PURE repository. The system implements a progressive testing strategy through 15 GitHub Actions workflows, ranging from pre-commit formatting checks to full end-to-end training validation on GPU hardware. This page provides an overview of the testing architecture and workflow orchestration.

For detailed documentation of specific test categories, see:
- End-to-end training tests: [#4.2](#4.2)
- Component and unit tests: [#4.3](#4.3)
- Quality assurance and security: [#4.4](#4.4)

For infrastructure details including hardware and container environments, see [Infrastructure & Environment](#5).

---

## Testing Strategy Overview

The CI/CD infrastructure implements a hierarchical testing strategy with increasing scope and computational requirements:

```mermaid
graph TB
    subgraph "Stage 1: Pre-Commit Validation"
        A["yapf_format.yml<br/>Code formatting"]
        B["sanity.yml<br/>Sanity & utility tests"]
        C["secrets_scan.yml<br/>Secret detection"]
    end
    
    subgraph "Stage 2: Component Tests"
        D["dataset.yml<br/>Dataset preparation<br/>Ray distributed tests"]
        E["model.yml<br/>Model compatibility<br/>flash_attn versions"]
        F["vllm.yml<br/>vLLM inference tests"]
        G["sandbox.yml<br/>Experimental features"]
    end
    
    subgraph "Stage 3: E2E Training Validation"
        H["e2e_gsm8k.yml<br/>9 configuration tests<br/>8x L20 GPUs"]
        I["e2e_sft.yml<br/>SFT workflows<br/>8x L20 GPUs"]
        J["e2e_lora.yml<br/>LoRA/PEFT training"]
        K["e2e_digit_completion.yml<br/>Digit completion tasks"]
        L["e2e_gsm8k_megatron.yml<br/>Megatron-LM integration"]
    end
    
    subgraph "Stage 4: Security Monitoring"
        M["scorecard.yml<br/>OpenSSF supply chain<br/>Weekly + push triggers"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    G --> I
    G --> J
    G --> K
    G --> L
    
    M -.monitors.-> A
```

**Sources:** [.github/workflows/dataset.yml](), [.github/workflows/e2e_gsm8k.yml](), [.github/workflows/sanity.yml](), [.github/workflows/scorecard.yml]()

---

## Workflow Execution Model

All workflows follow a consistent execution model with trigger patterns, permission declarations, and job definitions:

| **Workflow Aspect** | **Configuration Pattern** | **Purpose** |
|---------------------|---------------------------|-------------|
| **Triggers** | `push` + `pull_request` on `main` and `v0.2.x` branches | Validate changes before and after merge |
| **Path Filters** | `**/*.py`, specific workflow files, config files | Avoid unnecessary runs |
| **Permissions** | `contents: read` (default), extended for security workflows | Principle of least privilege |
| **Runner Selection** | `ubuntu-latest`, `[self-hosted, gpu]`, `[self-hosted, l20-1]` | Match compute requirements to test scope |
| **Container Usage** | `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3` | Consistent ML stack for GPU tests |

**Sources:** [.github/workflows/dataset.yml:3-19](), [.github/workflows/e2e_gsm8k.yml:3-37](), [.github/workflows/sanity.yml:3-24]()

---

## Workflow Architecture

### Pre-Commit and Sanity Checks

The `sanity.yml` workflow provides the first line of defense:

```mermaid
graph LR
    A["sanity.yml"] --> B["Install repository<br/>pip install -e .[test]"]
    B --> C["pytest tests/sanity<br/>Sanity tests"]
    B --> D["pytest tests/utility<br/>Utility tests"]
    B --> E["check_license.py<br/>License validation"]
    B --> F["requirements.py<br/>Dependency checks"]
    
    C --> G["✓ Sanity passed"]
    D --> G
    E --> G
    F --> G
```

**Key components:**
- Runs on `ubuntu-latest` with Python 3.10 matrix
- Validates repository structure and license headers via [tests/sanity/check_license.py]()
- Checks dependency consistency via [tests/distro/requirements.py]()
- Executes quickly (~2-3 minutes) to provide fast feedback

**Sources:** [.github/workflows/sanity.yml:25-53]()

---

### Dataset and Ray Testing

The `dataset.yml` workflow validates data preparation and distributed computing:

```mermaid
graph TB
    A["dataset.yml"] --> B["Checkout & Install<br/>pip install -e .[test]"]
    B --> C["Clone verl-data<br/>~/verl-data repository"]
    C --> D["pytest tests/verl<br/>Dataset tests"]
    D --> E["pytest tests/ray/test_rvdz.py<br/>Ray + cupy validation"]
    
    E --> F["✓ Dataset tests passed<br/>Ray distributed tests passed"]
```

**Key components:**
- Runs on `[self-hosted, gpu]` runners with GPU access
- Clones external dataset repository: `eric-haibin-lin/verl-data` to `~/verl-data`
- Validates dataset preprocessing in [tests/verl]()
- Tests Ray distributed computing with cupy integration via [tests/ray/test_rvdz.py]()

**Sources:** [.github/workflows/dataset.yml:25-43]()

---

### GSM8K End-to-End Test Suite

The `e2e_gsm8k.yml` workflow is the most comprehensive test, validating 9 different training configurations:

```mermaid
graph TB
    subgraph "Setup Phase"
        A["e2e_gsm8k.yml<br/>Trigger on main/v0.2.x"]
        B["Runner: [self-hosted, l20-1]<br/>8x L20 GPUs"]
        C["Container: verlai/verl<br/>PyTorch 2.4.0, CUDA 12.4"]
        D["Install & Prepare<br/>python3 examples/data_preprocess/gsm8k.py"]
    end
    
    subgraph "Function-Based RM Tests"
        E["run_qwen_gsm8k_function_rm.sh<br/>PPO + rmpad + save ckpt"]
        F["run_qwen_gsm8k_function_rm_no_rmpad.sh<br/>PPO without rmpad + load ckpt"]
        G["run_qwen_gsm8k_function_rm_grpo.sh<br/>GRPO + rmpad"]
        H["run_qwen_gsm8k_function_rm_remax.sh<br/>ReMax + rmpad"]
    end
    
    subgraph "Model-Based RM Tests"
        I["run_qwen_gsm8k_model_rm.sh<br/>Model RM + rmpad"]
        J["run_qwen_gsm8k_model_rm_no_rmpad.sh<br/>Model RM without rmpad"]
        K["run_qwen_gsm8k_model_rm_ulysses.sh<br/>Model RM + Ulysses sp=2"]
        L["run_qwen_gsm8k_model_rm_seq_balance.sh<br/>Model RM + dynamic batch size"]
        M["run_qwen_gsm8k_model_rm_liger_kernel.sh<br/>Model RM + Liger Kernel"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
```

**Configuration matrix tested:**

| **Test** | **RM Type** | **RL Algorithm** | **rmpad** | **Special Feature** |
|----------|-------------|------------------|-----------|---------------------|
| 1 | Function-based | PPO | ✓ | Checkpoint save |
| 2 | Function-based | PPO | ✗ | Checkpoint load |
| 3 | Function-based | GRPO | ✓ | - |
| 4 | Function-based | ReMax | ✓ | - |
| 5 | Model-based | PPO | ✓ | - |
| 6 | Model-based | PPO | ✗ | - |
| 7 | Model-based | PPO | ✓ | Ulysses sp=2 |
| 8 | Model-based | PPO | ✓ | Dynamic batch size |
| 9 | Model-based | PPO | ✓ | Liger Kernel |

**Key features:**
- Each test runs with `ray stop --force` to ensure clean Ray state
- Tests execute sequentially to validate interdependencies (e.g., checkpoint save/load)
- Checkpoint cleanup via `rm -rf ~/ckpt/*` after validation
- Environment variables enable HF transfer: `HF_HUB_ENABLE_HF_TRANSFER=1`
- Corporate proxy support via `HTTP_PROXY` and `HTTPS_PROXY` secrets

**Sources:** [.github/workflows/e2e_gsm8k.yml:28-87]()

---

## Test Execution Flow

### Typical E2E Test Steps

All E2E workflows follow a similar execution pattern:

```mermaid
graph LR
    A["Checkout<br/>actions/checkout@v4.2.2"] --> B["Container Setup<br/>verlai/verl image<br/>--gpus all --shm-size=10g"]
    B --> C["Install Dependencies<br/>pip3 install -e .[test,gpu]<br/>pip3 install hf_transfer"]
    C --> D["Data Preparation<br/>python3 examples/data_preprocess/*.py"]
    D --> E["Ray Cleanup<br/>ray stop --force"]
    E --> F["Execute Training<br/>bash tests/e2e/*.sh"]
    F --> G["Checkpoint Management<br/>rm -rf ~/ckpt/*"]
    G --> H["Repeat for Next Config"]
```

**Container options:**
- `--gpus all`: Full GPU access for training
- `--shm-size=10g`: Shared memory for multi-process training (10GB allocation)

**Sources:** [.github/workflows/e2e_gsm8k.yml:35-58]()

---

## Security and Supply Chain Monitoring

The `scorecard.yml` workflow provides continuous security monitoring:

```mermaid
graph TB
    A["scorecard.yml<br/>OpenSSF Scorecard Action"] --> B["Trigger Conditions"]
    
    B --> C["Weekly Schedule<br/>cron: '27 7 * * 1'"]
    B --> D["Push to main"]
    B --> E["Branch Protection Rule Changes"]
    
    C --> F["Run Analysis<br/>ossf/scorecard-action@v2.3.1"]
    D --> F
    E --> F
    
    F --> G["Generate SARIF<br/>results.sarif"]
    G --> H["Upload to Code Scanning<br/>github/codeql-action/upload-sarif"]
    G --> I["Publish Results<br/>OpenSSF REST API<br/>Repository badge"]
```

**Key security features:**
- **Permissions:** Minimal by default (`read-all`), elevated only for security events (`security-events: write`)
- **Checks performed:** Branch protection, maintained status, dependency vulnerabilities
- **Results publication:** Uploaded to GitHub Security tab and OpenSSF public API
- **Badge support:** Enables Scorecard badge for repository

**Sources:** [.github/workflows/scorecard.yml:1-65]()

---

## Workflow Trigger Patterns

All workflows use consistent trigger patterns to optimize CI/CD resource usage:

```yaml
on:
  push:
    branches: [main, v0.2.x]
    paths: ["**/*.py", ".github/workflows/*.yml", "verl/trainer/config/*.yaml", "tests/e2e/*.sh"]
  pull_request:
    branches: [main, v0.2.x]
    paths: ["**/*.py", ".github/workflows/*.yml"]
```

**Path filter strategy:**
- Python source changes: `**/*.py`
- Workflow definitions: `.github/workflows/*.yml`
- Training configurations: `verl/trainer/config/*.yaml`
- Test scripts: `tests/e2e/*.sh`

This ensures workflows only run when relevant files change, reducing unnecessary compute usage.

**Sources:** [.github/workflows/e2e_gsm8k.yml:3-21](), [.github/workflows/dataset.yml:3-19]()

---

## Test Infrastructure Summary

The CI/CD system provides comprehensive validation through:

| **Test Category** | **Workflows** | **Runtime** | **Hardware** |
|-------------------|---------------|-------------|--------------|
| Pre-Commit | 3 (format, sanity, secrets) | 2-5 min | ubuntu-latest |
| Component Tests | 4 (dataset, model, vllm, sandbox) | 5-15 min | self-hosted GPU |
| E2E Training | 5 (gsm8k, sft, lora, digit, megatron) | 30-120 min | 8x L20 GPUs |
| Security | 1 (scorecard) | 3-5 min | ubuntu-latest |

**Total coverage:**
- 15 workflow files
- 9 GSM8K configurations (in single workflow)
- 3 RL algorithms validated (PPO, GRPO, ReMax)
- 2 reward model types (function-based, model-based)
- Multiple optimization strategies (rmpad, Ulysses, dynamic batching, Liger Kernel)

**Sources:** [.github/workflows/dataset.yml](), [.github/workflows/e2e_gsm8k.yml](), [.github/workflows/sanity.yml](), [.github/workflows/scorecard.yml]()

---

