<!-- source: DeepWiki mcp.deepwiki.com · repo shanraisshan/claude-code-best-practice · page 4 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/HOOKS-README.md](.claude/hooks/HOOKS-README.md)
- [.claude/hooks/config/hooks-config.json](.claude/hooks/config/hooks-config.json)
- [.claude/hooks/scripts/hooks.py](.claude/hooks/scripts/hooks.py)
- [.claude/hooks/sounds/precompact/precompact.mp3](.claude/hooks/sounds/precompact/precompact.mp3)
- [.claude/hooks/sounds/precompact/precompact.wav](.claude/hooks/sounds/precompact/precompact.wav)
- [.claude/settings.json](.claude/settings.json)
- [README.md](README.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)

</details>



The Configuration System in Claude Code provides a hierarchical, multi-level settings architecture that controls permissions, model selection, MCP server integration, hooks, sandbox isolation, UI customization, and environment variables. This system manages over 80 settings and 180+ environment variables to orchestrate autonomous agent behavior. [best-practice/claude-settings.md:6-6]()

For information about individual settings fields and their values, see [Settings Hierarchy](#4.1). For permission-specific configuration, see [Permissions System](#4.2). For sandbox isolation settings, see [Sandbox Security](#4.3). For environment variables configurable via `settings.json`, see [Environment Variables](#4.4). For model selection and aliases, see [Model Configuration](#4.5).

---

## Settings Hierarchy and Precedence

Claude Code implements a five-level settings hierarchy with an additional managed policy layer. Settings from higher-priority sources override those from lower-priority sources, except for array values (like `permissions.allow`) which are **concatenated and deduplicated** across scopes. Deny rules always take precedence regardless of source level. [best-practice/claude-settings.md:32-61]()

**Natural Language to Code Entity: Settings Precedence (Diagram 1)**

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NL_Org["Organizational Policy"]
        NL_Sess["Session Flag"]
        NL_Local["Personal Project Preference"]
        NL_Team["Team Standard"]
        NL_Global["Global Default"]
    end

    subgraph "Code_Entity_Space"
        Managed["1. managed-settings.json<br/>(Highest Priority)"]
        CLI["2. Command Line Args<br/>(e.g. --model)"]
        Local["3. .claude/settings.local.json"]
        Project["4. .claude/settings.json"]
        User["5. ~/.claude/settings.json"]
    end

    NL_Org --> Managed
    NL_Sess --> CLI
    NL_Local --> Local
    NL_Team --> Project
    NL_Global --> User

    Managed --> Merger["Settings Merger Logic"]
    CLI --> Merger
    Local --> Merger
    Project --> Merger
    User --> Merger

    Merger --> Runtime["Effective Config"]
```
Sources: [best-practice/claude-settings.md:32-61](), [changelog/best-practice/claude-settings/changelog.md:20-20]()

### Managed Settings Internal Precedence

Within the managed tier, precedence is strictly enforced. Delivery methods include MDM profiles, Registry policies, and file-based configurations using the `managed-settings.d/` drop-in directory pattern (v2.1.83). Precedence within the managed tier follows: server-managed > MDM/OS-level policies > file-based > HKCU registry. [best-practice/claude-settings.md:44-51]()

| Priority | Source | Location |
|----------|--------|----------|
| 1 | Server-managed | Remote delivery |
| 2 | MDM profiles | macOS: `com.anthropic.claudecode` plist |
| 3 | Registry policies | Windows: `HKLM\SOFTWARE\Policies\ClaudeCode` |
| 4 | File-based | `managed-settings.d/*.json` + `managed-settings.json` |

Sources: [best-practice/claude-settings.md:44-51]()

---

## Configuration Files

**Configuration File Locations and Roles (Table 1)**

| File Path | Scope | Shared? | Git Tracking | Purpose |
|-----------|-------|---------|--------------|---------|
| `managed-settings.json` | Organization | Yes | No | Enforced security policies [best-practice/claude-settings.md:38]() |
| `.claude/settings.local.json` | Project | No | No | Personal project overrides [best-practice/claude-settings.md:40]() |
| `.claude/settings.json` | Project | Yes | Yes | Team-shared configuration [.claude/settings.json:1-85]() |
| `~/.claude/settings.json` | User | N/A | N/A | Global personal defaults [best-practice/claude-settings.md:42]() |

### Managed Settings File Paths

| Platform | Path |
|----------|------|
| macOS | `/Library/Application Support/ClaudeCode/managed-settings.json` |
| Linux/WSL | `/etc/claude-code/managed-settings.json` |
| Windows | `C:\Program Files\ClaudeCode\managed-settings.json` |

Sources: [best-practice/claude-settings.md:48-53]()

---

## Configuration Loading and Merging

**Configuration Loading Flow (Diagram 2)**

```mermaid
graph LR
    Startup["Claude Code Startup"]
    
    LoadManaged["Load Managed Settings"]
    LoadCLI["Parse CLI Arguments"]
    LoadLocal["Load .claude/settings.local.json"]
    LoadProject["Load .claude/settings.json"]
    LoadUser["Load ~/.claude/settings.json"]
    
    Merge["Merge All Sources"]
    
    ArrayConcat["Array Fields:<br/>Concatenate + Deduplicate"]
    ObjectMerge["Object Fields:<br/>Deep merge"]
    DenyPrecedence["Deny Rules:<br/>Absolute Priority"]
    
    Runtime["Runtime Configuration"]
    
    Startup --> LoadManaged
    Startup --> LoadCLI
    Startup --> LoadLocal
    Startup --> LoadProject
    Startup --> LoadUser
    
    LoadManaged --> Merge
    LoadCLI --> Merge
    LoadLocal --> Merge
    LoadProject --> Merge
    LoadUser --> Merge
    
    Merge --> ArrayConcat
    Merge --> ObjectMerge
    Merge --> DenyPrecedence
    
    ArrayConcat --> Runtime
    ObjectMerge --> Runtime
    DenyPrecedence --> Runtime
```
Sources: [best-practice/claude-settings.md:32-61](), [changelog/best-practice/claude-settings/changelog.md:46-46]()

---

## Configuration Domains

The configuration system controls several major functional domains:

**Natural Language to Code Entity: Configuration Domains (Diagram 3)**

```mermaid
graph TB
    subgraph "NL_Concept"
        NL_Perm["Who can do what?"]
        NL_Mod["Which model is used?"]
        NL_Tool["External Tooling"]
        NL_Hook["Lifecycle Triggers"]
        NL_Sand["Execution Barrier"]
        NL_UI["Visual Theme"]
    end

    subgraph "Code_Setting_Keys"
        Permissions["permissions.allow<br/>permissions.deny"]
        Models["model<br/>modelOverrides"]
        MCP["mcpServers<br/>.mcp.json"]
        Hooks["hooks.PreToolUse<br/>hooks.SessionStart"]
        Sandbox["sandbox.enabled<br/>sandbox.filesystem"]
        UI["statusLine<br/>spinnerVerbs"]
    end

    NL_Perm --> Permissions
    NL_Mod --> Models
    NL_Tool --> MCP
    NL_Hook --> Hooks
    NL_Sand --> Sandbox
    NL_UI --> UI
```
Sources: [best-practice/claude-settings.md:64-231](), [.claude/settings.json:2-88]()

### Permissions Domain
Controls tool access via `allow`, `ask`, and `deny` rules. Patterns support wildcards like `Edit(*)` or `Bash(*)`. Specific dangerous patterns like `Bash(rm *)` or `Bash(kill *)` are typically placed in the `ask` array to require manual confirmation. [.claude/settings.json:2-56]()

### Model Domain
Controls selection via the `model` key (e.g., `"sonnet"`, `"opus"`, `"haiku"`) and `modelOverrides` for provider-specific IDs like Bedrock ARNs. [best-practice/claude-settings.md:71-79](), [changelog/best-practice/claude-settings/changelog.md:55-55]()

### MCP Domain
Integrates Model Context Protocol servers via `.mcp.json` or `settings.json`. Managed by flags like `enableAllProjectMcpServers` and `allowManagedMcpServersOnly`. [.claude/settings.json:85-85](), [README.md:29-29](), [changelog/best-practice/claude-settings/changelog.md:17-17]()

### Hooks Domain
Configures handlers for lifecycle events including `PreToolUse`, `SessionStart`, and `SubagentStart`. There are 27 official hook events available as of v2.1.145, including `InstructionsLoaded` and `PermissionDenied`. [.claude/settings.json:86-260](), [.claude/hooks/HOOKS-README.md:4-35]()

### Sandbox Domain
Controls execution isolation and filesystem access via `sandbox.filesystem.allowWrite`, `denyRead`, etc., using path prefix semantics (`//`, `~/`, `/`, `./`). [changelog/best-practice/claude-settings/changelog.md:21-21]()

### UI Domain
Customizes the terminal experience using `statusLine`, `spinnerVerbs`, `spinnerTipsOverride`, and `outputStyle`. [.claude/settings.json:57-75]()

---

## Environment Variables

Claude Code supports variables set in the shell or via the `env` field in `settings.json`. [.claude/settings.json:82-84]()

| Variable | Scope | Purpose |
|----------|-------|---------|
| `ANTHROPIC_API_KEY` | Runtime | Primary authentication [best-practice/claude-settings.md:6-6]() |
| `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` | Runtime | Memory compaction threshold (default 80%) [.claude/settings.json:83-83]() |
| `CLAUDE_CODE_MAX_OUTPUT_TOKENS` | Runtime | Controls response length [changelog/best-practice/claude-settings/changelog.md:39-39]() |
| `CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS` | Startup | Disables git-related system prompts [changelog/best-practice/claude-settings/changelog.md:18-18]() |
| `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` | Startup | Enables experimental agent team hooks (15-17) [.claude/hooks/HOOKS-README.md:37-37]() |

---

## Related Pages

- **Settings Hierarchy** — [Settings Hierarchy](#4.1) — Detailed precedence model
- **Permissions System** — [Permissions System](#4.2) — Pattern matching and modes
- **Sandbox Security** — [Sandbox Security](#4.3) — Isolation and proxy settings
- **Environment Variables** — [Environment Variables](#4.4) — Startup vs Runtime variables
- **Model Configuration** — [Model Configuration](#4.5) — Selection, effort, and aliases
- **Project Structure** — [Project Structure](#4.6) — Organization of the `.claude/` directory

Sources: [best-practice/claude-settings.md:1-43](), [README.md:20-37]()

---

