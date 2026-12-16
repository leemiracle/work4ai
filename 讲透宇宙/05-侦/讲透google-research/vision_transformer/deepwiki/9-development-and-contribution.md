<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/vision_transformer · page 9 Development and Contribution · fetched 2026-11-24 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [README.md](README.md)
- [setup.py](setup.py)
- [version.py](version.py)
- [vit_jax/train_test.py](vit_jax/train_test.py)

</details>



This document provides guidance for developers who want to contribute to the Vision Transformer (ViT) repository. It covers setting up the development environment, understanding the repository structure, testing procedures, and contribution guidelines. For information about using the library for model fine-tuning, see [Training System](#5).

## Development Environment Setup

The Vision Transformer repository requires Python 3.10 or later. The codebase is built on JAX/Flax and supports both GPU and TPU acceleration.

### Prerequisites

Before contributing to the repository, ensure you have the following:

- Python 3.10+
- Git
- Access to TPU or GPU (optional, but recommended for training)

### Setting Up the Environment

1. Clone the repository:
```bash
git clone https://github.com/google-research/vision_transformer.git
cd vision_transformer
```

2. Create a virtual environment:
```bash
python -m venv env
source env/bin/activate  # On Windows: env\Scripts\activate
```

3. Install dependencies based on your hardware:

For GPU:
```bash
pip install -r vit_jax/requirements.txt
```

For TPU:
```bash
pip install -r vit_jax/requirements-tpu.txt
```

4. Install development dependencies:
```bash
pip install -e ".[test]"
```

5. Install Flaxformer (required external dependency):
```bash
pip install git+https://github.com/google/flaxformer
```

Sources: [setup.py:28-46](), [README.md:87-106]()

## Repository Structure

The Vision Transformer repository implements multiple model architectures (ViT, MLP-Mixer, and LiT) with a modular codebase. Understanding the structure is essential for making meaningful contributions.

### Development Workflow Architecture

```mermaid
flowchart TD
    subgraph "Development Environment"
        clone["Clone Repository"]
        setup["Set Up Environment"]
        install["Install Dependencies"]
        branch["Create Feature Branch"]
        develop["Implement Changes"]
        test["Run Tests"]
        pr["Create Pull Request"]
    end

    subgraph "CI/CD Pipeline"
        github["GitHub Actions"]
        build["Build Job"]
        pytest["Run pytest"]
    end

    clone --> setup
    setup --> install
    install --> branch
    branch --> develop
    develop --> test
    test --> pr
    pr --> github
    github --> build
    build --> pytest
```

### Core Code Organization

```mermaid
graph TD
    subgraph "Repository Components"
        main["vit_jax.main"]
        train["vit_jax.train"]
        models["vit_jax.models"]
        input["vit_jax.input_pipeline"]
        checkpoint["vit_jax.checkpoint"]

        subgraph "Model Definitions"
            vit["VisionTransformer"]
            mixer["MlpMixer"] 
            lit["LiT"]
            hybrid["Hybrid Models"]
        end

        subgraph "Configuration System"
            config["vit_jax.configs"]
            common["common.py"]
            model_configs["models.py"]
            augreg["augreg.py"]
        end

        subgraph "Testing Framework"
            test_utils["test_utils.py"]
            train_test["train_test.py"]
        end
    end

    main --> train
    train --> models
    train --> input
    train --> checkpoint
    models --> vit
    models --> mixer
    models --> lit
    models --> hybrid
    train --> config
    config --> common
    config --> model_configs
    config --> augreg
    test_utils --> train_test
```

Sources: [README.md:12-24]()

## Testing

The repository uses pytest for testing. All contributions should include appropriate tests.

### Running Tests

To run all tests:
```bash
pytest vit_jax
```

To run a specific test file:
```bash
pytest vit_jax/train_test.py
```

### Writing Tests

The repository follows standard pytest patterns. Review existing tests in files like [vit_jax/train_test.py:37-76]() to understand the testing structure.

Key points for writing tests:
- Use the `parameterized` library for parametrized tests
- Mock external dependencies when appropriate
- Test both success and failure cases
- Keep tests focused and independent

### Continuous Integration

GitHub Actions automatically runs tests on pull requests to ensure code quality. The workflow is defined in [.github/workflows/build.yml:1-33]().

```mermaid
sequenceDiagram
    participant Developer
    participant GitHub as "GitHub Repository"
    participant CI as "GitHub Actions CI"
    
    Developer->>GitHub: Push code or open PR
    GitHub->>CI: Trigger workflow
    CI->>CI: Install dependencies
    CI->>CI: Run pytest
    CI->>GitHub: Report test results
    GitHub->>Developer: Display test status
```

Sources: [.github/workflows/build.yml:1-33](), [vit_jax/train_test.py:15-80]()

## Contributing Guidelines

### Code Style

The codebase follows Google's Python style guide. Key points:

- Use 2-space indentation
- Maximum line length of 80 characters
- Include type annotations
- Add docstrings for all public functions and classes
- Add copyright headers to new files

### Pull Request Process

1. Create a new branch for your feature or bugfix
2. Implement your changes with appropriate tests
3. Ensure all tests pass locally
4. Submit a pull request to the main branch
5. Address any feedback from reviewers

### Versioning

The repository follows semantic versioning. The current version is defined in [version.py:17]().

Sources: [version.py:15-17]()

## Packaging and Distribution

The repository uses setuptools for packaging. The package configuration is in [setup.py:15-80]().

### Building the Package

To build the package:
```bash
python setup.py sdist bdist_wheel
```

### Dependencies

The package has several dependencies, including:

- JAX and Flax for model implementation
- TensorFlow and TensorFlow Datasets for data loading
- Flaxformer for transformer components
- NumPy, SciPy, and other scientific computing libraries

See [setup.py:28-46]() for the complete list of dependencies.

## Advanced Development Setups

For more intensive development, especially when working with large models or datasets, you may want to set up a cloud environment.

### Cloud VM Setup

The repository provides scripts for setting up cloud VMs with either GPUs or TPUs. For detailed instructions, see [README.md:349-418]().

Key points:
- Use `gcloud` commands to create and manage VMs
- Different configurations are needed for GPU vs TPU setups
- TPU VMs require special setup commands

### Development on TPUs

Working with TPUs requires additional setup:
1. Create a TPU VM using Google Cloud commands
2. Install TPU-specific dependencies
3. Verify JAX can see TPU devices with `python -c 'import jax; print(jax.devices())'`

Sources: [README.md:349-456]()

## Debugging and Troubleshooting

### Common Issues

1. **Out-of-memory errors**: Reduce batch size or increase accumulation steps
```python
# Example config adjustment
config.batch = 256  # Reduced from 512
config.accum_steps = 8  # Increased from 4
```

2. **Host memory issues**: Reduce shuffle buffer size
```python
config.shuffle_buffer = 25000  # Reduced from 50000
```

3. **Import errors**: Ensure all dependencies are installed correctly

Sources: [README.md:165-174]()

## Model Development Guidelines

When developing new models or modifying existing ones:

1. Follow the established pattern in [vit_jax/configs/models.py]()
2. Use the configuration system for hyperparameters
3. Ensure compatibility with the checkpoint system
4. Add appropriate tests for new functionality
5. Document model architecture and performance characteristics

The repository uses a registration pattern for models, allowing them to be referenced by name in configuration files.

Sources: [README.md:25-45]()