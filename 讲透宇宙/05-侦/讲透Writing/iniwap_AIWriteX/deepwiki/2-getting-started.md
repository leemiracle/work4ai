<!-- source: DeepWiki mcp.deepwiki.com · repo iniwap/AIWriteX · page 2 Getting Started · fetched 2026-11-12 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- aipy_work/.gitkeep
- main.py
- pyproject.toml
- requirements.txt

</details>



This document provides a comprehensive guide for setting up and running AIWriteX for the first time. It covers system requirements, installation basics, and the different execution modes available to users. 

For detailed installation instructions and dependency management, see [Installation and Dependencies](#2.1). For comprehensive information about running the application in specific modes, see [Running the Application](#2.2).

## Purpose and Scope

AIWriteX is an AI-powered content generation and publishing system that automates the creation of WeChat Official Account articles. This getting started guide will help you:

- Understand system requirements and prerequisites
- Set up the basic environment needed to run AIWriteX
- Choose the appropriate execution mode for your use case
- Complete your first successful application launch
- Understand the initial configuration needed

## System Requirements

AIWriteX requires a Windows environment with specific Python version constraints and administrative privileges for certain operations.

| Requirement | Specification |
|-------------|---------------|
| Operating System | Windows (required for WeChat API integration) |
| Python Version | 3.10 - 3.12 (as specified in [pyproject.toml:6]()) |
| Administrative Rights | Required for software mode execution |
| Internet Connection | Required for AI APIs and content acquisition |

## Quick Start Workflow

The following diagram shows the essential steps to get AIWriteX running from initial setup to first execution:

**Initial Setup and Launch Process**

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies<br/>requirements.txt"]
    B --> C{"Choose Execution Mode"}
    
    C --> D["Development Mode<br/>python main.py -d"]
    C --> E["Software Mode<br/>AIWriteX_Setup.exe"]
    C --> F["CLI Mode<br/>crew_main"]
    
    D --> G["MainGUI.gui_start()"]
    E --> H["admin_run()<br/>Privilege Check"]
    F --> I["CrewAI Direct"]
    
    G --> J["PySimpleGUI Interface"]
    H --> K["Elevated GUI Launch"]
    I --> L["Command Line Interface"]
    
    J --> M["Configure APIs & Settings"]
    K --> M
    L --> N["Direct AI Processing"]
    
    M --> O["Ready for Content Generation"]
    N --> O
```

Sources: [main.py:93-112](), [main.py:83](), [requirements.txt:1-14](), [pyproject.toml:6]()

## Execution Modes Overview

AIWriteX supports three distinct execution modes, each designed for different user scenarios and technical expertise levels.

**Execution Mode Architecture**

```mermaid
graph TB
    subgraph "Entry Points"
        MAIN["main.py"]
        EXE["AIWriteX_Setup.exe"]
        CLI["crew_main"]
    end
    
    subgraph "Mode Detection Logic"
        ARGV["sys.argv Analysis<br/>main.py:106-112"]
        ADMIN["is_admin()<br/>main.py:86-90"]
        PRIV["admin_run()<br/>main.py:97-101"]
    end
    
    subgraph "Execution Paths"
        DEV["Development Mode<br/>run() main.py:93-94"]
        SOFT["Software Mode<br/>ShellExecuteW Elevation"]
        CREW["CLI Mode<br/>Direct CrewAI"]
    end
    
    subgraph "Core Components"
        GUI["MainGUI.gui_start()<br/>src.ai_write_x.gui.MainGUI"]
        CORE["CrewAI Engine"]
        CONFIG["Configuration System"]
    end
    
    MAIN --> ARGV
    EXE --> ADMIN
    
    ARGV --> DEV
    ADMIN --> PRIV
    PRIV --> SOFT
    CLI --> CREW
    
    DEV --> GUI
    SOFT --> GUI
    CREW --> CORE
    
    GUI --> CONFIG
    CORE --> CONFIG
```

Sources: [main.py:104-112](), [main.py:83](), [main.py:86-101]()

### Mode Selection Guide

| Mode | Command | Use Case | Technical Level |
|------|---------|----------|-----------------|
| Development | `python main.py -d` | Testing, debugging, development | High |
| Software | `AIWriteX_Setup.exe` | End-user operation, production use | Low |
| CLI | `crew_main` | Automated workflows, server deployment | Medium |

## First Run Setup

When launching AIWriteX for the first time, the system requires initial configuration before content generation can begin.

### Essential Configuration Elements

```mermaid
graph LR
    subgraph "Configuration Files"
        YAML["config.yaml<br/>Main Settings"]
        TOML["aipyapp.toml<br/>AIPy Configuration"]
        ENV[".env<br/>Sensitive Credentials"]
    end
    
    subgraph "Configuration Categories"
        API["API Keys<br/>LLM, Image, WeChat"]
        PLAT["Platform Settings<br/>Topic Sources"]
        SYS["System Settings<br/>Processing Options"]
        TEMP["Template Settings<br/>Article Formatting"]
    end
    
    subgraph "Runtime Components"
        CONFIG["Config Singleton<br/>Runtime Management"]
        GUI["ConfigEditor<br/>GUI Management"]
        VALID["Validation Logic"]
    end
    
    YAML --> CONFIG
    TOML --> CONFIG
    ENV --> CONFIG
    
    CONFIG --> API
    CONFIG --> PLAT
    CONFIG --> SYS
    CONFIG --> TEMP
    
    API --> VALID
    PLAT --> VALID
    SYS --> VALID
    TEMP --> VALID
    
    GUI --> CONFIG
    VALID --> GUI
```

Sources: [.gitignore:1](), [.gitignore:12](), [main.py:80]()

### Initial Launch Checklist

Before attempting content generation, ensure these components are properly configured:

1. **API Credentials**: LLM provider keys, WeChat Official Account credentials
2. **Content Sources**: Platform weights for hot topic acquisition  
3. **Publishing Settings**: Template preferences and output directories
4. **System Preferences**: Processing modes and automation levels

## Expected Behaviors on First Run

### Development Mode Launch
When running `python main.py -d`, the system bypasses administrative privilege checks and launches directly into the PySimpleGUI interface. This mode is intended for developers and provides immediate access to all features without elevation prompts.

### Software Mode Launch  
The executable version performs administrative privilege verification using [main.py:86-90]() and may prompt for elevation via [main.py:97-101](). This ensures proper system access for WeChat API integration and file system operations.

### Configuration State Detection
The application automatically detects missing or incomplete configuration files and guides users through the setup process via the `ConfigEditor` interface.

## Next Steps

After successfully launching AIWriteX:

1. **Complete Configuration**: Use the configuration editor to set up all required API keys and preferences. See [Configuration Management](#3.2) for detailed guidance.

2. **Explore the Interface**: Familiarize yourself with the main interface components and workflow. See [Main Interface](#3.1) for comprehensive usage instructions.

3. **Generate First Article**: Test the AI content generation pipeline with default settings. See [AI Content Generation](#4.1) for technical details on the process.

4. **Set Up Publishing**: Configure WeChat Official Account integration for automated publishing. See [WeChat Publishing System](#4.3) for implementation details.

The system is designed to provide immediate functionality after basic configuration, with advanced features available through progressive configuration and customization.

Sources: [main.py:1-113](), [requirements.txt:1-14](), [pyproject.toml:1-18](), [.gitignore:1-17]()

---

