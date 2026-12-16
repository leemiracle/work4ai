<!-- source: DeepWiki mcp.deepwiki.com · repo github/awesome-copilot · page 2 Custom Agents · fetched 2026-11-13 -->

# Custom Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [docs/README.agents.md](docs/README.agents.md)
- [docs/README.plugins.md](docs/README.plugins.md)
- [docs/README.skills.md](docs/README.skills.md)
- [plugins/external.json](plugins/external.json)
- [skills/sponsor-finder/SKILL.md](skills/sponsor-finder/SKILL.md)
- [website/src/content/docs/learning-hub/agentic-workflows.md](website/src/content/docs/learning-hub/agentic-workflows.md)
- [website/src/content/docs/learning-hub/agents-and-subagents.md](website/src/content/docs/learning-hub/agents-and-subagents.md)
- [website/src/content/docs/learning-hub/automating-with-hooks.md](website/src/content/docs/learning-hub/automating-with-hooks.md)
- [website/src/content/docs/learning-hub/before-after-customization-examples.md](website/src/content/docs/learning-hub/before-after-customization-examples.md)
- [website/src/content/docs/learning-hub/building-custom-agents.md](website/src/content/docs/learning-hub/building-custom-agents.md)
- [website/src/content/docs/learning-hub/copilot-configuration-basics.md](website/src/content/docs/learning-hub/copilot-configuration-basics.md)
- [website/src/content/docs/learning-hub/creating-effective-skills.md](website/src/content/docs/learning-hub/creating-effective-skills.md)
- [website/src/content/docs/learning-hub/defining-custom-instructions.md](website/src/content/docs/learning-hub/defining-custom-instructions.md)
- [website/src/content/docs/learning-hub/github-copilot-terminology-glossary.md](website/src/content/docs/learning-hub/github-copilot-terminology-glossary.md)
- [website/src/content/docs/learning-hub/installing-and-using-plugins.md](website/src/content/docs/learning-hub/installing-and-using-plugins.md)
- [website/src/content/docs/learning-hub/understanding-copilot-context.md](website/src/content/docs/learning-hub/understanding-copilot-context.md)
- [website/src/content/docs/learning-hub/understanding-mcp-servers.md](website/src/content/docs/learning-hub/understanding-mcp-servers.md)
- [website/src/content/docs/learning-hub/using-copilot-coding-agent.md](website/src/content/docs/learning-hub/using-copilot-coding-agent.md)
- [website/src/content/docs/learning-hub/what-are-agents-skills-instructions.md](website/src/content/docs/learning-hub/what-are-agents-skills-instructions.md)

</details>



## Purpose and Scope

Custom agents enable GitHub Copilot to act as specialized personas with domain-specific knowledge and tool access. Agents are defined as markdown files with YAML frontmatter that specify the agent's capabilities, personality, and integration with Model Context Protocol (MCP) servers. This system allows users and organizations to "specialize" their Copilot coding agent (CCA) through simple file-based configuration. [docs/README.agents.md:1-3]()

For information about reusable task workflows that agents can invoke, see [Agent Skills](#3). For persistent coding standards that apply automatically, see [Custom Instructions](#4).

Sources: [docs/README.agents.md:1-3](), [website/src/content/docs/learning-hub/agents-and-subagents.md:21-23](), [website/src/content/docs/learning-hub/building-custom-agents.md:21-25]()

---

## Agent Architecture and File Format

### Agent File Structure

Agents are defined in `*.agent.md` files typically stored in the `.github/agents/` directory. Each file contains YAML frontmatter followed by markdown instructions that shape the agent's behavior. [website/src/content/docs/learning-hub/building-custom-agents.md:28-33]()

```mermaid
graph TB
    AgentFile["agents/*.agent.md"]
    Frontmatter["YAML Frontmatter"]
    Instructions["Markdown Instructions"]
    
    AgentFile --> Frontmatter
    AgentFile --> Instructions
    
    Frontmatter --> name["name: agent-identifier"]
    Frontmatter --> description["description: agent purpose"]
    Frontmatter --> model["model: Claude Sonnet 4"]
    Frontmatter --> tools["tools: [read, edit, search, terminal, ...]"]
    Frontmatter --> reasoningEffort["reasoningEffort: high"]
    
    Instructions --> mission["Mission statement"]
    Instructions --> workflow["Core workflow steps"]
    Instructions --> bestPractices["Best practices & rules"]
```

**Diagram: Agent File Structure with Frontmatter Fields and Content Sections**

Sources: [docs/README.agents.md:1-23](), [website/src/content/docs/learning-hub/copilot-configuration-basics.md:154-171](), [website/src/content/docs/learning-hub/building-custom-agents.md:55-86]()

### Frontmatter Schema

| Field | Type | Description | Required |
|-------|------|-------------|----------|
| `name` | string | Human-readable display name for the agent. | Recommended |
| `description` | string | Clear summary shown in the agent picker. | ✅ Yes |
| `model` | string | Preferred AI model (e.g., `Claude Sonnet 4`). | Recommended |
| `tools` | array | Built-in tools (e.g., `codebase`, `terminal`) or MCP server names. | Recommended |
| `reasoningEffort`| string | Override reasoning level (`low`, `medium`, `high`). | Optional |
| `user-invocable`| boolean| Whether the agent appears in the UI picker (default: true). | Optional |

Sources: [website/src/content/docs/learning-hub/building-custom-agents.md:59-86](), [website/src/content/docs/learning-hub/agents-and-subagents.md:88-94]()

---

## MCP Server Integration

### Model Context Protocol Overview

MCP (Model Context Protocol) is an open standard for connecting AI assistants to external data sources and tools. An MCP server is a lightweight process that exposes capabilities—called **tools**—that Copilot can invoke during a conversation. [website/src/content/docs/learning-hub/understanding-mcp-servers.md:23-26]()

```mermaid
graph LR
    Agent["*.agent.md"]
    MCPConfig["mcp.json"]
    MCPServer["MCP Server Process"]
    Tools["MCP Tools"]
    
    Agent -->|"declares tools: []"| Tools
    Agent -.->|"references server in"| MCPConfig
    MCPConfig -->|"launches via command"| MCPServer
    MCPServer -->|"exposes"| Tools
    
    Tools --> codebase["codebase (built-in)"]
    Tools --> terminal["terminal (built-in)"]
    Tools --> postgres["postgres (MCP)"]
    Tools --> docker["docker (MCP)"]
```

**Diagram: Agent-MCP Server Integration Flow**

Sources: [website/src/content/docs/learning-hub/understanding-mcp-servers.md:27-38](), [docs/README.agents.md:14-17]()

### MCP Server Configuration

MCP servers are configured per-workspace. The CLI discovers definitions from `.mcp.json`, `.github/mcp.json`, or `.vscode/mcp.json`. [website/src/content/docs/learning-hub/understanding-mcp-servers.md:62-72]()

#### Configuration Example

MCP configuration allows defining the executable command, arguments, and environment variables:

```json
{
  "servers": {
    "postgres": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-postgres"],
      "env": {
        "DATABASE_URL": "postgresql://user:pass@localhost:5432/mydb"
      }
    }
  }
}
```

Sources: [website/src/content/docs/learning-hub/understanding-mcp-servers.md:75-93]()

---

## Agent Installation and Activation

### Installation Methods

```mermaid
graph TB
    User["User/Developer"]
    WebsiteUI["awesome-copilot website"]
    VSCodeURL["vscode:chat-agent/install URL"]
    AgentFile["*.agent.md file"]
    PluginCLI["copilot plugin install"]
    
    VSCode["VS Code / VS Code Insiders"]
    AgentPicker["Agent Picker UI"]
    CCA["Copilot Coding Agent"]
    
    User -->|"browse"| WebsiteUI
    User -->|"download"| AgentFile
    User -->|"CLI command"| PluginCLI
    
    WebsiteUI -->|"click Install button"| VSCodeURL
    VSCodeURL -->|"deep link"| VSCode
    
    AgentFile -->|"add to .github/agents/"| VSCode
    PluginCLI -->|"installs to"| VSCode
    
    VSCode -->|"activate in"| AgentPicker
    VSCode -->|"assign to"| CCA
```

**Diagram: Agent Installation and Activation Workflow**

Sources: [docs/README.agents.md:9-22](), [website/src/content/docs/learning-hub/installing-and-using-plugins.md:185-199]()

### Installation Options

- **One-Click Install**: Use the install badges on the website which trigger deep links like `vscode:chat-agent/install?url=...`. [docs/README.agents.md:26-30]()
- **Manual Download**: Download the `*.agent.md` file and place it in `.github/agents/`. [docs/README.agents.md:12]()
- **Plugins**: Install curated sets of agents via CLI using `copilot plugin install <name>@awesome-copilot`. [website/src/content/docs/learning-hub/installing-and-using-plugins.md:191-193]()

### Activation Contexts

1. **VS Code Chat Interface**: Select the agent from the picker in the chat sidebar. [docs/README.agents.md:20]()
2. **Copilot Coding Agent (CCA)**: Assign the agent as the specialized persona for autonomous coding tasks. [docs/README.agents.md:3]()
3. **Copilot CLI**: Use the `/agent` command or `/fleet` for orchestrated multi-agent workflows. [website/src/content/docs/learning-hub/agents-and-subagents.md:112-118]()

---

## Building Custom Agents

### Creation Workflow

1. **Define Persona**: Determine the expertise and tone (e.g., "Security Reviewer"). [website/src/content/docs/learning-hub/building-custom-agents.md:63-68]()
2. **Select Tools**: Choose built-in tools like `codebase` or `edit`, or external MCP servers. [website/src/content/docs/learning-hub/building-custom-agents.md:88-98]()
3. **Author Instructions**: Write clear markdown guidance covering Mission, Expertise, and Output Formats. [website/src/content/docs/learning-hub/building-custom-agents.md:100-141]()
4. **Deploy**: Store the file in `.github/agents/` for repository-wide access. [website/src/content/docs/learning-hub/building-custom-agents.md:41]()

### Subagents and Orchestration

Agents can launch **subagents**—temporary workers for narrower tasks—to parallelize work or isolate context. This is enabled by adding the `agent` tool and listing allowed agents in the frontmatter. [website/src/content/docs/learning-hub/agents-and-subagents.md:68-80]()

```yaml
tools: ['agent']
agents: ['Planner', 'Implementer', 'Reviewer']
```

Sources: [website/src/content/docs/learning-hub/agents-and-subagents.md:21-49](), [website/src/content/docs/learning-hub/building-custom-agents.md:21-41]()

---

## Example Agents

The repository showcases several specialized agents:

- **.NET Self Learning Architect**: Designs .NET 6+ systems and captures project memory. [docs/README.agents.md:26]()
- **Accessibility Expert**: Expert in WCAG 2.1/2.2, inclusive UX, and a11y testing. [docs/README.agents.md:28]()
- **ADR Generator**: Expert in creating Architectural Decision Records optimized for AI and humans. [docs/README.agents.md:30]()
- **Ai Readiness Reporter**: Produces static HTML dashboards at `reports/index.html` after assessing repo readiness. [docs/README.agents.md:33]()
- **Terraform Expert**: Infrastructure specialist with security-first defaults for Azure. [website/src/content/docs/learning-hub/building-custom-agents.md:151-166]()

Sources: [docs/README.agents.md:24-35](), [website/src/content/docs/learning-hub/building-custom-agents.md:143-166]()

---

## Related Documentation

- [Agent Architecture and Definition](#2.1) — Detailed file structure and frontmatter schema.
- [MCP Server Integration](#2.2) — Configuration and tool patterns.
- [Agent Installation and Activation](#2.3) — Workflows for VS Code and CLI.
- [Building Custom Agents](#2.4) — Step-by-step authoring guide.
- [Example Agents](#2.5) — Deep dive into featured agents.

---

