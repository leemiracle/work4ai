<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-openclaw-skills · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [categories/browser-and-automation.md](categories/browser-and-automation.md)
- [categories/data-and-analytics.md](categories/data-and-analytics.md)
- [categories/notes-and-pkm.md](categories/notes-and-pkm.md)
- [categories/search-and-research.md](categories/search-and-research.md)

</details>



## Purpose and Scope

This page defines the technical terminology used throughout the OpenClaw Skills ecosystem, including platform names, skill-related concepts, registry systems, protocols, and file structures. Understanding these terms is essential for navigating the codebase, contributing skills, and using the documentation effectively.

For information about how skills are discovered and filtered, see section 2.2. For security-specific terminology and tools, see section 2.3. For contribution guidelines and quality standards, see section 5.1.

Sources: [README.md:32-35]()

---

## Core Terminology Overview

The following table provides quick reference definitions for the most frequently used terms in the ecosystem:

| Term | Definition | Context |
|------|------------|---------|
| **OpenClaw** | Locally-running AI assistant that operates directly on your machine | [README.md:32]() |
| **Skills** | Extensions that allow the assistant to interact with external services and automate workflows | [README.md:35-37]() |
| **ClawHub** | OpenClaw's public skills registry hosting thousands of community-built skills | [README.md:37](), [README.md:86]() |
| **Clawdbot** | Original name for the assistant, still used in repository names and specific toolsets | [README.md:19]() |
| **MCP** | Model Context Protocol - a standardized interface for connecting AI models to data and tools | [README.md:97]() |
| **AetherLang** | A domain-specific language for defining AI workflows and logic | (System Architecture) |
| **SKILL.md** | The mandatory documentation format for all skills in the repository | [README.md:86]() |
| **Slug** | A unique identifier (e.g., `author/skill-name`) used for installation | [README.md:41]() |

Sources: [README.md:19](), [README.md:32-41](), [README.md:86-97]()

---

## Terminology Hierarchy

The diagram below illustrates the relationship between the natural language concepts used by users and the actual code entities or infrastructure components.

### Natural Language to Code Entity Mapping (Ecosystem)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User/Developer"]
        Platform["'The AI Assistant'"]
        Extension["'A Skill'"]
        Registry["'The Marketplace'"]
    end

    subgraph "CodeEntitySpace"
        OpenClaw["openclaw (Binary/CLI)"]
        SkillDir["skills/author/skill-slug/"]
        SkillMD["SKILL.md (Metadata/Docs)"]
        ClawHubAPI["clawhub.ai (Registry API)"]
        AwesomeList["README.md (Curated List)"]
        PRCheck["pr-check.yml (Validation)"]
    end

    User -- "installs via" --> OpenClaw
    Platform -- "is implemented by" --> OpenClaw
    Extension -- "represented by" --> SkillDir
    Extension -- "documented in" --> SkillMD
    Registry -- "points to" --> ClawHubAPI
    Registry -- "curated into" --> AwesomeList
    AwesomeList -- "enforced by" --> PRCheck
    
    OpenClaw -- "loads from" --> SkillDir
```

Sources: [README.md:35-49](), [README.md:58-61]()

---

## Platform and Agent Terms

### OpenClaw
The primary AI assistant platform. It is designed to run locally and supports multiple LLM providers [README.md:32](). It uses a skill architecture to extend its capabilities [README.md:35]().

### Clawdbot
A legacy or specialized term for the assistant. While the main project is now OpenClaw, "Clawdbot" remains in use for specific toolsets, such as repository configuration [README.md:19]().

### MCP (Model Context Protocol)
A protocol used by skills to expose tools to the LLM. It allows OpenClaw agents to interact with external services. For example, Crawlbase's MCP server gives agents live web access [README.md:97-98]().

### AetherLang
A workflow language used within the ecosystem to execute complex AI logic. Advanced skill creation handlers often interact with these types of definitions to manage AI logic flow.

Sources: [README.md:19](), [README.md:32](), [README.md:35](), [README.md:97-98]()

---

## Skill Architecture and Storage

### Skill Installation Hierarchy
OpenClaw uses a tiered loading system to resolve which version of a skill to use. This is critical when developers are testing local versions of global skills.

| Tier | Path | Priority |
| :--- | :--- | :--- |
| **Workspace** | `<project>/skills/` | 1 (Highest) |
| **Global** | `~/.openclaw/skills/` | 2 |
| **Bundled** | Internal to OpenClaw | 3 (Lowest) |

Sources: [README.md:56-61]()

### Data Flow: Skill Discovery to Execution

```mermaid
graph LR
    subgraph "Discovery"
        AL["README.md (Awesome List)"]
        CH["clawhub.ai (ClawHub)"]
    end

    subgraph "Installation"
        OC_CLI["'openclaw skills install'"]
        CH_CLI["'npx clawhub install'"]
        Manual["'FS Copy'"]
        Chat["'Chat URL Setup'"]
    end

    subgraph "Runtime"
        OC_CORE["OpenClaw Core"]
        StorageGlobal["~/.openclaw/skills/"]
        StorageLocal["project/skills/"]
    end

    AL -- "references" --> CH
    CH -- "provides slug to" --> OC_CLI
    CH -- "provides slug to" --> CH_CLI
    OC_CLI -- "downloads to" --> StorageGlobal
    CH_CLI -- "downloads to" --> StorageGlobal
    Manual -- "places in" --> StorageLocal
    Chat -- "triggers setup in" --> StorageLocal
    StorageGlobal -- "loaded by" --> OC_CORE
    StorageLocal -- "loaded by" --> OC_CORE
```

Sources: [README.md:41-65]()

---

## Registry and Curation Terms

### ClawHub
The comprehensive registry of community-built skills [README.md:37](). It acts as the primary source of truth for the `npx clawhub install` command [README.md:49]() and `openclaw skills install` command [README.md:41](). All skills in the curated list must first be published here [README.md:84]().

### Awesome OpenClaw Skills
A curated subset of skills sourced from ClawHub [README.md:37](). This repository serves as the curated list, excluding over 7,200 skills identified as spam, duplicates, low-quality, or malicious [README.md:73-80]().

### Skill Categories
The ecosystem organizes skills into categories to facilitate discovery [README.md:11](). These categories include Coding Agents, Search & Research [categories/search-and-research.md:1](), Productivity, Communication, Security & Passwords, Calendar & Scheduling, Browser & Automation [categories/browser-and-automation.md:1](), Data & Analytics [categories/data-and-analytics.md:1](), and others. Each category file in `categories/` serves as a container for validated `clawhub.ai` links.

Sources: [README.md:11-37](), [README.md:41-84](), [categories/search-and-research.md:1](), [categories/browser-and-automation.md:1](), [categories/data-and-analytics.md:1]()

---

## Security Terminology

### Curated, Not Audited
A core philosophy of the Awesome list. While skills are filtered for obvious spam or malicious intent, they are not subject to a line-by-line security audit [README.md:148](). Users are encouraged to use auditing tools like `trentclaw` [README.md:117]().

### VirusTotal Partnership
A security integration where ClawHub provides security scanning for skills. Skills identified as malicious by security researchers (excluding standard VirusTotal hits) are filtered out during the curation process [README.md:78](), [README.md:150]().

### Suspicious Status
A flag on ClawHub indicating a potential security risk. Skills marked as suspicious on ClawHub are strictly prohibited from the Awesome list.

Sources: [README.md:78](), [README.md:117](), [README.md:148-150]()

---

## Advanced Concepts and Specific Technologies

### CDP (Chrome DevTools Protocol)
A protocol used for debugging, profiling, and automating Chromium-based browsers. Skills in the "Browser & Automation" category often leverage CDP for headless browser control and web scraping [categories/browser-and-automation.md:1](). For example, the `Agent Browser` skill is a fast headless browser automation CLI [categories/browser-and-automation.md:16]().

### ADB (Android Debug Bridge)
A versatile command-line tool that lets you communicate with an Android device. Skills can use ADB to control Android emulators/devices, including UI layout analysis [categories/browser-and-automation.md:19](), [categories/browser-and-automation.md:37]().

### RAG (Retrieval Augmented Generation)
An AI framework that retrieves facts from an external knowledge base to ground large language models (LLMs) on accurate, up-to-date information. Skills in the "Search & Research" category often implement RAG patterns, sometimes using vector memory [categories/search-and-research.md:38]().

### Vector Memory
A type of memory system for AI agents that stores information as numerical vectors, allowing for semantic search and retrieval based on meaning rather than keywords. The `aister-vector-memory` skill is an example [categories/search-and-research.md:38]().

### Sub-agent
An AI agent that operates under the direction of a primary agent, often delegated specific tasks or sub-tasks. The `arxiv-summarizer-orchestrator` skill uses sub-skills for its multi-step workflow [categories/search-and-research.md:51]().

### x402/ACP (Access Control Protocol)
A protocol for managing access and permissions, often used in decentralized or multi-agent systems to ensure secure interactions and resource sharing.

### CalDAV/JMAP
Protocols for calendar and email synchronization, respectively. Skills integrate with these standards to manage scheduling and communication.

### Anti-detect Browser
Specialized browser environments designed to prevent detection by anti-bot systems, often used for web scraping or automation tasks that require mimicking human behavior. The `adspower-browser` skill is an example [categories/browser-and-automation.md:15]().

### Curation Filters
The criteria used to filter skills from ClawHub into the Awesome OpenClaw Skills list. These include filtering out spam, duplicates, low-quality entries, crypto/finance-related skills, and malicious skills [README.md:73-80]().

### trentclaw
A security auditing tool specifically designed for OpenClaw configurations, installed skills, and custom code. It identifies misconfigurations and over-broad permissions [README.md:117]().

### Agent Trust Hub
A platform or service that provides trust scores or security assessments for AI agents and skills [README.md:155]().

### Natural Language Space to Code Entity Space (Advanced)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_CDP["'Browser Automation'"]
        NL_ADB["'Mobile Control'"]
        NL_RAG["'Semantic Search'"]
        NL_VectorMem["'Meaning-based Memory'"]
        NL_SubAgent["'Task Delegation'"]
        NL_AntiDetect["'Undetectable Browsing'"]
        NL_SecurityAudit["'Config Audit'"]
    end

    subgraph "CodeEntitySpace"
        CE_CDP_Skill["categories/browser-and-automation.md::Agent Browser"]
        CE_ADB_Skill["categories/browser-and-automation.md::android-adb"]
        CE_RAG_Skill["categories/search-and-research.md::agent-deep-research"]
        CE_VectorMem_Skill["categories/search-and-research.md::aister-vector-memory"]
        CE_SubAgent_Skill["categories/search-and-research.md::arxiv-summarizer-orchestrator"]
        CE_AntiDetect_Skill["categories/browser-and-automation.md::adspower-browser"]
        CE_TrentClaw["README.md::trentclaw"]
    end

    NL_CDP --> CE_CDP_Skill
    NL_ADB --> CE_ADB_Skill
    NL_RAG --> CE_RAG_Skill
    NL_VectorMem --> CE_VectorMem_Skill
    NL_SubAgent --> CE_SubAgent_Skill
    NL_AntiDetect --> CE_AntiDetect_Skill
    NL_SecurityAudit --> CE_TrentClaw
```

Sources: [README.md:73-80](), [README.md:117](), [README.md:155](), [categories/search-and-research.md:20](), [categories/search-and-research.md:38](), [categories/search-and-research.md:51](), [categories/browser-and-automation.md:15](), [categories/browser-and-automation.md:16](), [categories/browser-and-automation.md:19](), [categories/browser-and-automation.md:37]()