<!-- source: DeepWiki mcp.deepwiki.com · repo google/sentencepiece · page 7 Versioning and Releases · fetched 2026-11-19 -->

# Versioning and Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [VERSION.txt](VERSION.txt)
- [python/src/sentencepiece/_version.py](python/src/sentencepiece/_version.py)

</details>



This document describes the versioning scheme, release process, and contribution guidelines used by SentencePiece. It covers how version numbers are managed across the C++ and Python components, where version information is stored in the codebase, the automated workflows for building and releasing packages, and how developers can contribute to the repository.

## Versioning Scheme and Version Files

SentencePiece employs a unified versioning approach where the C++ library and Python bindings share a synchronized version number following semantic versioning (`MAJOR.MINOR.PATCH`). 

The version number is declared centrally and mirrored across build configurations:
- `VERSION.txt`: Stores the master version string for the C++ library and build systems [VERSION.txt:1]().
- `python/src/sentencepiece/_version.py`: Defines `__version__` for the Python package runtime [python/src/sentencepiece/_version.py:1]().

```mermaid
flowchart TD
    subgraph "Version Files (Code Entity Space)"
        VT["VERSION.txt<br>VERSION.txt:1"]
        PYV["_version.py<br>python/src/sentencepiece/_version.py:1"]
    end
    
    subgraph "Build Integration"
        CMAKE["CMake Build System"]
        SETUP["Setuptools / cibuildwheel"]
    end
    
    VT -->|"Reads version"| CMAKE
    VT -->|"Synchronized to"| PYV
    PYV -->|"Read at runtime"| SETUP
```

Sources: [VERSION.txt:1](), [python/src/sentencepiece/_version.py:1]()

## Release Process and Automation

Releases are managed via GitHub Actions workflows triggered by pushing version tags (e.g., `v0.2.3`) to the repository. Dependabot also automates monthly dependency updates for GitHub Actions and pip packages [.github/dependabot.yml:1-23]().

### Release Workflow and Automation Overview

When a tag matching `v*` is pushed, workflows execute to compile and package binaries across multiple operating systems and architectures. Contributions and bug reports are managed via structured GitHub issue templates like `bug_report.md` [.github/ISSUE_TEMPLATE/bug_report.md:1-28]() and `feature_request.md` [.github/ISSUE_TEMPLATE/feature_request.md:1-14]().

```mermaid
flowchart TD
    subgraph "Trigger"
        TAG["Git Tag<br>refs/tags/v*"]
    end
    
    subgraph "Issue Templates"
        BUG["bug_report.md<br>.github/ISSUE_TEMPLATE/bug_report.md:1-29"]
        FEAT["feature_request.md<br>.github/ISSUE_TEMPLATE/feature_request.md:1-15"]
    end
    
    subgraph "Artifact Output"
        WHL[".whl Binary Packages"]
        SDIST[".tar.gz Source Dist"]
        CPP[".7z C++ Archives"]
    end
    
    TAG -- "Release trigger" --> WHL
    BUG -.->|"Guides reporting"| TAG
    FEAT -.->|"Guides requests"| TAG
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-28](), [.github/ISSUE_TEMPLATE/feature_request.md:1-14](), [.github/dependabot.yml:1-23]()

## Contribution Guidelines

Contributing to SentencePiece requires adherence to code style, testing standards, and licensing agreements defined in `CONTRIBUTING.md` and pull request templates.

### Contributor License Agreement (CLA)
Before any code contribution can be merged, contributors must sign the Google Individual Contributor License Agreement (CLA) or Corporate CLA, ensuring copyright ownership and distribution rights [CONTRIBUTING.md:4-12]().

### Pull Request Workflow
1. **Issues First**: Before starting on a larger contribution, it is recommended to get in touch through the issue tracker to discuss ideas and guidance [CONTRIBUTING.md:13-16]().
2. **Code Reviews**: All submissions, including those from project members, require review via GitHub pull requests [CONTRIBUTING.md:18-20]().

```mermaid
flowchart TD
    subgraph "Contribution Lifecycle"
        IDEA["Contribution Idea"]
        ISSUE["Discuss on GitHub Issue"]
        CLA["Sign Google CLA<br>CONTRIBUTING.md:4-12"]
        PR["Submit Pull Request"]
        REVIEW["Code Review by Maintainers<br>CONTRIBUTING.md:18-20"]
    end
    
    IDEA --> ISSUE
    ISSUE --> CLA
    CLA --> PR
    PR --> REVIEW
```

Sources: [CONTRIBUTING.md:1-24]()

---

