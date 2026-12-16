<!-- source: DeepWiki mcp.deepwiki.com · repo Canner/WrenAI · page 7 Skills System · fetched 2026-11-19 -->

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren/src/wren/cube_cli.py](core/wren/src/wren/cube_cli.py)
- [core/wren/src/wren/mcp_server.py](core/wren/src/wren/mcp_server.py)
- [core/wren/src/wren/skills_content/usage/SKILL.md](core/wren/src/wren/skills_content/usage/SKILL.md)
- [core/wren/tests/unit/test_cube_cli.py](core/wren/tests/unit/test_cube_cli.py)
- [core/wren/tests/unit/test_mcp_server.py](core/wren/tests/unit/test_mcp_server.py)

</details>



The purpose of this page is to provide a high-level overview of the WrenAI agent skills system, including its discovery stub architecture, tiered content model, and delivery/installation mechanism. For granular details, see the child pages: [Built-in Skills](#7.1) and [Authoring and Installing Skills](#7.2).

The WrenAI **Skills System** is a delivery framework that provides AI agents with up-to-date, version-aligned workflow guides and tool-use instructions. Unlike traditional static documentation, skills are served dynamically from the installed `wren` CLI to prevent version drift between the agent's instructions and the underlying software [skills/SKILLS.md:3-5]().

## Discovery Stub Architecture

The system utilizes a "Discovery Stub" architecture. A lightweight metadata file is installed into the AI client (e.g., Claude Code, Cursor, or Cline), which teaches the agent how to fetch more detailed instructions from the CLI on demand [skills/README.md:3-7](). This architecture ensures that the agent always uses the documentation matching the currently installed `wrenai` package version, as the actual content is bundled within the Python wheel rather than being hardcoded in the agent's skill directory [skills/AUTHORING.md:4-8]().

### Tiered Content Model
The system follows a **progressive disclosure** pattern to manage LLM context windows efficiently [skills/AUTHORING.md:51-59]():

| Tier | Component | Location | Role |
| :--- | :--- | :--- | :--- |
| **Tier 1** | **Discovery Stub** | `skills/wren/SKILL.md` | Minimal frontmatter (~few hundred tokens) that teaches the agent to call `wren skills list` and `wren skills get` [skills/index.json:8-21](), [skills/AUTHORING.md:55](). |
| **Tier 2** | **Main Guide** | `wren skills get <name>` | A focused markdown guide (under 500 lines) containing the core agent workflow and decision logic [skills/AUTHORING.md:60-70](). |
| **Tier 3** | **References** | `wren skills get <name> --full` | Deep technical details, output templates, and lookup tables [skills/AUTHORING.md:72-76](). |
| **Tier 3** | **Scripts** | `wren skills get <name> --script <s>` | Executable helper scripts (e.g., Python scripts for SaaS introspection) bundled with the skill [skills/AUTHORING.md:28-29](). |

### Mapping Natural Language to CLI Skills
This diagram illustrates how the Discovery Stub bridges the gap between a user's natural language intent and the specific code-backed skill content located in the Python source tree.

**Agent Intent Resolution**
```mermaid
graph TD
    UserIntent["Natural Language Question<br/>'How do I connect my DB?'"] --> DiscoveryStub["skills/wren/SKILL.md<br/>(Discovery Stub)"]
    DiscoveryStub --> CLI_Call["wren skills get onboarding"]
    CLI_Call --> SkillRegistry["core/wren/src/wren/skills_content/"]
    
    subgraph "Code Entity Space (wrenai CLI)"
        SkillRegistry --> Onboarding["onboarding/SKILL.md"]
        SkillRegistry --> Usage["usage/SKILL.md"]
        SkillRegistry --> MDL["generate-mdl/SKILL.md"]
        SkillRegistry --> GenBI["genbi/SKILL.md"]
        SkillRegistry --> Enrich["enrich-context/SKILL.md"]
    end
    
    CLI_Call -.-> |"triggers lookup in"| SkillRegistry
```
Sources: [skills/index.json:1-22](), [skills/SKILLS.md:1-21](), [skills/AUTHORING.md:20-29](), [docs/core/reference/skills.md:31-42]()

## Core Workflow Integration

Skills are not just documentation; they are operational guides that the agent executes turn-by-turn. The `wren` CLI provides several commands specifically for agent interaction [skills/SKILLS.md:11-21]():

*   `wren skills list`: Enumerates all available workflow guides [skills/SKILLS.md:12]().
*   `wren skills get <name>`: Retrieves the markdown content of a specific skill [skills/SKILLS.md:13]().
*   `wren ask "<question>" --guided|--direct`: Wraps a user prompt with system instructions tailored for either weaker or stronger LLMs [skills/SKILLS.md:19-20]().
*   `wren docs connection-info <ds>`: Provides schema-level requirements for specific data source connectors [skills/SKILLS.md:17]().

### Content Delivery Pipeline
The following diagram shows how skill content is stored within the Python package and delivered to the agent's runtime environment.

**Skill Delivery Flow**
```mermaid
graph LR
    subgraph "Python Package (wrenai)"
        Content["core/wren/src/wren/skills_content/"]
        CLI_Entry["wren/cli.py"]
    end

    subgraph "AI Client (e.g. Claude Code)"
        Stub["~/.claude/skills/wren/SKILL.md"]
        Agent["LLM Agent"]
    end

    Agent -- "1. Reads" --> Stub
    Agent -- "2. Executes 'wren skills get'" --> CLI_Entry
    CLI_Entry -- "3. Fetches from" --> Content
    CLI_Entry -- "4. Returns Markdown" --> Agent
```
Sources: [skills/AUTHORING.md:3-8](), [skills/install.sh:18-19](), [docs/core/reference/skills.md:55-64]()

## Detailed Skill Documentation

The system includes several built-in skills that cover the lifecycle of a Wren project:

### [Built-in Skills](#7.1)
Covers the specific workflows for:
*   **onboarding**: Entry point for environment checks, project scaffolding, and profile setup [docs/core/reference/skills.md:35]().
*   **usage**: Day-to-day workflow including schema context gathering and memory recall/store [docs/core/reference/skills.md:36]().
*   **generate-mdl**: One-time setup for exploring database schemas and scaffolding MDL projects [docs/core/reference/skills.md:37]().
*   **enrich-context**: Deepening business context (units, enums, cubes) via `grill` or `auto-pilot` modes [docs/core/reference/skills.md:38]().
*   **dlt-connector**: Connecting SaaS APIs (Stripe, HubSpot, Salesforce) into DuckDB using `dlt` [docs/core/reference/skills.md:39]().
*   **genbi**: Building and deploying shareable GenBI web apps to Vercel or Cloudflare [docs/core/reference/skills.md:40]().

For details, see [Built-in Skills](#7.1).

### [Authoring and Installing Skills](#7.2)
Explains the technical requirements for creating and distributing new skills:
*   **Installation**: Using `npx skills add`, `install.sh`, or the Claude Code plugin marketplace [skills/README.md:19-42]().
*   **Authoring**: Creating directories in `core/wren/src/wren/skills_content/` and following the `SKILL.md` frontmatter and progressive disclosure patterns [skills/AUTHORING.md:20-59]().
*   **Validation**: Using the `test_served_content_guard.py` CI check to ensure guides only reference valid CLI commands and flags [docs/core/reference/skills.md:76-79]().

For details, see [Authoring and Installing Skills](#7.2).

Sources: [skills/index.json:1-22](), [skills/README.md:1-59](), [skills/install.sh:1-69](), [skills/SKILLS.md:1-42](), [skills/AUTHORING.md:1-115](), [docs/core/reference/skills.md:1-180]()

---

