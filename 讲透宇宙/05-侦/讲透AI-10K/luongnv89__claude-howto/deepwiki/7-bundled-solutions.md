<!-- source: DeepWiki mcp.deepwiki.com · repo luongnv89/claude-howto · page 7 Bundled Solutions · fetched 2026-11-19 -->

# Bundled Solutions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10-cli/README.md](10-cli/README.md)
- [INDEX.md](INDEX.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
- [README.md](README.md)
- [claude-howto-logo.svg](claude-howto-logo.svg)
- [claude_concepts_guide.md](claude_concepts_guide.md)

</details>



This document covers **plugins** in Claude Code — packaged collections that bundle multiple features (slash commands, subagents, MCP configurations, and hooks) into distributable solutions. Plugins provide complete, ready-to-use workflows that teams can install with a single command.

For individual feature types that plugins bundle together, see: [Slash Commands](#3.1), [Subagents](#5.2), [MCP Protocol](#6.1), and [Hooks](#6.2). For the CLI command to install plugins, see [CLI Interface](#2.1).

---

## What Plugins Are

Plugins are distribution packages that combine multiple Claude Code features into cohesive solutions. Rather than manually copying individual commands, agents, and configurations, users install a complete workflow bundle with `/plugin install <name>`.

**Plugin Architecture Overview**

```mermaid
graph TB
    PluginPackage["Plugin Package<br/>(e.g., pr-review)"]
    Manifest["plugin.yaml<br/>(Manifest)"]
    Commands["commands/<br/>(Slash Commands)"]
    Agents["agents/<br/>(Subagents)"]
    MCPConfig["mcp/<br/>(MCP Configs)"]
    Hooks["hooks/<br/>(Event Scripts)"]
    Scripts["scripts/<br/>(Utilities)"]
    Templates["templates/<br/>(Reusable Files)"]
    
    PluginPackage --> Manifest
    PluginPackage --> Commands
    PluginPackage --> Agents
    PluginPackage --> MCPConfig
    PluginPackage --> Hooks
    PluginPackage --> Scripts
    PluginPackage --> Templates
    
    Manifest -.->|"Declares"| Commands
    Manifest -.->|"Declares"| Agents
    Manifest -.->|"Declares"| MCPConfig
    Manifest -.->|"Declares"| Hooks
```

Sources: [README.md:296-316](), [LEARNING-ROADMAP.md:161-213]()

---

## Plugin Directory Structure

Each plugin follows a standardized directory layout. The `plugin.yaml` manifest declares metadata and component locations.

**Standard Plugin Structure**

```mermaid
graph LR
    Root["07-plugins/<plugin-name>/"]
    
    Root --> Yaml["plugin.yaml"]
    Root --> Cmds["commands/"]
    Root --> Agts["agents/"]
    Root --> MCPDir["mcp/"]
    Root --> HooksDir["hooks/"]
    Root --> ScriptsDir["scripts/"]
    Root --> TemplDir["templates/"]
    Root --> Doc["README.md"]
    
    Cmds --> Cmd1["review-pr.md"]
    Cmds --> Cmd2["check-security.md"]
    
    Agts --> Agt1["security-reviewer.md"]
    Agts --> Agt2["test-checker.md"]
    
    MCPDir --> MCP1["github-config.json"]
    
    HooksDir --> Hook1["pre-review.js"]
    
    ScriptsDir --> Scr1["deploy.sh"]
```

Sources: [INDEX.md:148-164](), [README.md:509-567]()

### File Location Mappings

| Component Type | Plugin Directory | Installation Target | Example |
|---------------|------------------|---------------------|---------|
| Slash Commands | `commands/*.md` | `.claude/commands/` | `review-pr.md` → `.claude/commands/review-pr.md` |
| Subagents | `agents/*.md` | `.claude/agents/` | `security-reviewer.md` → `.claude/agents/security-reviewer.md` |
| MCP Configs | `mcp/*.json` | `.claude/mcp.json` | `github-config.json` merged into `.claude/mcp.json` |
| Hooks | `hooks/*.{sh,js,py}` | `.claude/hooks/` | `pre-review.js` → `.claude/hooks/pre-review.js` |
| Scripts | `scripts/*` | `.claude/plugins/<name>/scripts/` | Bundled with plugin |
| Templates | `templates/*` | `.claude/plugins/<name>/templates/` | Bundled with plugin |

Sources: [INDEX.md:148-237]()

---

## Plugin Manifest (plugin.yaml)

The `plugin.yaml` file defines plugin metadata, dependencies, and component declarations.

**Manifest Structure**

```yaml
name: pr-review
version: 1.0.0
description: Complete PR review workflow with security, testing, and performance analysis
author: team@example.com
tags: [review, security, testing]

dependencies:
  - mcp-github
  - mcp-database

components:
  commands:
    - commands/review-pr.md
    - commands/check-security.md
    - commands/check-tests.md
  
  agents:
    - agents/security-reviewer.md
    - agents/test-checker.md
    - agents/performance-analyzer.md
  
  mcp:
    - mcp/github-config.json
  
  hooks:
    - hooks/pre-review.js
  
  scripts:
    - scripts/analyze-coverage.py
  
  templates:
    - templates/review-template.md

settings:
  autoLoad: true
  priority: high
```

Sources: [INDEX.md:148-164](), [README.md:297-316]()

---

## Plugin Components

Plugins bundle multiple feature types. Each component type serves a specific purpose in the overall workflow.

**Component Integration Flow**

```mermaid
sequenceDiagram
    participant User
    participant CLI["Claude CLI"]
    participant Plugin["Plugin System"]
    participant Commands[".claude/commands/"]
    participant Agents[".claude/agents/"]
    participant MCP["MCP Servers"]
    participant Hooks[".claude/hooks/"]
    
    User->>CLI: "/plugin install pr-review"
    CLI->>Plugin: "Load plugin.yaml"
    Plugin->>Plugin: "Validate dependencies"
    Plugin->>Commands: "Install slash commands"
    Plugin->>Agents: "Install subagents"
    Plugin->>MCP: "Merge MCP configs"
    Plugin->>Hooks: "Install hooks"
    Plugin-->>CLI: "Installation complete"
    CLI-->>User: "pr-review plugin ready"
    
    User->>CLI: "/review-pr"
    CLI->>Commands: "Load review-pr.md"
    CLI->>MCP: "Fetch PR via GitHub MCP"
    CLI->>Agents: "Delegate to security-reviewer"
    CLI->>Agents: "Delegate to test-checker"
    CLI->>Hooks: "Trigger pre-review hook"
    CLI-->>User: "Review results"
```

Sources: [README.md:612-658](), [claude_concepts_guide.md:20]()

### Component Types Table

| Component | Purpose | Invocation | Persistence | Example File |
|-----------|---------|------------|-------------|--------------|
| **Slash Commands** | User shortcuts | Manual `/cmd` | Session | `commands/review-pr.md` |
| **Subagents** | Task delegation | Auto by main agent | Isolated context | `agents/security-reviewer.md` |
| **MCP Configs** | External APIs | Auto on data need | Real-time connection | `mcp/github-config.json` |
| **Hooks** | Event automation | Event-triggered | Script execution | `hooks/pre-review.js` |
| **Scripts** | Utilities | Called by components | File-based | `scripts/analyze-coverage.py` |
| **Templates** | Reusable formats | Referenced by agents | File-based | `templates/review-template.md` |

Sources: [README.md:56-90](), [INDEX.md:606-618]()

---

## Example Plugin: PR Review

The `pr-review` plugin demonstrates comprehensive feature bundling for pull request workflows.

**PR Review Plugin Architecture**

```mermaid
graph TB
    User["User:<br/>/review-pr"]
    
    ReviewCmd["commands/review-pr.md"]
    SecurityCmd["commands/check-security.md"]
    TestCmd["commands/check-tests.md"]
    
    SecurityAgent["agents/security-reviewer.md"]
    TestAgent["agents/test-checker.md"]
    PerfAgent["agents/performance-analyzer.md"]
    
    GitHubMCP["mcp/github-config.json"]
    PreHook["hooks/pre-review.js"]
    
    User --> ReviewCmd
    ReviewCmd --> SecurityAgent
    ReviewCmd --> TestAgent
    ReviewCmd --> PerfAgent
    
    ReviewCmd --> GitHubMCP
    ReviewCmd --> PreHook
    
    SecurityCmd --> SecurityAgent
    TestCmd --> TestAgent
```

Sources: [INDEX.md:148-173](), [README.md:612-627]()

### PR Review Components

**Directory Structure:**
```
07-plugins/pr-review/
├── plugin.yaml
├── commands/
│   ├── review-pr.md
│   ├── check-security.md
│   └── check-tests.md
├── agents/
│   ├── security-reviewer.md
│   ├── test-checker.md
│   └── performance-analyzer.md
├── mcp/
│   └── github-config.json
├── hooks/
│   └── pre-review.js
└── README.md
```

Sources: [INDEX.md:148-173]()

**Workflow Integration:**

1. **User Command:** `/review-pr` executes `commands/review-pr.md`
2. **GitHub Fetch:** Uses `mcp/github-config.json` to retrieve PR data via `/mcp__github__get_pr`
3. **Pre-validation:** `hooks/pre-review.js` runs validation checks
4. **Delegation:** Main agent delegates to:
   - `agents/security-reviewer.md` for vulnerability analysis
   - `agents/test-checker.md` for coverage verification
   - `agents/performance-analyzer.md` for performance impact
5. **Synthesis:** Main agent combines subagent findings into comprehensive review

Sources: [README.md:612-627]()

---

## Example Plugin: DevOps Automation

The `devops-automation` plugin provides deployment, rollback, and incident response capabilities.

**DevOps Plugin Component Map**

```mermaid
graph TB
    DeployCmd["commands/deploy.md"]
    RollbackCmd["commands/rollback.md"]
    StatusCmd["commands/status.md"]
    IncidentCmd["commands/incident.md"]
    
    DeployAgent["agents/deployment-specialist.md"]
    IncidentAgent["agents/incident-commander.md"]
    AlertAgent["agents/alert-analyzer.md"]
    
    K8sMCP["mcp/kubernetes-config.json"]
    
    PreDeployHook["hooks/pre-deploy.js"]
    PostDeployHook["hooks/post-deploy.js"]
    
    DeployScript["scripts/deploy.sh"]
    RollbackScript["scripts/rollback.sh"]
    HealthScript["scripts/health-check.sh"]
    
    DeployCmd --> DeployAgent
    DeployCmd --> K8sMCP
    DeployCmd --> PreDeployHook
    DeployCmd --> DeployScript
    DeployCmd --> PostDeployHook
    
    RollbackCmd --> DeployAgent
    RollbackCmd --> RollbackScript
    
    IncidentCmd --> IncidentAgent
    IncidentCmd --> AlertAgent
    
    StatusCmd --> K8sMCP
    StatusCmd --> HealthScript
```

Sources: [INDEX.md:175-205](), [README.md:643-658]()

### DevOps Components

**Full Structure:**
```
07-plugins/devops-automation/
├── plugin.yaml
├── commands/
│   ├── deploy.md
│   ├── rollback.md
│   ├── status.md
│   └── incident.md
├── agents/
│   ├── deployment-specialist.md
│   ├── incident-commander.md
│   └── alert-analyzer.md
├── mcp/
│   └── kubernetes-config.json
├── hooks/
│   ├── pre-deploy.js
│   └── post-deploy.js
├── scripts/
│   ├── deploy.sh
│   ├── rollback.sh
│   └── health-check.sh
└── README.md
```

Sources: [INDEX.md:175-205]()

**Key Features:**

| Command | Agent | MCP | Hooks | Scripts | Purpose |
|---------|-------|-----|-------|---------|---------|
| `/deploy` | `deployment-specialist.md` | `kubernetes-config.json` | `pre-deploy.js`, `post-deploy.js` | `deploy.sh`, `health-check.sh` | Deploy to production |
| `/rollback` | `deployment-specialist.md` | `kubernetes-config.json` | - | `rollback.sh` | Revert deployment |
| `/status` | - | `kubernetes-config.json` | - | `health-check.sh` | Check system health |
| `/incident` | `incident-commander.md`, `alert-analyzer.md` | `kubernetes-config.json` | - | - | Incident response |

Sources: [INDEX.md:175-205](), [README.md:643-658]()

---

## Example Plugin: Documentation

The `documentation` plugin automates API documentation, README generation, and doc synchronization.

**Documentation Plugin Structure:**
```
07-plugins/documentation/
├── plugin.yaml
├── commands/
│   ├── generate-api-docs.md
│   ├── generate-readme.md
│   ├── sync-docs.md
│   └── validate-docs.md
├── agents/
│   ├── api-documenter.md
│   ├── code-commentator.md
│   └── example-generator.md
├── mcp/
│   └── github-docs-config.json
├── templates/
│   ├── api-endpoint.md
│   ├── function-docs.md
│   └── adr-template.md
└── README.md
```

Sources: [INDEX.md:208-237]()

**Template Usage Flow:**

```mermaid
graph LR
    GenCmd["commands/generate-api-docs.md"]
    APIAgent["agents/api-documenter.md"]
    EndpointTmpl["templates/api-endpoint.md"]
    FuncTmpl["templates/function-docs.md"]
    GitHubMCP["mcp/github-docs-config.json"]
    Output["docs/api.md"]
    
    GenCmd --> APIAgent
    APIAgent --> EndpointTmpl
    APIAgent --> FuncTmpl
    APIAgent --> GitHubMCP
    APIAgent --> Output
```

Sources: [INDEX.md:208-237]()

---

## Plugin Installation and Management

Plugins are installed via the `/plugin install` command, which processes the `plugin.yaml` manifest and copies components to appropriate locations.

**Installation Process**

```mermaid
sequenceDiagram
    participant User
    participant CLI["Claude CLI"]
    participant Registry["Plugin Registry"]
    participant FS["File System"]
    participant Config["Configuration"]
    
    User->>CLI: "/plugin install pr-review"
    CLI->>Registry: "Fetch pr-review plugin"
    Registry-->>CLI: "plugin.yaml + files"
    CLI->>CLI: "Validate dependencies"
    CLI->>FS: "Copy commands/*.md to .claude/commands/"
    CLI->>FS: "Copy agents/*.md to .claude/agents/"
    CLI->>Config: "Merge mcp/*.json into .claude/mcp.json"
    CLI->>FS: "Copy hooks/*.{sh,js} to .claude/hooks/"
    CLI->>FS: "chmod +x hooks/*"
    CLI->>Config: "Register plugin in .claude/plugins.json"
    CLI-->>User: "pr-review installed"
```

Sources: [README.md:308-315](), [LEARNING-ROADMAP.md:188-192]()

### Installation Commands

| Command | Purpose | Example |
|---------|---------|---------|
| `/plugin install <name>` | Install plugin from registry | `/plugin install pr-review` |
| `/plugin list` | Show installed plugins | `/plugin list` |
| `/plugin uninstall <name>` | Remove plugin | `/plugin uninstall pr-review` |
| `/plugin update <name>` | Update to latest version | `/plugin update pr-review` |
| `/plugin search <query>` | Search plugin registry | `/plugin search security` |

Sources: [README.md:308-315](), [QUICK_REFERENCE.md:54-59]()

### Manual Installation

Plugins can be installed manually by copying the directory structure:

```bash
# Copy entire plugin directory
cp -r 07-plugins/pr-review ~/.claude/plugins/pr-review

# Install components manually
cp 07-plugins/pr-review/commands/*.md .claude/commands/
cp 07-plugins/pr-review/agents/*.md .claude/agents/
cp 07-plugins/pr-review/hooks/*.js ~/.claude/hooks/
chmod +x ~/.claude/hooks/*.js

# Merge MCP config
# (Manually merge JSON or use jq)
```

Sources: [QUICK_REFERENCE.md:54-59](), [README.md:308-315]()

---

## Creating Custom Plugins

Teams can create custom plugins to package their specific workflows.

**Plugin Creation Workflow**

```mermaid
graph TB
    Start["Identify Workflow Need"]
    Design["Design Components"]
    CreateDir["Create Plugin Directory"]
    Manifest["Write plugin.yaml"]
    Commands["Create Slash Commands"]
    Agents["Create Subagents"]
    MCP["Configure MCP"]
    Hooks["Add Hooks"]
    Scripts["Add Scripts"]
    Templates["Add Templates"]
    Test["Test Plugin"]
    Document["Write README.md"]
    Distribute["Distribute/Publish"]
    
    Start --> Design
    Design --> CreateDir
    CreateDir --> Manifest
    Manifest --> Commands
    Manifest --> Agents
    Manifest --> MCP
    Manifest --> Hooks
    Manifest --> Scripts
    Manifest --> Templates
    Commands --> Test
    Agents --> Test
    MCP --> Test
    Hooks --> Test
    Scripts --> Test
    Templates --> Test
    Test --> Document
    Document --> Distribute
```

Sources: [README.md:715-723]()

### Plugin Development Checklist

- [ ] **Define Purpose:** Clear problem statement and user workflow
- [ ] **Plan Components:** Determine which features to bundle (commands, agents, MCP, hooks)
- [ ] **Create Structure:** Set up standard directory layout
- [ ] **Write Manifest:** Create `plugin.yaml` with metadata and component declarations
- [ ] **Implement Commands:** Create `.md` files in `commands/`
- [ ] **Implement Agents:** Create `.md` files in `agents/` with YAML frontmatter
- [ ] **Configure MCP:** Add `.json` configs in `mcp/` for external integrations
- [ ] **Add Hooks:** Create executable scripts in `hooks/`
- [ ] **Add Utilities:** Include helper scripts in `scripts/`
- [ ] **Add Templates:** Include reusable files in `templates/`
- [ ] **Test Integration:** Verify all components work together
- [ ] **Document:** Write comprehensive `README.md` with installation and usage
- [ ] **Version Control:** Commit to Git for team sharing
- [ ] **Publish:** Optionally submit to plugin registry

Sources: [README.md:715-723]()

---

## Plugin Configuration and Settings

Plugins can define default settings that are applied upon installation.

**Settings Integration:**

```json
{
  "plugins": {
    "pr-review": {
      "enabled": true,
      "autoCheckpoints": true,
      "settings": {
        "securityLevel": "high",
        "testCoverageThreshold": 80,
        "performanceBaseline": "main"
      }
    },
    "devops-automation": {
      "enabled": true,
      "settings": {
        "deploymentEnvironment": "staging",
        "rollbackStrategy": "blue-green",
        "healthCheckRetries": 3
      }
    }
  }
}
```

This configuration would be stored in `.claude/settings.json` or `.claude/plugins.json`.

Sources: [README.md:446-458](), [claude_concepts_guide.md:20]()

---

## Plugin vs Individual Features

**Decision Matrix:**

| Scenario | Use Individual Features | Use Plugin |
|----------|------------------------|------------|
| **Quick one-time task** | ✅ Install single slash command | ❌ Overhead not needed |
| **Team onboarding** | ❌ Too many manual steps | ✅ Single install command |
| **Custom workflow** | ✅ Mix and match features | ⚠️ Consider creating plugin |
| **Standard process** | ❌ Risk of inconsistency | ✅ Guaranteed consistency |
| **Complex integration** | ❌ Many dependencies | ✅ Bundles all dependencies |
| **Distribution** | ❌ Hard to share | ✅ Easy to share |
| **Updates** | ❌ Update each component | ✅ Update entire plugin |
| **Learning** | ✅ Understand each piece | ❌ Black box initially |

Sources: [README.md:56-90](), [LEARNING-ROADMAP.md:161-213]()

---

## Plugin Lifecycle and Updates

**Version Management Flow:**

```mermaid
graph LR
    V1["v1.0.0<br/>Initial Release"]
    V1_1["v1.1.0<br/>Feature Addition"]
    V1_2["v1.2.0<br/>Bug Fixes"]
    V2["v2.0.0<br/>Breaking Changes"]
    
    V1 -->|"Add commands"| V1_1
    V1_1 -->|"Fix hooks"| V1_2
    V1_2 -->|"Restructure agents"| V2
    
    Install["User: /plugin install pr-review"]
    Update["User: /plugin update pr-review"]
    Migrate["Migration Script"]
    
    Install -.->|"Installs"| V1
    V1 -->|"Time passes"| V2
    Update -.->|"Updates to"| V2
    V2 -->|"Runs"| Migrate
```

Sources: [README.md:308-315]()

### Semantic Versioning for Plugins

- **Major (X.0.0):** Breaking changes (manifest structure, component locations)
- **Minor (1.X.0):** New features (additional commands, agents)
- **Patch (1.0.X):** Bug fixes, documentation updates

Plugin manifests should specify minimum Claude Code version:

```yaml
name: pr-review
version: 2.1.0
minClaudeVersion: 1.5.0
```

Sources: [README.md:746-748]()

---

## Best Practices

### Plugin Design

| ✅ Do | ❌ Don't |
|------|---------|
| Bundle related features that work together | Create kitchen-sink plugins with unrelated features |
| Use clear, descriptive names | Use ambiguous or generic names |
| Document all components in README | Assume users know how to use features |
| Version plugins semantically | Break compatibility without version bump |
| Test all component interactions | Ship untested combinations |
| Provide configuration examples | Hardcode values without flexibility |
| Include troubleshooting guide | Ignore common installation issues |

Sources: [README.md:663-680]()

### Distribution

| ✅ Do | ❌ Don't |
|------|---------|
| Publish to team registry or Git | Share via ad-hoc file transfers |
| Include LICENSE file | Forget licensing information |
| Tag releases with version numbers | Push without version tracking |
| Maintain CHANGELOG.md | Make silent breaking changes |
| Provide installation instructions | Assume installation is obvious |
| Test on clean environment | Only test in your setup |

Sources: [README.md:715-723]()

### Security

| ✅ Do | ❌ Don't |
|------|---------|
| Use environment variables for secrets | Hardcode API keys or credentials |
| Validate hook script sources | Execute untrusted scripts |
| Document required permissions | Request excessive permissions |
| Review third-party plugins | Blindly install unknown plugins |
| Sandbox script execution | Allow unrestricted file access |

Sources: [README.md:663-680]()

---

## Plugin Comparison Table

| Plugin | Commands | Agents | MCP | Hooks | Scripts | Use Case |
|--------|----------|--------|-----|-------|---------|----------|
| **pr-review** | 3 | 3 | GitHub | 1 | - | Pull request workflow |
| **devops-automation** | 4 | 3 | Kubernetes | 2 | 3 | Deployment and incidents |
| **documentation** | 4 | 3 | GitHub | - | - | Doc generation and sync |

Sources: [INDEX.md:144-237]()

---

## Troubleshooting

### Plugin Installation Issues

**Problem:** Plugin not found

```bash
# Solution: Check plugin name spelling
/plugin search pr-review
/plugin list  # Check if already installed
```

**Problem:** Dependency conflict

```bash
# Solution: Check plugin.yaml dependencies
cat ~/.claude/plugins/pr-review/plugin.yaml | grep dependencies
# Install missing MCP servers first
```

**Problem:** Commands not working

```bash
# Solution: Verify command files copied
ls -la .claude/commands/
# Re-install plugin if needed
/plugin uninstall pr-review
/plugin install pr-review
```

Sources: [README.md:683-702]()

### Component Conflicts

**Problem:** Multiple plugins defining same command

```bash
# Solution: Check command priorities
/plugin list  # See all installed plugins
# Uninstall conflicting plugin or rename command
```

**Problem:** Hook execution failures

```bash
# Solution: Verify hook permissions
ls -la ~/.claude/hooks/
chmod +x ~/.claude/hooks/pre-review.js
# Check hook logs
tail -f ~/.claude/logs/hooks.log
```

Sources: [README.md:683-702]()

---

