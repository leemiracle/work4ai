<!-- source: DeepWiki mcp.deepwiki.com · repo mem0ai/mem0 · page 9 Framework and Tool Integrations · fetched 2026-11-18 -->

# Framework and Tool Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/integrations.mdx](docs/integrations.mdx)
- [docs/integrations/agentops.mdx](docs/integrations/agentops.mdx)
- [docs/integrations/agno.mdx](docs/integrations/agno.mdx)
- [docs/integrations/autogen.mdx](docs/integrations/autogen.mdx)
- [docs/integrations/chatdev.mdx](docs/integrations/chatdev.mdx)
- [docs/integrations/elevenlabs.mdx](docs/integrations/elevenlabs.mdx)
- [docs/integrations/google-ai-adk.mdx](docs/integrations/google-ai-adk.mdx)
- [docs/integrations/langchain.mdx](docs/integrations/langchain.mdx)
- [docs/integrations/langgraph.mdx](docs/integrations/langgraph.mdx)
- [docs/integrations/livekit.mdx](docs/integrations/livekit.mdx)
- [docs/integrations/mastra.mdx](docs/integrations/mastra.mdx)
- [docs/integrations/openai-agents-sdk.mdx](docs/integrations/openai-agents-sdk.mdx)
- [docs/integrations/pipecat.mdx](docs/integrations/pipecat.mdx)
- [docs/integrations/raycast.mdx](docs/integrations/raycast.mdx)
- [docs/integrations/respan.mdx](docs/integrations/respan.mdx)

</details>



Mem0 provides comprehensive integration pathways for AI frameworks, editor/agent plugins, developer tools, and automation pipelines. This page serves as a high-level parent guide covering how Mem0 connects external agent runtimes, voice pipelines, and productivity clients to persistent memory backends.

For in-depth implementation guides, follow the links to each child page below.

---

## Integration Architecture and Mapping

Mem0 bridges high-level user interactions (Natural Language Space) with underlying SDK classes and runtime integration handlers (Code Entity Space). The architecture supports both hosted platform APIs and local self-hosted OSS modes across diverse agent runtimes.

### Diagram: Natural Language to Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserQuery[""User Conversation & Intent""]
        AgentTask[""Agent Memory & Retrieval Request""]
    end
    
    subgraph "Code Entity Space"
        MemoryClient[""mem0.client.main.MemoryClient""]
        AsyncMemoryClient[""mem0.client.main.AsyncMemoryClient""]
        Memory[""mem0.memory.main.Memory""]
        MastraIntegration[""Mem0Integration (@mastra/mem0)""]
    end
    
    UserQuery --> MemoryClient
    UserQuery --> MastraIntegration
    AgentTask --> Memory
    MemoryClient --> AsyncMemoryClient
```
Sources: [docs/integrations.mdx:6-18](), [docs/integrations/mastra.mdx:38-50]()

### Diagram: Multi-Platform Integration Topology

```mermaid
graph TB
    subgraph "Ecosystem Clients"
        AgentFrameworks[""Agent Frameworks (LangChain, CrewAI, Agno)""]
        EditorPlugins[""Coding Agents & Plugins (Claude Code, OpenClaw)""]
        AutomationTools[""Workflow & Automation (n8n, Zapier, Raycast)""]
        VoicePipelines[""Voice & Multimodal (LiveKit, PipeCat)""]
    end
    
    subgraph "Integration Layer"
        SDK[""Python & TS SDKs""]
        MCPServer[""MCP Server (mcp.mem0.ai)""]
        VercelProvider["""@mem0/vercel-ai-provider""]
    end
    
    subgraph "Core Backend"
        PlatformAPI[""Hosted Platform (api.mem0.ai)""]
        OSSBackend[""Self-Hosted Memory Engine""]
    end
    
    AgentFrameworks --> SDK
    EditorPlugins --> MCPServer
    AutomationTools --> SDK
    VoicePipelines --> SDK
    
    SDK --> PlatformAPI
    SDK --> OSSBackend
    MCPServer --> PlatformAPI
    VercelProvider --> PlatformAPI
```
Sources: [docs/integrations.mdx:6-18]()

---

## Agent Frameworks

Mem0 integrates natively with popular agent frameworks like LangChain, LangGraph, LlamaIndex, CrewAI, Agno, AutoGen, Mastra, Google ADK, OpenAI Agents SDK, and Strands Agents. These integrations provide memory tools, custom data loaders, and stateful memory retrieval loops that preserve context across sessions [docs/integrations/agno.mdx:29-52](), [docs/integrations/langchain.mdx:67-89](), [docs/integrations/google-ai-adk.mdx:57-96](), [docs/integrations/openai-agents-sdk.mdx:45-57]().

For details, see [Agent Frameworks](#9.1).

Sources: [docs/integrations.mdx:50-84](), [docs/integrations/mastra.mdx:38-113](), [docs/integrations/agno.mdx:29-52](), [docs/integrations/langchain.mdx:67-89](), [docs/integrations/google-ai-adk.mdx:57-96](), [docs/integrations/openai-agents-sdk.mdx:45-57]()

---

## OpenClaw Plugin

The `@mem0/openclaw-mem0` plugin equips OpenClaw agents with automated triage, context recall, background dream consolidation, and core agent tools for explicit memory manipulation. It supports both quick chat setup and local self-hosted configurations.

For details, see [OpenClaw Plugin](#9.2).

Sources: [docs/integrations.mdx:6-21]()

---

## Voice and Multimodal

Real-time voice and multimodal pipelines (such as LiveKit, PipeCat, and ElevenLabs) utilize Mem0's asynchronous clients and client tools to persist audio/transcript streams and inject relevant historical context directly into voice agent prompts with minimal latency [docs/integrations/livekit.mdx:101-137](), [docs/integrations/pipecat.mdx:165-179](), [docs/integrations/elevenlabs.mdx:122-151]().

For details, see [Voice and Multimodal](#9.3).

Sources: [docs/integrations.mdx:107-112](), [docs/integrations/livekit.mdx:101-137](), [docs/integrations/pipecat.mdx:165-179](), [docs/integrations/elevenlabs.mdx:122-151]()

---

## Workflow Automation Tools

Mem0 integrates with workflow automation and developer productivity tools including n8n community nodes, Zapier apps, Flowise, AgentOps observability, and the Raycast extension. These tools allow users to store notes, monitor memory operations, and build automated workflows without manual code writing [docs/integrations/agentops.mdx:87-124]().

For details, see [Workflow Automation Tools](#9.4).

Sources: [docs/integrations.mdx:25-41](), [docs/integrations/raycast.mdx:6-6](), [docs/integrations/agentops.mdx:87-124]()

---

## MCP Server and AI Coding Agents

Model Context Protocol (MCP) servers and plugins for Claude Code, Cursor, Codex, Kimi, OpenCode, and Antigravity provide universal agent memory access. Agents can autonomously invoke hooks, capture scripts, and search scripts to recall developer preferences and project context.

For details, see [MCP Server and AI Coding Agents](#9.5).

Sources: [docs/integrations.mdx:16-17]()

---

## Pi Agent Plugin

The `@mem0/pi-agent-plugin` integrates directly with Pi Agent, offering auto-capture capabilities, interactive slash commands, dream consolidation workflows, and granular memory scoping for specialized agent tasks.

For details, see [Pi Agent Plugin](#9.6).

Sources: [docs/integrations.mdx:6-18]()

---

