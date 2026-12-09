<!-- source: DeepWiki mcp.deepwiki.com · repo cleverhans-lab/cleverhans · page 5 Development · fetched 2026-11-28 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/style_type_check.yml](.github/workflows/style_type_check.yml)
- [.github/workflows/tests-pytorch.yml](.github/workflows/tests-pytorch.yml)
- [.github/workflows/tutorials-jax.yml](.github/workflows/tutorials-jax.yml)
- [.github/workflows/tutorials-pytorch.yml](.github/workflows/tutorials-pytorch.yml)
- [.github/workflows/tutorials-tf2.yml](.github/workflows/tutorials-tf2.yml)
- [.pylintrc](.pylintrc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [cleverhans/devtools/LICENSE.txt](cleverhans/devtools/LICENSE.txt)
- [cleverhans/devtools/tests/test_format.py](cleverhans/devtools/tests/test_format.py)

</details>



This page provides comprehensive guidance for developers who wish to contribute to CleverHans, a library for benchmarking machine learning systems' vulnerability to adversarial examples. It covers the development setup process, code quality standards, continuous integration workflows, and version management procedures. For information about specific attack implementations, see [Attack Implementations](#2).

## Development Setup

Setting up a development environment for CleverHans follows the standard git forking workflow. The project has support for multiple deep learning frameworks, so the setup ensures all necessary dependencies are installed.

```mermaid
graph TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Create Environment"]
    C --> D["Install Dependencies"]
    D --> E["Setup Pre-commit Hooks"] 
    E --> F["Make Changes"]
    F --> G["Run Tests"]
    G --> H["Create Pull Request"]
```

### Step-by-Step Setup Instructions

1. **Fork and Clone Repository**:
   - Fork the repository on GitHub
   - Clone your fork locally

2. **Create a Python Environment**:
   - Using Conda:
     ```
     conda create --name cleverhans python=3.6
     conda activate cleverhans
     ```
   - Using Virtualenv:
     ```
     python3 -m venv /path/to/environment
     source /path/to/environment/bin/activate
     ```

3. **Install Dependencies**:
   ```
   pip install -e "."
   pip install -r requirements/requirements.txt
   pip install -r requirements/requirements-pytorch.txt
   pip install -r requirements/requirements-jax.txt
   pip install -r requirements/requirements-tf2.txt
   pip install -r requirements/requirements-dev.txt
   ```

4. **Install GPU Dependencies** (Optional):
   ```
   pip install -r requirements/requirements-gpu.txt
   ```

5. **Install Pre-commit Hooks**:
   ```
   pre-commit install
   ```

Sources: [CONTRIBUTING.md:28-80]()

## Code Quality Tools

CleverHans maintains code quality through a combination of linting, formatting, and testing tools. These tools are enforced both locally during development and through CI/CD pipelines.

```mermaid
graph TD
    A["Code Quality Tools"] --> B["Pylint Configuration"]
    A --> C["Black Code Formatter"]
    A --> D["Pre-commit Hooks"]
    A --> E["Unit Tests"]
    
    B --> B1[".pylintrc file"]
    B1 --> B1_1["Indentation rules"]
    B1 --> B1_2["Line length limits"]
    B1 --> B1_3["Disabled checks"]
    
    C --> C1["Black formatting"]
    C1 --> C1_1["Enforced by pre-commit"]
    C1 --> C1_2["Checked in CI/CD"]
    
    D --> D1["Format checks pre-commit"]
    
    E --> E1["Framework-specific tests"]
    E --> E2["Format tests"]
```

### Pylint Configuration

The project uses pylint for static code analysis with custom configuration in the `.pylintrc` file:
- Sets indentation to 2 spaces (TensorFlow 2 style)
- Maximum line length of 120 characters
- Detailed message template that includes file path, line number, and message ID
- Various disabled checks with explanations

This configuration balances code quality with practical considerations for machine learning code.

Sources: [.pylintrc:1-105]()

### Code Formatting

CleverHans uses the Black code formatter to ensure consistent code style across the codebase:
- Enforced through pre-commit hooks
- Verified in CI/CD pipelines
- Applied to both the core library and tutorials

Sources: [.github/workflows/style_type_check.yml:37-40]()

### Format Testing

The `test_format.py` file contains unit tests that check for PEP8 compliance, with some files whitelisted for exceptions. It uses pylint to verify code formatting rules are followed.

Sources: [cleverhans/devtools/tests/test_format.py:1-140]()

## CI/CD Workflows

CleverHans uses GitHub Actions for continuous integration and delivery. The CI/CD pipelines automatically test changes to ensure they don't break existing functionality.

```mermaid
graph TD
    A["GitHub Actions Workflows"] --> B["Framework-Specific Tests"]
    A --> C["Style Checks"]
    A --> D["Tutorial Verification"]
    
    B --> B1["tests-pytorch.yml"]
    B1 --> B1_1["Runs on PyTorch code changes"]
    B1 --> B1_2["pytest cleverhans/torch/tests"]
    
    C --> C1["style_type_check.yml"]
    C1 --> C1_1["Black code formatting check"]
    
    D --> D1["tutorials-tf2.yml"]
    D --> D2["tutorials-jax.yml"]
    D --> D3["tutorials-pytorch.yml"]
    
    D1 --> D1_1["Runs TF2 tutorial scripts"]
    D2 --> D2_1["Runs JAX tutorial scripts"]
    D3 --> D3_1["Runs PyTorch tutorial scripts"]
```

### Framework-Specific Test Workflows

The CI/CD pipeline includes dedicated workflows for different deep learning frameworks:

1. **PyTorch Tests**: Runs when changes are made to PyTorch-related files
   - Triggered by changes to `cleverhans/torch/**/*`
   - Installs required dependencies
   - Runs PyTorch-specific tests

2. **TensorFlow 2 Tutorials**: Verifies TF2 tutorials still work
   - Triggered by changes to `cleverhans/tf2/**/*` or `tutorials/tf2/**/*`
   - Runs all tutorial scripts in the `tutorials/tf2/` directory

3. **JAX Tutorials**: Verifies JAX tutorials still work
   - Triggered by changes to `cleverhans/jax/**/*` or `tutorials/jax/**/*`
   - Runs all tutorial scripts in the `tutorials/jax/` directory

4. **PyTorch Tutorials**: Verifies PyTorch tutorials still work
   - Triggered by changes to `cleverhans/torch/**/*` or `tutorials/torch/**/*`
   - Runs all tutorial scripts in the `tutorials/torch/` directory

Sources: [.github/workflows/tests-pytorch.yml:1-28](), [.github/workflows/tutorials-tf2.yml:1-38](), [.github/workflows/tutorials-jax.yml:1-38](), [.github/workflows/tutorials-pytorch.yml:1-38]()

### Style and Type Checks

The style and type checks workflow ensures code maintains consistent style:
- Triggered by changes to `cleverhans/**/*` or `tutorials/**/*`
- Runs on Ubuntu with Python 3.6
- Checks code formatting with Black
- Currently has commented-out checks for flake8 and mypy

Sources: [.github/workflows/style_type_check.yml:1-48]()

## Contributing Guidelines

The project provides detailed guidelines for contributions in the `CONTRIBUTING.md` file.

### Key Contribution Policies

- New features should be coordinated on the [discussion board](https://github.com/cleverhans-lab/cleverhans/discussions)
- Code contributions must follow the Black coding style
- Git submodules are not accepted
- Bug fixes can be initiated through GitHub pull requests

```mermaid
graph LR
    A["Contribution Process"] --> B["Discuss on Forum"]
    B --> C["Fork Repository"]
    C --> D["Make Changes"]
    D --> E["Format with Black"]
    E --> F["Run Tests"]
    F --> G["Create Pull Request"]
    G --> H["Code Review"]
    H --> I["Merge"]
```

For those publishing new attacks or defenses, the project strongly encourages adding them to CleverHans to enable fair evaluation by others.

Sources: [CONTRIBUTING.md:1-80]()

## Framework Support Structure

CleverHans supports multiple deep learning frameworks, with separate directories and requirements for each. This structure enables users to use their preferred framework while maintaining consistent interfaces.

```mermaid
graph TD
    A["CleverHans Library"] --> B["Framework Support"]
    
    B --> TF["TensorFlow 2"]
    B --> PT["PyTorch"]
    B --> JX["JAX"]
    
    TF --> TF1["cleverhans/tf2/"]
    TF --> TF2["requirements-tf2.txt"]
    TF --> TF3["tutorials/tf2/"]
    
    PT --> PT1["cleverhans/torch/"]
    PT --> PT2["requirements-pytorch.txt"]
    PT --> PT3["tutorials/torch/"]
    
    JX --> JX1["cleverhans/jax/"]
    JX --> JX2["requirements-jax.txt"]
    JX --> JX3["tutorials/jax/"]
```

The diagram above shows how the code is organized by framework, with separate directories for implementations, tutorials, and requirements files for each supported framework.

Sources: [.github/workflows/tests-pytorch.yml:1-28](), [.github/workflows/tutorials-tf2.yml:1-38](), [.github/workflows/tutorials-jax.yml:1-38](), [.github/workflows/tutorials-pytorch.yml:1-38]()

## Version Management

Version management in CleverHans follows standard semantic versioning principles, although explicit details aren't provided in the available files. Contributors should be aware that the project uses versioning utilities to manage release versions.

## Summary

The CleverHans development process is designed to maintain high code quality while supporting multiple deep learning frameworks. By following the setup instructions, adhering to code quality standards, and working with the CI/CD pipelines, contributors can effectively add to and improve the library.

For information about specific subsystems, see:
- [Code Quality Tools](#5.1)
- [CI/CD Workflows](#5.2)
- [Version Management](#5.3)
- [Docker Environment](#5.4)

---

