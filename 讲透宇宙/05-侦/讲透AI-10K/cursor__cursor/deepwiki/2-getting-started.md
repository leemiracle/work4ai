<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/cursor · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a technical guide for downloading, installing, and beginning to use Cursor, an AI-powered code editor. It covers the essential steps to get up and running with the editor and introduces key resources for continued learning and support.

For a general introduction to Cursor and its purpose, see [Overview](#1). For ongoing support and community resources after installation, see [Community and Support](#4).

## Download and Installation Process

Cursor follows a web-based distribution model where users download the editor directly from the official website. The installation process is designed to be simple and accessible to developers across different platforms.

### Download Flow

```mermaid
flowchart TD
    A["User visits cursor.com"] --> B["Download page loads"]
    B["Download page loads"] --> C["Platform detection"]
    C["Platform detection"] --> D["Download installer"]
    D["Download installer"] --> E["Run installer"]
    E["Run installer"] --> F["Cursor Editor installed"]
    F["Cursor Editor installed"] --> G["Launch application"]
    G["Launch application"] --> H["Ready for AI-assisted programming"]
    
    I["Alternative: Direct feature exploration"] --> J["cursor.com/features"]
    J["cursor.com/features"] --> K["Learn about capabilities"]
    K["Learn about capabilities"] --> A
```

The primary entry point for new users is the main website, as documented in the project's central documentation [README.md:7-7](). Users are directed to download the editor through the official distribution channel to ensure they receive the latest stable version with all AI-powered features enabled [README.md:15-15]().

**Sources:** [README.md:7-7](), [README.md:15-15]()

### Installation Components

```mermaid
graph TB
    subgraph "cursor.com Distribution"
        website["cursor.com"]
        features["cursor.com/features"]
    end
    
    subgraph "Local Installation"
        installer["Platform Installer"]
        editor["Cursor Editor Binary"]
        config["User Configuration"]
    end
    
    subgraph "AI Integration"
        ai_core["AI Programming Engine"]
        language_models["Language Model Integration"]
        code_analysis["Code Analysis Pipeline"]
    end
    
    website --> installer
    features --> website
    installer --> editor
    editor --> config
    editor --> ai_core
    ai_core --> language_models
    ai_core --> code_analysis
```

**Sources:** [README.md:11-11](), [README.md:15-17]()

## Initial Setup and Configuration

After installation, Cursor is designed to work immediately with intelligent defaults for AI-assisted programming. The editor leverages its AI capabilities to provide contextual assistance from the first use.

### First Launch Workflow

```mermaid
sequenceDiagram
    participant User
    participant CursorApp as "Cursor Application"
    participant AIEngine as "AI Programming Engine"
    participant FileSystem as "Local File System"
    
    User->>CursorApp: Launch Cursor
    CursorApp->>AIEngine: Initialize AI services
    AIEngine-->>CursorApp: AI ready
    CursorApp->>User: Show welcome interface
    User->>CursorApp: Open project/file
    CursorApp->>FileSystem: Load project structure
    FileSystem-->>CursorApp: Project data
    CursorApp->>AIEngine: Analyze codebase context
    AIEngine-->>CursorApp: Context analysis complete
    CursorApp->>User: Ready for AI-assisted coding
```

The setup process is streamlined to minimize configuration overhead, allowing developers to immediately benefit from AI-powered programming assistance without extensive setup procedures [README.md:5-7]().

**Sources:** [README.md:5-7]()

## Basic Usage Workflow

Cursor's core functionality centers around AI-assisted programming, where the editor provides intelligent code suggestions, explanations, and modifications based on context and user intent.

### Core Programming Workflow

```mermaid
flowchart LR
    subgraph "Development Process"
        A["Open Project"] --> B["AI Context Analysis"]
        B["AI Context Analysis"] --> C["Code with AI Assistance"]
        C["Code with AI Assistance"] --> D["AI Suggestions/Completions"]
        D["AI Suggestions/Completions"] --> E["Accept/Modify Suggestions"]
        E["Accept/Modify Suggestions"] --> F["Continue Development"]
        F["Continue Development"] --> C
    end
    
    subgraph "AI Features"
        G["Code Generation"]
        H["Code Explanation"]
        I["Refactoring Assistance"]
        J["Bug Detection"]
    end
    
    C --> G
    C --> H
    C --> I
    C --> J
```

The editor's AI integration is designed to enhance the natural programming workflow. Detailed information on these capabilities can be found on the official features page [README.md:9-11]().

**Sources:** [README.md:9-11]()

## Key Resources and Next Steps

### Essential Resources

| Resource | Purpose | Access Point |
|----------|---------|--------------|
| Official Website | Download and main landing page | [cursor.com](https://cursor.com) [README.md:15-15]() |
| Feature Documentation | Comprehensive feature overview | [cursor.com/features](https://cursor.com/features) [README.md:16-16]() |
| Community Forum | Support, bugs, and feature requests | [forum.cursor.com](https://forum.cursor.com/) [README.md:17-17]() |

### Learning Path

```mermaid
graph TD
    A["Complete Installation"] --> B["Explore Basic Features"]
    B["Explore Basic Features"] --> C["Review Feature Documentation"]
    C["Review Feature Documentation"] --> D["cursor.com/features"]
    D["cursor.com/features"] --> E["Practice AI-Assisted Coding"]
    E["Practice AI-Assisted Coding"] --> F["Join Community Forum"]
    F["Join Community Forum"] --> G["forum.cursor.com"]
    G["forum.cursor.com"] --> H["Advanced Usage Patterns"]
    
    I["Need Help?"] --> G
    J["Feature Request?"] --> G
    K["Bug Report?"] --> G
```

### Support and Community Engagement

For ongoing support, feature requests, and bug reports, the primary channel is the community forum [README.md:3-3](). This centralized approach ensures that user feedback is properly tracked and prioritized by the development team.

The forum serves as both a support resource and a feedback mechanism for product development, allowing users to:
- Request new features [README.md:3-3]()
- Report bugs and issues [README.md:3-3]()
- Get help with usage questions [README.md:17-17]()

**Sources:** [README.md:3-3](), [README.md:15-17]()

### Security Reporting

If you encounter a security vulnerability, do not use public issues or the community forum. Instead, follow the established security disclosure process by emailing the security team [README.md:19-21]().

**Sources:** [README.md:19-21]()

---

