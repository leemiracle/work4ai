<!-- source: DeepWiki mcp.deepwiki.com · repo pyinstxtractor/pyinstxtractor-ng · page 7 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)

</details>



This guide provides instructions for developers who want to contribute to PyInstxtractor-NG. It covers setting up a development environment, understanding the project structure, and building from source. For information about installing and using the tool, see [Installation and Usage](#2), and for details about the build system and release process, see [Build System](#6).

## Prerequisites

Before you begin development on PyInstxtractor-NG, ensure you have the following installed:

- Python 3.8 or newer
- Git
- Poetry (recommended for dependency management)

## Development Environment Setup

Follow these steps to set up your development environment:

1. Clone the repository:
   ```bash
   git clone https://github.com/pyinstxtractor/pyinstxtractor-ng.git
   cd pyinstxtractor-ng
   ```

2. Install development dependencies:
   ```bash
   # Using pip
   pip install -r requirements-dev.txt
   
   # Using Poetry (recommended)
   poetry install
   ```

The development environment setup installs all necessary dependencies, including those required for building standalone executables.

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Using pip"]
    B --> D["Using Poetry"]
    C --> E["pip install -r requirements-dev.txt"]
    D --> F["poetry install"]
    E --> G["Development Environment Ready"]
    F --> G
```

Sources: [requirements-dev.txt:1-3](), [pyproject.toml:15-16]()

## Project Structure

The project has a relatively simple structure with the main functionality contained in a single file:

```mermaid
graph TD
    A["pyinstxtractor-ng Repository"] --> B["pyinstxtractor_ng.py"]
    A --> C["requirements-dev.txt"]
    A --> D["pyproject.toml"]
    A --> E[".github/workflows/"]
    
    B["pyinstxtractor_ng.py"] --> B1["Main Extraction Logic"]
    C["requirements-dev.txt"] --> C1["Development Dependencies"]
    D["pyproject.toml"] --> D1["Project Configuration"]
    E[".github/workflows/"] --> E1["CI/CD Workflows"]
```

Sources: [pyproject.toml:1-22]()

### Key Files and Their Purpose

| File | Purpose |
|------|---------|
| `pyinstxtractor_ng.py` | Contains the main extraction logic |
| `requirements-dev.txt` | Lists development dependencies |
| `pyproject.toml` | Defines project metadata and build configuration |
| `.github/workflows/` | Contains GitHub Actions workflow files for CI/CD |

Sources: [pyproject.toml:1-22](), [requirements-dev.txt:1-3]()

## Development Dependencies

PyInstxtractor-NG requires specific dependencies for development:

```mermaid
graph LR
    A["Development Dependencies"] --> B["pyinstaller v5.10.1"]
    A --> C["xdis v6.1.3"]
    A --> D["PyCryptoDome v3.17"]
    
    B --> B1["For building standalone executables"]
    C --> C1["For bytecode disassembly/analysis"]
    D --> D1["For encryption/decryption support"]
```

Sources: [requirements-dev.txt:1-3]()

The dependencies are defined in `requirements-dev.txt`:

| Dependency | Version | Purpose |
|------------|---------|---------|
| pyinstaller | 5.10.1 | Used to build standalone executables |
| xdis | 6.1.3 | Provides cross-version Python bytecode disassembly |
| PyCryptoDome | 3.17 | Handles encrypted PyInstaller archives |

Sources: [requirements-dev.txt:1-3]()

## Building from Source

### Local Development Build

For local development and testing, you can run the script directly:

```bash
python pyinstxtractor_ng.py [arguments]
```

### Creating a Package

To build a Python package from source:

```bash
# Using Poetry
poetry build

# Using pip
pip install build
python -m build
```

This creates both wheel and source distribution files in the `dist/` directory.

### Building Standalone Executables

You can create standalone executables using PyInstaller:

```bash
pyinstaller --onefile pyinstxtractor_ng.py
```

The resulting executable will be placed in the `dist/` directory.

```mermaid
flowchart TD
    A["Source Code"] --> B["Build Process"]
    B --> C["Python Package"]
    B --> D["Standalone Executable"]
    
    C --> C1["poetry build"]
    C --> C2["python -m build"]
    
    D --> D1["pyinstaller --onefile pyinstxtractor_ng.py"]
    
    C1 --> E["dist/*.whl, dist/*.tar.gz"]
    C2 --> E
    D1 --> F["dist/pyinstxtractor_ng"]
```

Sources: [requirements-dev.txt:1](), [pyproject.toml:19-21]()

## Testing Your Changes

To test your changes:

1. Create a simple PyInstaller executable for testing:
   ```bash
   # Create a simple Python script
   echo "print('Hello, World!')" > test.py
   
   # Create a PyInstaller executable
   pyinstaller --onefile test.py
   ```

2. Test your version of PyInstxtractor-NG on the executable:
   ```bash
   python pyinstxtractor_ng.py dist/test
   ```

3. Verify that the extraction works correctly by examining the extracted files.

## Dependency Management

PyInstxtractor-NG uses Poetry for dependency management, though pip can also be used.

```mermaid
graph TD
    A["Dependency Management"] --> B["Poetry"]
    A --> C["pip"]
    
    B --> B1["poetry add package"]
    B --> B2["poetry update"]
    B --> B3["poetry install"]
    
    C --> C1["pip install -r requirements-dev.txt"]
    C --> C2["pip install package"]
    C --> C3["pip freeze > requirements-dev.txt"]
```

Sources: [pyproject.toml:15-21]()

### Updating Dependencies

When updating dependencies, follow these steps:

1. Update the version in `requirements-dev.txt`
2. Update the version in `pyproject.toml` under `project.dependencies`
3. Run `poetry update` if using Poetry

## Contribution Workflow

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Create Branch"]
    B --> C["Make Changes"]
    C --> D["Test Changes"]
    D --> E["Create Pull Request"]
    E --> F["Code Review"]
    F --> G["Merge"]
```

1. Fork the repository on GitHub
2. Create a branch for your feature or bugfix
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Development Tools

The project uses several tools to maintain code quality:

1. **Poetry** for dependency management
2. **PyInstaller** for building standalone executables
3. **GitHub Actions** for CI/CD

Sources: [pyproject.toml:19-21](), [requirements-dev.txt:1]()

## Common Issues and Troubleshooting

### Dependency Conflicts

If you encounter dependency conflicts, try using a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements-dev.txt
```

### PyInstaller Version Compatibility

PyInstxtractor-NG is designed to work with executables created by various versions of PyInstaller. However, for development, it's recommended to use the specific version listed in the requirements (5.10.1).

Sources: [requirements-dev.txt:1]()

## Version Management

The project uses date-based versioning as seen in the `pyproject.toml` file. When contributing, do not change the version number as this is handled during the release process.

Sources: [pyproject.toml:3]()

---

This development guide provides the essential information to get started with PyInstxtractor-NG development. For more detailed information about specific components, refer to other sections of the documentation.

---

