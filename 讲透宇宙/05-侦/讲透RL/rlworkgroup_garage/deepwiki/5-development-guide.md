<!-- source: DeepWiki mcp.deepwiki.com · repo rlworkgroup/garage · page 5 Development Guide · fetched 2026-11-13 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.pylintrc](.pylintrc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/hooks/build](docker/hooks/build)
- [docs/bibtex.json](docs/bibtex.json)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/user/docker.md](docs/user/docker.md)
- [docs/user/docker_dev.md](docs/user/docker_dev.md)
- [scripts/check_commit_message](scripts/check_commit_message)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [tests/garage/.pylintrc](tests/garage/.pylintrc)
- [tests/garage/torch/algos/test_sac.py](tests/garage/torch/algos/test_sac.py)

</details>



The Development Guide provides comprehensive instructions for contributors looking to develop and extend the garage reinforcement learning framework. This document covers setting up a development environment, code style guidelines, development workflow, testing, and continuous integration. For information on using garage as an end-user, see [Overview](#1) and [Quick Start Guide](#1.2).

## Setting Up a Development Environment

This section explains how to set up a development environment for contributing to garage. You can either set up a local development environment or use Docker.

### Local Development Setup

To set up a local development environment:

1. Clone the repository:
   ```bash
   git clone git@github.com:rlworkgroup/garage.git
   cd garage
   ```

2. Install the development dependencies:
   ```bash
   pip install -e .[dev]
   ```

3. Install pre-commit hooks:
   ```bash
   pre-commit install -t pre-commit
   pre-commit install -t pre-push
   pre-commit install -t commit-msg
   ```

The development dependencies include:
- Testing tools (pytest, pytest-cov, etc.)
- Linting tools (flake8, pylint, etc.)
- Documentation tools (sphinx, etc.)
- Pre-commit hooks for code style enforcement

Sources: [setup.py:77-100](), [CONTRIBUTING.md:21-35]()

### Docker-based Development

For a containerized development environment, garage provides Docker configurations:

1. **Basic development environment**: Use `make run-dev` to build and run a Docker container with your local garage code mounted.
2. **NVIDIA GPU support**: Use `make run-dev-nvidia` for development with GPU support.
3. **Headless NVIDIA support**: Use `make run-dev-nvidia-headless` for servers without displays.

Example usage:
```bash
make run-dev RUN_CMD="python examples/tf/trpo_cartpole.py"
```

You can specify additional options:
- `CONTAINER_NAME="my-container"` to name your container
- `MJKEY_PATH="/path/to/mjkey.txt"` for MuJoCo
- `GPUS="device=0,2"` to specify which GPUs to use (for NVIDIA images)

Sources: [Makefile:47-120](), [docker/Dockerfile:147-214](), [docs/user/docker_dev.md:1-141]()

## Development Workflow Diagram

```mermaid
flowchart TD
    subgraph "Local Development"
        Clone["Clone Repository"]
        SetupEnv["Setup Environment\n- pip install -e .[dev]\n- pre-commit install"]
        CreateBranch["Create Feature Branch"]
        MakeChanges["Make Code Changes"]
        RunTests["Run Tests\npytest"]
        PreCommit["Pre-Commit Hooks\n- yapf\n- flake8\n- pylint\n- isort"]
        CommitMsg["Commit Message Check\nscripts/check_commit_message"]
        CreatePR["Create Pull Request"]
    end
    
    subgraph "CI Pipeline"
        CITests["Run Tests"]
        CILint["Lint Code"]
        CIReview["Code Review"]
        CIMerge["Merge to Master"]
    end

    Clone --> SetupEnv
    SetupEnv --> CreateBranch
    CreateBranch --> MakeChanges
    MakeChanges --> RunTests
    RunTests --> PreCommit
    PreCommit --> CommitMsg
    CommitMsg --> CreatePR
    CreatePR --> CITests
    CITests --> CILint
    CILint --> CIReview
    CIReview --> CIMerge
```

Sources: [CONTRIBUTING.md:251-316](), [.pre-commit-config.yaml:1-89](), [Makefile:28-40]()

## Code Style Guidelines

Garage enforces a consistent code style through various linting tools and pre-commit hooks.

### Python Style Guidelines

- Follow [PEP8](https://www.python.org/dev/peps/pep-0008/) for Python code
- Import sorting: Use isort with custom configuration in [setup.cfg:24-62]()
- Code formatting: Use yapf with configuration in [setup.cfg:77-80]()
- Linting: Use flake8 and pylint with configurations in [.pylintrc:1-54]() and [setup.cfg:1-19]()

### Garage-specific Style Rules

1. **Imports**:
   - Sort imports alphabetically within PEP8 groupings
   - Use absolute imports within the same package
   - Only import whole modules from external dependencies

2. **String formatting**:
   - Prefer single-quoted strings (`'foo'`) over double-quoted strings
   - Use f-strings for string interpolation

3. **Class design**:
   - Use `abc` package for abstract classes
   - Abstract methods should use `pass`, not `raise NotImplementedError`

4. **Documentation**:
   - Follow Google docstring format
   - Document types for all arguments, returns, exceptions
   - Include detailed shape information for tensor arguments

Sources: [CONTRIBUTING.md:36-196](), [setup.cfg:1-62](), [.pylintrc:1-54]()

## Documentation Guidelines

All public methods should include docstrings following the Google format. Example:

```python
def concatenate_time(paths):
    """Concatenate a list of variable-length tensors along the time dimemsion.

    Concatenates a list `paths` of `N` variable-length time-series tensors
    along their time dimension, producing a single time-series tensor with the
    component tensors arranged along a single batch dimension.

    Args:
        paths (list[numpy.ndarray]): A list of :math:`N` tensors to combine
            into a single batch of tensors, with elements of shape
            :math:`([T], S^*)`

    Returns:
        numpy.ndarray: Time-flattened version of `paths`, with shape
            :math:`(N \bullet [T], S^*)`
    """
```

Special conventions for tensor shapes:
- Use `:math:` directive for shapes
- `N` - Batch dimension
- `T` - Time dimension
- `[.]` - Variable-length dimensions
- `\bullet` - Flattening operator

Sources: [CONTRIBUTING.md:186-227](), [docs/requirements.txt:1-21]()

## Development Tools Diagram

```mermaid
flowchart TB
    subgraph "Development Tools"
        Pre["Pre-commit\n.pre-commit-config.yaml"]
        Lint["Linting Tools"]
        Format["Formatting Tools"]
        Test["Testing Tools"]
        DocGen["Documentation\nGeneration"]
    end
    
    subgraph "Linting Tools"
        Pylint["pylint\n.pylintrc"]
        Flake8["flake8\nsetup.cfg"]
        IsSort["isort\nsetup.cfg"]
        Markdown["markdownlint"]
    end
    
    subgraph "Formatting Tools"
        YAPF["yapf\nsetup.cfg"]
        EOL["end-of-file-fixer"]
        Trailing["trailing-whitespace"]
    end
    
    subgraph "Testing Tools"
        PyTest["pytest\nsetup.cfg"]
        Coverage["pytest-cov"]
        Markers["Test Markers\n- nightly\n- huge\n- flaky\n- gpu\n- mujoco"]
    end
    
    subgraph "Documentation"
        Sphinx["sphinx\ndocs/requirements.txt"]
        API["sphinx-autoapi"]
        BibTeX["sphinxcontrib-bibtex"]
    end
    
    Pre --> Lint
    Pre --> Format
    Lint --> Pylint
    Lint --> Flake8
    Lint --> IsSort
    Lint --> Markdown
    Format --> YAPF
    Format --> EOL
    Format --> Trailing
    Test --> PyTest
    Test --> Coverage
    PyTest --> Markers
    DocGen --> Sphinx
    Sphinx --> API
    Sphinx --> BibTeX
```

Sources: [.pre-commit-config.yaml:1-89](), [setup.cfg:64-76](), [docs/requirements.txt:1-21]()

## Git Workflow

Garage uses a linear commit history with rebase-only merging. This means:

1. No merge commits in the project history
2. All pull requests are squashed to a single atomic commit when merged

### Git Best Practices

- **Do**:
  - Fetch upstream frequently and keep your `master` branch up-to-date
  - Rebase your feature branch on `master` frequently
  - Keep only one or a few commits in your feature branch
  - Use `git commit --amend` to update changes

- **Don't**:
  - Use GitHub's "Update branch" button
  - Use `git merge` or `git pull` (unless your branch can be fast-forwarded)
  - Make commits directly to the `master` branch

### Commit Message Format

Commit messages must follow these guidelines:
- Informative subject line of 50 characters or less
- Capitalized subject line that doesn't end with a period
- Blank line between subject and body
- Body wrapped to 72 characters

Example valid commit message:
```
Add logging system for training metrics

This adds a structured logging system that captures training
metrics in JSON format and writes them to disk. The metrics
can be loaded later for visualization or analysis.
```

Sources: [CONTRIBUTING.md:250-316](), [scripts/check_commit_message:1-71]()

## Testing System

Garage uses pytest for testing. The test configuration is in [setup.cfg:64-76]().

### Running Tests

To run the test suite:

```bash
pytest -v
```

To run specific test types using markers:
```bash
# Skip slow tests
pytest -v -m "not huge and not flaky"

# Only run GPU tests
pytest -v -m "gpu"

# Only run MuJoCo tests
pytest -v -m "mujoco"
```

### Writing Tests

When adding new functionality:
1. Add a test file in `tests/garage/` directory
2. Name the file with a `test_` prefix
3. Use appropriate markers for special tests

Test markers available:
- `@pytest.mark.nightly` - Long-running tests for nightly builds
- `@pytest.mark.huge` - Very resource-intensive tests
- `@pytest.mark.flaky` - Tests that occasionally fail
- `@pytest.mark.gpu` - Tests requiring GPU
- `@pytest.mark.mujoco` - Tests requiring MuJoCo

Sources: [setup.cfg:64-76](), [tests/garage/torch/algos/test_sac.py:1-343](), [tests/garage/.pylintrc:1-57]()

## Docker Environment Structure

```mermaid
graph TD
    subgraph "Base Images"
        Base["garage-base\nUbuntu 18.04 + Python 3.6"]
        GarageImg["garage\nLatest PyPI Release"]
        NvidiaImg["garage-nvidia\nCUDA 11.0 + cuDNN 8.0"]
    end
    
    subgraph "Development Images"
        DevImg["garage-dev\nLocal Code Mounted"]
        DevNvidiaImg["garage-dev-nvidia\nGPU Support + Local Code"]
        TestImg["garage-test\nFor CI Testing"]
    end
    
    Base --> GarageImg
    Base --> DevImg
    GarageImg --> NvidiaImg
    DevImg --> TestImg
    DevImg --> DevNvidiaImg
    
    subgraph "Features"
        MuJoCo["MuJoCo 2.0"]
        PythonDeps["Python Dependencies"]
        GLFW["GLFW 3.3"]
        PreCommit["Pre-commit Tools"]
        DevPkgs["Development Packages"]
    end
    
    Base --> MuJoCo
    Base --> GLFW
    Base --> PythonDeps
    DevImg --> PreCommit
    DevImg --> DevPkgs
```

Sources: [docker/Dockerfile:1-219](), [docker/hooks/build:1-30](), [Makefile:47-120]()

## Continuous Integration

Garage uses Travis CI for continuous integration. The CI pipeline runs the following checks:

1. **Code style checks**:
   - Flake8: Checks for PEP8 compliance and docstrings
   - Pylint: Checks for code quality and potential bugs
   - isort: Checks for proper import ordering

2. **Tests**:
   - Unit tests: Run with pytest
   - Integration tests: Run with appropriate markers
   - Test coverage: Generated with pytest-cov

3. **Documentation**:
   - Builds documentation with Sphinx
   - Checks for broken links
   - Validates docstring completeness

### Docker in CI

The CI pipeline uses Docker to ensure consistent test environments. The `garage-test` image is built and used to run the test suite:

```bash
docker run -it --rm rlworkgroup/garage-test
```

This will run the default command in the test image:
```
nice -n 11 pytest -v -n auto -m 'not huge and not flaky' --durations=20
```

Sources: [docker/Dockerfile:216-219](), [Makefile:28-40](), [.pre-commit-config.yaml:1-89]()

## Project Structure and Dependencies

The garage project is organized with the following key dependencies:

| Dependency Type | Packages |
| --------------- | -------- |
| Core | akro, cloudpickle, numpy, torch, dowel |
| Algorithms | cma |
| Visualization | scikit-image |
| Environment | gym, mujoco-py, dm_control, pybullet |
| Distributed | ray, psutil, setproctitle |
| Development | flake8, pylint, pytest, sphinx |
| Optional | tensorflow, tensorflow-probability |

The main code structure follows a modular design with frameworks for TensorFlow, PyTorch, and NumPy implementations.

Sources: [setup.py:10-100](), [setup.cfg:1-62]()

## Release Process

When preparing a release:

1. Update [CHANGELOG.md]() with the most relevant changes since the last release
2. Follow the format based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/)
3. Adhere to [Semantic Versioning](https://semver.org/spec/v2.0.0.html)

The version number is maintained in the `VERSION` file at the repository root and is automatically used during the build process.

Sources: [CONTRIBUTING.md:318-322](), [setup.py:105-108]()

## Common Development Tasks

### Building Documentation

To build and view the HTML documentation:

```bash
make docs
```

This will build the documentation using Sphinx and open it in your default web browser.

Sources: [Makefile:42-45](), [docs/requirements.txt:1-21]()

### Running Examples

Example usage of garage algorithms can be found in the `examples/` directory. These provide working demonstrations of different algorithms and can serve as templates for your own experiments.

To run an example inside the development Docker container:

```bash
make run-dev RUN_CMD="python examples/tf/trpo_cartpole.py"
```

Sources: [docs/user/docker.md:26-36](), [Makefile:73-84]()

---

