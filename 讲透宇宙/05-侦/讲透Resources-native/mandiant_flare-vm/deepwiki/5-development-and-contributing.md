<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-vm · page 5 Development and Contributing · fetched 2026-11-16 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/linter.yml](.github/workflows/linter.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [scripts/lint.ps1](scripts/lint.ps1)

</details>



This guide explains how to contribute to the FLARE-VM project, including the development workflow, coding standards, and issue reporting process. It's intended for developers who want to enhance FLARE-VM by fixing bugs, adding new features, or improving documentation. For information about using FLARE-VM as an end user, see [FLARE-VM Overview](#1).

## Repository Structure

FLARE-VM's codebase is split across two separate repositories, each serving a different purpose in the project ecosystem:

```mermaid
flowchart TD
    subgraph "FLARE-VM Project"
        A["FLARE-VM Repository
        (Installation & Configuration)"] --- B["VM-Packages Repository
        (Tool Packages)"]
    end
    
    A --> |"references"| C["config.xml
    (Package Configuration)"]
    
    B --> |"provides"| D["Chocolatey Packages
    (*.nupkg)"]
    
    C --> |"specifies"| D
    
    E["User Installation"] --> |"runs"| F["install.ps1"]
    
    F --> |"uses"| C
    F --> |"installs from"| D
```

### Main Repositories

1. **FLARE-VM Repository** (https://github.com/mandiant/flare-vm)
   - Contains the main installation script (`install.ps1`)
   - Configuration files (`config.xml`, `CustomStartLayout.xml`)
   - VirtualBox automation utilities
   - Issues related to installation process and configuration

2. **VM-Packages Repository** (https://github.com/mandiant/VM-Packages)
   - Contains the source code for all tool packages
   - Shared between FLARE-VM and CommandoVM
   - Issues related to specific tools or packages

When contributing, it's important to target the correct repository based on what you're trying to improve or fix.

Sources: [CONTRIBUTING.md:8-15](), [README.md:129-132]()

## Issue Reporting

Before opening an issue, determine whether it's related to the installer/configuration or to a specific package to ensure it's reported in the correct repository.

### Reporting Installer Issues

For issues related to the FLARE-VM installation script or configuration:

1. Check the logs to identify the error:
   - `%VM_COMMON_DIR%\log.txt`
   - `%PROGRAMDATA%\chocolatey\logs\chocolatey.log`
   - `%LOCALAPPDATA%\Boxstarter\boxstarter.log`

2. [Create an issue in the FLARE-VM repository](https://github.com/mandiant/flare-vm/issues/new/choose)
   - Use the appropriate issue template
   - Include all requested information about your environment

### Reporting Package Issues

For issues related to specific tools or packages:

1. Identify the problematic package from the logs
2. [Create an issue in the VM-Packages repository](https://github.com/mandiant/VM-Packages/issues/new/choose)
   - Use the appropriate issue template
   - Include detailed information about the issue

```mermaid
flowchart TD
    A["Encounter an Issue"] --> B{"Identify Issue Type"}
    
    B -->|"Installation Script"| C["Check Installation Logs"]
    B -->|"Specific Package"| D["Check Package Logs"]
    
    C --> E["Create Issue in FLARE-VM Repository"]
    D --> F["Create Issue in VM-Packages Repository"]
    
    E --> G["Provide Environment Details
    VM version, Windows version, etc."]
    
    F --> H["Provide Package Details
    Package name, version, error details"]
```

Sources: [README.md:133-162](), [CONTRIBUTING.md:16-19]()

## Development Environment Setup

To contribute to FLARE-VM, you'll need to set up a development environment that allows you to test your changes.

### Requirements

- Windows 10+ virtual machine (for testing)
- PowerShell 5+
- Git
- Python 3.6+ (for VirtualBox automation scripts)
- Code editor (e.g., Visual Studio Code)

### Setting Up Local Development

1. Fork the appropriate repository (FLARE-VM or VM-Packages)
2. Clone your fork to your local machine
3. Create a branch for your changes
4. Make your changes following the coding standards
5. Test your changes
6. Commit and push your changes
7. Submit a pull request

Sources: [README.md:8-19]()

## Coding Standards and Linting

FLARE-VM enforces coding standards through automated linting tools that run on every push and pull request.

### Python Code Standards

For Python files (primarily the VirtualBox automation scripts):

| Tool | Purpose | Configuration |
|------|---------|---------------|
| Black | Code formatting | Line length: 120 |
| Flake8 | Code style checking | Max line length: 150 |
| isort | Import sorting | Profile: black, Line length: 120 |

### PowerShell Code Standards

PowerShell code is linted using PSScriptAnalyzer, with certain rules excluded to maintain readability:

- Excluded rules include:
  - `PSAvoidUsingPlainTextForPassword`
  - `PSAvoidUsingConvertToSecureStringWithPlainText`
  - `PSAvoidUsingWriteHost`
  - And others as defined in [scripts/lint.ps1:2]()

### Running Linters Locally

Before submitting a pull request, you should run the same linters that will be executed by the GitHub workflow:

```powershell
# For PowerShell files
./scripts/lint.ps1

# For Python files
pip install black==25.* isort==6.* flake8==7.*
black --line-length=120 --check --diff .
flake8 --max-line-length=150
isort --check --diff --profile black --line-length=120 .
```

Sources: [.github/workflows/linter.yml:1-28](), [scripts/lint.ps1:1-18]()

## Continuous Integration

FLARE-VM uses GitHub Actions for continuous integration to ensure code quality.

```mermaid
flowchart TD
    A["Developer Creates PR"] --> B["GitHub Actions
    Workflow Triggered"]
    
    B --> C["Checkout Code"]
    C --> D["Install Dependencies"]
    
    D --> E["Run Black"]
    D --> F["Run Flake8"]
    D --> G["Run isort"]
    D --> H["Run PowerShell Linter"]
    
    E & F & G & H --> I{"All Checks Pass?"}
    
    I -->|"Yes"| J["PR Ready for Review"]
    I -->|"No"| K["Fix Issues"]
    
    K --> A
```

The CI workflow runs on Windows Server 2022 and performs the following checks:

1. Code checkout
2. Installation of dependencies (black, isort, flake8)
3. Python code linting with black, flake8, and isort
4. PowerShell code linting with PSScriptAnalyzer

Pull requests must pass all linting checks before they can be merged.

Sources: [.github/workflows/linter.yml:1-28]()

## Git Practices

FLARE-VM uses specific Git configuration for consistent file handling across different operating systems.

### Line Endings

The repository uses `.gitattributes` to ensure consistent line endings:

- PowerShell files (`.ps1`, `.psm1`, `.psd1`, etc.) always use CRLF line endings
- Text files are normalized according to Git's `core.autocrlf` setting

This configuration helps maintain consistency when working with Windows-specific files across different platforms.

### File Types to Ignore

Certain file types are ignored via `.gitignore`:

- Compiled files (`.com`, `.class`, `.o`, `.so`)
- Package files (`.7z`, `.dmg`, `.nupkg`, etc.)
- Logs and databases
- OS generated files
- IDE-specific files (PyCharm, VS Code)

Sources: [.gitattributes:1-20](), [.gitignore:1-43]()

## Contributing Code

### Contribution Process

1. **Identify the correct repository**:
   - FLARE-VM for installer and configuration changes
   - VM-Packages for tool package changes

2. **Follow the GitHub workflow**:
   - Fork the repository
   - Create a feature branch
   - Make your changes
   - Run linters locally
   - Submit a pull request

3. **Code review**:
   - A project maintainer will review your PR
   - Address any feedback
   - Once approved, your PR will be merged

### Contributor License Agreement

Before your contribution can be accepted, you must sign the Google Contributor License Agreement (CLA):

1. Visit https://cla.developers.google.com/
2. Sign the agreement (individual or corporate)
3. Link your GitHub account

Note that if you or your employer have already signed the Google CLA for another project, you likely don't need to sign it again.

### Community Guidelines

FLARE-VM follows [Google's Open Source Community Guidelines](https://opensource.google/conduct), which emphasize respect, constructive communication, and collaborative problem-solving.

Sources: [CONTRIBUTING.md:21-33]()

## Package Development

For contributing new tool packages or modifying existing ones, please refer to the [VM-Packages wiki](https://github.com/mandiant/VM-Packages/wiki) for detailed documentation and contribution guides.

The process for package development is covered in detail in the VM-Packages repository, which includes guidelines for creating, testing, and submitting new packages.

Sources: [CONTRIBUTING.md:13-15]()

---

