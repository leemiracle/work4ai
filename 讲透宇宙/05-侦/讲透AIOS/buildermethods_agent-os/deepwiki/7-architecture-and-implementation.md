<!-- source: DeepWiki mcp.deepwiki.com · repo buildermethods/agent-os · page 7 Architecture and Implementation · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [scripts/common-functions.sh](scripts/common-functions.sh)
- [scripts/project-install.sh](scripts/project-install.sh)

</details>



This document describes the high-level system architecture of Agent OS. It covers the major architectural decisions, design patterns, and structural organization that define how Agent OS operates as a spec-driven agentic development framework. The focus is on the relationships between installation layers, operational modes, configuration, profiles, templates, and the agent orchestration model.

For details on the specific dual-mode execution model, see [Dual-Mode Architecture](#2.1). For installation procedures, see [Installation and Setup](#3). For the template and profile system, see [Profile and Template System](#2.3). For the agent and role system, see [Agent and Role System](#2.4).

---

## Purpose and Scope

This page explains:

- The overall system structure and installation hierarchy
- The dual-mode operational architecture (multi-agent and single-agent)
- The configuration, profile, and template compilation systems
- The agent orchestration and verification chain
- How these systems are represented in the codebase

It does **not** cover step-by-step installation instructions, detailed workflow usage, or the specifics of individual agent commands.

---

## 1. High-Level System Structure

Agent OS is organized as a layered system with a clear separation between the source repository, base installation, project installations, and integration with AI coding tools. The architecture is designed to support both multi-agent and single-agent operational modes, with a strong emphasis on reproducibility, customization, and tool-agnostic workflows.

### Diagram: "Agent OS System Structure and Installation Hierarchy"

```mermaid
graph TB
    "GitHubRepo"["buildermethods/agent-os (GitHub Repository)"]
    "BaseInstall"["~/.agent-os/ (Base Installation)"]
    "BaseConfig"["~/.agent-os/config.yml"]
    "BaseProfiles"["~/.agent-os/profiles/"]
    "BaseScripts"["~/.agent-os/scripts/"]
    "ProjectInstallA"["ProjectA/.agent-os/"]
    "ProjectInstallB"["ProjectB/.agent-os/"]
    "AICodingToolClaude"["Claude Code"]
    "AICodingToolCursor"["Cursor"]
    "AICodingToolOther"["Other Tools"]

    "GitHubRepo" -->|"base-install.sh"| "BaseInstall"
    "BaseInstall" -->|"project-install.sh"| "ProjectInstallA"
    "BaseInstall" -->|"project-install.sh"| "ProjectInstallB"
    "BaseConfig" -.->|"provides defaults"| "ProjectInstallA"
    "BaseConfig" -.->|"provides defaults"| "ProjectInstallB"
    "BaseProfiles" -.->|"templates copied"| "ProjectInstallA"
    "BaseProfiles" -.->|"templates copied"| "ProjectInstallB"
    "BaseScripts" -->|"project-update.sh"| "ProjectInstallA"
    "BaseScripts" -->|"project-update.sh"| "ProjectInstallB"
    "ProjectInstallA" -->|"integrates with"| "AICodingToolClaude"
    "ProjectInstallA" -->|"integrates with"| "AICodingToolCursor"
    "ProjectInstallB" -->|"integrates with"| "AICodingToolOther"
```

**Sources:**  
- [CHANGELOG.md:101-140]()
- [config.yml:1-45]()

---

## 2. Dual-Mode Operational Architecture

Agent OS supports two primary operational paradigms, determined by configuration: **multi-agent mode** (for tools like Claude Code) and **single-agent mode** (for tools like Cursor or generic LLMs). The system adapts its execution model and agent orchestration based on the selected mode.

### Diagram: "Dual-Mode Execution Model and Configuration Entities"

```mermaid
graph TB
    "ConfigYml"["config.yml"]
    "MultiAgentMain"["main agent (multi-agent)"]
    "SubagentSpecWriter"["spec-writer subagent"]
    "SubagentTaskList"["tasks-list-creator subagent"]
    "SubagentVerifier"["implementation-verifier subagent"]
    "SingleAgentMain"["main agent (single-agent)"]
    "CmdCreateSpec"["create-spec command"]
    "CmdCreateTasks"["create-tasks-list command"]
    "CmdVerifySpec"["verify-spec command"]
    "WorkflowsDir"["workflows/"]
    "StandardsDir"["standards/"]
    "RolesDir"["roles/"]

    "ConfigYml" -->|"multi_agent_mode: true"| "MultiAgentMain"
    "ConfigYml" -->|"single_agent_mode: true"| "SingleAgentMain"
    "MultiAgentMain" -->|"delegates"| "SubagentSpecWriter"
    "MultiAgentMain" -->|"delegates"| "SubagentTaskList"
    "MultiAgentMain" -->|"delegates"| "SubagentVerifier"
    "SingleAgentMain" -->|"executes"| "CmdCreateSpec"
    "CmdCreateSpec" -->|"then"| "CmdCreateTasks"
    "CmdCreateTasks" -->|"then"| "CmdVerifySpec"
    "SubagentSpecWriter" -.->|"uses"| "WorkflowsDir"
    "CmdCreateSpec" -.->|"uses"| "WorkflowsDir"
    "SubagentSpecWriter" -.->|"complies with"| "StandardsDir"
    "CmdCreateSpec" -.->|"complies with"| "StandardsDir"
    "SubagentSpecWriter" -.->|"defined by"| "RolesDir"
```

**Sources:**  
- [config.yml:1-45]()
- [CHANGELOG.md:45-56]()

For a detailed breakdown of the dual-mode system, see [Dual-Mode Architecture](#2.1).

---

## 3. Configuration, Profile, and Template System

Agent OS uses a hierarchical configuration system and a profile-based template compilation pipeline. This enables flexible customization, project-type inheritance, and dynamic agent/command generation.

### Diagram: "Configuration and Profile Inheritance with Code Entities"

```mermaid
graph TB
    "CLIArgs"["Command-Line Arguments"]
    "BaseConfigYml"["~/.agent-os/config.yml"]
    "ProjectConfigYml"[".agent-os/config.yml"]
    "ProfilesDefault"["profiles/default/"]
    "ProfilesCustom"["profiles/custom/"]
    "StandardsDir"["standards/"]
    "RolesDir"["roles/"]
    "WorkflowsDir"["workflows/"]
    "CommandsDir"["commands/"]
    "AgentsDir"["agents/"]
    "TemplateCompiler"["template compilation pipeline"]

    "CLIArgs" -->|"overrides"| "BaseConfigYml"
    "BaseConfigYml" -->|"provides defaults"| "ProjectConfigYml"
    "ProjectConfigYml" -->|"selects profile"| "ProfilesDefault"
    "ProjectConfigYml" -->|"selects profile"| "ProfilesCustom"
    "ProfilesDefault" -->|"contains"| "StandardsDir"
    "ProfilesDefault" -->|"contains"| "RolesDir"
    "ProfilesDefault" -->|"contains"| "WorkflowsDir"
    "ProfilesDefault" -->|"contains"| "CommandsDir"
    "ProfilesDefault" -->|"contains"| "AgentsDir"
    "ProfilesCustom" -->|"inherits_from"| "ProfilesDefault"
    "TemplateCompiler" -->|"compiles"| "AgentsDir"
    "TemplateCompiler" -->|"compiles"| "CommandsDir"
```

**Sources:**  
- [config.yml:1-45]()
- [CHANGELOG.md:141-160]()

For more on the template and profile system, see [Profile and Template System](#2.3).

---

## 4. File System Organization and Artifact Flow

Agent OS installations and project artifacts are organized to maximize reproducibility, version control, and tool integration. The base installation acts as a template source, while each project installation is self-contained.

### Diagram: "File System Structure and Artifact Generation"

```mermaid
graph LR
    "BaseProfiles"["~/.agent-os/profiles/default/"]
    "BaseScripts"["~/.agent-os/scripts/"]
    "BaseConfig"["~/.agent-os/config.yml"]
    "ProjectConfig"[".agent-os/config.yml"]
    "ProjectStandards"[".agent-os/standards/"]
    "ProjectRoles"[".agent-os/roles/"]
    "ProjectCommands"[".agent-os/commands/"]
    "ProjectWorkflows"[".agent-os/workflows/"]
    "ArtifactsProduct"["agent-os/product/"]
    "ArtifactsSpecs"["agent-os/specs/"]
    "ClaudeAgents"[".claude/agents/agent-os/"]
    "ClaudeCommands"[".claude/commands/agent-os/"]

    "BaseProfiles" -->|"templates"| "ProjectStandards"
    "BaseProfiles" -->|"templates"| "ProjectRoles"
    "BaseProfiles" -->|"templates"| "ProjectCommands"
    "BaseProfiles" -->|"templates"| "ProjectWorkflows"
    "BaseConfig" -->|"defaults"| "ProjectConfig"
    "ProjectStandards" -.->|"governs"| "ArtifactsProduct"
    "ProjectStandards" -.->|"governs"| "ArtifactsSpecs"
    "ProjectRoles" -.->|"defines agents for"| "ArtifactsSpecs"
    "ProjectCommands" -->|"compiled to"| "ClaudeCommands"
    "ProjectRoles" -->|"compiled to"| "ClaudeAgents"
```

**Sources:**  
- [CHANGELOG.md:101-140]()
- [config.yml:1-45]()

---

## 5. Agent Orchestration and Verification Chain

Agent OS enforces a role-based agent architecture, where the main agent delegates work to specialist implementers and verifiers. Verification chains are defined in the role configuration, ensuring that all work is reviewed by the appropriate domain expert before final validation.

### Diagram: "Agent Delegation and Verification Chain (Code Entities)"

```mermaid
graph TB
    "User"["User"]
    "MainAgent"["main agent"]
    "BackendDev"["backend-developer (roles/implementers.yml)"]
    "FrontendDev"["frontend-developer (roles/implementers.yml)"]
    "TestEngineer"["test-engineer (roles/implementers.yml)"]
    "DevOpsEngineer"["devops-engineer (roles/implementers.yml)"]
    "BackendVerifier"["backend-verifier (roles/verifiers.yml)"]
    "FrontendVerifier"["frontend-verifier (roles/verifiers.yml)"]
    "TestVerifier"["test-verifier (roles/verifiers.yml)"]
    "ImplVerifier"["implementation-verifier (roles/verifiers.yml)"]
    "TasksMd"["tasks.md"]
    "ImplDocs"["implementation/"]
    "VerifDocs"["verification/"]
    "RoadmapMd"["product/roadmap.md"]

    "User" -->|"issues command"| "MainAgent"
    "MainAgent" -->|"delegates to"| "BackendDev"
    "MainAgent" -->|"delegates to"| "FrontendDev"
    "MainAgent" -->|"delegates to"| "TestEngineer"
    "MainAgent" -->|"delegates to"| "DevOpsEngineer"
    "BackendDev" -->|"verified by"| "BackendVerifier"
    "FrontendDev" -->|"verified by"| "FrontendVerifier"
    "TestEngineer" -->|"verified by"| "TestVerifier"
    "BackendDev" -->|"updates"| "TasksMd"
    "FrontendDev" -->|"updates"| "TasksMd"
    "BackendDev" -->|"creates"| "ImplDocs"
    "BackendVerifier" -->|"creates"| "VerifDocs"
    "BackendVerifier" -->|"reports to"| "ImplVerifier"
    "FrontendVerifier" -->|"reports to"| "ImplVerifier"
    "TestVerifier" -->|"reports to"| "ImplVerifier"
    "ImplVerifier" -->|"validates"| "TasksMd"
    "ImplVerifier" -->|"validates"| "ImplDocs"
    "ImplVerifier" -->|"updates"| "RoadmapMd"
```

**Sources:**  
- [CHANGELOG.md:77-94]()
- [config.yml:1-45]()

For more on the agent and role system, see [Agent and Role System](#2.4).

---

## 6. Template Compilation Pipeline

Agent OS uses a template compilation pipeline to generate agent definitions and commands dynamically. This process injects role data, workflows, and standards into templates, producing the final files used by agents and commands.

### Diagram: "Template Compilation Pipeline (Code Entities)"

```mermaid
graph TB
    "AgentTemplates"["agents/agent-name.md"]
    "CommandTemplates"["commands/command-name.md"]
    "WorkflowTemplates"["workflows/workflow-name.md"]
    "RolesData"["roles/implementers.yml, verifiers.yml"]
    "StandardsData"["standards/*.md"]
    "ParseTemplates"["parse templates"]
    "ReplaceRoles"["replace role data"]
    "ProcessWorkflows"["process workflows"]
    "ProcessStandards"["process standards"]
    "Compile"["generate final file"]
    "CompiledAgents"[".agent-os/agents/"]
    "CompiledCommands"[".agent-os/commands/"]
    "ClaudeAgents"[".claude/agents/agent-os/"]
    "ClaudeCommands"[".claude/commands/agent-os/"]

    "AgentTemplates" --> "ParseTemplates"
    "CommandTemplates" --> "ParseTemplates"
    "RolesData" --> "ReplaceRoles"
    "WorkflowTemplates" --> "ProcessWorkflows"
    "StandardsData" --> "ProcessStandards"
    "ParseTemplates" --> "ReplaceRoles"
    "ReplaceRoles" --> "ProcessWorkflows"
    "ProcessWorkflows" --> "ProcessStandards"
    "ProcessStandards" --> "Compile"
    "Compile" --> "CompiledAgents"
    "Compile" --> "CompiledCommands"
    "Compile" --> "ClaudeAgents"
    "Compile" --> "ClaudeCommands"
```

**Sources:**  
- [CHANGELOG.md:141-160]()

For more on the template system, see [Profile and Template System](#2.3).

---

## 7. Summary Table: Key Architectural Entities

| System Layer         | Code Entity / File Path                | Description                                      |
|----------------------|----------------------------------------|--------------------------------------------------|
| Source Repository    | `buildermethods/agent-os` (GitHub)     | Upstream source of all Agent OS files            |
| Base Installation    | `~/.agent-os/`                         | User's local template and config store           |
| Project Installation | `project/.agent-os/`                   | Self-contained, project-specific Agent OS files  |
| Configuration        | `config.yml`                           | Controls mode, profile, and tool selection       |
| Profiles             | `profiles/`                            | Defines standards, roles, workflows, commands    |
| Template Compiler    | (internal pipeline)                    | Generates agents/commands from templates         |
| Agents & Roles       | `roles/`, `agents/`                    | Implements role-based delegation and verification|
| Workflows            | `workflows/`                           | Reusable logic for agents and commands           |
| Standards            | `standards/`                           | Enforces code quality and best practices         |
| AI Tool Integration  | `.claude/`, `.agent-os/commands/`      | Deploys agents/commands to AI coding tools       |

**Sources:**  
- [config.yml:1-45]()
- [CHANGELOG.md:101-160]()

---

## 8. Architectural Change Log

For a detailed history of architectural changes, see [Version History](#9.1).

**Sources:**  
- [CHANGELOG.md:1-333]()

---

**End of document.**

---

