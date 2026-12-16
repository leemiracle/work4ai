<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/cursor · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the Cursor codebase architecture and its core purpose as an AI-powered code editor. It introduces the system's primary components, their relationships, and the overall product ecosystem.

Cursor is designed to be an AI-native development environment, integrating large language models directly into the coding workflow. This page outlines the technical entry points and the external service dependencies that form the Cursor ecosystem.

For specific information about downloading and installing Cursor, see [Getting Started](#2). For development practices and contribution guidelines, see [Development](#3). For community resources and support channels, see [Community and Support](#4).

## Core Product Definition

Cursor is a code editor built specifically for programming with AI [README.md:1-3](). The system positions itself as an AI-enhanced development environment that assists programmers with intelligent code completion, suggestions, and deep codebase understanding.

The product operates through a distributed architecture where the core editor application integrates with external web services, security protocols, and community platforms to provide a comprehensive development experience.

Sources: [README.md:1-3]()

## System Architecture Overview

### Primary System Components and Code Entities

The following diagram maps the high-level system concepts to the specific URLs and files that define them in the codebase.

```mermaid
graph TB
    subgraph "Core Application & Repository"
        editor["Cursor Editor"]
        readme["README.md"]
        security_policy["SECURITY.md"]
    end
    
    subgraph "Distribution Platform (Web)"
        website["https://cursor.com"]
        features["https://cursor.com/features"]
    end
    
    subgraph "Community & Support (External)"
        forum["https://forum.cursor.com"]
        security_email["security-reports@cursor.com"]
    end
    
    readme -- "Directs Download to" --> website
    readme -- "Explains Capabilities via" --> features
    readme -- "Redirects Bugs/Feedback to" --> forum
    readme -- "References Security via" --> security_policy
    security_policy -- "Directs Reports to" --> security_email
```

The architecture separates concerns across multiple platforms: the core editor application, web-based distribution and documentation, community support infrastructure, and specialized security handling.

Sources: [README.md:3-21]()

### Information Flow and User Pathways

This diagram illustrates how a user transitions from the "Natural Language" space of documentation and support into the "Code Entity" space of the application and its configuration.

```mermaid
flowchart TD
    subgraph "Natural Language Space (Entry)"
        user_need["User wants to report bug"]
        user_install["User wants to install"]
        user_security["User finds vulnerability"]
    end
    
    subgraph "Code & System Entities"
        readme_md["README.md"]
        forum_site["forum.cursor.com"]
        download_site["cursor.com"]
        security_md["SECURITY.md"]
        sec_email["security-reports@cursor.com"]
    end
    
    user_need --> readme_md
    user_install --> readme_md
    user_security --> readme_md
    
    readme_md -- "Line 3: Bug Reports" --> forum_site
    readme_md -- "Line 7: Download" --> download_site
    readme_md -- "Line 21: Vulnerabilities" --> security_md
    security_md --> sec_email
```

The system implements a hub-and-spoke information architecture where `README.md` serves as the central dispatch point, directing users to specialized external resources based on their specific needs [README.md:5-21]().

Sources: [README.md:3-21]()

## Key System Components

### Documentation Hub

The `README.md` file functions as the primary documentation entry point, containing:

| Component | Purpose | Code Reference |
|-----------|---------|-------------------|
| **Product Description** | Defines Cursor as AI-powered code editor | [README.md:1-3]() |
| **Getting Started** | Directs to download portal | [README.md:5-7]() |
| **Features Documentation** | Links to feature descriptions | [README.md:9-11]() |
| **Community Support** | Channels users to the forum for bugs | [README.md:3-3](), [README.md:17-17]() |
| **Security Protocol** | Defines reporting process for vulnerabilities | [README.md:19-21]() |

### External Service Integration

The system integrates with three primary external platforms:

- **cursor.com**: Primary distribution platform for editor downloads [README.md:15-15]().
- **cursor.com/features**: Detailed documentation of AI capabilities [README.md:16-16]().
- **forum.cursor.com**: The primary channel for bug reports and feature requests [README.md:3-3]().

This architecture centralizes user support through the forum platform rather than using GitHub Issues, creating a unified community experience while keeping the repository focused on code [README.md:3-3]().

Sources: [README.md:1-21]()

## Value Proposition Architecture

### AI-Centric Development Model

The system's core value proposition centers on transforming traditional development workflows through AI integration. Unlike traditional editors where AI is an afterthought or a plugin, Cursor is built "for programming with AI" [README.md:1-3]().

### Security and Vulnerability Handling

Cursor maintains a strict separation between public feedback and security concerns. Vulnerabilities are handled through a private disclosure process involving `SECURITY.md` and a dedicated email address `security-reports@cursor.com`, rather than public GitHub issues [README.md:19-21]().

Sources: [README.md:1-21]()

## Integration Points

The Cursor ecosystem operates through several key integration points:

1.  **Repository-to-Documentation**: The `README.md` serves as the canonical source of truth for system navigation [README.md:1-21]().
2.  **Documentation-to-Distribution**: Direct links from documentation to the `cursor.com` download platform [README.md:7-7]().
3.  **User-to-Community**: Structured pathways for user feedback and bug reporting via `forum.cursor.com` [README.md:3-3]().
4.  **Security-to-Private-Channel**: Redirection of sensitive reports from public issues to private email [README.md:21-21]().

This architecture ensures that user needs flow efficiently from community feedback to development prioritization, while maintaining a secure and stable environment for professional software development.

Sources: [README.md:1-21]()

---

