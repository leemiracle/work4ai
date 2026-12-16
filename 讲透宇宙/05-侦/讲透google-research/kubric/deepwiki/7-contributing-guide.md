<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/kubric · page 7 Contributing Guide · fetched 2026-11-24 -->

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer.json](.devcontainer.json)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [setup.py](setup.py)

</details>



This guide outlines the process and best practices for contributing to the Kubric project. It covers setting up your development environment, making changes, testing, and submitting contributions. For information about using Kubric to generate datasets, see [Examples and Tutorials](#6).

## Development Environment Setup

Kubric uses Docker containers for development to ensure consistent environments. There are three main Docker images used in the project:

1. **Blender** - Base image with Blender pre-installed
2. **Kubruntu** - Contains Blender and Kubric for running examples
3. **KubruntuDev** - Development image with additional tools for contributing

```mermaid
flowchart TD
    subgraph "Docker Container Setup"
        A["Blender Image"] --> B["Kubruntu Image"]
        B --> C["KubruntuDev Image"]
    end
    
    subgraph "Development Options"
        D["VS Code + Dev Container"]
        E["Direct Docker Usage"]
        F["Local Environment"]
    end
    
    C --> D
    C --> E
    B --> F
```

### Setting up with Docker

To build the Docker images locally:

```bash
# Build the base Blender image
make blender

# Build the Kubruntu image (requires building Blender first)
make kubruntu

# Build the development image
make kubruntudev
```

To start an interactive development shell:

```bash
make kubruntudev/bash
```

### Using VS Code Dev Containers

For VS Code users, Kubric provides a dev container configuration that automatically sets up your environment:

1. Install the "Remote - Containers" extension in VS Code
2. Open the Kubric repository in VS Code
3. When prompted, click "Reopen in Container"

Sources: [.devcontainer.json:1-37](), [Makefile:15-39]()

### Local Environment Setup

If you prefer not to use Docker, you can set up a local development environment:

1. Install dependencies from `requirements.txt`
2. Install Blender (version 2.93 recommended)
3. Install PyBullet for physics simulation

## Code Standards and Checks

### Linting and Style

Kubric uses pylint for code quality checks. To run the linter:

```bash
# Run pylint on the entire kubric/ directory
make pylint

# Run pylint on a specific directory
make pylint TARGET=./kubric/core
```

### Running Tests

Tests are written using pytest. To run the test suite:

```bash
# Run all tests
make pytest

# Run a specific test file
make pytest TEST=test/test_core.py

# Run a specific test
make pytest TEST=test/test_core.py::test_asset_name_readonly
```

Sources: [Makefile:75-89]()

## Making Changes

The contribution workflow typically follows these steps:

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Setup Dev Environment"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Submit PR"]
    
    G["Code Review"] --> H["Address Feedback"]
    F --> G
    H --> G
```

1. Fork the Kubric repository on GitHub
2. Set up your development environment
3. Create a feature branch for your changes
4. Make your changes, following the coding standards
5. Run tests to ensure your changes don't break existing functionality
6. Submit a pull request (PR) to the main repository

## Building and Releasing

### Package Building

Kubric uses setuptools for packaging. To build the package:

```bash
# Build the distribution packages
make dist
```

This creates both source distribution and wheel packages in the `dist/` directory.

Sources: [setup.py:1-99](), [Makefile:18-20]()

### Versioning

Kubric uses three versioning schemes:

1. **Tagged releases** - Manual versions for official releases (v1.2.3)
2. **Nightly builds** - Automatic versions based on date (YYYY.MM.DD)
3. **Development builds** - Precise versions including seconds (YYYY.MM.DD.HH.MM.SS)

```mermaid
flowchart TD
    subgraph "Version Types"
        A["Tagged Release (v1.2.3)"]
        B["Nightly Build (YYYY.MM.DD)"]
        C["Development Build (YYYY.MM.DD.HH.MM.SS)"]
    end
    
    subgraph "Release Process"
        D["Tag Commit"]
        E["GitHub Action Triggered"]
        F["Build Package"]
        G["Upload to PyPI"]
    end
    
    D --> E
    E --> F
    F --> G
```

To create a new release:

```bash
# Create and push a new tag
make tag
```

This will prompt you for:
- The commit SHA to tag
- The tag name (e.g., v0.1)
- A tag description

When tags are pushed, a GitHub Action automatically builds and uploads the package to PyPI.

Sources: [setup.py:15-46](), [Makefile:108-115](), [.github/workflows/pypi.yml:1-44]()

## Documentation

### Building Documentation

Kubric uses Sphinx for documentation. To build the docs:

```bash
# Build HTML documentation
make docs

# Start a local server to view the docs
make docs_server
```

After running `make docs_server`, you can view the documentation at http://localhost:8000.

Sources: [Makefile:41-47]()

## Example Workflow

Here's a typical workflow for contributing to Kubric:

1. Set up your development environment using Docker:
   ```bash
   make kubruntudev
   make kubruntudev/bash
   ```

2. Run the tests to ensure everything is working:
   ```bash
   make pytest
   ```

3. Make your changes and run linting:
   ```bash
   make pylint
   ```

4. Test your changes by running an example:
   ```bash
   make examples/helloworld
   ```

5. Build and check the documentation if you made doc changes:
   ```bash
   make docs
   make docs_server
   ```

6. Create a pull request with your changes

Sources: [Makefile:49-63]()

## Release Process

The release process is largely automated through GitHub Actions:

1. For official releases:
   - Tag a commit using `make tag`
   - The tag triggers the PyPI workflow
   - Package is built and uploaded to PyPI

2. For nightly releases:
   - Automatic daily builds are created
   - Uploaded to PyPI with a nightly versioning scheme

Sources: [.github/workflows/nightly.yml:1-34](), [.github/workflows/pypi.yml:1-44]()

## Docker Image Updates

Docker images are automatically pushed to Docker Hub when changes are merged to the main branch:

```bash
# You can manually push images if needed (not normally required)
make blender/push
make kubruntu/push
make kubruntudev/push
```

Sources: [Makefile:28-35]()

## Additional Resources

- Running examples: `make examples/helloworld`, `make examples/simulator`, etc.
- Cleaning build artifacts: `make clean`
- Testing with specific versions: `make pypi_test/read VERSION=2021.8.18.5.26.53`

By following these guidelines, you'll help maintain the quality and consistency of the Kubric codebase while making your contribution process smoother.