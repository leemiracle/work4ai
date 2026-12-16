<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · page 8 Developer Guide · fetched 2026-11-22 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/plugin-dev/.claude-plugin/plugin.json](plugins/plugin-dev/.claude-plugin/plugin.json)
- [plugins/plugin-dev/README.md](plugins/plugin-dev/README.md)
- [plugins/plugin-dev/skills/mcp-integration/references/server-types.md](plugins/plugin-dev/skills/mcp-integration/references/server-types.md)
- [plugins/ralph-loop/.claude-plugin/plugin.json](plugins/ralph-loop/.claude-plugin/plugin.json)

</details>



This guide is the parent-page entry point for creating, testing, and contributing Claude Code plugins. It connects the development lifecycle—from shaping an idea and choosing components to validation and distribution—to the detailed child pages below. The `plugin-dev` toolkit is a plugin-development resource with seven specialized skills covering hooks, MCP integration, plugin structure and settings, commands, agents, and skills. [plugins/plugin-dev/README.md:1-17]()

**Scope:** This page outlines the development phases and how they fit together; it does not replace the component-level instructions or contribution requirements in the child pages.

Sources: [plugins/plugin-dev/README.md:1-17]()

---

## Development Workflow Overview

Plugin development moves from a developer’s description of a need to a plugin structure and its components. The toolkit’s `/plugin-dev:create-plugin` workflow guides that process through discovery, planning, design, structure creation, implementation, validation, testing, and documentation. [plugins/plugin-dev/README.md:19-41]()

**From plugin idea to development workflow**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Idea["Plugin purpose and requirements"]
        Plan["Component needs"]
        TestGoal["Testing and distribution goals"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Workflow["/plugin-dev:create-plugin"]
        Discovery["Discovery"]
        ComponentPlanning["Component Planning"]
        DetailedDesign["Detailed Design"]
        StructureCreation["Structure Creation"]
        Implementation["Component Implementation"]
        Validation["Validation"]
        Testing["Testing"]
        Documentation["Documentation"]
    end

    Idea --> Workflow
    Plan --> Workflow
    TestGoal --> Workflow
    Workflow --> Discovery --> ComponentPlanning --> DetailedDesign
    DetailedDesign --> StructureCreation --> Implementation
    Implementation --> Validation --> Testing --> Documentation
```

Sources: [plugins/plugin-dev/README.md:19-41]()

The toolkit provides guidance for mapping component choices to the relevant skills: `hook-development`, `mcp-integration`, `plugin-structure`, `plugin-settings`, `command-development`, `agent-development`, and `skill-development`. The README describes these skills as using progressive disclosure, with core documentation, references, examples, and utility scripts. [plugins/plugin-dev/README.md:7-17]()

**From component choice to toolkit skill**

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        HooksNeed["Event-driven automation"]
        MCPNeed["External service integration"]
        StructureNeed["Plugin organization"]
        SettingsNeed["Plugin configuration"]
        CommandsNeed["Slash commands"]
        AgentsNeed["Autonomous agents"]
        SkillsNeed["Reusable skills"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        HookSkill["hook-development"]
        MCPSkill["mcp-integration"]
        StructureSkill["plugin-structure"]
        SettingsSkill["plugin-settings"]
        CommandSkill["command-development"]
        AgentSkill["agent-development"]
        SkillSkill["skill-development"]
    end

    HooksNeed --> HookSkill
    MCPNeed --> MCPSkill
    StructureNeed --> StructureSkill
    SettingsNeed --> SettingsSkill
    CommandsNeed --> CommandSkill
    AgentsNeed --> AgentSkill
    SkillsNeed --> SkillSkill
```

Sources: [plugins/plugin-dev/README.md:7-17]()

---

## Child Pages & Development Phases

The child pages cover the development lifecycle in sequence: begin with a working plugin, use the toolkit if helpful, implement the required components, validate and test the result, and follow the contribution process when submitting an external plugin.

Sources: [plugins/plugin-dev/README.md:19-41]()

### 8.1. Creating Your First Plugin

Start with a simple plugin and build familiarity with its structure and development steps. For details, see [Creating Your First Plugin](#8.1).

Sources: [plugins/plugin-dev/README.md:25-33]()

### 8.2. Using the Plugin Development Toolkit

The toolkit’s `/plugin-dev:create-plugin` command provides an eight-phase workflow, from discovery through documentation. It asks clarifying questions, loads relevant skills, supports AI-assisted component creation, and includes validation and testing steps. For details, see [Using the Plugin Development Toolkit](#8.2). [plugins/plugin-dev/README.md:19-41]()

Sources: [plugins/plugin-dev/README.md:19-41]()

### 8.3. Developing Plugin Components

Choose component guidance based on what the plugin needs: commands, agents, skills, hooks, MCP integration, plugin structure, or settings. The toolkit organizes these topics into specialized skills; component-specific implementation belongs in this child page. For details, see [Developing Plugin Components](#8.3). [plugins/plugin-dev/README.md:7-15]()

Sources: [plugins/plugin-dev/README.md:7-15]()

### 8.4. Validation and Quality Assurance

Validation and testing are explicit phases in the toolkit workflow. The README also describes running validation utilities and using `plugin-validator` and component-specific checks. For requirements and testing guidance, see [Validation and Quality Assurance](#8.4). [plugins/plugin-dev/README.md:25-41]()

Sources: [plugins/plugin-dev/README.md:25-41]()

### 8.5. Contributing External Plugins

Use this child page for the external plugin submission process, including its quality and security review requirements. For details, see [Contributing External Plugins](#8.5).

Sources: [plugins/plugin-dev/README.md:1-3]()

---

