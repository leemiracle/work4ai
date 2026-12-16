<!-- source: DeepWiki mcp.deepwiki.com · repo osaurus-ai/osaurus · page 12 Automation: Schedules, Watchers, and Agent Channels · fetched 2026-11-16 -->

# Automation: Schedules, Watchers, and Agent Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Packages/OsaurusCore/Identity/PairingRateLimiter.swift](Packages/OsaurusCore/Identity/PairingRateLimiter.swift)
- [Packages/OsaurusCore/Managers/ScheduleManager.swift](Packages/OsaurusCore/Managers/ScheduleManager.swift)
- [Packages/OsaurusCore/Managers/TaskDispatcher.swift](Packages/OsaurusCore/Managers/TaskDispatcher.swift)
- [Packages/OsaurusCore/Models/AgentChannel/AgentChannelConfiguration.swift](Packages/OsaurusCore/Models/AgentChannel/AgentChannelConfiguration.swift)
- [Packages/OsaurusCore/Models/AgentChannel/AgentChannelCustomJSONModels.swift](Packages/OsaurusCore/Models/AgentChannel/AgentChannelCustomJSONModels.swift)
- [Packages/OsaurusCore/Models/Schedule/Schedule.swift](Packages/OsaurusCore/Models/Schedule/Schedule.swift)
- [Packages/OsaurusCore/Models/Schedule/ScheduleRunHistory.swift](Packages/OsaurusCore/Models/Schedule/ScheduleRunHistory.swift)
- [Packages/OsaurusCore/Models/Schedule/ScheduleStore.swift](Packages/OsaurusCore/Models/Schedule/ScheduleStore.swift)
- [Packages/OsaurusCore/Services/AgentChannel/AgentChannelConnectionManager.swift](Packages/OsaurusCore/Services/AgentChannel/AgentChannelConnectionManager.swift)
- [Packages/OsaurusCore/Services/AgentChannel/AgentChannelConnectionService.swift](Packages/OsaurusCore/Services/AgentChannel/AgentChannelConnectionService.swift)
- [Packages/OsaurusCore/Services/AgentChannel/AgentChannelCustomJSONRunner.swift](Packages/OsaurusCore/Services/AgentChannel/AgentChannelCustomJSONRunner.swift)
- [Packages/OsaurusCore/Services/Context/AgentChannelEvalHarness.swift](Packages/OsaurusCore/Services/Context/AgentChannelEvalHarness.swift)
- [Packages/OsaurusCore/Services/Schedule/ScheduleHistoryService.swift](Packages/OsaurusCore/Services/Schedule/ScheduleHistoryService.swift)
- [Packages/OsaurusCore/Storage/AgentChannelMessageStore.swift](Packages/OsaurusCore/Storage/AgentChannelMessageStore.swift)
- [Packages/OsaurusCore/Tests/AgentChannel/CustomJSONAgentChannelRunnerTests.swift](Packages/OsaurusCore/Tests/AgentChannel/CustomJSONAgentChannelRunnerTests.swift)
- [Packages/OsaurusCore/Tests/Discord/DiscordConnectionTests.swift](Packages/OsaurusCore/Tests/Discord/DiscordConnectionTests.swift)
- [Packages/OsaurusCore/Tests/Schedule/ScheduleExecutionAnchorTests.swift](Packages/OsaurusCore/Tests/Schedule/ScheduleExecutionAnchorTests.swift)
- [Packages/OsaurusCore/Tests/Schedule/ScheduleHistoryServiceTests.swift](Packages/OsaurusCore/Tests/Schedule/ScheduleHistoryServiceTests.swift)
- [Packages/OsaurusCore/Tests/Schedule/ScheduleNextRunPreviewTests.swift](Packages/OsaurusCore/Tests/Schedule/ScheduleNextRunPreviewTests.swift)
- [Packages/OsaurusCore/Tests/Schedule/ScheduleRunHistoryStoreTests.swift](Packages/OsaurusCore/Tests/Schedule/ScheduleRunHistoryStoreTests.swift)
- [Packages/OsaurusCore/Tests/Service/HeadlessLoadIntentTests.swift](Packages/OsaurusCore/Tests/Service/HeadlessLoadIntentTests.swift)
- [Packages/OsaurusCore/Tools/AgentChannelTools.swift](Packages/OsaurusCore/Tools/AgentChannelTools.swift)
- [Packages/OsaurusEvals/Suites/AgentChannels/README.md](Packages/OsaurusEvals/Suites/AgentChannels/README.md)
- [docs/AGENT_CHANNELS.md](docs/AGENT_CHANNELS.md)
- [docs/SCHEDULES.md](docs/SCHEDULES.md)

</details>



This page covers Osaurus's automation and external connectivity systems: **Schedules**, which trigger AI tasks at calendar-based times; **Watchers**, which trigger AI tasks in response to file system changes; and **Agent Channels**, which connect agents to external messaging platforms like Discord, Slack, Telegram, n8n, WhatsApp, and iMessage.

For details on the execution engine that handles dispatched tasks, see [Work Mode and Background Execution](#7). For details on the background task lifecycle, see [Window and Management Shell](#11.2).

---

## System Overview

Osaurus provides three primary automation vectors. Schedules and Watchers drive local autonomous tasks, while Agent Channels provide the infrastructure for agents to interact with external messaging environments. 

**System Architecture: Automation & Channels**

```mermaid
graph TD
    subgraph "UI Layer"
        SV["SchedulesView"]
        WV["WatchersView"]
        ACV["AgentChannelConnectionCenterView"]
    end

    subgraph "Manager Layer"
        SM["ScheduleManager"]
        WM["WatcherManager"]
        ACCM["AgentChannelConnectionManager"]
    end

    subgraph "Service Layer"
        ACCS["AgentChannelConnectionService"]
        DCS["DiscordConnectionService"]
        SCS["SlackConnectionService"]
        TCS["TelegramConnectionService"]
IMCS["IMessageConnectionService"]
WACS["WhatsAppConnectionService"]
        FSE["FSEventStream (CoreServices)"]
    end

    SV --> SM
    WV --> WM
    ACV --> ACCM
    
    SM --> TD["TaskDispatcher"]
    WM --> TD
    
    ACCM --> ACCS
    ACCS --> DCS
    ACCS --> SCS
    ACCS --> TCS
ACCS --> IMCS
ACCS --> WACS
    ACCS --> CH["Custom HTTP Adapters"]
    
    WM --> FSE
    
    TD --> BTM["BackgroundTaskManager"]
    BTM --> EC["ExecutionContext"]
    EC --> CS["ChatSession"]
```

Sources: [Packages/OsaurusCore/Managers/ScheduleManager.swift:26-43](), [Packages/OsaurusCore/Services/AgentChannel/AgentChannelConnectionService.swift:36-54]()

---

## Schedules and Watchers

Schedules and Watchers allow agents to perform work without manual user intervention by dispatching prompts to a headless `ExecutionContext`. For deep technical details, run history mechanics, and convergence loop implementations, see [Schedules and Watchers](#12.1).

### Schedules
Schedules execute a fixed prompt against an agent at recurring intervals or calendar slots.
- **ScheduleManager**: A `@MainActor` singleton that manages the lifecycle of schedules and arms a `timerTask` to trigger executions [Packages/OsaurusCore/Managers/ScheduleManager.swift:26-43]().
- **NextRunScheduler**: Handles the logic for determining the next fire date based on `ScheduleFrequency` [Packages/OsaurusCore/Models/Schedule/Schedule.swift:107-178]().
- **Persistence**: Schedules are saved via `ScheduleStore` on a dedicated background `ioQueue` to prevent main-thread hangs [Packages/OsaurusCore/Managers/ScheduleManager.swift:97-106]().
- **Run History**: Each schedule maintains a `runHistory` of `ScheduleRunHistoryEntry` objects, tracking status, start/end times, and associated chat sessions [Packages/OsaurusCore/Models/Schedule/ScheduleRunHistory.swift:41-87]().

### Watchers
Watchers monitor directories for file system changes to trigger AI workflows.
- **WatcherManager**: Monitors file system events using `FSEventStreamRef`.
- **DirectoryFingerprint**: Uses directory state diffing to ensure convergence. The LLM acts, then the manager re-fingerprints; if the directory is stable, the loop terminates.
- **Resolved Paths**: Resolves security-scoped bookmarks once and memoizes them in `resolvedWatchPaths` to avoid expensive IPC stalls during event processing.

**Code Entity Space: Natural Language Schedule to Task Dispatch**

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLSchedule["User defines 'Morning Briefing' daily at 9:00 AM"]
    end

    subgraph "Code Entity Space"
        SF["ScheduleFrequency"]
        NRS["Schedule.nextRunDate(after:)"]
        SM["ScheduleManager"]
        TD["TaskDispatcher"]
        EC["ExecutionContext"]

        NLSchedule --> SF
        SF --> NRS
        NRS --> SM
        SM -->|Trigger Event| TD
        TD -->|Headless Run| EC
    end
```

Sources: [Packages/OsaurusCore/Managers/ScheduleManager.swift:26-106](), [Packages/OsaurusCore/Models/Schedule/Schedule.swift:107-178](), [Packages/OsaurusCore/Managers/TaskDispatcher.swift:15-21]()

---

## Agent Channels

Agent Channels are provider-neutral communication connections that expose agent actions across Discord, Slack, Telegram, and custom HTTP endpoints. For complete details on transport runtimes, message stores, action verbs, and inbound authorization policies, see [Agent Channels](#12.2).

### Unified Communication
Instead of per-platform tools, agents use a standard set of action verbs through `agent_channel_*` tools, which are translated by provider-specific adapters.
- **Standard Actions**: Includes `diagnostics`, `list_spaces`, `read_messages`, `send_message`, `reply_thread`, `edit_message`, and `add_reaction` [docs/AGENT_CHANNELS.md:9-22](). These are defined by the `AgentChannelAction` enum [Packages/OsaurusCore/Models/AgentChannel/AgentChannelConfiguration.swift:20-34]().
- **Native Adapters**: Currently supports `DiscordConnectionService`, `SlackConnectionService`, `TelegramConnectionService`, `IMessageConnectionService`, and `WhatsAppConnectionService` [Packages/OsaurusCore/Services/AgentChannel/AgentChannelConnectionService.swift:46-54]().
- **Tool Access**: These tools are denied to external HTTP/MCP surfaces; they must originate from the Osaurus app surface to ensure local connection policy and confirmations are applied [docs/AGENT_CHANNELS.md:28-32]().

### Security and Policy
- **Inbound Authorization**: A pre-dispatch gate (`AgentChannelInboundAuthorizationPolicy`) that evaluates sender IDs, room allowlists, and bot status before external content reaches an agent [Packages/OsaurusCore/Models/AgentChannel/AgentChannelConfiguration.swift:149-180]().
- **Write Kill Switch**: A global `ChannelWriteKillSwitch` can disable all outbound channel writes instantly [Packages/OsaurusCore/Services/AgentChannel/AgentChannelConnectionService.swift:57-65]().
- **Message Store**: `AgentChannelMessageStore` provides a durable, provider-neutral SQLite database for tracking inbound/outbound messages and preventing duplicate processing [Packages/OsaurusCore/Storage/AgentChannelMessageStore.swift:1-40](). It stores `AgentChannelStoredMessage` and `AgentChannelAuditRecord` entries [Packages/OsaurusCore/Storage/AgentChannelMessageStore.swift:76-118](), [Packages/OsaurusCore/Storage/AgentChannelMessageStore.swift:195-197]().

**Code Entity Space: External Event to Agent Tool**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User sends message in Slack/Discord"]
    end

    subgraph "Code Entity Space"
        DCS["DiscordConnectionService"]
        SCS["SlackConnectionService"]
        IMCS["IMessageConnectionService"]
        WACS["WhatsAppConnectionService"]
        ACMS["AgentChannelMessageStore"]
        IAP["AgentChannelInboundAuthorizationPolicy"]
        ACCS["AgentChannelConnectionService"]
        ACT["AgentChannelTools"]

        UserMsg --> DCS
        UserMsg --> SCS
        UserMsg --> IMCS
        UserMsg --> WACS
        DCS --> IAP
        SCS --> IAP
        IMCS --> IAP
        WACS --> IAP
        IAP -->|Audit Decision: Accepted| ACMS
        ACMS --> ACCS
        ACCS -->|Dispatch| ACT
    end
```

Sources: [docs/AGENT_CHANNELS.md:1-68](), [Packages/OsaurusCore/Services/AgentChannel/AgentChannelConnectionService.swift:98-136](), [Packages/OsaurusCore/Models/AgentChannel/AgentChannelConfiguration.swift:20-34](), [Packages/OsaurusCore/Tools/AgentChannelTools.swift:10-38]()

---

## Channel Providers: Discord, Slack, Telegram, n8n, WhatsApp, iMessage

Osaurus provides robust per-provider connection services, settings views, and authentication flows. For details on configuration models, setup flows, pairing codes, keychain credential storage, and release runbooks, see [Channel Providers: Discord, Slack, Telegram, n8n, WhatsApp, iMessage](#12.3).

- **Per-Provider Services**: Dedicated connection services like `DiscordConnectionService`, `SlackConnectionService`, `TelegramConnectionService`, `IMessageConnectionService`, and `WhatsAppConnectionService` handle API interactions, long-polling, and Socket Mode connections [Packages/OsaurusCore/Services/AgentChannel/AgentChannelConnectionService.swift:46-54]().
- **Credential Storage**: Securely backed by the macOS Keychain and JSON-backed configuration stores. For example, `DiscordConnectionService` saves bot tokens and configurations, ensuring tokens are not persisted to disk [Packages/OsaurusCore/Tests/Discord/DiscordConnectionTests.swift:17-42]().
- **Release Runbooks**: Documented operational guides ensure safe rollout and permission verification (e.g., Full Disk Access for iMessage helpers) [docs/AGENT_CHANNELS.md:100-107]().

Sources: [docs/AGENT_CHANNELS.md:73-135](), [Packages/OsaurusCore/Services/AgentChannel/AgentChannelConnectionService.swift:36-74](), [Packages/OsaurusCore/Tests/Discord/DiscordConnectionTests.swift:17-42]()

---

## Management and UI

Automation and Channels are managed via the Management Window infrastructure.

- **SchedulesView / WatchersView**: Grid-based interfaces for creating and monitoring local automation tasks.
- **AgentChannelConnectionCenterView**: Interface for configuring external connections, managing secrets in the Keychain, and viewing connection diagnostics.
- **ManagementBadgeStore**: Keeps O(1) lookups for per-agent schedule and watcher counts to update UI badges efficiently [Packages/OsaurusCore/Managers/ScheduleManager.swift:39-43]().
- **Diagnostics**: Each connection provides detailed status via `agent_channel_diagnostics`, reporting missing credentials, rate limits, or transport health [Packages/OsaurusCore/Services/AgentChannel/AgentChannelConnectionService.swift:98-136]().

Sources: [Packages/OsaurusCore/Managers/ScheduleManager.swift:39-43](), [Packages/OsaurusCore/Services/AgentChannel/AgentChannelConnectionService.swift:66-82](), [Packages/OsaurusCore/Services/AgentChannel/AgentChannelConnectionService.swift:98-136]()

---

