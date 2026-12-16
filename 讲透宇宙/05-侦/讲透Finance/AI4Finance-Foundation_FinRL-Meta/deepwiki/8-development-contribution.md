<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinRL-Meta · page 8 Development & Contribution · fetched 2026-11-12 -->

# Development & Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [meta/env_execution_optimizing/order_execution_qlib/trade/util.py](meta/env_execution_optimizing/order_execution_qlib/trade/util.py)
- [meta/env_execution_optimizing/order_execution_qlib/trade/vecenv.py](meta/env_execution_optimizing/order_execution_qlib/trade/vecenv.py)
- [setup.py](setup.py)
- [unit_tests/test_alphavantage.py](unit_tests/test_alphavantage.py)
- [unit_tests/test_baostock.py](unit_tests/test_baostock.py)
- [unit_tests/test_binance.py](unit_tests/test_binance.py)
- [unit_tests/test_quandl.py](unit_tests/test_quandl.py)
- [unit_tests/test_yahoofinance.py](unit_tests/test_yahoofinance.py)

</details>



This page provides comprehensive guidance for developers who want to contribute to the FinRL-Meta project. It covers the development environment setup, code quality standards, testing procedures, and contribution workflow.

## Development Environment Setup

### Installation for Development

To set up FinRL-Meta for development, follow these steps:

1. Clone the repository:
   ```bash
   git clone https://github.com/AI4Finance-Foundation/FinRL-Meta.git
   cd FinRL-Meta
   ```

2. Install the package in development mode:
   ```bash
   pip install -e .
   ```

3. Install development dependencies:
   ```bash
   pip install pytest black pre-commit
   ```

4. Set up pre-commit hooks:
   ```bash
   pre-commit install
   ```

### Package Structure

The FinRL-Meta package follows a structured organization that aligns with its three-layer architecture (data, environment, agent). 

```mermaid
flowchart TD
    subgraph "Package Structure"
        Root["FinRL-Meta"]
        Root --> Meta["meta/"]
        Root --> UnitTests["unit_tests/"]
        Root --> Examples["examples/"]
        Root --> Setup["setup.py"]
        Root --> Config["Configuration Files"]

        Meta --> DataProcessors["data_processors/"]
        Meta --> Environments["env_*"]
        Meta --> Agents["agent_*"]
        Meta --> ConfigFiles["config files"]
        
        UnitTests --> TestData["test_*.py"]
    end
```

Sources: [setup.py:1-38](), [unit_tests/test_yahoofinance.py:1-117]()

## Code Quality Standards

FinRL-Meta maintains code quality through automated tools and conventions.

### Pre-commit Hooks

The project uses pre-commit hooks to ensure code quality before commits:

```mermaid
flowchart LR
    subgraph "Pre-commit Workflow"
        Code["Developer Code"] --> PreCommit["pre-commit"]
        PreCommit --> EOFFixing["End-of-File Fixer"]
        PreCommit --> RequirementsFixer["Requirements.txt Fixer"]
        PreCommit --> WhitespaceFixer["Trailing Whitespace Removal"]
        PreCommit --> ImportOrdering["Python Import Ordering"]
        PreCommit --> BlackFormatting["Black Code Formatting"]
        
        EOFFixing & RequirementsFixer & WhitespaceFixer & ImportOrdering & BlackFormatting --> QualityCode["Quality Code"]
        QualityCode --> GitRepository["Git Repository"]
    end
```

Sources: [.pre-commit-config.yaml:1-18]()

### Code Formatting

The project uses Black for code formatting with Python 3.7+ compatibility. The specific configuration is defined in the pre-commit hooks.

```python
# Black formatting is enforced with the following settings
# - Python 3.7+ compatibility
# - Line length according to Black defaults
```

Sources: [.pre-commit-config.yaml:13-17]()

## Testing Framework

FinRL-Meta uses pytest for testing various components of the system.

### Unit Tests Structure

The testing system is organized to test each data processor and component separately:

```mermaid
flowchart TD
    subgraph "Testing Framework"
        PyTest["pytest"]
        PyTest --> DataSourceTests["Data Source Tests"]
        PyTest --> ProcessingTests["Data Processing Tests"]
        PyTest --> EnvironmentTests["Environment Tests"]
        PyTest --> AgentTests["Agent Tests"]
        
        DataSourceTests --> TestYahoo["test_yahoofinance.py"]
        DataSourceTests --> TestBinance["test_binance.py"]
        DataSourceTests --> TestAlphaVantage["test_alphavantage.py"]
        DataSourceTests --> TestBaostock["test_baostock.py"]
        DataSourceTests --> TestQuandl["test_quandl.py"]
    end
```

Sources: [unit_tests/test_yahoofinance.py:1-117](), [unit_tests/test_binance.py:1-110](), [unit_tests/test_alphavantage.py:1-43](), [unit_tests/test_baostock.py:1-43](), [unit_tests/test_quandl.py:1-41]()

### Running Tests

To run the test suite:

```bash
# Run all tests
pytest

# Run specific test file
pytest unit_tests/test_yahoofinance.py

# Run with verbosity for more details
pytest -v
```

### Test Coverage

Tests cover the following key functionality:

| Component | Test Coverage |
|-----------|--------------|
| Data Sources | Yahoo Finance, Binance, AlphaVantage, Baostock, Quandl |
| Data Processing | Download, Cleaning, Technical Indicators |
| Integration | Complete data pipeline execution |
| Parameters | Various time intervals, ticker combinations |

Sources: [unit_tests/test_yahoofinance.py:38-116](), [unit_tests/test_binance.py:36-110]()

## Contribution Workflow

### Pull Request Process

```mermaid
sequenceDiagram
    participant Developer
    participant Repository
    participant Maintainer
    
    Developer->>Developer: Fork repository
    Developer->>Developer: Create feature branch
    Developer->>Developer: Make changes
    Developer->>Developer: Run pre-commit hooks
    Developer->>Developer: Run tests
    Developer->>Repository: Submit pull request
    Repository-->>Maintainer: Notification
    Maintainer->>Repository: Review code
    alt Approved
        Maintainer->>Repository: Merge changes
        Repository-->>Developer: Notification of merge
    else Needs Work
        Maintainer->>Repository: Request changes
        Repository-->>Developer: Notification of requested changes
        Developer->>Developer: Address feedback
        Developer->>Repository: Update pull request
    end
```

### Contribution Guidelines

1. **Fork and Clone**: Start by forking the repository and cloning it locally
2. **Feature Branch**: Create a new branch for your feature or bugfix
3. **Code Style**: Ensure your code follows the project's style guidelines (enforced by pre-commit hooks)
4. **Testing**: Add tests for new functionality and ensure all tests pass
5. **Documentation**: Update documentation to reflect your changes
6. **Pull Request**: Submit a pull request with a clear description of the changes

### Commit Message Guidelines

Use clear, descriptive commit messages that explain the purpose of the change:

```
[Component] Brief description of the change

More detailed explanation if necessary
```

## Packaging and Distribution

FinRL-Meta is packaged using standard Python setuptools.

### Package Configuration

The package configuration is defined in `setup.py`:

```python
name="finrl-meta"
version="0.3.7"
author="AI4Finance Foundation"
author_email="contact@ai4finance.org"
url="https://github.com/AI4Finance-Foundation/FinRL-Meta"
license="MIT"
python_requires=">=3.6"
```

Sources: [setup.py:12-38]()

### Dependency Management

Dependencies are managed in the `requirements.txt` file and automatically processed during installation:

```python
# In setup.py, dependencies are loaded from requirements.txt
with open("requirements.txt", "rb") as f:
    REQUIRES = [line.strip() for line in f.read().decode("utf-8").split("\n")]
    REQUIRES = [line for line in REQUIRES if "#" not in line]
```

Sources: [setup.py:4-10]()

## Licensing

FinRL-Meta is released under the MIT License, which permits:

- Commercial use
- Modification
- Distribution
- Private use

The license requires preservation of copyright and license notices. It provides no warranty and disclaims liability.

Sources: [LICENSE:1-22]()

## Advanced Development: Vectorized Environment

For developers interested in optimizing environment performance, FinRL-Meta includes vectorized environment implementations for parallel processing:

```mermaid
flowchart TD
    subgraph "Vectorized Environment Architecture"
        BaseVectorEnv["BaseVectorEnv"]
        BaseVectorEnv --> SubprocVectorEnv["SubprocVectorEnv"]
        BaseVectorEnv --> ShmemVectorEnv["ShmemVectorEnv"]
        
        SubprocVectorEnv --> SubprocEnvWorker["SubprocEnvWorker"]
        ShmemVectorEnv --> SubprocEnvWorker["SubprocEnvWorker (shared memory)"]
        
        subgraph "Worker Communication"
            SubprocEnvWorker <--> Pipe["Pipe Communication"]
            SubprocEnvWorker --> Process["Process Management"]
            Process --> EnvFn["Environment Function"]
        end
        
        subgraph "Memory Management"
            ShmemVectorEnv --> ShArray["Shared Memory Array"]
            ShArray --> NumpyConversion["Numpy Conversion"]
        end
    end
```

Sources: [meta/env_execution_optimizing/order_execution_qlib/trade/vecenv.py:1-754]()

## Utility Functions

The project includes utility functions for data manipulation and processing:

| Function Category | Purpose | Example Functions |
|-------------------|---------|-------------------|
| Data Processing | Weighted averages, AUC calculation | `nan_weighted_avg`, `robust_auc` |
| Dictionary Management | Deep merging of dictionaries | `merge_dicts`, `deep_update` |
| Sequence Processing | Handling sequential data | `get_seqlen`, `generate_seq` |
| Batch Operations | Process batches of data | `sequence_batch`, `flatten_batch` |
| Tensor Conversion | Convert between numpy and torch | `to_numpy`, `to_torch` |

Sources: [meta/env_execution_optimizing/order_execution_qlib/trade/util.py:1-330]()