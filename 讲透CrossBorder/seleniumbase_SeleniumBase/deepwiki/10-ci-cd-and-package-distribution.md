<!-- source: DeepWiki mcp.deepwiki.com · repo seleniumbase/SeleniumBase · page 10 CI/CD and Package Distribution · fetched 2026-11-17 -->

# CI/CD and Package Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-nightly-mac.yml](.github/workflows/python-nightly-mac.yml)
- [.github/workflows/python-nightly-ubuntu.yml](.github/workflows/python-nightly-ubuntu.yml)
- [.github/workflows/python-nightly-windows.yml](.github/workflows/python-nightly-windows.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [azure-pipelines.yml](azure-pipelines.yml)
- [examples/iframe_tests.py](examples/iframe_tests.py)
- [examples/unit_tests/ReadMe.md](examples/unit_tests/ReadMe.md)
- [examples/unit_tests/verify_framework.py](examples/unit_tests/verify_framework.py)
- [mkdocs_build/requirements.txt](mkdocs_build/requirements.txt)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [seleniumbase/__version__.py](seleniumbase/__version__.py)
- [setup.py](setup.py)

</details>



This page documents the continuous integration, continuous delivery, and package distribution infrastructure for SeleniumBase. It covers the release pipeline, automated testing workflows across platforms, containerization, and cloud deployment integrations.

For information about Docker-based deployment from a user perspective, see [Docker Deployment](#2.5). For information about package installation, see [Package Installation](#2.1).

---

## Package Building and Publishing

SeleniumBase is distributed as a Python package via PyPI. The package metadata, dependencies, and build configuration are defined in `setup.py`.

### Version Management
The framework uses a central versioning pattern where the version string is defined in `seleniumbase/__version__.py` and imported by `setup.py` [setup.py:27-30]().

### Publishing Workflow
The release process is initiated via `python setup.py publish`, which triggers a multi-step quality gate:
1.  **Manual Confirmation**: The user must explicitly confirm the release [setup.py:35-37]().
2.  **Environment Check**: Publishing requires Python 3.10 or higher [setup.py:38-42]().
3.  **Linting**: A `flake8` check is performed; any errors halt the release [setup.py:43-50]().
4.  **Build**: Uses the `build` module to generate source distributions (`sdist`) and wheels (`bdist_wheel`) [setup.py:71]().
5.  **Upload**: Uses `twine` to upload artifacts to PyPI, requiring valid credentials in `~/.pypirc` [setup.py:73]().

For details, see [Package Building and Publishing](#10.1).

**Sources:** [setup.py:27-73]()

---

## GitHub Actions Testing Pipeline

SeleniumBase utilizes GitHub Actions for robust CI across Windows, Ubuntu, and macOS.

### CI Build Workflow
The primary workflow `python-package.yml` runs on every pull request and push to the master branch [.github/workflows/python-package.yml:3-11](). It tests a matrix of Python versions from 3.10 to 3.15 [.github/workflows/python-package.yml:22]().

### Nightly Testing Matrix
To ensure long-term stability, SeleniumBase runs daily scheduled tests:
*   **Ubuntu**: Daily at 01:30 UTC [.github/workflows/python-nightly-ubuntu.yml:5]().
*   **macOS**: Daily at 01:40 UTC [.github/workflows/python-nightly-mac.yml:5]().
*   **Windows**: Daily at 01:50 UTC [.github/workflows/python-nightly-windows.yml:5]().

### Workflow Execution Steps
The pipeline standardizes environment setup and execution:
1.  **Environment Setup**: Installs dependencies from `requirements.txt` and the local package [.github/workflows/python-package.yml:31-37]().
2.  **Driver Management**: Uses `seleniumbase install chromedriver` to provision the environment [.github/workflows/python-package.yml:50-52]().
3.  **Execution**: Runs various suites including `verify_framework.py`, boilerplate tests, and BDD features using `behave` [.github/workflows/python-package.yml:62-94]().

For details, see [GitHub Actions Testing Pipeline](#10.2).

**Sources:** [.github/workflows/python-package.yml:3-94](), [.github/workflows/python-nightly-windows.yml:5](), [.github/workflows/python-nightly-ubuntu.yml:5](), [.github/workflows/python-nightly-mac.yml:5]()

---

## Docker Images and Containerization

SeleniumBase provides official Docker support to ensure consistent execution environments across different host systems.

### Container Structure
The framework includes a `Dockerfile` and a `docker-entrypoint.sh` script to manage the lifecycle of tests within a container. The setup ensures that all Linux dependencies, including `google-chrome-stable` and necessary Xvfb components, are present for headless execution.

### CI Integration
Docker builds are verified to ensure that the containerized environment correctly maps the `sbase` CLI and supports all core browser interactions.

For details, see [Docker Images and Containerization](#10.3).

**Sources:** [pyproject.toml:35-63]()

---

## Cloud and Jenkins Integration

SeleniumBase provides specialized integration guides and scripts for deploying automated testing servers on major cloud providers.

### Cloud Provider Support
*   **Google Cloud Platform (GCP)**: Instructions for launching Jenkins instances, cloning SeleniumBase, and running tests using Xvfb.
*   **Microsoft Azure**: Guides for using Azure Marketplace Jenkins images and setting up SSH port forwarding for secure access, alongside `azure-pipelines.yml`.

### Infrastructure Automation
Shell scripts are used by these cloud integrations to handle environment setup:
*   `Linuxfile.sh`: Installs system-level dependencies.
*   `Xvfb_launcher.sh`: Configures the virtual framebuffer for headless browser testing.
*   `jenkins_permissions.sh` / `tomcat_permissions.sh`: Manages user access rights for CI service accounts.

### Database Reporting
Integrations often leverage MySQL to store test results. SeleniumBase provides a schema in `create_db_tables.sql` to track test runs, durations, and outcomes.

For details, see [Cloud and Jenkins Integration](#10.4).

**Sources:** [azure-pipelines.yml:1-102]()

---

## CI/CD System Map

The following diagram maps the high-level CI/CD concepts to specific code entities and workflow files.

### Workflow and Distribution Logic
```mermaid
graph TD
    subgraph "Release Pipeline"
        PUBLISH["setup.py publish"] --> VERSION["seleniumbase/__version__.py"]
        PUBLISH --> LINT["flake8"]
        PUBLISH --> TWINE["twine upload"]
    end

    subgraph "GitHub Actions Workflows"
        PKG_YML[".github/workflows/python-package.yml"]
        NIGHT_W[".github/workflows/python-nightly-windows.yml"]
        NIGHT_U[".github/workflows/python-nightly-ubuntu.yml"]
    end

    subgraph "Test Verification"
        VERIFY["examples/unit_tests/verify_framework.py"]
    end

    PKG_YML --> VERIFY
    NIGHT_W --> VERIFY
```

**Sources:** [setup.py:27-73](), [.github/workflows/python-package.yml:3-94](), [.github/workflows/python-nightly-windows.yml:1-68]()

### Cloud Integration Flow
```mermaid
graph LR
    subgraph "Cloud Instance"
        INSTALL["pip install ."]
        SBASE_DEV["setup.py"]
    end

    subgraph "CI Server (Jenkins)"
        JOB["Freestyle Project"]
        SHELL["Execute Shell: pytest"]
    end

    subgraph "Pipelines"
        AZURE["azure-pipelines.yml"]
    end

    INSTALL --> SBASE_DEV
    SBASE_DEV --> JOB
    JOB --> SHELL
    AZURE --> JOB
```

**Sources:** [azure-pipelines.yml:1-102](), [setup.py:1-158]()

---

