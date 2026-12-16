<!-- source: DeepWiki mcp.deepwiki.com · repo github/spec-kit · page 8 Preset System · fetched 2026-11-19 -->

# Preset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [docs/community/presets.md](docs/community/presets.md)
- [docs/reference/extensions.md](docs/reference/extensions.md)
- [presets/catalog.community.json](presets/catalog.community.json)
- [src/specify_cli/agents.py](src/specify_cli/agents.py)
- [src/specify_cli/extensions/__init__.py](src/specify_cli/extensions/__init__.py)
- [src/specify_cli/extensions/_commands.py](src/specify_cli/extensions/_commands.py)
- [src/specify_cli/presets/__init__.py](src/specify_cli/presets/__init__.py)
- [src/specify_cli/presets/_commands.py](src/specify_cli/presets/_commands.py)
- [tests/test_extension_skills.py](tests/test_extension_skills.py)
- [tests/test_extensions.py](tests/test_extensions.py)
- [tests/test_presets.py](tests/test_presets.py)

</details>



The preset system provides a modular mechanism for customizing and overriding templates, scripts, and commands in Spec Kit projects. Presets allow organizations to package their own standards, workflows, and templates while maintaining compatibility with the core Spec-Driven Development methodology.

For information about using presets as an end-user, see [Using Presets](#8.1). For details on the template resolution algorithm, see [Template Resolution](#8.2). For guidance on creating preset packages, see [Creating Presets](#8.3).

---

## Purpose and Design Goals

The preset system enables three primary use cases:

1.  **Organizational Standardization** - Package company-specific templates, quality gates, and coding standards as reusable presets.
2.  **Vertical Customization** - Tailor Spec Kit for specific domains such as fiction writing [docs/community/presets.md:21](), accessibility governance [docs/community/presets.md:10](), or architecture governance [docs/community/presets.md:13]().
3.  **Template Experimentation** - Test template variations without modifying the core template set.

Presets are installed into `.specify/presets/<preset-id>/` and participate in a 4-layer template resolution stack. Unlike extensions, which primarily add new functionality, presets focus on overriding existing artifacts and commands via priority-based merging.

**Sources:** [src/specify_cli/presets/__init__.py:4-8](), [docs/community/presets.md:6-30](), [tests/test_presets.py:8-10]()

---

## Architecture Overview

The preset system consists of several core components that handle the lifecycle from discovery to runtime resolution.

### Code Entity Space to System Logic

The following diagram associates the logical system components with their specific Python classes and storage locations.

**Preset System Architecture**
```mermaid
graph TB
    subgraph "Preset Management Layer"
        PresetManager["PresetManager (src/specify_cli/presets/__init__.py)"]
        PresetCatalog["PresetCatalog (src/specify_cli/presets/__init__.py)"]
        PresetRegistry["PresetRegistry (src/specify_cli/presets/__init__.py)"]
    end
    
    subgraph "Core Data Structures"
        PresetManifest["PresetManifest (src/specify_cli/presets/__init__.py)"]
        PresetResolver["PresetResolver (src/specify_cli/presets/__init__.py)"]
        PresetCatalogEntry["PresetCatalogEntry (src/specify_cli/presets/__init__.py)"]
    end
    
    subgraph "Storage Entities"
        PresetDir[".specify/presets/‹preset-id›/"]
        RegistryFile[".specify/presets/.registry"]
        CatalogFiles["presets/catalog.json<br/>presets/catalog.community.json"]
    end
    
    subgraph "CLI Entry Points"
        Add["specify preset add (src/specify_cli/presets/_commands.py)"]
        Search["specify preset search"]
        List["specify preset list"]
        Resolve["specify preset resolve"]
    end
    
    PresetManager --> PresetManifest
    PresetManager --> PresetRegistry
    PresetManager --> PresetCatalog
    PresetCatalog --> CatalogFiles
    
    PresetResolver --> PresetRegistry
    PresetResolver --> PresetDir
    
    Add --> PresetManager
    Search --> PresetCatalog
    List --> PresetRegistry
    Resolve --> PresetResolver
    
    PresetRegistry --> RegistryFile
```

**Sources:** [src/specify_cli/presets/__init__.py:16-41](), [src/specify_cli/presets/_commands.py:29-41](), [presets/catalog.community.json:1-5]()

---

## Core Components

### PresetManifest
The `PresetManifest` [src/specify_cli/presets/__init__.py:142]() validates the `preset.yml` file. It ensures the preset ID follows standard naming conventions and verifies that the provided artifacts have a valid type from `VALID_PRESET_TEMPLATE_TYPES` [tests/test_presets.py:40](). It handles UTF-8 encoding to support non-ASCII descriptions in manifests [tests/test_presets.py:169-183]().

### PresetRegistry
The `PresetRegistry` [src/specify_cli/presets/__init__.py:296]() maintains the state of installed presets in a local registry file. It tracks the priority of each preset, which determines the order of resolution when multiple presets provide the same template. It uses `normalize_priority` [src/specify_cli/extensions/__init__.py:185]() to ensure priority values are positive integers.

### PresetManager
The `PresetManager` [src/specify_cli/presets/__init__.py:476]() orchestrates installation and removal. When a preset is added, the manager extracts the package and validates the manifest. It handles local development installs via `install_from_directory` [src/specify_cli/presets/__init__.py:575]() and remote installs via `install_from_zip` [src/specify_cli/presets/__init__.py:656]().

### PresetCatalog
The `PresetCatalog` [src/specify_cli/presets/__init__.py:1102]() manages a stack of JSON catalogs. It supports an official catalog and a community-contributed catalog [presets/catalog.community.json:1-5](). Catalogs provide metadata for discovery, including required `speckit_version` [presets/catalog.community.json:18](), author info [presets/catalog.community.json:11](), and provided artifact counts [presets/catalog.community.json:20-23]().

**Sources:** [src/specify_cli/presets/__init__.py:142-1102](), [src/specify_cli/extensions/__init__.py:185-204](), [presets/catalog.community.json:1-37]()

---

## Template Resolution Logic

Template resolution determines which file content to use when a specific template name (e.g., `spec-template`) is requested.

### Resolution Stack Mapping

The diagram below bridges the resolution layers to the specific code paths and priorities.

**Template Resolution Stack**
```mermaid
flowchart TD
    Req["resolve_template('spec-template')"] --> L1{"1. Overrides?"}
    L1 -- ".specify/templates/overrides/" --> Found["Return File Content"]
    
    L1 -- "Not Found" --> L2{"2. Presets?"}
    L2 -- ".specify/presets/‹id›/templates/" --> Prio["Check Priority"]
    Prio -- "PresetRegistry Order" --> Found
    
    L2 -- "Not Found" --> L3{"3. Extensions?"}
    L3 -- ".specify/extensions/‹id›/templates/" --> Found
    
    L3 -- "Not Found" --> L4{"4. Core?"}
    L4 -- ".specify/templates/" --> Found

    subgraph "Logic Implementation"
        Py["PresetResolver (src/specify_cli/presets/__init__.py)"]
        Sh["resolve_template (common.sh)"]
        Ps["Resolve-Template (common.ps1)"]
    end
```

The resolution logic is implemented consistently across environments to support the CLI and shell-based hooks:
*   **Python**: `PresetResolver` in `src/specify_cli/presets/__init__.py` [src/specify_cli/presets/__init__.py:1218]().
*   **Bash**: `resolve_template()` in `.specify/scripts/common.sh`.
*   **PowerShell**: `Resolve-Template` in `.specify/scripts/common.ps1`.

### Composition Strategies
Presets support composition strategies via `resolve_content` [src/specify_cli/presets/__init__.py:1416]() that control how content is combined with lower-priority layers instead of fully replacing them:
* **replace**: Fully replaces the lower-priority template (default).
* **prepend**: Places content before the resolved lower-priority template.
* **append**: Places content after the resolved lower-priority template.
* **wrap**: Content contains a placeholder replaced with the lower-priority content.

**Sources:** [src/specify_cli/presets/__init__.py:1218-1450](), [tests/test_presets.py:74-83]()

---

## Command Overrides and Agent Integration

Unlike standard templates which are resolved at runtime, **Command Overrides** are applied at **install time** or during project initialization.

When a preset defines a template of `type: "command"`, the system ensures:
1.  **Core Substitution**: Presets can use the `{CORE_TEMPLATE}` placeholder to wrap or extend core command logic [src/specify_cli/presets/__init__.py:163-185]().
2.  **Constitution Sync**: Special handling for `constitution-template` ensures that if a preset overrides it, the live `memory/constitution.md` is updated while preserving user changes [src/specify_cli/presets/__init__.py:66-161]().
3.  **Agent Integration**: Preset-provided commands are materialized into agent-specific skill directories during `specify init --preset` or when added to an existing project [src/specify_cli/presets/_commands.py:117-118]().

**Sources:** [src/specify_cli/presets/__init__.py:66-294](), [src/specify_cli/presets/_commands.py:110-118]()

---

## Child Pages

*   [Using Presets](#8.1) — Guide for discovering, installing, and managing presets via `specify preset` commands.
*   [Template Resolution](#8.2) — Deep dive into the 4-layer resolution stack, priority-based merging, and composition strategies.
*   [Creating Presets](#8.3) — Technical guide for creating preset packages, defining `preset.yml` manifests, and artifact configuration.

---

