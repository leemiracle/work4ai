<!-- source: DeepWiki mcp.deepwiki.com · repo netzob/netzob · page 8 Development and Contributing · fetched 2026-11-16 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/github-actions.yml](.github/workflows/github-actions.yml)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [AUTHORS.txt](AUTHORS.txt)
- [MANIFEST.in](MANIFEST.in)
- [NEWS.rst](NEWS.rst)
- [pyproject.toml](pyproject.toml)
- [resources/quality/git-hooks/pre-commit.py](resources/quality/git-hooks/pre-commit.py)
- [setup.py](setup.py)
- [src/netzob/release.py](src/netzob/release.py)

</details>



This page provides comprehensive guidance for developers who want to contribute to Netzob. It covers the development environment setup, build system, coding standards, testing process, and release management. For information about the core architecture of Netzob, see [Core Architecture](#3).

## Development Environment Setup

To set up a development environment for Netzob, you'll need to install some system dependencies and then configure your Python environment.

### System Dependencies

```bash
sudo apt-get install python3 python3-dev python3-setuptools virtualenv build-essential libpcap-dev libgraph-easy-perl libffi-dev
```

### Python Environment 

```bash
# Clone the repository
git clone https://github.com/netzob/netzob.git
cd netzob

# Create and activate a virtual environment
virtualenv -p python3 venv
source venv/bin/activate

# Install Cython (required before installing Netzob)
pip install Cython==0.29.32

# Install Netzob in development mode
pip install -e .
```

Sources: [.github/workflows/github-actions.yml:21-27](), [setup.py:36-37]()

## Build System Architecture

The Netzob build system is based on setuptools and compiles several C extensions for performance-critical components.

### Build System Overview

```mermaid
flowchart TD
    A["setup.py"] --> B["Python Modules"]
    A --> C["C Extensions"]
    A --> D["Package Metadata"]
    
    C --> C1["_libNeedleman"]
    C --> C2["_libScoreComputation"]
    C --> C3["_libInterface"]
    C --> C4["_libRelation"]
    C --> C5["xorshift.pyx (Cython)"]
    
    D --> D1["release.py"]
    D --> D2["MANIFEST.in"]
    D --> D3["pyproject.toml"]
    
    B --> B1["netzob package"]
    
    E["Compilation Profiles"] --> A
    E --> E1["devel: -O0 -g -Werror"]
    E --> E2["release: -O2"]
```

The build system uses setuptools and Cython to compile Python code and C extensions. The compilation process can be configured with different profiles:

- **devel**: No optimization, includes debugging symbols, treats warnings as errors
- **release**: Optimization level 2, recommended for production

You can set the compilation profile using the `NETZOB_COMPILE_PROFILE` environment variable.

Sources: [setup.py:56-102](), [setup.py:134-181](), [pyproject.toml:1-4]()

### C Extensions

Netzob includes several C extensions for performance-critical components:

| Extension | Purpose | Source Files |
|-----------|---------|--------------|
| _libNeedleman | Implements the Needleman-Wunsch algorithm for sequence alignment | [lib/libNeedleman/Needleman.c]() |
| _libScoreComputation | Computes similarity scores for message alignment | [lib/libNeedleman/scoreComputation.c]() |
| _libInterface | Provides interface between Python and C code | [lib/interface/Interface.c]() |
| _libRelation | Handles relationship identification between message fields | [lib/libRelation/relation.c]() |
| xorshift | Fast random number generation (Cython) | [src/netzob/Fuzzing/Generators/xorshift.pyx]() |

Sources: [setup.py:136-181]()

## Code Organization and Dependencies

### Package Structure

```mermaid
flowchart TD
    A["netzob"] --> B["Protocol Modelization"]
    A --> C["Protocol Inference"]
    A --> D["Traffic Generation"]
    A --> E["Import/Export"]
    A --> F["Fuzzing"]
    
    B --> B1["Symbol"]
    B --> B2["Field"]
    B --> B3["Variable"]
    
    C --> C1["Vocabulary Inference"]
    C --> C2["Grammar Inference"]
    
    D --> D1["Actor"]
    D --> D2["Channel"]
    
    E --> E1["PCAP Importer"]
    E --> E2["Raw Importer"]
    
    F --> F1["Mutators"]
    F --> F2["Generators"]
```

### Dependencies

Netzob relies on several external dependencies for its functionality:

```
getmac==0.8.3        # MAC address operations
bintrees==2.2.0      # Efficient binary tree operations  
bitarray==0.8.1      # Efficient array of booleans
colorama==0.4.6      # Terminal color support
minepy==1.2.6        # Mutual information estimation
pylstar==0.1.2       # L* algorithm implementation
impacket==0.10.0     # Network protocol handling
netaddr==0.8.0       # Network address manipulation
pcapy-ng==1.0.9      # PCAP file processing
pythoncrc==1.21      # CRC computation
numpy==1.24.1        # Numerical computing
sphinx==4.5.0        # Documentation generation
sphinx_book_theme==0.3.3  # Documentation theme
```

Sources: [setup.py:187-202]()

## Contributing Guidelines

### Code Quality Standards

Netzob uses a pre-commit hook to ensure code quality. The hook checks for:

1. PEP8 compliance (except line length)
2. No CRLF line endings (only LF)
3. Proper license headers
4. No merge conflict markers
5. Modern class declarations

To install the pre-commit hook:

```bash
cp resources/quality/git-hooks/pre-commit.py .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

Sources: [resources/quality/git-hooks/pre-commit.py:1-274]()

### Development Workflow

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Run Pre-commit Hook"]
    E --> F["Run Tests"]
    F --> G["Create Pull Request"]
    G --> H["CI Pipeline Runs"]
    H --> I["Review and Address Feedback"]
    I --> J["Changes Merged"]
    
    E -- "Issues Found" --> D
    F -- "Tests Fail" --> D
    H -- "CI Fails" --> D
```

Sources: [resources/quality/git-hooks/pre-commit.py:1-274](), [.gitlab-ci.yml:1-163](), [.github/workflows/github-actions.yml:1-44]()

### Commit Guidelines

When making commits to Netzob:

1. Use clear, descriptive commit messages
2. Ensure all tests pass
3. Include tests for new functionality
4. Update documentation for API changes
5. Keep commits focused on a single change

Sources: [resources/quality/git-hooks/pre-commit.py:71-95]()

## Testing and Continuous Integration

### Running Tests

To run the test suite:

```bash
python setup.py test
```

For coverage reporting:

```bash
coverage run setup.py test
coverage report --include=src/netzob/* --omit='src/netzob/Inference/*,src/netzob/Import/*'
coverage html --include=src/netzob/* --omit='src/netzob/Inference/*,src/netzob/Import/*'
```

Sources: [.gitlab-ci.yml:102-105](), [.github/workflows/github-actions.yml:28-31]()

### Continuous Integration

Netzob uses both GitLab CI/CD and GitHub Actions for continuous integration:

```mermaid
flowchart TD
    A["Push / Pull Request"] --> B["CI Pipeline"]
    
    B --> C["Lint"]
    B --> D["Build"]
    B --> E["Test"]
    B --> F["Deploy"]
    
    C --> C1["flake8 linting"]
    
    D --> D1["Build for current host"]
    D --> D2["Build for all platforms"]
    
    E --> E1["Run test suite"]
    E --> E2["Generate coverage report"]
    
    F --> F1["Deploy application"]
    F --> F2["Deploy documentation"]
```

The CI pipeline includes:

1. **Lint Stage**: Code quality checks using flake8
2. **Build Stage**: Compiles Netzob for current and target platforms
3. **Test Stage**: Runs the test suite and generates coverage reports
4. **Deploy Stage**: Deploys the application and documentation (only for master/develop branches)

Sources: [.gitlab-ci.yml:1-163](), [.github/workflows/github-actions.yml:1-44]()

## Release Process

### Version Numbering

Netzob follows a version numbering scheme:

- Format: `MAJOR.MINOR.PATCH[.devN]`
- Example: `2.0.1.dev0` (development version after 2.0.0)
- Each version has a name (e.g., "ClimbingSquirrel")

Development versions have the `.devN` suffix. The version number is updated during the last commit before a tag release.

Sources: [src/netzob/release.py:38-46]()

### Release Steps

1. Update version number in `src/netzob/release.py`
2. Update the changelog in `NEWS.rst`
3. Update `AUTHORS.txt` if needed
4. Create a tag with the version number
5. Build and upload packages to PyPI

Sources: [src/netzob/release.py:38-46](), [NEWS.rst:1-232](), [AUTHORS.txt:1-48]()

## Documentation

Documentation is built using Sphinx:

```bash
sphinx-build -b html doc/documentation/source/ doc/documentation/build/
```

The documentation is automatically built and deployed to GitHub Pages during the CI process.

Sources: [.github/workflows/github-actions.yml:32-43]()

## Project Contributors

The main authors of Netzob are:
- Georges Bossert
- Frédéric Guihéry

Additional contributors are listed in the [AUTHORS.txt]() file.

Sources: [src/netzob/release.py:66-85](), [AUTHORS.txt:1-48]()

---

