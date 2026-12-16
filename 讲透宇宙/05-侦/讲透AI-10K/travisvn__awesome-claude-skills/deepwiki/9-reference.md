<!-- source: DeepWiki mcp.deepwiki.com · repo travisvn/awesome-claude-skills · page 9 Reference · fetched 2026-11-19 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This page provides technical reference documentation for Claude Skills file formats, API endpoints, CLI commands, and repository configuration. It serves as a high-level entry point for developers implementing, deploying, or maintaining Claude Skills.

For details on the formal file specification, see [SKILL.md Specification](#9.1).
For details on API integration, see [Skills API Documentation](#9.2).
For details on CLI usage, see [Claude Code CLI Commands](#9.3).
For details on environment setup, see [Repository Configuration](#9.4).

---

## SKILL.md File Specification

The `SKILL.md` file is the core definition file for every Claude Skill. It uses YAML frontmatter for metadata and Markdown for instructions.

### File Structure

```
skill-name/
├── SKILL.md              # Required: Skill definition [README.md:151-152]()
├── scripts/              # Optional: Executable code [README.md:154-155]()
│   ├── helper.py
│   └── processor.js
└── resources/            # Optional: Supporting files [README.md:157-158]()
    ├── template.json
    └── data.csv
```

### Metadata and Discovery

Skills employ a **progressive disclosure architecture** to remain token-efficient [README.md:21-27]().

**Mermaid Diagram: Skill Discovery and Loading Flow**

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent["User Request: 'Create a PDF report'"]
        ClaudeReasoning["Claude evaluates intent"]
    end

    subgraph "Code Entity Space"
        Discovery["Metadata Loading (~100 tokens)"]
        Frontmatter["YAML Frontmatter in SKILL.md"]
        FullLoad["Full Instruction Loading (<5k tokens)"]
        Exec["Script Execution from scripts/"]
    end

    UserIntent --> ClaudeReasoning
    ClaudeReasoning --> Discovery
    Discovery -.->|"Scans"| Frontmatter
    Frontmatter -->|"Match Found"| FullLoad
    FullLoad -->|"Calls"| Exec
```

**Sources:** [README.md:15-27](), [README.md:151-158]()

---

## Skills API Reference

The Skills API provides programmatic access to skill management via HTTP endpoints.

### Base Endpoint

```
POST /v1/skills
```

**Authentication:** API requests require an Anthropic API key [README.md:52-57]().

```python
import anthropic

client = anthropic.Client(api_key="your-api-key")
# See API docs for full implementation details [README.md:55-57]()
```

**Mermaid Diagram: API Integration Architecture**

```mermaid
sequenceDiagram
    participant App as "Python Client Application"
    participant SDK as "anthropic.Client"
    participant API as "/v1/skills Endpoint"
    participant SkillSys as "Claude Skill System"

    App->>SDK: Initialize(api_key)
    App->>API: POST Request (Skill Data)
    API->>SkillSys: Register Skill
    SkillSys-->>API: Confirmation
    API-->>App: JSON Response
```

**Sources:** [README.md:48-57]()

---

## Claude Code CLI Commands

The Claude Code CLI provides a command-line interface for skill management using `/plugin` commands [README.md:38-46]().

### Command Reference

| Command | Purpose | Example |
|---------|---------|---------|
| `/plugin marketplace add` | Install from remote marketplace | `/plugin marketplace add anthropics/skills` [README.md:42]() |
| `/plugin add` | Install from local directory | `/plugin add ./my-skill` [README.md:45]() |

**Sources:** [README.md:40-46]()

---

## Repository Configuration

### .gitignore Patterns

Claude Skills repositories should exclude certain files from version control to prevent leaking session state or local metadata [.gitignore:1-4]().

| Pattern | Purpose |
|---------|---------|
| `.claude/` | Claude workspace metadata and local state [.gitignore:3]() |
| `CLAUDE.md` | Conversation context and workspace instructions [.gitignore:4]() |

**Sources:** [.gitignore:1-4]()

---

## Token Usage Specifications

Understanding token consumption is critical for efficient skill design.

| Component | Token Budget | Phase |
|-----------|--------------|-------|
| Frontmatter Metadata | ~100 tokens | **Discovery**: Claude scans matches [README.md:23]() |
| Full Instructions | <5,000 tokens | **Loading**: Loaded only when relevant [README.md:24]() |
| Bundled Resources | Variable | **Execution**: Loaded only as needed [README.md:25]() |

**Sources:** [README.md:19-27]()

---

