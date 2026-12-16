<!-- source: DeepWiki mcp.deepwiki.com · repo Jeffallan/claude-skills · page 5 Plugin Distribution · fetched 2026-11-19 -->

# Plugin Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [docs/ATLASSIAN_MCP_SETUP.md](docs/ATLASSIAN_MCP_SETUP.md)
- [docs/SUPPORTED_AGENTS.md](docs/SUPPORTED_AGENTS.md)
- [docs/WORKFLOW_COMMANDS.md](docs/WORKFLOW_COMMANDS.md)
- [docs/local_skill_development.md](docs/local_skill_development.md)
- [site/src/content/docs/index.mdx](site/src/content/docs/index.mdx)
- [site/src/styles/custom.css](site/src/styles/custom.css)
- [skills/cloud-architect/references/cost.md](skills/cloud-architect/references/cost.md)
- [skills/cloud-architect/references/multi-cloud.md](skills/cloud-architect/references/multi-cloud.md)

</details>



## Purpose and Scope

This document explains how the fullstack-dev-skills plugin is packaged, distributed, and installed across AI agents. It covers the two-layer packaging architecture (marketplace and plugin definitions), the marketplace distribution system, agent compatibility via the Agent Skills specification, and the four installation methods available to users.

For details on the plugin definition file structure and metadata fields, see [Plugin Definition Files](#5.1). For a comprehensive list of compatible agents and their installation locations, see [Agent Compatibility](#5.2). For step-by-step installation instructions, see [Installation Methods](#5.3).

---

## Two-Layer Packaging Architecture

The plugin uses a two-layer architecture where `marketplace.json` defines the marketplace-level metadata and can contain multiple plugins, while `plugin.json` defines the individual plugin's structure.

```mermaid
graph TB
    subgraph "Repository Root"
        README["README.md"]
        SKILLS["skills/<br/>66 skill directories"]
        COMMANDS["commands/<br/>9 workflow commands"]
    end
    
    subgraph ".claude-plugin/"
        MARKET["marketplace.json<br/>Marketplace Layer"]
        PLUGIN["plugin.json<br/>Plugin Layer"]
    end
    
    subgraph "Marketplace Entry"
        NAME["name: fullstack-dev-skills"]
        OWNER["owner: jeffallan"]
        META["metadata:<br/>description, version"]
        PLUGINS["plugins: [...]"]
    end
    
    subgraph "Plugin Entry"
        PNAME["name: fullstack-dev-skills"]
        VER["version: 0.4.7"]
        DESC["description: 66 skills..."]
        AUTHOR["author: jeffallan"]
        PATHS["skills: ./skills/<br/>commands: ./commands/"]
    end
    
    MARKET --> NAME
    MARKET --> OWNER
    MARKET --> META
    MARKET --> PLUGINS
    
    PLUGINS --> PLUGIN
    
    PLUGIN --> PNAME
    PLUGIN --> VER
    PLUGIN --> DESC
    PLUGIN --> AUTHOR
    PLUGIN --> PATHS
    
    PATHS --> SKILLS
    PATHS --> COMMANDS
```

**Marketplace Layer Structure**

The marketplace layer at [.claude-plugin/marketplace.json:1-87]() defines:
- Marketplace owner (`jeffallan`)
- Top-level metadata (description, version)
- Array of plugins contained in this marketplace
- Each plugin's source path relative to repository root

**Plugin Layer Structure**

The plugin layer at [.claude-plugin/plugin.json:1-64]() defines:
- Plugin-specific metadata (name, version, description)
- Author information
- Repository and license
- Keywords for discoverability
- Relative paths to `skills/` and `commands/` directories

**Relationship Between Layers**

| Field | marketplace.json | plugin.json | Synchronized |
|-------|------------------|-------------|--------------|
| `version` | Line 8 | Line 3 | Yes (via update-docs.py) |
| `description` | Line 7 (short) | Line 4 (detailed) | No |
| `name` | Line 2, 12 | Line 2 | Yes (always identical) |
| `keywords` | Line 23-72 | Line 11-60 | Yes (duplicated) |
| `skills` path | Line 83 | Line 62 | Yes (both `./skills/`) |
| `commands` path | Line 84 | Line 63 | Yes (both `./commands/`) |

Sources: [.claude-plugin/marketplace.json:1-87](), [.claude-plugin/plugin.json:1-64]()

---

## Marketplace Distribution Model

The plugin is distributed through GitHub as a marketplace that agents can install from.

```mermaid
graph LR
    subgraph "Source Repository"
        REPO["github.com/jeffallan/<br/>claude-skills"]
        RELEASE["Git Tags<br/>v0.4.7"]
    end
    
    subgraph "Agent Plugin System"
        MCACHE["~/.claude/plugins/<br/>marketplaces/jeffallan/<br/>claude-skills/"]
        PCACHE["~/.claude/plugins/<br/>cache/jeffallan/<br/>fullstack-dev-skills/<br/>0.4.7/"]
        INSTALLED["~/.claude/plugins/<br/>installed_plugins.json"]
    end
    
    subgraph "User Commands"
        ADD["/plugin marketplace add<br/>jeffallan/claude-skills"]
        INSTALL["/plugin install<br/>fullstack-dev-skills@jeffallan"]
    end
    
    ADD -->|"git clone"| MCACHE
    INSTALL -->|"copy snapshot"| PCACHE
    PCACHE --> INSTALLED
    REPO --> MCACHE
    RELEASE --> PCACHE
```

**Distribution Flow**

1. **Marketplace Registration**: User runs `/plugin marketplace add jeffallan/claude-skills`
2. **Git Clone**: Agent clones repository to `~/.claude/plugins/marketplaces/jeffallan/claude-skills/`
3. **Plugin Discovery**: Agent reads [.claude-plugin/marketplace.json:10-86]() to find available plugins
4. **Installation**: User runs `/plugin install fullstack-dev-skills@jeffallan`
5. **Snapshot Creation**: Agent copies clean snapshot from marketplace to `~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.7/`
6. **Load**: Agent loads plugin content from cache directory at session start

**Key Directories**

| Directory | Purpose | Managed By |
|-----------|---------|------------|
| `~/.claude/plugins/marketplaces/<owner>/<repo>/` | Git clone of marketplace repository | Agent (auto-updated) |
| `~/.claude/plugins/cache/<owner>/<plugin>/<version>/` | Installed snapshot (what CLI loads) | Agent (clean copy) |
| Working copy (e.g., `~/projects/claude-skills/`) | Local development | User (manual git operations) |

Sources: [docs/local_skill_development.md:16-28]()

---

## Agent Skills Specification Compliance

The plugin follows the [Agent Skills specification](https://agentskills.io/specification), an open standard for packaging reusable AI agent capabilities. This ensures portability across any agent that implements the specification.

```mermaid
graph TB
    subgraph "Agent Skills Specification"
        SPEC["agentskills.io/specification"]
        STRUCT["Directory Structure:<br/>skills/ and commands/"]
        META["Metadata Format:<br/>YAML frontmatter"]
        DISC["Discovery Mechanism:<br/>Trigger matching"]
    end
    
    subgraph "fullstack-dev-skills Plugin"
        PJSON["plugin.json<br/>skills: ./skills/<br/>commands: ./commands/"]
        SKILLS66["66 skills/<br/>SKILL.md with YAML"]
        COMMANDS9["9 commands/<br/>COMMAND.md with YAML"]
    end
    
    subgraph "Compatible Agents (15+)"
        CLAUDE["Claude Code<br/>Anthropic"]
        COPILOT["GitHub Copilot<br/>Microsoft"]
        CURSOR["Cursor IDE"]
        GOOSE["Goose<br/>Block"]
        ROO["Roo Code<br/>VS Code"]
        AMP["Amp<br/>Sourcegraph"]
        MORE["...10 more agents"]
    end
    
    SPEC --> STRUCT
    SPEC --> META
    SPEC --> DISC
    
    STRUCT --> PJSON
    META --> SKILLS66
    META --> COMMANDS9
    DISC --> SKILLS66
    
    PJSON --> CLAUDE
    PJSON --> COPILOT
    PJSON --> CURSOR
    PJSON --> GOOSE
    PJSON --> ROO
    PJSON --> AMP
    PJSON --> MORE
```

**Specification Compliance Requirements**

| Requirement | Implementation | Location |
|-------------|----------------|----------|
| Plugin definition file | `plugin.json` with required fields | [.claude-plugin/plugin.json:1-64]() |
| Skills directory | `./skills/` with subdirectories per skill | Line 62 |
| Commands directory | `./commands/` with command definitions | Line 63 |
| Skill metadata | YAML frontmatter with triggers, role, scope | Each `skills/*/SKILL.md` |
| Command metadata | YAML frontmatter with name, description | Each `commands/*/COMMAND.md` |

**Compatible Agents List**

From [docs/SUPPORTED_AGENTS.md:7-19]():

| Agent | Developer | Type | Status |
|-------|-----------|------|--------|
| Claude Code | Anthropic | CLI | Native support |
| GitHub Copilot | Microsoft/GitHub | VS Code, CLI | Agent Skills in VS Code |
| Cursor | Cursor | IDE | Cursor Skills |
| Goose | Block | CLI, Desktop | Goose Docs |
| Roo Code | Roo Code Inc | VS Code | Roo Skills |
| Amp | Sourcegraph | CLI, VS Code | Amp Skills |
| Gemini CLI | Google | CLI | Gemini Skills |
| Letta | Letta AI | CLI | Letta Skills |
| Codex CLI | OpenAI | CLI | Codex Skills |
| OpenCode | OpenCode AI | CLI | OpenCode Skills |
| AdaL CLI | SylphAI | CLI | AdaL Skills |

Sources: [docs/SUPPORTED_AGENTS.md:1-48](), [.claude-plugin/plugin.json:1-64]()

---

## Installation Methods

Users can install the plugin through four methods, each suited to different use cases.

### Method 1: Marketplace Installation (Recommended)

```bash
# Step 1: Add the marketplace
/plugin marketplace add jeffallan/claude-skills

# Step 2: Install the plugin
/plugin install fullstack-dev-skills@jeffallan
```

**Installation Path**: `~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.7/`

**Advantages**:
- Automatic updates when new versions are released
- Clean installation with no development artifacts
- Managed by the agent's plugin system

### Method 2: Direct GitHub Installation

```bash
# Install directly from GitHub URL
/plugin install https://github.com/jeffallan/claude-skills
```

**Installation Path**: Same cache directory structure

**Use Case**: One-time installation without adding marketplace

### Method 3: Local Development Symlink

For contributors modifying skills or testing changes:

```bash
# Using Makefile (recommended)
make dev-link      # Create symlink to working copy
# ... make changes, restart agent to test ...
make dev-unlink    # Restore released version
```

**Manual Symlink Process** from [docs/local_skill_development.md:54-76]():

```bash
# Step 1: Backup cached version
mv ~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.7 \
   ~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.7.bak

# Step 2: Create symlink to working copy
ln -s /path/to/your/working/copy \
   ~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.7

# Step 3: Restart agent to load changes
```

**Development Workflow**:
1. Edit files in working copy
2. Restart agent (no hot-reload; plugins load at session start)
3. Test changes
4. Iterate

**Reverting to Released Version**:
```bash
rm ~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.7
mv ~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.7.bak \
   ~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.7
```

**Important Caveats** from [docs/local_skill_development.md:106-125]():
- Agent auto-updates may replace the symlink with a fresh cache copy
- Working copy includes `.git/`, IDE files, uncommitted work (generally harmless)
- Must restart agent after every change (no hot-reload)

### Method 4: skills.sh Script (Legacy)

Some agents support the `skills.sh` script for installation:

```bash
curl -sL https://raw.githubusercontent.com/jeffallan/claude-skills/main/scripts/skills.sh | bash
```

**Not Recommended**: Use marketplace installation instead for better version management.

Sources: [docs/local_skill_development.md:1-161](), [site/src/content/docs/index.mdx:34-44]()

---

## Distribution Flow Diagram

```mermaid
graph TB
    subgraph "Development"
        DEV["Developer<br/>Commits & Tags"]
        GH["GitHub Repository<br/>jeffallan/claude-skills"]
        REL["Release Workflow<br/>.github/workflows/release.yml"]
    end
    
    subgraph "Version Synchronization"
        VER["version.json<br/>Single Source of Truth"]
        UPD["update-docs.py<br/>Sync to 7+ files"]
        MJSON["marketplace.json:8"]
        PJSON["plugin.json:3"]
        README["README.md"]
    end
    
    subgraph "Distribution Channels"
        MARKET["Plugin Marketplace<br/>jeffallan/claude-skills"]
        SITE["Documentation Site<br/>jeffallan.github.io/<br/>claude-skills"]
    end
    
    subgraph "Agent Installation"
        CACHE["~/.claude/plugins/cache/<br/>jeffallan/<br/>fullstack-dev-skills/0.4.7/"]
        SESSION["Agent Session<br/>Loads at Start"]
    end
    
    subgraph "User Experience"
        USER["User invokes:<br/>/use nextjs-expert<br/>/project:planning:create-epic-plan"]
        LOAD["Agent loads:<br/>skills/nextjs-expert/SKILL.md<br/>commands/planning/create-epic-plan/COMMAND.md"]
    end
    
    DEV --> GH
    GH --> REL
    REL --> VER
    
    VER --> UPD
    UPD --> MJSON
    UPD --> PJSON
    UPD --> README
    
    MJSON --> MARKET
    PJSON --> MARKET
    GH --> MARKET
    
    REL --> SITE
    
    MARKET -->|"/plugin install"| CACHE
    CACHE --> SESSION
    SESSION --> LOAD
    USER --> LOAD
```

**Version Synchronization Process**

When a new version is released, [scripts/update-docs.py]() synchronizes the version number from `version.json` to:
1. `.claude-plugin/marketplace.json` (line 8)
2. `.claude-plugin/plugin.json` (line 3)
3. `README.md`
4. `QUICKSTART.md`
5. `ROADMAP.md`
6. `docs/social-preview.html`
7. Documentation site pages

This ensures consistency across all distribution artifacts and prevents version drift.

**Skill/Command Loading**

At runtime, when a user invokes a skill (explicitly via `/use nextjs-expert` or implicitly via trigger matching) or command (via `/project:planning:create-epic-plan`), the agent:
1. Reads from `~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.7/`
2. Locates `skills/nextjs-expert/SKILL.md` or `commands/planning/create-epic-plan/COMMAND.md`
3. Parses YAML frontmatter for metadata
4. Loads skill/command content into context
5. Routes to reference files if keywords match (skills only)

Sources: [.claude-plugin/marketplace.json:1-87](), [.claude-plugin/plugin.json:1-64](), [docs/local_skill_development.md:16-28]()

---

## Plugin Cache Structure

The installed plugin has a specific directory structure that agents recognize:

```
~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.7/
├── .claude-plugin/
│   ├── plugin.json                    # Plugin metadata
│   └── marketplace.json               # Marketplace metadata (copied for reference)
├── skills/
│   ├── python-expert/
│   │   ├── SKILL.md                   # Skill core (80-100 lines)
│   │   └── references/                # Deep references (100-600 lines each)
│   │       ├── async-patterns.md
│   │       ├── testing.md
│   │       └── performance.md
│   ├── nextjs-expert/
│   │   ├── SKILL.md
│   │   └── references/
│   └── ... (64 more skills)
├── commands/
│   ├── planning/
│   │   └── create-epic-plan/
│   │       └── COMMAND.md             # Workflow command definition
│   ├── execution/
│   │   ├── execute-ticket/
│   │   └── complete-ticket/
│   └── ... (7 more command groups)
├── README.md                          # Repository documentation
└── version.json                       # Version metadata (not used by agent)
```

**Key Files Loaded by Agents**:
- `plugin.json`: Read to discover skills and commands directories
- `skills/*/SKILL.md`: Loaded when skill is activated
- `skills/*/references/*.md`: Loaded on-demand when routing keywords match
- `commands/**/COMMAND.md`: Loaded when command is invoked

**Files Not Loaded**:
- `.git/` (excluded from cache, only in marketplace clone)
- `docs/` (documentation, not runtime content)
- `scripts/` (development tooling)
- `site/` (documentation site source)
- `.github/` (CI/CD workflows)

Sources: [.claude-plugin/plugin.json:62-63](), [docs/local_skill_development.md:16-28]()

---

## Auto-Update Behavior

Agents may periodically check for plugin updates and auto-update marketplace clones.

**Update Trigger**: Typically when agent detects new version tag in GitHub repository

**Update Process**:
1. Agent performs `git pull` in `~/.claude/plugins/marketplaces/jeffallan/claude-skills/`
2. Agent checks if new version exists in `marketplace.json`
3. If version differs from installed, prompts user to upgrade
4. User confirms: Agent creates new cache directory with new version number
5. Agent updates `installed_plugins.json` with new version

**Impact on Local Development Symlinks** from [docs/local_skill_development.md:106-112]():
- Auto-update may **replace symlink with fresh cache copy**, breaking local development
- Auto-update may **write into symlinked directory** (i.e., into your working copy)
- Check and re-create symlink if it stops working unexpectedly

**Disabling Auto-Updates**: Varies by agent; consult agent-specific documentation.

Sources: [docs/local_skill_development.md:106-125]()

---

