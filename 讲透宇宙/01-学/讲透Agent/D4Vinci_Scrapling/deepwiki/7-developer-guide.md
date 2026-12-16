<!-- source: DeepWiki mcp.deepwiki.com · repo D4Vinci/Scrapling · page 7 Developer Guide · fetched 2026-11-13 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/code-quality.yml](.github/workflows/code-quality.yml)
- [.github/workflows/release-and-publish.yml](.github/workflows/release-and-publish.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [tests/requirements.txt](tests/requirements.txt)
- [tox.ini](tox.ini)

</details>



This document provides a high-level overview of the development setup, testing strategies, project configuration, CI/CD pipelines, and documentation generation for Scrapling. This guide is intended for contributors who need to understand the development workflow and maintain code quality standards. 

For deep technical details, see the child pages:
- [Testing](#7.1)
- [Project Configuration and Build](#7.2)
- [CI/CD and Release Process](#7.3)
- [Documentation System](#7.4)
- [Contributing and Project Governance](#7.5)

---

## Testing

Scrapling uses `pytest` and `tox` managed via GitHub Actions to execute test suites across Python 3.10 through 3.13 [tox.ini:7-7] [.github/workflows/tests.yml:38-60](). The test suite is divided into sequential browser/asyncio stages and parallel unit tests to prevent race conditions and event loop collisions [tox.ini:17-23]().

### Test Infrastructure Overview

**Diagram: Test Execution and Environment Architecture**
```mermaid
graph TB
    subgraph "Environment_Configuration"
        ToxConfig["tox.ini"]
        TestReqs["tests/requirements.txt"]
    end
    
    subgraph "Execution_Stages"
        BrowserStage["Browser Tests<br/>pytest -m browser"]
        AsyncStage["Asyncio Tests<br/>pytest -m asyncio and not browser"]
        ParallelStage["Unit Tests<br/>pytest -n auto"]
    end
    
    subgraph "Dependencies"
        PlaywrightPkg["playwright==1.62.0"]
        PatchrightPkg["patchright==1.62.1"]
        XDistPkg["pytest-xdist"]
    end
    
    ToxConfig --> BrowserStage
    ToxConfig --> AsyncStage
    ToxConfig --> ParallelStage
    TestReqs --> PlaywrightPkg
    TestReqs --> PatchrightPkg
    TestReqs --> XDistPkg
```
**Sources:**
- [tox.ini:7-23]()
- [tests/requirements.txt:1-9]()

For complete documentation on test layouts, fixture management, and CI caching strategies, see [Testing](#7.1).

---

## Project Configuration and Build

Project metadata, packaging definitions, and dependency extras are managed through modern Python build systems.

### Project Configuration Architecture

**Diagram: Package Configuration and Dependency Layers**
```mermaid
graph TB
    subgraph "Build_System"
        PyProject["pyproject.toml"]
        BuildBackend["setuptools.build_meta"]
    end
    
    subgraph "Dependency_Groups"
        CoreDeps["Core Requirements<br/>lxml, cssselect, orjson"]
        FetchersExtra["[fetchers] Extra<br/>playwright, patchright, curl_cffi"]
        AIExtra["[ai] Extra<br/>mcp, markdownify"]
        ShellExtra["[shell] Extra<br/>IPython, markdownify"]
    end
    
    PyProject --> BuildBackend
    PyProject --> CoreDeps
    PyProject --> FetchersExtra
    PyProject --> AIExtra
    PyProject --> ShellExtra
```
**Sources:**
- [pyproject.toml:1-113]()

For details on static versioning, build extras, linter configurations (`ruff`, `bandit`, `mypy`, `pyright`), and Dockerfile setups, see [Project Configuration and Build](#7.2).

---

## CI/CD and Release Process

Continuous integration is handled by specialized GitHub Actions workflows that validate code quality, test matrix compatibility, and package publishing [:.github/workflows/tests.yml:1-141]() [:.github/workflows/code-quality.yml:1-191]() [:.github/workflows/release-and-publish.yml:1-74]().

### Workflow Pipeline Overview

**Diagram: CI Workflows and Release Automation**
```mermaid
graph TB
    subgraph "Triggers"
        PushEvent["Push / Pull Request to main or dev"]
    end
    
    subgraph "Workflows"
        TestsWorkflow[".github/workflows/tests.yml"]
        QualityWorkflow[".github/workflows/code-quality.yml"]
        ReleaseWorkflow[".github/workflows/release-and-publish.yml"]
    end
    
    subgraph "Validation_Tools"
        BanditTool["bandit"]
        RuffTool["ruff check/format"]
        MypyTool["mypy & pyright"]
        ToxRunner["tox"]
    end
    
    PushEvent --> TestsWorkflow
    PushEvent --> QualityWorkflow
    
    QualityWorkflow --> BanditTool
    QualityWorkflow --> RuffTool
    QualityWorkflow --> MypyTool
    
    TestsWorkflow --> ToxRunner
```
**Sources:**
- [.github/workflows/tests.yml:1-35]()
- [.github/workflows/code-quality.yml:1-40]()
- [.github/workflows/release-and-publish.yml:1-15]()

For comprehensive details on workflow caching, security scans, and PyPI publishing mechanisms, see [CI/CD and Release Process](#7.3).

---

## Documentation System

Scrapling utilizes `mkdocstrings` and localized Markdown templates to compile user guides and API references. 

For information regarding Read the Docs integration, theme overrides, assets, and localization structures under `docs/locales`, see [Documentation System](#7.4).

---

## Contributing and Project Governance

Community contributions are welcomed under defined codes of conduct, AI disclosure policies, and structured PR workflows.

For details on `CONTRIBUTING.md`, issue templates, roadmap tracking, and changelogs, see [Contributing and Project Governance](#7.5).

---

