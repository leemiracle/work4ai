<!-- source: DeepWiki mcp.deepwiki.com · repo travisvn/awesome-claude-skills · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This glossary defines the technical terms, architectural patterns, and domain-specific jargon used within the **Awesome Claude Skills** ecosystem. It serves as a reference for onboarding engineers to understand the underlying mechanics of how Claude discovers, loads, and executes specialized capabilities.

## Core Architecture & Mechanisms

### Progressive Disclosure Architecture
A design pattern used to manage Claude's context window efficiency. Instead of loading every available skill into the active prompt, the system uses a tiered loading strategy to minimize token usage while maintaining a vast library of available tools [README.md:19-27]().

| Stage | Data Loaded | Token Cost | Purpose |
| :--- | :--- | :--- | :--- |
| **1. Metadata** | Frontmatter (name/description) | ~100 tokens | Initial discovery and relevance scanning [README.md:23-23](). |
| **2. Instructions** | Full `SKILL.md` content | < 5k tokens | Deep context for task execution [README.md:24-24](). |
| **3. Resources** | Scripts and data files | Variable | On-demand execution of logic [README.md:25-25](). |

### Portable Expertise
The concept that a Claude Skill is a self-contained unit of "expertise" that can be moved across different interfaces (Claude.ai Web, Claude Code CLI, and Claude API) without modification to the core logic [README.md:15-17]().

### Discovery and Execution Flow
The internal process by which Claude identifies a need for a skill and activates it.

**Skill Activation Sequence**
```mermaid
sequenceDiagram
    participant U as User Input
    participant C as Claude Controller
    participant FS as File System / Registry
    participant E as Execution Sandbox

    U->>C: "Create a PDF from this text"
    C->>FS: Scan Frontmatter (Metadata Loading)
    FS-->>C: Match found: "pdf" skill
    C->>FS: Load full SKILL.md (Instructions)
    C->>C: Update System Prompt with Skill Context
    C->>FS: Access /scripts or /resources
    C->>E: Execute script (e.g., python generate_pdf.py)
    E-->>C: Return Output/Artifact
    C-->>U: Present Result
```
*Sources: [README.md:19-27](), [README.md:66-66]()*

---

## File-System Entities

### SKILL.md
The entry point for every Claude Skill. It is a Markdown file that contains both machine-readable metadata and human-readable (and LLM-readable) instructions [CONTRIBUTING.md:93-93](). A valid skill typically requires more than just this file to provide significant value [CONTRIBUTING.md:99-99]().

### Frontmatter
The YAML block at the top of a `SKILL.md` file. It defines the skill's identity for the **Metadata Loading** phase. Key fields typically include `name` and `description` [README.md:23-23]().

### CLAUDE.md
A configuration file used to provide project-specific instructions to Claude. In this repository, it is excluded from version control to allow for local environment customization [README.md:152-152](), [.gitignore:4-4]().

### .claude/
A hidden directory used by the Claude Code CLI and other Claude-integrated tools to store local state, session data, or cached skill information [.gitignore:3-3]().

---

## Tooling & Official Skills

### skill-creator
An interactive meta-skill designed to help developers build other skills. it uses a Q&A-based workflow to generate the necessary folder structure, `SKILL.md`, and initial scripts [README.md:90-90]().

### mcp-builder
A specialized skill for creating **Model Context Protocol (MCP)** servers. While Skills focus on instructions and local scripts, MCP focuses on standardized API integrations [README.md:80-80]().

### web-artifacts-builder
An official skill for generating complex, interactive HTML artifacts. It specifically leverages **React**, **Tailwind CSS**, and **shadcn/ui** components to ensure high-quality UI output [README.md:79-79]().

### Superpowers
A community-maintained core skills library (`obra/superpowers`) that adds CLI-like commands to Claude, such as `/brainstorm`, `/write-plan`, and `/execute-plan` [README.md:101-102]().

---

## Domain Concepts & Jargon

### AI Slop
Generic, low-effort, or aesthetically "default" content produced by LLMs. The `frontend-design` skill is specifically engineered to avoid this by forcing Claude to make bold, opinionated design decisions [README.md:78-78]().

### Social Proof
A quality gate for community skill submissions. To prevent the repository from being flooded with low-effort or untested content, skills must generally have at least **10 GitHub stars** to be accepted [CONTRIBUTING.md:101-108]().

### SaaS Wrapper
A derogatory term for skills or tools that exist primarily to redirect users to a paid service or a proprietary API. These are strictly prohibited from the repository to maintain its status as a utility-first community resource [CONTRIBUTING.md:56-56](), [CONTRIBUTING.md:118-122]().

### Subagents
A pattern where a primary AI orchestrates multiple specialized "agents" to complete a complex task. An example is the `loki-mode` skill, which orchestrates 37 agents across 6 swarms [README.md:125-125]().

### Plugin / Marketplace
The terminology used by the **Claude Code CLI** to manage skill installation. Users interact with these via the `/plugin` command [README.md:42-45]().

---

## Technical Mapping: Logic to Code

The following diagram maps high-level system concepts to the specific file patterns and commands used in the codebase.

**Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Teach Claude a task'"]
        B["'Install a plugin'"]
        C["'Avoid generic UI'"]
    end

    subgraph "Code Entity Space"
        A --> D["SKILL.md (Instructions)"]
        A --> E["/scripts (Logic)"]
        B --> F["/plugin marketplace add"]
        B --> G["/plugin add <path>"]
        C --> H["frontend-design skill"]
    end

    D --- I["YAML Frontmatter"]
    E --- J["Python/JS Executables"]
```
*Sources: [README.md:15-17](), [README.md:42-45](), [README.md:78-78](), [CONTRIBUTING.md:93-93]()*