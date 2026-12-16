<!-- source: DeepWiki mcp.deepwiki.com · repo luongnv89/claude-howto · page 6 External Integration · fetched 2026-11-19 -->

# External Integration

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



## Purpose and Scope

This page covers the mechanisms by which Claude Code connects to external systems, services, and automation workflows. External Integration enables Claude to interact with live data sources, trigger automated actions, and integrate with development tooling beyond its core capabilities.

The two primary external integration mechanisms are:
- **MCP Protocol** - For accessing external tools, APIs, and real-time data (see [MCP Protocol](#6.1))
- **Hooks System** - For event-driven automation and workflow triggers (see [Hooks System](#6.2))

This page provides an architectural overview of both systems. For implementation details, configuration syntax, and specific tool integrations, refer to the child pages listed above.

For internal context management (persistent memory across sessions), see [Persistent Context System](#4). For automated capabilities that don't require external systems, see [Auto-Invoked Capabilities](#5).

Sources: [README.md:1-749](), [LEARNING-ROADMAP.md:1-529]()

---

## Integration Architecture Overview

**Claude Code External Integration Architecture**

```mermaid
graph TB
    User["User/Developer"]
    CLI["Claude Code CLI"]
    MainAgent["Main Agent<br/>Conversation Context"]
    
    subgraph "External Integration Layer"
        MCP["MCP Protocol<br/>Live Data Access"]
        Hooks["Hooks System<br/>Event Automation"]
    end
    
    subgraph "External Systems"
        GitHub["GitHub API<br/>PRs, Issues, Repos"]
        DB["Database<br/>PostgreSQL/MySQL"]
        Slack["Slack API<br/>Team Communication"]
        FS["Filesystem<br/>Local/Remote Files"]
        Custom["Custom Services<br/>REST APIs"]
    end
    
    subgraph "Development Tools"
        Git["Git Operations"]
        Tests["Test Runners"]
        Linters["Code Formatters<br/>Linters"]
        CI["CI/CD Pipelines"]
    end
    
    User -->|"Input"| CLI
    CLI --> MainAgent
    
    MainAgent -->|"Real-time queries"| MCP
    MainAgent -->|"Triggers events"| Hooks
    
    MCP -->|"mcp.json config"| GitHub
    MCP -->|"mcp.json config"| DB
    MCP -->|"mcp.json config"| Slack
    MCP -->|"mcp.json config"| FS
    MCP -->|"mcp.json config"| Custom
    
    Hooks -->|"PreCommit, PostCommit"| Git
    Hooks -->|"PreToolUse, PostToolUse"| Tests
    Hooks -->|"PreToolUse:Write"| Linters
    Hooks -->|"SessionEnd"| CI
    
    GitHub -->|"Live data"| MCP
    DB -->|"Query results"| MCP
    Slack -->|"Messages"| MCP
    FS -->|"File contents"| MCP
    Custom -->|"API responses"| MCP
    
    Git -->|"Exit codes"| Hooks
    Tests -->|"Results"| Hooks
    Linters -->|"Status"| Hooks
    CI -->|"Notifications"| Hooks
    
    MCP -->|"Data"| MainAgent
    Hooks -->|"Validation/Execution"| MainAgent
    
    MainAgent -->|"Response"| CLI
    CLI -->|"Output"| User
```

Sources: [README.md:228-294](), High-level diagrams from context

---

## Integration Mechanisms: MCP vs Hooks

**Decision Matrix: When to Use Each Integration Type**

```mermaid
graph TD
    Question["Need external<br/>integration?"]
    
    Question -->|"Access live data"| DataQ["Data changes<br/>frequently?"]
    Question -->|"Automate workflow"| EventQ["Triggered by<br/>specific events?"]
    
    DataQ -->|"Yes"| MCP_Use["Use MCP Protocol<br/>.claude/mcp.json"]
    DataQ -->|"No"| Memory["Use Memory<br/>CLAUDE.md files"]
    
    EventQ -->|"Yes"| Hooks_Use["Use Hooks System<br/>~/.claude/hooks/"]
    EventQ -->|"No"| Skills["Use Skills<br/>Auto-invoked"]
    
    MCP_Use -->|"Examples"| MCP_Ex["GitHub PRs<br/>Database queries<br/>Slack messages<br/>API calls"]
    
    Hooks_Use -->|"Examples"| Hooks_Ex["Pre-commit validation<br/>Code formatting<br/>Security scanning<br/>Test execution"]
    
    Memory -->|"Examples"| Mem_Ex["Project standards<br/>Team preferences<br/>Documentation"]
    
    Skills -->|"Examples"| Skill_Ex["Code review<br/>Documentation<br/>Testing strategy"]
```

Sources: [README.md:54-90](), [claude_concepts_guide.md:1170-1183]()

---

## MCP Protocol: External Data Access

### Overview

The Model Context Protocol (MCP) provides standardized access to external tools and APIs. MCP servers act as intermediaries between Claude Code and external services, exposing tools that Claude can invoke during conversations.

**MCP Configuration Locations**

| Location | Scope | Priority | Use Case |
|----------|-------|----------|----------|
| `.claude/mcp.json` | Project-specific | High | Team shared integrations |
| `~/.claude/mcp.json` | User global | Low | Personal integrations |
| CLI `--mcp-config` flag | Session-specific | Override | Testing configurations |

Sources: [README.md:228-255](), [10-cli/README.md:196-211]()

### MCP Configuration Structure

MCP servers are defined in JSON configuration files following this structure:

```json
{
  "mcpServers": {
    "server-name": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-package"],
      "env": {
        "API_TOKEN": "${ENV_VAR_NAME}"
      }
    }
  }
}
```

**File Reference**: Configuration examples at [05-mcp/github-mcp.json](), [05-mcp/database-mcp.json](), [05-mcp/multi-mcp.json]()

Sources: [claude_concepts_guide.md:996-1010](), [README.md:241-248]()

### Common MCP Servers

| MCP Server | Package | Purpose | Tools Exposed |
|------------|---------|---------|---------------|
| GitHub | `@modelcontextprotocol/server-github` | Repository operations | `list_prs`, `get_pr`, `create_issue`, `merge_pr` |
| Database | `@modelcontextprotocol/server-database` | SQL queries | `query`, `insert`, `update`, `delete` |
| Filesystem | `@modelcontextprotocol/server-filesystem` | File operations | `read`, `write`, `list`, `search` |
| Slack | `@modelcontextprotocol/server-slack` | Team communication | `send_message`, `list_channels`, `get_thread` |

**Invocation Pattern**: MCP tools are invoked as `/mcp__servername__toolname` in Claude conversations.

Sources: [claude_concepts_guide.md:981-990](), [README.md:250-254]()

### MCP Request Flow

**MCP Protocol Request/Response Flow**

```mermaid
sequenceDiagram
    participant User
    participant Claude as "Claude Main Agent"
    participant MCP as "MCP Server Process"
    participant External as "External Service<br/>(GitHub/DB/Slack)"
    
    User->>Claude: "List open PRs"
    
    Claude->>Claude: "Identify MCP tool needed"
    
    Claude->>MCP: "Invoke /mcp__github__list_prs"
    
    Note over MCP: "Load config from<br/>.claude/mcp.json"
    
    MCP->>External: "GET /repos/owner/repo/pulls"
    Note over External: "Authenticate using<br/>GITHUB_TOKEN env var"
    
    External-->>MCP: "JSON response<br/>[{pr1}, {pr2}, ...]"
    
    MCP->>MCP: "Parse response"
    
    MCP-->>Claude: "Structured data:<br/>PR titles, authors,<br/>status, timestamps"
    
    Claude->>Claude: "Process results"
    
    Claude-->>User: "Found 3 open PRs:<br/>1. Feature X by @alice<br/>2. Fix Y by @bob<br/>3. Refactor Z by @charlie"
```

Sources: [claude_concepts_guide.md:1185-1202](), [README.md:228-255]()

---

## Hooks System: Event-Driven Automation

### Overview

Hooks are shell scripts that execute automatically in response to Claude Code events. Unlike MCP which pulls data from external systems, Hooks push actions to external tools based on workflow triggers.

**Hook Types and Events**

| Hook Type | Event Names | Trigger Timing | Example Use Case |
|-----------|-------------|----------------|------------------|
| Tool Hooks | `PreToolUse:*`, `PostToolUse:*` | Before/after tool execution | Format code before write, scan after write |
| Session Hooks | `UserPromptSubmit`, `SessionStart`, `SessionEnd` | User interaction points | Log prompts, initialize context |
| Git Hooks | `PreCommit`, `PostCommit`, `PrePush` | Git operations | Run tests, validate commits |

**Wildcard Support**: `PreToolUse:*` matches all tools, `PreToolUse:Write` matches only Write tool.

Sources: [README.md:258-294](), [06-hooks/README.md]() implied from structure

### Hook Configuration

Hooks are configured in `.claude/settings.json` or `~/.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse:Write": "~/.claude/hooks/format-code.sh ${file_path}",
    "PostToolUse:Write": "~/.claude/hooks/security-scan.sh ${file_path}",
    "PreCommit": "~/.claude/hooks/pre-commit.sh",
    "UserPromptSubmit": "~/.claude/hooks/validate-prompt.sh ${prompt}"
  }
}
```

**Variable Substitution**: Hooks receive context through environment variables and command-line arguments like `${file_path}`, `${tool_name}`, `${prompt}`.

Sources: [README.md:273-286](), [10-cli/README.md:124-148]()

### Hook Script Locations

**File System Organization for Hooks**

```mermaid
graph LR
    Project["Project Root"]
    UserHome["User Home ~/.claude/"]
    
    Project -->|"contains"| ProjectClaude[".claude/"]
    UserHome -->|"contains"| HooksDir["hooks/"]
    
    ProjectClaude -->|"config"| Settings["settings.json<br/>Hook configuration"]
    
    HooksDir -->|"scripts"| PreCommit["pre-commit.sh"]
    HooksDir -->|"scripts"| Format["format-code.sh"]
    HooksDir -->|"scripts"| Security["security-scan.sh"]
    HooksDir -->|"scripts"| LogBash["log-bash.sh"]
    HooksDir -->|"scripts"| Validate["validate-prompt.sh"]
    HooksDir -->|"scripts"| Notify["notify-team.sh"]
    
    Settings -->|"references"| PreCommit
    Settings -->|"references"| Format
    Settings -->|"references"| Security
```

**Example Scripts**: [06-hooks/format-code.sh](), [06-hooks/pre-commit.sh](), [06-hooks/security-scan.sh](), [06-hooks/log-bash.sh](), [06-hooks/validate-prompt.sh](), [06-hooks/notify-team.sh]()

Sources: [README.md:272-286](), [INDEX.md:244-262]()

### Hook Execution Flow

**Hook Event-Driven Execution Pattern**

```mermaid
sequenceDiagram
    participant User
    participant Claude as "Claude Main Agent"
    participant HookEngine as "Hook Engine"
    participant Script as "Hook Script<br/>format-code.sh"
    participant Tool as "External Tool<br/>prettier/eslint"
    
    User->>Claude: "Write this code to auth.ts"
    
    Claude->>Claude: "Prepare Write tool"
    
    Claude->>HookEngine: "PreToolUse:Write event"
    
    HookEngine->>HookEngine: "Load settings.json<br/>Find matching hooks"
    
    HookEngine->>Script: "Execute:<br/>format-code.sh /path/to/auth.ts"
    
    Script->>Tool: "prettier --write auth.ts"
    
    Tool-->>Script: "Exit code 0<br/>File formatted"
    
    Script-->>HookEngine: "Exit code 0<br/>Success"
    
    HookEngine-->>Claude: "Validation passed"
    
    Claude->>Claude: "Execute Write tool<br/>with formatted content"
    
    Note over Claude: "File written to disk"
    
    Claude->>HookEngine: "PostToolUse:Write event"
    
    HookEngine->>Script: "Execute:<br/>security-scan.sh auth.ts"
    
    Script-->>HookEngine: "Exit code 0<br/>No issues found"
    
    HookEngine-->>Claude: "Verification passed"
    
    Claude-->>User: "Successfully wrote<br/>formatted code to auth.ts"
```

Sources: [README.md:258-294](), High-level execution diagram from context

---

## Configuration Hierarchy and Precedence

**External Integration Configuration Sources**

```mermaid
graph TB
    subgraph "Configuration Hierarchy (Highest to Lowest Priority)"
        CLI["CLI Flags<br/>--mcp-config, --tools"]
        ProjectSettings[".claude/settings.json<br/>Project hooks config"]
        ProjectMCP[".claude/mcp.json<br/>Project MCP servers"]
        UserSettings["~/.claude/settings.json<br/>User hooks config"]
        UserMCP["~/.claude/mcp.json<br/>User MCP servers"]
    end
    
    subgraph "External Systems"
        GitHub["GitHub API"]
        DB["Databases"]
        Slack["Slack API"]
        FS["Filesystem"]
    end
    
    subgraph "Hook Scripts"
        PreCommitScript["pre-commit.sh"]
        FormatScript["format-code.sh"]
        SecurityScript["security-scan.sh"]
    end
    
    CLI -->|"Override all"| LoadedConfig["Active Configuration"]
    ProjectSettings -->|"Team standards"| LoadedConfig
    ProjectMCP -->|"Team integrations"| LoadedConfig
    UserSettings -->|"Personal defaults"| LoadedConfig
    UserMCP -->|"Personal tools"| LoadedConfig
    
    LoadedConfig -->|"MCP connections"| GitHub
    LoadedConfig -->|"MCP connections"| DB
    LoadedConfig -->|"MCP connections"| Slack
    LoadedConfig -->|"MCP connections"| FS
    
    LoadedConfig -->|"Hook references"| PreCommitScript
    LoadedConfig -->|"Hook references"| FormatScript
    LoadedConfig -->|"Hook references"| SecurityScript
```

**Precedence Rules**:
1. CLI flags (`--mcp-config`, `--tools`) override all file-based configuration
2. Project-level (`.claude/`) takes precedence over user-level (`~/.claude/`)
3. Within same level, explicit settings override defaults
4. MCP servers with same name: project config overrides user config

Sources: [README.md:573-607](), [10-cli/README.md:176-194](), High-level configuration diagram from context

---

## Integration Patterns and Workflows

### Pattern 1: MCP for Live Data Queries

**Use Case**: Access real-time data from external services during conversations.

**Configuration Example** (`.claude/mcp.json`):
```json
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_TOKEN": "${GITHUB_TOKEN}"
      }
    }
  }
}
```

**Invocation in Conversation**:
```
User: List open PRs for review
Claude: [Invokes /mcp__github__list_prs internally]
Claude: Found 3 open PRs requiring review...
```

Sources: [README.md:241-254](), [claude_concepts_guide.md:996-1054]()

### Pattern 2: Hooks for Workflow Automation

**Use Case**: Automatically format code before writes, run tests before commits.

**Configuration Example** (`~/.claude/settings.json`):
```json
{
  "hooks": {
    "PreToolUse:Write": "~/.claude/hooks/format-code.sh ${file_path}",
    "PreCommit": "~/.claude/hooks/pre-commit.sh"
  }
}
```

**Hook Script Example** (`~/.claude/hooks/format-code.sh`):
```bash
#!/bin/bash
file_path=$1
prettier --write "$file_path"
exit $?
```

**Execution Flow**: Claude attempts to write → Hook runs prettier → If exit 0, write proceeds → If non-zero, write aborted with error.

Sources: [README.md:272-286](), [06-hooks/format-code.sh](), [06-hooks/pre-commit.sh]()

### Pattern 3: Combined MCP + Hooks Integration

**Complete PR Review Workflow**

```mermaid
graph TD
    Start["User: Review PR #123"]
    
    MCP1["MCP: Fetch PR details<br/>/mcp__github__get_pr 123"]
    MCP2["MCP: Get PR diff<br/>/mcp__github__get_diff 123"]
    
    Review["Claude: Analyze code<br/>Security, performance, quality"]
    
    Hook1["Hook: Run security scan<br/>security-scan.sh"]
    Hook2["Hook: Check test coverage<br/>check-coverage.sh"]
    
    MCP3["MCP: Post review comments<br/>/mcp__github__review_pr"]
    
    Hook3["Hook: Notify team<br/>notify-team.sh"]
    
    End["User receives<br/>comprehensive review"]
    
    Start --> MCP1
    MCP1 --> MCP2
    MCP2 --> Review
    Review --> Hook1
    Hook1 --> Hook2
    Hook2 --> MCP3
    MCP3 --> Hook3
    Hook3 --> End
```

**Configuration**: Requires both `.claude/mcp.json` (GitHub integration) and `~/.claude/settings.json` (hook definitions).

Sources: [README.md:614-658](), [06-plugins/pr-review/README.md]() implied from structure

---

## Real-World Integration Examples

### Example 1: GitHub Integration via MCP

**File**: `.claude/mcp.json`
```json
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_TOKEN": "${GITHUB_TOKEN}"
      }
    }
  }
}
```

**Available Tools**: `list_prs`, `get_pr`, `create_issue`, `merge_pr`, `review_pr`, `list_commits`, `get_file_content`, `search_code`

**Usage in Conversation**:
- "List all open PRs" → Invokes `/mcp__github__list_prs`
- "Show PR #456 details" → Invokes `/mcp__github__get_pr 456`
- "Create issue for bug X" → Invokes `/mcp__github__create_issue`

Sources: [05-mcp/github-mcp.json](), [claude_concepts_guide.md:1000-1054]()

### Example 2: Database Queries via MCP

**File**: `.claude/mcp.json`
```json
{
  "mcpServers": {
    "database": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-database"],
      "env": {
        "DATABASE_URL": "postgresql://user:pass@localhost:5432/mydb"
      }
    }
  }
}
```

**Usage**: "How many users have more than 10 orders?" → Claude queries database via MCP and returns results.

Sources: [05-mcp/database-mcp.json](), [claude_concepts_guide.md:1056-1094]()

### Example 3: Pre-Commit Hook for Testing

**File**: `~/.claude/hooks/pre-commit.sh`
```bash
#!/bin/bash
# Run tests before allowing commits
npm test
exit $?
```

**Configuration**: `~/.claude/settings.json`
```json
{
  "hooks": {
    "PreCommit": "~/.claude/hooks/pre-commit.sh"
  }
}
```

**Behavior**: When Claude attempts to commit code, `npm test` runs automatically. If tests fail (non-zero exit), commit is blocked.

Sources: [06-hooks/pre-commit.sh](), [README.md:266-286]()

### Example 4: Multi-Server MCP Configuration

**File**: `.claude/mcp.json`
```json
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-github"],
      "env": {"GITHUB_TOKEN": "${GITHUB_TOKEN}"}
    },
    "database": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-database"],
      "env": {"DATABASE_URL": "${DATABASE_URL}"}
    },
    "slack": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-slack"],
      "env": {"SLACK_TOKEN": "${SLACK_TOKEN}"}
    }
  }
}
```

**Use Case**: Daily report generation that fetches GitHub PR metrics, queries sales database, and posts summary to Slack.

Sources: [05-mcp/multi-mcp.json](), [claude_concepts_guide.md:1095-1139]()

---

## CLI Integration and Automation

### MCP CLI Configuration

**CLI Flags for MCP Control**

| Flag | Purpose | Example |
|------|---------|---------|
| `--mcp-config <file>` | Load MCP servers from specific file | `claude --mcp-config ./github-mcp.json` |
| `--strict-mcp-config` | Only use specified MCP servers, ignore defaults | `claude --strict-mcp-config --mcp-config ./prod-mcp.json` |

**Testing MCP Connections**:
```bash
# Test GitHub MCP
claude --mcp-config ./github-mcp.json -p "List open PRs"

# Production mode with strict config
claude --strict-mcp-config --mcp-config ./prod-mcp.json
```

Sources: [10-cli/README.md:196-211]()

### Hooks in CI/CD Pipelines

**GitHub Actions Integration Example**:
```yaml
- name: AI Code Review
  env:
    ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
  run: |
    claude -p --max-turns 1 "Review changes in this PR"
```

**Hook Execution**: If `PostToolUse:Write` hook is configured, it runs automatically during CI review, enabling automated security scans or formatting checks.

Sources: [10-cli/README.md:306-343](), [README.md:419-426]()

---

## Troubleshooting External Integrations

### MCP Connection Issues

**Problem**: `MCP server failed to connect`

**Debugging Steps**:
1. Verify environment variables: `echo $GITHUB_TOKEN`
2. Test MCP server directly: `npx @modelcontextprotocol/server-github`
3. Check MCP config syntax: Validate JSON in `.claude/mcp.json`
4. Review network connectivity: Ensure API endpoints are reachable

**Configuration Validation**:
```bash
# Validate MCP JSON syntax
cat .claude/mcp.json | jq .

# Test with verbose logging
claude --debug "mcp" --mcp-config .claude/mcp.json
```

Sources: [README.md:683-697](), [10-cli/README.md:543-589]()

### Hook Execution Failures

**Problem**: `Hook returned non-zero exit code`

**Debugging Steps**:
1. Test hook manually: `bash ~/.claude/hooks/pre-commit.sh`
2. Check permissions: `chmod +x ~/.claude/hooks/*.sh`
3. Review hook output: Hooks should output diagnostic messages to stderr
4. Verify hook configuration: Check `settings.json` for correct paths

**Common Issues**:
- **Missing shebang**: Add `#!/bin/bash` to script top
- **Path issues**: Use absolute paths or ensure scripts are in PATH
- **Environment variables**: Hooks may not inherit all shell variables

Sources: [README.md:683-697](), [README.md:273-286]()

---

## Best Practices

### MCP Best Practices

| Practice | Rationale | Example |
|----------|-----------|---------|
| Use environment variables for secrets | Never hardcode credentials | `"GITHUB_TOKEN": "${GITHUB_TOKEN}"` |
| Configure at project level for team integrations | Ensures consistency | `.claude/mcp.json` (git-tracked) |
| Use `--strict-mcp-config` in production | Prevents unintended server loading | CI/CD workflows |
| Test MCP servers independently | Isolate integration issues | `npx @modelcontextprotocol/server-github` |

### Hooks Best Practices

| Practice | Rationale | Example |
|----------|-----------|---------|
| Keep hooks fast (< 5 seconds) | Prevents workflow delays | Use async where possible |
| Return meaningful exit codes | Enables proper error handling | `exit 1` on validation failure |
| Output diagnostic messages to stderr | User sees context on failure | `echo "Error: ..." >&2` |
| Make hooks idempotent | Safe to run multiple times | Check state before modifying |
| Test hooks with various inputs | Prevent edge case failures | Test with empty files, large files |

Sources: [README.md:663-680](), Best practices derived from example scripts

---

## Related Documentation

- **[MCP Protocol](#6.1)** - Detailed MCP server configuration, tool invocation, and API integration patterns
- **[Hooks System](#6.2)** - Complete hook types, event lifecycle, input/output protocol, and examples
- **[CLI Interface](#2.1)** - CLI flags for MCP and hook configuration
- **[Plugins](#7)** - Bundled plugins that combine MCP servers and hooks
- **[Advanced Features](#8)** - Headless mode for CI/CD integration with hooks

Sources: [README.md:1-749](), Table of contents from context

---

