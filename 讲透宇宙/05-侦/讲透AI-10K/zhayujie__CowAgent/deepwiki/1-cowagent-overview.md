<!-- source: DeepWiki mcp.deepwiki.com · repo zhayujie/CowAgent · page 1 CowAgent Overview · fetched 2026-11-19 -->

# CowAgent Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/channels/web.mdx](docs/channels/web.mdx)
- [docs/intro/architecture.mdx](docs/intro/architecture.mdx)
- [docs/intro/features.mdx](docs/intro/features.mdx)
- [docs/intro/index.mdx](docs/intro/index.mdx)
- [docs/ja/README.md](docs/ja/README.md)
- [docs/ja/channels/web.mdx](docs/ja/channels/web.mdx)
- [docs/ja/intro/architecture.mdx](docs/ja/intro/architecture.mdx)
- [docs/ja/intro/features.mdx](docs/ja/intro/features.mdx)
- [docs/ja/intro/index.mdx](docs/ja/intro/index.mdx)
- [docs/releases/v2.0.5.mdx](docs/releases/v2.0.5.mdx)
- [docs/skills/index.mdx](docs/skills/index.mdx)
- [docs/skills/install.mdx](docs/skills/install.mdx)
- [docs/zh/README.md](docs/zh/README.md)
- [docs/zh/intro/architecture.mdx](docs/zh/intro/architecture.mdx)

</details>



**CowAgent** is an open-source, high-performance AI assistant framework and "Agent Harness" powered by Large Language Models (LLMs). It is designed to proactively plan tasks, control computer resources, and grow alongside the user through a sophisticated memory and knowledge base system [README.md:18-20]().

Unlike traditional chatbots, CowAgent functions as an autonomous agent that can decompose complex objectives, execute multi-step workflows via a plugin-based tool system, and integrate into numerous communication channels including WeChat, Feishu, DingTalk, and a specialized Web Console [README.md:53-55](), [docs/intro/architecture.mdx:16-24]().

### Core Capabilities

*   **Autonomous Task Planning**: Decomposes complex tasks and executes them step-by-step, looping over tools until the goal is reached [README.md:36-36]().
*   **Long-term Memory**: A three-tier architecture (context → daily → core) featuring automatic "Deep Dream" distillation and hybrid keyword/vector retrieval [README.md:37-37](), [docs/intro/features.mdx:8-12]().
*   **Personal Knowledge Base**: Auto-curates structured knowledge into a Markdown wiki and builds an evolving knowledge graph with visual browsing [README.md:38-38](), [docs/intro/features.mdx:28-35]().
*   **Self-Evolution**: Automatically reviews conversations to improve skills, follow up on unfinished tasks, and consolidate memory [README.md:39-39](), [docs/intro/features.mdx:18-19]().
*   **Skills & Tools**: Features a "Skill Hub" for one-click capability installation and built-in tools for file I/O, terminal access, and browser automation [README.md:40-41](), [docs/intro/features.mdx:45-48]().
*   **Multi-Channel & Multi-Model**: Supports simultaneous connections to various IM platforms and flexible routing between providers like Claude, GPT, Gemini, and DeepSeek [README.md:42-44]().

---

### System Architecture

The CowAgent architecture bridges external communication platforms (Channels) with internal reasoning engines (Bots/Agents).

#### High-Level Message Flow
The following diagram illustrates how a message from a user (Natural Language Space) is transformed into internal entities (Code Space) and processed by the system.

**Message Transformation & Routing**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message (Text/Voice/Image)"]
    end

    subgraph "Code Entity Space"
        Channel["ChatChannel (channel/chat_channel.py)"]
        Context["Context (bridge/context.py)"]
        Bridge["Bridge (bridge/bridge.py)"]
        BotFactory["BotFactory (models/bot_factory.py)"]
        Bot["Bot Implementation (models/bot.py)"]
        AgentBridge["AgentBridge (bridge/agent_bridge.py)"]
    end

    UserMsg -->|"receive()"| Channel
    Channel -->|"_compose_context()"| Context
    Context -->|"fetch_reply()"| Bridge
    
    Bridge -->|"get_bot()"| BotFactory
    BotFactory -->|"create_bot()"| Bot
    
    Bridge -.->|"if agent=True"| AgentBridge
    AgentBridge --> Bot
```
Sources: [docs/intro/architecture.mdx:10-24](), [docs/intro/index.mdx:26-55](), [docs/ja/intro/architecture.mdx:28-35]()

---

### Major Subsystems

#### 1. Communication Channels
CowAgent supports running multiple channels simultaneously. Users can interact via WeChat, Feishu, DingTalk, or the default Web Console [README.md:42-42](), [docs/channels/web.mdx:6-7]().
*   **Web Console**: The primary hub for chatting, configuring models, and managing skills [docs/channels/web.mdx:45-95]().
*   **For details, see [Communication Channels](#4).**

#### 2. The Bridge & Bot Factory
The `Bridge` acts as the central router for message processing. It identifies the requested model or bot type and uses the `BotFactory` to interface with providers like OpenAI, Claude, or LinkAI [docs/intro/architecture.mdx:22-23]().
*   **For details, see [Bridge and Bot Factory](#2.2).**

#### 3. Agent Mode
When enabled via `agent: true` in `config.json` [docs/intro/architecture.mdx:69-69](), CowAgent shifts to a "Plan-Execute-Observe" loop. This mode utilizes a dedicated workspace (default `~/cow`) to store system prompts, memory, and skills [docs/intro/architecture.mdx:37-54]().
*   **For details, see [Agent Mode](#3).**

#### 4. Memory & Knowledge
The system maintains a temporal memory flow and a topic-based knowledge base. "Deep Dream" distillation runs daily to consolidate information [docs/intro/features.mdx:8-12](), [docs/intro/features.mdx:28-30]().
*   **For details, see [Memory System](#3.3) and [Knowledge Base](#3.6).**

---

### Getting Started and Configuration

CowAgent is designed for rapid deployment via one-line installers for Linux, macOS, Windows, and Docker [README.md:59-81]().

**System Component Interaction**
```mermaid
graph LR
    subgraph "Configuration & Startup"
        Config["config.json"]
        App["app.py"]
        CLI["cli/cli.py (cow command)"]
    end

    subgraph "Core Services"
        B["Bridge (bridge/bridge.py)"]
        Const["const.py (common/const.py)"]
        Conf["config.py (config.py)"]
        WS["Workspace (~/cow)"]
    end

    CLI -->|"manages"| App
    App -->|"load_config()"| Config
    Config -->|"parsed by"| Conf
    Conf -->|"initializes"| WS
    WS -->|"provides context to"| B
```
Sources: [docs/intro/architecture.mdx:37-54](), [docs/intro/architecture.mdx:65-77](), [docs/channels/web.mdx:10-29](), [README.md:88-96]()

*   **For installation and first-run instructions, see [Getting Started](#1.1).**
*   **For a detailed guide on settings, see [Configuration Reference](#1.2).**

---
**Child Pages:**
*   [Getting Started](#1.1): Installation, CLI usage, and quick-start scripts.
*   [Configuration Reference](#1.2): Detailed breakdown of `config.json` parameters.

---

