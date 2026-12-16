<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · extra page claude-code-setup · fetched 2026-11-22 -->

# claude-code-setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/claude-code-setup/.claude-plugin/plugin.json](plugins/claude-code-setup/.claude-plugin/plugin.json)
- [plugins/claude-code-setup/README.md](plugins/claude-code-setup/README.md)
- [plugins/claude-code-setup/automation-recommender-example.png](plugins/claude-code-setup/automation-recommender-example.png)
- [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md](plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md)
- [plugins/claude-code-setup/skills/claude-automation-recommender/references/hooks-patterns.md](plugins/claude-code-setup/skills/claude-automation-recommender/references/hooks-patterns.md)
- [plugins/claude-code-setup/skills/claude-automation-recommender/references/mcp-servers.md](plugins/claude-code-setup/skills/claude-automation-recommender/references/mcp-servers.md)
- [plugins/claude-code-setup/skills/claude-automation-recommender/references/plugins-reference.md](plugins/claude-code-setup/skills/claude-automation-recommender/references/plugins-reference.md)
- [plugins/claude-code-setup/skills/claude-automation-recommender/references/skills-reference.md](plugins/claude-code-setup/skills/claude-automation-recommender/references/skills-reference.md)
- [plugins/claude-code-setup/skills/claude-automation-recommender/references/subagent-templates.md](plugins/claude-code-setup/skills/claude-automation-recommender/references/subagent-templates.md)
- [plugins/claude-md-management/.claude-plugin/plugin.json](plugins/claude-md-management/.claude-plugin/plugin.json)

</details>



## Purpose and Scope

The `claude-code-setup` plugin analyzes codebases and recommends tailored Claude Code automations, including hooks, skills, MCP servers, and subagents. Its manifest identifies the plugin as version `1.0.0`, authored by Anthropic. [plugins/claude-code-setup/.claude-plugin/plugin.json:1-9]()

The plugin’s `claude-automation-recommender` skill is read-only: it analyzes project patterns and provides recommendations without creating or modifying files. It has access to `Read`, `Glob`, `Grep`, and `Bash`. [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:1-11]()

Sources: [plugins/claude-code-setup/.claude-plugin/plugin.json:1-9](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:1-11]()

---

## Plugin Structure

The plugin manifest registers `claude-code-setup`, and its primary capability is the `claude-automation-recommender` skill. The skill directory contains reference material for MCP servers, skills, hooks, subagents, and plugins. [plugins/claude-code-setup/.claude-plugin/plugin.json:1-9](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:1-5]()

### Plugin Manifest

The manifest declares the plugin’s identifying metadata. [plugins/claude-code-setup/.claude-plugin/plugin.json:1-9]()

| Field | Value |
|---|---|
| `name` | `claude-code-setup` |
| `description` | Analyze codebases and recommend tailored Claude Code automations such as hooks, skills, MCP servers, and subagents |
| `version` | `1.0.0` |
| `author.name` | `Anthropic` |
| `author.email` | `support@anthropic.com` |

Sources: [plugins/claude-code-setup/.claude-plugin/plugin.json:1-9]()

### Directory Organization

The skill definition and its reference files are organized under `skills/claude-automation-recommender/`; the plugin also includes a README and an example image. [plugins/claude-code-setup/README.md:1-29](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:1-5]()

```text
plugins/claude-code-setup/
├── .claude-plugin/
│   └── plugin.json
├── skills/
│   └── claude-automation-recommender/
│       ├── SKILL.md
│       └── references/
│           ├── mcp-servers.md
│           ├── skills-reference.md
│           ├── hooks-patterns.md
│           ├── subagent-templates.md
│           └── plugins-reference.md
├── automation-recommender-example.png
└── README.md
```

Sources: [plugins/claude-code-setup/.claude-plugin/plugin.json:1-9](), [plugins/claude-code-setup/README.md:1-29](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:1-5](), [plugins/claude-code-setup/skills/claude-automation-recommender/references/mcp-servers.md:1-16](), [plugins/claude-code-setup/skills/claude-automation-recommender/references/skills-reference.md:1-7](), [plugins/claude-code-setup/skills/claude-automation-recommender/references/hooks-patterns.md:1-5](), [plugins/claude-code-setup/skills/claude-automation-recommender/references/subagent-templates.md:1-5](), [plugins/claude-code-setup/skills/claude-automation-recommender/references/plugins-reference.md:1-5]()

---

## The claude-automation-recommender Skill

### Skill Configuration

The skill frontmatter defines its name, trigger description, and available tools. Its description covers requests for automation recommendations, Claude Code setup optimization, workflow improvement, and first-time project setup. [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:1-5]()

| Field | Value | Role |
|---|---|---|
| `name` | `claude-automation-recommender` | Skill identifier |
| `description` | Analyze a codebase and recommend Claude Code automations… | Describes matching user requests |
| `tools` | `Read`, `Glob`, `Grep`, `Bash` | Tools available for analysis |

The skill explicitly states that it analyzes and outputs recommendations but does not create or modify files. [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:7-11]()

Sources: [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:1-11]()

### Invocation Patterns and Code Entity Bridging

The skill description associates natural-language requests—such as asking how to set up Claude Code or improve workflows—with the `claude-automation-recommender` skill. The README gives example prompts, and the skill’s workflow points to the reference files used to guide recommendations. [plugins/claude-code-setup/README.md:17-23](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:1-5](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:69-71](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:87-90](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:115-117](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:129-131](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:142-145]()

**Diagram: User intent mapped to skill and recommendation references**

```mermaid
flowchart TD
    Query["Natural language request: recommend automations or help set up Claude Code"]
    Skill["claude-automation-recommender"]
    MCP["references/mcp-servers.md"]
    Skills["references/skills-reference.md"]
    Hooks["references/hooks-patterns.md"]
    Agents["references/subagent-templates.md"]
    Plugins["references/plugins-reference.md"]

    Query --> Skill
    Skill --> MCP
    Skill --> Skills
    Skill --> Hooks
    Skill --> Agents
    Skill --> Plugins
```

Sources: [plugins/claude-code-setup/README.md:17-23](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:1-5](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:69-71](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:87-90](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:115-117](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:129-131](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:142-145]()

Sources: [plugins/claude-code-setup/README.md:17-23](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:1-5](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:69-71](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:87-90](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:115-117](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:129-131](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:142-145]()

### Output Guidelines

The skill aims to keep default recommendations selective, expand the list when a user asks about a specific type, use web search for codebase-specific ideas beyond the reference lists, and invite users to request more recommendations. [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:13-18]()

| Guideline | Specification |
|---|---|
| Default recommendations | Recommend 1–2 of each type |
| Specific-type requests | Focus on the requested type and provide 3–5 options |
| Beyond the references | Use web search for recommendations specific to the codebase’s tools, frameworks, and libraries |
| Follow-up | Tell users they can request more recommendations in a category |

Sources: [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:13-18]()

---

## Analysis Workflow

The documented workflow first gathers project context, then generates recommendations across automation categories. The skill’s visible workflow describes codebase analysis and recommendation generation; the README characterizes the outcome as tailored suggestions rather than file changes. [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:30-67](), [plugins/claude-code-setup/README.md:5-15]()

### Phase 1: Codebase Analysis and Command Mapping

The analysis phase uses shell commands to inspect common project manifests, dependencies, Claude Code configuration, and project directories. These are examples of the checks documented by the skill, not a promise that every command runs for every project. [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:32-49]()

**Diagram: Analysis intent mapped to documented inspection commands**

```mermaid
flowchart TD
    Intent["Natural language intent: analyze project setup"]
    Analysis["Phase 1: Codebase Analysis"]
    Manifests["ls -la package.json pyproject.toml Cargo.toml go.mod pom.xml"]
    Package["cat package.json | head -50"]
    Dependencies["cat package.json | grep -E framework and service names"]
    ClaudeConfig["ls -la .claude/ CLAUDE.md"]
    Structure["ls -la src/ app/ lib/ tests/ components/ pages/ api/"]

    Intent --> Analysis
    Analysis --> Manifests
    Analysis --> Package
    Analysis --> Dependencies
    Analysis --> ClaudeConfig
    Analysis --> Structure
```

Sources: [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:32-49]()

Sources: [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:32-49]()

### Key Indicators Table

The skill identifies project signals and the recommendation categories they inform. The listed signals include frameworks, databases, test tooling, CI/CD, issue tracking, and documentation patterns. [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:51-63]()

| Category | Example signals | Informs recommendations for |
|---|---|---|
| Language/framework | `package.json`, `pyproject.toml`, import patterns | Hooks, MCP servers |
| Frontend stack | React, Vue, Angular, Next.js | Playwright MCP, frontend skills |
| Backend stack | Express, FastAPI, Django | API documentation tools |
| Database | Prisma, Supabase, raw SQL | Database/backend MCP servers |
| External APIs | Stripe, OpenAI, AWS SDKs | Documentation lookup tools |
| Testing | Jest, pytest, Playwright configuration | Testing hooks, subagents |
| CI/CD | GitHub Actions, CircleCI | GitHub MCP server |
| Issue tracking | Linear, Jira references | Issue-tracker MCP |
| Documentation patterns | OpenAPI, JSDoc, docstrings | Documentation skills |

Sources: [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:51-63]()

---

## Recommendation Engine

### Phase 2: Generate Recommendations

The skill generates recommendations across MCP servers, skills, hooks, subagents, and plugins, using codebase signals and category-specific reference material. [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:65-67](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:69-145]()

Sources: [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:65-67](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:69-145]()

### A. MCP Server Recommendations

The skill maps detected technologies and services to candidate MCP integrations. Its examples include documentation lookup, browser automation, databases, source control, issue tracking, cloud resources, communications, monitoring, and containers. [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:69-85]()

| Codebase signal | Suggested MCP server | Example purpose |
|---|---|---|
| Popular libraries such as React or Express | `context7` | Live documentation lookup |
| Frontend with UI testing needs | Playwright | Browser automation and testing |
| Supabase project | Supabase MCP | Database operations |
| Convex project | Convex MCP | Deployment introspection and data/function tools |
| PostgreSQL or MySQL | Database MCP | Query and schema tools |
| GitHub repository | GitHub MCP | Issues, pull requests, and actions |
| Linear usage | Linear MCP | Issue management |
| AWS infrastructure | AWS MCP | Cloud resource management |
| Slack workspace | Slack MCP | Team notifications |
| Sentry error tracking | Sentry MCP | Error investigation |
| Docker containers | Docker MCP | Container management |

The detailed MCP reference also describes connection scopes: project configuration in `.mcp.json`, global configuration in `~/.claude.json`, and a checked-in `.mcp.json` for team sharing. It recommends `claude --mcp-debug` for configuration troubleshooting. [plugins/claude-code-setup/skills/claude-automation-recommender/references/mcp-servers.md:7-16]()

Sources: [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:69-85](), [plugins/claude-code-setup/skills/claude-automation-recommender/references/mcp-servers.md:1-16]()

### B. Skills Recommendations

The skill distinguishes between skills available through official plugins and custom, project-specific skills to create. [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:87-113]()

#### Plugin-Bundled Skills

| Codebase signal | Skill | Plugin |
|---|---|---|
| Building plugins | `skill-development` | `plugin-dev` |
| Git commits | `commit` | `commit-commands` |
| React/Vue/Angular | `frontend-design` | `frontend-design` |
| Automation rules | `writing-rules` | `hookify` |
| Feature planning | `feature-dev` | `feature-dev` |

Sources: [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:87-100]()

#### Custom Skills to Create

| Codebase signal | Suggested skill | Invocation |
|---|---|---|
| API routes | `api-doc` | Both |
| Database project | `create-migration` | User-only |
| Test suite | `gen-test` | User-only |
| Component library | `new-component` | User-only |
| Pull-request workflow | `pr-check` | User-only |
| Releases | `release-notes` | User-only |
| Code style | `project-conventions` | Claude-only |
| Onboarding | `setup-dev` | User-only |

The skill reference describes project-specific skills under `.claude/skills/<name>/SKILL.md`. Its invocation-control guidance identifies `disable-model-invocation: true` as user-only and `user-invocable: false` as Claude-only. [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:92-113](), [plugins/claude-code-setup/skills/claude-automation-recommender/references/skills-reference.md:3-7](), [plugins/claude-code-setup/skills/claude-automation-recommender/references/skills-reference.md:65-102]()

Sources: [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:92-113](), [plugins/claude-code-setup/skills/claude-automation-recommender/references/skills-reference.md:3-7](), [plugins/claude-code-setup/skills/claude-automation-recommender/references/skills-reference.md:65-102]()

### C. Hooks Recommendations

Hook suggestions connect project configuration to automatic actions. The skill lists post-edit formatting, linting, type-checking, and related tests, as well as pre-edit protection for sensitive files and lock files. [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:115-127]()

| Codebase signal | Recommended hook behavior | Event |
|---|---|---|
| Prettier configured | Auto-format after edits | `PostToolUse` |
| ESLint or Ruff configured | Auto-lint after edits | `PostToolUse` |
| TypeScript project | Type-check after edits | `PostToolUse` |
| Tests directory exists | Run related tests | `PostToolUse` |
| `.env` files present | Block edits to `.env` files | `PreToolUse` |
| Lock files present | Block direct lock-file edits | `PreToolUse` |
| Security-sensitive code | Require confirmation | `PreToolUse` |

The hook reference gives further detection examples, including formatter configuration, type-checker configuration, and test-runner files. It describes hook configuration in `.claude/settings.json`. [plugins/claude-code-setup/skills/claude-automation-recommender/references/hooks-patterns.md:7-55](), [plugins/claude-code-setup/skills/claude-automation-recommender/references/hooks-patterns.md:59-120](), [plugins/claude-code-setup/skills/claude-automation-recommender/references/hooks-patterns.md:217-226]()

Sources: [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:115-127](), [plugins/claude-code-setup/skills/claude-automation-recommender/references/hooks-patterns.md:7-55](), [plugins/claude-code-setup/skills/claude-automation-recommender/references/hooks-patterns.md:59-120](), [plugins/claude-code-setup/skills/claude-automation-recommender/references/hooks-patterns.md:217-226]()

### D. Subagent Recommendations

The skill maps project characteristics to specialized subagent patterns, including code review, security review, API documentation, performance analysis, accessibility review, and test generation. [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:129-139]()

| Codebase signal | Suggested subagent | Purpose |
|---|---|---|
| Large codebase (>500 files) | `code-reviewer` | Parallel code review |
| Auth or payment code | `security-reviewer` | Security audits |
| API project | `api-documenter` | OpenAPI generation |
| Performance-critical code | `performance-analyzer` | Bottleneck detection |
| Frontend-heavy project | `ui-reviewer` | Accessibility review |
| Needs more tests | `test-writer` | Test generation |

The subagent reference describes subagents as specialized Claude instances with their own context window and tool access, and gives `.claude/agents/` as their placement. [plugins/claude-code-setup/skills/claude-automation-recommender/references/subagent-templates.md:1-5](), [plugins/claude-code-setup/skills/claude-automation-recommender/references/subagent-templates.md:151-161]()

Sources: [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:129-139](), [plugins/claude-code-setup/skills/claude-automation-recommender/references/subagent-templates.md:1-5](), [plugins/claude-code-setup/skills/claude-automation-recommender/references/subagent-templates.md:151-161]()

### E. Plugin Recommendations

The skill directs plugin recommendations to `references/plugins-reference.md`. That reference describes official plugins as installable collections of capabilities and includes development, review, workflow, frontend, learning, and language-server examples. [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:142-145](), [plugins/claude-code-setup/skills/claude-automation-recommender/references/plugins-reference.md:1-5](), [plugins/claude-code-setup/skills/claude-automation-recommender/references/plugins-reference.md:9-56]()

| Codebase signal | Example plugin |
|---|---|
| Building plugins | `plugin-dev` |
| Pull-request workflow | `pr-review-toolkit` |
| Git commits | `commit-commands` |
| React/Vue/Angular | `frontend-design` |
| Automation rules | `hookify` |
| TypeScript project | `typescript-lsp` |
| Python project | `pyright-lsp` |
| Go project | `gopls-lsp` |
| Security-sensitive code | `security-guidance` |

Sources: [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:142-145](), [plugins/claude-code-setup/skills/claude-automation-recommender/references/plugins-reference.md:9-74]()

---

## Recommendation Flow

The skill’s documented inputs are project files, dependency and configuration signals, and user intent. Those signals inform category-specific suggestions; output is presented as recommendations, not implemented changes. [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:7-11](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:30-67](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:69-145]()

**Diagram: Signals and reference files flow into recommendations**

```mermaid
flowchart LR
    Project["Project files, dependencies, and configuration"]
    Skill["claude-automation-recommender"]
    MCP["MCP server recommendations"]
    Skills["Skill recommendations"]
    Hooks["Hook recommendations"]
    Agents["Subagent recommendations"]
    Plugins["Plugin recommendations"]
    Output["Read-only recommendations"]

    Project --> Skill
    Skill --> MCP
    Skill --> Skills
    Skill --> Hooks
    Skill --> Agents
    Skill --> Plugins
    MCP --> Output
    Skills --> Output
    Hooks --> Output
    Agents --> Output
    Plugins --> Output
```

Sources: [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:7-11](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:30-67](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:69-145]()

Sources: [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:7-11](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:30-67](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:69-145]()

## Reference Material

Each automation category has a dedicated reference file. The skill points to these references from its recommendation sections, while the reference documents provide examples and additional guidance. [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:69-71](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:87-90](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:115-117](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:129-131](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:142-145]()

| Reference | Subject |
|---|---|
| `references/mcp-servers.md` | MCP server candidates, use cases, and setup guidance |
| `references/skills-reference.md` | Official and custom skill patterns, structure, and invocation settings |
| `references/hooks-patterns.md` | Hook detection patterns and recommended behaviors |
| `references/subagent-templates.md` | Subagent types, use cases, placement, and tool access |
| `references/plugins-reference.md` | Official plugin examples and plugin-management guidance |

Sources: [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:69-71](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:87-90](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:115-117](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:129-131](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:142-145]()

## Usage

The README gives natural-language examples for invoking the plugin’s capability, including asking for project automations, setup help, or hook recommendations. [plugins/claude-code-setup/README.md:17-23]()

| Example request |
|---|
| “recommend automations for this project” |
| “help me set up Claude Code” |
| “what hooks should I use?” |

The result is advisory: the skill analyzes the codebase and outputs recommendations; users implement those recommendations themselves or ask Claude separately to help build them. [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:7-11]()

Sources: [plugins/claude-code-setup/README.md:17-23](), [plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md:7-11]()

---

