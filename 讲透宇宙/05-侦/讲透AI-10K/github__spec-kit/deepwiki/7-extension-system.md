<!-- source: DeepWiki mcp.deepwiki.com · repo github/spec-kit · page 7 Extension System · fetched 2026-11-19 -->

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/extensions.md](docs/reference/extensions.md)
- [extensions/EXTENSION-API-REFERENCE.md](extensions/EXTENSION-API-REFERENCE.md)
- [extensions/EXTENSION-DEVELOPMENT-GUIDE.md](extensions/EXTENSION-DEVELOPMENT-GUIDE.md)
- [extensions/EXTENSION-USER-GUIDE.md](extensions/EXTENSION-USER-GUIDE.md)
- [extensions/README.md](extensions/README.md)
- [extensions/RFC-EXTENSION-SYSTEM.md](extensions/RFC-EXTENSION-SYSTEM.md)
- [extensions/template/extension.yml](extensions/template/extension.yml)
- [presets/README.md](presets/README.md)
- [src/specify_cli/agents.py](src/specify_cli/agents.py)
- [src/specify_cli/extensions/__init__.py](src/specify_cli/extensions/__init__.py)
- [src/specify_cli/extensions/_commands.py](src/specify_cli/extensions/_commands.py)
- [src/specify_cli/presets/__init__.py](src/specify_cli/presets/__init__.py)
- [src/specify_cli/presets/_commands.py](src/specify_cli/presets/_commands.py)
- [tests/test_extension_skills.py](tests/test_extension_skills.py)
- [tests/test_extensions.py](tests/test_extensions.py)
- [tests/test_presets.py](tests/test_presets.py)

</details>



The Extension System provides a modular framework for adding commands, hooks, and functionality to Spec Kit without modifying the core codebase. Extensions are packaged as ZIP or tarball archives, distributed through catalogs, and installed into `.specify/extensions/`. Each extension can contribute slash commands for AI agents, lifecycle hooks, and custom configurations.

For details on usage, see **[Using Extensions](#7.1)**.
For details on catalogs, see **[Extension Catalogs](#7.2)**.
For details on development, see **[Developing Extensions](#7.3)**.
For details on internal logic, see **[Extension Architecture](#7.4)**.

---

## Extension Manifest

Every extension must include an `extension.yml` manifest that defines metadata, requirements, and provided functionality. The manifest is validated on installation using the `ExtensionManifest` class [src/specify_cli/extensions/__init__.py:217-218]().

### Manifest Structure Example

```yaml
schema_version: "1.0"

extension:
  id: "adrkit"                 # Lowercase alphanumeric with hyphens
  name: "adrkit"
  version: "0.1.2"
  description: "Pulls decisions into agent context..."
  author: "Mark Beacom"
  license: "Apache-2.0"

requires:
  speckit_version: ">=0.13.0"
  tools:                       # Optional external tool dependencies
    - name: "adr"
      version: ">=0.3.0"
      required: true

provides:
  commands:
    - name: "speckit.adrkit.draft"
      file: "commands/draft-adr.md"
      description: "Draft an ADR from a plan"

hooks:
  after_tasks:
    command: "speckit.adrkit.draft"
    optional: true
    prompt: "Draft ADR from this plan?"
```

### Manifest Validation Pipeline

The system enforces strict naming and structure rules to ensure compatibility across AI agents.

Title: Extension Manifest Validation Logic
```mermaid
graph TB
    subgraph "Natural Language Space"
        User["Extension Developer"]
        ID["Extension ID: 'my-ext'"]
        Cmd["Command: 'speckit.my-ext.run'"]
    end

    subgraph "Code Entity Space"
        Manifest["ExtensionManifest [src/specify_cli/extensions/__init__.py]"]
        RegexID["EXTENSION_COMMAND_NAME_PATTERN [src/specify_cli/extensions/__init__.py:62]"]
        ValidEffects["VALID_EFFECTS [src/specify_cli/extensions/__init__.py:71]"]
        CoreCmds["CORE_COMMAND_NAMES [src/specify_cli/extensions/__init__.py:119]"]
    end

    User -- "defines" --> Manifest
    Manifest -- "validates ID" --> RegexID
    Manifest -- "checks effect" --> ValidEffects
    Manifest -- "prevents collision with" --> CoreCmds
```

**Validation Rules:**
- **Extension ID**: Must match `^[a-z0-9-]+$` (lowercase alphanumeric with hyphens) [src/specify_cli/extensions/__init__.py:67-67]().
- **Command Name Pattern**: Must follow `speckit.{ext-id}.{cmd}` pattern [src/specify_cli/extensions/__init__.py:62-62]().
- **Effect**: Must be either `read-only` or `read-write` [src/specify_cli/extensions/__init__.py:71-71]().

**Sources:**
- [src/specify_cli/extensions/__init__.py:62-218]()
- [tests/test_extensions.py:108-142]()

---

## Extension Lifecycle

Extensions are managed by `ExtensionManager`, which coordinates installation, removal, and registry persistence.

### Installation Flow

Title: Extension Installation and Agent Registration
```mermaid
graph TB
    subgraph "CLI Operation"
        Add["specify extension add"]
    end

    subgraph "Management Layer"
        Manager["ExtensionManager [src/specify_cli/extensions/__init__.py]"]
        Registry["ExtensionRegistry [src/specify_cli/extensions/__init__.py]"]
        Registrar["CommandRegistrar [src/specify_cli/agents.py]"]
    end

    subgraph "Persistence"
        FileReg[".specify/extensions/.registry"]
        DiskExt[".specify/extensions/{id}/"]
    end

    Add --> Manager
    Manager -- "validates" --> Registry
    Manager -- "extracts to" --> DiskExt
    Manager -- "records in" --> FileReg
    Manager -- "invokes" --> Registrar
```

**Installation Steps:**
1. **Source Resolution**: Downloads from URL (HTTPS enforced) or copies from local directory [src/specify_cli/extensions/_commands.py:133-160]().
2. **Security Checks**: Validates archive integrity (SHA256) and prevents directory traversal during extraction [src/specify_cli/extensions/__init__.py:31-40]().
3. **Compatibility Check**: Verifies `speckit_version` requirements using `version_satisfies` [src/specify_cli/extensions/__init__.py:43-43]().
4. **Command Registration**: Distributes command templates to agent-specific directories via `CommandRegistrar` [src/specify_cli/agents.py:48-54]().
5. **Event Refresh**: Updates native agent event hooks via `refresh_integration_events` [src/specify_cli/extensions/_commands.py:109-118]().

**Sources:**
- [src/specify_cli/extensions/__init__.py:167-215]()
- [src/specify_cli/extensions/_commands.py:74-160]()
- [src/specify_cli/agents.py:48-54]()
- [tests/test_extensions.py:4-10]()

---

## Catalog System

The catalog system enables discovery of extensions through a multi-catalog stack. It supports both official and community-contributed extensions.

| Catalog Type | Purpose | Source File |
| :--- | :--- | :--- |
| **Org Catalog** | Curated list of approved extensions for a team | `catalog.json` |
| **Community Catalog** | Reference list of community extensions | `catalog.community.json` |

**Resolution Logic:**
- **Priority**: Catalogs are resolved in a stack; higher priority (lower integer) catalogs can override entries in lower priority ones [src/specify_cli/extensions/__init__.py:185-205]().
- **Trust Model**: Catalogs are marked as `install_allowed: true` (trusted sources) or `install_allowed: false` (discovery-only) [src/specify_cli/extensions/_commands.py:48-53]().

**Sources:**
- [extensions/README.md:5-35]()
- [src/specify_cli/extensions/__init__.py:185-205]()
- [src/specify_cli/extensions/_commands.py:48-53]()

---

## Extension Capabilities

Extensions can extend the system in three primary ways:

1.  **Slash Commands**: New `/speckit.{ext}.{cmd}` commands for AI agents.
2.  **Hooks**: Automated triggers that run before or after core phases (e.g., `after_tasks`) [src/specify_cli/extensions/__init__.py:207-213]().
3.  **Artifacts**: Custom templates for specs, plans, or scripts that can be used by the Preset system [src/specify_cli/presets/__init__.py:39-43]().

### Hook Priority
Hooks use a priority system (default `10`) to determine execution order. Lower numbers run first [src/specify_cli/extensions/__init__.py:73-73](). The `normalize_priority` helper ensures corrupted registry data defaults safely [src/specify_cli/extensions/__init__.py:185-205]().

**Sources:**
- [src/specify_cli/extensions/__init__.py:73-213]()
- [src/specify_cli/presets/__init__.py:39-43]()
- [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:215-240]()

---

