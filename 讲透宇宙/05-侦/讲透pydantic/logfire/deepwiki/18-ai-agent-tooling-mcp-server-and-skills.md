<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire · page 18 AI Agent Tooling: MCP Server and Skills · fetched 2026-11-25 -->

# AI Agent Tooling: MCP Server and Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/first-trace.md](docs/first-trace.md)
- [docs/how-to-guides/codex-logfire-exporter.md](docs/how-to-guides/codex-logfire-exporter.md)
- [docs/how-to-guides/mcp-access.md](docs/how-to-guides/mcp-access.md)
- [docs/how-to-guides/mcp-server.md](docs/how-to-guides/mcp-server.md)
- [docs/how-to-guides/skills.md](docs/how-to-guides/skills.md)
- [docs/images/guide/mcp-access.png](docs/images/guide/mcp-access.png)
- [docs/index.md](docs/index.md)
- [docs/integrations/codex.md](docs/integrations/codex.md)
- [scripts/build_offline_skill_prompt.py](scripts/build_offline_skill_prompt.py)
- [tests/test_agent_setup_prompt.py](tests/test_agent_setup_prompt.py)
- [tests/test_build_offline_skill_prompt.py](tests/test_build_offline_skill_prompt.py)

</details>



This page provides a high-level overview of the tooling that enables AI coding agents to interact with Logfire. This includes the Model Context Protocol (MCP) server, which acts as a bridge between agents and Logfire's observability data, and the concept of agent skills, which equip agents with the knowledge to effectively use Logfire. We will also touch upon how these skills can be bundled for offline use and integrations with tools like Codex.

For detailed information on each topic, please refer to the linked child pages.

## Model Context Protocol (MCP) Server

The Logfire MCP server allows AI agents to access OpenTelemetry traces and metrics stored within Logfire. This server acts as an intermediary, enabling LLMs to query telemetry data, analyze distributed traces, and perform custom queries using Logfire's OpenTelemetry-native API [docs/how-to-guides/mcp-server.md:7-10](). The server can return various types of telemetry, including user-controlled content from traces, logs, exceptions, model payloads, tool arguments, and tool results [docs/how-to-guides/mcp-server.md:12-14]().

Logfire provides a hosted remote MCP server, with endpoints available for both US and EU regions [docs/how-to-guides/mcp-server.md:94-96](). For self-hosted Logfire instances, the MCP server is hosted alongside your deployment [docs/how-to-guides/mcp-server.md:102-104](). Authentication for the remote MCP server is handled automatically through your browser [docs/how-to-guides/mcp-server.md:98-100]().

Organizations can also control external MCP access, limiting clients to read-only tools and deciding whether agents can share tool feedback with Pydantic [docs/how-to-guides/mcp-access.md:6-10]().

For details on MCP server endpoints, client configuration (Claude Code, Codex, Cursor, OpenCode, etc.), authentication, available tools, and MCP access policies, see [Logfire MCP Server](#18.1).

### MCP Server Interaction Flow

```mermaid
graph TD
    A[AI Agent Client] -->|MCP Request| B(Logfire MCP Server);
    B -->|Query Logfire API| C(Logfire Platform);
    C -->|Telemetry Data| B;
    B -->|Formatted Response| A;
    A --> D{Analyze Telemetry};
    D --> E[Take Action / Provide Insights];

    subgraph "Logfire Platform"
        C
    end
    subgraph "AI Agent Environment"
        A
        D
        E
    end
```
Sources: [docs/how-to-guides/mcp-server.md:7-10](), [docs/how-to-guides/mcp-server.md:12-14](), [docs/how-to-guides/mcp-server.md:94-96](), [docs/how-to-guides/mcp-server.md:98-100](), [docs/how-to-guides/mcp-access.md:6-10]()

## Agent Skills and Setup Prompts

Logfire provides agent skills that equip coding agents with the knowledge to instrument applications and interact with Logfire. These skills are available through the `pydantic/skills` repository [docs/how-to-guides/skills.md:8-10]() and provide patterns and guidance for instrumenting Python, JavaScript/TypeScript, and Rust applications, including auto-instrumentation for various frameworks [docs/how-to-guides/skills.md:11-15]().

For agents like Claude Code and Codex, the easiest way to get started is by installing the Logfire plugin, which configures the hosted MCP server and installs the Logfire coding agent skills in one step [docs/how-to-guides/mcp-server.md:22-25](). Other agents like OpenCode and Pi can discover skills from `.agents/skills/` directories [docs/how-to-guides/skills.md:78-80](), and skills can also be installed via the `skills` CLI [docs/how-to-guides/skills.md:113-115]() or bundled with the Logfire SDK package [docs/how-to-guides/skills.md:127-129]().

A key aspect of agent setup is the initial prompt provided to the agent. This prompt guides the agent to connect the repository to Logfire, authenticate, and then proceed with telemetry collection [docs/index.md:17-18](). The content of this setup prompt is consistent across different documentation pages [tests/test_agent_setup_prompt.py:37-41]().

### Offline Skill Bundling

For scenarios where an agent cannot fetch skills dynamically, Logfire provides a mechanism to bundle all skills and their references into a single, self-contained markdown file. This offline prompt ensures that all necessary information is available without requiring external fetches [scripts/build_offline_skill_prompt.py:11-14](). This is particularly useful for "copy this prompt" buttons aimed at agents that lack live URL access [scripts/build_offline_skill_prompt.py:15-18](). The `scripts/build_offline_skill_prompt.py` script is responsible for creating this bundled artifact [scripts/build_offline_skill_prompt.py:1-21]().

For details on the `.agents/skills` directories, the agent setup prompt, the `scripts/build_offline_skill_prompt.py` script, and skill tests, see [Agent Skills and Setup Prompts](#18.2).

### Agent Skill Loading

```mermaid
graph TD
    A[AI Agent] -->|Load Skills| B{Skill Discovery Mechanisms};
    B --> C1[Logfire Plugin (e.g., Claude Code, Codex)];
    B --> C2[.agents/skills Directory (e.g., OpenCode, Pi)];
    B --> C3[skills CLI];
    B --> C4[Library Skills (logfire-sdk)];
    C1 --> D[logfire-sdk/.agents/skills];
    C2 --> D;
    C3 --> D;
    C4 --> D;
    D --> E[SKILL.md files];
    E --> F[Reference Files (e.g., auth.md, python/integrations.md)];
    F --> G[Offline Skill Bundle (logfire-setup-offline.md)];

    subgraph "Skill Sources"
        C1
        C2
        C3
        C4
    end
    subgraph "Skill Content"
        D
        E
        F
        G
    end
```
Sources: [docs/how-to-guides/skills.md:8-15](), [docs/how-to-guides/mcp-server.md:22-25](), [docs/how-to-guides/skills.md:78-80](), [docs/how-to-guides/skills.md:113-115](), [docs/how-to-guides/skills.md:127-129](), [scripts/build_offline_skill_prompt.py:11-18]()

## Codex and No-Code Integrations

Logfire offers specific integrations for Codex, a popular coding agent. This includes a dedicated Logfire Exporter plugin for Codex, which sends Codex's own activity telemetry to Logfire as OpenTelemetry traces [docs/how-to-guides/codex-logfire-exporter.md:7-10](). This plugin is distinct from the main Logfire plugin that provides skills and MCP access [docs/how-to-guides/codex-logfire-exporter.md:7-10](). The exporter captures completed Codex turns and tool calls, grouping them beneath a root-level span for each turn [docs/how-to-guides/codex-logfire-exporter.md:87-93]().

Beyond the plugin, Codex also has built-in OpenTelemetry support, allowing it to send session events, tool activity, and timing metrics directly to Logfire using OTLP (OpenTelemetry Protocol) [docs/integrations/codex.md:7-11](). This native OTLP configuration does not require the Logfire SDK or any plugins [docs/integrations/codex.md:11-12]().

Logfire also supports various no-code integrations, enabling users to connect and leverage Logfire's observability capabilities within platforms like n8n, Langflow, Dify, Open WebUI, and Goose. These integrations simplify the process of sending telemetry data without writing code.

For details on the Codex Logfire exporter plugin, Codex native OTLP configuration, and no-code integrations (n8n, Langflow, Dify, Open WebUI, Goose), see [Codex and No-Code Integrations](#18.3).

Sources: [docs/how-to-guides/codex-logfire-exporter.md:7-10](), [docs/integrations/codex.md:7-11]()

---

