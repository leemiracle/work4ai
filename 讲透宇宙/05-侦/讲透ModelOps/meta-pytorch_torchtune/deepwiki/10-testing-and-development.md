<!-- source: DeepWiki mcp.deepwiki.com · repo meta-pytorch/torchtune · page 10 Testing and Development · fetched 2026-11-28 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_docs.yaml](.github/workflows/build_docs.yaml)
- [.github/workflows/gpu_test.yaml](.github/workflows/gpu_test.yaml)
- [.github/workflows/lint.yaml](.github/workflows/lint.yaml)
- [.github/workflows/regression_test.yaml](.github/workflows/regression_test.yaml)
- [.github/workflows/rl_test.yaml](.github/workflows/rl_test.yaml)
- [.github/workflows/unit_test.yaml](.github/workflows/unit_test.yaml)
- [recipes/configs/mistral/7B_full_ppo_low_memory.yaml](recipes/configs/mistral/7B_full_ppo_low_memory.yaml)
- [tests/__init__.py](tests/__init__.py)
- [tests/cache_artifacts.sh](tests/cache_artifacts.sh)
- [tests/recipes/test_eleuther_eval.py](tests/recipes/test_eleuther_eval.py)
- [tests/recipes/test_full_finetune_distributed.py](tests/recipes/test_full_finetune_distributed.py)
- [tests/recipes/test_full_finetune_single_device.py](tests/recipes/test_full_finetune_single_device.py)
- [tests/recipes/test_knowledge_distillation_distributed.py](tests/recipes/test_knowledge_distillation_distributed.py)
- [tests/recipes/test_knowledge_distillation_single_device.py](tests/recipes/test_knowledge_distillation_single_device.py)
- [tests/recipes/test_lora_dpo_distributed.py](tests/recipes/test_lora_dpo_distributed.py)
- [tests/recipes/test_lora_dpo_single_device.py](tests/recipes/test_lora_dpo_single_device.py)
- [tests/recipes/test_lora_finetune_distributed.py](tests/recipes/test_lora_finetune_distributed.py)
- [tests/recipes/test_lora_finetune_single_device.py](tests/recipes/test_lora_finetune_single_device.py)
- [tests/recipes/test_ppo_full_finetune_single_device.py](tests/recipes/test_ppo_full_finetune_single_device.py)
- [tests/recipes/test_qat_distributed.py](tests/recipes/test_qat_distributed.py)
- [tests/recipes/utils.py](tests/recipes/utils.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This document covers the testing infrastructure, CI/CD pipelines, and development workflows for torchtune. It explains how to run tests locally, write new tests, and understand the automated testing system. For information about individual recipe implementations and their usage, see [Training Recipes](#4).

---

## Test Infrastructure Overview

The torchtune codebase uses pytest as its testing framework with a comprehensive suite of unit tests, integration tests, and GPU tests. Tests are organized by component type and include specialized fixtures and markers for different testing scenarios.

### Test Organization Structure

```mermaid
graph TB
    subgraph "Test Directory Structure"
        TESTS["tests/"]
        RECIPES_TESTS["tests/recipes/"]
        MODULE_TESTS["tests/torchtune/"]
        UTILS["tests/test_utils.py"]
        RECIPE_UTILS["tests/recipes/utils.py"]
        COMMON["tests/common.py"]
    end
    
    subgraph "Test Categories"
        UNIT["Unit Tests"]
        INTEGRATION["Integration Tests"]
        GPU["GPU Tests"]
        REGRESSION["Regression Tests"]
        RL["RL Tests"]
    end
    
    subgraph "Test Artifacts"
        CACHE["cache_artifacts.sh"]
        CKPTS["Model Checkpoints<br/>/tmp/test-artifacts/"]
        TOKENIZERS["Tokenizers<br/>tokenizer.model"]
    end
    
    TESTS --> RECIPES_TESTS
    TESTS --> MODULE_TESTS
    TESTS --> UTILS
    
    RECIPES_TESTS --> RECIPE_UTILS
    RECIPES_TESTS --> INTEGRATION
    MODULE_TESTS --> UNIT
    
    INTEGRATION --> GPU
    INTEGRATION --> REGRESSION
    INTEGRATION --> RL
    
    CACHE --> CKPTS
    CACHE --> TOKENIZERS
    
    style TESTS fill:#f9f9f9
    style INTEGRATION fill:#f9f9f9
    style CACHE fill:#f9f9f9
```

**Sources:** [tests/test_utils.py:1-190](), [tests/recipes/utils.py:1-214](), [tests/cache_artifacts.sh:1-129]()

---

## Test Utilities and Fixtures

The test infrastructure provides reusable utilities, fixtures, and helper functions to simplify test writing and reduce code duplication.

### Core Test Utilities

| Utility | Purpose | Location |
|---------|---------|----------|
| `CKPT_MODEL_PATHS` | Dictionary mapping model names to checkpoint paths | [tests/test_utils.py:26-37]() |
| `TOKENIZER_PATHS` | Dictionary mapping model names to tokenizer paths | [tests/test_utils.py:39-43]() |
| `DummyTokenizer` | Simplified tokenizer for testing | [tests/test_utils.py:98-190]() |
| `gpu_test` | Pytest marker for GPU tests | [tests/test_utils.py:22-22]() (in `tests/recipes/test_full_finetune_distributed.py`) |
| `get_loss_values_from_metric_logger` | Parse loss values from log files | [tests/test_utils.py:21-21]() (in `tests/recipes/test_full_finetune_distributed.py`) |

### Key Test Fixtures and Helpers

```mermaid
graph LR
    subgraph "Test Data"
        CKPT_PATHS["CKPT_MODEL_PATHS"]
        TOKENIZER_PATHS["TOKENIZER_PATHS"]
        CHAT_SAMPLE["CHAT_SAMPLE"]
        MESSAGE_SAMPLE["MESSAGE_SAMPLE"]
    end
    
    subgraph "Test Utilities"
        DUMMY_TOKENIZER["DummyTokenizer"]
        RECIPE_UTILS["tests/recipes/utils.py"]
    end
    
    subgraph "Pytest Markers"
        GPU_TEST["@gpu_test(gpu_count)"]
        INTEGRATION_MARK["@pytest.mark.integration_test"]
    end
    
    CKPT_PATHS --> RECIPE_UTILS
    TOKENIZER_PATHS --> DUMMY_TOKENIZER
    DUMMY_TOKENIZER --> INTEGRATION_MARK
    RECIPE_UTILS --> GPU_TEST
    
    style CKPT_PATHS fill:#f9f9f9
    style DUMMY_TOKENIZER fill:#f9f9f9
    style GPU_TEST fill:#f9f9f9
```

**Sources:** [tests/test_utils.py:26-190](), [tests/recipes/utils.py:15-214]()

### Recipe Test Configuration Builders

The `tests/recipes/utils.py` module provides configuration builders for testing different model architectures:

```mermaid
graph TB
    subgraph "Model Config Builders"
        LLAMA2["llama2_test_config()"]
        LLAMA3["llama3_test_config()"]
        LLAMA3_138M["llama3_test_config_138m()"]
        LLAMA3_VISION["llama3_2_vision_test_config()"]
    end
    
    subgraph "LoRA Config Builders"
        LORA_LLAMA2["lora_llama2_test_config()"]
    end
    
    subgraph "Dataset Config Builders"
        DUMMY_ALPACA["dummy_alpaca_dataset_config()"]
        DUMMY_STACK["dummy_stack_exchange_dataset_config()"]
        DUMMY_TEXT["dummy_text_completion_alpaca_dataset_config()"]
    end
    
    subgraph "MODEL_TEST_CONFIGS"
        CONFIGS["Dictionary of<br/>pre-built configs"]
    end
    
    LLAMA2 --> CONFIGS
    LLAMA3 --> CONFIGS
    LORA_LLAMA2 --> CONFIGS
    
    style CONFIGS fill:#f9f9f9
```

**Sources:** [tests/recipes/utils.py:91-214]()

### DummyTokenizer Implementation

The `DummyTokenizer` class simplifies testing by providing deterministic tokenization:

- **Tokenization:** Splits text by whitespace, assigns token IDs based on word length [tests/test_utils.py:102-109]()
- **Message Tokenization:** Implements a simplified version of message-based tokenization [tests/test_utils.py:111-166]()
- **Special Tokens:** Provides `bos_id`, `eos_id`, and `image_id` properties [tests/test_utils.py:179-189]()

**Sources:** [tests/test_utils.py:98-190]()

---

## Test Categories and Markers

TorchTune uses pytest markers to categorize and selectively run different types of tests.

### Pytest Markers

| Marker | Purpose | Usage |
|--------|---------|-------|
| `@pytest.mark.integration_test` | Full end-to-end recipe tests | Run with `--with-integration` |
| `@gpu_test(gpu_count=N)` | Tests requiring N GPUs | Skipped if insufficient GPUs |

### Integration Test Pattern

Integration tests follow a consistent pattern for testing training recipes:

```mermaid
graph TB
    START["Test Start"]
    
    subgraph "Setup Phase"
        TMPDIR["Create tmpdir"]
        CKPT["Load checkpoint path"]
        CMD["Build CLI command"]
        OVERRIDES["Add config overrides"]
    end
    
    subgraph "Execution Phase"
        MONKEYPATCH["Monkeypatch sys.argv"]
        RUNPY["runpy.run_path(TUNE_PATH)"]
    end
    
    subgraph "Validation Phase"
        PARSE_LOG["Parse metric logger output"]
        ASSERT["Assert loss values"]
        CHECK_CKPT["Verify checkpoint saved"]
    end
    
    START --> TMPDIR
    TMPDIR --> CKPT
    CKPT --> CMD
    CMD --> OVERRIDES
    OVERRIDES --> MONKEYPATCH
    MONKEYPATCH --> RUNPY
    RUNPY --> PARSE_LOG
    PARSE_LOG --> ASSERT
    ASSERT --> CHECK_CKPT
    
    style RUNPY fill:#f9f9f9
    style ASSERT fill:#f9f9f9
```

**Example:** [tests/recipes/test_full_finetune_distributed.py:63-109]()

**Sources:** [tests/recipes/test_full_finetune_distributed.py:63-109](), [tests/recipes/test_lora_finetune_single_device.py:73-125]()

---

## Running Tests Locally

### Prerequisites

1. Install torchtune with dev dependencies:
   ```bash
   pip install -e ".[dev]"
   ```

2. Cache test artifacts (checkpoints and tokenizers):
   ```bash
   ./tests/cache_artifacts.sh --run-recipe-tests
   ```

### Running Different Test Suites

| Command | Description |
|---------|-------------|
| `pytest tests` | Run all unit tests |
| `pytest tests --with-integration` | Include integration tests |
| `pytest tests --cov=. --cov-report=xml` | Run with coverage |

### GPU Test Requirements

GPU tests use the `@gpu_test` marker to specify required GPU count:

```python
@pytest.mark.integration_test
@gpu_test(gpu_count=2)
def test_loss(self, micro_batch_size, gradient_accumulation_steps, ...):
    # Test requires 2 GPUs
    ...
```

**Sources:** [tests/recipes/test_full_finetune_distributed.py:62-63]()

---

## CI/CD Pipeline Architecture

TorchTune uses GitHub Actions for continuous integration and testing across multiple environments.

### CI/CD Workflow Overview

```mermaid
graph TB
    subgraph "Triggers"
        PUSH["Push to main"]
        PR["Pull Request"]
        SCHEDULE["Daily Schedule"]
    end
    
    subgraph "Lint and Unit Tests"
        LINT["Lint Workflow<br/>pre-commit"]
        UNIT["Unit Test<br/>Python 3.9-3.11<br/>Ubuntu CPU"]
    end
    
    subgraph "GPU Tests"
        GPU["GPU Test<br/>Python 3.9-3.11<br/>Stable + Nightly"]
        RL["RL Test<br/>Ray + vLLM"]
    end
    
    subgraph "Documentation"
        DOCS["Build Docs<br/>Sphinx HTML"]
    end
    
    PUSH --> UNIT
    PR --> UNIT
    PUSH --> GPU
    PR --> GPU
    PUSH --> DOCS
    PR --> DOCS
    
    SCHEDULE --> GPU
    
    style GPU fill:#f9f9f9
```

**Sources:** [.github/workflows/unit_test.yaml:1-43](), [.github/workflows/gpu_test.yaml:1-61](), [.github/workflows/build_docs.yaml:1-132]()

### Workflow Details

#### Unit Test Workflow

**File:** [.github/workflows/unit_test.yaml:1-43]()

- **Triggers:** Push to main, pull requests
- **Matrix:** Python 3.9, 3.10, 3.11
- **Platform:** Ubuntu (CPU-only)
- **Commands:** `pytest tests --cov=. --cov-report=xml --durations=20 -vv`

#### GPU Test Workflow

**File:** [.github/workflows/gpu_test.yaml:1-61]()

- **Triggers:** Push to main, pull requests, daily schedule
- **Matrix:** Python 3.9, 3.10, 3.11 × PyTorch stable/nightly
- **Hardware:** `linux.g5.12xlarge.nvidia.gpu`
- **Commands:** `pytest tests --with-integration --cov=. --cov-report=xml --durations=20 -vv`

#### Build Docs Workflow

**File:** [.github/workflows/build_docs.yaml:1-132]()

- **Triggers:** Push to main, tags, pull requests
- **Process:** Builds Sphinx HTML and uploads to `gh-pages` branch for production or S3 for PR previews.

---

## Test Artifact Management

The `cache_artifacts.sh` script manages downloading and caching test artifacts from S3.

### Available Test Checkpoints

| Key | Format | Path |
|-----|--------|------|
| `llama2_tune` | TorchTune | `/tmp/test-artifacts/small-ckpt-tune-03082024.pt` |
| `llama3_tune` | TorchTune | `/tmp/test-artifacts/small-ckpt-tune-llama3-05052024.pt` |
| `llama3_hf_138m` | HuggingFace | `/tmp/test-artifacts/llama3-hf-06112025/` |
| `llama3_reward_hf` | HuggingFace | `/tmp/test-artifacts/small-ckpt-hf-reward-06092025.pt` |

**Sources:** [tests/test_utils.py:26-37]()

---

## Writing Integration Tests for Recipes

Integration tests use `runpy` to execute the `tune` CLI entry point with mocked arguments.

### Standard Integration Test Pattern

```python
# Example from tests/recipes/test_full_finetune_distributed.py
@pytest.mark.integration_test
@gpu_test(gpu_count=2)
def test_loss(self, micro_batch_size, gradient_accumulation_steps, 
              config, model_ckpt, tmpdir, monkeypatch):
    ckpt_dir = Path(CKPT_MODEL_PATHS[model_ckpt])
    log_file = gen_log_file_name(tmpdir)
    
    cmd = f"tune run --nnodes 1 --nproc_per_node 2 full_finetune_distributed --config {config} ...".split()
    cmd = cmd + self._get_test_config_overrides()
    
    monkeypatch.setattr(sys, "argv", cmd)
    runpy.run_path(TUNE_PATH, run_name="__main__")
    
    loss_values = get_loss_values_from_metric_logger(log_file)
    torch.testing.assert_close(loss_values, expected_loss_values, rtol=1e-4, atol=1e-4)
```

**Sources:** [tests/recipes/test_full_finetune_distributed.py:63-109]()

### Testing Checkpoint Resume Functionality

Tests often involve training for a few steps, deleting the final state, and resuming from an intermediate checkpoint to ensure the loss remains consistent.

**Sources:** [tests/recipes/test_full_finetune_distributed.py:238-329](), [tests/recipes/test_lora_finetune_single_device.py:193-254]()

---

