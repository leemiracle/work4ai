<!-- source: DeepWiki mcp.deepwiki.com · repo rednaga/APKiD · page 6 Development & Contribution · fetched 2026-11-16 -->

# Development & Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This page provides comprehensive guidance for developers who want to contribute to the APKiD project. It covers the development environment setup, coding standards, contribution workflows, and release processes. For information about using APKiD as a tool, see [Usage Guide](#5).

## Development Environment Setup

Setting up APKiD for development requires a few specific steps to ensure the rules are properly compiled and the package is installed in development mode.

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Compile Rules"]
    C --> D["Install in Development Mode"]
    
    A --> |"git clone https://github.com/rednaga/APKiD"| A1["Local Repository"]
    B --> |"pip install yara-python==3.11.0 (Windows)"| B1["Core Dependencies"]
    B --> |"pip install wheel (Windows)"| B2["Build Tools"]
    C --> |"python prep-release.py"| C1["Compiled Rules"]
    D --> |"pip install -e .[dev,test]"| D1["Editable Installation"]
    
    subgraph "Special Windows Setup"
        W1["Install Yara 3.11.0"]
        W2["Install yara-python-dex"]
    end
    
    B --> W1
    W1 --> W2
    W2 --> C
```

Sources: [README.md:90-105]()

### Basic Setup

To set up a development environment:

1. Clone the repository:
   ```bash
   git clone https://github.com/rednaga/APKiD
   cd APKiD
   ```

2. Compile the YARA rules:
   ```bash
   python prep-release.py
   ```

3. Install the package in development mode with development and testing dependencies:
   ```bash
   pip install -e .[dev,test]
   ```

4. If you encounter permission errors, use the `--user` flag:
   ```bash
   pip install -e .[dev,test] --user
   ```

Sources: [README.md:90-104]()

### Windows-Specific Setup

Windows users need additional steps to ensure YARA works properly:

1. Install specific YARA version:
   ```bash
   pip install yara-python==3.11.0
   ```

2. Install wheel and yara-python-dex:
   ```bash
   pip install wheel
   pip wheel --wheel-dir=yara-python-dex git+https://github.com/MobSF/yara-python-dex.git
   pip install --no-index --find-links=yara-python-dex yara-python-dex
   ```

Sources: [README.md:108-115]()

## Development Dependencies

APKiD uses different sets of dependencies for development and testing purposes.

| Dependency Type | Packages | Purpose |
|----------------|----------|---------|
| Core | yara-python-dex>=1.0.1 | Base functionality |
| Development | mypy, pypandoc, twine | Development tools, documentation, and publishing |
| Testing | delayed-assert, factory_boy, mock, pytest-* packages, tox | Testing framework and utilities |

Sources: [setup.py:49-69]()

## Project Structure

The APKiD project has a specific structure that contributors should understand:

```mermaid
flowchart TD
    Root["APKiD Repository Root"] --> Code["apkid/ (Source Code)"]
    Root --> Tests["tests/ (Test Suite)"]
    Root --> Docker["docker/ (Docker Files)"]
    Root --> Build["Build Scripts"]
    
    Code --> CoreModule["Core Scanner Module"]
    Code --> Rules["rules/ (YARA Rules)"]
    Code --> CLI["Command Line Interface"]
    
    Rules --> |"Not checked in"| CompiledRules["rules.yarc (Compiled Rules)"]
    Rules --> CategoryRules["Category Rules (.yar files)"]
    
    Build --> PrepRelease["prep-release.py (Compiles Rules)"]
    
    subgraph "Key Development Files"
        PrepRelease
        SetupPy["setup.py (Package Configuration)"]
    end
```

Sources: [.gitignore:1-2](), [README.md:105-106](), [setup.py:93-96]()

## Making Changes

### Modifying YARA Rules

YARA rules are the core of APKiD's detection capabilities. When modifying or adding rules:

1. Create or modify the appropriate `.yar` file in the rules directory
2. Recompile the rules with `prep-release.py`
3. Test your changes

Important: The compiled rules file (`rules.yarc`) is not checked into the repository, but is generated during the build process.

```mermaid
flowchart LR
    A["Edit .yar files"] --> B["Run prep-release.py"]
    B --> C["Test changes"]
    C --> D{"Satisfied?"}
    D -->|"No"| A
    D -->|"Yes"| E["Commit changes"]
```

Sources: [README.md:105-106](), [.gitignore:1-2]()

### Submitting New Detections

When you discover an APK or DEX that APKiD doesn't recognize:

1. Open a GitHub issue with:
   - What you think it is (obfuscator, packer, etc.)
   - The file hash (MD5, SHA1, or SHA256)

2. If submitting a pull request with a new rule, include a file hash of the APK/DEX for verification.

Sources: [README.md:72-81]()

## Testing

APKiD uses pytest for testing. To run the tests:

```bash
pytest
```

The project is set up with several test dependencies:

- pytest and pytest extensions
- factory_boy for test fixtures
- tox for multi-environment testing
- coverage reporting

The CI pipeline (Travis CI) runs tests automatically for pull requests and commits to the master branch.

Sources: [setup.py:59-69](), [README.md:121]()

## Release Process

For package maintainers and contributors involved in the release process:

### Versioning

Update the version in `apkid/__init__.py` when releasing a new version.

### Building and Publishing

```mermaid
flowchart TD
    A["Update Version"] --> B["Update Rules"]
    B --> C["Update README"]
    C --> D["Build Package"]
    D --> E["Upload to PyPI"]
    
    A --> |"Edit apkid/__init__.py"| A1["Version Updated"]
    B --> |"python prep-release.py"| B1["Rules Compiled"]
    C --> |"./prep-release.py readme"| C1["README Updated"]
    D --> |"python setup.py sdist bdist_wheel"| D1["Package Built"]
    E --> |"twine upload dist/*"| E1["Package Published"]
```

Steps to release a new version:

1. Update the version in `apkid/__init__.py`
2. Update the compiled rules and README:
   ```bash
   ./prep-release.py readme
   ```
3. Build the package:
   ```bash
   rm -f dist/*
   python setup.py sdist bdist_wheel
   ```
4. Upload to PyPI:
   ```bash
   twine upload --repository-url https://upload.pypi.org/legacy/ dist/*
   ```

Sources: [README.md:117-132]()

## Docker Development

APKiD can be developed and tested within a Docker container:

1. Build the Docker image:
   ```bash
   docker build . -t rednaga:apkid
   ```

2. Run APKiD through the Docker wrapper script:
   ```bash
   docker/apkid.sh [target_file_or_directory]
   ```

The project includes a `.dockerignore` file that excludes test data, research files, and development artifacts from the Docker image.

Sources: [README.md:27-41](), [.dockerignore:1-11]()

## Licensing

APKiD is available under a dual license:

1. Commercial license suitable for closed source projects
2. GPL license for open source software

Contributors should be aware of these license options and follow the appropriate policies based on their needs. Detailed policies and agreements are available in:
- LICENSE.COMMERCIAL
- LICENSE.GPL

Sources: [README.md:83-87](), [setup.py:1-26]()

## Ignored Files and Directories

For development, certain files and directories are excluded from version control:

- Compiled rules (`apkid/rules/rules.yarc`)
- Test data directories (`test-data`, `research`)
- Python environment files (`.Python`, `venv/`, etc.)
- IDE configuration (`.idea/`, `.vscode/`)
- Python cache files (`__pycache__/`, `.pyc`, etc.)
- Build and distribution directories (`build/`, `dist/`, etc.)

Sources: [.gitignore:1-36]()

---

