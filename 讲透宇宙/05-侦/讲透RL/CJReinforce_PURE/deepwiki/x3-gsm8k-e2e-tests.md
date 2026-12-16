<!-- source: DeepWiki mcp.deepwiki.com · repo CJReinforce/PURE · extra page GSM8K E2E Tests · fetched 2026-12-07 -->

# GSM8K E2E Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_gsm8k.yml](.github/workflows/e2e_gsm8k.yml)

</details>



## Purpose and Scope

The GSM8K E2E test suite validates complete training pipelines for Process Reward Models (PRMs) using the GSM8K (Grade School Math 8K) dataset. This comprehensive test workflow executes 9 distinct training configurations to ensure robustness across multiple optimization strategies, reward model types, and RL algorithms.

This page documents the GSM8K-specific end-to-end tests. For other E2E test workflows, see:
- SFT & LoRA E2E tests: [4.2.2](#4.2.2)
- Digit Completion E2E tests: [4.2.3](#4.2.3)
- Megatron E2E tests: [4.2.4](#4.2.4)

For testing strategy and architecture overview, see [4.1](#4.1).

## Workflow Configuration

The GSM8K E2E test workflow is defined in [.github/workflows/e2e_gsm8k.yml:1-87]() and runs on the `l20-1` self-hosted runner pool with 8 L20 GPUs.

### Trigger Conditions

The workflow activates on:

| Event | Branches | Path Filters |
|-------|----------|--------------|
| Push | `main`, `v0.2.x` | `**/*.py`, workflow file |
| Pull Request | `main`, `v0.2.x` | `**/*.py`, `verl/trainer/config/*.yaml`, workflow file, `tests/e2e/*.sh` |

**Sources:** [.github/workflows/e2e_gsm8k.yml:3-21]()

### Execution Environment

```mermaid
graph TB
    subgraph "GitHub Actions Runner"
        Runner["l20-1 Self-Hosted Runner<br/>8x L20 GPUs"]
    end
    
    subgraph "Container Configuration"
        Container["verlai/verl:vemlp-th2.4.0-cu124-<br/>vllm0.6.3-ray2.10-te1.7-v0.0.3"]
        GPU["--gpus all"]
        SHM["--shm-size=10g"]
    end
    
    subgraph "Environment Variables"
        Proxy["HTTP_PROXY / HTTPS_PROXY"]
        NoProxy["NO_PROXY: localhost,127.0.0.1"]
        HFTransfer["HF_HUB_ENABLE_HF_TRANSFER: 1"]
    end
    
    Runner --> Container
    Container --> GPU
    Container --> SHM
    Container --> Proxy
    Container --> NoProxy
    Container --> HFTransfer
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:29-37]()

The container runs with full GPU access and 10GB shared memory allocation. Environment variables enable optimized Hugging Face transfers and configure proxy settings for external service access.

## Test Execution Flow

### Setup Phase

```mermaid
graph LR
    Checkout["actions/checkout<br/>fetch-depth: 0"]
    Install["pip3 install<br/>hf_transfer<br/>-e .[test,gpu]"]
    Dataset["python3 examples/<br/>data_preprocess/gsm8k.py"]
    RayStop["ray stop --force"]
    
    Checkout --> Install
    Install --> RayStop
    RayStop --> Dataset
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:39-49]()

The setup phase:
1. Checks out repository with full Git history
2. Installs dependencies including `hf_transfer` and the VERL package with test/GPU extras
3. Stops any existing Ray processes
4. Preprocesses the GSM8K dataset using `examples/data_preprocess/gsm8k.py`

### Test Configuration Matrix

The workflow executes 9 sequential test configurations, each validating different aspects of the training system:

| # | Configuration | RM Type | rmpad | Algorithm | Special Feature | Script |
|---|---------------|---------|-------|-----------|----------------|--------|
| 1 | Function RM + rmpad + checkpoint save | Function | ✓ | PPO | Saves checkpoint | `run_qwen_gsm8k_function_rm.sh` |
| 2 | Function RM without rmpad + checkpoint load | Function | ✗ | PPO | Loads from step 1 | `run_qwen_gsm8k_function_rm_no_rmpad.sh` |
| 3 | Function RM + rmpad + GRPO | Function | ✓ | GRPO | GRPO algorithm | `run_qwen_gsm8k_function_rm_grpo.sh` |
| 4 | Function RM + rmpad + ReMax | Function | ✓ | ReMax | ReMax algorithm | `run_qwen_gsm8k_function_rm_remax.sh` |
| 5 | Model RM + rmpad | Model | ✓ | PPO | Model-based RM | `run_qwen_gsm8k_model_rm.sh` |
| 6 | Model RM without rmpad | Model | ✗ | PPO | Model-based RM | `run_qwen_gsm8k_model_rm_no_rmpad.sh` |
| 7 | Model RM + rmpad + Ulysses SP | Model | ✓ | PPO | Sequence parallel (sp=2) | `run_qwen_gsm8k_model_rm_ulysses.sh` |
| 8 | Model RM + rmpad + Dynamic Batch | Model | ✓ | PPO | Sequence balancing | `run_qwen_gsm8k_model_rm_seq_balance.sh` |
| 9 | Model RM + rmpad + Liger Kernel | Model | ✓ | PPO | Liger Kernel optimization | `run_qwen_gsm8k_model_rm_liger_kernel.sh` |

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-86]()

## Test Workflow Diagram

```mermaid
graph TD
    Setup["Setup Phase:<br/>Checkout + Install + Dataset Prep"]
    
    Test1["Test 1: Function RM + rmpad<br/>Script: run_qwen_gsm8k_function_rm.sh<br/>Action: Save checkpoint"]
    Test2["Test 2: Function RM no rmpad<br/>Script: run_qwen_gsm8k_function_rm_no_rmpad.sh<br/>Action: Load checkpoint, cleanup ~/ckpt"]
    Test3["Test 3: Function RM + GRPO<br/>Script: run_qwen_gsm8k_function_rm_grpo.sh"]
    Test4["Test 4: Function RM + ReMax<br/>Script: run_qwen_gsm8k_function_rm_remax.sh"]
    Test5["Test 5: Model RM + rmpad<br/>Script: run_qwen_gsm8k_model_rm.sh"]
    Test6["Test 6: Model RM no rmpad<br/>Script: run_qwen_gsm8k_model_rm_no_rmpad.sh"]
    Test7["Test 7: Model RM + Ulysses SP<br/>Script: run_qwen_gsm8k_model_rm_ulysses.sh"]
    Test8["Test 8: Model RM + Dynamic Batch<br/>Script: run_qwen_gsm8k_model_rm_seq_balance.sh"]
    Test9["Test 9: Model RM + Liger Kernel<br/>Script: run_qwen_gsm8k_model_rm_liger_kernel.sh"]
    
    RayStop["ray stop --force<br/>(before each test)"]
    
    Setup --> Test1
    Test1 --> RayStop
    RayStop --> Test2
    Test2 --> RayStop
    RayStop --> Test3
    Test3 --> RayStop
    RayStop --> Test4
    Test4 --> RayStop
    RayStop --> Test5
    Test5 --> RayStop
    RayStop --> Test6
    Test6 --> RayStop
    RayStop --> Test7
    Test7 --> RayStop
    RayStop --> Test8
    Test8 --> RayStop
    RayStop --> Test9
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:38-86]()

## Test Configuration Categories

### Reward Model Type Testing

The suite validates both reward model architectures:

**Function-based RM** (Tests 1-4):
- Lightweight reward computation using function-based implementations
- Tests with PPO, GRPO, and ReMax algorithms
- Validates both rmpad enabled/disabled configurations
- Includes checkpoint save/load verification

**Model-based RM** (Tests 5-9):
- Full neural network-based reward models
- Tests with PPO algorithm across multiple optimizations
- Validates rmpad configurations
- Tests advanced features: Ulysses sequence parallelism, dynamic batching, Liger Kernel

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-86]()

### Optimization Strategy Testing

```mermaid
graph LR
    subgraph "rmpad Configurations"
        RmpadOn["rmpad enabled<br/>Tests: 1,3,4,5,7,8,9"]
        RmpadOff["rmpad disabled<br/>Tests: 2,6"]
    end
    
    subgraph "Advanced Optimizations"
        Ulysses["Ulysses SP=2<br/>Test 7"]
        DynBatch["Dynamic Batch Size<br/>Test 8"]
        Liger["Liger Kernel<br/>Test 9"]
    end
    
    subgraph "RL Algorithms"
        PPO["PPO<br/>Tests: 1,2,5,6,7,8,9"]
        GRPO["GRPO<br/>Test 3"]
        ReMax["ReMax<br/>Test 4"]
    end
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-86]()

### Checkpoint Management Testing

Test 1 and Test 2 form a checkpoint validation pair:

1. **Test 1** (`run_qwen_gsm8k_function_rm.sh`): Trains model and saves checkpoint to `~/ckpt/`
2. **Test 2** (`run_qwen_gsm8k_function_rm_no_rmpad.sh`): Loads checkpoint from Test 1, validates restore functionality, then cleans up `~/ckpt/` directory

This validates:
- Checkpoint serialization integrity
- Checkpoint deserialization and model restore
- Configuration compatibility between saved and loaded states

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-58]()

## Test Script Locations

All test scripts are shell files located in the `tests/e2e/` directory:

| Script Name | Function |
|-------------|----------|
| `run_qwen_gsm8k_function_rm.sh` | Function RM with rmpad (PPO) + checkpoint save |
| `run_qwen_gsm8k_function_rm_no_rmpad.sh` | Function RM without rmpad + checkpoint load |
| `run_qwen_gsm8k_function_rm_grpo.sh` | Function RM with GRPO algorithm |
| `run_qwen_gsm8k_function_rm_remax.sh` | Function RM with ReMax algorithm |
| `run_qwen_gsm8k_model_rm.sh` | Model RM with rmpad |
| `run_qwen_gsm8k_model_rm_no_rmpad.sh` | Model RM without rmpad |
| `run_qwen_gsm8k_model_rm_ulysses.sh` | Model RM with Ulysses sequence parallelism |
| `run_qwen_gsm8k_model_rm_seq_balance.sh` | Model RM with dynamic batch size |
| `run_qwen_gsm8k_model_rm_liger_kernel.sh` | Model RM with Liger Kernel optimization |

These scripts are invoked via `bash tests/e2e/<script_name>` in the workflow.

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-86]()

## Infrastructure Requirements

### Hardware Resources

- **Runner**: `l20-1` self-hosted runner
- **GPUs**: 8x NVIDIA L20 GPUs (full access via `--gpus all`)
- **Shared Memory**: 10GB (`--shm-size=10g`)
- **Storage**: `~/ckpt/` directory for checkpoint storage, `~/verl-data/` for dataset cache

**Sources:** [.github/workflows/e2e_gsm8k.yml:29-37]()

### Software Stack

The test execution environment includes:

- **PyTorch**: 2.4.0
- **CUDA**: 12.4
- **vLLM**: 0.6.3
- **Ray**: 2.10
- **Transformer Engine**: 1.7
- **Additional packages**: `hf_transfer` for optimized downloads

**Sources:** [.github/workflows/e2e_gsm8k.yml:36](), [.github/workflows/e2e_gsm8k.yml:44]()

## Validation Coverage

The GSM8K E2E test suite provides comprehensive validation across multiple dimensions:

```mermaid
graph TB
    subgraph "Coverage Dimensions"
        RM["Reward Model Types<br/>Function-based: 4 tests<br/>Model-based: 5 tests"]
        Algo["RL Algorithms<br/>PPO: 7 tests<br/>GRPO: 1 test<br/>ReMax: 1 test"]
        Opt["Optimizations<br/>rmpad on/off<br/>Ulysses SP<br/>Dynamic batch<br/>Liger Kernel"]
        State["State Management<br/>Checkpoint save/load<br/>Ray process cleanup"]
    end
    
    Coverage["GSM8K E2E Coverage"]
    
    Coverage --> RM
    Coverage --> Algo
    Coverage --> Opt
    Coverage --> State
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:1-87]()

This test suite ensures that:
1. Both function-based and model-based reward models work correctly
2. All three RL algorithms (PPO, GRPO, ReMax) integrate properly with the training system
3. Critical optimizations (rmpad, sequence parallelism, dynamic batching, kernel optimizations) function as expected
4. State management (checkpoints, Ray processes) operates reliably

For related infrastructure documentation, see [5.1](#5.1) for hardware details and [5.2](#5.2) for container configurations.

---

