# Page: CowAgent Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/manual-install.mdx](docs/guide/manual-install.mdx)
- [docs/guide/quick-start.mdx](docs/guide/quick-start.mdx)
- [docs/ja/guide/manual-install.mdx](docs/ja/guide/manual-install.mdx)
- [docs/ja/guide/quick-start.mdx](docs/ja/guide/quick-start.mdx)
- [docs/ja/models/index.mdx](docs/ja/models/index.mdx)
- [docs/models/index.mdx](docs/models/index.mdx)
- [docs/zh/guide/quick-start.mdx](docs/zh/guide/quick-start.mdx)
- [docs/zh/models/index.mdx](docs/zh/models/index.mdx)
- [pyproject.toml](pyproject.toml)
- [run.sh](run.sh)
- [scripts/run.ps1](scripts/run.ps1)

</details>



This page provides technical instructions for installing, configuring, and launching CowAgent. CowAgent is designed to run as a persistent service on Linux, macOS, or Windows, supporting both source-based and containerized deployments.

## 1. Installation

CowAgent requires **Python 3.7 to 3.13** (3.9 recommended) [docs/guide/quick-start.mdx:8]().

### 1.1 Source Installation
Source installation is recommended for **Agent Mode** to allow the system to access local resources and the CLI more effectively [docs/guide/manual-install.mdx:89]().

1.  **Clone the Repository**:
    ```bash
    git clone https://github.com/zhayujie/CowAgent
    cd CowAgent/
    ```
    [docs/guide/manual-install.mdx:11-12]()
2.  **Install Dependencies**:
    The project splits dependencies into core and optional (multimodal/extended features) [docs/guide/manual-install.mdx:24-30]().
    ```bash
    pip3 install -r requirements.txt
    pip3 install -r requirements-optional.txt
    ```
3.  **Install Cow CLI**:
    Installing the package in editable mode enables the `cow` command-line tool defined in `pyproject.toml` [pyproject.toml:16](), [docs/guide/manual-install.mdx:38]().
    ```bash
    pip3 install -e .
    ```

### 1.2 Browser Tool Setup
If the Agent needs to interact with websites (via the `browser` tool), Playwright and Chromium must be installed [docs/guide/quick-start.mdx:52]().

```bash
cow install-browser
```
[docs/guide/quick-start.mdx:52]()

### 1.3 One-Click Script
For rapid deployment, CowAgent provides management scripts that automate dependency checks and environment setup.
*   **Linux/macOS**: `bash <(curl -fsSL https://cdn.link-ai.tech/code/cow/run.sh)` [docs/guide/quick-start.mdx:15]()
*   **Windows (PowerShell)**: `irm https://cdn.link-ai.tech/code/cow/run.ps1 | iex` [docs/guide/quick-start.mdx:20]()

The scripts handle platform-specific initialization, such as UTF-8 encoding and QuickEdit disabling on Windows [scripts/run.ps1:21-69](), or TTY detection and i18n logic on Unix-like systems [run.sh:34-87]().

**Sources:** [docs/guide/manual-install.mdx:6-50](), [docs/guide/quick-start.mdx:5-34](), [scripts/run.ps1:21-69](), [run.sh:34-87]()

---

## 2. Configuration

CowAgent uses a JSON-based configuration system. Settings are loaded from `config.json`, which should be created from the provided template [docs/guide/manual-install.mdx:56-59]().

### 2.1 Setup config.json
```bash
cp config-template.json config.json
```

Key configuration parameters include:
| Key | Type | Description | Default |
| :--- | :--- | :--- | :--- |
| `channel_type` | string | Access channel (e.g., `web`, `weixin`, `feishu`) | `web` |
| `model` | string | LLM model identifier (e.g., `deepseek-v4-flash`) | `deepseek-v4-flash` |
| `agent` | boolean | Enable autonomous Agent Mode | `true` |
| `agent_workspace` | string | Directory for Agent data persistence | `~/cow` |
| `cow_lang` | string | UI and system prompt language (`auto`, `zh`, `en`) | `auto` |

[docs/guide/manual-install.mdx:121-144]()

### 2.2 Environment Variable Overrides
In Docker environments, configuration keys can be passed as uppercase environment variables (e.g., `MODEL`, `CHANNEL_TYPE`, `WEB_HOST`) [docs/guide/manual-install.mdx:115-117](). 

### 2.3 Data Flow: Configuration to Bot
The system determines which `Bot` implementation to instantiate based on the `bot_type` (or inferred from `model`) in the configuration [docs/models/index.mdx:38]().

**Configuration Loading Logic**
```mermaid
graph TD
    A["config-template.json"] -->|Manual Copy| B["config.json"]
    C["Environment Variables"] -->|Override| D["config.py: conf()"]
    B -->|Load| D
    D -->|Read bot_type/model| E["bridge/bridge.py: Bridge"]
    E -->|create_bot()| F["models/bot_factory.py"]
    F -->|Instance| G["Specific Bot (e.g., ChatGPTBot)"]
```
**Sources:** [docs/guide/manual-install.mdx:121-149](), [docs/models/index.mdx:32-41]()

---

## 3. Running the Service

### 3.1 Using the Cow CLI (Recommended)
The `cow` CLI (entry point at `cli.cli:main` [pyproject.toml:16]()) manages the application lifecycle, supporting background execution and log management [docs/guide/quick-start.mdx:42-53]().

*   **Start**: `cow start` (Runs in background) [docs/guide/quick-start.mdx:46]()
*   **Stop**: `cow stop` [docs/guide/quick-start.mdx:47]()
*   **Restart**: `cow restart` [docs/guide/quick-start.mdx:48]()
*   **Status**: `cow status` [docs/guide/quick-start.mdx:49]()
*   **Logs**: `cow logs` [docs/guide/quick-start.mdx:50]()
*   **Update**: `cow update` [docs/guide/quick-start.mdx:51]()

### 3.2 Manual Launch
For debugging or minimal environments, you can run the entry point directly [docs/guide/manual-install.mdx:72]():
```bash
python3 app.py
```
By default, the Web console starts at `http://localhost:9899` [docs/guide/manual-install.mdx:75]().

### 3.3 Docker Deployment
Docker deployment is streamlined via `docker-compose.yml` [docs/guide/manual-install.mdx:87-107]().

```bash
# Download compose file
curl -O https://cdn.link-ai.tech/code/cow/docker-compose.yml
# Start service
sudo docker compose up -d
```
[docs/guide/manual-install.mdx:97-107]()

**Sources:** [docs/guide/quick-start.mdx:40-58](), [docs/guide/manual-install.mdx:61-118](), [pyproject.toml:15-16]()

---

## 4. Technical Architecture Overview

The following diagram illustrates the relationship between the CLI, the main application entry point, and the underlying bridge that connects channels to models.

**Process Initialization and Execution**
```mermaid
graph TD
    subgraph "CLI Space"
        CLI["cli/cli.py"] --> START["cow start"]
    end

    subgraph "Code Entity Space"
        START -->|Launch| APP["app.py"]
        APP -->|main()| CF["channel/channel_factory.py"]
        CF -->|create_channel()| CH["Channel Instance (e.g., WebChannel)"]
        CH -->|consume message| BR["bridge/bridge.py: Bridge"]
        BR -->|fetch_reply_content| BOT["models/bot.py: Bot"]
    end

    subgraph "Filesystem"
        START -->|Write| PID[".cow.pid"]
        APP -->|Read| CFG["config.json"]
    end
```
**Sources:** [docs/guide/quick-start.mdx:42-53](), [docs/guide/manual-install.mdx:63-85](), [pyproject.toml:16]()

### Key Components Reference
| Entity | Role |
| :--- | :--- |
| `app.py` | Main entry point that initializes the `Channel` via `ChannelFactory`. |
| `config.json` | Local configuration file defining bot behavior and channel credentials. |
| `cow` CLI | Click-based tool for process and skill management [pyproject.toml:16](). |
| `run.sh` / `run.ps1` | Platform-specific scripts for automated installation, environment detection, and service management [run.sh:5-24](), [scripts/run.ps1:4-12](). |

**Sources:** [docs/guide/manual-install.mdx:6-50](), [docs/guide/quick-start.mdx:5-34](), [pyproject.toml:15-16](), [run.sh:1-24](), [scripts/run.ps1:1-17]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/chat/service.py](agent/chat/service.py)
- [bridge/bridge.py](bridge/bridge.py)
- [channel/weixin/weixin_channel.py](channel/weixin/weixin_channel.py)
- [common/cloud_client.py](common/cloud_client.py)
- [common/const.py](common/const.py)
- [common/log.py](common/log.py)
- [common/tmp_dir.py](common/tmp_dir.py)
- [config-template.json](config-template.json)
- [config.py](config.py)
- [desktop/src/renderer/src/pages/settings/CapabilityCard.tsx](desktop/src/renderer/src/pages/settings/CapabilityCard.tsx)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [voice/dashscope/dashscope_voice.py](voice/dashscope/dashscope_voice.py)

</details>



This page provides a technical reference for the CowAgent configuration system. The system uses a hierarchical approach where a base template is extended by a local JSON file, which can further be overridden by environment variables or runtime commands.

## Configuration Lifecycle and Data Flow

The configuration is managed primarily by the `config.py` module. At startup, the system loads the default schema from `available_setting` and merges it with the user-provided `config.json`.

### Initialization Sequence

1.  **Template Loading**: The system defines a dictionary `available_setting` in `config.py` [config.py:16-210]() containing all supported keys and their default types. This serves as the source of truth for all valid configuration keys.
2.  **File Loading**: The `conf()` function reads `config.json` from the root directory [config.py:236-245]().
3.  **Environment Variable Injection**: The system iterates through all keys in `available_setting`. If an environment variable exists with the same name (case-insensitive), it overrides the file-based configuration [config.py:247-255]().
4.  **Singleton Pattern**: The configuration is stored in a global state, accessible via `config.conf()`, ensuring consistency across channels and bots [config.py:212-218]().

### Configuration Data Flow Diagram

The following diagram illustrates how configuration flows from various sources into the core `Bridge` and `Bot` entities.

"Configuration Flow to Code Entities"
```mermaid
graph TD
    subgraph "Storage Layer"
        Template["available_setting (config.py)"]
        ConfigFile["config.json"]
        EnvVars["OS Environment Variables"]
    end

    subgraph "Processing Layer"
        ConfClass["config.py: Global conf()"]
        Bridge["bridge/bridge.py: Bridge Class"]
    end

    subgraph "Execution Layer"
        BotFactory["models/bot_factory.py: create_bot"]
        VoiceFactory["voice/factory.py: create_voice"]
        Channel["channel/chat_channel.py: ChatChannel"]
    end

    Template --> ConfClass
    ConfigFile --> ConfClass
    EnvVars --> ConfClass

    ConfClass -- "conf().get('model')" --> Bridge
    Bridge -- "create_bot(bot_type)" --> BotFactory
    ConfClass -- "conf().get('voice_to_text')" --> VoiceFactory
    ConfClass -- "concurrency_in_session" --> Channel
```
Sources: [config.py:16-255](), [bridge/bridge.py:15-30](), [bridge/bridge.py:134-145]()

---

## Core Configuration Keys

The following table documents the critical settings found in `available_setting` and `config-template.json`.

| Key | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `cow_lang` | String | `"auto"` | Global UI language for CLI, logs, and replies (`auto`, `zh`, `en`) [config.py:21](). |
| `channel_type` | String | `"web"` | The communication platform (e.g., `feishu`, `dingtalk`, `weixin`, `web`) [config-template.json:3](). |
| `model` | String | `"deepseek-v4-flash"` | The LLM identifier. See `common/const.py` for full list [config-template.json:4](). |
| `bot_type` | String | `""` | Explicitly sets the bot implementation. If empty, inferred from `model` in `Bridge` [bridge/bridge.py:24-81](). |
| `agent` | Boolean | `true` | Enables "Agent Mode" (Multi-step reasoning and tool use) [config-template.json:37](). |
| `concurrency_in_session` | Integer | `1` | Max simultaneous messages per session to prevent race conditions [config.py:67](). |
| `expires_in_seconds` | Integer | `3600` | Session timeout for context memory [config.py:71](). |
| `character_desc` | String | (Persona) | The system prompt/persona injected into the LLM [config.py:73](). |
| `use_linkai` | Boolean | `false` | Whether to route requests through the LinkAI cloud platform [config-template.json:25](). |
| `knowledge` | Boolean | `true` | Enables the personal knowledge base system [config-template.json:43](). |
| `enable_thinking` | Boolean | `false` | Enables reasoning/thinking mode for supported models [config-template.json:41](). |
| `self_evolution_enabled` | Boolean | `true` | Enables autonomous background improvement [config-template.json:44](). |

Sources: [config.py:16-210](), [config-template.json:1-45](), [bridge/bridge.py:15-81]()

---

## Sensitive Data Masking and Persistence

### User Data Persistence
CowAgent persists session-specific data and credentials to ensure continuity across restarts.
- **Session Management**: Handled by `SessionManager` (in `models/` implementations), which respects `expires_in_seconds` and `conversation_max_tokens` [config.py:71-74]().
- **Credential Persistence**: Some channels persist tokens locally. For example, `WeixinChannel` saves credentials to a JSON file (path retrieved via `get_weixin_credentials_path()`) to allow scheduled pushes to survive restarts [channel/weixin/weixin_channel.py:99-112]().
- **Temporary Artifacts**: Files like synthesized voice or uploaded media are stored in a dedicated temporary directory resolved by `TmpDir`, defaulting to `<agent_workspace>/tmp` [common/tmp_dir.py:7-21]().

### Security and Sensitive Keys
The project includes a `config-template.json` to prevent accidental leakage of credentials.
- **Sensitive Keys**: API keys for providers (e.g., `deepseek_api_key`, `open_ai_api_key`, `zhipu_ai_api_key`) should never be committed to version control [config-template.json:5-18]().
- **Web Console Security**: The `web_password` key protects the Web console management interface [config-template.json:36]().
- **Cloud Integration**: When `use_linkai` is enabled, the `CloudClient` manages remote configuration sync via the LinkAI socket protocol [common/cloud_client.py:7-17]().

---

## Environment Variable Injection

Environment variables provide a way to configure the system in containerized environments like Docker. The mapping is 1:1 with keys in `available_setting`.

**Example Mapping (from docker-compose.yml):**
- `OPEN_AI_API_KEY` -> `open_ai_api_key`
- `MODEL` -> `model`
- `CHANNEL_TYPE` -> `channel_type`

### Logic for Variable Resolution
The `load_config` function in `config.py` performs the following transformation:
1. It retrieves the global configuration dictionary.
2. It loops through `available_setting.keys()`.
3. It checks `os.environ.get(key.upper())`.
4. If found, it casts the environment variable to the same type as the default value in `available_setting` [config.py:247-255]().

Sources: [config.py:247-255](), [docker/docker-compose.yml:10-48]()

---

## Service Time Constraints

CowAgent supports restricting bot availability to specific hours using a time check mechanism.

"Time Check Logic Flow"
```mermaid
graph TD
    Start["channel/chat_channel.py: _handle"] --> Enabled{"conf().get('chat_time_module') == True?"}
    Enabled -- "No" --> Execute["Bridge.fetch_reply_content"]
    Enabled -- "Yes" --> ParseTime["Parse chat_start_time & chat_stop_time"]
    
    ParseTime --> InRange{"Current Time in Range?"}
    InRange -- "Yes" --> Execute
    InRange -- "No" --> AdminCheck{"Godcmd: # prefix?"}
    
    AdminCheck -- "Yes" --> Execute
    AdminCheck -- "No" --> Reject["Reply: '非服务时间内'"]
```
Sources: [config.py:122-124](), [bridge/bridge.py:150-151]()

### Configuration for Time Constraints
- `chat_time_module`: Set to `True` to enable [config.py:122]().
- `chat_start_time`: Format `"HH:MM"` (e.g., `"00:00"`) [config.py:123]().
- `chat_stop_time`: Format `"HH:MM"` (e.g., `"24:00"`) [config.py:124]().

The logic ensures that even if the service is restricted, administrators (often triggered by prefixes defined in administrative plugins) can still interact with the system.

Sources: [config.py:122-124]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [bridge/bridge.py](bridge/bridge.py)
- [bridge/reply.py](bridge/reply.py)
- [channel/channel_factory.py](channel/channel_factory.py)
- [channel/chat_channel.py](channel/chat_channel.py)
- [common/const.py](common/const.py)
- [config-template.json](config-template.json)
- [config.py](config.py)
- [docs/channels/index.mdx](docs/channels/index.mdx)
- [docs/ja/channels/index.mdx](docs/ja/channels/index.mdx)

</details>



CowAgent is designed as a modular, layered system that abstracts the complexities of multi-platform communication and diverse Large Language Model (LLM) interfaces. The architecture ensures that a single bot implementation can serve multiple channels (WeChat, Feishu, Web, etc.) while leveraging a unified plugin and event system.

### System Overview Diagram

The following diagram illustrates the flow of a message from a physical platform through the internal processing layers and back to the user.

**Message Flow and Layered Interaction**
```mermaid
graph TD
    subgraph "External Platforms"
        User["User/Client"]
    end

    subgraph "Channel Layer (Natural Language Space)"
        CF["channel_factory.py"]
        CM["ChannelManager (app.py)"]
        CC["ChatChannel (channel/chat_channel.py)"]
        WC["WeixinChannel"]
        FC["FeishuChannel"]
        WebC["WebChannel"]
    end

    subgraph "Bridge & Logic Layer"
        B["Bridge (bridge/bridge.py)"]
        PM["PluginManager (plugins/plugin_manager.py)"]
        Ctx["Context (bridge/context.py)"]
    end

    subgraph "Model Layer (Code Entity Space)"
        BF["BotFactory (models/bot_factory.py)"]
        Bot["Bot (Base Class)"]
        GPT["ChatGPTBot"]
        Claude["ClaudeAPIBot"]
        Agent["AgentBridge (bridge/agent_bridge.py)"]
    end

    User <--> WC
    User <--> FC
    User <--> WebC
    
    WC -- "1. _compose_context()" --> CC
    FC -- "1. _compose_context()" --> CC
    WebC -- "1. _compose_context()" --> CC

    CC -- "2. emit_event(ON_RECEIVE_MESSAGE)" --> PM
    PM -- "3. process" --> Ctx
    Ctx -- "4. fetch_reply_content()" --> B
    B -- "5. create_bot()" --> BF
    BF --> Bot
    Bot -- "6. API Call" --> GPT
    Bot -- "6. API Call" --> Claude
    B -- "7. get_agent_bridge()" --> Agent
    
    Bot -- "8. Reply (bridge/reply.py)" --> B
    B --> CC
    CC -- "9. _send_reply()" --> WC
    CC -- "9. _send_reply()" --> FC
    CC -- "9. _send_reply()" --> WebC
```
**Sources:** [app.py:43-56](), [channel/channel_factory.py:8-61](), [bridge/bridge.py:13-22](), [channel/chat_channel.py:25-41](), [bridge/bridge.py:150-151]()

---

### 1. Communication Channels
The **Channel Layer** is the entry and exit point for all messages. The `ChannelManager` manages the lifecycle of multiple concurrent channels, each running in its own daemon thread [app.py:43-56]().

- **ChannelFactory**: Maps configuration strings (e.g., `weixin`, `feishu`, `web`) to specific class implementations [channel/channel_factory.py:8-61]().
- **ChatChannel**: An abstract base class that implements common logic like message deduplication, session-based queuing, and the producer-consumer model via `self.consume()` for handling concurrency [channel/chat_channel.py:25-41]().

For details, see [Message Pipeline](#2.1).

### 2. The Bridge and Bot Factory
The `Bridge` acts as a singleton router that decouples the communication channels from specific LLM or media processing implementations [bridge/bridge.py:12-13]().

- **Bot Routing**: Based on the `model` or `bot_type` in `config.json`, the `Bridge` determines which specialized Bot class to instantiate (e.g., `DEEPSEEK`, `CLAUDEAPI`, `GEMINI`) [bridge/bridge.py:24-81]().
- **Multi-Modal Support**: The `Bridge` also routes requests for Voice-to-Text (STT), Text-to-Voice (TTS), and Translation services to their respective factories using `get_bot()` [bridge/bridge.py:134-145](). It can automatically pick providers based on available API keys [bridge/bridge.py:113-131]().

For details, see [Bridge and Bot Factory](#2.2).

### 3. Context and Reply Objects
To maintain a consistent interface across the entire codebase, CowAgent uses two primary data structures defined in the `bridge` module:

- **Context**: Wraps the incoming message content and session metadata. It tracks the `ContextType` (e.g., `TEXT`, `VOICE`, `IMAGE`) and maintains state through the pipeline [channel/chat_channel.py:44-50]().
- **Reply**: The standardized output from a Bot or Plugin, containing the content and a `ReplyType` (e.g., `TEXT`, `IMAGE`, `VOICE`, `ERROR`) [bridge/reply.py:6-31]().

For details, see [Context and Reply Objects](#2.4).

### 4. Plugin Event Bus
The system features a powerful **Plugin System** built on an event-driven architecture. The `PluginManager` intercepts the message flow at various stages, such as when a message is first received [channel/chat_channel.py:97-98]().

**Event Flow and Code Associations**
```mermaid
sequenceDiagram
    participant C as ChatChannel (channel/chat_channel.py)
    participant P as PluginManager (plugins/plugin_manager.py)
    participant B as Bridge (bridge/bridge.py)
    
    C->>P: emit_event(Event.ON_RECEIVE_MESSAGE)
    Note over P: Check filters / White-lists
    P-->>C: EventAction.CONTINUE
    
    C->>P: emit_event(Event.ON_HANDLE_CONTEXT)
    Note over P: Plugins handle logic
    P-->>C: EventAction.BREAK_PASS (Optional)
    
    rect rgb(240, 240, 240)
    Note right of C: If not intercepted by plugin
    C->>B: fetch_reply_content(query, context)
    end
    
    B->>P: emit_event(Event.ON_DECORATE_REPLY)
    P-->>C: Final Reply Object
```
**Sources:** [channel/chat_channel.py:97-98](), [bridge/bridge.py:150-151](), [app.py:83-92]()

For details, see [Plugin System](#2.3).

---

### Core Components Association Table

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Channel Entry** | `channel/channel_factory.py` | Instantiates specific channel drivers based on `channel_type` [channel/channel_factory.py:8-13](). |
| **Message Handling** | `ChatChannel.consume()` | A background thread loop that processes messages from the internal queue [channel/chat_channel.py:39-41](). |
| **Logic Routing** | `Bridge.fetch_reply_content()` | Routes a query and context to the configured chat bot [bridge/bridge.py:150-151](). |
| **Bot Creation** | `models/bot_factory.py` | Maps provider strings (e.g., `openai`, `gemini`) to Bot implementations [bridge/bridge.py:142](). |
| **Config Management** | `config.py` | Manages global settings, model selection, and provider keys [config.py:16-110](). |
| **System Startup** | `app.py` | Orchestrates the launch of multiple channels and the plugin manager [app.py:65-129](). |

**Sources:** [channel/channel_factory.py:8-13](), [channel/chat_channel.py:39-41](), [bridge/bridge.py:150-151](), [config.py:16-110](), [app.py:65-129]()

---

# Page: Message Pipeline

# Message Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [channel/channel_factory.py](channel/channel_factory.py)
- [channel/chat_channel.py](channel/chat_channel.py)
- [channel/chat_message.py](channel/chat_message.py)
- [common/dequeue.py](common/dequeue.py)
- [docs/channels/index.mdx](docs/channels/index.mdx)
- [docs/ja/channels/index.mdx](docs/ja/channels/index.mdx)

</details>



The **Message Pipeline** is the core concurrency and processing engine of CowAgent. It is primarily implemented in the `ChatChannel` class [channel/chat_channel.py:25](), which serves as the base for all specific communication channels such as WeChat, Feishu, and DingTalk. The pipeline manages how raw messages are ingested, queued by session to maintain conversation order, processed through a multi-stage logic flow, and finally dispatched back to the user.

## Concurrency Model: Produce and Consume

CowAgent uses a producer-consumer pattern to decouple message reception from heavy LLM processing. Each channel instance maintains its own internal state to ensure that messages from different platforms do not interfere with one another [channel/chat_channel.py:31-38]().

### The Produce Phase
When a specific channel implementation (e.g., `WeixinChannel` [channel/weixin/weixin_channel.py]()) receives a message from its platform, it calls `ChatChannel.produce()`. This function:
1.  Wraps the raw message into a `Context` object using `_compose_context()` [channel/chat_channel.py:204-205]().
2.  Identifies the `session_id` (usually the user ID or group ID) [channel/chat_channel.py:92, 95]().
3.  Places the context into a session-specific `Dequeue` [channel/chat_channel.py:211-215]().

### The Consume Phase
Upon initialization, `ChatChannel` starts a background daemon thread running the `consume()` method [channel/chat_channel.py:39-41]().
1.  **Queue Management**: It iterates through `self.sessions`, which maps `session_id` to a `Dequeue` (a thread-safe double-ended queue providing `putleft` capabilities) [channel/chat_channel.py:218-225](), [common/dequeue.py:6-7]().
2.  **Session Locking**: To prevent out-of-order replies in a single conversation, it uses a `BoundedSemaphore` (with a value of 1) per session. This ensures that only one message per session is being processed by the LLM at any given time [channel/chat_channel.py:228-232]().
3.  **Thread Pool Execution**: Once a message is pulled and the semaphore acquired, the actual handling is dispatched to the `handler_pool`, a `ThreadPoolExecutor` with a default of 8 workers [channel/chat_channel.py:21, 235-240]().

### Concurrency Data Flow
The following diagram illustrates the flow from a platform event to the execution pool.

**Message Ingestion and Queuing Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (External)"
        User["User/Group Message"]
    end

    subgraph "Code Entity Space (Internal)"
        subgraph "ChatChannel (Producer Thread)"
            Platform["Channel Implementation<br/>(e.g., WeixinChannel)"]
            Compose["_compose_context()"]
            Produce["produce()"]
        end

        subgraph "Session Management"
            SessionMap["self.sessions: Dict[str, Dequeue]"]
            Semaphores["self.lock: threading.Lock"]
        end

        subgraph "ChatChannel (Consumer Thread)"
            ConsumeLoop["consume() loop"]
            SemaAcquire["BoundedSemaphore.acquire()"]
        end

        Pool["handler_pool: ThreadPoolExecutor"]
    end

    User --> Platform
    Platform --> Compose
    Compose --> Produce
    Produce --> SessionMap
    ConsumeLoop --> SessionMap
    ConsumeLoop --> SemaAcquire
    SemaAcquire --> Pool
```
Sources: [channel/chat_channel.py:20-41](), [channel/chat_channel.py:201-240](), [common/dequeue.py:6-34]()

---

## The Three-Phase _handle Pipeline

The core logic of message processing resides in `ChatChannel._handle()` [channel/chat_channel.py:246](). This pipeline is divided into three distinct phases: **Generate**, **Decorate**, and **Send**.

### 1. Generate Phase
In this phase, the system determines what the response should be.
-   **Plugin Hook**: It first emits the `ON_HANDLE_CONTEXT` event. Plugins can intercept this to provide a `Reply` directly or modify the `Context` [channel/chat_channel.py:253-258]().
-   **Bridge Routing**: If no plugin provides a reply, the `Bridge` is called via `bridge.fetch_reply_content(context)` to fetch a response from the configured `Bot` (e.g., ChatGPT, Claude) [channel/chat_channel.py:263-265]().

### 2. Decorate Phase
Once a `Reply` object is generated, it undergoes transformation.
-   **Plugin Hook**: The `ON_DECORATE_REPLY` event is emitted [channel/chat_channel.py:274-278]().
-   **Media Extraction**: If the reply contains text, the system checks for media triggers (like "Create Image"). If a match is found, the reply type is changed from `TEXT` to `IMAGE_CREATE` [channel/chat_channel.py:284-295]().
-   **Voice Conversion**: If the user sent a voice message and `voice_reply_voice` is enabled, the text response is converted to audio via the `Bridge` [channel/chat_channel.py:302-315]().

### 3. Send Phase
The final response is dispatched back to the user.
-   **Plugin Hook**: The `ON_SEND_REPLY` event is emitted [channel/chat_channel.py:321-325]().
-   **Channel Dispatch**: The `ChatChannel.send()` method (implemented by subclasses) is called to perform the actual network I/O to the platform [channel/chat_channel.py:328-330]().

**Pipeline Phase Association**
| Phase | Key Code Entity | Purpose |
| :--- | :--- | :--- |
| **Generate** | `Bridge.fetch_reply_content()` | Interaction with LLMs or Plugins to get content. |
| **Decorate** | `ChatChannel._decorate_reply()` | Formatting, voice synthesis, and media trigger detection. |
| **Send** | `Channel.send()` | Final delivery to the specific platform (WeChat, etc.). |

Sources: [channel/chat_channel.py:246-335](), [bridge/context.py:6-20]()

---

## Media Extraction and Context Composition

Before entering the pipeline, raw data must be structured into a `Context` [channel/chat_channel.py:44]().

### Context Composition
The system maps different message types (TEXT, VOICE, IMAGE) into a unified `Context` [channel/chat_channel.py:44-46]().
-   **Group Logic**: It checks `group_name_white_list` and handles "At" triggers [channel/chat_channel.py:64-72](). It determines if a group should share a single session based on `group_shared_session` [channel/chat_channel.py:74-77]().
-   **Media Handling**: For non-text messages, it triggers `ChatMessage.prepare()`, which often involves downloading files or images from the platform's servers [channel/chat_message.py:65-69]().

### Media Extraction Logic
During decoration, CowAgent can dynamically switch reply types based on content.
-   **Image Creation**: If a text reply starts with prefixes like "Create Image" (configured in `image_create_prefix`), the pipeline converts the `Reply` to `IMAGE_CREATE` [channel/chat_channel.py:284-290]().
-   **Voice-to-Text**: If the input is `VOICE`, it is converted to `TEXT` before the Generate phase using the configured STT engine [channel/chat_channel.py:159-165]().

Sources: [channel/chat_channel.py:44-102](), [channel/chat_channel.py:284-315](), [channel/chat_message.py:36-69]()

---

## Error Handling and Retry Logic

The pipeline includes built-in resilience for LLM failures and network issues.

1.  **Retry Mechanism**: The `_handle` logic is wrapped in a loop. If a `Bot` or `Plugin` execution fails, the system waits for a configured `retry_delay` and attempts the Generate phase again [channel/chat_channel.py:246-250]().
2.  **Future Management**: Each message processing task is tracked in `self.futures` [channel/chat_channel.py:36](). If a task is cancelled or times out, the `BoundedSemaphore` is released in a `finally` block to ensure the session queue doesn't dead-lock [channel/chat_channel.py:235-244]().
3.  **Exception Catching**: Errors during `_handle` are caught, logged, and (if retries are exhausted) can trigger a default error reply to the user [channel/chat_channel.py:331-335]().

**The Execution Flow (Bridge to Code)**
```mermaid
sequenceDiagram
    participant C as ChatChannel
    participant S as BoundedSemaphore
    participant P as PluginManager
    participant B as Bridge
    participant CH as PlatformChannel

    C->>S: acquire() [Session Lock]
    C->>P: emit_event(ON_HANDLE_CONTEXT)
    Note over C,P: Generate Phase
    P-->>C: EventAction (CONTINUE/BREAK)
    C->>B: fetch_reply_content(context)
    B-->>C: Reply Object
    Note over C,B: Decorate Phase
    C->>P: emit_event(ON_DECORATE_REPLY)
    C->>C: _decorate_reply(context, reply)
    Note over C,CH: Send Phase
    C->>P: emit_event(ON_SEND_REPLY)
    C->>CH: send(reply, context)
    C->>S: release()
```
Sources: [channel/chat_channel.py:228-244](), [channel/chat_channel.py:246-335](), [app.py:137-160]()

---

# Page: Bridge and Bot Factory

# Bridge and Bot Factory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/chat/__init__.py](agent/chat/__init__.py)
- [bridge/agent_event_handler.py](bridge/agent_event_handler.py)
- [bridge/bridge.py](bridge/bridge.py)
- [common/const.py](common/const.py)
- [config-template.json](config-template.json)
- [config.py](config.py)
- [models/bot_factory.py](models/bot_factory.py)

</details>



The **Bridge** and **Bot Factory** form the central routing and instantiation layer of CowAgent. This subsystem is responsible for decoupling communication channels (WeChat, Feishu, Web Console, etc.) from the specific AI models (LLMs, Voice, Translation) that process requests. It implements a singleton pattern to manage bot lifecycles and provides a unified interface for the rest of the system to fetch replies.

## Bridge Singleton

The `Bridge` class, defined in `bridge/bridge.py`, acts as the primary dispatcher. It maintains a mapping of task types (`chat`, `voice_to_text`, `text_to_voice`, `translate`) to specific provider implementations based on the system configuration [bridge/bridge.py:12-22]().

### Bot Type Detection Logic

When initialized, the `Bridge` determines which `bot_type` to use for chat requests. This logic follows a hierarchical priority:

1.  **Explicit Configuration**: If `bot_type` is defined in `config.json`, it is used directly [bridge/bridge.py:24-26]().
2.  **Model-Based Inference**: If no `bot_type` is provided, the Bridge inspects the `model` string (defaulting to `const.GPT_41_MINI`) to infer the provider [bridge/bridge.py:28-76]().
    *   Models starting with `qwen`, `qwq`, or `qvq` map to `const.QWEN_DASHSCOPE` [bridge/bridge.py:44-47]().
    *   Models starting with `gemini` map to `const.GEMINI` [bridge/bridge.py:48-49]().
    *   Models starting with `glm` map to `const.ZHIPU_AI` [bridge/bridge.py:50-51]().
    *   Models starting with `claude` map to `const.CLAUDEAPI` [bridge/bridge.py:52-53]().
    *   Models starting with `kimi` or `moonshot` map to `const.MOONSHOT` [bridge/bridge.py:55-58]().
    *   Models starting with `deepseek` map to `const.DEEPSEEK` [bridge/bridge.py:63-64]().
    *   Models starting with `mimo-` map to `const.MIMO` [bridge/bridge.py:67-68]().
    *   Models starting with `ernie` or explicitly named `qianfan` map to `const.QIANFAN` [bridge/bridge.py:70-73]().
3.  **Special Flags**: Flags like `use_azure_chatgpt` override standard mapping to use `const.CHATGPTONAZURE` [bridge/bridge.py:38-39]().
4.  **LinkAI Integration**: If `use_linkai` is enabled with an API key, the Bridge overrides chat, voice-to-text, and text-to-voice providers to use the `linkai` bot type [bridge/bridge.py:82-87]().

### Data Flow: Message Routing
The following diagram illustrates how a request from a Channel is routed through the Bridge to a specific Bot implementation.

**Bridge Routing and Bot Entity Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message (Text/Voice)"]
    end

    subgraph "Code Entity Space: Bridge Layer"
        ChatChannel["ChatChannel._handle()"] -- "calls" --> BridgeInstance["Bridge.fetch_reply_content()"]
        BridgeInstance -- "lookups" --> BTypeMap["Bridge.btype {dict}"]
        BridgeInstance -- "requests" --> BotFact["models.bot_factory.create_bot()"]
    end

    subgraph "Code Entity Space: Models Layer"
        BotFact -- "instantiates" --> SpecificBot["models.bot.Bot (Interface)"]
        SpecificBot -.-> ChatGPTBot["models.chatgpt.chat_gpt_bot.ChatGPTBot"]
        SpecificBot -.-> DeepSeekBot["models.deepseek.deepseek_bot.DeepSeekBot"]
        SpecificBot -.-> LinkAIBot["models.linkai.link_ai_bot.LinkAIBot"]
        SpecificBot -.-> ZHIPUAIBot["models.zhipuai.zhipuai_bot.ZHIPUAIBot"]
    end

    UserMsg --> ChatChannel
    BTypeMap -.-> |"chat: openai"| BotFact
```
**Sources:** [bridge/bridge.py:12-89](), [models/bot_factory.py:7-84](), [config.py:16-36]().

## Bot Factory Pattern

The `BotFactory` (implemented as `create_bot` in `models/bot_factory.py`) is a creational pattern used to instantiate the appropriate LLM handler. It serves as the gateway to the `models/` directory.

### Supported Bot Types
The `create_bot` function maps constants from `common/const.py` to specific class implementations:

| Constant | Implementation Class | File Path |
| :--- | :--- | :--- |
| `OPENAI` / `CHATGPT` / `CUSTOM` | `ChatGPTBot` | `models/chatgpt/chat_gpt_bot.py` |
| `OPEN_AI` | `OpenAIBot` | `models/openai/open_ai_bot.py` |
| `DEEPSEEK` | `DeepSeekBot` | `models/deepseek/deepseek_bot.py` |
| `ZHIPU_AI` | `ZHIPUAIBot` | `models/zhipuai/zhipuai_bot.py` |
| `LINKAI` | `LinkAIBot` | `models/linkai/link_ai_bot.py` |
| `CLAUDEAPI` | `ClaudeAPIBot` | `models/claudeapi/claude_api_bot.py` |
| `QWEN_DASHSCOPE` | `DashscopeBot` | `models/dashscope/dashscope_bot.py` |
| `MIMO` | `MimoBot` | `models/mimo/mimo_bot.py` |
| `DOUBAO` | `DoubaoBot` | `models/doubao/doubao_bot.py` |

**Sources:** [models/bot_factory.py:13-83](), [common/const.py:2-20]().

## Multi-Modal Factories

Beyond chat, the Bridge coordinates specialized factories to handle audio and translation.

*   **VoiceFactory**: Managed via `create_voice` [bridge/bridge.py:9](). It creates instances for `voice_to_text` (STT) and `text_to_voice` (TTS) [bridge/bridge.py:137-140]().
*   **TranslateFactory**: Managed via `create_translator` [bridge/bridge.py:8](). It routes translation requests to providers defined in configuration [bridge/bridge.py:143-144]().

### Implementation Lifecycle
The Bridge uses a lazy-loading mechanism. When `get_bot(typename)` is called, it checks the `self.bots` cache. If the bot instance is missing, it invokes the corresponding factory and caches the result for future use [bridge/bridge.py:134-145]().

**Bot Instantiation Sequence**
```mermaid
sequenceDiagram
    participant C as ChatChannel
    participant B as Bridge (Singleton)
    participant F as BotFactory
    participant M as ChatGPTBot

    C->>B: fetch_reply_content(query, context)
    B->>B: get_bot("chat")
    alt Bot not in self.bots
        B->>F: create_bot(self.btype["chat"])
        F->>M: __init__()
        M-->>F: bot_instance
        F-->>B: bot_instance
        B->>B: Store in self.bots["chat"]
    end
    B->>M: reply(query, context)
    M-->>B: Reply object
    B-->>C: Reply object
```
**Sources:** [bridge/bridge.py:134-151](), [models/bot_factory.py:7-12]().

## Agent Event Handling

When operating in Agent Mode, CowAgent uses the `AgentEventHandler` to process intermediate steps (thinking process and tool calls). This handler manages how "thinking" messages are sent back to the channel, including specific logic for WeChat (`WEIXIN`) to avoid exceeding message quotas by merging intermediate outputs [bridge/agent_event_handler.py:8-33]().

The handler intercepts events such as `turn_start`, `message_update`, and `tool_execution_start` [bridge/agent_event_handler.py:35-52](). For WeChat, it caps instant thinking messages at `WEIXIN_THINKING_INSTANT_MAX` (default 7) before buffering and merging subsequent thoughts [bridge/agent_event_handler.py:9-104]().

**Sources:** [bridge/agent_event_handler.py:12-123]().

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bridge/context.py](bridge/context.py)
- [common/expired_dict.py](common/expired_dict.py)
- [plugins/README.md](plugins/README.md)
- [plugins/__init__.py](plugins/__init__.py)
- [plugins/banwords/banwords.py](plugins/banwords/banwords.py)
- [plugins/dungeon/README.md](plugins/dungeon/README.md)
- [plugins/dungeon/dungeon.py](plugins/dungeon/dungeon.py)
- [plugins/event.py](plugins/event.py)
- [plugins/finish/finish.py](plugins/finish/finish.py)
- [plugins/godcmd/README.md](plugins/godcmd/README.md)
- [plugins/godcmd/godcmd.py](plugins/godcmd/godcmd.py)
- [plugins/hello/hello.py](plugins/hello/hello.py)
- [plugins/plugin.py](plugins/plugin.py)
- [plugins/plugin_manager.py](plugins/plugin_manager.py)
- [plugins/role/README.md](plugins/role/README.md)
- [plugins/role/role.py](plugins/role/role.py)
- [plugins/role/roles.json](plugins/role/roles.json)

</details>



The CowAgent plugin system allows for extending the bot's functionality without modifying the core codebase. It operates on an event-driven architecture where plugins can intercept, modify, or terminate the message processing pipeline [plugins/README.md:42-51]().

## Core Architecture

The system is centered around the `PluginManager` singleton, which handles the lifecycle of plugins, from scanning and dynamic loading to event dispatching.

### Plugin Registration and Lifecycle
Plugins are defined as classes inheriting from the `Plugin` base class [plugins/plugin.py:7-9](). They are registered using the `@plugins.register` decorator [plugins/plugin_manager.py:46-64](). This decorator populates metadata such as `name`, `desire_priority`, `desc`, `author`, and `version` [plugins/plugin_manager.py:48-58]().

**Data Flow: Plugin Loading**
1. **Scanning**: `PluginManager.scan_plugins()` iterates through the directory returned by `_plugins_resource_dir()` (typically `./plugins`), looking for folders containing an `__init__.py` [plugins/plugin_manager.py:114-123]().
2. **Dynamic Import**: Modules are loaded using `importlib.import_module`. If a plugin is already loaded, `importlib.reload` is used for dynamic updates [plugins/plugin_manager.py:128-137]().
3. **Configuration Sync**: The manager compares scanned plugins against `plugins.json`. New plugins are added to the config, and existing ones have their `enabled` status and `priority` updated from the persistent file [plugins/plugin_manager.py:142-161]().

### Priority Ordering
Plugins are stored in a `SortedDict` and ordered by their `priority` in descending order [plugins/plugin_manager.py:39](). This allows administrative plugins like `Godcmd` (priority 999) to intercept commands before they reach standard logic [plugins/godcmd/godcmd.py:175-183]().

**Sources:** [plugins/plugin_manager.py:36-64](), [plugins/plugin_manager.py:114-161](), [plugins/plugin.py:7-9](), [plugins/godcmd/godcmd.py:175-183]().

---

## Event System

The interaction between the core system and plugins is mediated by `Event`, `EventContext`, and `EventAction`.

### Event Types
The pipeline triggers events defined in the `Event` enum [plugins/event.py:6-25]():
- `ON_RECEIVE_MESSAGE`: Triggered when a message is first received by the channel [plugins/event.py:7-10]().
- `ON_HANDLE_CONTEXT`: Triggered after receiving a message but before generating a reply. Used for command parsing (e.g., `Godcmd`) or input filtering (e.g., `Banwords`) [plugins/godcmd/godcmd.py:214-222](), [plugins/banwords/banwords.py:60-65]().
- `ON_DECORATE_REPLY`: Triggered after a reply is generated. Used for post-processing or adding prefixes [plugins/banwords/banwords.py:82-85]().
- `ON_SEND_REPLY`: Triggered just before the reply is sent to the channel [plugins/event.py:22-25]().

### Event Control Flow
Each handler must set the `action` property of the `EventContext` to dictate the next steps in the pipeline [plugins/event.py:30-35]():

| Action | Description |
| :--- | :--- |
| `CONTINUE` | Continue to the next plugin or the default core logic [plugins/event.py:31](). |
| `BREAK` | Stop plugin processing; proceed directly to default core logic [plugins/event.py:32](). |
| `BREAK_PASS` | Stop plugin processing and skip default core logic entirely [plugins/event.py:33](). |

### Event Logic Diagram
The following diagram bridges the abstract "Event Space" to the concrete code entities involved in the message pipeline.

**Message Pipeline Event Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User sends a Message"]
        BotReply["Bot sends a Reply"]
    end

    subgraph "Code Entity Space (plugins/event.py)"
        EC["EventContext Object"]
        EA["EventAction Enum"]
        E_Type["Event Enum"]
    end

    subgraph "Execution Flow"
        Step1["1. Received Message"] --> E1["ON_HANDLE_CONTEXT"]
        E1 -- "Action: CONTINUE" --> Step2["2. Generate Reply (Bot.build_reply)"]
        E1 -- "Action: BREAK_PASS" --> Step4["4. Send Reply (Channel.send)"]
        
        Step2 --> E2["ON_DECORATE_REPLY"]
        E2 -- "Action: CONTINUE" --> Step3["3. Decorate Reply"]
        
        Step3 --> E3["ON_SEND_REPLY"]
        E3 -- "Action: CONTINUE" --> Step4
    end

    UserMsg --> Step1
    Step4 --> BotReply
    
    E1 -.-> EC
    E2 -.-> EC
    E3 -.-> EC
    EC -.-> EA
    EC -.-> E_Type
```
**Sources:** [plugins/README.md:44-51](), [plugins/event.py:6-41](), [plugins/README.md:230-235]().

---

## Plugin Management

### Configuration Management
Plugins can maintain their own configuration in two ways:
1. **Local Config**: A `config.json` inside the specific plugin directory [plugins/plugin.py:20-23]().
2. **Unified Config**: A global `./plugins/config.json` that overrides local settings, facilitating Docker deployments [plugins/plugin_manager.py:93-112]().

The `Plugin.load_config()` method automatically prioritizes the unified configuration via `pconf(self.name)` before falling back to local files [plugins/plugin.py:11-27]().

### Administrative Control via Godcmd
The `Godcmd` plugin provides an administrative interface for managing plugins at runtime via chat commands [plugins/godcmd/godcmd.py:70-134]().

- **Installation**: `#installp <repo_url>` allows installing plugins from remote Git repositories [plugins/godcmd/godcmd.py:115-119]().
- **Plugin Control**: Commands like `#enablep`, `#disablep`, and `#reloadp` allow managing plugin states without restarting the process [plugins/godcmd/godcmd.py:100-114]().
- **Scanning**: `#scanp` triggers `PluginManager.scan_plugins()` to detect and load new plugin directories [plugins/godcmd/godcmd.py:87-90]().

**Plugin Management Entity Mapping**
```mermaid
graph LR
    subgraph "User Interface (Chat)"
        Cmd["#installp https://github.com/user/plugin.git"]
        Scan["#scanp"]
    end

    subgraph "Plugin Logic (plugins/godcmd/godcmd.py)"
        God["Godcmd.on_handle_context"]
    end

    subgraph "Core Management (plugins/plugin_manager.py)"
        PM_Scan["PluginManager.scan_plugins"]
        PM_Save["PluginManager.save_config"]
        PM_Register["PluginManager.register"]
    end

    subgraph "Persistence"
        P_JSON["plugins/plugins.json"]
        C_JSON["plugins/config.json"]
    end

    Cmd --> God
    Scan --> God
    God --> PM_Scan
    PM_Scan --> PM_Register
    PM_Scan --> PM_Save
    PM_Save --> P_JSON
    PM_Register -.-> C_JSON
```

**Sources:** [plugins/plugin_manager.py:66-90](), [plugins/plugin.py:11-27](), [plugins/godcmd/godcmd.py:70-134](), [plugins/plugin_manager.py:114-161]().

---

## Implementation Examples

### Hello Plugin
The `Hello` plugin demonstrates how to use `ON_HANDLE_CONTEXT` to intercept messages and return immediate replies or modify context types [plugins/hello/hello.py:23-45]().
- **Context Modification**: It can change the `ContextType` from `JOIN_GROUP` to `TEXT` and inject a welcome prompt [plugins/hello/hello.py:66-67]().
- **Immediate Reply**: By setting `e_context["reply"]` and using `EventAction.BREAK_PASS`, it skips the LLM generation entirely for fixed strings like "Hello" [plugins/hello/hello.py:99-100]().

### Role Plugin
The `Role` plugin uses the `ON_HANDLE_CONTEXT` event to inject a `system_prompt` into the session before the LLM is called [plugins/role/role.py:127-140]().
- **Session Management**: It uses a `RolePlay` helper class to call `bot.sessions.build_session` with a custom `system_prompt` [plugins/role/role.py:16-22]().
- **Fuzzy Matching**: It implements `get_role()` using `difflib.SequenceMatcher` to find the closest matching role name from `roles.json` [plugins/role/role.py:106-125]().

**Sources:** [plugins/hello/hello.py:45-114](), [plugins/role/role.py:16-140](), [bridge/context.py:6-20]().

---

# Page: Context and Reply Objects

# Context and Reply Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bridge/context.py](bridge/context.py)
- [bridge/reply.py](bridge/reply.py)
- [channel/chat_message.py](channel/chat_message.py)
- [plugins/dungeon/dungeon.py](plugins/dungeon/dungeon.py)
- [plugins/finish/finish.py](plugins/finish/finish.py)
- [plugins/godcmd/godcmd.py](plugins/godcmd/godcmd.py)
- [plugins/hello/hello.py](plugins/hello/hello.py)
- [plugins/plugin_manager.py](plugins/plugin_manager.py)
- [plugins/role/role.py](plugins/role/role.py)
- [plugins/role/roles.json](plugins/role/roles.json)

</details>



This page provides a technical reference for the core data structures used to represent messages and state within CowAgent. The system uses a unified messaging model to abstract away platform-specific details (WeChat, Feishu, DingTalk, Web, etc.) into internal `Context` and `Reply` objects.

## 1. ChatMessage: Platform Abstraction

The `ChatMessage` class serves as the initial entry point for data entering the system. Each channel implementation (e.g., `WechatChannel`, `TerminalChannel`, `WebChannel`) is responsible for mapping its native message format into a `ChatMessage` instance [channel/chat_message.py:36-60]().

### Key Attributes
| Attribute | Description |
| :--- | :--- |
| `ctype` | The `ContextType` of the message (TEXT, VOICE, etc.) [channel/chat_message.py:40](). |
| `content` | String content for text, or the local file path for media [channel/chat_message.py:41](). |
| `from_user_id` | Unique identifier for the sender [channel/chat_message.py:43](). |
| `other_user_id` | The conversation ID (receiver ID if sending, sender ID if receiving, or Room ID) [channel/chat_message.py:47-48](). |
| `is_group` | Boolean flag indicating if the message originated in a group chat [channel/chat_message.py:52](). |
| `actual_user_id` | In group chats, the ID of the specific member who sent the message [channel/chat_message.py:54](). |
| `is_at` | Boolean indicating if the bot was explicitly mentioned/@at [channel/chat_message.py:53](). |

### Lazy Loading with `prepare()`
For media messages (images, voice), channels often provide a `_prepare_fn` [channel/chat_message.py:58](). This allows the system to delay expensive operations, like downloading a file from a remote server or performing OCR/ASR, until the message is actually needed for processing. Calling `prepare()` executes this function once and sets `_prepared` to true [channel/chat_message.py:65-69]().

**Sources:** [channel/chat_message.py:1-87]()

---

## 2. Context Object

The `Context` object is the primary container for a request as it moves through the `Bridge` and the Plugin system. It encapsulates the message type, the content, and a `kwargs` dictionary for extensible metadata.

### Context Mapping Diagram
The following diagram illustrates how a `ChatMessage` is wrapped into a `Context` and how its attributes are accessed.

"Natural Language to Code Entity Space: Context Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message (Text/Voice/Image)"]
        Meta["Session Metadata (Group ID, At-User)"]
    end

    subgraph "Code Entity Space"
        CM["ChatMessage (channel/chat_message.py)"]
        CX["Context (bridge/context.py)"]
        CT["ContextType (bridge/context.py)"]
        
        CM -- "mapped to" --> CX
        UserMsg -- "defines" --> CT
        Meta -- "stored in" --> CX_KW["Context.kwargs"]
    end

    CX -- "has a" --> CT
    CX -- "contains" --> CM
    CX -- "overloads" --> GetItem["__getitem__ / get"]
```
**Sources:** [bridge/context.py:26-30](), [channel/chat_message.py:36-60]()

### Implementation Details
The `Context` class overloads dictionary-like access (`__getitem__`, `__setitem__`) to provide a unified interface for both its explicit properties and the underlying `kwargs` [bridge/context.py:40-61]().

*   **`ContextType` Enum**: Defines the nature of the interaction.
    *   **Media Types**: `TEXT` (1), `VOICE` (2), `IMAGE` (3), `FILE` (4), `VIDEO` (5), `SHARING` (6) [bridge/context.py:7-12]().
    *   **Event Types**: `JOIN_GROUP` (20), `EXIT_GROUP` (23), `PATPAT` (21) (WeChat "nudge"), `ACCEPT_FRIEND` (19) [bridge/context.py:15-19]().
    *   **Internal Types**: `IMAGE_CREATE` (10) (triggered by keywords), `FUNCTION` (22) (for tool calling) [bridge/context.py:14-18]().

**Sources:** [bridge/context.py:1-71]()

---

## 3. Reply Object

The `Reply` object represents the system's response. It is generated by a `Bot` or a `Plugin` and sent back to the `Channel` for delivery.

### Reply Flow Diagram
"Code Entity Space: Reply Lifecycle"
```mermaid
graph LR
    subgraph "Generation"
        Bot["Bot.reply()"]
        Plugin["Plugin.on_handle_context()"]
    end

    subgraph "Data Structure"
        R["Reply (bridge/reply.py)"]
        RT["ReplyType (bridge/reply.py)"]
    end

    subgraph "Delivery"
        CH["Channel.send()"]
    end

    Bot -- "returns" --> R
    Plugin -- "sets e_context['reply']" --> R
    R -- "contains" --> RT
    R -- "passed to" --> CH
```
**Sources:** [bridge/reply.py:25-31](), [plugins/hello/hello.py:57-63](), [plugins/godcmd/godcmd.py:225-228]()

### ReplyType Reference
The `ReplyType` enum dictates how the `Channel` should render the response [bridge/reply.py:6-19]():

| Enum Member | Content Expectation |
| :--- | :--- |
| `TEXT` | Plain text string. |
| `VOICE` | Local path to an audio file. |
| `IMAGE` | Local path to an image file. |
| `IMAGE_URL` | A reachable URL for an image. |
| `VIDEO_URL` | A reachable URL for a video. |
| `FILE` | Local path to a file for transfer. |
| `CARD` | Contact card (supported by specific channels like ntchat). |
| `MINIAPP` | WeChat Mini-program share. |
| `INFO` / `ERROR` | Status messages (usually rendered as text). |

**Sources:** [bridge/reply.py:1-31]()

---

## 4. Practical Usage in Plugins

Plugins interact with these objects by intercepting the `EventContext`. They can modify the `Context` to change the behavior of the downstream LLM or set a `Reply` directly to bypass the LLM.

### Logic Flow in Godcmd
The `Godcmd` plugin uses `Context` to detect administrative commands. It checks if `context.type` is `ContextType.TEXT` before processing the content [plugins/godcmd/godcmd.py:215-216](). If a command is recognized (starting with `#`), it creates a `Reply` and sets `e_context.action = EventAction.BREAK_PASS` to stop the message from reaching the LLM [plugins/godcmd/godcmd.py:223-230]().

### Example: Hello Plugin Logic
The `Hello` plugin demonstrates several object manipulations:
1.  **Direct Reply**: If the user sends "Hello", the plugin creates a `Reply` with `ReplyType.TEXT` and sets `EventAction.BREAK_PASS` to stop further processing [plugins/hello/hello.py:91-100]().
2.  **Context Transformation**: If the user sends "End", the plugin changes the `ContextType` from `TEXT` to `IMAGE_CREATE` and updates the content to "The World", effectively tricking the system into generating an image via the image bot [plugins/hello/hello.py:109-113]().
3.  **Event Handling**: It converts event-based contexts like `JOIN_GROUP` or `PATPAT` into `TEXT` prompts for the LLM to generate a welcome or reactive message [plugins/hello/hello.py:55-71, 82-88]().

### Example: Role and Dungeon Plugins
*   **Role Plugin**: Uses the `session_id` from `Context.kwargs` to maintain specific `system_prompt` states for roleplay [plugins/role/role.py:139-143](). It wraps user input with specific templates (e.g., `wrapper: "我:\"%s\""`) before sending it to the LLM [plugins/role/role.py:31-32, plugins/role/roles.json:22]().
*   **Dungeon Plugin**: Similar to Role, it intercepts `ContextType.TEXT` and transforms the user's action into a structured prompt for a text-adventure game [plugins/dungeon/dungeon.py:27-41]().

**Sources:** [plugins/hello/hello.py:45-114](), [plugins/godcmd/godcmd.py:214-230](), [plugins/role/role.py:127-148](), [plugins/dungeon/dungeon.py:64-97]()

---

## 5. Plugin Metadata and Registration

Plugins are registered using the `@plugins.register` decorator, which attaches metadata to the plugin class [plugins/plugin_manager.py:46-64](). This metadata includes the name, priority, and description, which are later used by the `PluginManager` to order execution.

*   **Priority**: Higher values are executed first. `Godcmd` uses `999` to ensure it captures commands before other logic [plugins/godcmd/godcmd.py:177]().
*   **Help Text**: Plugins provide `get_help_text()` which is called by administrative tools to generate documentation for the user [plugins/hello/hello.py:115-117](), [plugins/godcmd/godcmd.py:161]().

**Sources:** [plugins/plugin_manager.py:46-64](), [plugins/godcmd/godcmd.py:175-183](), [plugins/hello/hello.py:12-20]()

---

# Page: Agent Mode

# Agent Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/chat/service.py](agent/chat/service.py)
- [agent/prompt/builder.py](agent/prompt/builder.py)
- [agent/prompt/workspace.py](agent/prompt/workspace.py)
- [agent/protocol/agent.py](agent/protocol/agent.py)
- [agent/protocol/agent_stream.py](agent/protocol/agent_stream.py)
- [bridge/agent_bridge.py](bridge/agent_bridge.py)
- [bridge/agent_initializer.py](bridge/agent_initializer.py)
- [channel/weixin/weixin_channel.py](channel/weixin/weixin_channel.py)
- [common/cloud_client.py](common/cloud_client.py)
- [common/log.py](common/log.py)
- [common/tmp_dir.py](common/tmp_dir.py)
- [desktop/src/renderer/src/pages/settings/CapabilityCard.tsx](desktop/src/renderer/src/pages/settings/CapabilityCard.tsx)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [skills/knowledge-wiki/SKILL.md](skills/knowledge-wiki/SKILL.md)
- [voice/dashscope/dashscope_voice.py](voice/dashscope/dashscope_voice.py)

</details>



Agent Mode is the core cognitive engine of CowAgent. Unlike standard Chat Mode, which performs simple request-response cycles, Agent Mode enables the system to act as an autonomous entity capable of task planning, tool invocation, and long-term memory management. It transforms the LLM from a passive talker into an active executor that can interact with the operating system, browse the web, and manage a structured knowledge base.

## Overview: Agent vs. Chat Mode

In **Chat Mode**, the bot primarily relies on the immediate conversation history and a static system prompt to generate replies. In **Agent Mode**, the system introduces a "Reasoning Loop" where the LLM can decide to use tools before finalizing a response.

| Feature | Chat Mode | Agent Mode |
| :--- | :--- | :--- |
| **Decision Making** | Single-step response | Multi-step Plan-Execute-Observe loop |
| **Capabilities** | Text generation, basic plugins | Filesystem, Shell, Browser, Memory, Skills |
| **Context** | Short-term session history | Hybrid Long-term Memory + Structured Knowledge |
| **Persistence** | Session-based | Workspace-based (`~/cow` directory) |

**Sources:** [agent/protocol/agent_stream.py:80-89](), [bridge/agent_initializer.py:41-50](), [docker/docker-compose.yml:44-48]()

---

## Core Components

The Agent system is integrated into the CowAgent bridge through several key classes that coordinate initialization, execution, and communication.

### 1. AgentBridge & AgentLLMModel
The `AgentBridge` acts as the glue between the legacy CowAgent infrastructure and the new Agent protocol [bridge/agent_bridge.py:1-13](). It uses `AgentLLMModel` to wrap various bot implementations (OpenAI, LinkAI, Claude, etc.) and provides them with tool-calling capabilities via `add_openai_compatible_support` [bridge/agent_bridge.py:21-33]().

### 2. AgentInitializer
Responsible for the lifecycle of an Agent session [bridge/agent_initializer.py:21-28](). It handles workspace setup, environment variable migration, tool loading, and the assembly of the final system prompt. It also restores conversation history from SQLite via `_restore_conversation_history`, filtering for text-only turns to save context [bridge/agent_initializer.py:129-142]().

### 3. AgentStreamExecutor
The execution engine that runs the multi-turn reasoning loop. It manages the flow of messages, handles tool call parsing via `_parse_tool_args` [agent/protocol/agent_stream.py:56-61](), and enforces safety limits like `max_turns` and cancellation checks [agent/protocol/agent_stream.py:139-147]().

### System Component Relationship
The following diagram illustrates how these entities interact to process a user request in Agent Mode.

**Agent Mode Entity Interaction**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Message"]
        Channel["channel.chat_channel.ChatChannel"]
    end

    subgraph "Code Entity Space"
        Bridge["bridge.bridge.Bridge"]
        ABridge["bridge.agent_bridge.AgentBridge"]
        Init["bridge.agent_initializer.AgentInitializer"]
        Executor["agent.protocol.agent_stream.AgentStreamExecutor"]
        Bot["models.bot.Bot (via AgentLLMModel)"]
        Tools["agent.tools.base_tool.BaseTool"]
        ChatSvc["agent.chat.service.ChatService"]
    end

    User --> Channel
    Channel --> Bridge
    Bridge --> ABridge
    ABridge --> Init
    Init -- "initialize_agent()" --> Executor
    ChatSvc -- "run()" --> Executor
    Executor -- "run_stream()" --> Bot
    Bot -- "Tool Call" --> Executor
    Executor -- "execute()" --> Tools
    Tools -- "ToolResult" --> Executor
    Executor -- "Final Reply" --> Channel
```
**Sources:** [bridge/agent_bridge.py:84-137](), [bridge/agent_initializer.py:41-127](), [agent/protocol/agent_stream.py:80-138](), [agent/chat/service.py:14-31]()

---

## Workspace Structure

The Agent operates within a dedicated directory (defaulting to `~/cow`), which serves as its "brain" and "filing cabinet" [bridge/agent_initializer.py:53-55](). This structure is initialized by `ensure_workspace` in `agent/prompt/workspace.py`.

```text
~/cow/
├── AGENT.md          # Core persona and self-awareness (defines the identity)
├── USER.md           # Information about the user (preferences, identity)
├── RULE.md           # Operational constraints and guidelines
├── MEMORY.md         # Frozen snapshot of long-term memory (truncated for context)
├── memory/           # Daily memory logs and SQLite conversation store
├── knowledge/        # Personal knowledge base (index.md + topic pages)
├── skills/           # Dynamically installed Python/DSL skills
└── websites/         # Artifacts generated by the Agent (HTML/JS)
```

**Sources:** [agent/prompt/workspace.py:34-107](), [agent/prompt/workspace.py:190-200](), [skills/knowledge-wiki/SKILL.md:11-25]()

---

## The Reasoning Loop (Plan-Execute-Observe)

The transition from user input to final output follows a structured internal loop managed by `AgentStreamExecutor.run_stream`.

**Reasoning Loop Workflow**
```mermaid
sequenceDiagram
    participant LLM as AgentLLMModel
    participant Exec as AgentStreamExecutor
    participant Tool as BaseTool
    participant Prompt as PromptBuilder

    Exec->>Prompt: build_agent_system_prompt()
    Exec->>LLM: Send System Prompt + History
    loop until Task Complete or Max Turns
        LLM-->>Exec: Thought + Tool Call (e.g., bash, read, write)
        Exec->>Tool: execute_tool()
        Tool-->>Exec: ToolResult (Observation)
        Exec->>LLM: Append Observation to Messages
    end
    LLM-->>Exec: Final Answer
    Exec->>Exec: _truncate_reasoning_for_storage()
```

**Sources:** [agent/protocol/agent_stream.py:80-89](), [agent/protocol/agent.py:106-137](), [agent/prompt/builder.py:78-117](), [agent/protocol/agent_stream.py:38-53]()

---

## Subsystem Details

Agent Mode is composed of several specialized subsystems. Follow the links below for technical deep dives:

### [Agent Execution Engine](#3.1)
Details the `AgentStreamExecutor.run_stream` logic, including the parsing of tool calls, handling of "Thinking" blocks, and the `_handle_cancelled` mechanism that synthesizes tool results to maintain LLM protocol integrity [agent/protocol/agent_stream.py:148-163]().

### [Prompt Builder and Workspace](#3.2)
Explains how `PromptBuilder.build_agent_system_prompt` assembles the system instructions in a specific order: Tools → Skills → Memory → Knowledge → Workspace → Identity → Runtime [agent/prompt/builder.py:93-117]().

### [Memory System](#3.3)
Covers the `MemoryManager` and its dual-pathway architecture, including daily memory logs and the `_restore_conversation_history` logic that avoids tool-call bloat in the context window [bridge/agent_initializer.py:129-142](), [agent/protocol/agent.py:51]().

### [Agent Tools](#3.4)
A reference for the built-in toolset including `bash`, `read`, `write`, `edit`, and `web_search` [agent/prompt/builder.py:185-206](). Explains the `BaseTool` interface and `ToolStage` (PRE_PROCESS vs POST_PROCESS) [agent/protocol/result.py:9-10]().

### [Skills System](#3.5)
Describes how the Agent can extend its own capabilities by installing or creating new "Skills" stored in the `skills/` directory, managed by `SkillManager` [agent/protocol/agent.py:61-75]().

### [Knowledge Base](#3.6)
Details the personal wiki system managed via the `knowledge-wiki` skill, allowing the agent to ingest, synthesize, and query structured Markdown files in the `knowledge/` directory [skills/knowledge-wiki/SKILL.md:1-7]().

### [Self-Evolution System](#3.7)
Covers the autonomous background improvement mechanism enabled by `SELF_EVOLUTION_ENABLED` [docker/docker-compose.yml:48](), which uses an `extra_system_suffix` to guide the agent in self-review [agent/protocol/agent.py:55-59]().

**Sources:** [agent/prompt/builder.py:78-154](), [agent/protocol/agent_stream.py:80-138](), [bridge/agent_initializer.py:41-127](), [agent/chat/service.py:65-113]()

---

# Page: Agent Execution Engine

# Agent Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/prompt/builder.py](agent/prompt/builder.py)
- [agent/prompt/workspace.py](agent/prompt/workspace.py)
- [agent/protocol/agent.py](agent/protocol/agent.py)
- [agent/protocol/agent_stream.py](agent/protocol/agent_stream.py)
- [agent/protocol/message_utils.py](agent/protocol/message_utils.py)
- [bridge/agent_bridge.py](bridge/agent_bridge.py)
- [bridge/agent_initializer.py](bridge/agent_initializer.py)
- [skills/knowledge-wiki/SKILL.md](skills/knowledge-wiki/SKILL.md)

</details>



The **Agent Execution Engine** is the core runtime responsible for the multi-turn reasoning loop in Agent Mode. It manages the interaction between the Large Language Model (LLM) and the available toolset, handling streaming responses, tool execution, state persistence, and error recovery.

The primary implementation resides in the `AgentStreamExecutor` class [agent/protocol/agent_stream.py:80](), which coordinates the **Plan-Execute-Observe** loop.

## The Execution Loop (run_stream)

The `run_stream` method implements a stateful loop that continues until the LLM provides a final answer, the user cancels, or the agent reaches a configured turn limit.

### Workflow Stages
1.  **LLM Generation**: The executor calls the model (via `AgentLLMModel.call`) with the current message history and available tool definitions [bridge/agent_bridge.py:139-142]().
2.  **Streaming & Event Emission**: As the LLM generates tokens, the executor emits events (e.g., `message_update`, `reasoning_update`) via the `on_event` callback [agent/protocol/agent_stream.py:98]().
3.  **Tool Call Parsing**: If the LLM output contains tool calls, the executor parses arguments using `_parse_tool_args`, which includes `json_repair` logic for malformed output [agent/protocol/agent_stream.py:56-78]().
4.  **Tool Execution**: The engine executes requested tools sequentially, capturing their output as a `ToolResult` [agent/protocol/agent_stream.py:13]().
5.  **Observation Injection**: Tool results are appended to the message history as `tool_result` blocks, and the loop repeats.

### Code Entity Space: Execution Flow
The following diagram maps the logical execution stages to the specific code entities involved in the streaming lifecycle.

**Execution Lifecycle Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Input"]
        FinalResponse["Final Answer"]
    end

    subgraph "Code Entity Space"
        ASE["AgentStreamExecutor.run_stream"]
        ALM["AgentLLMModel.call"]
        AEH["AgentEventHandler.on_event"]
        BT["BaseTool.run"]
    end

    UserQuery --> ASE
    ASE --> ALM
    ALM --> ASE
    ASE --> AEH
    ASE --> BT
    BT --> ASE
    ASE --> FinalResponse
```
Sources: [agent/protocol/agent_stream.py:80-128](), [bridge/agent_bridge.py:139-170](), [agent/protocol/agent.py:13-18]()

---

## Tool Call Handling and Protection

The engine includes several safeguards to prevent infinite loops, excessive costs, and execution failures.

### Consecutive Failure Protection
To prevent the agent from repeatedly calling a failing tool with the same arguments, the `AgentStreamExecutor` tracks a `tool_failure_history` [agent/protocol/agent_stream.py:134]().

| Protection Level | Threshold | Action |
| :--- | :--- | :--- |
| **Same Args Limit** | 5 consecutive calls | Prevents the LLM from retrying the exact same failed tool/args pair [agent/protocol/agent_stream.py:134](). |
| **Max Turns** | 50 turns | Enforces a hard limit on the reasoning loop to prevent runaway costs [agent/protocol/agent_stream.py:97](). |
| **JSON Repair** | On failure | Uses `json_repair` to fix unescaped quotes or truncated JSON from the LLM [agent/protocol/agent_stream.py:69-77](). |

### Cancellation Handling
The engine supports graceful shutdown via `cancel_event` [agent/protocol/agent_stream.py:115](). When a user cancels:
1.  `_check_cancelled` raises an `AgentCancelledError` [agent/protocol/agent_stream.py:139-147]().
2.  `_handle_cancelled` synthesizes missing `tool_result` blocks to ensure the conversation history remains valid for future turns [agent/protocol/agent_stream.py:148-163]().

Sources: [agent/protocol/agent_stream.py:56-78](), [agent/protocol/agent_stream.py:134-163]()

---

## Context Management and Recovery

As conversations grow, the token count may exceed the LLM's context window. The engine implements specific recovery and persistence strategies.

### Context Overflow and Sanitization
*   **Max Context Turns**: The engine uses `max_context_turns` (default 30) to prune history [agent/protocol/agent_stream.py:100]().
*   **Claude Adjacency Repair**: Anthropic models require strict `assistant (tool_use)` -> `user (tool_result)` ordering. `sanitize_claude_messages` fixes broken histories in-place [agent/protocol/message_utils.py:127-140]().
*   **Text-Only Compression**: To save tokens, `compress_turn_to_text_only` can strip intermediate tool results, keeping only the final answer [agent/protocol/message_utils.py:12]().

### Persistence and Restoration
The `AgentInitializer` restores conversation history from the `ConversationStore` (SQLite) [bridge/agent_initializer.py:129-142]().
*   **Reasoning Truncation**: Reasoning/thinking content is truncated to 4KB (head + tail) via `_truncate_reasoning_for_storage` to prevent database bloat while preserving the start and end of the thought chain [agent/protocol/agent_stream.py:38-53]().
*   **Filtering**: `_filter_text_only_messages` extracts clean user/assistant pairs, stripping tool execution details to keep the restored context window lean [bridge/agent_initializer.py:178-190]().

**Data Flow: Persistence to Execution**
```mermaid
graph LR
    subgraph "Persistence"
        CS["ConversationStore (SQLite)"]
        AI["AgentInitializer._restore_conversation_history"]
    end

    subgraph "Sanitization"
        MU["message_utils.sanitize_claude_messages"]
        TR["_truncate_reasoning_for_storage"]
    end

    subgraph "Execution"
        ASE["AgentStreamExecutor"]
        ML["self.messages"]
    end

    CS --> AI
    AI --> MU
    MU --> TR
    TR --> ML
    ML --> ASE
```
Sources: [agent/protocol/agent_stream.py:32-53](), [bridge/agent_initializer.py:129-170](), [agent/protocol/message_utils.py:127-140]()

---

## Streaming and Events

The engine communicates with the frontend or channel via an event-driven system.

### Key Event Types
*   **Reasoning**: Streams the "thinking" process of models (e.g., DeepSeek R1, Claude) [agent/protocol/agent_stream.py:25-32]().
*   **Tool Lifecycle**: Emits events when a tool starts and finishes, allowing the UI to show a "step-by-step" execution view.
*   **File Transfer**: If a tool (like `read`) populates `files_to_send`, the executor handles the metadata for the channel to deliver the file [agent/protocol/agent_stream.py:137]().

### Workspace Integration
The engine is tightly coupled with the workspace. The `PromptBuilder` re-assembles the system prompt by reading `AGENT.md`, `USER.md`, and `RULE.md` at the start of every session [agent/prompt/builder.py:78-117](). This ensures that any manual edits to the workspace files are immediately reflected in the agent's behavior during the next execution turn [agent/protocol/agent.py:106-137]().

Sources: [agent/protocol/agent_stream.py:25-35](), [agent/prompt/builder.py:78-154](), [agent/protocol/agent.py:106-143]()

---

# Page: Prompt Builder and Workspace

# Prompt Builder and Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/memory/config.py](agent/memory/config.py)
- [agent/prompt/builder.py](agent/prompt/builder.py)
- [agent/prompt/workspace.py](agent/prompt/workspace.py)
- [agent/protocol/agent.py](agent/protocol/agent.py)
- [agent/protocol/agent_stream.py](agent/protocol/agent_stream.py)
- [agent/tools/edit/edit.py](agent/tools/edit/edit.py)
- [agent/tools/memory/memory_get.py](agent/tools/memory/memory_get.py)
- [agent/tools/memory/memory_search.py](agent/tools/memory/memory_search.py)
- [agent/tools/write/write.py](agent/tools/write/write.py)
- [bridge/agent_bridge.py](bridge/agent_bridge.py)
- [bridge/agent_initializer.py](bridge/agent_initializer.py)
- [skills/knowledge-wiki/SKILL.md](skills/knowledge-wiki/SKILL.md)

</details>



The **Prompt Builder** and **Workspace** modules form the foundational environment for CowAgent's "Agent Mode." While the Execution Engine handles the logic of the reasoning loop, these modules define the Agent's identity, capabilities, and physical boundaries on the host system. The `PromptBuilder` performs a structured assembly of diverse system components into a coherent system prompt, while the `Workspace` manages the persistent filesystem state, including personality files, memory snapshots, and generated content.

## Prompt Builder

The `PromptBuilder` class [agent/prompt/builder.py:23-35]() is responsible for the modular construction of the system prompt. Instead of a static string, CowAgent uses a dynamic assembly line to ensure that the LLM receives the most relevant tools, skills, and context for the current session.

### Ordered Assembly Logic

The function `build_agent_system_prompt` [agent/prompt/builder.py:78-151]() enforces a strict order of sections to optimize LLM attention and performance. The order is as follows:

1.  **Tooling System**: Concise definitions of core capabilities (read, write, bash, browser, etc.) [agent/prompt/builder.py:121-122]().
2.  **Skills System**: Available high-level skills (e.g., `openai-image-vision`). These are placed near tools as skills often require the `read` tool [agent/prompt/builder.py:125-126]().
3.  **Memory System**: Instructions on how to access long-term memory via `memory_search` and `memory_get` [agent/prompt/builder.py:129-130]().
4.  **Knowledge System**: Structured knowledge base indices (from `knowledge/index.md`) [agent/prompt/builder.py:133-134]().
5.  **Workspace**: Explanation of the filesystem environment and current directory structure [agent/prompt/builder.py:137]().
6.  **User Identity**: Information about the current user's profile and preferences [agent/prompt/builder.py:140-141]().
7.  **Project Context**: The "Big Three" files (`AGENT.md`, `USER.md`, `RULE.md`) which define the core persona and constraints [agent/prompt/builder.py:144-145]().
8.  **Runtime Information**: Meta-data like current time, model name, and environment variables [agent/prompt/builder.py:148-149]().
9.  **Response Language**: Appends a rule to match the user's input language [agent/prompt/builder.py:152-154]().

### System Prompt Assembly Flow

The following diagram illustrates how various code entities contribute to the final system prompt string.

**Prompt Construction Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        PB["PromptBuilder.build()"]
        BTS["_build_tooling_section()"]
        BSS["_build_skills_section()"]
        BWS["_build_workspace_section()"]
        BCF["_build_context_files_section()"]
        BKS["_build_knowledge_section()"]
        
        T["BaseTool Instances"]
        SM["SkillManager"]
        WF["WorkspaceFiles (AGENT.md, etc.)"]
    end

    subgraph "Natural Language Space"
        P1["## 🔧 工具系统"]
        P2["## 🚀 技能系统"]
        P3["## 📂 工作空间"]
        P4["## 🤖 角色设定 (AGENT.md)"]
        P5["## 📚 知识库"]
    end

    T --> BTS
    SM --> BSS
    WF --> BCF
    
    BTS --> PB
    BSS --> PB
    BWS --> PB
    BCF --> PB
    BKS --> PB
    
    PB --> P1
    PB --> P2
    PB --> P3
    PB --> P4
    PB --> P5
```
Sources: [agent/prompt/builder.py:118-154](), [agent/prompt/builder.py:185-230](), [agent/prompt/workspace.py:110-172]()

---

## Workspace Management

The Workspace is a dedicated directory on the filesystem (defaulting to `~/cow`) that serves as the Agent's "home." It is initialized via `AgentInitializer.initialize_agent` [bridge/agent_initializer.py:41-64]() which calls `ensure_workspace` [agent/prompt/workspace.py:34-107]().

### Core Files and Templates
When a workspace is initialized, the system creates several standard Markdown files if they do not exist:

| Filename | Purpose | Source |
| :--- | :--- | :--- |
| `AGENT.md` | Defines the Agent's persona, expertise, and goals. | [agent/prompt/workspace.py:17]() |
| `USER.md` | Stores information about the user to maintain consistency. | [agent/prompt/workspace.py:18]() |
| `RULE.md` | Operational constraints and behavioral guidelines. | [agent/prompt/workspace.py:19]() |
| `MEMORY.md` | A frozen snapshot of long-term memory. | [agent/prompt/workspace.py:20]() |
| `BOOTSTRAP.md` | Onboarding instructions for new agents. | [agent/prompt/workspace.py:21]() |

### Directory Structure
The workspace also contains specialized subdirectories to organize the agent's output and knowledge:
*   `memory/`: Contains daily memory files (e.g., `YYYY-MM-DD.md`) [agent/prompt/workspace.py:58]().
*   `skills/`: Workspace-level skills installed or created by the agent [agent/prompt/workspace.py:64]().
*   `websites/`: Generated web content, HTML pages, or sites created by the agent [agent/prompt/workspace.py:68]().
*   `knowledge/`: Structured knowledge base documents including `index.md` and `log.md` [agent/prompt/workspace.py:74-75]().

### Workspace Initialization Flow

This diagram shows the relationship between the `WorkspaceFiles` data structure and the actual filesystem entities.

**Workspace Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space"
        WSF["class WorkspaceFiles"]
        EW["ensure_workspace()"]
        LCF["load_context_files()"]
        AI["AgentInitializer.initialize_agent()"]
    end

    subgraph "Filesystem Space"
        DIR["Workspace Root"]
        A_MD["AGENT.md"]
        U_MD["USER.md"]
        R_MD["RULE.md"]
        M_MD["MEMORY.md"]
        B_MD["BOOTSTRAP.md"]
        MEM_DIR["/memory/"]
        SKL_DIR["/skills/"]
        KNOW_DIR["/knowledge/"]
    end

    AI --> EW
    EW --> DIR
    EW --> WSF
    WSF -- "agent_path" --> A_MD
    WSF -- "user_path" --> U_MD
    WSF -- "rule_path" --> R_MD
    WSF -- "memory_path" --> M_MD
    WSF -- "memory_dir" --> MEM_DIR
    
    LCF -- "reads" --> A_MD
    LCF -- "reads" --> U_MD
    LCF -- "reads" --> B_MD
    LCF -- "reads" --> M_MD
```
Sources: [agent/prompt/workspace.py:25-31](), [agent/prompt/workspace.py:48-75](), [agent/prompt/workspace.py:110-130](), [bridge/agent_initializer.py:63-64]()

---

## Bootstrap and Onboarding

For brand new workspaces (detected by the absence of `AGENT.md`), CowAgent creates a `BOOTSTRAP.md` file [agent/prompt/workspace.py:48-50](), [agent/prompt/workspace.py:95-97](). This file contains specific instructions to guide the LLM through its initial setup, such as asking the user for their name and defining its own role.

**Auto-Cleanup Logic**: To prevent the Agent from repeating its onboarding process indefinitely, `load_context_files` checks if onboarding is complete via `_is_onboarding_done`. If `AGENT.md` has been sufficiently populated by the agent, the system automatically deletes `BOOTSTRAP.md` from the filesystem [agent/prompt/workspace.py:141-148]().

---

## Memory Truncation and Context Protection

To prevent the system prompt from exceeding the LLM's context window (especially for models with smaller windows or when long-term memory grows), CowAgent implements strict truncation for the `MEMORY.md` file during the loading phase.

The function `_truncate_memory_content` [agent/prompt/workspace.py:190-210]() applies the following limits:
*   **Line Limit**: Maximum of 200 lines (`_MEMORY_MAX_LINES`) [agent/prompt/workspace.py:186]().
*   **Byte Limit**: Maximum of 25,000 bytes (approx. 25KB, `_MEMORY_MAX_BYTES`) [agent/prompt/workspace.py:187]().

The truncation logic prioritizes the **last** N lines, as the newest memory entries are typically appended to the bottom of the file [agent/prompt/workspace.py:193-201](). If content is removed, a hint is prepended to the prompt so the model is aware that older memories exist in the file but are not currently visible in the immediate context [agent/prompt/workspace.py:195]().

Sources: [agent/prompt/workspace.py:158-161](), [agent/prompt/workspace.py:186-210]()

---

# Page: Memory System

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/chat/session_service.py](agent/chat/session_service.py)
- [agent/evolution/__init__.py](agent/evolution/__init__.py)
- [agent/evolution/backup.py](agent/evolution/backup.py)
- [agent/evolution/record.py](agent/evolution/record.py)
- [agent/evolution/trigger.py](agent/evolution/trigger.py)
- [agent/memory/__init__.py](agent/memory/__init__.py)
- [agent/memory/conversation_store.py](agent/memory/conversation_store.py)
- [agent/memory/embedding/__init__.py](agent/memory/embedding/__init__.py)
- [agent/memory/embedding/factory.py](agent/memory/embedding/factory.py)
- [agent/memory/embedding/provider.py](agent/memory/embedding/provider.py)
- [agent/memory/embedding/rebuild.py](agent/memory/embedding/rebuild.py)
- [agent/memory/embedding/state.py](agent/memory/embedding/state.py)
- [agent/memory/manager.py](agent/memory/manager.py)
- [agent/memory/rebuild_index.py](agent/memory/rebuild_index.py)
- [agent/memory/service.py](agent/memory/service.py)
- [agent/memory/storage.py](agent/memory/storage.py)
- [agent/memory/summarizer.py](agent/memory/summarizer.py)
- [channel/web/chat.html](channel/web/chat.html)
- [channel/web/static/css/console.css](channel/web/static/css/console.css)
- [channel/web/static/js/console.js](channel/web/static/js/console.js)
- [channel/web/web_channel.py](channel/web/web_channel.py)
- [docs/ja/memory/index.mdx](docs/ja/memory/index.mdx)
- [docs/memory/index.mdx](docs/memory/index.mdx)
- [docs/releases/v2.0.6.mdx](docs/releases/v2.0.6.mdx)

</details>



The CowAgent memory system utilizes a dual-pathway architecture designed to balance immediate conversational context with long-term knowledge retention. It combines structured SQLite persistence for session history with a hybrid vector/keyword search engine for deep retrieval, and an LLM-driven distillation pipeline (Deep Dream) for refining experiences into permanent records.

## 1. Dual-Pathway Architecture

CowAgent manages memory across two distinct layers:
1.  **Short-term/Session Memory**: Handled by `ConversationStore`, which persists raw message logs in SQLite.
2.  **Long-term/Semantic Memory**: Handled by `MemoryManager`, which manages searchable embeddings and markdown-based "knowledge files" (`MEMORY.md` and daily logs).

### Memory Data Flow
The following diagram illustrates how user input flows through the memory layers and how the Agent interacts with them.

**Diagram: Memory Interaction and Persistence**
```mermaid
graph TD
    User["User Message"] --> Bridge["Bridge / AgentBridge"]
    Bridge --> Executor["AgentStreamExecutor"]
    
    subgraph "Session Persistence"
        Executor --> CStore["ConversationStore (SQLite)"]
        CStore --> DB["conversations.db"]
    end

    subgraph "Long-term Retrieval"
        Executor -- "Tool Call" --> MSearch["MemorySearchTool"]
        MSearch --> MManager["MemoryManager"]
        MManager --> MStorage["MemoryStorage (FTS5 + Vector)"]
        MStorage --> MemDB["memory.db"]
    end

    subgraph "Knowledge Distillation (Deep Dream)"
        Executor -- "Context Trim/Overflow" --> MFlush["MemoryFlushManager"]
        MFlush -- "Summarize" --> LLM["LLM (Summarizer)"]
        LLM -- "[MEMORY]" --> MainMem["MEMORY.md"]
        LLM -- "[DAILY]" --> DailyMem["memory/YYYY-MM-DD.md"]
        MFlush -- "Deep Dream" --> DreamDiary["memory/dreams/YYYY-MM-DD.md"]
    end
```
**Sources:** [agent/memory/manager.py:20-107](), [agent/memory/summarizer.py:194-221](), [docs/memory/index.mdx:5-33]()

---

## 2. ConversationStore (SQLite Persistence)

The `ConversationStore` manages the persistence of every message exchanged within a session. It uses a SQLite database located at `~/cow/sessions/conversations.db` [agent/memory/conversation_store.py:10-11]().

### Key Implementation Details:
*   **Schema**: Maintains a `sessions` table for metadata (title, message count, last active) and a `messages` table for raw content stored as JSON [agent/memory/conversation_store.py:30-57]().
*   **Display Turn Grouping**: The `_group_into_display_turns` function collapses intermediate tool calls and assistant reasoning into a single "turn" for clean rendering in the Web Console [agent/memory/conversation_store.py:191-202]().
*   **Internal Markers**: The store writes markers like `[EVOLUTION]` or `[SCHEDULED]` into message content for agent bookkeeping, which are then stripped by `_clean_display_text` before being shown to the user [agent/memory/conversation_store.py:113-153]().
*   **Pruning**: Sessions not updated within a configurable period (default 30 days) are automatically deleted [agent/memory/conversation_store.py:7-78]().

**Sources:** [agent/memory/conversation_store.py:1-110](), [agent/memory/conversation_store.py:191-202]()

---

## 3. MemoryManager (Hybrid Search)

The `MemoryManager` provides a high-level interface for semantic retrieval. It uses a hybrid approach combining **Vector Search** (for semantic similarity) and **FTS5 Keyword Search** (for exact matches).

### Implementation Components:
*   **Storage Engine**: `MemoryStorage` utilizes SQLite with the FTS5 extension. It implements CJK-aware tokenization using trigram patterns to support Chinese, Japanese, and Korean search [agent/memory/storage.py:34-44]().
*   **Embedding Providers**: Supports multiple vendors including `OpenAI`, `LinkAI`, `DashScope`, `Doubao`, and `Zhipu` via an OpenAI-compatible REST client [agent/memory/embedding/provider.py:4-20]().
*   **Scoring and Decay**: Search results are merged using a weighted sum of vector and keyword scores (default 0.7 vector / 0.3 keyword) [agent/memory/manager.py:165-170](). Daily memories are subject to a 30-day half-life decay, whereas `MEMORY.md` content does not decay [docs/memory/index.mdx:42-43]().
*   **FTS5 Fallback**: If the SQLite FTS5 module is unavailable, the system automatically falls back to `LIKE`-based keyword search [agent/memory/storage.py:114-116]().

**Sources:** [agent/memory/manager.py:20-195](), [agent/memory/storage.py:74-182](), [agent/memory/embedding/provider.py:77-161]()

---

## 4. MemoryFlushManager (Deep Dream)

The "Deep Dream" architecture refers to the automatic distillation of long-term memory. The `MemoryFlushManager` handles both immediate context flushes and scheduled consolidations.

### The Distillation Process:
1.  **Trigger**: Triggered during context trimming (when `agent_max_context_tokens` or `agent_max_context_turns` is exceeded) or context overflow [agent/memory/summarizer.py:198-201]().
2.  **Summarization**: Discarded messages are summarized into concise daily records. The system ignores small talk and greetings, focusing on conclusions and to-dos [agent/memory/summarizer.py:19-41]().
3.  **Deep Dream Distillation**: Periodically (e.g., via scheduler), the system distills daily records into `MEMORY.md`. It resolves conflicts by preferring newer information and merges semantically similar items [agent/memory/summarizer.py:55-97]().
4.  **Dream Diary**: Each distillation produces a "Dream Diary" entry in `memory/dreams/`, recording what insights were extracted and what cleanup was performed [agent/memory/summarizer.py:79-86]().

**Sources:** [agent/memory/summarizer.py:1-141](), [docs/memory/index.mdx:24-33]()

---

## 5. Workspace Memory Files

The system treats markdown files in the workspace as persistent state.

| File | Purpose | Management |
| :--- | :--- | :--- |
| `MEMORY.md` | Core long-term memory (preferences, facts). | Updated by Deep Dream distillation [docs/memory/index.mdx:12-14](). |
| `memory/*.md` | Daily records of events. | Created on-demand by `MemoryFlushManager` [docs/memory/index.mdx:16-18](). |
| `memory/dreams/*.md` | Records of the distillation process findings. | Generated during Deep Dream [docs/memory/index.mdx:20-22](). |
| `memory/evolution/*.md`| Logs of the agent's self-improvement activities. | Managed by the Evolution subsystem [agent/memory/service.py:101-108](). |

### Memory Service
The `MemoryService` provides a unified interface for the Web Console to list and read these files. It categorizes files into `memory`, `dream`, and `evolution` tabs [agent/memory/service.py:35-51]().

**Sources:** [agent/memory/service.py:19-119](), [docs/memory/index.mdx:44-56]()

---

## 6. Code Entity Mapping

The following diagram maps the logical memory concepts to the specific Python classes and database structures used in the implementation.

**Diagram: Natural Language Space to Code Entity Space**
```mermaid
graph LR
    subgraph "Natural Language Space"
        H["Chat History"]
        SM["Semantic Memory"]
        DM["Daily Logs"]
        DD["Deep Dream"]
    end

    subgraph "Code Entity Space"
        CS["agent.memory.conversation_store.ConversationStore"]
        MM["agent.memory.manager.MemoryManager"]
        MS["agent.memory.storage.MemoryStorage"]
        MFM["agent.memory.summarizer.MemoryFlushManager"]
    end

    subgraph "Persistence Space"
        DB1[("conversations.db (SQLite)")]
        DB2[("memory.db (SQLite + FTS5)")]
        FS["Markdown Files (MEMORY.md)"]
    end

    H --> CS
    CS --> DB1
    SM --> MM
    MM --> MS
    MS --> DB2
    DM --> MFM
    MFM --> FS
    DD --> MFM
```

**Sources:** [agent/memory/conversation_store.py:1-11](), [agent/memory/manager.py:20-50](), [agent/memory/storage.py:74-85](), [agent/memory/summarizer.py:194-215]()

---

# Page: Agent Tools

# Agent Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/memory/config.py](agent/memory/config.py)
- [agent/tools/__init__.py](agent/tools/__init__.py)
- [agent/tools/base_tool.py](agent/tools/base_tool.py)
- [agent/tools/bash/bash.py](agent/tools/bash/bash.py)
- [agent/tools/browser/browser_service.py](agent/tools/browser/browser_service.py)
- [agent/tools/browser/browser_tool.py](agent/tools/browser/browser_tool.py)
- [agent/tools/edit/edit.py](agent/tools/edit/edit.py)
- [agent/tools/env_config/env_config.py](agent/tools/env_config/env_config.py)
- [agent/tools/ls/ls.py](agent/tools/ls/ls.py)
- [agent/tools/mcp/__init__.py](agent/tools/mcp/__init__.py)
- [agent/tools/mcp/mcp_client.py](agent/tools/mcp/mcp_client.py)
- [agent/tools/mcp/mcp_tool.py](agent/tools/mcp/mcp_tool.py)
- [agent/tools/memory/memory_get.py](agent/tools/memory/memory_get.py)
- [agent/tools/memory/memory_search.py](agent/tools/memory/memory_search.py)
- [agent/tools/read/read.py](agent/tools/read/read.py)
- [agent/tools/scheduler/integration.py](agent/tools/scheduler/integration.py)
- [agent/tools/scheduler/scheduler_service.py](agent/tools/scheduler/scheduler_service.py)
- [agent/tools/scheduler/scheduler_tool.py](agent/tools/scheduler/scheduler_tool.py)
- [agent/tools/tool_manager.py](agent/tools/tool_manager.py)
- [agent/tools/utils/__init__.py](agent/tools/utils/__init__.py)
- [agent/tools/utils/url_safety.py](agent/tools/utils/url_safety.py)
- [agent/tools/vision/vision.py](agent/tools/vision/vision.py)
- [agent/tools/web_fetch/web_fetch.py](agent/tools/web_fetch/web_fetch.py)
- [agent/tools/web_search/__init__.py](agent/tools/web_search/__init__.py)
- [agent/tools/web_search/web_search.py](agent/tools/web_search/web_search.py)
- [agent/tools/write/write.py](agent/tools/write/write.py)
- [desktop/build/build-backend.sh](desktop/build/build-backend.sh)
- [desktop/build/cowagent-backend.spec](desktop/build/cowagent-backend.spec)
- [desktop/build/requirements-desktop.txt](desktop/build/requirements-desktop.txt)
- [docs/ja/models/qianfan.mdx](docs/ja/models/qianfan.mdx)
- [docs/ja/tools/browser.mdx](docs/ja/tools/browser.mdx)
- [docs/ja/tools/index.mdx](docs/ja/tools/index.mdx)
- [docs/ja/tools/mcp.mdx](docs/ja/tools/mcp.mdx)
- [docs/ja/tools/vision.mdx](docs/ja/tools/vision.mdx)
- [docs/models/qianfan.mdx](docs/models/qianfan.mdx)
- [docs/tools/browser.mdx](docs/tools/browser.mdx)
- [docs/tools/mcp.mdx](docs/tools/mcp.mdx)
- [docs/tools/scheduler.mdx](docs/tools/scheduler.mdx)
- [docs/tools/vision.mdx](docs/tools/vision.mdx)
- [models/qianfan/qianfan_bot.py](models/qianfan/qianfan_bot.py)
- [plugins/keyword/keyword.py](plugins/keyword/keyword.py)
- [skills/skill-creator/SKILL.md](skills/skill-creator/SKILL.md)
- [tests/test_bash_streaming.py](tests/test_bash_streaming.py)
- [tests/test_invariant_bash.py](tests/test_invariant_bash.py)
- [tests/test_qianfan_provider.py](tests/test_qianfan_provider.py)
- [tests/test_security_ssrf_browser_navigate.py](tests/test_security_ssrf_browser_navigate.py)
- [tests/test_security_ssrf_path_traversal.py](tests/test_security_ssrf_path_traversal.py)
- [tests/test_security_ssrf_web_fetch.py](tests/test_security_ssrf_web_fetch.py)

</details>



Agent Tools are the functional extensions that allow CowAgent to interact with the external world, manipulate the local file system, and perform specialized tasks beyond simple text generation. Tools bridge the "Natural Language Space" of the LLM with the "Code Entity Space" of the execution environment.

## Tool Architecture

All tools in CowAgent inherit from a common base class and are managed by a central manager. This ensures a consistent interface for the Agent's execution engine to invoke capabilities.

### BaseTool Interface
The `BaseTool` class [agent/tools/base_tool.py:12-12]() defines the contract for all built-in and custom tools. Every tool must implement a `name`, `description`, `params` (JSON Schema), and an `execute` method.

### Tool Management
The `ToolManager` [agent/tools/tool_manager.py:31-31]() is a singleton responsible for scanning, loading, and providing tool instances. It loads tools from the `agent.tools` package [agent/tools/tool_manager.py:98-98]() and handles optional dependencies gracefully, such as Playwright for the browser or `python-dotenv` for environment configuration [agent/tools/tool_manager.py:136-152]().

### Tool Execution Flow
The following diagram illustrates how the `AgentStreamExecutor` interacts with the `ToolManager` to execute a tool requested by the LLM.

**Tool Execution Data Flow**
```mermaid
sequenceDiagram
    participant LLM as "LLM (Natural Language)"
    participant ASE as "AgentStreamExecutor"
    participant TM as "ToolManager (agent/tools/tool_manager.py)"
    participant BT as "BaseTool Implementation"
    
    LLM->>ASE: "tool_call: {name: 'bash', args: {...}}"
    ASE->>TM: get_tool("bash")
    TM->>BT: execute(args)
    Note over BT: Code Execution Space
    BT-->>TM: ToolResult (success/fail)
    TM-->>ASE: Formatted Observation
    ASE->>LLM: "Observation: [result contents]"
```
Sources: [agent/tools/base_tool.py:12-12](), [agent/tools/tool_manager.py:31-74](), [agent/tools/__init__.py:1-149]()

---

## File System Tools

These tools provide the Agent with a "Workspace" awareness, allowing it to navigate and manipulate files.

| Tool | Class | Description |
| :--- | :--- | :--- |
| `ls` | `Ls` | Lists files and directories in a given path [agent/tools/ls/ls.py:1-40](). |
| `read` | `Read` | Reads file contents (text, PDF, Office) or metadata for binary [agent/tools/read/read.py:15-18](). |
| `write` | `Write` | Creates or overwrites files with provided content [agent/tools/write/write.py:1-60](). |
| `edit` | `Edit` | Performs surgical edits (search/replace) on files [agent/tools/edit/edit.py:1-50](). |

### Read Tool (`read`)
The `Read` tool [agent/tools/read/read.py:15-15]() supports multiple formats:
- **Text**: Reads with automatic truncation (`truncate_head`) to avoid context overflow [agent/tools/read/read.py:129-129]().
- **PDF/Office**: Extracts text content using `pypdf`, `python-docx`, and `openpyxl` [agent/tools/read/read.py:121-126]().
- **Images**: Returns metadata and mime-types for subsequent vision tasks [agent/tools/read/read.py:109-110]().

### Edit Tool (`edit`)
Instead of rewriting entire files, `Edit` allows the Agent to provide `old_str` and `new_str` blocks [agent/tools/edit/edit.py:1-50](). This reduces token usage and minimizes the risk of corrupting large files.

Sources: [agent/tools/read/read.py:15-130](), [agent/tools/edit/edit.py:1-50](), [agent/tools/ls/ls.py:1-40](), [agent/tools/write/write.py:1-60]()

---

## System & Execution Tools

### Bash Tool (`bash`)
The `Bash` tool [agent/tools/bash/bash.py:21-30]() is the primary engine for arbitrary computation.
- **Environment**: Automatically injects API keys from `~/.cow/.env` using `python-dotenv` [agent/tools/bash/bash.py:93-103]().
- **Safety**: Includes a `safety_mode` [agent/tools/bash/bash.py:64-64]() that blocks direct access to the credential file [agent/tools/bash/bash.py:80-83]() and warns about destructive commands [agent/tools/bash/bash.py:86-90]().
- **Platform**: Handles command shells for both Unix and Windows (`cmd.exe`), including a workaround for Windows command line length limits by rewriting long commands into temporary `.py` scripts [agent/tools/bash/bash.py:121-128]().

### EnvConfig Tool (`env_config`)
Allows the Agent to manage its own credentials and configuration [agent/tools/env_config/env_config.py:1-100](). It can `get`, `set`, or `list` environment variables, enabling the agent to self-configure API keys for other tools.

Sources: [agent/tools/bash/bash.py:21-170](), [agent/tools/env_config/env_config.py:1-100]()

---

## Web & Browser Tools

CowAgent provides three levels of web interaction, ranging from simple search to full browser automation.

### Web Search & Fetch
- **`web_search`**: Queries search engines (Google/Bing/Serper) to find URLs [agent/tools/web_search/web_search.py:1-50]().
- **`web_fetch`**: Fetches URL content while re-validating every redirect hop to prevent SSRF (Server-Side Request Forgery) [agent/tools/web_fetch/web_fetch.py:129-164](). It supports extracting text from HTML and parsing various document formats (.pdf, .docx, .xlsx, .pptx) [agent/tools/web_fetch/web_fetch.py:84-88]().

### Browser Tool (`browser`)
The `BrowserTool` [agent/tools/browser/browser_tool.py:1-110]() utilizes Playwright to control a Chromium instance.
- **BrowserService**: A singleton [agent/tools/browser/browser_service.py:1-8]() that manages the browser lifecycle in a background thread and implements an idle-timeout to save resources.
- **Interactive Snapshot**: Uses a custom JS script [agent/tools/browser/browser_service.py:47-104]() to generate a simplified DOM tree where interactive elements are assigned "ref" IDs for LLM targeting.

**Web Interaction Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["'Find the price on this page'"]
    end

    subgraph "Code Entity Space"
        BT["BrowserTool (agent/tools/browser/browser_tool.py)"]
        BS["BrowserService (agent/tools/browser/browser_service.py)"]
        PW["Playwright sync_api (playwright.sync_api)"]
        
        BT -- "calls" --> BS
        BS -- "manages" --> PW
    end

    UserReq --> BT
```
Sources: [agent/tools/web_fetch/web_fetch.py:80-164](), [agent/tools/browser/browser_tool.py:1-110](), [agent/tools/browser/browser_service.py:1-104]()

---

## Intelligence & Memory Tools

### Vision Tool (`vision`)
The `Vision` tool [agent/tools/vision/vision.py:119-122]() analyzes images using a multi-provider fallback strategy [agent/tools/vision/vision.py:159-168]():
1. **Main Model**: If the primary LLM is multimodal, it is used first via `bot.call_vision` [agent/tools/vision/vision.py:12-13]().
2. **Auto-Discovery**: It can fall back to other configured keys for Moonshot, Doubao, DashScope, Claude, Gemini, Qianfan, ZhipuAI, or MiniMax [agent/tools/vision/vision.py:52-62]().
3. **Provider Routing**: Automatically routes to the correct provider based on model name prefixes (e.g., `doubao-` to Doubao) [agent/tools/vision/vision.py:67-79]().

### Memory Tools
- **`memory_get`**: Retrieves specific memory entries by key [agent/tools/memory/memory_get.py:1-50]().
- **`memory_search`**: Performs hybrid search (Vector + FTS5) over the agent's long-term memory [agent/tools/memory/memory_search.py:1-50]().

Sources: [agent/tools/vision/vision.py:5-17](), [agent/tools/vision/vision.py:52-79](), [agent/tools/memory/memory_search.py:1-50](), [agent/tools/memory/memory_get.py:1-50]()

---

## Scheduling & MCP Integration

### Scheduler Tool (`scheduler`)
Integrates a task scheduling system [agent/tools/scheduler/scheduler_tool.py:1-50]().
- **Integration**: Uses `init_scheduler` to start a `SchedulerService` [agent/tools/scheduler/integration.py:21-98]().
- **Persistence**: Tasks are stored in `scheduler/tasks.json` within the workspace [agent/tools/scheduler/integration.py:53]().
- **Readiness Check**: Probes channel readiness (e.g., checking if WeChat is logged in) before executing scheduled tasks [agent/tools/scheduler/integration.py:105-136]().

### MCP Tool Integration
CowAgent supports the **Model Context Protocol (MCP)**, allowing it to connect to external MCP servers [agent/tools/mcp/mcp_client.py:24-25]().
- **Transports**: Supports `stdio`, `sse`, and `streamable-http` [agent/tools/mcp/mcp_client.py:27-44]().
- **ToolManager Integration**: `ToolManager` dynamically registers tools from MCP servers defined in configuration [agent/tools/tool_manager.py:88-88]().
- **McpClient**: Implements JSON-RPC 2.0 to perform handshakes and tool calls without external SDK dependencies [agent/tools/mcp/mcp_client.py:1-6]().

Sources: [agent/tools/scheduler/integration.py:21-136](), [agent/tools/mcp/mcp_client.py:1-120](), [agent/tools/tool_manager.py:88-88]()

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/skills/__init__.py](agent/skills/__init__.py)
- [agent/skills/config.py](agent/skills/config.py)
- [agent/skills/formatter.py](agent/skills/formatter.py)
- [agent/skills/frontmatter.py](agent/skills/frontmatter.py)
- [agent/skills/loader.py](agent/skills/loader.py)
- [agent/skills/manager.py](agent/skills/manager.py)
- [agent/skills/service.py](agent/skills/service.py)
- [agent/skills/types.py](agent/skills/types.py)
- [docs/ja/skills/image-generation.mdx](docs/ja/skills/image-generation.mdx)
- [docs/ja/skills/knowledge-wiki.mdx](docs/ja/skills/knowledge-wiki.mdx)
- [docs/ja/skills/skill-creator.mdx](docs/ja/skills/skill-creator.mdx)
- [docs/skills/image-generation.mdx](docs/skills/image-generation.mdx)
- [docs/skills/knowledge-wiki.mdx](docs/skills/knowledge-wiki.mdx)
- [docs/skills/skill-creator.mdx](docs/skills/skill-creator.mdx)
- [docs/tools/index.mdx](docs/tools/index.mdx)
- [skills/image-generation/SKILL.md](skills/image-generation/SKILL.md)
- [skills/image-generation/scripts/generate.py](skills/image-generation/scripts/generate.py)

</details>



The Skills System in CowAgent provides a framework for extending the Agent's capabilities through structured Markdown files and associated code. Unlike core Tools, which are fixed Python implementations, Skills are high-level instructions and procedures that guide the Agent on how to use those tools to achieve specific domain goals (e.g., managing a knowledge wiki, performing complex web searches, or creating new skills).

## Skill Lifecycle and Structure

A skill is defined by a directory or a standalone Markdown file containing YAML frontmatter and instructional content.

### SKILL.md Frontmatter
Every skill must contain a frontmatter block at the top of its Markdown file. This metadata is parsed by `agent/skills/frontmatter.py` to determine the skill's identity and behavior [agent/skills/frontmatter.py:11-16]().

| Field | Description |
| :--- | :--- |
| `name` | Unique identifier for the skill. Defaults to the directory name if not specified [agent/skills/loader.py:141-143](). |
| `description` | A summary used by the LLM to decide when to activate the skill [agent/skills/loader.py:142-142](). |
| `metadata.cowagent.requires` | Defines dependencies such as environment variables (`env`, `anyEnv`) or binaries (`bins`, `anyBins`) [agent/skills/frontmatter.py:122-128](). |
| `metadata.cowagent.always` | If `true`, this skill is always included in the system prompt regardless of dependency checks [agent/skills/frontmatter.py:130-130](). |
| `metadata.cowagent.default_enabled` | Initial state upon discovery (defaults to `true`) [agent/skills/frontmatter.py:131-131](). |

**Example Frontmatter (Image Generation):**
[skills/image-generation/SKILL.md:1-14]()
```yaml
---
name: image-generation
description: Generate or edit images from text prompts.
metadata:
  cowagent:
    requires:
      anyEnv:
        - OPENAI_API_KEY
        - GEMINI_API_KEY
        - ARK_API_KEY
        - DASHSCOPE_API_KEY
        - MINIMAX_API_KEY
        - LINKAI_API_KEY
---
```

### Skill Components
1.  **Instructions**: The Markdown body provides the "SOP" (Standard Operating Procedure) for the Agent [agent/skills/loader.py:177-177]().
2.  **Logic (Optional)**: A skill directory can include scripts (e.g., `scripts/generate.py`) that the Agent interacts with via the `bash` tool [skills/image-generation/SKILL.md:30-34]().
3.  **Resources**: Additional assets like `references/` or `assets/` for templates and domain knowledge [docs/skills/skill-creator.mdx:80-87]().

Sources: [agent/skills/loader.py:134-182](), [agent/skills/frontmatter.py:70-139](), [docs/skills/skill-creator.mdx:29-40]()

---

## Skill Management Architecture

The `SkillManager` is the central authority for discovering, loading, and filtering skills during an Agent session.

### Discovery and Loading
The `SkillLoader` scans two primary locations:
1.  **Built-in Skills**: Located in the project root `skills/` directory [agent/skills/manager.py:34-34]().
2.  **Custom Skills**: Located in the workspace `workspace/skills/` directory [agent/skills/manager.py:35-35]().

The loader recursively scans directories but treats any folder containing a `SKILL.md` file as a self-contained skill unit, preventing it from scanning internal subdirectories for additional skills [agent/skills/loader.py:78-85]().

### Configuration Persistence
Skill states and metadata are synchronized with `skills_config.json` in the workspace [agent/skills/manager.py:37-37]().
*   **`_sync_skills_config()`**: Merges disk-scanned skills with the persisted JSON. New skills use `metadata.default_enabled` for their initial state, while existing skills preserve user-defined states [agent/skills/manager.py:83-119]().
*   **`is_skill_enabled(name)`**: Checks the `skills_config` before including a skill in the prompt [agent/skills/manager.py:120-130]().

### Data Flow: Discovery to Prompt
The following diagram illustrates how the system transitions from raw files on disk to the LLM's system prompt.

**Skill Context Assembly**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["SkillLoader.load_all_skills()"] --> B["SkillEntry"]
        B --> C["SkillManager.skills_config"]
        C -- "Persistence" --> D["skills_config.json"]
        B --> E["SkillManager.filter_skills()"]
        E --> G["format_skill_entries_for_prompt()"]
    end

    subgraph "Natural Language Space"
        F["SKILL.md (Frontmatter + Content)"] -- "Scan" --> A
        G --> H["System Prompt Section: <available_skills>"]
    end

    style A stroke-dasharray: 5 5
    style G stroke-dasharray: 5 5
```
Sources: [agent/skills/manager.py:49-57](), [agent/skills/manager.py:188-210](), [agent/skills/loader.py:19-45](), [agent/skills/formatter.py:9-40]()

---

## Installation Pipeline

CowAgent supports multi-source skill installation via the `SkillService`.

### Installation Methods
The `SkillService.add()` method handles different payload types [agent/skills/service.py:77-106]():
1.  **URL (`type: "url"`)**: Downloads individual files to a temporary directory before moving them to the final skill path [agent/skills/service.py:125-156]().
2.  **Package (`type: "package"`)**: Downloads a ZIP archive, extracts it, and flattens the directory if it contains a single top-level folder [agent/skills/service.py:157-194]().

**Installation Sequence**
```mermaid
sequenceDiagram
    participant U as Client (LinkAI/Web/CLI)
    participant S as SkillService
    participant M as SkillManager
    participant FS as Filesystem

    U->>S: add(payload)
    alt type == "package"
        S->>S: _download_file(zip_url)
        S->>FS: unzip to workspace/skills/
    else type == "url"
        S->>S: _download_file(individual_urls)
        S->>FS: write to workspace/skills/
    end
    S->>M: refresh_skills()
    M->>FS: Scan directories via SkillLoader
    M->>M: _sync_skills_config()
    M->>FS: Update skills_config.json
    S-->>U: Success Message
```
Sources: [agent/skills/service.py:77-124](), [agent/skills/service.py:125-194](), [agent/skills/manager.py:49-57]()

---

## Dependency and Requirement Filtering

Skills are dynamically included in the system prompt based on their requirements. The `SkillManager.filter_skills()` function uses `should_include_skill()` to validate dependencies [agent/skills/config.py:69-139]().

### Requirement Types
Defined in `metadata.cowagent.requires` [agent/skills/types.py:38-39]():
*   **`bins`**: All listed binaries must be in the system `PATH` [agent/skills/config.py:114-117]().
*   **`anyBins`**: At least one of the listed binaries must be present [agent/skills/config.py:120-123]().
*   **`env`**: All listed environment variables must be set [agent/skills/config.py:127-131]().
*   **`anyEnv`**: At least one of the listed environment variables must be set [agent/skills/config.py:134-137]().

If requirements are not met, the skill is omitted from the `<available_skills>` block but may be included in `<unavailable_skills>` with a setup hint to guide the user [agent/skills/formatter.py:54-96]().

Sources: [agent/skills/config.py:142-180](), [agent/skills/formatter.py:99-117](), [agent/skills/manager.py:188-210]()

---

## Built-in vs. Custom Skills

| Category | Location | Management | Purpose |
| :--- | :--- | :--- | :--- |
| **Built-in** | `skills/` | Read-only | Core capabilities like `image-generation` [agent/skills/manager.py:34](). |
| **Custom** | `workspace/skills/` | CRUD via CLI/Service | User-installed or Agent-generated skills [agent/skills/manager.py:35](). |

### The Skill Creator
The **skill-creator** is a "meta-skill" designed to help the Agent create or update other skills. It enforces `SKILL.md` standards and directory structures [docs/skills/skill-creator.mdx:6-13](). It guides the Agent to:
1.  Define `name` and `description` in frontmatter [docs/skills/skill-creator.mdx:42-57]().
2.  Structure logic into `scripts/` and domain data into `references/` [docs/skills/skill-creator.mdx:80-93]().
3.  Initialize new skills using the `scripts/init_skill.py` utility [docs/skills/skill-creator.mdx:118-123]().

Sources: [agent/skills/manager.py:33-38](), [docs/skills/skill-creator.mdx:141-161]()

---

# Page: Knowledge Base

# Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/knowledge/service.py](agent/knowledge/service.py)
- [agent/prompt/builder.py](agent/prompt/builder.py)
- [agent/prompt/workspace.py](agent/prompt/workspace.py)
- [agent/protocol/agent.py](agent/protocol/agent.py)
- [agent/protocol/agent_stream.py](agent/protocol/agent_stream.py)
- [bridge/agent_bridge.py](bridge/agent_bridge.py)
- [bridge/agent_initializer.py](bridge/agent_initializer.py)
- [desktop/src/main/menu.ts](desktop/src/main/menu.ts)
- [desktop/src/renderer/src/App.tsx](desktop/src/renderer/src/App.tsx)
- [desktop/src/renderer/src/components/KnowledgeGraph.tsx](desktop/src/renderer/src/components/KnowledgeGraph.tsx)
- [desktop/src/renderer/src/i18n.ts](desktop/src/renderer/src/i18n.ts)
- [desktop/src/renderer/src/pages/KnowledgePage.tsx](desktop/src/renderer/src/pages/KnowledgePage.tsx)
- [desktop/src/renderer/src/types.ts](desktop/src/renderer/src/types.ts)
- [skills/knowledge-wiki/SKILL.md](skills/knowledge-wiki/SKILL.md)
- [tests/test_knowledge_service.py](tests/test_knowledge_service.py)
- [tests/test_knowledge_web.py](tests/test_knowledge_web.py)

</details>



The Knowledge Base (Personal Wiki) is a structured, filesystem-based information management system that allows CowAgent to persist insights, documents, and cross-referenced facts. Unlike short-term context or episodic memory, the Knowledge Base is designed for long-term, human-readable storage that the agent can actively curate and query.

## KnowledgeService Filesystem Layout

The Knowledge Base resides within the `knowledge/` subdirectory of the agent's workspace [agent/knowledge/service.py:7-11](). It follows a strict hierarchical structure to ensure both human readability and machine parsability.

| File/Directory | Role | Description |
| :--- | :--- | :--- |
| `knowledge/index.md` | **Catalog** | A generated index of all documents, grouped by category [agent/knowledge/service.py:141-146](). |
| `knowledge/log.md` | **Audit Trail** | An append-only log of all ingestion and synthesis activities [skills/knowledge-wiki/SKILL.md:78-85](). |
| `knowledge/<category>/` | **Category** | A subdirectory representing a specific knowledge domain [agent/knowledge/service.py:10](). |
| `knowledge/<category>/<slug>.md` | **Document** | A specific knowledge page in Markdown format [agent/knowledge/service.py:10](). |

### Path Validation and Security
The `KnowledgeService` enforces strict path validation via `_resolve_path` to prevent directory traversal attacks and ensure all operations remain within the `knowledge/` root [agent/knowledge/service.py:46-75]().
- **Protected Files**: `index.md` and `log.md` cannot be manually deleted or moved via standard document actions [agent/knowledge/service.py:34, 77-79]().
- **Invalid Characters**: Paths containing characters like `< > : " | ? *` are rejected [agent/knowledge/service.py:35, 52]().

**Sources:** [agent/knowledge/service.py:7-80](), [skills/knowledge-wiki/SKILL.md:78-85]()

## Import Pipeline

The import pipeline handles the transition of external files (Markdown and TXT) into the structured wiki. It is managed by `KnowledgeImportHandler` in the web channel and delegated to `KnowledgeService.dispatch("import_documents", ...)` [tests/test_knowledge_web.py:86-104]().

### Pipeline Constraints
To ensure system stability, the following limits are enforced:
- **Size Limits**: Individual files are capped at 10MB; total batch size is limited to 200MB [agent/knowledge/service.py:38-39]().
- **Batch Limits**: A maximum of 100 files can be imported in a single operation [agent/knowledge/service.py:37]().
- **File Types**: Only `.md` and `.txt` extensions are supported [agent/knowledge/service.py:36]().

### Data Flow: Document Import
The following diagram illustrates the transition from a raw file upload to a synchronized knowledge entity.

**Diagram: Import Pipeline Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User File (.txt/.md)"]
        B["Target Category Name"]
    end

    subgraph "Code Entity Space"
        C["WebChannel.KnowledgeImportHandler"]
        D["KnowledgeService.dispatch()"]
        E["KnowledgeService._resolve_path()"]
        F["MemoryManager.sync()"]
        G["knowledge/index.md"]
    end

    A --> C
    B --> C
    C -- "POST /api/knowledge/import" --> D
    D --> E
    E -- "Validation" --> D
    D -- "Write to FS" --> F
    F -- "Vectorization" --> G
    D -- "rebuild_index_md()" --> G
```
**Sources:** [agent/knowledge/service.py:34-75, 141-146](), [tests/test_knowledge_web.py:86-128](), [desktop/src/renderer/src/i18n.ts:38-67]()

## Agent Integration and Prompting

The Knowledge Base is integrated into the agent's reasoning loop through two primary mechanisms: **System Prompt Injection** and the **`knowledge-wiki` Skill**.

### System Prompt Injection
During agent initialization, the `PromptBuilder` calls `_build_knowledge_section` [agent/prompt/builder.py:133-134](). This injects the contents of `knowledge/index.md` into the system prompt, providing the agent with a high-level "map" of its available knowledge [agent/prompt/builder.py:97]().

### The Knowledge-Wiki Skill
The agent uses the `knowledge-wiki` skill to perform active management [skills/knowledge-wiki/SKILL.md:1-7]().
1. **Ingest**: When a user shares a resource, the agent reads it, extracts insights, and creates a new page [skills/knowledge-wiki/SKILL.md:15-24]().
2. **Synthesize**: The agent can autonomously create pages from conversation insights [skills/knowledge-wiki/SKILL.md:26-30]().
3. **Query**: The agent uses the `read` tool to access specific pages discovered via the `index.md` in its prompt [skills/knowledge-wiki/SKILL.md:32-37]().

**Sources:** [agent/prompt/builder.py:97, 133-134](), [agent/protocol/agent.py:106-137](), [skills/knowledge-wiki/SKILL.md:1-37]()

## Management and Visualization

Users can manage the Knowledge Base through the Web Console or the Desktop Application's Knowledge Page.

### CLI and Web Console
- **Web API**: The system exposes endpoints like `/api/knowledge/action` and `/api/knowledge/import` for management [tests/test_knowledge_web.py:17-18, 71]().
- **Actions**: Supported actions include `create_category`, `create_document`, `rename_category`, `delete_category`, and `move_documents` [tests/test_knowledge_web.py:55-60]().

### Graph Visualization
The system supports a graph view to visualize relationships between documents.
- **Cross-References**: Documents link to each other using standard Markdown relative links (e.g., `[Title](../cat/slug.md)`) [skills/knowledge-wiki/SKILL.md:45-46]().
- **UI Rendering**: The `KnowledgeGraph` component in the frontend renders these connections as nodes and edges [desktop/src/renderer/src/i18n.ts:21, 29]().

**Diagram: Knowledge Management Flow**
```mermaid
graph LR
    subgraph "Frontend (React)"
        UI["KnowledgePage.tsx"]
        Graph["KnowledgeGraph.tsx"]
    end

    subgraph "Backend (Python)"
        KS["KnowledgeService"]
        MM["MemoryManager"]
        FS["Filesystem (knowledge/)"]
    end

    UI -- "dispatchKnowledgeAction" --> KS
    KS -- "Update MD Files" --> FS
    KS -- "sync()" --> MM
    MM -- "Vector Search" --> KS
    FS -- "Parse Links" --> Graph
```
**Sources:** [desktop/src/renderer/src/i18n.ts:18-68](), [desktop/src/renderer/src/App.tsx:127](), [agent/knowledge/service.py:81-91](), [tests/test_knowledge_web.py:44-78]()

---

# Page: Self-Evolution System

# Self-Evolution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/evolution/__init__.py](agent/evolution/__init__.py)
- [agent/evolution/backup.py](agent/evolution/backup.py)
- [agent/evolution/config.py](agent/evolution/config.py)
- [agent/evolution/executor.py](agent/evolution/executor.py)
- [agent/evolution/prompts.py](agent/evolution/prompts.py)
- [agent/evolution/record.py](agent/evolution/record.py)
- [agent/evolution/trigger.py](agent/evolution/trigger.py)
- [agent/memory/service.py](agent/memory/service.py)
- [docs/ja/memory/self-evolution.mdx](docs/ja/memory/self-evolution.mdx)
- [docs/memory/self-evolution.mdx](docs/memory/self-evolution.mdx)
- [docs/releases/v2.1.1.mdx](docs/releases/v2.1.1.mdx)
- [docs/zh/memory/self-evolution.mdx](docs/zh/memory/self-evolution.mdx)
- [docs/zh/releases/overview.mdx](docs/zh/releases/overview.mdx)
- [docs/zh/releases/v2.1.1.mdx](docs/zh/releases/v2.1.1.mdx)
- [tests/test_evolution.py](tests/test_evolution.py)

</details>



The Self-Evolution system is an autonomous background subsystem designed to improve the agent's performance through retrospective analysis of idle conversations. Unlike the main chat loop which focuses on immediate task completion, the Self-Evolution system "reviews" transcripts to durably learn user preferences, repair faulty skills, create new reusable workflows, and complete pending background tasks [docs/memory/self-evolution.mdx:8-10]().

## System Lifecycle and Triggering

The evolution process is managed by a background daemon thread that periodically scans active sessions for "idle" status [agent/evolution/trigger.py:1-4]().

### Trigger Conditions
A session is eligible for evolution only when **both** of the following conditions are met:
1.  **Idle Duration**: The conversation has been inactive for a configurable period, default 10 minutes (`self_evolution_idle_minutes`) [agent/evolution/config.py:16-29]().
2.  **Signal Threshold**: Enough new content has accumulated, defined by either:
    *   **Turn Count**: At least 6 user turns since the last evolution (`self_evolution_min_turns`) [agent/evolution/config.py:17-29]().
    *   **Context Pressure**: The current session context exceeds 80% (`_CONTEXT_RATIO`) of the agent's token budget [agent/evolution/trigger.py:30-35]().

### The Evolution Cursor
To prevent redundant analysis, the system maintains a "cursor" on the agent instance. `note_user_turn` records the last active timestamp and increments the turn counter [agent/evolution/trigger.py:56-64](). Once a pass starts, the turn counter is reset to zero so only new messages are reviewed in the next cycle [agent/evolution/trigger.py:141-141]().

**Sources:** [agent/evolution/trigger.py:1-152](), [agent/evolution/config.py:1-77](), [docs/memory/self-evolution.mdx:37-44]()

## Execution Architecture

When triggered, `run_evolution_for_session` spawns an isolated agent environment [agent/evolution/executor.py:143-149]().

### Isolation and Constraints
*   **Restricted Toolset**: The evolution agent is limited to a subset of tools: `read`, `write`, `edit`, `ls`, `bash`, `memory_search`, and `memory_get` [agent/evolution/executor.py:44-44]().
*   **Workspace Confinement**: All file operations are strictly confined to the user's workspace directory via `_WorkspaceWriteGuard` and `_BashWorkspaceGuard` [agent/evolution/executor.py:117-180]().
*   **Concurrency Control**: A global lock and counter (`_MAX_CONCURRENT = 2`) prevent resource exhaustion from multiple simultaneous evolution passes [agent/evolution/executor.py:48-50]().

### Evolution Logic Flow
The following diagram illustrates the transition from the Natural Language transcript to Code Entity modifications.

**Evolution Flow: From Transcript to Entity**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Idle Session Transcript"] --> B["EVOLUTION_SYSTEM_PROMPT Review"]
        B --> C{"Signal Detected?"}
    end

    subgraph "Code Entity Space"
        C -- "SKILL" --> D["SkillManager / skills/ folder"]
        C -- "MEMORY" --> E["MEMORY.md / memory/YYYY-MM-DD.md"]
        C -- "KNOWLEDGE" --> F["KnowledgeService / knowledge/ folder"]
        C -- "UNFINISHED_TASK" --> G["Bash / Write Tools execution"]
    end

    D --> H["File System Change"]
    E --> H
    F --> H
    G --> H
    H --> I["_WorkspaceWriteGuard Validation"]
    I --> J["Commit Evolution Record"]
```
**Sources:** [agent/evolution/executor.py:1-180](), [agent/evolution/prompts.py:23-129]()

## Evolution Signals

The `EVOLUTION_SYSTEM_PROMPT` instructs the agent to act only on specific signals [agent/evolution/prompts.py:43-43](). If no signal is found, the agent must emit the `SILENT_TOKEN` (`[SILENT]`), resulting in no changes or notifications [agent/evolution/prompts.py:16-37]().

| Signal | Action | Implementation Detail |
| :--- | :--- | :--- |
| **SKILL** | Patch existing or create new skills. | Edits `skills/<name>/SKILL.md` [agent/evolution/prompts.py:48-68](). |
| **UNFINISHED_TASK** | Execute promised deliverables. | Uses `bash` or `write` to produce files [agent/evolution/prompts.py:70-76](). |
| **MEMORY** | Record durable facts/preferences. | Appends to `MEMORY.md` or daily files [agent/evolution/prompts.py:77-98](). |
| **KNOWLEDGE** | Save reusable reference data. | Updates files in the `knowledge/` directory [agent/evolution/prompts.py:99-103](). |

**Sources:** [agent/evolution/prompts.py:1-132]()

## Safety and Recovery Mechanisms

### Workspace Guards
The system employs hard engineering guards to prevent the LLM from escaping the workspace:
*   **`_WorkspaceWriteGuard`**: Wraps `write` and `edit` tools. It resolves target paths and blocks any attempt to modify files outside the workspace, specifically protecting built-in product skills [agent/evolution/executor.py:117-162]().
*   **`_BashWorkspaceGuard`**: Wraps the `bash` tool. It pins the `cwd` to the workspace and rejects commands containing absolute paths or `..` segments [agent/evolution/executor.py:165-185]().

### Backup and Undo
Before any file modification, `create_backup` generates a snapshot of the affected files [agent/evolution/executor.py:30-30](). 
1.  **Notification**: If changes occur, the agent injects an `EVOLUTION_MARKER` (`[EVOLUTION]`) into the session [agent/evolution/prompts.py:20-20]().
2.  **Undo**: The main chat agent recognizes this marker. If the user requests an "undo", the system restores the files from the specific `backup_id` associated with that evolution pass [docs/memory/self-evolution.mdx:71-73]().

### Data Flow for Persistence
```mermaid
graph LR
    subgraph "Evolution Agent"
        EA["Review Logic"] -- "Tool Call" --> Guard["_WorkspaceWriteGuard"]
    end
    
    subgraph "Persistence Layer"
        Guard -- "Pre-check" --> Backup["agent/evolution/backup.py"]
        Backup -- "Snapshot" --> FS["File System"]
        Guard -- "Authorized Write" --> FS
        FS -- "Log Entry" --> Record["agent/evolution/record.py"]
    end
    
    subgraph "UI/Web Console"
        Record -- "List/Content" --> MS["MemoryService.list_files"]
        MS -- "Display" --> Console["Evolution Tab"]
    end
```
**Sources:** [agent/evolution/executor.py:117-185](), [agent/evolution/backup.py](), [agent/memory/service.py:101-119]()

---

# Page: Communication Channels

# Communication Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [channel/channel_factory.py](channel/channel_factory.py)
- [channel/chat_channel.py](channel/chat_channel.py)
- [channel/terminal/terminal_channel.py](channel/terminal/terminal_channel.py)
- [common/package_manager.py](common/package_manager.py)
- [docs/channels/index.mdx](docs/channels/index.mdx)
- [docs/ja/channels/index.mdx](docs/ja/channels/index.mdx)
- [plugins/banwords/__init__.py](plugins/banwords/__init__.py)
- [plugins/dungeon/__init__.py](plugins/dungeon/__init__.py)
- [plugins/finish/__init__.py](plugins/finish/__init__.py)
- [plugins/godcmd/__init__.py](plugins/godcmd/__init__.py)
- [plugins/hello/__init__.py](plugins/hello/__init__.py)
- [plugins/role/__init__.py](plugins/role/__init__.py)
- [plugins/source.json](plugins/source.json)

</details>



The CowAgent architecture is designed to be multi-channel, allowing the same Agent or Bot logic to interact with users across various platforms simultaneously. This is achieved through a decoupled architecture where specific platform logic is encapsulated in "Channels," while core processing remains platform-agnostic.

## Multi-Channel Architecture

The system manages multiple communication pathways through a centralized `ChannelManager`. This manager handles the lifecycle of various channel instances, ensuring they run concurrently in independent daemon threads.

### Channel Lifecycle and Management
The `ChannelManager` is responsible for initializing, starting, and stopping channels based on the configuration.
- **Concurrent Execution**: Each channel's `startup()` method is executed in its own daemon thread via the `_run_channel` wrapper [app.py:125-128,130-132]().
- **Primary Channel**: The first non-web channel initialized is designated as the `_primary_channel` for backward compatibility with single-channel plugins [app.py:72-78]().
- **Thread Safety**: Access to the channel registry (`self._channels`) is protected by a `threading.Lock` [app.py:54,70]().
- **Graceful Shutdown**: The `stop()` method attempts to call a channel's specific `stop()` implementation before joining its thread with a 5-second timeout [app.py:137-168]().

### Channel Factory
The `channel_factory` serves as the registry and instantiation point for all supported platforms. It maps `channel_type` strings from the configuration to their respective class implementations.

| Channel Type String | Implementation Class | Platform |
| :--- | :--- | :--- |
| `web` | `WebChannel` | Browser-based Console |
| `terminal` | `TerminalChannel` | Local Command Line |
| `wechatmp` | `WechatMPChannel` (Passive) | WeChat Official Account (Passive Reply) |
| `wechatmp_service` | `WechatMPChannel` (Active) | WeChat Official Account (Active Reply) |
| `wechatcom_app` | `WechatComAppChannel` | WeCom (Enterprise WeChat) |
| `feishu` | `FeiShuChanel` | Feishu (Lark) |
| `dingtalk` | `DingTalkChanel` | DingTalk |
| `wecom_bot` | `WecomBotChannel` | WeCom Bot |
| `weixin` / `wx` | `WeixinChannel` | New Personal WeChat API |
| `telegram` | `TelegramChannel` | Telegram |
| `slack` | `SlackChannel` | Slack |
| `discord` | `DiscordChannel` | Discord |

**Sources:** [app.py:43-136](), [channel/channel_factory.py:8-61]()

## Channel Logic Flow

The following diagrams illustrate how the `ChannelManager` and `ChannelFactory` bridge the gap between configuration and runtime execution.

### Channel Initialization Mapping
```mermaid
graph LR
    subgraph "Configuration Space"
        Config["config.json: channel_type"]
    end

    subgraph "Factory Space"
        CF["channel_factory.py:create_channel()"]
    end

    subgraph "Entity Space"
        Terminal["TerminalChannel"]
        Web["WebChannel"]
        Feishu["FeiShuChanel"]
        WechatMP["WechatMPChannel"]
    end

    Config -->|string| CF
    CF -->|"terminal"| Terminal
    CF -->|"web"| Web
    CF -->|"feishu"| Feishu
    CF -->|"wechatmp"| WechatMP
```
**Sources:** [channel/channel_factory.py:15-56]()

### System Interaction Diagram
```mermaid
graph TD
    subgraph "Natural Language Space (User/Config)"
        ConfigInput["config.json (channel_type: 'web, feishu')"]
        UserMsg["User Message (Text/Voice)"]
    end

    subgraph "Code Entity Space (System Architecture)"
        CM["ChannelManager (app.py)"]
        CF["channel_factory.py:create_channel()"]
        CC["ChatChannel (channel/chat_channel.py)"]
        
        subgraph "Threaded Implementations"
            Web["WebChannel (channel/web/web_channel.py)"]
            Feishu["FeiShuChanel (channel/feishu/feishu_channel.py)"]
        end
        
        Bridge["Bridge (bridge/bridge.py)"]
    end

    ConfigInput -->|_parse_channel_type| CM
    CM -->|create_channel| CF
    CF -->|instantiate| Web
    CF -->|instantiate| Feishu
    UserMsg -->|receive| CC
    CC -->|_compose_context| Bridge
```
**Sources:** [app.py:28-40](), [app.py:65-129](), [channel/channel_factory.py:8-61](), [channel/chat_channel.py:25-41]()

## Core Implementation: ChatChannel

Most interactive channels inherit from `ChatChannel`, which provides a standardized producer-consumer model for handling messages. This ensures that slow LLM responses do not block the reception of new messages from the platform.

- **Message Queuing**: Each channel instance maintains its own `sessions` and `futures` to manage asynchronous message processing [channel/chat_channel.py:36-37]().
- **Context Composition**: The `_compose_context` method transforms platform-specific raw data into a unified `Context` object. It handles group whitelists (`group_name_white_list`), keyword triggers (`group_chat_keyword`), and prefix stripping [channel/chat_channel.py:44-148]().
- **Daemon Consumer**: A background thread runs the `consume` loop to process queued tasks [channel/chat_channel.py:39-41]().
- **Multi-Channel Concurrency**: Instance-level locks and session queues prevent messages from one channel (e.g., Feishu) from being incorrectly consumed by another channel's thread (e.g., Web) [channel/chat_channel.py:31-38]().

**Sources:** [channel/chat_channel.py:25-41](), [channel/chat_channel.py:44-148]()

## Capability Matrix

The system supports various message types across different channels. The following table summarizes high-level capabilities.

| Channel | Text | Image | File | Voice | Group Chat |
| :--- | :---: | :---: | :---: | :---: | :---: |
| WeChat | ✅ | ✅ | ✅ | ✅ | ✅ |
| Web Console | ✅ | ✅ | ✅ | ✅ | - |
| Feishu | ✅ | ✅ | ✅ | ✅ | ✅ |
| DingTalk | ✅ | ✅ | ✅ | ✅ | ✅ |
| Telegram | ✅ | ✅ | ✅ | ✅ | ✅ |

**Sources:** [docs/channels/index.mdx:12-25]()

## Available Channels

CowAgent supports a wide array of integrations, categorized by their underlying protocols and platforms.

### [Web Console Channel](#4.1)
The `WebChannel` provides a built-in web-based chat interface. It utilizes a `web.py` HTTP server to serve a frontend SPA and handles real-time communication via Server-Sent Events (SSE). It supports file uploads, configuration management, and session history. For details, see [Web Console Channel](#4.1).

### [WeChat Channels](#4.2)
CowAgent offers extensive support for the WeChat ecosystem, including personal accounts, official accounts, and enterprise variants.
- **Personal WeChat**: Integration via `itchat`, `wechaty`, or the newer `weixin` API.
- **Official Accounts**: Supports both passive reply (handling the 5-second timeout) and active reply modes.
- **WeCom**: Support for both Enterprise Applications and Internal Bots.
For details, see [WeChat Channels](#4.2).

### [Enterprise and Other Channels](#4.3)
Integration for professional collaboration tools and debugging interfaces.
- **Feishu (Lark)**: Supports both Webhook and WebSocket (Long Connection) modes.
- **DingTalk**: Implementation using the DingTalk Stream SDK.
- **Terminal**: A local debugging channel that reuses the web channel's event mechanism to render reasoning, tool calls, and streaming text in the console [channel/terminal/terminal_channel.py:39-44]().
For details, see [Enterprise and Other Channels](#4.3).

**Sources:** [channel/channel_factory.py:15-56](), [channel/terminal/terminal_channel.py:39-171]()

---

# Page: Web Console Channel

# Web Console Channel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/chat/session_service.py](agent/chat/session_service.py)
- [agent/memory/conversation_store.py](agent/memory/conversation_store.py)
- [channel/web/README.md](channel/web/README.md)
- [channel/web/chat.html](channel/web/chat.html)
- [channel/web/static/css/console.css](channel/web/static/css/console.css)
- [channel/web/static/js/console.js](channel/web/static/js/console.js)
- [channel/web/web_channel.py](channel/web/web_channel.py)

</details>



The Web Console Channel is the default communication interface for CowAgent, providing a full-featured Single Page Application (SPA) for interacting with the Agent, managing system configurations, and exploring knowledge bases. It is built using the `web.py` framework and supports advanced features like real-time streaming via Server-Sent Events (SSE), multi-session management with SQLite persistence, and stateless authentication.

## 1. System Architecture

The Web Channel operates as a standalone HTTP server within the CowAgent process. It bridges the frontend browser environment to the internal `ChatChannel` pipeline.

### Component Relationship Diagram
This diagram illustrates how the Web Console components map to the internal message pipeline and persistence layers.

"Web Console Component Mapping"
```mermaid
graph TD
    subgraph "Frontend_Browser"
        SPA["chat.html / console.js"]
        SSE_Client["EventSource_SSE"]
    end

    subgraph "WebChannel_Entity"
        Server["web.py_HTTP_Server"]
        Auth["_verify_auth_token"]
        MsgHandler["WebChannel.handle_message"]
        StreamHandler["WebChannel.handle_stream"]
    end

    subgraph "Core_and_Persistence"
        Bridge["bridge.Bridge"]
        SessionSvc["agent.chat.session_service.SessionService"]
        ConvStore["agent.memory.conversation_store.ConversationStore"]
        DB[("conversations.db")]
    end

    SPA -- "POST /message" --> MsgHandler
    MsgHandler -- "Context" --> Bridge
    SPA -- "GET /api/history" --> SessionSvc
    SessionSvc -- "query" --> ConvStore
    ConvStore -- "SQL" --> DB
    Server -- "SSE Event" --> SSE_Client
    Auth -.-> Server
```
Sources: [channel/web/web_channel.py:10-26](), [channel/web/static/js/console.js:1-9](), [agent/chat/session_service.py:79-81](), [agent/memory/conversation_store.py:1-11]()

## 2. Authentication Mechanism

CowAgent uses a stateless "Cow Auth Token" system to secure the console without requiring a database for session tokens.

- **Token Generation**: When a user logs in with the `web_password` defined in `config.json`, the server generates a token using `hmac` with `sha256`. The token format is `<timestamp_hex>.<hmac_hex>` [channel/web/web_channel.py:48-56]().
- **Verification**: The server verifies the signature against the current password and checks if the timestamp is within the `web_session_expire_days` (default 30 days) [channel/web/web_channel.py:59-79]().
- **Persistence**: The token is stored in a browser cookie named `cow_auth_token` [channel/web/web_channel.py:82-86]().
- **UI Implementation**: A login overlay in `chat.html` intercepts unauthorized requests and prompts for the password [channel/web/chat.html:79-111]().

Sources: [channel/web/web_channel.py:32-94](), [channel/web/chat.html:79-111]()

## 3. REST API Endpoints

The `web.py` server exposes several RESTful endpoints to facilitate communication, file handling, and session management.

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/message` | `POST` | Primary entry point for user messages. It generates a `request_id` and maps it to a `session_id`. |
| `/stream` | `GET` | SSE endpoint. Consumes events from internal queues based on `request_id`. |
| `/upload` | `POST` | Handles file uploads to `agent_workspace/tmp`. Supports directory structure preservation and path sanitization [channel/web/web_channel.py:106-157](). |
| `/config` | `GET/POST` | Interface for `config.json` management via the UI. |
| `/api/history`| `GET/POST`| Dispatched to `SessionService` to manage session lists, renaming, and deletion [agent/chat/session_service.py:178-210](). |

Sources: [channel/web/web_channel.py:106-157](), [agent/chat/session_service.py:178-210](), [channel/web/static/js/console.js:17-19]()

## 4. SSE Streaming Protocol

The Web Channel uses Server-Sent Events (SSE) to provide a rich, interactive experience, especially during Agent execution where multiple steps (reasoning, tool calls) occur.

### Event Types
The backend pushes JSON payloads which are then emitted as SSE events:

- **`phase`**: Intermediate status lines for long-running processes (e.g., environment setup).
- **`delta`**: Incremental text chunks for streaming model responses.
- **`reasoning`**: Chunks specifically for "thinking" or "reasoning" blocks (e.g., DeepSeek R1).
- **`tool_start` / `tool_end`**: Metadata about tool execution, including tool names and arguments [agent/memory/conversation_store.py:155-167]().
- **`file`**: Indicates a file has been generated or shared (e.g., an image or report).
- **`done`**: Final event indicating the completion of the request.

### Data Flow for a Streamed Request
"SSE Streaming Data Flow"
```mermaid
sequenceDiagram
    participant FE as console.js
    participant WC as WebChannel
    participant Bridge as AgentStreamExecutor
    
    FE->>WC: POST /message {content, session_id}
    WC-->>FE: {"status": "success", "request_id": "uuid-123"}
    FE->>WC: GET /stream?request_id=uuid-123
    
    Note over WC, Bridge: Execution starts
    Bridge->>WC: put_event(reasoning)
    WC->>FE: SSE: data: {"type": "reasoning", "content": "thinking..."}
    
    Bridge->>WC: put_event(tool_start)
    WC->>FE: SSE: data: {"type": "tool_start", "name": "bash"}
    
    Bridge->>WC: put_event(delta)
    WC->>FE: SSE: data: {"type": "delta", "content": "chunk"}
    
    WC->>FE: SSE: data: {"type": "done"}
```
Sources: [channel/web/web_channel.py:13-14](), [agent/memory/conversation_store.py:191-203](), [channel/web/static/js/console.js:128-130]()

## 5. Session and History Management

The Web Channel relies on `SessionService` and `ConversationStore` for persistent chat history.

- **Persistence**: Messages are stored in a SQLite database at `~/cow/sessions/conversations.db` [agent/memory/conversation_store.py:10-11]().
- **Turn Grouping**: Raw database rows are collapsed into "display turns" where multiple tool calls and the final response are merged into a single assistant bubble [agent/memory/conversation_store.py:191-203]().
- **Automatic Titling**: When a new session starts, `SessionService` calls the LLM to generate a concise title (max 15 chars for Chinese, 6 words for English) based on the first message exchange [agent/chat/session_service.py:32-76]().
- **Cleaning**: Internal markers like `[EVOLUTION]` or `(backup_id: ...)` are stripped from the text before display in the UI [agent/memory/conversation_store.py:132-153]().

Sources: [agent/memory/conversation_store.py:10-203](), [agent/chat/session_service.py:32-76]()

## 6. Frontend SPA Implementation

The frontend is a modern SPA built with Tailwind CSS and vanilla JavaScript, designed for a responsive desktop-like experience.

- **`chat.html`**: Defines the layout including the sidebar (`aside#sidebar`), the session panel (`.session-panel`), and the chat area [channel/web/chat.html:118-132]().
- **`console.js`**: Contains the application logic:
    - **i18n**: Comprehensive translation maps for UI elements, tooltips, and commands [channel/web/static/js/console.js:13-160]().
    - **Markdown**: Uses `markdown-it` with `highlight.js` for syntax highlighting in multiple languages (Python, JS, Go, Bash, etc.) [channel/web/chat.html:13-21]().
    - **Theme Logic**: Supports dark/light modes and auto-detects language based on browser settings or backend config [channel/web/chat.html:49-75]().
- **`console.css`**: Provides custom styling for scrollbars, tooltips, and session list animations [channel/web/static/css/console.css:11-54]().

Sources: [channel/web/static/js/console.js:1-160](), [channel/web/chat.html:1-132](), [channel/web/static/css/console.css:1-54]()

---

# Page: WeChat Channels

# WeChat Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [channel/wechat_kf/README.md](channel/wechat_kf/README.md)
- [channel/wechat_kf/wechat_kf_channel.py](channel/wechat_kf/wechat_kf_channel.py)
- [channel/wechat_kf/wechat_kf_cursor_store.py](channel/wechat_kf/wechat_kf_cursor_store.py)
- [channel/wechat_kf/wechat_kf_message.py](channel/wechat_kf/wechat_kf_message.py)
- [channel/wechatcom/README.md](channel/wechatcom/README.md)
- [channel/wechatcom/wechatcomapp_channel.py](channel/wechatcom/wechatcomapp_channel.py)
- [channel/wechatcom/wechatcomapp_client.py](channel/wechatcom/wechatcomapp_client.py)
- [channel/wechatcom/wechatcomapp_message.py](channel/wechatcom/wechatcomapp_message.py)
- [channel/wechatmp/README.md](channel/wechatmp/README.md)
- [channel/wechatmp/active_reply.py](channel/wechatmp/active_reply.py)
- [channel/wechatmp/common.py](channel/wechatmp/common.py)
- [channel/wechatmp/passive_reply.py](channel/wechatmp/passive_reply.py)
- [channel/wechatmp/wechatmp_channel.py](channel/wechatmp/wechatmp_channel.py)
- [channel/wechatmp/wechatmp_client.py](channel/wechatmp/wechatmp_client.py)
- [channel/wechatmp/wechatmp_message.py](channel/wechatmp/wechatmp_message.py)
- [channel/wecom_bot/__init__.py](channel/wecom_bot/__init__.py)
- [channel/wecom_bot/wecom_bot_channel.py](channel/wecom_bot/wecom_bot_channel.py)
- [channel/wecom_bot/wecom_bot_crypt.py](channel/wecom_bot/wecom_bot_crypt.py)
- [channel/wecom_bot/wecom_bot_message.py](channel/wecom_bot/wecom_bot_message.py)
- [common/utils.py](common/utils.py)
- [docs/channels/wechat-kf.mdx](docs/channels/wechat-kf.mdx)
- [docs/ja/channels/wechat-kf.mdx](docs/ja/channels/wechat-kf.mdx)
- [tests/test_robustness_fixes.py](tests/test_robustness_fixes.py)
- [voice/audio_convert.py](voice/audio_convert.py)

</details>



The CowAgent framework provides extensive support for the WeChat ecosystem, covering personal accounts, official accounts (MP), enterprise solutions (WeCom), and customer service (KF). These integrations are implemented as specialized `ChatChannel` subclasses that handle platform-specific protocols, media conversions, and message lifecycle management.

## Architecture Overview

WeChat integrations follow a standard flow where a platform-specific listener (often an HTTP server or WebSocket client) receives raw data, parses it into a `ChatMessage` object, and hands it to the `ChatChannel.produce` pipeline.

### Data Flow: Platform to Code Entity
The following diagram illustrates how external WeChat events are mapped to internal code structures.

**WeChat Message Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (External)"
        A["User Message (Text/Voice/Image)"]
        B["WeChat Server Event"]
    end

    subgraph "Code Entity Space (Internal)"
        C["web.py Query.POST"]
        D["WeChatMPMessage / WechatComAppMessage"]
        E["Context (bridge.context)"]
        F["ChatChannel.produce()"]
        G["Reply (bridge.reply)"]
    end

    A -->|"HTTP POST /wx"| C
    B -->|"HTTP POST /wx"| C
    C -->|"parse_message()"| D
    D -->|"_compose_context()"| E
    E --> F
    F -->|"Bridge.fetch_reply_content()"| G
    G -->|"ChatChannel.send()"| A
```
**Sources:** [channel/wechatmp/passive_reply.py:23-66](), [channel/wechatcom/wechatcomapp_channel.py:48-85](), [channel/wechatmp/wechatmp_message.py:1-40](), [channel/wechatcom/wechatcomapp_message.py:1-40]()

---

## WeChat Official Account (WechatMP)

The `WechatMPChannel` supports both **Subscription Accounts** and **Service Accounts**. It provides two distinct modes for handling replies based on the account's capabilities.

### Passive vs. Active Reply Modes
1.  **Passive Reply (`passive_reply=True`)**: Used primarily for unverified subscription accounts. The bot must respond within 5 seconds. Because LLM generation often exceeds this, the channel implements a 3-cycle retry logic and a result cache [channel/wechatmp/passive_reply.py:93-124]().
2.  **Active Reply (`passive_reply=False`)**: Used for verified service accounts. The bot returns an immediate "success" to WeChat and uses the Customer Service API to send the reply asynchronously [channel/wechatmp/active_reply.py:59-60]().

### The 5-Second Retry Cycle (Passive Mode)
WeChat's server retries the same request up to 3 times if no response is received within 5 seconds. `WechatMPChannel` manages this via `self.request_cnt` and `self.cache_dict` [channel/wechatmp/wechatmp_channel.py:54-59]().

| Request # | Behavior |
| :--- | :--- |
| **1st Request** | Starts the `produce(context)` task and waits ~4s [channel/wechatmp/passive_reply.py:104-110](). |
| **2nd Request** | Detects existing task, waits, then returns "success" to keep the connection alive [channel/wechatmp/passive_reply.py:114-118](). |
| **3rd Request** | If still no result, returns a "Thinking..." prompt [channel/wechatmp/passive_reply.py:121-123](). |
| **User Manual Pull** | User sends any text; the channel pops the result from `cache_dict` [channel/wechatmp/passive_reply.py:132-138](). |

### Media Handling
- **Voice**: Converts audio to MP3 using `pydub` and splits files if they exceed 60 seconds [channel/wechatmp/wechatmp_channel.py:111-115]().
- **Images**: Uploads images as materials. For unverified accounts, permanent materials are used and automatically deleted after 10 seconds via `delete_media_loop` to stay within limits [channel/wechatmp/wechatmp_channel.py:60-64](), [channel/wechatmp/wechatmp_channel.py:95-99]().

**Sources:** [channel/wechatmp/wechatmp_channel.py:39-153](), [channel/wechatmp/passive_reply.py:1-155](), [channel/wechatmp/README.md:53-57](), [channel/wechatmp/wechatmp_client.py:11-50]()

---

## WeCom (Enterprise WeChat)

The system supports multiple ways to integrate with WeCom: the **WeCom App** (API-based), the **WeCom Bot** (WebSocket/Webhook), and **WeChat Customer Service (KF)**.

### WeCom App Channel (`wechatcom_app`)
This channel uses the self-built application API. It acts as an HTTP server (default port 9898) to receive callbacks [channel/wechatcom/wechatcomapp_channel.py:48-52]().

- **Class**: `WechatComAppChannel` [channel/wechatcom/wechatcomapp_channel.py:29]()
- **Implementation**: Uses `wechatpy.enterprise` for message parsing and `WeChatCrypto` for decryption [channel/wechatcom/wechatcomapp_channel.py:9-10]().
- **Formatting**: Automatically splits long text replies into chunks of 2048 UTF-8 characters via `split_string_by_utf8_length` to satisfy API limits [channel/wechatcom/wechatcomapp_channel.py:78-82]().

### WeCom Bot Channel (`wecom_bot`)
A specialized channel for the WeCom AI Bot interface. It supports two transport modes: **WebSocket** (long connection) and **Webhook** (HTTP callback) [channel/wecom_bot/wecom_bot_channel.py:106-107]().

- **WebSocket Mode**: Connects to `wss://openws.work.weixin.qq.com` [channel/wecom_bot/wecom_bot_channel.py:35](). It handles `aibot_subscribe` and maintains a heartbeat every 30 seconds [channel/wecom_bot/wecom_bot_channel.py:164-169]().
- **Streaming**: Supports streaming responses via `_stream_states` and handles media uploads in 512KB chunks [channel/wecom_bot/wecom_bot_channel.py:37-104]().

### WeChat Customer Service (`wechat_kf`)
Designed for external WeChat users interacting with a WeCom-hosted customer service account [channel/wechat_kf/wechat_kf_channel.py:3-15]().

- **Message Syncing**: Unlike standard apps, it delivers an event token; the channel must pull actual message bodies via `cgi-bin/kf/sync_msg` using a persistent cursor stored in `CursorStore` [channel/wechat_kf/wechat_kf_channel.py:9-11](), [channel/wechat_kf/wechat_kf_channel.py:37-38]().
- **Concurrency**: Uses a `ThreadPoolExecutor` to handle message pulling in the background so the HTTP callback can return success within the required 5-second window [channel/wechat_kf/wechat_kf_channel.py:93-99]().

**Sources:** [channel/wechatcom/wechatcomapp_channel.py:29-152](), [channel/wecom_bot/wecom_bot_channel.py:35-132](), [channel/wechat_kf/wechat_kf_channel.py:3-105]()

---

## Personal WeChat (itchat)

While newer integrations use the `WeixinChannel`, the legacy `wechat_channel` uses `itchat` to emulate a personal WeChat web client.

- **Implementation**: Listens for `TEXT`, `MAP`, `CARD`, `NOTE`, `SHARING`, `PICTURE`, `RECORDING`, `VOICE`, and `VIDEO` message types [channel/wechat/wechat_channel.py:1-100]().
- **Session Persistence**: Uses `hotReload` to maintain login state across restarts by saving cookies to `itchat.pkl`.

---

## Media Conversion Utilities

Across all WeChat channels, the `voice/audio_convert.py` module is used to ensure compatibility with WeChat's specific audio requirements.

| Function | Purpose |
| :--- | :--- |
| `any_to_amr` | Converts audio to AMR (required for WeCom) at 8000Hz [voice/audio_convert.py:108-122](). |
| `any_to_mp3` | Converts any format to MP3 for standard WeChat playback [voice/audio_convert.py:49-63](). |
| `split_audio` | Segments audio into <60s parts to meet platform limits [voice/audio_convert.py:134-156](). |
| `compress_imgfile` | Iteratively reduces JPEG quality to fit under platform size limits [common/utils.py:22-39](). |
| `convert_webp_to_png` | Converts WEBP images to PNG for platforms that don't support WEBP [common/utils.py:64-75](). |

**Sources:** [voice/audio_convert.py:49-156](), [common/utils.py:22-75]()

---

# Page: Enterprise and Other Channels

# Enterprise and Other Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [channel/dingtalk/dingtalk_channel.py](channel/dingtalk/dingtalk_channel.py)
- [channel/dingtalk/dingtalk_message.py](channel/dingtalk/dingtalk_message.py)
- [channel/discord/__init__.py](channel/discord/__init__.py)
- [channel/discord/discord_channel.py](channel/discord/discord_channel.py)
- [channel/discord/discord_message.py](channel/discord/discord_message.py)
- [channel/feishu/feishu_channel.py](channel/feishu/feishu_channel.py)
- [channel/feishu/feishu_message.py](channel/feishu/feishu_message.py)
- [channel/qq/qq_channel.py](channel/qq/qq_channel.py)
- [channel/slack/__init__.py](channel/slack/__init__.py)
- [channel/slack/slack_channel.py](channel/slack/slack_channel.py)
- [channel/slack/slack_message.py](channel/slack/slack_message.py)
- [channel/telegram/telegram_channel.py](channel/telegram/telegram_channel.py)
- [channel/terminal/terminal_channel.py](channel/terminal/terminal_channel.py)
- [channel/weixin/__init__.py](channel/weixin/__init__.py)
- [channel/weixin/weixin_api.py](channel/weixin/weixin_api.py)
- [channel/weixin/weixin_message.py](channel/weixin/weixin_message.py)
- [common/package_manager.py](common/package_manager.py)
- [common/ws_client_compat.py](common/ws_client_compat.py)
- [docs/channels/discord.mdx](docs/channels/discord.mdx)
- [docs/channels/slack.mdx](docs/channels/slack.mdx)
- [plugins/banwords/__init__.py](plugins/banwords/__init__.py)
- [plugins/dungeon/__init__.py](plugins/dungeon/__init__.py)
- [plugins/finish/__init__.py](plugins/finish/__init__.py)
- [plugins/godcmd/__init__.py](plugins/godcmd/__init__.py)
- [plugins/hello/__init__.py](plugins/hello/__init__.py)
- [plugins/role/__init__.py](plugins/role/__init__.py)
- [plugins/source.json](plugins/source.json)

</details>



This section covers the integration of CowAgent with enterprise communication platforms including Feishu (Lark), DingTalk, QQ, Telegram, Slack, and Discord. It also details the Terminal channel for local development and the new Weixin (personal WeChat API) channel. These channels utilize various connectivity models such as WebSockets for real-time bi-directional communication, HTTP Webhooks for event-driven architectures, and long-polling for personal account APIs.

## Feishu (Lark) Channel

The Feishu channel, implemented in `FeiShuChanel`, supports two primary event reception modes: **Webhook** and **WebSocket** [channel/feishu/feishu_channel.py:4-9](). 

### Connectivity Modes
1.  **WebSocket Mode**: Uses a long connection via the `lark_oapi` SDK. This is recommended for local development or environments without a public IP [channel/feishu/feishu_channel.py:6, 90-91](). It requires the `lark-oapi` package [channel/feishu/feishu_channel.py:45, 80-82]().
2.  **Webhook Mode**: Starts a local HTTP server (using `web.py`) to receive POST requests from Feishu. This requires a public IP or a reverse proxy [channel/feishu/feishu_channel.py:5, 145-156]().

### Message Flow and Implementation
When a message is received, it is encapsulated into a `FeishuMessage` object [channel/feishu/feishu_channel.py:30](). The channel automatically fetches the bot's `open_id` during startup to accurately identify @-mentions in group chats [channel/feishu/feishu_channel.py:95-108]().

**Key Logic:**
- **One-Click Creation**: If credentials are missing, the channel can generate a QR code in the terminal to allow users to create a Feishu app instantly via `_register_via_qr_in_terminal` [channel/feishu/feishu_channel.py:142-150, 195-199]().
- **Idempotency**: Uses `ExpiredDict` to store message IDs for approximately 7 hours to prevent duplicate processing [channel/feishu/feishu_channel.py:68]().
- **Rich Media**: Supports text, images, and post (rich text) messages. For `post` messages, it extracts both text and image keys, downloading images to the `agent_workspace/tmp` directory [channel/feishu/feishu_message.py:56-136]().

**Feishu Data Flow Architecture**
```mermaid
graph TD
    subgraph "Feishu Cloud"
        A["Lark Event"] -- "WebSocket/HTTP" --> B["FeiShuChanel"]
    end

    subgraph "Code Entity Space"
        B -- "event_dict" --> C["FeishuMessage"]
        C -- "ContextType.TEXT/IMAGE" --> D["ChatChannel._compose_context()"]
        D -- "Context Object" --> E["ChatChannel.produce()"]
        E --> F["ChatChannel.consume()"]
        F --> G["bridge.Bridge.fetch_reply()"]
        G -- "Reply Object" --> H["FeiShuChanel.send()"]
    end

    subgraph "Outbound"
        H -- "POST /open-apis/im/v1/messages" --> I["Feishu API"]
    end
```
Sources: [channel/feishu/feishu_channel.py:4-12](), [channel/feishu/feishu_channel.py:142-157](), [channel/feishu/feishu_message.py:13-32](), [channel/feishu/feishu_message.py:56-94]()

---

## DingTalk Stream Channel

The DingTalk integration utilizes the `dingtalk_stream` SDK to establish a persistent connection without requiring public IP access [channel/dingtalk/dingtalk_channel.py:15-16, 152-156]().

### Implementation Details
The `DingTalkChanel` class implements `dingtalk_stream.ChatbotHandler` to process incoming messages [channel/dingtalk/dingtalk_channel.py:88](). 

**Technical Features:**
- **Manual Connection Loop**: Instead of relying solely on the SDK's `start()` method, the channel implements its own `_open_connection` logic using `requests.post` to `https://api.dingtalk.com/v1.0/gateway/connections/open` [channel/dingtalk/dingtalk_channel.py:120-147, 165-182]().
- **Rich Text & Images**: `DingTalkMessage` handles `picture` and `richText` types. Images are downloaded using a `download_image_file` helper that fetches an `accessToken` via the DingTalk OAuth2 API [channel/dingtalk/dingtalk_message.py:42-62, 116-165]().
- **AI Card Support**: Implements a monkey-patch on `AICardReplier.start` via `CustomAICardReplier` to ensure cards are initialized with an `AICardStatus.PROCESSING` state [channel/dingtalk/dingtalk_channel.py:33-65]().

Sources: [channel/dingtalk/dingtalk_channel.py:88-117](), [channel/dingtalk/dingtalk_message.py:16-50](), [channel/dingtalk/dingtalk_message.py:116-165]()

---

## QQ Channel

The `QQChannel` provides integration with the QQ Bot platform via WebSocket long connections [channel/qq/qq_channel.py:2-8]().

### Implementation Details
- **Gateway Discovery**: On startup, it calls the `/gateway` endpoint to retrieve a WebSocket URL [channel/qq/qq_channel.py:154-167]().
- **Session Management**: Supports session resumption using `OP_RESUME` (OpCode 6) for specific error codes like 4008 or 4009 [channel/qq/qq_channel.py:44, 51, 193-196]().
- **Message Types**: Supports Group chats, C2C (single chat), and Guild channels [channel/qq/qq_channel.py:5](). Rich media like images and files are handled via `QQ_FILE_TYPE` constants [channel/qq/qq_channel.py:30-33]().

Sources: [channel/qq/qq_channel.py:2-8](), [channel/qq/qq_channel.py:40-52](), [channel/qq/qq_channel.py:154-167]()

---

## Telegram Channel

The `TelegramChannel` uses the `python-telegram-bot` library. Since the library is async-first, CowAgent runs the bot inside a dedicated thread with its own asyncio loop to maintain compatibility with the core sync pipeline [channel/telegram/telegram_channel.py:12-17]().

### Implementation Details
- **Async-Sync Bridge**: Inbound updates are dispatched to the sync `ChatChannel.produce()` pipeline, while outbound `send()` calls use `asyncio.run_coroutine_threadsafe` [channel/telegram/telegram_channel.py:14-16]().
- **Command Menu**: Automatically registers a bot command menu (e.g., `/help`, `/status`, `/cancel`) on startup to mirror the Web Console's slash commands [channel/telegram/telegram_channel.py:35-46, 162-170]().
- **Proxy Support**: Supports `telegram_proxy` configuration or `HTTPS_PROXY` environment variables for restricted networks [channel/telegram/telegram_channel.py:127-134]().

Sources: [channel/telegram/telegram_channel.py:12-17](), [channel/telegram/telegram_channel.py:35-46](), [channel/telegram/telegram_channel.py:100-120]()

---

## Terminal Channel

The `TerminalChannel` is a specialized implementation for local debugging. It uses standard I/O and provides a `TerminalAgentRenderer` to visualize agent reasoning and tool calls in real-time [channel/terminal/terminal_channel.py:39-44]().

**Terminal Debugging Pipeline**
```mermaid
graph LR
    subgraph "User Interface"
        A["sys.stdin (input)"] -- "prompt" --> B["TerminalChannel.get_input()"]
    end

    subgraph "Core Logic"
        B -- "ContextType.TEXT" --> C["TerminalMessage"]
        C --> D["ChatChannel.produce()"]
        D --> E["bridge.Bridge.fetch_reply()"]
        E -- "ReplyType" --> F["TerminalChannel.send()"]
    end

    subgraph "Output Rendering"
        F -- "event" --> G["TerminalAgentRenderer.handle_event()"]
        G -- "ANSI Styles" --> H["sys.stdout"]
    end
```

### Key Characteristics
- **Real-time Rendering**: `TerminalAgentRenderer` handles events like `reasoning_update` (displayed with 💭 icon) and `tool_execution_start` (displayed with 🔧 icon) [channel/terminal/terminal_channel.py:96-106, 116-125]().
- **ANSI Styling**: Uses ANSI escape codes for terminal colors (e.g., Green for success, Red for errors) when `sys.stdout.isatty()` is true [channel/terminal/terminal_channel.py:14-36]().
- **Media Handling**: For image replies, it uses the local image viewer via the `PIL` library [channel/terminal/terminal_channel.py:53-56]().

Sources: [channel/terminal/terminal_channel.py:14-36](), [channel/terminal/terminal_channel.py:39-44](), [channel/terminal/terminal_channel.py:96-125]()

---

## Weixin (Personal WeChat API) Channel

The `WeixinChannel` utilizes the `ilink` bot protocol to interact with personal WeChat accounts [channel/weixin/weixin_api.py:4-10]().

### Implementation Details
- **Stateless API**: The `WeixinApi` class implements the protocol including `getUpdates` (long-poll), `sendMessage`, and `getUploadUrl` [channel/weixin/weixin_api.py:63-92]().
- **CDN Encryption**: Media uploads (images/files) require AES-128-ECB encryption before being sent to the `novac2c.cdn.weixin.qq.com` CDN [channel/weixin/weixin_api.py:12, 28, 109-165]().
- **Authentication**: Uses a `X-WECHAT-UIN` header and an `ilink_bot_token` for authorization [channel/weixin/weixin_api.py:46-56]().

Sources: [channel/weixin/weixin_api.py:4-13](), [channel/weixin/weixin_api.py:63-92](), [channel/weixin/weixin_api.py:109-165]()

---

## Channel Configuration Summary

| Channel Type | Primary Config Key | SDK / Library Requirement | Mode |
| :--- | :--- | :--- | :--- |
| **Feishu** | `feishu_app_id` | `lark-oapi` | WebSocket / Webhook |
| **DingTalk** | `dingtalk_client_id` | `dingtalk-stream` | WebSocket (Stream) |
| **QQ** | `qq_app_id` | `websocket-client` | WebSocket |
| **Telegram** | `telegram_token` | `python-telegram-bot` | Long Polling |
| **Terminal** | N/A | N/A | Stdin / Stdout |
| **Weixin** | `weixin_token` | `requests` | HTTP Long-poll |

Sources: [channel/feishu/feishu_channel.py:45](), [channel/dingtalk/dingtalk_channel.py:15](), [channel/qq/qq_channel.py:17](), [channel/telegram/telegram_channel.py:83-88](), [channel/weixin/weixin_api.py:23]()

---

# Page: LLM Model Integrations

# LLM Model Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/bot.py](models/bot.py)
- [models/bot_factory.py](models/bot_factory.py)
- [models/modelscope/modelscope_bot.py](models/modelscope/modelscope_bot.py)
- [models/openai/open_ai_bot.py](models/openai/open_ai_bot.py)
- [models/openai/open_ai_image.py](models/openai/open_ai_image.py)
- [models/openai/openai_compat.py](models/openai/openai_compat.py)
- [models/openai/openai_http_client.py](models/openai/openai_http_client.py)
- [models/zhipuai/zhipu_ai_image.py](models/zhipuai/zhipu_ai_image.py)
- [models/zhipuai/zhipuai_bot.py](models/zhipuai/zhipuai_bot.py)

</details>



This page provides a high-level overview of the models layer in CowAgent. It explains the core abstractions used to interface with Large Language Models (LLMs), how sessions are managed across different providers, and how the system routes requests to specific implementations.

## Architecture Overview

The LLM integration layer is designed around a unified interface that abstracts away provider-specific API differences (REST vs. SDK, payload formats, etc.). This allows the rest of the system (Channels and Plugins) to interact with any model using a standard request-response pattern.

### The Bot Base Class
Every model integration must inherit from the `Bot` base class. It defines the primary entry point for generating responses.
- **File**: [models/bot.py:9-33]()
- **Method**: `reply(query, context)` is the mandatory method that takes a user string and a `Context` object, returning a `Reply` object. [models/bot.py:26-32]()
- **Optional Interfaces**: Subclasses may implement `call_with_tools` for agent capabilities and `call_vision` for multimodal processing. [models/bot.py:15-24]()

### BotFactory
The `BotFactory` is a creational pattern used by the `Bridge` to instantiate the correct bot based on the `bot_type` code or configuration.
- **File**: [models/bot_factory.py:7-84]()
- **Routing Logic**: It maps constants (e.g., `const.BAIDU`, `const.DEEPSEEK`, `const.ZHIPU_AI`) to their respective class implementations. [models/bot_factory.py:13-82]()
- **Compatibility**: It handles legacy mappings, such as routing `glm-4` to `ZHIPUAIBot` for backward compatibility. [models/bot_factory.py:64-66]()

### Session Management
To maintain conversation state, CowAgent uses a `SessionManager`. This component handles the storage and windowing of message history.
- **Implementation**: Bots initialize a `SessionManager` with a provider-specific session class (e.g., `ZhipuAISession`, `ModelScopeSession`). [models/zhipuai/zhipuai_bot.py:22](), [models/modelscope/modelscope_bot.py:23]()
- **Memory Commands**: Standard bots implement built-in commands like `#清除记忆` or `#清除所有` to reset the `SessionManager` state for a specific user or globally. [models/zhipuai/zhipuai_bot.py:44-50](), [models/modelscope/modelscope_bot.py:50-56]()

### OpenAICompatibleBot Mixin
To reduce code duplication for the many providers that now support the OpenAI API format, CowAgent provides an `OpenAICompatibleBot` mixin.
- **File**: [models/openai_compatible_bot.py:15-15]()
- **Usage**: Classes like `OpenAIBot` inherit from this mixin to gain standardized streaming and tool-calling logic. [models/openai/open_ai_bot.py:28-28]()
- **HTTP Client**: The mixin typically interacts with `OpenAIHTTPClient`, a lightweight `requests`-based client that replaces the heavy official OpenAI SDK. [models/openai/openai_http_client.py:88-110]()

## System to Code Entity Mapping

The following diagrams illustrate how high-level system components map to specific code entities within the `models/` directory.

### Model Routing Logic
```mermaid
graph TD
    subgraph "Natural Language Space (Config)"
        A["config.json: 'model'"] -- "e.g. 'glm-4'" --> B["Bot Type Detection"]
    end

    subgraph "Code Entity Space (Implementation)"
        B -- "bridge.py:22-77" --> C["bot_factory.create_bot()"]
        C -- "const.ZHIPU_AI" --> D["ZHIPUAIBot"]
        C -- "const.MODELSCOPE" --> E["ModelScopeBot"]
        C -- "const.OPENAI" --> F["ChatGPTBot"]
        
        D -- "Uses" --> G["ZhipuAISession"]
        E -- "Uses" --> H["ModelScopeSession"]
        F -- "Uses" --> I["ChatGPTSession"]
        
        G & H & I -- "Managed by" --> J["SessionManager"]
    end

    classDef code font-family:monospace;
    class C,D,E,F,G,H,I,J code;
```
**Sources**: [models/bot_factory.py:7-84](), [models/zhipuai/zhipuai_bot.py:19-22](), [models/modelscope/modelscope_bot.py:16-23]()

### Message Processing Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User Message"] -- "query" --> Bridge["Bridge"]
    end

    subgraph "Code Entity Space"
        Bridge -- "bot.reply()" --> Bot["Bot Implementation"]
        Bot -- "session_query()" --> SM["SessionManager"]
        SM -- "Returns" --> History["List[Message]"]
        Bot -- "OpenAIHTTPClient" --> Provider["External LLM API"]
        Provider -- "JSON Response" --> Bot
        Bot -- "session_reply()" --> SM
        Bot -- "Reply(TEXT, ...)" --> Bridge
    end

    classDef code font-family:monospace;
    class Bot,SM,History,Bridge code;
```
**Sources**: [models/zhipuai/zhipuai_bot.py:37-82](), [models/openai/open_ai_bot.py:69-99](), [models/openai/openai_http_client.py:116-147]()

## Provider Groups

The codebase integrates a wide variety of LLMs, categorized below.

### OpenAI and Azure
Covers the primary implementations for GPT models, including official OpenAI endpoints and Azure OpenAI Service. It utilizes a shared `OpenAIHTTPClient` for both chat and image generation.
*   **Key Classes**: `ChatGPTBot`, `AzureChatGPTBot`, `OpenAIBot`, `OpenAIImage`.
*   **For details, see [OpenAI and Azure](#5.1)**.

### Chinese LLM Providers
Extensive support for domestic Chinese models, including specialized handling for "Thinking" models and vision capabilities.
*   **Key Classes**: `DashscopeBot` (Qwen), `ZHIPUAIBot` (GLM), `MoonshotBot` (Kimi), `DeepSeekBot`, `DoubaoBot`, `BaiduWenxinBot`, `ModelScopeBot`.
*   **For details, see [Chinese LLM Providers](#5.2)**.

### Anthropic Claude and Google Gemini
Integrations for top-tier international models. This includes handling Anthropic's Messages API and Google Gemini's REST API with specific vision and tool-calling formats.
*   **Key Classes**: `ClaudeAPIBot`, `GoogleGeminiBot`.
*   **For details, see [Anthropic Claude and Google Gemini](#5.3)**.

### LinkAI Platform
LinkAI serves as a specialized provider offering agent-mode capabilities, Midjourney integration, and platform-specific features like knowledge base routing.
*   **Key Classes**: `LinkAIBot`.
*   **For details, see [LinkAI Platform](#5.4)**.

## Summary Table of Bot Capabilities

| Bot Class | Base Provider | Session Class | Multimodal Support | Image Generation |
| :--- | :--- | :--- | :--- | :--- |
| `OpenAIBot` | OpenAI | `OpenAISession` | No (Legacy) | Yes (`OpenAIImage`) |
| `ZHIPUAIBot` | ZhipuAI | `ZhipuAISession` | Yes (`call_vision`) | Yes (`ZhipuAIImage`) |
| `ModelScopeBot`| ModelScope | `ModelScopeSession`| Yes (Thinking mode) | Yes (`create_img`) |
| `DeepSeekBot` | DeepSeek | `ChatGPTSession`* | Yes | No |
| `DashscopeBot` | Alibaba | `DashscopeSession` | Yes | Yes |

*\*Note: Some bots reuse compatible session structures or mixins for efficiency.*

**Sources**: [models/bot_factory.py:7-84](), [models/zhipuai/zhipuai_bot.py:19-35](), [models/openai/open_ai_bot.py:28-51](), [models/modelscope/modelscope_bot.py:16-40]()

---

# Page: OpenAI and Azure

# OpenAI and Azure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ja/models/custom.mdx](docs/ja/models/custom.mdx)
- [docs/ja/models/deepseek.mdx](docs/ja/models/deepseek.mdx)
- [docs/models/custom.mdx](docs/models/custom.mdx)
- [docs/models/deepseek.mdx](docs/models/deepseek.mdx)
- [docs/models/linkai.mdx](docs/models/linkai.mdx)
- [docs/models/openai.mdx](docs/models/openai.mdx)
- [docs/models/qwen.mdx](docs/models/qwen.mdx)
- [docs/releases/v2.0.3.mdx](docs/releases/v2.0.3.mdx)
- [docs/zh/models/custom.mdx](docs/zh/models/custom.mdx)
- [models/chatgpt/chat_gpt_bot.py](models/chatgpt/chat_gpt_bot.py)
- [models/custom_provider.py](models/custom_provider.py)
- [models/deepseek/deepseek_bot.py](models/deepseek/deepseek_bot.py)
- [models/deepseek/deepseek_session.py](models/deepseek/deepseek_session.py)
- [models/modelscope/modelscope_bot.py](models/modelscope/modelscope_bot.py)
- [models/openai/open_ai_bot.py](models/openai/open_ai_bot.py)
- [models/openai/open_ai_image.py](models/openai/open_ai_image.py)
- [models/openai/openai_compat.py](models/openai/openai_compat.py)
- [models/openai/openai_http_client.py](models/openai/openai_http_client.py)
- [tests/test_custom_provider.py](tests/test_custom_provider.py)
- [tests/test_custom_provider_handlers.py](tests/test_custom_provider_handlers.py)

</details>



The OpenAI and Azure integration provides the core LLM capabilities for CowAgent, supporting chat completion, image generation, and vision tasks. This subsystem includes specialized bots for OpenAI's official API and Azure OpenAI Service, a robust session management layer, and a compatibility mixin that enables third-party providers to function as OpenAI-compliant endpoints. CowAgent uses a custom, lightweight `OpenAIHTTPClient` to handle requests [models/openai/openai_http_client.py:6-14]().

## Core Bot Implementations

CowAgent implements two primary classes for handling OpenAI-style interactions: `ChatGPTBot` for the Chat Completions API and `OpenAIBot` for the legacy Completions API.

### ChatGPTBot
The `ChatGPTBot` is the modern implementation used for models like `gpt-4`, the `o1` series, and newer `gpt-5` variants [models/chatgpt/chat_gpt_bot.py:32]().

- **Initialization**: It configures an `OpenAIHTTPClient` using `open_ai_api_key` and `open_ai_api_base` [models/chatgpt/chat_gpt_bot.py:43-50]().
- **Model Parameters**: Default parameters include `temperature` (0.9), `top_p` (1), and frequency/presence penalties [models/chatgpt/chat_gpt_bot.py:58-67]().
- **Special Model Handling**: For reasoning models like `o1` and `gpt-5`, it automatically removes parameters like `temperature` and `top_p` which are unsupported [models/chatgpt/chat_gpt_bot.py:69-72]().
- **o1 Series Support**: Because `o1` models do not support system prompts, the bot dynamically switches the session implementation to `BaiduWenxinSession` [models/chatgpt/chat_gpt_bot.py:73-74]().

### OpenAIBot
The `OpenAIBot` handles legacy models using the `/completions` endpoint [models/openai/open_ai_bot.py:28-40](). It uses a shared `OpenAIHTTPClient` for its requests [models/openai/open_ai_bot.py:113-117]().

### Azure Support
Azure OpenAI is supported via `AzureChatGPTBot`. It is instantiated via `BotFactory` when `bot_type` is `azure` [models/bot_factory.py:33-36](). It leverages the `OpenAICompatibleBot` mixin to handle Azure-specific requirements like the `api-key` header [models/openai_compatible_bot.py:138-143]().

### Bot Logic Flow: Natural Language to Code Entities
This diagram illustrates how a user's natural language request is routed through the OpenAI bot infrastructure.

**User Message Routing Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["'Draw a cat' or 'Hello'"]
    end

    subgraph "Code Entity Space: bridge/bridge.py"
        Bridge["Bridge.fetch_reply()"]
    end

    subgraph "Code Entity Space: models/chatgpt/chat_gpt_bot.py"
        Bot["ChatGPTBot.reply()"]
        ImgGen["OpenAIImage.create_img()"]
        TxtGen["ChatGPTBot.reply_text()"]
        Vision["ChatGPTBot.reply_image()"]
        SessionMgr["SessionManager.session_query()"]
    end

    UserMsg --> Bridge
    Bridge --> Bot
    Bot -- "context.type == IMAGE_CREATE" --> ImgGen
    Bot -- "context.type == TEXT" --> SessionMgr
    SessionMgr --> TxtGen
    Bot -- "context.type == IMAGE" --> Vision
```
Sources: [models/chatgpt/chat_gpt_bot.py:102-153](), [models/bot_factory.py:24-36]()

## Session Management

Session persistence and context window management are handled by `SessionManager` and provider-specific session classes.

### ChatGPTSession
`ChatGPTSession` manages the list of messages sent to the API. It is responsible for maintaining the "persona" or system instructions and ensuring the session stays within model limits [models/chatgpt/chat_gpt_session.py:1-20]().

### Session Persistence
Conversation history is persisted via `SessionManager`. Users can trigger manual memory management through commands like `#清除记忆` or `#清除所有` [models/chatgpt/chat_gpt_bot.py:109-115]().

| Feature | Entity | File Reference |
| :--- | :--- | :--- |
| Session Container | `SessionManager` | [models/session_manager.py:1-20]() |
| OpenAI Session | `ChatGPTSession` | [models/chatgpt/chat_gpt_session.py:1-20]() |
| Legacy Session | `OpenAISession` | [models/openai/open_ai_session.py:1-20]() |

Sources: [models/chatgpt/chat_gpt_bot.py:55](), [models/chatgpt/chat_gpt_bot.py:109-115]()

## OpenAI Compatible and Multi-Provider Support

The `OpenAICompatibleBot` mixin allows CowAgent to support any LLM provider that implements an OpenAI-compliant REST API [models/openai_compatible_bot.py:19]().

### Custom Provider Routing
CowAgent supports multiple custom providers simultaneously using an ID-based routing system [models/custom_provider.py:6-10]().
- **bot_type format**: Setting `bot_type` to `custom:<id>` routes requests to a specific entry in the `custom_providers` list [models/custom_provider.py:25-28]().
- **Credential Resolution**: The `resolve_custom_credentials` function handles the lookup, falling back to legacy `custom_api_key` and `custom_api_base` fields if no ID is provided [models/custom_provider.py:82-126]().
- **ID Generation**: New providers are assigned a short 8-character hex ID [models/custom_provider.py:41-43]().

### Unified Error Handling
The `openai_compat` layer provides a standard interface for `RateLimitError`, `Timeout`, and `APIError` across different providers, mapping various HTTP errors to a unified exception hierarchy [models/openai/openai_compat.py:6-13]().

**Multi-Provider Routing Architecture**
```mermaid
graph LR
    subgraph "Config (config.json)"
        BT["bot_type: 'custom:3f2a9c1b'"]
        CP["custom_providers: [ {id: '3f2a9c1b', api_base: '...'}, ... ]"]
    end

    subgraph "Logic (models/custom_provider.py)"
        Parse["parse_custom_bot_type()"]
        Resolve["resolve_custom_credentials()"]
    end

    subgraph "Bot (models/chatgpt/chat_gpt_bot.py)"
        CGBot["ChatGPTBot.__init__"]
        HTTPClient["OpenAIHTTPClient"]
    end

    BT --> Parse
    CP --> Resolve
    Parse --> Resolve
    Resolve --> CGBot
    CGBot --> HTTPClient
```
Sources: [models/custom_provider.py:65-126](), [models/chatgpt/chat_gpt_bot.py:36-50](), [tests/test_custom_provider.py:87-101]()

## Image Generation and Vision

CowAgent leverages OpenAI's specialized endpoints for multimodal tasks.

### OpenAIImage
The `OpenAIImage` class provides the `create_img` method, which interacts with DALL-E models via the `images_generate` endpoint of the `OpenAIHTTPClient` [models/openai/open_ai_image.py:26-41](). It supports rate limiting via a `TokenBucket` [models/openai/open_ai_image.py:23-24]().

### Vision Support
The `reply_image` function in `ChatGPTBot` handles incoming image messages using the OpenAI Vision API [models/chatgpt/chat_gpt_bot.py:154]().
1.  **Image Processing**: The image is read from the local path and Base64 encoded for the payload [models/chatgpt/chat_gpt_bot.py:162-175]().
2.  **API Call**: It uses the `/chat/completions` path with a payload containing the image URL (data URI) [models/chatgpt/chat_gpt_bot.py:185-195]().

Sources: [models/openai/open_ai_image.py:26-41](), [models/chatgpt/chat_gpt_bot.py:154-195]()

## Configuration Reference

Key settings for OpenAI/Azure in `config.json`:

| Key | Description |
| :--- | :--- |
| `model` | Model identifier (e.g., `gpt-4o`, `gpt-5.5`) [docs/models/openai.mdx:17-25]() |
| `open_ai_api_key` | Authentication token [docs/models/openai.mdx:18-26]() |
| `open_ai_api_base` | API endpoint URL [docs/models/openai.mdx:19-27]() |
| `custom_providers` | List of custom provider configurations [models/custom_provider.py:13-21]() |
| `proxy` | Network proxy for API requests [models/chatgpt/chat_gpt_bot.py:45]() |
| `rate_limit_chatgpt` | Token bucket size for chat rate limiting [models/chatgpt/chat_gpt_bot.py:51-52]() |

Sources: [docs/models/openai.mdx:6-29](), [models/chatgpt/chat_gpt_bot.py:33-67](), [models/custom_provider.py:11-34]()

---

# Page: Chinese LLM Providers

# Chinese LLM Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/tools/vision/vision.py](agent/tools/vision/vision.py)
- [docs/ja/models/deepseek.mdx](docs/ja/models/deepseek.mdx)
- [docs/ja/models/glm.mdx](docs/ja/models/glm.mdx)
- [docs/ja/models/kimi.mdx](docs/ja/models/kimi.mdx)
- [docs/ja/models/qianfan.mdx](docs/ja/models/qianfan.mdx)
- [docs/ja/tools/vision.mdx](docs/ja/tools/vision.mdx)
- [docs/knowledge/index.mdx](docs/knowledge/index.mdx)
- [docs/models/deepseek.mdx](docs/models/deepseek.mdx)
- [docs/models/glm.mdx](docs/models/glm.mdx)
- [docs/models/kimi.mdx](docs/models/kimi.mdx)
- [docs/models/linkai.mdx](docs/models/linkai.mdx)
- [docs/models/openai.mdx](docs/models/openai.mdx)
- [docs/models/qianfan.mdx](docs/models/qianfan.mdx)
- [docs/models/qwen.mdx](docs/models/qwen.mdx)
- [docs/releases/v2.0.3.mdx](docs/releases/v2.0.3.mdx)
- [docs/tools/vision.mdx](docs/tools/vision.mdx)
- [models/bot.py](models/bot.py)
- [models/claudeapi/claude_api_bot.py](models/claudeapi/claude_api_bot.py)
- [models/dashscope/dashscope_bot.py](models/dashscope/dashscope_bot.py)
- [models/deepseek/deepseek_bot.py](models/deepseek/deepseek_bot.py)
- [models/deepseek/deepseek_session.py](models/deepseek/deepseek_session.py)
- [models/doubao/doubao_bot.py](models/doubao/doubao_bot.py)
- [models/gemini/google_gemini_bot.py](models/gemini/google_gemini_bot.py)
- [models/linkai/link_ai_bot.py](models/linkai/link_ai_bot.py)
- [models/minimax/minimax_bot.py](models/minimax/minimax_bot.py)
- [models/moonshot/moonshot_bot.py](models/moonshot/moonshot_bot.py)
- [models/openai_compatible_bot.py](models/openai_compatible_bot.py)
- [models/qianfan/qianfan_bot.py](models/qianfan/qianfan_bot.py)
- [models/zhipuai/zhipu_ai_image.py](models/zhipuai/zhipu_ai_image.py)
- [models/zhipuai/zhipuai_bot.py](models/zhipuai/zhipuai_bot.py)
- [tests/test_qianfan_provider.py](tests/test_qianfan_provider.py)

</details>



This page details the integration of major Chinese Large Language Model (LLM) providers within the CowAgent framework. These integrations are implemented as specialized `Bot` classes, often utilizing provider-specific SDKs or REST APIs to handle text generation, multimodal inputs (vision), and reasoning/thinking modes.

## Overview of Supported Providers

CowAgent supports a wide array of Chinese providers, each mapped to a specific bot implementation. These bots are managed by the `BotFactory` and typically utilize a `SessionManager` to maintain conversation state.

| Provider | Bot Class | Primary Model Examples | Key Features |
| :--- | :--- | :--- | :--- |
| **Alibaba** | `DashscopeBot` | `qwen-max`, `qwen3.7-plus` | Multimodal (VL), DashScope SDK, Omni support |
| **ZhipuAI** | `ZHIPUAIBot` | `glm-4-plus`, `glm-5v-turbo` | Image Generation, Vision, Zhipu SDK |
| **Moonshot** | `MoonshotBot` | `moonshot-v1-128k`, `kimi-k2.6` | Long context, Kimi vision, Coding Plan |
| **MiniMax** | `MinimaxBot` | `MiniMax-M3`, `abab6.5` | REST API, high performance |
| **Doubao** | `DoubaoBot` | `doubao-seed-2-pro` | Volcengine Ark, Thinking mode control |
| **DeepSeek** | `DeepSeekBot` | `deepseek-v4-flash`, `deepseek-reasoner` | V4 Thinking mode, OpenAI compatible |
| **Baidu** | `QianfanBot` | `ernie-5.1`, `ernie-4.5-turbo-vl` | Wenxin (ERNIE) integration, OpenAI compatible base |
| **iFlytek** | `XunFeiBot` | `Spark4.0 Ultra` | Spark (Xinghuo) API |

**Sources:** [models/dashscope/dashscope_bot.py:35-43](), [models/zhipuai/zhipuai_bot.py:19-25](), [models/moonshot/moonshot_bot.py:18-29](), [models/minimax/minimax_bot.py:21-29](), [models/doubao/doubao_bot.py:18-25](), [models/deepseek/deepseek_bot.py:41-47](), [models/qianfan/qianfan_bot.py:31-47]().

---

## Implementation Architecture

The Chinese LLM integrations follow a consistent pattern where the bot class inherits from `Bot` and implements the `reply` and `reply_text` methods. Many newer implementations (like `QianfanBot` and `DeepSeekBot`) also inherit from `OpenAICompatibleBot` to leverage standardized tool-calling and request formatting.

### Message Flow Diagram
The following diagram illustrates how a request from a `ChatChannel` is routed through the `Bridge` to a specific Chinese LLM provider.

**LLM Provider Routing and Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message (Text/Image)"]
    end

    subgraph "Core Logic"
        Bridge["Bridge (bridge/bridge.py)"]
        BotFactory["BotFactory (bridge/bridge.py)"]
    end

    subgraph "Code Entity Space: LLM Bots"
        DS["DashscopeBot (models/dashscope/dashscope_bot.py)"]
        ZP["ZHIPUAIBot (models/zhipuai/zhipuai_bot.py)"]
        MM["MinimaxBot (models/minimax/minimax_bot.py)"]
        DB["DoubaoBot (models/doubao/doubao_bot.py)"]
        DSK["DeepSeekBot (models/deepseek/deepseek_bot.py)"]
        QF["QianfanBot (models/qianfan/qianfan_bot.py)"]
    end

    UserMsg --> Bridge
    Bridge --> BotFactory
    BotFactory -- "bot_type: dashscope" --> DS
    BotFactory -- "bot_type: zhipuai" --> ZP
    BotFactory -- "bot_type: minimax" --> MM
    BotFactory -- "bot_type: doubao" --> DB
    BotFactory -- "bot_type: deepseek" --> DSK
    BotFactory -- "bot_type: qianfan" --> QF

    DS --> SDK_DS["dashscope.Generation.call"]
    ZP --> SDK_ZP["ZhipuAiClient.chat.completions"]
    MM --> API_MM["REST: /v1/chat/completions"]
    DB --> API_DB["REST: /api/v3/chat/completions"]
    DSK --> API_DSK["REST: /v1/chat/completions"]
    QF --> API_QF["REST: /v2/chat/completions"]
```
**Sources:** [models/dashscope/dashscope_bot.py:111-121](), [models/zhipuai/zhipuai_bot.py:107-110](), [models/minimax/minimax_bot.py:115-118](), [models/doubao/doubao_bot.py:106-110](), [models/deepseek/deepseek_bot.py:162-167](), [models/qianfan/qianfan_bot.py:135-140]().

---

## Provider Details

### Dashscope (Alibaba Qwen)
`DashscopeBot` uses the `dashscope` SDK. It includes logic to distinguish between standard generation and multimodal "omni" models.

*   **Multimodal Logic:** Models starting with `qwen3.5-`, `qwen3.6-`, or `qwen3.7-plus` are routed to `MultiModalConversation.call` instead of the standard `Generation.call` [models/dashscope/dashscope_bot.py:29-31](), [models/dashscope/dashscope_bot.py:109-115]().
*   **Vision Tool Support:** When used via the vision tool, it defaults to `qwen-vl-max` [models/dashscope/dashscope_bot.py:164]().

### ZhipuAI (GLM)
`ZHIPUAIBot` supports text conversation and image generation via the `ZhipuAIImage` mixin.

*   **Vision Support:** The `call_vision` method explicitly forces the use of `glm-5v-turbo` because standard text models do not support vision payloads [models/zhipuai/zhipuai_bot.py:153-162]().
*   **Model Priority:** Standard conversation uses `GLM_4_7` (glm-4-plus) by default [agent/tools/vision/vision.py:59]().

### DeepSeek
DeepSeek is supported via native integration or OpenAI-compatible configuration.

*   **Thinking Mode:** V4 series models (`deepseek-v4-flash`, `deepseek-v4-pro`) support an explicit thinking switch [docs/models/deepseek.mdx:30-34]().
*   **Reasoning Content:** For models like `deepseek-reasoner` (R1), the API returns `reasoning_content` which must be handled to improve answer quality [docs/models/deepseek.mdx:32]().
*   **Parameter Stripping:** In thinking mode, `temperature`, `top_p`, and penalties are stripped from the request as they are ignored by the server [docs/models/deepseek.mdx:67-68]().

### Moonshot (Kimi)
`MoonshotBot` handles Kimi models with specific logic for the "Kimi Coding Plan".

*   **Coding Plan:** Detects `kimi-for-coding` or specific base URLs to append a specialized `User-Agent` header [models/moonshot/moonshot_bot.py:43-47](), [models/moonshot/moonshot_bot.py:72-73]().
*   **Thinking Mode:** Supports the `thinking` parameter for models starting with `kimi-k2` or `kimi-k1.5` [models/moonshot/moonshot_bot.py:59-64]().

### Doubao (Volcengine Ark)
`DoubaoBot` integrates with the Volcengine Ark platform.

*   **Thinking Mode:** The bot explicitly manages the `thinking` parameter in the API request. By default, it sets `"thinking": {"type": "disabled"}` [models/doubao/doubao_bot.py:105]().
*   **Vision Tool:** Defaults to `doubao-seed-2-pro` for image analysis [agent/tools/vision/vision.py:54]().

### Qianfan (Baidu Wenxin)
`QianfanBot` provides access to ERNIE models through the Qianfan platform.

*   **OpenAI Compatibility:** Inherits from `OpenAICompatibleBot` for standardized tool execution [models/qianfan/qianfan_bot.py:31]().
*   **Multimodal Detection:** The `supports_vision` property checks if the model is in the `_VISION_CAPABLE_MODELS` list (e.g., `ernie-5.1`, `ernie-4.5-turbo-vl`) [models/qianfan/qianfan_bot.py:22-28](), [models/qianfan/qianfan_bot.py:32-35]().

---

## Reasoning and Thinking Mode Support

Chinese providers have introduced explicit "Thinking" modes. CowAgent manages these through global settings and bot-specific payload adjustments.

1.  **Global Toggle:** Controlled via `enable_thinking` in `config.json` [docs/models/deepseek.mdx:34-40]().
2.  **Web Console Rendering:** The Web console renders the `reasoning_content` trace to the user [docs/models/deepseek.mdx:44]().
3.  **Reasoning Effort:** Supports `reasoning_effort` (e.g., `high`, `max`) to control reasoning intensity for supported models [docs/models/deepseek.mdx:49-56]().

**Thinking Mode Data Flow**
```mermaid
sequenceDiagram
    participant C as ChatChannel
    participant B as Bridge
    participant Bot as DeepSeekBot
    participant API as DeepSeek API

    C->>B: reply(context)
    B->>Bot: reply(query, context)
    Bot->>API: POST /chat/completions (model="deepseek-v4-flash", thinking=enabled)
    API-->>Bot: Chunk: {"choices": [{"delta": {"reasoning_content": "Chain of thought..."}}]}
    Bot-->>C: Reply(Type.TEXT, content, reasoning_content="...")
```
**Sources:** [models/deepseek/deepseek_bot.py:85-90](), [docs/models/deepseek.mdx:30-45]().

---

## Vision Tool Fallback Strategy

The `Vision` tool (`agent/tools/vision/vision.py`) implements a multi-provider fallback strategy to ensure image analysis capability regardless of the main model's features.

**Vision Provider Resolution**
```mermaid
graph LR
    subgraph "Provider Discovery"
        Main["1. Main Model (bot.call_vision)"]
        Others["2. Configured API Keys (Moonshot, Doubao, Dashscope, etc.)"]
        OpenAI["3. OpenAI/LinkAI HTTP Fallback"]
    end

    Main -- "Fail" --> Others
    Others -- "All Fail" --> OpenAI
```

*   **Priority:** If `use_linkai` is true, LinkAI is promoted to priority #1 [agent/tools/vision/vision.py:16]().
*   **Auto-Discovery:** The tool scans for keys like `moonshot_api_key`, `ark_api_key`, and `dashscope_api_key` to build a fallback list [agent/tools/vision/vision.py:52-62]().
*   **Compression:** Images exceeding 1MB are automatically compressed before being sent to providers [agent/tools/vision/vision.py:37]().

**Sources:** [agent/tools/vision/vision.py:5-17](), [agent/tools/vision/vision.py:52-62](), [agent/tools/vision/vision.py:180-185]().

---

## Error Handling and Retries

All Chinese LLM providers implement standardized retry logic in their `reply_text` methods.

*   **Retry Count:** Typically set to 2 retries (3 attempts total) [models/moonshot/moonshot_bot.py:125](), [models/minimax/minimax_bot.py:90]().
*   **Wait Intervals:** Bots use `time.sleep(3)` or similar between retries for server errors (5xx) or rate limits (429) [models/minimax/minimax_bot.py:154](), [models/moonshot/moonshot_bot.py:175]().
*   **Error Mapping:** HTTP status codes are mapped to user-friendly messages like "授权失败" (401) or "请求过于频繁" (429) [models/minimax/minimax_bot.py:144-149](), [models/moonshot/moonshot_bot.py:168-172]().

**Sources:** [models/moonshot/moonshot_bot.py:157-177](), [models/minimax/minimax_bot.py:133-157](), [models/dashscope/dashscope_bot.py:137-148]().

---

# Page: Anthropic Claude and Google Gemini

# Anthropic Claude and Google Gemini

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ja/models/claude.mdx](docs/ja/models/claude.mdx)
- [docs/ja/models/coding-plan.mdx](docs/ja/models/coding-plan.mdx)
- [docs/knowledge/index.mdx](docs/knowledge/index.mdx)
- [docs/models/claude.mdx](docs/models/claude.mdx)
- [docs/models/coding-plan.mdx](docs/models/coding-plan.mdx)
- [models/claudeapi/claude_api_bot.py](models/claudeapi/claude_api_bot.py)
- [models/dashscope/dashscope_bot.py](models/dashscope/dashscope_bot.py)
- [models/doubao/doubao_bot.py](models/doubao/doubao_bot.py)
- [models/gemini/google_gemini_bot.py](models/gemini/google_gemini_bot.py)
- [models/linkai/link_ai_bot.py](models/linkai/link_ai_bot.py)
- [models/minimax/minimax_bot.py](models/minimax/minimax_bot.py)
- [models/moonshot/moonshot_bot.py](models/moonshot/moonshot_bot.py)
- [models/openai_compatible_bot.py](models/openai_compatible_bot.py)

</details>



This page details the implementation of Anthropic Claude and Google Gemini bots within the CowAgent framework. It covers the specific API handling for Anthropic's Messages API, including tool use and thinking block sanitization, as well as Google's REST API integration with its strict message cadence and vision capabilities.

## ClaudeAPIBot (Anthropic)

The `ClaudeAPIBot` implements the Anthropic Messages API. It supports text generation, tool use, and optional image generation via OpenAI compatibility.

### Core Implementation
The bot inherits from both `Bot` and `OpenAIImage` [models/claudeapi/claude_api_bot.py:33](). It manages conversation history using `BaiduWenxinSession` [models/claudeapi/claude_api_bot.py:36]().

Key features include:
- **System Prompt Handling**: Extracts the system prompt from the session or configuration and passes it as a top-level `system` parameter in the Anthropic API call [models/claudeapi/claude_api_bot.py:103-120]().
- **Tool Use**: Supports `tool_use` blocks. It parses these blocks from the API response and returns them in a format compatible with the Agent execution engine [models/claudeapi/claude_api_bot.py:146-151]().
- **Error Handling**: Includes specialized retry logic for rate limits (20s sleep) and connection timeouts (5s sleep) [models/claudeapi/claude_api_bot.py:177-190]().
- **Thinking Block Sanitization**: For models supporting reasoning, the bot handles the extraction of text content from multiple content blocks, filtering out non-text types to ensure a clean final reply [models/claudeapi/claude_api_bot.py:142-153]().

### Data Flow: Claude API Request
The following diagram illustrates how internal session messages are transformed and sent to the Anthropic API.

**Claude Message Transformation**
```mermaid
graph TD
    subgraph "InternalState"
        Session["BaiduWenxinSession"]
        Config["Config:character_desc"]
    end

    subgraph "ClaudeAPIBot.reply_text"
        Extract["ExtractSystemRole"]
        Format["FormatMessagesList"]
        Req["BuildJSONPayload"]
    end

    Session -->|messages| Extract
    Config -->|character_desc| Extract
    Extract -->|system_prompt| Req
    Extract -->|user/assistant msgs| Format
    Format --> Req
    Req -->|POST /v1/messages| Anthropic["AnthropicAPI"]
```
Sources: [models/claudeapi/claude_api_bot.py:91-132]()

## GoogleGeminiBot (Google)

The `GoogleGeminiBot` provides integration with Google's Gemini models via the Generative Language REST API. It is designed to handle Gemini's unique requirements, such as strict "user-model" turn alternation.

### Message Sanitization and Cadence
Gemini requires a strict alternating sequence of messages starting with the "user" role. The `GoogleGeminiBot` implements `filter_messages` to enforce this:
1. It iterates through the session history in reverse [models/gemini/google_gemini_bot.py:128]().
2. It drops consecutive messages from the same role to maintain the `user` -> `model` -> `user` cadence [models/gemini/google_gemini_bot.py:134-141]().
3. It maps the internal `assistant` role to Gemini's `model` role [models/gemini/google_gemini_bot.py:110-111]().

### Vision and Inline Data
The bot supports multimodal inputs by extracting image paths from text using regex [models/gemini/google_gemini_bot.py:147](). These images are converted into `inlineData` blocks containing base64-encoded data and the appropriate MIME type [models/gemini/google_gemini_bot.py:171-183]().

### Technical Components
| Component | Function |
| :--- | :--- |
| `reply` | Entry point; filters messages and handles safety rating warnings [models/gemini/google_gemini_bot.py:53-96]() |
| `_convert_to_gemini_messages` | Maps internal roles to `user`/`model` and wraps content in `parts` [models/gemini/google_gemini_bot.py:105-120]() |
| `_build_image_inline_part` | Reads local files and encodes them for Gemini's multimodal API [models/gemini/google_gemini_bot.py:159-186]() |

Sources: [models/gemini/google_gemini_bot.py:29-186]()

## Comparison of Implementation Details

The table below highlights the differences in how these two providers are handled within the codebase.

| Feature | ClaudeAPIBot | GoogleGeminiBot |
| :--- | :--- | :--- |
| **Session Class** | `BaiduWenxinSession` | `ChatGPTSession` |
| **API Base** | `https://api.anthropic.com/v1` | `https://generativelanguage.googleapis.com` |
| **System Role** | Passed as `system` parameter | Treated as `user` or filtered |
| **Assistant Role** | `assistant` | `model` |
| **Tool Block Type** | `tool_use` / `tool_result` | `functionCall` (via `call_with_tools`) |
| **Vision Format** | Base64 in content blocks | `inlineData` in parts |

Sources: [models/claudeapi/claude_api_bot.py:36-110](), [models/gemini/google_gemini_bot.py:33-120]()

## Legacy Support: claude_ai_bot
The codebase contains references to legacy implementations which historically used different methods (such as Slack-based bridging) to access Claude. For modern API-based access, `ClaudeAPIBot` is the standard implementation.

## Multimodal Handling
Both bots implement logic to bridge "Natural Language Space" (where a user mentions an image) to "Code Entity Space" (where the bot must fetch and encode the file).

**Multimodal Data Flow**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserMsg["User: 'Analyze this [图片: /path/to/img.jpg]'"]
    end

    subgraph "GoogleGeminiBot_Processing"
        Regex["_extract_image_paths_from_text"]
        Loader["_build_image_inline_part"]
        Base64["base64.b64encode"]
    end

    subgraph "CodeEntitySpace"
        File["OS_FileSystem"]
        GeminiJSON["Gemini_parts:inlineData"]
    end

    UserMsg --> Regex
    Regex -->|Path| Loader
    Loader -->|Read| File
    File -->|Bytes| Base64
    Base64 --> GeminiJSON
```
Sources: [models/gemini/google_gemini_bot.py:144-183](), [models/claudeapi/claude_api_bot.py:33]()

---

# Page: LinkAI Platform

# LinkAI Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/knowledge/index.mdx](docs/knowledge/index.mdx)
- [models/claudeapi/claude_api_bot.py](models/claudeapi/claude_api_bot.py)
- [models/dashscope/dashscope_bot.py](models/dashscope/dashscope_bot.py)
- [models/doubao/doubao_bot.py](models/doubao/doubao_bot.py)
- [models/gemini/google_gemini_bot.py](models/gemini/google_gemini_bot.py)
- [models/linkai/link_ai_bot.py](models/linkai/link_ai_bot.py)
- [models/minimax/minimax_bot.py](models/minimax/minimax_bot.py)
- [models/moonshot/moonshot_bot.py](models/moonshot/moonshot_bot.py)
- [models/openai_compatible_bot.py](models/openai_compatible_bot.py)
- [plugins/linkai/README.md](plugins/linkai/README.md)
- [plugins/linkai/config.json.template](plugins/linkai/config.json.template)
- [plugins/linkai/linkai.py](plugins/linkai/linkai.py)
- [plugins/linkai/midjourney.py](plugins/linkai/midjourney.py)
- [plugins/linkai/summary.py](plugins/linkai/summary.py)
- [plugins/linkai/utils.py](plugins/linkai/utils.py)

</details>



The LinkAI Platform integration provides a suite of advanced capabilities including a specialized agent-mode model (`LinkAIBot`), a comprehensive plugin for Midjourney image generation and document summarization, and a cloud management client for remote configuration and monitoring.

## LinkAIBot and Agent Mode

`LinkAIBot` is the core model implementation for the LinkAI platform. It inherits from `Bot` and `OpenAICompatibleBot` to leverage standardized tool-calling and session management [models/linkai/link_ai_bot.py:22]().

### LLM Adapter and Tool Calling
`LinkAIBot` uses `LinkAISessionManager` to maintain conversation history [models/linkai/link_ai_bot.py:29](). It implements `get_api_config` to provide the necessary credentials and base URL (`https://api.link-ai.tech/v1`) for the `OpenAICompatibleBot` mixin [models/linkai/link_ai_bot.py:32-42]().

The bot handles two primary message types:
*   **TEXT**: Processed via `_chat`, which prepares a request body containing `app_code`, `messages`, and metadata like `session_id` and `channel_type` [models/linkai/link_ai_bot.py:45-46, 100-111]().
*   **IMAGE_CREATE**: Routes to `create_img` if `text_to_image` is enabled in the configuration [models/linkai/link_ai_bot.py:47-56]().

### App Code and Group Mapping
A key feature of the LinkAI platform is the ability to route requests to specific "Apps" hosted on the platform using an `app_code`.
1.  The bot first checks for a group-specific mapping via `_find_group_mapping_code` [models/linkai/link_ai_bot.py:80]().
2.  If no group mapping exists, it falls back to the `app_code` provided in the context or the global `linkai_app_code` config [models/linkai/link_ai_bot.py:81]().
3.  For specialized document conversations, a `file_id` is included in the request body to ground the model's responses in specific uploaded content [models/linkai/link_ai_bot.py:132-134]().

**LinkAI Bot Request Flow**
```mermaid
graph TD
    subgraph "Bridge Layer"
        Context["Context (bridge/context.py)"]
    end

    subgraph "LinkAIBot (models/linkai/link_ai_bot.py)"
        Reply["reply()"]
        Chat["_chat()"]
        Sess["LinkAISessionManager"]
        Comp["OpenAICompatibleBot"]
    end

    subgraph "External API"
        API["LinkAI API (/v1/chat/completions)"]
    end

    Context --> Reply
    Reply --> Chat
    Chat -->|query| Sess
    Sess -->|messages| Chat
    Chat -->|app_code + messages| API
    Comp -.->|provides| Chat
```
Sources: [models/linkai/link_ai_bot.py:22-156](), [models/openai_compatible_bot.py:18-49]()

## LinkAI Plugin

The `LinkAI` plugin (`plugins/linkai/linkai.py`) is a high-priority handler (`desire_priority=99`) that intercepts messages for knowledge base routing, Midjourney tasks, and document summarization [plugins/linkai/linkai.py:15-22]().

### Midjourney Image Generation (`MJBot`)
`MJBot` manages the lifecycle of Midjourney tasks by polling the LinkAI backend.
*   **Task Identification**: `judge_mj_task_type` uses prefixes like `$mj`, `$mju`, `$mjv`, and `$mjr` to determine the operation [plugins/linkai/midjourney.py:81-105]().
*   **Modes**: It supports `FAST` and `RELAX` modes. The `_fetch_mode` helper parses the prompt for `--relax` or `--fast` flags [plugins/linkai/midjourney.py:39-42, 233-239]().
*   **Task Lifecycle**:
    1.  **Submission**: `generate` or `do_operate` sends a request to `/v1/img/midjourney/generate` or `/operate` [plugins/linkai/midjourney.py:189-202]().
    2.  **Polling**: The bot tracks task IDs and polls for completion status (`PENDING`, `FINISHED`, `EXPIRED`, `ABORTED`) [plugins/linkai/midjourney.py:29-37]().

### Document Summarization and LinkSummary Mode
The `LinkSummary` component handles file and URL processing [plugins/linkai/summary.py:8-10]().
*   **Summarization**: When a file (PDF, Docx, etc.) or a WeChat article URL is received, the plugin calls `summary_file` or `summary_url` [plugins/linkai/linkai.py:51-86]().
*   **LinkSummary Conversation**: After summarization, the plugin stores a `summary_id` in `USER_FILE_MAP`. If the user sends "开启对话" (Start Conversation), the plugin retrieves a `file_id` via `summary_chat` and enters a specialized mode where all subsequent text is routed to the `LINKAI` bot with that `file_id` attached [plugins/linkai/linkai.py:99-124]().

**LinkAI Plugin Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message / File / URL"]
        SumReply["Summary + '开启对话' Prompt"]
        ChatReply["Q&A about Document"]
    end

    subgraph "Code Entity Space"
        LPlugin["LinkAI (plugins/linkai/linkai.py)"]
        LSum["LinkSummary (plugins/linkai/summary.py)"]
        MJ["MJBot (plugins/linkai/midjourney.py)"]
        UFM["USER_FILE_MAP (plugins/linkai/linkai.py)"]
        
        LPlugin -->|on_handle_context| LSum
        LPlugin -->|on_handle_context| MJ
        LSum -->|returns summary_id| UFM
        UFM -->|provides file_id| LPlugin
        LPlugin -->|routes to LinkAIBot| ChatReply
    end
    
    UserMsg --> LPlugin
    LSum --> SumReply
```
Sources: [plugins/linkai/linkai.py:37-129](), [plugins/linkai/midjourney.py:19-105](), [plugins/linkai/summary.py:12-67]()

## Administrative Commands

The plugin provides administrative controls for managing the LinkAI integration within chat channels [plugins/linkai/linkai.py:131]().

| Command | Description | Permission |
| :--- | :--- | :--- |
| `$linkai open/close` | Globally enable or disable LinkAI conversation features [plugins/linkai/linkai.py:138-151](). | Admin |
| `$linkai app {code}` | Bind the current group chat to a specific LinkAI App Code [plugins/linkai/linkai.py:153-171](). | Admin |
| `$mj open/close` | Toggle Midjourney image generation capabilities [plugins/linkai/midjourney.py:120-132](). | Admin |

Sources: [plugins/linkai/linkai.py:131-171](), [plugins/linkai/midjourney.py:106-132]()

## Voice Services

LinkAI provides integrated voice processing via the `LinkAIVoice` class [voice/linkai/linkai_voice.py:15-18]().

*   **Speech-to-Text (STT)**: The `voiceToText` method handles audio file uploads to the `/v1/audio/transcriptions` endpoint [voice/linkai/linkai_voice.py:19-53]().
*   **Text-to-Speech (TTS)**: The `textToVoice` method converts text to audio using the `/v1/audio/speech` endpoint, supporting specific `tts_voice_id` configurations [voice/linkai/linkai_voice.py:55-84]().

Sources: [voice/linkai/linkai_voice.py:15-84]()

---

# Page: Voice and Media Processing

# Voice and Media Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [channel/wechatcom/README.md](channel/wechatcom/README.md)
- [channel/wechatcom/wechatcomapp_channel.py](channel/wechatcom/wechatcomapp_channel.py)
- [channel/wechatcom/wechatcomapp_client.py](channel/wechatcom/wechatcomapp_client.py)
- [channel/wechatcom/wechatcomapp_message.py](channel/wechatcom/wechatcomapp_message.py)
- [common/utils.py](common/utils.py)
- [plugins/tool/README.md](plugins/tool/README.md)
- [plugins/tool/config.json.template](plugins/tool/config.json.template)
- [plugins/tool/tool.py](plugins/tool/tool.py)
- [requirements-optional.txt](requirements-optional.txt)
- [requirements.txt](requirements.txt)
- [tests/test_robustness_fixes.py](tests/test_robustness_fixes.py)
- [tests/test_youdao_translator.py](tests/test_youdao_translator.py)
- [translate/baidu/baidu_translate.py](translate/baidu/baidu_translate.py)
- [translate/factory.py](translate/factory.py)
- [translate/translator.py](translate/translator.py)
- [translate/youdao/youdao_translate.py](translate/youdao/youdao_translate.py)
- [voice/audio_convert.py](voice/audio_convert.py)
- [voice/azure/config.json.template](voice/azure/config.json.template)
- [voice/edge/edge_voice.py](voice/edge/edge_voice.py)
- [voice/elevent/elevent_voice.py](voice/elevent/elevent_voice.py)
- [voice/factory.py](voice/factory.py)

</details>



The Voice subsystem in CowAgent provides a unified interface for Speech-to-Text (STT) and Text-to-Speech (TTS) capabilities across multiple cloud and offline providers. It handles the complexities of audio format conversion, sampling rate matching, and provider-specific API protocols, allowing the bot to interact using voice messages across various communication channels.

## Core Architecture

The voice system is built around a factory pattern that abstracts the underlying provider. The `Bridge` interacts with these providers through the `Voice` abstract base class, ensuring that adding a new voice service does not require changes to the core message pipeline.

### Voice Factory and Abstract Class
The `VoiceFactory` is the entry point for creating voice instances based on the `voice_type` defined in the system configuration [voice/factory.py:6-73](). Every provider implementation inherits from the `Voice` class [voice/voice.py:6-7]() and must implement two primary methods:
*   `voiceToText(voice_file)`: Converts an audio file into a `Reply` object of type `TEXT` [voice/elevent/elevent_voice.py:21-22]().
*   `textToVoice(text)`: Converts a string into an audio file, returning a `Reply` object of type `VOICE` [voice/elevent/elevent_voice.py:24-33]().

### Audio Conversion Utilities
Since different channels (e.g., WeChat, Feishu) and different providers (e.g., Baidu, OpenAI) use varying audio formats (SILK, WAV, MP3, AMR), the `audio_convert` utility provides essential transformation functions.

| Function | Description | Implementation Detail |
| :--- | :--- | :--- |
| `any_to_wav` | Converts any format to WAV | Sets 16000Hz sample rate and mono channel for provider compatibility [voice/audio_convert.py:65-85](). |
| `any_to_mp3` | Converts any format to MP3 | Uses `pydub` for export [voice/audio_convert.py:49-63](). |
| `any_to_sil` | Converts any format to SILK | Uses `pysilk` to encode for WeChat compatibility [voice/audio_convert.py:87-106](). |
| `any_to_amr` | Converts any format to AMR | Sets 8000Hz sample rate for WeCom app channel support [voice/audio_convert.py:108-123](). |
| `split_audio` | Segments long audio files | Splits files into chunks (default 60s) for API limit compliance [voice/audio_convert.py:134-156](). |

**Sources:** [voice/factory.py:1-74](), [voice/audio_convert.py:1-157](), [channel/wechatcom/wechatcomapp_channel.py:23-23]().

## Voice Processing Workflow

The following diagram illustrates how a voice message is processed from a channel through the voice subsystem and back.

### Voice Message Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space (Audio/Text)"
        A["User Voice (.silk/.amr)"]
        H["Bot Voice (.mp3/.wav/.amr)"]
    end

    subgraph "Code Entity Space (voice/)"
        B["ChatChannel.handle_voice()"]
        C["Bridge.fetch_voice_to_text()"]
        D["VoiceFactory.create_voice()"]
        E["Voice.voiceToText()"]
        F["audio_convert.any_to_wav()"]
        G["Voice.textToVoice()"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> E
    E -- "Returns Reply(TEXT)" --> C
    
    C -- "LLM Logic" --> G
    G -- "Returns Reply(VOICE)" --> H
```
**Sources:** [voice/factory.py:6-73](), [voice/audio_convert.py:65-85](), [voice/elevent/elevent_voice.py:21-33](), [channel/wechatcom/wechatcomapp_channel.py:86-115]().

## Multi-Provider Architecture

CowAgent supports a wide array of providers, ranging from global cloud services to local offline engines. Each provider is encapsulated in its own directory within `voice/`.

### System Component Mapping
The diagram below maps system requirements to specific code entities within the voice subsystem.

```mermaid
graph LR
    subgraph "Provider Logic"
        direction TB
        OpenAI["OpenaiVoice (voice/openai/)"]
        Baidu["BaiduVoice (voice/baidu/)"]
        Ali["AliVoice (voice/ali/)"]
        Eleven["ElevenLabsVoice (voice/elevent/)"]
        Offline["PyttsVoice (voice/pytts/)"]
        Edge["EdgeVoice (voice/edge/)"]
    end

    subgraph "Infrastructure"
        VF["create_voice (voice/factory.py)"]
        AC["audio_convert.py"]
        TD["TmpDir (common/tmp_dir.py)"]
    end

    VF --> OpenAI
    VF --> Baidu
    VF --> Ali
    VF --> Eleven
    VF --> Offline
    VF --> Edge

    Ali -.-> AC
    Eleven -.-> TD
    Offline -.-> TD
```

### Provider Comparison Overview

| Provider | Key Implementation | STT Support | TTS Support | Notable Features |
| :--- | :--- | :---: | :---: | :--- |
| **OpenAI** | `OpenaiVoice` | Yes | Yes | Uses `whisper-1` and `tts-1` models [voice/factory.py:20-23](). |
| **ElevenLabs** | `ElevenLabsVoice` | No | Yes | High-quality multilingual TTS via `eleven_multilingual_v2` [voice/elevent/elevent_voice.py:25-33](). |
| **Azure** | `AzureVoice` | Yes | Yes | Configurable neural voices via `azure_voice.py` [voice/factory.py:28-31](). |
| **Edge** | `EdgeVoice` | No | Yes | Free online TTS using Microsoft Edge's service [voice/factory.py:45-48](). |
| **Offline** | `PyttsVoice` | No | Yes | Cross-platform offline TTS via `pyttsx3` [voice/factory.py:24-27](). |
| **Baidu** | `BaiduVoice` | Yes | Yes | Standard Baidu ASR/TTS support [voice/factory.py:12-15](). |

### Media Handling in Channels
Channels like `WechatComAppChannel` utilize these utilities to manage media uploads. For example, voice replies are converted to `.amr` using `any_to_amr` and split into 60-second segments via `split_audio` before being uploaded to WeChat's media servers [channel/wechatcom/wechatcomapp_channel.py:86-115](). Similarly, images are automatically compressed via `compress_imgfile` if they exceed the 10MB limit [channel/wechatcom/wechatcomapp_channel.py:116-127](), and WEBP images are converted to PNG [channel/wechatcom/wechatcomapp_channel.py:128-133]().

## Translation Subsystem
The codebase also includes a translation layer, often used in conjunction with voice processing for multilingual support. The `Translator` factory creates instances for providers like Baidu and Youdao [translate/factory.py:1-20]().
*   **Baidu Translator**: Implements `translate` using MD5 signing and standard API endpoints [translate/baidu/baidu_translate.py:12-46]().

For details on specific provider configurations and authentication, see [Voice Provider Implementations](#6.1).

**Sources:** [voice/factory.py:12-73](), [voice/elevent/elevent_voice.py:1-33](), [channel/wechatcom/wechatcomapp_channel.py:86-150](), [common/utils.py:22-38](), [translate/baidu/baidu_translate.py:12-50]().

---

# Page: Voice Provider Implementations

# Voice Provider Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [channel/channel.py](channel/channel.py)
- [plugins/tool/README.md](plugins/tool/README.md)
- [plugins/tool/config.json.template](plugins/tool/config.json.template)
- [plugins/tool/tool.py](plugins/tool/tool.py)
- [requirements-optional.txt](requirements-optional.txt)
- [requirements.txt](requirements.txt)
- [tests/test_youdao_translator.py](tests/test_youdao_translator.py)
- [translate/__init__.py](translate/__init__.py)
- [translate/baidu/__init__.py](translate/baidu/__init__.py)
- [translate/baidu/baidu_translate.py](translate/baidu/baidu_translate.py)
- [translate/factory.py](translate/factory.py)
- [translate/translator.py](translate/translator.py)
- [translate/youdao/__init__.py](translate/youdao/__init__.py)
- [translate/youdao/youdao_translate.py](translate/youdao/youdao_translate.py)
- [voice/ali/ali_api.py](voice/ali/ali_api.py)
- [voice/ali/ali_voice.py](voice/ali/ali_voice.py)
- [voice/ali/config.json.template](voice/ali/config.json.template)
- [voice/azure/azure_voice.py](voice/azure/azure_voice.py)
- [voice/azure/config.json.template](voice/azure/config.json.template)
- [voice/baidu/baidu_voice.py](voice/baidu/baidu_voice.py)
- [voice/edge/edge_voice.py](voice/edge/edge_voice.py)
- [voice/elevent/elevent_voice.py](voice/elevent/elevent_voice.py)
- [voice/factory.py](voice/factory.py)
- [voice/google/google_voice.py](voice/google/google_voice.py)
- [voice/linkai/linkai_voice.py](voice/linkai/linkai_voice.py)
- [voice/openai/openai_voice.py](voice/openai/openai_voice.py)
- [voice/pytts/pytts_voice.py](voice/pytts/pytts_voice.py)
- [voice/tencent/config.json.template](voice/tencent/config.json.template)
- [voice/tencent/tencent_voice.py](voice/tencent/tencent_voice.py)
- [voice/xunfei/config.json.template](voice/xunfei/config.json.template)
- [voice/xunfei/xunfei_asr.py](voice/xunfei/xunfei_asr.py)
- [voice/xunfei/xunfei_tts.py](voice/xunfei/xunfei_tts.py)
- [voice/xunfei/xunfei_voice.py](voice/xunfei/xunfei_voice.py)

</details>



The CowAgent voice subsystem provides a pluggable architecture for Speech-to-Text (STT) and Text-to-Speech (TTS) capabilities. It supports a wide range of cloud providers and offline solutions, allowing the agent to interact via voice messages across various communication channels.

## Core Architecture and Factory

The voice system is managed by a factory pattern that instantiates specific provider implementations based on the `voice_type` configuration. Every voice provider inherits from the `Voice` abstract base class and implements `voiceToText` and `textToVoice` methods.

### Voice Generation Flow

The following diagram illustrates how the `create_voice` function bridges the configuration space to specific code entities.

**Diagram: Voice Provider Resolution**
```mermaid
graph TD
    subgraph "Natural Language Space (Config)"
        C["config.json: voice_type"]
    end

    subgraph "Code Entity Space (voice/)"
        F["voice.factory.create_voice()"]
        V["Voice (Abstract Base)"]
        
        OV["OpenaiVoice"]
        BV["BaiduVoice"]
        AV["AzureVoice"]
        LV["LinkAIVoice"]
        EV["EdgeVoice"]
        XV["XunfeiVoice"]
        MV["MinimaxVoice"]
        TV["TencentVoice"]
        ALV["AliVoice"]
        ZV["ZhipuAIVoice"]
        DSV["DashScopeVoice"]
    end

    C -->|"baidu"| F
    C -->|"openai"| F
    C -->|"minimax"| F
    C -->|"tencent"| F
    C -->|"ali"| F
    C -->|"zhipu"| F
    C -->|"dashscope"| F
    
    F -->|"instantiates"| OV
    F -->|"instantiates"| BV
    F -->|"instantiates"| AV
    F -->|"instantiates"| LV
    F -->|"instantiates"| EV
    F -->|"instantiates"| XV
    F -->|"instantiates"| MV
    F -->|"instantiates"| TV
    F -->|"instantiates"| ALV
    F -->|"instantiates"| ZV
    F -->|"instantiates"| DSV
    
    OV -.->|"implements"| V
    BV -.->|"implements"| V
    AV -.->|"implements"| V
    MV -.->|"implements"| V
```
**Sources:** [voice/factory.py:6-73](), [voice/voice.py:1-20]()

---

## OpenAI Implementation

The OpenAI implementation utilizes the Whisper model for STT and the TTS-1/TTS-1-HD models for speech synthesis. Unlike the chat bots, this implementation calls the HTTP endpoints directly via `requests`.

- **STT (Whisper):** Sends audio files to the `{api_base}/audio/transcriptions` endpoint. It defaults to the `gpt-4o-mini-transcribe` or `whisper-1` model [voice/openai/openai_voice.py:24-36]().
- **TTS:** Uses the `{api_base}/audio/speech` endpoint. It supports configurable models (defaulting to `tts-1`) and voices (defaulting to `alloy`) via the `text_to_voice_model` and `tts_voice_id` settings [voice/openai/openai_voice.py:58-68]().

**Sources:** [voice/openai/openai_voice.py:14-80]()

---

## Baidu Cloud Implementation

The `BaiduVoice` provider uses the Baidu `AipSpeech` SDK for standard requests and raw HTTP calls for long-text synthesis.

### Key Features
- **Thread-Safe Token Caching:** Implements a `_token_lock` and expiration check in `_get_access_token` to reuse access tokens across threads [voice/baidu/baidu_voice.py:53-80]().
- **Dual-Path TTS:** 
    - **Short Text:** If the GBK-encoded length is $\le 1024$ bytes, it uses the SDK `synthesis` method [voice/baidu/baidu_voice.py:154-166]().
    - **Long Text:** For longer inputs, it triggers an asynchronous task via `_long_text_synthesis`, polling the `query` URL until `task_status` is `Success` [voice/baidu/baidu_voice.py:95-149]().
- **ASR:** Uses `get_pcm_from_wav` to convert audio before calling `self.client.asr` [voice/baidu/baidu_voice.py:82-93]().

**Sources:** [voice/baidu/baidu_voice.py:23-175]()

---

## Azure Cognitive Services

The `AzureVoice` implementation leverages the `azure.cognitiveservices.speech` SDK.

- **Language Auto-Detection:** If `auto_detect` is enabled, it uses the `langid` library to classify the input text and maps it to a neural voice (e.g., `zh-CN-XiaozhenNeural`, `en-US-JacobNeural`) defined in its local `config.json` [voice/azure/azure_voice.py:72-82]().
- **Recognition:** Uses `speech_recognizer.recognize_once()` for STT [voice/azure/azure_voice.py:59-70]().
- **Configuration:** Requires `azure_voice_api_key` and `azure_voice_region` from the global configuration [voice/azure/azure_voice.py:51-53]().

**Sources:** [voice/azure/azure_voice.py:26-95]()

---

## Alibaba (Aliyun) Implementation

The `AliVoice` provider implements the Alibaba Cloud New Engine (NLS) protocols.

- **Authentication:** Uses `AliyunTokenGenerator` to retrieve tokens using `qwen_access_key_id` and `qwen_access_key_secret` [voice/ali/ali_voice.py:44-45]().
- **Data Flow:** 
    - `voiceToText`: Converts audio to PCM format using `get_pcm_from_wav` before calling `speech_to_text_aliyun` [voice/ali/ali_voice.py:79-80]().
    - `textToVoice`: Sanitizes input text using regex to remove unsupported characters before calling `text_to_speech_aliyun` [voice/ali/ali_voice.py:57-61]().

**Sources:** [voice/ali/ali_voice.py:28-106]()

---

## iFlytek (Xunfei) Implementation

The Xunfei implementation uses WebSocket-based streaming for both ASR and TTS.

- **ASR (Speech-to-Text):** The `XunfeiVoice` class wraps `xunfei_asr` which establishes a WebSocket connection, sending audio in chunks and parsing the result with `on_message` [voice/xunfei/xunfei_voice.py:32-37]().
- **TTS (Text-to-Speech):** Uses the `xunfei_tts` implementation to stream audio back from the provider [voice/xunfei/xunfei_voice.py:42-47]().

**Sources:** [voice/xunfei/xunfei_voice.py:1-50]()

---

## Specialized and Offline Providers

| Provider | Implementation Details | File Reference |
| :--- | :--- | :--- |
| **Google** | Uses `speech_recognition` library for STT (`recognize_google`) and `gTTS` for TTS. | [voice/google/google_voice.py:16-47]() |
| **ElevenLabs** | Neural TTS using the `ElevenLabs` client. Supports the `eleven_multilingual_v2` model. | [voice/elevent/elevent_voice.py:16-33]() |
| **Pytts (Offline)** | Uses `pyttsx3`. On Windows, it uses SAPI5; on Linux, it uses `espeak`. Includes logic to handle non-blocking `iterate()` loops on Linux to ensure the file is written before returning. | [voice/pytts/pytts_voice.py:17-64]() |
| **MiniMax** | Implements TTS and STT via the MiniMax voice APIs. | [voice/minimax/minimax_voice.py:1-60]() |
| **Edge TTS** | Uses Microsoft Edge's online TTS service. | [voice/edge/edge_voice.py:1-48]() |
| **Tencent** | Implements Tencent Cloud's voice services. | [voice/tencent/tencent_voice.py:1-56]() |
| **Zhipu AI** | Implements voice services using Zhipu AI's API. | [voice/zhipuai/zhipuai_voice.py:1-68]() |

---

## Translation Subsystem

The translation subsystem follows a similar factory pattern to the voice subsystem.

- **Baidu Translate:** Implements the `BaiduTranslator` using the Baidu Translate Open API. It calculates an MD5 salt for authentication [translate/baidu/baidu_translate.py:1-40]().
- **Youdao Translate:** Implements the `YoudaoTranslator` using Youdao's translation service [translate/youdao/youdao_translate.py:1-35]().

**Sources:** [translate/factory.py:1-25](), [translate/translator.py:1-15]()

---

## Data Flow: Text to Voice

This diagram tracks the execution path when the system converts a bot's text reply into a voice file for delivery to a channel.

**Diagram: TTS Execution Pipeline**
```mermaid
sequenceDiagram
    participant B as Bridge
    participant VF as VoiceFactory
    participant VP as VoiceProvider (e.g. BaiduVoice)
    participant TD as TmpDir
    participant API as External Provider API

    B->>VF: create_voice(voice_type)
    VF-->>B: return VoiceInstance
    B->>VP: textToVoice(text)
    
    alt Short Text (<= 1024 bytes)
        VP->>API: SDK synthesis(text)
    else Long Text (> 1024 bytes)
        VP->>API: POST /tts/v1/create (task_id)
        loop Poll Status
            VP->>API: POST /tts/v1/query
        end
    end
    
    API-->>VP: binary_audio_data
    
    VP->>TD: path()
    TD-->>VP: "tmp/reply-123.mp3"
    VP->>VP: write binary to file
    
    VP-->>B: Reply(ReplyType.VOICE, "tmp/reply-123.mp3")
```
**Sources:** [voice/baidu/baidu_voice.py:151-175](), [voice/baidu/baidu_voice.py:95-149](), [bridge/reply.py:7-12]()

---

# Page: Built-in Plugins

# Built-in Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bridge/context.py](bridge/context.py)
- [common/expired_dict.py](common/expired_dict.py)
- [plugins/README.md](plugins/README.md)
- [plugins/config.json.template](plugins/config.json.template)
- [plugins/dungeon/README.md](plugins/dungeon/README.md)
- [plugins/dungeon/dungeon.py](plugins/dungeon/dungeon.py)
- [plugins/finish/finish.py](plugins/finish/finish.py)
- [plugins/godcmd/README.md](plugins/godcmd/README.md)
- [plugins/godcmd/godcmd.py](plugins/godcmd/godcmd.py)
- [plugins/hello/hello.py](plugins/hello/hello.py)
- [plugins/plugin_manager.py](plugins/plugin_manager.py)
- [plugins/role/README.md](plugins/role/README.md)
- [plugins/role/role.py](plugins/role/role.py)
- [plugins/role/roles.json](plugins/role/roles.json)

</details>



CowAgent features a robust, bundled plugin ecosystem designed to extend the bot's functionality without modifying the core message pipeline. Plugins hook into the system via an event-driven architecture, allowing them to intercept, modify, or respond to messages before they reach the LLM or before they are sent back to the user [plugins/README.md:42-51]().

### Plugin Architecture Overview

The plugin system is managed by the `PluginManager` singleton [plugins/plugin_manager.py:36-38](). Plugins are registered using the `@plugins.register` decorator [plugins/plugin_manager.py:46-64]() and interact with the system through `EventContext` objects [plugins/event.py:43-47]().

**Plugin Execution Flow**
The table below describes the primary components involved in the plugin lifecycle.

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Manager** | `PluginManager` | Handles scanning, loading, and priority sorting of plugins [plugins/plugin_manager.py:37-161](). |
| **Base Class** | `Plugin` | The abstract base class all plugins must inherit from [plugins/plugin.py:7-11](). |
| **Event Bus** | `Event` | Enum defining hooks like `ON_HANDLE_CONTEXT` and `ON_SEND_REPLY` [plugins/event.py:6-25](). |
| **Action Control** | `EventAction` | Controls if a message continues to the next plugin or breaks the chain [plugins/event.py:30-34](). |

**Natural Language to Code Mapping: Message Pipeline**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserMsg["User sends 'Hello'"]
        BotReply["Bot replies 'Hi'"]
    end

    subgraph "CodeEntitySpace"
        Channel["ChatChannel"]
        PM["PluginManager"]
        EC["EventContext"]
        
        subgraph "PluginHooks"
            H1["ON_HANDLE_CONTEXT"]
            H2["ON_DECORATE_REPLY"]
            H3["ON_SEND_REPLY"]
        end
    end

    UserMsg --> Channel
    Channel -->|creates| EC
    EC --> PM
    PM --> H1
    H1 -->|Bot Logic| H2
    H2 --> H3
    H3 --> Channel
    Channel --> BotReply
```
Sources: [plugins/plugin_manager.py:37-161](), [plugins/event.py:6-56](), [plugins/README.md:157-169]()

---

### Administrative Plugins
Administrative plugins provide the command-and-control interface for the bot. They typically use specific prefixes (like `#` or `/`) to distinguish commands from natural language.

*   **Godcmd**: The primary management plugin. It implements a two-tier command system: `COMMANDS` for general users (e.g., `#help`, `#reset`) and `ADMIN_COMMANDS` for authenticated administrators (e.g., `#stop`, `#reconf`, `#installp`) [plugins/godcmd/godcmd.py:20-134](). It handles admin authentication via a password-based `#auth` command [plugins/godcmd/godcmd.py:30-34]().
*   **CowCli**: A specialized management plugin that provides `/` prefix commands for managing skills, context, knowledge bases, and configurations.
*   **Finish**: A catch-all safety plugin with the lowest priority (`-999`). It intercepts any message starting with the plugin trigger prefix (default `$`) that wasn't handled by other plugins [plugins/finish/finish.py:11-38]().

For details, see [Administrative Plugins](#7.1).

Sources: [plugins/godcmd/godcmd.py:20-134](), [plugins/finish/finish.py:11-38]()

---

### Content and Behavior Plugins
These plugins modify how the bot perceives its identity or how it interacts with specific game-like or utility scenarios.

*   **Role**: Enables persona injection by setting the `system_prompt` in the bot's session [plugins/role/role.py:16-22](). It supports fuzzy matching for role names and loads definitions from `roles.json` [plugins/role/role.py:106-125]().
*   **Dungeon**: Transforms the bot into a text-adventure StoryTeller [plugins/dungeon/dungeon.py:15-41](). It uses an `ExpiredDict` to manage active game sessions and handle automatic cleanup [plugins/dungeon/dungeon.py:58-62]().
*   **Hello**: Handles welcome messages for new group members (`JOIN_GROUP`), group exits (`EXIT_GROUP`), and "pat-pat" interactions (`PATPAT`) [plugins/hello/hello.py:45-88]().
*   **Banwords & Keyword**: Provide content filtering using `WordsSearch` and automated replies triggered by specific keywords.

**System Entity Mapping: Role & Behavior Logic**

```mermaid
graph LR
    subgraph "LogicEntities"
        RP["RolePlay"]
        ST["StoryTeller"]
        ED["ExpiredDict"]
        HP["Hello"]
    end

    subgraph "DataStorage"
        RJ["roles.json"]
        PC["plugins/config.json"]
        CT["ContextType"]
    end

    RP -->|loads| RJ
    ST -->|uses| ED
    HP -->|checks| CT
    HP -->|reads| PC
```
Sources: [plugins/role/role.py:16-43](), [plugins/dungeon/dungeon.py:15-62](), [common/expired_dict.py:4-7](), [plugins/hello/hello.py:45-55]()

For details, see [Content and Behavior Plugins](#7.2).

---

### Tool Plugin (chatgpt-tool-hub)
The `Tool` plugin serves as the bridge to the `chatgpt-tool-hub` ecosystem. It allows the bot to utilize external tools like Python interpreters, web search, and terminal access.

*   **Triggers**: Typically uses the `$` prefix (configurable via `plugin_trigger_prefix`) to manually invoke tools.
*   **Safety**: Implements features like `terminal_nsfc_filter` and `think_depth` limits to ensure safe execution environment.
*   **Modes**: Supports "Pure Mode" for direct tool usage and "Multi-tool Mode" for complex task orchestration via `AppFactory`.

For details, see [Tool Plugin (chatgpt-tool-hub)](#7.3).

Sources: [plugins/README.md:15-20](), [plugins/config.json.template:1-48](), [plugins/role/role.py:140-140]()

---

# Page: Administrative Plugins

# Administrative Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bridge/context.py](bridge/context.py)
- [cli/__init__.py](cli/__init__.py)
- [cli/cli.py](cli/cli.py)
- [cli/commands/context.py](cli/commands/context.py)
- [cli/commands/install.py](cli/commands/install.py)
- [cli/commands/process.py](cli/commands/process.py)
- [cli/commands/skill.py](cli/commands/skill.py)
- [cli/utils.py](cli/utils.py)
- [plugins/banwords/.gitignore](plugins/banwords/.gitignore)
- [plugins/banwords/README.md](plugins/banwords/README.md)
- [plugins/banwords/banwords.txt.template](plugins/banwords/banwords.txt.template)
- [plugins/banwords/config.json.template](plugins/banwords/config.json.template)
- [plugins/cow_cli/cow_cli.py](plugins/cow_cli/cow_cli.py)
- [plugins/dungeon/dungeon.py](plugins/dungeon/dungeon.py)
- [plugins/finish/finish.py](plugins/finish/finish.py)
- [plugins/godcmd/config.json.template](plugins/godcmd/config.json.template)
- [plugins/godcmd/godcmd.py](plugins/godcmd/godcmd.py)
- [plugins/hello/hello.py](plugins/hello/hello.py)
- [plugins/plugin_manager.py](plugins/plugin_manager.py)
- [plugins/role/role.py](plugins/role/role.py)
- [plugins/role/roles.json](plugins/role/roles.json)

</details>



Administrative plugins in CowAgent provide the command-line interface (CLI) and supervisory controls required to manage the bot's runtime behavior, plugin lifecycle, and agent capabilities (skills, knowledge, and configuration) directly through chat interfaces.

## Godcmd (The # Prefix Command System)

`Godcmd` is the primary administrative plugin, designed to handle system-level instructions and plugin management. It distinguishes between general user commands (`COMMANDS`) and privileged administrator commands (`ADMIN_COMMANDS`) [plugins/godcmd/godcmd.py:20-134]().

### Authentication and Roles
*   **User Role**: Any user can access basic commands like `#help`, `#id`, or `#reset` [plugins/godcmd/godcmd.py:21-68]().
*   **Admin Role**: Privileged commands require authentication. Users must use `#auth <password>` in a private chat to become an administrator [plugins/godcmd/godcmd.py:30-34]().
*   **Password Management**: On the first run, if no password is set in `plugins/godcmd/config.json`, the plugin generates a 4-digit temporary password and logs it to the console [plugins/godcmd/godcmd.py:194-198](). Admin user IDs are persisted in the `admin_users` list within the plugin's configuration [plugins/godcmd/godcmd.py:191, 207]().

### Core Functionality
*   **Service Control**: Admins can use `#stop` to set the `isrunning` flag to `False` [plugins/godcmd/godcmd.py:75-77, 209](). When `False`, the plugin intercepts all text messages and breaks the event pipeline to prevent the bot from responding [plugins/godcmd/godcmd.py:217-219]().
*   **Plugin Lifecycle**: It provides commands to `#scanp` (scan for new plugins), `#enablep` (enable), `#disablep` (disable), and `#installp` (install via Git URL or name) [plugins/godcmd/godcmd.py:87-119](). These interact directly with the `PluginManager` singleton [plugins/godcmd/godcmd.py:155]().
*   **Configuration**: The `#reconf` command triggers a reload of the global configuration via `load_config()` [plugins/godcmd/godcmd.py:79-82]().

### Command Execution Flow
`Godcmd` registers with a high priority (`999`) to ensure it intercepts messages before other functional plugins [plugins/godcmd/godcmd.py:177]().

| Command Category | Examples | Purpose |
| :--- | :--- | :--- |
| **General** | `#help`, `#model`, `#id` | Information retrieval and basic session control [plugins/godcmd/godcmd.py:20-68](). |
| **Admin Control** | `#stop`, `#resume`, `#reconf` | Global service state and configuration reloading [plugins/godcmd/godcmd.py:70-86](). |
| **Plugin Admin** | `#plist`, `#installp`, `#reloadp` | Dynamic modification of the plugin ecosystem [plugins/godcmd/godcmd.py:87-129](). |

**Sources:** [plugins/godcmd/godcmd.py:20-134](), [plugins/godcmd/godcmd.py:175-212](), [plugins/plugin_manager.py:37-64]().

---

## CowCli (The / Prefix Chat Command System)

The `CowCli` plugin provides a bridge between the chat interface and the core `cow` command-line utility. It allows users to manage Agent-specific features like Skills and Knowledge without leaving the chat.

### Command Dispatching
The plugin intercepts messages starting with `/` or `cow ` [plugins/cow_cli/cow_cli.py:171-193](). It parses the string into a command and arguments via `_parse_command` [plugins/cow_cli/cow_cli.py:154-170](), then dispatches to internal handlers [plugins/cow_cli/cow_cli.py:134-144]().

### Managed Subsystems
1.  **Skill Management**: Provides `/skill` commands (list, install, search) [plugins/cow_cli/cow_cli.py:34-41](). It interfaces with the `cli/commands/skill.py` logic to handle Git-based or Hub-based installations [cli/commands/skill.py:1-25]().
2.  **Context Management**: Provides `/context` to inspect or clear conversation buffers [plugins/cow_cli/cow_cli.py:59]().
3.  **Knowledge Base**: Manages the personal wiki via `/knowledge` [plugins/cow_cli/cow_cli.py:63]().
4.  **Configuration**: Allows modification of `config.json` settings via `/config` [plugins/cow_cli/cow_cli.py:62]().
5.  **Browser Tool**: Triggers the installation of Playwright and Chromium via `/install-browser` [plugins/cow_cli/cow_cli.py:40](), calling `run_install_browser` in the CLI layer [cli/commands/install.py:103-120]().

### Natural Language to Code Entity Mapping: CowCli Dispatch
This diagram illustrates how a chat string is transformed into a call to the core Agent service layer.

Title: CowCli Command Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Chat Message: '/skill install web_search'"]
    end

    subgraph "Code Entity Space (CowCliPlugin)"
        B["_parse_command()"]
        C["_resolve()"]
        D["_dispatch()"]
    end

    subgraph "CLI Service Layer"
        E["cli/commands/skill.py"]
        F["cli/commands/install.py"]
    end

    A --> B
    B -- "token='skill', args='install web_search'" --> C
    C -- "kind='run'" --> D
    D -- "calls skill.py logic" --> E
    D -- "if cmd is install-browser" --> F
```
**Sources:** [plugins/cow_cli/cow_cli.py:124-153](), [plugins/cow_cli/cow_cli.py:154-193](), [cli/commands/skill.py:28-43](), [cli/commands/install.py:103-120]().

---

## Finish (The Catch-all Plugin)

The `Finish` plugin acts as a terminal node in the plugin pipeline. Its primary role is to handle the `EventAction.BREAK_PASS` logic when a message has been processed by a previous administrative plugin.

*   **Logic**: When a plugin like `Godcmd` or `CowCli` generates a reply, it sets `e_context.action = EventAction.BREAK_PASS` [plugins/godcmd/godcmd.py:229](), [plugins/cow_cli/cow_cli.py:152]().
*   **Effect**: This signals the `PluginManager` to stop traversing the plugin list and prevents the `Bridge` from passing the context to the LLM bot for further generation.

---

## Administrative Data Flow

The following diagram shows how administrative commands interact with the `PluginManager` and the global `Context`.

Title: Administrative Pipeline Interaction
```mermaid
sequenceDiagram
    participant C as ChatChannel
    participant PM as PluginManager
    participant CC as CowCli (Priority 1000)
    participant G as Godcmd (Priority 999)
    participant B as Bridge / Bot

    C->>PM: emit(Event.ON_HANDLE_CONTEXT)
    PM->>CC: on_handle_context(e_context)
    Note over CC: Matches "/" or "cow "?
    alt is CowCli Command
        CC->>CC: _dispatch(cmd, args)
        CC-->>PM: Action: BREAK_PASS
    else No Match
        CC-->>PM: Action: CONTINUE
        PM->>G: on_handle_context(e_context)
        Note over G: Matches "#"?
        alt is Godcmd
            G->>G: on_handle_context()
            G-->>PM: Action: BREAK_PASS
        else No Match
            G-->>PM: Action: CONTINUE
            PM->>B: build_reply(context)
        end
    end
```

### Key Administrative Commands Reference

| Command | Plugin | Level | Description |
| :--- | :--- | :--- | :--- |
| `#auth <pw>` | Godcmd | User | Elevates session to Admin status by matching `password` [plugins/godcmd/godcmd.py:30-34](). |
| `#scanp` | Godcmd | Admin | Triggers `PluginManager.scan_plugins()` to reload modules [plugins/godcmd/godcmd.py:87-90](). |
| `/skill` | CowCli | User | Manages Agent skills via `cli.commands.skill` [plugins/cow_cli/cow_cli.py:38](). |
| `/config` | CowCli | User | Views/Edits `config.json` via the `conf()` utility [plugins/cow_cli/cow_cli.py:38](). |
| `#stop` | Godcmd | Admin | Sets `self.isrunning = False` to pause bot responses [plugins/godcmd/godcmd.py:75-78](). |
| `/install-browser` | CowCli | User | Installs Playwright + Chromium for browser tool [plugins/cow_cli/cow_cli.py:40](). |

**Sources:** [plugins/godcmd/godcmd.py:20-134](), [plugins/cow_cli/cow_cli.py:31-64](), [plugins/plugin_manager.py:114-161]().

---

# Page: Content and Behavior Plugins

# Content and Behavior Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/tools/__init__.py](agent/tools/__init__.py)
- [agent/tools/scheduler/integration.py](agent/tools/scheduler/integration.py)
- [agent/tools/scheduler/scheduler_service.py](agent/tools/scheduler/scheduler_service.py)
- [agent/tools/scheduler/scheduler_tool.py](agent/tools/scheduler/scheduler_tool.py)
- [agent/tools/web_search/__init__.py](agent/tools/web_search/__init__.py)
- [bridge/context.py](bridge/context.py)
- [docs/tools/scheduler.mdx](docs/tools/scheduler.mdx)
- [plugins/banwords/.gitignore](plugins/banwords/.gitignore)
- [plugins/banwords/README.md](plugins/banwords/README.md)
- [plugins/banwords/banwords.py](plugins/banwords/banwords.py)
- [plugins/banwords/banwords.txt.template](plugins/banwords/banwords.txt.template)
- [plugins/banwords/config.json.template](plugins/banwords/config.json.template)
- [plugins/dungeon/dungeon.py](plugins/dungeon/dungeon.py)
- [plugins/finish/finish.py](plugins/finish/finish.py)
- [plugins/godcmd/config.json.template](plugins/godcmd/config.json.template)
- [plugins/godcmd/godcmd.py](plugins/godcmd/godcmd.py)
- [plugins/hello/hello.py](plugins/hello/hello.py)
- [plugins/keyword/keyword.py](plugins/keyword/keyword.py)
- [plugins/plugin.py](plugins/plugin.py)
- [plugins/plugin_manager.py](plugins/plugin_manager.py)
- [plugins/role/role.py](plugins/role/role.py)
- [plugins/role/roles.json](plugins/role/roles.json)
- [skills/skill-creator/SKILL.md](skills/skill-creator/SKILL.md)

</details>



Content and Behavior plugins extend CowAgent by intercepting messages to modify the bot's persona, filtering restricted content, or providing specialized interactive experiences like text adventures. These plugins primarily hook into the `ON_HANDLE_CONTEXT` event to process or respond to user input before it reaches the core LLM logic.

## Plugin Overview and Data Flow

Most content plugins follow a standard pattern: they check if the `ContextType` is `TEXT`, look for a specific trigger prefix (defined by `plugin_trigger_prefix` in `config.json`, defaulting to `$`), and then either modify the `Context` object to influence the LLM or provide an immediate `Reply`.

### Message Handling Lifecycle
The following diagram illustrates how these plugins interact with the `EventContext` during the `ON_HANDLE_CONTEXT` phase.

**Plugin Event Flow**
```mermaid
graph TD
    subgraph "Bridge Pipeline"
        A["ChatChannel._handle"] --> B["Bridge.fetch_reply"]
        B --> C["PluginManager.emit_event(ON_HANDLE_CONTEXT)"]
    end

    subgraph "Content Plugins"
        C --> D["Role Plugin [plugins/role/role.py]"]
        D -- "Modify system_prompt" --> E["Dungeon Plugin [plugins/dungeon/dungeon.py]"]
        E -- "Generate Story Action" --> F["Keyword Plugin [plugins/keyword/keyword.py]"]
        F -- "Direct Match Reply" --> G["Banwords Plugin [plugins/banwords/banwords.py]"]
        G -- "Filter Content" --> H["Finish Plugin [plugins/finish/finish.py]"]
    end

    H --> I["EventAction.BREAK / CONTINUE"]
    I --> J["Bot.reply"]
```
Sources: [plugins/role/role.py:127-139](), [plugins/dungeon/dungeon.py:64-75](), [plugins/keyword/keyword.py:47-52](), [plugins/banwords/banwords.py:60-65]()

---

## Role (Persona Injection)

The `Role` plugin allows users to inject specific personas into the bot by modifying the `system_prompt` of the current session. It manages a library of roles defined in `roles.json`.

- **Key Class**: `Role` [plugins/role/role.py:43]()
- **Key Function**: `on_handle_context` [plugins/role/role.py:127]()
- **Mechanism**: 
    1. Detects triggers like `$角色`, `$role`, or `$设定扮演` [plugins/role/role.py:149-153]().
    2. Uses `difflib.SequenceMatcher` in `get_role` to find the closest matching role name [plugins/role/role.py:106-125]().
    3. Creates a `RolePlay` instance which calls `bot.sessions.build_session(self.sessionid, system_prompt=self.desc)` to persist the persona in the session memory [plugins/role/role.py:16-22]().
    4. Supports role categorization via tags (e.g., `interesting`, `write`, `language`) defined in `roles.json` [plugins/role/roles.json:2-16]().

**Role Interaction Mapping**
```mermaid
sequenceDiagram
    participant U as User
    participant R as Role [plugins/role/role.py]
    participant RP as RolePlay [plugins/role/role.py]
    participant S as BotSessionManager
    U->>R: "$角色 猫娘"
    R->>R: get_role("猫娘")
    R->>RP: init(bot, sessionid, desc)
    RP->>S: build_session(session_id, system_prompt=...)
    S-->>RP: Updated Session
    R->>U: "预设角色为 猫娘: ..."
```
Sources: [plugins/role/role.py:127-175](), [plugins/role/roles.json:17-27]()

---

## Dungeon (Text Adventure)

The `Dungeon` plugin transforms the bot into a text-adventure StoryTeller. It manages game states using an `ExpiredDict` to ensure inactive games are eventually cleared.

- **Key Class**: `Dungeon` [plugins/dungeon/dungeon.py:53]()
- **Logic**: 
    - When a game starts (`$开始冒险`), it clears the current session to ensure a clean slate via `StoryTeller.__init__` [plugins/dungeon/dungeon.py:16-21]().
    - It wraps user input into a specific prompt format that instructs the LLM to write "four to six sentences" and focus on "5 minutes of events" [plugins/dungeon/dungeon.py:31-41]().
    - It uses `EventAction.BREAK` to stop the event chain but still allow the modified prompt to be sent to the bot [plugins/dungeon/dungeon.py:97]().

Sources: [plugins/dungeon/dungeon.py:15-41](), [plugins/dungeon/dungeon.py:83-97]()

---

## Keyword (Direct Replies)

The `Keyword` plugin provides a simple lookup table for exact-match triggers. Unlike the LLM-based plugins, it returns static content (text, images, or files) immediately.

- **Key Class**: `Keyword` [plugins/keyword/keyword.py:21]()
- **Features**:
    - **Image Support**: If the reply value is a URL ending in `.jpg`, `.png`, etc., it sets `ReplyType.IMAGE_URL` [plugins/keyword/keyword.py:58-62]().
    - **File Support**: If the value is a document URL (e.g., `.pdf`, `.docx`), it downloads the file to the `tmp/` directory and sends it as `ReplyType.FILE` [plugins/keyword/keyword.py:64-76]().
    - **Video Support**: Supports `.mp4` via `ReplyType.VIDEO_URL` [plugins/keyword/keyword.py:78-82]().

Sources: [plugins/keyword/keyword.py:53-91]()

---

## Banwords (Content Filtering)

The `Banwords` plugin provides content safety by scanning both incoming messages and outgoing replies.

- **Key Class**: `Banwords` [plugins/banwords/banwords.py:23]()
- **Implementation**: Uses `WordsSearch` (a high-performance keyword search library) to scan content [plugins/banwords/banwords.py:38]().
- **Phases**:
    - **Request Filtering**: Hooks `Event.ON_HANDLE_CONTEXT`. If a sensitive word is found, it can `ignore` (drop the message) or `replace` (mask the word) [plugins/banwords/banwords.py:60-80]().
    - **Response Filtering**: Hooks `Event.ON_DECORATE_REPLY`. Scans the bot's generated text before it is sent to the user [plugins/banwords/banwords.py:82-100]().

**Banwords Logic Flow**
```mermaid
graph LR
    subgraph "Filter Action [plugins/banwords/banwords.py]"
        A["Input Content"] --> B{"searchr.FindFirst"}
        B -- "Found & action=='ignore'" --> C["EventAction.BREAK_PASS"]
        B -- "Found & action=='replace'" --> D["searchr.Replace"]
        D --> E["Reply(ReplyType.INFO)"]
    end
```
Sources: [plugins/banwords/banwords.py:38-51](), [plugins/banwords/banwords.py:69-80]()

---

## Hello (Welcome Messages)

The `Hello` plugin handles social events like new users joining a group, users leaving, or "pat-pat" (poke) interactions.

- **Functionality**:
    - **Fixed Welcome**: Uses `group_welc_fixed_msg` for specific group IDs [plugins/hello/hello.py:35]().
    - **Dynamic Welcome**: Uses `group_welc_prompt` to generate a personalized greeting via the LLM by changing context type to `TEXT` [plugins/hello/hello.py:66-67]().
    - **Interaction Support**: Handles `ContextType.JOIN_GROUP`, `ContextType.EXIT_GROUP`, and `ContextType.PATPAT` [plugins/hello/hello.py:45-51]().

Sources: [plugins/hello/hello.py:23-114]()

---

## Finish (Unknown Command Handler)

The `Finish` plugin acts as a catch-all for messages that start with the `plugin_trigger_prefix` but were not handled by any previous plugin in the chain.

- **Priority**: Set to `-999` (lowest priority) to ensure it runs last [plugins/finish/finish.py:13]().
- **Logic**: If the content starts with the trigger prefix (e.g., `$`), it returns a `ReplyType.ERROR` stating "未知插件命令" [plugins/finish/finish.py:32-37]().

Sources: [plugins/finish/finish.py:11-37]()

---

## Godcmd (Administrative Control)

The `Godcmd` plugin provides an internal command system for bot administration and user-level session management.

- **Key Class**: `Godcmd` [plugins/godcmd/godcmd.py:183]()
- **Command Categories**:
    - **User Commands**: `help`, `auth`, `model`, `id`, `reset` [plugins/godcmd/godcmd.py:20-68]().
    - **Admin Commands**: `stop`, `resume`, `reconf`, `scanp`, `plist`, `enablep`, `disablep` [plugins/godcmd/godcmd.py:70-134]().
- **Authentication**: Requires a password defined in the plugin's `config.json`. If not set, a temporary 4-digit password is generated at startup [plugins/godcmd/godcmd.py:194-198]().

Sources: [plugins/godcmd/godcmd.py:20-212]()

---

## Plugin Configuration Reference

| Plugin | Trigger | Configuration File | Key Functionality |
| :--- | :--- | :--- | :--- |
| **Role** | `$角色`, `$role` | `roles.json` | Persona/System Prompt injection |
| **Dungeon** | `$开始冒险` | `config.json` | Text adventure state management |
| **Keyword** | (exact match) | `config.json` | Static text/image/file replies |
| **Banwords** | N/A (passive) | `banwords.txt` | Content filtering (Trie-based) |
| **Hello** | (event based) | `config.json` | Group welcome/exit/pat-pat |
| **Godcmd** | `#` (prefix) | `config.json` | Admin and Session commands |

Sources: [plugins/role/role.py:149-153](), [plugins/dungeon/dungeon.py:83-84](), [plugins/keyword/keyword.py:53](), [plugins/banwords/banwords.py:42-50](), [plugins/hello/hello.py:45-51](), [plugins/godcmd/godcmd.py:223]()

---

# Page: Tool Plugin (chatgpt-tool-hub)

# Tool Plugin (chatgpt-tool-hub)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tool/README.md](plugins/tool/README.md)
- [plugins/tool/config.json.template](plugins/tool/config.json.template)
- [plugins/tool/tool.py](plugins/tool/tool.py)
- [requirements-optional.txt](requirements-optional.txt)
- [requirements.txt](requirements.txt)
- [voice/edge/edge_voice.py](voice/edge/edge_voice.py)
- [voice/elevent/elevent_voice.py](voice/elevent/elevent_voice.py)
- [voice/factory.py](voice/factory.py)

</details>



The `tool` plugin provides an integration layer between CowAgent and the `chatgpt-tool-hub` ecosystem. It enables LLM bots to access external capabilities such as web searching, Python code execution, terminal access, and weather updates through a standardized tool-calling interface.

## 1. Overview and Registration

The plugin is implemented in the `Tool` class and registers itself with the `PluginManager` to intercept text-based messages. It primarily functions by wrapping the `chatgpt_tool_hub` library's `AppFactory` to create a tool-enabled execution environment.

*   **Plugin Name**: `tool` [plugins/tool/tool.py:15]()
*   **Trigger Prefix**: Configurable via `plugin_trigger_prefix`, defaulting to `$` [plugins/tool/tool.py:34,73]().
*   **Event Hook**: It listens to `Event.ON_HANDLE_CONTEXT` to process incoming user queries before they reach the standard ChatBot logic [plugins/tool/tool.py:24,49]().

### Supported Bots
The tool plugin currently supports the following bot types:
*   `OPENAI` / `CHATGPT` / `OPEN_AI`
*   `CHATGPTONAZURE`
*   `LINKAI`
[plugins/tool/tool.py:54-61]()

**Sources:** [plugins/tool/tool.py:14-30](), [plugins/tool/tool.py:49-61]()

---

## 2. Execution Modes

The plugin supports two distinct operational modes based on the user's input command structure.

### 2.1 Multi-tool Mode (Default)
**Trigger**: `$tool <command>`
In this mode, the plugin uses the `chatgpt-tool-hub`'s internal logic to decide which tools (from the loaded set) are necessary to answer the query. It may chain multiple tools together.
*   **Implementation**: Calls `self.app.ask(query, user_session)` [plugins/tool/tool.py:117]().
*   **Data Flow**: The user's session history is retrieved from the `Bridge`'s chat bot using `session_query` and passed to the tool app to maintain context [plugins/tool/tool.py:106-107]().

### 2.2 Pure Mode (Single Tool)
**Trigger**: `$tool <tool_name> <command>`
This mode bypasses the LLM's tool-selection logic and forces the execution of a specific tool.
*   **Implementation**: It checks if the query starts with a registered tool name using `main_tool_register.get_registered_tool_names()` [plugins/tool/tool.py:99-103](). If matched, it instantiates the specific tool function and calls `tool.run(query)` directly [plugins/tool/tool.py:112-114]().

### Tool Plugin Message Flow
The following diagram illustrates how a message is intercepted and routed through the `Tool` class.

**Diagram: Tool Plugin Routing Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Message: '$tool python 1+1'"]
    end

    subgraph "Code Entity Space: plugins/tool/tool.py"
        B["Tool.on_handle_context(e_context)"]
        C{"Context.type == ContextType.TEXT?"}
        D["Split content: content_list"]
        E{"content.startswith($tool)?"}
        F{"tool_name in main_tool_register?"}
        G["Pure Mode: tool.run(query)"]
        H["Multi-tool Mode: self.app.ask(query, session)"]
        I["Bridge.get_bot('chat').sessions"]
    end

    A --> B
    B --> C
    C -- "Yes" --> D
    D --> E
    E -- "Yes" --> F
    F -- "Match Found" --> G
    F -- "No Match" --> H
    I --> H
```
**Sources:** [plugins/tool/tool.py:49-131](), [plugins/tool/README.md:4-9]()

---

## 3. Core Tools and Safety

The plugin initializes with four default tools unless `no_default` is set to `true` in the configuration [plugins/tool/tool.py:145]().

| Tool Name | Description | Technical Notes |
| :--- | :--- | :--- |
| `python` | Python Interpreter | Executes generated code snippets via `python` interpreter. [plugins/tool/README.md:22-23]() |
| `url-get` | Web Scraper | Fetches specific website content; sensitive to anti-crawl. [plugins/tool/README.md:27-28]() |
| `terminal` | Shell Access | Executes shell commands on the host machine. [plugins/tool/README.md:40-41]() |
| `meteo` | Weather Tool | Uses [open-meteo.com](https://open-meteo.com/) API. [plugins/tool/README.md:45-46]() |

### Safety and Filtering
To prevent malicious use of the `terminal` tool, the system provides guidance for terminal tuning [plugins/tool/README.md:43](). A `think_depth` limit (defaulting to 2) is enforced in `_build_tool_kwargs` to prevent infinite tool-calling loops where the LLM repeatedly calls tools for a single query [plugins/tool/tool.py:146]().

### Summary Tool Integration
For long-form content (e.g., scraping a large website via `url-get` or `browser`), the plugin supports a `Summary Tool`. If `url_get_use_summary` or `browser_use_summary` is enabled, the system summarizes long texts to manage token consumption [plugins/tool/README.md:35,104-107]().

**Sources:** [plugins/tool/README.md:21-50](), [plugins/tool/tool.py:137-162]()

---

## 4. AppFactory and Configuration

The `Tool` class manages its own configuration and lifecycle, separate from the main bot.

### 4.1 Initialization
The `_reset_app()` function is responsible for creating the `App` instance using `AppFactory`. It aggregates global settings (like proxy and API keys) and tool-specific kwargs.

**Diagram: AppFactory Integration**
```mermaid
graph LR
    subgraph "Config Sources"
        CF["config.json (Global conf())"]
        TC["plugins/tool/config.json"]
    end

    subgraph "Tool Class: plugins/tool/tool.py"
        BK["Tool._build_tool_kwargs(kwargs)"]
        RA["Tool._reset_app()"]
    end

    subgraph "chatgpt_tool_hub.apps"
        AF["AppFactory.create_app()"]
    end

    CF --> BK
    TC --> BK
    BK --> RA
    RA --> AF
```

### 4.2 Configuration Parameters
Key parameters defined in `_build_tool_kwargs`:
*   `model_name`: The LLM used by the tool hub (default: `GPT35`). [plugins/tool/tool.py:155]()
*   `llm_api_key`: Uses the global `open_ai_api_key`. [plugins/tool/tool.py:151]()
*   `proxy`: Inherited from the global `proxy` setting. [plugins/tool/tool.py:147]()
*   `think_depth`: Maximum tool call iterations per question. [plugins/tool/tool.py:146]()
*   `request_timeout`: Configurable timeout for API requests, defaulting to global setting or 120s. [plugins/tool/tool.py:148]()

**Sources:** [plugins/tool/tool.py:133-165](), [plugins/tool/config.json.template:1-11]()

---

## 5. Summary of Key Functions

| Function | Role |
| :--- | :--- |
| `on_handle_context` | Primary entry point; parses `$tool` commands and routes to Pure or Multi-tool mode. [plugins/tool/tool.py:49]() |
| `_reset_app` | Re-initializes the `chatgpt_tool_hub` App with current configurations. [plugins/tool/tool.py:25]() |
| `_build_tool_kwargs` | Maps CowAgent global config and plugin-specific config to the format required by the tool hub. [plugins/tool/tool.py:137]() |
| `get_help_text` | Dynamically generates help info, including a list of all currently registered tools via `main_tool_register`. [plugins/tool/tool.py:32]() |
| `_read_json` | Loads plugin-specific configuration from `config.json` with fallback defaults. [plugins/tool/tool.py:133]() |

**Sources:** [plugins/tool/tool.py:25-165]()

---

# Page: CLI and Deployment

# CLI and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-image-arm.yml](.github/workflows/deploy-image-arm.yml)
- [.github/workflows/deploy-image.yml](.github/workflows/deploy-image.yml)
- [Dockerfile](Dockerfile)
- [cli/__init__.py](cli/__init__.py)
- [cli/cli.py](cli/cli.py)
- [cli/commands/context.py](cli/commands/context.py)
- [cli/commands/install.py](cli/commands/install.py)
- [cli/commands/process.py](cli/commands/process.py)
- [cli/commands/skill.py](cli/commands/skill.py)
- [cli/utils.py](cli/utils.py)
- [docker/Dockerfile.latest](docker/Dockerfile.latest)
- [docker/build.latest.sh](docker/build.latest.sh)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [plugins/cow_cli/cow_cli.py](plugins/cow_cli/cow_cli.py)

</details>



CowAgent provides a robust Command Line Interface (CLI) named `cow` for managing the application lifecycle, along with comprehensive Docker support for containerized deployments. This page provides a high-level overview of how to manage a CowAgent instance and the available deployment strategies.

## CLI Overview

The `cow` CLI is the primary administrative tool for CowAgent. It is defined as a central entry point, mapping the command `cow` to the `main` function in the CLI package [cli/cli.py:46-53]().

The CLI serves several primary roles:
1.  **Process Management**: Starting, stopping, restarting, and updating the CowAgent daemon [cli/commands/process.py:105-195]().
2.  **Resource Management**: Managing skills [cli/commands/skill.py:1-6](), knowledge bases [cli/commands/knowledge.py:1-9](), and conversation context [cli/commands/context.py:1-12]().
3.  **Environment Setup**: Installing browser dependencies for web-based tools [cli/commands/install.py:1-8]().

### Command Interception
Commands can be executed directly in the terminal or via chat interfaces (e.g., WeChat, Web Console) if the `CowCliPlugin` is enabled [plugins/cow_cli/cow_cli.py:67-74](). The plugin intercepts messages starting with `cow ` or `/` and dispatches them to the corresponding internal logic [plugins/cow_cli/cow_cli.py:154-193]().

### Process Control Flow
The CLI manages the `app.py` process by tracking its state in a `.cow.pid` file [cli/commands/process.py:33-35](). It uses cross-platform logic to check process liveness and terminate instances [cli/commands/process.py:41-57]().

| Command | Action | Implementation |
| :--- | :--- | :--- |
| `start` | Launches `app.py` in background (daemonized) or foreground [cli/commands/process.py:105-162](). | `subprocess.Popen` [cli/commands/process.py:148-154]() |
| `stop` | Terminates the process using PID from `.cow.pid` [cli/commands/process.py:164-186](). | `_kill_pid` [cli/commands/process.py:60-72]() |
| `restart` | Stops and then starts the process [cli/commands/process.py:188-195](). | `ctx.invoke(stop)` then `start` [cli/commands/process.py:193-195]() |
| `install-browser` | Installs Playwright and Chromium for the browser tool [cli/commands/install.py:103-120](). | `run_install_browser` [cli/commands/install.py:103]() |

For a full list of commands and arguments, see **[CLI Reference](#8.1)**.

Sources: [cli/cli.py:67-77](), [cli/commands/process.py:33-72](), [plugins/cow_cli/cow_cli.py:34-41]()

---

## Deployment Options

CowAgent supports several deployment environments ranging from local development to production-grade containers.

### Docker Deployment
The project provides multiple Dockerfile variants to optimize for different architectures and needs:
*   **`Dockerfile.latest`**: Based on `python:3.10-slim-bullseye`. It includes options for China mirrors (`USE_CN_MIRROR`) and automatic Playwright/Chromium installation [docker/Dockerfile.latest:1-10]().
*   **`entrypoint.sh`**: Handles environment variable injection and ensures the process runs under a non-root `agent` user [docker/entrypoint.sh:46-51]().
*   **Multi-Arch Support**: GitHub Actions workflows are configured to build and push images for both `amd64` and `arm64` platforms [ .github/workflows/deploy-image-arm.yml:62-69]().

### Build and CI/CD
The repository includes automated build scripts like `build.latest.sh` which tags images with the current date for versioning [docker/build.latest.sh:5-8](). Deployment is further automated via GitHub Actions, which publishes images to both Docker Hub and GitHub Container Registry (GHCR) [ .github/workflows/deploy-image.yml:17-20]().

For detailed setup instructions and build scripts, see **[Docker and Container Deployment](#8.2)**.

Sources: [docker/Dockerfile.latest:1-57](), [docker/entrypoint.sh:1-55](), [ .github/workflows/deploy-image.yml:50-67]()

---

## Technical Architecture Diagrams

### CLI to Process Mapping
This diagram shows how the `cow` command interacts with the underlying Python process and filesystem.

"CLI to Code Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language / Shell Space"
        User["User Command: 'cow start'"]
        ChatCmd["Chat Message: '/skill list'"]
    end

    subgraph "Code Entity Space (cli/)"
        CLI_Entry["cli.cli:main"]
        Proc_Cmd["cli.commands.process:start"]
        Skill_Cmd["cli.commands.skill:skill"]
        PID_File[".cow.pid"]
    end

    subgraph "Runtime Space"
        App["app.py (Main Entry)"]
        SubProc["subprocess.Popen"]
        CowCliPlugin["plugins.cow_cli.cow_cli:CowCliPlugin"]
    end

    User --> CLI_Entry
    CLI_Entry --> Proc_Cmd
    Proc_Cmd --> PID_File
    Proc_Cmd --> SubProc
    SubProc --> App
    
    ChatCmd --> CowCliPlugin
    CowCliPlugin -- "internally calls" --> Skill_Cmd
```
Sources: [cli/cli.py:46-77](), [cli/commands/process.py:105-156](), [plugins/cow_cli/cow_cli.py:124-153]()

### Docker Deployment Lifecycle
Bridging the container configuration to the running application environment.

"Container Deployment Flow"
```mermaid
graph LR
    subgraph "Natural Language Space"
        Env["ENV CHATGPT_ON_WECHAT_EXEC=..."]
    end

    subgraph "Code Entity Space"
        DF["docker/Dockerfile.latest"]
        EP["docker/entrypoint.sh"]
        Config["config.json"]
    end

    subgraph "Runtime Space"
        UserContext["User: agent"]
        AppPy["python app.py"]
    end

    Env --> EP
    DF -- "ENTRYPOINT" --> EP
    EP -- "loads" --> Config
    EP -- "su agent" --> UserContext
    UserContext --> AppPy
```
Sources: [docker/Dockerfile.latest:52-57](), [docker/entrypoint.sh:26-55]()

---

## Related Pages
*   **[CLI Reference](#8.1)**: Detailed command-line usage for skills, knowledge, and process management.
*   **[Docker and Container Deployment](#8.2)**: Guide to building images, using `docker-compose`, and CI/CD workflows.

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/VERSION](cli/VERSION)
- [cli/__init__.py](cli/__init__.py)
- [cli/cli.py](cli/cli.py)
- [cli/commands/context.py](cli/commands/context.py)
- [cli/commands/install.py](cli/commands/install.py)
- [cli/commands/process.py](cli/commands/process.py)
- [cli/commands/skill.py](cli/commands/skill.py)
- [cli/utils.py](cli/utils.py)
- [docs/cli/general.mdx](docs/cli/general.mdx)
- [docs/cli/index.mdx](docs/cli/index.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/ja/cli/general.mdx](docs/ja/cli/general.mdx)
- [docs/ja/cli/index.mdx](docs/ja/cli/index.mdx)
- [docs/ja/releases/overview.mdx](docs/ja/releases/overview.mdx)
- [docs/ja/releases/v2.1.1.mdx](docs/ja/releases/v2.1.1.mdx)
- [docs/releases/overview.mdx](docs/releases/overview.mdx)
- [plugins/cow_cli/cow_cli.py](plugins/cow_cli/cow_cli.py)
- [pyproject.toml](pyproject.toml)

</details>



The `cow` CLI is the primary management interface for CowAgent. It provides a unified command-line tool for process management, skill orchestration, knowledge base administration, and system configuration. The CLI is designed to work both in a standard terminal environment and via "Chat Commands" (slash commands) within supported communication channels.

## Overview and Entry Point

The CLI is implemented using the `click` library and is defined as a Python entry point in `pyproject.toml`. The core logic resides in the `cli/` directory, with `cli/cli.py` serving as the main command group.

*   **Version Tracking**: The version is managed in `cli/VERSION` [cli/VERSION:1-1]() and exposed via `cli/__init__.py`.
*   **Command Dispatch**: `cli/cli.py` aggregates subcommands from the `cli/commands/` package [cli/cli.py:67-77]().
*   **Installation**: The tool is installed via `pip install`, which registers the `cow` command as a script entry point [pyproject.toml:15-16]().

### Natural Language to Code Mapping: CLI Entry

The following diagram shows how a user command string is routed through the CLI infrastructure.

**Diagram: CLI Command Dispatch Flow**
```mermaid
graph TD
    User["User Input (Terminal)"] --> Main["cli.py:main()"]
    Main --> Group["CowCLI(click.Group)"]
    
    subgraph "Command Modules"
        Group --> Proc["cli/commands/process.py"]
        Group --> Skill["cli/commands/skill.py"]
        Group --> Inst["cli/commands/install.py"]
        Group --> Know["cli/commands/knowledge.py"]
        Group --> Cont["cli/commands/context.py"]
    end

    Proc --> Start["start()"]
    Proc --> Stop["stop()"]
    Skill --> S_Group["skill() click.group"]
    Inst --> IB["install_browser()"]
    Know --> K_Group["knowledge() click.group"]
    
    Start --> AppPy["subprocess.Popen('app.py')"]
```
Sources: [cli/cli.py:33-46](), [cli/cli.py:67-77](), [cli/commands/process.py:105-109](), [pyproject.toml:15-16]()

---

## Process Management

Process commands manage the lifecycle of the CowAgent service. On Unix-like systems, these commands handle daemonization, while on Windows, they manage process groups and windowless execution.

| Command | Function | Implementation Detail |
| :--- | :--- | :--- |
| `start` | Launches `app.py` | Uses `subprocess.Popen` with `start_new_session=True` (Linux) or `CREATE_NO_WINDOW` (Windows). Forces foreground if only `terminal` channel is configured [cli/commands/process.py:125-154](). |
| `stop` | Terminates the service | Reads PID from `.cow.pid` and sends `SIGTERM` (or `SIGKILL` if it fails to stop within 3 seconds) [cli/commands/process.py:165-186](). |
| `restart` | Stop then Start | Invokes `stop` and `start` sequentially using the click context [cli/commands/process.py:188-196](). |
| `status` | Checks health | Verifies if the PID in `.cow.pid` is alive using `_is_pid_alive` [cli/commands/process.py:41-57](). |
| `logs` | Tails output | Reads from `nohup.out` using `_tail_log` [cli/commands/process.py:38-39](). |
| `update` | Updates & Restarts | Executes `git pull`, updates dependencies, and reinstalls the CLI [cli/commands/process.py:1-10](). |

### Self-Restart Relay
CowAgent implements a detached relay mechanism for self-updates and restarts triggered from within the agent process. A specialized `_RELAY_SCRIPT` is executed via `python -c` to ensure the relay survives the termination of the parent process tree [cli/commands/process.py:204-233]().

Sources: [cli/commands/process.py:105-162](), [cli/commands/process.py:204-233]()

---

## Skill Management Subcommands

The `cow skill` command group manages the Agent's capabilities. It interacts with the filesystem and `skills_config.json` to modify the available toolset.

### Skill Installation Pipeline
Installation supports multiple sources:
1.  **Skill Hub**: Remote registry defined by `SKILL_HUB_API` [cli/commands/skill.py:24-25]().
2.  **GitHub/GitLab**: Supports full URLs, branch specifications, and subpaths. Parsed via regex [cli/commands/skill.py:45-54]().
3.  **Local Path**: Installation from a local directory or ZIP.

**Diagram: Skill Installation Data Flow**
```mermaid
graph TD
    CLI["'cow skill install'"] --> Parser["_parse_github_url()"]
    Parser --> Downloader["_download_repo_zip() or _clone_repo()"]
    Downloader --> Scanner["_scan_skills_in_repo()"]
    Scanner --> Finder["Search for 'SKILL.md'"]
    Finder --> Config["load_skills_config()"]
    Config --> Save["Update skills_config.json"]
```
Sources: [cli/commands/skill.py:57-101](), [cli/commands/skill.py:125-156](), [cli/commands/skill.py:206-230]()

### Skill CLI Reference
*   **`list`**: Lists installed skills and their status.
*   **`install <spec>`**: Downloads and registers a skill from Hub or Git.
*   **`search <query>`**: Searches the Skill Hub for available skills.
*   **`info <name>`**: Displays metadata (description, author, version) from the skill's `SKILL.md`.
*   **`enable/disable <name>`**: Toggles the active status of a skill.
*   **`uninstall <name>`**: Removes the skill directory and config entry.

Sources: [cli/commands/skill.py:1-25](), [docs/releases/overview.mdx:15-15]()

---

## Browser Tool Installation

The `install-browser` command automates the setup of the Playwright environment required for the `browser` tool (web browsing and screenshot capabilities).

*   **Logic**: Handled by `run_install_browser` in `cli/commands/install.py` [cli/commands/install.py:103-106]().
*   **Platform Adaptation**: 
    *   **Linux**: Installs system dependencies and CJK fonts (`fonts-wqy-zenhei`) [cli/commands/install.py:192-196]().
    *   **Legacy Systems**: Detects old `glibc` versions (< 2.28) and forces installation of a legacy Playwright version [cli/commands/install.py:138-155]().
*   **Network Optimization**: Detects China network environments to apply the `CHINA_MIRROR` for browser binary downloads [cli/commands/install.py:68-78]().

Sources: [cli/commands/install.py:10-13](), [cli/commands/install.py:103-199]()

---

## Chat Command Interceptor (CowCli Plugin)

The `CowCliPlugin` allows users to execute CLI-like commands directly within a chat session (e.g., via WeChat or the Web Console).

*   **Trigger**: Matches strings starting with `cow ` or `/` [plugins/cow_cli/cow_cli.py:154-178]().
*   **Event Hook**: Binds to `Event.ON_HANDLE_CONTEXT` with a high priority (1000) [plugins/cow_cli/cow_cli.py:67-78]().
*   **Restriction**: Commands like `start`, `stop`, and `restart` are restricted to the terminal CLI for security [plugins/cow_cli/cow_cli.py:44-44]().

### Command Mapping in Chat
| Chat Command | CLI Equivalent | Function |
| :--- | :--- | :--- |
| `/status` | `cow status` | Shows process and model info [docs/cli/general.mdx:20-26](). |
| `/cancel` | N/A | Aborts the current agent execution loop [docs/cli/general.mdx:28-34](). |
| `/context clear` | N/A | Resets the session's message history [docs/cli/general.mdx:72-88](). |
| `/config <k> <v>` | N/A | Hot-updates runtime configuration (e.g., model name) [docs/cli/general.mdx:36-70](). |
| `/knowledge` | `cow knowledge` | Manages personal wiki files [cli/cli.py:76-76](). |

Sources: [plugins/cow_cli/cow_cli.py:34-41](), [plugins/cow_cli/cow_cli.py:124-152](), [docs/cli/general.mdx:6-111]()

---

# Page: Docker and Container Deployment

# Docker and Container Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-image-arm.yml](.github/workflows/deploy-image-arm.yml)
- [.github/workflows/deploy-image.yml](.github/workflows/deploy-image.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [agent/chat/service.py](agent/chat/service.py)
- [channel/weixin/weixin_channel.py](channel/weixin/weixin_channel.py)
- [common/cloud_client.py](common/cloud_client.py)
- [common/log.py](common/log.py)
- [common/tmp_dir.py](common/tmp_dir.py)
- [desktop/package-lock.json](desktop/package-lock.json)
- [desktop/src/main/updater.ts](desktop/src/main/updater.ts)
- [desktop/src/renderer/src/components/UpdateBanner.tsx](desktop/src/renderer/src/components/UpdateBanner.tsx)
- [desktop/src/renderer/src/pages/settings/CapabilityCard.tsx](desktop/src/renderer/src/pages/settings/CapabilityCard.tsx)
- [desktop/src/renderer/src/store/updateStore.ts](desktop/src/renderer/src/store/updateStore.ts)
- [docker/Dockerfile.latest](docker/Dockerfile.latest)
- [docker/build.latest.sh](docker/build.latest.sh)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [voice/dashscope/dashscope_voice.py](voice/dashscope/dashscope_voice.py)

</details>



This page provides a technical deep dive into the containerization strategy of CowAgent. It covers the multi-variant Dockerfile architecture, the initialization logic within the entrypoint, orchestration via Docker Compose, and the automated CI/CD pipelines.

## Container Architecture Overview

CowAgent uses a layered Docker approach to support different deployment environments, ranging from feature-rich "latest" images (including browser engines for web tools) to lightweight "alpine" or "debian" variants.

### Docker Image Variants
The codebase provides multiple Dockerfile definitions to cater to different resource constraints and use cases:
*   **`Dockerfile.latest`**: Based on `python:3.10-slim-bullseye`. It includes heavy dependencies like `ffmpeg` for voice processing and Playwright/Chromium for agent web-browsing capabilities [docker/Dockerfile.latest:1-8]().
*   **`Dockerfile.debian`**: A standard Debian-based image for general-purpose use.
*   **`Dockerfile.alpine`**: Optimized for minimal footprint, using the Alpine Linux distribution.

### Build and Execution Flow
The following diagram illustrates the relationship between build scripts, Dockerfiles, and the final runtime environment managed by the entrypoint.

**Container Lifecycle Diagram**
```mermaid
graph TD
    subgraph "Build_Phase" ["Build Phase"]
        B1["build.latest.sh"] --> D1["Dockerfile.latest"]
        B2["build.debian.sh"] --> D2["Dockerfile.debian"]
        B3["build.alpine.sh"] --> D3["Dockerfile.alpine"]
    end

    subgraph "Image_Structure" ["Image Structure"]
        D1 --> L1["Python_3.10_Base"]
        L1 --> L2["System_Deps_ffmpeg_espeak"]
        L2 --> L3["Playwright_Chromium_Optional"]
        L3 --> L4["App_Code_at_app"]
    end

    subgraph "Runtime_Phase" ["Runtime Phase"]
        L4 --> EP["entrypoint.sh"]
        EP --> ENV["Environment_Variable_Injection"]
        ENV --> APP["app.py"]
    end

    APP --> CH["ChannelManager"]
    CH --> CF["ChannelFactory"]
```
**Sources:** [docker/Dockerfile.latest:1-58](), [docker/build.latest.sh:1-8](), [docker/entrypoint.sh:1-56](), [docker/docker-compose.yml:10-13]()

---

## Dockerfile Implementation Details

The `Dockerfile.latest` is the primary artifact for production deployments. It implements several optimizations and conditional logic for global vs. regional (China) builds.

### Key Build Stages
1.  **Mirror Configuration**: Uses `USE_CN_MIRROR` to toggle between standard Debian/PyPI repositories and Tsinghua mirrors to accelerate builds in restricted network environments [docker/Dockerfile.latest:16-19]().
2.  **Dependency Management**: Installs `ffmpeg` and `espeak` for audio processing [docker/Dockerfile.latest:25](). It installs requirements in three stages: core `requirements.txt`, `requirements-optional.txt`, and the local package in editable mode [docker/Dockerfile.latest:29-31]().
3.  **Browser Engine**: If `INSTALL_BROWSER` is true, it installs `fonts-wqy-zenhei` and the Chromium binary via Playwright [docker/Dockerfile.latest:32-43]().
4.  **Security**: Creates a non-root `agent` user and group to execute the application, ensuring the container does not run with unnecessary privileges [docker/Dockerfile.latest:46-48]().

**Sources:** [docker/Dockerfile.latest:1-58]()

---

## Entrypoint and Environment Configuration

The `entrypoint.sh` script acts as the bridge between the container environment and the Python application. It handles directory setup, permission correction, and execution.

### Initialization Logic
The script checks for several key environment variables to define its behavior:
*   `CHATGPT_ON_WECHAT_PREFIX`: The application directory (defaults to `/app`) [docker/entrypoint.sh:26-28]().
*   `CHATGPT_ON_WECHAT_CONFIG_PATH`: Path to the `config.json` file [docker/entrypoint.sh:31-33]().
*   `CHATGPT_ON_WECHAT_EXEC`: The command to start the bot (defaults to `python app.py`) [docker/entrypoint.sh:36-38]().

### Privilege Dropping
If the container is started as `root`, the entrypoint ensures that the `/home/agent/cow` directory exists, fixes ownership to the `agent` user, and then uses `su agent` to execute the application as a non-privileged user [docker/entrypoint.sh:47-51]().

**Sources:** [docker/entrypoint.sh:1-58]()

---

## Orchestration with Docker Compose

The `docker-compose.yml` file provides a turnkey solution for deploying CowAgent with pre-configured environment variables.

### Service Configuration
The service is configured with `seccomp:unconfined` to allow the browser engine to run correctly for agent tools [docker/docker-compose.yml:7](). It exposes port `9899` for the Web Console [docker/docker-compose.yml:9]().

### Environment Variable Mapping
The Compose file maps internal configuration keys to environment variables, allowing users to configure the bot without modifying `config.json`. Key categories include:
*   **Channel Settings**: `CHANNEL_TYPE` (e.g., `weixin`) [docker/docker-compose.yml:12]().
*   **Model Providers**: Keys for `DEEPSEEK_API_KEY`, `MINIMAX_API_KEY`, `ZHIPU_AI_API_KEY`, `OPEN_AI_API_KEY`, etc. [docker/docker-compose.yml:14-26]().
*   **Agent Parameters**: `AGENT_MAX_STEPS`, `AGENT_MAX_CONTEXT_TOKENS`, and `AGENT_MAX_CONTEXT_TURNS` [docker/docker-compose.yml:45-47]().

**Sources:** [docker/docker-compose.yml:1-50]()

---

## CI/CD and Desktop Release

CowAgent utilizes GitHub Actions for automated image builds and desktop client releases.

### GitHub Actions Workflows
The project maintains several primary workflows:
1.  **Standard Image Build (`deploy-image.yml`)**: Triggers on pushes to `master`. It builds the `latest` image using `docker/Dockerfile.latest` and pushes it to both Docker Hub and GitHub Container Registry (`ghcr.io`) [.github/workflows/deploy-image.yml:10-67]().
2.  **ARM64 Image Build (`deploy-image-arm.yml`)**: Uses `docker/setup-qemu-action` and `docker/setup-buildx-action` to cross-compile the image for `linux/arm64` architecture [.github/workflows/deploy-image-arm.yml:32-69]().
3.  **Desktop Release (`release.yml`)**: A complex workflow that builds the Python backend using PyInstaller [.github/workflows/release.yml:79-89](), then packages the Electron frontend via `electron-builder` for macOS and Windows [.github/workflows/release.yml:100-138]().

### Desktop Updater Integration
The desktop application includes an `initUpdater` function that handles the lifecycle of software updates, surfacing states like `available`, `downloading`, and `downloaded` to the renderer [.desktop/src/main/updater.ts:24-52]().

**Sources:** [.github/workflows/deploy-image.yml:1-75](), [.github/workflows/deploy-image-arm.yml:1-77](), [.github/workflows/release.yml:1-150](), [desktop/src/main/updater.ts:24-52]()

---

## Data Persistence and Knowledge Integration

To maintain state across container restarts, specific directories must be mounted as volumes. This is critical for the `KnowledgeService`, `MemoryService`, and `SkillManager` which operate on the agent workspace.

### Volume Mapping and Filesystem
The `CloudClient` and other services initialize their respective logic using the `agent_workspace` path (defaulting to `~/cow`) [common/cloud_client.py:75, 91, 106](). In a container context, this is typically mapped via the `/home/agent/cow` directory [docker/docker-compose.yml:50]().

**Container Persistence Model**
```mermaid
graph LR
    subgraph "Host_System" ["Host System"]
        H1["./cow/"]
        H2["./config.json"]
    end

    subgraph "Container_Space" ["Container Space"]
        C1["/home/agent/cow"]
        C2["/app/config.json"]
        KS["KnowledgeService"]
        MS["MemoryService"]
        SM["SkillManager"]
    end

    H1 -- "Volume Mount" --> C1
    H2 -- "File Mount" --> C2
    C1 --> KS
    C1 --> MS
    C1 --> SM
```

| Path in Container | Purpose | Recommended Mount |
| :--- | :--- | :--- |
| `/home/agent/cow` | Main data directory (sqlite DBs, logs, workspace) | `./cow:/home/agent/cow` |
| `/app/config.json` | Configuration file | `./config.json:/app/config.json` |
| `/app/plugins` | Custom plugins directory | `./plugins:/app/plugins` |

**Sources:** [docker/docker-compose.yml:49-50](), [docker/Dockerfile.latest:45-48](), [common/cloud_client.py:66-111](), [common/log.py:7-16]()

---

# Page: Desktop Application

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [desktop/package.json](desktop/package.json)
- [desktop/resources/icon.icns](desktop/resources/icon.icns)
- [desktop/resources/icon.ico](desktop/resources/icon.ico)
- [desktop/resources/icon.png](desktop/resources/icon.png)
- [desktop/src/main/index.ts](desktop/src/main/index.ts)
- [desktop/src/main/menu.ts](desktop/src/main/menu.ts)
- [desktop/src/main/preload.ts](desktop/src/main/preload.ts)
- [desktop/src/main/tray.ts](desktop/src/main/tray.ts)
- [desktop/src/renderer/src/App.tsx](desktop/src/renderer/src/App.tsx)
- [desktop/src/renderer/src/components/KnowledgeGraph.tsx](desktop/src/renderer/src/components/KnowledgeGraph.tsx)
- [desktop/src/renderer/src/components/OnboardingWizard.tsx](desktop/src/renderer/src/components/OnboardingWizard.tsx)
- [desktop/src/renderer/src/i18n.ts](desktop/src/renderer/src/i18n.ts)
- [desktop/src/renderer/src/pages/KnowledgePage.tsx](desktop/src/renderer/src/pages/KnowledgePage.tsx)
- [desktop/src/renderer/src/types.ts](desktop/src/renderer/src/types.ts)

</details>



The CowAgent desktop application provides a cross-platform, native GUI experience for macOS, Windows, and Linux. It is built using **Electron**, leveraging a multi-process architecture that integrates a **React/Vite** frontend with a bundled **Python backend**.

## Architecture Overview

The application follows the standard Electron process model, where a Node.js-based Main Process manages the application lifecycle and native OS integration, while a Renderer Process handles the user interface.

### System Components Diagram

The following diagram illustrates the relationship between the Electron processes, the Python backend, and the local filesystem.

**Desktop System Orchestration**
```mermaid
graph TD
    subgraph "Electron Main Process (Node.js)"
        Main["index.ts (Entry)"]
        PM["python-manager.ts (PythonBackend)"]
        Tray["tray.ts (System Tray)"]
        Update["updater.ts (Auto-update)"]
        Menu["menu.ts (App Menu)"]
    end

    subgraph "Electron Renderer Process (React)"
        App["App.tsx (Routing)"]
        API["apiClient (HTTP Layer)"]
        Store["zustand Stores (sessionStore)"]
    end

    subgraph "Python Backend (Sidecar)"
        PyApp["app.py (Flask/WebChannel)"]
        Workspace["Workspace (Files/Logs)"]
    end

    Main -->|spawn/manage| PM
    PM -->|executes| PyApp
    App -->|IPC via preload.ts| Main
    API -->|REST/SSE| PyApp
    PyApp -->|writes| Workspace
    Main -->|persists| WindowState["window-state.json"]
```
Sources: `desktop/src/main/index.ts:1-15`(), `desktop/src/main/python-manager.ts`(), `desktop/src/renderer/src/App.tsx:26-38`(), `desktop/package.json:54-66`()

---

## Core Subsystems

### 1. Main Process & Backend Management
The main process, defined in `desktop/src/main/index.ts`, acts as the application's orchestrator. Its primary responsibility is managing the lifecycle of the Python backend via the `PythonBackend` class.

*   **Backend Orchestration**: The main process locates the Python executable and starts the agent service, communicating the assigned port to the renderer via IPC `[desktop/src/main/index.ts:158-175]()`.
*   **Native Integration**: Handles system tray icons `[desktop/src/main/tray.ts]()`, application menus `[desktop/src/main/menu.ts]()`, and native file/directory pickers `[desktop/src/main/index.ts:191-204]()`.
*   **Window State**: Persists window dimensions and position to `window-state.json` to maintain user preferences across restarts `[desktop/src/main/index.ts:54-76]()`.

For details on window management and the sidecar lifecycle, see **[Electron Main Process](#9.1)**.

### 2. Renderer (React UI)
The renderer process is a modern React application built with Vite. It provides the interface for chat, agent configuration, and specialized views for system capabilities.

*   **Dynamic Routing**: Uses `react-router-dom` to switch between `ChatPage`, `KnowledgePage`, `SkillsPage`, and others `[desktop/src/renderer/src/App.tsx:125-136]()`.
*   **State Management**: Utilizes `zustand` stores (e.g., `sessionStore`, `uiStore`) to manage local application state and message history `[desktop/src/renderer/src/App.tsx:10-13]()`.
*   **I18n**: Features a built-in translation system supporting English and Chinese `[desktop/src/renderer/src/i18n.ts]()`.

For details on UI components and frontend state, see **[Desktop Renderer (React UI)](#9.2)**.

### 3. IPC Bridge
The communication between the secure Renderer and the privileged Main process is facilitated by a preload script.

| API Method | Description | IPC Channel |
| :--- | :--- | :--- |
| `getBackendPort` | Retrieves the port the Python service is running on. | `get-backend-port` |
| `onBackendStatus` | Subscribes to backend lifecycle events (starting, ready, error). | `backend-status` |
| `selectFile` | Opens a native OS file selection dialog. | `select-file` |
| `checkForUpdate` | Triggers the `electron-updater` logic. | `update-check` |

Sources: `desktop/src/main/preload.ts:3-51`(), `desktop/src/renderer/src/types.ts:5-28`()

---

## Code Entity Space Mapping

This diagram maps the high-level application features to the specific code entities that implement them within the `desktop/` directory.

**Feature to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Main Process Entities"
        Idx["index.ts (Window/App)"]
        PM["python-manager.ts (Backend)"]
        Upd["updater.ts (Auto-update)"]
    end

    subgraph "Renderer Entities"
        App["App.tsx (Root)"]
        CP["ChatPage.tsx (Messaging)"]
        KP["KnowledgePage.tsx (Personal Wiki)"]
        OC["apiClient (Network)"]
    end

    subgraph "Shared Definitions"
        Types["types.ts (Interfaces)"]
        I18n["i18n.ts (Locales)"]
    end

    Idx -.->|loads| App
    PM -.->|status| Types
    OC -.->|fetches| CP
    KP -.->|uses| I18n
```
Sources: `desktop/src/renderer/src/App.tsx`(), `desktop/src/renderer/src/types.ts`(), `desktop/src/renderer/src/api/client.ts`()

---

## Build and Distribution

The application uses `electron-builder` for packaging. The build configuration is defined in `desktop/package.json`.

*   **Bundling**: The Python backend is compiled (e.g., via PyInstaller) and included as an `extraResource` in the final package `[desktop/package.json:54-58]()`.
*   **Platform Targets**: Supports `.dmg` (macOS), `.exe` (NSIS for Windows), and Linux binaries `[desktop/package.json:67-90]()`.
*   **Auto-Updates**: Integrated with GitHub Releases via `electron-updater` `[desktop/package.json:97-101]()`.

Sources: `desktop/package.json:16-18, 44-101`()

---

# Page: Electron Main Process

# Electron Main Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [desktop/package-lock.json](desktop/package-lock.json)
- [desktop/package.json](desktop/package.json)
- [desktop/resources/icon.icns](desktop/resources/icon.icns)
- [desktop/resources/icon.ico](desktop/resources/icon.ico)
- [desktop/resources/icon.png](desktop/resources/icon.png)
- [desktop/src/main/index.ts](desktop/src/main/index.ts)
- [desktop/src/main/preload.ts](desktop/src/main/preload.ts)
- [desktop/src/main/python-manager.ts](desktop/src/main/python-manager.ts)
- [desktop/src/main/tray.ts](desktop/src/main/tray.ts)
- [desktop/src/main/updater.ts](desktop/src/main/updater.ts)
- [desktop/src/renderer/src/api/client.ts](desktop/src/renderer/src/api/client.ts)
- [desktop/src/renderer/src/components/OnboardingWizard.tsx](desktop/src/renderer/src/components/OnboardingWizard.tsx)
- [desktop/src/renderer/src/components/UpdateBanner.tsx](desktop/src/renderer/src/components/UpdateBanner.tsx)
- [desktop/src/renderer/src/hooks/useBackend.ts](desktop/src/renderer/src/hooks/useBackend.ts)
- [desktop/src/renderer/src/layout/WindowControls.tsx](desktop/src/renderer/src/layout/WindowControls.tsx)
- [desktop/src/renderer/src/store/updateStore.ts](desktop/src/renderer/src/store/updateStore.ts)

</details>



The Electron main process serves as the entry point and orchestrator for the CowAgent desktop application. It manages the application lifecycle, window state, system integration (tray, menus), and coordinates the execution of the Python backend service.

### System Architecture Overview

The main process acts as a bridge between the operating system and the React-based renderer. It utilizes a `PythonBackend` manager to handle the lifecycle of the underlying AI agent engine.

#### Entity Relationship Diagram
This diagram illustrates the relationship between the core Electron classes and the specialized managers used to control the system.

```mermaid
graph TD
    subgraph "Electron Main Process (index.ts)"
        App["app (Electron)"]
        Win["BrowserWindow (mainWindow)"]
        IPC["ipcMain (setupIPC)"]
        
        App -->|initializes| PB["PythonBackend (python-manager.ts)"]
        App -->|initializes| Tray["createTray (tray.ts)"]
        App -->|initializes| Upd["initUpdater (updater.ts)"]
        
        PB -->|emits events| Win
        IPC -->|invokes methods| PB
        IPC -->|invokes methods| Upd
    end

    subgraph "Communication Bridge"
        Pre["preload.ts (electronAPI)"]
    end

    subgraph "Renderer Process"
        UI["React UI"]
        Hook["useBackend.ts"]
    end

    Win --- Pre
    Pre --- Hook
    Hook --- UI
```

**Sources:**
- `desktop/src/main/index.ts` [1-15]()
- `desktop/src/main/python-manager.ts` [20-24]()
- `desktop/src/main/preload.ts` [3-62]()

---

### Window Management & Persistence

The application uses `BrowserWindow` to host the React UI. To ensure a consistent user experience across restarts, it persists window dimensions and coordinates to a local JSON file.

*   **State Persistence**: The function `saveWindowState` writes the current window bounds to `window-state.json` in the user's data directory [desktop/src/main/index.ts:67-76](). This is triggered on `resize` and `move` events [desktop/src/main/index.ts:104-105]().
*   **Platform Specifics**: 
    *   **macOS**: Uses `hiddenInset` title bar style to integrate native traffic lights into the custom UI [desktop/src/main/index.ts:90]().
    *   **Windows**: Uses a fully frameless window (`frame: false`) and relies on custom IPC handlers for minimize, maximize, and close operations [desktop/src/main/index.ts:92](), [desktop/src/main/index.ts:207-215]().
*   **Close-to-Tray**: The `close` event is intercepted. Unless the user explicitly selects "Quit" (setting `isQuitting = true`), the window is hidden rather than destroyed [desktop/src/main/index.ts:139-144]().

**Sources:**
- `desktop/src/main/index.ts` [53-108]()
- `desktop/src/main/index.ts:139-144]()

---

### Python Backend Orchestration

The `PythonBackend` class in `python-manager.ts` manages the lifecycle of the AI engine. It handles both local development (running `app.py`) and production (running the PyInstaller-bundled executable).

#### Port Selection Logic
The backend requires a web port for its HTTP API. The system follows a prioritized resolution strategy to avoid collisions:
1.  **Pinned Port**: Reads `web_port` from `config.json` in `COW_DATA_DIR` (~/.cow) [desktop/src/main/python-manager.ts:81-95]().
2.  **Preferred Port**: Attempts to bind to `9876` [desktop/src/main/python-manager.ts:109-111]().
3.  **Dynamic Fallback**: If `9876` is busy, it asks the OS for a free ephemeral port via `net.listen(0)` [desktop/src/main/python-manager.ts:129-139]().

#### Backend Lifecycle
The main process spawns the backend as a `ChildProcess` and pipes its logs and status back to the renderer via IPC [desktop/src/main/index.ts:162-175]().

```mermaid
sequenceDiagram
    participant M as Main Process (index.ts)
    participant P as PythonBackend (python-manager.ts)
    participant S as Subprocess (app.py / exe)
    participant R as Renderer (React)

    M->>P: start()
    P->>P: resolvePort()
    P->>P: findBundledBackend()
    P->>S: spawn(command, args, {cwd})
    S-->>P: stdout / stderr
    P-->>M: emit('log', line)
    M-->>R: ipcMain.send('backend-log', line)
    S-->>P: HTTP /config (ready check)
    P-->>M: emit('ready', port)
    M-->>R: ipcMain.send('backend-status', {status: 'ready'})
```

**Sources:**
- `desktop/src/main/python-manager.ts` [104-139]()
- `desktop/src/main/python-manager.ts` [141-201]()
- `desktop/src/main/index.ts` [158-175]()

---

### IPC Bridge (preload.ts)

The application uses `contextBridge` to expose a secure, limited API to the renderer process under the `window.electronAPI` namespace. This prevents the renderer from having full Node.js access while allowing it to control the app.

| Method | Type | Purpose |
| :--- | :--- | :--- |
| `getBackendPort` | Invoke | Returns the currently active backend port [desktop/src/main/preload.ts:4](). |
| `restartBackend` | Invoke | Triggers a stop and restart of the Python process [desktop/src/main/preload.ts:6](). |
| `selectDirectory` | Invoke | Opens a native OS folder picker [desktop/src/main/preload.ts:7](). |
| `onBackendStatus` | Listener | Subscribes to backend state changes (starting, ready, error) [desktop/src/main/preload.ts:12-16](). |
| `windowMaximize` | Invoke | Toggles maximize state (primarily for Windows custom titlebar) [desktop/src/main/preload.ts:26](). |

**Sources:**
- `desktop/src/main/preload.ts` [3-62]()
- `desktop/src/renderer/src/layout/WindowControls.tsx` [8-16]()

---

### System Integration

#### System Tray (tray.ts)
The `createTray` function initializes a system tray icon (primarily for Windows/Linux). It provides a context menu for quick actions:
*   **Show CowAgent**: Restores and focuses the main window [desktop/src/main/tray.ts:28-34]().
*   **New Chat**: Sends a `menu-action` IPC message to the renderer to navigate to a fresh session [desktop/src/main/tray.ts:39-44]().
*   **Quit**: Triggers the full application shutdown sequence [desktop/src/main/tray.ts:46]().

#### Auto-Updater (updater.ts)
The `initUpdater` function configures `electron-updater` for tag-driven releases. 
*   **Manual Opt-in**: `autoDownload` is set to `false` to allow users to review release notes before downloading [desktop/src/main/updater.ts:35]().
*   **Status Mapping**: The updater maps internal events (`update-available`, `download-progress`) to a unified `UpdateStatus` type sent to the renderer [desktop/src/main/updater.ts:10-22]().

**Sources:**
- `desktop/src/main/tray.ts` [16-54]()
- `desktop/src/main/updater.ts` [24-52]()
- `desktop/src/main/index.ts` [7-8]()

---

# Page: Desktop Renderer (React UI)

# Desktop Renderer (React UI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/src/main/menu.ts](desktop/src/main/menu.ts)
- [desktop/src/renderer/index.html](desktop/src/renderer/index.html)
- [desktop/src/renderer/src/App.tsx](desktop/src/renderer/src/App.tsx)
- [desktop/src/renderer/src/components/ChatInput.tsx](desktop/src/renderer/src/components/ChatInput.tsx)
- [desktop/src/renderer/src/components/KnowledgeGraph.tsx](desktop/src/renderer/src/components/KnowledgeGraph.tsx)
- [desktop/src/renderer/src/components/Markdown.tsx](desktop/src/renderer/src/components/Markdown.tsx)
- [desktop/src/renderer/src/components/MessageBubble.tsx](desktop/src/renderer/src/components/MessageBubble.tsx)
- [desktop/src/renderer/src/components/MessageSteps.tsx](desktop/src/renderer/src/components/MessageSteps.tsx)
- [desktop/src/renderer/src/components/QrLoginModal.tsx](desktop/src/renderer/src/components/QrLoginModal.tsx)
- [desktop/src/renderer/src/components/icons.tsx](desktop/src/renderer/src/components/icons.tsx)
- [desktop/src/renderer/src/highlight.css](desktop/src/renderer/src/highlight.css)
- [desktop/src/renderer/src/hooks/usePlatform.ts](desktop/src/renderer/src/hooks/usePlatform.ts)
- [desktop/src/renderer/src/hooks/useTheme.ts](desktop/src/renderer/src/hooks/useTheme.ts)
- [desktop/src/renderer/src/i18n.ts](desktop/src/renderer/src/i18n.ts)
- [desktop/src/renderer/src/index.css](desktop/src/renderer/src/index.css)
- [desktop/src/renderer/src/layout/NavRail.tsx](desktop/src/renderer/src/layout/NavRail.tsx)
- [desktop/src/renderer/src/layout/SessionList.tsx](desktop/src/renderer/src/layout/SessionList.tsx)
- [desktop/src/renderer/src/pages/ChannelsPage.tsx](desktop/src/renderer/src/pages/ChannelsPage.tsx)
- [desktop/src/renderer/src/pages/ChatPage.tsx](desktop/src/renderer/src/pages/ChatPage.tsx)
- [desktop/src/renderer/src/pages/KnowledgePage.tsx](desktop/src/renderer/src/pages/KnowledgePage.tsx)
- [desktop/src/renderer/src/pages/MemoryPage.tsx](desktop/src/renderer/src/pages/MemoryPage.tsx)
- [desktop/src/renderer/src/pages/SettingsPage.tsx](desktop/src/renderer/src/pages/SettingsPage.tsx)
- [desktop/src/renderer/src/pages/SkillsPage.tsx](desktop/src/renderer/src/pages/SkillsPage.tsx)
- [desktop/src/renderer/src/pages/TasksPage.tsx](desktop/src/renderer/src/pages/TasksPage.tsx)
- [desktop/src/renderer/src/pages/settings/BasicSettings.tsx](desktop/src/renderer/src/pages/settings/BasicSettings.tsx)
- [desktop/src/renderer/src/pages/settings/ModelsTab.tsx](desktop/src/renderer/src/pages/settings/ModelsTab.tsx)
- [desktop/src/renderer/src/pages/settings/modelsHelpers.ts](desktop/src/renderer/src/pages/settings/modelsHelpers.ts)
- [desktop/src/renderer/src/pages/settings/primitives.tsx](desktop/src/renderer/src/pages/settings/primitives.tsx)
- [desktop/src/renderer/src/store/chatStore.ts](desktop/src/renderer/src/store/chatStore.ts)
- [desktop/src/renderer/src/store/sessionStore.ts](desktop/src/renderer/src/store/sessionStore.ts)
- [desktop/src/renderer/src/store/uiStore.ts](desktop/src/renderer/src/store/uiStore.ts)
- [desktop/src/renderer/src/types.ts](desktop/src/renderer/src/types.ts)
- [desktop/tailwind.config.js](desktop/tailwind.config.js)

</details>



The CowAgent Desktop Renderer is a modern Single Page Application (SPA) built with **React**, **Vite**, and **Tailwind CSS**. It provides the graphical user interface for interacting with the local Python backend, managing agent settings, and visualizing the agent's internal state (knowledge, memory, and skills).

## Architecture Overview

The renderer communicates with the Python backend via the `apiClient` HTTP layer and interacts with the Electron main process through the `electronAPI` bridge (defined in `preload.ts`).

### Data Flow and State Management
The application utilizes **Zustand** for state management, partitioned into specialized stores:
*   `sessionStore`: Manages the list of chat sessions and the currently active session ID [desktop/src/renderer/src/App.tsx:11-11]().
*   `chatStore`: Handles message history, streaming logic, and message-specific actions like regeneration or deletion [desktop/src/renderer/src/pages/ChatPage.tsx:8-8]().
*   `uiStore`: Controls UI state such as sidebar collapse status and theme [desktop/src/renderer/src/App.tsx:10-10]().

### Core Component Hierarchy
```mermaid
graph TD
  App["App.tsx"] --> NavRail["NavRail (Navigation)"]
  App --> SessionList["SessionList (Sidebar)"]
  App --> Routes["React Router Routes"]
  
  Routes --> ChatPage["ChatPage"]
  Routes --> KnowledgePage["KnowledgePage"]
  Routes --> SettingsPage["SettingsPage"]
  
  ChatPage --> ChatInput["ChatInput"]
  ChatPage --> MessageBubble["MessageBubble"]
  MessageBubble --> MessageSteps["MessageSteps (Agent Thinking)"]
  
  KnowledgePage --> KnowledgeGraph["KnowledgeGraph (D3.js)"]
  KnowledgePage --> Markdown["Markdown Renderer"]
```
**Sources:** [desktop/src/renderer/src/App.tsx:125-136](), [desktop/src/renderer/src/pages/ChatPage.tsx:3-4]()

---

## Page Components

### Chat Interface (`ChatPage`)
The primary interface for user-agent interaction. It implements complex scrolling logic to handle high-frequency streaming updates from the backend.
*   **Streaming Logic**: Uses `requestAnimationFrame` and `scrollIntoView` to "pin" the view to the bottom during active generation [desktop/src/renderer/src/pages/ChatPage.tsx:63-77]().
*   **Session Management**: Automatically triggers title generation via `apiClient.generateSessionTitle` after the first message in a new session [desktop/src/renderer/src/pages/ChatPage.tsx:132-148]().

### Knowledge Management (`KnowledgePage`)
A "Personal Wiki" manager that allows browsing and editing the `knowledge/` directory.
*   **File Tree**: Renders a nested directory structure of Markdown and TXT files [desktop/src/renderer/src/pages/KnowledgePage.tsx:135-135]().
*   **Graph View**: Visualizes document relationships using the `KnowledgeGraph` component [desktop/src/renderer/src/pages/KnowledgePage.tsx:27-27]().
*   **Import Pipeline**: Supports batch uploading files with size validation (Max 10MB per file, 200MB total) [desktop/src/renderer/src/pages/KnowledgePage.tsx:35-37]().

### Channels and Tasks
*   **ChannelsPage**: Manages integrations (WeChat, Slack, Discord). It supports QR-based login for providers like `weixin` and `feishu` via `QrLoginModal` [desktop/src/renderer/src/pages/ChannelsPage.tsx:21-25]().
*   **TasksPage**: Provides a GUI for the `scheduler` tool. Users can create `cron` or `interval` based tasks that trigger agent actions or messages [desktop/src/renderer/src/pages/TasksPage.tsx:14-28]().

---

## Reusable Components

### ChatInput
A sophisticated input component that supports:
*   **Slash Commands**: Triggers a menu for commands like `/new`, `/skill list`, or `/knowledge` [desktop/src/renderer/src/components/ChatInput.tsx:44-60]().
*   **File Attachments**: Handles drag-and-drop and file selection, uploading them to the backend via `apiClient.uploadFile` [desktop/src/renderer/src/components/ChatInput.tsx:178-201]().
*   **Auto-resize**: Dynamically adjusts height up to 180px based on content [desktop/src/renderer/src/components/ChatInput.tsx:66-72]().

### MessageSteps
Visualizes the internal "Thinking" process of the agent. It maps the backend's `MessageStep` objects (types: `thinking`, `content`, `tool`) into a sequential UI [desktop/src/renderer/src/types.ts:52-63]().

---

## Infrastructure Layers

### apiClient (HTTP Layer)
A wrapper around the `fetch` API that provides typed methods for all backend REST endpoints.
*   **Base URL**: Dynamically updated based on the port assigned to the Python backend [desktop/src/renderer/src/App.tsx:36-38]().
*   **Key Functions**: `getModels()`, `getChannels()`, `getHistory()`, `uploadFile()`.

### i18n System
A lightweight translation system supporting English (`en`) and Chinese (`zh`).
*   **Detection**: Uses `window.electronAPI.systemLocale` to set the default language on first run [desktop/src/renderer/src/types.ts:27-27]().
*   **Implementation**: A `t(key)` function retrieves strings from the `translations` record in `i18n.ts` [desktop/src/renderer/src/i18n.ts:1-2]().

---

## Mapping: Natural Language to Code Entities

The following diagram bridges UI concepts to their underlying code implementations.

```mermaid
graph LR
  subgraph "UI Space (Natural Language)"
    Chat["Chat Bubble"]
    Tools["Tool Execution"]
    Files["File Attachment"]
    Nav["Sidebar Navigation"]
  end

  subgraph "Code Entity Space"
    Chat -- "renders" --> MessageBubble["MessageBubble.tsx"]
    Tools -- "represented by" --> MessageStep["interface MessageStep"]
    Files -- "managed by" --> Attachment["interface Attachment"]
    Nav -- "configured in" --> NAV_ITEMS["NavRail.tsx: NAV_ITEMS"]
  end
  
  MessageBubble -- "contains" --> MessageSteps["MessageSteps.tsx"]
  MessageStep -- "stored in" --> ChatMessage["interface ChatMessage"]
```
**Sources:** [desktop/src/renderer/src/types.ts:52-95](), [desktop/src/renderer/src/layout/NavRail.tsx:29-37]()

### API Interaction Sequence

The following diagram illustrates how the Renderer initiates a chat and handles the response.

```mermaid
sequenceDiagram
    participant UI as ChatPage / ChatInput
    participant Store as chatStore.ts
    participant API as apiClient.ts
    participant BE as Python WebChannel

    UI->>Store: send(sessionId, text, attachments)
    Store->>API: post("/message", payload)
    API->>BE: HTTP POST
    BE-->>API: { status: "success" }
    Store->>API: EventSource("/stream?session_id=...")
    API->>BE: GET /stream (SSE)
    BE-->>Store: data: { type: "delta", content: "..." }
    Store->>UI: Update messages array (Reactive)
```
**Sources:** [desktop/src/renderer/src/pages/ChatPage.tsx:132-150](), [desktop/src/renderer/src/store/chatStore.ts]() (implied by usage in ChatPage)

---
**Sources:**
*   `desktop/src/renderer/src/App.tsx`
*   `desktop/src/renderer/src/types.ts`
*   `desktop/src/renderer/src/i18n.ts`
*   `desktop/src/renderer/src/pages/ChatPage.tsx`
*   `desktop/src/renderer/src/pages/KnowledgePage.tsx`
*   `desktop/src/renderer/src/pages/ChannelsPage.tsx`
*   `desktop/src/renderer/src/pages/TasksPage.tsx`
*   `desktop/src/renderer/src/components/ChatInput.tsx`
*   `desktop/src/renderer/src/layout/NavRail.tsx`

---

# Page: Cloud Integration (LinkAI)

# Cloud Integration (LinkAI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/chat/service.py](agent/chat/service.py)
- [channel/weixin/weixin_channel.py](channel/weixin/weixin_channel.py)
- [common/cloud_client.py](common/cloud_client.py)
- [common/log.py](common/log.py)
- [common/tmp_dir.py](common/tmp_dir.py)
- [desktop/src/renderer/src/pages/settings/CapabilityCard.tsx](desktop/src/renderer/src/pages/settings/CapabilityCard.tsx)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [plugins/linkai/README.md](plugins/linkai/README.md)
- [plugins/linkai/config.json.template](plugins/linkai/config.json.template)
- [plugins/linkai/linkai.py](plugins/linkai/linkai.py)
- [plugins/linkai/midjourney.py](plugins/linkai/midjourney.py)
- [plugins/linkai/summary.py](plugins/linkai/summary.py)
- [plugins/linkai/utils.py](plugins/linkai/utils.py)
- [voice/dashscope/dashscope_voice.py](voice/dashscope/dashscope_voice.py)

</details>



The Cloud Integration module enables CowAgent to connect to the [LinkAI](https://link-ai.tech) platform for remote management, advanced agent capabilities, and specialized plugins like Midjourney and document summarization. This integration is primarily handled by the `CloudClient` and the `linkai` plugin.

## CloudClient and Socket Connection

The `CloudClient` manages a persistent socket connection to the LinkAI control console. It is responsible for synchronizing configurations, handling remote message pushes, and providing a bridge between the local agent services and the cloud console.

### Activation Logic
The cloud client is only activated if both of the following conditions are met:
1. `use_linkai` is set to `True` in the configuration [common/cloud_client.py:11-12]().
2. `cloud_deployment_id` (or the environment variable `CLOUD_DEPLOYMENT_ID`) is non-empty [common/cloud_client.py:13-14]().

### Core Callbacks
`CloudClient` inherits from `LinkAIClient` [common/cloud_client.py:54]() and implements several key callbacks to handle incoming data from the cloud via socket events:

| Callback | Purpose |
| :--- | :--- |
| `on_config(config)` | Processes remote configuration updates, including channel credentials via `CREDENTIAL_MAP` [common/cloud_client.py:40-51]() and channel actions [common/cloud_client.py:155-163](). |
| `on_chat(data)` | Handles real-time chat requests from the LinkAI console using the `ChatService` [common/cloud_client.py:202-215](). |
| `on_skill(data)` | Manages skill-related operations (install/uninstall/list) via `SkillService` [common/cloud_client.py:221-230](). |
| `on_memory(data)` | Handles memory management tasks via `MemoryService` [common/cloud_client.py:232-241](). |
| `on_knowledge(data)` | Manages knowledge base synchronization via `KnowledgeService` [common/cloud_client.py:243-252](). |
| `on_history(data)` | Fetches conversation history from the local persistence via `SessionService` [common/cloud_client.py:254-263](). |

**Sources:** [common/cloud_client.py:1-263]()

## CHAT Protocol and Streaming

When an agent is executed via the cloud console, the `ChatService` translates internal agent events into the **CHAT socket protocol**. This protocol uses specific chunk types to provide a rich streaming experience.

### Protocol Chunks
The `ChatService.run` method listens to events from the agent execution and maps them to protocol chunks [agent/chat/service.py:30-167]():

*   **`reasoning`**: Contains thinking/reasoning deltas from the LLM [agent/chat/service.py:70-77]().
*   **`content`**: Contains the standard incremental text response [agent/chat/service.py:79-88]().
*   **`tool_start`**: Notifies the client that a tool is about to run with specific arguments [agent/chat/service.py:114-125]().
*   **`tool_calls`**: A summary chunk sent at the end of a turn containing all tool execution results [agent/chat/service.py:156-166]().

### Data Flow: Agent to Cloud
Title: Agent Event to Cloud Protocol Flow
```mermaid
graph TD
    subgraph "Agent Execution Space"
        ASE["AgentStreamExecutor"] -- "emit(event)" --> CS["ChatService"]
    end

    subgraph "Cloud Protocol Space"
        CS -- "on_event('message_update')" --> C1["chunk: 'content'"]
        CS -- "on_event('tool_execution_start')" --> C2["chunk: 'tool_start'"]
        CS -- "on_event('turn_end')" --> C3["chunk: 'tool_calls'"]
    end

    C1 & C2 & C3 -- "send_chunk_fn" --> CC["CloudClient"]
    CC -- "socket.emit" --> LAK["LinkAI Console"]
```
**Sources:** [agent/chat/service.py:65-167](), [common/cloud_client.py:202-215]()

## The LinkAI Plugin

The `linkai` plugin extends CowAgent with specific platform features: Midjourney image generation and Document/URL summarization.

### Midjourney Integration (`MJBot`)
The `MJBot` class handles the lifecycle of image tasks. It supports generation, upscaling, variation, and resetting [plugins/linkai/midjourney.py:70-76]().
*   **Task Management**: Supports `GENERATE`, `UPSCALE`, `VARIATION`, and `RESET` types [plugins/linkai/midjourney.py:19-27]().
*   **Task Modes**: Supports `FAST` and `RELAX` modes [plugins/linkai/midjourney.py:39-41]().
*   **Trigger Prefixes**: Responds to commands like `$mj`, `$mju`, `$mjv`, and `$mjr` [plugins/linkai/midjourney.py:95-102]().

### Document Summarization (`LinkSummary`)
The `LinkSummary` class interacts with LinkAI's summary APIs to process files and URLs [plugins/linkai/summary.py:8-10]().
*   **File Handling**: Supports `txt`, `csv`, `docx`, `pdf`, `md`, `jpg`, `jpeg`, and `png` with a default size limit of 15MB [plugins/linkai/summary.py:75-88]().
*   **Interactive Chat**: After summarization, users can send "开启对话" (Open Dialogue) to start a Q&A session based on the document content [plugins/linkai/linkai.py:99-109]().

### Group App Mapping
The plugin allows mapping specific groups to different LinkAI App Codes via `group_app_map` [plugins/linkai/linkai.py:163-171](). This enables different personas or knowledge bases for different groups.

Title: LinkAI Plugin Entity Mapping
```mermaid
graph LR
    subgraph "Code Entity Space"
        LA["LinkAI(Plugin)"]
        MJB["MJBot"]
        LS["LinkSummary"]
        UT["Util"]
    end

    subgraph "Feature Space"
        LA -- "on_handle_context" --> MJB
        LA -- "on_handle_context" --> LS
        MJB -- "requests.post" --> MJA["/v1/img/midjourney"]
        LS -- "requests.post" --> LSA["/v1/summary/file"]
    end

    subgraph "Configuration"
        LA -- "load_config" --> GC["group_app_map"]
        LA -- "load_config" --> MC["midjourney config"]
        LA -- "load_config" --> SC["summary config"]
    end
```
**Sources:** [plugins/linkai/linkai.py:22-35](), [plugins/linkai/midjourney.py:70-102](), [plugins/linkai/summary.py:8-34](), [plugins/linkai/linkai.py:163-171]()

## Implementation Details

### File Sharing and Tmp Directory
When the agent generates files (e.g., synthesized voice or document exports), it utilizes a dedicated `tmp` directory within the `agent_workspace` (default `~/cow/tmp`) to ensure persistence and accessibility [common/tmp_dir.py:7-22]().

### Key Functions and Classes

| Class/Function | File | Description |
| :--- | :--- | :--- |
| `CloudClient` | `common/cloud_client.py` | Primary class for socket communication with LinkAI console [common/cloud_client.py:54](). |
| `ChatService` | `agent/chat/service.py` | Orchestrates Agent execution and CHAT protocol streaming [agent/chat/service.py:14](). |
| `LinkAI` | `plugins/linkai/linkai.py` | Plugin entry point for MJ and Summary features [plugins/linkai/linkai.py:22](). |
| `MJBot` | `plugins/linkai/midjourney.py` | Manages Midjourney task state and API calls [plugins/linkai/midjourney.py:70](). |
| `LinkSummary` | `plugins/linkai/summary.py` | Handles document/URL processing logic [plugins/linkai/summary.py:8](). |
| `CREDENTIAL_MAP` | `common/cloud_client.py` | Maps channel types to configuration keys for remote credential sync [common/cloud_client.py:40-51](). |

**Sources:** [common/cloud_client.py:1-137](), [agent/chat/service.py:1-168](), [plugins/linkai/linkai.py:1-171](), [common/tmp_dir.py:7-22]()

---

# Page: Testing and Contributing

# Testing and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/1.bug.yml](.github/ISSUE_TEMPLATE/1.bug.yml)
- [.github/ISSUE_TEMPLATE/2.feature.yml](.github/ISSUE_TEMPLATE/2.feature.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [agent/evolution/config.py](agent/evolution/config.py)
- [agent/tools/utils/__init__.py](agent/tools/utils/__init__.py)
- [agent/tools/utils/url_safety.py](agent/tools/utils/url_safety.py)
- [agent/tools/vision/vision.py](agent/tools/vision/vision.py)
- [agent/tools/web_fetch/web_fetch.py](agent/tools/web_fetch/web_fetch.py)
- [docs/ja/memory/self-evolution.mdx](docs/ja/memory/self-evolution.mdx)
- [docs/ja/models/custom.mdx](docs/ja/models/custom.mdx)
- [docs/ja/models/qianfan.mdx](docs/ja/models/qianfan.mdx)
- [docs/ja/tools/vision.mdx](docs/ja/tools/vision.mdx)
- [docs/memory/self-evolution.mdx](docs/memory/self-evolution.mdx)
- [docs/models/custom.mdx](docs/models/custom.mdx)
- [docs/models/qianfan.mdx](docs/models/qianfan.mdx)
- [docs/tools/vision.mdx](docs/tools/vision.mdx)
- [docs/zh/memory/self-evolution.mdx](docs/zh/memory/self-evolution.mdx)
- [docs/zh/models/custom.mdx](docs/zh/models/custom.mdx)
- [models/chatgpt/chat_gpt_bot.py](models/chatgpt/chat_gpt_bot.py)
- [models/custom_provider.py](models/custom_provider.py)
- [models/qianfan/qianfan_bot.py](models/qianfan/qianfan_bot.py)
- [tests/test_custom_provider.py](tests/test_custom_provider.py)
- [tests/test_custom_provider_handlers.py](tests/test_custom_provider_handlers.py)
- [tests/test_evolution.py](tests/test_evolution.py)
- [tests/test_models_handler.py](tests/test_models_handler.py)
- [tests/test_qianfan_provider.py](tests/test_qianfan_provider.py)
- [tests/test_security_ssrf_path_traversal.py](tests/test_security_ssrf_path_traversal.py)
- [tests/test_security_ssrf_web_fetch.py](tests/test_security_ssrf_web_fetch.py)

</details>



This section provides a high-level overview of how to ensure the quality of CowAgent through its automated test suite and how to participate in the project's development. CowAgent maintains a rigorous testing environment covering model integrations, security, and agentic behaviors to ensure stability across diverse communication channels and LLM providers.

For detailed documentation on specific areas, see:
- **[Test Suite](#11.1)**: Detailed breakdown of the `tests/` directory, coverage areas, and execution instructions.
- **[Contributing Guide](#11.2)**: Guidelines for code style, PR process, and adding new features.

---

## Quality Assurance Overview

CowAgent utilizes a comprehensive test suite that spans unit tests for individual components to complex integration tests for the Agent's self-evolution and tool execution capabilities. The testing philosophy focuses on verifying the integrity of the message pipeline and the safety of autonomous actions.

### Test Categories
The codebase includes specialized tests for:
*   **Model Providers**: Validating constants, routing logic, and API payload compatibility for providers like Qianfan [tests/test_qianfan_provider.py:10-45]().
*   **Security & SSRF**: Ensuring tools like `web_fetch` and `vision` cannot be used to access internal network resources via SSRF guards [tests/test_security_ssrf_web_fetch.py]() [agent/tools/utils/url_safety.py:1-20]().
*   **Self-Evolution**: Verifying the Plan-Execute-Observe loop and the backup/undo mechanism for autonomous workspace improvements [tests/test_evolution.py]() [docs/memory/self-evolution.mdx:76-83]().
*   **Custom Providers**: Testing the dynamic management of third-party API proxies via the Web Console [tests/test_custom_provider_handlers.py:5-12]().

### Security and Robustness
A critical part of the test suite is the SSRF (Server-Side Request Forgery) protection. Tools that fetch external data, such as `WebFetch` [agent/tools/web_fetch/web_fetch.py:116-120]() and `Vision` [agent/tools/vision/vision.py:29](), are wrapped with `validate_url_safe` to prevent access to private, loopback, or cloud-metadata addresses.

**Sources:** [tests/test_qianfan_provider.py:10-45](), [agent/tools/web_fetch/web_fetch.py:116-120](), [docs/memory/self-evolution.mdx:76-83](), [tests/test_custom_provider_handlers.py:5-12]().

---

## Contributing to CowAgent

CowAgent is an open-source project that welcomes contributions ranging from bug fixes to new model integrations and agent tools. The project follows a structured workflow to maintain code quality and architectural consistency.

### Contribution Workflow
1.  **Issue Reporting**: Use the provided GitHub templates for [Bug Reports](.github/ISSUE_TEMPLATE/1.bug.yml) or [Feature Requests](.github/ISSUE_TEMPLATE/2.feature.yml).
2.  **Development**: Follow the existing patterns for adding components, such as implementing the `BaseTool` for new agent capabilities [agent/tools/base_tool.py]() or inheriting from `Bot` and `OpenAICompatibleBot` for new LLM providers [models/qianfan/qianfan_bot.py:31]().
3.  **Testing**: New features must include corresponding unit tests in the `tests/` directory.
4.  **Pull Request**: Submit PRs against the `master` branch using the [Pull Request Template](.github/PULL_REQUEST_TEMPLATE.md).

### Code Entity Relationship
The following diagram illustrates how contribution points (Tools and Models) relate to the core execution engine.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User/Contributor)"
        A["Feature Request / Bug Report"]
        B["New Tool Idea"]
        C["New Model Provider"]
    end

    subgraph "Code Entity Space (Core Architecture)"
        D["BaseTool Class"]
        E["Bot Class"]
        F["AgentStreamExecutor"]
        G["BotFactory"]
        H["ToolManager"]
    end

    B -->|Implements| D
    C -->|Implements| E
    D -->|Registered in| H
    E -->|Created by| G
    H -->|Invoked by| F
    G -->|Used by| F
```

**Sources:** [.github/ISSUE_TEMPLATE/1.bug.yml:1-5](), [agent/tools/vision/vision.py:119-122](), [models/qianfan/qianfan_bot.py:31-37](), [CONTRIBUTING.md]().

---

## Testing Infrastructure

The test suite is designed to be run locally or within CI/CD pipelines. It uses `unittest` and `pytest` conventions, often employing `unittest.mock` to simulate API responses and avoid unnecessary cost or network dependency during testing.

### Provider Validation Logic
Tests ensure that model routing correctly identifies the `bot_type` based on configuration. For example, the `AgentLLMModel` routing for ERNIE models is verified to point to the `QIANFAN` provider [tests/test_qianfan_provider.py:52-68]().

**Model Routing Verification Flow**
```mermaid
sequenceDiagram
    participant T as TestSuite
    participant C as Config (config.py)
    participant B as AgentLLMModel
    participant F as BotFactory

    T->>C: Mock "model": "ernie-4.5-turbo"
    T->>B: Call _resolve_bot_type("ernie-4.5-turbo")
    B->>T: Return const.QIANFAN
    T->>F: Call create_bot(const.QIANFAN)
    F->>T: Return QianfanBot Instance
```

**Sources:** [tests/test_qianfan_provider.py:52-68](), [models/chatgpt/chat_gpt_bot.py:32-55](), [tests/test_custom_provider_handlers.py:40-68]().

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/evolution/config.py](agent/evolution/config.py)
- [agent/tools/base_tool.py](agent/tools/base_tool.py)
- [agent/tools/bash/bash.py](agent/tools/bash/bash.py)
- [agent/tools/env_config/env_config.py](agent/tools/env_config/env_config.py)
- [agent/tools/ls/ls.py](agent/tools/ls/ls.py)
- [agent/tools/read/read.py](agent/tools/read/read.py)
- [agent/tools/utils/__init__.py](agent/tools/utils/__init__.py)
- [agent/tools/utils/url_safety.py](agent/tools/utils/url_safety.py)
- [agent/tools/vision/vision.py](agent/tools/vision/vision.py)
- [agent/tools/web_fetch/web_fetch.py](agent/tools/web_fetch/web_fetch.py)
- [desktop/build/build-backend.sh](desktop/build/build-backend.sh)
- [desktop/build/cowagent-backend.spec](desktop/build/cowagent-backend.spec)
- [desktop/build/requirements-desktop.txt](desktop/build/requirements-desktop.txt)
- [docs/ja/memory/self-evolution.mdx](docs/ja/memory/self-evolution.mdx)
- [docs/ja/models/custom.mdx](docs/ja/models/custom.mdx)
- [docs/ja/models/qianfan.mdx](docs/ja/models/qianfan.mdx)
- [docs/ja/tools/vision.mdx](docs/ja/tools/vision.mdx)
- [docs/memory/self-evolution.mdx](docs/memory/self-evolution.mdx)
- [docs/models/custom.mdx](docs/models/custom.mdx)
- [docs/models/qianfan.mdx](docs/models/qianfan.mdx)
- [docs/tools/vision.mdx](docs/tools/vision.mdx)
- [docs/zh/memory/self-evolution.mdx](docs/zh/memory/self-evolution.mdx)
- [docs/zh/models/custom.mdx](docs/zh/models/custom.mdx)
- [models/chatgpt/chat_gpt_bot.py](models/chatgpt/chat_gpt_bot.py)
- [models/custom_provider.py](models/custom_provider.py)
- [models/qianfan/qianfan_bot.py](models/qianfan/qianfan_bot.py)
- [tests/test_bash_streaming.py](tests/test_bash_streaming.py)
- [tests/test_custom_provider.py](tests/test_custom_provider.py)
- [tests/test_custom_provider_handlers.py](tests/test_custom_provider_handlers.py)
- [tests/test_evolution.py](tests/test_evolution.py)
- [tests/test_invariant_bash.py](tests/test_invariant_bash.py)
- [tests/test_qianfan_provider.py](tests/test_qianfan_provider.py)
- [tests/test_security_ssrf_path_traversal.py](tests/test_security_ssrf_path_traversal.py)
- [tests/test_security_ssrf_web_fetch.py](tests/test_security_ssrf_web_fetch.py)

</details>



The CowAgent test suite is located in the `tests/` directory and provides comprehensive validation for the system's core logic, including model provider integrations, security guards, and the autonomous Agent execution engine. The suite uses the standard Python `unittest` framework and extensively utilizes `unittest.mock` to simulate external API responses and filesystem states.

## Test Categories and Coverage

The test suite is divided into several functional categories to ensure robustness across different subsystems.

### 1. Model Provider Tests
These tests verify that various LLM providers (e.g., Qianfan, OpenAI, Custom Providers) are correctly registered, routed, and handle API payloads as expected.

*   **Qianfan Provider**: Validates constants in `common/const.py`, routing logic in `AgentLLMModel`, and the `QianfanBot` implementation [tests/test_qianfan_provider.py:10-45](). It ensures that ERNIE models are correctly mapped to the `qianfan` bot type [tests/test_qianfan_provider.py:52-73]().
*   **Custom Providers**: Covers the management API for multi-provider configurations, testing the creation, editing, and activation of custom endpoints via the `ModelsHandler` [tests/test_custom_provider_handlers.py:3-12](). It also tests the resolution of credentials from `config.json` [tests/test_custom_provider.py:1-20]().

### 2. Security and SSRF Tests
Security is a primary focus, particularly for tools that interact with the network or the local filesystem.

*   **SSRF Protection**: Tests the `validate_url_safe` utility and its integration with `WebFetch`. It ensures that the Agent cannot access private, loopback, or cloud-metadata addresses (e.g., `169.254.169.254`) [agent/tools/web_fetch/web_fetch.py:114-119](), even through redirect chains [agent/tools/web_fetch/web_fetch.py:129-164]().
*   **Path Traversal & Sensitive Access**: Validates that tools like `Read` and `Bash` cannot access sensitive files like `~/.cow/.env` [agent/tools/read/read.py:82-87](), [agent/tools/bash/bash.py:79-83]().

### 3. Agent Execution & Evolution Tests
These tests focus on the complex logic of the Agent's tool usage and background self-improvement.

*   **Bash Streaming**: Verifies the `_run_streaming` logic in the Bash tool, ensuring that output is captured in real-time and truncated correctly if it exceeds limits [agent/tools/bash/bash.py:133-148]().
*   **Self-Evolution**: Validates the `run_evolution_for_session` lifecycle, ensuring that the Agent can autonomously update its workspace (skills, memory, knowledge) based on conversation idle time and turn thresholds [docs/memory/self-evolution.mdx:37-44]().
*   **Robustness**: Includes invariant tests to ensure that fundamental tool behaviors (like directory listing with `ls` or file reading with `read`) remain consistent across updates.

## Execution Flow: Model Provider Testing

The following diagram illustrates how a provider test (e.g., Qianfan) validates the flow from configuration to bot instantiation.

**Model Provider Validation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User sets 'model' to 'ernie-5.1'"]
    end

    subgraph "Code Entity Space"
        T["test_qianfan_provider.py"] --> |"Mocks"| C["config.py"]
        T --> |"Calls"| BF["BotFactory.create_bot('qianfan')"]
        BF --> |"Instantiates"| QB["QianfanBot"]
        QB --> |"Uses"| SM["SessionManager"]
        QB --> |"Calls"| RT["reply_text()"]
        RT --> |"POST"| API["Baidu Qianfan API"]
    end

    User -.-> |"triggers"| T
```
Sources: [tests/test_qianfan_provider.py:142-153](), [models/qianfan/qianfan_bot.py:31-47]()

## Implementation Detail: SSRF Guard

The `WebFetch` tool implements a manual redirect handler to prevent SSRF (Server-Side Request Forgery). Unlike standard library behavior, it disables `allow_redirects` and validates the `Location` header of every hop against `validate_url_safe`.

**SSRF Guard Data Flow**
```mermaid
sequenceDiagram
    participant T as WebFetch.execute()
    participant V as url_safety.validate_url_safe()
    participant R as requests.get(allow_redirects=False)

    T->>V: Validate initial URL
    loop For each redirect (max 10)
        T->>R: GET request
        R-->>T: 302 Redirect + Location Header
        T->>V: Validate Location URL
        Note over V: Rejects private IPs/localhosts
    end
    T->>R: Final GET (safe)
```
Sources: [agent/tools/web_fetch/web_fetch.py:129-164](), [agent/tools/utils/url_safety.py:1-30]()

## Test File Reference

| Test File | Coverage Area | Key Functionality |
| :--- | :--- | :--- |
| `test_qianfan_provider.py` | Baidu Qianfan | Routing, constant mapping, payload structure. |
| `test_custom_provider.py` | Custom LLM APIs | Multi-provider config resolution, `custom:<id>` routing. |
| `test_security_ssrf_web_fetch.py` | Network Security | SSRF validation for `web_fetch` and `browser` tools. |
| `test_security_ssrf_path_traversal.py`| Filesystem Security | Path traversal blocks in `read`, `write`, `edit`, `bash`. |
| `test_bash_streaming.py` | Tool Execution | Streaming stdout/stderr, timeout handling, exit codes. |
| `test_evolution.py` | Self-Evolution | Trigger conditions, backup/undo mechanism, evolution prompt. |

## Running Tests

Tests are executed using the standard `unittest` discovery:

```bash
# Run all tests
python3 -m unittest discover tests

# Run a specific test file
python3 -m unittest tests/test_qianfan_provider.py
```

Before running tests, ensure all dependencies are installed, including those required for specific tools (e.g., `pypdf`, `docx`, `openpyxl` for document reading tests) [desktop/build/cowagent-backend.spec:97-106]().

Sources: [tests/test_qianfan_provider.py:1-10](), [tests/test_custom_provider_handlers.py:1-17](), [agent/tools/bash/bash.py:1-20](), [agent/tools/web_fetch/web_fetch.py:1-30](), [docs/memory/self-evolution.mdx:75-84]()

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/1.bug.yml](.github/ISSUE_TEMPLATE/1.bug.yml)
- [.github/ISSUE_TEMPLATE/2.feature.yml](.github/ISSUE_TEMPLATE/2.feature.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [cli/VERSION](cli/VERSION)
- [docs/docs.json](docs/docs.json)
- [docs/ja/releases/overview.mdx](docs/ja/releases/overview.mdx)
- [docs/ja/releases/v2.1.1.mdx](docs/ja/releases/v2.1.1.mdx)
- [docs/releases/overview.mdx](docs/releases/overview.mdx)
- [tests/test_models_handler.py](tests/test_models_handler.py)

</details>



CowAgent is an open-source project built by a global community. This guide provides the technical and procedural standards for contributing to the codebase, including issue reporting, pull request workflows, and extension patterns for new features.

## 1. General Principles and Policy

To maintain accessibility for a global developer base, the project enforces a strict language policy.

*   **Language Policy:** All issues, pull requests, code comments, and commit messages must be written in English `[CONTRIBUTING.md:7-10]()`.
*   **Version Check:** Before contributing, ensure you are on the latest version by checking the `cli/VERSION` file `[cli/VERSION:1-1]()` or running `cow status` `[.github/ISSUE_TEMPLATE/1.bug.yml:19-19]()`.

## 2. Issue Reporting

The project uses GitHub Issue Templates to standardize bug reports and feature requests.

### 2.1 Bug Reports
Bug reports require environment details and reproduction steps.
*   **Template:** `.github/ISSUE_TEMPLATE/1.bug.yml`
*   **Required Fields:**
    *   **Environment:** Version, OS, Python version, install method, and model/channel configuration `[.github/ISSUE_TEMPLATE/1.bug.yml:18-27]()`.
    *   **Reproduction:** Steps to reproduce, expected vs. actual behavior `[.github/ISSUE_TEMPLATE/1.bug.yml:29-39]()`.
    *   **Logs:** Relevant snippets from `run.log` (with `debug: true` enabled) `[.github/ISSUE_TEMPLATE/1.bug.yml:41-46]()`.

### 2.2 Feature Requests
Feature requests focus on the problem statement and proposed solutions.
*   **Template:** `.github/ISSUE_TEMPLATE/2.feature.yml`
*   **Fields:** Pain points and expected functionality `[.github/ISSUE_TEMPLATE/2.feature.yml:17-27]()`.

## 3. Pull Request Process

### 3.1 Branching and Workflow
1.  **Fork** the repository and branch from `master` `[CONTRIBUTING.md:24-24]()`.
2.  **Convention:** Use descriptive branch names like `feat/feature-name` or `fix/issue-description` `[CONTRIBUTING.md:25-25]()`.
3.  **Scope:** Keep PRs focused on one logical change `[CONTRIBUTING.md:26-26]()`.

### 3.2 Commit Standards
While [Conventional Commits](https://www.conventionalcommits.org/) are preferred, they are not strictly required. Standard prefixes include:
*   `feat:`: New features.
*   `fix:`: Bug fixes.
*   `docs:`: Documentation updates.
*   `refactor:`: Code changes that neither fix a bug nor add a feature.

### 3.3 PR Template
Contributors must fill out the PR template at `.github/PULL_REQUEST_TEMPLATE.md`, which includes a checklist for:
*   Testing locally `[.github/PULL_REQUEST_TEMPLATE.md:20-20]()`.
*   English code comments `[.github/PULL_REQUEST_TEMPLATE.md:21-21]()`.
*   Linking related issues (e.g., `closes #123`) `[.github/PULL_REQUEST_TEMPLATE.md:22-22]()`.

## 4. Extension Guides

### 4.1 Adding New Models
To add a new LLM provider or model:
1.  Implement a new class in the `models/` directory or update existing bots in `bot/`.
2.  If the model is OpenAI-compatible, it should likely inherit from `OpenAICompatibleBot`.
3.  Update the `BotFactory` to route the new `model` or `bot_type` string to your implementation.
4.  Add the model to the configuration templates.

### 4.2 Adding New Channels
Channels manage the connection between external platforms and the internal `Bridge`.
1.  Create a new channel class in `channel/`.
2.  Inherit from `ChatChannel` or `Channel`.
3.  Implement the `consume` and `produce` loop for message handling.
4.  Register the channel in `channel/channel_factory.py`.

### 4.3 Adding New Plugins
Plugins use an event-driven architecture to intercept or modify messages.
1.  Create a new directory in `plugins/`.
2.  Use the `@plugins.register` decorator.
3.  Define event handlers for `Event.ON_HANDLE_CONTEXT` or `Event.ON_DECORATE_REPLY`.

## 5. Technical Data Flow

The following diagrams illustrate the relationship between natural language concepts and the code entities used during the contribution process.

### Diagram 1: Contribution Workflow
This diagram maps the contribution process from identifying a need to code submission.

```mermaid
graph TD
    "User Need" -- "Natural Language" --> "Issue Template"
    "Issue Template" -- "Code Entity" --> B1[".github/ISSUE_TEMPLATE/1.bug.yml"]
    "Issue Template" -- "Code Entity" --> B2[".github/ISSUE_TEMPLATE/2.feature.yml"]
    B1 --> PR["Pull Request"]
    B2 --> PR
    PR -- "Code Entity" --> T1[".github/PULL_REQUEST_TEMPLATE.md"]
    T1 --> M["master branch"]
```
**Sources:** `[.github/ISSUE_TEMPLATE/1.bug.yml]()`, `[.github/ISSUE_TEMPLATE/2.feature.yml]()`, `[.github/PULL_REQUEST_TEMPLATE.md]()`, `[CONTRIBUTING.md]()`

### Diagram 2: Extending Capabilities
This diagram maps the high-level intent of "Adding a Feature" to the specific code directories and classes that need modification.

```mermaid
graph LR
    subgraph "Natural Language Space"
    A["Add New LLM"]
    B["Add New Platform"]
    C["Add Custom Logic"]
    end

    subgraph "Code Entity Space"
    A --> D["models/"]
    A --> E["bot/bot_factory.py"]
    B --> F["channel/"]
    B --> G["channel/channel_factory.py"]
    C --> H["plugins/"]
    C --> I["plugins/plugin_manager.py"]
    end
```
**Sources:** `[CONTRIBUTING.md]()`, `[docs/docs.json]()`

## 6. Testing Environment

Before submitting a PR, contributors must verify changes locally.

*   **Setup:**
    ```bash
    git clone https://github.com/zhayujie/CowAgent.git
    pip install -r requirements.txt
    pip install -e .
    cow start
    ```
    `[CONTRIBUTING.md:51-55]()`
*   **Unit Tests:** Tests are located in the `tests/` directory. For example, model-specific logic can be verified using `tests/test_models_handler.py` `[tests/test_models_handler.py:31-31]()`.

**Sources:**
* `CONTRIBUTING.md:7-10, 24-26, 51-55`
* `.github/ISSUE_TEMPLATE/1.bug.yml:18-27, 29-39, 41-46`
* `.github/ISSUE_TEMPLATE/2.feature.yml:17-27`
* `.github/PULL_REQUEST_TEMPLATE.md:20-22`
* `cli/VERSION:1-1`
* `tests/test_models_handler.py:31-31`
* `docs/docs.json:1-100`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent/evolution/executor.py](agent/evolution/executor.py)
- [agent/evolution/prompts.py](agent/evolution/prompts.py)
- [agent/prompt/builder.py](agent/prompt/builder.py)
- [agent/prompt/workspace.py](agent/prompt/workspace.py)
- [agent/protocol/agent.py](agent/protocol/agent.py)
- [agent/protocol/agent_stream.py](agent/protocol/agent_stream.py)
- [app.py](app.py)
- [bridge/agent_bridge.py](bridge/agent_bridge.py)
- [bridge/agent_initializer.py](bridge/agent_initializer.py)
- [bridge/bridge.py](bridge/bridge.py)
- [bridge/context.py](bridge/context.py)
- [channel/channel_factory.py](channel/channel_factory.py)
- [channel/chat_channel.py](channel/chat_channel.py)
- [common/const.py](common/const.py)
- [config-template.json](config-template.json)
- [config.py](config.py)
- [desktop/src/main/menu.ts](desktop/src/main/menu.ts)
- [desktop/src/renderer/src/App.tsx](desktop/src/renderer/src/App.tsx)
- [desktop/src/renderer/src/components/KnowledgeGraph.tsx](desktop/src/renderer/src/components/KnowledgeGraph.tsx)
- [desktop/src/renderer/src/i18n.ts](desktop/src/renderer/src/i18n.ts)
- [desktop/src/renderer/src/pages/KnowledgePage.tsx](desktop/src/renderer/src/pages/KnowledgePage.tsx)
- [desktop/src/renderer/src/types.ts](desktop/src/renderer/src/types.ts)
- [docs/channels/index.mdx](docs/channels/index.mdx)
- [docs/ja/README.md](docs/ja/README.md)
- [docs/ja/channels/index.mdx](docs/ja/channels/index.mdx)
- [docs/releases/v2.1.1.mdx](docs/releases/v2.1.1.mdx)
- [docs/zh/README.md](docs/zh/README.md)
- [docs/zh/releases/overview.mdx](docs/zh/releases/overview.mdx)
- [docs/zh/releases/v2.1.1.mdx](docs/zh/releases/v2.1.1.mdx)
- [plugins/dungeon/dungeon.py](plugins/dungeon/dungeon.py)
- [plugins/finish/finish.py](plugins/finish/finish.py)
- [plugins/godcmd/godcmd.py](plugins/godcmd/godcmd.py)
- [plugins/hello/hello.py](plugins/hello/hello.py)
- [plugins/plugin_manager.py](plugins/plugin_manager.py)
- [plugins/role/role.py](plugins/role/role.py)
- [plugins/role/roles.json](plugins/role/roles.json)
- [skills/knowledge-wiki/SKILL.md](skills/knowledge-wiki/SKILL.md)

</details>



This glossary defines the core technical terms, domain concepts, and architectural components of the CowAgent codebase. It serves as a reference for onboarding engineers to understand the mapping between natural language concepts and their implementation in code.

## Core System Concepts

### Channel
The entry and exit point for messages. A **Channel** abstracts the communication platform (e.g., WeChat, Feishu, Web) and handles the conversion between platform-specific protocols and the internal `Context`/`Reply` format.
*   **Base Class**: `Channel` in [channel/channel.py:1-10]().
*   **Abstraction**: `ChatChannel` in [channel/chat_channel.py:25-26]() handles common logic like session queuing, prefix matching, and group whitelist verification [channel/chat_channel.py:60-91]().
*   **Factory**: `ChannelFactory` in [channel/channel_factory.py:1-10]() instantiates channels based on the `channel_type` configuration.
*   **Lifecycle**: Managed by `ChannelManager` which runs each channel in its own daemon thread [app.py:43-48]().

### Bridge
A singleton dispatcher that routes requests to the appropriate processing engine (Chat, Voice, Translation, or Agent). It acts as the "brain" for model selection.
*   **Implementation**: `Bridge` class in [bridge/bridge.py:13-14]().
*   **Routing Logic**: Determines `bot_type` based on the `model` name or explicit `bot_type` config [bridge/bridge.py:24-88]().
*   **Agent Bridge**: A specialized bridge that handles the multi-turn "Agent Mode" logic and integrates with the COW bridge infrastructure [bridge/bridge.py:91](), [bridge/agent_bridge.py:3-10]().

### Context
A data structure that encapsulates a single message and its metadata as it flows through the system.
*   **Implementation**: `Context` class in [bridge/context.py:1-10]().
*   **ContextType**: Enum defining message types like `TEXT`, `VOICE`, `IMAGE`, `FILE`, `VIDEO`, `SHARING` [bridge/context.py:12-20]().
*   **Properties**: Contains `session_id`, `receiver`, and a `kwargs` dictionary for extensible metadata [channel/chat_channel.py:44-51]().

### Reply
The response generated by a Bot or Plugin, intended to be sent back to the user via a Channel.
*   **Implementation**: `Reply` class in [bridge/reply.py:1-10]().
*   **ReplyType**: Defines how the channel should render the response (e.g., `TEXT`, `IMAGE_URL`, `VOICE`, `FILE`, `INFO`, `ERROR`) [bridge/reply.py:12-20]().

### Bot
The interface for Large Language Models (LLMs). Each provider (OpenAI, Claude, DeepSeek, etc.) has a specific Bot implementation.
*   **Base Class**: `Bot` in [models/bot.py:1-10]().
*   **Factory**: `create_bot` in [models/bot_factory.py:1-10]() instantiates the correct provider class based on the string identifier defined in `common/const.py` [common/const.py:2-20]().

---

## Agent Mode Concepts

### AgentStreamExecutor
The core engine for "Agent Mode". It manages the **Plan-Execute-Observe** loop, allowing the model to call tools multiple times to solve a complex query.
*   **Implementation**: `AgentStreamExecutor` in [agent/protocol/agent_stream.py:80-81]().
*   **Loop Logic**: The `run_stream` method manages multi-turn reasoning and tool-call resolution [agent/protocol/agent_stream.py:175-180]().
*   **Safety**: Includes `tool_failure_history` to track and prevent repeated tool failures [agent/protocol/agent_stream.py:134]().

### Workspace
A directory-based structure used by the Agent to store its "identity" and "working memory" in Markdown files.
*   **Key Files**: `AGENT.md` (Persona), `USER.md` (User info), `RULE.md` (Constraints) [agent/prompt/builder.py:98-100]().
*   **Bootstrap**: `BOOTSTRAP.md` is used for onboarding and initial instructions [agent/prompt/builder.py:100]().
*   **Knowledge**: `knowledge/index.md` serves as the entry point for structured knowledge [agent/prompt/builder.py:133-134]().

### Skill
A piece of executable logic (often Python) that the Agent can "install" and use to extend its capabilities beyond built-in tools.
*   **Manager**: `SkillManager` in [agent/skills/manager.py:1-10]().
*   **Definition**: Skills are defined in `SKILL.md` with frontmatter metadata [skills/knowledge-wiki/SKILL.md:1-10]().

### Memory System
A dual-pathway system for persisting long-term information.
*   **MemoryManager**: Handles vector-based and keyword-based retrieval of past interactions [agent/prompt/builder.py:129-130]().
*   **Reasoning Truncation**: To prevent DB bloat, long reasoning/thinking blocks are truncated to `MAX_STORED_REASONING_CHARS` (4KB) before storage [agent/protocol/agent_stream.py:32-44]().

---

## Technical Diagrams

### Message Flow: Natural Language to Code Entities
This diagram shows how a raw user message (Natural Language Space) is transformed into code objects and routed through the system (Code Entity Space).

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User: 'Create a summary of this file'"]
    end

    subgraph "Code Entity Space"
        subgraph "Channel Layer"
            CC["ChatChannel (_compose_context)"]
            CTX["Context Object (ContextType.FILE)"]
        end

        subgraph "Bridge Layer"
            BR["Bridge (fetch_reply_content)"]
            AB["AgentBridge (call)"]
        end

        subgraph "Execution Layer"
            ASE["AgentStreamExecutor (run_stream)"]
            LLM["LLM (e.g., ClaudeAPIBot)"]
            TOOL["BaseTool (e.g., read)"]
        end
    end

    UserMsg --> CC
    CC --> CTX
    CTX --> BR
    BR --> AB
    AB --> ASE
    ASE <--> LLM
    ASE --> TOOL
    TOOL -- "File Content" --> ASE
```
**Sources**: [channel/chat_channel.py:44-50](), [bridge/bridge.py:150-151](), [agent/protocol/agent_stream.py:175-180](), [bridge/agent_bridge.py:139-146]()

### System Configuration & Initialization
This diagram maps configuration keys to the code components they initialize during the application startup process.

```mermaid
graph LR
    subgraph "Config Space (config.json)"
        C1["channel_type: 'web'"]
        C2["model: 'deepseek-v4-flash'"]
        C3["agent: true"]
    end

    subgraph "Code Entity Space"
        CF["channel_factory.create_channel()"]
        BF["BotFactory.create_bot()"]
        AI["AgentInitializer (initialize_workspace)"]
        PM["PluginManager (load_plugins)"]
    end

    C1 --> CF
    C2 --> BF
    C3 --> AI
    PM -- "Scan @plugins.register" --> PM
```
**Sources**: [app.py:72-76](), [models/bot_factory.py:1-10](), [bridge/agent_initializer.py:1-10](), [config.py:16-37]()

---

## Terminology Reference Table

| Term | Code Reference | Description |
| :--- | :--- | :--- |
| **EventContext** | `plugins/event.py` | A wrapper for `Context` used in the plugin system to allow plugins to modify or interrupt message flow [channel/chat_channel.py:97-98](). |
| **Godcmd** | `plugins/godcmd/godcmd.py` | An administrative plugin providing `#` commands for system management (e.g., `#auth`, `#model`, `#plist`) [plugins/godcmd/godcmd.py:20-134](). |
| **LinkAI** | `bridge/bridge.py` | A specialized provider that supports cloud-hosted knowledge bases and agent-mode models [bridge/bridge.py:82-88](). |
| **Thinking Mode** | `agent/protocol/agent_stream.py` | A feature where the bot's internal "reasoning" process is captured. Controlled by `enable_thinking` config [agent/protocol/agent_stream.py:25-32](). |
| **Cow CLI** | `README.md` | A management tool for starting, stopping, and updating the service, and managing skills via terminal [README.md:90-96](). |
| **MCP** | `README.md` | Model Context Protocol integration allowing the agent to use standardized external tools [README.md:41](). |

**Sources**: [plugins/godcmd/godcmd.py:20-134](), [bridge/bridge.py:82-88](), [agent/protocol/agent_stream.py:25-32](), [README.md:90-96](), [README.md:41]()