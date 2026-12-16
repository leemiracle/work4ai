<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/mixmatch · page 9 Project Infrastructure · fetched 2026-11-24 -->

# Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [libml/__init__.py](libml/__init__.py)

</details>



This document covers the organizational and structural aspects of the MixMatch repository, including project layout, licensing, contribution guidelines, and development environment setup. For information about running experiments and reproducing results, see [Experiment Management](#8). For installation and basic setup instructions, see [Getting Started](#2).

## Project Structure

The MixMatch repository follows a modular organization that separates core library code, algorithm implementations, experiment scripts, and supporting infrastructure.

### Directory Layout

```mermaid
graph TD
    ROOT["mixmatch/"] --> LIBML["libml/"]
    ROOT --> RUNS["runs/"]
    ROOT --> PRIVACY["privacy/"]
    ROOT --> FS["fully_supervised/"]
    ROOT --> EXPERIMENTS["experiments/"]
    ROOT --> CONFIGS[".gitignore, LICENSE, CONTRIBUTING.md"]
    
    LIBML --> LIBCORE["Core Framework Files"]
    LIBCORE --> DATA["data.py"]
    LIBCORE --> MODELS["models.py"] 
    LIBCORE --> TRAIN["train.py"]
    LIBCORE --> UTILS["utils.py"]
    LIBCORE --> LAYERS["layers.py"]
    LIBCORE --> DATAPAIR["data_pair.py"]
    
    RUNS --> SHELLSCRIPTS["Experiment Shell Scripts"]
    SHELLSCRIPTS --> CIFAR["cifar10.sh"]
    SHELLSCRIPTS --> SVHN["svhn.sh"]
    SHELLSCRIPTS --> STL["stl10.sh"]
    
    PRIVACY --> PRIVACYRUNS["privacy/runs/"]
    PRIVACYRUNS --> PRIVACYSCRIPTS["Privacy Experiment Scripts"]
    
    FS --> FSLIB["fully_supervised/lib/"]
    FSLIB --> FSTRAIN["train.py"]
    
    EXPERIMENTS --> EXPDATA["Generated Experiment Data"]
    EXPDATA --> CHECKPOINTS["Model Checkpoints"]
    EXPDATA --> LOGS["TensorBoard Logs"]
    EXPDATA --> RESULTS["Result Statistics"]
```

**Sources:** [.gitignore:1-7]()

### Core Infrastructure Files

The repository includes several key infrastructure files that define project governance and development workflow:

| File | Purpose | Key Contents |
|------|---------|-------------|
| `LICENSE` | Legal framework | Apache License 2.0 terms |
| `CONTRIBUTING.md` | Contribution process | CLA requirements, code review process |
| `.gitignore` | Version control | Excludes `*.pyc`, `.idea`, `experiments/`, `3rdparty/`, `gpumux/` |
| `libml/__init__.py` | Package initialization | Copyright header template |

**Sources:** [LICENSE:1-203](), [CONTRIBUTING.md:1-29](), [.gitignore:1-7](), [libml/__init__.py:1-14]()

## Licensing Framework

The project operates under the Apache License 2.0, which provides broad permissions for use, modification, and distribution while maintaining copyright protection.

### Copyright Structure

```mermaid
graph LR
    APACHE["Apache License 2.0"] --> PERMISSIONS["Permissions"]
    APACHE --> CONDITIONS["Conditions"]
    APACHE --> LIMITATIONS["Limitations"]
    
    PERMISSIONS --> USE["Commercial Use"]
    PERMISSIONS --> MODIFY["Modification"]
    PERMISSIONS --> DISTRIBUTE["Distribution"]
    PERMISSIONS --> SUBLICENSE["Sublicensing"]
    
    CONDITIONS --> INCLUDE_LICENSE["Include License"]
    CONDITIONS --> INCLUDE_COPYRIGHT["Include Copyright"]
    CONDITIONS --> DOCUMENT_CHANGES["Document Changes"]
    
    LIMITATIONS --> LIABILITY["No Liability"]
    LIMITATIONS --> WARRANTY["No Warranty"]
    LIMITATIONS --> TRADEMARK["No Trademark Rights"]
```

Each source file in the `libml/` package includes a standardized copyright header:

```python
# Copyright 2019 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
```

**Sources:** [LICENSE:1-203](), [libml/__init__.py:1-14]()

## Contributing Process

The project follows Google's standard open source contribution workflow with specific requirements for code review and legal compliance.

### Contribution Workflow

```mermaid
flowchart TD
    START["Contributor"] --> CLA_CHECK{"CLA Signed?"}
    CLA_CHECK -->|No| SIGN_CLA["Sign CLA at cla.developers.google.com"]
    CLA_CHECK -->|Yes| FORK["Fork Repository"]
    SIGN_CLA --> FORK
    
    FORK --> BRANCH["Create Feature Branch"]
    BRANCH --> DEVELOP["Implement Changes"]
    DEVELOP --> TEST["Run Tests"]
    TEST --> COMMIT["Commit Changes"]
    COMMIT --> PUSH["Push to Fork"]
    PUSH --> PR["Create Pull Request"]
    
    PR --> REVIEW["Code Review Process"]
    REVIEW --> APPROVED{"Approved?"}
    APPROVED -->|No| REVISE["Address Feedback"]
    REVISE --> REVIEW
    APPROVED -->|Yes| MERGE["Merge to Main"]
    
    MERGE --> GUIDELINES["Follow Community Guidelines"]
    GUIDELINES --> END["Contribution Complete"]
```

### Key Requirements

1. **Contributor License Agreement (CLA)**: All contributors must sign Google's CLA before any contributions can be accepted
2. **Code Review**: All submissions require review via GitHub pull requests
3. **Community Guidelines**: Must follow [Google's Open Source Community Guidelines](https://opensource.google.com/conduct/)

The CLA system handles copyright retention while granting Google permission to use and redistribute contributions as part of the project.

**Sources:** [CONTRIBUTING.md:1-29]()

## Development Environment

### Version Control Configuration

The `.gitignore` file excludes several categories of files to maintain a clean repository:

- **Build Artifacts**: `*.pyc` (compiled Python bytecode), `*.iml` (IntelliJ module files)
- **IDE Configuration**: `.idea` (IntelliJ IDEA configuration directory)
- **Generated Content**: `experiments/` (experiment outputs), `3rdparty/` (third-party dependencies)
- **External Tools**: `gpumux/` (GPU multiplexing utilities)

This configuration ensures that only source code and essential configuration files are tracked in version control, while generated data and local development artifacts remain excluded.

**Sources:** [.gitignore:1-7]()

### Package Structure

The `libml` package serves as the core library with a minimal `__init__.py` that establishes the copyright framework:

```python
# Copyright 2019 Google LLC
# Licensed under the Apache License, Version 2.0
```

This pattern is replicated across all source files in the library, ensuring consistent licensing attribution throughout the codebase.

**Sources:** [libml/__init__.py:1-14]()

## Project Governance

### Open Source Model

The MixMatch project operates as a Google Research open source release, following established patterns for academic research code:

- **Research Focus**: Designed primarily for reproducing and extending published research results
- **Community Contributions**: Welcomes external contributions through the standard GitHub workflow
- **Maintenance Model**: Maintained primarily by Google Research team with community input

### Quality Assurance

The project employs several mechanisms to maintain code quality:

- **Mandatory Code Review**: All changes require review before merging
- **Legal Compliance**: CLA requirement ensures proper copyright handling
- **Community Standards**: Adherence to Google's open source community guidelines

**Sources:** [CONTRIBUTING.md:1-29](), [LICENSE:1-203]()