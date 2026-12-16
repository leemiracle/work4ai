<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-openclaw-skills · page 1 Home · fetched 2026-11-19 -->

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



Welcome to the **Awesome OpenClaw Skills** documentation. This wiki documents a curated catalog of over **5,300 community-built skills** selected from the ClawHub public registry [README.md:11-18](). OpenClaw is a locally-running AI assistant that operates directly on your machine, and modular extensions (skills) allow it to interact with external services, automate workflows, and execute specialized tasks [README.md:30-35]().

This documentation site serves as a comprehensive technical guide for discovering, installing, securing, and contributing skills within the OpenClaw ecosystem.

Sources: [README.md:11-18](), [README.md:30-35]()

---

## Repository Purpose and Curation

While the OpenClaw public registry (`ClawHub`) hosts thousands of community-built skills, this repository curates the best entries by filtering out low-quality, redundant, or risky submissions [README.md:34-35](), [README.md:70-73]().

### The Curation Funnel

The curation process has excluded **7,215 skills** from the official registry based on strict categorization filters [README.md:72-80]():

| Filter Category | Reason for Exclusion | Count Removed |
|:---|:---|:---|
| **Possibly Spam** | Bulk accounts, bot accounts, test/junk entries | 4,065 [README.md:74]() |
| **Duplicate** | Skills with duplicate or highly similar names | 1,040 [README.md:75]() |
| **Low-quality** | Poor descriptions or non-English documentation | 851 [README.md:76]() |
| **Crypto/Finance** | Blockchain, Trading, or Finance focused | 886 [README.md:77]() |
| **Malicious** | Identified by security audits published by researchers (excluding VirusTotal) | 373 [README.md:78]() |
| **Total Excluded** | Total filtered out from official registry | 7,215 [README.md:79]() |

Sources: [README.md:34-35](), [README.md:70-80]()

---

## Installation Methods

OpenClaw supports multiple installation pathways, leveraging a hierarchical loading priority system to resolve skill execution conflicts [README.md:36-66]().

### Skill Loading Priority
When multiple skill folders exist across runtime scopes, OpenClaw resolves them using the following precedence order [README.md:61]():
1. **Workspace**: `<project>/skills/` (Highest priority) [README.md:59](), [README.md:61]()
2. **Global**: `~/.openclaw/skills/` (Medium priority) [README.md:58](), [README.md:61]()
3. **Bundled**: Internal defaults (Lowest priority) [README.md:61]()

### Technical Implementation Flow

The following diagram bridges natural language installation actions and user commands to the corresponding code entities and resolution logic within OpenClaw.

**Title: Skill Installation and Resolution Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserAction["UserRequestInstallSlack"]
        ChatURL["PasteGitHubURLInChat"]
    end

    subgraph "Code_Entity_Space"
        OC_CLI["openclaw_skills_install"]
        CH_CLI["npx_clawhub_install"]
        GlobalPath["openclaw_skills_global_dir"]
        WorkspacePath["project_skills_dir"]
        AutoSetup["chat_based_auto_setup"]
    end

    UserAction --> OC_CLI
    UserAction --> CH_CLI
    OC_CLI --> GlobalPath
    CH_CLI --> GlobalPath
    ChatURL --> AutoSetup
    AutoSetup --> GlobalPath
    
    subgraph "Priority_Loader_Logic"
        P1["WorkspacePathPriority"]
        P2["GlobalPathPriority"]
        P3["BundledPriority"]
    end

    WorkspacePath --> P1
    GlobalPath --> P2
    
    P1 -->|"IfExistsUse"| ActiveSkill["ActiveSkillInstance"]
    P1 -.->|"IfMissing"| P2
    P2 -->|"IfExistsUse"| ActiveSkill
    P2 -.->|"IfMissing"| P3
    P3 --> ActiveSkill
```

Sources: [README.md:36-66]()

---

## Ecosystem Architecture

The OpenClaw ecosystem integrates advanced web crawling, real-time search, and automated configuration auditing to support agents in production [README.md:89-119]().

### Ecosystem Tooling and Agent Integration Flow

The diagram below maps natural language intent from users to concrete external infrastructure components, MCP servers, and audit tools within the codebase.

**Title: Ecosystem Tooling and Agent Integration Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        QueryWeb["UserQueryWebData"]
        SearchQuery["UserSearchRealtimeData"]
        AuditRequest["UserAuditConfiguration"]
    end

    subgraph "Code_Entity_Space"
        CrawlbaseMCP["CrawlbaseMCP_crawl_markdown"]
        SerpApiSvc["SerpApiSearchEndpoint"]
        TrentClawExec["trentclaw_cli_audit"]
    end

    QueryWeb --> CrawlbaseMCP
    SearchQuery --> SerpApiSvc
    AuditRequest --> TrentClawExec

    subgraph "Local_Execution_Environment"
        AgentCore["OpenClawAgentRuntime"]
        ConfigStorage["OpenClawConfigStorage"]
    end

    CrawlbaseMCP --> AgentCore
    SerpApiSvc --> AgentCore
    TrentClawExec --> ConfigStorage
```

### Key Ecosystem Integration Components
* **Crawlbase Web Infrastructure**: Provides web crawling via Model Context Protocol (MCP) servers with capabilities like `crawl`, `crawl_markdown`, and `crawl_screenshot` handling rotating proxies and JavaScript rendering [README.md:93-98]().
* **SerpApi Search Integration**: Supplies agents with real-time Google Search, YouTube, and Amazon product data through a unified API [README.md:105-108]().
* **trentclaw Security Auditing**: Audits local OpenClaw configurations, installed skills, and custom scripts, outputting remediation patches as diffs [README.md:115-117]().

Sources: [README.md:89-119]()

---

## Security Notice

Skills listed in this repository are **curated, not audited**. They may be updated, modified, or replaced by original maintainers at any time after being indexed [README.md:146-148]().

### Recommended Security Practices
1. **VirusTotal Scanning**: Review the security report linked on each skill's ClawHub page, backed by OpenClaw's security partnership [README.md:150-151]().
2. **Automated Scanning Tools**: Utilize external scanners such as the [Snyk Skill Security Scanner](https://github.com/snyk/agent-scan) and [Agent Trust Hub](https://ai.gendigital.com/agent-trust-hub) [README.md:152-155]().
3. **Configuration Audits**: Run `openclaw skills install trentclaw` to evaluate local skill permissions and detect misconfigurations [README.md:115-117]().

Sources: [README.md:115-117](), [README.md:146-155]()

---

## Contributing Overview

All skills featured in this list must be **already published** on [ClawHub](https://clawhub.ai) [README.md:82-84](). Pull requests must include the official ClawHub link (e.g., `https://clawhub.ai/steipete/slack`) in the pull request description [README.md:85-87](). Direct submissions pointing to personal repositories, gists, or non-registry sources are automatically rejected [README.md:82-85](). Refer to subsequent contributing documentation for specific quality thresholds and validation workflows [README.md:86-87]().

Sources: [README.md:82-87]()

---

