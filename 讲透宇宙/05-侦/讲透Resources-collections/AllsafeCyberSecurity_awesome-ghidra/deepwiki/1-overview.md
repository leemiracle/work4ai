<!-- source: DeepWiki mcp.deepwiki.com · repo AllsafeCyberSecurity/awesome-ghidra · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [icon-ghidra.png](icon-ghidra.png)

</details>



This document provides an overview of the Awesome Ghidra repository, a curated collection of tools, resources, and extensions for the Ghidra Software Reverse Engineering framework. The repository serves as a centralized discovery mechanism and quality filter for the broader Ghidra ecosystem, helping users find appropriate tools for their specific reverse engineering needs.

For detailed information about the core Ghidra framework itself, see [Ghidra Framework](#1.1). For specifics on how the repository is organized and navigated, see [Repository Structure](#1.2).

## What is Awesome Ghidra

Awesome Ghidra is a community-maintained catalog that follows the "awesome list" format, providing a curated collection of high-quality resources related to the Ghidra reverse engineering framework. Unlike a single software system, this repository functions as an index and discovery tool for the decentralized Ghidra ecosystem.

The repository's primary artifact is the [README.md:1-103]() file, which serves as the central catalog organizing external tools, educational materials, and integrations. Each entry includes the tool name, repository link, and brief description, enabling users to quickly identify relevant resources for their reverse engineering workflows.

### Repository Purpose and Scope

The repository addresses several key needs in the Ghidra community:

| Purpose | Description |
|---------|-------------|
| **Tool Discovery** | Centralized index of Ghidra-related tools across multiple repositories |
| **Quality Curation** | Filtered collection focusing on actively maintained, useful tools |
| **Learning Facilitation** | Organized educational resources for users at different skill levels |
| **Community Connection** | Bridge between tool developers and end users |

## Ghidra Framework Context

As described in [README.md:5-5](), Ghidra is a software reverse engineering (SRE) framework created and maintained by the National Security Agency Research Directorate. The framework provides a comprehensive suite of analysis tools that enable users to analyze compiled code across multiple platforms including Windows, macOS, and Linux.

### Core Capabilities

Ghidra's built-in capabilities include:
- Disassembly and assembly
- Decompilation 
- Control flow graphing
- Scripting support (Java and Python)
- Plugin architecture for extensibility
- Both interactive and automated analysis modes

This extensibility foundation enables the ecosystem of tools cataloged in the Awesome Ghidra repository.

## Repository Organization

The repository organizes resources into three primary categories as defined in [README.md:7-103]():

```mermaid
graph TB
    README["README.md<br/>Central Catalog"]
    
    subgraph "Main Categories"
        SCRIPTS["Ghidra Scripts/Plugins/Extension<br/>(Lines 7-72)"]
        MATERIALS["Materials<br/>(Lines 73-95)"] 
        OTHERS["Others<br/>(Lines 96-103)"]
    end
    
    subgraph "Scripts Subcategories"
        ANALYSIS["Analysis Scripts<br/>ghidra_script, headless_scripts"]
        CRYPTO["Crypto Detection<br/>py-findcrypt-ghidra, FindCrypt-Ghidra"]
        ARCH["Architecture-Specific<br/>gotools, Ghidra-evm, efiSeek"]
        INTEGRATION["Development Integration<br/>ghidra_bridge, ipyghidra"]
    end
    
    subgraph "Educational Resources"
        OFFICIAL["Official NSA Materials<br/>GhidraDocs/GhidraClass"]
        BOOKS["Books & Publications<br/>Ghidra実践ガイド, The Ghidra Book"]
        VIDEOS["Videos & Tutorials<br/>Black Hat, YouTube playlists"]
    end
    
    subgraph "External Integrations"
        DEBUGGERS["Debugger Sync<br/>ret-sync"]
        APIS["Web Services<br/>Ghidraaas, Ghidra Server"]
        TOOLS["Tool Integration<br/>r2ghidra-dec"]
    end
    
    README --> SCRIPTS
    README --> MATERIALS
    README --> OTHERS
    
    SCRIPTS --> ANALYSIS
    SCRIPTS --> CRYPTO
    SCRIPTS --> ARCH
    SCRIPTS --> INTEGRATION
    
    MATERIALS --> OFFICIAL
    MATERIALS --> BOOKS
    MATERIALS --> VIDEOS
    
    OTHERS --> DEBUGGERS
    OTHERS --> APIS
    OTHERS --> TOOLS
```

**Sources:** [README.md:1-103]()

### Tool Distribution Pattern

The ecosystem follows a decentralized model where individual tools are maintained in separate repositories across the GitHub ecosystem:

```mermaid
graph LR
    subgraph "Awesome Ghidra Repository"
        README_FILE["README.md"]
        ICON["icon-ghidra.png"]
    end
    
    subgraph "External Tool Repositories"
        ALLSAFE["github.com/AllsafeCyberSecurity/*<br/>ghidra_scripts<br/>headless_scripts<br/>LazyGhidra<br/>py-findcrypt-ghidra"]
        COMMUNITY["github.com/*/ghidra-*<br/>ghidra_bridge<br/>ghidra-data<br/>ghidra-evm<br/>ghidra-fidb-repo"]
        ORGANIZATIONS["github.com/bootleg/ret-sync<br/>github.com/felberj/gotools<br/>github.com/RolfRolles/GhidraPAL"]
    end
    
    subgraph "Tool Categories by Function"
        SCRIPTS_CAT["Scripts & Automation"]
        ANALYSIS_CAT["Advanced Analysis"]
        BRIDGE_CAT["Language Bridges"]
        INTEGRATION_CAT["External Integration"]
    end
    
    README_FILE --> ALLSAFE
    README_FILE --> COMMUNITY  
    README_FILE --> ORGANIZATIONS
    
    ALLSAFE --> SCRIPTS_CAT
    COMMUNITY --> ANALYSIS_CAT
    COMMUNITY --> BRIDGE_CAT
    ORGANIZATIONS --> INTEGRATION_CAT
```

**Sources:** [README.md:9-103]()

## Ecosystem Information Flow

The repository serves as a hub in the information flow between different stakeholders in the Ghidra ecosystem:

```mermaid
graph TD
    subgraph "User Discovery Process"
        USER["Reverse Engineer"]
        NEED["Specific Analysis Need"]
        SEARCH["Browse README.md Categories"]
        SELECT["Select Appropriate Tool"]
    end
    
    subgraph "Repository Content"
        README_MAIN["README.md"]
        CATEGORIES["Organized Categories<br/>Scripts: Lines 7-72<br/>Materials: Lines 73-95<br/>Others: Lines 96-103"]
        LINKS["External Repository Links"]
    end
    
    subgraph "External Resources"
        REPOS["Individual Tool Repositories"]
        DOCS["Documentation & Tutorials"]
        COMMUNITY["Community Forums"]
    end
    
    USER --> NEED
    NEED --> SEARCH
    SEARCH --> README_MAIN
    README_MAIN --> CATEGORIES
    CATEGORIES --> LINKS
    LINKS --> SELECT
    SELECT --> REPOS
    SELECT --> DOCS
    REPOS --> COMMUNITY
```

**Sources:** [README.md:1-103]()

The repository maintains its value through community curation, where tool quality and relevance are evaluated before inclusion. The [README.md:1-1]() header includes the standard "Awesome" badge, indicating adherence to awesome list quality standards.

This organizational structure enables efficient tool discovery while maintaining the decentralized nature of the Ghidra ecosystem, allowing individual tool maintainers to focus on their specific domains while providing users with a centralized entry point for exploration.

---

