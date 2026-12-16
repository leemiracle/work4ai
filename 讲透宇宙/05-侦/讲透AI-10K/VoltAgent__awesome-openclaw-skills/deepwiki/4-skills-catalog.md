<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-openclaw-skills · page 4 Skills Catalog · fetched 2026-11-19 -->

# Skills Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This section provides a high-level overview of the curated skills available in the **Awesome OpenClaw Skills** collection. The catalog is organized into categories designed to facilitate discovery and installation for various AI agent workflows.

As of the current curation cycle, the collection maintains a high acceptance rate, filtering the raw community registry into a curated subset of approximately **5,200 curated skills** [README.md:18-18]().

Sources: [README.md:1-156]()

---

## Curation Overview

The catalog represents a highly filtered subset of skills available in the public ClawHub registry [README.md:34-34](). The curation process removes over 7,215 entries based on specific quality, duplicate, spam, and security criteria [README.md:71-80]().

### The Curation Funnel
The following diagram illustrates how the codebase maps from the raw "Natural Language Space" of community submissions to the "Code Entity Space" of the curated `README.md` catalog.

**Diagram: Skill Curation and Entity Mapping**
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        A["ClawHub Registry<br/>13,729 submissions"]
        B["Submission Descriptions<br/>(Unstructured)"]
    end

    subgraph "Filtering-Logic-The-Funnel"
        F1["Spam/Bot Filter<br/>-4,065"]
        F2["Duplicate Name Filter<br/>-1,040"]
        F3["Quality/Language Filter<br/>-851"]
        F4["Crypto/Finance Filter<br/>-886"]
        F5["Malicious/Audit Filter<br/>-373"]
    end

    subgraph "Code-Entity-Space"
        C["README.md Category Anchors"]
        D["Skill Slug Entities<br/>e.g., 'agent-brain'"]
        E["Official SKILL.md Links<br/>github.com/openclaw/skills/..."]
    end

    A --> F1
    F1 --> F2
    F2 --> F3
    F3 --> F4
    F4 --> F5
    F5 --> C
    C --> D
    D --> E
```
Sources: [README.md:71-80](), [README.md:85-87]()

---

## Primary Skill Categories

The catalog is distributed across several major domains. Each domain is covered in depth by its respective child page.

### 4.1 Coding Agents and IDEs
The largest segment of the catalog. This category focuses on developer productivity, including integrations for `Claude Code`, `Codex CLI`, `Cursor`, OpenCode integrations, language servers, and developer workflow automation, plus Git & GitHub and web/frontend tooling.
*   **For details, see [Coding Agents and IDEs](#4.1).**

Sources: [README.md:11-35]()

### 4.2 Search and Research
Dedicated to autonomous information retrieval. This includes academic search tools for `arXiv` and `PubMed`, web search, memory systems, RAG, agent discovery, plus data & analytics skills.
*   **For details, see [Search and Research](#4.2).**

Sources: [README.md:101-108]()

### 4.3 Productivity and Tasks
Focuses on workflow automation, task management, orchestration, autonomous execution, workflow engines, and notes/PKM skills.
*   **For details, see [Productivity and Tasks](#4.3).**

Sources: [README.md:32-35]()

### 4.4 Communication
Includes skills for interacting with messaging platforms, email, telephony, social media, and agent-to-agent protocols.
*   **For details, see [Communication](#4.4).**

Sources: [README.md:32-35]()

### 4.5 Image and Video Generation
A collection of media generation skills: AI image and video generation, editing suites, OCR, document parsing, and creative tools.
*   **For details, see [Image and Video Generation](#4.5).**

Sources: [README.md:32-35]()

### 4.6 Security and Passwords
Critical infrastructure for agent safety. This includes `credential-manager`, `authensor-gateway`, password vaults, post-quantum encryption, scanners, and audit tools.
*   **For details, see [Security and Passwords](#4.6).**

Sources: [README.md:111-118]()

### 4.7 Marketing and Sales
Contains business automation skills: CRM integrations, email marketing, content creation, advertising, and analytics.
*   **For details, see [Marketing and Sales](#4.7).**

Sources: [README.md:32-35]()

### 4.8 Calendar and Scheduling
Features time management and scheduling skills including multi-platform sync, Apple ecosystem integration, `temporal-cortex`, and timezone handling.
*   **For details, see [Calendar and Scheduling](#4.8).**

Sources: [README.md:32-35]()

### 4.9 Clawdbot Tools
Dedicated to Clawdbot-specific features: MCP integrations, agent management, security tools, UI components, and platform integrations; plus shopping/e-commerce skills.
*   **For details, see [Clawdbot Tools](#4.9).**

Sources: [README.md:32-35]()

### 4.10 Transportation
A category covering flight tracking, public transit, EV charging, and travel planning.
*   **For details, see [Transportation](#4.10).**

Sources: [README.md:32-35]()

### 4.11 Browser and Automation
Browser, device, and desktop automation skills: CDP/headless browsers, anti-detect profiles, ADB mobile control, GUI automation, and scraping.
*   **For details, see [Browser and Automation](#4.11).**

Sources: [README.md:93-98]()

### 4.12 Other Skill Categories
Overview of remaining categories: DevOps & Cloud, CLI Utilities, AI & LLMs, PDF & Documents, Personal Development, Smart Home & IoT, Gaming, Health & Fitness, Speech & Transcription, Moltbook, iOS & macOS Development, and Apple Apps & Services.
*   **For details, see [Other Skill Categories](#4.12).**

Sources: [README.md:32-35]()

---

## System Integration Mapping

The following diagram bridges the gap between the functional skill categories and the underlying code structure of the `openclaw/skills` repository and the local environment.

**Diagram: Repository Structure and Skill Resolution**
```mermaid
graph LR
    subgraph "User-Interface"
        UI["Assistant Chat / CLI"]
    end

    subgraph "Skill-Registry-README.md"
        Cat["Category Anchor"]
        Slug["'agent-os'"]
    end

    subgraph "Codebase-Filesystem-openclaw-skills"
        Repo["/skills/"]
        Author["/author/"]
        SkillDir["/skill-dir/"]
        Manifest["SKILL.md"]
    end

    UI -- "openclaw skills install" --> Slug
    Slug -- "points to" --> Manifest
    Manifest -- "contained in" --> SkillDir
    SkillDir -- "under" --> Author
    Author -- "part of" --> Repo
```
Sources: [README.md:38-65](), [README.md:82-87]()

---

Sources: [README.md:1-156]()

---

