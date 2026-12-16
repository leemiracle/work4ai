<!-- source: DeepWiki mcp.deepwiki.com · repo oraios/serena · page 4 Configuration Management · fetched 2026-11-22 -->

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/02-usage/050_configuration.md](docs/02-usage/050_configuration.md)
- [scripts/gen_prompt_factory.py](scripts/gen_prompt_factory.py)
- [src/serena/config/context_mode.py](src/serena/config/context_mode.py)
- [src/serena/constants.py](src/serena/constants.py)
- [src/serena/prompt_factory.py](src/serena/prompt_factory.py)
- [src/serena/resources/config/contexts/context.template.yml](src/serena/resources/config/contexts/context.template.yml)
- [src/serena/resources/config/modes/mode.template.yml](src/serena/resources/config/modes/mode.template.yml)
- [src/solidlsp/language_servers/eclipse_jdtls.py](src/solidlsp/language_servers/eclipse_jdtls.py)
- [src/solidlsp/language_servers/groovy_language_server.py](src/solidlsp/language_servers/groovy_language_server.py)
- [test/solidlsp/java/test_jdtls_path_resolution.py](test/solidlsp/java/test_jdtls_path_resolution.py)

</details>



## Purpose and Scope

This page provides an overview of Serena's multi-layered configuration management system, which controls how settings cascade from global defaults through project-specific configurations, operational contexts, and task-specific modes to runtime command-line overrides [docs/02-usage/050_configuration.md:10-17](). The system determines active tool sets, prompt templates, language backends, and agent interfaces [docs/02-usage/050_configuration.md:40-52]().

As a parent page, this document outlines the high-level architecture and relationships between configuration components. For deep technical details, refer to the following child pages:
- **[Configuration Hierarchy](#4.1)** — Precedence rules, layering of `SerenaConfig`, `ProjectConfig`, `project.local.yml`, contexts, and modes [docs/02-usage/050_configuration.md:10-17]().
- **[Contexts and Modes](#4.2)** — `SerenaAgentContext` and `SerenaAgentMode` YAML loading, built-in definitions, templates, and custom creation [src/serena/config/context_mode.py:35-151]().
- **[Project Configuration](#4.3)** — `ProjectConfig` dataclass, `.serena/project.yml` format, language detection, and autogeneration [src/serena/config/serena_config.py:382-411]().
- **[Global Configuration](#4.4)** — `SerenaConfig`, `serena_config.yml`, registered projects, logging, trusted paths, and `SerenaPaths` [src/serena/config/serena_config.py:57-118]() [src/serena/config/serena_config.py:618-703]().
- **[Command Line Interface](#4.5)** — CLI commands (`init`, `setup`, `start-mcp-server`, subcommands) [docs/02-usage/050_configuration.md:32-36]().

---

## Configuration Architecture Overview

Serena combines global settings, project parameters, runtime environments (`SerenaAgentContext`), behavioral modifications (`SerenaAgentMode`), and CLI flags to govern agent behavior [docs/02-usage/050_configuration.md:10-17](). 

### Configuration Cascade Diagram

```mermaid
graph TD
    CLI["cli.py:start-mcp-server"] -->|"overrides"| Modes["SerenaAgentMode"]
    Modes -->|"modifies"| Context["SerenaAgentContext"]
    Context -->|"modifies"| ProjectConfig["ProjectConfig in .serena/project.yml"]
    ProjectConfig -->|"overrides"| GlobalConfig["SerenaConfig in ~/.serena/serena_config.yml"]
    GlobalConfig -->|"overrides"| Defaults["Hardcoded Dataclass Defaults"]

    style CLI stroke-width:3px
    style Modes stroke-width:2px
    style Context stroke-width:2px
    style ProjectConfig stroke-width:2px
    style GlobalConfig stroke-width:2px
```
*Figure 4.1: Layered configuration precedence flow from CLI arguments down to hardcoded defaults.*

Sources: [src/serena/config/serena_config.py:254-411](), [docs/02-usage/050_configuration.md:10-18]()

For detailed override mechanics and precedence rules, see [Configuration Hierarchy](#4.1).

---

## 4.1 Configuration Hierarchy

The configuration hierarchy establishes a clear precedence order where more specific scopes override broader defaults [docs/02-usage/050_configuration.md:10-17](). From highest to lowest precedence:
1. **CLI Arguments**: Flags and options passed directly to command-line entry points [docs/02-usage/050_configuration.md:15-16]().
2. **Active Modes**: Composable behavior modifiers (`SerenaAgentMode`) [src/serena/config/context_mode.py:35-39]().
3. **Active Context**: Environment configuration (`SerenaAgentContext`) determining single-project limits and tool overrides [src/serena/config/context_mode.py:151-179]().
4. **Project Configuration**: Repository-level settings (`ProjectConfig`) loaded from `.serena/project.yml` and `.serena/project.local.yml` [src/serena/config/serena_config.py:382-411]().
5. **Global Configuration**: User-level settings (`SerenaConfig`) stored in `~/.serena/serena_config.yml` [src/serena/config/serena_config.py:618-632]().
6. **Dataclass Defaults**: Base values defined in `src/serena/config/serena_config.py` [src/serena/config/serena_config.py:254-315]().

For details, see [Configuration Hierarchy](#4.1).

Sources: [src/serena/config/serena_config.py:254-411](), [docs/02-usage/050_configuration.md:10-18]()

---

## 4.2 Contexts and Modes

Contexts and modes provide composable behavioral adjustments parsed from YAML templates [src/serena/config/context_mode.py:35-151](). 
- **`SerenaAgentContext`**: Defines the operating environment (e.g., `desktop-app`, `ide`, `claude-code`, `vscode`, `grok`) [docs/02-usage/050_configuration.md:131-135](). An agent operates in exactly one context per session [src/serena/config/context_mode.py:152-154]().
- **`SerenaAgentMode`**: Defines operational goals or constraints (e.g., `editing`, `planning`, `interactive`, `one-shot`, `onboarding`, `benchmark`, `jetbrains`) [src/serena/config/context_mode.py:35-39](). An agent can execute under multiple non-mutually-exclusive modes simultaneously [src/serena/config/context_mode.py:36-38]().

For details, see [Contexts and Modes](#4.2).

Sources: [src/serena/config/context_mode.py:35-179](), [docs/02-usage/050_configuration.md:122-135]()

---

## 4.3 Project Configuration

Project-level settings are managed via the `ProjectConfig` dataclass and persisted in `.serena/project.yml` [src/serena/config/serena_config.py:382-411](). It controls language server selections, ignored paths, symbol information budgets (`symbol_info_budget`), language-specific server tweaks (`ls_specific_settings`), and autogeneration logic [src/serena/config/serena_config.py:382-575](). Local uncommitted overrides can be supplied via `.serena/project.local.yml` [src/serena/config/serena_config.py:382-411]().

For details, see [Project Configuration](#4.3).

Sources: [src/serena/config/serena_config.py:382-575]()

---

## 4.4 Global Configuration

The `SerenaConfig` class manages user-wide preferences stored in `~/.serena/serena_config.yml` [src/serena/config/serena_config.py:618-703](). It tracks registered projects, logging levels, dashboard options, default language backends, agent interfaces (`tools` vs `REPL`), global ignore patterns, and trusted project path patterns (`trusted_project_path_patterns`) [docs/02-usage/050_configuration.md:38-52](). Path resolutions are centralized through the `SerenaPaths` helper [src/serena/config/serena_config.py:57-118]().

For details, see [Global Configuration](#4.4).

Sources: [src/serena/config/serena_config.py:57-118](), [src/serena/config/serena_config.py:618-703](), [docs/02-usage/050_configuration.md:23-52]()

---

## 4.5 Command Line Interface

Serena's command-line interface provides administrative and runtime entry points including `init`, `setup`, `start-mcp-server`, `download-ls-dependencies`, `print-system-prompt`, and various utility subcommands for managing projects, modes, contexts, configurations, and memories [docs/02-usage/050_configuration.md:32-36]().

For details, see [Command Line Interface](#4.5).

Sources: [docs/02-usage/050_configuration.md:32-36]()

---

