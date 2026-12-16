<!-- source: DeepWiki mcp.deepwiki.com · repo kevoreilly/CAPEv2 · page 9 Configuration and Dependencies · fetched 2026-11-16 -->

# Configuration and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [custom/.gitignore](custom/.gitignore)
- [docs/book/src/installation/host/configuration.rst](docs/book/src/installation/host/configuration.rst)
- [docs/book/src/usage/rooter.rst](docs/book/src/usage/rooter.rst)
- [docs/book/src/usage/start.rst](docs/book/src/usage/start.rst)
- [lib/cuckoo/common/config.py](lib/cuckoo/common/config.py)
- [lib/cuckoo/common/constants.py](lib/cuckoo/common/constants.py)
- [tests/test_config.py](tests/test_config.py)

</details>



This page serves as a high-level guide to CAPEv2's configuration system, dependency management framework, and environment customization [lib/cuckoo/common/config.py:28-135](), [docs/book/src/installation/host/configuration.rst:5-28](). CAPEv2 utilizes a hierarchical INI configuration parser and modular directory trees to maintain and customize malware analysis pipelines.

As a parent page, this section provides an architectural overview. For deep technical details, refer to the child pages:
- [Configuration Files](#9.1) — Documenting `cuckoo.conf`, `processing.conf`, `reporting.conf`, `auxiliary.conf` structure and key options.
- [Dependency Management](#9.2) — Explaining package management, core dependencies, and requirements CI workflows.
- [Community Modules](#9.3) — Documenting community downloads, signatures, modules, and the `custom/` override tree.

---

## Configuration System

CAPEv2 manages runtime behavior through INI-style configuration files located under the `conf/` directory, backed by default templates (`conf/default/*.conf.default`) and user-supplied overrides [lib/cuckoo/common/config.py:123-126](). The configuration subsystem supports environment variable interpolation using the `%(ENV:VARIABLE)s` format, allowing secure injection of secrets like API keys without committing them to disk [lib/cuckoo/common/config.py:58-58](), [tests/test_config.py:130-155]().

To prevent configuration drift during updates, operators should maintain custom modifications inside the `custom/conf/` directory or modular `.conf.d/` subdirectories rather than editing default templates [docs/book/src/installation/host/configuration.rst:19-28]().

### Configuration Entity Relationships

Title: "Configuration System Mapping to Code Entities"
```mermaid
graph TB
    subgraph "Natural Language Space"
        DefaultTemplates["Default Configuration Templates"]
        UserOverrides["User Custom Overrides"]
        EnvInterpolation["Environment Variables"]
    end

    subgraph "Code Entity Space"
        BaseParser["_BaseConfig Class<br/>lib.cuckoo.common.config._BaseConfig"]
        ConfigClass["Config Class<br/>lib.cuckoo.common.config.Config"]
        ConfigMeta["ConfigMeta Metaclass<br/>lib.cuckoo.common.config.ConfigMeta"]
        GetFilesToRead["_get_files_to_read()<br/>lib.cuckoo.common.config.Config._get_files_to_read"]
        ReadFiles["_read_files()<br/>lib.cuckoo.common.config._BaseConfig._read_files"]
    end

    DefaultTemplates --> GetFilesToRead
    UserOverrides --> GetFilesToRead
    EnvInterpolation --> ReadFiles

    GetFilesToRead --> ConfigClass
    ConfigClass -- "inherits" --> BaseParser
    ConfigClass -- "managed by" --> ConfigMeta
    ReadFiles -- "parses INI" --> BaseParser
```
*Figure 1: Bridging Configuration Concepts to `lib.cuckoo.common.config` Entities.*

Sources: [lib/cuckoo/common/config.py:28-135](), [docs/book/src/installation/host/configuration.rst:5-28](), [tests/test_config.py:130-155]()

For a comprehensive breakdown of individual configuration options across `cuckoo.conf`, `reporting.conf`, `auxiliary.conf`, and machinery configurations, see [Configuration Files](#9.1).

---

## Dependency Management

CAPEv2 coordinates a complex set of dependencies required for static file inspection, dynamic sandboxing, web interface operations, and database persistence [docs/book/src/usage/start.rst:44-51](). System paths, storage directories, and version constants are centrally defined in `lib/cuckoo/common/constants.py` [lib/cuckoo/common/constants.py:8-15]().

### Dependency and Constants Architecture

Title: "Dependency Packaging Mapping to Code Entities"
```mermaid
graph TD
    subgraph "Natural Language Space"
        ProjectRoots["Storage and Roots"]
        IgnoreRules["Custom Ignore Filters"]
        ConfigTestBed["Configuration Test Bed"]
        ConfigParserEngine["Configuration Parser Engine"]
    end

    subgraph "Code Entity Space"
        ConstantsFile["Constants and Roots<br/>lib.cuckoo.common.constants"]
        CustomGitignore["Custom Ignore Rules<br/>custom/.gitignore"]
        TestConfig["Configuration Tests<br/>tests.test_config"]
        ConfigModule["Configuration Module<br/>lib.cuckoo.common.config"]
    end

    ProjectRoots --> ConstantsFile
    IgnoreRules --> CustomGitignore
    ConfigTestBed --> TestConfig
    ConfigParserEngine --> ConfigModule
```
*Figure 2: Bridging Packaging Terminology to Code Entities.*

Sources: [lib/cuckoo/common/constants.py:8-15](), [custom/.gitignore:1-4](), [tests/test_config.py:10-31](), [lib/cuckoo/common/config.py:28-135]()

For detailed installation workflows, environment configurations, and dependency comparison, see [Dependency Management](#9.2).

---

## Community Modules

The CAPEv2 ecosystem supports dynamic extensibility via community-contributed signatures, YARA rules, and auxiliary scripts. Local modifications and custom module additions are managed safely through the `custom/` directory tree, isolating user-provided extensions from core source code updates [docs/book/src/installation/host/configuration.rst:19-28](), [lib/cuckoo/common/constants.py:10-11](), [custom/.gitignore:1-4]().

Sources: [docs/book/src/installation/host/configuration.rst:19-28](), [lib/cuckoo/common/constants.py:10-11](), [custom/.gitignore:1-4]()

For advanced usage of community scripts and override management, see [Community Modules](#9.3).

---

