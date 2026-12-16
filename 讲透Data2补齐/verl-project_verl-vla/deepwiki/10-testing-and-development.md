<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-vla · page 10 Testing and Development · fetched 2026-11-22 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/issue/SKILL.md](.agents/skills/issue/SKILL.md)
- [.agents/skills/issue/agents/openai.yaml](.agents/skills/issue/agents/openai.yaml)
- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/sanity.yml](.github/workflows/sanity.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [pyproject.toml](pyproject.toml)
- [scripts/compile_tracked_python.py](scripts/compile_tracked_python.py)
- [tests/special_sanity/check_wheel.py](tests/special_sanity/check_wheel.py)
- [tests/special_sanity/test_config_docs.py](tests/special_sanity/test_config_docs.py)
- [tests/workers/rollout/test_weight_sync.py](tests/workers/rollout/test_weight_sync.py)

</details>



This page provides a high-level overview of the testing infrastructure, continuous integration (CI) workflows, and contribution guidelines for the `verl-vla` codebase. The project emphasizes a robust sanity-checking layer to ensure that distributed components, configuration hierarchies, and model adapters remain compatible as the framework evolves.

For detailed implementation details and troubleshooting guides, see the following child pages:
- **[Test Infrastructure](#10.1)**: Deep dive into the test suite organization, specific sanity check scripts, and local execution instructions.
- **[Troubleshooting](#10.2)**: Solutions for common environment, rendering, and Ray-related execution issues.

## Test Suite Overview

The `verl-vla` test suite is organized to validate both the core logic and the integrity of the packaged distribution. Tests are primarily located in the `tests/` directory [pyproject.toml:112-115]().

### Sanity Checks
A critical component of the development workflow is the `special_sanity` suite. These tests validate project-wide invariants that standard unit tests might miss:
- **Wheel Integrity**: `check_wheel.py` ensures that all necessary YAML configurations and entry points are correctly packaged in the distribution [tests/special_sanity/check_wheel.py:20-41]().
- **Configuration Documentation**: `test_config_docs.py` validates the format of Hydra YAML files, ensuring every key has a preceding comment and appropriate spacing [tests/special_sanity/test_config_docs.py:21-46]().
- **Structure Validation**: `validate_structure.py` ensures the alignment between source code and test files [.pre-commit-config.yaml:33-37]().
- **License Compliance**: `check_license.py` verifies that the Apache-2.0 headers are present in all source files [.pre-commit-config.yaml:27-31]().

### Component Testing
Beyond sanity checks, the suite covers functional aspects of the system:
- **Worker Logic**: Tests for weight synchronization and worker lifecycle. For example, `test_weight_sync.py` validates that `HFRollout` correctly loads matching tensors while skipping unmatched ones during async weight updates [tests/workers/rollout/test_weight_sync.py:30-49]().
- **Environment Wrappers**: Validation of simulator interfaces and observation/action spaces.

**Sources:** [pyproject.toml:112-115](), [tests/special_sanity/check_wheel.py:20-41](), [.pre-commit-config.yaml:27-44](), [tests/workers/rollout/test_weight_sync.py:30-49](), [tests/special_sanity/test_config_docs.py:21-46]().

## CI/CD Workflows

The project utilizes GitHub Actions to automate validation for every push and pull request to the `main` branch [.github/workflows/sanity.yml:3-9]().

### Workflow Pipeline
The primary `sanity` workflow performs the following steps:
1.  **Environment Setup**: Installs Python 3.10 and core dependencies [.github/workflows/sanity.yml:33-42]().
2.  **Sanity Suite**: Executes `pytest` on the `tests/special_sanity` directory [.github/workflows/sanity.yml:44-45]().
3.  **Distribution Check**: Builds the source and wheel distributions, verifying them with `twine` [.github/workflows/sanity.yml:47-50]().
4.  **Install Smoke Test**: Installs the generated wheel in a clean environment and runs `check_wheel.py` to ensure runtime readiness [.github/workflows/sanity.yml:52-58]().

### Pre-commit Hooks
Developers are required to use `pre-commit` to catch issues locally. The project configures `ruff` for linting and formatting, `mypy` for type checking, and custom scripts for commit message validation and Python compilation [.pre-commit-config.yaml:6-50]().

### Code-to-CI Relationship
The following diagram illustrates how local development entities trigger specific CI validation steps.

**CI Validation Mapping**
```mermaid
graph TD
    subgraph "Local Development"
        A["src/verl_vla/**/*.py"] -- "lint/format" --> B["ruff"]
        C["src/verl_vla/workflows/config/*.yaml"] -- "doc check" --> D["test_config_docs.py"]
        E["Commit Message"] -- "regex check" --> F["check_commit_message.py"]
        G["py_compile"] -- "syntax check" --> H["compile_tracked_python.py"]
    end

    subgraph "GitHub Actions (sanity.yml)"
        I["pyproject.toml"] -- "build" --> J["python -m build"]
        J -- "validate" --> K["check_wheel.py"]
        A -- "test" --> L["pytest tests/special_sanity"]
    end

    B & D & F & H --> M["Pre-commit Success"]
    K & L --> N["CI Pass"]
```
**Sources:** [.github/workflows/sanity.yml:1-58](), [.pre-commit-config.yaml:1-50](), [scripts/compile_tracked_python.py:20-29]().

## Contribution Guidelines

Contributions are managed through Pull Requests with strict naming and formatting conventions to maintain a clean project history.

### Commit Message Convention
Commit titles must follow the `[module] type: description` format [CONTRIBUTING.md:5-11]().
- **Modules**: `trainer`, `rollout`, `worker`, `env`, `model`, `data`, `teleop`, `recorder`, `entrypoints`, `cfg`, etc. [CONTRIBUTING.md:31-34]().
- **Types**: `feat`, `fix`, `refactor`, `chore`, `test` [CONTRIBUTING.md:21-28]().
- **Breaking Changes**: Must be prefixed with `[BREAKING]` [CONTRIBUTING.md:43-43]().

### Development Workflow
1.  **Issue First**: Search for existing issues or file a new bug report/feature request before starting work. Bug reports should include environment details and reproduction steps [CONTRIBUTING.md:56-67]().
2.  **Local Validation**: Run `pre-commit run --all-files` and add relevant tests [CONTRIBUTING.md:91-92]().
3.  **PR Template**: Complete all sections of the PR template, documenting any user-visible changes to the CLI or Hydra configurations [CONTRIBUTING.md:87-96]().

**Sources:** [CONTRIBUTING.md:5-96](), [.github/ISSUE_TEMPLATE/bug-report.yml:10-65]().

## Tooling and Environment

The project uses `setuptools` with a `src/` layout [pyproject.toml:120-135]().

### CLI Entrypoints
The framework exposes several CLI commands defined in `pyproject.toml` that serve as the primary interface for developers:

| Command | Module Path |
| :--- | :--- |
| `vvla-teleop` | `verl_vla.entrypoints.teleop:main` [pyproject.toml:35]() |
| `vvla-record` | `verl_vla.entrypoints.record:main` [pyproject.toml:33]() |
| `vvla-train-sft` | `verl_vla.entrypoints.train.sft:main` [pyproject.toml:39]() |
| `vvla-train-sac` | `verl_vla.entrypoints.train.sac:main` [pyproject.toml:38]() |
| `vvla-train-fpo` | `verl_vla.entrypoints.train.fpo:main` [pyproject.toml:37]() |
| `vvla-train-recap` | `verl_vla.entrypoints.train.recap:main` [pyproject.toml:36]() |

**Entrypoint Execution Flow**
```mermaid
graph LR
    subgraph "User Space"
        CLI["vvla-train-fpo"]
    end

    subgraph "Code Entity Space"
        Entry["verl_vla.entrypoints.train.fpo:main"]
        Config["verl_vla.workflows.config.train.fpo.yaml"]
        Trainer["verl_vla.trainers.fpo_trainer:FPORayTrainer"]
    end

    CLI --> Entry
    Entry -- "loads" --> Config
    Entry -- "instantiates" --> Trainer
```

**Sources:** [pyproject.toml:30-41](), [tests/special_sanity/check_wheel.py:32-41]().

---

