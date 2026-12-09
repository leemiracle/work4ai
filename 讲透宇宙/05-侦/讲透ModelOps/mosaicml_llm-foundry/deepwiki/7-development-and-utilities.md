<!-- source: DeepWiki mcp.deepwiki.com · repo mosaicml/llm-foundry · page 7 Development and Utilities · fetched 2026-11-28 -->

# Development and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [llmfoundry/callbacks/fdiff_callback.py](llmfoundry/callbacks/fdiff_callback.py)
- [llmfoundry/command_utils/data_prep/convert_delta_to_json.py](llmfoundry/command_utils/data_prep/convert_delta_to_json.py)
- [llmfoundry/utils/exceptions.py](llmfoundry/utils/exceptions.py)
- [llmfoundry/utils/logging_utils.py](llmfoundry/utils/logging_utils.py)
- [pyproject.toml](pyproject.toml)
- [tests/a_scripts/data_prep/test_convert_delta_to_json.py](tests/a_scripts/data_prep/test_convert_delta_to_json.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/fixtures/__init__.py](tests/fixtures/__init__.py)
- [tests/fixtures/autouse.py](tests/fixtures/autouse.py)
- [tests/utils/test_exceptions.py](tests/utils/test_exceptions.py)

</details>



This page provides a high-level overview of the development resources, utility functions, and infrastructure that support LLM Foundry. These tools ensure code quality, simplify data processing, and provide a robust framework for handling errors in distributed training environments.

## Development Tools and Testing

LLM Foundry maintains high code quality through a rigorous suite of automated tools and a comprehensive testing framework. The project uses `pre-commit` to orchestrate various linters and formatters, ensuring that all contributions adhere to the project's standards.

### Tooling Overview
The development environment is configured via `pyproject.toml` and `.pre-commit-config.yaml` to include:
*   **Linting & Formatting**: `ruff` for fast linting [pyproject.toml:15-33](), `yapf` for code formatting [pyproject.toml:132-172](), and `isort` for import organization [pyproject.toml:7-13]().
*   **Type Checking**: `pyright` is used to enforce static type safety across the library [pyproject.toml:67-101]().
*   **Security**: `trufflehog` scans the filesystem for accidentally committed secrets [.pre-commit-config.yaml:100-109]().

### Testing Framework
The testing suite is built on `pytest` and supports diverse execution environments, including single-GPU and multi-GPU distributed settings.
*   **Markers**: Tests are categorized using markers such as `gpu`, `distributed`, and `world_size(val)` to control execution [pyproject.toml:108-117]().
*   **Fixtures**: Global fixtures manage distributed process group initialization [tests/fixtures/autouse.py:26-30]() and GPU memory cleanup [tests/fixtures/autouse.py:33-39]().
*   **Reproducibility**: The framework enforces deterministic mode and consistent seeding across tests [tests/conftest.py:16-17](), [tests/fixtures/autouse.py:52-54]().

For details on setting up your environment and running tests, see **[Development Tools and Testing (#7.1)]**.

## Error Handling and Exception System

LLM Foundry implements a structured exception hierarchy designed for clear error attribution in complex training pipelines. This system distinguishes between user configuration issues, network failures, and internal system errors.

### Exception Architecture
The core of the system is `BaseContextualError`, which allows exceptions to be pickled for propagation across multiple processes in distributed training [llmfoundry/utils/exceptions.py:48-79]().

```mermaid
graph TD
    subgraph "Exception Space"
        Base["BaseContextualError"]
        User["UserError"]
        Net["NetworkError"]
        Int["InternalError"]
    end

    subgraph "Code Entities"
        BaseClass["llmfoundry.utils.exceptions.BaseContextualError"]
        UserClass["llmfoundry.utils.exceptions.UserError"]
        NetClass["llmfoundry.utils.exceptions.NetworkError"]
        IntClass["llmfoundry.utils.exceptions.InternalError"]
    end

    BaseClass -.-> Base
    UserClass -.-> User
    NetClass -.-> Net
    IntClass -.-> Int

    Base --> User
    Base --> Net
    Base --> Int
```
*Sources: [llmfoundry/utils/exceptions.py:48-122]()*

### Attribution and Context
Errors are attributed to specific locations (e.g., `TrainDataloader` or `EvalDataloader`) and assigned an `error_attribution` type [llmfoundry/utils/exceptions.py:41-45](). This metadata helps developers quickly identify whether a crash was due to a malformed dataset (`UserError`) or a connection drop to a cloud provider (`NetworkError`).

For a full list of custom exceptions and debugging strategies, see **[Error Handling and Exception System (#7.2)]**.

## Utility Modules

Beyond development and error handling, the library includes several utility modules that support core workflows:

| Utility Category | Primary Function | Key Code Entities |
| :--- | :--- | :--- |
| **Data Prep** | Converting Delta Tables to JSONL | `fetch_DT`, `run_query` [llmfoundry/command_utils/data_prep/convert_delta_to_json.py:25-30]() |
| **Logging** | Filtering noisy logs and MosaicML integration | `SpecificWarningFilter`, `get_mosaicml_logger` [llmfoundry/utils/logging_utils.py:18-42]() |
| **Callbacks** | Monitoring training health | `FDiffMetrics` [llmfoundry/callbacks/fdiff_callback.py:13-73]() |

### Data Conversion Workflow
The `convert_delta_to_json` utility provides a bridge between Databricks infrastructure and the local training environment, supporting both `dbconnect` and `dbsql` methods to extract data efficiently [llmfoundry/command_utils/data_prep/convert_delta_to_json.py:25-30]().

```mermaid
sequenceDiagram
    participant User as CLI/Script
    participant DT as Delta Table
    participant Conv as convert_delta_to_json.py
    participant Local as Local JSONL

    User->>Conv: fetch_DT(delta_table_name, ...)
    Conv->>DT: run_query(SELECT *)
    DT-->>Conv: Data Chunks
    Conv->>Conv: iterative_combine_jsons()
    Conv->>Local: Final Dataset
```
*Sources: [llmfoundry/command_utils/data_prep/convert_delta_to_json.py:201-240](), [tests/a_scripts/data_prep/test_convert_delta_to_json.py:152-162]()*

Sources: [llmfoundry/utils/exceptions.py:1-122](), [llmfoundry/command_utils/data_prep/convert_delta_to_json.py:1-240](), [pyproject.toml:1-129](), [llmfoundry/callbacks/fdiff_callback.py:1-73]().

---

