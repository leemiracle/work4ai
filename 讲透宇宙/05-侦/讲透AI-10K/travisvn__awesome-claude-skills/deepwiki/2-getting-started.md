<!-- source: DeepWiki mcp.deepwiki.com · repo travisvn/awesome-claude-skills · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document guides you through the initial setup and first skill usage across all Claude interfaces. It covers installation methods, platform-specific configuration, and verification steps to get Claude Skills operational in your environment.

For detailed information about skill structure and how they work internally, see [Skill Architecture](#3). For creating your own skills, see [Creating Skills](#4).

**Sources:** [README.md:29-57]()

---

## Overview: Three Access Methods

Claude Skills are accessible through three distinct interfaces, each with different installation procedures and capabilities.

```mermaid
graph TB
    subgraph "Access_Methods"
        WebUI["Claude.ai Web Interface"]
        CLI["Claude Code CLI"]
        API["Claude API"]
    end
    
    subgraph "Installation_Entry_Points"
        WebSettings["Settings > Capabilities"]
        CLIMarketplace["/plugin marketplace add"]
        CLILocal["/plugin add /path/to/skill"]
        APIEndpoint["/v1/skills endpoint"]
    end
    
    subgraph "Skill_Sources"
        Official["anthropics/skills repository"]
        Community["Community repositories"]
        Custom["Custom/Local skills"]
    end
    
    subgraph "User_Personas"
        NonTech["Non-technical users"]
        Developers["Developers"]
        Automation["Programmatic deployment"]
    end
    
    WebUI --> WebSettings
    CLI --> CLIMarketplace
    CLI --> CLILocal
    API --> APIEndpoint
    
    WebSettings --> Official
    WebSettings --> Custom
    
    CLIMarketplace --> Official
    CLIMarketplace --> Community
    CLILocal --> Custom
    
    APIEndpoint --> Official
    APIEndpoint --> Community
    APIEndpoint --> Custom
    
    NonTech --> WebUI
    Developers --> CLI
    Automation --> API
```

**Diagram: Claude Skills Installation Pathways**

| Access Method | Installation Command/Path | Skill Sources Supported | Primary Persona |
|---------------|---------------------------|-------------------------|-----------------|
| **Claude.ai Web** | Settings > Capabilities | Official, Custom upload | Non-technical users |
| **Claude Code CLI** | `/plugin marketplace add` or `/plugin add` | Official, Community, Local | Developers |
| **Claude API** | `/v1/skills` endpoint | Official, Community, Custom | Automation, Enterprise |

**Sources:** [README.md:31-57]()

---

## Prerequisites

Before installing skills, ensure you meet the following requirements:

| Requirement | Details |
|-------------|---------|
| **Claude Subscription** | Pro, Max, Team, or Enterprise tier (Skills availability varies) |
| **Account Access** | Active Claude.ai account or API key |
| **Platform-Specific** | See platform sections below for additional requirements |

### Platform-Specific Prerequisites

**Claude.ai Web Interface:**
- Browser with access to https://claude.ai
- For Team/Enterprise: Admin must enable Skills organization-wide first [README.md:36-36]()

**Claude Code CLI:**
- Claude Code CLI installed locally
- Terminal/command line access
- For local skills: File system access to skill directories [README.md:44-46]()

**Claude API:**
- Valid Anthropic API key [README.md:55-55]()
- Programming environment (Python recommended)
- `anthropic` Python client library [README.md:53-53]()

**Sources:** [README.md:31-57]()

---

## Installation Method 1: Claude.ai Web Interface

The web interface provides the simplest installation path, suitable for non-technical users and manual skill management. For details, see [Installation Methods](#2.1).

```mermaid
flowchart LR
    Browser["Browser"]
    Settings["claude.ai/settings/capabilities"]
    Toggle["Enable Skills toggle"]
    Browse["Browse/Upload skills"]
    Active["Skills active"]
    
    Browser -->|"Navigate to"| Settings
    Settings -->|"Locate"| Toggle
    Toggle -->|"Enable"| Browse
    Browse -->|"Install"| Active
    
    subgraph "Team_Enterprise_Constraint"
        AdminCheck{"Admin enabled<br/>Skills org-wide?"}
        AdminEnable["Contact admin to<br/>enable Skills"]
    end
    
    Toggle -->|"Team/Enterprise"| AdminCheck
    AdminCheck -->|"No"| AdminEnable
    AdminCheck -->|"Yes"| Browse
    AdminEnable --> Browse
```

**Diagram: Web Interface Installation Flow**

### Installation Steps

1. **Navigate to Settings**: Go to [Settings > Capabilities](https://claude.ai/settings/capabilities) [README.md:33-33]().
2. **Enable Skills Toggle**: Enable the Skills toggle [README.md:34-34]().
3. **Install Skills**: Browse available skills or upload custom skills [README.md:35-35]().

**Sources:** [README.md:31-37]()

---

## Installation Method 2: Claude Code CLI

The CLI method provides command-line skill management, ideal for developers and version-controlled skill deployment. For details, see [Installation Methods](#2.1).

```mermaid
flowchart TB
    Terminal["Terminal"]
    
    subgraph "Installation_Commands"
        MarketplaceCmd["/plugin marketplace add<br/>anthropics/skills"]
        LocalCmd["/plugin add<br/>/path/to/skill-directory"]
    end
    
    subgraph "Skill_Sources"
        Marketplace["Plugin Marketplace<br/>(Official + Community)"]
        LocalDir["Local Filesystem<br/>(Custom skills)"]
    end
    
    subgraph "Installed_Location"
        SkillsDir["~/.claude/skills/"]
    end
    
    Terminal --> MarketplaceCmd
    Terminal --> LocalCmd
    
    MarketplaceCmd --> Marketplace
    LocalCmd --> LocalDir
    
    Marketplace --> SkillsDir
    LocalDir --> SkillsDir
    
    SkillsDir --> Available["Skills available<br/>in Claude Code"]
```

**Diagram: CLI Installation Architecture**

### Installation Steps

#### From Marketplace
Install the official Anthropic skills collection or community libraries:
```bash
# Install official skills
/plugin marketplace add anthropics/skills

# Install community collection
/plugin marketplace add obra/superpowers-marketplace
```
[README.md:41-42](), [README.md:105-105]()

#### From Local Directory
Install a single skill from a local path:
```bash
/plugin add /path/to/skill-directory
```
[README.md:44-45]()

**Sources:** [README.md:38-47](), [README.md:105-105]()

---

## Installation Method 3: Claude API

The API method enables programmatic skill management, suitable for automation and enterprise deployment pipelines. For details, see [Installation Methods](#2.1).

```mermaid
flowchart TB
    subgraph "Client_Code"
        PythonClient["anthropic.Client(api_key)"]
        Request["HTTP Request to<br/>/v1/skills endpoint"]
    end
    
    subgraph "API_Endpoint"
        SkillsAPI["/v1/skills"]
        Auth["API Key Authentication"]
    end
    
    subgraph "Skill_Operations"
        List["List installed skills"]
        Install["Install skill"]
    end
    
    PythonClient --> Request
    Request --> SkillsAPI
    SkillsAPI --> Auth
    Auth --> List
    Auth --> Install
```

**Diagram: API Integration Architecture**

### Integration
Skills are accessible via the `/v1/skills` API endpoint [README.md:50-50]().

```python
import anthropic

client = anthropic.Client(api_key="your-api-key")
# Implementation details in platform documentation
```
[README.md:52-57]()

**Sources:** [README.md:48-57]()

---

## Verifying Installation

After installation, verify that skills are operational. For a step-by-step walkthrough, see [Quick Start Guide](#2.2).

```mermaid
flowchart LR
    subgraph "Verification_Methods"
        WebCheck["Web: Check Settings > Capabilities"]
        CLICheck["CLI: Check /plugin marketplace"]
        APICheck["API: GET /v1/skills"]
    end
    
    subgraph "Expected_Results"
        WebList["Skills appear in<br/>enabled list"]
        CLIList["Skills shown in<br/>active plugins"]
        APIList["Skills returned in<br/>JSON response"]
    end
    
    WebCheck --> WebList
    CLICheck --> CLIList
    APICheck --> APIList
```

**Diagram: Installation Verification Flow**

### Verification Checklist
- **Web**: Check [Settings > Capabilities](https://claude.ai/settings/capabilities) [README.md:33-33]().
- **CLI**: Use `/plugin marketplace` commands to view status [README.md:42-42]().
- **API**: Query the `/v1/skills` endpoint [README.md:50-50]().

**Sources:** [README.md:29-57]()

---

## Your First Skill Usage

Once installation is verified, test skill functionality. Claude dynamically discovers and loads skills when relevant to tasks [README.md:17-17]().

### Example: Document Skills
If you have installed the `docx` or `xlsx` skills, try a prompt like:
- "Create an Excel spreadsheet for tracking project milestones" [README.md:68-68]().
- "Analyze this Word document and extract the main action items" [README.md:65-65]().

### Skill Discovery Mechanism
Claude employs a **progressive disclosure architecture** [README.md:21-21]():
1. **Metadata loading** (~100 tokens): Claude scans available Skills [README.md:23-23]().
2. **Full instructions** (<5k tokens): Loaded only when a match is identified [README.md:24-24]().
3. **Bundled resources**: Files and code load only as needed [README.md:25-25]().

For details on usage patterns, see [Quick Start Guide](#2.2).

**Sources:** [README.md:15-27](), [README.md:61-69]()

---

