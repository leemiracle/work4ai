<!-- source: DeepWiki mcp.deepwiki.com · repo inclusionAI/AReno · page 8 Testing Infrastructure · fetched 2026-11-13 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cpu_unit_tests.yml](.github/workflows/cpu_unit_tests.yml)
- [.github/workflows/pr-style.yml](.github/workflows/pr-style.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [areno/__init__.py](areno/__init__.py)
- [areno/api/openai_chat.py](areno/api/openai_chat.py)
- [areno/api/tool_call_parser.py](areno/api/tool_call_parser.py)
- [areno/cli/train.py](areno/cli/train.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_agentic_cpu.py](tests/test_agentic_cpu.py)
- [tests/test_config_data_cpu.py](tests/test_config_data_cpu.py)
- [tests/test_inference_scheduler_cpu.py](tests/test_inference_scheduler_cpu.py)
- [tests/test_losses_rewards_cpu.py](tests/test_losses_rewards_cpu.py)
- [tests/test_runtime_utils_cpu.py](tests/test_runtime_utils_cpu.py)
- [tests/test_train_cli_config_cpu.py](tests/test_train_cli_config_cpu.py)
- [tests/test_trainer_api_cpu.py](tests/test_trainer_api_cpu.py)

</details>



AReno utilizes a dual-path testing strategy designed to balance rapid development with hardware-specific verification. The infrastructure distinguishes between **CPU-only unit tests**, which validate algorithm logic, configuration, and data flow without requiring a GPU, and **GPU integration tests** that exercise custom CUDA kernels and distributed execution.

## Test Strategy and Organization

The test suite is organized into functional modules, with a strict naming convention (`*_cpu.py`) for tests that must remain runnable on standard CI runners without CUDA hardware.

| Test Category | Target | Scope | Key Command |
|:---|:---|:---|:---|
| **CPU Unit Tests** | Algorithm logic, Config, API | `pytest -k cpu` | Validates Trainer lifecycle, prompt batching, and CLI options. |
| **GPU Integration** | Kernels, TP/DP, Flash-Attn | `pytest` (full) | Validates `areno_accel` performance and multi-GPU sharding. |
| **Linter/Style** | Code quality, Formatting | `pre-commit` | Enforces `ruff` formatting and conventional commit messages. |

### Code Entity Mapping: CLI to Config Validation

The following diagram bridges the "Natural Language Space" of CLI flags to the "Code Entity Space" of the configuration validation logic.

**CLI Configuration Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        FLAG["--algo sft --tp-size 2"]
    end

    subgraph "Code Entity Space (areno.cli.train)"
        CMD["GroupedOptionsCommand"]
        OPTS["_trainer_config_from_options()"]
        V_TP["validate_tp()"]
        V_POS["Positive Field Checks"]
    end

    FLAG --> CMD
    CMD --> OPTS
    OPTS -- "world_size % tp_size == 0" --> V_TP
    OPTS -- "lr > 0, batch_size > 0" --> V_POS
    V_TP --> CFG["TrainerConfig / PolicyTrainerConfig"]
```
Sources: [areno/cli/train.py:124-159](), [areno/cli/train.py:160-210](), [tests/test_train_cli_config_cpu.py:38-72]()

## CPU-Only Testing (Logic & Config)

The bulk of the algorithm verification is performed in CPU-only tests. These tests use stubs for the `ArenoEngine` and `areno_accel` to verify that tensors are sharded correctly and that loss functions behave as expected.

### Key Test Modules
*   **`tests/test_train_cli_config_cpu.py`**: Validates the `TrainerConfig` hierarchy. It ensures that required flags (like `--ckpt` and `--dataset-path`) are present [tests/test_train_cli_config_cpu.py:18-26]() and that algorithm-specific requirements (like reward functions for RL) are enforced [tests/test_train_cli_config_cpu.py:28-31]().
*   **`tests/test_trainer_api_cpu.py`**: Exercises the `Trainer` class [areno/api/trainer.py:11-12](). It verifies prompt batching logic, ensuring overlong prompts are skipped without dropping metadata [tests/test_trainer_api_cpu.py:35-58](), and validates that the `rollout_session` context manager correctly interacts with the backend [tests/test_trainer_api_cpu.py:123-132]().
*   **`tests/test_agentic_cpu.py`**: Tests the `RolloutSession` [areno/api/agentic.py:31]() and `ToolCallParser` [areno/api/tool_call_parser.py:27]() logic. It verifies that assistant tool calls are correctly masked in the loss calculation [tests/test_agentic_cpu.py:49-68]() and that multi-turn trajectories are assembled correctly [tests/test_agentic_cpu.py:118-132]().
*   **`tests/test_inference_scheduler_cpu.py`**: Uses a `_FakeInferenceManager` [tests/test_inference_scheduler_cpu.py:19-23]() to test the scheduling of prefill and decode phases. It verifies that chunked prefill interleaves with active decodes [tests/test_inference_scheduler_cpu.py:160-184]() and respects slot limits [tests/test_inference_scheduler_cpu.py:56-81]().

### Data Flow in Distributed Utilities
The testing infrastructure also validates the core distributed utilities used for Data Parallelism (DP) and Tensor Parallelism (TP).

**Distributed Data Sharding Flow**
```mermaid
graph LR
    subgraph "Coordinator (Rank 0)"
        DP_PACK["DataPack (Batch Size N)"]
    end

    subgraph "Utility Functions (areno.engine.runtime.common)"
        SPLIT["split_data_pack_by_dp()"]
        RR["split_list_by_dp()"]
    end

    subgraph "Workers"
        W0["DP Rank 0 (Batch N/2)"]
        W1["DP Rank 1 (Batch N/2)"]
    end

    DP_PACK --> SPLIT
    SPLIT -- "Round Robin" --> RR
    RR --> W0
    RR --> W1
```
Sources: [tests/test_runtime_utils_cpu.py:47-64](), [areno/engine/runtime/common.py:11-19]()

## Automated Quality Enforcement

AReno uses `pre-commit` to enforce coding standards before code reaches the repository.

### Linting and Formatting
The project uses `ruff` for both linting and formatting [ .pre-commit-config.yaml:25-34](). This ensures consistent style across the `areno/` and `tests/` directories.
*   **Linter**: Checks for logic errors, unused imports, and common pitfalls.
*   **Formatter**: Enforces a consistent code layout (similar to Black).

### Commit Standards
Commit messages must follow the **Conventional Commits** specification (e.g., `feat:`, `fix:`, `docs:`, `test:`) [ .pre-commit-config.yaml:37-53](). This is enforced via the `conventional-pre-commit` hook and a GitHub Action workflow [ .github/workflows/pre-commit.yml:47-59]().

## Running the Suite

### Local Execution
To run the CPU-only suite:
```bash
pytest -k cpu
```

To run all tests (including GPU integration, if hardware is available):
```bash
pytest
```

### Continuous Integration
The repository includes workflows for:
1.  **Linting**: Runs `pre-commit` on all files [ .github/workflows/pre-commit.yml:42-46]().
2.  **CPU Unit Tests**: Executes the `*_cpu.py` suite on every PR to `main`.

Sources: [ .pre-commit-config.yaml:1-53](), [ .github/workflows/pre-commit.yml:1-60](), [tests/test_train_cli_config_cpu.py:1-15]()

---

