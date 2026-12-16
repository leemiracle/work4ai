<!-- source: DeepWiki mcp.deepwiki.com · repo buildermethods/agent-os · page 9 Reference · fetched 2026-11-16 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.yml](config.yml)
- [scripts/common-functions.sh](scripts/common-functions.sh)
- [scripts/project-install.sh](scripts/project-install.sh)

</details>



## Purpose and Scope

This section provides reference documentation for Agent OS, including version history, licensing information, and configuration file specifications. Use this section to understand:

- The versioning scheme and how Agent OS evolves over time
- Major changes between versions and upgrade considerations
- License terms for using and distributing Agent OS
- Configuration file structure and options

For detailed version history and changelog, see [Version History](#8.1). For complete license terms, see [License](#8.2).

---

## Versioning Scheme

Agent OS follows [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html) and maintains its changelog according to [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) format.

### Version Number Format

Version numbers follow the pattern `MAJOR.MINOR.PATCH`:

| Component | Increments When | Example |
|-----------|----------------|---------|
| **MAJOR** | Incompatible API changes or architectural overhauls | 1.x.x → 2.0.0 |
| **MINOR** | New functionality added in a backwards-compatible manner | 1.3.x → 1.4.0 |
| **PATCH** | Backwards-compatible bug fixes and minor improvements | 1.4.1 → 1.4.2 |

### Changelog Categories

Changes are categorized using standard Keep a Changelog sections:

- **Added**: New features and capabilities
- **Changed**: Modifications to existing functionality
- **Improved**: Enhancements to performance, clarity, or usability
- **Removed**: Deprecated or deleted features
- **Fixed**: Bug fixes and corrections

**Sources:** [CHANGELOG.md:1-6]()

---

## Major Version Timeline

The following diagram shows the evolution of Agent OS through its major versions:

**Agent OS Version Evolution Timeline**

```mermaid
graph LR
    v1_0["v1.0.0<br/>2025-07-21<br/>Initial Release"] --> v1_1["v1.1.0<br/>2025-07-29<br/>Context Optimization"]
    v1_1 --> v1_2["v1.2.0<br/>2025-07-29<br/>Subagent System"]
    v1_2 --> v1_3["v1.3.0<br/>2025-08-01<br/>Pre-flight & Structure"]
    v1_3 --> v1_3_1["v1.3.1<br/>2025-08-02<br/>Date Checker"]
    v1_3_1 --> v1_4["v1.4.0<br/>2025-08-17<br/>Dual Installation"]
    v1_4 --> v1_4_1["v1.4.1<br/>2025-08-18<br/>Recaps System"]
    v1_4_1 --> v1_4_2["v1.4.2<br/>2025-08-24<br/>Three-Phase Enforcement"]
    v1_4_2 --> v2_0["v2.0.0<br/>2025-10-07<br/>Dual-Mode Architecture"]
```

**Sources:** [CHANGELOG.md:8-297]()

---

## Version Feature Matrix

This table summarizes the major features introduced in each significant version:

| Version | Release Date | Major Features | Breaking Changes |
|---------|-------------|----------------|------------------|
| **2.0.0** | 2025-10-07 | Dual-mode architecture (multi-agent/single-agent), conditional delegation, tool-specific optimizations | Complete architectural overhaul, migration required |
| **1.4.0** | 2025-08-17 | Base + project installation system, `config.yml`, project types, self-contained installations | Installation process changed, manual migration needed |
| **1.3.0** | 2025-08-01 | Pre-flight check system, instruction reorganization (`core/`, `meta/`), simplified XML | File paths changed, requires reinstallation |
| **1.2.0** | 2025-07-29 | Specialized subagents (test-runner, context-fetcher, git-workflow, file-creator) | None, automatic fallback for non-Claude Code |
| **1.1.0** | 2025-07-29 | Lite file generation, context optimization (60-80% reduction), language-specific code styles | None, additive features only |
| **1.0.0** | 2025-07-21 | Initial framework, core instructions, standards system, basic workflows | N/A - initial release |

**Sources:** [CHANGELOG.md:8-297]()

---

## Configuration File Reference

Agent OS uses a `config.yml` file to manage system configuration. This file resides in the base installation directory (typically `~/.agent-os/config.yml`).

### Configuration Structure

**Configuration File Schema**

```mermaid
graph TB
    CONFIG["config.yml"]
    
    subgraph "Version Information"
        VERSION["version<br/>Agent OS version number"]
    end
    
    subgraph "Mode Configuration"
        MULTI_MODE["multi_agent_mode<br/>boolean: true/false"]
        MULTI_TOOL["multi_agent_tool<br/>claude-code (default)"]
        SINGLE_MODE["single_agent_mode<br/>boolean: true/false"]
        SINGLE_TOOL["single_agent_tool<br/>generic, cursor"]
    end
    
    subgraph "Project Types"
        DEFAULT_TYPE["default_project_type<br/>default template"]
        CUSTOM_TYPES["project_types<br/>name → path mappings"]
    end
    
    CONFIG --> VERSION
    CONFIG --> MULTI_MODE
    CONFIG --> MULTI_TOOL
    CONFIG --> SINGLE_MODE
    CONFIG --> SINGLE_TOOL
    CONFIG --> DEFAULT_TYPE
    CONFIG --> CUSTOM_TYPES
```

**Sources:** [CHANGELOG.md:107-125]()

### Configuration Options

| Field | Type | Description | Default |
|-------|------|-------------|---------|
| `version` | string | Installed Agent OS version | Set during installation |
| `multi_agent_mode` | boolean | Enable multi-agent mode with subagents | `true` |
| `multi_agent_tool` | string | Tool to use in multi-agent mode | `"claude-code"` |
| `single_agent_mode` | boolean | Enable single-agent mode without subagents | `false` |
| `single_agent_tool` | string | Tool to use in single-agent mode | `"generic"` or `"cursor"` |
| `default_project_type` | string | Default project type for new installations | `null` |
| `project_types` | map | Named project types with custom instruction/standard paths | `{}` |

### CLI Argument Overrides

The `config.yml` settings can be overridden via command-line arguments during project installation:

```bash
# Override mode settings
--multi-agent-mode
--single-agent-mode

# Override tool selection
--multi-agent-tool=claude-code
--single-agent-tool=cursor

# Override project type
--project-type=ruby-on-rails

# Specify custom profile
--profile=custom-profile-name
```

**Sources:** [CHANGELOG.md:107-125]()

---

## Installation Location Mapping

Agent OS files are distributed across different locations depending on installation type:

**File Distribution Map**

```mermaid
graph TB
    subgraph "Base Installation"
        BASE["~/.agent-os/"]
        BASE_CONFIG["config.yml"]
        BASE_INSTRUCTIONS["instructions/"]
        BASE_STANDARDS["standards/"]
        BASE_COMMANDS["commands/"]
        BASE_AGENTS["agents/"]
        BASE_SETUP["setup/"]
        
        BASE --> BASE_CONFIG
        BASE --> BASE_INSTRUCTIONS
        BASE --> BASE_STANDARDS
        BASE --> BASE_COMMANDS
        BASE --> BASE_AGENTS
        BASE --> BASE_SETUP
    end
    
    subgraph "Project Installation"
        PROJ["project/.agent-os/"]
        PROJ_INSTRUCTIONS["instructions/"]
        PROJ_STANDARDS["standards/"]
        
        PROJ --> PROJ_INSTRUCTIONS
        PROJ --> PROJ_STANDARDS
        
        CLAUDE["project/.claude/"]
        CLAUDE_COMMANDS["commands/"]
        CLAUDE_AGENTS["agents/"]
        
        CLAUDE --> CLAUDE_COMMANDS
        CLAUDE --> CLAUDE_AGENTS
    end
    
    BASE_INSTRUCTIONS -.copies to.-> PROJ_INSTRUCTIONS
    BASE_STANDARDS -.copies to.-> PROJ_STANDARDS
    BASE_COMMANDS -.copies to.-> CLAUDE_COMMANDS
    BASE_AGENTS -.copies to.-> CLAUDE_AGENTS
```

**Sources:** [CHANGELOG.md:66-106]()

### Directory Purposes

| Directory | Purpose | Version Control |
|-----------|---------|-----------------|
| `~/.agent-os/` | Base installation, source of truth for all Agent OS files | Not committed to project repos |
| `~/.agent-os/config.yml` | System-wide configuration | Not committed |
| `~/.agent-os/setup/` | Installation scripts (`base.sh`, `project.sh`) | Not committed |
| `project/.agent-os/` | Project-specific installation, self-contained | Committed to project repos |
| `project/.agent-os/instructions/` | Copied workflow instructions | Committed, can be customized per-project |
| `project/.agent-os/standards/` | Copied development standards | Committed, can be customized per-project |
| `project/.claude/commands/` | Claude Code custom commands | Committed (Claude Code only) |
| `project/.claude/agents/` | Claude Code subagent definitions | Committed (Claude Code only) |

**Sources:** [CHANGELOG.md:92-106]()

---

## Related Pages

- **[Version History](#8.1)**: Complete changelog with detailed version information, upgrade guides, and technical changes
- **[License](#8.2)**: Full MIT License text, copyright information, and usage terms

For information about installation procedures, see [Installation and Setup](#3). For configuration system details, see [Configuration System](#3.3).

**Sources:** [CHANGELOG.md:1-297](), [LICENSE:1-22]()

---

