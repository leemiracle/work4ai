<!-- source: DeepWiki mcp.deepwiki.com · repo gastownhall/beads · page 4 Workspace Setup and Configuration · fetched 2026-11-13 -->

# Workspace Setup and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bd/audit.go](cmd/bd/audit.go)
- [cmd/bd/auto_import_upgrade.go](cmd/bd/auto_import_upgrade.go)
- [cmd/bd/auto_import_upgrade_test.go](cmd/bd/auto_import_upgrade_test.go)
- [cmd/bd/auto_import_upgrade_unit_test.go](cmd/bd/auto_import_upgrade_unit_test.go)
- [cmd/bd/bootstrap.go](cmd/bd/bootstrap.go)
- [cmd/bd/bootstrap_guard_test.go](cmd/bd/bootstrap_guard_test.go)
- [cmd/bd/bootstrap_noninteractive_test.go](cmd/bd/bootstrap_noninteractive_test.go)
- [cmd/bd/bootstrap_test.go](cmd/bd/bootstrap_test.go)
- [cmd/bd/config.go](cmd/bd/config.go)
- [cmd/bd/config_setmany_test.go](cmd/bd/config_setmany_test.go)
- [cmd/bd/config_test.go](cmd/bd/config_test.go)
- [cmd/bd/config_validate_key_test.go](cmd/bd/config_validate_key_test.go)
- [cmd/bd/migrate_force_test.go](cmd/bd/migrate_force_test.go)
- [cmd/bd/prompt.go](cmd/bd/prompt.go)
- [internal/audit/audit.go](internal/audit/audit.go)
- [internal/audit/audit_test.go](internal/audit/audit_test.go)
- [internal/audit/concurrency_test.go](internal/audit/concurrency_test.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/config/config_test.go](internal/config/config_test.go)
- [internal/config/sync.go](internal/config/sync.go)
- [internal/config/sync_test.go](internal/config/sync_test.go)
- [internal/config/yaml_config.go](internal/config/yaml_config.go)
- [internal/config/yaml_config_test.go](internal/config/yaml_config_test.go)

</details>



This section covers the lifecycle of a Beads workspace, from initial creation and health monitoring to the multi-layered configuration system that governs tool behavior. For detailed technical exploration, refer to the child pages:
- [Initialization and Doctor](#4.1)
- [Configuration System](#4.2)
- [Git Hooks and Version Tracking](#4.3)

---

## Overview

A Beads workspace is defined by the presence of a `.beads/` directory within a project root [internal/config/config.go:157-160](). This directory contains the database backend, configuration files (`metadata.json` and `config.yaml`), and runtime state. The system includes automated workspace health diagnostics via `bd doctor` and non-destructive recovery via `bd bootstrap` [cmd/bd/bootstrap.go:101-130]().

### Workspace Entity Map

This diagram bridges natural language workspace setup concepts to their implementing code entities.

**Workspace Entity Map**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Init["Initialization_and_Bootstrap"]
        Health["Workspace_Diagnostics"]
        Config["Configuration_Management"]
        Hooks["Git_Hook_Integration"]
    end

    subgraph "Code_Entity_Space"
        InitCmd["cmd/bd/init.go::initCmd"]
        BootstrapCmd["cmd/bd/bootstrap.go::bootstrapCmd"]
        DoctorCmd["cmd/bd/doctor.go::doctorCmd"]
        ConfigViper["internal/config/config.go::Initialize"]
        ConfigSet["cmd/bd/config.go::configSetCmd"]
    end

    Init --> InitCmd
    Init --> BootstrapCmd
    Health --> DoctorCmd
    Config --> ConfigViper
    Config --> ConfigSet
```

Sources: [cmd/bd/init.go:1-112](), [cmd/bd/bootstrap.go:101-130](), [internal/config/config.go:56-70](), [cmd/bd/config.go:118-124]()

---

## Initialization and Doctor

The workspace initialization pipeline (`bd init` / `bd bootstrap`) sets up database backends, config files, and directory layouts. The `bd bootstrap` command provides non-destructive setup for fresh clones, supporting automated detection of remotes, JSONL backups, or embedded storage [cmd/bd/bootstrap.go:101-130]().

The `bd doctor` diagnostic framework scans workspace health and offers automated fixes for environmental issues or missing metadata.

For deep technical details, see [Initialization and Doctor](#4.1).

Sources: [cmd/bd/init.go:1-150](), [cmd/bd/bootstrap.go:101-130](), [cmd/bd/init_test.go:137-174]()

---

## Configuration System

Beads uses a two-layer configuration architecture combining tool-level Viper configuration (flags, environment variables, and `config.yaml` files) with project-level key-value settings stored directly in the database via `bd config` [cmd/bd/config.go:24-30](). 

Startup configurations and sensitive credentials (such as API tokens) are strictly segregated into YAML-only keys to prevent leakage when databases are pushed to remotes [internal/config/yaml_config.go:16-107](), [internal/config/yaml_config.go:164-179]().

### Configuration Subsystem Mapping

This diagram maps configuration management concepts to their underlying code entities.

**Configuration Subsystem Mapping**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Precedence["Multi_Layer_Precedence"]
        YamlKeys["Startup_YAML_Only_Keys"]
        Secrets["Secret_Key_Protection"]
    end

    subgraph "Code_Entity_Space"
        ViperInit["internal/config/config.go::Initialize"]
        YamlCheck["internal/config/yaml_config.go::IsYamlOnlyKey"]
        SecretCheck["internal/config/yaml_config.go::IsSecretKey"]
    end

    Precedence --> ViperInit
    YamlKeys --> YamlCheck
    Secrets --> SecretCheck
```

Sources: [internal/config/config.go:56-97](), [internal/config/yaml_config.go:16-126](), [internal/config/yaml_config.go:164-179]()

For comprehensive details on config keys, precedence rules, and the `bd config` interface, see [Configuration System](#4.2).

---

## Git Hooks and Version Tracking

Beads integrates with Git lifecycle events (`pre-commit`, `post-merge`, `pre-push`, and `post-checkout`) to maintain synchronization and enforce workspace invariants. Version tracking via git-ignored local metadata files detects binary updates and triggers automatic migrations or recovery flows on startup.

For full operational details on Git hooks, hook runners, version tracking, and the `bd upgrade` command, see [Git Hooks and Version Tracking](#4.3).

Sources: [internal/configfile/configfile.go:65-70](), [cmd/bd/main.go:49-74]()

---

This page serves as the parent overview of workspace setup topics. For deep technical exploration, follow the child page links below:

- [Initialization and Doctor](#4.1)
- [Configuration System](#4.2)
- [Git Hooks and Version Tracking](#4.3)

---

