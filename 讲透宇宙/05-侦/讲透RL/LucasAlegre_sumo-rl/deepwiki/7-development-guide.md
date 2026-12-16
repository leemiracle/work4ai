<!-- source: DeepWiki mcp.deepwiki.com · repo LucasAlegre/sumo-rl · page 7 Development Guide · fetched 2026-11-13 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux-test.yml](.github/workflows/linux-test.yml)
- [experiments/ppo_4x4grid.py](experiments/ppo_4x4grid.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This guide provides high-level information for developers who want to contribute to or extend SUMO-RL. It covers the development environment setup, project structure, testing framework, and contribution workflows.

## Development Environment Setup

Setting up a development environment for SUMO-RL requires installing both the SUMO simulator and the necessary Python dependencies. The project supports Python versions 3.9 through 3.12 [pyproject.toml:9-14]().

### System Requirements
Developers must ensure `SUMO_HOME` is correctly defined in the environment variables, as it is required for locating TraCI tools [experiments/ppo_4x4grid.py:5-9](). For performance-critical testing, setting `LIBSUMO_AS_TRACI=1` is recommended to use the C++ interface instead of a socket connection [.github/workflows/linux-test.yml:31]().

For detailed setup instructions, including OS-specific SUMO installation and pip extras like `rendering`, see **[Installation](#7.1)**.

Sources: [pyproject.toml:9-14](), [experiments/ppo_4x4grid.py:5-9](), [.github/workflows/linux-test.yml:31]()

## Project Structure

SUMO-RL follows a modular structure that separates the core environment logic from RL agents and utility scripts.

### Codebase Organization

| Directory/File | Description |
| :--- | :--- |
| `sumo_rl/` | Main package containing core logic. |
| `sumo_rl/nets/` | XML network and route files for scenarios [pyproject.toml:46-48](). |
| `experiments/` | Example scripts for Gymnasium and PettingZoo [experiments/ppo_4x4grid.py:1-20](). |
| `tests/` | Unit tests and API validation [pyproject.toml:60](). |
| `setup.py` | Legacy setup script for versioning and distribution [setup.py:9-19](). |
| `pyproject.toml` | Modern build configuration, dependencies, and tool settings [pyproject.toml:1-21](). |

### Entity Mapping
The following diagram bridges the high-level system components to their specific code entities.

**System to Code Mapping**
```mermaid
graph TD
    subgraph "Core Environment"
        SE["SumoEnvironment"]
        TS["TrafficSignal"]
    end

    subgraph "External Interfaces"
        G["gymnasium"]
        PZ["pettingzoo"]
    end

    subgraph "Development Tools"
        PY["pytest"]
        PC["pre-commit"]
        BP["build-backend (setuptools)"]
    end

    SE -- "implements" --> G
    SE -- "wrapped by" --> PZ
    PY -- "validates" --> SE
    BP -- "uses" --> PC
```
Sources: [pyproject.toml:1-21](), [pyproject.toml:50-100]()

## Testing and Quality Assurance

SUMO-RL uses `pytest` for its testing suite. The CI/CD pipeline on GitHub Actions automatically executes tests across multiple Python versions (3.9 to 3.12) on every push and pull request to the `main` branch [.github/workflows/linux-test.yml:1-14]().

Key testing components:
- **Gymnasium Validation**: Ensuring the single-agent environment adheres to standard APIs.
- **PettingZoo Validation**: Validating multi-agent AEC and Parallel interfaces.

For details on running specific tests and the CI configuration, see **[Testing](#7.2)**.

Sources: [.github/workflows/linux-test.yml:1-14](), [pyproject.toml:30]()

## Documentation System

The documentation is managed via Sphinx and MkDocs, with the source files primarily located in the `docs/` directory. The project uses a dedicated GitHub Action to build and deploy documentation to GitHub Pages.

For instructions on building docs locally and understanding the configuration in `docs/conf.py`, see **[Documentation System](#7.3)**.

Sources: [pyproject.toml:35](), [.github/workflows/linux-test.yml]()

## Contributing Guidelines

Contributions must adhere to the project's code quality standards. SUMO-RL uses several tools to maintain consistency:
- **Formatting**: `black` with a line length of 127 [pyproject.toml:52-53]().
- **Import Sorting**: `isort` configured to match `black` [pyproject.toml:57-59]().
- **Type Checking**: `pyright` configured for strictness in `sumo_rl/**` and `tests/**` [pyproject.toml:66-67]().

### Contribution Workflow
1. Fork the repository and create a feature branch.
2. Ensure `pre-commit` hooks are installed to run linters automatically.
3. Verify changes with `pytest`.
4. Submit a Pull Request.

For a full breakdown of the license (MIT), citation requirements, and publishing workflow, see **[Contributing](#7.4)**.

Sources: [pyproject.toml:52-100](), [pyproject.toml:11]()

---

