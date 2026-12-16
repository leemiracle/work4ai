<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · page 4 External Integrations · fetched 2026-11-19 -->

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.fr.md](docs/README.fr.md)
- [docs/README.ja-JP.md](docs/README.ja-JP.md)
- [docs/README.ko-KR.md](docs/README.ko-KR.md)
- [docs/README.md](docs/README.md)
- [docs/README.ru-RU.md](docs/README.ru-RU.md)
- [docs/README.vi.md](docs/README.vi.md)
- [docs/README.zh-CN.md](docs/README.zh-CN.md)

</details>



External Integrations enable AIRI to interact with various platforms and services beyond the core desktop, web, and mobile applications. These integrations extend AIRI's capabilities to Discord voice channels, Telegram messaging, Minecraft gameplay, Twitter/X automation, and macOS desktop orchestration. Each integration operates as an independent service that connects to the AIRI server runtime via WebSocket, allowing bi-directional communication and coordinated behavior across platforms.

For information about the internal server architecture that powers these integrations, see [Real-time Communication](#3.4). For details on how character behavior is orchestrated in response to external events, see [Animation and Motion Systems](#3.6.4).

---

## Integration Architecture

All external integrations follow a common architectural pattern: they are standalone services (typically Node.js) that connect to the AIRI server runtime using the `@proj-airi/server-sdk` client library (`packages/server-sdk/package.json:1-46`()). This enables them to send input events, receive output events, and participate in the distributed module system.

### Service Connection Pattern

Title: Integration Service Connection Architecture

```mermaid
graph TB
    subgraph "External_Platform_Space"
        PlatformAPI["PlatformAPI"] --> PlatformTarget["Discord/Telegram/Minecraft/Twitter"]
    end
    
    subgraph "Integration_Service_Entity"
        PlatformAdapter["PlatformAdapter"] --> EventTranslation["EventTranslation"]
        ServerSDKClient["ServerSDKClient"] --> ProjAiriServerSDK["@proj-airi/server-sdk"]
        EventHandler["EventHandler"] --> OnEventCallbacks["onEventCallbacks"]
    end
    
    subgraph "AIRI_Server_Runtime_Space"
        WSServer["WSServer"] --> ProjAiriServerRuntime["@proj-airi/server-runtime"]
        Peers["Peers"] --> AuthenticatedPeers["AuthenticatedPeers"]
        Router["Router"] --> EventRouter["EventRouter"]
    end
    
    subgraph "AIRI_Core_Applications"
        StageWeb["StageWeb"] --> AppsStageWeb["apps/stage-web"]
        StageTamagotchi["StageTamagotchi"] --> AppsStageTamagotchi["apps/stage-tamagotchi"]
        CharOrch["CharOrch"] --> CharacterOrchestrator["CharacterOrchestrator"]
    end
    
    PlatformAPI -->|Platform_Events| PlatformAdapter
    PlatformAdapter -->|Module_Events| ServerSDKClient
    ServerSDKClient <-->|WebSocket| WSServer
    WSServer --> Peers
    Peers --> Router
    Router -.->|input:text| StageWeb
    Router -.->|input:text| StageTamagotchi
    Router -.->|spark:notify| CharOrch
    CharOrch -.->|output:gen-ai:chat:message| Router
    Router -.->|Routed_Events| ServerSDKClient
    ServerSDKClient -->|Response_Events| EventHandler
    EventHandler -->|Platform_Actions| PlatformAPI
```

Sources:  
- `packages/server-sdk/package.json:1-46`()  
- `apps/stage-web/package.json:1-151`()  
- `apps/stage-tamagotchi/package.json:1-197`()  
- `packages/server-runtime/package.json:1-52`()  

---

## Integration Services Overview

### Minecraft Bot

The Minecraft bot integration allows AIRI to act as an autonomous agent within the Minecraft game world (`pnpm-workspace.yaml:30-30`()). It leverages the `mineflayer` library for interacting with the game environment including movement, interaction, and events. The bot's architecture centers on the `Brain` class, which manages an event queue and cognitive loop for decision making.

For details, see [Minecraft Bot](#4.1).

Sources:  
- `pnpm-workspace.yaml:30-30`()  

---

### Discord Bot

The Discord bot integration enables AIRI to participate in Discord voice channels and text conversations (`pnpm-workspace.yaml:52-52`()). This is realized by the AIRI Discord adapter which translates Discord events into AIRI's internal protocol. It uses `@discordjs/voice` for audio connection and voice interaction.

For details, see [Discord Bot](#4.2).

Sources:  
- `pnpm-workspace.yaml:52-52`()  

---

### Telegram Bot

The Telegram bot allows AIRI to interface with Telegram groups and users using the `grammy` framework (`pnpm-workspace.yaml:76-76`()). It maintains persistent conversation history stored in PostgreSQL via Drizzle ORM.

For details, see [Telegram Bot](#4.3).

Sources:  
- `pnpm-workspace.yaml:76-76`()  

---

### Twitter/X Service

The Twitter/X service leverages the Stagehand browser automation framework to interact with the Twitter web interface (`README.md:27-30`()). By automating browser sessions, AIRI can perform actions like tweeting, replying, and following users.

For details, see [Twitter/X Service](#4.4).

Sources:  
- `README.md:27-30`()  

---

### Satori Bot (Multi-Platform)

The Satori bot integration is a multi-platform bridge that connects to services like QQ, Telegram, Discord, and Lark through a Koishi protocol bridge (`README.md:27-30`()). It operates a standalone cognitive loop using `SparkNotifyAgent`.

For details, see [Satori Bot (Multi-Platform)](#4.5).

Sources:  
- `README.md:27-30`()  

---

### Computer Use MCP Service

The `computer-use-mcp` service extends AIRI's abilities to desktop orchestration on macOS (`apps/stage-tamagotchi/package.json:161-161`()). Using the Model Context Protocol SDK, it observes desktop windows, injects input events, and executes terminal commands.

For details, see [Computer Use MCP Service](#4.6).

Sources:  
- `apps/stage-tamagotchi/package.json:161-161`()  

---

## Integration Data Flow Sequence

Title: Integration Event Processing Sequence

```mermaid
sequenceDiagram
    participant Ext as "ExternalPlatformAPI"
    participant Svc as "IntegrationService"
    participant SDK as "@proj-airi/server-sdk"
    participant Core as "AIRIServerRuntime"

    Ext->>Svc: "Platform Event (Message/Action)"
    Svc->>SDK: "sendEvent('input:text', payload)"
    SDK->>Core: "WebSocket Message"
    Note over Core: "Route to AI Character"
    Core-->>SDK: "WebSocket Response (output:gen-ai:chat:message)"
    SDK-->>Svc: "onEvent('output:gen-ai:chat:message')"
    Svc->>Ext: "Execute Platform Action (Reply/Move)"
```

Sources:  
- `packages/server-sdk/package.json:1-46`()  
- `packages/server-runtime/package.json:1-52`()  

---

This page serves as the high-level overview and entry point to the various external integration services that extend AIRI into multiple platforms. Each integration has a dedicated child page for in-depth technical details and usage instructions:

- See [Minecraft Bot](#4.1) for the autonomous Minecraft agent.  
- See [Discord Bot](#4.2) for Discord integration with voice and text.  
- See [Telegram Bot](#4.3) for Telegram messaging integration.  
- See [Twitter/X Service](#4.4) for Twitter automation.  
- See [Satori Bot (Multi-Platform)](#4.5) for multi-platform chat bridges.  
- See [Computer Use MCP Service](#4.6) for macOS desktop automation.

Sources:  
- `README.md:1-516`()  
- `pnpm-workspace.yaml:1-100`()

---

