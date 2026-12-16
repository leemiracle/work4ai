<!-- source: DeepWiki mcp.deepwiki.com · repo punkpeye/awesome-mcp-servers · extra page Communication & Social · fetched 2026-11-19 -->

# Communication & Social

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-th.md](README-th.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document covers MCP servers that enable AI models to interact with communication platforms and social media services. These servers provide message management, channel operations, post scheduling, and other communication-related capabilities through standardized MCP interfaces.

For developer tools and version control integrations, see [Developer Tools](#3.4.3). For cloud platform integrations, see [Cloud Platforms](#3.4.1).

---

## Overview

Communication & Social servers enable LLM-powered applications to send, receive, and manage messages across various platforms. These implementations fall into five primary categories: messaging platforms, email services, social media networks, meeting platforms, and project management tools.

**Sources**: [README.md:356-402]()

---

## Communication Server Architecture

```mermaid
graph TB
    subgraph "MCP Clients"
        Claude["Claude Desktop"]
        Cursor["Cursor IDE"]
        Custom["Custom MCP Clients"]
    end
    
    subgraph "Communication MCP Servers"
        subgraph "Messaging Platforms"
            Slack["korotovsky/slack-mcp-server"]
            Telegram["chigwell/telegram-mcp"]
            Discord["saseq/discord-mcp"]
            WhatsApp["YCloud-Developers/ycloud-whatsapp-mcp-server"]
        end
        
        subgraph "Email Services"
            Gmail["MarkusPfundstein/mcp-gsuite"]
            InboxZero["elie222/inbox-zero"]
            Courier["trycourier/courier-mcp"]
        end
        
        subgraph "Social Media"
            Twitter["adhikasp/mcp-twikit"]
            Bluesky["keturiosakys/bluesky-context-server"]
            Reddit["YangLiangwei/PersonalizationMCP"]
        end
        
        subgraph "Meeting Platforms"
            Zoom["joinly-ai/joinly"]
            Teams["InditexTech/mcp-teams-server"]
            GoogleMeet["OverQuotaAI/chatterboxio-mcp-server"]
        end
        
        subgraph "Project Management"
            Jira["KS-GEN-AI/jira-mcp-server"]
            Linear["tacticlaunch/mcp-linear"]
            Notion["danhilse/notion_mcp"]
        end
    end
    
    subgraph "External APIs"
        SlackAPI["Slack API"]
        TelegramAPI["Telegram API"]
        DiscordAPI["Discord API"]
        GmailAPI["Gmail API"]
        TwitterAPI["Twitter API"]
        ZoomAPI["Zoom API"]
        JiraAPI["Jira API"]
    end
    
    Claude --> Slack
    Cursor --> Telegram
    Custom --> Discord
    
    Slack --> SlackAPI
    Telegram --> TelegramAPI
    Discord --> DiscordAPI
    Gmail --> GmailAPI
    Twitter --> TwitterAPI
    Zoom --> ZoomAPI
    Jira --> JiraAPI
```

**Sources**: [README.md:356-402]()

---

## Messaging Platform Servers

### Slack Integration

Multiple Slack server implementations provide varying capabilities:

| Repository | Language | Transport | Key Features |
|------------|----------|-----------|--------------|
| `korotovsky/slack-mcp-server` | TypeScript | Cloud | Most powerful implementation |
| `jtalk22/slack-mcp-server` | TypeScript | Cloud/Local | Browser token support, Web UI |
| `modelcontextprotocol/server-slack` | TypeScript | Cloud | Official reference implementation |

**Authentication Flow**:
```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "slack-mcp-server"
    participant SlackAPI as "Slack API"
    
    Client->>Server: "Initialize connection"
    Server->>Client: "Request OAuth token"
    Client->>Server: "Provide SLACK_BOT_TOKEN"
    Server->>SlackAPI: "Authenticate with token"
    SlackAPI->>Server: "Session established"
    Server->>Client: "Ready for operations"
    
    Client->>Server: "Tool: list_channels"
    Server->>SlackAPI: "conversations.list"
    SlackAPI->>Server: "Channel data"
    Server->>Client: "Formatted channel list"
    
    Client->>Server: "Tool: send_message"
    Server->>SlackAPI: "chat.postMessage"
    SlackAPI->>Server: "Message confirmation"
    Server->>Client: "Success response"
```

**Sources**: [README.md:381-388]()

### Telegram Integration

Two primary implementations offer different programming language choices:

| Repository | Language | Capabilities |
|------------|----------|--------------|
| `chigwell/telegram-mcp` | Python | User data, dialog management, messages, read status |
| `chaindead/telegram-mcp` | Go | User data, dialog management, messages, read status |

**Sources**: [README.md:369-370]()

### Discord Integration

```mermaid
graph LR
    MCPClient["MCP Client"]
    DiscordServer["saseq/discord-mcp"]
    DiscordAPI["Discord API"]
    
    MCPClient -->|"Tool calls"| DiscordServer
    DiscordServer -->|"REST API"| DiscordAPI
    DiscordServer -->|"WebSocket"| DiscordAPI
    DiscordAPI -->|"Events"| DiscordServer
    DiscordServer -->|"Formatted results"| MCPClient
```

The `saseq/discord-mcp` server supports both Java and TypeScript implementations, running locally with full Discord automation capabilities.

**Sources**: [README.md:396]()

### WhatsApp Integration

| Repository | Platform | Auth Method |
|------------|----------|-------------|
| `YCloud-Developers/ycloud-whatsapp-mcp-server` | YCloud WhatsApp Business | API Key |
| `lharries/whatsapp-mcp` | Personal WhatsApp | Local DB access |

**Sources**: [README.md:389, 399]()

---

## Email Service Servers

### Gmail Integration

```mermaid
graph TB
    subgraph "Gmail MCP Servers"
        GSuite["MarkusPfundstein/mcp-gsuite<br/>Python, Cloud"]
        InboxZero["elie222/inbox-zero<br/>Python, Cloud"]
    end
    
    subgraph "Gmail API Features"
        SendEmail["Send emails"]
        ReadEmail["Read messages"]
        SearchEmail["Search inbox"]
        ManageLabels["Manage labels"]
        FilterEmail["Filter messages"]
    end
    
    subgraph "Extended Features"
        ReplyTracking["Reply tracking"]
        FollowUp["Follow-up detection"]
        SmartFilters["Smart filtering"]
    end
    
    GSuite --> SendEmail
    GSuite --> ReadEmail
    GSuite --> SearchEmail
    GSuite --> ManageLabels
    
    InboxZero --> FilterEmail
    InboxZero --> ReplyTracking
    InboxZero --> FollowUp
    InboxZero --> SmartFilters
```

**Key Implementations**:
- `MarkusPfundstein/mcp-gsuite`: Core Gmail and Google Calendar integration
- `elie222/inbox-zero`: Enhanced Gmail with inbox management intelligence (reply detection, follow-up tracking)

**Sources**: [README.md:200, 373]()

### Multi-Channel Email Servers

The `trycourier/courier-mcp` server provides unified multi-channel communication:

| Feature | Description |
|---------|-------------|
| Channels | Email, SMS, Push, Slack, Teams |
| Operations | Send messages, update lists, invoke automations |
| Language | TypeScript |
| Transport | Cloud |

**Sources**: [README.md:366]()

---

## Social Media Servers

### Twitter/X Integration

```mermaid
graph LR
    Client["MCP Client"]
    TwikitServer["adhikasp/mcp-twikit<br/>Python Cloud"]
    TwitterAPI["Twitter/X API"]
    
    Client -->|"search_tweets"| TwikitServer
    Client -->|"get_timeline"| TwikitServer
    TwikitServer -->|"Authenticated requests"| TwitterAPI
    TwitterAPI -->|"Tweet data"| TwikitServer
    TwikitServer -->|"Formatted results"| Client
```

**Capabilities**:
- Search tweets by keyword
- Retrieve user timelines
- Timeline filtering

**Sources**: [README.md:361]()

### Bluesky Integration

Repository: `keturiosakys/bluesky-context-server`
- Language: TypeScript
- Transport: Cloud
- Features: Query posts, user profiles, interaction

**Sources**: [README.md:386]()

### Reddit Integration

Included in the `YangLiangwei/PersonalizationMCP` aggregator server, which provides comprehensive social platform data access with OAuth2 authentication.

**Sources**: [README.md:153]()

---

## Meeting Platform Servers

### Virtual Meeting Integration

| Repository | Platforms | Key Features |
|------------|-----------|--------------|
| `joinly-ai/joinly` | Zoom, Teams, Google Meet | Bot deployment, live transcripts, chat messages |
| `InditexTech/mcp-teams-server` | Microsoft Teams | Read messages, post messages, mention users |
| `OverQuotaAI/chatterboxio-mcp-server` | Zoom, Google Meet | Bot deployment, transcripts, recordings |

**Meeting Bot Architecture**:
```mermaid
sequenceDiagram
    participant AI as "AI Agent"
    participant MCP as "joinly-ai/joinly"
    participant Meeting as "Zoom/Teams/Meet"
    
    AI->>MCP: "Join meeting XYZ"
    MCP->>Meeting: "Deploy bot to meeting"
    Meeting->>MCP: "Bot connected"
    MCP->>AI: "Bot active in meeting"
    
    loop During Meeting
        Meeting->>MCP: "Audio stream"
        MCP->>MCP: "Speech-to-Text"
        MCP->>AI: "Live transcript chunk"
        AI->>MCP: "Send chat message"
        MCP->>Meeting: "Bot posts message"
    end
    
    AI->>MCP: "Leave meeting"
    MCP->>Meeting: "Disconnect bot"
```

**Sources**: [README.md:379, 385, 392]()

---

## Project Management Servers

### Jira Integration

Multiple Jira server implementations:

| Repository | Language | Features |
|------------|----------|----------|
| `KS-GEN-AI/jira-mcp-server` | TypeScript | JQL queries, issue CRUD, ticket management |
| `nguyenvanduocit/jira-mcp` | Go | Issue management, Sprint planning, workflow transitions |

**Sources**: [README.md:600]()

### Linear Integration

Repository: `tacticlaunch/mcp-linear`
- Language: TypeScript
- Transport: Cloud
- Platform compatibility: macOS, Windows, Linux

**Sources**: [README.md:599]()

### Notion Integration

Repository: `danhilse/notion_mcp`
- Language: Python
- Transport: Cloud
- Features: Personal todo list management via Notion API

**Sources**: [README.md:591]()

---

## Calendar and Task Management

### Calendar Services

| Repository | Service | Capabilities |
|------------|---------|--------------|
| `Danielpeter-99/calcom-mcp` | Cal.com | Event types, bookings, scheduling data |
| `madbonez/caldav-mcp` | CalDAV (Universal) | Events with recurrence, categories, reminders |
| `MarkusPfundstein/mcp-gsuite` | Google Calendar | Calendar management via GSuite API |

**CalDAV Universal Support**:
```mermaid
graph TB
    CalDAVServer["madbonez/caldav-mcp<br/>Python Cloud"]
    
    subgraph "Supported Platforms"
        Yandex["Yandex Calendar"]
        Google["Google Calendar via CalDAV"]
        Nextcloud["Nextcloud"]
        OwnCloud["ownCloud"]
        iCloud["Apple iCloud"]
    end
    
    CalDAVServer -.->|"CalDAV Protocol"| Yandex
    CalDAVServer -.->|"CalDAV Protocol"| Google
    CalDAVServer -.->|"CalDAV Protocol"| Nextcloud
    CalDAVServer -.->|"CalDAV Protocol"| OwnCloud
    CalDAVServer -.->|"CalDAV Protocol"| iCloud
```

**Sources**: [README.md:371, 391]()

### Task Management

| Repository | Platform | Language |
|------------|----------|----------|
| `zcaceres/gtasks-mcp` | Google Tasks | TypeScript |
| `arpitbatra123/mcp-googletasks` | Google Tasks | TypeScript |

**Sources**: [README.md:364, 400]()

---

## Notification Services

### Desktop and Mobile Notifications

```mermaid
graph LR
    AIAgent["AI Agent"]
    
    subgraph "Notification Servers"
        NtfyMe["gitmotion/ntfy-me-mcp<br/>TypeScript"]
        NtfyTeddy["teddyzxcv/ntfy-mcp<br/>Python"]
        DesktopNotify["Cactusinhand/mcp_server_notify<br/>Python"]
    end
    
    subgraph "Delivery Methods"
        SelfHosted["Self-hosted ntfy server"]
        Phone["Mobile push notifications"]
        Desktop["Desktop notifications with sound"]
    end
    
    AIAgent --> NtfyMe
    AIAgent --> NtfyTeddy
    AIAgent --> DesktopNotify
    
    NtfyMe --> SelfHosted
    NtfyTeddy --> Phone
    DesktopNotify --> Desktop
```

**Key Features**:
- `gitmotion/ntfy-me-mcp`: Send/fetch notifications, secure token auth, Docker support
- `teddyzxcv/ntfy-mcp`: Phone notifications via ntfy service
- `Cactusinhand/mcp_server_notify`: Desktop notifications with audio on task completion

**Sources**: [README.md:365, 375, 397]()

---

## Voice and Telephony

### Voice Message Management

Repository: `PhononX/cv-mcp-server`
- Platform: Carbon Voice
- Language: TypeScript
- Transport: Cloud/Local
- OS Support: macOS, Windows, Linux

**Capabilities**:
- Create and manage voice messages
- Conversation management
- Direct messages
- Folder organization
- Voice memos
- AI actions integration

**Sources**: [README.md:367]()

### Telephony Integration

Repository: `khan2a/telephony-mcp-server`
- Language: Python
- Key Features:
  - Voice calls with Speech-to-Text
  - Speech Recognition
  - Call summarization
  - SMS send/receive
  - Voicemail detection
  - Vonage API integration

**Sources**: [README.md:387]()

---

## iMessage Integration (macOS)

### iMessage Database Access

Multiple implementations provide different levels of iMessage integration:

| Repository | Language | Key Features |
|------------|----------|--------------|
| `carterlasalle/mac_messages_mcp` | Python | Full send/receive, attachment processing, contacts |
| `hannesrudolph/imessage-query-fastmcp-mcp-server` | Python | Safe read-only access, phone validation |
| `wyattjoh/imessage-mcp` | TypeScript | Read iMessage data |

**iMessage Access Pattern**:
```mermaid
graph TB
    MCPServer["iMessage MCP Server"]
    ChatDB[("chat.db<br/>SQLite Database")]
    Attachments["Attachment Storage<br/>~/Library/Messages"]
    
    subgraph "Security Layer"
        PhoneValidation["Phone Number Validation"]
        ReadOnlyMode["Read-Only Access Mode"]
        AttachmentHandling["Secure Attachment Processing"]
    end
    
    MCPServer --> PhoneValidation
    MCPServer --> ReadOnlyMode
    MCPServer --> AttachmentHandling
    
    PhoneValidation --> ChatDB
    ReadOnlyMode --> ChatDB
    AttachmentHandling --> Attachments
    
    ChatDB --> ContactMgmt["Contact Management"]
    ChatDB --> GroupChats["Group Chat Handling"]
    ChatDB --> MessageHistory["Message History"]
```

**Database Location**: `~/Library/Messages/chat.db`

**Sources**: [README.md:368, 377, 393]()

---

## VoIP and SIP Integration

Repository: `gerkensm/callcenter.js-mcp`
- Language: TypeScript
- Transport: Cloud
- Capabilities:
  - Make phone calls via VoIP/SIP
  - OpenAI Realtime API integration
  - Transcript observation

**Sources**: [README.md:374]()

---

## Forum and Community Platforms

### Discourse Integration

Repository: `discourse/discourse-mcp`
- Official: Yes (🎖️)
- Language: Ruby
- Transport: Cloud/Local
- OS Support: macOS, Windows, Linux

**Features**:
- Search topics
- Read posts
- Manage categories and tags
- Discover users
- Interact with Discourse communities

**Sources**: [README.md:372]()

### VRChat Integration

Repository: `sawa-zen/vrchat-mcp`
- Language: TypeScript
- Transport: Local
- Capabilities: Retrieve friends, worlds, avatars via VRChat API

**Sources**: [README.md:394]()

---

## Communication Service Providers

### Multi-Channel Communication

Repository: `Infobip/mcp`
- Official: Yes (🎖️)
- Transport: Cloud
- Channels: SMS, RCS, WhatsApp, Viber
- Features:
  - Send/receive messages
  - Automated workflows
  - Customer data management
  - Production-ready environment

**Sources**: [README.md:380]()

### Agent-to-Agent Communication

Repository: `i-am-bee/acp-mcp`
- Language: Python
- Protocol: Acts as adapter between MCP and ACP (Agent Communication Protocol)
- Purpose: Exposes ACP agents to MCP clients, bridges protocol gap

**Sources**: [README.md:378]()

---

## Enterprise Communication Platforms

### Microsoft 365 Integration

Repository: `softeria/ms-365-mcp-server`
- Language: TypeScript
- Transport: Cloud
- Services: Outlook, Mail, Files, Excel, Calendar
- API: Microsoft Graph API

**Sources**: [README.md:395]()

### Feishu (Lark) Integration

Repository: `ztxtxwd/open-feishu-mcp-server`
- Language: TypeScript
- Transport: Cloud/Local
- Authentication: Built-in OAuth
- Features:
  - Remote connections
  - Document management
  - Block creation
  - Content updates
  - Advanced features

**Sources**: [README.md:401]()

### Mattermost Integration

Repository: `jagan-shanmugam/mattermost-mcp-host`
- Language: Python
- Transport: Local
- Architecture: MCP server + MCP host
- Integration: Bot in Mattermost with configurable MCP servers
- Capabilities: Access teams, channels, messages

**Sources**: [README.md:382]()

---

## Social Media Management

### Product Hunt Integration

Repository: `jaipandya/producthunt-mcp-server`
- Language: Python
- Transport: Local
- Features: Trending posts, comments, collections, users

**Sources**: [README.md:384]()

### Nostr Protocol Integration

Repository: `AbdelStark/nostr-mcp`
- Transport: Cloud
- Protocol: Nostr (decentralized social)
- Capabilities: Post notes, interact with Nostr network

**Sources**: [README.md:360]()

---

## Email Intelligence Servers

### Specialized Email Services

Repository: `agentmail-toolkit/mcp`
- Language: Python
- Purpose: Email for AI Agents (not AI for email)
- Features:
  - Create inboxes on-the-fly
  - Send/receive email
  - Email actions
  - Programmatic email management

**Sources**: [README.md:362]()

### DIDLogic SIP Integration

Repository: `userad/didlogic_mcp`
- Language: Python
- Transport: Cloud
- Platform: DIDLogic
- Features: Manage SIP endpoints, numbers, destinations

**Sources**: [README.md:398]()

---

## Authentication Patterns

Communication servers implement various authentication methods:

| Auth Method | Example Servers | Token Type |
|-------------|-----------------|------------|
| OAuth2 | `Infobip/mcp`, `YangLiangwei/PersonalizationMCP` | Bearer tokens |
| API Keys | `YCloud-Developers/ycloud-whatsapp-mcp-server` | API key |
| Bot Tokens | `korotovsky/slack-mcp-server` | SLACK_BOT_TOKEN |
| Browser Tokens | `jtalk22/slack-mcp-server` | Cookie-based |
| Local DB Access | `carterlasalle/mac_messages_mcp` | Direct file access |

**Security Considerations**:
- OAuth2 servers include automatic token management
- Local database access requires file system permissions
- API key servers typically use environment variables
- Some servers support both authenticated and anonymous modes

**Sources**: [README.md:356-402]()

---

## Platform Support Matrix

```mermaid
graph TB
    subgraph "Messaging"
        M1["Slack - 3 implementations"]
        M2["Telegram - 2 implementations"]
        M3["Discord - 1 implementation"]
        M4["WhatsApp - 2 implementations"]
        M5["iMessage - 3 implementations macOS"]
    end
    
    subgraph "Email"
        E1["Gmail - 2 implementations"]
        E2["Multi-channel - Courier"]
        E3["Specialized - Inbox Zero"]
        E4["Agent Email - agentmail"]
    end
    
    subgraph "Social"
        S1["Twitter/X - 1 implementation"]
        S2["Bluesky - 1 implementation"]
        S3["Reddit - via aggregator"]
        S4["Product Hunt - 1 implementation"]
        S5["Nostr - 1 implementation"]
    end
    
    subgraph "Meetings"
        ME1["Zoom - 2 implementations"]
        ME2["Teams - 2 implementations"]
        ME3["Google Meet - 1 implementation"]
    end
    
    subgraph "Project Mgmt"
        P1["Jira - 2 implementations"]
        P2["Linear - 1 implementation"]
        P3["Notion - 1 implementation"]
        P4["Cal.com - 1 implementation"]
    end
```

**Sources**: [README.md:356-402]()

---

## Common Tool Patterns

Most communication servers implement similar tool categories:

| Tool Category | Examples |
|---------------|----------|
| Message Operations | `send_message`, `read_messages`, `delete_message` |
| Channel Management | `list_channels`, `create_channel`, `archive_channel` |
| User Operations | `get_user`, `list_members`, `mention_user` |
| Search/Query | `search_messages`, `search_users`, `search_content` |
| Status/Presence | `set_status`, `get_presence`, `mark_read` |

**Sources**: [README.md:356-402]()

---

## Implementation Language Distribution

| Language | Server Count | Examples |
|----------|--------------|----------|
| TypeScript | 20+ | Slack, Discord, Teams, Linear |
| Python | 15+ | Telegram, Gmail, Notion, Telephony |
| Go | 2 | Telegram, Jira |
| Ruby | 1 | Discourse (official) |
| Java | 1 | Discord |

**Sources**: [README.md:356-402]()

---

