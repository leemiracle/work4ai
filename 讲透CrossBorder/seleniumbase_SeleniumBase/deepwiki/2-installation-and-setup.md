<!-- source: DeepWiki mcp.deepwiki.com · repo seleniumbase/SeleniumBase · page 2 Installation and Setup · fetched 2026-11-17 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [help_docs/how_it_works.md](help_docs/how_it_works.md)
- [help_docs/install.md](help_docs/install.md)
- [help_docs/js_package_manager.md](help_docs/js_package_manager.md)
- [help_docs/locale_codes.md](help_docs/locale_codes.md)
- [mkdocs_build/requirements.txt](mkdocs_build/requirements.txt)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [seleniumbase/__version__.py](seleniumbase/__version__.py)
- [setup.py](setup.py)

</details>



This page provides a high-level overview of installing and configuring SeleniumBase. It covers the package distribution system, dependency management, driver setup, and project scaffolding.

For deep technical details on specific topics, refer to the child pages linked in each section.

## Package Installation

SeleniumBase is distributed via PyPI and can be installed using standard Python package managers. It supports multiple installation modes, including standard, editable (for development), and branch-specific installs.

```mermaid
graph TD
    subgraph "Installation Sources"
        pypi["PyPI (Standard)"]
        git_local["Git Clone (Local)"]
        git_remote["GitHub Branch"]
    end

    subgraph "Install Commands"
        pip_std["pip install seleniumbase"]
        pip_e["pip install -e ."]
        pip_branch["pip install git+url@branch"]
    end

    pypi --> pip_std
    git_local --> pip_e
    git_remote --> pip_branch

    pip_std --> installed["SeleniumBase Environment"]
    pip_e --> installed
    pip_branch --> installed
```

The versioning is managed in `seleniumbase/__version__.py` [setup.py:27-30](), and the installation process handles package metadata and entry points.

For details, see [Package Installation](#2.1).

Sources: [setup.py:27-30](), [help_docs/install.md:5-44]()

## Dependencies and Requirements

SeleniumBase manages a robust set of dependencies tailored to the user's Python version [requirements.txt:1-65](). It utilizes core requirements for basic functionality and supports optional extras groups for features like Allure reporting, Playwright integration, MCP servers, and GUI automation.

| Dependency Type | Key Packages | Purpose |
| :--- | :--- | :--- |
| **Core** | `selenium`, `pytest`, `beautifulsoup4`, `requests` | Web automation and testing |
| **CDP & Async** | `mycdp`, `trio`, `websockets` | Chrome DevTools Protocol and async execution |
| **Drivers & Display** | `sbvirtualdisplay` | Headless GUI management |
| **Optional Extras** | `allure-pytest`, `playwright`, `pyautogui` | Reporting, alternative engines, and automation helpers |

For details, see [Dependencies and Requirements](#2.2).

Sources: [requirements.txt:1-65]()

## WebDriver Installation

SeleniumBase simplifies driver management. While it can automatically download drivers as needed, users can manually trigger downloads using the CLI via `sbase get` or `seleniumbase get`.

```mermaid
graph LR
    cli["sbase get"] -- "driver_name" --> downloader["Driver Downloader"]
    downloader -- "Downloads to" --> sbase_drivers["seleniumbase/drivers/"]
    
    subgraph "Supported Drivers"
        chrome["chromedriver / cft / chs"]
        firefox["geckodriver"]
        edge["edgedriver"]
    end
    
    downloader -.-> chrome
    downloader -.-> firefox
    downloader -.-> edge
```

For details, see [WebDriver Installation](#2.3).

Sources: [setup.py:1-158](), [pyproject.toml:34-63]()

## Project Initialization

To help users get started quickly, SeleniumBase provides scaffolding commands. These commands generate the necessary directory structures and boilerplate files for a new automation project.

*   `sbase mkdir`: Creates a new project folder with configuration files (`pytest.ini`, `setup.cfg`).
*   `sbase mkfile`: Generates a boilerplate test file.

These tools ensure that `pytest` configuration and environment settings are correctly placed for test discovery [pyproject.toml:68-84]().

For details, see [Project Initialization](#2.4).

Sources: [pyproject.toml:68-84]()

## Docker Deployment

For CI/CD environments, SeleniumBase provides containerization support. This includes running tests inside Linux containers using virtual displays to support headless browser execution.

```mermaid
graph TB
    subgraph "Docker Container"
        os["Linux OS"]
        sb_pkg["SeleniumBase Package"]
        v_display["sbvirtualdisplay (Xvfb)"]
        browser["Browser (Chrome/Firefox)"]
    end

    sb_pkg --> v_display
    v_display --> browser
    browser --> tests["Test Execution"]
```

The framework is fully compatible with parallel execution drivers and container runtimes.

For details, see [Docker Deployment](#2.5).

Sources: [requirements.txt:16]()

---

