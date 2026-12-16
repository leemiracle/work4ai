<!-- source: DeepWiki mcp.deepwiki.com · repo neonbjb/tortoise-tts · page 10 Contributing Guide · fetched 2026-11-19 -->

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides guidelines for contributing to the Tortoise TTS project. It covers setting up a development environment, understanding the project structure, coding standards, testing procedures, and the process for submitting contributions. This guide is intended for developers who want to contribute code, documentation, bug reports, or other improvements to the Tortoise TTS codebase.

For a high-level overview of Tortoise TTS, see [Tortoise TTS Overview](#1).

## Getting Started

### Setting Up Development Environment

To contribute to Tortoise TTS, you'll need to set up a local development environment. Follow these steps:

1. **Fork the repository**: Create your own fork of the [Tortoise TTS repository](https://github.com/neonbjb/tortoise-tts).

2. **Clone your fork**:
   ```bash
   git clone https://github.com/your-username/tortoise-tts.git
   cd tortoise-tts
   ```

3. **Set up a development environment**:

   For most developers, using conda is recommended, especially on Windows:
   ```bash
   conda create --name tortoise python=3.9 numba inflect
   conda activate tortoise
   conda install pytorch torchvision torchaudio pytorch-cuda=11.7 -c pytorch -c nvidia
   conda install transformers=4.29.2
   python setup.py develop
   ```

   The `develop` mode installs the package in a way that allows you to modify the code without reinstalling.

4. **Set up pre-commit hooks** (recommended):
   ```bash
   pip install pre-commit
   pre-commit install
   ```

### Development Workflow Diagram

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E -->|"Tests Pass"| F["Commit Changes"]
    E -->|"Tests Fail"| D
    F --> G["Push to Fork"]
    G --> H["Create Pull Request"]
    H --> I["Code Review"]
    I -->|"Changes Requested"| D
    I -->|"Approved"| J["Merge to Main"]
```

Sources: README.md

## Project Structure

Tortoise TTS is organized into several key modules. Understanding this structure will help you locate areas where you can contribute effectively.

### Core Components Diagram

```mermaid
graph TD
    subgraph "TortoiseAPI" 
        A["api.py - TextToSpeech Class"]
        B["api_fast.py - Optimized API"]
        C["tts_stream.py - Streaming API"]
    end

    subgraph "Models"
        D["autoregressive.py - UnifiedVoice Model"]
        E["diffusion_decoder.py - DiffusionTts"]
        F["vocoder.py - HiFiGAN Vocoder"]
    end

    subgraph "Utils"
        G["audio.py - Audio Processing"]
        H["text.py - Text Processing"]
        I["tokenizer.py - VoiceBpeTokenizer"]
    end

    subgraph "CLI"
        J["do_tts.py - Single Text Generation"]
        K["read.py - Long Text Processing"]
        L["read_fast.py - Optimized Reading"]
        M["socket_server.py - Streaming Server"]
    end

    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    
    B --> D
    B --> E
    B --> F
    
    C --> A
    
    J --> A
    K --> A
    L --> B
    M --> C
```

Sources: README.md

### Key Areas for Contribution

1. **Core Models**: Improvements to the autoregressive model, diffusion decoder, or vocoder
2. **Optimization**: Performance enhancements through DeepSpeed, KV caching, or other techniques
3. **API and Interfaces**: Enhancements to the API or command-line tools
4. **Documentation**: Improvements to code comments, README, or other documentation
5. **Testing**: Adding or improving tests

## Coding Standards and Guidelines

### Code Style

Tortoise TTS follows standard Python coding practices:

1. **PEP 8**: Follow the [PEP 8](https://peps.python.org/pep-0008/) style guide for Python code.
2. **Docstrings**: Use docstrings for all public functions, classes, and methods. Include parameter descriptions and return types.
   ```python
   def function_name(param1, param2):
       """
       Brief description of function.
       
       Args:
           param1: Description of param1
           param2: Description of param2
           
       Returns:
           Description of return value
       """
       # Function code here
   ```
3. **Type Hints**: Use type hints where possible to improve code readability and enable better IDE support.

### Pull Request Process

```mermaid
sequenceDiagram
    participant C as "Contributor"
    participant R as "Repository"
    participant M as "Maintainer"
    
    C->>C: Fork Repository
    C->>C: Create Feature Branch
    C->>C: Make Changes
    C->>C: Run Tests
    C->>C: Commit Changes
    C->>R: Push and Open PR
    R->>M: Notify of New PR
    M->>R: Review Code
    alt Changes Requested
        R->>C: Request Changes
        C->>C: Make Requested Changes
        C->>R: Update PR
    else Approved
        M->>R: Approve and Merge
        R->>C: Notify of Merge
    end
```

Sources: README.md

## Contributing Code

### Best Practices

1. **Keep changes focused**: Make pull requests focused on a single issue or feature.
2. **Write meaningful commit messages**: Use clear, descriptive commit messages that explain what changes were made and why.
3. **Add tests**: Include tests for new features or bug fixes.
4. **Update documentation**: Ensure documentation is updated to reflect your changes.

### Submitting a Pull Request

1. **Create a branch**: Create a branch in your fork for your contribution.
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**: Implement your changes, following the coding standards outlined above.

3. **Test your changes**: Ensure all tests pass and add new tests if needed.

4. **Commit your changes**: Use clear commit messages.
   ```bash
   git commit -m "Add feature: description of your feature"
   ```

5. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

6. **Create a pull request**: Use the GitHub interface to create a pull request from your branch to the main repository.

7. **Describe your changes**: In the pull request description, explain:
   - What changes you've made
   - Why you've made them
   - How they've been tested
   - Any issues they address (reference issue numbers with #)

## Testing

### Running Tests

Tortoise TTS uses standard Python testing practices. To run tests:

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_specific_file.py

# Run with coverage report
pytest --cov=tortoise
```

### Writing Tests

When adding new features, include tests that verify:

1. The feature works as expected
2. Edge cases are handled properly
3. Error conditions are handled gracefully

Place test files in the `tests/` directory, following the existing structure.

## Contributing Documentation

Documentation improvements are highly valued contributions. Areas for documentation include:

1. **Code comments**: Improve docstrings and inline comments
2. **README and guides**: Enhance installation instructions, usage examples, or troubleshooting tips
3. **Wiki pages**: Add or improve wiki documentation

## Optimization Contributions

For performance optimization contributions, include benchmarks that demonstrate improvements:

```
Before optimization:
- Time: X seconds
- Memory: Y MB

After optimization:
- Time: X' seconds
- Memory: Y' MB
```

### Optimization Workflow

```mermaid
graph TD
    A["Identify Performance Bottleneck"] --> B["Profile Code"]
    B --> C["Implement Optimization"]
    C --> D["Benchmark Results"]
    D --> E["Document Improvements"]
    E --> F["Submit Pull Request"]
```

Sources: README.md

## Model Improvement Contributions

When contributing improvements to the core models (autoregressive model, diffusion decoder, vocoder), include:

1. **Theoretical basis**: Explain the theoretical foundation for your changes
2. **Quality metrics**: Provide objective metrics showing improvement
3. **Audio samples**: If possible, include links to before/after audio samples

### Model Architecture Contribution Areas

```mermaid
graph TD
    subgraph "Contribution Areas"
        A["Autoregressive Model"]
        B["Diffusion Decoder"]
        C["HiFiGAN Vocoder"]
        D["Voice Conditioning"]
        E["Text Processing"]
    end
    
    A -->|"Improves"| F["Text to Mel Code Generation"]
    B -->|"Improves"| G["Mel Code to Spectrogram"]
    C -->|"Improves"| H["Spectrogram to Waveform"]
    D -->|"Enhances"| I["Voice Cloning Quality"]
    E -->|"Enhances"| J["Text Comprehension"]
```

Sources: README.md

## Community Guidelines

### Communication

- **Be respectful**: Treat all community members with respect.
- **Be constructive**: Provide constructive feedback on issues and pull requests.
- **Be patient**: Maintainers are often volunteers and may not respond immediately.

### Issue Reporting

When reporting an issue:

1. **Check existing issues**: Ensure the issue hasn't already been reported.
2. **Provide details**: Include:
   - Steps to reproduce
   - Expected behavior
   - Actual behavior
   - Environment details (OS, Python version, dependencies)
   - Screenshots or logs if applicable

Use this template for bug reports:

```
## Description
[Clear description of the issue]

## Steps to Reproduce
1. [First step]
2. [Second step]
3. [and so on...]

## Expected Behavior
[What you expected to happen]

## Actual Behavior
[What actually happened]

## Environment
- OS: [e.g. Windows 10, Ubuntu 20.04]
- Python version: [e.g. 3.9.7]
- Tortoise TTS version: [e.g. git commit hash]
- GPU: [e.g. NVIDIA RTX 3080]
```

## License Compliance

Tortoise TTS is licensed under the Apache 2.0 license. All contributions must comply with this license. By submitting a pull request, you agree to license your contributions under the same license.

## Acknowledgments

As noted in the README, Tortoise TTS builds upon the work of many other open-source projects and researchers. When contributing, please respect the work of others and provide proper attribution when using external code or ideas.

Sources: README.md, LICENSE