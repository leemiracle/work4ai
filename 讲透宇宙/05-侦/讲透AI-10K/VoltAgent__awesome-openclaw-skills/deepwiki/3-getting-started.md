<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-openclaw-skills · page 3 Getting Started · fetched 2026-11-19 -->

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

