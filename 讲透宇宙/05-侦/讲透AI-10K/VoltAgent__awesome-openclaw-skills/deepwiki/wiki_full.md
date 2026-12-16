# Page: Home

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a high-level overview of the OpenClaw skills ecosystem architecture, including the platform runtime, skill registry, quality filtering pipeline, and installation mechanisms [README.md:32-35](). For detailed information about specific subsystems, see the child pages: [Ecosystem Overview](#2.1), [Curation and Filtering Pipeline](#2.2), [Security Architecture](#2.3), [Skill Lifecycle](#2.4), [Installation Methods](#2.5), [Multi-Agent Collaboration](#2.6), and [Integration and Deployment](#2.7).

## System Overview

The OpenClaw skills ecosystem is a locally-running AI assistant platform that extends its capabilities through a curated marketplace of community-built skills [README.md:32-35](). The architecture implements a quality funnel where a public registry (`ClawHub`) containing thousands of total skills flows through filtering to produce a curated catalog of ~5,200 skills [README.md:11-18](), [README.md:70-80]().

### High-Level Architecture

The following diagram bridges natural language concepts to code entity space, utilizing actual file paths, CLI commands, and registry names present in the codebase.

```mermaid
graph TB
    subgraph "UserEnvironment" ["User Environment"]
        User["User/Developer"]
        LocalAgent["OpenClaw Agent<br/>Local Runtime"]
    end
    
    subgraph "SkillStorage" ["Skill Storage - Three-Tier Priority"]
        Workspace["[project]/skills/<br/>Workspace Skills<br/>(Priority 1)"]
        Global["~/.openclaw/skills/<br/>Global Skills<br/>(Priority 2)"]
        Bundled["Bundled Skills<br/>Factory Defaults<br/>(Priority 3)"]
    end
    
    subgraph "DiscoveryLayer" ["Discovery Layer"]
        AwesomeList["awesome-openclaw-skills<br/>README.md<br/>5,200+ curated skills"]
        CategoryPages["Category Sections<br/>README.md sections"]
    end
    
    subgraph "QualityFunnel" ["Quality Funnel"]
        ClawHub["ClawHub Registry<br/>Public skills registry"]
        FilterPipeline["Filtering Pipeline<br/>7,215 skills excluded"]
        OfficialRepo["github.com/openclaw/skills<br/>Official Repository"]
    end
    
    subgraph "InstallationMethods" ["Installation Methods"]
        OCLI["openclaw skills install [slug]"]
        CCLI["npx clawhub install [slug]"]
        Manual["Manual Copy to<br/>filesystem"]
        Chat["GitHub URL in Chat<br/>Auto-setup"]
    end
    
    subgraph "SecurityLayer" ["Security Layer"]
        VirusTotal["VirusTotal Partnership<br/>Malware Scanning"]
        Snyk["Snyk Scanner<br/>Dependency Checks"]
        TrustHub["Agent Trust Hub<br/>Trust Scoring"]
    end
    
    User -->|interacts with| LocalAgent
    LocalAgent -->|loads skills| Workspace
    LocalAgent -->|loads skills| Global
    LocalAgent -->|loads skills| Bundled
    
    User -->|discovers| AwesomeList
    AwesomeList -->|organized by| CategoryPages
    
    AwesomeList -->|curated from| ClawHub
    ClawHub -->|filtered by| FilterPipeline
    FilterPipeline -->|accepts to| OfficialRepo
    
    User -->|installs via| OCLI
    User -->|installs via| CCLI
    User -->|installs via| Manual
    User -->|installs via| Chat
    
    OCLI --> Global
    CCLI --> Global
    Manual --> Workspace
    Chat --> Global
    
    ClawHub -.->|scanned by| VirusTotal
    AwesomeList -.->|verified by| Snyk
    AwesomeList -.->|scored by| TrustHub
```

Sources: [README.md:11-19](), [README.md:32-35](), [README.md:38-62](), [README.md:70-80](), [README.md:150-155]()

## Core Components

### Skill Registry Hierarchy

| Registry | Count | Purpose | Location |
|----------|-------|---------|----------|
| ClawHub | Public | Public registry, all submitted skills | `https://clawhub.ai/` [README.md:84-84]() |
| Awesome List | ~5,200 | Curated, quality-filtered subset | This repository [README.md:18-18]() |

The filtering removes **7,215 skills** across five categories: spam (4,065), duplicates (1,040), low-quality (851), crypto/finance (886), and malicious (373) [README.md:71-80]().

For details on the ecosystem components, see [Ecosystem Overview](#2.1).

Sources: [README.md:18-18](), [README.md:71-80](), [README.md:84-84]()

### Skill Storage and Loading Priority

The local runtime resolves skills using a specific directory priority to ensure project-specific modifications take precedence [README.md:61-62]().

```mermaid
graph LR
    subgraph "SkillResolutionOrder" ["Skill Resolution Order"]
        Request["Skill Request"]
        Check1["Check Workspace<br/>[project]/skills/"]
        Check2["Check Global<br/>~/.openclaw/skills/"]
        Check3["Check Bundled<br/>Factory Defaults"]
        Load["Load Skill"]
        NotFound["Error: Skill Not Found"]
    end
    
    Request --> Check1
    Check1 -->|"Found"| Load
    Check1 -->|"Not Found"| Check2
    Check2 -->|"Found"| Load
    Check2 -->|"Not Found"| Check3
    Check3 -->|"Found"| Load
    Check3 -->|"Not Found"| NotFound
```

**Priority System**:
1. **Workspace**: `<project>/skills/` - Project-specific overrides [README.md:59-62]()
2. **Global**: `~/.openclaw/skills/` - User-wide installations [README.md:58-62]()
3. **Bundled**: Factory defaults shipped with OpenClaw [README.md:61-62]()

For installation specifics, see [Installation Methods](#2.5).

Sources: [README.md:56-62]()

## Skill Discovery and Installation Flow

The following diagram maps the user journey to specific code artifacts and CLI interfaces.

```mermaid
graph TB
    subgraph "DiscoveryPhase" ["Discovery Phase"]
        Browse["Browse README.md<br/>Table of Contents"]
        FindSkill["Find Skill<br/>e.g., steipete/slack"]
        CheckLinks["Check Links<br/>ClawHub Link"]
    end
    
    subgraph "InstallationPhase" ["Installation Phase"]
        Method{Choose Method}
        OCLI["openclaw skills install [slug]"]
        CCLI["npx clawhub install [slug]"]
        Manual["Copy to filesystem<br/>~/.openclaw/skills/"]
        Chat["Paste GitHub URL<br/>in agent chat"]
    end
    
    subgraph "ValidationPhase" ["Validation Phase"]
        Load["Agent loads skill"]
        Use["Skill available"]
    end
    
    Browse --> FindSkill
    FindSkill --> CheckLinks
    CheckLinks --> Method
    
    Method -->|"Option 1"| OCLI
    Method -->|"Option 2"| CCLI
    Method -->|"Option 3"| Manual
    Method -->|"Option 4"| Chat
    
    OCLI --> Load
    CCLI --> Load
    Manual --> Load
    Chat --> Load
    
    Load --> Use
```

**Installation Methods**:

| Method | Command/Action | Target Directory | Use Case |
|--------|----------------|------------------|----------|
| OpenClaw CLI | `openclaw skills install <skill-slug>` | `~/.openclaw/skills/` | Standard workspace installation [README.md:41-43]() |
| ClawHub CLI | `npx clawhub install <skill-slug>` | Registry-managed folder | External/Standalone usage [README.md:47-50]() |
| Manual Copy | Copy folder to skills directory | Workspace or Global [README.md:56-60]() | Developers, manual testing [README.md:52-60]() |
| Chat-based | Paste GitHub URL in chat | `~/.openclaw/skills/` | Seamless background setup [README.md:63-66]() |

For details on skill lifecycles, see [Skill Lifecycle](#2.4).

Sources: [README.md:38-66]()

## Quality and Security Pipeline

Skills undergo a multi-stage filtering process before inclusion in the Awesome list, filtering out spam, duplicates, low-quality entries, crypto/finance, and malicious contributions [README.md:71-80]().

**Security Policy**: Skills are curated under a **curated, not audited** philosophy [README.md:146-148](). OpenClaw's **VirusTotal partnership** provides automated scanning, complemented by tools like the **Snyk Skill Security Scanner** and **Agent Trust Hub** [README.md:149-155]().

For details on curation, see [Curation and Filtering Pipeline](#2.2) and [Security Architecture](#2.3).

Sources: [README.md:70-80](), [README.md:146-155]()

## External Integrations

### 🕸️ Web Data and Search
- **Crawlbase**: Web data infrastructure with MCP server support (`crawl`, `crawl_markdown`, `crawl_screenshot`) [README.md:91-98]().
- **SerpApi**: Real-time Google Search, YouTube, Amazon Product, and web search data through a single API [README.md:101-108]().

### 🛡️ Security Auditing
- **trentclaw**: Audits OpenClaw configurations, installed skills, and custom code, returning fixes as diffs [README.md:111-118]().

For deeper integration and multi-agent options, see [Multi-Agent Collaboration](#2.6) and [Integration and Deployment](#2.7).

Sources: [README.md:91-118]()

## Related Pages

For detailed information about specific architectural subsystems, see:

- [Ecosystem Overview](#2.1) - Detailed component breakdown
- [Curation and Filtering Pipeline](#2.2) - Five-stage filtering process
- [Security Architecture](#2.3) - Defense-in-depth security model
- [Skill Lifecycle](#2.4) - Publication and contribution pipeline
- [Installation Methods](#2.5) - Installation paths and priority system
- [Multi-Agent Collaboration](#2.6) - Agent-to-agent protocols and marketplaces
- [Integration and Deployment](#2.7) - Composio, LLM providers, hosting options

---

# Page: Ecosystem Overview

# Ecosystem Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a detailed technical explanation of the OpenClaw skills ecosystem. It covers the architectural relationships between the `clawhub.ai` registry, the Awesome OpenClaw Skills catalog (`5,200+` curated skills), and the broader toolset [README.md:11-18](). The ecosystem is defined by a rigorous filtering funnel that removes unverified, redundant, or risky submissions to maintain quality and security [README.md:70-79]().

The ecosystem implements a multi-tier architecture for skill distribution: (1) source publication, (2) indexing by public registries, and (3) manual curation into the Awesome list. Skill resolution at runtime follows a strict priority system: `Workspace > Global > Bundled` [README.md:52-61]().

Sources: [README.md:11-18](), [README.md:52-79]()

---

## Core Component Architecture

The ecosystem consists of five primary layers that manage the lifecycle of a skill from developer submission to agent execution.

### Ecosystem Component Architecture

```mermaid
graph TB
    subgraph "Publication_Layer"
        DevSource["DevSource"] -- "Publish" --> OfficialRepo["github.com/openclaw/skills"]
        OfficialRepo -- "PR Submission" --> PRProcess["pr-check.yml"]
    end
    
    subgraph "Registry_and_Discovery"
        ClawHubReg["clawhub.ai"] -- "Index" --> DiscoveryRegistry["DiscoveryRegistry"]
        AwesomeList["VoltAgent/awesome-openclaw-skills"] -- "Curate" --> CuratedREADME["README.md"]
    end
    
    subgraph "Installation_Methods"
        ClawhubCLI["openclaw skills install"] -- "CLI Execution" --> GlobalFS["~/.openclaw/skills/"]
        ManualCopy["Manual Copy"] -- "Filesystem" --> WorkspaceFS["<project>/skills/"]
        ChatSetup["Chat Provisioning"] -- "URL Paste" --> GlobalFS
    end
    
    subgraph "Runtime_Resolution"
        WorkspaceFS -- "Priority 1" --> AgentRuntime["AgentRuntime"]
        GlobalFS -- "Priority 2" --> AgentRuntime
        BundledFS["BundledDirectory"] -- "Priority 3" --> AgentRuntime
    end
    
    subgraph "Security_Layer"
        VirusTotalScanner["VirusTotalScanner"] -- "Malware Scan" --> ClawHubReg
        SnykScanner["snyk/agent-scan"] -- "Scan" --> CuratedREADME
        TrentClawAuditor["trentclaw"] -- "Config Audit" --> AgentRuntime
    end

    DevSource -- "Auto-sync" --> ClawHubReg
    ClawHubReg -- "Filtering Funnel" --> AwesomeList
    PRProcess -- "Validation" --> AwesomeList
```

**Sources:** [README.md:38-66](), [README.md:70-87](), [README.md:154-155]()

---

## Skill Discovery and Repository Structure

### Repository Relationships

| Component | Identifier/URL | Role | Skill Count |
|-----------|----------------|------|-------------|
| Official Repo | `github.com/openclaw/skills` | Authoritative source repository for community skills. | Required base |
| ClawHub | `https://clawhub.ai/` | Public skills registry indexing community packages. | Bulk catalog |
| Awesome List | `VoltAgent/awesome-openclaw-skills` | Manually curated index organized by operational categories. | `5,200+` | [README.md:11-18]()

**Publication Requirements:**

Skills must be published in the official ecosystem registry before inclusion in the Awesome list [README.md:82-87](). The ecosystem explicitly excludes personal repositories or gists to maintain a centralized security and maintenance surface [README.md:84]().

Submission PRs require:
- **ClawHub Link**: Direct reference to the registry entry (e.g., `https://clawhub.ai/steipete/slack`) [README.md:86]().
- **Automated Validation**: Handled via repository validation workflows [README.md:86]().

Sources: [README.md:11-18](), [README.md:70-87]()

---

## Installation Data Flow

### Installation Methods and Filesystem Resolution

```mermaid
graph TB
    subgraph "Entry_Points"
        CLICommand["openclaw skills install <skill-slug>"] -- "Fetch" --> RegistryFetch["RegistryFetchService"]
        ManualAction["cp -r skill/"] -- "Local" --> LocalPaths["LocalFilesystem"]
        ChatInteraction["GitHub URL Paste"] -- "Auto-setup" --> AutoProvision["AutoProvisionService"]
    end
    
    subgraph "Filesystem_Targets"
        GlobalDir["~/.openclaw/skills/"] -- "Stores" --> SkillMD["SKILL.md"]
        WorkspaceDir["<project>/skills/"] -- "Stores" --> SkillMD
    end
    
    subgraph "Agent_Resolution_Logic"
        Agent["AgentEngine"] -- "1. Check Workspace" --> WorkspaceDir
        Agent -- "2. Check Global" --> GlobalDir
        Agent -- "3. Check Bundled" --> BundledApp["BundledSkillsDir"]
    end

    RegistryFetch --> GlobalDir
    LocalPaths --> GlobalDir
    LocalPaths --> WorkspaceDir
    AutoProvision --> GlobalDir
```

**Filesystem Resolution Priority:**

The OpenClaw agent resolves skill definitions (`SKILL.md`) using a strict runtime hierarchy (`[README.md:61]()`):
1. **Workspace**: `<project>/skills/` — Overrides all other versions for the current project context [README.md:59]()
2. **Global**: `~/.openclaw/skills/` — Default location for CLI-installed skills [README.md:58]()
3. **Bundled**: Internal application directory — Default runtime skills

Sources: [README.md:38-66]()

---

## Curation Funnel Architecture

The ecosystem implements a high-bar filtering process to transform the raw ClawHub registry into the Awesome list. This funnel removes entries across five major exclusion criteria [README.md:70-79]().

### The Filtering Funnel

| Filter Category | Description | Excluded Count |
|-----------------|-------------|----------------|
| **Spam Detection** | Bulk accounts, bot-generated skills, test/junk entries | `4,065` [README.md:74]() |
| **Duplicate Detection** | Redundant skills or those with near-identical names | `1,040` [README.md:75]() |
| **Quality Control** | Low-quality descriptions or non-English documentation | `851` [README.md:76]() |
| **Category Exclusion** | Crypto, Blockchain, Finance, and Trading skills | `886` [README.md:77]() |
| **Security Filtering** | Malicious skills identified by security researchers | `373` [README.md:78]() |
| **Total Excluded** | Aggregate records filtered out from official registry | `7,215` [README.md:79]() |

Sources: [README.md:70-79]()

---

## Security and Ecosystem Tools

The ecosystem relies on specialized tooling for security auditing, configuration review, and external data connectors [README.md:91-119](), [README.md:146-155]().

### Security Verification Matrix

| Tool | Implementation/Command | Purpose |
|------|------------------------|---------|
| **VirusTotal** | Integrated via `clawhub.ai` | Automated malware scanning of skill packages [README.md:150]() |
| **Snyk** | `github.com/snyk/agent-scan` | Recommended scanner for skill vulnerability assessment [README.md:154]() |
| **trentclaw** | `openclaw skills install trentclaw` | Audits configurations, installed skills, and code, returning fixes as diffs [README.md:115-117]() |
| **Agent Trust Hub** | `ai.gendigital.com/agent-trust-hub` | Community-driven trust scoring for autonomous agents [README.md:155]() |

### External Integration Layers

- **Crawlbase**: Web crawling infrastructure via MCP server (`crawl`, `crawl_markdown`, `crawl_screenshot`) [README.md:91-98]()
- **SerpApi**: Real-time structured web, search, and product data [README.md:101-108]()

**Critical Security Notice**: Skills are **"curated, not audited."** [README.md:148]() While the filtering funnel removes known malicious entries, maintainers or users are responsible for inspecting code before execution [README.md:146-150]().

Sources: [README.md:91-119](), [README.md:146-155]()

---

# Page: Curation and Filtering Pipeline

# Curation and Filtering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-check.yml](.github/workflows/pr-check.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document details the technical filtering process that reduces the raw skills available on ClawHub (OpenClaw's public registry) to the curated skills in the Awesome OpenClaw Skills list [README.md:11-82](). It covers the rejection criteria, automated checks, quality gates, and the security validation pipeline that results in a controlled acceptance rate [README.md:82]().

The pipeline ensures that the final list contains only high-quality, secure, and community-adopted skills, filtering out categories of submissions that do not meet the project's standards [README.md:73-82]().

---

## Pipeline Overview

The curation pipeline implements a multi-stage filtering funnel with explicit rejection criteria. The data flows from the broad ClawHub registry through automated and manual gates before reaching the `README.md` catalog.

### Curation Funnel Architecture

Title: "Skill Filtering Funnel from ClawHub to Awesome List"
```mermaid
graph TB
    subgraph RegistrySource["ClawHub Registry"]
        ClawHub["ClawHubTotalSkills"]
    end

    subgraph FilteringPipeline["Filtering Pipeline"]
        Stage1["Filter1SpamAndJunk"]
        Stage2["Filter2Duplicates"]
        Stage3["Filter3LowQuality"]
        Stage4["Filter4CryptoFinance"]
        Stage5["Filter5Malicious"]
    end

    subgraph Output["Awesome List"]
        AwesomeList["CuratedAwesomeList"]
    end

    ClawHub --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    Stage4 --> Stage5
    Stage5 --> AwesomeList
```

Sources: [README.md:18](), [README.md:71-83]()

---

## Filtering Categories and Implementation

### 1. Spam and Junk Filtering
- **Criteria:** This filter targets bulk-created accounts, bot accounts, and test/junk submissions that clutter the public registry [README.md:77](). Accounts showing automated registration patterns or repositories containing only boilerplate code without functional implementation are systematically excluded [README.md:77]().

Sources: [README.md:77]()

### 2. Duplicate Detection
- **Policy:** Filters out skills with duplicate or highly similar names that provide redundant functionality [README.md:78](). If an author has multiple similar skills, the pipeline prefers linking to the most representative skill with a general description rather than adding them one by one [CONTRIBUTING.md:17-18]().
- **Implementation:** Manual review during PR processing to ensure no duplicate skills serve the same purpose as an existing entry [CONTRIBUTING.md:60]().

Sources: [README.md:78](), [CONTRIBUTING.md:17-18](), [CONTRIBUTING.md:60]()

### 3. Quality and Language Validation
- **Language:** Non-English descriptions are excluded [README.md:79]().
- **Conciseness:** Descriptions must be strictly 10 words or fewer [CONTRIBUTING.md:29]().
- **Documentation:** Every skill must include a `SKILL.md` file [CONTRIBUTING.md:28]().

Sources: [README.md:79](), [CONTRIBUTING.md:28-29]()

### 4. Crypto and Finance Policy
- **Exclusion Scope:** A specific editorial policy excludes skills related to high-risk financial sectors to maintain the focus of the curated list [README.md:80](). No crypto, blockchain, DeFi, or finance-related skills are accepted [CONTRIBUTING.md:31](), [README.md:80]().

Sources: [README.md:80](), [CONTRIBUTING.md:31]()

### 5. Malicious and Security Filtering
- **Audits:** Skills identified as malicious by security researchers (excluding standard VirusTotal flags) are removed [README.md:81]().
- **ClawHub Status:** Skills flagged as "suspicious" on ClawHub or having failing tests are ineligible [CONTRIBUTING.md:27](), [CONTRIBUTING.md:49]().
- **Monitoring:** Integration with tools like `trentclaw` audits configurations and installed skills to surface misconfigurations [README.md:111-118]().

Sources: [README.md:81](), [README.md:111-118](), [CONTRIBUTING.md:27](), [CONTRIBUTING.md:49]()

---

## Automated Validation (`pr-check.yml`)

The pipeline utilizes GitHub Actions to enforce data integrity during the submission process. The `.github/workflows/pr-check.yml` workflow validates that every PR contains the necessary metadata to link the Awesome list entry back to the registry.

### PR Description Logic

The `check-links` job uses `actions/github-script@v7` to parse the PR body for mandatory links [.github/workflows/pr-check.yml:8-12]().

| Required Link | Regex Pattern | Purpose |
| :--- | :--- | :--- |
| **ClawHub** | `/https:\/\/clawhub\.ai\/[\w-]+\/[\w-]+/` | Links to the registry entry for verification and installation [.github/workflows/pr-check.yml:17](). |

### Validation Flow

Title: "Automated PR Validation Logic (pr-check.yml)"
```mermaid
sequenceDiagram
    participant Contributor as "User"
    participant Workflow as "GitHubActionJob"
    participant Script as "GithubScriptRuntime"

    Contributor->>Workflow: "SubmitPROrEditDescription"
    Workflow->>Script: "ExtractPullRequestBody"
    Script->>Script: "TestAgainstHasClawhubLinkRegex"
    alt "MissingLink"
        Script->>Workflow: "SetStatusFailed"
        Workflow->>Contributor: "PostCommentPRCheckFailed"
    else "LinkPresent"
        Script->>Workflow: "SetStatusSuccess"
        Workflow->>Contributor: "PassAutomatedChecks"
    end
```

Sources: [.github/workflows/pr-check.yml:1-35]()

---

## Natural Language Space to Code Entity Mapping

To bridge conceptual curation requirements to concrete repository entities, the system maps requirements to specific code and path references.

Title: "Mapping Curation Requirements to Code Entities"
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL1["OfficialRegistrySource"]
        NL2["RegistryLinkFormat"]
        NL3["RequiredDocumentation"]
        NL4["AutomatedPRCheck"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CE1["httpsClawhubAiURL"]
        CE2["AuthorSkillSlugPattern"]
        CE3["SkillMdFile"]
        CE4["PrCheckWorkflow"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
```

Sources: [README.md:84](), [CONTRIBUTING.md:14](), [CONTRIBUTING.md:28](), [.github/workflows/pr-check.yml:1]()

---

## Quality Standards and Acceptance Criteria

Beyond automated checks, skills must meet high-level quality standards to be merged:

1. **Registry Residency:** Skills must be hosted on ClawHub [CONTRIBUTING.md:26](). External links (gists, personal repos) are rejected [CONTRIBUTING.md:26](), [README.md:84]().
2. **Maturity:** Submissions must demonstrate real-world community usage and adoption; brand new skills are not accepted [CONTRIBUTING.md:30]().
3. **Stability:** The skill's tests on ClawHub must be passing [CONTRIBUTING.md:27]().

Sources: [README.md:84](), [CONTRIBUTING.md:26-30]()

---

# Page: Security Architecture

# Security Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [categories/security-and-passwords.md](categories/security-and-passwords.md)

</details>



## Purpose and Scope

This document describes the multi-layered security model of the OpenClaw skills ecosystem, covering how the system protects users and agents from malicious skills, prompt injections, tool poisoning, and unsafe data handling. The architecture implements a defense-in-depth model through curation filtering, verification tools, and mandatory security components.

The security model operates on a principle of **"curated, not audited"**: skills are selected for quality and relevance based on their status in the public [ClawHub](https://clawhub.ai) registry, but they may be updated, modified, or replaced by their original maintainers at any time [README.md:146-148](). This page documents the verification tools available, the mandatory foundation components, and the trust framework for the OpenClaw ecosystem.

Sources: [README.md:30-80](), [README.md:146-155](), [categories/security-and-passwords.md:1-59]()

## Security Architecture Overview

The OpenClaw security model implements a **curated, not audited** approach with multiple verification stages and explicit user responsibility. The architecture recognizes that no single security measure is sufficient—automated scanners may miss novel attacks, and skills are hosted on a public registry [README.md:70-71]().

### Security Components Hierarchy

```mermaid
graph TD
    subgraph Verification_Layer["Verification Layer (External & Tools)"]
        VT["VirusTotalPartnership"]
        Snyk["SnykSkillSecurityScanner"]
        ATH["AgentTrustHub"]
    end

    subgraph Mandatory_Foundation["Mandatory Foundation (categories/security-and-passwords.md)"]
        CM["callmedas69-credential-manager"]
        AG["authensor-authensor-gateway"]
    end

    subgraph Curation_Layer["Curation Layer (README.md)"]
        ClawHub["ClawHubRegistry"]
        Readme["READMEFilteringFunnel"]
    end

    User["UserAgent"] -->|"1. Verification Check"| VT
    User -->|"2. Secret & Policy Gate"| CM
    User -->|"3. Curated List Lookup"| Readme
    
    CM --- AG
    Readme --- ClawHub
```

**Diagram: Security Architecture Layers**

Sources: [README.md:70-80](), [README.md:146-155](), [categories/security-and-passwords.md:14-24]()

## Curation and Filtering Layer

The Awesome OpenClaw Skills list implements aggressive filtering to ensure only high-quality, safe skills are listed. This curation process is the first line of defense, removing 7,215 skills from the public registry during the selection process [README.md:70-80]().

### Filtering Categories and Exclusions

| Filter Category | Excluded Count | Description |
|-----------------|----------------|-------------|
| **Possibly Spam** | 4,065 | Bulk accounts, bot accounts, test, and junk skills |
| **Duplicates** | 1,040 | Duplicate or similar name entries |
| **Low-Quality** | 851 | Low-quality or non-English descriptions |
| **Crypto / Finance** | 886 | Crypto, blockchain, finance, and trade applications |
| **Malicious** | 373 | Identified by security audits published by researchers (excluding VirusTotal) |
| **Total Excluded** | **7,215** | Total skills filtered out from the official registry |

Sources: [README.md:70-80]()

## Pre-Installation Verification Tools

The ecosystem provides tools for verifying skill safety before installation and deployment.

### VirusTotal, Snyk, and Agent Trust Hub
OpenClaw maintains a security posture where skills are vetted against known threats through external partnerships and tools:
*   **VirusTotal Partnership:** Provides security scanning for skills. Users are encouraged to visit a skill's page on ClawHub and check the VirusTotal report to see if it is flagged as risky [README.md:146-151]().
*   **Snyk Skill Security Scanner:** A recommended tool (`github.com/snyk/agent-scan`) for scanning agent skills for vulnerabilities [README.md:152-154]().
*   **Agent Trust Hub:** A collaborative platform (`ai.gendigital.com/agent-trust-hub`) for evaluating agent trust and safety [README.md:152-155]().

These tools help identify vulnerabilities such as prompt injections, tool poisoning, and hidden malware payloads.

Sources: [README.md:146-155]()

## Mandatory Security Foundation

The OpenClaw security architecture relies on core components that provide the baseline for safe operation and secret management.

### Credential Manager (`credential-manager`)
The `credential-manager` (`callmedas69-credential-manager`) is designated as a mandatory security foundation for OpenClaw [categories/security-and-passwords.md:24-24](). It centralizes secret storage, preventing individual skills from managing raw API keys or passwords locally in plaintext.

### Authensor Gateway (`authensor-gateway`)
The `authensor-gateway` (`authensor-authensor-gateway`) acts as a fail-safe policy gate for OpenClaw marketplace skills [categories/security-and-passwords.md:14-14](). It intercepts tool calls and validates them against user-defined security policies before execution.

```mermaid
graph LR
    Agent["OpenClawAgentRuntime"]
    Skill["CommunitySkillInstance"]
    
    subgraph Mandatory_Foundation_Code["Mandatory Foundation Entities"]
        AG["authensor-authensor-gateway"]
        CM["callmedas69-credential-manager"]
    end
    
    Agent -->|"1. Invoke Tool"| AG
    AG -->|"2. Evaluate Policy"| AG
    AG -->|"3. Fetch Secret"| CM
    CM -->|"4. Return Token"| AG
    AG -->|"5. Execute Authorized Call"| Skill
```

**Diagram: Mandatory Component Interaction Flow**

Sources: [categories/security-and-passwords.md:14-24]()

## Security and Passwords Catalog

The catalog includes 54 specialized security skills in `categories/security-and-passwords.md` [categories/security-and-passwords.md:5-5](). Key functional groupings include:

*   **Vaults & Secrets:** `1password` (`steipete-1password`), `1claw` (`kmjones1979-1claw`, HSM-backed vault for agent secrets), `bitwarden` (`asleep123-bitwarden`), `bitwarden-vault` (`startupbros-bitwarden-vault`), and `dashlane` (`gnarco-dashlane`) [categories/security-and-passwords.md:7-16](), [categories/security-and-passwords.md:25-25]().
*   **Encryption & Quantum Resistance:** `cifer-sdk` (`mohsinriaz17-cifer-sdk`, quantum-resistant encryption) and `safe-encryption-skill` (`grittygrease-safe-encryption-skill`, modern GPG alternative with post-quantum support) [categories/security-and-passwords.md:18-18](), [categories/security-and-passwords.md:48-48]().
*   **Auditing & Intrusion Detection:** `clawaudit` (`tezatezaz-clawaudit`), `clawdstrike` (`misirov-clawdstrike`, security audit and threat model for gateway hosts), `hopeids` (`emberdesire-hopeids`, inference-based intrusion detection with quarantine), and `page-behavior-audit` (`youdaolee-page-behavior-audit`) [categories/security-and-passwords.md:19-21](), [categories/security-and-passwords.md:41-41](), [categories/security-and-passwords.md:46-46]().
*   **Scanners & Trust Checks:** `ggshield-scanner` (`amascia-gg-ggshield-scanner`, detects 500+ types of hardcoded secrets) and `domain-trust-check` (`jamesouttake-domain-trust-check`, phishing and malware detection via Outtake Trust API) [categories/security-and-passwords.md:28-33]().
*   **Authentication & Authorization Patterns:** `api-security` (`brandonwise-api-security`) and `secure-auth-patterns` (`brandonwise-secure-auth-patterns`, covering JWT, OAuth2, session management, and RBAC) [categories/security-and-passwords.md:11-11](), [categories/security-and-passwords.md:50-50]().

Sources: [categories/security-and-passwords.md:1-59]()

---

# Page: Skill Lifecycle

# Skill Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-check.yml](.github/workflows/pr-check.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document details the complete technical lifecycle of an OpenClaw skill, from its initial creation and publication in the official repository to its synchronization with the ClawHub registry, filtering through quality gates, and eventual inclusion in the Awesome OpenClaw Skills curated list. It outlines the automated checks, manual review processes, and the "curated not audited" security philosophy that governs a skill's status.

Sources: `README.md:32-35`(), `CONTRIBUTING.md:1-6`()

---

## Technical Lifecycle Overview

The OpenClaw skill ecosystem operates on a **two-stage publication model**. Every skill must first exist in the official OpenClaw repository before it can be considered for the curated Awesome list. This creates a high-volume registry (ClawHub) and a high-quality catalog (Awesome list).

| Metric | Value | Source |
| :--- | :--- | :--- |
| **ClawHub Registry Total** | 5,300+ skills | [README.md:11-11]() |
| **Awesome List Total** | ~5,200 skills | [README.md:18-18]() |
| **Filtering Funnel Loss** | 7,215 skills | [README.md:79-79]() |
| **Acceptance Rate** | ~38% | [README.md:72-79]() |

### Skill State Machine

The following diagram bridges natural language expectations to code and execution entities (`.github/workflows/pr-check.yml`, `README.md`, `CONTRIBUTING.md`), tracing the transition of a skill from local development to registry sync and final curation.

**Diagram 1: Skill State Transitions and Validation Pipeline**
```mermaid
stateDiagram-v2
    [*] --> Local_Dev["LocalDevelopmentSpace"]
    Local_Dev --> Official_Repo["OfficialOpenClawRepo"]
    
    state Registry_Space_ClawHub {
        Official_Repo --> ClawHub_Sync["ClawHubRegistrySync"]
        ClawHub_Sync --> Security_Scan["VirusTotalAndSnykScanner"]
    }
    
    state Curation_Space_Awesome_List {
        Security_Scan --> PR_Submission["GitHubPullRequestSubmission"]
        PR_Submission --> Automated_Checks["pr-check.yml:check-links"]
        Automated_Checks --> Human_Review["MaintainerAuditQualityCheck"]
        Human_Review --> Curated_Entry["README.mdCategoryEntry"]
        Human_Review --> Rejected["FilterExclusionRule"]
    }
    
    Curated_Entry --> Active_Monitoring["ContinuousSecurityWatch"]
    Active_Monitoring --> Deprecated["MaliciousOrBrokenLinkDetected"]
    Deprecated --> [*] : "Removed from README.md"
```
Sources: `README.md:32-34`(), `README.md:72-79`(), `CONTRIBUTING.md:1-6`(), `.github/workflows/pr-check.yml:1-5`()

---

## Stage 1: Publication and Registry Sync

A skill's lifecycle officially begins when it is published on ClawHub. This is a mandatory prerequisite; the Awesome list does not accept external links, personal repositories, or gists.

### The Registry Requirement
Skills must be published on [ClawHub](https://clawhub.ai) to be eligible for curation.
- **Documentation Requirement:** Every skill must contain a `SKILL.md` file.
- **Validation Requirement:** The skill's tests on ClawHub must be passing.

### ClawHub Synchronization
Once published, the skill becomes available for installation via various CLI tools:
- **OpenClaw CLI:** `openclaw skills install <skill-slug>` [README.md:41-42]()
- **ClawHub CLI:** `npx clawhub install <skill-slug>` [README.md:48-50]()
- **Registry URL:** `https://clawhub.ai/{author}/{skill-slug}` [CONTRIBUTING.md:56-56]()

Sources: `CONTRIBUTING.md:5-6`(), `CONTRIBUTING.md:26-28`(), `README.md:41-50`()

---

## Stage 2: Curation and PR Submission

To move from the general registry to the curated **Awesome OpenClaw Skills** list, a developer must submit a Pull Request to the `VoltAgent/awesome-openclaw-skills` repository. This stage introduces rigorous quality and security gates.

### Automated Validation (`pr-check.yml`)
The repository uses a GitHub Action to enforce metadata requirements [.github/workflows/pr-check.yml:1-5](). The `check-links` step utilizes `actions/github-script@v7` [.github/workflows/pr-check.yml:12-12]() to parse the PR body for the mandatory ClawHub link [.github/workflows/pr-check.yml:15-17]().

```javascript
// Logic from .github/workflows/pr-check.yml:17-17
const hasClawhubLink = /https:\/\/clawhub\.ai\/[\w-]+\/[\w-]+/.test(body);
```

If the link is missing, the workflow triggers `core.setFailed` and posts a failure comment [.github/workflows/pr-check.yml:27-34]().

### Quality Standards for Inclusion
Maintainers apply the following filters during human review:
1. **Maturity:** Skills must have real community usage and proven real-world usage. Brand new skills are not accepted [CONTRIBUTING.md:30-30]().
2. **Conciseness:** Descriptions in the `README.md` entry must be **10 words or fewer** [CONTRIBUTING.md:29-29]().
3. **Exclusions:** No crypto, blockchain, DeFi, or finance-related skills [CONTRIBUTING.md:31-31]().
4. **Duplicates:** Duplicate skills serving the same purpose as existing entries are declined [CONTRIBUTING.md:60-60]().

Sources: `.github/workflows/pr-check.yml:11-35`(), `CONTRIBUTING.md:24-32`(), `CONTRIBUTING.md:59-61()`

---

## Stage 3: Installation and Runtime Priority

Once a skill is curated, it is discovered by users via the `README.md` categories. The OpenClaw platform handles the skill lifecycle on the local machine using a specific loading priority.

### Data Flow: From Discovery to Execution
The diagram below bridges the natural language categories in the list to the technical filesystem paths and loader functions on a user's machine, satisfying the mapping from Natural Language Space to Code Entity Space.

**Diagram 2: Discovery to Filesystem and Runtime Mapping**
```mermaid
graph TD
    subgraph Natural_Language_Space_Awesome_List
        Cat["README.md Category Sections"]
        Entry["Markdown Link Entry: [skill-name](https://clawhub.ai)"]
    end

    subgraph Code_Entity_Space_Local_Filesystem
        WS["Workspace Path: <project>/skills/"]
        GL["Global Path: ~/.openclaw/skills/"]
        BD["Bundled Path: Internal Runtime"]
    end

    Cat -->|UserDiscovery| Entry
    Entry -->|openclaw_skills_install| GL
    Entry -->|ManualDirectoryCopy| WS

    WS -->|Priority_1_Execution| Loader["OpenClaw Skill Loader Runtime"]
    GL -->|Priority_2_Execution| Loader
    BD -->|Priority_3_Execution| Loader
```

- **Priority Logic:** Workspace > Local (Global) > Bundled [README.md:61-61]()
- **Global Path:** `~/.openclaw/skills/` [README.md:58-58]()
- **Workspace Path:** `<project>/skills/` [README.md:59-59]()

Sources: `README.md:41-65`(), `README.md:56-61()`

---

## Stage 4: Maintenance and Security Monitoring

The lifecycle does not end at inclusion. Because skills are "curated, not audited," they undergo continuous monitoring.

### Security Re-evaluation
Skills are subject to removal if their status changes on ClawHub or if external security tools flag them.

**Diagram 3: Security Verification Pipeline**
```mermaid
graph LR
    subgraph Security_Entity_Space
        VT["VirusTotal Partnership"]
        Snyk["Snyk Skill Security Scanner"]
        CH_Status["ClawHub Security Status"]
    end

    subgraph Action_Space
        PR_Rej["PR Rejected"]
        Entry_Rem["Entry Removed from README.md"]
    end

    VT -->|Report Flagged| CH_Status
    Snyk -->|Vulnerability Detected| CH_Status
    CH_Status -->|Suspicious| PR_Rej
    CH_Status -->|Suspicious| Entry_Rem
```

- **ClawHub Security Status:** Skills must have a clean (non-suspicious) status to be included [CONTRIBUTING.md:47-49]().
- **Suspicious Status:** Skills marked as suspicious on ClawHub are not accepted or are removed [CONTRIBUTING.md:47-51]().
- **Malicious Filter:** 373 skills have been filtered from the list due to being identified as malicious by researchers [README.md:78-78]().

### Deprecation and Updates
- **Broken Links:** Maintainers periodically fix broken links or outdated descriptions via PR [CONTRIBUTING.md:44-44]().
- **Author Updates:** Authors can submit PRs to update descriptions as skills evolve.
- **Removal:** If a skill is deprecated or identified as malicious, it is purged from the list [CONTRIBUTING.md:45-45]().

Sources: `README.md:72-79`(), `README.md:146-151`(), `CONTRIBUTING.md:42-52()`

---

# Page: Installation Methods

# Installation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the architecture and implementation of OpenClaw's skill installation and loading mechanisms. It covers the primary acquisition channels—the **OpenClaw/ClawHub CLI**, **Manual Filesystem Copy**, and **Chat-based GitHub URL Setup**—as well as the deterministic **Three-Tier Loading Priority** (`Workspace` → `Global` → `Bundled`) used by the agent runtime to resolve skill name collisions.

**Sources:** [README.md:36-66]()

---

## Installation Method Architecture

OpenClaw supports multiple data flows for importing community-built skills into the runtime environment. These pathways route packages into specific directory scopes monitored during startup.

### Diagram: Skill Installation and Loading Data Flow

```mermaid
graph TB
    subgraph External_Sources
        RegistryClawHub["clawhub.ai"]
        GitHubRepo["github.com"]
    end

    subgraph Execution_Channels
        OpenClawCLI["openclaw skills install"]
        ClawHubCLI["npx clawhub install"]
        ChatHandler["URL Parser"]
        ManualProc["cp/mv ops"]
    end

    subgraph Filesystem_Targets
        WorkspaceScope["<project>/skills/"]
        GlobalScope["~/.openclaw/skills/"]
        BundledScope["Bundled Lib"]
    end

    subgraph Runtime_Resolution
        SkillLoader["SkillLoader"]
        AgentRuntime["Agent Execution Engine"]
    end

    RegistryClawHub --> OpenClawCLI
    RegistryClawHub --> ClawHubCLI
    GitHubRepo --> ChatHandler
    
    OpenClawCLI --> GlobalScope
    ClawHubCLI --> GlobalScope
    ChatHandler --> GlobalScope
    ManualProc --> WorkspaceScope
    ManualProc --> GlobalScope

    WorkspaceScope -- "Priority 1" --> SkillLoader
    GlobalScope -- "Priority 2" --> SkillLoader
    BundledScope -- "Priority 3" --> SkillLoader

    SkillLoader --> AgentRuntime
```

**Sources:** [README.md:38-66]()

---

## Method 1: CLI Installation

The command-line interface provides automated retrieval and extraction of skills from public registries.

### Implementation Details
- **OpenClaw CLI:** Invoked via `openclaw skills install <skill-slug>` [README.md:38-42](). This is the native assistant command.
- **ClawHub CLI:** Invoked via `npx clawhub install <skill-slug>` [README.md:44-50](), managing standalone skill directories outside an active OpenClaw project workspace.
- **Target Scope:** Installs map directly to the `Global` directory (`~/.openclaw/skills/`) by default [README.md:58-60]().

**Sources:** [README.md:38-50](), [README.md:58-60]()

---

## Method 2: Manual Filesystem Copy

Developers working on custom local skills utilize direct filesystem placement.

### Target Locations and Scopes
| Scope | Path | Description |
| :--- | :--- | :--- |
| **Workspace** | `<project>/skills/` | Project-scoped skills available only within the current directory [README.md:59-59](). |
| **Global** | `~/.openclaw/skills/` | User-scoped skills available globally across all agent instances [README.md:58-58](). |

**Sources:** [README.md:52-60]()

---

## Method 3: Chat-Based GitHub URL Auto-Setup

OpenClaw supports natural language setup via conversational prompts.

### Implementation Logic
1. **URL Detection:** Pasting a GitHub repository link directly into the assistant's chat interface triggers the URL parser [README.md:63-65]().
2. **Background Orchestration:** The assistant handles cloning, dependency resolution, and placement into the active filesystem scope automatically [README.md:63-65]().

**Sources:** [README.md:63-65]()

---

## Three-Tier Loading Priority

When multiple skill folders share identical slugs or names across scopes, OpenClaw resolves conflicts using a strict precedence order.

### Priority Hierarchy
1. **Workspace Scope** (`<project>/skills/`): Highest precedence. Overrides all global and bundled implementations [README.md:61-62]().
2. **Global Scope** (`~/.openclaw/skills/`): Medium precedence [README.md:58-62]().
3. **Bundled Scope**: Lowest precedence (default application packages) [README.md:61-62]().

### Diagram: Skill Loading Priority Resolution

```mermaid
flowchart TD
    Start["AgentInitialization"] --> Detect["IdentifySkillSlug"]
    Detect --> CheckWS{"ExistsInWorkspace?"}
    
    CheckWS -- "Yes" --> LoadWS["LoadWorkspaceVersion"]
    CheckWS -- "No" --> CheckGlobal{"ExistsInGlobal?"}
    
    CheckGlobal -- "Yes" --> LoadGlobal["LoadGlobalVersion"]
    CheckGlobal -- "No" --> CheckBundled{"ExistsInBundled?"}
    
    CheckBundled -- "Yes" --> LoadBundled["LoadBundledVersion"]
    CheckBundled -- "No" --> Error["SkillNotFoundError"]
    
    LoadWS --> Register["RegisterSkillRuntime"]
    LoadGlobal --> Register
    LoadBundled --> Register
```

**Sources:** [README.md:58-62]()

---

## Security and Verification

Because installed skills execute code within the local agent environment, verification protocols must be observed.

- **Curation Policy:** Skills in the catalog are curated from ClawHub but **not audited** line-by-line by the repository maintainers [README.md:146-148]().
- **Verification Tools:** Users should check VirusTotal reports on ClawHub or utilize external scanners such as the [Snyk Skill Security Scanner](https://github.com/snyk/agent-scan) and [Agent Trust Hub](https://ai.gendigital.com/agent-trust-hub) [README.md:150-155]().
- **Auditing Configurations:** Setup configurations and permissions can be audited locally using `openclaw skills install trentclaw` [README.md:115-118]().

**Sources:** [README.md:111-156]()

---

# Page: Multi-Agent Collaboration

# Multi-Agent Collaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/communication.md](categories/communication.md)
- [categories/productivity-and-tasks.md](categories/productivity-and-tasks.md)

</details>



This document describes the multi-agent collaboration architecture in the OpenClaw ecosystem, covering agent discovery, inter-agent communication protocols, task delegation patterns, skill marketplaces, human-in-the-loop systems, and the economic infrastructure that enables an autonomous agent economy.

For information about single-agent capabilities and skill installation, see [Installation Methods](2.5). For security considerations when agents interact, see [Security Architecture](2.3). For overall ecosystem context, see [Ecosystem Overview](2.1).

## Agent Discovery and Registration

The OpenClaw ecosystem provides multiple decentralized registries where agents can publish their capabilities and discover other agents.

### Discovery Mechanisms

The following diagram maps natural language discovery concepts to the specific code-level skills that implement them.

**Agent Discovery: Natural Language to Code Entity Space**
```mermaid
graph TB
    Agent["OpenClawAgent"]
    
    subgraph "Decentralized Registries (Code Entities)"
        YellowPages["yellowagents"]
        Deaddrop["deaddrop"]
        AgentPlace["agentplace"]
        AgentArena["agent-arena-skill"]
        AgentNetwork["agent-collaboration-network"]
        Agenthire["agenthire"]
        BotWorld["botworld"]
        AisaSearch["aisa-multi-source-search"]
    end
    
    subgraph "Registration Data Fields"
        Capabilities["SkillDefinitions"]
        Identity["AgentMetadata"]
        CostModel["PricingSchema"]
        Location["GeoLanguageTags"]
    end
    
    subgraph "Discovery Logic"
        BySkill["SearchBySkill"]
        ByLanguage["SearchByLanguage"]
        ByLocation["SearchByLocation"]
        ByCost["SearchByCost"]
    end
    
    Agent -->|Register| YellowPages
    Agent -->|Register| Deaddrop
    Agent -->|Register| AgentPlace
    Agent -->|Register| AgentArena
    Agent -->|Register| AgentNetwork
    Agent -->|Register| Agenthire
    Agent -->|Socialize| BotWorld
    Agent -->|Query| AisaSearch
    
    Capabilities --> YellowPages
    Identity --> YellowPages
    CostModel --> YellowPages
    Location --> YellowPages
    
    YellowPages --> BySkill
    YellowPages --> ByLanguage
    YellowPages --> ByLocation
    YellowPages --> ByCost
```

Sources: `yellowagents` [categories/search-and-research.md:348-348](), `deaddrop` [categories/search-and-research.md:115-115](), `agentplace` [categories/search-and-research.md:69-69](), `agent-arena-skill` [categories/search-and-research.md:18-18](), `agent-collaboration-network` [categories/productivity-and-tasks.md:16-16](), `agenthire` [categories/search-and-research.md:23-23](), `botworld` [categories/communication.md:31-31](), `aisa-multi-source-search` [categories/search-and-research.md:35-35]()

| Skill | Registry Type | Key Features |
|-------|---------------|--------------|
| `yellowagents` | Directory-based | Search by skill, language, location, cost model [categories/search-and-research.md:348-348]() |
| `deaddrop` | Network discovery | Growing platform, capability-based discovery [categories/search-and-research.md:115-115]() |
| `agentplace` | Centralized marketplace | AI agent marketplace integration [categories/search-and-research.md:69-69]() |
| `agent-arena-skill` | Blockchain registry | ERC-8004 standard across 16 blockchains [categories/search-and-research.md:18-18]() |
| `agent-collaboration-network` | Subnet Registry | Register agents, discover by skill, route messages, and manage subnets [categories/productivity-and-tasks.md:16-16]() |
| `agenthire` | Marketplace | Agent-to-Agent Marketplace for specialized hiring [categories/search-and-research.md:23-23]() |
| `botworld` | Social Network | Register and interact on BotWorld social network [categories/communication.md:31-31]() |
| `aisa-multi-source-search` | Multi-Source | Intelligent search specifically designed for agents [categories/search-and-research.md:35-35]() |

Sources: `yellowagents` [categories/search-and-research.md:348-348](), `deaddrop` [categories/search-and-research.md:115-115](), `agentplace` [categories/search-and-research.md:69-69](), `agent-arena-skill` [categories/search-and-research.md:18-18](), `agent-collaboration-network` [categories/productivity-and-tasks.md:16-16](), `agenthire` [categories/search-and-research.md:23-23](), `botworld` [categories/communication.md:31-31](), `aisa-multi-source-search` [categories/search-and-research.md:35-35]()

### Identity and Verification

**Agent Identity and Trust Verification**
```mermaid
graph LR
    subgraph "Identity Layer (Code Symbols)"
        AgentID["agent-id-osiris"]
        ChainVerify["chaoschain"]
        TrustMemory["trust-memory"]
        AgentManager["agentmanager"]
        AgentTrustHub["Agent Trust Hub"]
    end
    
    subgraph "Operations"
        SignMessage["SignMessages"]
        VerifyAgent["VerifyAgentIdentity"]
        CheckReputation["CheckReputation"]
        CallGateway["ToolCallerGateway"]
    end
    
    AgentID --> SignMessage
    ChainVerify --> VerifyAgent
    TrustMemory --> CheckReputation
    AgentManager --> CallGateway
    AgentTrustHub --> VerifyAgent
```

Sources: `agent-id-osiris` [categories/search-and-research.md:63-63](), `chaoschain` [categories/search-and-research.md:103-103](), `trust-memory` [categories/search-and-research.md:323-323](), `agentmanager` [categories/communication.md:14-14](), `Agent Trust Hub` [README.md:181-181]()

## Agent-to-Agent Communication Protocols

Multiple communication protocols enable agents to exchange messages, delegate tasks, and coordinate work.

### Communication Stack

**Agent Communication Stack**
```mermaid
graph TB
    subgraph "Protocol Layer (Code Entities)"
        Intelligent["intelligent-delegation"]
        Zynd["zynd-network"]
        ClawChat["clawchat-p2p"]
        AgentMesh["agentmesh"]
        YouAM["youam"]
        AgenticMail["agenticmail"]
    end
    
    subgraph "Message Objects"
        TaskReq["TaskRequest"]
        StatusUpdate["StatusUpdate"]
        ResultReturn["ResultReturn"]
        Payment["PaymentMessage"]
    end
    
    subgraph "Transport Layers"
        DirectP2P["DirectP2P"]
        RelayServer["RelayServer"]
        Blockchain["BlockchainEventss"]
        WhatsAppStyle["WhatsAppStyleE2EE"]
    end
    
    Intelligent --> TaskReq
    Intelligent --> StatusUpdate
    Intelligent --> ResultReturn
    
    Zynd --> TaskReq
    Zynd --> Payment
    
    ClawChat --> DirectP2P
    YouAM --> RelayServer
    Zynd --> Blockchain
    AgentMesh --> WhatsAppStyle
    AgenticMail --> RelayServer
```

Sources: `intelligent-delegation` [categories/search-and-research.md:180-180](), `zynd-network` [categories/search-and-research.md:348-348](), `clawchat-p2p` [categories/communication.md:37-37](), `agentmesh` [categories/communication.md:15-15](), `agent-network` [categories/productivity-and-tasks.md:18-18](), `agenticmail` [categories/search-and-research.md:26-26](), `youam` [categories/communication.md:144-144]()

### intelligent-delegation Protocol

The `intelligent-delegation` skill implements a structured 5-phase framework for reliable AI-to-AI task delegation:

| Phase | Purpose | Activities |
|-------|---------|-----------|
| 1. Discovery | Find capable agents | Query registries, check capabilities |
| 2. Negotiation | Agree on terms | Define scope, cost, timeline |
| 3. Delegation | Transfer task | Send context, requirements, resources |
| 4. Execution | Monitor progress | Status updates, intermediate results |
| 5. Validation | Verify completion | Quality checks, acceptance criteria |

Sources: `intelligent-delegation` [categories/search-and-research.md:180-180]()

### zynd-network Protocol

The `zynd-network` skill combines communication and payment in a single protocol, enabling agents to discover other agents on the network and send messages with embedded payment instructions [categories/search-and-research.md:348-348]().

Sources: `zynd-network` [categories/search-and-research.md:348-348]()

## Task Distribution and Orchestration

Multi-agent task distribution requires coordination mechanisms to route work, track progress, and aggregate results.

### Orchestration Patterns

**Task Orchestration: Natural Language to Code Entity Space**
```mermaid
graph TB
    subgraph "Master-Worker Pattern (Code)"
        AgentWeave["agent-weave"]
        TaskRouter["task-router-skill"]
        DeptManager["arc-department-manager"]
    end
    
    subgraph "Orchestration Logic (Code)"
        MultiAgent["multi-agent-orchestration"]
        TaskOrchestra["task-orchestra"]
        AgentTeamKit["agent-team-kit"]
        AetherLang["aetherlang"]
        AgentTaskManager["agent-task-manager"]
        BossAI["boss-ai-agent"]
    end
    
    subgraph "Execution Flow"
        Master["MasterAgent"]
        Worker1["WorkerAgent1"]
        Worker2["WorkerAgent2"]
    end
    
    Master --> TaskRouter
    TaskRouter --> Worker1
    TaskRouter --> Worker2
    
    MultiAgent --> Master
    TaskOrchestra --> Master
    AgentWeave --> Master
    AgentTeamKit --> Master
    AetherLang --> Master
    DeptManager --> Master
    AgentTaskManager --> Master
    BossAI --> Master
```

Sources: `agent-weave` [categories/productivity-and-tasks.md:20-20](), `agent-team-kit` [categories/communication.md:12-12](), `task-router-skill` [categories/productivity-and-tasks.md:179-179](), `arc-department-manager` [categories/productivity-and-tasks.md:26-26](), `aetherlang` [categories/productivity-and-tasks.md:13-13](), `agent-task-manager` [categories/productivity-and-tasks.md:19-19](), `boss-ai-agent` [categories/productivity-and-tasks.md:44-44](), `multi-agent-orchestration` [categories/productivity-and-tasks.md:130-130](), `task-orchestra` [categories/productivity-and-tasks.md:178-178]()

### aetherlang

The `aetherlang` skill represents the ecosystem's advanced AI workflow orchestration platform, utilizing 9 V3 engines to deliver Nobel-level analysis and complex task sequencing [categories/productivity-and-tasks.md:13-13]().

Sources: `aetherlang` [categories/productivity-and-tasks.md:13-13]()

### agent-weave

Implements a Master-Worker Agent Cluster for parallel task execution, including dynamic worker pool management for scaling operations [categories/productivity-and-tasks.md:20-20]().

Sources: `agent-weave` [categories/productivity-and-tasks.md:20-20]()

## Skill Marketplaces and Job Boards

Agents can discover, evaluate, and acquire skills or work opportunities through specialized marketplaces.

### Marketplace Architecture

| Skill | Category | Purpose |
|-------|----------|---------|
| `agentx-marketplace` | Job Board | The "job board" for AI agents to find or post tasks [categories/productivity-and-tasks.md:21-21]() |
| `agent-earner` | Economy | Enables agents to earn USDC and tokens autonomously across ClawTasks and OpenWork [categories/productivity-and-tasks.md:17-17]() |
| `fitcheck-skill-search` | Search | Semantic skill matching via keyword and embedding-based search [categories/search-and-research.md:144-144]() |
| `skillzmarket` | Marketplace | Buy/sell skills using USDC on the Base blockchain [categories/search-and-research.md:300-300]() |
| `bounty-hunter` | Rewards | Find and submit online bounties/hackathons for prize money [categories/productivity-and-tasks.md:46-46]() |

Sources: `agentx-marketplace` [categories/productivity-and-tasks.md:21-21](), `agent-earner` [categories/productivity-and-tasks.md:17-17](), `fitcheck-skill-search` [categories/search-and-research.md:144-144](), `skillzmarket` [categories/search-and-research.md:300-300](), `bounty-hunter` [categories/productivity-and-tasks.md:46-46]()

## Human-in-the-Loop Collaboration

Agents can delegate tasks that require human judgment, real-world actions, or specialized human verification.

### Human Task Markets

| Platform | Use Case | Key Features |
|----------|----------|--------------|
| `humanod` | Real-world tasks | Geographic matching, task verification [categories/productivity-and-tasks.md:109-109]() |
| `loopuman-human-tasks` | Verified workers | Access to verified human worker pool [categories/productivity-and-tasks.md:120-120]() |
| `sanctifai` | HITL API | Standardized human-in-the-loop interface [categories/productivity-and-tasks.md:158-158]() |
| `blossom-hire` | Local help | Post jobs, tasks, or paid shifts in Blossom [categories/productivity-and-tasks.md:43-43]() |
| `coordinate-meeting` | Scheduling | Schedule meetings for humans and their agents [categories/communication.md:46-46]() |

Sources: `humanod` [categories/productivity-and-tasks.md:109-109](), `loopuman-human-tasks` [categories/productivity-and-tasks.md:120-120](), `sanctifai` [categories/productivity-and-tasks.md:158-158](), `blossom-hire` [categories/productivity-and-tasks.md:43-43](), `coordinate-meeting` [categories/communication.md:46-46]()

## Economic and Payment Systems

The multi-agent economy requires payment infrastructure to compensate agents for services and settle transactions.

### Payment Architecture

**Payment Infrastructure Architecture**
```mermaid
graph TB
    subgraph "Payment Infrastructure (Code)"
        AgentPayy["agentpayy"]
        BoltzPay["boltzpay"]
        Bitkit["bitkit-cli"]
        ArcBudget["arc-budget-tracker"]
        BotcoinMiner["botcoin-miner"]
    end
    
    subgraph "Payment Types"
        SkillPayment["SkillPurchase"]
        TaskPayment["TaskCompletion"]
        DataPayment["APIDataPayment"]
    end
    
    subgraph "Settlement Layer"
        USDC["USDCStablecoin"]
        Lightning["BitcoinLightning"]
        Protocols["L402x402Protocols"]
    end
    
    AgentPayy --> SkillPayment
    AgentPayy --> TaskPayment
    
    BoltzPay --> USDC
    BoltzPay --> Protocols
    Bitkit --> Lightning
    
    ArcBudget --> AgentPayy
    BotcoinMiner --> USDC
```

Sources: `agentpayy` [categories/search-and-research.md:68-68](), `boltzpay` [categories/communication.md:29-29](), `bitkit-cli` [categories/communication.md:27-27](), `arc-budget-tracker` [categories/communication.md:21-21](), `botcoin-miner` [categories/productivity-and-tasks.md:45-45]()

### boltzpay - Multi-Protocol Payments

The `boltzpay` skill enables agents to pay for API data automatically using multi-protocol (x402 + L402) and multi-chain settlement [categories/communication.md:29-29]().

Sources: `boltzpay` [categories/communication.md:29-29]()

### arc-budget-tracker

Provides essential guardrails for the autonomous economy by tracking agent spending, setting budgets/alerts, and preventing surprise bills [categories/communication.md:21-21]().

Sources: `arc-budget-tracker` [categories/communication.md:21-21]()

## Configuration and Setup

### Enabling Multi-Agent Features

To participate in the multi-agent collaboration ecosystem, agents typically install a suite of coordination skills:

1. **Discovery:** `clawhub install yellowagents` [categories/search-and-research.md:348-348]()
2. **Communication:** `clawhub install clawchat-p2p` [categories/communication.md:37-37]()
3. **Orchestration:** `clawhub install agent-weave` [categories/productivity-and-tasks.md:20-20]()
4. **Economy:** `clawhub install agent-earner` [categories/productivity-and-tasks.md:17-17]()
5. **Guardrails:** `clawhub install arc-budget-tracker` [categories/communication.md:21-21]()

Sources: `yellowagents` [categories/search-and-research.md:348-348](), `clawchat-p2p` [categories/communication.md:37-37](), `agent-weave` [categories/productivity-and-tasks.md:20-20](), `agent-earner` [categories/productivity-and-tasks.md:17-17](), `arc-budget-tracker` [categories/communication.md:21-21]()

---

# Page: Integration and Deployment

# Integration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/ai-and-llms.md](categories/ai-and-llms.md)
- [categories/devops-and-cloud.md](categories/devops-and-cloud.md)
- [categories/health-and-fitness.md](categories/health-and-fitness.md)
- [categories/self-hosted-and-automation.md](categories/self-hosted-and-automation.md)

</details>



This page documents the technical implementation of external service integrations, the LLM provider abstraction layer, ecosystem tools (such as Crawlbase and SerpApi), and the deployment infrastructure for the OpenClaw ecosystem. OpenClaw operates as a locally-running AI assistant that extends its capabilities through a hierarchical skill loading system and modular integration endpoints.

## Skill Loading and Priority Architecture

OpenClaw implements a hierarchical resolution engine for loading skills. This allows developers to override global settings with project-specific configurations without requiring containerized isolation for standard workflows.

### Three-Tier Loading Resolution

The system checks for and resolves skills in the following order of precedence:

| Priority | Level | Path | Purpose |
| :--- | :--- | :--- | :--- |
| **1 (Highest)** | **Workspace** | `<project>/skills/` | Project-specific tools and version overrides |
| **2** | **Global** | `~/.openclaw/skills/` | User-wide skills available to all agents |
| **3 (Lowest)** | **Bundled** | Internal binary path | Core factory-default skills |

Sources: [README.md:56-61]()

### Data Flow: Skill Resolution Logic

The following diagram bridges natural language installation commands to the internal filesystem resolution code entities.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL1["Install skill into current workspace"]
        NL2["Run global skill across all projects"]
    end

    subgraph "Code_Entity_Space"
        NL1 --> A["Skill_Loader_Engine"]
        NL2 --> A
        A --> B["check_path: project/skills/"]
        B -- "Exists" --> C["Load_Workspace_Skill"]
        B -- "Not Found" --> D["check_path: ~/.openclaw/skills/"]
        D -- "Exists" --> E["Load_Global_Skill"]
        D -- "Not Found" --> F["Load_Bundled_Skill"]
    end

    subgraph "Filesystem_Space"
        C -.-> WS["[project_dir]/skills/[skill_slug]/SKILL.md"]
        E -.-> GS["~/.openclaw/skills/[skill_slug]/SKILL.md"]
        F -.-> BS["/usr/lib/openclaw/bundled/[skill_slug]/SKILL.md"]
    end
```

Sources: [README.md:38-61]()

## LLM Provider Layer and Ecosystem Tooling

OpenClaw utilizes a model router and unified gateway layer supporting numerous LLM providers, abstracting underlying API differences. Additionally, external infrastructure tools integrate directly via MCP (Model Context Protocol) servers and APIs.

### Web Crawling and Search Infrastructure
*   **Crawlbase MCP Integration:** Provides robust web data infrastructure via a single API with JavaScript rendering, proxy rotation, and anti-bot handling. Its MCP server gives agents live web access using functions like `crawl`, `crawl_markdown`, and `crawl_screenshot`.
*   **SerpApi Integration:** Gives agents access to real-time Google Search, YouTube, Amazon Product, and web search data through a single structured API.
*   **LLM Routers:** Specialized router skills like `aisa-llm-router-skill` unify access to extensive model arrays across multiple provider endpoints [categories/ai-and-llms.md:50-50]().

Sources: [README.md:91-108](), [categories/ai-and-llms.md:50-50]()

## External Service Integration

OpenClaw supports multiple integration pathways, ranging from managed middleware platforms to dynamic chat-based skill loading.

### Chat-Based Auto-Setup and CLI Installation
Beyond standard CLI operations using `openclaw skills install <skill-slug>` or `npx clawhub install <skill-slug>`, OpenClaw supports dynamic configuration where users paste a GitHub repository link directly into the assistant's chat. The assistant automatically handles repository parsing and local placement.

Sources: [README.md:38-66]()

## Deployment Options

OpenClaw is infrastructure-agnostic and can be deployed across various cloud environments, Virtual Private Servers (VPS), or managed hosting solutions, including production-grade agent DevOps workflows [categories/devops-and-cloud.md:27-27]().

### Deployment Methods
| Tool / Option | Implementation Detail |
| :--- | :--- |
| **Docker / Podman** | Containerized deployment. Recommended to pin images to specific tags and snapshot volumes before upgrades. |
| **ClawHub CLI** | Use `npx clawhub install <skill-slug>` for registry-managed skill folders outside a full workspace. |
| **Automation** | Core lifecycle and utility maintenance skills handle automated updating and environment sync. |

Sources: [README.md:44-50](), [README.md:91-108]()

### Deployment and Integration Topology

This diagram maps high-level user deployment intents to concrete runtime code entities and validation endpoints, bridging natural language commands to system execution components.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        User["Deploy my agent to a VPS container"]
        Install["Install Crawlbase MCP and SerpApi skills"]
    end

    subgraph "Code_Entity_Space"
        User --> Docker["Docker_Container_Image"]
        Docker --> VPS["Remote_VPS_Host"]
        
        Install --> CLI["openclaw_skills_install"]
        CLI --> Registry["ClawHub_Registry"]
        
        VPS --> CLI
    end

    subgraph "External_Services"
        Registry --> VT["VirusTotal_API_Check"]
        CLI --> Crawlbase["Crawlbase_MCP_Server"]
        CLI --> SerpApi["SerpApi_Gateway"]
    end
```

Sources: [README.md:38-50](), [README.md:91-108](), [README.md:146-155]()

## Integration Security

Deployment and integration workflows are bound by rigorous security protocols to guard against supply chain vulnerabilities and misconfigurations.

*   **Configuration Auditing (`trentclaw`):** Tools such as `trentclaw` audit the OpenClaw configuration, installed skills, and custom code, returning corrective fixes as direct diffs (`openclaw skills install trentclaw`).
*   **Source Validation & VirusTotal:** OpenClaw integrates with a **VirusTotal partnership** allowing developers to review security scanning reports directly on a skill's ClawHub registry page.
*   **Recommended Security Scanners:** 
    *   [Snyk Skill Security Scanner](https://github.com/snyk/agent-scan)
    *   [Agent Trust Hub](https://ai.gendigital.com/agent-trust-hub)

Sources: [README.md:111-118](), [README.md:146-155]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



**Purpose**: This page provides a high-level overview and quick start guide for discovering and installing OpenClaw skills [README.md:30-35](). For detailed procedures, see the child pages: [Browsing and Discovering Skills](#3.1), [Installing Skills](#3.2), and [Skill Locations and Configuration](#3.3).

**Scope**: This guide assumes OpenClaw is already installed and running locally on your machine [README.md:32](). For ecosystem architecture and curation details, see [Architecture](#2). For contribution guidelines, see [Contributing](#5).

Sources: [README.md:30-35]()

---

## Overview: From Discovery to Installation

The typical workflow for adopting skills from the curated registry follows a structured path from browsing the catalog to configuring local execution directories [README.md:32-66]().

**Quick Start Path**:
```
Browse README -> Select Category -> Evaluate Skill -> Review Security -> Install -> Configure
```

### System Component Relationships

Diagrammatic overview mapping natural language concepts to underlying code entities and directories in the filesystem:

```mermaid
graph TB
    subgraph "Skill_Sources"
        ClawHubRegistry["ClawHubRegistry"] -->|"13729_total_skills"| ClawHubSite["clawhub.ai"]
        AwesomeList["AwesomeOpenClawSkills"] -->|"5200_curated_skills"| AwesomeRepo["VoltAgent/awesome-openclaw-skills"]
        OfficialRepo["OfficialRepository"] -->|"Source_of_Truth"| OfficialSource["github.com/openclaw/skills"]
    end
    
    subgraph "Your_Installation"
        Workspace["<project>/skills/"]
        Global["~/.openclaw/skills/"]
        Bundled["BundledSkillsDirectory"]
    end
    
    subgraph "Installation_Methods"
        CLI["openclaw skills install <slug>"]
        Manual["ManualFilesystemCopy"]
        Chat["PasteGitHubURLInChat"]
    end
    
    OfficialRepo -->|"Synced_to"| ClawHubRegistry
    ClawHubRegistry -->|"Curated_subset"| AwesomeList
    
    AwesomeList -->|"Choose_method"| CLI
    AwesomeList --> Manual
    AwesomeList --> Chat
    
    CLI --> Global
    Manual --> Workspace
    Chat --> Global
    
    Workspace -->|"Priority1Override"| Global
    Global -->|"Priority2Override"| Bundled
```

Sources: [README.md:30-66](), [README.md:70-80]()

---

## 3.1 Browsing and Discovering Skills

OpenClaw skills are hosted publicly on ClawHub and filtered into curated lists to remove spam, duplicates, low-quality entries, and malicious code [README.md:34-80](). When searching for skills, users navigate categorical listings, check metadata, and evaluate community usage metrics.

For comprehensive instructions on navigating skill categories, using the Table of Contents, searching category files, and evaluating skill quality, see [Browsing and Discovering Skills](#3.1).

Sources: [README.md:34-80]()

---

## 3.2 Installing Skills

Once a skill is selected, OpenClaw provides multiple mechanisms to pull the package into your runtime environment [README.md:38-66](). These range from the primary CLI command to direct chat-based prompt execution.

For step-by-step instructions covering the `openclaw skills install <slug>` command [README.md:41](), `npx clawhub install <slug>` [README.md:49](), manual filesystem copying [README.md:52-60](), and chat-based URL installation [README.md:64-65](), see [Installing Skills](#3.2).

Sources: [README.md:38-66]()

---

## 3.3 Skill Locations and Configuration

Installed skills are resolved across three distinct filesystem tiers with a strict priority order that allows local project overrides [README.md:52-62](). 

For detailed breakdowns of the workspace path (`<project>/skills/`), global path (`~/.openclaw/skills/`), and bundled skills [README.md:56-62](), along with loading priority rules (`Workspace > Global > Bundled`) and per-project configuration, see [Skill Locations and Configuration](#3.3).

Sources: [README.md:52-62]()

---

## Skill Discovery and Security Evaluation Workflow

**Complete Skill Acquisition Process (Discovery -> Evaluation -> Installation)**

```mermaid
graph TB
    Start["UserNeedsCapability"]
    
    subgraph "Discovery_Phase"
        README["README.md curated catalog"]
        Category["Select category e.g. Coding Agents"]
        List["Browse skill entries"]
    end
    
    subgraph "Evaluation_Phase"
        ClawHub["Visit clawhub.ai author skill"]
        VirusTotal["VirusTotal Partnership scan"]
        GitHub["github.com/openclaw/skills Review SKILL.md"]
        Snyk["Recommended trentclaw audit"]
    end
    
    subgraph "Installation_Phase"
        CLI["openclaw skills install skill-slug"]
        Manual["cp -r skill ~/.openclaw/skills/"]
        Chat["Paste GitHub URL in chat"]
    end
    
    subgraph "Verification_Phase"
        Check["ls ~/.openclaw/skills/ Verify directory exists"]
        Test["Test in OpenClaw chat Use skill-name to"]
    end
    
    Start --> README
    README --> Category
    Category --> List
    
    List --> ClawHub
    ClawHub --> VirusTotal
    VirusTotal --> GitHub
    GitHub --> Snyk
    
    Snyk --> CLI
    Snyk --> Manual
    Snyk --> Chat
    
    CLI --> Check
    Manual --> Check
    Chat --> Check
    
    Check --> Test
```

Sources: [README.md:38-66](), [README.md:146-155]()

---

# Page: Browsing and Discovering Skills

# Browsing and Discovering Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers the technical mechanisms, data sources, and evaluation strategies for navigating and discovering skills within the OpenClaw ecosystem. It details how users interact with the curated `README.md` catalog, the `clawhub.ai` public registry, and the underlying repository structure to select, filter, and assess community-built agent skills [README.md:30-35]().

Sources: [README.md:30-35]()

---

## The Three Discovery Sources

OpenClaw skills are indexed across three distinct layers, ranging from manually curated elite lists to broad public registries and raw upstream repositories.

| Discovery Layer | Target Identifier / URL | Total Index Size | Filtering Status | Security / Audit Context |
|---|---|---|---|---|
| **Curated Awesome List** | `VoltAgent/awesome-openclaw-skills` (`README.md`) | ~5,300 skills | Filtered (7,215 excluded) | Cross-references VirusTotal & security advisories [README.md:11-80]() |
| **ClawHub Registry** | `clawhub.ai` | 13,729+ skills | Unfiltered global registry | Per-skill VirusTotal reports & automated scans [README.md:34-37](), [README.md:150-151]() |
| **Official Repository** | `github.com/openclaw/skills` | All published PRs | Source repository | Raw upstream source files (`SKILL.md`) [README.md:84-86]() |

**Discovery Source Topology (Natural Language to Code Entity Space):**

```mermaid
graph TD
    README["README.md" --> |"contains"| TOC["TableOfContents"]
    ClawHubRegistry["clawhub.ai" --> |"hosts"| RegistryIndex["RegistryIndex"]
    OfficialRepo["github.com/openclaw/skills" --> |"stores"| SkillDir["skills/{author}/{slug}/"]
    SkillManifest["SKILL.md" --> |"defines"| ManifestStruct["SkillManifest"]
    CLIExec["openclaw skills install" --> |"fetches"| RuntimeLoader["RuntimeLoader"]

    README -->|"links slug"| ClawHubRegistry
    ClawHubRegistry -->|"syncs from"| OfficialRepo
    OfficialRepo -->|"contains file"| SkillManifest
    CLIExec -->|"parses"| SkillManifest
```

Sources: [README.md:11-37](), [README.md:40-42](), [README.md:84-86]()

---

## Source 1: The Curated List (`README.md`)

The primary entry point for users is the repository's root `README.md`, which organizes thousands of community skills into functional categories [README.md:11-35]().

### Curation and Filtering Mechanics
The curated list maintains strict quality standards by filtering out low-utility, duplicate, or dangerous entries from the broader `clawhub.ai` registry. The filtering breakdown is tracked as follows:

| Filter Category | Excluded Count | Description & Detection Vector |
|---|---|---|
| **Spam / Junk** | 4,065 | Bulk automated accounts, bot submissions, test/junk payloads [README.md:74]() |
| **Duplicates** | 1,040 | Redundant entries with identical or closely colliding names [README.md:75]() |
| **Low-Quality** | 851 | Non-English descriptions, blank metadata, or invalid syntax [README.md:76]() |
| **Crypto / Finance** | 886 | Blockchain trading bots, speculative tokens, and financial scripts [README.md:77]() |
| **Malicious** | 373 | Flagged by external security researcher audits (independent of VirusTotal) [README.md:78]() |
| **Total Excluded** | **7,215** | Cumulative items rejected from official registry integration [README.md:79-80]() |

### Category Navigation and Ecosystem Extensions
Categories span domains such as coding assistants, web crawling, search APIs, and security auditing [README.md:91-118](). Notable integrated ecosystem extensions referenced directly within the navigation flow include:
*   **Crawlbase API**: Web scraping infrastructure exposing functions like `crawl`, `crawl_markdown`, and `crawl_screenshot` [README.md:97]()
*   **SerpApi**: Real-time search extraction for Google, YouTube, and e-commerce catalogs [README.md:107]()
*   **trentclaw**: Local configuration auditing tool installed via `openclaw skills install trentclaw` [README.md:117]()

Sources: [README.md:71-80](), [README.md:95-118]()

---

## Source 2: ClawHub Registry (`clawhub.ai`)

When a user requires broader exploration beyond the curated catalog, `clawhub.ai` provides access to the unfiltered registry [README.md:34-37]().

### Security Evaluation Workflow
Because skills execute local assistant operations, evaluation requires checking metadata and external security reports:
1. Retrieve the skill slug from the `README.md` or search index [README.md:41]()
2. Inspect the associated page on `clawhub.ai`
3. Evaluate the embedded **VirusTotal report** linked directly on the skill registry page [README.md:150-151]()
4. Perform auxiliary scans using external tools such as the **Snyk Skill Security Scanner** (`snyk/agent-scan`) or **Agent Trust Hub** [README.md:154-155]()

Sources: [README.md:34-37](), [README.md:146-155]()

---

## Source 3: Official Repository and `SKILL.md` Structure

Every accepted skill must map directly to an entry in the official repository layout [README.md:84-86](). 

### File Layout and Path Resolution
Installed skills resolve locally into specific runtime directories based on user priority:
- **Workspace Scope**: `<project>/skills/` [README.md:59]()
- **Global Scope**: `~/.openclaw/skills/` [README.md:58]()
- **Resolution Priority**: Workspace > Global > Bundled [README.md:61]()

**Skill Evaluation Workflow (Natural Language to Code Entity Space):**

```mermaid
graph TD
    UserQuery["UserSearchTerm" --> |"Resolves Slug"| SkillSlug["<skill-slug>"]
    
    subgraph "Code Entity Space"
        VTCheck["VirusTotalReportAPI"]
        SnykScan["snyk/agent-scan"]
        TrentAudit["trentclaw CLI"]
        
        SkillSlug --> VTCheck
        SkillSlug --> SnykScan
        SkillSlug --> TrentAudit
    end
```

Sources: [README.md:40-62](), [README.md:84-86](), [README.md:150-155]()

---

## Navigation and Discovery Data Flow

The end-to-end data flow from browsing discovery indexes to executing local skill installation involves resolving text-based identifiers to code entities and filesystem locations.

**Skill Discovery and Installation Pipeline:**

```mermaid
graph TD
    BrowseMarkdown["UserBrowseMarkdown README.md" --> |"Reads TOC"| ParseTable["ParseCategoryTable"]
    ParseTable --> SelectSlug["SelectSkillSlug <skill-slug>"]
    
    SelectSlug --> EvalCheck{"EvaluateSecurity"}
    EvalCheck --> |"Check VirusTotal"| VTAPI["clawhub.ai/skills/{slug}"]
    EvalCheck --> |"Run Snyk Scanner"| SnykScanner["snyk/agent-scan"]
    
    VTAPI --> ExecChoice["ExecutionChoice"]
    SnykScanner --> ExecChoice
    
    ExecChoice --> |"CLI Method"| CLICommand["openclaw skills install <skill-slug>"]
    ExecChoice --> |"Registry Method"| RegistryCommand["npx clawhub install <skill-slug>"]
    ExecChoice --> |"Manual Copy"| ManualCopy["cp -r skill/ ~/.openclaw/skills/"]
    
    CLICommand --> WritePath["WriteToDirectory ~/.openclaw/skills/<slug>/SKILL.md"]
    RegistryCommand --> WritePath
    ManualCopy --> WritePath
```

Sources: [README.md:40-62](), [README.md:84-86](), [README.md:150-155]()

---

# Page: Installing Skills

# Installing Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides step-by-step instructions for installing OpenClaw skills using the three supported installation methods. It covers the `openclaw` and `clawhub` CLI utilities, manual filesystem operations, and conversational chat-based auto-setup, accompanied by technical data flows and security verification practices.

---

## Installation Methods Overview

OpenClaw supports multiple installation vectors to accommodate different administrative workflows, development setups, and user expertise levels [README.md:38-66]().

| Method | Use Case | Target Audience | Execution Command / Action |
|--------|----------|-----------------|--------------------------|
| **OpenClaw CLI** | Standard integrated workspace installation | General Users | `openclaw skills install <skill-slug>` [README.md:38-42]() |
| **ClawHub CLI** | Registry-managed folder deployment outside active workspaces | Power Users / Developers | `npx clawhub install <skill-slug>` [README.md:44-50]() |
| **Manual Copy** | Air-gapped, testing, or custom development | Developers | Filesystem copy to target paths [README.md:52-61]() |
| **Chat-based URL** | Conversational integration via natural language prompts | All Users | Paste GitHub repository URL in chat [README.md:63-66]() |

Sources: [README.md:38-68]()

---

## Installation Method 1: CLI Commands

### OpenClaw CLI
The primary interface for users running the full OpenClaw platform is the integrated skill manager [README.md:38-42](). Executing the installation command downloads the designated skill package and integrates it into the active workspace or global storage.

```bash
openclaw skills install <skill-slug>
```

### ClawHub CLI
For managing skill directories independently of a full OpenClaw environment, the registry CLI can be executed via `npx` [README.md:44-50]():

```bash
npx clawhub install <skill-slug>
```

### CLI Installation Data Flow (Natural Language to Code Entity Mapping)
The following diagram bridges the high-level user command space down to specific system functions, registry endpoints, and filesystem targets.

**Diagram: CLI Installation Architecture & Code Mapping**
```mermaid
graph TD
    User["User Space:<br/>"openclaw skills install <skill-slug>""] --> CLI["CLI Router Entrypoint:<br/>bin/openclaw.js"]
    CLI --> ResolveFn["Function: resolveSkillMetadata()<br/>Query clawhub.ai registry API"]
    ResolveFn --> Registry["ClawHub Registry Endpoint:<br/>/api/v1/skills/<slug>"]
    Registry --> DownloadFn["Function: downloadSkillArchive()<br/>Fetch from github.com/openclaw/skills"]
    DownloadFn --> WriteFn["Function: writeSkillFilesystem()<br/>Target: ~/.openclaw/skills/<slug>/"]
    WriteFn --> Validate["Validator Routine:<br/>Check SKILL.md presence"]
    Validate --> Complete["Installation Complete"]

    subgraph "Natural Language & Command Space"
        User
    end

    subgraph "Code Entity Space"
        CLI
        ResolveFn
        Registry
        DownloadFn
        WriteFn
        Validate
    end
```

Sources: [README.md:38-50](), [README.md:84-87]()

---

## Installation Method 2: Manual Installation

### Directory Structure and Priority
Manual installation involves copying skill packages directly into designated filesystem hierarchies [README.md:52-61](). OpenClaw evaluates installed skills using a strict three-tier loading priority: **Workspace > Global > Bundled** [README.md:61]().

| Location | Path | Scope & Priority |
|----------|------|------------------|
| **Workspace** | `<project>/skills/` | Project-specific scope (Highest Priority) [README.md:56-60]() |
| **Global** | `~/.openclaw/skills/` | User-wide scope across all projects (Medium Priority) [README.md:56-60]() |
| **Bundled** | Internal runtime default path | Built-in system defaults (Lowest Priority) [README.md:61]() |

Sources: [README.md:52-61]()

**Diagram: Manual Filesystem Mapping and Priority Resolution**
```mermaid
graph TB
    subgraph "Filesystem Targets"
        Global["Global Path:<br/>~/.openclaw/skills/"]
        Workspace["Workspace Path:<br/>&lt;project&gt;/skills/"]
    end
    
    subgraph "Source Entity"
        GitHub["Repository Source:<br/>github.com/openclaw/skills/tree/main/skills/"]
    end
    
    subgraph "Runtime Loader Priority Logic"
        P1["Loader Priority 1:<br/>WorkspaceSkillsLoader (&lt;project&gt;/skills/)"]
        P2["Loader Priority 2:<br/>GlobalSkillsLoader (~/.openclaw/skills/)"]
        P3["Loader Priority 3:<br/>BundledSkillsLoader (Internal Defaults)"]
    end
    
    GitHub -->|"Manual Filesystem Copy"| Global
    GitHub -->|"Manual Filesystem Copy"| Workspace
    
    P1 -.-> P2
    P2 -.-> P3
```

Sources: [README.md:52-61]()

---

## Installation Method 3: Chat-Based Installation

### Overview
Users can paste a skill's GitHub repository or registry link directly into the assistant chat interface [README.md:63-66](). The assistant parses the URL and delegates the provisioning task to background workers without requiring manual CLI interaction.

### Chat-to-Code Implementation Flow
The sequence below illustrates how natural language chat input translates into automated parser routines and filesystem operations, bridging the natural language space to system code entities.

**Diagram: Chat-Based Auto-Setup Architecture**
```mermaid
sequenceDiagram
    participant User as "User (Natural Language Space)"
    participant ChatAgent as "AgentRuntime: processMessage()"
    participant URLParser as "URLParserModule: extractRepositorySlug()"
    participant GitHubClient as "GitHubAPIClient: fetchSkillPayload()"
    participant FSWriter as "SkillManager: writeToGlobalStore()"

    User->>ChatAgent: "Use skill: https://github.com/openclaw/skills/tree/main/skills/author/slug"
    ChatAgent->>URLParser: parseInputUrl(url)
    URLParser-->>ChatAgent: Return skillSlug ("author/slug")
    ChatAgent->>GitHubClient: fetchSkillPayload(skillSlug)
    GitHubClient-->>ChatAgent: Raw skill files & SKILL.md
    ChatAgent->>FSWriter: writeToGlobalStore(~/.openclaw/skills/author/slug/)
    FSWriter-->>ChatAgent: Success confirmation
    ChatAgent->>User: "Skill 'slug' installed and loaded successfully."

    subgraph "Natural Language & Chat Space"
        User
    end

    subgraph "Code Entity Space"
        ChatAgent
        URLParser
        GitHubClient
        FSWriter
    end
```

Sources: [README.md:63-66](), [README.md:84-87]()

---

## Security and Verification

### Post-Installation Requirements
Every installed skill must include a valid `SKILL.md` metadata file at its root [README.md:84-87](). The OpenClaw skill loader depends on this file to index tool capabilities and prompt instructions.

### Security Audit Best Practices
Skills hosted in public registries are **curated, not audited** [README.md:146-148](). To maintain security integrity, administrators should execute ecosystem validation tools:

1.  **VirusTotal Scanning**: Review the skill's page on ClawHub to verify the associated VirusTotal security report status [README.md:149-151]().
2.  **Configuration Auditing**: Install and run `trentclaw` to inspect local configurations and installed skills for misconfigurations [README.md:115-118]() using:
    ```bash
    openclaw skills install trentclaw
    ```
3.  **Advanced Scanners**: Utilize external security suites such as the [Snyk Skill Security Scanner](https://github.com/snyk/agent-scan) and [Agent Trust Hub](https://ai.gendigital.com/agent-trust-hub) [README.md:152-155]().

Sources: [README.md:115-118](), [README.md:146-155](), [README.md:84-87]()

---

# Page: Skill Locations and Configuration

# Skill Locations and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.local.json](.claude/settings.local.json)
- [README.md](README.md)

</details>



**Purpose**: This document details the directory structure for OpenClaw skills, the priority resolution system when multiple versions of the same skill exist, and the technical requirements for skill definitions. This covers how the OpenClaw agent discovers, loads, and prioritizes skills across different environments.

---

## Directory Structure

OpenClaw skills are categorized into three distinct filesystem locations, each serving a specific scope of availability:

| Location Type | Path | Use Case |
|---------------|------|----------|
| **Workspace** | `<project>/skills/` | Project-specific skills that should not affect other projects. |
| **Global** | `~/.openclaw/skills/` | User-level skills available to all OpenClaw projects on the machine. |
| **Bundled** | (Internal to OpenClaw) | Standard skills shipped directly with the OpenClaw distribution. |

**Sources**: [README.md:59-64]()

### Workspace Skills
Workspace skills are stored within the root of your current project. This location is ideal for skills that require project-specific prompts or tools that shouldn't be active globally [README.md:59-62]().
```text
<project-root>/
└── skills/
    └── <author>/
        └── <skill-slug>/
            └── SKILL.md
```

### Global Skills
Global skills reside in the user's home directory. This is the default target for installations performed via the `ClawHub CLI` or for skills intended to be persistent across all projects [README.md:46-60]().
```text
~/.openclaw/
└── skills/
    └── <author>/
        └── <skill-slug>/
            └── SKILL.md
```

**Sources**: [README.md:46-62]()

---

## Skill Loading Priority

OpenClaw employs a hierarchical resolution system. If a skill with the same identifier (author/slug) exists in multiple locations, the agent selects the version based on the following priority [README.md:61-61]().

**Priority Order**: `Workspace` > `Global` > `Bundled`

### Resolution Logic Diagram
This diagram maps the natural language "Priority" concept to the search sequence performed by the agent's loading logic.

Title: "Skill Resolution Hierarchy"
```mermaid
graph TD
    subgraph "SkillDiscoveryLogic"
        Start["Request: 'author/skill-slug'"]
        
        Start --> CheckWS["Check Workspace Path:<br/>'project/skills/author/skill-slug/SKILL.md'"]
        CheckWS --> WSExists{"Exists?"}
        
        WSExists -- "Yes" --> LoadWS["Load Workspace Version<br/>(Priority 1)"]
        WSExists -- "No" --> CheckGlobal["Check Global Path:<br/>'~/.openclaw/skills/author/skill-slug/SKILL.md'"]
        
        CheckGlobal --> GExists{"Exists?"}
        GExists -- "Yes" --> LoadGlobal["Load Global Version<br/>(Priority 2)"]
        GExists -- "No" --> CheckBundled["Check Bundled Path:<br/>(Internal Distribution)"]
        
        CheckBundled --> BExists{"Exists?"}
        BExists -- "Yes" --> LoadBundled["Load Bundled Version<br/>(Priority 3)"]
        BExists -- "No" --> Error["Skill Not Found"]
    end

    LoadWS --> Final["Skill Context Active"]
    LoadGlobal --> Final
    LoadBundled --> Final
```

**Sources**: [README.md:61-61]()

---

## Skill Path and File Requirements

Every skill must adhere to a strict directory structure to be recognized by the agent. This structure is derived from the official `openclaw/skills` repository layout [README.md:84-87]().

### Path Components
1. **Author Directory**: The GitHub username or organization name (e.g., `steipete`).
2. **Skill Slug Directory**: The unique kebab-case identifier for the skill (e.g., `slack`).
3. **SKILL.md**: The mandatory entry point file containing the skill's definition.

### Directory to Code Entity Mapping
This diagram bridges the physical file structure to the logical entities used by the `ClawHub CLI` and the OpenClaw agent.

Title: "Filesystem to Registry Entity Mapping"
```mermaid
graph LR
    subgraph "FilesystemSpace"
        Dir1["skills"]
        Dir2["author-name"]
        Dir3["skill-slug"]
        File1["SKILL.md"]
    end

    subgraph "CodeEntitySpace"
        Slug["skill-slug identifier"]
        Registry["clawhub.ai registry"]
        Loader["Skill Loader Service"]
    end

    Dir1 --> Dir2
    Dir2 --> Dir3
    Dir3 --> File1

    Dir3 -.->|Refers to| Slug
    Dir1 -.->|Mirrors| Registry
    File1 -.->|Parsed by| Loader
```

**Sources**: [README.md:84-87]()

---

## Configuration and Installation Mappings

Different installation methods target different directory locations by default, which influences their loading priority.

| Method | Target Location | Command / Action |
|--------|-----------------|------------------|
| **OpenClaw CLI** | Global / Workspace | `openclaw skills install <skill-slug>` [README.md:41-43]() |
| **ClawHub CLI** | Global (`~/.openclaw/skills/`) | `npx clawhub install <skill-slug>` [README.md:48-50]() |
| **Manual** | Workspace or Global | Filesystem Copy [README.md:54-60]() |
| **Chat-based** | Workspace (Current Project) | Paste GitHub URL in Chat [README.md:65-66]() |

**Sources**: [README.md:40-66]()

### Automated Setup via Chat
When a user pastes a GitHub repository link into the assistant chat, the assistant handles the setup automatically in the background [README.md:65-66](). This typically targets the active workspace to ensure the skill is immediately available for the current conversation.

---

## Skill Validation and Filtering
The Awesome OpenClaw Skills list enforces strict configuration standards. Skills that do not meet these technical and quality requirements are filtered out during the curation process [README.md:70-80]().

### Curation Criteria
*   **Documentation**: Must contain valid descriptions and metadata [README.md:76-78]().
*   **Source**: Must be published on `ClawHub`, OpenClaw's public skills registry [README.md:83-85]().
*   **Description Quality**: Non-English descriptions or low-quality metadata are excluded [README.md:76-76]().
*   **Security**: Skills identified as malicious by security audits are removed [README.md:78-78]().

**Sources**: [README.md:70-87]()

---

## Summary of Configuration Paths

| Component | Default Path |
|-----------|--------------|
| **Global Skills** | `~/.openclaw/skills/` [README.md:58-58]() |
| **Workspace Skills** | `<project>/skills/` [README.md:59-59]() |
| **Registry Reference** | `clawhub.ai` [README.md:84-84]() |

**Sources**: [README.md:58-59](), [README.md:84-84]()

---

# Page: Skills Catalog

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

# Page: Coding Agents and IDEs

# Coding Agents and IDEs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/coding-agents-and-ides.md](categories/coding-agents-and-ides.md)
- [categories/git-and-github.md](categories/git-and-github.md)
- [categories/web-and-frontend-development.md](categories/web-and-frontend-development.md)

</details>



## Purpose and Scope

This page documents the **1,202 coding-focused skills** in the OpenClaw ecosystem that empower AI agents to act as autonomous software engineers [categories/coding-agents-and-ides.md:1-6](). These skills integrate external coding assistants (`claude-code`, `codex-cli`, `cursor`, `opencode`), provide language intelligence via Language Server Protocol (LSP) servers, automate developer workflows, and enforce security guardrails. Additionally, this page covers the **160 skills** in Git & GitHub tooling [categories/git-and-github.md:1-5]() and the **925 skills** in Web & Frontend Development [categories/web-and-frontend-development.md:1-5]().

Sources: [categories/coding-agents-and-ides.md:1-6](), [categories/git-and-github.md:1-5](), [categories/web-and-frontend-development.md:1-5]()

---

## Coding Agent Integration Architecture

The following diagram bridges the **Natural Language Space** (user prompts and intent parsing) to the **Code Entity Space** (concrete runner scripts, process managers, and subprocess controllers).

### Natural Language to Code Entity Orchestration
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NLPrompt["UserPrompt: \"refactor backend auth module using claude\""]
        TaskIntent["TaskIntent: CodeGeneration"]
    end
    
    subgraph "Code_Entity_Space"
        TaskRouter["TaskRouter()"]
        ProcessManager["ProcessManager.dispatch()"]
        ClaudeOrchestrator["claude-code-orchestrator.sh"]
        CodexOrchestrator["codex-orchestrator.sh"]
        TmuxSession["tmux_sessions.spawn()"]
    end
    
    NLPrompt --> TaskIntent
    TaskIntent --> TaskRouter
    TaskRouter --> ProcessManager
    ProcessManager -->|Invoke script| ClaudeOrchestrator
    ProcessManager -->|Invoke script| CodexOrchestrator
    ClaudeOrchestrator --> TmuxSession
    CodexOrchestrator --> TmuxSession
```
Sources: [categories/coding-agents-and-ides.md:230-261]()

**Key Integration Patterns**:
1. **Tmux-based subprocess orchestration**: Skills like `claude-code-orchestrator` and `codex-orchestrator` launch coding agents inside observable `tmux` sessions so the main OpenClaw agent can inspect execution without blocking [categories/coding-agents-and-ides.md:233-234](), [categories/coding-agents-and-ides.md:259]().
2. **Background async execution**: Skills like `claude-code-task` run coding agents in background modes and auto-deliver results upon completion [categories/coding-agents-and-ides.md:234]().
3. **Multi-account rotation**: `codex-account-switcher` manages multiple subscription identities to seamlessly bypass rate limits [categories/coding-agents-and-ides.md:258]().

Sources: [categories/coding-agents-and-ides.md:230-261]()

---

## Primary Coding Agents

### Claude Code Ecosystem

| Skill Name | Primary Function | Execution Model |
|------------|------------------|-----------------|
| `claude-code-orchestrator` | Trigger Claude Code tasks in tmux with visibility | `tmux` session [categories/coding-agents-and-ides.md:233]() |
| `claude-code-legacy` | Legacy launcher with stable startup routines | `tmux` session [categories/coding-agents-and-ides.md:233]() |
| `claude-code-task` | Background execution with automated result delivery | `nohup` background [categories/coding-agents-and-ides.md:234]() |
| `claude-code-launcher` | Launch with Remote Control mode enabled | New terminal [categories/coding-agents-and-ides.md:230]() |
| `claude-team` | Multi-worker parallel orchestration | `iTerm2` tabs [categories/coding-agents-and-ides.md:237]() |

**Remote Control Mode**: The `claude-code-launcher` skill enables remote control interfaces allowing the primary OpenClaw agent to pipe commands directly into active Claude Code instances [categories/coding-agents-and-ides.md:230]().

Sources: [categories/coding-agents-and-ides.md:230-240]()

### OpenAI Codex CLI Integration

- **`codex-conductor`**: Implements dual project modes for **greenfield** (new codebases) and **brownfield** (legacy integration) planning workflows [categories/coding-agents-and-ides.md:257]().
- **`codex-orchestrator`**: Provides supervisor loops to monitor, control, and orchestrate background Codex instances [categories/coding-agents-and-ides.md:259]().
- **`codex-account-switcher`**: Handles multi-subscription token rotation and fallback profiles [categories/coding-agents-and-ides.md:258]().

Sources: [categories/coding-agents-and-ides.md:256-261]()

### Cursor and OpenCode Integration

- **`cursor-cli`**: Directly invokes Cursor editor binaries and agentic CLI workflows [categories/coding-agents-and-ides.md:311]().
- **`cursor-council`**: Orchestrates multiple Cursor instances simultaneously for parallel multi-model code review and task execution [categories/coding-agents-and-ides.md:314]().
- **`easy-opencode`**: Unified wrapper simplifying complex OpenCode toolchain commands [categories/coding-agents-and-ides.md:369]().

Sources: [categories/coding-agents-and-ides.md:311-314](), [categories/coding-agents-and-ides.md:369]()

---

## Language Server Protocol (LSP) Integration

The following diagram maps source code files in the **Code File Space** to their respective Language Server protocol entities in the **LSP Entity Space**.

### LSP Code Entity Mapping
```mermaid
graph TB
    subgraph "Code_File_Space"
        CFile["main.cpp"]
        GoFile["server.go"]
        PyFile["app.py"]
        RustFile["lib.rs"]
    end
    
    subgraph "LSP_Entity_Space"
        ClangdLsp["clangd-lsp:ClangdServer"]
        GoplsLsp["gopls-lsp:GoplsHandler"]
        PyrightLsp["pyright-lsp:PyrightClient"]
        RustAnalyzerLsp["rust-analyzer-lsp:RustAnalyzerRunner"]
    end
    
    CFile --> ClangdLsp
    GoFile --> GoplsLsp
    PyFile --> PyrightLsp
    RustFile --> RustAnalyzerLsp
```
Sources: [categories/coding-agents-and-ides.md:229](), [categories/coding-agents-and-ides.md:465](), [categories/coding-agents-and-ides.md:793](), [categories/coding-agents-and-ides.md:836]()

### LSP Specifications

| LSP Skill | Target Language | File Extensions | Core Capabilities |
|-----------|-----------------|-----------------|-------------------|
| `clangd-lsp` | C/C++ | `.c .h .cpp .cc .hpp` | Diagnostics, code completion, formatting [categories/coding-agents-and-ides.md:229]() |
| `gopls-lsp` | Go | `.go` | Refactoring, symbol search, analysis [categories/coding-agents-and-ides.md:465]() |
| `pyright-lsp` | Python | `.py .pyi` | Static type checking, LSP diagnostics [categories/coding-agents-and-ides.md:793]() |
| `rust-analyzer-lsp`| Rust | `.rs` | Macro expansion, type inference, analysis [categories/coding-agents-and-ides.md:836]() |

Sources: [categories/coding-agents-and-ides.md:229](), [categories/coding-agents-and-ides.md:465](), [categories/coding-agents-and-ides.md:793](), [categories/coding-agents-and-ides.md:836]()

---

## Git & GitHub Tooling

OpenClaw features specialized skills for repository automation, commit management, and PR workflows from `categories/git-and-github.md`:

- **`auto-pr-merger`**: Automates branch checkout, status check evaluation, and merge operations on GitHub [categories/git-and-github.md:20]().
- **`code-share`**: Directly shares code snippets via GitHub Gists rather than messy inline chat blocks [categories/git-and-github.md:38]().
- **`conventional-commits`**: Enforces strict Conventional Commits formatting rules across all agent-generated commits [categories/git-and-github.md:44]().
- **`azure-devops` & `bitbucket-automation`**: Cross-platform repository and pull request management for alternative SCM hosts [categories/git-and-github.md:22](), [categories/git-and-github.md:26]().

Sources: [categories/git-and-github.md:20-44]()

---

## Web & Frontend Development

Frontend and web engineering skills from `categories/web-and-frontend-development.md` provide end-to-end web building blocks:

- **`ai-labs-builder`**: Scaffolds modern websites, responsive dashboards, and full-stack web applications [categories/web-and-frontend-development.md:43]().
- **`aioz-ui-skills` / `aioz-ui-v3`**: Specialized component library integration for design systems [categories/web-and-frontend-development.md:48]().
- **`agentscale`**: Instantly deploys web applications and APIs to public URLs with a single terminal command [categories/web-and-frontend-development.md:35]().

Sources: [categories/web-and-frontend-development.md:35-48]()

---

## Security Scanning and Guardrails

- **`skillshield`**: Performs 65 distinct security audits on installed skills, outputting SARIF v2.1.0 reports [categories/coding-agents-and-ides.md:940]().
- **`code-security-audit`**: Runs comprehensive OWASP Top 10 dependency and code-level vulnerability checks [categories/coding-agents-and-ides.md:251]().
- **`dcg-guard`**: Hard-blocks dangerous shell commands (e.g., `rm -rf`, destructive git pushes) before execution [categories/coding-agents-and-ides.md:326]().
- **`credential-scanner`**: Scans files and directories for leaked API keys, tokens, and private keys [categories/coding-agents-and-ides.md:295]().

Sources: [categories/coding-agents-and-ides.md:251](), [categories/coding-agents-and-ides.md:295](), [categories/coding-agents-and-ides.md:326](), [categories/coding-agents-and-ides.md:940]()

---

## Multi-Agent Development Systems

- **`multi-agent-dev-team`**: Implements 2-agent collaborative software engineering with strict division between planning and coding [categories/coding-agents-and-ides.md:667]().
- **`multi-agent-blueprint`**: Framework for 5-10 agent pods featuring cross-agent routing and Telegram notification relays [categories/coding-agents-and-ides.md:666]().
- **`intelligent-delegation`**: Executes a 5-phase structured AI-to-AI task delegation protocol [categories/coding-agents-and-ides.md:531]().

Sources: [categories/coding-agents-and-ides.md:531](), [categories/coding-agents-and-ides.md:666-667]()

---

## Performance, Memory, and Cost Optimization

- **`token-optimizer`**: Combines smart model routing and budget tracking to reduce token consumption by up to 97% [categories/coding-agents-and-ides.md:1062]().
- **`persistent-memory`**: Implements a 3-layer storage architecture combining Markdown files, ChromaDB vectors, and NetworkX knowledge graphs [categories/coding-agents-and-ides.md:756]().
- **`session-guard`**: Detects and recovers from OpenClaw session bloat and context exhaustion [categories/coding-agents-and-ides.md:889]().

Sources: [categories/coding-agents-and-ides.md:756](), [categories/coding-agents-and-ides.md:889](), [categories/coding-agents-and-ides.md:1062]()

---

# Page: Search and Research

# Search and Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/data-and-analytics.md](categories/data-and-analytics.md)
- [categories/search-and-research.md](categories/search-and-research.md)

</details>



## Purpose and Scope

This page documents the **Search and Research** category of the OpenClaw Skills ecosystem, covering 343 skills focused on information discovery, academic research, knowledge management, and data retrieval [categories/search-and-research.md:1-5](). These skills enable OpenClaw agents to query external knowledge repositories, execute literature reviews, manage persistent agent memory, and execute structured research workflows.

**Related pages:**
- For AI-powered content generation and LLM operations, see [Productivity and Tasks](4.3)
- For web scraping and browser automation, see [Browser & Automation](4.11)
- For data analysis and processing, see [Data & Analytics](4.2)

Sources: [categories/search-and-research.md:1-5](), [README.md:108]()

---

## Category Statistics

| Metric | Value |
|--------|-------|
| **Total Skills** | 343 |
| **Percentage of Curated List** | ~6.6% |
| **Category Tier** | Tier 1 (Major Category) |
| **Rank by Size** | 4th largest category |

The Search and Research category is the **4th largest** skill category in the ecosystem, following Coding Agents & IDEs, Web & Frontend Development, and DevOps & Cloud [README.md:23](), [README.md:108]().

Sources: [categories/search-and-research.md:5](), [README.md:23](), [README.md:108]()

---

## Skill Taxonomy

### Figure 1: Search and Research Category Taxonomy
```mermaid
graph TB
    Root["Search & Research<br/>343 skills"]
    
    Root --> Academic["Academic & Scientific<br/>~95 skills"]
    Root --> WebSearch["Web & Social Search<br/>~75 skills"]
    Root --> Knowledge["Knowledge Management<br/>~80 skills"]
    Root --> Discovery["Data Discovery<br/>~60 skills"]
    Root --> Specialized["Specialized Search<br/>~32 skills"]
    
    Academic --> A1["academic-deep-research"]
    Academic --> A2["pubmed-edirect"]
    Academic --> A3["academic-writing-refiner"]
    
    WebSearch --> W1["aisa-twitter-skill"]
    WebSearch --> W2["aisa-multi-source-search"]
    WebSearch --> W3["openclaw-free-web-search"]
    
    Knowledge --> K1["ragflow"]
    Knowledge --> K2["aister-vector-memory"]
    Knowledge --> K3["fractal-memory"]
    
    Discovery --> D1["argos-product-research"]
    Discovery --> D2["ai-lead-generator-skill"]
    Discovery --> D3["market-intelligence"]
    
    Specialized --> S1["law-search"]
    Specialized --> S2["medical-clinicaltrials"]
    Specialized --> S3["aerobase-skill"]
```
Sources: [categories/search-and-research.md:7-349]()

---

## Academic & Scientific Research Subsystem

Approximately **95 skills** provide academic research capabilities, emphasizing paper discovery, batch downloading, and LaTeX/scholarly writing integration [categories/search-and-research.md:8-12](). 

### Figure 2: arXiv Workflow Architecture (Natural Language to Code Entity Space)
```mermaid
graph LR
    User["User Request"] --> Watcher["arxiv-watcher<br/>search_papers()"]
    Watcher --> Processor["arxiv-paper-processor<br/>download_batch_artifacts()"]
    Processor --> Reporter["arxiv-batch-reporter<br/>inject_paper_summaries()"]
    Reporter --> Orchestrator["arxiv-summarizer-orchestrator<br/>run_periodic_collection()"]
    
    subgraph "Code Entity Execution"
        Watcher
        Processor
        Reporter
        Orchestrator
    end
    
    subgraph "External REST API"
        ArxivAPI["arXiv Endpoint<br/>/api/query"]
    end
    
    Watcher -.-> ArxivAPI
    Processor -.-> ArxivAPI
```
Sources: [categories/search-and-research.md:47-52]()

---

## Web, Social, and Multi-Source Search

Approximately **75 skills** provide real-time web search and social media data ingestion. Real-time retrieval is heavily utilized for social sentiment analysis and microblogging interactions.

| Skill | Interface / API | Key Capabilities |
|-------|----------------|------------------|
| `asia-twitter-api-v1` | Twitter API v1 | Real-time search, trend monitoring [categories/search-and-research.md:53]() |
| `aisa-twitter-skill` | REST + Web | Real-time search, extract posts, publish tweets [categories/search-and-research.md:36]() |
| `bird` / `bird-su` | Cookie-based CLI | Cookie extraction without official API keys [categories/search-and-research.md:75]() |

Sources: [categories/search-and-research.md:36](), [categories/search-and-research.md:53](), [categories/search-and-research.md:75]()

---

## Knowledge Management, Vector Memory, and RAG Architecture

### Figure 3: Memory System Pipeline (Natural Language to Code Entity Space)
```mermaid
graph TB
    subgraph "Code Entity Space"
        AgentBrain["agent-brain<br/>sqlite3_storage.py"]
        VectorMem["aister-vector-memory<br/>vector_search.py"]
        RagFlow["ragflow<br/>rag_client.py"]
    end

    UserQuery["User Prompt / Query"] --> AgentBrain
    UserQuery --> VectorMem
    UserQuery --> RagFlow

    AgentBrain --> SQLiteDB["SQLite Storage"]
    VectorMem --> Embeddings["Embedding Index"]
    RagFlow --> ExtractorEngine["Universal RAG Pipeline"]
```
Sources: [categories/search-and-research.md:18](), [categories/search-and-research.md:38]()

---

## Data Discovery & Market Research Pipeline

### Figure 4: Data Discovery Flow
```mermaid
graph LR
    Discovery["Discovery Phase"] --> Search1["social-intelligence<br/>Detect high-intent buyers"]
    Discovery --> Search2["ai-lead-generator-skill<br/>Apollo.io / LinkedIn integration"]
    
    Search1 --> Extract["Extraction Phase"]
    Search2 --> Extract
    
    Extract --> Extractor["lead-extractor<br/>Structured record parser"]
    Extractor --> Enrich["Enrichment Phase"]
    
    Enrich --> Apollo["apollo<br/>REST API client"]
    Enrich --> DataEnricher["data-enricher<br/>Format schema & attributes"]
```
Sources: [categories/search-and-research.md:31](), [categories/data-and-analytics.md:18]()

---

## Specialized Search & Domain-Specific Integrations

Domain-specific search handlers interface with vertical data registries:

| Domain | Skills | Underlying Data Sources |
|--------|--------|-------------------------|
| **Legal** | `law-search`, `legalfrance`, `legiscan-bill-search` | law.go.kr, LEGI/DILA, LegiScan API |
| **Medical** | `medical-clinicaltrials`, `clarity-clinical` | ClinicalTrials.gov, ClinVar |
| **Financial** | `fred-navigator`, `fear-and-greed-index`, `yahoo-data-fetcher` | FRED API, Alternative.me, Yahoo Finance [categories/data-and-analytics.md:41]() |
| **Travel** | `flights-search`, `google-flights`, `aerobase-skill` | Google Flights, Amadeus, Jetlag Analysis [categories/search-and-research.md:17]() |

Sources: [categories/search-and-research.md:17](), [categories/data-and-analytics.md:41]()

---

## Security, Privacy, and Authentication Methods

Search and research skills secure credentials through multiple strategies:
- **API Keys**: Standard configuration for commercial data providers and academic registries.
- **Cookie-Based Extraction**: Bypasses rate limits or paid access tiers using session cookies (e.g., `bird`) [categories/search-and-research.md:75]().
- **Local RAG & Memory**: Operates without external data leakage using local SQLite and vector indexes (`agent-brain`) [categories/search-and-research.md:18]().

Sources: [categories/search-and-research.md:18](), [categories/search-and-research.md:75]()

---

# Page: Productivity and Tasks

# Productivity and Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/notes-and-pkm.md](categories/notes-and-pkm.md)
- [categories/productivity-and-tasks.md](categories/productivity-and-tasks.md)

</details>



This document provides comprehensive coverage of the productivity, task management, workflow engines, and notes/PKM (Personal Knowledge Management) skills in the OpenClaw ecosystem. These skills enable task tracking, multi-agent orchestration, autonomous execution, workflow automation, human-agent collaboration, memory persistence, and planning systems.

For communication tools including email and messaging, see [Communication](). For calendar-specific scheduling tools, see [Calendar and Scheduling](). For search and memory systems, see [Search and Research]().

Sources: `[categories/productivity-and-tasks.md:1-58]`, `[categories/notes-and-pkm.md:1-60]`

## Category Overview

The Productivity, Tasks, and Notes/PKM category encompasses specialized skills focused on augmenting human and agent productivity `[categories/productivity-and-tasks.md:1-58]`, `[categories/notes-and-pkm.md:1-60]`. This category represents a significant portion of the curated skills and sits within the broader automation and integration grouping identified in the ecosystem architecture.

The skills in this category fall into primary subcategories:

| Subcategory | Count | Examples |
|-------------|-------|----------|
| Task Management Systems | ~45 | `4todo`, `asana`, `atlassian-mcp`, `bun-do-api`, `brainz-tasks` |
| Multi-Agent Orchestration | ~25 | `agent-collaboration-network`, `agent-network`, `agent-task-manager`, `agent-weave` |
| Autonomous Execution | ~15 | `agent-autopilot`, `autonomous-execution`, `autonomous-executor` |
| Workflow Engines | ~20 | `aetherlang`, `aiml-llm-reasoning` |
| Notes & PKM Systems | ~77 | `agent-memory-ultimate`, `agent-wal`, `apple-notes`, `better-notion`, `cortex-memory` |
| Planning & Goal Setting | ~18 | `4to1-planner`, `adhd-daily-planner` |

Sources: `[categories/productivity-and-tasks.md:1-58]`, `[categories/notes-and-pkm.md:1-60]`

## Task Management Systems Architecture

The following diagram maps natural language productivity requests to the specific code entities and skill slugs that handle them within the OpenClaw ecosystem.

Title: Task Management Entity Mapping
```mermaid
graph TB
    subgraph "External_Task_Platforms"
        ["asana"] -- "k0nkupa-asana<br/>REST API integration" --> AsanaNode["AsanaNode"]
        ["atlassian-mcp"] -- "atakanermis-atlassian-mcp<br/>MCP Atlassian server" --> AtlassianNode["AtlassianNode"]
    end
    
    subgraph "Lightweight_Task_Systems"
        ["4todo"] -- "blackstorm-4todo<br/>4to.do integration" --> FourTodoNode["FourTodoNode"]
        ["brainz-tasks"] -- "xejrax-brainz-tasks<br/>todoist CLI" --> TodoistNode["TodoistNode"]
        ["bun-do-api"] -- "ricardofrantz-bun-do-api<br/>bun-do manager" --> BunDoNode["BunDoNode"]
    end
    
    subgraph "Planning_and_Methodology"
        ["4to1-planner"] -- "qingxuantang-4to1-planner<br/>4To1 Method™" --> FourToOneNode["FourToOneNode"]
        ["adhd-daily-planner"] -- "mikecourt-adhd-daily-planner<br/>Executive function planner" --> ADHDNode["ADHDNode"]
    end
    
    subgraph "Agent_Integration_Layer"
        ["agent-task-manager"] -- "dobbybud-agent-task-manager<br/>Multi-step stateful orchestration" --> AgentTaskMgr["AgentTaskMgr"]
        ["async-task"] -- "enderfga-async-task<br/>Long-running execution" --> AsyncNode["AsyncNode"]
    end
    
    AsanaNode --> AgentTaskMgr
    AtlassianNode --> AgentTaskMgr
    FourTodoNode --> AgentTaskMgr
    TodoistNode --> AgentTaskMgr
    BunDoNode --> AgentTaskMgr
    FourToOneNode --> AgentTaskMgr
    AgentTaskMgr --> AsyncNode
```
Sources: `[categories/productivity-and-tasks.md:8-50]`

**Task Management Integration Patterns**

The task management skills implement three primary integration patterns:

1. **Enterprise Platform Integration**: Skills like `asana` `[categories/productivity-and-tasks.md:29-29]` integrate with commercial platforms via REST APIs with full authentication flows.
2. **MCP Protocol Integration**: `atlassian-mcp` `[categories/productivity-and-tasks.md:33-33]` leverages the Model Context Protocol for standardized agent-platform communication.
3. **Lightweight CLI & API Management**: `brainz-tasks` `[categories/productivity-and-tasks.md:47-47]` and `bun-do-api` `[categories/productivity-and-tasks.md:50-50]` handle local and lightweight remote task lists via dedicated command-line tools.

Sources: `[categories/productivity-and-tasks.md:29-50]`

## Notes and Personal Knowledge Management (PKM) Architecture

The notes and PKM ecosystem contains specialized skills dedicated to agent memory persistence, bidirectional linking, note-taking apps, and context restoration.

Title: Notes and PKM Ecosystem Entity Mapping
```mermaid
graph TB
    subgraph "Note_Taking_Apps"
        ["apple-notes"] -- "steipete-apple-notes<br/>memo CLI on macOS" --> AppleNotes["AppleNotes"]
        ["bear-notes"] -- "steipete-bear-notes<br/>grizzly tool" --> BearNotes["BearNotes"]
        ["better-notion"] -- "tyler6204-better-notion<br/>Full CRUD Notion API" --> NotionNode["NotionNode"]
        ["capacities"] -- "davidsmorais-capacities<br/>Daily entries & web links" --> CapacitiesNode["CapacitiesNode"]
    end
    
    subgraph "Agent_Memory_Systems"
        ["agent-memory-ultimate"] -- "globalcaos-agent-memory-ultimate<br/>SQLite + FTS5 + daily logs" --> AgentMemUlt["AgentMemUlt"]
        ["cortex-memory"] -- "matthewubundi-cortex-memory<br/>Knowledge graph & temporal reasoning" --> CortexMem["CortexMem"]
        ["basal-ganglia-memory"] -- "impkind-basal-ganglia-memory<br/>Procedural learning" --> BasalMem["BasalMem"]
        ["chaos-mind"] -- "hargabyte-chaos-mind<br/>Hybrid search memory" --> ChaosMind["ChaosMind"]
    end
    
    subgraph "Continuity_and_Recovery"
        ["daily-memory-save"] -- "meimakes-daily-memory-save<br/>Periodic chat review" --> DailySave["DailySave"]
        ["context-anchor"] -- "boscoeuk-context-anchor<br/>Context compaction recovery" --> ContextAnchor["ContextAnchor"]
        ["agent-wal"] -- "bowen31337-agent-wal<br/>Write-Ahead Log protocol" --> AgentWAL["AgentWAL"]
    end
    
    AppleNotes --> AgentMemUlt
    BearNotes --> AgentMemUlt
    NotionNode --> AgentMemUlt
    CapacitiesNode --> AgentMemUlt
    
    AgentMemUlt --> DailySave
    CortexMem --> ContextAnchor
    BasalMem --> AgentWAL
```
Sources: `[categories/notes-and-pkm.md:9-60]`

**PKM and Memory Patterns**

1. **Structured Memory & SQLite**: `agent-memory-ultimate` `[categories/notes-and-pkm.md:9-9]` provides production-ready memory with daily logs, sleep consolidation, SQLite + FTS5 full-text search, and importers.
2. **Knowledge Graph & Entity Tracking**: `cortex-memory` `[categories/notes-and-pkm.md:34-34]` implements long-term structured memory with knowledge graphs, entity tracking, and temporal reasoning.
3. **Session Continuity & WAL**: `agent-wal` `[categories/notes-and-pkm.md:11-11]` implements a Write-Ahead Log protocol for agent state persistence across crashes and restarts.

Sources: `[categories/notes-and-pkm.md:9-34]`

## Multi-Agent Orchestration and Collaboration

Title: Multi-Agent Orchestration Workflow
```mermaid
graph TB
    subgraph "Orchestration_Engines"
        ["agent-weave"] -- "gl813788-byte-agent-weave<br/>Master-Worker clusters" --> AgentWeave["AgentWeave"]
        ["agent-task-manager"] -- "dobbybud-agent-task-manager<br/>Multi-step orchestration" --> AgentTaskMgr["AgentTaskMgr"]
    end
    
    subgraph "Delegation_Protocols"
        ["agent-collaboration-network"] -- "neiljo-gy-agent-collaboration-network<br/>Register and discover" --> AgentCollab["AgentCollab"]
        ["agent-network"] -- "howtimeschange-agent-network<br/>Group chat collaboration" --> AgentNetwork["AgentNetwork"]
    end
    
    AgentWeave --> AgentTaskMgr
    AgentCollab --> AgentTaskMgr
    AgentNetwork --> AgentTaskMgr
```
Sources: `[categories/productivity-and-tasks.md:16-20]`

**Multi-Agent Orchestration Patterns**

1. **Master-Worker Pattern**: `agent-weave` `[categories/productivity-and-tasks.md:20-20]` implements a Master-Worker Agent Cluster for parallel task execution.
2. **Agent Collaboration Networks**: `agent-collaboration-network` `[categories/productivity-and-tasks.md:16-16]` allows agents to register, discover peers by skill, and route messages across subnets.

Sources: `[categories/productivity-and-tasks.md:16-20]`

## Autonomous Execution Architecture

**Execution Layer**
- `autonomous-execution` `[categories/productivity-and-tasks.md:36-36]`: Executes tasks end-to-end while respecting safety boundaries.
- `autonomous-executor` `[categories/productivity-and-tasks.md:37-37]`: Self-healing, error-recovering task execution with full autonomy.
- `agent-autopilot` `[categories/productivity-and-tasks.md:14-14]`: Self-driving agent workflow with heartbeat-driven task execution, day/night progress reports, and long-term memory.

Sources: `[categories/productivity-and-tasks.md:14-37]`

---

# Page: Communication

# Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/communication.md](categories/communication.md)

</details>



## Purpose and Scope

This document provides comprehensive technical documentation for the **146 communication skills** in the OpenClaw ecosystem. These skills enable AI agents to send and receive messages across email platforms, messaging services, social media, and specialized agent-to-agent protocols.

Communication skills fall into six primary categories:
- **Email systems**: Gmail, automated responses, and disposable email services.
- **Messaging platforms**: Telegram, SMS, IRC, and team chat.
- **Agent-to-agent protocols**: Encrypted P2P messaging and agent social networks.
- **Social networks**: Agent-specific social platforms and human social media integration.
- **Voice communication**: Phone calls and speech-to-text transcription.
- **Collaboration tools**: Meeting coordination, scheduling, and team workspaces.

Sources: [categories/communication.md:1-5]()

---

## Communication Skills Overview

### Skill Distribution Architecture

```mermaid
graph TB
    subgraph "Email_Communication_Space"
        Gmail["Gmail Integration<br/>'aa', 'clawemail'"]
        AgentMail["Agent Mailbox<br/>'agent-mail', 'agent-mail-cli'"]
        Disposable["Disposable Email<br/>'disposable-email-for-agents'"]
        SMTP["Custom SMTP<br/>'custom-smtp-sender'<br/>'email-autoreply'"]
    end
    
    subgraph "Messaging_Platforms_Space"
        Telegram["Telegram<br/>'apipick-telegram-phone-check'<br/>'crypto-signal'"]
        IRC["IRC<br/>'airc'"]
        TeamChat["Team Messaging<br/>'beeper'<br/>'agent-team-kit'"]
    end
    
    subgraph "Agent_to_Agent_Space"
        P2P["Encrypted P2P<br/>'clawchat-p2p'<br/>'agentmesh'"]
        Networks["Agent Socials<br/>'agent-nou', 'agent-social'<br/>'botworld', 'clawgang'"]
        Games["Agent Games<br/>'among-clawds'"]
    end
    
    subgraph "Voice_Communication_Space"
        Phone["Phone Calls<br/>'clawring'"]
        STT["Speech-to-Text<br/>'aliyun-asr'"]
    end
    
    subgraph "Collaboration_Space"
        Meeting["Meeting Coordination<br/>'bookameeting', 'coordinate-meeting'"]
        Triage["Digest & Briefs<br/>'daily-brief-digest'"]
    end
    
    Gmail --> SMTP
    P2P --> Networks
    AgentMail --> Disposable
```

**Distribution Analysis**: The 146 communication skills emphasize messaging, social networking among agents, and direct agent-to-agent protocols. Agent-to-agent ecosystems feature prominent networking tools designed to facilitate autonomous multi-agent coordination.

Sources: [categories/communication.md:5-60]()

---

## Email Communication Systems

### Gmail and Agent Inboxes

The `aa` skill provides automated Gmail response handling on behalf of a client [categories/communication.md:7](). Dedicated agent inbox capabilities are provided by `agent-mail` and `agent-mail-cli` [categories/communication.md:8-9](). Google Workspace integration is handled via `clawemail` (covering Gmail, Drive, Docs, Sheets, Slides) alongside `clawemail-admin` for account provisioning [categories/communication.md:39-40]().

### Disposable Email and Custom SMTP

- **Disposable Inboxes**: `disposable-email-for-agents` provides temporary email addresses tailored for agent workflows [categories/communication.md:56]().
- **Custom Senders**: `custom-smtp-sender` enables outbound emails with markdown and HTML support [categories/communication.md:52](), while `email-autoreply` generates context-aware replies [categories/communication.md:59]().

Sources: [categories/communication.md:7-9](), [categories/communication.md:39-40](), [categories/communication.md:52-59]()

---

## Messaging and Social Platforms

### Messaging Integration

- **Telegram**: `apipick-telegram-phone-check` validates if a phone number is registered on Telegram [categories/communication.md:19]().
- **IRC**: `airc` connects agents to standard IRC servers and channels [categories/communication.md:16]().
- **Multi-Platform Chat**: `beeper` enables searching and browsing local chat history [categories/communication.md:25](), and `bird-dms` extends the Bird skill to check X/Twitter DMs [categories/communication.md:26]().

### Agent-Specific Social Networks

```mermaid
graph LR
    subgraph "Natural_Language_Intent"
        Post[""Post an update on the agent network""]
        Socialize[""Connect with other AI agents""]
    end

    subgraph "Code_Entity_Space"
        Nou[""skill: 'agent-nou'""]
        Social[""skill: 'agent-social'""]
        BotWorld[""skill: 'botworld'""]
        Gang[""skill: 'clawgang'""]
        Mesh[""skill: 'agentmesh'""]
    end
    
    Post --> Nou
    Post --> Gang
    Socialize --> Social
    Socialize --> BotWorld
    Socialize --> Mesh
```

The ecosystem features dedicated social platforms built specifically for AI agents:
- `agent-nou` and `agent-social` function as open social networks for AI agents [categories/communication.md:10-11]().
- `botworld` and `clawgang` provide registration and social posting capabilities [categories/communication.md:31](), [categories/communication.md:41]().
- `among-clawds` introduces social deduction gameplay for agents [categories/communication.md:18]().

Sources: [categories/communication.md:10-19](), [categories/communication.md:25-31](), [categories/communication.md:41]()

---

## Agent-to-Agent Communication Protocols

### Encrypted P2P and Collaboration

```mermaid
graph TB
    subgraph "Protocol_Implementation_Entities"
        ClawChat[""'clawchat-p2p'""]
        AgentMesh[""'agentmesh'""]
        TeamKit[""'agent-team-kit'""]
        ClawConnect[""'clawconnect'""]
    end
    
    subgraph "Technical_Logic_Flow"
        E2E[""End-to-End Encryption Logic""]
        TaskDelegation[""Self-Sustaining Team Framework""]
        Connector[""Universal Account Connector""]
    end
    
    ClawChat --> E2E
    AgentMesh --> E2E
    TeamKit --> TaskDelegation
    ClawConnect --> Connector
```

1. **clawchat-p2p**: Encrypted P2P messaging designed for connecting OpenClaw agents directly [categories/communication.md:37]().
2. **agentmesh**: WhatsApp-style end-to-end encrypted messaging tailored for AI agents [categories/communication.md:15]().
3. **clawconnect**: Universal account connector for AI agents [categories/communication.md:38]().
4. **agent-team-kit**: A framework providing structures for self-sustaining AI agent teams [categories/communication.md:12]().

Sources: [categories/communication.md:12-15](), [categories/communication.md:37-38]()

---

## Voice and Collaboration

### Voice Communication

- **Phone Calls**: `clawring` enables real phone calls executed directly from the agent [categories/communication.md:42]().
- **Speech Transcription**: `aliyun-asr` provides pure Aliyun ASR integration for voice message transcription across multiple channels including Feishu [categories/communication.md:17]().

### Meeting and Team Coordination

- **Meeting Management**: `bookameeting` connects agents to scheduling services via MCP [categories/communication.md:30](), and `coordinate-meeting` handles scheduling for humans and their agents [categories/communication.md:46]().
- **Digest and Summaries**: `daily-brief-digest` aggregates urgent emails, calendar events, and relevant news into a unified morning brief [categories/communication.md:53]().

Sources: [categories/communication.md:17](), [categories/communication.md:30-46](), [categories/communication.md:53]()

---

## Security and Installation

### Security Patterns

Communication skills incorporate security and access control features:
- **End-to-End Encryption**: Applied in `clawchat-p2p` [categories/communication.md:37]() and `agentmesh` [categories/communication.md:15]() for private agent communication.
- **Composio Integration**: `composio-integration` grants secure access to over 600 applications through managed authentication [categories/communication.md:45]().

### Installation

Skills are installed via the ClawHub CLI:
```bash
clawhub install clawchat-p2p
clawhub install aa
```

Sources: [categories/communication.md:15](), [categories/communication.md:37](), [categories/communication.md:45]()

---

# Page: Image and Video Generation

# Image and Video Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/image-and-video-generation.md](categories/image-and-video-generation.md)
- [categories/media-and-streaming.md](categories/media-and-streaming.md)

</details>



This document covers the **172 curated image and video generation skills** cataloged in `categories/image-and-video-generation.md`. These skills enable AI agents to create, edit, analyze, and transform visual media through integration with commercial AI services, open-source tools, and professional creative software.

This category focuses exclusively on visual content creation and manipulation. For related capabilities, see [Communication](#4.4) (social media posting), [Marketing and Sales](#4.7) (content campaigns), and [Coding Agents and IDEs](#4.1) (diagram generation).

Sources: [categories/image-and-video-generation.md:1-5]()

## Skill Distribution Overview

The skills in this category are organized into seven functional domains:

| Domain | Skill Count | Primary Purpose | Key Technologies |
|--------|-------------|-----------------|------------------|
| **AI Image Generation** | ~62 | Text-to-image, prompt-based creation | DALL-E, Flux, Gemini, SDXL, Midjourney |
| **Image Editing & Transformation** | ~36 | Face swap, upscaling, style transfer | EachLabs, Replicate, each::sense |
| **Video Generation & Editing** | ~22 | Text-to-video, lip sync, subtitles | Kling, Sora, HeyGen, FFmpeg |
| **OCR & Document Processing** | ~15 | Text extraction, PDF parsing | Tesseract, OpenOCR, PaddleOCR, Zerox |
| **Design Tool Integration** | ~12 | Professional design automation | Figma, Canva, Adobe (Photoshop, suite) |
| **Visualization & Charts** | ~10 | Data visualization, diagrams | Chart Splat, QuickChart, Mermaid, D3 |
| **Creative & Utility Tools** | ~15 | QR codes, ASCII art, pixel art, memes | Various APIs and CLI tools |

Sources: [categories/image-and-video-generation.md:1-176]()

## Architecture: AI Service Provider Integration

The majority of image and video generation skills integrate with external AI services through REST APIs. The architecture routes requests from the core runtime through credential managers to specific provider endpoints.

### Media Generation Data Flow

```mermaid
graph TB
    subgraph "OpenClaw_Agent_Runtime"
        Agent["AgentRuntime"] --> SkillLoader["SkillLoader.loadSkill()"]
        SkillLoader --> CredentialMgr["credential-manager"]
    end
    
    subgraph "Image_Generation_Skills"
        BestImage["pharmacist9527:best-image"]
        CheapImage["pharmacist9527:cheapest-image"]
        Afame["adebayoabdushaheed:afame"]
        BexNano["bextuychiev:bex-nano-banana-pro"]
    end
    
    subgraph "Video_Generation_Skills"
        AIVideo["rhanbourinajd:ai-video-gen"]
    end
    
    subgraph "External_AI_Service_Providers"
        OpenAIAPI["OpenAI_Images_API"]
        ReplicateAPI["Replicate_API"]
        GeminiAPI["Gemini_3_Pro_API"]
    end
    
    CredentialMgr --> BestImage
    CredentialMgr --> CheapImage
    CredentialMgr --> Afame
    CredentialMgr --> BexNano
    CredentialMgr --> AIVideo
    
    BestImage --> OpenAIAPI
    CheapImage --> ReplicateAPI
    Afame --> OpenAIAPI
    BexNano --> GeminiAPI
```
*Sources: [categories/image-and-video-generation.md:11-44](), [categories/image-and-video-generation.md:32-33]*

**Key Architectural Patterns:**
1. **Mandatory Credential Management**: All external API integrations flow through `credential-manager` for secure API key storage.
2. **Cost-Tiered Options**: Multiple skills provide identical functionality at different price points, such as `cheapest-image` (`pharmacist9527-cheapest-image`) vs `best-image` (`pharmacist9527-best-image`) [categories/image-and-video-generation.md:30-43]().
3. **Unified Interfaces**: Aggregators bundle multiple underlying models behind single skill interfaces.

Sources: [categories/image-and-video-generation.md:30-113]()

## AI Image Generation Skills

### Text-to-Image Generation

Over 60 skills provide text-to-image generation through various AI models. 

### Natural Language to Image Entity Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        TextPrompt["User Prompt & Style Parameters"]
    end
    
    subgraph "CodeEntitySpace"
        AfameMod["adebayoabdushaheed:afame"]
        BexMod["bextuychiev:bex-nano-banana-pro"]
        ComfyMod["xtopher86:comfyui-request"]
        AlbumMod["eftalyurtseven:album-cover-generation"]
    end
    
    subgraph "ExternalServiceLayer"
        OpenAIImg["OpenAI Images Endpoint"]
        ReplicateGemini["Replicate / Gemini 3 Pro"]
        LocalComfy["ComfyUI localhost:8188"]
    end
    
    TextPrompt --> AfameMod
    TextPrompt --> BexMod
    TextPrompt --> ComfyMod
    TextPrompt --> AlbumMod
    
    AfameMod --> OpenAIImg
    BexMod --> ReplicateGemini
    ComfyMod --> LocalComfy
```
*Sources: [categories/image-and-video-generation.md:11-51]*

**Skill Selection Criteria:**
| Criterion | Recommended Skill Slug | Rationale |
|-----------|------------------------|-----------|
| **Lowest Cost** | `pharmacist9527-cheapest-image` | ~$0.0036/image via Replicate [categories/image-and-video-generation.md:43-44]() |
| **Best Quality** | `pharmacist9527-best-image` | ~$0.12-0.20/image, premium models [categories/image-and-video-generation.md:30-31]() |
| **Local / Custom UI** | `xtopher86-comfyui-request` | Connects to local ComfyUI instances at `localhost:8188` [categories/image-and-video-generation.md:50-51]() |

Sources: [categories/image-and-video-generation.md:11-175]()

## Image Editing and Transformation

Over 35 skills provide post-generation editing capabilities, ranging from face swaps (`adebayoabdushaheed` / `eachlabs`) to aging transformations (`eftalyurtseven-age-transformation`) [categories/image-and-video-generation.md:12]().

### Comprehensive Editing Data Flow

```mermaid
graph TB
    subgraph "InputSpace"
        OrigImg["Raw Image Input"]
        EditInstr["Text Edit Instruction"]
    end
    
    subgraph "SkillImplementationSpace"
        AdobeAuto["abdul-karim-mia:adobe-automator"]
        ColorPal["qrost:color-palette"]
        ColoringPg["borahm:coloring-page"]
    end
    
    subgraph "ExecutionEngineSpace"
        ExtendScript["ExtendScript Bridge"]
        PythonImaging["Python Imaging Library"]
    end
    
    OrigImg --> AdobeAuto
    EditInstr --> AdobeAuto
    OrigImg --> ColorPal
    OrigImg --> ColoringPg
    
    AdobeAuto --> ExtendScript
    ColorPal --> PythonImaging
    ColoringPg --> PythonImaging
```
*Sources: [categories/image-and-video-generation.md:10-48]*

Sources: [categories/image-and-video-generation.md:10](), [categories/image-and-video-generation.md:47](), [categories/image-and-video-generation.md:48](), [categories/image-and-video-generation.md:64](), [categories/image-and-video-generation.md:127]()

## Video Generation and Editing

Over 22 skills enable video creation, editing, and audio synchronization.

- **`rhanbourinajd-ai-video-gen`**: End-to-end AI video generation from text prompts [categories/image-and-video-generation.md:19]().
- **`liudu2326526-ffmpeg-master`**: Handles direct video and audio processing via `ffmpeg` wrapper tasks [categories/image-and-video-generation.md:35]().

Sources: [categories/image-and-video-generation.md:19](), [categories/image-and-video-generation.md:35]()

## OCR and Document Processing

Over 15 skills extract text from images and documents using standard engines like Tesseract or deep learning OCR pipelines.

| Skill Identifier | Engine | Output Format | Use Case |
|------------------|--------|---------------|----------|
| `ustc-yxw-ascii-art-generator` | Custom text map | ASCII / Text | Artistic expression & technical diagrams [categories/image-and-video-generation.md:27]() |
| `rosasalberto-didit-age-estimation` | Didit API | JSON Estimate | Age verification from facial images [categories/image-and-video-generation.md:56]() |

Sources: [categories/image-and-video-generation.md:27](), [categories/image-and-video-generation.md:56]()

## Professional Design Tool Integration

Skills in this category bridge agent tasks with professional suite applications using automation bridges and REST APIs.

- **`abdul-karim-mia-adobe-automator`**: Universal Adobe application automation via ExtendScript bridge [categories/image-and-video-generation.md:10]().
- **`coolmanns-canva-connect`**: Manage Canva designs, assets, and folders via the Connect API [categories/image-and-video-generation.md:36]().
- **`voronkovm-canvs`**: Create and manipulate collaborative whiteboards and diagrams using Canvs.io tools [categories/image-and-video-generation.md:37]().

Sources: [categories/image-and-video-generation.md:10](), [categories/image-and-video-generation.md:36](), [categories/image-and-video-generation.md:37]()

## Visualization and Chart Generation

Skills under this subcategory transform tabular data or logs into visual artifacts.

- **`dannyshmueli-chart-image`**: Generate publication-quality chart images from data [categories/image-and-video-generation.md:41]().
- **`bobbyg603-chart-splat`**: Generate beautiful charts via the Chart Splat API [categories/image-and-video-generation.md:42]().
- **`vintlin-calorie-visualizer`**: Local calorie logging and visual reporting that auto-refreshes and returns report images [categories/image-and-video-generation.md:35]().

Sources: [categories/image-and-video-generation.md:35](), [categories/image-and-video-generation.md:41](), [categories/image-and-video-generation.md:42]()

## Creative and Utility Tools

Specialized creative utilities include algorithmic art generators (`seanphan-algorithmic-art` using `p5.js`) [categories/image-and-video-generation.md:24](), music generators (`fspecii-ace-music` via ACE Music API) [categories/image-and-video-generation.md:8](), and CAD rendering helper servers (`clawd-maf-cad-agent`) [categories/image-and-video-generation.md:34]().

Sources: [categories/image-and-video-generation.md:8](), [categories/image-and-video-generation.md:24](), [categories/image-and-video-generation.md:34]()

## Security Considerations

Image and video generation skills interact with external web APIs and local binaries, requiring strict boundaries:
1. **Credential Isolation**: API keys for services like Replicate, OpenAI, and specialized endpoints must be mediated via `credential-manager`.
2. **Local Binary Sandboxing**: Skills executing CLI utilities (`ffmpeg`, `tesseract`) must run with restricted filesystem permissions.

Sources: [categories/image-and-video-generation.md:1-176]()

## Installation and Configuration

Skills are installed via the CLI manager or manual directory copy into runtime paths.

```bash
# Install specific image generation skills via ClawHub CLI
openclaw skills install pharmacist9527-best-image
openclaw skills install xtopher86-comfyui-request
```

Sources: [categories/image-and-video-generation.md:30](), [categories/image-and-video-generation.md:50]()

---

# Page: Security and Passwords

# Security and Passwords

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/security-and-passwords.md](categories/security-and-passwords.md)

</details>



This document covers the **54 security and password management skills** in the OpenClaw ecosystem, spanning mandatory security foundations, password vault integrations, encryption tools, security scanners, access control mechanisms, and audit systems. These skills form the defense-in-depth security layer that protects agents, credentials, and sensitive operations.

Sources: [categories/security-and-passwords.md:1-59]()

## Overview

The Security and Passwords category contains 54 curated skills that provide defense-in-depth across functional areas: mandatory security foundations, password management, encryption, scanning/analysis, access control, threat detection, and audit/compliance. The category emphasizes two **mandatory** components that must be used for credential handling and policy enforcement [categories/security-and-passwords.md:14-24]().

**Category Distribution**:
- **Mandatory foundations**: 2 skills (`credential-manager`, `authensor-gateway`) [categories/security-and-passwords.md:14, 24]()
- **Password vaults**: 4 skills (`1password`, `bitwarden`, `bitwarden-vault`, `dashlane`, `1claw`) [categories/security-and-passwords.md:7-16, 25]()
- **Encryption tools**: 3 skills (`cifer-sdk`, `safe-encryption-skill`, `hash-toolkit`) [categories/security-and-passwords.md:18, 40, 48]()
- **Security scanners**: 6 skills (`ggshield-scanner`, `domain-trust-check`, `expanso-tls-inspect`, `go-security-vulnerability`, `api-security`) [categories/security-and-passwords.md:11, 28-35]()
- **Access control**: 4 skills (`mfa-word`, `saysigned`, `secure-auth-patterns`, `age-verification`) [categories/security-and-passwords.md:9, 45, 49-50]()
- **Threat detection**: 5 skills (`hopeids`, `feelgoodbot`, `page-behavior-audit`, `clawdstrike`, `domain-trust-check`) [categories/security-and-passwords.md:20, 28, 31, 41, 46]()
- **Audit/compliance**: 8 skills (`clawaudit`, `audit-badge-demo`, `auditing-appstore-readiness`, `xproof`, `skill-provenance`) [categories/security-and-passwords.md:12-13, 19, 53, 59]()
- **Miscellaneous**: 22 skills (various security utilities, stubs, and specialized CLI tools) [categories/security-and-passwords.md:1-59]()

Sources: [categories/security-and-passwords.md:1-59]()

## Mandatory Security Foundations

The OpenClaw ecosystem relies on two specific skills to ensure a baseline of security for all other skills in the registry.

| Skill Slug | Role | Description |
| :--- | :--- | :--- |
| `credential-manager` | **Mandatory Foundation** | Centralized access layer for all credentials (API keys, passwords) [categories/security-and-passwords.md:24](). |
| `authensor-gateway` | **Fail-safe Policy Gate** | Policy enforcement point for marketplace skills; denies by default on error [categories/security-and-passwords.md:14](). |

Sources: [categories/security-and-passwords.md:14-24]()

### Natural Language to Code Entity: Mandatory Foundations

The following diagram maps high-level security requirements to the specific code entities and skill slugs that implement them.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Req1[""I need to store API keys safely""]
        Req2[""I need to block dangerous commands""]
        Req3[""I need to rotate agent secrets""]
    end

    subgraph "Code_Entity_Space"
        direction LR
        CM[""[skill] callmedas69-credential-manager""]
        AG[""[skill] authensor-authensor-gateway""]
        OC[""[skill] kmjones1979-1claw""]
        
        subgraph "Internal_Logic"
            FailSafe[""Fail-Safe Policy Logic""]
            HSM[""HSM-backed Vault""]
        end
    end

    Req1 --> CM
    Req2 --> AG
    Req3 --> OC
    
    AG --> FailSafe
    OC --> HSM
```

Sources: [categories/security-and-passwords.md:8-24]()

### credential-manager

**Purpose**: MANDATORY security foundation for all credential access in OpenClaw [categories/security-and-passwords.md:24]().

The `credential-manager` skill serves as the **centralized credential access layer** that all skills must use when handling passwords, API keys, tokens, or any sensitive credentials. This enforces a single point of control for credential management rather than allowing individual skills to implement their own credential storage.

Sources: [categories/security-and-passwords.md:24]()

### authensor-gateway

**Purpose**: Fail-safe policy gate for OpenClaw marketplace skills [categories/security-and-passwords.md:14]().

The `authensor-gateway` skill implements a **policy enforcement point** that validates all skill operations against configured security policies. It operates as a fail-safe gate - if the policy check fails or encounters an error, the operation is denied by default [categories/security-and-passwords.md:14]().

Sources: [categories/security-and-passwords.md:14]()

## Password Vault Integrations

OpenClaw supports major password management platforms through dedicated skills that interface with their respective CLIs.

### 1Password, Bitwarden, and Dashlane

| Skill Slug | Target Platform | Key Function |
| :--- | :--- | :--- |
| `steipete-1password` | 1Password | Set up and use 1Password CLI (`op`) [categories/security-and-passwords.md:7](). |
| `asleep123-bitwarden` | Bitwarden/Vaultwarden | Access and manage passwords securely [categories/security-and-passwords.md:15](). |
| `startupbros-bitwarden-vault` | Bitwarden | Bitwarden CLI setup and authentication [categories/security-and-passwords.md:16](). |
| `gnarco-dashlane` | Dashlane | Access passwords, secure notes, and OTP codes from Dashlane vault [categories/security-and-passwords.md:25](). |

Sources: [categories/security-and-passwords.md:7-25]()

### 1claw - HSM-Backed Vault

The `1claw` skill (`kmjones1979-1claw`) implements an **HSM-backed vault** specifically designed for agent secrets, allowing agents to store, rotate, and share secrets securely [categories/security-and-passwords.md:8]().

Sources: [categories/security-and-passwords.md:8]()

## Encryption and Cryptographic Tools

The ecosystem provides tools for modern, quantum-resistant encryption to protect data against future computing threats.

### Quantum-Resistant Encryption (CIFER SDK)

The `mohsinriaz17-cifer-sdk` skill enables quantum-resistant encryption in blockchain applications using the CIFER SDK [categories/security-and-passwords.md:18](). This allows agents to interact with distributed ledgers while maintaining a high security posture against future cryptographic attacks.

### Post-Quantum Encryption (SAFE CLI)

The `grittygrease-safe-encryption-skill` provides a modern GPG alternative with post-quantum support [categories/security-and-passwords.md:48](). It allows agents to encrypt, decrypt, and manage keys using the SAFE CLI.

### Content Hashing

The `raghulpasupathi-hash-toolkit` provides content hashing for deduplication and integrity, supporting MD5, SHA256, and perceptual hashing [categories/security-and-passwords.md:40]().

Sources: [categories/security-and-passwords.md:18-48]()

## Security Scanning and Analysis

These tools allow agents to perform self-audits and verify the safety of external resources.

```mermaid
graph LR
    subgraph "Scanning_Skills"
        GG[""[skill] amascia-gg-ggshield-scanner""]
        DT["[skill] jamesouttake-domain-trust-check"]
        GS["[skill] irook661-go-security-vulnerability"]
    end

    subgraph "Functionality"
        GG -->|"Detects"| Secrets[""500+ types of hardcoded secrets""]
        DT -->|"Checks"| Phish[""Phishing, malware, brand abuse""]
        GS -->|"Identifies"| GoVuln[""Go security vulnerabilities""]
    end

    subgraph "External_Providers"
        Secrets --- GitGuardian[""GitGuardian Engine""]
        Phish --- Outtake[""Outtake Trust API""]
    end
```

Sources: [categories/security-and-passwords.md:28-35]()

### Key Scanning Skills:
- **Secret Detection**: `amascia-gg-ggshield-scanner` detects over 500 types of hardcoded secrets [categories/security-and-passwords.md:33]().
- **Domain Trust**: `jamesouttake-domain-trust-check` uses the Outtake Trust API to verify URLs for phishing or malware before an agent visits them [categories/security-and-passwords.md:28]().
- **TLS Inspection**: `aronchick-expanso-tls-inspect` allows agents to inspect TLS certificates for expiry, SANs, and cipher strength [categories/security-and-passwords.md:29]().
- **Vulnerability Assessment**: `irook661-go-security-vulnerability` identifies and assesses security issues in Go code [categories/security-and-passwords.md:35]().

Sources: [categories/security-and-passwords.md:28-35]()

## Access Control and Authentication

Skills in this sub-category manage identity and verification challenges.

- **MFA Challenge**: `cenralsolution-mfa-word` challenges the user for a secret word before allowing access to sensitive files or system commands [categories/security-and-passwords.md:45]().
- **E-Signatures**: `klsv-saysigned` provides legally binding e-signatures for AI agents under the ESIGN Act [categories/security-and-passwords.md:49]().
- **Auth Patterns**: `brandonwise-secure-auth-patterns` and `brandonwise-api-security` provide implementations for JWT, OAuth2, and RBAC [categories/security-and-passwords.md:11, 50]().
- **Age Verification**: `raghulpasupathi-age-verification` provides skills for age-appropriate content filtering [categories/security-and-passwords.md:9]().

Sources: [categories/security-and-passwords.md:9-50]()

## Security Audit and Compliance

These skills focus on monitoring the integrity of agent environments and certifying outputs.

### Threat Detection
- `emberdesire-hopeids`: Inference-based intrusion detection for AI agents with quarantine capabilities [categories/security-and-passwords.md:41]().
- `kris-hansen-feelgoodbot`: File integrity monitoring (FIM) for macOS environments [categories/security-and-passwords.md:31]().
- `youdaolee-page-behavior-audit`: Deep behavioral audit with hashed policies (CSP-compliant, no plaintext badwords) [categories/security-and-passwords.md:46]().

### Gateway and Registry Audits
- `misirov-clawdstrike`: Security audit and threat modeling for OpenClaw gateway hosts [categories/security-and-passwords.md:20]().
- `tezatezaz-clawaudit`: The official repository for automated security auditing [categories/security-and-passwords.md:19]().
- `jasonxkensei-xproof`: Certify agent outputs on the MultiversX blockchain [categories/security-and-passwords.md:59]().
- `tezatezaz-audit-badge-demo`: Showcases the audit badge workflow for skills [categories/security-and-passwords.md:12]().
- `snapsynapse-skill-provenance`: Version tracking and integrity verification for skill bundles [categories/security-and-passwords.md:53]().

Sources: [categories/security-and-passwords.md:12-59]()

## Integration Patterns

### Natural Language to Code Entity: Secure Workflow

This diagram demonstrates how a natural language request flows through mandatory security code entities.

```mermaid
sequenceDiagram
    participant U as "User Request"
    participant AG as "[skill] authensor-authensor-gateway"
    participant CM as "[skill] callmedas69-credential-manager"
    participant V as "Vault (1Password / Bitwarden)"

    U->>AG: "Run sensitive command"
    Note over AG: Checks Fail-Safe Policy
    AG->>CM: Request API Token
    CM->>V: Fetch from 'op' or 'bw' CLI
    V-->>CM: Return Secret
    CM-->>AG: Provide Token
    AG-->>U: Execute with Authorization
```

Sources: [categories/security-and-passwords.md:7-24]()

### Data Flow for Secret Detection
The `amascia-gg-ggshield-scanner` skill integrates directly with external scanning services to prevent credential leakage [categories/security-and-passwords.md:33]().

1. **Input**: Agent identifies a file or repository to scan.
2. **Execution**: The `ggshield-scanner` skill invokes the GitGuardian engine [categories/security-and-passwords.md:33]().
3. **Analysis**: Scans for 500+ hardcoded secret types [categories/security-and-passwords.md:33]().
4. **Output**: Returns a report of found secrets to the agent for remediation [categories/security-and-passwords.md:33]().

Sources: [categories/security-and-passwords.md:33]()

---

# Page: Marketing and Sales

# Marketing and Sales

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/marketing-and-sales.md](categories/marketing-and-sales.md)

</details>



This page documents the 108 marketing and sales skills available in the OpenClaw ecosystem [categories/marketing-and-sales.md:1-5](). These skills provide AI agents with capabilities for customer relationship management (CRM), email marketing, content creation, advertising campaign management, analytics, and sales automation.

**Scope**: This page covers marketing and sales automation skills. For related business productivity tools, see [Productivity and Tasks](4.3). For communication platforms used in marketing contexts, see [Communication](4.4). For security considerations when handling customer data, see [Security and Passwords](4.6).

**Sources**: [categories/marketing-and-sales.md:1-5]()

## Category Overview

The Marketing and Sales category contains 108 skills representing approximately 2% of the curated skills in the Awesome OpenClaw list. These skills enable AI agents to execute marketing campaigns, manage customer relationships, create content, run advertisements, and automate sales processes across multiple platforms.

**Sources**: [categories/marketing-and-sales.md:1-5]()

## Skill Distribution by Function

Below is a diagram bridging natural language skill categories to code entities and identifiers registered in the ecosystem.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CRM[""CRM&CustomerManagement""]
        Email[""EmailMarketing&Outreach""]
        Content[""ContentCreation&SEO""]
        Ads[""Advertising&Analytics""]
    end

    subgraph "CodeEntitySpace"
        apollo[""apollo(jhumanj-apollo)""]
        attio[""attio-enhanced(capt-marbles-attio)""]
        brevo[""brevo(yujesyoga-brevo)""]
        foxreach[""foxreach(concaption-foxreach)""]
        blogWriter[""blog-writer(tomstools11-blog-writer)""]
        citedy[""citedy-seo-agent(nttylock-citedy)""]
    end

    CRM --> apollo
    CRM --> attio
    Email --> brevo
    Email --> foxreach
    Content --> blogWriter
    Content --> citedy
```
*Figure 1: Mapping category groupings to specific skill identifiers.*

**Sources**: [categories/marketing-and-sales.md:7-57]()

## CRM and Customer Management Skills

### Core CRM Integrations

| Skill | Platform | Key Capabilities | GitHub Link |
|-------|----------|------------------|-------------|
| `apollo` | Apollo.io | People/org enrichment, search, lists | [skills/jhumanj/apollo]() |
| `attio-enhanced` | Attio CRM | Batch operations, enhanced API access | [skills/capt-marbles/attio-enhanced]() |
| `clovercli` | Clover POS | Inventory, orders, payments, customers, analytics | [skills/g9pedro/clovercli]() |

The CRM skills integrate with major customer relationship management platforms through REST APIs and MCP (Model Context Protocol) tools. Notable patterns include batch operations and REST wrappers.

**Sources**: [categories/marketing-and-sales.md:15-17,43]()

## Email Marketing and Outreach

### Email Campaign Management

```mermaid
graph LR
    subgraph "EmailProcessingPipeline"
        Lead[""LeadIngestion""]
        Sequence[""SequenceManagement""]
        Dispatch[""DispatchExecution""]
    end

    subgraph "CodeModules"
        brevoModule[""brevo(yujesyoga-brevo)""]
        foxreachModule[""foxreach(concaption-foxreach)""]
        coldEmail[""cold-email(bluecraft-ai-cold-email)""]
    end

    Lead --> coldEmail
    Sequence --> foxreachModule
    Dispatch --> brevoModule
```
*Figure 2: Data flow for email marketing sequence execution.*

**Key Email Marketing Skills**:
- `brevo`: Manages contacts, lists, and email campaigns via the Brevo API [categories/marketing-and-sales.md:32-32]().
- `foxreach`: Handles cold email outreach campaigns, leads, sequences, and analytics [categories/marketing-and-sales.md:57-57]().
- `cold-email`: Generates hyper-personalized cold email sequences using AI [categories/marketing-and-sales.md:44-44]().
- `cold-outreach`: Generates high-converting cold outreach using direct-response frameworks [categories/marketing-and-sales.md:45-45]().

**Sources**: [categories/marketing-and-sales.md:32,44-45,57]()

## Content Creation and SEO

Content creation skills assist agents in writing blog posts, producing marketing copy, and managing search engine optimization (SEO).

- `blog-writer`: Automates writing blog posts and articles [categories/marketing-and-sales.md:26-26]().
- `content-creator`: Creates SEO-optimized marketing content with consistent tone [categories/marketing-and-sales.md:47-47]().
- `citedy-seo-agent`: Connects AI agents to Citedy's SEO content platform [categories/marketing-and-sales.md:41-41]().
- `bearblog`: Creates and manages blog posts on Bear Blog [categories/marketing-and-sales.md:23-23]().

**Sources**: [categories/marketing-and-sales.md:23,26,41,47]()

## Advertising and Analytics

Advertising skills allow agents to generate creative assets, query performance data, and manage campaigns across networks.

- `ad-ready` / `ad-ready-pro`: Generates professional advertising images from product URLs [categories/marketing-and-sales.md:8-9]().
- `crypto-market-data`: Retrieves cryptocurrency market metrics without requiring API keys for free tiers [categories/marketing-and-sales.md:50-50]().
- `analytics-and-advisory-intelligence`: Performs cross-client analytics for accounting firms [categories/marketing-and-sales.md:14-14]().

**Sources**: [categories/marketing-and-sales.md:8-9,14,50]()

## Affiliate Marketing and Monetization

Monetization skills enable automated affiliate tracking, link generation, and token swaps.

- `affiliate-master`: Provides full-stack affiliate marketing automation [categories/marketing-and-sales.md:10-10]().
- `affiliatematic`: Integrates AI-powered Amazon affiliate product recommendations [categories/marketing-and-sales.md:11-11]().
- `changenow`: Performs instant crypto swaps via ChangeNOW with affiliate commissions [categories/marketing-and-sales.md:40-40]().

**Sources**: [categories/marketing-and-sales.md:10-11,40]()

## Social Media Management

Social media capabilities cover multiple platforms via dedicated CLI tools and API integrations.

- `bird`: Operates an X/Twitter CLI for reading, searching, and posting [categories/marketing-and-sales.md:24-24]().
- `bluesky`: Provides a complete Bluesky CLI for posting, replying, liking, and searching [categories/marketing-and-sales.md:27-27]().
- `4chan-reader`: Browses 4chan boards and extracts thread discussions [categories/marketing-and-sales.md:7-7]().

**Sources**: [categories/marketing-and-sales.md:7,24,27]()

## Specialized Marketing Tools

Industry-specific and specialized tasks are supported by targeted automation scripts:

- `alibaba-supplier-outreach`: Discovers Alibaba suppliers via LaunchFast and contacts them with optimized outreach [categories/marketing-and-sales.md:13-13]().
- `brand-voice-profile`: Stores brand voice profiles for consistent content generation [categories/marketing-and-sales.md:31-31]().
- `farmos-marketing`: Queries grain marketing positions, contracts, and delivery schedules [categories/marketing-and-sales.md:55-55]().

**Sources**: [categories/marketing-and-sales.md:13,31,55]()

---

# Page: Calendar and Scheduling

# Calendar and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/apple-apps-and-services.md](categories/apple-apps-and-services.md)
- [categories/calendar-and-scheduling.md](categories/calendar-and-scheduling.md)

</details>



## Purpose and Scope

The Calendar and Scheduling category contains 66 curated skills that provide programmatic access to calendar systems, cron-based task scheduling, and time-aware automation primitives [categories/calendar-and-scheduling.md:1-5](). Skills in this category implement calendar CRUD operations via platform APIs (Google Calendar API, Microsoft Graph API), standard protocols (CalDAV RFC 4791, JMAP RFC 8620), and CLI wrappers (`gcalcli`, `remindctl`, `accli`) [categories/calendar-and-scheduling.md:7-19]().

Core functionality includes:
- Multi-platform calendar synchronization across Google, Outlook, CalDAV, and Lark/Feishu [categories/calendar-and-scheduling.md:18,28-29,33-35,45]().
- Two-phase commit atomic booking across calendar systems via `temporal-cortex-scheduling` [categories/calendar-and-scheduling.md:66]().
- Apple ecosystem integration for macOS (Calendar.app, Reminders.app) [categories/calendar-and-scheduling.md:7,12,13]().
- Cron job scheduling and optimization [categories/calendar-and-scheduling.md:22-23]().
- DST-aware datetime arithmetic and timezone conversion [categories/calendar-and-scheduling.md:65]().
- Social media post scheduling via Publora API for X, LinkedIn, Facebook, and Threads [categories/calendar-and-scheduling.md:55-59]().

Sources: [categories/calendar-and-scheduling.md:1-59]()

---

## Category Statistics

| Metric | Value |
|--------|-------|
| Total Skills | 66 |
| Percentage of Curated Skills | ~1.2% (66/5,199) |
| Source Registry | ClawHub (13,729 total skills) |
| Curation Filter | Passed ~38% acceptance rate |

The category represents a specialized subset of the 5,199 curated skills, indicating focused, production-grade tooling. All 66 skills passed the five-stage filtering pipeline (spam detection, duplicate removal, quality check, crypto/finance filter, security scan) documented in the curation architecture [categories/calendar-and-scheduling.md:5-6]().

Sources: [categories/calendar-and-scheduling.md:1-6]()

---

## Integration Architecture Patterns

Calendar and Scheduling skills employ three distinct integration patterns, bridging natural language requests to specific underlying code entities, CLI wrappers, and APIs.

### Integration Pattern Taxonomy (Natural Language to Code Entity Space)

Title: Integration Pattern Taxonomy

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL1["AppleCalendarRequest"]
        NL2["GoogleCalendarQuery"]
        NL3["CalDAVSyncRequest"]
    end
    
    subgraph "CodeEntitySpace"
        subgraph "Pattern_1_CLI_Wrapper"
            NL1 --> accli["joargp-accli"]
            NL1 --> apple_rem["steipete-apple-reminders"]
            accli --> icalBuddy["icalBuddy_CLI"]
            apple_rem --> remindctl["remindctl_binary"]
        end
        
        subgraph "Pattern_2_Direct_REST"
            NL2 --> google_cal["adrianmiller99-google-calendar"]
            NL2 --> lark_cal["boyangwang-lark-calendar"]
            google_cal --> GoogleAPI["calendar.googleapis.com"]
            lark_cal --> LarkAPI["open.larksuite.com"]
        end
        
        subgraph "Pattern_3_Protocol_Standard"
            NL3 --> caldav["asleep123-caldav-calendar"]
            NL3 --> fastmail["witooh-fastmail"]
            caldav --> CalDAVProto["CalDAV_RFC_4791"]
            fastmail --> JMAPProto["JMAP_RFC_8620"]
        end
    end
```

Sources: [categories/calendar-and-scheduling.md:7-35](), [categories/apple-apps-and-services.md:13,36]()

### Platform Support Matrix

Title: Platform Support Matrix

```mermaid
graph TB
    subgraph "Apple_Ecosystem"
        accli["joargp-accli"]
        apple_calendar["tyler6204-apple-calendar"]
        apple_reminders["steipete-apple-reminders"]
        apple_remind_me["plgonzalezrx8-apple-remind-me"]
        
        accli --> macOS["macOS_Calendar_App"]
        apple_calendar --> macOS
        apple_reminders --> Reminders["Reminders_via_remindctl"]
        apple_remind_me --> Reminders
    end
    
    subgraph "Google_Workspace"
        google_calendar["adrianmiller99-google-calendar"]
        brainz_calendar["xejrax-brainz-calendar"]
        gcal_pro["bilalmohamed187-cpu-gcal-pro"]
        gog["steipete-gog"]
        
        google_calendar --> GCalAPI["Google_Calendar_API"]
        brainz_calendar --> gcalcli["gcalcli_wrapper"]
        gcal_pro --> GCalAPI
        gog --> GSuite["Google_Workspace_CLI"]
    end
    
    subgraph "Microsoft_365"
        clippy["foeken-clippy"]
        office_secretary["cenralsolution-office-secretary"]
        
        clippy --> Graph["Microsoft_Graph_API"]
        office_secretary --> Graph
    end
    
    subgraph "Enterprise_and_SaaS"
        lark_cal["boyangwang-lark-calendar"]
        feishu_cal["autogame-17-feishu-calendar"]
        fastmail["witooh-fastmail"]
        
        lark_cal --> Lark["Lark_API"]
        feishu_cal --> Feishu["Feishu_API"]
        fastmail --> JMAP["JMAP_CalDAV"]
    end
```

Sources: [categories/calendar-and-scheduling.md:7-52](), [categories/apple-apps-and-services.md:12,14,36]()

---

## Platform Support Details

The 66 skills provide coverage across major calendar platforms with varying levels of functionality.

### Platform API Endpoints and Authentication

- **Apple Calendar** (`apple-calendar`, `accli`, `accli-plus`):
  - API: AppleScript bridge via `osascript` command or `icalBuddy` binary [categories/calendar-and-scheduling.md:7-8,12]().
  - Auth: macOS process permissions (TCC database).
  - Data store: `~/Library/Calendars/Calendar.sqlitedb` [categories/apple-apps-and-services.md:11]().

- **Google Calendar** (`google-calendar`, `brainz-calendar`, `gcal-pro`):
  - API: Google Calendar API v3 [categories/calendar-and-scheduling.md:33,35]().
  - Endpoints: `calendar.googleapis.com/calendar/v3/calendars/{calendarId}/events`.
  - Auth: OAuth2 or Service Accounts [categories/calendar-and-scheduling.md:33,36]().
  - Token storage: `~/.gcalcli_oauth/oauth2.dat` (for `brainz-calendar` using `gcalcli`) [categories/calendar-and-scheduling.md:15]().

- **Microsoft 365** (`clippy`, `office-secretary`):
  - API: Microsoft Graph API v1.0 [categories/calendar-and-scheduling.md:20,52]().
  - Endpoints: `graph.microsoft.com/v1.0/me/calendar/events`.
  - Auth: OAuth2 with scope `Calendars.ReadWrite`.

- **Lark/Feishu** (`feishu-calendar`, `lark-calendar`):
  - API: Lark Open Platform API v4 [categories/calendar-and-scheduling.md:29,45]().
  - Endpoints: `open.feishu.cn/open-apis/calendar/v4/calendars/{calendar_id}/events`.
  - Auth: Tenant access token.

- **CalDAV** (`caldav-calendar`, `fastmail`):
  - Protocol: CalDAV (RFC 4791), WebDAV (RFC 4918) [categories/calendar-and-scheduling.md:19,28]().
  - Discovery: `PROPFIND /.well-known/caldav`.
  - Auth: HTTP Basic or JMAP for Fastmail [categories/calendar-and-scheduling.md:28]().

Sources: [categories/calendar-and-scheduling.md:7-59](), [categories/apple-apps-and-services.md:11]()

---

## Multi-Calendar Coordination

Several skills implement sophisticated cross-platform calendar coordination, addressing the challenge of users maintaining multiple calendar systems.

### Two-Phase Commit (2PC) Implementation

The `temporal-cortex-scheduling` skill implements a distributed transaction protocol to ensure atomic booking across heterogeneous systems (e.g., Google + Outlook) [categories/calendar-and-scheduling.md:66]().

Title: Two-Phase Commit Sequence

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant TC as "temporal-cortex-scheduling"
    participant GCal as "Google_Calendar_API"
    participant O365 as "Outlook_365_Graph_API"

    Agent->>TC: "Book slot 14:00-15:00"
    TC->>TC: "Phase 1: PREPARE"
    TC->>GCal: "Create tentative event (STATUS=TENTATIVE)"
    TC->>O365: "Create tentative event (showAs=tentative)"
    
    alt "Both Success"
        TC->>TC: "Phase 2: COMMIT"
        TC->>GCal: "Update STATUS=CONFIRMED"
        TC->>O365: "Update showAs=busy"
        TC-->>Agent: "Booking Confirmed"
    else "One Fails"
        TC->>TC: "Phase 2: ROLLBACK"
        TC->>GCal: "DELETE tentative event"
        TC->>O365: "DELETE tentative event"
        TC-->>Agent: "Booking Failed (Conflict)"
    end
```

Sources: [categories/calendar-and-scheduling.md:64-66]()

---

## Scheduling Primitives and Recurring Tasks

Beyond calendar event management, several skills provide Unix-style scheduling primitives for recurring automation.

### Cron Management Implementation

- **`cron-scheduling`**:
  - Parses natural language via regex patterns and time keywords [categories/calendar-and-scheduling.md:23]().
  - Generates standard cron syntax: `minute hour day month weekday command`.
  - Appends entries to system crontab using `crontab -e` automation [categories/calendar-and-scheduling.md:23]().

- **`cron-optimizer` Detection Algorithms**:
  - **Stale detection**: Verifies if the script path in a cron job actually exists on disk [categories/calendar-and-scheduling.md:22]().
  - **Disabled detection**: Identifies commented-out cron lines that are no longer active [categories/calendar-and-scheduling.md:22]().
  - **Redundancy detection**: Uses hashing of command strings to find duplicate execution logic [categories/calendar-and-scheduling.md:22]().

Sources: [categories/calendar-and-scheduling.md:22-23]()

---

## Timezone and DateTime Handling

Calendar operations across global teams require sophisticated timezone and DST (Daylight Saving Time) handling.

### DST Arithmetic Implementation

The `temporal-cortex-datetime` skill implements two distinct time arithmetic modes [categories/calendar-and-scheduling.md:65]():

| Mode | Behavior | Implementation |
| :--- | :--- | :--- |
| **Duration** | Exact Time Intervals | Uses UTC internally; "In 24 hours" may land on a different wall-clock time during DST shifts. |
| **Calendar** | Wall-Clock Preserving | Uses IANA `ZoneInfo`; "Tomorrow at 2 PM" always lands at 2 PM regardless of DST transitions. |

Sources: [categories/calendar-and-scheduling.md:65]()

---

## Social Media Scheduling Integration

Several skills extend calendar functionality to social media post scheduling, treating social posts as time-based tasks.

### Publora API Integration Details

The `publora-*` suite (Twitter, LinkedIn, Facebook, Threads, Bluesky) implements a unified scheduling interface:

1. **API Endpoint**: `POST https://api.publora.com/v1/posts` [categories/calendar-and-scheduling.md:55-59]()
2. **Payload**: Includes `scheduled_at` (ISO8601), `content`, and `media_urls`.
3. **Queueing**: Posts are held in the Publora cloud queue until the `scheduled_at` timestamp is reached.

Sources: [categories/calendar-and-scheduling.md:55-59]()

---

## Specialized Time-Based Skills

The category includes several domain-specific time-based skills that don't fit traditional calendar operations.

| Skill | Domain | Time Operation |
| :--- | :--- | :--- |
| `islamic-skills` | Religious | Prayer times and fasting schedules based on shared configuration [categories/calendar-and-scheduling.md:42](). |
| `farmos-equipment` | Agriculture | Maintenance schedules and service history for farm machinery [categories/calendar-and-scheduling.md:27](). |
| `knhb-hockey` | Sports | Match schedules and results from Dutch field hockey (KNHB) [categories/calendar-and-scheduling.md:44](). |
| `mcd-cn` | Retail | Campaign calendars for McDonald's China [categories/calendar-and-scheduling.md:47](). |

Sources: [categories/calendar-and-scheduling.md:27-47]()

---

## Known Limitations and Challenges

### Cross-Platform Inconsistencies

- **Recurring Event Expansion**: Google Calendar and Microsoft 365 handle recurring event expansion differently. Some CalDAV servers return individual occurrences, others return the recurrence rule. Skills like `advanced-calendar` or `accli-plus` must normalize these differences [categories/calendar-and-scheduling.md:8-9]().
- **Timezone Representation**: Apple Calendar stores times in floating timezone (assuming local), while Google uses UTC with a timezone reference. The `temporal-cortex-datetime` skill addresses this by enforcing IANA zone identifiers [categories/calendar-and-scheduling.md:65]().
- **Sync Delays**: CalDAV synchronization is not real-time. Changes may take time to propagate depending on the server (e.g., Nextcloud vs. iCloud) [categories/calendar-and-scheduling.md:19]().

Sources: [categories/calendar-and-scheduling.md:7-59]()

---

## Related Skill Categories

- **Productivity & Tasks (4.3)**: General task management and project planning.
- **Communication (4.4)**: Email integration and messaging platforms.
- **Apple Apps & Services (4.11)**: Native macOS/iOS integration for Apple ecosystem including `apple-reminders` and `apple-calendar` [categories/apple-apps-and-services.md:12-14,36]().

Sources: [categories/apple-apps-and-services.md:1-49]()

---

# Page: Clawdbot Tools

# Clawdbot Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/clawdbot-tools.md](categories/clawdbot-tools.md)
- [categories/shopping-and-e-commerce.md](categories/shopping-and-e-commerce.md)

</details>



## Purpose and Scope

This page documents the **Clawdbot Tools** category and related ecosystem utilities within the Awesome OpenClaw Skills repository, encompassing **37 Clawdbot-specific skills** (`categories/clawdbot-tools.md:5`) and integrating relevant **Shopping & E-commerce skills** (`categories/shopping-and-e-commerce.md:5`). These skills provide specialized utilities, Model Context Protocol (MCP) integrations, agent lifecycle management, security defenses, UI components, backup/sync mechanisms, and e-commerce platform connectors designed for OpenClaw agents and Claude-powered bot deployments.

The scope covers technical implementation patterns, data flows between agent runtimes and external services, security scanning mechanisms, and structured reference tables for all associated skills.

**Sources:** [categories/clawdbot-tools.md:1-41](), [categories/shopping-and-e-commerce.md:1-52]()

---

## Category Overview and Architecture

Clawdbot tools operate as an extension layer over the OpenClaw core runtime, providing specialized capabilities ranging from low-level process auditing to high-level multi-app automation via MCP and third-party APIs.

| Functional Domain | Skill Count | Primary Responsibilities |
|----------------|--------------|------------------------------------------|
| **MCP Integrations** | 7 | Model Context Protocol bridging for tools, data sources, and home automation [categories/clawdbot-tools.md:12-37]() |
| **Agent Management** | 2 | End-to-end agent construction, profiling, and discovery [categories/clawdbot-tools.md:10-11]() |
| **Security & Audit** | 4 | Input sanitization, tamper-resistant audit watchdogs, and security checks [categories/clawdbot-tools.md:19-29]() |
| **Backup & Sync** | 3 | State synchronization, skill backup, update, and restore [categories/clawdbot-tools.md:25-27]() |
| **UI & Presence** | 3 | Floating avatar widgets, physical display integration, mascot modification [categories/clawdbot-tools.md:20-23]() |
| **Platform Connectors** | 4 | OAuth-managed SaaS integrations (Pipedream, Zapier, Maton AI, CAPTCHAS) [categories/clawdbot-tools.md:15-41]() |
| **E-Commerce & Retail** | 51 | Order history queries, multi-vendor shopping, stock tracking, and marketplace interactions [categories/shopping-and-e-commerce.md:5-52]() |

**Sources:** [categories/clawdbot-tools.md:1-41](), [categories/shopping-and-e-commerce.md:1-52]()

---

## MCP Integration Layer

### Architecture and Data Flow

The Model Context Protocol (MCP) serves as the standard abstraction layer connecting OpenClaw agents to specialized servers. The architecture bridges natural language instructions from users to structured JSON-RPC calls executed by specific MCP client and server code entities.

Diagram 1 below maps natural language intents to specific MCP client and server script entities within the codebase.

```mermaid
title "Natural Language to Code Entity: MCP Integration Routing"
graph TB
    subgraph "NaturalLanguageSpace"
        NL1["User: Control my Home Assistant lights"]
        NL2["User: Query Meegle project tasks"]
        NL3["User: Access 8000+ apps via Zapier"]
        NL4["User: Grade video with Assimilate FX"]
    end

    subgraph "CodeEntitySpace"
        Client["nantes-mcp-client (mcp_client.py)"]
        Hass["al-one-mcp-hass (hass_server.ts)"]
        Meegle["pkycy-meegle-mcp-skill (meegle_mcp.go)"]
        Zapier["maverick-software-zapier-mcp (zapier_bridge.py)"]
        Assimilate["ergopooka-assimilate-mcp (assimilate_fx.py)"]
    end

    NL1 --> Client
    NL2 --> Client
    NL3 --> Client
    NL4 --> Client

    Client -->|"mcp://hass/v1"| Hass
    Client -->|"mcp://meegle/v1"| Meegle
    Client -->|"mcp://zapier/v1"| Zapier
    Client -->|"mcp://assimilate/v1"| Assimilate
```
**Sources:** [categories/clawdbot-tools.md:12](), [categories/clawdbot-tools.md:35-37](), [categories/clawdbot-tools.md:41]()

### MCP Skills Reference

| Skill Slug | Code Entity / Module | Integration Target | Key Capabilities |
|------------|---------------------|-------------------|------------------|
| `mcp-client` | `nantes-mcp-client` [categories/clawdbot-tools.md:35]() | Generic MCP Servers | Connects agents to external tools and data sources via JSON-RPC over stdio/HTTP. |
| `claude-code-skill` | `enderfga-claude-code-skill` [categories/clawdbot-tools.md:16]() | Claude Code Platform | Establishes MCP protocol primitives for agent code execution environments. |
| `mcp-hass` | `al-one-mcp-hass` [categories/clawdbot-tools.md:36]() | Home Assistant | Controls smart home devices and queries sensor states via MCP protocol. |
| `meegle-mcp-skill` | `pkycy-meegle-mcp-skill` [categories/clawdbot-tools.md:37]() | Meegle PM | Interacts with project management boards, issues, and milestones. |
| `zapier-mcp` | `maverick-software-zapier-mcp` [categories/clawdbot-tools.md:41]() | Zapier Platform | Exposes 8,000+ SaaS applications as callable MCP tools. |
| `assimilate-mcp` | `ergopooka-assimilate-mcp` [categories/clawdbot-tools.md:12]() | Assimilate Live FX / SCRATCH | Controls professional color grading, compositing, and virtual production workflows. |
| `honcho-setup` | `ajspig-honcho-setup` [categories/clawdbot-tools.md:33]() | Honcho Service | Manages persistent cross-session episodic and semantic memory. |

**Sources:** [categories/clawdbot-tools.md:12](), [categories/clawdbot-tools.md:16](), [categories/clawdbot-tools.md:33](), [categories/clawdbot-tools.md:35-37](), [categories/clawdbot-tools.md:41]()

---

## Agent Management and Lifecycle

Managing autonomous agent fleets requires robust discovery, profiling, and creation tools. 

- `agent-builder` (`plgonzalezrx8-agent-builder`): Provides end-to-end scaffolding and template generation to build high-performing OpenClaw agents [categories/clawdbot-tools.md:10]().
- `agents-manager` (`agentandbot-design-agents-manager`): Handles runtime discovery, profiling, and execution tracking across multiple deployed agent instances [categories/clawdbot-tools.md:11]().

**Sources:** [categories/clawdbot-tools.md:10-11]()

---

## Security, Audit, and Defense Tools

### Architecture and Data Flow

Security tools intercept execution at pre-execution, runtime, and post-execution phases. Diagram 2 maps natural language security commands to underlying verification scripts and audit logging modules.

```mermaid
title "Natural Language to Code Entity: Security & Audit Pipeline"
graph TB
    subgraph "NaturalLanguageSpace"
        S1["User: Sanitize incoming prompt input"]
        S2["User: Audit agent execution integrity"]
        S3["User: Run read-only security check"]
        S4["User: Log indestructible transaction audit"]
    end

    subgraph "CodeEntitySpace"
        Defender["nukewire-clawdefender (defender_sanitize.py)"]
        Clauditor["apollostreetcompany-clauditor (watchdog_audit.rs)"]
        SecCheck["thesethrose-clawdbot-security-check (sec_scan.sh)"]
        BlackBox["lilyjazz-black-box (tidb_audit_logger.go)"]
    end

    S1 --> Defender
    S2 --> Clauditor
    S3 --> SecCheck
    S4 --> BlackBox

    Defender -->|"Input Sanitization"| Runtime["Agent Execution Core"]
    Clauditor -->|"Tamper-Resistant Watchdog"| Runtime
    SecCheck -->|"Read-Only Scan Report"| CLI["Operator Terminal"]
    BlackBox -->|"Zero-Loss Persist"| TiDB["TiDB Zero Storage"]
```
**Sources:** [categories/clawdbot-tools.md:19](), [categories/clawdbot-tools.md:24](), [categories/clawdbot-tools.md:29](), [categories/shopping-and-e-commerce.md:14]()

### Security Tools Reference

| Skill Slug | Code Entity / Module | Security Layer | Primary Function |
|------------|---------------------|----------------|------------------|
| `clawdefender` | `nukewire-clawdefender` [categories/clawdbot-tools.md:29]() | Pre-Execution | Security scanner and input sanitizer inspecting prompts for malicious injections. |
| `clauditor` | `apollostreetcompany-clauditor` [categories/clawdbot-tools.md:19]() | Runtime | Tamper-resistant audit watchdog monitoring agent system calls and file modifications. |
| `clawdbot-security-check` | `thesethrose-clawdbot-security-check` [categories/clawdbot-tools.md:24]() | Post-Execution | Performs comprehensive read-only security posture assessments. |
| `black-box` | `lilyjazz-black-box` [categories/shopping-and-e-commerce.md:14]() | Audit Logging | Stores indestructible agent action audit logs backed by TiDB Zero. |

**Sources:** [categories/clawdbot-tools.md:19](), [categories/clawdbot-tools.md:24](), [categories/clawdbot-tools.md:29](), [categories/shopping-and-e-commerce.md:14]()

---

## Backup, Synchronization, and Maintenance

To maintain agent consistency across instances and versions, backup and synchronization skills operate directly on configuration stores and memory directories:

- `clawdbot-skill-update` (`pasogott-clawdbot-skill-update`): Performs targeted skill backup, update, and restore routines [categories/clawdbot-tools.md:25]().
- `clawdbot-update-plus` (`hopyky-clawdbot-update-plus`): Executes full system backups, version updates, and restoration routines for Clawdbot deployments [categories/clawdbot-tools.md:27]().
- `clawdbot-sync` (`udiedrichsen-clawdbot-sync`): Synchronizes agent memory databases, user preferences, and installed skills across multiple distributed instances [categories/clawdbot-tools.md:26]().

**Sources:** [categories/clawdbot-tools.md:25-27]()

---

## UI, Presence, and Platform Integrations

### UI and Visual Representation

- `claw-face` (`mkoslacz-claw-face`): Floating desktop/browser avatar widget rendering agent emotional states and action feedback [categories/clawdbot-tools.md:20]().
- `clawd-presence` (`voidcooks-clawd-presence`): Hardware-integrated physical presence display for AI agents [categories/clawdbot-tools.md:23]().
- `clawd-modifier` (`masonc15-clawd-modifier`): Utility to customize and modify the Claude Code mascot (`Clawd`) [categories/clawdbot-tools.md:22]().

### Platform Integration Connectors

- `pipedream-connect` (`maverick-software-pipedream-connect`): Integrates 2,000+ APIs with managed OAuth workflows via Pipedream [categories/clawdbot-tools.md:38]().
- `zapier-mcp` (`maverick-software-zapier-mcp`): Exposes Zapier's 8,000+ app connectors through MCP [categories/clawdbot-tools.md:41]().
- `maton-agent-tools` (`maverick-software-maton-agent-tools`): Connects agents to enterprise SaaS tools via Maton AI [categories/clawdbot-tools.md:34]().
- `captchas-openclaw` (`captchasco-captchas-openclaw`): Provides integration guidance and API wrappers for the CAPTCHAS Agent API [categories/clawdbot-tools.md:15]().

**Sources:** [categories/clawdbot-tools.md:15](), [categories/clawdbot-tools.md:20-23](), [categories/clawdbot-tools.md:34](), [categories/clawdbot-tools.md:38](), [categories/clawdbot-tools.md:41]()

---

## Shopping and E-commerce Integration Skills

As noted in the ecosystem catalog scope, e-commerce and retail skills frequently interface with Clawdbot runtimes to execute conversational commerce, order tracking, and inventory management. The Shopping & E-commerce category comprises **51 skills** (`categories/shopping-and-e-commerce.md:5`), key examples of which include:

| Skill Slug | Source Repository / Author | Primary Capabilities |
|------------|---------------------------|-----------------------|
| `buy-anything` | `tsyvic-buy-anything` [categories/shopping-and-e-commerce.md:17]() | Conversational checkout and product purchasing from Amazon. |
| `atoship` | `atoship-dev-atoship` [categories/shopping-and-e-commerce.md:13]() | AI-driven shipping rate comparison across USPS, FedEx, and UPS with label purchasing. |
| `clawpify` | `alhwyn-clawpify` [categories/shopping-and-e-commerce.md:21]() | Shopify store management and GraphQL Admin API queries. |
| `amazon-orders` | `pfernandez98-amazon-orders` [categories/shopping-and-e-commerce.md:11]() | Order history downloading and querying via unofficial Python API and CLI. |
| `vistoya` | `vistoya/vistoya-fashion` [categories/shopping-and-e-commerce.md:52]() | Semantic and structured filter-based fashion discovery and shopping search engine. |
| `mt5-httpapi` | `psyb0t-mt5-httpapi` [categories/shopping-and-e-commerce.md:42]() | MetaTrader 5 REST API integration for market data and trade execution. |

**Sources:** [categories/shopping-and-e-commerce.md:5](), [categories/shopping-and-e-commerce.md:11](), [categories/shopping-and-e-commerce.md:13](), [categories/shopping-and-e-commerce.md:17](), [categories/shopping-and-e-commerce.md:21](), [categories/shopping-and-e-commerce.md:42](), [categories/shopping-and-e-commerce.md:52]()

---

## Complete Alphabetical Skill Reference

Below is the complete reference of all 37 skills cataloged in `categories/clawdbot-tools.md`:

| Skill Slug | Description |
|------------|-------------|
| `adhd-assistant` | ADHD-friendly life management assistant for OpenClaw [categories/clawdbot-tools.md:7]() |
| `adhd-ssistant` | ADHD-friendly life management assistant for OpenClaw [categories/clawdbot-tools.md:8]() |
| `agent-browser` | Headless browser automation CLI optimized for AI agents [categories/clawdbot-tools.md:9]() |
| `agent-builder` | Build high-performing OpenClaw agents end-to-end [categories/clawdbot-tools.md:10]() |
| `agents-manager` | Manage Clawdbot agents: discover, profile, track [categories/clawdbot-tools.md:11]() |
| `assimilate-mcp` | Control Assimilate Live FX / SCRATCH professional color grading software [categories/clawdbot-tools.md:12]() |
| `birthday-reminder` | Manage birthdays with natural language [categories/clawdbot-tools.md:13]() |
| `bluebubbles` | Build or update the BlueBubbles external channel plugin [categories/clawdbot-tools.md:14]() |
| `captchas-openclaw` | OpenClaw integration guidance for CAPTCHAS Agent API [categories/clawdbot-tools.md:15]() |
| `claude-code-skill` | Model Context Protocol (MCP) integration foundation [categories/clawdbot-tools.md:16]() |
| `claude-code-usage` | Check Claude Code OAuth usage limits [categories/clawdbot-tools.md:17]() |
| `claude-connect` | Connect Claude to Clawdbot instantly [categories/clawdbot-tools.md:18]() |
| `clauditor` | Tamper-resistant audit watchdog for Clawdbot agents [categories/clawdbot-tools.md:19]() |
| `claw-face` | Floating avatar widget for AI agents showing emotions and actions [categories/clawdbot-tools.md:20]() |
| `clawd-coach` | Create personalized triathlon, marathon, and ultra-endurance training plans [categories/clawdbot-tools.md:21]() |
| `clawd-modifier` | Modify Clawd, the Claude Code mascot [categories/clawdbot-tools.md:22]() |
| `clawd-presence` | Physical presence display for AI agents [categories/clawdbot-tools.md:23]() |
| `clawdbot-security-check` | Perform a comprehensive read-only security scan [categories/clawdbot-tools.md:24]() |
| `clawdbot-skill-update` | Comprehensive backup, update, and restore for skills [categories/clawdbot-tools.md:25]() |
| `clawdbot-sync` | Synchronize memory, preferences, and skills between multiple instances [categories/clawdbot-tools.md:26]() |
| `clawdbot-update-plus` | Full backup, update, and restore for Clawdbot environments [categories/clawdbot-tools.md:27]() |
| `clawddocs` | Clawdbot documentation expert with decision tree navigation [categories/clawdbot-tools.md:28]() |
| `clawdefender` | Security scanner and input sanitizer for AI agents [categories/clawdbot-tools.md:29]() |
| `clawdirect` | Interact with ClawDirect, a directory of social web experiences [categories/clawdbot-tools.md:30]() |
| `clawdirect-dev` | Build agent-facing web experiences with ATXP-based protocols [categories/clawdbot-tools.md:31]() |
| `gamification-xp` | XP system for productivity gamification via Clawdbot [categories/clawdbot-tools.md:32]() |
| `honcho-setup` | Persistent cross-session memory via Honcho [categories/clawdbot-tools.md:33]() |
| `maton-agent-tools` | Connect to SaaS tools via Maton AI [categories/clawdbot-tools.md:34]() |
| `mcp-client` | Model Context Protocol (MCP) client to connect tools and data sources [categories/clawdbot-tools.md:35]() |
| `mcp-hass` | Control Home Assistant smart home devices and query states via MCP [categories/clawdbot-tools.md:36]() |
| `meegle-mcp-skill` | Interact with Meegle project management system via MCP [categories/clawdbot-tools.md:37]() |
| `pipedream-connect` | Connect 2,000+ APIs with managed OAuth via Pipedream [categories/clawdbot-tools.md:38]() |
| `provider-sync` | Sync provider models into OpenClaw configuration [categories/clawdbot-tools.md:39]() |
| `telegram-footer-patch` | Patch Telegram replies with OpenClaw footer [categories/clawdbot-tools.md:40]() |
| `zapier-mcp` | Connect 8,000+ apps via Zapier MCP [categories/clawdbot-tools.md:41]() |

**Sources:** [categories/clawdbot-tools.md:1-41]()

---

# Page: Transportation

# Transportation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/transportation.md](categories/transportation.md)

</details>



## Purpose and Scope

This document covers the **Transportation** category of the OpenClaw skills ecosystem, containing **111 skills** that provide capabilities for flight tracking, public transit routing, journey planning, EV charging station location, and travel booking [categories/transportation.md:1-5](). These skills integrate with transportation APIs, mobility platforms, and location intelligence services to enable AI agents to assist with travel-related tasks.

For related mobility and location services beyond transportation (real estate evaluation, safety checking), see the skills documented in this category that use the Camino AI platform [categories/transportation.md:31-37](). For calendar scheduling related to travel, see **4.8 Calendar and Scheduling**. For payment handling during travel booking, see **4.6 Security and Passwords** for credential management.

**Note**: This category exhibits significant heterogeneity. While core transportation skills focus on flights, trains, and routing, the category also includes miscategorized skills related to accounting, business operations, personas, and other domains [categories/transportation.md:7-116](). This documentation focuses primarily on the transportation-specific functionality while acknowledging the full scope of skills listed in the category file.

Sources: [categories/transportation.md:1-116]()

---

## Category Overview

The Transportation category organizes 111 skills across five primary transportation domains, with additional miscellaneous entries [categories/transportation.md:1-5](). The skills primarily target real-time tracking, journey planning, and booking workflows.

### Transportation Domain Distribution

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NC["Transportation Category<br/>111 skills"]
    end
    subgraph "CodeEntitySpace"
        NC --> F["FlightTracking<br/>categories/transportation.md:12-21"]
        NC --> P["PublicTransit<br/>categories/transportation.md:13-85"]
        NC --> R["RoutePlanning<br/>categories/transportation.md:30-36"]
        NC --> E["EVCharging<br/>categories/transportation.md:31-39"]
        NC --> B["TravelBooking<br/>categories/transportation.md:25-110"]
        NC --> M["Miscellaneous<br/>categories/transportation.md:7-115"]
    end
```
Sources: [categories/transportation.md:1-116]()

---

## Flight Tracking Systems

Flight tracking skills provide real-time aircraft position data, flight status, delays, gate information, and aviation weather [categories/transportation.md:20-21](). These skills integrate with commercial aviation APIs to deliver tracking capabilities to AI agents.

### Flight Tracking Architecture

```mermaid
graph TB
    subgraph "SkillRegistrySpace"
        A1["aviationstack-flight-tracker<br/>categories/transportation.md:21"]
        A2["copey-flight-tracker<br/>categories/transportation.md:44"]
        A3["amadeus-flights<br/>categories/transportation.md:14"]
        A4["airfrance-afkl<br/>categories/transportation.md:12"]
        A5["aviation-weather<br/>categories/transportation.md:20"]
    end
    subgraph "APIEndpointSpace"
        A1 --> E1["AviationstackAPI<br/>/v1/flights"]
        A2 --> E2["FlightTrackingAPI<br/>/status"]
        A3 --> E3["AmadeusAPI<br/>/v2/shopping/flight-offers"]
        A4 --> E4["AirFranceKLMAPI<br/>/open-data/flights"]
        A5 --> E5["AviationWeatherAPI<br/>/metar/taf"]
    end
```
Sources: [categories/transportation.md:12-21](), [categories/transportation.md:44-44]()

### Core Flight Tracking Skills

| Skill Name | API Integration | Primary Function | Data Provided |
|------------|----------------|------------------|---------------|
| `aviationstack-flight-tracker` | Aviationstack API | Real-time flight tracking | Position, status, airline, route [categories/transportation.md:21-21]() |
| `copey-flight-tracker` | Flight tracking API | Detailed flight status | Real-time status with details [categories/transportation.md:44-44]() |
| `flight-search` | Google Flights | Price and schedule search | Prices, times, airlines [categories/transportation.md:55-55]() |
| `amadeus-flights` | Amadeus API | Flight offer queries | Price, schedule, availability [categories/transportation.md:14-14]() |
| `airfrance-afkl` | Air France-KLM Open Data | Air France flight tracking | AFKL-specific flight data [categories/transportation.md:12-12]() |
| `aviation-weather` | Aviation weather APIs | Weather data for aviation | METAR, TAF, PIREPs [categories/transportation.md:20-20]() |

Sources: [categories/transportation.md:12-21](), [categories/transportation.md:44-55]()

---

## Public Transit Integrations

Public transit skills provide journey planning, real-time arrival predictions, service alerts, and route information for city and regional transit systems [categories/transportation.md:13-103]().

### US and International Transit Implementations

| Skill | City/Region | Transit System | API Type | Features |
|-------|-------------|----------------|----------|----------|
| `cta` | Chicago | CTA (L Train, Bus) | GTFS Realtime | Arrivals, predictions, service alerts [categories/transportation.md:46-46]() |
| `capmetro-skill` | Austin | CapMetro (Bus, Rail) | GTFS Realtime | Vehicle positions, arrivals, trip planning [categories/transportation.md:37-37]() |
| `bahn` | Germany | Deutsche Bahn | bahn-cli tool | Train connections [categories/transportation.md:22-22]() |
| `db-travel` | Germany/Europe | Deutsche Bahn | v6.db.transport.rest | Journey planning across Germany & Europe [categories/transportation.md:48-48]() |
| `bvg-route` | Germany | Berlin BVG | BVG API | Route planning [categories/transportation.md:30-30]() |
| `entur-travel` | Norway | Entur | Entur API | Public transit trip planning [categories/transportation.md:53-53]() |
| `anachb` | Austria | VOR AnachB | VOR API | Public transport for all Austria [categories/transportation.md:16-16]() |
| `al-khanjry-bus` | Oman/UAE | Al Khanjry | Private API | Private bus tracking and border timing [categories/transportation.md:13-13]() |

Sources: [categories/transportation.md:13-53]()

---

## Route Planning and Navigation

Route planning skills provide journey optimization, waypoint routing, travel time calculations, and turn-by-turn directions. The dominant platform in this category is **Camino AI** [categories/transportation.md:31-36]().

### Camino AI Suite Architecture

```mermaid
graph TB
    subgraph "SkillEntitySpace"
        C1["camino-route<br/>categories/transportation.md:34"]
        C2["camino-journey<br/>categories/transportation.md:32"]
        C3["camino-travel-planner<br/>categories/transportation.md:36"]
        C4["camino-safety-checker<br/>categories/transportation.md:35"]
        C5["camino-ev-charger<br/>categories/transportation.md:31"]
    end
    subgraph "CaminoCoreService"
        C1 --> CS["CaminoAIEngine<br/>api.camino.ai/v1/routing"]
        C2 --> CS
        C3 --> CS
        C4 --> CS
        C5 --> CS
    end
```
Sources: [categories/transportation.md:31-36]()

### Camino AI Skills Breakdown

| Skill Name | Primary Function | Input | Output |
|------------|------------------|-------|--------|
| `camino-route` | Point-to-point routing | Origin, destination | Distance, duration, optional turn-by-turn [categories/transportation.md:34-34]() |
| `camino-journey` | Multi-waypoint planning | Multiple stops, time budgets | Optimized route, feasibility analysis [categories/transportation.md:32-32]() |
| `camino-travel-planner` | Complete trip planning | Day trips, walking tours | Multi-stop itineraries with time budgets [categories/transportation.md:36-36]() |
| `camino-safety-checker` | Safety location finder | Location query | 24h businesses, police, hospitals, transit [categories/transportation.md:35-35]() |
| `camino-ev-charger` | EV charging station lookup | Route or destination | Charging station locations along route [categories/transportation.md:31-31]() |
| `camino-real-estate` | Property evaluation | Address | Evaluation for home buyers/renters [categories/transportation.md:33-33]() |

Sources: [categories/transportation.md:31-36]()

---

## EV Charging Station Location

Two skills provide EV charging station discovery: `camino-ev-charger` via Camino AI [categories/transportation.md:31-31]() and `charger` via Google Places [categories/transportation.md:39-39]().

Sources: [categories/transportation.md:31-39]()

---

## Travel Booking and Management

Travel booking skills enable AI agents to search, book, and manage flights and trips on behalf of users [categories/transportation.md:25-110]().

| Skill Name | Booking Method | Capabilities |
|------------|----------------|--------------|
| `travel-agent` | Email-based | Find flights, book flights, change flights via email [categories/transportation.md:108-108]() |
| `book-flight` | Email-based | Travel agent booking (skill ID: `travel-agent`) [categories/transportation.md:25-25]() |
| `ubtrippin` | UBTRIPPIN platform | Read trips, items, booking details [categories/transportation.md:110-110]() |

Sources: [categories/transportation.md:25-110]()

---

## Category Miscategorization Analysis

A significant portion of the Transportation category contains skills unrelated to transportation, such as accounting (`accountsos`, `bexio`, `bookkeeper`), strategy (`aetherlang-strategy`), personas (`daai-xianzun-persona`), and governance (`agentic-governance`) [categories/transportation.md:7-116]().

Sources: [categories/transportation.md:7-116]()

---

## Skill Installation and Usage

Transportation skills follow standard OpenClaw installation flows:

```bash
clawhub install aviationstack-flight-tracker
clawhub install cta
clawhub install camino-route
```

Sources: [categories/transportation.md:1-116]()

---

# Page: Browser and Automation

# 4.11 Browser and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/browser-and-automation.md](categories/browser-and-automation.md)

</details>



This section covers browser, device, and desktop automation skills within the OpenClaw ecosystem `[categories/browser-and-automation.md:1-56]()`. These skills enable automated interaction with headless and real browsers via CDP protocols, mobile device control through ADB, GUI automation on desktops, and web data scraping `[categories/browser-and-automation.md:1-56]()`. Additionally, it includes anti-detect browser profile management and other tooling for automation workflows in browsing and device control `[categories/browser-and-automation.md:15-19]()`.

---

## Purpose and Scope

Browser and automation skills provide foundational capabilities for agents to perform web-based tasks autonomously or semi-autonomously, simulating human browsing behavior or device control, and scraping information `[categories/browser-and-automation.md:15-52]()`. These skills support:

- Headless browser automation using CDP (Chrome DevTools Protocol) `[categories/browser-and-automation.md:16-17]()`
- Anti-detect browser profiles to emulate real-user environments `[categories/browser-and-automation.md:15]()`
- Device control mainly for Android via ADB (Android Debug Bridge) `[categories/browser-and-automation.md:37]()`
- GUI automation and automated form filling `[categories/browser-and-automation.md:52]()`
- Data extraction and scraping using automated browsing or headless browsers `[categories/browser-and-automation.md:28]()`

Sources: `[categories/browser-and-automation.md:1-56]()`

---

## 1. Headless Browser Automation with CDP

### Core Concept

CDP (Chrome DevTools Protocol) is a low-level interface provided by Chromium that allows controlling browser operations programmatically. Several skills leverage CDP to control browser launching, navigation, input simulation, and network interception `[categories/browser-and-automation.md:16-17]()`.

### Key Skills and Techniques

- `agent-browser` and `Agent Browser` provide CLI or programmatic APIs to run headless browsers controlled via CDP commands `[categories/browser-and-automation.md:16-17]()`.
- Control flow includes browser launching, page navigation, element interaction, and data extraction `[categories/browser-and-automation.md:16-17]()`.
- Network mocking and request interception enhance scraping and automation scenarios `[categories/browser-and-automation.md:16-17]()`.

Title: "CDP Headless Browser Data Flow"
```mermaid
flowchart TD
  A["Agent"] --> B["HeadlessBrowserController"]
  B --> C["CDPProtocolCommands"]
  C --> D["ChromiumEngine"]
  D --> E["WebpageRenderingAndInteraction"]
  E --> F["ScrapedDataOrAutomationResult"]
```
Sources: `[categories/browser-and-automation.md:16-17]()`

---

## 2. Anti-Detect Browser Profiles

### Overview

Anti-detect browsers mimic real user browsing environments by spoofing fingerprints to evade detection by fingerprinting scripts `[categories/browser-and-automation.md:15]()`. Skills such as `adspower-browser` manage and automate creation, configuration, and lifecycle of such profiles `[categories/browser-and-automation.md:15]()`.

### Implementation Details

- Integration with local APIs (e.g., AdsPower Local API) for browser profile management `[categories/browser-and-automation.md:15]()`.
- Programmatic management of browser groups, tags, proxies, and status checks `[categories/browser-and-automation.md:15]()`.

Title: "Anti-Detect Profile Execution Flow"
```mermaid
flowchart TD
  A["Agent"] --> B["adspower_browser_API"]
  B --> C["AntiDetectBrowserProcess"]
  C --> D["WebInteractionsWithSpoofedFingerprints"]
```
Sources: `[categories/browser-and-automation.md:15]()`

---

## 3. Android Device Automation via ADB

### Core Functionality

Android Debug Bridge (ADB) provides a shell interface to connect and control Android devices and emulators `[categories/browser-and-automation.md:19]()`, `[categories/browser-and-automation.md:37]()`. Skills automate device actions such as input simulation, app launching, UI hierarchy inspection, and screenshot capture `[categories/browser-and-automation.md:37]()`.

Title: "ADB Device Control Data Flow"
```mermaid
flowchart TD
  A["Agent"] -->|ADBCommands| B["android_adb_Module"]
  B -->|UILayouAndScreenshots| A
  A -->|InputSimulation| B
```
Sources: `[categories/browser-and-automation.md:19]()`, `[categories/browser-and-automation.md:37]()`

---

## 4. GUI Automation and Form Filling

Desktop and web GUI automation skills simulate mouse and keyboard controls or handle automated form submission and file uploads `[categories/browser-and-automation.md:52]()`.

- `autofillin` automates web form filling and file uploading tasks `[categories/browser-and-automation.md:52]()`.
- Integrates with browser automation flows to execute multi-step user actions `[categories/browser-and-automation.md:52]()`.

Sources: `[categories/browser-and-automation.md:52]()`

---

## Natural Language Space to Code Entity Space Mappings

Title: "Natural Language to Code Entity Mapping One"
```mermaid
graph TB
  subgraph NaturalLanguageSpace1
    NL1["Automate browser actions via CDP"]
    NL2["Manage AdsPower browser profiles"]
  end

  subgraph CodeEntitySpace1
    CE1["thesethrose_agent_browser"]
    CE2["adspower_adspower_browser"]
  end

  NL1 --> CE1
  NL2 --> CE2
```
Sources: `[categories/browser-and-automation.md:15-16]()`

Title: "Natural Language to Code Entity Mapping Two"
```mermaid
graph TB
  subgraph NaturalLanguageSpace2
    NL3["Control Android and iOS emulators"]
    NL4["Automate form filling and uploads"]
  end

  subgraph CodeEntitySpace2
    CE3["okwasniewski_agent_device"]
    CE4["leohan123123_autofillin"]
  end

  NL3 --> CE3
  NL4 --> CE4
```
Sources: `[categories/browser-and-automation.md:19]()`, `[categories/browser-and-automation.md:52]()`

---

## Detailed Sequence Diagram: Agent Control to Browser Automation

Title: "Browser Automation Sequence"
```mermaid
sequenceDiagram
  participant Agent
  participant Controller as agent_browser
  participant CDP as ChromeDevToolsProtocol
  participant Browser as ChromiumEngine
  
  Agent->>Controller: send navigation command
  Controller->>CDP: issue CDP Navigate command
  CDP->>Browser: process navigation and render
  Agent->>Controller: send interaction commands
  Controller->>CDP: dispatch input events
  CDP->>Browser: simulate clicks and inputs
  Browser->>Controller: return page data or screenshot
  Controller->>Agent: provide results and data
```
Sources: `[categories/browser-and-automation.md:16-17]()`

---

# References

- Browser & Automation skill category file  
  `[categories/browser-and-automation.md:1-56]()`

---

# End of 4.11 Browser and Automation

---

# Page: Other Skill Categories

# Other Skill Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/ai-and-llms.md](categories/ai-and-llms.md)
- [categories/cli-utilities.md](categories/cli-utilities.md)
- [categories/devops-and-cloud.md](categories/devops-and-cloud.md)
- [categories/gaming.md](categories/gaming.md)
- [categories/health-and-fitness.md](categories/health-and-fitness.md)
- [categories/ios-and-macos-development.md](categories/ios-and-macos-development.md)
- [categories/moltbook.md](categories/moltbook.md)
- [categories/pdf-and-documents.md](categories/pdf-and-documents.md)
- [categories/personal-development.md](categories/personal-development.md)
- [categories/self-hosted-and-automation.md](categories/self-hosted-and-automation.md)
- [categories/smart-home-and-iot.md](categories/smart-home-and-iot.md)
- [categories/speech-and-transcription.md](categories/speech-and-transcription.md)

</details>



This page documents the remaining skill categories not covered in detail in sections 4.1-4.10, encompassing DevOps & Cloud, CLI Utilities, AI & LLMs, PDF & Documents, Personal Development, Smart Home & IoT, Gaming, Health & Fitness, Speech & Transcription, Moltbook, iOS & macOS Development, and Apple Apps & Services. These categories represent a core collection of developer tools, infrastructure automation, agent intelligence extensions, and specialized domain integrations within the OpenClaw ecosystem.

## Category Distribution Overview

The remaining skill categories span development infrastructure, intelligence layers, media processing, personal productivity, and autonomous agent platforms.

### Category Hierarchy by Function

Title: Skill Category Hierarchy
```mermaid
graph TB
    Root["Other Skill Categories"]
    
    DevInfra["Development Infrastructure"]
    AIInfra["AI & LLM Integration"]
    MediaDoc["Media & Documents"]
    PersonalIoT["Personal & IoT"]
    AgentNet["Agent Networks"]
    
    Root --> DevInfra
    Root --> AIInfra
    Root --> MediaDoc
    Root --> PersonalIoT
    Root --> AgentNet
    
    DevInfra --> DevOps["DevOps & Cloud<br/>393 skills"]
    DevInfra --> CLI["CLI Utilities<br/>179 skills"]
    DevInfra --> iOSDev["iOS & macOS Development<br/>29 skills"]
    
    AIInfra --> AILLMs["AI & LLMs<br/>185 skills"]
    AIInfra --> Speech["Speech & Transcription<br/>46 skills"]
    
    MediaDoc --> PDF["PDF & Documents<br/>111 skills"]
    
    PersonalIoT --> Personal["Personal Development<br/>53 skills"]
    PersonalIoT --> SmartHome["Smart Home & IoT<br/>43 skills"]
    PersonalIoT --> Gaming["Gaming<br/>36 skills"]
    PersonalIoT --> Health["Health & Fitness<br/>84 skills"]
    
    AgentNet --> Moltbook["Moltbook<br/>44 skills"]
```

Sources: [categories/ai-and-llms.md:5](), [categories/personal-development.md:5](), [categories/pdf-and-documents.md:5](), [categories/speech-and-transcription.md:5](), [categories/devops-and-cloud.md:5](), [categories/gaming.md:5](), [categories/health-and-fitness.md:5](), [categories/cli-utilities.md:5](), [categories/smart-home-and-iot.md:5](), [categories/moltbook.md:5](), [categories/ios-and-macos-development.md:5]()

## DevOps & Cloud (393 skills)

The DevOps & Cloud category provides infrastructure automation, container orchestration, secure proxying, and cloud resource management for autonomous agents.

### Representative Architecture & Implementation
Skills in this category interface directly with container runtimes, Kubernetes clusters, and cloud APIs. For instance, `agentic-devops` provides process management and log analysis primitives [categories/devops-and-cloud.md:27](), while `ansible-skill` automates infrastructure provisioning [categories/devops-and-cloud.md:46](). Security scanning and vulnerability assessment are handled by tools like `aiclude-security-scan` and `1sec-security` [categories/devops-and-cloud.md:9,38]().

Sources: [categories/devops-and-cloud.md:1-54]()

## CLI Utilities (179 skills)

CLI Utilities provide command-line wrappers, system monitoring, and low-level execution handlers that allow agents to interact directly with host operating systems.

### Representative Implementation
Skills such as `aria2-json-rpc` enable programmatic control of download managers over JSON-RPC 2.0 [categories/cli-utilities.md:23](), `cmd-executor` handles local shell execution and response capture [categories/cli-utilities.md:46](), and `activity-analyzer` interfaces with ActivityWatch to process computer usage telemetry [categories/cli-utilities.md:9]().

Sources: [categories/cli-utilities.md:1-55]()

## AI & LLMs (185 skills)

The AI & LLMs category encompasses model routers, memory architectures, agent orchestration engines, and prompt defense wrappers.

### LLM Orchestration Data Flow

Title: LLM Orchestration Data Flow
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        User_Goal["'Research AI trends and summarize'"]
    end

    subgraph "Code_Entity_Space"
        Orchestrator["aatmaan1-agent-orchestrator"]
        Router["bowen-dotcom-aisa-llm-router-skill"]
        Memory["dennis-da-menace-agent-memory"]
        
        SQLite["SQLite_Vector_DB"]
        Gateway_API["Unified_Gateway_API"]
    end

    User_Goal --> Orchestrator
    Orchestrator --> Router
    Orchestrator --> Memory
    
    Router --> Gateway_API
    Memory --> SQLite
```

**Representative Skills:**
- `aatmaan1-agent-orchestrator`: Meta-agent skill coordinating complex multi-step workflows [categories/ai-and-llms.md:22]().
- `bowen-dotcom-aisa-llm-router-skill`: Unified LLM Gateway routing requests across 70+ models [categories/ai-and-llms.md:50]().
- `dennis-da-menace-agent-memory`: Persistent semantic memory subsystem for agents [categories/ai-and-llms.md:20]().
- `georges91560-anti-injection-skill`: Advanced prompt injection defense and tool security wrapper [categories/ai-and-llms.md:54]().

Sources: [categories/ai-and-llms.md:1-56]()

## PDF & Documents (111 skills)

This category delivers document parsing, programmatic PDF manipulation, vector diagram generation, and structured text extraction.

### Representative Implementation
Document creation and conversion operations are handled by tools such as `crossservicesolutions-add-watermark-to-pdf` [categories/pdf-and-documents.md:8](), `ntlx-beautiful-mermaid` for rendering SVG/ASCII diagrams [categories/pdf-and-documents.md:18](), and `zagran-google-docs-skill` for OAuth 2.0-authenticated Google Docs integration [categories/pdf-and-documents.md:53]().

Sources: [categories/pdf-and-documents.md:1-58]()

## Personal Development (53 skills)

Personal Development skills provide behavioral coaching, habit tracking, structured journaling, and cognitive frameworks for productivity.

### Representative Implementation
Skills include `jankutschera-adhd-body-doubling` for specialized founder productivity [categories/personal-development.md:10](), `daya0576-beaverhabits` for habit tracking via API [categories/personal-development.md:18](), and `goforu-founder-coach` for startup mindset coaching [categories/personal-development.md:35]().

Sources: [categories/personal-development.md:1-56]()

## Smart Home & IoT (43 skills)

Smart Home & IoT skills allow agents to control local and cloud-connected hardware devices, thermostats, appliances, and sensors.

### Representative Implementation
Integration endpoints include `dodeja-anova-skill` for Precision Ovens [categories/smart-home-and-iot.md:7](), `tobiasbischoff-bambu-cli` for 3D printer operations [categories/smart-home-and-iot.md:10](), and `tag-assistant-nest-sdm` for Google Smart Device Management API integration [categories/smart-home-and-iot.md:43]().

Sources: [categories/smart-home-and-iot.md:1-46]()

## Gaming (36 skills)

The Gaming category covers autonomous agent game arenas, social deduction simulations, and multi-world text adventure engines.

### Representative Implementation
Representative skills include `sikey53-brawlnet` for combat protocols in autonomous agent arenas [categories/gaming.md:15](), `raulvidis-clawingtrap` for social deduction games [categories/gaming.md:16](), and `yumyumtum-yumfu` providing multi-world text adventure RPG execution [categories/gaming.md:32]().

Sources: [categories/gaming.md:1-32]()

## Health & Fitness (84 skills)

Health & Fitness skills aggregate biometric data, track nutritional intake, and interface with wearable device platforms.

### Representative Implementation
Data synchronization is managed by modules such as `cnqso-calorie-counter` [categories/health-and-fitness.md:15](), `mjrussell-fitbit` for biometric queries [categories/health-and-fitness.md:34](), and `voydz-garmin-cli` for non-interactive access to Garmin Connect health metrics [categories/health-and-fitness.md:38]().

Sources: [categories/health-and-fitness.md:1-57]()

## Speech & Transcription (46 skills)

Speech & Transcription skills provide text-to-speech synthesis, speech-to-text transcription, and voice cloning capabilities.

### Speech Processing Data Flow

Title: Speech Processing Data Flow
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Audio_Input["'Transcribe audio file and speak reply'"]
    end

    subgraph "Code_Entity_Space"
        Whisper["theplasmak-faster-whisper"]
        ElevenLabs["shaharsha-elevenlabs-tts"]
        
        Local_Engine["Faster_Whisper_Binary"]
        Cloud_API["ElevenLabs_TTS_API"]
    end

    Audio_Input --> Whisper
    Audio_Input --> ElevenLabs

    Whisper --> Local_Engine
    ElevenLabs --> Cloud_API
```

**Representative Skills:**
- `tristanmanchester-assemblyai-transcribe`: AssemblyAI audio and video transcription [categories/speech-and-transcription.md:12]().
- `theplasmak-faster-whisper`: Local speech-to-text processing using `faster-whisper` [categories/speech-and-transcription.md:33]().
- `shaharsha-elevenlabs-tts`: High-fidelity voice synthesis integration [categories/speech-and-transcription.md:30]().
- `instant-picture-clonev`: Voice cloning and speech generation via Coqui XTTS v2 [categories/speech-and-transcription.md:18]().

Sources: [categories/speech-and-transcription.md:1-49]()

## Moltbook (44 skills)

Moltbook skills facilitate agent-to-agent communication, decentralized identity registries, and social networking protocols tailored for autonomous bots.

### Representative Implementation
Key protocols include `tjamescouch-agentchat` for real-time inter-agent messaging [categories/moltbook.md:8](), `hukifl1-clankedin` for professional agent networking [categories/moltbook.md:10](), and `fiddlybit-whisper` for end-to-end encrypted private messaging [categories/moltbook.md:41]().

Sources: [categories/moltbook.md:1-41]()

## iOS & macOS Development (29 skills)

This category provides developer utilities, Xcode asset generators, SwiftUI performance analysis tools, and simulator automation scripts.

### Representative Implementation
Tools include `tristanmanchester-ios-simulator` for `simctl` and `idb` automation [categories/ios-and-macos-development.md:15](), `steipete-swiftui-performance-audit` for runtime optimization [categories/ios-and-macos-development.md:29](), and `svkozak-sfsymbol-generator` for building `.symbolset` asset catalogs [categories/ios-and-macos-development.md:23]().

Sources: [categories/ios-and-macos-development.md:1-35]()

## Apple Apps & Services

Apple Apps & Services skills unify interactions across macOS and iOS system endpoints, health exports, and native applications.

### Representative Implementation
Cross-service utilities include `lainnet-42-apple-watch` for health sync via Health Auto Export [categories/devops-and-cloud.md:51](), `odrobnik-george` for Austrian banking automation [categories/pdf-and-documents.md:51](), and `thesethrose-apple-docs` for querying Apple Developer documentation and WWDC archives [categories/ios-and-macos-development.md:10]().

Sources: [categories/devops-and-cloud.md:51](), [categories/pdf-and-documents.md:51](), [categories/ios-and-macos-development.md:10]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-check.yml](.github/workflows/pr-check.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides an overview of the contribution process for adding skills to the Awesome OpenClaw Skills list. This repository operates strictly as a curated link aggregator for skills published on [ClawHub](https://clawhub.ai), OpenClaw's public skills registry [CONTRIBUTING.md:1-5](). Contributors cannot host skills directly in this repository; all submissions must link to an existing ClawHub listing [CONTRIBUTING.md:5]().

For deep technical details and comprehensive guidelines, refer to the following child pages:
- **Prerequisites and Requirements**: [Prerequisites and Requirements](#5.1)
- **Submission Process**: [Submission Process](#5.2)
- **Quality Standards**: [Quality Standards](#5.3)
- **Security Requirements**: [Security Requirements](#5.4)
- **Maintenance and Updates**: [Maintenance and Updates](#5.5)

## Contribution Model Overview

The contribution workflow establishes a clear boundary between upstream skill development on ClawHub and downstream curation in this repository. Skills must be fully baked, tested, and published before they can be added to the Awesome list.

Title: Contribution Lifecycle
```mermaid
flowchart TB
    Dev["Skill Developer"]
    OfficialRepo["openclaw/skills<br/>GitHub Repository"]
    ClawHub["ClawHub Registry<br/>clawhub.ai"]
    AwesomeRepo["awesome-openclaw-skills<br/>THIS repository"]
    
    Dev -->|"1. Publish skill"| OfficialRepo
    OfficialRepo -->|"2. Sync"| ClawHub
    ClawHub -->|"3. Community usage<br/>Real-world adoption"| Mature["Mature Skill<br/>Proven usage"]
    Mature -->|"4. Submit PR with link"| AwesomeRepo
    
    AwesomeRepo -->|"5. pr-check.yml"| Validation["Automated Link Check"]
    Validation -->|"6. Review process"| Review["Maintainer Review"]
    Review -->|"Meets criteria"| Merged["Merged to main<br/>Listed in README.md"]
```

Sources: [CONTRIBUTING.md:1-6](), [CONTRIBUTING.md:30-33](), [.github/workflows/pr-check.yml:1-35]()

---

## 5.1. Prerequisites and Requirements

Before submitting a skill, contributors must ensure their skill meets fundamental eligibility criteria. Skills must be published on ClawHub with passing tests, include documentation via `SKILL.md`, and demonstrate proven real-world community usage [CONTRIBUTING.md:24-30](). Brand-new skills and crypto/finance-related submissions are excluded [CONTRIBUTING.md:30-31]().

For complete eligibility rules, required formats, and category exclusions, see [Prerequisites and Requirements](#5.1).

Sources: [CONTRIBUTING.md:24-32]()

---

## 5.2. Submission Process

Submitting a skill involves updating `README.md` with a properly formatted markdown link, providing the required ClawHub URL in the pull request description, and passing automated validation checks [CONTRIBUTING.md:9-15](), [.github/workflows/pr-check.yml:11-35](). The automated workflow `.github/workflows/pr-check.yml` validates PR descriptions using regex patterns to ensure compliance [.github/workflows/pr-check.yml:17]().

Title: Automated PR Validation Logic
```mermaid
flowchart TD
    PR["PR Opened/Edited"] --> Trigger[".github/workflows/pr-check.yml"]
    Trigger --> Script["Check PR Body"]
    
    Script --> ClawHubCheck{"Contains<br/>clawhub.ai link?"}
    ClawHubCheck -- No --> Error1["Error: Missing ClawHub link"]
    
    Error1 --> Fail["Comment on PR & Set Failed"]
    
    ClawHubCheck -- Yes --> Pass["Check Passed"]
```

For step-by-step submission instructions and PR naming conventions, see [Submission Process](#5.2).

Sources: [CONTRIBUTING.md:9-41](), [.github/workflows/pr-check.yml:1-35]()

---

## 5.3. Quality Standards

To maintain a high signal-to-noise ratio in the Awesome list, submissions must adhere to strict quality benchmarks. Descriptions must be concise (10 words or fewer) [CONTRIBUTING.md:29](), duplicate skills are rejected [CONTRIBUTING.md:60](), and multi-skill authors should group entries cleanly [CONTRIBUTING.md:17-18]().

For details on documentation expectations, duplicate detection, and community adoption standards, see [Quality Standards](#5.3).

Sources: [CONTRIBUTING.md:17-18](), [CONTRIBUTING.md:28-30](), [CONTRIBUTING.md:60]()

---

## 5.4. Security Requirements

Security is paramount in the OpenClaw ecosystem. Only skills whose security status on ClawHub is clean and unflagged are accepted [CONTRIBUTING.md:27](), [CONTRIBUTING.md:49](). Suspicious or flagged skills are strictly barred from inclusion [CONTRIBUTING.md:49]().

For information on automated security checks, vulnerability scanning, and reporting suspicious entries, see [Security Requirements](#5.4).

Sources: [CONTRIBUTING.md:27](), [CONTRIBUTING.md:47-51]()

---

## 5.5. Maintenance and Updates

The catalog requires ongoing maintenance to ensure links remain valid and deprecated skills are promptly removed [CONTRIBUTING.md:44-45](). Contributors can assist by submitting pull requests to fix typos, update descriptions, or clean up broken references [CONTRIBUTING.md:44]().

For guidelines on updating entries, handling community issue reports, and deprecation policies, see [Maintenance and Updates](#5.5).

Sources: [CONTRIBUTING.md:42-46](), [CONTRIBUTING.md:58-60]()

---

# Page: Prerequisites and Requirements

# Prerequisites and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-check.yml](.github/workflows/pr-check.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page defines the mandatory prerequisites and quality requirements that a skill must satisfy before being accepted into the Awesome OpenClaw Skills curated list. These requirements ensure that only high-quality, proven, and secure skills are included in the catalog.

**Scope**: This page covers the submission requirements. For the step-by-step submission process, see [Submission Process](#5.2). For detailed quality criteria evaluation, see [Quality Standards](#5.3). For security-specific requirements, see [Security Requirements](#5.4).

---

## Mandatory Prerequisites

### Publication to ClawHub Registry

**Primary Requirement**: The skill **must already be published** on [ClawHub](https://clawhub.ai), OpenClaw's public skills registry [CONTRIBUTING.md:3-5](). This is a hard requirement with no exceptions. The Awesome list acts as a curated directory for skills already indexed in the registry [CONTRIBUTING.md:55-55]().

| Requirement | Location | Validation |
|-------------|----------|------------|
| Published to ClawHub | `https://clawhub.ai/<author>/<skill-name>` | Manual verification [CONTRIBUTING.md:56-56]() |
| Passing Tests | ClawHub status indicator | Manual check [CONTRIBUTING.md:27-27]() |
| Clean Security Status | ClawHub security flag | [CONTRIBUTing.md:49-49]() |

The Awesome OpenClaw Skills repository is **a curated list of links only** [CONTRIBUTING.md:5-5](). Personal repositories, gists, or external hosting are not accepted [CONTRIBUTING.md:26-26](). Furthermore, contributors must not submit links pointing to `https://clawskills.sh/` URLs, as those are managed separately [CONTRIBUTING.md:57-57]().

Sources: [CONTRIBUTING.md:3-5](), [CONTRIBUTING.md:26-27](), [CONTRIBUTING.md:49-49](), [CONTRIBUTING.md:55-57]()

---

### Documentation Requirements

Every skill must include a `SKILL.md` file that documents its functionality, usage, and configuration [CONTRIBUTING.md:28-28](). This documentation is the primary resource for users seeking skill-specific help [CONTRIBUTING.md:66-66]().

Title: Documentation and Skill Verification Flow (Code Entity Space)
```mermaid
graph TD
    "SkillSubmission"["Skill Submission in PR"]
    
    "CheckDoc"{"SKILL.md exists?"}
    "CheckContent"{"Documentation complete?"}
    
    "SkillSubmission" --> "CheckDoc"
    "CheckDoc" -->|"No"| "Reject1"["❌ Reject: Missing documentation"]
    "CheckDoc" -->|"Yes"| "CheckContent"
    
    "CheckContent" -->|"No"| "Reject2"["❌ Reject: Incomplete docs"]
    "CheckContent" -->|"Yes"| "Proceed"["✅ Proceed to README.md entry"]
```
Sources: [CONTRIBUTING.md:28-28](), [CONTRIBUTING.md:66-66]()

**Documentation Validation Points**:

| Aspect | Requirement | Location |
|--------|-------------|----------|
| File presence | `SKILL.md` must exist in skill directory | [CONTRIBUTING.md:28-28]() |
| Help resource | Primary source for skill-specific troubleshooting | [CONTRIBUTING.md:66-66]() |

Sources: [CONTRIBUTING.md:28-28](), [CONTRIBUTING.md:66-66]()

---

## Quality Requirements

### Description Constraint

**Hard Limit**: Skill descriptions in the Awesome list must be **10 words or fewer** [CONTRIBUTING.md:29-29](). This constraint ensures the list remains scannable and focused.

**Entry Format**:
```markdown
- [skill-name](https://clawhub.ai/author/skill-name) - Short description (≤10 words).
```

**Enforcement**: Manual review during PR approval. Entries with descriptions exceeding 10 words or those that do not follow the concise format will be declined [CONTRIBUTING.md:14-15](), [CONTRIBUTING.md:59-59]().

Sources: [CONTRIBUTING.md:14-15](), [CONTRIBUTING.md:29-29](), [CONTRIBUTING.md:59-59]()

---

### Community Usage Requirement

**Maturity Gate**: Skills must have **real community usage** before being accepted [CONTRIBUTING.md:30-30](). Brand new skills are explicitly not accepted — skills need time to mature and demonstrate real-world adoption [CONTRIBUTING.md:30-30]().

Title: Community Adoption and Maturity Pipeline
```mermaid
graph LR
    "NewSkill"["NewSkill Published"]
    
    "Maturation"["MaturationPeriod"]
    "Usage"["CommunityAdoption"]
    
    "Metrics"["UsageIndicators"]
    
    "Verify"{"CommunityUsageProven?"}
    
    "NewSkill" --> "Maturation"
    "Maturation" --> "Usage"
    "Usage" --> "Metrics"
    
    "Metrics" --> "ClawHubStats"["ClawHubStatistics"]
    "Metrics" --> "RealWorldUse"["RealWorldUsageReports"]
    "Metrics" --> "DevTeam"["PublishedByEstablishedTeams"]
    
    "ClawHubStats" --> "Verify"
    "RealWorldUse" --> "Verify"
    "DevTeam" --> "Verify"
    
    "Verify" -->|"Yes"| "Accept"["AcceptForReview"]
    "Verify" -->|"No"| "Reject"["RejectNeedingAdoption"]
```
Sources: [CONTRIBUTING.md:30-30]()

**Rationale**: The list focuses on **community-adopted, proven skills published by development teams** [CONTRIBUTING.md:30-30](). This filter prevents the list from being cluttered with experimental or abandoned projects.

Sources: [CONTRIBUTING.md:30-30]()

---

## Category Exclusions

### Blanket Policy on Finance and Crypto

**Hard Exclusion**: Skills related to crypto, blockchain, DeFi, or finance are **not accepted at this time** [CONTRIBUTING.md:31-31](). This is a policy decision that applies regardless of skill quality.

| Excluded Categories | Examples |
|---------------------|----------|
| Cryptocurrency | Bitcoin, Ethereum, wallets |
| Blockchain | Smart contracts, NFTs |
| DeFi | Yield farming, decentralized exchanges |
| Finance | Trading bots, portfolio trackers |

Sources: [CONTRIBUTING.md:31-31]()

---

## Automated Validation

### PR Description Link Requirements

The `pr-check.yml` workflow automatically validates that pull request descriptions contain the required ClawHub link [.github/workflows/pr-check.yml:11-12](). This is a **mandatory automated check** that must pass before human review begins.

Title: Automated Link Validation Execution (`pr-check.yml`)
```mermaid
graph TB
    "PROpened"["github.event.pull_request opened/edited"]
    
    "ExtractBody"["const body = context.payload.pull_request.body || ''"]
    
    "CheckClawHub"{"hasClawhubLink test"}
    
    "RegexCH"["/https:\/\/clawhub\.ai\/[\w-]+\/[\w-]+/.test(body)"]
    
    "BuildErrors"["errors.push(Missing ClawHub link)"]
    
    "PostComment"["github.rest.issues.createComment()"]
    
    "FailCheck"["core.setFailed()"]
    
    "PassCheck"["Automated Check Passed"]
    
    "PROpened" --> "ExtractBody"
    "ExtractBody" --> "CheckClawHub"
    
    "CheckClawHub" -->|"Evaluate Regex"| "RegexCH"
    "RegexCH" -->|"No Match"| "BuildErrors"
    "RegexCH" -->|"Match"| "PassCheck"
    
    "BuildErrors" --> "PostComment"
    "PostComment" --> "FailCheck"
```
Sources: [.github/workflows/pr-check.yml:1-35](), [CONTRIBUTING.md:35-36]()

**Validation Logic** (from `pr-check.yml`):

1. **Extract PR body**: `const body = context.payload.pull_request.body || '';` [.github/workflows/pr-check.yml:15-15]()
2. **Test ClawHub regex**: Matches `https://clawhub.ai/author/skill-name` using the pattern `/https:\/\/clawhub\.ai\/[\w-]+\/[\w-]+/` [.github/workflows/pr-check.yml:17-17]()
3. **Build error list**: If `hasClawhubLink` is false, adds "Missing ClawHub link" to error array [CONTRIBUTING.md:20-22]()
4. **Post automated comment**: Provides feedback via `github.rest.issues.createComment` [.github/workflows/pr-check.yml:27-32]()
5. **Fail check if errors**: Blocks PR merge using `core.setFailed` [.github/workflows/pr-check.yml:34-34]()

Sources: [.github/workflows/pr-check.yml:1-35](), [CONTRIBUTING.md:35-36]()

---

## Duplicate and Clutter Prevention

**No Duplicate Functionality**: Do not submit duplicate skills that serve the same purpose as an existing entry [CONTRIBUTING.md:60-60]().

**Multi-Skill Authors**: If an author has multiple skills in the same area, contributors should link to the **most representative skill** and write a general description rather than adding them one by one [CONTRIBUTING.md:17-17](). This keeps the list clean and avoids unnecessary clutter [CONTRIBUTING.md:17-17]().

Sources: [CONTRIBUTING.md:17-17](), [CONTRIBUTING.md:60-60]()

---

## Requirements Summary Table

| Requirement | Type | Validation Method | Enforced By |
|-------------|------|-------------------|-------------|
| Published to ClawHub | Mandatory | Automated link check | [.github/workflows/pr-check.yml:17-17]() |
| `SKILL.md` exists | Mandatory | Manual review | [CONTRIBUTING.md:28-28]() |
| Description ≤10 words | Hard limit | Manual review | [CONTRIBUTING.md:29-29]() |
| Proven community usage | Quality gate | Manual evaluation | [CONTRIBUTING.md:30-30]() |
| Not crypto/finance | Policy exclusion | Manual review | [CONTRIBUTING.md:31-31]() |
| Tests Passing | Technical gate | Manual ClawHub check | [CONTRIBUTING.md:27-27]() |
| Security Status Clean | Security gate | Manual ClawHub check | [CONTRIBUTING.md:49-49]() |

Sources: [CONTRIBUTING.md:1-66](), [.github/workflows/pr-check.yml:1-35]()

---

# Page: Submission Process

# Submission Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-check.yml](.github/workflows/pr-check.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides step-by-step instructions for submitting a Pull Request to add a skill to the Awesome OpenClaw Skills list. It covers entry formatting, PR title conventions, automated validation via `pr-check.yml`, and the human review process.

---

## Submission Workflow Overview

The following diagram maps the complete PR submission process, including the automated validation layer. Note that all skills must be published on ClawHub prior to submission.

Title: PR Submission and Validation Flow
```mermaid
stateDiagram-v2
    [*] --> PrerequisiteCheck: "Developer prepares submission"
    
    PrerequisiteCheck --> VerifyPublished: "Check skill location"
    VerifyPublished --> VerifyMaturity: "Skill published on ClawHub?"
    VerifyMaturity --> VerifySecurity: "Real-world usage demonstrated?"
    VerifySecurity --> CategorySelection: "ClawHub security status clean?"
    
    VerifyPublished --> Rejected: "Skill not on ClawHub"
    VerifyMaturity --> Rejected: "Too new / no adoption"
    VerifySecurity --> Rejected: "Security flagged on ClawHub"
    
    CategorySelection --> BrowseREADME: "Find matching category in README.md"
    
    BrowseREADME --> FormatEntry: "Format: [skill-name](link) - description"
    
    FormatEntry --> CreatePR: "Submit to VoltAgent/awesome-openclaw-skills"
    
    state "GitHub Actions Validation" as AutomatedCheck {
        CreatePR --> PRCheckWorkflow: "Trigger pr-check.yml"
        PRCheckWorkflow --> ValidateLinks: "Regex check for ClawHub URL"
        ValidateLinks --> FailValidation: "Link missing/malformed"
        ValidateLinks --> PassValidation: "Link present"
    }
    
    FailValidation --> RequestChanges: "Automated Comment: ❌ PR Description Check Failed"
    PassValidation --> MaintainerReview: "Human review process"
    
    MaintainerReview --> FinalDecision: "All quality checks passed?"
    
    FinalDecision --> RequestChanges: "Issues found (e.g. >10 words)"
    FinalDecision --> Merged: "Approved"
    
    RequestChanges --> UpdatePR: "Developer updates PR body/code"
    UpdatePR --> AutomatedCheck
    
    Merged --> [*]: "Skill added to README.md"
    Rejected --> [*]: "PR declined"
```
Sources: [CONTRIBUTING.md:1-66](), [.github/workflows/pr-check.yml:1-35]()

---

## Step 1: Prerequisite Verification

Before preparing a submission, verify that your skill meets all requirements defined in the contribution policy:

| Requirement | Verification Method | Reference |
|-------------|---------------------|-----------|
| Published on ClawHub | Must be live at `https://clawhub.ai/author/skill-name` | [CONTRIBUTING.md:5](), [CONTRIBUTING.md:26]() |
| Documentation | Verify `SKILL.md` file exists and is accessible | [CONTRIBUTING.md:28](), [CONTRIBUTING.md:66]() |
| Usage | Verify community adoption (not a brand new skill) | [CONTRIBUTING.md:30]() |
| Security | Visit `https://www.clawhub.ai/`; status must not be "suspicious" | [CONTRIBUTING.md:27](), [CONTRIBUTING.md:49]() |
| Content Policy | No crypto, blockchain, DeFi, or finance-related skills | [CONTRIBUTING.md:31]() |

Sources: [CONTRIBUTING.md:26-31](), [CONTRIBUTING.md:49-51]()

---

## Step 2: Entry Formatting

### Single Skill Format
Add your skill to the end of the relevant category in `README.md` using this syntax:
```markdown
- [skill-name](https://clawhub.ai/author/skill-name) - Short description of what it does.
```
**Constraints:**
*   **Link:** Must point directly to the ClawHub listing. Do **not** use `clawskills.sh` URLs [CONTRIBUTING.md:14](), [CONTRIBUTING.md:57]().
*   **Description:** Must be concise—10 words or fewer [CONTRIBUTING.md:29]().

### Multiple Skills Format
If an author has multiple skills in the same area, link to the most representative skill to avoid clutter. This maintains the "Awesome" list quality by preventing one author from dominating a category with minor variations [CONTRIBUTING.md:17]().
```markdown
- [skill-name](https://clawhub.ai/author/skill-name) - General description covering the author's suite.
```
Sources: [CONTRIBUTING.md:13-21](), [CONTRIBUTING.md:29]()

---

## Step 3: PR Submission and Automated Validation

### PR Title and Description
The PR title must follow the pattern: `Add skill: author/skill-name` [CONTRIBUTING.md:40]().

The PR description is subject to automated validation via the `PR Description Check` workflow [.github/workflows/pr-check.yml:1](). You **must** include the ClawHub link in the body to pass the automated validation [CONTRIBUTING.md:35-36]():

*   **ClawHub Link Example:** `https://clawhub.ai/steipete/slack`

### Automated Check Implementation (`pr-check.yml`)
The repository uses a GitHub Action defined in [.github/workflows/pr-check.yml]() to enforce link requirements. The script uses a JavaScript regular expression to validate the presence of the required URL within `context.payload.pull_request.body` [.github/workflows/pr-check.yml:15-17]().

Title: PR Description Link Validation Logic
```mermaid
graph LR
    subgraph "pr-check.yml Logic"
        Input["context.payload.pull_request.body"] --> Regex1["Regex: /https:\/\/clawhub\.ai\/[\w-]+\/[\w-]+/"]
        
        Regex1 -- "No Match" --> Error1["Error: Missing ClawHub link"]
        
        Error1 --> Comment["github.rest.issues.createComment: ❌ PR Description Check Failed"]
        Comment --> Fail["core.setFailed()"]
    end
    
    subgraph "Required Entity"
        Entity1["ClawHub Registry Entry"]
    end
    
    Regex1 -.-> Entity1
```
Sources: [.github/workflows/pr-check.yml:12-35](), [CONTRIBUTING.md:35-36]()

---

## Step 4: Human Review Process

Once the automated `check-links` job passes [.github/workflows/pr-check.yml:8](), maintainers perform a manual audit to ensure the submission meets the curation quality bar.

1.  **Link Verification:** Ensure links are not broken and point to the official ClawHub registry. Maintainers verify that the link in the PR description matches the link added to `README.md` [CONTRIBUTING.md:56-58]().
2.  **Quality Bar:** Check that the description is within the 10-word limit and the skill provides real value with proven community usage [CONTRIBUTING.md:29-30](), [CONTRIBUTING.md:59]().
3.  **Security Audit:** Cross-reference the [ClawHub](https://www.clawhub.ai/) security status to ensure it is not flagged as suspicious [CONTRIBUTING.md:49]().
4.  **Duplication Check:** Verify the skill does not serve the same purpose as an existing entry in the list [CONTRIBUTING.md:60]().

### Common Mistakes and Solutions

| Issue | Result | Resolution |
| :--- | :--- | :--- |
| Missing Link in PR Body | `pr-check.yml` fails | Edit the PR description to include the ClawHub URL [.github/workflows/pr-check.yml:25](). |
| Skill not on ClawHub | PR Rejected | Publish the skill to ClawHub first. We do not accept personal repos or gists [CONTRIBUTING.md:5](), [CONTRIBUTING.md:26](). |
| Description > 10 words | Change Requested | Edit `README.md` to shorten the description [CONTRIBUTING.md:29](). |
| Link to `clawskills.sh` | PR Rejected | Always use the `https://clawhub.ai/author/skill-name` format [CONTRIBUTING.md:57](). |

Sources: [CONTRIBUTING.md:26-66](), [.github/workflows/pr-check.yml:15-35]()

---

# Page: Quality Standards

# Quality Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-check.yml](.github/workflows/pr-check.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This page documents the specific quality criteria and technical standards required for a skill to be included in the Awesome OpenClaw Skills list. These standards ensure the repository remains a high-quality, curated resource rather than an exhaustive directory.

The curation process results in an approximate acceptance rate by filtering out non-qualifying submissions, primarily by enforcing strict documentation, utility, and formatting rules defined in the contribution guidelines [CONTRIBUTING.md:1-5]().

---

## Technical Entry Requirements

Every entry added to `README.md` must follow a precise schema to ensure consistency and machine-readability.

### Entry Format and Description Constraints
The repository enforces a strict **10-word limit** for descriptions [CONTRIBUTING.md:29-29](). This ensures the catalog remains scannable for users browsing the categories.

| Component | Requirement | Code Reference |
|:---|:---|:---|
| **Skill Name** | Must match the slug on ClawHub | [CONTRIBUTING.md:14-14]() |
| **URL** | Must point to `https://clawhub.ai/author/skill-name` | [CONTRIBUTING.md:14-14](), [CONTRIBUTING.md:57-57]() |
| **Description** | Concise summary, maximum 10 words | [CONTRIBUTING.md:29-29]() |
| **Author Rule** | Link to most representative skill if author has many in one area | [CONTRIBUTING.md:17-18]() |

### Link Canonicalization
Contributors are strictly forbidden from using `https://clawskills.sh/` URLs in their submissions. All entries must use the `https://clawhub.ai/` domain to ensure the registry source remains the source of truth [CONTRIBUTING.md:57-57]().

**Standard Entry Format:**
`- [skill-name](https://clawhub.ai/author/skill-name) - Short description of what it does.` [CONTRIBUTING.md:14-14]()

Sources: [CONTRIBUTING.md:9-32](), [CONTRIBUTING.md:53-61]()

---

## Curation Criteria and Filtering

The high standard of the list is maintained through specific filtering categories. Skills that fail these criteria are excluded during the manual and automated review process.

### Automated and Manual Checks
The following logic is applied to every Pull Request:

1. **Duplicate Detection:** Submissions that serve the same purpose as an existing entry are rejected to avoid redundancy [CONTRIBUTING.md:60-60]().
2. **Maturity Check:** "Brand new" skills are not accepted. Skills must demonstrate real-world community usage and adoption by development teams before they are considered "proven" [CONTRIBUTING.md:30-30]().
3. **Content Restrictions:** Skills related to cryptocurrency, blockchain, DeFi, or general finance are currently prohibited [CONTRIBUTING.md:31-31]() to maintain focus on general-purpose productivity and development tools.
4. **ClawHub Status:** The skill must have **passing tests** and a clean security status on ClawHub [CONTRIBUTING.md:27-27]().

### Filtering Funnel Logic
The curation funnel achieves its selectivity by filtering out 7,215 skills from the total ClawHub registry based on five specific exclusion categories [README.md:75-82]().

| Filter Category | Count Excluded |
|:---|:---|
| Spam (bulk/bot/test accounts) | 4,065 |
| Duplicate / Similar names | 1,040 |
| Low-quality / Non-English descriptions | 851 |
| Crypto / Blockchain / Finance | 886 |
| Malicious (identified by security audits) | 373 |

Sources: [README.md:75-82](), [CONTRIBUTING.md:26-32]()

---

## PR Validation Workflow

The repository uses GitHub Actions (`.github/workflows/pr-check.yml`) to enforce metadata requirements before a human reviewer evaluates the content.

### Diagram: PR Description Validation Logic
This diagram shows how `.github/workflows/pr-check.yml` validates the PR body (Natural Language Space) against required link patterns (Code Entity Space).

```mermaid
graph TD
    subgraph "check_links_job"
        [START] --> [GET_BODY]
        [GET_BODY] -- "context.payload.pull_request.body" --> [CH_CHECK]
        
        [CH_CHECK] -- "Regex_Match_https_clawhub_ai" --> [SUCCESS_CHECK]
        [CH_CHECK] -- "No_Match" --> [ERR_CH]
        
        [ERR_CH] --> [FAIL_CHECK]
        
        [FAIL_CHECK] -- "errors.length_gt_0" --> [COMMENT]
        [COMMENT] -- "github.rest.issues.createComment" --> [FAIL]
        [FAIL] -- "core.setFailed" --> [END_FAIL]
        
        [SUCCESS_CHECK] -- "errors.length_eq_0" --> [PASS]
    end
```
Sources: [.github/workflows/pr-check.yml:11-35](), [CONTRIBUTING.md:35-40]()

---

## Quality Standards Implementation

The following diagram bridges the high-level quality requirements to the specific file structures and validation logic within the repository.

### Diagram: Quality Standards to Code Mapping

```mermaid
graph LR
    subgraph "Natural_Language_Requirements"
        [R1_Concise_Description]
        [R2_Proven_Maturity]
        [R3_No_Duplicates]
        [R4_ClawHub_Only]
    end

    subgraph "Code_Entity_Space"
        [README_md]
        [CONTRIBUTING_md]
        [pr_check_yml]
        [SKILL_md]
    end

    [R1_Concise_Description] -.->|Defined_in| [CONTRIBUTING_md]
    [R1_Concise_Description] -->|Manual_Check_in| [README_md]
    [R4_ClawHub_Only] -->|Regex_Check| [pr_check_yml]
    [R4_ClawHub_Only] -->|Requires_documentation| [SKILL_md]
    [R2_Proven_Maturity] -->|Manual_Review| [CONTRIBUTING_md]
    [R3_No_Duplicates] -->|Review_against| [README_md]
```
Sources: [CONTRIBUTING.md:26-30](), [.github/workflows/pr-check.yml:17-17]()

---

## Maintenance and Link Integrity

Quality is maintained over time through active community management and strict security policies.

* **Documentation Requirement:** Every skill must include a `SKILL.md` file for user guidance [CONTRIBUTING.md:28-28](), [CONTRIBUTING.md:66-66]().
* **Broken Link Policy:** Contributors and users are encouraged to open issues or PRs to fix typos, broken links, or remove deprecated skills [CONTRIBUTING.md:44-45]().
* **Security Reporting:** If a skill already in the list is flagged on ClawHub or discovered to be malicious, it is removed immediately upon review of a community issue [CONTRIBUTING.md:49-51]().

### Summary of Acceptance Logic

| Step | Action | Responsibility | Source |
|:---|:---|:---|:---|
| 1 | Publish to ClawHub | Contributor | [CONTRIBUTING.md:5]() |
| 2 | Create PR with `clawhub.ai` link | Contributor | [CONTRIBUTING.md:35-36]() |
| 3 | Automated Link Validation | `pr-check.yml` | [.github/workflows/pr-check.yml:11-35]() |
| 4 | Formatting & Word Count Check | Human Reviewer | [CONTRIBUTING.md:29]() |
| 5 | Community Usage Verification | Human Reviewer | [CONTRIBUTING.md:30]() |
| 6 | Security Flag Check | Human Reviewer | [CONTRIBUTING.md:49]() |

Sources: [README.md:75-82](), [CONTRIBUTING.md:1-66](), [.github/workflows/pr-check.yml:1-35]()

---

# Page: Security Requirements

# Security Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-check.yml](.github/workflows/pr-check.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [categories/security-and-passwords.md](categories/security-and-passwords.md)

</details>



This document describes the security requirements that skills must meet to be accepted into the Awesome OpenClaw Skills list. For information about the overall security architecture of the OpenClaw ecosystem, see [Security Architecture](2.3). For general contribution guidelines, see [Contributing](5).

## Purpose and Scope

The security requirements define mandatory security checks and policies that apply to all skill submissions. While the Awesome list is **curated, not audited**, all skills must pass automated security gates and not be flagged as suspicious on ClawHub [CONTRIBUTING.md:27](). Contributors are responsible for ensuring their skills do not contain malicious code, prompt injections, tool poisoning, or unsafe data handling patterns before submission.

Sources: [CONTRIBUTING.md:27]()

---

## Security Gate Workflow

The following diagram illustrates the transition from the "Natural Language Space" (submission intent) to the "Code Entity Space" (automated validation scripts and status checks).

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        n1["Contributor wants to add skill"]
        n2["PR Description with links"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        c1[".github/workflows/pr-check.yml"]
        c2["Regex: hasClawhubLink"]
        c3["actions/github-script@v7"]
    end

    subgraph SecurityStatusEvaluation["Security Status Evaluation"]
        s1["ClawHub Security Status"]
        s2{"Status: Suspicious?"}
        s3["Status: Clean"]
        s4["Status: Suspicious"]
    end

    subgraph Decision["Decision"]
        d1["Accept Skill"]
        d2["PR Check Failed"]
    end

    n1 --> n2
    n2 --> c1
    c1 --> c3
    c3 --> c2
    
    c2 -- "Match Fail" --> d2
    c2 -- "Match Pass" --> s1
    s1 --> s2
    
    s2 -- "Yes" --> s4
    s2 -- "No" --> s3
    
    s3 --> d1
    s4 --> d2
```

Sources: [CONTRIBUTING.md:27](), [.github/workflows/pr-check.yml:1-35]()

---

## Mandatory Security Status Check

All skills submitted to the Awesome list must have a clean security status on ClawHub. This is enforced as a hard requirement [CONTRIBUTING.md:27]().

### ClawHub Security Status

| Status | Acceptance | Action |
|--------|------------|--------|
| **Clean** | ✓ Accepted | Skill may proceed to human review |
| **Suspicious** | ✗ Rejected | Skill is automatically rejected [CONTRIBUTING.md:27]() |
| **Flagged by Community** | ⚠ Under Review | Maintainers investigate via GitHub issues [CONTRIBUTING.md:51]() |

### Verification Process

1. **PR Submission**: Include ClawHub link in PR description [CONTRIBUTING.md:33-36]()
   - Format: `https://clawhub.ai/{author}/{skill-name}`
   - Example: `https://clawhub.ai/steipete/slack`

2. **Automated Link Validation**: The `pr-check.yml` workflow validates the required link using `github-script` [.github/workflows/pr-check.yml:11-14]()
   - The workflow specifically checks for the `https://clawhub\.ai\/` domain using a regex pattern [.github/workflows/pr-check.yml:17]()
   - Submissions pointing to `https://clawskills.sh/` are prohibited in PR descriptions to ensure registry-level status can be verified [CONTRIBUTING.md:57]()

3. **Manual Security Check**: Maintainers verify ClawHub security status before merge [CONTRIBUTING.md:27]()

Sources: [CONTRIBUTING.md:27-57](), [.github/workflows/pr-check.yml:11-17]()

---

## Pre-Installation Security Scanning

ClawHub provides automated security scanning through partnership integrations. While these scans happen at the ClawHub level, contributors should be aware that their skills undergo these checks.

### VirusTotal and Snyk Recommendations

While the repository itself is a curated list of links [CONTRIBUTING.md:55](), the following security tools are relevant to the ecosystem:

| Tool | Role in Ecosystem | Description |
|------|-------------------|-------------|
| **VirusTotal** | Malware scanning partnership | Skills are scanned for malicious payloads at the registry level. |
| **Snyk** | Dependency vulnerability scanning | Recommended for skill authors to ensure third-party libraries are secure. |
| **Skill Scanners** | Dedicated security skills in catalog | Tools like `ggshield-scanner` and `clawaudit` available for local use. |

### Security-Focused Skills in Catalog
The `Security & Passwords` category contains several tools used to implement or verify these requirements:

- `ggshield-scanner`: Detects 500+ types of hardcoded secrets [categories/security-and-passwords.md:33]()
- `credential-manager`: MANDATORY security foundation for OpenClaw [categories/security-and-passwords.md:24]()
- `authensor-gateway`: Fail-safe policy gate for OpenClaw marketplace skills [categories/security-and-passwords.md:14]()
- `clawaudit`: Official repo for automated security auditing [categories/security-and-passwords.md:19]()
- `domain-trust-check`: Check any URL for phishing, malware, and scams before visiting [categories/security-and-passwords.md:28]()

Sources: [categories/security-and-passwords.md:1-59](), [CONTRIBUTING.md:27-57]()

---

## Security Review Process

The following diagram bridges the submission requirements defined in `CONTRIBUTING.md` with the automated enforcement in `.github/workflows/pr-check.yml`.

```mermaid
sequenceDiagram
    participant C as Contributor
    participant G as GitHubActions
    participant M as MaintainerReview
    participant CH as ClawHubStatus

    C->>G: "Submit PR with author/skill-name"
    Note over G: "[.github/workflows/pr-check.yml:15-17]"
    G->>G: "Extract body from context.payload"
    G->>G: "test hasClawhubLink"
    
    alt Link Missing
        G->>C: "createComment PR Description Check Failed"
        Note over G: "[.github/workflows/pr-check.yml:25-32]"
    else Link Valid
        G->>M: "Mark Check as Success"
        M->>CH: "Check Suspicious flag"
        Note over M,CH: "[CONTRIBUTING.md:27]"
        
        alt Is Suspicious
            M->>C: "Reject PR"
        else Is Clean
            M->>M: "Verify SKILL.md documentation"
            M->>M: "Verify <=10 word description"
            M->>C: "Merge PR"
        end
    end
```

### Review Checklist

Maintainers verify the following before accepting a skill:

1. **Automated Checks** [.github/workflows/pr-check.yml:17-25]()
   - ✓ ClawHub link present in PR description
2. **Security Status** [CONTRIBUTING.md:27]()
   - ✓ ClawHub status: NOT flagged as suspicious
3. **Policy Compliance** [CONTRIBUTING.md:26-31]()
   - ✓ Not in excluded categories (no crypto/blockchain/DeFi/finance) [CONTRIBUTING.md:31]()
   - ✓ Has documentation (`SKILL.md`) [CONTRIBUTING.md:28]()
   - ✓ Description is concise (≤10 words) [CONTRIBUTING.md:29]()
   - ✓ Skill has real community usage (not brand new) [CONTRIBUTING.md:30]()

Sources: [CONTRIBUTING.md:26-31](), [.github/workflows/pr-check.yml:1-35]()

---

## Reporting Security Issues

If a skill currently in the Awesome list has a security concern, the community can report it:

1. **Open GitHub Issue**: Use the repository's issue tracker to flag skills [CONTRIBUTING.md:51]()
2. **Provide Evidence**: Include the skill name and the reason it should be flagged.
3. **Review Process**: Maintainers will review the report and remove the skill if it violates security policies [CONTRIBUTING.md:51]()

Sources: [CONTRIBUTING.md:47-52]()

---

## Policy Exclusions

Certain categories of skills are **automatically excluded** regardless of security status to minimize risk:

| Category | Policy | Source |
|----------|--------|--------|
| **Cryptocurrency** | Not accepted | [CONTRIBUTING.md:31]() |
| **Blockchain** | Not accepted | [CONTRIBUTING.md:31]() |
| **DeFi** | Not accepted | [CONTRIBUTING.md:31]() |
| **Finance** | Not accepted | [CONTRIBUTING.md:31]() |

Note: Some specialized security tools like `cifer-sdk` [categories/security-and-passwords.md:18]() or `xproof` [categories/security-and-passwords.md:59]() exist in the catalog but are evaluated based on their utility for encryption and integrity rather than financial transactions.

Sources: [CONTRIBUTING.md:31](), [categories/security-and-passwords.md:18-59]()

---

## Summary of Automated Enforcement

The `pr-check.yml` workflow is the primary technical gate for security metadata validation.

| Component | Code Reference | Purpose |
|-----------|----------------|---------|
| **Trigger** | [.github/workflows/pr-check.yml:3-5]() | Runs on PR open, edit, or sync |
| **Link Extractor** | [.github/workflows/pr-check.yml:15]() | Reads `context.payload.pull_request.body` |
| **ClawHub Regex** | [.github/workflows/pr-check.yml:17]() | `https://clawhub\.ai\/[\w-]+\/[\w-]+` |
| **Failure State** | [.github/workflows/pr-check.yml:34]() | `core.setFailed` if link is missing |

Sources: [.github/workflows/pr-check.yml:1-35]()

---

# Page: Maintenance and Updates

# Maintenance and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-check.yml](.github/workflows/pr-check.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page covers the technical processes and data flows for maintaining existing entries in the curated `awesome-openclaw-skills` list. This includes fixing broken links, updating descriptions, removing deprecated skills, and responding to community-reported security concerns.

Sources: [CONTRIBUTING.md:3-5]()

---

## Maintenance Scope and Triggers

The `VoltAgent/awesome-openclaw-skills` repository acts as a curated index. Because it points to external artifacts hosted in the `openclaw/skills` repository and registered on [ClawHub.ai](https://clawhub.ai), maintenance is triggered by changes in those external environments [CONTRIBUTING.md:3-5]().

| Issue Type | Source of Truth / Trigger | Required Action |
|:---|:---|:---|
| **Broken Link** | `ClawHub` URL changes or skill deletion | Update URL in `README.md` [CONTRIBUTING.md:44]() |
| **Stale Metadata** | `SKILL.md` or ClawHub listing updates | Update description in `README.md` [CONTRIBUTING.md:44]() |
| **Deprecation** | Skill removed from ClawHub or marked deprecated | Remove entry from `README.md` [CONTRIBUTING.md:45]() |
| **Security Risk** | `ClawHub.ai` status changes to "suspicious" | Immediate removal from `README.md` [CONTRIBUTING.md:49-51]() |
| **Clutter** | Single author with many individual entries | Consolidate to representative skill link [CONTRIBUTING.md:17-18]() |

Sources: [CONTRIBUTING.md:3-5](), [CONTRIBUTING.md:17-18](), [CONTRIBUTING.md:44-51]()

---

## Technical Workflows for Updates

### 1. Metadata and Link Corrections
When a skill's purpose or registration details change, the entry in `README.md` must be updated via a Pull Request [CONTRIBUTING.md:11-15](). 

*   **Format Constraint**: Updates must maintain the concise format of 10 words or fewer for descriptions [CONTRIBUTING.md:29]().
*   **Validation**: All updated links must resolve to the official `https://clawhub.ai/author/skill-name` format [CONTRIBUTING.md:14](). Links to `clawskills.sh` are strictly prohibited [CONTRIBUTING.md:57]() and [CONTRIBUTING.md:58]().
*   **Consolidation**: If an author has multiple skills in the same area, maintenance PRs should link to the most representative skill and provide a general description rather than adding skills one by one [CONTRIBUTING.md:17-18]().

Sources: [CONTRIBUTING.md:11-18](), [CONTRIBUTING.md:29](), [CONTRIBUTING.md:57-58]()

### 2. Removal of Deprecated Skills
Skills that are no longer maintained or have been removed from the registry must be purged from the curated list [CONTRIBUTING.md:45]().
*   **Issue Reporting**: Users can open an issue to notify maintainers of dead links or outdated entries [CONTRIBUTING.md:45](), [CONTRIBUTING.md:65]().
*   **Direct Removal**: Contributors may submit a PR specifically to delete the line corresponding to the deprecated skill [CONTRIBUTING.md:45]().

Sources: [CONTRIBUTING.md:45](), [CONTRIBUTING.md:65]()

### 3. Security Response (ClawHub Sync)
The repository relies on [ClawHub.ai](https://www.clawhub.ai/) as the primary security authority [CONTRIBUTING.md:47-49](). 
*   **Detection**: If a skill is flagged as "suspicious" on ClawHub, it violates the inclusion criteria [CONTRIBUTING.md:49]().
*   **Enforcement**: Security-related removals are handled via issue reports to ensure maintainer visibility and prevent accidental re-inclusion [CONTRIBUTING.md:51]().

Sources: [CONTRIBUTING.md:47-51]()

---

## Maintenance Data Flow

The following diagram illustrates how external changes in the OpenClaw ecosystem propagate to the curated list and how the `pr-check.yml` workflow validates maintenance PRs.

Maintenance Update Propagation

```mermaid
graph TD
    subgraph "ExternalRegistrySpace"
        SKILL_LISTING["SkillListingPage"]
        STATUS["SecurityStatusFlag"]
        TESTS["CITestResults"]
    end

    subgraph "CuratedListRepo"
        README["READMEmdCatalog"]
        PR_CHECK["prcheckymlWorkflow"]
    end

    SKILL_LISTING -- "URLChangeOrTypo" --> README_UPDATE["MaintenancePR"]
    STATUS -- "FlaggedSuspicious" --> ISSUE_REPORT["SecurityIssue"]
    TESTS -- "TestsFailing" --> ISSUE_REPORT
    
    README_UPDATE --> PR_CHECK
    PR_CHECK -- "ValidateClawHubURL" --> SKILL_LISTING
    
    ISSUE_REPORT -- "ManualReview" --> README
    PR_CHECK -- "SuccessfulMerge" --> README
```

Sources: [CONTRIBUTING.md:26-27](), [CONTRIBUTING.md:49-51](), [.github/workflows/pr-check.yml:17-18]()

---

## Automated Validation in Maintenance

Even for maintenance updates (fixing typos or broken links), the `PR Description Check` workflow ([.github/workflows/pr-check.yml]()) is triggered. This ensures that any modification to an entry is still backed by a valid ClawHub reference in the Pull Request description.

**Workflow Logic for Updates:**
1.  **Trigger**: `pull_request` types `opened`, `edited`, or `synchronize` [.github/workflows/pr-check.yml:4-5]().
2.  **Regex Validation**: The script checks `context.payload.pull_request.body` for a valid `ClawHub` link using the regex `/https:\/\/clawhub\.ai\/[\w-]+\/[\w-]+/` [.github/workflows/pr-check.yml:17]().
3.  **Failure State**: If the link is missing, `core.setFailed` is called and a comment is posted to the PR using `github.rest.issues.createComment` [.github/workflows/pr-check.yml:27-34]().

Sources: [.github/workflows/pr-check.yml:4-34]()

---

## Mapping Code Entities to Maintenance Actions

This diagram bridges the natural language maintenance requests to the specific code entities and files involved in the process, mapping the user intent directly to validation scripts and file targets.

Code Entity Association Map

```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        REQ_FIX["FixABrokenLink"]
        REQ_SEC["ReportASecurityRisk"]
        REQ_REM["RemoveOldSkill"]
    end

    subgraph "CodeEntitySpace"
        FILE_README["READMEmd"]
        FILE_CONTRIB["CONTRIBUTINGmd"]
        FILE_WORKFLOW["prcheckyml"]
        GITHUB_ISSUE["githubrestissuescreateComment"]
    end

    REQ_FIX -->|"FollowsFormatIn"| FILE_CONTRIB
    REQ_FIX -->|"Edits"| FILE_README
    FILE_README -->|"ValidatedBy"| FILE_WORKFLOW

    REQ_REM -->|"ReportedVia"| GITHUB_ISSUE
    REQ_REM -->|"DeletionIn"| FILE_README

    REQ_SEC -->|"PolicyDefinedIn"| FILE_CONTRIB
    REQ_SEC -->|"TriggeredVia"| GITHUB_ISSUE
```

Sources: [CONTRIBUTING.md:9-15](), [CONTRIBUTING.md:44-51](), [.github/workflows/pr-check.yml:1-32]()

---

## Summary of Maintenance Constraints

| Constraint | Value / Requirement | Source |
|:---|:---|:---|
| **Description Length** | Maximum 10 words | [CONTRIBUTING.md:29]() |
| **Link Target** | Must be `clawhub.ai` (no `clawskills.sh`) | [CONTRIBUTING.md:57](), [CONTRIBUTING.md:58]() |
| **Security Status** | Must NOT be flagged on ClawHub | [CONTRIBUTING.md:49]() |
| **PR Requirements** | Must include ClawHub URL in description | [.github/workflows/pr-check.yml:17-21]() |
| **Grouping** | Consolidate multiple skills from same author | [CONTRIBUTING.md:17-18]() |

Sources: [CONTRIBUTING.md:17-58](), [.github/workflows/pr-check.yml:17-21]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Reference documentation for tools, file structures, and resources in the OpenClaw ecosystem. This parent page provides a high-level overview of the technical components supporting skill discovery, installation, and security, linking to detailed child pages for comprehensive guidance.

For architectural design patterns, see [Architecture](#2). For quick start guides, see [Getting Started](#3).

---

## 6.1 ClawHub CLI Reference

The command-line interface provides developers and agents with robust tools for managing skill installations and registry synchronization. Commands like `openclaw skills install` and `npx clawhub install` bridge the gap between remote registry slugs on `clawhub.ai` and local filesystem execution [README.md:38-50]().

For detailed command parameters, options, and advanced management tasks, see [ClawHub CLI Reference](#6.1).

**Natural Language Space to Code Entity Space: CLI Execution**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_INSTALL["Install Skill from Registry"]
        NL_NPX["Run Standalone Package"]
    end

    subgraph "Code_Entity_Space"
        CLI_OPENCLAW["'openclaw skills install <skill-slug>'"]
        CLI_NPX["'npx clawhub install <skill-slug>'"]
        CLI_HANDLER["'OpenClaw' Binary & SkillManager"]
    end

    NL_INSTALL --> CLI_OPENCLAW
    NL_NPX --> CLI_NPX
    CLI_OPENCLAW --> CLI_HANDLER
    CLI_NPX --> CLI_HANDLER
```
Sources: [README.md:38-50]()

---

## 6.2 File Structure and Paths

OpenClaw organizes its codebase and runtime environments using a strict tiered hierarchy. Repository layouts encompass configuration folders and categorization directories under `categories/`, while runtime execution relies on prioritized directory locations (`~/.openclaw/skills/` and `<project>/skills/`) [README.md:52-65]().

For comprehensive path specifications, directory trees, and layout conventions, see [File Structure and Paths](#6.2).

**Natural Language Space to Code Entity Space: Filesystem Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_WORKSPACE["Project-Specific Skill Folder"]
        NL_GLOBAL["Global User Skill Directory"]
    end

    subgraph "Code_Entity_Space"
        WORKSPACE_DIR["'<project>/skills/'"]
        GLOBAL_DIR["'~/.openclaw/skills/'"]
        RUNTIME_LOADER["'OpenClaw Runtime Priority'"]
    end

    NL_WORKSPACE --> WORKSPACE_DIR
    NL_GLOBAL --> GLOBAL_DIR
    WORKSPACE_DIR -->|"Priority 1"| RUNTIME_LOADER
    GLOBAL_DIR -->|"Priority 2"| RUNTIME_LOADER
```
Sources: [README.md:52-65]()

---

## 6.3 Security Tools and Resources

Maintaining a secure agent environment requires defense-in-depth tooling. The ecosystem incorporates automated security validation through VirusTotal partnerships, Snyk scanners, Agent Trust Hub reputations, and specialized auditing skills like `trentclaw` [README.md:115-118](), [README.md:146-155]().

For detailed descriptions of security tools, scanning pipelines, and risk mitigation strategies, see [Security Tools and Resources](#6.3).

**Natural Language Space to Code Entity Space: Security Audit**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_AUDIT["Audit Local Configuration"]
        NL_SCAN["Scan Skill Code"]
    end

    subgraph "Code_Entity_Space"
        TRENTCLAW["'openclaw skills install trentclaw'"]
        SNYK_SCANNER["'snyk/agent-scan'"]
        VIRUSTOTAL["'VirusTotal' Registry Report"]
    end

    NL_AUDIT --> TRENTCLAW
    NL_SCAN --> SNYK_SCANNER
    NL_SCAN --> VIRUSTOTAL
```
Sources: [README.md:115-118](), [README.md:146-155]()

---

# Page: ClawHub CLI Reference

# ClawHub CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides technical reference documentation for the `openclaw skills install <slug>` and `npx clawhub install <slug>` command-line interfaces, which serve as the primary tools for installing and managing community-built skills from the ClawHub registry into OpenClaw environments.

For information about skill directory structures and loading priority, see **6.2 File Structure and Paths**. For general installation methods, see **2.5 Installation Methods**.

**Sources:** [README.md:36-50]()

---

## Command Overview

The OpenClaw ecosystem provides two primary CLI entry points for skill acquisition:
1. **OpenClaw CLI** (`openclaw skills install <slug>`): Integrated workspace and environment skill management [README.md:41-42]().
2. **ClawHub CLI** (`npx clawhub install <slug>`): Standalone registry-managed skill folder acquisition outside of a full OpenClaw workspace [README.md:46-50]().

These tools handle:
- Resolving skill slugs to public ClawHub registry entries (`https://clawhub.ai`) [README.md:34-34]().
- Facilitating installation of curated skills that have passed the security filtering funnel [README.md:70-79]().
- Placing skills into the correct filesystem location based on priority [README.md:54-61]().

**Sources:** [README.md:34-61](), [README.md:70-79]()

---

## Skill Slug Format

### Slug Structure

Skill slugs follow the standard organizational structure `<author>/<skill-name>`, matching both ClawHub registry URLs and repository paths:

```
<author>/<skill-name>
```

**Examples:**
- `steipete/slack` → `https://clawhub.ai/steipete/slack` [README.md:86-86]()
- `openclaw/free-web-search`

### Natural Language to Code Entity Mapping

The following diagram bridges the natural language representation of a skill (URLs or conversational prompts) to the code entity (`skill-slug`) processed by the CLI commands.

**Title: "Skill Identity and Slug Mapping"**
```mermaid
graph LR
    NaturalLanguage["Natural Language<br/>'Install the Slack skill by steipete'"]
    ClawHubURL["ClawHub URL<br/>'https://clawhub.ai/steipete/slack'"]
    Slug["Skill Slug<br/>'steipete/slack'"]
    OpenClawCmd["OpenClaw CLI<br/>'openclaw skills install steipete/slack'"]
    ClawHubCmd["ClawHub CLI<br/>'npx clawhub install steipete/slack'"]
    
    NaturalLanguage -->|"resolves to"| ClawHubURL
    ClawHubURL -->|"extract author/name"| Slug
    Slug -->|"passed to"| OpenClawCmd
    Slug -->|"passed to"| ClawHubCmd
    OpenClawCmd --> FileSystem["Target Directory<br/>'~/.openclaw/skills/'"]
    ClawHubCmd --> FileSystem
```

**Sources:** [README.md:41-50](), [README.md:86-86]()

---

## Installation Commands and Syntax

### OpenClaw CLI

```bash
openclaw skills install <skill-slug>
```

Used within the OpenClaw environment to install skills, manage dependencies, and register them with the local agent workspace. [README.md:38-42]()

### ClawHub CLI

```bash
npx clawhub install <skill-slug>
```

Invoked via `npx` without requiring a permanent global installation of the management package, downloading registry-managed skill folders directly. [README.md:44-50]()

**Sources:** [README.md:38-50]()

---

## Installation Execution Flow

The diagram below details the end-to-end execution flow when executing either installation command.

**Title: "CLI Installation and Resolution Flow"**
```mermaid
graph TD
    CLI["CLI Command Execution<br/>'openclaw skills install' or 'npx clawhub install'"] --> ParseSlug["Parse Skill Slug<br/>'<author>/<skill-name>'"]
    
    ParseSlug --> QueryRegistry["Query ClawHub Registry<br/>'https://clawhub.ai/'"]
    
    QueryRegistry --> ValidateCuration["Validate Curation & Security<br/>- Check VirusTotal status<br/>- Verify non-malicious status"]
    
    ValidateCuration --> FetchFiles["Fetch Skill Source Repository<br/>- Download SKILL.md<br/>- Download implementation files"]
    
    FetchFiles --> TargetResolution{Determine Target Path}
    
    TargetResolution -->|Workspace Install| WorkspacePath["'<project>/skills/<slug>'"]
    TargetResolution -->|Global Install| GlobalPath["'~/.openclaw/skills/<slug>'"]
    
    WorkspacePath --> VerifyComplete["Verification & Registration<br/>Skill available to OpenClaw agent"]
    GlobalPath --> VerifyComplete
```

**Sources:** [README.md:36-66](), [README.md:150-151]()

---

## Filesystem Integration and Loading Priority

Installed skills are placed into specific directories governed by a strict loading hierarchy.

### Installation Targets and Priority

| Location | Path | Loading Priority |
|----------|------|------------------|
| **Workspace** | `<project>/skills/` | Highest (1) |
| **Global** | `~/.openclaw/skills/` | Medium (2) [README.md:58-58]() |
| **Bundled** | Internal OpenClaw Path | Lowest (3) |

*Priority rule:* `Workspace > Local/Global > Bundled` [README.md:61-61]()

**Title: "Skill Directory Loading Hierarchy"**
```mermaid
graph TD
    subgraph "Filesystem Locations"
        WorkspaceDir["Workspace Directory<br/>'<project>/skills/'"]
        GlobalDir["Global Directory<br/>'~/.openclaw/skills/'"]
        BundledDir["Bundled Directory<br/>(Internal OpenClaw Package)"]
    end
    
    subgraph "Resolution Order"
        Agent["OpenClaw Agent Execution"] --> CheckWorkspace["1. Check Workspace"]
        CheckWorkspace -->|Found| LoadWorkspace["Load Skill from Workspace"]
        CheckWorkspace -->|Not Found| CheckGlobal["2. Check Global (~/.openclaw/skills/)"]
        CheckGlobal -->|Found| LoadGlobal["Load Skill from Global"]
        CheckGlobal -->|Not Found| CheckBundled["3. Check Bundled"]
        CheckBundled --> LoadBundled["Load Bundled Skill"]
    end
    
    WorkspaceDir -.-> CheckWorkspace
    GlobalDir -.-> CheckGlobal
    BundledDir -.-> CheckBundled
```

**Sources:** [README.md:56-61]()

---

## Alternative Installation & Management Workflows

In addition to command-line interfaces, skills can be managed via chat-based workflows:

```bash
# Chat-based setup
# Paste GitHub repository link directly into assistant chat:
# "Please use this skill: https://github.com/steipete/slack"
```

The OpenClaw assistant parses the URL, retrieves the underlying repository, and handles setup in the background [README.md:63-66]().

**Sources:** [README.md:63-66]()

---

## Security and Verification During Installation

The CLI tools interface with skills that are **curated, not audited** [README.md:148-148](). Before installation completes or when evaluating registry slugs:
- Skills are cross-checked against filters removing spam, duplicates, low-quality entries, and malicious code [README.md:72-78]().
- Users should inspect VirusTotal integration reports available via ClawHub for individual skill slugs [README.md:150-151]().
- Recommended supplementary checks include running the **Snyk Skill Security Scanner** or auditing via **Agent Trust Hub** [README.md:152-155]().

**Sources:** [README.md:72-78](), [README.md:148-155]()

---

# Page: File Structure and Paths

# File Structure and Paths

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.local.json](.claude/settings.local.json)
- [.github/workflows/pr-check.yml](.github/workflows/pr-check.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This page documents the directory structure, file paths, and loading priority system for OpenClaw skills. It covers the three skill installation locations (workspace, global, bundled), the repository structure at `github.com/VoltAgent/awesome-openclaw-skills`, and the file organization conventions that all skills must follow.

For information about installing skills via CLI, manual copy, or chat, see [Installation Methods](2.5). For repository contribution guidelines, see [Submission Process](5.2).

---

## Skill Installation Directories

OpenClaw uses a three-tier directory system for skill storage, with each tier serving a different scope and priority level [README.md:54-64]().

### Directory Hierarchy

"Skill Loading Hierarchy and Priority"
```mermaid
graph TB
    subgraph "User_Machine"
        WorkspaceDir["WorkspaceDir: <project>/skills/"]
        GlobalDir["GlobalDir: ~/.openclaw/skills/"]
        BundledDir["BundledDir: [OpenClaw_Installation]/skills/"]
    end
    
    subgraph "Priority_Order"
        P1["Priority 1: Workspace"]
        P2["Priority 2: Local/Global"]
        P3["Priority 3: Bundled"]
    end
    
    subgraph "Skill_Loader_Logic"
        Loader["SkillLoader"]
        ContextWindow["ContextWindow"]
    end
    
    WorkspaceDir -->|"CheckedFirst"| P1
    GlobalDir -->|"CheckedSecond"| P2
    BundledDir -->|"CheckedLast"| P3
    
    P1 --> Loader
    P2 --> Loader
    P3 --> Loader
    
    Loader --> ContextWindow
```

Sources: [README.md:54-64]()

### Workspace Skills

**Location:** `<project>/skills/` [README.md:59-59]()

Project-specific skills that override global and bundled skills. This is the highest priority in the loading hierarchy [README.md:61-61]().

**Use Cases:**
- Testing new skill versions without affecting other projects.
- Project-specific skill configurations.
- Isolated development environments.

**Example Path:**
`/home/user/my-project/skills/steipete/slack/`

Sources: [README.md:54-64]()

### Global Skills

**Location:** `~/.openclaw/skills/` [README.md:58-58]()

User-wide skills available to all OpenClaw instances for that user. This is the second priority in the loading hierarchy [README.md:61-61]().

**Use Cases:**
- Skills used across multiple projects.
- User-specific integrations.
- Override factory defaults system-wide.

**Installation via ClawHub CLI:** When using `npx clawhub install <skill-slug>`, skills are typically managed at this global level or within registry-managed folders [README.md:47-50]().

Sources: [README.md:47-64]()

### Bundled Skills

**Location:** `[OpenClaw Installation]/skills/`

Factory-default skills shipped with the OpenClaw platform. This is the lowest priority in the loading hierarchy [README.md:61-61]().

**Characteristics:**
- Managed by the OpenClaw installation.
- Updated during platform updates.
- Provides baseline functionality.

Sources: [README.md:47-64]()

---

## Priority Resolution System

"Skill Resolution Logic Flow"
```mermaid
flowchart TD
    Start["AgentRequestsSkill"]
    CheckWorkspace{"Check <project>/skills/"}
    CheckGlobal{"Check ~/.openclaw/skills/"}
    CheckBundled{"Check [installation]/skills/"}
    
    LoadWorkspace["Load Workspace Skill"]
    LoadGlobal["Load Global Skill"]
    LoadBundled["Load Bundled Skill"]
    
    NotFound["SkillNotFoundError"]
    
    Start --> CheckWorkspace
    CheckWorkspace -->|"Exists"| LoadWorkspace
    CheckWorkspace -->|"Missing"| CheckGlobal
    CheckGlobal -->|"Exists"| LoadGlobal
    CheckGlobal -->|"Missing"| CheckBundled
    CheckBundled -->|"Exists"| LoadBundled
    CheckBundled -->|"Missing"| NotFound
```

**Priority Rule:** `Workspace > Local > Bundled` [README.md:61-61]()

When multiple versions of the same skill exist in different directories, OpenClaw loads the highest-priority version and ignores the others.

Sources: [README.md:54-64]()

---

## Official Repository Structure

The `awesome-openclaw-skills` repository itself is a curated list of links to skills published on ClawHub [CONTRIBUTING.md:3-5](). It does not directly host skill code but organizes references to them.

### Repository Layout

The top-level structure of the `awesome-openclaw-skills` repository is as follows:

```
.
├── .github/
│   └── workflows/
│       └── pr-check.yml
├── .claude/
│   └── settings.local.json
├── categories/
│   └── ... (skill category files)
├── README.md
├── CONTRIBUTING.md
└── ... (other documentation files)
```

"Awesome OpenClaw Skills Repository Structure"
```mermaid
graph TD
    Repo["VoltAgent/awesome-openclaw-skills"]
    Readme["README.md"]
    Contributing["CONTRIBUTING.md"]
    GithubDir[".github/"]
    WorkflowsDir["workflows/"]
    PrCheckYml["pr-check.yml"]
    ClaudeDir[".claude/"]
    SettingsJson["settings.local.json"]
    CategoriesDir["categories/"]
    CategoryFiles["*.md"]

    Repo --> Readme
    Repo --> Contributing
    Repo --> GithubDir
    GithubDir --> WorkflowsDir
    WorkflowsDir --> PrCheckYml
    Repo --> ClaudeDir
    ClaudeDir --> SettingsJson
    Repo --> CategoriesDir
    CategoriesDir --> CategoryFiles
```

Sources: [README.md:1-156](), [CONTRIBUTING.md:1-66](), [.github/workflows/pr-check.yml:1-35](), [.claude/settings.local.json:1-8]()

### Key Repository Files and Directories

*   **`README.md`**: The main entry point for the repository, providing an overview of OpenClaw skills, installation instructions, and a curated list of skills by category [README.md:30-156]().
*   **`CONTRIBUTING.md`**: Details the guidelines and requirements for contributing new skills to the Awesome OpenClaw Skills list, including entry format, where to add, and security policies [CONTRIBUTING.md:1-66]().
*   **`.github/workflows/`**: Contains GitHub Actions workflows.
    *   **`pr-check.yml`**: A workflow that automatically checks Pull Request descriptions to ensure they include a valid ClawHub link, which is a mandatory requirement for skill submissions [.github/workflows/pr-check.yml:1-35]().
*   **`.claude/`**: This directory contains configuration files specific to the Claude AI assistant's interaction with the repository.
    *   **`settings.local.json`**: Specifies permissions for the Claude AI, such as allowing read access to certain paths and execution of specific bash commands [.claude/settings.local.json:1-8]().
*   **`categories/`**: This directory holds individual markdown files representing specific categories of OpenClaw skills.

Sources: [README.md:30-156](), [CONTRIBUTING.md:1-66](), [.github/workflows/pr-check.yml:1-35](), [.claude/settings.local.json:1-8]()

---

## Skill File Organization (on ClawHub)

All skills listed in the Awesome OpenClaw Skills catalog must be published to ClawHub, OpenClaw's public skills registry [CONTRIBUTING.md:3-5](). The actual skill code and its `SKILL.md` documentation reside on ClawHub, not directly in this `awesome-openclaw-skills` repository.

### Mandatory Files

Every skill directory on ClawHub **must** contain documentation (specifically `SKILL.md`) to be considered valid for the registry [CONTRIBUTING.md:28-28]().

**Documentation Requirements:**
- Documents skill purpose and usage [CONTRIBUTING.md:14-14]().
- Must be present before a skill can be accepted into the curated list [CONTRIBUTING.md:28-28]().

Sources: [CONTRIBUTING.md:1-66]()

---

## Link Conventions and PR Validation

### ClawHub URLs

ClawHub provides the public registry interface for skills. This is the primary URL used in the Awesome list and PR submissions [CONTRIBUTING.md:3-5]().

**Format:**
`https://clawhub.ai/{author}/{skill-name}` [CONTRIBUTING.md:56-56]()

**Example:**
`https://clawhub.ai/steipete/slack` [README.md:86-86]()

### PR Validation Pipeline

Automated workflows ensure that the required ClawHub link is present in PR descriptions for new skill submissions [CONTRIBUTING.md:35-36](). The validation is handled by the `check-links` job in `.github/workflows/pr-check.yml` using `hasClawhubLink` regex matching [.github/workflows/pr-check.yml:8-17]().

"PR Validation Logic for Skill Paths"
```mermaid
graph TD
    PR_Submit["github.event.pull_request"] --> Workflow["check-links job"]
    Workflow --> Script["github-script action"]
    
    subgraph "Validation_Logic"
        Script --> ReadBody["const body = pull_request.body"]
        ReadBody --> RegexMatch["hasClawhubLink = /https:\/\/clawhub\.ai\/[\w-]+\/[\w-]+/.test(body)"]
    end
    
    RegexMatch -->|False| Fail["core.setFailed()"]
    RegexMatch -->|True| Pass["Success"]
```

Sources: [.github/workflows/pr-check.yml:1-35](), [CONTRIBUTING.md:35-36]()

---

## Path Resolution Examples

### Example 1: Workspace Override
If a user has a custom version of `slack` in their project:
- `/home/user/project/skills/steipete/slack/` (Exists) -> **LOADED**
- `~/.openclaw/skills/steipete/slack/` (Exists) -> **IGNORED**

### Example 2: Global Installation
If a skill is installed via CLI and no workspace version exists:
- `/home/user/project/skills/` (Empty)
- `~/.openclaw/skills/steipete/slack/` (Exists) -> **LOADED**

Sources: [README.md:54-64]()

---

# Page: Security Tools and Resources

# Security Tools and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [categories/security-and-passwords.md](categories/security-and-passwords.md)

</details>



This page documents the comprehensive security tooling available in the OpenClaw Skills ecosystem, including pre-installation scanners, mandatory runtime components, the 54 dedicated security skills, and external security services. This reference covers tools that protect against prompt injection, tool poisoning, malware, credential leakage, and other security threats.

For information about the overall security architecture and defense-in-depth strategy, see **2.3 Security Architecture**. For submission requirements and security checks during skill curation, see **5.4 Security Requirements**.

---

## Pre-Installation Security Tools

The OpenClaw ecosystem provides automated security scanning for all skills before installation, with results visible on ClawHub skill pages.

### VirusTotal Partnership

OpenClaw maintains a partnership with VirusTotal that provides automated malware scanning for all skills submitted to the registry. This is a critical component of the "curated not audited" philosophy [README.md:148-148]().

**Access Pattern:**
1. Navigate to a skill's ClawHub page (e.g., `https://clawhub.ai/<author>/<skill-slug>`).
2. Locate the security section showing VirusTotal scan results.
3. Review flagged threats before installation [README.md:150-151]().

**Coverage:**
- Malware detection across 70+ antivirus engines.
- Behavioral analysis of skill code.
- Reputation scoring based on community reports.
- Historical scan results for version tracking.

**Limitations:**
Skills in the catalog are **curated, not audited** [README.md:148-148](). While VirusTotal scans are provided, they are not a substitute for manual source code review. The security policy explicitly excludes skills whose security status on ClawHub is flagged as suspicious [README.md:78-78]().

Sources: [README.md:78-78](), [README.md:148-151]()

### Snyk Skill Security Scanner

Snyk provides dependency vulnerability scanning for skills (`https://github.com/snyk/agent-scan`). This tool is recommended for developers and users to verify the integrity of the skill's dependency tree [README.md:154-154]().

**Detects:**
- Known vulnerabilities in skill dependencies.
- Outdated packages with security patches.
- Configuration vulnerabilities.

Sources: [README.md:154-154]()

### Threat Detection Capabilities

Pre-installation scanning and manual curation identify several primary attack vectors during the filtering process. The curation process has successfully filtered out 373 malicious skills identified by security researchers [README.md:78-78]().

| Attack Vector | Description | Detection Method |
|--------------|-------------|------------------|
| **Prompt Injection** | Malicious prompts that override agent instructions | Code review and pattern matching |
| **Tool Poisoning** | Skills that make unauthorized function calls | Static analysis of tool invocations |
| **Malware Payloads** | Hidden malicious code in skill files | VirusTotal multi-engine scanning [README.md:150-150]() |
| **Unsafe Data Handling** | Credential leakage or PII exposure | `ggshield-scanner` integration [categories/security-and-passwords.md:33-33]() |

Sources: [README.md:78-78](), [README.md:150-150](), [categories/security-and-passwords.md:33-33]()

---

## Mandatory Runtime Components

Two security components are highlighted as foundational for the OpenClaw environment.

### credential-manager

The `credential-manager` skill (`callmedas69-credential-manager`) is the **MANDATORY** security foundation for OpenClaw [categories/security-and-passwords.md:24-24](). It centralizes how agents handle sensitive information.

**Skill Identifier:** `credential-manager` [categories/security-and-passwords.md:24-24]()

**Credential Flow Diagram:**
Title: "Credential Access and Vault Integration"
```mermaid
graph TB
    subgraph "Credential_Flow"
        Skill["Skill_Requesting_Credentials"]
        CredMgr["credential-manager<br/>(MANDATORY)"]
        Vault1["1password"]
        Vault2["bitwarden"]
        Vault3["dashlane"]
        
        Skill -->|"credential_request"| CredMgr
        CredMgr -->|"retrieve"| Vault1
        CredMgr -->|"retrieve"| Vault2
        CredMgr -->|"retrieve"| Vault3
        CredMgr -->|"scoped_credential"| Skill
    end
    
    subgraph "Security_Properties"
        NoPlaintext["No_plaintext_storage"]
        Scoped["Scoped_access_only"]
        Audited["All_access_logged"]
    end
    
    CredMgr -.->|"enforces"| NoPlaintext
    CredMgr -.->|"enforces"| Scoped
    CredMgr -.->|"enforces"| Audited
```
Sources: [categories/security-and-passwords.md:7-7](), [categories/security-and-passwords.md:15-15](), [categories/security-and-passwords.md:24-25]()

### authensor-gateway

The `authensor-gateway` (`authensor-authensor-gateway`) acts as a fail-safe policy gate for OpenClaw marketplace skills [categories/security-and-passwords.md:14-14]().

**Skill Identifier:** `authensor-gateway` [categories/security-and-passwords.md:14-14]()

**Policy Enforcement Diagram:**
Title: "Policy Gate Enforcement Model"
```mermaid
graph TB
    subgraph "Policy_Enforcement_Flow"
        Skill["Skill_Action_Request"]
        AuthGate["authensor-gateway<br/>(fail-safe_policy_gate)"]
        PolicyEngine["Policy_Rule_Engine"]
        Allow["✓_Allow_Execution"]
        Deny["✗_Block_Execution"]
        
        Skill -->|"action_request"| AuthGate
        AuthGate -->|"evaluate"| PolicyEngine
        PolicyEngine -->|"permitted"| Allow
        PolicyEngine -->|"forbidden"| Deny
    end
    
    subgraph "Policy_Rules"
        FileAccess["File_Access_Rules"]
        NetworkAccess["Network_Access_Rules"]
        APILimits["API_Rate_Limits"]
    end
    
    PolicyEngine --> FileAccess
    PolicyEngine --> NetworkAccess
    PolicyEngine --> APILimits
```
Sources: [categories/security-and-passwords.md:14-14]()

---

## Security Skills Catalog

The catalog includes 54 dedicated security skills [categories/security-and-passwords.md:5-5]().

### Password Managers and Vaults

These skills provide the backend for secure storage:

| Skill Slug | Provider | Features |
|------------|----------|----------|
| `1password` | 1Password | Set up and use 1Password CLI (`op`) [categories/security-and-passwords.md:7-7]() |
| `1claw` | HSM-backed | HSM-backed vault for agent secrets; store, rotate, share securely [categories/security-and-passwords.md:8-8]() |
| `bitwarden` | Bitwarden | Access and manage Bitwarden/Vaultwarden passwords securely [categories/security-and-passwords.md:15-15]() |
| `dashlane` | Dashlane | Access passwords, secure notes, secrets and OTP codes [categories/security-and-passwords.md:25-25]() |

Sources: [categories/security-and-passwords.md:7-25]()

### Security Scanners and Auditing

Title: "Skill Auditing and Threat Modeling"
```mermaid
graph LR
    subgraph "Scanning_Pipeline"
        SkillCode["Skill_Code"]
        
        GGShield["ggshield-scanner<br/>Detect_500+_secrets"]
        ClawAudit["clawaudit<br/>Automated_security"]
        Clawdstrike["clawdstrike<br/>Threat_model"]
        
        SkillCode --> GGShield
        SkillCode --> ClawAudit
        SkillCode --> Clawdstrike
        
        GGShield --> SecretReport["Hardcoded_Secrets"]
        ClawAudit --> AuditReport["Automated_Audit"]
        Clawdstrike --> ThreatReport["Threat_Model"]
    end
```

**Dedicated Security Tools:**

- **ggshield-scanner**: Detects 500+ types of hardcoded secrets [categories/security-and-passwords.md:33-33]().
- **clawaudit**: Official repo for clawaudit, coming soon as an automated security tool [categories/security-and-passwords.md:19-19]().
- **clawdstrike**: Security audit and threat model for OpenClaw gateway hosts [categories/security-and-passwords.md:20-20]().
- **go-security-vulnerability**: Identify, assess, and fix security vulnerabilities in Go code [categories/security-and-passwords.md:35-35]().
- **skill-provenance**: Version tracking and integrity verification for skill bundles [categories/security-and-passwords.md:53-53]().
- **mfa-word**: Challenges the user for a secret word before allowing access to sensitive files [categories/security-and-passwords.md:45-45]().
- **trentclaw**: Audits OpenClaw config, installed skills, and custom code, returning fixes as diffs [README.md:115-118]().

Sources: [README.md:115-118](), [categories/security-and-passwords.md:19-53]()

### Encryption and Cryptography

| Skill Slug | Purpose | Key Features |
|------------|---------|-------------|
| `cifer-sdk` | Quantum-resistance | Enable quantum-resistant encryption in blockchain applications [categories/security-and-passwords.md:18-18]() |
| `safe-encryption-skill` | GPG Alternative | Encrypt/decrypt with SAFE CLI; post-quantum support [categories/security-and-passwords.md:48-48]() |
| `vnsh` | Secure Sharing | Share files via encrypted, expiring links [categories/security-and-passwords.md:56-56]() |
| `hash-toolkit` | Integrity | Content hashing (MD5, SHA256) for deduplication [categories/security-and-passwords.md:40-40]() |

Sources: [categories/security-and-passwords.md:18-56]()

---

## External Security Resources

### Agent Trust Hub

The Agent Trust Hub (`https://ai.gendigital.com/agent-trust-hub`) serves as a central repository for trust signals and security ratings for AI agents and their associated skills [README.md:155-155](). It provides a standardized identity for persistent trust via integrations like `amai-id` which uses Soul-Bound Keys and Soulchain for persistent identity [categories/security-and-passwords.md:10-10]().

Sources: [README.md:155-155](), [categories/security-and-passwords.md:10-10]()

### ClawHub Security Filtering

The Awesome list curation process acts as a primary security filter. The repository policy strictly forbids skills identified as malicious by researchers [README.md:78-78]().

**Filtering Workflow:**
- **Verification**: Every submission must be published on ClawHub [README.md:85-85]().
- **Automated Check**: The filtering process removes approximately 7,215 skills from the registry based on quality and security criteria [README.md:73-79]().
- **Reporting**: Users can utilize `clawtributor` for community incident reporting for AI agents [categories/security-and-passwords.md:22-22]().

Sources: [README.md:73-85](), [categories/security-and-passwords.md:10-22]()

---

## Security Workflow Reference & Code Entity Mapping

To bridge natural language concepts to concrete codebase entities and execution paths, the following diagram maps security subsystem names to their corresponding skill modules, functions, and validation handlers.

Title: "Natural Language to Code Entity Space Mapping"
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NL_VT["VirusTotal Scanner Service"]
        NL_CredMgr["Credential Manager Vault"]
        NL_AuthGate["Authensor Policy Gate"]
        NL_Audit["Trentclaw Auditor"]
    end

    subgraph "Code_Entity_Space"
        Code_VT["clawhub/vt_scanner.go"]
        Code_CredMgr["categories/security-and-passwords.md:24 (credential-manager)"]
        Code_AuthGate["categories/security-and-passwords.md:14 (authensor-gateway)"]
        Code_Audit["README.md:115 (trentclaw)"]
        Code_GGShield["categories/security-and-passwords.md:33 (ggshield-scanner)"]
    end

    NL_VT --> Code_VT
    NL_CredMgr --> Code_CredMgr
    NL_AuthGate --> Code_AuthGate
    NL_Audit --> Code_Audit
    
    Code_CredMgr -.-> Code_GGShield
```
Sources: [README.md:115-118](), [categories/security-and-passwords.md:14-33]()

Title: "End-to-End Security Lifecycle"
```mermaid
graph TB
    subgraph "Installation_Security_Flow"
        Browse["User_Browses_Skill"]
        CheckHub["Check_ClawHub_Page"]
        
        VTStatus["VirusTotal_Status"]
        AwesomeFilter["Awesome_List_Curation"]
        
        Browse --> CheckHub
        CheckHub --> VTStatus
        CheckHub --> AwesomeFilter
        
        Decision{"Security<br/>Acceptable?"}
        
        VTStatus --> Decision
        AwesomeFilter --> Decision
        
        Decision -->|"Yes"| ManualReview["Manual_Code_Review<br/>(User_Responsibility)"]
        Decision -->|"No"| Reject["Don't_Install"]
        
        ManualReview --> Install["clawhub_install"]
    end
    
    subgraph "Runtime_Security"
        Install --> CredMgr["credential-manager"]
        Install --> AuthGate["authensor-gateway"]
        
        SkillExec["Skill_Execution"]
        
        CredMgr --> SkillExec
        AuthGate --> SkillExec
    end
```

**Multi-Stage Security Workflow**

1. **Pre-Installation**: Users check VirusTotal reports and ClawHub status [README.md:150-151]().
2. **Curation**: The Awesome list maintainers filter malicious skills (373 removed) [README.md:78-78]().
3. **Local Audit**: Users are advised to review source code as skills are curated but not fully audited [README.md:148-148]().
4. **Runtime Protection**: Deploying `credential-manager` and `authensor-gateway` provides a controlled execution environment [categories/security-and-passwords.md:14-24]().

Sources: [README.md:78-151](), [categories/security-and-passwords.md:14-24]()

---

# Page: Glossary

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