<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/deduplicate-text-datasets · page 8 Contributing · fetched 2026-11-24 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page provides comprehensive guidelines for developers who want to contribute to the deduplicate-text-datasets repository. It covers the contribution process, development environment setup, and code structure to help you get started. For information about using the system, see [Usage Guides](#6).

## Table of Contents

- [Contribution Process](#contribution-process)
- [Development Environment Setup](#development-environment-setup)
- [Codebase Structure](#codebase-structure)
- [Testing Guidelines](#testing-guidelines)
- [Code Style and Standards](#code-style-and-standards)

## Contribution Process

The deduplicate-text-datasets project follows standard Google open source project practices. Here's the process for contributing to the project:

### Contributor License Agreement

Before your contributions can be accepted, you must sign a Contributor License Agreement (CLA). This gives Google permission to use and redistribute your contributions as part of the project.

1. Visit https://cla.developers.google.com/ to check your current agreements or sign a new one
2. You generally only need to submit a CLA once, even if it was for a different Google project

### Contribution Workflow

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Fork"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Commit Changes"]
    F --> G["Push to GitHub"]
    G --> H["Create Pull Request"]
    H --> I["Code Review"]
    I --> J{Review Passed?}
    J -->|No| D
    J -->|Yes| K["Merge to Main"]
```

Sources: [CONTRIBUTING.md:1-28]()

## Development Environment Setup

The project combines Rust and Python components, requiring setup for both development environments.

### Prerequisites

- Rust (latest stable version)
- Python 3.8 or higher
- Cargo (Rust package manager)
- pip (Python package manager)

### Setup Steps

1. Fork and clone the repository
2. Set up the Rust environment:
   ```bash
   cd deduplicate-text-datasets
   cargo build
   ```
3. Set up the Python environment:
   ```bash
   pip install -r requirements.txt
   ```

### Project Structure Overview

```mermaid
graph TD
    subgraph "Project Components"
        A["Rust Core<br/>(src/)"] --- B["Python Scripts<br/>(*.py)"]
        B --- C["Shell Scripts<br/>(*.sh)"]
    end
    
    subgraph "Development Workflow"
        D["Implement/Fix<br/>Feature"] --- E["Run Tests"]
        E --- F["Submit PR"]
    end
    
    A -.- D
    B -.- D
    C -.- D
```

## Codebase Structure

Understanding the codebase structure is essential for making contributions. The project is organized into three main components:

### 1. Rust Core Components

The performance-critical operations are implemented in Rust. The core components include:

- `SuffixTable`: Core data structure for efficient string searching
- Command implementations: Various commands for the deduplication pipeline

### 2. Python Components

Python scripts handle data loading, processing, and orchestration:

```mermaid
graph LR
    subgraph "Python Components"
        A["load_dataset.py<br/>Dataset Loading"] --- B["make_suffix_array.py<br/>Suffix Array Creation"]
        B --- C["finish_dedup_*.py<br/>Output Processing"]
    end
    
    subgraph "Dependencies"
        D["Rust Binary"] -.- A
        D -.- B
        D -.- C
    end
```

### 3. Shell Scripts

Shell scripts tie everything together and provide easy-to-use interfaces:

- `run_pipeline.sh`: Automates the entire deduplication pipeline
- `deduplicate_single_file.sh`: Provides a simpler interface for single-file deduplication

## Testing Guidelines

When contributing to the project, ensure your changes are properly tested.

### Rust Tests

- Unit tests should be included with all new Rust code
- Run Rust tests with `cargo test`
- Integration tests are in the `tests/` directory

### Python Tests

- Python tests use the pytest framework
- Run Python tests with `python -m pytest`
- Ensure code coverage for new features

### End-to-End Testing

For significant changes, test the entire pipeline:

```mermaid
flowchart TD
    A["Input Dataset"] --> B["load_dataset.py"]
    B --> C["make_suffix_array.py"]
    C --> D["self-similar"]
    D --> E["collect"]
    E --> F["finish_dedup_*.py"]
    F --> G["Verification<br/>Compare output with expected results"]
```

## Code Style and Standards

### Rust Code Style

- Follow the Rust style guide
- Use `cargo fmt` to format code
- Use `cargo clippy` for static analysis

### Python Code Style

- Follow PEP 8 for Python code style
- Use a linter like flake8
- Type hints are encouraged for new Python code

### Commit Message Guidelines

- Use clear, descriptive commit messages
- Start with a concise summary line
- Follow with a detailed description if necessary
- Reference issue numbers when applicable

### Pull Request Process

1. Ensure your code passes all tests
2. Update documentation as needed
3. Describe your changes in the pull request
4. Respond to code review feedback
5. Once approved, your PR will be merged

Sources: [CONTRIBUTING.md:1-28](), [LICENSE:1-202]()

## License Information

All contributions to this project must be made under the terms of the Apache License 2.0. By submitting a pull request, you are agreeing to license your contributions under this license.

Sources: [LICENSE:1-202]()