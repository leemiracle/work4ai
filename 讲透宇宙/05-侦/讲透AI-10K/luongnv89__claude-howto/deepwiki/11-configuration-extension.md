<!-- source: DeepWiki mcp.deepwiki.com · repo luongnv89/claude-howto · page 11 Configuration & Extension · fetched 2026-11-19 -->

# Configuration & Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [08-checkpoints/README.md](08-checkpoints/README.md)
- [08-checkpoints/checkpoint-examples.md](08-checkpoints/checkpoint-examples.md)
- [09-advanced-features/README.md](09-advanced-features/README.md)
- [09-advanced-features/config-examples.json](09-advanced-features/config-examples.json)
- [10-cli/README.md](10-cli/README.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [README.md](README.md)

</details>



This page documents the configuration system and extension mechanisms in Claude Code. It covers the configuration hierarchy (global, project, local), extension points for adding custom features, distribution methods, and common configuration patterns for different workflows.

For detailed information about specific configuration files and precedence rules, see [Configuration Files & Hierarchy](#11.1). For guidance on using OpenSpec instructions to define project standards, see [OpenSpec Instructions & Project Standards](#11.2).

---

## Configuration Architecture

Claude Code uses a layered configuration system that allows customization at multiple levels, from global user preferences to project-specific overrides.

**Configuration Hierarchy Overview**

```mermaid
graph TD
    User["User"]
    
    subgraph "Configuration Layers"
        Global["Global Config<br/>~/.claude/"]
        Project["Project Config<br/>.claude/"]
        Local["Local Overrides<br/>.claude/*.local"]
    end
    
    subgraph "Extension Types"
        Commands["commands/<br/>Slash Commands"]
        Skills["skills/<br/>Auto-invoked Capabilities"]
        Agents["agents/<br/>Specialized Subagents"]
        MCP["mcp.json<br/>External Tool Integration"]
        Hooks["hooks/<br/>Event Scripts"]
        Settings["settings.json<br/>Configuration File"]
    end
    
    User --> Global
    User --> Project
    Project --> Local
    
    Global --> Commands
    Global --> Skills
    Global --> Agents
    Global --> Hooks
    Global --> Settings
    
    Project --> Commands
    Project --> Skills
    Project --> Agents
    Project --> MCP
    Project --> Hooks
    Project --> Settings
    
    Local -.->|"Overrides"| Project
    Project -->|"Higher priority"| Global
    
    style Project fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Global fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Local fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:1-608](), [09-advanced-features/README.md:800-833]()

---

## Configuration Hierarchy

Claude Code loads configuration from three locations with increasing precedence:

| Priority | Location | Scope | Use Case |
|----------|----------|-------|----------|
| **1. Lowest** | `~/.claude/` | Global user settings | Personal preferences, tools used across projects |
| **2. Middle** | `.claude/` | Project-specific | Team standards, project workflows |
| **3. Highest** | `.claude/*.local` | Local overrides | Developer-specific tweaks (git-ignored) |

### Global Configuration

Located at `~/.claude/`, this contains user-wide preferences:

```bash
~/.claude/
├── CLAUDE.md              # Personal memory/preferences
├── commands/              # Personal slash commands
├── skills/                # Personal skills
├── agents/                # Personal subagents
├── hooks/                 # Personal event hooks
├── mcp.json              # MCP server configuration
└── config.json           # General settings
```

### Project Configuration

Located at `.claude/` in the project root, this defines team-wide standards:

```bash
.claude/
├── CLAUDE.md              # Project context/standards
├── commands/              # Project slash commands
├── skills/                # Project-specific skills
├── agents/                # Project subagents
├── hooks/                 # Project automation hooks
├── mcp.json              # Project MCP servers
└── config.json           # Project settings
```

### Local Overrides

Files ending in `.local` are loaded last and override project settings. These are typically added to `.gitignore`:

```bash
.claude/
├── config.local.json      # Developer-specific overrides
├── mcp.local.json         # Local MCP configuration
└── commands/*.local.md    # Local command variants
```

Sources: [README.md:506-608](), [09-advanced-features/README.md:803-807]()

---

## Extension Points

**Extension Points and File Locations**

```mermaid
graph LR
    subgraph "Extension Points"
        CMD["commands/"]
        SKILL["skills/"]
        AGENT["agents/"]
        MCP_FILE["mcp.json"]
        HOOK["hooks/"]
        SETTINGS["config.json"]
    end
    
    subgraph "Feature Mapping"
        CMD --> SlashCmd["Slash Commands<br/>.md files with YAML"]
        SKILL --> SkillDef["Skills<br/>SKILL.md + scripts/"]
        AGENT --> AgentDef["Subagents<br/>.md files with metadata"]
        MCP_FILE --> MCPServers["MCP Servers<br/>External tool configs"]
        HOOK --> HookScripts["Hook Scripts<br/>.sh or .py files"]
        SETTINGS --> ConfigOpts["Feature Configuration<br/>JSON settings"]
    end
    
    subgraph "Loading Mechanism"
        SlashCmd --> UserInvoke["User types /command"]
        SkillDef --> AutoInvoke["Auto-invoked by context"]
        AgentDef --> Delegate["Delegated by main agent"]
        MCPServers --> ToolCall["Called via /mcp__*"]
        HookScripts --> EventTrigger["Triggered by events"]
        ConfigOpts --> Behavior["Controls behavior"]
    end
    
    style CMD fill:#f9f9f9,stroke:#333
    style SKILL fill:#f9f9f9,stroke:#333
    style AGENT fill:#f9f9f9,stroke:#333
    style MCP_FILE fill:#f9f9f9,stroke:#333
    style HOOK fill:#f9f9f9,stroke:#333
    style SETTINGS fill:#f9f9f9,stroke:#333
```

Sources: [README.md:128-608]()

### Slash Commands Extension

Custom commands stored as `.md` files in `commands/` directory:

```
.claude/commands/optimize.md
.claude/commands/pr.md
.claude/commands/generate-api-docs.md
```

Sources: [README.md:128-152]()

### Skills Extension

Reusable capabilities in `skills/` directory with `SKILL.md` descriptor:

```
.claude/skills/code-review/
├── SKILL.md           # Metadata and instructions
├── scripts/           # Helper scripts
└── templates/         # Output templates
```

Sources: [README.md:182-203]()

### Subagents Extension

Specialized AI assistants defined in `agents/` directory:

```
.claude/agents/code-reviewer.md
.claude/agents/test-engineer.md
.claude/agents/secure-reviewer.md
```

Sources: [README.md:206-225]()

### MCP Server Extension

External tool integrations configured in `mcp.json`:

```json
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_TOKEN": "${GITHUB_TOKEN}"
      }
    }
  }
}
```

Sources: [README.md:228-255]()

### Hooks Extension

Event-driven scripts in `hooks/` directory:

```
.claude/hooks/format-code.sh
.claude/hooks/pre-commit.sh
.claude/hooks/security-scan.sh
```

Configured via settings file or command-line flags.

Sources: [README.md:258-295]()

### Settings Configuration

Central configuration file at `.claude/config.json` or `~/.claude/config.json`:

```json
{
  "planning": {
    "autoEnter": true,
    "requireApproval": true
  },
  "permissions": {
    "mode": "unrestricted"
  },
  "hooks": {
    "PreToolUse:Write": "~/.claude/hooks/format-code.sh",
    "PreCommit": "npm test"
  }
}
```

Sources: [09-advanced-features/README.md:800-999]()

---

## Distribution Methods

**Distribution and Installation Flow**

```mermaid
graph TD
    subgraph "Source"
        Files["Custom Extensions"]
        Plugin["Plugin Bundle<br/>plugin.yaml"]
        Repo["Git Repository"]
    end
    
    subgraph "Installation Methods"
        Manual["Manual Copy<br/>cp files to .claude/"]
        PluginInstall["/plugin install"]
        GitClone["git clone + copy"]
    end
    
    subgraph "Destination"
        GlobalDest["~/.claude/<br/>Personal"]
        ProjectDest[".claude/<br/>Project"]
    end
    
    subgraph "Sharing"
        Team["Team via Git"]
        Community["Plugin Registry"]
        Individual["Direct File Share"]
    end
    
    Files --> Manual
    Plugin --> PluginInstall
    Repo --> GitClone
    
    Manual --> GlobalDest
    Manual --> ProjectDest
    
    PluginInstall --> GlobalDest
    PluginInstall --> ProjectDest
    
    GitClone --> ProjectDest
    
    ProjectDest --> Team
    PluginInstall --> Community
    GlobalDest --> Individual
    
    style Manual fill:#f9f9f9,stroke:#333
    style PluginInstall fill:#f9f9f9,stroke:#333
    style GitClone fill:#f9f9f9,stroke:#333
```

Sources: [README.md:572-608]()

### Manual Installation

Direct file copying for quick setup:

```bash
# Install slash command
cp 01-slash-commands/optimize.md .claude/commands/

# Install skill
cp -r 03-skills/code-review ~/.claude/skills/

# Install subagent
cp 04-subagents/code-reviewer.md .claude/agents/

# Install hook
cp 06-hooks/pre-commit.sh ~/.claude/hooks/
chmod +x ~/.claude/hooks/pre-commit.sh
```

Sources: [README.md:572-608]()

### Plugin System

Bundled installations with single command:

```bash
# Install plugin
/plugin install pr-review

# List available plugins
/plugin list

# Uninstall plugin
/plugin uninstall pr-review
```

Plugin structure bundles multiple features:

```
07-plugins/pr-review/
├── plugin.yaml         # Plugin metadata
├── commands/           # Bundled slash commands
├── agents/             # Bundled subagents
├── hooks/              # Bundled hooks
└── mcp.json           # MCP configuration
```

Sources: [README.md:297-316]()

### Git Version Control

Team distribution via repository:

```bash
# Clone repository with configurations
git clone https://github.com/org/project-claude-config.git

# Install project configurations
cp -r project-claude-config/.claude /path/to/project/

# Update configurations
cd project-claude-config
git pull
cp -r .claude /path/to/project/
```

Sources: [README.md:572-608]()

---

## Configuration File Structure

**Common Configuration Sections**

```mermaid
graph TD
    ConfigFile["config.json"]
    
    ConfigFile --> General["general<br/>model, temperature"]
    ConfigFile --> Planning["planning<br/>autoEnter, requireApproval"]
    ConfigFile --> Thinking["extendedThinking<br/>enabled, showProcess"]
    ConfigFile --> Background["backgroundTasks<br/>maxConcurrentTasks"]
    ConfigFile --> Permissions["permissions<br/>mode, allowed tools"]
    ConfigFile --> Sessions["sessions<br/>autoSave, maxSessions"]
    ConfigFile --> Checkpoints["checkpoints<br/>autoCheckpoint, interval"]
    ConfigFile --> Hooks["hooks<br/>event mappings"]
    ConfigFile --> MCP["mcp<br/>server definitions"]
    ConfigFile --> UI["ui<br/>theme, colors"]
    ConfigFile --> Performance["performance<br/>cache, parallel"]
    ConfigFile --> Logging["logging<br/>level, file"]
    
    style ConfigFile fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [09-advanced-features/README.md:800-933]()

### Complete Configuration Example

```json
{
  "general": {
    "model": "claude-sonnet-4-5",
    "temperature": 0.7,
    "maxTokens": 8000
  },
  "planning": {
    "autoEnter": true,
    "complexityThreshold": 3,
    "requireApproval": true,
    "showTimeEstimates": true
  },
  "extendedThinking": {
    "enabled": true,
    "showThinkingProcess": true,
    "minThinkingTime": 5,
    "maxThinkingTime": 60
  },
  "backgroundTasks": {
    "enabled": true,
    "maxConcurrentTasks": 5,
    "notifyOnCompletion": true,
    "autoCleanup": true
  },
  "permissions": {
    "mode": "unrestricted",
    "requireConfirmationFor": ["Bash:rm", "Git:push --force"],
    "blockedCommands": ["dd", "mkfs"]
  },
  "sessions": {
    "autoSave": true,
    "autoSaveInterval": 300,
    "maxSessions": 10,
    "persistHistory": true
  },
  "checkpoints": {
    "autoCheckpoint": true,
    "autoCheckpointInterval": 30,
    "maxCheckpoints": 20
  },
  "hooks": {
    "PreToolUse:Write": "prettier --write ${file_path}",
    "PostToolUse:Write": "eslint ${file_path}",
    "PreCommit": "npm test"
  },
  "mcp": {
    "enabled": true,
    "servers": {
      "github": {
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-github"],
        "env": {
          "GITHUB_TOKEN": "${GITHUB_TOKEN}"
        }
      }
    }
  }
}
```

Sources: [09-advanced-features/README.md:813-933]()

### Configuration Sections

| Section | Purpose | Key Options |
|---------|---------|-------------|
| `general` | Model selection, temperature | `model`, `temperature`, `maxTokens` |
| `planning` | Planning mode behavior | `autoEnter`, `requireApproval`, `complexityThreshold` |
| `extendedThinking` | Deep reasoning control | `enabled`, `showThinkingProcess`, `maxThinkingTime` |
| `backgroundTasks` | Long-running operations | `enabled`, `maxConcurrentTasks`, `notifyOnCompletion` |
| `permissions` | Tool access control | `mode`, `requireConfirmationFor`, `blockedCommands` |
| `sessions` | Session management | `autoSave`, `autoSaveInterval`, `maxSessions` |
| `checkpoints` | State snapshots | `autoCheckpoint`, `autoCheckpointInterval`, `maxCheckpoints` |
| `hooks` | Event-driven automation | Event-to-script mappings |
| `mcp` | External integrations | Server definitions with commands and environment |
| `ui` | Interface preferences | `theme`, `colorEnabled`, `compactMode` |
| `performance` | Performance tuning | `cacheEnabled`, `parallelTasks`, `maxParallelTasks` |
| `logging` | Logging behavior | `level`, `file`, `maxSize` |

Sources: [09-advanced-features/README.md:813-933](), [09-advanced-features/config-examples.json:1-254]()

---

## Environment Variables

Environment variables override configuration file settings:

| Variable | Purpose | Example |
|----------|---------|---------|
| `ANTHROPIC_API_KEY` | API authentication | `sk-ant-...` |
| `CLAUDE_MODEL` | Default model | `claude-opus-4` |
| `CLAUDE_PLANNING_MODE` | Enable planning | `true` |
| `CLAUDE_EXTENDED_THINKING` | Enable extended thinking | `true` |
| `CLAUDE_PERMISSION_MODE` | Permission level | `confirm`, `readonly`, `unrestricted` |
| `CLAUDE_LOG_LEVEL` | Logging verbosity | `debug`, `info`, `warn`, `error` |
| `GITHUB_TOKEN` | GitHub MCP authentication | Token value |
| `DATABASE_URL` | Database MCP connection | Connection string |

**Usage Example:**

```bash
# Set environment variables
export ANTHROPIC_API_KEY=sk-ant-...
export CLAUDE_MODEL=claude-opus-4
export CLAUDE_PERMISSION_MODE=confirm
export GITHUB_TOKEN=ghp_...

# Run Claude Code with environment configuration
claude "review this PR"
```

Sources: [09-advanced-features/README.md:934-954](), [README.md:242-255]()

---

## Configuration Profiles for Common Use Cases

**Use Case Configuration Patterns**

```mermaid
graph TD
    subgraph "Development Workflows"
        Dev["Development<br/>unrestricted + auto-planning"]
        Review["Code Review<br/>readonly + extended thinking"]
        Learning["Learning<br/>confirm + checkpoints"]
    end
    
    subgraph "Production Workflows"
        Prod["Production<br/>confirm + hooks"]
        CICD["CI/CD<br/>headless + logging"]
        Security["Security Audit<br/>readonly + extended thinking"]
    end
    
    subgraph "Collaboration Workflows"
        Pair["Pair Programming<br/>confirm + planning"]
        Refactor["Refactoring<br/>checkpoints + hooks"]
        Docs["Documentation<br/>unrestricted + hooks"]
    end
    
    subgraph "Configuration Elements"
        Model["Model Selection"]
        Perms["Permission Mode"]
        Features["Feature Toggles"]
        Hooks["Automation Hooks"]
    end
    
    Dev --> Model
    Review --> Perms
    Learning --> Features
    Prod --> Hooks
    CICD --> Model
    Security --> Perms
    Pair --> Features
    Refactor --> Features
    Docs --> Hooks
    
    style Dev fill:#f9f9f9,stroke:#333
    style Review fill:#f9f9f9,stroke:#333
    style CICD fill:#f9f9f9,stroke:#333
```

Sources: [09-advanced-features/config-examples.json:1-254]()

### Development Configuration

Active development with full automation:

```json
{
  "general": {
    "model": "claude-sonnet-4-5",
    "temperature": 0.7
  },
  "planning": {
    "autoEnter": true,
    "requireApproval": true
  },
  "permissions": {
    "mode": "unrestricted"
  },
  "backgroundTasks": {
    "enabled": true,
    "maxConcurrentTasks": 3
  },
  "hooks": {
    "PreToolUse:Write": "prettier --write ${file_path}",
    "PostToolUse:Write": "eslint ${file_path}",
    "PreCommit": "npm test"
  }
}
```

Sources: [09-advanced-features/config-examples.json:5-31]()

### Code Review Configuration

Read-only with deep analysis:

```json
{
  "general": {
    "model": "claude-sonnet-4-5",
    "temperature": 0.3
  },
  "permissions": {
    "mode": "readonly"
  },
  "extendedThinking": {
    "enabled": true,
    "showThinkingProcess": true
  }
}
```

Sources: [09-advanced-features/config-examples.json:33-52]()

### CI/CD Configuration

Automated with error handling:

```json
{
  "general": {
    "model": "claude-sonnet-4-5",
    "temperature": 0
  },
  "permissions": {
    "mode": "unrestricted"
  },
  "headless": {
    "exitOnError": true,
    "verbose": true,
    "timeout": 3600
  },
  "logging": {
    "level": "debug",
    "file": "./ci-claude.log"
  }
}
```

Sources: [09-advanced-features/config-examples.json:109-134]()

### Production Deployment Configuration

Safety-focused with confirmations:

```json
{
  "general": {
    "model": "claude-opus-4",
    "temperature": 0.1
  },
  "permissions": {
    "mode": "confirm",
    "requireConfirmationFor": ["Bash", "Git", "Write", "Edit"]
  },
  "hooks": {
    "PreCommit": "npm test && npm run lint && npm run build",
    "PrePush": "npm run test:e2e",
    "PostPush": "~/.claude/hooks/notify-team.sh"
  },
  "checkpoints": {
    "autoCheckpoint": true,
    "autoCheckpointInterval": 10
  }
}
```

Sources: [09-advanced-features/config-examples.json:81-107]()

### Refactoring Configuration

Heavy checkpoint usage with validation:

```json
{
  "general": {
    "model": "claude-opus-4",
    "temperature": 0.3
  },
  "planning": {
    "autoEnter": true,
    "requireApproval": true
  },
  "checkpoints": {
    "autoCheckpoint": true,
    "autoCheckpointInterval": 10,
    "maxCheckpoints": 30
  },
  "hooks": {
    "PreToolUse:Edit": "~/.claude/hooks/backup-file.sh ${file_path}",
    "PostToolUse:Edit": "npm test -- --findRelatedTests ${file_path}"
  },
  "permissions": {
    "mode": "confirm"
  }
}
```

Sources: [09-advanced-features/config-examples.json:208-234]()

---

## CLI Configuration Overrides

Command-line flags override all configuration files:

```bash
# Override model
claude --model opus "complex task"

# Override permission mode
claude --permission-mode plan "review code"

# Override tools
claude --tools "Read,Grep,Glob" "find issues"

# Override system prompt
claude --append-system-prompt "Always use TypeScript"

# Load custom MCP config
claude --mcp-config ./custom-mcp.json

# Load custom settings
claude --settings ./custom-config.json
```

**Common CLI Override Patterns:**

| Use Case | CLI Flags |
|----------|-----------|
| Quick review | `claude --permission-mode plan --tools "Read,Grep"` |
| Safe experimentation | `claude --permission-mode confirm` |
| CI/CD pipeline | `claude -p --max-turns 3 --output-format json` |
| Custom agent | `claude --agents '{"reviewer": {...}}'` |
| Restricted automation | `claude --allowedTools "Read,Glob"` |

Sources: [10-cli/README.md:78-195]()

---

## Configuration Management

**Configuration Update Flow**

```mermaid
graph LR
    subgraph "Read Configuration"
        LoadGlobal["Load ~/.claude/config.json"]
        LoadProject["Load .claude/config.json"]
        LoadLocal["Load .claude/config.local.json"]
        LoadEnv["Load Environment Variables"]
        LoadCLI["Load CLI Flags"]
    end
    
    subgraph "Merge Strategy"
        Merge["Merge Configuration<br/>Higher priority overwrites"]
    end
    
    subgraph "Apply Configuration"
        Runtime["Runtime Behavior"]
    end
    
    LoadGlobal --> Merge
    LoadProject --> Merge
    LoadLocal --> Merge
    LoadEnv --> Merge
    LoadCLI --> Merge
    
    Merge --> Runtime
    
    style Merge fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Runtime fill:#f9f9f9,stroke:#333
```

Sources: [09-advanced-features/README.md:955-999]()

### Configuration Commands

```bash
# Show current configuration
/config show

# Set configuration value
/config set planning.autoEnter false

# Reset to defaults
/config reset

# Export configuration
/config export ~/my-config.json

# Import configuration
/config import ~/my-config.json
```

Sources: [09-advanced-features/README.md:956-974]()

### Per-Project Configuration

Create project-specific settings in `.claude/config.json`:

```json
{
  "hooks": {
    "PreCommit": "npm test && npm run lint"
  },
  "permissions": {
    "mode": "confirm"
  },
  "mcp": {
    "servers": {
      "project-db": {
        "command": "mcp-postgres",
        "env": {
          "DATABASE_URL": "${PROJECT_DB_URL}"
        }
      }
    }
  }
}
```

Add `.local` files to `.gitignore` for developer-specific overrides:

```
# .gitignore
.claude/*.local
.claude/config.local.json
.claude/mcp.local.json
```

Sources: [09-advanced-features/README.md:976-999]()

---

## Best Practices

### Configuration Organization

| Practice | Recommendation |
|----------|----------------|
| **Global vs Project** | Use global for personal preferences, project for team standards |
| **Version Control** | Commit `.claude/` to git, ignore `.claude/*.local` |
| **Documentation** | Document custom configurations in project README |
| **Minimal Override** | Only override necessary settings, inherit defaults |
| **Environment Separation** | Use different profiles for dev/staging/production |

### Extension Distribution

| Practice | Recommendation |
|----------|----------------|
| **Naming Conventions** | Use descriptive names: `code-review-python.md` not `review.md` |
| **Documentation** | Include usage examples in command/skill descriptions |
| **Testing** | Test extensions in isolated environment before team distribution |
| **Versioning** | Version control custom extensions with semantic versioning |
| **Dependencies** | Document required tools/packages in extension comments |

### Security Considerations

| Practice | Recommendation |
|----------|----------------|
| **Credentials** | Never hardcode credentials; use environment variables |
| **Git Ignore** | Add `.local` files and sensitive configs to `.gitignore` |
| **Permission Modes** | Use `confirm` or `readonly` for production operations |
| **Hook Validation** | Review hook scripts before execution |
| **MCP Security** | Validate MCP server sources and permissions |

Sources: [README.md:662-680](), [09-advanced-features/README.md:1003-1033]()

---

## Configuration Examples by Feature

### Hooks Configuration

```json
{
  "hooks": {
    "PreToolUse:Write": "~/.claude/hooks/format-code.sh ${file_path}",
    "PostToolUse:Write": "~/.claude/hooks/security-scan.sh ${file_path}",
    "PreCommit": "~/.claude/hooks/pre-commit.sh",
    "PostCommit": "~/.claude/hooks/notify-team.sh",
    "UserPromptSubmit": "~/.claude/hooks/validate-prompt.sh"
  }
}
```

Sources: [README.md:273-286](), [09-advanced-features/README.md:890-896]()

### MCP Configuration

```json
{
  "mcp": {
    "enabled": true,
    "servers": {
      "github": {
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-github"],
        "env": {
          "GITHUB_TOKEN": "${GITHUB_TOKEN}"
        }
      },
      "database": {
        "command": "mcp-postgres",
        "env": {
          "DATABASE_URL": "${DATABASE_URL}"
        }
      }
    }
  }
}
```

Sources: [README.md:240-255](), [09-advanced-features/README.md:897-909]()

### Checkpoint Configuration

```json
{
  "checkpoints": {
    "autoCheckpoint": true,
    "autoCheckpointInterval": 30,
    "maxCheckpoints": 20,
    "compressionEnabled": true,
    "includeFileContents": true
  }
}
```

Sources: [08-checkpoints/README.md:345-366]()

### Planning and Thinking Configuration

```json
{
  "planning": {
    "autoEnter": true,
    "complexityThreshold": 3,
    "requireApproval": true,
    "showTimeEstimates": true
  },
  "extendedThinking": {
    "enabled": true,
    "showThinkingProcess": true,
    "minThinkingTime": 5,
    "maxThinkingTime": 60
  }
}
```

Sources: [09-advanced-features/README.md:145-154](), [09-advanced-features/README.md:258-269]()

---

## Related Documentation

- [Configuration Files & Hierarchy](#11.1) - Detailed configuration file structure and precedence
- [OpenSpec Instructions & Project Standards](#11.2) - Using OpenSpec for project standards
- [Slash Commands](#3.1) - Creating custom slash commands
- [Skills System](#5.1) - Building reusable skills
- [Subagents](#5.2) - Configuring specialized AI assistants
- [Hooks System](#6.2) - Event-driven automation configuration
- [Plugins](#7.1) - Plugin structure and distribution
- [Advanced Features](#8) - Feature-specific configuration options
- [CLI Interface](#2.1) - Command-line configuration overrides

---

