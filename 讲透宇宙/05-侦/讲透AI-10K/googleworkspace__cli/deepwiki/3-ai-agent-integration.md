<!-- source: DeepWiki mcp.deepwiki.com · repo googleworkspace/cli · page 3 AI Agent Integration · fetched 2026-11-19 -->

# AI Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTEXT.md](CONTEXT.md)
- [README.md](README.md)
- [gemini-extension.json](gemini-extension.json)

</details>



This page covers the integration surfaces through which AI agents and LLMs interact with `gws`: OpenClaw skills and the Gemini CLI extension. It also explains the design principles that ensure `gws` behaves predictably as a programmatic tool.

**Note:** The standalone `gws mcp` command has been removed from the codebase; MCP integration is now handled via the skills system. [README.md:31-31]()

For operational details on individual surfaces, see:
- [Skills](#3.1) — OpenClaw skill installation, categories, and workflow helpers.
- [Gemini CLI Extension](#3.2) — `gemini-extension.json` and `CONTEXT.md` usage rules.

For the internal pipeline that produces JSON output, see [Internal Architecture](#4).

---

## Agent-First Design

`gws` treats AI agents as first-class consumers. Two properties make this work:

1.  **All output is structured JSON.** Every successful response, error, and dry-run preview is a JSON object on `stdout`. Agents do not need to parse prose or apply regex to extract values. [README.md:3-4](), [AGENTS.md:5-5]()
2.  **Commands are introspectable.** Any method's full request/response schema can be retrieved with `gws schema <service>.<resource>.<method>`, giving an agent enough type information to build valid `--params` and `--json` payloads. [crates/google-workspace-cli/src/main.rs:68-74](), [CONTEXT.md:7-7]()

```bash
# Agent discovers what parameters drive.files.list accepts
gws schema drive.files.list

# Agent lists 10 files, receives JSON it can parse
gws drive files list --params '{"pageSize": 10}'
```

Sources: [README.md:84-105](), [CONTEXT.md:68-74]()

---

## Integration Surfaces

The diagram below maps the integration surfaces to the code entities and configuration files that define them.

**Diagram: Natural Language to Code Entity Space (Integration)**

```mermaid
graph TD
    subgraph "Natural Language Space (Agent Inputs)"
        NL1["'List my recent emails'"]
        NL2["'Create a budget sheet'"]
        NL3["'Summarize this meeting'"]
    end

    subgraph "Integration Surface (Mapping)"
        OC["OpenClaw Skills\n(skills/gws-*/SKILL.md)"]
        GE["Gemini Extension\n(gemini-extension.json)"]
        CX["CONTEXT.md\n(Rules of Engagement)"]
    end

    subgraph "Code Entity Space (gws binary)"
        M["main.rs\nrun()"]
        E["executor.rs\nexecute_method()"]
        H["helpers/mod.rs\nHelper Trait"]
        S["schema.rs\nhandle_schema()"]
    end

    NL1 --> OC
    NL2 --> GE
    NL3 --> OC
    
    OC -->|"invokes"| M
    GE -->|"references"| CX
    CX -->|"guides"| M
    
    M --> S
    M --> H
    M --> E
```

Sources: [crates/google-workspace-cli/src/main.rs:64-77](), [gemini-extension.json:1-6](), [CONTEXT.md:1-10]()

---

## Skills

The repository ships `SKILL.md` files under `skills/`. These are generated dynamically from Discovery Documents and registry files. Each file provides a machine-readable interface for agents to understand how to invoke `gws` for specific tasks. [AGENTS.md:45-61]()

**Skill categories:**

| Category | Source / Registry | Description |
|----------|-------------------|-------------|
| **Service Skills** | Discovery APIs | Core API methods (Drive, Gmail, etc.). |
| **Helper Skills** | `helpers/` module | Enhanced commands like `+send` or `+upload`. |
| **Workflow Helpers** | `WorkflowHelper` | High-level tasks like `+standup-report` or `+meeting-prep`. |
| **Agent Personas** | `registry/personas.toml` | Specialized role definitions (e.g., Executive Assistant). |
| **Recipes** | `registry/recipes.toml` | Multi-step sequences for common business processes. |

For details on installation and the full catalog, see [Skills](#3.1).

Sources: [crates/google-workspace-cli/src/main.rs:130-133](), [AGENTS.md:45-61]()

---

## Gemini CLI Extension

The `gemini-extension.json` file allows the `gws` toolset to be installed directly into the Gemini CLI. This integration relies on `CONTEXT.md` to provide the LLM with operational boundaries and best practices. [gemini-extension.json:1-7]()

**Key Operating Rules from `CONTEXT.md`:**
*   **Context Window Protection:** Agents are instructed to ALWAYS use field masks (e.g., `--params '{"fields": "id,name"}'`) to avoid overwhelming their context window with massive Google API responses. [CONTEXT.md:8-8]()
*   **Dry-Run Safety:** Agents must use the `--dry-run` flag for any mutating operations (create, update, delete) to validate JSON payloads. [CONTEXT.md:9-9]()
*   **Schema First:** If a payload structure is unknown, agents must run `gws schema` before execution. [CONTEXT.md:7-7]()

For details on installation and configuration, see [Gemini CLI Extension](#3.2).

Sources: [CONTEXT.md:1-35](), [gemini-extension.json:1-6]()

---

## Agent-Friendly Output Properties

`gws` is engineered to provide predictable, machine-readable output across all command types.

**Diagram: Output Pipeline to Code**

```mermaid
flowchart TD
    subgraph "Request Execution"
        EM["executor.rs\nexecute_method()"]
        DR["dry_run flag\n(returns JSON preview)"]
    end

    subgraph "Formatting Engine"
        F["formatter.rs\nOutputFormat::Json"]
        EJ["error.rs\nprint_error_json()"]
    end

    subgraph "Sanitization"
        MA["helpers/modelarmor.rs\nModelArmorHelper"]
    end

    EM --> DR
    EM --> F
    EM -->|"on failure"| EJ
    F -->|"optional"| MA
    MA -->|"Safe JSON"| STDOUT["STDOUT (JSON/NDJSON)"]
```

| Property | Mechanism | Why it matters for agents |
|----------|-----------|--------------------------|
| **JSON-only stdout** | `OutputFormat::Json` | Agents parse stdout directly without text processing. [AGENTS.md:5-5]() |
| **Structured errors** | `print_error_json()` | Consistent error shapes for automated retry logic. [crates/google-workspace/src/error.rs:60-60]() |
| **NDJSON pagination** | `--page-all` | Agents process large result sets line-by-line via NDJSON. [CONTEXT.md:30-30]() |
| **Output Sanitization** | `--sanitize` | Prevents prompt injection by screening API responses through Model Armor. [CONTEXT.md:34-34]() |

Sources: [crates/google-workspace-cli/src/main.rs:178-202](), [CONTEXT.md:26-35](), [AGENTS.md:107-116]()

---

