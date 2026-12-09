<!-- source: DeepWiki mcp.deepwiki.com · repo riffusion/riffusion-hobby · page 5 Developer Guide · fetched 2026-12-09 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [pyproject.toml](pyproject.toml)

</details>



This guide provides essential information for developers who want to contribute to or extend the Riffusion project. It outlines development setup, code quality tools, testing procedures, and best practices for contributing to the codebase. For specific instructions about development environment setup, see [Development Setup](#5.1). For detailed information about testing and continuous integration, see [Testing and CI](#5.2).

## Development Environment Overview

```mermaid
graph TD
    subgraph "Development Prerequisites"
        python["Python 3.9 or 3.10"]
        system["System Dependencies"]
        virtualenv["Virtual Environment"]
    end
    
    subgraph "Code Quality Tools"
        black["Black - Formatter"]
        ruff["Ruff - Linter"]
        mypy["mypy - Type Checker"]
    end
    
    subgraph "Testing Infrastructure"
        unittest["unittest Framework"]
        ciPipeline["GitHub Actions CI"]
    end
    
    python --> virtualenv
    system --> virtualenv
    virtualenv --> black
    virtualenv --> ruff
    virtualenv --> mypy
    virtualenv --> unittest
    unittest --> ciPipeline
```

This diagram illustrates the key components of the Riffusion development environment, including the required Python version, code quality tools, and testing infrastructure.

Sources: [.github/workflows/ci.yml:14-25](), [pyproject.toml:1-56]()

## Repository Structure

```mermaid
graph TD
    subgraph "Repository Root"
        core["riffusion/ - Core Library"]
        tests["test/ - Test Cases"]
        apps["Applications"]
        config["Configuration Files"]
        ci["CI Configuration"]
    end
    
    subgraph "Core Components"
        core --> pipeline["riffusion_pipeline.py"]
        core --> spectro["spectrogram.py"]
        core --> audio["audio.py"]
        core --> cli["cli.py"]
        core --> streamlit["streamlit/"]
    end
    
    subgraph "Applications"
        apps --> streamlitApp["streamlit_app.py"]
        apps --> server["server.py"]
    end
    
    subgraph "Configuration"
        config --> pyproject["pyproject.toml"]
        config --> requirements["requirements*.txt"]
    end
    
    ci --> githubActions[".github/workflows/"]
```

This diagram shows the organization of the Riffusion codebase, highlighting the core components, applications, and configuration files that developers need to be familiar with.

Sources: [pyproject.toml](), [.github/workflows/ci.yml]()

## Code Quality Tools

Riffusion uses several tools to maintain code quality and consistency. These are configured in `pyproject.toml`.

### Black

Black is used for automatic code formatting with a line length of 100 characters.

```bash
black .
```

### Ruff

Ruff is used for linting with these rule sets:
- Pyflakes (F)
- Pycodestyle (E, W)
- isort (I001)

```bash
ruff check .
```

### mypy

mypy provides static type checking with Python 3.10 as the target version:

```bash
mypy .
```

Sources: [pyproject.toml:1-56]()

## Development Workflow

```mermaid
graph TD
    fork["Fork Repository"] --> clone["Clone Repository"]
    clone --> branch["Create Feature Branch"]
    branch --> implement["Implement Changes"]
    implement --> style["Run Code Style Tools"]
    style --> test["Run Local Tests"]
    test -->|"Tests Pass"| commit["Commit Changes"]
    test -->|"Tests Fail"| implement
    commit --> push["Push to Fork"]
    push --> pr["Create Pull Request"]
    pr --> ci["CI Checks Run"]
    ci -->|"Checks Pass"| review["Code Review"]
    ci -->|"Checks Fail"| implement
    review -->|"Approved"| merge["Merge to Main"]
    review -->|"Changes Requested"| implement
```

This diagram outlines the recommended development workflow for contributing to Riffusion, showing the steps from forking the repository to having your changes merged.

Sources: [.github/workflows/ci.yml:3-9]()

## Testing Infrastructure

Riffusion uses Python's `unittest` framework for testing. The CI pipeline runs tests on Python 3.9 and 3.10.

### Running Tests Locally

To run tests locally:

```bash
RIFFUSION_TEST_DEVICE=cpu python -m unittest test/*_test.py
```

Set `RIFFUSION_TEST_DEVICE` to `cuda` if you want to run tests on GPU.

### Continuous Integration

The CI pipeline is configured in `.github/workflows/ci.yml` and automatically runs on:
- Pushes to the main branch
- Pull requests (opened, synchronized, reopened, or ready for review)

```mermaid
graph TD
    subgraph "CI Pipeline"
        trigger["Push or PR Trigger"]
        matrixSetup["Matrix Setup"]
        checkout["Repository Checkout"]
        pythonSetup["Python Setup"]
        sysPackages["Install System Packages"]
        pipPackages["Install pip Packages"]
        runTests["Run Tests"]
    end
    
    trigger --> matrixSetup
    matrixSetup --> checkout
    checkout --> pythonSetup
    pythonSetup --> sysPackages
    sysPackages --> pipPackages
    pipPackages --> runTests
    
    subgraph "Matrix Configuration"
        matrixSetup --> py39["Python 3.9"]
        matrixSetup --> py310["Python 3.10"]
    end
    
    subgraph "System Dependencies"
        sysPackages --> ffmpeg["ffmpeg"]
        sysPackages --> libsndfile["libsndfile1"]
    end
```

The CI pipeline:
1. Runs on Ubuntu with Python 3.9 and 3.10
2. Installs system dependencies (ffmpeg, libsndfile1)
3. Installs Python dependencies from requirements_all.txt
4. Runs all tests with unittest on CPU

Sources: [.github/workflows/ci.yml:10-42]()

## Contributing Guidelines

When contributing to Riffusion:

1. **Code Style**: Ensure your code follows the established code style (Black, Ruff, mypy)
2. **Testing**: Write tests for new functionality
3. **Documentation**: Document your code and update relevant wiki pages
4. **Pull Requests**: Keep PRs focused on a single task or feature
5. **CI Compliance**: Ensure all CI checks pass before requesting review

### Common Development Tasks

| Task | Files to Modify | Testing Approach |
|------|----------------|------------------|
| Add new audio filter | `riffusion/audio.py` | Add unit tests in `test/audio_test.py` |
| Modify diffusion pipeline | `riffusion/riffusion_pipeline.py` | Test with various prompt combinations |
| Add Streamlit feature | Files in `riffusion/streamlit/` | Test UI with different inputs |
| Fix bugs | Depends on the bug | Add regression test |

## Development Environment Setup

### Required Dependencies

- Python 3.9 or 3.10
- System packages: ffmpeg, libsndfile1
- Python packages defined in requirements_all.txt

```bash
# Install system dependencies (Ubuntu example)
sudo apt-get update
sudo apt-get install -y ffmpeg libsndfile1

# Set up Python environment
python -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements_all.txt

# Install development tools
pip install black ruff mypy
```

Sources: [.github/workflows/ci.yml:27-38]()

## Debugging Tips

When developing for Riffusion:

1. **Audio Processing Issues**: Check spectrogram parameters and audio format compatibility
2. **Model Loading Errors**: Verify CUDA availability and memory requirements
3. **Streamlit UI Issues**: Run with `--logger.level=debug` for detailed logs
4. **Test Failures**: Run individual test files for more focused debugging

## Optimization Considerations

- Use half-precision (fp16) for GPU inference where appropriate
- Consider caching for expensive operations, especially in the Streamlit app
- Profile performance bottlenecks in audio processing or spectrogram conversion

By following these guidelines, you'll be able to contribute effectively to the Riffusion project while maintaining its code quality and performance standards.

---

