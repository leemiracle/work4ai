<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-code · page 2 User Guide · fetched 2026-11-19 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [demo.gif](demo.gif)
- [plugins/README.md](plugins/README.md)

</details>



This document provides a practical guide for end users of Claude Code, covering the essential concepts and workflows needed for daily usage [README.md:7-9](). It explains how to interact with Claude Code, manage sessions, configure permissions, and leverage its agentic capabilities to enhance your coding workflow [README.md:7-9]().

As a parent page, this guide offers a high-level overview of user-facing components. For detailed instructions, please refer to the child pages:
- For installation methods across operating systems, see [Installation & Setup](#2.1).
- For settings files and enterprise configuration, see [Configuration Management](#2.2).
- For slash commands and interaction modes, see [CLI Commands & Interaction Modes](#2.3).
- For session lifecycle and transcripts, see [Session Management](#2.4).
- For bug reporting and feedback channels, see [Providing Feedback & Reporting Issues](#2.5).

Sources: [README.md:7-9]()

## Core Concepts

### What is Claude Code?

Claude Code is an agentic coding tool that lives in your terminal, understands your codebase, and helps you code faster by executing routine tasks, explaining complex code, and handling git workflows through natural language commands [README.md:7-9](). It functions as a stateful agent capable of using tools to interact with your local environment.

### Sessions & Configuration

A session represents a continuous conversation with Claude Code, maintaining full conversation history, working directory context, active configuration settings, and permission rules [README.md:7-9](). Users can extend functionality by installing plugins that introduce custom slash commands, specialized agents, hooks, and MCP servers [plugins/README.md:5-7]().

Sources: [README.md:7-9](), [plugins/README.md:5-7]()

## User Interaction & Configuration Flows

The following diagrams illustrate how user inputs and configuration parameters bridge natural language and settings spaces to underlying code entities and subsystems.

**Natural Language to Code Entity Space**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserInput["UserInput"]
        MainAgent["MainAgent Loop"]
        SubAgent["SubAgent TaskTool"]
        TerminalUI["TerminalUI ScreenReader"]
    end

    subgraph "Code Entity Space"
        ToolRouter["ToolRouter Dispatcher"]
        BashTool["BashTool Sandbox"]
        FileRead["FileReadTool"]
        FileWrite["FileWriteTool EditTool"]
        MCPClient["MCPClient Integration"]
        
        FileSystem["FileSystem Local"]
        Shell["Terminal Shell"]
    end

    UserInput --> TerminalUI
    TerminalUI --> MainAgent
    MainAgent --> ToolRouter
    MainAgent -- "Spawns via Task tool" --> SubAgent
    SubAgent --> ToolRouter
    
    ToolRouter --> BashTool
    ToolRouter --> FileRead
    ToolRouter --> FileWrite
    ToolRouter --> MCPClient
    
    BashTool --> Shell
    FileRead --> FileSystem
    FileWrite --> FileSystem
    
    Shell -.->|Output| MainAgent
    FileSystem -.->|Content| MainAgent
```
Sources: [README.md:7-9]()

**Configuration Hierarchy to Enterprise Settings Space**
```mermaid
graph TB
    subgraph "Natural Language & User Space"
        UserConfig["UserCLIConfig /config"]
        SettingsJson["settings.json Local"]
    end

    subgraph "Code Entity Space"
        ManagedSettings["ManagedSettingsLoader"]
        SettingsResolver["SettingsHierarchyResolver"]
        PermissionEnforcer["PermissionEnforcer Engine"]
        SandboxPolicy["SandboxPolicyValidator"]
        
        SystemStorage["Enterprise MDM Registry / plist"]
    end

    UserConfig --> SettingsResolver
    SettingsJson --> SettingsResolver
    SystemStorage --> ManagedSettings
    ManagedSettings --> SettingsResolver
    
    SettingsResolver --> PermissionEnforcer
    SettingsResolver --> SandboxPolicy
    
    PermissionEnforcer -.->|Rule Application| ToolRouter["ToolRouter Dispatcher"]
    SandboxPolicy -.->|Constraint Check| BashTool["BashTool Sandbox"]
```
Sources: [README.md:7-9](), [plugins/README.md:25-27]()

## Child Pages & Detailed Guides

### 2.1 Installation & Setup
Claude Code can be installed on macOS, Linux, and Windows using recommended shell scripts, Homebrew, or WinGet, while legacy npm installations are deprecated [README.md:14-44](). For step-by-step instructions and troubleshooting, see [Installation & Setup](#2.1).

Sources: [README.md:14-44]()

### 2.2 Configuration Management
Claude Code uses a layered settings hierarchy spanning managed settings files, user configurations, and project-local settings [plugins/README.md:25-27](). For configuration schemas and deployment examples, see [Configuration Management](#2.2).

Sources: [plugins/README.md:25-27]()

### 2.3 CLI Commands & Interaction Modes
Interactions are driven by natural language and augmented with slash commands to control session parameters, manage context windows, and inspect code diffs [README.md:7-9](). For a full command reference, see [CLI Commands & Interaction Modes](#2.3).

Sources: [README.md:7-9]()

### 2.4 Session Management
Session state, conversation history, and working directory contexts are automatically persisted to disk [README.md:7-9](). Users can resume past workflows using session management tools [README.md:7-9](). For details on transcript storage and lifecycle management, see [Session Management](#2.4).

Sources: [README.md:7-9]()

### 2.5 Providing Feedback & Reporting Issues
To report bugs, submit feedback, or share telemetry data with the development team, users can invoke the interactive `/bug` command or submit issues through GitHub [README.md:52-54](). For more information on reporting guidelines, see [Providing Feedback & Reporting Issues](#2.5).

Sources: [README.md:52-54]()

---

