<!-- source: DeepWiki mcp.deepwiki.com · repo keras-rl/keras-rl · page 6 Development · fetched 2026-11-13 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This page provides information for developers who want to contribute to the keras-rl project. It covers setting up a development environment, running tests, understanding the continuous integration system, and guidelines for contributing to the project.

For detailed information about testing procedures, see [Testing](#6.1).

## Setting Up a Development Environment

To contribute to keras-rl, you'll need to set up an appropriate development environment with all required dependencies.

### Prerequisites

The keras-rl library requires the following dependencies:
- Python (2.7 or 3.6 supported)
- Keras (>= 2.0.7)
- TensorFlow or Theano (as backend for Keras)
- OpenAI Gym (for reinforcement learning environments)
- Additional libraries for testing: numpy, matplotlib, pandas, h5py, pytest

### Installation for Development

You can install keras-rl in development mode using the following steps:

1. Clone the repository:
   ```bash
   git clone https://github.com/keras-rl/keras-rl.git
   cd keras-rl
   ```

2. Install the package in development mode:
   ```bash
   pip install -e .
   ```

3. Install additional dependencies for development:
   ```bash
   pip install pytest pytest-pep8 pytest-xdist
   pip install gym numpy matplotlib pandas h5py
   pip install tensorflow  # or pip install theano
   ```

### Development Workflow

The typical development workflow follows these steps:

```mermaid
graph TD
    subgraph "Development Process"
        Clone["git clone keras-rl/keras-rl"] --> InstallDev["pip install -e ."]
        InstallDev --> Implement["Implement Feature/Fix"]
        Implement --> ModifyAgents["Modify Agent Classes (rl/agents/)"]
        Implement --> ModifyMemory["Modify Memory Classes (rl/memory.py)"]
        Implement --> ModifyPolicy["Modify Policy Classes (rl/policy.py)"]
        ModifyAgents --> WriteTests["Write Tests (tests/)"]
        ModifyMemory --> WriteTests
        ModifyPolicy --> WriteTests
        WriteTests --> RunTests["pytest tests/"]
        RunTests --> |"Pass"| PR["Create Pull Request"]
        RunTests --> |"Fail"| Implement
        PR --> TravisCI["Travis CI (.travis.yml)"]
        TravisCI --> |"Pass"| Review["Code Review"]
        TravisCI --> |"Fail"| Implement
        Review --> |"Approved"| Merge["Merge to master"]
        Review --> |"Changes Requested"| Implement
    end
```

Sources: [.travis.yml:24-53](), [setup.py:1-16]()

## Testing Framework

The keras-rl project uses pytest for testing and integrates with Travis CI for continuous integration.

### Test Structure

The tests are organized into:
- Unit tests in the `tests/` directory
- Integration tests in the `tests/integration/` directory
- PEP8 style checking

### Running Tests Locally

You can run tests using pytest with the following commands:

```bash
# Run all unit tests
pytest tests/

# Run integration tests
pytest tests/integration/

# Run PEP8 style checks
pytest --pep8 -m pep8 -n0
```

The `-n0` flag for PEP8 tests disables parallel execution, which helps avoid issues with the style checker.

### Test Environment Configuration

Tests can be run with different Keras backends. You can configure this by setting the `KERAS_BACKEND` environment variable:

```bash
# For TensorFlow backend
KERAS_BACKEND=tensorflow pytest tests/

# For Theano backend
KERAS_BACKEND=theano pytest tests/
```

Sources: [.travis.yml:55-67]()

## Continuous Integration

The project uses Travis CI for continuous integration to ensure compatibility across different Python versions and Keras backends.

### Travis CI Configuration

The Travis CI setup is defined in `.travis.yml` and includes a build matrix that tests multiple combinations of environments.

```mermaid
graph TD
    subgraph "Travis CI Test Matrix (.travis.yml)"
        TravisCI["Travis CI"] --> Python27["Python 2.7"]
        TravisCI --> Python36["Python 3.6"]
        
        Python27 --> Theano27["KERAS_BACKEND=theano"]
        Python27 --> TF27["KERAS_BACKEND=tensorflow"]
        
        Python36 --> Theano36["KERAS_BACKEND=theano"]
        Python36 --> TF36["KERAS_BACKEND=tensorflow"]
        
        Theano27 --> UT1["py.test tests/"]
        Theano27 --> IT1["py.test tests/integration"]
        
        TF27 --> UT2["py.test tests/"]
        TF27 --> IT2["py.test tests/integration"]
        TF27 --> PEP8["py.test --pep8 -m pep8 -n0"]
        
        Theano36 --> UT3["py.test tests/"]
        Theano36 --> IT3["py.test tests/integration"]
        
        TF36 --> UT4["py.test tests/"]
        TF36 --> IT4["py.test tests/integration"]
    end
```

Sources: [.travis.yml:4-23](), [.travis.yml:55-67]()

### Travis Build Process

The Travis CI build process follows these steps:

1. Set up the Python environment with Miniconda
2. Install dependencies (numpy, matplotlib, pandas, pytest, h5py)
3. Install the specified backend (TensorFlow or Theano)
4. Install Gym for environment simulation
5. Install Keras (>= 2.0.7)
6. Install keras-rl
7. Configure the Keras backend
8. Run the appropriate tests based on the test mode

This ensures that the code works across different Python versions and with both Keras backends.

Sources: [.travis.yml:24-67]()

## Package Configuration

The package is configured using standard Python packaging tools with minimal dependencies.

### Package Files

The main configuration files are:

| File | Purpose |
|------|---------|
| `setup.py` | Defines package metadata, version, and dependencies |
| `setup.cfg` | Points to README.md for package description |

### Dependencies

The main dependencies as defined in `setup.py` are:
- `keras>=2.0.7` (required)
- `gym` (optional, for reinforcement learning environments)

The package follows standard Python packaging conventions, making it easy to install with pip.

Sources: [setup.py:5-16](), [setup.cfg:1-3]()

## Contributing Guidelines

When contributing to keras-rl, follow these guidelines:

1. Ensure all tests pass before submitting a pull request
2. Follow PEP8 style guidelines
3. Add tests for new features
4. Update documentation as needed

### Coding Style

The project follows PEP8 style guidelines, which are enforced through the continuous integration system. You can check your code style locally using:

```bash
pytest --pep8 -m pep8
```

Sources: [.travis.yml:63-64]()

### Pull Request Process

1. Fork the repository and create your branch from `master`
2. Ensure the test suite passes locally
3. Submit a pull request
4. The Travis CI system will automatically run tests
5. After review and CI pass, the PR may be merged

## Versioning

The project uses semantic versioning. The current version can be found in `setup.py` and is currently set to 0.4.2.

Sources: [setup.py:6]()

---

