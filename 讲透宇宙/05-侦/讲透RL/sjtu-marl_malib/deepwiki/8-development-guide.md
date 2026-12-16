<!-- source: DeepWiki mcp.deepwiki.com · repo sjtu-marl/malib · page 8 Development Guide · fetched 2026-11-13 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [install.sh](install.sh)

</details>



## Purpose and Scope

This guide provides essential information for developers who want to contribute to MALib, including setting up a development environment, understanding code standards, and working with the development workflow. This page covers the overall development process and project structure.

For detailed instructions on submitting contributions, see [Contributing](#8.1). For comprehensive information about the test infrastructure and CI/CD pipeline, see [Testing and CI](#8.2).

---

## Development Environment Setup

### Prerequisites

MALib requires the following prerequisites for development:

- **Operating System**: Linux (Ubuntu 18.04 or later)
- **Python Version**: 3.8 or above (3.8.14 recommended)
- **Package Manager**: [Conda](https://docs.conda.io/en/latest/miniconda.html) (strongly recommended)
- **Version Control**: Git

### Creating a Development Environment

The development setup differs from a standard user installation by including additional tools for testing, documentation building, and code quality checks.

**Step 1: Create and activate conda environment**

```bash
conda create -n malib-dev python==3.8 -y
conda activate malib-dev
```

**Step 2: Clone the repository**

```bash
git clone https://github.com/sjtu-marl/malib.git
cd malib
```

**Step 3: Install MALib in development mode**

```bash
# Install core dependencies
pip install -e .

# Install development dependencies (testing, linting, docs)
pip install -e .[dev]

# Install SMAC environment (optional but recommended)
pip install git+https://github.com/oxwhirl/smac.git

# Install Atari ROMs (if using Gym Atari environments)
AutoROM -y
```

The `-e` flag installs MALib in "editable" mode, meaning changes to the source code immediately affect the installed package without reinstallation.

**Step 4: Verify installation**

```bash
# Export Python path (if not using pip install -e)
export PYTHONPATH=./

# Run a quick example
python examples/run_gym.py
```

Sources: [README.md:18-27](), [README.md:52-62](), [.github/workflows/test.yml:29-35]()

---

## Code Standards and Formatting

### Code Formatter: Black

MALib uses [Black](https://black.readthedocs.io/) version 22.3.0 as the automatic code formatter. Black enforces a consistent code style across the entire codebase, eliminating debates about formatting.

**Installing Black:**

```bash
pip install black==22.3.0
```

**Checking code formatting:**

```bash
# Check if code matches Black's style (without modifying files)
black --check .

# Format all files in place
black .
```

The CI pipeline automatically checks all commits for Black compliance. Any pull request with formatting violations will fail the formatting check.

### Python Version Compatibility

- **Target Version**: Python 3.8+
- **CI Testing Version**: Python 3.8.14

Code should be written to maintain compatibility with Python 3.8 while taking advantage of modern Python features when appropriate.

### Import Organization

- Standard library imports first
- Third-party library imports second  
- Local application imports last
- Each group separated by a blank line
- Imports sorted alphabetically within each group

### Documentation Standards

- Public functions and classes should have docstrings
- Use [Google-style docstrings](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings)
- Document parameters, return values, and exceptions
- Include usage examples for complex APIs

Sources: [.github/workflows/test.yml:6-20]()

---

## Project Structure Overview

Understanding the organization of the MALib codebase is essential for effective development. The following diagram maps the logical components to their physical locations in the repository.

### Repository Structure Map

```mermaid
graph TB
    subgraph "malib/"
        RUNNER["malib/runner<br/>Run orchestration"]
        SCENARIOS["malib/scenarios/<br/>PSROScenario<br/>MARLScenario"]
        
        subgraph "malib/agent/"
            AGENT_MGR["agent_manager.py<br/>TrainingManager"]
            AGENT_IF["agent_interface.py<br/>AgentInterface"]
            INDEP["indepdent_agent.py<br/>IndependentAgent"]
        end
        
        subgraph "malib/rl/"
            RL_COMMON["common/<br/>Policy, Trainer"]
            DQN["dqn/"]
            PPO["ppo/"]
            MAPPO["mappo/"]
            OTHER_ALGOS["a2c/, coma/, maddpg/<br/>pg/, qmix/, sac/"]
        end
        
        subgraph "malib/rollout/"
            ROLLOUT_MGR["rollout_worker_manager.py"]
            ROLLOUT_WORKER["rollout_worker.py"]
            INF_WORKER["inference/"]
        end
        
        subgraph "malib/backend/"
            PARAM_SERVER["parameter_server.py<br/>ParameterServer"]
            DATASET["offline_dataset_server.py<br/>OfflineDataset"]
        end
        
        subgraph "malib/envs/"
            ENV_BASE["env.py<br/>Environment"]
            VECTOR["vector_env.py<br/>VectorEnv"]
            GYM_ENV["gym.py"]
            PZ_ENV["pettingzoo.py"]
            OS_ENV["open_spiel.py"]
            SMAC_ENV["sc2.py"]
        end
        
        subgraph "malib/utils/"
            DATA["data.py<br/>Batch, Episode"]
            LOGGING["logging.py"]
            TIMING["timing.py"]
            CONFIGS["configs/"]
        end
    end
    
    subgraph "examples/"
        PSRO_EX["run_psro.py"]
        GYM_EX["run_gym.py"]
        OTHER_EX["run_*.py"]
    end
    
    subgraph "tests/"
        TEST_AGENT["test_agent/"]
        TEST_ENV["test_env/"]
        TEST_RL["test_rl/"]
        TEST_ROLLOUT["test_rollout/"]
        TEST_BACKEND["test_backend/"]
    end
    
    subgraph "Root Files"
        README["README.md"]
        SETUP["setup.py"]
        INSTALL["install.sh"]
        MAKEFILE["Makefile"]
        CONTRIBUTING["CONTRIBUTING.md"]
    end
```

### Key Directory Descriptions

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `malib/runner/` | Orchestration and execution planning | `run.py` |
| `malib/scenarios/` | Scenario definitions (PSRO, MARL) | `psro_scenario.py`, `marl_scenario.py` |
| `malib/agent/` | Agent interfaces and training management | `agent_interface.py`, `agent_manager.py` |
| `malib/rl/` | Algorithm implementations | `dqn/`, `ppo/`, `mappo/`, etc. |
| `malib/rollout/` | Environment simulation and data collection | `rollout_worker_manager.py` |
| `malib/backend/` | Distributed backend services (Ray actors) | `parameter_server.py`, `offline_dataset_server.py` |
| `malib/envs/` | Environment integrations | `gym.py`, `pettingzoo.py`, `open_spiel.py` |
| `malib/utils/` | Utility functions and data structures | `data.py`, `logging.py` |
| `examples/` | Example scripts demonstrating usage | `run_psro.py`, `run_gym.py` |
| `tests/` | Test suite | `test_*` directories |

Sources: [README.md:40-48]()

---

## Local Development Workflow

The typical development workflow follows these stages: modify code, check formatting, run tests locally, build documentation, and commit changes.

### Development Workflow Diagram

```mermaid
graph LR
    START["Clone<br/>Repository"] --> BRANCH["Create<br/>Feature Branch"]
    BRANCH --> DEVELOP["Modify<br/>Code"]
    DEVELOP --> FORMAT["Check<br/>Black Formatting"]
    FORMAT --> |"Fails"| FIX_FORMAT["Run black ."]
    FIX_FORMAT --> FORMAT
    FORMAT --> |"Passes"| TEST["Run Tests<br/>Locally"]
    TEST --> |"Fails"| DEBUG["Debug and<br/>Fix Issues"]
    DEBUG --> TEST
    TEST --> |"Passes"| DOCS["Build Docs<br/>(if applicable)"]
    DOCS --> COMMIT["Commit<br/>Changes"]
    COMMIT --> PUSH["Push to<br/>Fork"]
    PUSH --> PR["Create<br/>Pull Request"]
    PR --> CI_CHECK["CI Pipeline<br/>Runs"]
    CI_CHECK --> |"Passes"| REVIEW["Code<br/>Review"]
    CI_CHECK --> |"Fails"| DEVELOP
    REVIEW --> |"Approved"| MERGE["Merge"]
    REVIEW --> |"Changes Requested"| DEVELOP
```

### Step-by-Step Workflow

**1. Create a feature branch**

```bash
git checkout -b feature/my-new-feature
```

**2. Make your code changes**

Edit files in the `malib/` directory or add new test cases in `tests/`.

**3. Check code formatting**

```bash
# Check if code is properly formatted
black --check .

# If check fails, auto-format the code
black .
```

**4. Run tests locally**

```bash
# Run all tests
make test

# Run tests with verbose output
make test-verbose

# Run specific test file
pytest tests/test_agent/test_agent_interface.py -v
```

**5. Build documentation (if you changed docs)**

```bash
# Compile documentation
make docs-compile

# Start local docs server at http://localhost:8000
make docs-view
```

**6. Commit and push**

```bash
git add .
git commit -m "Add feature: description of changes"
git push origin feature/my-new-feature
```

Sources: [README.md:66-78](), [.github/workflows/test.yml:15-20](), [.github/workflows/test.yml:36-37]()

---

## Continuous Integration Pipeline

MALib uses GitHub Actions for continuous integration. Every push and pull request triggers the CI pipeline, which validates code quality and functionality.

### CI Pipeline Stages

```mermaid
graph TB
    TRIGGER["Push/PR<br/>Trigger"] --> PARALLEL_START{" "}
    
    PARALLEL_START --> FORMAT_JOB["Formatting Job"]
    PARALLEL_START --> BUILD_JOB["Build & Test Job"]
    
    subgraph "Formatting Check"
        FORMAT_JOB --> SETUP_PY1["Setup Python 3.8"]
        SETUP_PY1 --> INSTALL_BLACK["Install<br/>black==22.3.0"]
        INSTALL_BLACK --> RUN_BLACK["Run<br/>black --check ."]
        RUN_BLACK --> FORMAT_RESULT{" "}
    end
    
    subgraph "Build and Test"
        BUILD_JOB --> SETUP_PY2["Setup Python 3.8"]
        SETUP_PY2 --> INSTALL_DEPS["Install<br/>Dependencies"]
        INSTALL_DEPS --> INSTALL_MALIB["pip install -e .<br/>pip install -e .[dev]"]
        INSTALL_MALIB --> INSTALL_SMAC["Install SMAC<br/>from GitHub"]
        INSTALL_SMAC --> AUTOROM["AutoROM -y"]
        AUTOROM --> RUN_TESTS["Run Tests<br/>make test-verbose"]
        RUN_TESTS --> UPLOAD_COV["Upload Coverage<br/>to Codecov"]
        UPLOAD_COV --> BUILD_RESULT{" "}
    end
    
    FORMAT_RESULT --> FINAL_CHECK{" "}
    BUILD_RESULT --> FINAL_CHECK
    
    FINAL_CHECK --> |"All Pass"| SUCCESS["CI Success<br/>✓"]
    FINAL_CHECK --> |"Any Fail"| FAILURE["CI Failure<br/>✗"]
```

### CI Configuration Details

The CI pipeline is defined in [.github/workflows/test.yml:1-44](). It consists of two parallel jobs:

**Formatting Job:**
- Checks code formatting with Black 22.3.0
- Fails if any file doesn't match Black's style
- Fast feedback on formatting issues

**Build Job:**
- Sets up Python 3.8.14 environment
- Installs MALib with development dependencies
- Installs SMAC from GitHub repository
- Runs AutoROM for Atari environment setup
- Executes full test suite with `make test-verbose`
- Uploads coverage reports to Codecov

### Ensuring CI Success

Before pushing code, verify locally that:

1. **Formatting passes**: `black --check .` returns no errors
2. **Tests pass**: `make test-verbose` completes successfully
3. **No new warnings**: Check test output for deprecation warnings
4. **Coverage maintained**: New code includes appropriate tests

If CI fails on your pull request, check the GitHub Actions logs for specific error messages and fix the issues locally before pushing again.

Sources: [.github/workflows/test.yml:1-44](), [README.md:10]()

---

## Building and Viewing Documentation

MALib uses Sphinx for documentation generation. The documentation source files are in the `docs/` directory, and compiled HTML output goes to `docs/_build/`.

### Building Documentation Locally

**Prerequisites:**

```bash
pip install -e .[dev]
```

This installs Sphinx and related documentation tools.

**Compile documentation:**

```bash
make docs-compile
```

This command runs Sphinx to generate HTML documentation from the source files.

**View documentation:**

```bash
make docs-view
```

This starts a local web server at `http://localhost:8000` where you can browse the compiled documentation.

### Documentation Workflow

1. **Edit documentation**: Modify files in `docs/` or add docstrings to code
2. **Compile**: Run `make docs-compile` to build HTML
3. **Check for errors**: Look for warnings in the build output
4. **View locally**: Run `make docs-view` and check rendered pages
5. **Iterate**: Fix any issues and rebuild

The online documentation at [https://malib.readthedocs.io](https://malib.readthedocs.io) is automatically built from the `main` branch.

Sources: [README.md:64-78]()

---

## Development Tools and Recommendations

### Recommended IDE Setup

**Visual Studio Code:**
- Install Python extension
- Configure Black as the formatter
- Set format on save in settings
- Install PyTest extension for test running

**PyCharm:**
- Configure Black as external tool
- Enable PyTest as test runner
- Set up remote interpreter for Ray cluster debugging

### Useful Development Commands

| Command | Purpose |
|---------|---------|
| `black .` | Format all code with Black |
| `black --check .` | Check formatting without changes |
| `make test` | Run test suite |
| `make test-verbose` | Run tests with detailed output |
| `pytest tests/test_agent/ -v` | Run specific test directory |
| `pytest -k "test_name" -v` | Run tests matching pattern |
| `make docs-compile` | Build documentation |
| `make docs-view` | Start documentation server |
| `ray start --head` | Start local Ray cluster |
| `ray stop` | Stop Ray cluster |

### Environment Variables

When running examples or tests, you may need to set:

```bash
export PYTHONPATH=./
```

This ensures Python can find the `malib` package when running from the repository root. This is not needed if you installed with `pip install -e .`.

Sources: [README.md:52-62]()

---

## Next Steps

For detailed information on specific development topics:

- **Submitting Contributions**: See [Contributing](#8.1) for pull request guidelines, code review process, and community standards
- **Testing Infrastructure**: See [Testing and CI](#8.2) for comprehensive information on writing tests, test coverage requirements, and CI/CD details

### Quick Reference Links

- **Repository**: https://github.com/sjtu-marl/malib
- **Documentation**: https://malib.readthedocs.io
- **Contributing Guide**: See [CONTRIBUTING.md](https://github.com/sjtu-marl/malib/blob/main/CONTRIBUTING.md)
- **CI Status**: See build badges in [README.md:7-10]()
- **License**: MIT License [LICENSE:1-21]()

Sources: [README.md:80-100]()

---

