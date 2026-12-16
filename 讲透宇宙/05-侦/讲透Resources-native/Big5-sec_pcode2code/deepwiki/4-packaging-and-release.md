<!-- source: DeepWiki mcp.deepwiki.com · repo Big5-sec/pcode2code · page 4 Packaging and Release · fetched 2026-11-16 -->

# Packaging and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page provides a high-level overview of how the `pcode2code` codebase is packaged, versioned, distributed, and maintained for quality. The project relies on standard Python setuptools configurations, automated version tracking, static analysis tools, and explicit licensing requirements to ensure reliable distribution via PyPI and source control. 

For detailed technical breakdowns of individual configuration files and release procedures, refer to the child pages:
- [setup.py and Distribution Metadata](#4.1)
- [Versioning, Linting and Licensing](#4.2)

---

## 4.1. setup.py and Distribution Metadata

The distribution metadata and installation requirements for `pcode2code` are orchestrated via `setup.py` [setup.py:1-56](). This script defines core package attributes such as the author identity, license, supported Python versions, package find rules, and external dependencies—notably the `pcodedmp` parsing library [setup.py:14](). 

Additionally, `setup.py` registers a command-line interface (CLI) entry point (`pcode2code=pcode2code.pcode2code:main`) [setup.py:37-41](), allowing users to run the decompiler directly from the shell once installed.

### Package Entry Point and Dependency Mapping

```mermaid
graph TD
    subgraph "Packaging Space"
        SetupPy["setup.py"]
        ConsoleScripts["console_scripts entry_point"]
        InstallReqs["install_requires=['pcodedmp']"]
    end
    subgraph "Code Entity Space"
        MainEntry["pcode2code.pcode2code:main"]
        PackageRoot["pcode2code/ package"]
    end
    SetupPy -->|defines| ConsoleScripts
    ConsoleScripts -->|maps to| MainEntry
    SetupPy -->|declares| InstallReqs
    SetupPy -->|discovers| PackageRoot
```

Sources: `setup.py` [setup.py:1-56]()

For comprehensive details on setuptools options, entrypoints, Python version constraints, and MANIFEST inclusion rules, see [setup.py and Distribution Metadata](#4.1).

---

## 4.2. Versioning, Linting and Licensing

Project version propagation, code linting standards, wheel building configurations, and licensing compliance are governed by `setup.cfg` [setup.cfg:1-22](). The repository uses `bumpversion` to automatically synchronize version strings across `setup.py` and `pcode2code/__init__.py`. Code style and quality are maintained via `flake8` rules, while packaging targets are optimized for universal wheel distribution.

### Version Propagation and Quality Control

```mermaid
graph TD
    subgraph "Configuration Space"
        SetupCfg["setup.cfg"]
        BumpVersion["[bumpversion] block"]
        Flake8Config["[flake8] block"]
        WheelConfig["[bdist_wheel] universal=1"]
    end
    subgraph "Target Code Entities"
        SetupPyVersion["setup.py version='0.1.1'"]
        InitVersion["pcode2code/__init__.py __version__"]
    end
    SetupCfg -->|contains| BumpVersion
    BumpVersion -->|updates| SetupPyVersion
    BumpVersion -->|updates| InitVersion
    SetupCfg -->|contains| Flake8Config
    SetupCfg -->|contains| WheelConfig
```

Sources: `setup.cfg` [setup.cfg:1-22](), `setup.py` [setup.py:54]()

For deeper insights into bumpversion automation, flake8 exclusions, universal wheel flags, and GNU General Public License v3 (GPLv3) obligations, see [Versioning, Linting and Licensing](#4.2).

---

