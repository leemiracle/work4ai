<!-- source: DeepWiki mcp.deepwiki.com · repo google/gemma_pytorch · page 6 Contributing · fetched 2026-11-26 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides guidelines and instructions for contributing to the Gemma PyTorch repository. It outlines the process for submitting changes, code standards, and legal requirements that contributors must follow. For information about using the Gemma models for inference, see [Usage & Inference](#4).

## Contributing Overview

The Gemma PyTorch repository welcomes contributions from the community to help improve the implementation of Gemma models. Contributions can include:

- Bug fixes
- Feature enhancements
- Documentation improvements
- Performance optimizations
- Test improvements

The project is licensed under the Apache License 2.0, and all contributions must adhere to this license.

Sources: [CONTRIBUTING.md:1-4](), [LICENSE:1-201]()

## Before You Begin

### Sign the Contributor License Agreement

All contributions to the Gemma PyTorch repository must be accompanied by a Contributor License Agreement (CLA). This gives Google permission to use and redistribute your contributions as part of the project while you retain the copyright to your contribution.

To sign the CLA:
1. Visit https://cla.developers.google.com/
2. If you or your current employer have already signed the Google CLA, you may not need to do it again
3. Sign the appropriate CLA (individual or corporate)

### Review Community Guidelines

The project follows Google's Open Source Community Guidelines. Make sure to familiarize yourself with these guidelines before contributing.

Sources: [CONTRIBUTING.md:8-24]()

## Contribution Workflow

The following diagram illustrates the typical workflow for contributing to the Gemma PyTorch repository:

```mermaid
flowchart TD
    A["Find an issue or feature to work on"] --> B["Fork the repository"]
    B --> C["Set up development environment"]
    C --> D["Make changes on a new branch"]
    D --> E["Test your changes"]
    E --> F["Submit a pull request"]
    F --> G["Address review feedback"]
    G --> H["Pull request is merged"]
    
    style A stroke-width:2px
    style H stroke-width:2px
```

### Finding Issues to Work On

Check the GitHub Issues page for:
- Bugs labeled with "good first issue"
- Feature requests
- Documentation improvements
- Performance optimizations

### Development Setup

To set up your development environment:

1. Fork the repository on GitHub
2. Clone your fork locally
3. Set up the development environment using one of the Docker configurations:

| Docker Configuration | Use Case | Command |
|-------------|----------|---------|
| docker/Dockerfile | CPU/GPU development | `docker build -f docker/Dockerfile ./ -t gemma:dev` |
| docker/xla.Dockerfile | TPU development | `docker build -f docker/xla.Dockerfile ./ -t gemma_xla:dev` |
| docker/xla_gpu.Dockerfile | XLA on GPU | `docker build -f docker/xla_gpu.Dockerfile ./ -t gemma_xla_gpu:dev` |

Sources: [README.md:67-73](), [README.md:108-121]()

### Making Changes

1. Create a new branch for your changes from the main branch
2. Make your code changes following the project's code style
3. Add or update tests to cover your changes
4. Update documentation as necessary

### Testing Your Changes

Make sure to test your changes thoroughly before submitting a pull request. Test with different hardware configurations if possible (CPU, GPU, TPU).

Basic testing can be done using the scripts in the `scripts/` directory:
- `run.py` for PyTorch CPU/GPU
- `run_xla.py` for XLA (TPU/GPU)
- `run_multimodal.py` for multimodal models

Sources: [README.md:83-103](), [README.md:123-170]()

### Submitting Pull Requests

1. Push your changes to your fork
2. Create a pull request to the main repository
3. Provide a clear description of the changes and reference any related issues
4. Wait for review feedback

### Code Review Process

All submissions require review through GitHub pull requests:

1. Your pull request will be reviewed by project maintainers
2. Address any feedback or requested changes
3. Once approved, your pull request will be merged

Sources: [CONTRIBUTING.md:27-34]()

## Project Structure

This diagram illustrates the main components of the Gemma PyTorch implementation that contributors might work on:

```mermaid
graph TD
    subgraph "Core Model Components"
        Config["GemmaConfig\n(config.py)"]
        Model["GemmaForCausalLM\n(model.py)"]
        ModelXLA["GemmaForCausalLM XLA\n(model_xla.py)"]
        Tokenizer["Tokenizer\n(tokenizer.py)"]
    end
    
    subgraph "Runtime Scripts"
        RunScript["run.py"]
        RunXLA["run_xla.py"]
        RunMultimodal["run_multimodal.py"]
    end
    
    subgraph "Multimodal Extensions"
        Gemma3["Gemma3ForMultimodalLM\n(gemma3_model.py)"]
        Preprocessor["Image Preprocessing\n(gemma3_preprocessor.py)"]
    end
    
    subgraph "Deployment"
        Docker["Dockerfile"]
        DockerXLA["xla.Dockerfile"]
        DockerXLAGPU["xla_gpu.Dockerfile"]
    end
    
    Config --> |configures| Model
    Config --> |configures| ModelXLA
    Config --> |configures| Gemma3
    
    Model --> |used by| RunScript
    ModelXLA --> |used by| RunXLA
    Gemma3 --> |used by| RunMultimodal
    
    RunScript -.-> |deployed via| Docker
    RunXLA -.-> |deployed via| DockerXLA
    RunXLA -.-> |deployed via| DockerXLAGPU
    RunMultimodal -.-> |deployed via| Docker
```

Understanding how these components interact is crucial for effective contributions. Each color-coded section represents a different aspect of the codebase that you might work on.

## Contribution Focus Areas

The following diagram shows specific areas where contributions are particularly valuable:

```mermaid
graph TD
    subgraph "Performance Optimizations"
        XLAOptimizations["XLA Implementation\n(model_xla.py)"]
        ModelParallelism["Model Parallelism\n(xla_model_parallel.py)"]
        Quantization["Model Quantization"]
    end
    
    subgraph "Feature Enhancements"
        MultimodalImprovements["Multimodal Capabilities\n(gemma3_model.py)"]
        SamplingMethods["Sampling Methods\n(model.py)"]
        NewArchitectures["New Architecture Variants\n(config.py)"]
    end
    
    subgraph "Documentation & Examples"
        UsageExamples["Inference Examples\n(scripts/)"]
        APIDocumentation["API Documentation"]
        Tutorials["Tutorials and Guides"]
    end
    
    subgraph "Testing & Validation"
        UnitTests["Unit Tests"]
        ModelValidation["Model Validation"]
        PerformanceBenchmarks["Performance Benchmarks"]
    end
    
    Performance["Performance"]
    Features["Features"]
    Docs["Documentation"]
    Testing["Testing"]
    
    XLAOptimizations --> Performance
    ModelParallelism --> Performance
    Quantization --> Performance
    
    MultimodalImprovements --> Features
    SamplingMethods --> Features
    NewArchitectures --> Features
    
    UsageExamples --> Docs
    APIDocumentation --> Docs
    Tutorials --> Docs
    
    UnitTests --> Testing
    ModelValidation --> Testing
    PerformanceBenchmarks --> Testing
```

## Coding Standards

When contributing code to the Gemma PyTorch repository, please adhere to the following standards:

1. **Python Style**: Follow the [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)
2. **Documentation**: Include docstrings for all public functions, classes, and methods
3. **Type Hints**: Use type hints throughout the codebase
4. **Testing**: Add tests for new functionality and ensure existing tests pass
5. **Backward Compatibility**: Maintain backward compatibility where possible

## Legal Requirements

### License

The Gemma PyTorch repository is licensed under the Apache License 2.0. All contributions must comply with this license.

Key points from the license:
- You are free to use, modify, and distribute the code
- You must include the original copyright notice
- You must indicate significant changes made to the code
- The code is provided "as is" without warranties

### Contribution Terms

Unless explicitly stated otherwise, any contribution intentionally submitted for inclusion in the Gemma PyTorch repository shall be under the terms and conditions of the Apache License 2.0, without any additional terms or conditions.

Sources: [LICENSE:1-201](), [CONTRIBUTING.md:30-34]()

## Summary

Contributing to the Gemma PyTorch repository involves following established open-source practices while adhering to specific legal requirements. By following the guidelines outlined in this document, you can help improve the PyTorch implementation of Gemma models and extend their capabilities.

For more information about the specific components of the repository that you might want to contribute to, see:
- [Model Architecture](#2) for details on how the model is structured
- [Multimodal Capabilities](#3) for information about image+text capabilities
- [Usage & Inference](#4) for insight into how the models are used
- [Deployment](#5) for deployment-related aspects

Sources: [CONTRIBUTING.md:1-34](), [README.md:1-187]()