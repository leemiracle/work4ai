<!-- source: DeepWiki mcp.deepwiki.com · repo ruvnet/ruflo · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [data/npm-downloads.latest.json](data/npm-downloads.latest.json)
- [docs/assets/readme/badges/claude.svg](docs/assets/readme/badges/claude.svg)
- [docs/assets/readme/badges/clones.svg](docs/assets/readme/badges/clones.svg)
- [docs/assets/readme/badges/codex.svg](docs/assets/readme/badges/codex.svg)
- [docs/assets/readme/badges/downloads.svg](docs/assets/readme/badges/downloads.svg)
- [docs/assets/readme/badges/first-commit.svg](docs/assets/readme/badges/first-commit.svg)
- [docs/assets/readme/badges/generate.py](docs/assets/readme/badges/generate.py)
- [docs/assets/readme/badges/ruvector.svg](docs/assets/readme/badges/ruvector.svg)
- [docs/assets/readme/harness-explained.svg](docs/assets/readme/harness-explained.svg)
- [docs/assets/readme/harness-origins.svg](docs/assets/readme/harness-origins.svg)
- [docs/harness-origins.md](docs/harness-origins.md)
- [ruflo/README.md](ruflo/README.md)
- [scripts/install.sh](scripts/install.sh)
- [v3/@claude-flow/cli/README.md](v3/@claude-flow/cli/README.md)
- [v3/@claude-flow/memory/agents/architect.yaml](v3/@claude-flow/memory/agents/architect.yaml)
- [v3/@claude-flow/memory/agents/coder.yaml](v3/@claude-flow/memory/agents/coder.yaml)
- [v3/@claude-flow/memory/agents/reviewer.yaml](v3/@claude-flow/memory/agents/reviewer.yaml)
- [v3/@claude-flow/memory/agents/security-architect.yaml](v3/@claude-flow/memory/agents/security-architect.yaml)
- [v3/@claude-flow/memory/agents/tester.yaml](v3/@claude-flow/memory/agents/tester.yaml)
- [v3/@claude-flow/memory/src/benchmark.test.ts](v3/@claude-flow/memory/src/benchmark.test.ts)

</details>



This guide provides a high-level overview for new users to install, initialize, and configure Ruflo (formerly Claude Flow). Ruflo serves as an enterprise AI orchestration platform, providing multi-agent workflows, self-learning memory, and Model Context Protocol (MCP) server integration with Claude Code and Codex.

For detailed installation methods, system requirements, and installation flags (`--minimal`, `--full`, `--setup-mcp`), see [Installation](#2.1). For project initialization options, wizard mode, presets (`minimal`, `default`, `full`), and Codex auto-detection, see [Project Initialization](#2.2). For complete file schemas and customization of settings and guidance files (`settings.json`, `CLAUDE.md`, `AGENTS.md`, `config.yaml`), see [Configuration Files](#2.3).

---

## Prerequisites and System Requirements

Before setting up Ruflo, ensure your environment meets the core runtime requirements. The automated installer script `scripts/install.sh` validates these dependencies during execution [scripts/install.sh:147-182]().

| Requirement | Minimum Version | Verification Command | Code Reference |
|-------------|----------------|---------------------|----------------|
| Node.js | 20.0.0 | `node -v` | [scripts/install.sh:151-163]() |
| npm | 9.0.0 | `npm -v` | [scripts/install.sh:174-180]() |
| Claude Code CLI | latest | `claude --version` | [scripts/install.sh:183-200]() |

The diagnostic utility `executeDoctor` in `v3/@claude-flow/cli/src/commands/doctor.ts` performs runtime validation of these requirements and general environment health [v3/@claude-flow/cli/src/commands/doctor.ts:49-78]().

Sources: [scripts/install.sh:147-203](), [v3/@claude-flow/cli/src/commands/doctor.ts:49-78]()

---

## 2.1. Installation

Ruflo can be installed via a remote shell installer script, global npm installation, or on-demand execution using `npx`. The installation process verifies your local Node.js and npm environments, optionally sets up the Claude Code CLI, and prepares the core package binaries [scripts/install.sh:147-252]().

### Installation Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Start["UserInitiatesInstall"]
    end

    subgraph "CodeEntitySpace"
        CheckReqs["check_requirements()"]
        HasNode{"Node20Plus"}
        InstallNode["PrintFnmInstructions"]
        HasClaude{"ClaudeCodeCli"}
        InstallClaude["InstallClaudeCodePackage"]
        ChooseMode{"InstallationMode"}
        GlobalMode["NpnInstallGlobalRuflo"]
        NpxMode["NpxRufloLatest"]
        Verify["VerifyInstallation"]
        Complete["InstallationComplete"]
    end

    Start --> CheckReqs
    CheckReqs --> HasNode
    HasNode -->|No| InstallNode
    HasNode -->|Yes| HasClaude
    InstallNode --> HasClaude
    HasClaude -->|No| InstallClaude
    HasClaude -->|Yes| ChooseMode
    InstallClaude --> ChooseMode
    
    ChooseMode -->|--global| GlobalMode
    ChooseMode -->|npx| NpxMode
    
    GlobalMode --> Verify
    NpxMode --> Verify
    Verify --> Complete
```

For complete details on installation methods, command-line flags (`--minimal`, `--full`, `--setup-mcp`, `--doctor`), and environment variables (`CLAUDE_FLOW_GLOBAL`, `CLAUDE_FLOW_MINIMAL`), see [Installation](#2.1).

Sources: [scripts/install.sh:24-103](), [scripts/install.sh:147-252]()

---

## 2.2. Project Initialization

Once Ruflo is installed, project initialization sets up the local directory structure, generates agent helpers, links memory backends, and configures integration bridges [v3/@claude-flow/cli/src/init/executor.ts:173-257](). The `ruflo init` command supports interactive wizard prompts as well as preset configurations (`minimal`, `default`, `full`).

### Initialization Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        InitCmd["RunRufloInit"]
    end

    subgraph "CodeEntitySpace"
        ExecuteInit["executeInit()"]
        Dirs["createDirectories()"]
        SetGen["writeSettings()"]
        MCPGen["writeMCPConfig()"]
        SkillGen["copySkills()"]
        AgentGen["copyAgents()"]
        HelperGen["writeHelpers()"]
        MemRes["recordMemoryPackagePath()"]
        CodexDetect["maybeAutoDetectCodex()"]
    end

    InitCmd --> ExecuteInit
    ExecuteInit --> Dirs
    Dirs --> SetGen
    SetGen --> MCPGen
    MCPGen --> SkillGen
    SkillGen --> AgentGen
    AgentGen --> HelperGen
    HelperGen --> MemRes
    MemRes --> CodexDetect
```

For detailed information on project initialization presets, wizard mode, helper generation/signing, and memory package resolution [v3/@claude-flow/cli/src/init/memory-package-resolver.ts:4-17](), see [Project Initialization](#2.2).

Sources: [v3/@claude-flow/cli/src/init/executor.ts:173-257](), [v3/@claude-flow/cli/src/commands/init.ts:148-184](), [v3/@claude-flow/cli/src/init/memory-package-resolver.ts:112-137]()

---

## 2.3. Configuration Files

Ruflo uses structured configuration files to control execution behavior, agent team definitions, security policies, and lifecycle hooks:

- `.claude/settings.json`: Manages Claude Code lifecycle hooks (`SessionStart`, `PostToolUse`) and tool permissions [v3/@claude-flow/cli/src/init/settings-generator.ts:1-169]().
- `CLAUDE.md`: Defines project-level instructions, coding standards, and swarm protocols [v3/@claude-flow/cli/src/init/claudemd-generator.ts:1-50]().
- `.claude-flow/config.yaml`: Canonical configuration for the orchestration engine and background daemons [v3/@claude-flow/cli/src/commands/doctor.ts:89-111]().
- `AGENTS.md`: Outlines operating guidance for Codex workers in dual-mode setups [AGENTS.md:1-102]().

For detailed schemas, configuration precedence rules, and templates, see [Configuration Files](#2.3).

Sources: [v3/@claude-flow/cli/src/init/executor.ts:200-240](), [v3/@claude-flow/cli/src/commands/doctor.ts:80-111](), [AGENTS.md:1-102]()

---

## Verification and Next Steps

After completing installation and initialization, verify your setup using the CLI:

```bash
# Verify CLI version and availability
ruflo --version

# Run diagnostic checks
ruflo doctor
```

The `doctor` command (`executeDoctor`) checks configuration health, file collisions, and validates the environment [v3/@claude-flow/cli/src/commands/doctor.ts:80-162]().

Sources: [v3/@claude-flow/cli/src/commands/doctor.ts:1-162]()

---

