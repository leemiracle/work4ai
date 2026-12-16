<!-- source: DeepWiki mcp.deepwiki.com · repo autogluon/autogluon · page 6 Development and Contribution · fetched 2026-11-19 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflow_scripts/run_benchmark.sh](.github/workflow_scripts/run_benchmark.sh)
- [.github/workflow_scripts/version_diff.sh](.github/workflow_scripts/version_diff.sh)
- [.github/workflows/benchmark-command.yml](.github/workflows/benchmark-command.yml)
- [.github/workflows/benchmark_master.yml](.github/workflows/benchmark_master.yml)
- [.github/workflows/continuous_integration.yml](.github/workflows/continuous_integration.yml)
- [.github/workflows/continuous_integration_multigpu.yaml](.github/workflows/continuous_integration_multigpu.yaml)
- [.github/workflows/platform_tests-command.yml](.github/workflows/platform_tests-command.yml)
- [.github/workflows/pypi_release.yml](.github/workflows/pypi_release.yml)
- [.github/workflows/pythonpublish.yml](.github/workflows/pythonpublish.yml)
- [.github/workflows/pythonpublish_testpypi.yml](.github/workflows/pythonpublish_testpypi.yml)
- [.github/workflows/slash_command_dispatch.yml](.github/workflows/slash_command_dispatch.yml)
- [CI/bench/evaluate.py](CI/bench/evaluate.py)
- [CI/bench/generate_amlb_user_dir.sh](CI/bench/generate_amlb_user_dir.sh)
- [CI/bench/generate_bench_config.sh](CI/bench/generate_bench_config.sh)
- [CI/bench/generate_framework.py](CI/bench/generate_framework.py)
- [CI/bench/multimodal/custom_user_dir/multimodal_constraints.yaml](CI/bench/multimodal/custom_user_dir/multimodal_constraints.yaml)
- [CI/bench/multimodal/custom_user_dir/multimodal_frameworks_template.yaml](CI/bench/multimodal/custom_user_dir/multimodal_frameworks_template.yaml)
- [CI/bench/tabular/amlb_user_dir/benchmarks/tabular_full.yaml](CI/bench/tabular/amlb_user_dir/benchmarks/tabular_full.yaml)
- [CI/bench/tabular/amlb_user_dir/benchmarks/tabular_small.yaml](CI/bench/tabular/amlb_user_dir/benchmarks/tabular_small.yaml)
- [CI/bench/tabular/amlb_user_dir/benchmarks/tabular_test.yaml](CI/bench/tabular/amlb_user_dir/benchmarks/tabular_test.yaml)
- [CI/bench/timeseries/amlb_user_dir/frameworks_template.yaml](CI/bench/timeseries/amlb_user_dir/frameworks_template.yaml)
- [autogluon/setup.py](autogluon/setup.py)
- [common/src/autogluon/common/utils/try_import.py](common/src/autogluon/common/utils/try_import.py)
- [core/setup.py](core/setup.py)
- [core/src/autogluon/core/_setup_utils.py](core/src/autogluon/core/_setup_utils.py)
- [features/setup.py](features/setup.py)
- [multimodal/setup.py](multimodal/setup.py)
- [pyproject.toml](pyproject.toml)
- [tabular/setup.py](tabular/setup.py)

</details>



This document provides comprehensive guidance for developers contributing to the AutoGluon project. It covers development environment setup, code contribution workflows, testing procedures, and project-specific standards. This page focuses on the practical aspects of contributing code, reporting issues, and following project conventions.

For detailed information about the CI/CD pipeline and automated testing infrastructure, see [CI/CD and Testing Infrastructure](#7.1). For package structure and build system details, see [Package Management and Build System](#7.2).

## Overview and Getting Started

AutoGluon welcomes contributions ranging from bug fixes to new features and model implementations. The project maintains high standards for code quality, cross-platform compatibility, and comprehensive testing.

### Development Environment Requirements

The development environment requires specific Python versions and follows a modular installation approach:

- **Python Versions**: 3.9, 3.10, 3.11, or 3.12
- **Primary Platform**: Linux (recommended for development)
- **Cross-Platform Support**: Windows and MacOS supported
- **Installation Method**: Source installation via development setup

**Development Workflow Overview**

```mermaid
graph TD
    subgraph "Developer Setup"
        DEV["Developer"] --> FORK["Fork Repository"]
        FORK --> CLONE["Clone to Local"]
        CLONE --> VENV["Create virtualenv"]
        VENV --> INSTALL["Install from Source"]
    end
    
    subgraph "Code Development"
        INSTALL --> MODIFY["Modify Source Code"]
        MODIFY --> STYLE["Run Style Checks"]
        STYLE --> TEST["Run Unit Tests"]
        TEST --> COMMIT["Commit Changes"]
    end
    
    subgraph "Contribution Process"
        COMMIT --> PR["Create Pull Request"]
        PR --> CI["Automated CI/CD"]
        CI --> REVIEW["Code Review"]
        REVIEW --> MERGE["Merge to master"]
    end
    
    subgraph "Quality Gates"
        STYLE --> RUFF["ruff format/check"]
        CI --> PLATFORM["Platform Tests"]
        CI --> BENCHMARK["Benchmarking"]
        PLATFORM --> BATCH["AWS Batch Jobs"]
        BENCHMARK --> BATCH
    end

    RUFF --> PR
    BATCH --> REVIEW
```

Sources: [CONTRIBUTING.md:1-158]()

## Code Contribution Workflow

### Repository Structure and Branching

Contributors work against the `master` branch and follow a standard GitHub fork-and-pull-request workflow. The modular structure requires understanding of package dependencies.

**Module Contribution Flow**

```mermaid
graph TB
    subgraph "AutoGluon Modules"
        COMMON["autogluon.common"] --> CORE["autogluon.core"]
        COMMON --> FEATURES["autogluon.features"]
        CORE --> TABULAR["autogluon.tabular"]
        CORE --> MULTIMODAL["autogluon.multimodal"]
        CORE --> TIMESERIES["autogluon.timeseries"]
        FEATURES --> TABULAR
        COMMON --> EDA["autogluon.eda"]
    end
    
    subgraph "Development Areas"
        MODELS["Model Contributions"] --> TABULAR
        MODELS --> MULTIMODAL
        MODELS --> TIMESERIES
        
        FEATURES_DEV["Feature Engineering"] --> FEATURES
        CORE_DEV["Core Infrastructure"] --> CORE
        UTILS["Utilities & Tools"] --> COMMON
    end
    
    subgraph "Testing Requirements"
        TABULAR --> TAB_TESTS["tabular/tests"]
        MULTIMODAL --> MM_TESTS["multimodal/tests"]
        TIMESERIES --> TS_TESTS["timeseries/tests"]
        CORE --> CORE_TESTS["core/tests"]
        FEATURES --> FEAT_TESTS["features/tests"]
        COMMON --> COMMON_TESTS["common/tests"]
    end
    
    subgraph "Style Enforcement"
        TIMESERIES --> RUFF_TS["ruff format timeseries"]
        COMMON --> RUFF_COMMON["ruff format common"]
        FEATURES --> RUFF_FEAT["ruff format features"]
    end
```

Sources: [CONTRIBUTING.md:27-41](), [CONTRIBUTING.md:56-65]()

### Pull Request Process

The contribution process follows these specific steps:

1. **Pre-contribution Checks**:
   - Work against latest `master` branch
   - Check existing open and recently merged pull requests
   - Open issue for significant work discussion

2. **Code Modification Guidelines**:
   - Focus on specific changes without unnecessary reformatting
   - Maintain cross-platform compatibility
   - Avoid introducing additional dependencies

3. **Quality Assurance**:
   - Follow PEP8 style guidelines
   - Run style checks using `ruff`
   - Add unit tests for new functionality
   - Update affected documentation and examples

Sources: [CONTRIBUTING.md:24-41](), [CONTRIBUTING.md:43-109]()

## Code Standards and Style Guidelines

### Style Enforcement

The project uses `ruff` for code formatting and import organization. Style checks are enforced selectively across modules:

```bash
# Check formatting and import order (safe to run)
for dir in "timeseries" "common" "features"; do
  ruff format --diff $dir
  ruff check --select I $dir
done

# Apply formatting changes
for dir in "timeseries" "common" "features"; do
  ruff format $dir
  ruff check --fix --select I $dir
done
```

### Dependency Management

The project actively works to reduce external dependencies:

- **Lazy Imports**: Use [`try_import.py`](common/src/autogluon/common/utils/try_import.py) for optional dependencies
- **Minimal Dependencies**: Avoid introducing new 3rd party packages except for model contributions
- **Cross-Platform Compatibility**: Ensure changes work across Linux, Windows, and MacOS

Sources: [CONTRIBUTING.md:48-52](), [CONTRIBUTING.md:67-89]()

## Testing Infrastructure

### Unit Testing Strategy

Testing follows a fast-execution principle with specific requirements:

- **Quick Execution**: Train models on small data subsamples
- **Low Resource Usage**: Use minimal training iterations and time limits
- **Modular Testing**: Test specific components in isolation

```bash
# Run specific test
python3 -m pytest path_to_file::test_mytest

# Run all tests in file
python3 -m pytest path_to_file

# Run module test suites (time-intensive)
pytest common/tests
pytest core/tests
pytest features/tests
pytest tabular/tests
pytest multimodal/tests
pytest timeseries/tests
```

### Development Testing Approach

Instead of running full test suites locally, contributors typically:

1. Test changes using modified [`examples/`](examples/) scripts
2. Verify tutorial notebooks still function
3. Test on multiple datasets to ensure accuracy preservation
4. Submit pull requests for automated CI testing

Sources: [CONTRIBUTING.md:56-66](), [CONTRIBUTING.md:91-103]()

## Issue Reporting and Feature Requests

### Bug Reporting Requirements

When filing issues, include comprehensive information:

- **Reproducible Test Case**: Clear steps to reproduce the issue
- **Version Information**: AutoGluon version, PyTorch version
- **Environment Details**: OS, deployment configuration, modifications
- **Fresh Environment**: Ideally reproduce in clean virtualenv

### Feature Request Process

For significant new features:

1. **Discussion Required**: Open issue before implementation
2. **Design Alignment**: Must fit overall philosophy and user interests
3. **Maintenance Consideration**: Evaluate ongoing maintenance overhead

Sources: [CONTRIBUTING.md:10-23](), [CONTRIBUTING.md:29]()

## Model Contributions

### Tabular Model Contributions

New tabular models have stringent acceptance criteria:

**Model Contribution Process**

```mermaid
graph TD
    subgraph "Contribution Requirements"
        TUTORIAL["Custom Model Tutorial"] --> BASE["AbstractModel Base"]
        BASE --> IMPLEMENTATION["Model Implementation"]
        IMPLEMENTATION --> TESTS["Unit Tests"]
    end
    
    subgraph "Evaluation Process"
        TESTS --> REVIEW["Developer Review"]
        REVIEW --> BENCHMARK["Extensive Benchmarking"]
        BENCHMARK --> MANUAL["Manual Evaluation"]
        MANUAL --> INTERPRETATION["Result Interpretation"]
    end
    
    subgraph "Acceptance Criteria"
        INTERPRETATION --> VALUE["Substantial Value Add"]
        VALUE --> MAINTENANCE["Maintenance Burden Assessment"]
        MAINTENANCE --> DECISION["Acceptance Decision"]
    end
    
    subgraph "Timeline Expectations"
        DECISION --> MONTHS["Months of Review"]
        MONTHS --> POSSIBLE["Possible Rejection"]
        POSSIBLE --> AUTOMATION["Future Automation (2025)"]
    end
```

**Key Requirements**:
- **High Bar**: Very high acceptance threshold
- **Value Demonstration**: Substantial improvement over existing models
- **Maintenance Impact**: Consider long-term support burden
- **Benchmarking**: Extensive automated and manual testing
- **Timeline**: Often months before potential merger

Sources: [CONTRIBUTING.md:113-122]()

## Maintainer-Specific Operations

### Platform Testing

For repository maintainers with write access:

**Platform Test Trigger Process**:
1. Ensure PR branch originates from `autogluon/autogluon` repository
2. Comment `/platform_tests` on pull request
3. Tests run across Linux, MacOS, Windows for all Python versions

### Automated Benchmarking

Maintainers can trigger computational benchmarking:

```bash
# Tabular benchmarking
/benchmark module=tabular preset=tabular_best benchmark=tabular_full time_limit=1h

# Multimodal benchmarking  
/benchmark module=multimodal preset=multimodal_best benchmark=automm-image time_limit=g4_12x
```

**Usage Guidelines**:
- Only for performance-impacting changes
- Computationally intensive operations
- Requires careful justification

Sources: [CONTRIBUTING.md:137-152]()

## Security and Licensing

### Security Vulnerability Reporting

Security issues require special handling:

- **Private Reporting**: Use [AWS vulnerability reporting page](http://aws.amazon.com/security/vulnerability-reporting/)
- **No Public Issues**: Do not create public GitHub issues for security vulnerabilities
- **Direct Contact**: Contact `opensource-codeofconduct@amazon.com` for questions

### Licensing Requirements

- **License**: Apache 2.0 license applies to all contributions
- **CLA**: Contributor License Agreement may be required for larger changes
- **Confirmation**: Contributors must confirm licensing compliance

Sources: [CONTRIBUTING.md:129-131](), [CONTRIBUTING.md:153-158]()

## Documentation and Examples

### Documentation Updates

Code changes require corresponding documentation updates:

- **Existing Documentation**: Update affected tutorials and examples
- **New Features**: Add comprehensive documentation
- **Tutorial Contributions**: Create Jupyter notebooks (`.ipynb`) in [`docs/tutorials/`](docs/tutorials/)
- **Example Scripts**: Modify [`examples/`](examples/) for testing

### Documentation Build System

The documentation system uses specific dependencies and build tools:

```yaml
# Documentation dependencies
dependencies:
  - python=3.10
  - pip
  - pip:
    - ruff
    - sphinx
    - furo
    - myst_parser
    - myst-nb
    - sphinx-material
    - sphinx-togglebutton
    - sphinx-copybutton
    - sphinx-design
    - sphinx-inline-tabs
    - sphinxcontrib-googleanalytics
```

Sources: [CONTRIBUTING.md:104-107](), [docs/build.yml:1-16]()

---

