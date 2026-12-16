<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-seo · page 12 External Integrations · fetched 2026-11-22 -->

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/MCP-INTEGRATION.md](docs/MCP-INTEGRATION.md)
- [extensions/banana/scripts/edit.py](extensions/banana/scripts/edit.py)
- [extensions/banana/scripts/generate.py](extensions/banana/scripts/generate.py)
- [extensions/banana/skills/seo-image-gen/SKILL.md](extensions/banana/skills/seo-image-gen/SKILL.md)
- [extensions/dataforseo/skills/seo-dataforseo/SKILL.md](extensions/dataforseo/skills/seo-dataforseo/SKILL.md)
- [skills/seo-cluster/SKILL.md](skills/seo-cluster/SKILL.md)
- [skills/seo-dataforseo/SKILL.md](skills/seo-dataforseo/SKILL.md)
- [skills/seo-google/references/auth-setup.md](skills/seo-google/references/auth-setup.md)
- [skills/seo-google/references/nlp-api.md](skills/seo-google/references/nlp-api.md)
- [skills/seo-google/references/pagespeed-crux-api.md](skills/seo-google/references/pagespeed-crux-api.md)
- [skills/seo-image-gen/SKILL.md](skills/seo-image-gen/SKILL.md)

</details>



## Purpose and Scope

This document describes how the claude-seo system integrates with external SEO data providers through two primary mechanisms: the Model Context Protocol (MCP) and direct API calls. These integrations enable the system to access real-time backlink data, search performance metrics, Core Web Vitals measurements, AI visibility tracking, and automated asset generation that cannot be determined through static HTML analysis alone.

The system utilizes specialized extensions for DataForSEO, Firecrawl, Banana (Image Gen), Ahrefs, and others, which are installed via dedicated shell scripts to configure the local environment and MCP settings.

**Sources:** [docs/MCP-INTEGRATION.md:1-77]()

---

## Integration Architecture Overview

The system implements a multi-layered architecture combining local Python scripts, specialized subagents, and MCP servers. The orchestrator (`seo` skill) delegates to these entities based on the detected business type and available credentials.

### Data Flow and Entity Mapping

The following diagram bridges the Natural Language commands used in the terminal to the specific code entities and external APIs they trigger.

```mermaid
graph TB
    subgraph "Natural Language Space (Claude Code)"
        User["User Command<br/>/seo audit or /seo dataforseo"]
        Orchestrator["seo orchestrator<br/>skills/seo/SKILL.md"]
    end
    
    subgraph "Code Entity Space (Subagents & Skills)"
        DFSEAgent["seo-dataforseo skill<br/>skills/seo-dataforseo/SKILL.md"]
        GSCSubagent["seo-google skill<br/>skills/seo-google/SKILL.md"]
        BananaSkill["seo-image-gen skill<br/>skills/seo-image-gen/SKILL.md"]
        OtherExtensions["Other Extensions<br/>(e.g., Firecrawl, Ahrefs)"]
    end
    
    subgraph "MCP Server Layer (settings.json)"
        DFSEMCP["dataforseo-mcp-server<br/>npx dataforseo-mcp-server@2.8.10"]
        BananaMCP["nanobanana-mcp<br/>@ycse/nanobanana-mcp@1.1.1"]
        OtherMCPs["Other MCP Servers<br/>(e.g., firecrawl-mcp, @ahrefs/mcp)"]
    end
    
    subgraph "External API Space"
        DFSE_API["DataForSEO API<br/>SERP, Keywords, Backlinks"]
        GoogleAPIs["Google APIs<br/>GSC, PSI, CrUX, GA4, NLP, Indexing"]
        Gemini_API["Gemini Pro Vision / Imagen<br/>Image Generation"]
        OtherAPIs["Other APIs<br/>(e.g., Firecrawl, Ahrefs)"]
    end
    
    User --> Orchestrator
    Orchestrator --> DFSEAgent
    Orchestrator --> GSCSubagent
    Orchestrator --> BananaSkill
    Orchestrator --> OtherExtensions
    
    DFSEAgent -->|"MCP call"| DFSEMCP
    GSCSubagent -->|"Direct API / MCP"| GoogleAPIs
    BananaSkill -->|"MCP call"| BananaMCP
    OtherExtensions -->|"MCP call"| OtherMCPs
    
    DFSEMCP --> DFSE_API
    BananaMCP --> Gemini_API
    OtherMCPs --> OtherAPIs
```

**Sources:** [skills/seo-dataforseo/SKILL.md:1-150](), [skills/seo-image-gen/SKILL.md:1-150](), [docs/MCP-INTEGRATION.md:68-76]()

---

## Core Extension Modules

This section provides a high-level overview of the primary external integrations. For detailed information on each, refer to their respective child pages.

### Google API Integrations

The system integrates with various Google APIs to gather essential SEO data, including search performance, page experience metrics, and content analysis. Authentication is handled through multiple credential tiers (API Key, Service Account, gcloud ADC) to support different API requirements.

For details, see [Google API Integrations](#12.1).

**Sources:** [skills/seo-google/references/auth-setup.md:1-12](), [docs/MCP-INTEGRATION.md:9-77]()

### DataForSEO Extension

The DataForSEO extension provides comprehensive live SEO data, including SERP analysis, keyword research, backlink profiles, and AI visibility tracking. It operates via a dedicated MCP server and includes robust cost guardrails to manage API expenses.

For details, see [DataForSEO Extension](#12.2).

**Sources:** [skills/seo-dataforseo/SKILL.md:1-150]()

### Other Extensions

Beyond Google and DataForSEO, the system supports a range of other extensions for specialized SEO tasks. These include Firecrawl for advanced crawling, Ahrefs for backlink intelligence, SE Ranking for competitive analysis, Profound for deep content insights, Bing Webmaster for search engine specific data, Unlighthouse for performance auditing, and Matomo for analytics. Each extension provides unique skills and agents to enhance the system's capabilities.

For details, see [Other Extensions](#12.3).

**Sources:** [docs/MCP-INTEGRATION.md:68-76]()

### Extension Installer Architecture

All extensions follow a standardized installation and uninstallation pattern to ensure security, consistency, and ease of management. This architecture includes mechanisms for atomic writes to MCP configuration, injection hardening, and cross-platform compatibility.

For details, see [Extension Installer Architecture](#12.4).

**Sources:** [extensions/banana/scripts/generate.py:37-53](), [extensions/banana/scripts/edit.py:30-46]()

---

## Integration Summary Table

The following table summarizes the key external integrations, their command prefixes, primary MCP servers, and required authentication methods.

| Integration | Command Prefix | Primary MCP Server | Required Key |
|-------------|----------------|--------------------|--------------|
| **DataForSEO** | `/seo dataforseo` | `dataforseo-mcp-server` | User/Pass |
| **Google APIs** | `/seo google` | N/A (Direct API) | API Key / Service Account |
| **Banana (AI Image Gen)** | `/seo image-gen` | `nanobanana-mcp` | Google AI Key |
| **Firecrawl** | `/seo firecrawl` | `firecrawl-mcp` | API Key |
| **Ahrefs** | `/seo ahrefs` | `@ahrefs/mcp` | API Token |
| **Unlighthouse**| `/seo unlighthouse`| Local CLI (Node) | None |
| **Bing** | `/seo bing` | `seo-bing` skill | API Key |

**Sources:** [skills/seo-dataforseo/SKILL.md:72-97](), [skills/seo-image-gen/SKILL.md:43-50](), [docs/MCP-INTEGRATION.md:68-76]()

---

