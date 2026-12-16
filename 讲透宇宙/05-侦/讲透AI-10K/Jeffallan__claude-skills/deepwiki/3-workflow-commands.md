<!-- source: DeepWiki mcp.deepwiki.com · repo Jeffallan/claude-skills · page 3 Workflow Commands · fetched 2026-11-19 -->

# Workflow Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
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

The workflow command system consists of 9 specialized commands that manage software development epics through a structured lifecycle from discovery through retrospectives. These commands integrate with Atlassian Jira and Confluence via the Model Context Protocol (MCP) to create traceable documentation chains and automated status tracking.

For detailed command syntax and parameters, see [Workflow Command Reference](#3.3). For Atlassian MCP server setup instructions, see [Atlassian MCP Integration](#3.2). For phase-specific workflows and checkpoint gates, see [Workflow Lifecycle Phases](#3.1).

This page provides architectural overview of the command system, file organization, and integration patterns.

## Command Inventory

The repository includes 9 workflow commands organized into 4 lifecycle phases, plus a pre-workflow intake phase (planned, not yet implemented):

| Phase | Commands | Purpose |
|-------|----------|---------|
| **Intake** (Planned) | `intake:document-codebase`<br/>`intake:capture-behavior`<br/>`intake:create-system-description` | One-time per-project codebase documentation |
| **Discovery** | `discovery:create`<br/>`discovery:synthesize`<br/>`discovery:approve` | Research-heavy epics with customer discovery |
| **Planning** | `planning:epic-plan`<br/>`planning:impl-plan` | Codebase analysis and execution planning |
| **Execution** | `execution:execute-ticket`<br/>`execution:complete-ticket` | Ticket implementation and status tracking |
| **Retrospectives** | `retrospectives:complete-epic` | Completion reports and knowledge capture |

Each command produces artifacts consumed by subsequent commands, forming a traceable documentation chain.

**Sources:** [docs/WORKFLOW_COMMANDS.md:1-108](), [README.md:76-78](), [CHANGELOG.md:243-258]()

## Command File Organization

### Directory Structure

```
commands/
├── project/
│   ├── discovery/
│   │   ├── create-epic-discovery.md
│   │   ├── synthesize-discovery.md
│   │   └── approve-synthesis.md
│   ├── planning/
│   │   ├── create-epic-plan.md
│   │   └── create-implementation-plan.md
│   ├── execution/
│   │   ├── execute-ticket.md
│   │   └── complete-ticket.md
│   └── retrospectives/
│       └── complete-epic.md
├── common-ground/
│   ├── COMMAND.md
│   └── references/
│       ├── assumption-management.md
│       ├── confidence-tiers.md
│       └── reasoning-graph.md
└── workflow-manifest.yaml
```

Each command is a markdown file containing frontmatter metadata, execution instructions, and constraint specifications. The `workflow-manifest.yaml` defines phase dependencies and command relationships.

**Sources:** [docs/WORKFLOW_COMMANDS.md:34-45](), [CHANGELOG.md:104-105]()

### Command Definition Pattern

Commands follow a hybrid pattern introduced in v0.3.2 for complex commands:

```
COMMAND.md              # Primary command definition
references/             # Optional deep-dive references (for complex commands)
  ├── pattern-a.md
  └── pattern-b.md
```

Simple commands like `execute-ticket` use a single markdown file. Complex commands like `common-ground` use the COMMAND.md + references/ structure for progressive disclosure.

**Sources:** [CHANGELOG.md:205-211]()

## Lifecycle Architecture

### Four-Phase Structure

```mermaid
graph TB
    subgraph Discovery["Discovery Phase (Optional)"]
        D1["discovery:create<br/>(create-epic-discovery.md)"]
        D2["Manual Research"]
        D3["discovery:synthesize<br/>(synthesize-discovery.md)"]
        D4["discovery:approve<br/>(approve-synthesis.md)"]
    end
    
    subgraph Planning["Planning Phase (Required)"]
        P1["planning:epic-plan<br/>(create-epic-plan.md)"]
        P2["planning:impl-plan<br/>(create-implementation-plan.md)"]
    end
    
    subgraph Execution["Execution Phase (Repeated)"]
        E1["execution:execute-ticket<br/>(execute-ticket.md)"]
        E2["execution:complete-ticket<br/>(complete-ticket.md)"]
    end
    
    subgraph Retrospectives["Retrospectives Phase (Required)"]
        R1["retrospectives:complete-epic<br/>(complete-epic.md)"]
    end
    
    D1 --> D2
    D2 --> D3
    D3 --> D4
    D4 --> P1
    P1 --> P2
    P2 --> E1
    E1 --> E2
    E2 -->|"More tickets"| E1
    E2 -->|"All complete"| R1
```

**Discovery Phase** is optional—skip directly to Planning for epics with clear requirements. Each phase produces artifacts referenced by downstream phases.

**Sources:** [docs/WORKFLOW_COMMANDS.md:49-94]()

### Document Flow Chain

Commands produce specific document types published to Confluence at defined locations:

```mermaid
graph LR
    subgraph Inputs
        EK["Epic Key<br/>(Jira)"]
    end
    
    subgraph Phase1["Discovery"]
        DD["Discovery Document<br/>(/Epics/Discovery/{key}/)"]
        SD["Synthesis Document<br/>(/Epics/Discovery/{key}/Synthesis/)"]
    end
    
    subgraph Phase2["Planning"]
        OD["Overview Document<br/>(/Epics/In Progress/{key}/)"]
        IP["Implementation Plan<br/>(/Epics/In Progress/{key}/)"]
    end
    
    subgraph Phase3["Execution"]
        UT["Updated Tickets<br/>(Jira)"]
    end
    
    subgraph Phase4["Retro"]
        CR["Completion Report<br/>(/Epics/Complete/Sprint [N]/{key}/)"]
    end
    
    EK --> DD
    DD --> SD
    SD --> OD
    OD --> IP
    IP --> UT
    UT --> CR
```

Each document type has a fixed Confluence location pattern, enabling deterministic reference chains across the lifecycle.

**Sources:** [docs/WORKFLOW_COMMANDS.md:96-108](), [docs/WORKFLOW_COMMANDS.md:676-684]()

## Atlassian MCP Integration

### MCP Server Architecture

Workflow commands interact with Jira and Confluence through the Atlassian MCP server, a Docker container exposing the Model Context Protocol:

```mermaid
graph TB
    subgraph Claude["Claude Code Environment"]
        WF["Workflow Commands<br/>(commands/project/*/*.md)"]
        MCP_CLIENT["MCP Client"]
    end
    
    subgraph Docker["Docker Container"]
        MCP_SERVER["ghcr.io/sooperset/mcp-atlassian:latest"]
    end
    
    subgraph Atlassian["Atlassian Cloud"]
        JIRA["Jira REST API<br/>(Issues, Epics, Transitions)"]
        CONF["Confluence REST API<br/>(Pages, Spaces, Search)"]
    end
    
    subgraph Config["Configuration Files"]
        MCP_JSON[".mcp.json<br/>(Server definition)"]
        ENV[".env.local<br/>(Credentials)"]
    end
    
    WF --> MCP_CLIENT
    MCP_CLIENT -->|"stdio"| MCP_SERVER
    MCP_SERVER --> JIRA
    MCP_SERVER --> CONF
    
    MCP_JSON -.->|"Configures"| MCP_CLIENT
    ENV -.->|"--env-file"| MCP_SERVER
```

The `.mcp.json` file defines the server invocation, while `.env.local` provides authentication credentials. Commands remain backend-agnostic—the same command structure could work with GitHub Issues or local files via different MCP servers.

**Sources:** [docs/ATLASSIAN_MCP_SETUP.md:156-178](), [docs/WORKFLOW_COMMANDS.md:647-670]()

### Configuration Structure

**MCP Server Definition** (`.mcp.json`):

```json
{
  "mcpServers": {
    "atlassian": {
      "command": "docker",
      "args": [
        "run",
        "-i",
        "--rm",
        "--env-file",
        ".env.local",
        "ghcr.io/sooperset/mcp-atlassian:latest"
      ]
    }
  }
}
```

**Environment Variables** (`.env.local`):

```bash
CONFLUENCE_URL=https://yourcompany.atlassian.net/wiki
CONFLUENCE_USERNAME=your.email@company.com
CONFLUENCE_API_TOKEN=your-api-token

JIRA_URL=https://yourcompany.atlassian.net
JIRA_USERNAME=your.email@company.com
JIRA_API_TOKEN=your-api-token
```

The MCP server handles authentication, rate limiting, and API version compatibility, isolating workflow commands from Atlassian implementation details.

**Sources:** [docs/ATLASSIAN_MCP_SETUP.md:156-178](), [docs/ATLASSIAN_MCP_SETUP.md:89-122]()

## Integration Operations

### Jira Operations

Commands perform these Jira operations via MCP:

| Operation Category | Commands Using | Examples |
|-------------------|---------------|----------|
| **Read** | All commands | Fetch epic details, query tickets with JQL, read acceptance criteria |
| **Create** | `discovery:approve` | Create tickets from synthesis |
| **Update** | `planning:impl-plan`, `execution:complete-ticket` | Add implementation details, update story points, link dependencies |
| **Transition** | `execution:execute-ticket`, `execution:complete-ticket` | In Progress → In Review → Done |
| **Close** | `retrospectives:complete-epic` | Close epic with resolution |

**JQL Query Pattern** used by planning commands:

```
"Epic Link" = {Epic_Key}
```

This fetches all child tickets for a given epic. Commands also use status-based queries for completion verification.

**Sources:** [docs/WORKFLOW_COMMANDS.md:651-670]()

### Confluence Operations

All command phases publish documentation to structured Confluence locations:

```mermaid
graph TB
    subgraph ConfluenceSpace["Confluence Space: /Epics/"]
        DISC["/Discovery/{Epic_Key}/<br/>Discovery documents<br/>Synthesis documents"]
        PROG["/In Progress/{Epic_Key}/<br/>Overview documents<br/>Implementation plans"]
        COMP["/Complete/Sprint [N]/{Epic_Key}/<br/>Completion reports"]
    end
    
    subgraph Lifecycle["Document Lifecycle"]
        CREATE["Created in<br/>/In Progress/"]
        UPDATE["Updated during<br/>execution"]
        MOVE["Moved to<br/>/Complete/Sprint [N]/"]
    end
    
    CREATE --> UPDATE
    UPDATE --> MOVE
    
    DISC -.->|"Optional phase"| PROG
    PROG --> COMP
```

**Document Lifecycle:**
1. Created in `/In Progress/` during planning
2. Updated throughout execution with completion details
3. Moved to `/Complete/Sprint [N]/` on epic completion
4. Referenced in sprint retrospectives

**Sources:** [docs/WORKFLOW_COMMANDS.md:672-691]()

## Checkpoint System

### Mandatory Approval Gates

Every command includes user approval checkpoints before Jira or Confluence writes:

| Checkpoint Type | Trigger Condition | User Options |
|----------------|------------------|--------------|
| **Confirmation** | Epic/ticket information retrieved | Yes / No / Correct |
| **Approval** | Ready to publish document | Yes / No / Modify |
| **Decision** | Issue encountered (e.g., incomplete tickets) | A / B / C (context-specific) |

No command modifies Jira or Confluence without explicit user approval at the appropriate checkpoint.

**Example Confirmation Checkpoint:**

```
Please confirm before I proceed:

Epic Key: CC-123
Epic Title: User Authentication
Linked Tickets: 8 tickets found
Publish Location: /Epics/In Progress/CC-123/

Is this correct? (Yes / No / Correct)
```

**Example Decision Checkpoint:**

```
Epic CC-123 has incomplete tickets:

In Progress:
- CC-124: User login form - Status: In Progress

Options:
A) Complete remaining tickets first
B) Move incomplete tickets to backlog and close epic
C) Extend epic deadline and keep open

What would you like to do? [A/B/C]
```

**Sources:** [docs/WORKFLOW_COMMANDS.md:693-765]()

### Checkpoint Locations by Command

| Command | Checkpoint Count | Critical Gates |
|---------|-----------------|----------------|
| `discovery:create` | 2 | Epic confirmation, Document review |
| `discovery:synthesize` | 2 | Sources confirmation, Synthesis review |
| `discovery:approve` | 3 | Decision resolution, Ticket modifications, Ticket creation |
| `planning:epic-plan` | 2 | Epic confirmation, Document review |
| `planning:impl-plan` | 4 | Document confirmation, Ticket changes, Plan preview, Overview updates |
| `execution:execute-ticket` | 3 | Ticket selection, Deviation approval, Completion review |
| `execution:complete-ticket` | 1 | Finalization confirmation |
| `retrospectives:complete-epic` | 3 | Completion readiness, Documentation updates, Epic closure |

The checkpoint system prevents unintended modifications and provides audit trail of user decisions.

**Sources:** [docs/WORKFLOW_COMMANDS.md:743-754]()

## Command Execution Patterns

### Standard Implementation Flow

For epics with clear requirements (skip Discovery):

```
planning:epic-plan
    ↓
planning:impl-plan
    ↓
[execution:execute-ticket + execution:complete-ticket] × N
    ↓
retrospectives:complete-epic
```

### Discovery-First Flow

For research-heavy epics:

```
discovery:create
    ↓
[manual research]
    ↓
discovery:synthesize
    ↓
discovery:approve
    ↓
[Standard Implementation Flow]
```

The Discovery phase is optional—use it only when unknowns require structured research and customer discovery.

**Sources:** [docs/WORKFLOW_COMMANDS.md:777-793]()

## Related Systems

Workflow commands integrate with other repository systems:

- **Skills System** ([Skills System](#2)): Commands activate relevant skills based on task type (e.g., `planning:epic-plan` may activate `architecture-designer`, `fullstack-guardian`)
- **Common Ground** ([Common Ground System](#4)): Available at any phase via `/common-ground` command to surface Claude's hidden assumptions about the project
- **Atlassian MCP Integration** ([Atlassian MCP Integration](#3.2)): Required setup for Jira/Confluence connectivity

The workflow system was introduced in v0.3.0 with 8 commands and expanded to 9 commands in v0.3.2 with the addition of `discovery:approve`.

**Sources:** [docs/WORKFLOW_COMMANDS.md:769-775](), [CHANGELOG.md:241-263](), [CHANGELOG.md:204-233]()

---

