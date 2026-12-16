<!-- source: DeepWiki mcp.deepwiki.com · repo zhayujie/CowAgent · page 10 Cloud Integration (LinkAI) · fetched 2026-11-19 -->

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

