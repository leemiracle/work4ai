<!-- source: DeepWiki mcp.deepwiki.com · repo buildermethods/agent-os · page 3 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/common-functions.sh](scripts/common-functions.sh)
- [scripts/project-install.sh](scripts/project-install.sh)

</details>



Agent OS v3.0 uses a two-tier installation system that separates shared standards and profiles (base installation) from project-specific deployments (project installation). This design enables centralized standards management while providing self-contained, version-controlled project installations.

For conceptual details on the profile system, see page 2.4. For standards management, see page 4. For development workflow, see page 5.

---

## Installation System Overview

Agent OS uses a two-tier installation architecture:

- **Base Installation** (`~/agent-os/`): Central repository of profiles, standards templates, commands, and installation scripts. Serves as the source of truth for organizational standards.
- **Project Installation** (`agent-os/`): Self-contained folder within each project containing merged standards from resolved profile inheritance chain, commands accessible to AI tools, and project-specific index.

### Diagram: Two-Tier Installation Architecture

```mermaid
graph TB
    subgraph "Base [~/agent-os/]"
        BaseConfig["config.yml"]
        ProfilesDir["profiles/"]
        DefaultProfile["profiles/default/standards/"]
        CustomProfile["profiles/rails/standards/"]
        CommandsBase["commands/"]
        ScriptsDir["scripts/"]
    end

    subgraph "Project [project-root/agent-os/]"
        ProjStandards["standards/"]
        ProjIndex["standards/index.yml"]
        ProjProduct["product/"]
        ProjSpecs["specs/"]
    end

    subgraph "Claude Integration"
        ClaudeCommands[".claude/commands/agent-os/"]
    end

    ScriptsDir -->|"base-install.sh"| BaseConfig
    ScriptsDir -->|"project-install.sh"| ProjStandards
    BaseConfig -->|"defines profiles"| ProfilesDir
    DefaultProfile -.->|"inheritance chain"| ProjStandards
    CustomProfile -.->|"override/extend"| ProjStandards
    CommandsBase -.->|"copy"| ClaudeCommands
    ProjStandards -->|"index-standards"| ProjIndex
```

Sources: [scripts/project-install.sh:1-478](), [scripts/common-functions.sh:1-227]()

## Prerequisites

| Requirement           | Purpose                               | How to Check                |
|-----------------------|---------------------------------------|-----------------------------|
| Unix-like environment | Required for bash scripts             | `echo $SHELL`               |
| `bash`                | Shell interpreter                     | `bash --version`            |
| Standard Unix tools   | `grep`, `awk`, `sed`, `find`          | `which grep awk sed find`   |
| Write permissions     | Creates `~/agent-os/` directory       | `touch ~/.test && rm ~/.test` |
| Git (recommended)     | Version control for project standards | `git --version`             |

The installation scripts use `set -e` to exit on errors, preventing partial installations.

Sources: [scripts/project-install.sh:8](), [scripts/common-functions.sh:1-227]()

## Base Installation

The base installation creates the central Agent OS repository at `~/agent-os/`, containing all profiles, standards templates, commands, and management scripts. This serves as the source from which project installations are derived.

### Base Installation Structure

After installation, `~/agent-os/` contains:

```
~/agent-os/
├── config.yml                    # Version and default profile configuration
├── profiles/                     # Profile templates
│   ├── default/                  # Base profile (always present)
│   │   └── standards/            # Default standards
│   └── rails/                    # Example custom profile
│       └── standards/            # Rails-specific standards
├── commands/                     # Command definitions
│   └── agent-os/                 # Core commands
│       ├── discover-standards.md
│       ├── inject-standards.md
│       ├── shape-spec.md
│       └── plan-product.md
└── scripts/                      # Installation and management scripts
    ├── base-install.sh
    ├── project-install.sh
    ├── project-update.sh
    └── common-functions.sh
```

Sources: [scripts/project-install.sh:11-16](), [scripts/common-functions.sh:86-178]()

### Installing the Base System

Clone the Agent OS repository to `~/agent-os/`:

```bash
git clone https://github.com/buildermethods/agent-os.git ~/agent-os
```

Or use a different location and set `BASE_DIR` when installing into projects:

```bash
git clone https://github.com/buildermethods/agent-os.git /path/to/custom/location
```

The base installation is now ready to serve as the template source for project installations.

Sources: [scripts/project-install.sh:11-16]()

## Project Installation

The `project-install.sh` script installs Agent OS into a project by resolving the profile inheritance chain, merging standards, and copying commands to make them accessible to AI tools.

### Project Installation Process Flow

```mermaid
flowchart TD
    Start["Navigate to project directory"] --> RunScript["~/agent-os/scripts/project-install.sh"]
    RunScript --> ParseArgs["parse_arguments()"]
    ParseArgs --> ValidateBase["validate_base_installation()"]
    ValidateBase --> ValidateNotBase["validate_not_in_base()"]
    ValidateNotBase --> LoadConfig["load_configuration()"]
    LoadConfig --> GetProfile["get_yaml_value(config.yml, 'default_profile')"]
    GetProfile --> BuildChain["get_profile_inheritance_chain()"]
    BuildChain --> CheckCircular{"Circular<br/>dependency?"}
    CheckCircular -->|Yes| ErrorCircular["Error: CIRCULAR:<cycle_path>"]
    CheckCircular -->|No| CheckExists{"Profile<br/>exists?"}
    CheckExists -->|No| ErrorNotFound["Error: NOTFOUND:<profile>"]
    CheckExists -->|Yes| CreateStructure["create_project_structure()"]
    CreateStructure --> InstallStandards["install_standards()"]
    InstallStandards --> CreateIndex["create_index()"]
    CreateIndex --> InstallCommands["install_commands()"]
    InstallCommands --> Complete["Installation complete"]
```

Sources: [scripts/project-install.sh:417-474](), [scripts/common-functions.sh:120-178]()

### Installing into a Project

Navigate to your project directory and run the installation script:

```bash
cd /path/to/your/project
~/agent-os/scripts/project-install.sh
```

This creates the following structure in your project:

```
project-root/
├── agent-os/
│   └── standards/
│       ├── index.yml
│       └── *.md (merged from profile inheritance chain)
└── .claude/
    └── commands/
        └── agent-os/
            ├── discover-standards.md
            ├── inject-standards.md
            ├── shape-spec.md
            ├── plan-product.md
            └── index-standards.md
```

Sources: [scripts/project-install.sh:195-276](), [scripts/project-install.sh:384-411]()

### Profile Inheritance Chain Resolution

When installing, the script resolves the profile inheritance chain using `get_profile_inheritance_chain()` from `common-functions.sh`:

1. Reads `default_profile` from `~/agent-os/config.yml`
2. Follows `inherits_from` links to build the chain
3. Detects circular dependencies (returns `CIRCULAR:<cycle_path>`)
4. Validates all profiles exist (returns `NOTFOUND:<profile>` if missing)
5. Returns newline-separated list of profiles, base-to-specific order

Standards are copied in order, so child profiles override parent standards.

Sources: [scripts/common-functions.sh:120-178](), [scripts/project-install.sh:112-158]()

### Command Options

| Flag              | Purpose                                      | Example                          |
|-------------------|----------------------------------------------|----------------------------------|
| `--profile`       | Use specific profile instead of default      | `--profile rails`                |
| `--commands-only` | Update commands only, preserve standards     | `--commands-only`                |
| `--verbose`       | Show detailed output                         | `--verbose`                      |
| `-h, --help`      | Show help message                            | `-h`                             |

Examples:

```bash
# Use default profile from config.yml
~/agent-os/scripts/project-install.sh

# Use specific profile
~/agent-os/scripts/project-install.sh --profile rails

# Update commands without touching standards
~/agent-os/scripts/project-install.sh --commands-only
```

Sources: [scripts/project-install.sh:55-79](), [scripts/project-install.sh:164-189]()

### Standards Overwrite Protection

If `agent-os/standards/` already exists, the script prompts for confirmation before overwriting (unless `--commands-only` is specified). This prevents accidental loss of discovered standards.

```bash
⚠️  Existing standards folder detected at: /path/to/project/agent-os/standards

This will overwrite your existing standards with standards from the 'default' profile.

Do you want to continue? (y/N)
```

To update only commands without touching standards:

```bash
~/agent-os/scripts/project-install.sh --commands-only
```

Sources: [scripts/project-install.sh:164-189]()

## Configuration System

Agent OS uses `config.yml` in the base installation to define version information and profile inheritance relationships.

### config.yml Structure

```yaml
# Agent OS Configuration
version: "3.0"
default_profile: default

# Profile inheritance definitions
profiles:
  default:
    # Base profile - no inheritance
    
  rails:
    inherits_from: default
    
  django:
    inherits_from: default
    
  rails-api:
    inherits_from: rails
```

Sources: [scripts/common-functions.sh:86-115]()

### Configuration Fields

| Field             | Purpose                                          | Example Value |
|-------------------|--------------------------------------------------|---------------|
| `version`         | Agent OS version number                          | `"3.0"`       |
| `default_profile` | Profile used when none specified                 | `default`     |
| `profiles`        | Profile inheritance definitions                  | (see above)   |

### Profile Inheritance Rules

The `get_profile_inheritance_chain()` function enforces:

1. **Base-to-Specific Ordering**: Chain is built from base profile to most specific
2. **Circular Dependency Detection**: Returns error if cycle detected (e.g., `A → B → A`)
3. **Existence Validation**: All profiles in chain must have directories in `~/agent-os/profiles/`
4. **Override Semantics**: Later profiles in chain override earlier ones

Example chain for `rails-api` profile:
```
default → rails → rails-api
```

Sources: [scripts/common-functions.sh:120-178]()

### Reading Configuration Values

The `get_yaml_value()` function provides simple YAML parsing:

```bash
# From common-functions.sh
get_yaml_value() {
    local file=$1
    local key=$2
    local default=$3
    
    # Reads: key: value
    # Returns value or default if not found
}
```

Usage in scripts:

```bash
default_profile=$(get_yaml_value "$BASE_DIR/config.yml" "default_profile" "default")
```

Sources: [scripts/common-functions.sh:66-83](), [scripts/project-install.sh:116]()

## Post-Installation Configuration

After successful installation, Agent OS is ready for use but may require customization based on your development preferences and project requirements.

### Immediate Next Steps

1. **Customize Standards**: Edit files in `~/.agent-os/standards/` to match your preferred technology stack and coding practices
2. **Initialize Project**: Use `/plan-product` (Claude Code) or `@plan-product` (Cursor) to start a new project
3. **Analyze Existing Project**: Use `/analyze-product` or `@analyze-product` to integrate Agent OS with existing codebases

### Integration Testing

Test your AI tool integration by invoking one of the core commands:

**Claude Code**: Type `/plan-product` in a new chat
**Cursor**: Type `@plan-product` in the Cursor interface

Successful integration will display the Agent OS workflow instructions and begin the structured development process.

Sources: [setup-claude-code.sh:68-78](), [setup-cursor.sh:79-83]()

---

