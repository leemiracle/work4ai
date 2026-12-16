<!-- source: DeepWiki mcp.deepwiki.com · repo alex-petrenko/sample-factory · page 10 Development · fetched 2026-11-13 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cover-ci.yml](.github/workflows/cover-ci.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/test-ci.yml](.github/workflows/test-ci.yml)
- [.gitignore](.gitignore)
- [docs/07-advanced-topics/profiling.md](docs/07-advanced-topics/profiling.md)
- [docs/09-environment-integrations/isaacgym.md](docs/09-environment-integrations/isaacgym.md)
- [docs/cfg-params.sh](docs/cfg-params.sh)
- [sf_examples/isaacgym_examples/train_isaacgym.py](sf_examples/isaacgym_examples/train_isaacgym.py)
- [tests/algo/test_model.py](tests/algo/test_model.py)
- [tests/envs/pettingzoo/test_pettingzoo.py](tests/envs/pettingzoo/test_pettingzoo.py)

</details>



This page provides comprehensive information for developers contributing to Sample Factory, including the development workflow, testing framework, CI/CD pipeline, and code quality standards. It covers the technical infrastructure that ensures code quality and maintainability.

For information about using Sample Factory's APIs, see [API Reference](#9). For details about contributing environments or models, see [Custom Environments](#5.3) and [Custom Models](#8.2).

## Development Workflow Overview

Sample Factory follows a standard GitHub-based development workflow with automated testing, code quality checks, and documentation generation. The project supports multiple Python versions and platforms through comprehensive CI/CD pipelines.

```mermaid
graph TD
    DEV["Developer"] --> BRANCH["Create Feature Branch"]
    BRANCH --> CODE["Write Code + Tests"]
    CODE --> COMMIT["Commit Changes"]
    COMMIT --> PUSH["Push to GitHub"]
    
    PUSH --> PR["Create Pull Request"]
    PR --> CI_TRIGGER["Trigger CI Workflows"]
    
    CI_TRIGGER --> TEST_CI["test-ci.yml<br/>Multi-platform Testing"]
    CI_TRIGGER --> COVER_CI["cover-ci.yml<br/>Coverage Analysis"] 
    CI_TRIGGER --> QUALITY["Code Quality Checks"]
    
    TEST_CI --> PYTEST["pytest Execution<br/>Python 3.9, 3.10, 3.11"]
    COVER_CI --> CODECOV["codecov Upload<br/>Coverage Reports"]
    QUALITY --> BLACK["black Formatting"]
    QUALITY --> ISORT["isort Import Sorting"]
    QUALITY --> FLAKE8["flake8 Linting"]
    
    PYTEST --> RESULTS["Test Results"]
    CODECOV --> RESULTS
    BLACK --> RESULTS
    ISORT --> RESULTS
    FLAKE8 --> RESULTS
    
    RESULTS --> REVIEW["Code Review"]
    REVIEW --> MERGE["Merge to master"]
    
    MERGE --> DOCS_CI["docs.yml<br/>Auto-deploy Documentation"]
    DOCS_CI --> MKDOCS["mkdocs gh-deploy"]
```

Sources: [.github/workflows/test-ci.yml:1-93](), [.github/workflows/cover-ci.yml:1-47](), [.github/workflows/docs.yml:1-27]()

## CI/CD Pipeline Architecture

The project uses three main GitHub Actions workflows for continuous integration and deployment:

### Testing Pipeline

```mermaid
graph TB
    TRIGGER["Push/PR Trigger"] --> MATRIX["Test Matrix Strategy"]
    
    MATRIX --> UBUNTU["ubuntu-latest<br/>Python 3.9, 3.10, 3.11"]
    MATRIX --> MACOS["macos-latest<br/>Python 3.9, 3.10, 3.11"]
    
    UBUNTU --> SETUP_U["Setup Environment<br/>conda + pip install"]
    MACOS --> SETUP_M["Setup Environment<br/>miniconda + dependencies"]
    
    SETUP_U --> DEPS_U["Install Dependencies<br/>atari, mujoco, envpool, pettingzoo, onnx"]
    SETUP_M --> DEPS_M["Install Dependencies<br/>atari, mujoco, pettingzoo, onnx"]
    
    DEPS_U --> PRECHECK["Pre-check Tests<br/>test_precheck.py + test_pbt.py"]
    DEPS_M --> PRECHECK
    
    PRECHECK --> MAIN_TESTS["Main Test Suite<br/>pytest -s -k 'not torch_tensor_share'"]
    
    subgraph "Coverage Pipeline"
        COV_TRIGGER["Push to master"] --> COV_SETUP["Ubuntu + Python 3.9"]
        COV_SETUP --> COV_DEPS["Install pytest-cov"]
        COV_DEPS --> COV_RUN["pytest --cov=./ --cov-config=./.core-coveragerc"]
        COV_RUN --> CODECOV_UPLOAD["Upload to codecov"]
    end
```

Sources: [.github/workflows/test-ci.yml:14-48](), [.github/workflows/test-ci.yml:50-92](), [.github/workflows/cover-ci.yml:12-46]()

### Documentation Pipeline

```mermaid
graph LR
    MASTER_PUSH["Push to master"] --> DOC_SETUP["Setup Python 3.9<br/>Ubuntu Environment"]
    
    DOC_SETUP --> INSTALL_DEPS["Install Documentation Dependencies"]
    INSTALL_DEPS --> MKDOCS_MAT["mkdocs-material"]
    INSTALL_DEPS --> MKDOCS_MIN["mkdocs-minify-plugin"]
    INSTALL_DEPS --> MKDOCS_RED["mkdocs-redirects"]
    INSTALL_DEPS --> MKDOCS_GIT["mkdocs-git-*-plugins"]
    
    MKDOCS_MAT --> SF_INSTALL["pip install -e ."]
    MKDOCS_MIN --> SF_INSTALL
    MKDOCS_RED --> SF_INSTALL
    MKDOCS_GIT --> SF_INSTALL
    
    SF_INSTALL --> CFG_GEN["Generate Config Docs<br/>bash ./docs/cfg-params.sh"]
    CFG_GEN --> DEPLOY["mkdocs gh-deploy --force"]
```

Sources: [.github/workflows/docs.yml:8-26](), [docs/cfg-params.sh:1-17]()

## Testing Framework

Sample Factory uses a comprehensive testing framework built on `pytest` with support for multiple environment types and testing scenarios.

### Test Structure and Components

```mermaid
graph TB
    TESTS["tests/"] --> ALGO["algo/<br/>Algorithm Tests"]
    TESTS --> ENVS["envs/<br/>Environment Tests"]
    TESTS --> UTILS["*_utils.py<br/>Testing Utilities"]
    
    ALGO --> TEST_PBT["test_pbt.py<br/>Population Based Training"]
    ALGO --> TEST_MODEL["test_model.py<br/>Neural Network Models"]
    
    ENVS --> PETTINGZOO["pettingzoo/<br/>Multi-agent Environments"]
    ENVS --> OTHER_ENVS["Other Environment Types"]
    
    PETTINGZOO --> TEST_PETTINGZOO["test_pettingzoo.py<br/>TestPettingZooEnv Class"]
    
    UTILS --> EVAL_UTILS["eval_env_performance()<br/>Performance Testing"]
    UTILS --> EXPORT_UTILS["check_export_onnx()<br/>ONNX Export Testing"]
    UTILS --> CLEAN_UTILS["clean_test_dir()<br/>Directory Management"]
    
    subgraph "Test Execution Flow"
        REGISTER["register_custom_components()"] --> MAKE_ENV["make_env() Functions"]
        MAKE_ENV --> RUN_TEST["_run_test_env() Methods"]
        RUN_TEST --> ASSERTIONS["Assert Success + Cleanup"]
    end
```

Sources: [tests/envs/pettingzoo/test_pettingzoo.py:16-77](), [tests/algo/test_model.py:12-59](), [tests/export_onnx_utils.py](), [tests/utils.py]()

### Test Configuration and Parameterization

The testing framework supports parameterized testing for different configurations:

| Test Parameter | Values | Purpose |
|---|---|---|
| `batched_sampling` | `[False, True]` | Test both sampling modes |
| `python-version` | `['3.9', '3.10', '3.11']` | Multi-version compatibility |
| `os` | `['ubuntu-latest', 'macos-latest']` | Cross-platform support |
| `serial_mode` | `[True, False]` | Single vs multi-process |
| `async_rl` | `[True, False]` | Synchronous vs asynchronous RL |

Sources: [tests/envs/pettingzoo/test_pettingzoo.py:74-76](), [.github/workflows/test-ci.yml:16-20]()

## Code Quality Standards

Sample Factory enforces code quality through automated tools and standards:

### Formatting and Linting Tools

```mermaid
graph LR
    CODE["Source Code"] --> BLACK["black<br/>Code Formatting"]
    CODE --> ISORT["isort<br/>Import Sorting"]
    CODE --> FLAKE8["flake8<br/>Style Linting"]
    
    BLACK --> FORMATTED["Consistently Formatted Code"]
    ISORT --> ORGANIZED["Organized Imports"] 
    FLAKE8 --> COMPLIANT["Style Compliant Code"]
    
    FORMATTED --> QUALITY_CHECK["Quality Gate"]
    ORGANIZED --> QUALITY_CHECK
    COMPLIANT --> QUALITY_CHECK
    
    QUALITY_CHECK --> PASS["✓ Pass CI"]
    QUALITY_CHECK --> FAIL["✗ Block Merge"]
```

### Git Ignore Configuration

The project maintains a comprehensive `.gitignore` file covering:

- Python artifacts: `__pycache__/`, `*.pyc`, `*.egg-info/`
- Build artifacts: `build/`, `dist/`, `wheels/`
- IDE files: `.idea/`, `.vscode/`, `.DS_Store`
- Environment files: `venv/`, `.env`
- Training outputs: `train_dir/`, `wandb/`
- Documentation: `/site`
- Coverage reports: `.coverage`, `htmlcov/`

Sources: [.gitignore:1-147]()

## Documentation Generation

Sample Factory uses an automated documentation system that generates comprehensive parameter references:

### Parameter Documentation Pipeline

```mermaid
graph TD
    SCRIPT["docs/cfg-params.sh"] --> TEMPLATE["Generate Template Header"]
    TEMPLATE --> HELP_CMD["python -m sf_examples.train_gym_env --env=CartPole-v1 --help"]
    HELP_CMD --> CAPTURE["Capture Help Output"]
    CAPTURE --> APPEND["Append to docs/02-configuration/cfg-params.md"]
    APPEND --> MKDOCS["MkDocs Processing"]
    MKDOCS --> DEPLOY["GitHub Pages Deployment"]
```

The script generates a comprehensive parameter reference by:

1. Creating a markdown template with explanatory text
2. Running a Sample Factory training script with `--help` flag
3. Capturing the complete parameter documentation
4. Formatting it as a code block in the documentation

Sources: [docs/cfg-params.sh:1-17](), [.github/workflows/docs.yml:23-24]()

### MkDocs Configuration

The documentation system uses several MkDocs plugins:

- `mkdocs-material`: Material design theme
- `mkdocs-minify-plugin`: Asset minification
- `mkdocs-redirects`: URL redirection management
- `mkdocs-git-*-plugin`: Git integration for revision dates and authorship

Sources: [.github/workflows/docs.yml:15-21]()

## Development Environment Setup

To set up a development environment for contributing to Sample Factory:

1. **Clone and Install**: Install Sample Factory with development dependencies
2. **Environment Setup**: Use conda for environment management with Python 3.9-3.11
3. **Quality Tools**: Install and configure code quality tools (`black`, `isort`, `flake8`)
4. **Testing**: Run the test suite to verify setup: `pytest -s`
5. **Documentation**: Install MkDocs dependencies for local documentation development

The CI pipeline configuration in [.github/workflows/test-ci.yml:32-38]() shows the exact setup commands used in automated testing.

Sources: [.github/workflows/test-ci.yml:32-38](), [.github/workflows/docs.yml:14-22]()

---

