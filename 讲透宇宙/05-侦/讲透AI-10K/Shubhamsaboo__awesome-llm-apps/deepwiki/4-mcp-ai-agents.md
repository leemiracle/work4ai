<!-- source: DeepWiki mcp.deepwiki.com · repo Shubhamsaboo/awesome-llm-apps · page 4 MCP AI Agents · fetched 2026-11-19 -->

# MCP AI Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/README.md](mcp_ai_agents/ai_travel_planner_mcp_agent_team/README.md)
- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py](mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py)
- [mcp_ai_agents/ai_travel_planner_mcp_agent_team/requirements.txt](mcp_ai_agents/ai_travel_planner_mcp_agent_team/requirements.txt)
- [mcp_ai_agents/browser_mcp_agent/README.md](mcp_ai_agents/browser_mcp_agent/README.md)
- [mcp_ai_agents/browser_mcp_agent/main.py](mcp_ai_agents/browser_mcp_agent/main.py)
- [mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml](mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml)
- [mcp_ai_agents/browser_mcp_agent/mcp_agent.secrets.yaml.example](mcp_ai_agents/browser_mcp_agent/mcp_agent.secrets.yaml.example)
- [mcp_ai_agents/github_mcp_agent/README.md](mcp_ai_agents/github_mcp_agent/README.md)
- [mcp_ai_agents/github_mcp_agent/github_agent.py](mcp_ai_agents/github_mcp_agent/github_agent.py)
- [mcp_ai_agents/github_mcp_agent/requirements.txt](mcp_ai_agents/github_mcp_agent/requirements.txt)

</details>



This document covers AI agents that use the **Model Context Protocol (MCP)** for standardized tool integration. MCP provides a uniform interface for AI agents to access external services, APIs, and data sources through protocol-compliant servers.

For general MCP integration patterns, see [MCP Protocol Integration](#12.3).

## Overview

MCP AI Agents demonstrate a standardization approach where external services are accessed through MCP servers rather than direct API calls. The repository contains primary implementations for travel planning, GitHub repository analysis, and browser automation.

These implementations leverage frameworks like `agno` and `mcp-agent` to establish connections to MCP servers.

```mermaid
graph TB
    subgraph "MCP Agent Architecture"
        User["User Query"]
        Agent["Agent<br/>(Agno / mcp-agent)"]
        MCP_Core["MCP Protocol Interface"]
        
        subgraph "MCP Servers"
            Server1["Airbnb MCP<br/>(NPM)"]
            Server2["Google Maps MCP<br/>(NPM)"]
            Server3["GitHub MCP<br/>(Docker)"]
            Server4["Playwright MCP<br/>(NPM)"]
        end
        
        subgraph "External Services"
            API1["Airbnb API"]
            API2["Google Maps API"]
            API3["GitHub API"]
            API4["Web Browser"]
        end
        
        User --> Agent
        Agent --> MCP_Core
        MCP_Core --> Server1
        MCP_Core --> Server2
        MCP_Core --> Server3
        MCP_Core --> Server4
        Server1 --> API1
        Server2 --> API2
        Server3 --> API3
        Server4 --> API4
    end
```

**MCP Agent Architecture Pattern**

Sources: [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:72-81](), [mcp_ai_agents/github_mcp_agent/github_agent.py:74-87](), [mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml:11-15]()

## Travel Planner and GitHub Agents {#4.1}

These agents use the `agno` framework to connect to specialized MCP servers for domain-specific tasks.

### Travel Planner Agent
The Travel Planner demonstrates multi-MCP integration using `MultiMCPTools` at [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:72-81](). It connects to:
- **Airbnb MCP**: For real-time accommodation data and pricing.
- **Google Maps MCP**: For distance calculations and travel times.

The agent is defined as an `Agent` class at [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:87-125](), utilizing `gpt-4o` to synthesize information from these protocol-compliant tools into a detailed itinerary. It also includes a utility `generate_ics_content` at [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:15-62]() to export plans to calendar format.

### GitHub Agent
The GitHub agent uses a Docker-based MCP server. It configures `StdioServerParameters` at [mcp_ai_agents/github_mcp_agent/github_agent.py:74-87]() to run the official `ghcr.io/github/github-mcp-server` image. This allows the agent to perform natural language queries against repository issues, PRs, and health metrics using standard MCP tool calls.

For details, see [Travel Planner and GitHub Agents](#4.1).

Sources: [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:1-125](), [mcp_ai_agents/github_mcp_agent/github_agent.py:74-104]()

## Notion and Multi-MCP Agents {#4.2}

These implementations focus on productivity and complex service orchestration. They demonstrate how MCP can bridge disparate platforms like Notion with other data sources simultaneously.

*Note: Specific child page content for Notion is covered in the detailed implementation section.*

For details, see [Notion and Multi-MCP Agents](#4.2).

## Browser Automation Agent {#4.3}

The Browser MCP Agent uses the `mcp-agent` framework and `Playwright` to provide natural language control over a web browser.

### Component Interaction

```mermaid
graph LR
    User["Streamlit UI<br/>main.py"]
    App["MCPApp<br/>main.py:43"]
    Agent["Agent 'browser'<br/>main.py:61"]
    LLM["OpenAIAugmentedLLM<br/>main.py:76"]
    Playwright["Playwright MCP Server<br/>@playwright/mcp"]

    User --> App
    App --> Agent
    Agent --> LLM
    Agent --> Playwright
    Playwright --> Browser["Headless Browser"]
```

**Browser Agent Logic Flow**

The agent is initialized in `setup_agent` at [mcp_ai_agents/browser_mcp_agent/main.py:53-87]() and configured via `mcp_agent.config.yaml` at [mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml:11-15](). It can perform actions such as clicking, scrolling, and extracting information from pages.

A notable feature is the support for local models via **Ollama**. By overriding the `openai` block in the configuration at [mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml:28-30](), the agent can communicate with a local `llama3.2` instance using an OpenAI-compatible endpoint.

For details, see [Browser Automation Agent](#4.3).

Sources: [mcp_ai_agents/browser_mcp_agent/main.py:40-87](), [mcp_ai_agents/browser_mcp_agent/mcp_agent.config.yaml:1-30]()

## Integration Patterns

### Connection Management
MCP connections in this repository follow two main patterns:
1. **Context Manager**: Used in the GitHub agent at [mcp_ai_agents/github_mcp_agent/github_agent.py:89](), ensuring the server lifecycle is tied to the code block.
2. **Manual Lifecycle**: Used in the Travel Planner at [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:84](), where `connect()` is called explicitly to manage multiple concurrent server streams.

### Protocol Comparison

| Feature | Agno Implementation | mcp-agent Implementation |
| :--- | :--- | :--- |
| **Server Config** | `StdioServerParameters` | `mcp_agent.config.yaml` |
| **Tool Class** | `MCPTools` / `MultiMCPTools` | `Agent(server_names=[...])` |
| **Async Support** | `asyncio.run` / `await` | `asyncio` loop in session state |

Sources: [mcp_ai_agents/ai_travel_planner_mcp_agent_team/app.py:72-84](), [mcp_ai_agents/github_mcp_agent/github_agent.py:74-89](), [mcp_ai_agents/browser_mcp_agent/main.py:40-76]()

---

