<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/frame-interpolation · page 8 Development · fetched 2026-11-24 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page provides information for developers who want to contribute to the FILM (Frame Interpolation for Large Motion) project. It covers development environment setup, codebase organization, contribution guidelines, and development workflows.

For information about using the FILM system, see [Overview](#1) and [Command-line Interfaces](#3). For details on how to train your own models, see [Model Training](#6).

## Development Environment Setup

To set up a development environment for working with the FILM codebase:

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/google-research/frame-interpolation.git
   cd frame-interpolation
   ```

2. **Install Dependencies**:
   Follow the installation instructions in [Installation](#1.1) to set up the required dependencies.

3. **Set Up Your Environment**:
   It's recommended to use a virtual environment for development:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -e .  # Install in development mode
   ```

Sources: [CONTRIBUTING.md]()

## Codebase Organization

The FILM codebase is organized into several key modules and directories:

### Directory Structure

```mermaid
graph TD
    A["frame-interpolation"] --> B["frame_interpolation"]
    A --> C["eval"]
    A --> D["training"]
    A --> E["datasets"]
    
    B --> F["models.py"]
    B --> G["eval.py"]
    B --> H["train_utils.py"]
    B --> I["util.py"]
    
    C --> J["interpolator_test.py"]
    C --> K["interpolator_cli.py"]
    C --> L["eval_cli.py"]
    
    D --> M["train.py"]
    D --> N["build_saved_model_cli.py"]
    
    E --> O["create_vimeo90k_tfrecord.py"]
    E --> P["create_middlebury_tfrecord.py"]
    E --> Q["create_ucf101_tfrecord.py"]
    E --> R["create_xiph_tfrecord.py"]
```

The main directories and their purposes:

| Directory | Purpose |
|-----------|---------|
| `frame_interpolation/` | Core implementation of the FILM neural network model and utility functions |
| `eval/` | Command-line tools for running inference and evaluating model performance |
| `training/` | Scripts for training models and building saved model files |
| `datasets/` | Scripts for creating TFRecord files from various datasets |

Sources: Repository structure

## Contribution Process

### Contribution Workflow

The following diagram illustrates the typical workflow for contributing to the FILM project:

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Submit Pull Request"]
    F --> G["Code Review"]
    G --> H["Address Feedback"]
    H --> I["Merge"]
```

### Steps to Contribute

1. **Fork and Clone the Repository**:
   Fork the project on GitHub and clone your fork locally.

2. **Create a Branch**:
   Create a new branch for your changes with a descriptive name.

3. **Make Changes**:
   Implement your changes, following the project's coding standards.

4. **Test Your Changes**:
   Run the tests to ensure your changes don't break existing functionality.

5. **Submit a Pull Request**:
   Push your changes to your fork and create a pull request to the main repository.

6. **Code Review**:
   All submissions, including those by project members, require review through GitHub pull requests.

7. **Address Feedback**:
   Make any necessary changes requested during the review process.

8. **Merge**:
   Once approved, your changes will be merged into the main codebase.

Sources: [CONTRIBUTING.md:19-24]()

## Legal Requirements

### Contributor License Agreement

Contributions to this project must be accompanied by a Contributor License Agreement (CLA). This gives Google permission to use and redistribute your contributions as part of the project.

To sign the CLA:
1. Visit https://cla.developers.google.com/
2. Sign the agreement using your GitHub account

You generally only need to submit a CLA once, so if you've already submitted one for another Google project, you probably don't need to do it again.

### License

The FILM project is licensed under the Apache License, Version 2.0. All contributions must be compatible with this license.

Sources: [CONTRIBUTING.md:6-17](), [LICENSE]()

## Development Activities

### Development to Code Mapping

This diagram maps common development activities to specific code files:

```mermaid
graph TD
    subgraph "Development Activities"
        A["Model Architecture Development"]
        B["CLI Development"]
        C["Dataset Processing"]
        D["Training Pipeline"]
        E["Evaluation"]
    end
    
    subgraph "Code Components"
        F["frame_interpolation/models.py"]
        G["frame_interpolation/eval.py"]
        H["frame_interpolation/train_utils.py"]
        I["eval/interpolator_cli.py"]
        J["eval/interpolator_test.py"]
        K["training/train.py"]
        L["datasets/*.py"]
        M["eval/eval_cli.py"]
    end
    
    A --> F
    B --> I
    B --> J
    C --> L
    D --> K
    D --> H
    E --> G
    E --> M
```

### Common Development Tasks

#### Adding or Modifying Model Features

1. Examine the existing model architecture in `frame_interpolation/models.py`
2. Make your changes to the model architecture or feature extraction pipeline
3. Update tests to verify your changes
4. Train and evaluate your modified model

#### Improving the Command-Line Interfaces

1. Study the existing CLI implementations in the `eval/` directory
2. Modify the relevant CLI file (e.g., `interpolator_cli.py`)
3. Add tests for the new functionality
4. Update documentation to reflect the changes

#### Adding Support for a New Dataset

1. Create a new script in the `datasets/` directory following the pattern of existing dataset scripts
2. Implement the necessary preprocessing and TFRecord creation logic
3. Test the dataset creation process
4. Update training code if necessary to support the new dataset format

Sources: Repository structure

## Testing

The FILM project uses TensorFlow's testing framework. Tests are essential for ensuring the stability and correctness of the codebase.

### Running Tests

To run tests for a specific module:

```bash
python -m frame_interpolation.models_test
```

### Writing Tests

When adding new functionality:

- Create test files named with the suffix `_test.py`
- Use TensorFlow's `tf.test.TestCase` as the base class
- Test both normal operation and edge cases
- Ensure tests are deterministic and don't depend on specific hardware

Sources: Repository structure

## Model Development Workflow

The following diagram illustrates the workflow for developing and improving the FILM model:

```mermaid
flowchart TD
    A["Modify Model Architecture"] --> B["Update Tests"]
    B --> C["Run Local Tests"]
    C --> D["Small-scale Training"]
    D --> E["Evaluate Performance"]
    E --> F["Fine-tune Parameters"]
    F --> G["Full-scale Training"]
    G --> H["Comprehensive Evaluation"]
    H --> I["Create Saved Model"]
    I --> J["Submit PR"]
    
    C -- "Tests Fail" --> A
    E -- "Performance Issues" --> A
```

This diagram shows the iterative process of developing, testing, and refining changes to the FILM model architecture or training process.

Sources: Repository structure

## Community Guidelines

This project follows [Google's Open Source Community Guidelines](https://opensource.google/conduct/). Contributors are expected to adhere to these guidelines when participating in the project.

Sources: [CONTRIBUTING.md:26-29]()

## Development Best Practices

### Code Style

- Follow the Google Python Style Guide
- Use meaningful variable and function names
- Add comments for complex algorithms or non-obvious code
- Keep functions focused on a single responsibility

### Documentation

- Document all public functions, classes, and methods
- Update relevant documentation when making changes to functionality
- Add diagrams or visual aids when explaining complex systems

### Version Control

- Make atomic commits (one logical change per commit)
- Write clear commit messages that explain the change
- Reference issue numbers in commit messages when applicable

Sources: General best practices for open-source development