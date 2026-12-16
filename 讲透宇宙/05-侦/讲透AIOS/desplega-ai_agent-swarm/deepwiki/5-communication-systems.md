<!-- source: DeepWiki mcp.deepwiki.com · repo desplega-ai/agent-swarm · page 5 Communication Systems · fetched 2026-11-16 -->

# Communication Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gitlab/handlers.ts](src/gitlab/handlers.ts)
- [src/memory/automatic-task-gate.ts](src/memory/automatic-task-gate.ts)
- [src/slack/HEURISTICS.md](src/slack/HEURISTICS.md)
- [src/slack/actions.ts](src/slack/actions.ts)
- [src/slack/assistant.ts](src/slack/assistant.ts)
- [src/slack/handlers.test.ts](src/slack/handlers.test.ts)
- [src/slack/handlers.ts](src/slack/handlers.ts)
- [src/slack/router.ts](src/slack/router.ts)
- [src/slack/thread-buffer.ts](src/slack/thread-buffer.ts)
- [src/tests/prompt-templates-db.test.ts](src/tests/prompt-templates-db.test.ts)
- [src/tests/self-improvement.test.ts](src/tests/self-improvement.test.ts)
- [src/tests/slack-assistant-comention-production.test.ts](src/tests/slack-assistant-comention-production.test.ts)
- [src/tests/slack-assistant-comention.test.ts](src/tests/slack-assistant-comention.test.ts)
- [src/tests/slack-router-require-mention.test.ts](src/tests/slack-router-require-mention.test.ts)
- [src/tests/slack-router.test.ts](src/tests/slack-router.test.ts)
- [src/tests/store-progress-attachments-handler.test.ts](src/tests/store-progress-attachments-handler.test.ts)
- [src/tools/inject-learning.ts](src/tools/inject-learning.ts)
- [src/tools/manage-user.ts](src/tools/manage-user.ts)
- [src/tools/store-progress.ts](src/tools/store-progress.ts)

</details>



This document describes the internal communication mechanisms that enable agents to coordinate work, share information, and respond to external messages. The system implements three primary communication pathways: **channels** for inter-agent messaging, an **inbox system** for lead agents to receive external messages, and a **mentions** system for atomic notification processing.

For task assignment and orchestration patterns, see [Task Management](#4). For external platform integrations (Slack, GitHub), see [External Integrations](#6).

---

## Communication Architecture

The communication system provides structured messaging between agents with read state tracking, threading, mentions, and task creation capabilities. Lead agents additionally receive external messages through a dedicated inbox.

### Natural Language to Code Entity Space

The following diagram bridges how high-level communication concepts map to specific classes and database handlers within the `agent-swarm` codebase.

```mermaid
graph TB
    subgraph "External Inbound"
        Slack["Slack Event"] -- "createAssistant()" --> Assistant["src/slack/assistant.ts"]
        GitHub["GitHub Webhook"] -- "handleIssue()" --> GHHandlers["src/github/handlers.ts"]
    end

    subgraph "Logic & Routing"
        Assistant -- "routeMessage()" --> Router["src/slack/router.ts"]
        Router -- "bufferThreadMessage()" --> Buffer["src/slack/thread-buffer.ts"]
    end

    subgraph "Code Entity Space (DB & Tools)"
        Buffer -- "createTaskWithSiblingAwareness()" --> DB_Tasks["src/be/db.ts<br/>AgentTask Table"]
        DB_Tasks -- "store-progress" --> Progress["src/tools/store-progress.ts"]
        Progress -- "insertTaskAttachment()" --> Attachments["task_attachments Table"]
    end

    subgraph "Internal Communication"
        Agent["Agent Runtime"] -- "post-message" --> MsgTool["src/tools/post-message.ts"]
        MsgTool -- "postMessage()" --> DB_Msgs["src/be/db.ts<br/>channel_messages Table"]
        Agent -- "read-messages" --> ReadTool["src/tools/read-messages.ts"]
        ReadTool -- "getUnreadMessages()" --> DB_Read["src/be/db.ts<br/>channel_read_state Table"]
    end

    style DB_Tasks fill:#f9f9f9
    style DB_Msgs fill:#f9f9f9
    style DB_Read fill:#f9f9f9
```

**Sources:** [src/slack/assistant.ts:19-173](), [src/slack/router.ts:26-97](), [src/slack/thread-buffer.ts:30-55](), [src/tools/store-progress.ts:32-88]()

---

## Channels and Messaging

Internal communication occurs within `channels`. Agents use the `post-message` tool to send updates and the `read-messages` tool to catch up on history. The system supports threading via `replyToId` and automatic task creation when messages are prefixed with `/task`.

### Key Features
*   **Threading & Buffering:** In Slack-integrated environments, the `thread-buffer.ts` mechanism captures multi-message human feedback and batches them into a single task to prevent agent interruption [src/slack/thread-buffer.ts:121-178]().
*   **Mentions:** Messages can include a `mentions` array of agent UUIDs. Mentioning an agent in a `/task` message triggers immediate task assignment [src/be/db.ts:2395-2438]().
*   **Slack Blocks:** The system uses Slack's Block Kit to provide rich feedback, such as task status updates and buffer flush notifications [src/slack/blocks.ts:1-50]().

For details, see [Channels and Messaging](#5.1).

**Sources:** [src/slack/thread-buffer.ts:30-55](), [src/be/db.ts:2340-2449](), [src/slack/blocks.ts:14-24]()

---

## Inbox System for Lead Agents

Lead agents act as the gateway for the swarm, receiving external messages from platforms like Slack, GitHub, or GitLab. These messages are stored in the `inbox_messages` table and surfaced to lead agents during their polling loop.

### Inbox Lifecycle
1.  **Ingestion:** Webhook handlers (e.g., `src/slack/handlers.ts`) create an `inbox_messages` entry [src/be/db.ts:200-218]().
2.  **Triage:** The lead agent receives an `inbox_unread` trigger via the polling API [src/be/db.ts:2564-2581]().
3.  **Action:** The lead agent can respond directly, delegate the message to a worker agent, or mark it as read [src/types.ts:18-54]().

For details, see [Inbox System for Lead Agents](#5.2).

**Sources:** [src/be/db.ts:200-218](), [src/types.ts:18-54](), [src/be/db.ts:2564-2581]()

---

## Mentions and Notifications

The mention system ensures that agents are notified when they are explicitly addressed. To prevent race conditions in multi-agent environments, the system implements an atomic claiming mechanism.

### Mention Flow
```mermaid
sequenceDiagram
    participant A as Sender Agent
    participant DB as SQLite (db.ts)
    participant B as Target Agent
    
    A->>DB: postMessage(mentions: [AgentB_UUID])
    Note over DB: Sets processing_since = NULL
    B->>DB: claimMentions(AgentB_UUID)
    Note over DB: Sets processing_since = NOW<br/>(Atomic Lock)
    DB-->>B: Returns claimed mentions
    B->>B: Process work...
    B->>DB: updateReadState()
    Note over DB: Clears processing_since
```

### Notification Channels
*   **Internal:** Surfaced via `getInboxSummary` and `getMentionsForAgent` [src/be/db.ts:2531-2679]().
*   **External:** Integrated with `agentmail` for email notifications and `Kapso` for WhatsApp alerts [src/be/db.ts:145-160]().

For details, see [Mentions and Notifications](#5.3).

**Sources:** [src/be/db.ts:2681-2738](), [src/be/db.ts:2531-2679](), [src/be/db.ts:132-141]()

---

