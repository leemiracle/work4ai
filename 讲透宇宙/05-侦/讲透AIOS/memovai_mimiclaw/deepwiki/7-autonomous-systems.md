<!-- source: DeepWiki mcp.deepwiki.com · repo memovai/mimiclaw · page 7 Autonomous Systems · fetched 2026-11-16 -->

# Autonomous Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/bus/message_bus.c](main/bus/message_bus.c)
- [main/bus/message_bus.h](main/bus/message_bus.h)
- [main/cron/cron_service.h](main/cron/cron_service.h)
- [main/tools/tool_cron.h](main/tools/tool_cron.h)

</details>



This document covers MimiClaw's autonomous behavior capabilities: the **Cron Scheduler** and **Heartbeat Service**. These systems enable the AI agent to operate proactively without user input, executing scheduled tasks and monitoring persistent checklists.

For information about the AI agent's reactive message processing, see [AI Agent System](#5). For details about persistent storage of memory files, see [Storage and Memory](#6).

---

## Purpose and Architecture

MimiClaw's autonomous systems provide two distinct mechanisms for proactive agent behavior:

| System | Purpose | Trigger Mechanism | Persistence |
|--------|---------|-------------------|-------------|
| **Cron Scheduler** | Execute tasks at specific intervals or timestamps | Time-based polling (60s interval) | `/spiffs/cron.json` |
| **Heartbeat Service** | Monitor and act on persistent task checklist | Periodic polling (30min interval) | `/spiffs/HEARTBEAT.md` |

Both systems inject messages into the agent loop through the `message_bus`, causing the AI to "wake up" and process tasks autonomously. The agent has full tool access during autonomous execution, enabling complex workflows like web searches, file operations, and further task scheduling.

**Sources:** [main/cron/cron_service.h:29-42](), [main/bus/message_bus.h:12-19](), [main/tools/tool_cron.h:1-23]()

---

## System Overview

The following diagram illustrates how autonomous triggers move from background tasks through the message bus into the AI Agent.

### Autonomous Data Flow
```mermaid
graph TB
    subgraph "Autonomous Trigger Sources"
        CronTask["cron_service_task<br/>(FreeRTOS Task)<br/>60s check interval"]
        HeartbeatTask["heartbeat_task<br/>(FreeRTOS Task)<br/>30min check interval"]
    end
    
    subgraph "Persistent Storage - SPIFFS"
        CronFile["/spiffs/cron.json<br/>Max 16 jobs<br/>Recurring + one-shot"]
        HeartbeatFile["/spiffs/HEARTBEAT.md<br/>Markdown checklist"]
    end
    
    subgraph "Trigger Decision Logic"
        CronCheck["cron_check_and_fire()<br/>Compare time(NULL)<br/>vs next_run"]
        HeartbeatCheck["heartbeat_check_pending()<br/>Parse markdown<br/>Find unchecked tasks"]
    end
    
    subgraph "Message Injection"
        MsgBus["message_bus_push_inbound()<br/>MIMI_CHAN_SYSTEM<br/>chat_id: 'cron' or 'heartbeat'"]
    end
    
    subgraph "Agent Processing"
        AgentLoop["agent_loop_task<br/>Pop inbound message<br/>Execute ReAct loop"]
    end
    
    CronTask -->|"Every 60s"| CronFile
    CronFile --> CronCheck
    CronCheck -->|"Job due"| MsgBus
    
    HeartbeatTask -->|"Every 30min"| HeartbeatFile
    HeartbeatFile --> HeartbeatCheck
    HeartbeatCheck -->|"Unchecked items found"| MsgBus
    
    MsgBus -->|"Inbound queue"| AgentLoop
    AgentLoop -->|"Update state"| CronFile
    AgentLoop -->|"Update checklist"| HeartbeatFile
```

**Sources:** [main/bus/message_bus.h:7-19](), [main/cron/cron_service.h:14-27](), [main/bus/message_bus.c:25-32]()

---

## Cron Scheduler

The cron scheduler enables time-based task execution through a persistent job queue. Jobs can be **recurring** (`CRON_KIND_EVERY`) or **one-shot** (`CRON_KIND_AT`).

### Architecture and Data Flow

```mermaid
sequenceDiagram
    participant Agent as agent_loop_task
    participant CronTool as tool_cron_add_execute<br/>tool_cron.h
    participant CronService as cron_service_task<br/>cron_service.c
    participant MsgBus as message_bus.c
    
    Agent->>CronTool: Request tool call<br/>"remind me in 1 hour"
    CronTool->>CronTool: cron_add_job()<br/>Generate 8-char ID
    CronTool-->>Agent: Return success + ID
    
    loop Every 60 seconds
        CronService->>CronService: cron_check_and_fire()<br/>Compare time(NULL) vs next_run
        
        alt Job is due
            CronService->>MsgBus: message_bus_push_inbound()<br/>channel="system", chat_id="cron"
            MsgBus->>Agent: Pop message & process
            CronService->>CronService: Update next_run or delete
        end
    end
```

**Sources:** [main/cron/cron_service.h:8-27](), [main/tools/tool_cron.h:1-23](), [main/bus/message_bus.c:25-32]()

### Cron Job Definition

Jobs are managed using the `cron_job_t` structure [main/cron/cron_service.h:14-27]():

| Field | Type | Description |
|-------|------|-------------|
| `id` | char[9] | 8-char hex ID + null [main/cron/cron_service.h:15]() |
| `kind` | cron_kind_t | `CRON_KIND_EVERY` (0) or `CRON_KIND_AT` (1) [main/cron/cron_service.h:18]() |
| `interval_s` | uint32_t | Seconds between runs (for EVERY) [main/cron/cron_service.h:19]() |
| `at_epoch` | int64_t | Unix timestamp (for AT) [main/cron/cron_service.h:20]() |
| `message` | char[256] | Text injected into agent loop [main/cron/cron_service.h:21]() |
| `channel` | char[16] | Reply channel (default `MIMI_CHAN_SYSTEM`) [main/cron/cron_service.h:22]() |
| `next_run` | int64_t | Calculated next execution timestamp [main/cron/cron_service.h:25]() |

### Cron Tools

The AI agent manages the schedule through the following tool interfaces:

*   **`cron_add`**: Adds a new job to the persistent store via `tool_cron_add_execute`. [main/tools/tool_cron.h:10]()
*   **`cron_list`**: Returns a list of all active jobs via `tool_cron_list_execute`. [main/tools/tool_cron.h:16]()
*   **`cron_remove`**: Deletes a job by its 8-character ID via `tool_cron_remove_execute`. [main/tools/tool_cron.h:22]()

For details on the JSON format and job limits, see [Cron Scheduler](#7.1).

---

## Heartbeat Service

The heartbeat service monitors `HEARTBEAT.md` for uncompleted tasks. It acts as a persistent "to-do" list that the agent checks periodically.

### Trigger Logic

The service runs a background task that polls every 30 minutes. It uses logic to parse the markdown file and find unchecked tasks. A trigger is generated if any line represents a pending item (e.g., `- [ ] Task`).

If unchecked items are found, a message is pushed to the inbound queue using `message_bus_push_inbound`:
*   **Channel**: `MIMI_CHAN_SYSTEM` ("system") [main/bus/message_bus.h:12]()
*   **Chat ID**: `"heartbeat"`
*   **Content**: `"Review and act on pending items in HEARTBEAT.md"`

For details on the checklist format and triggering logic, see [Heartbeat Service](#7.2).

**Sources:** [main/bus/message_bus.h:12-19](), [main/bus/message_bus.c:25-32]()

---

## Integration with Message Bus

Both systems utilize the unified `message_bus` to interact with the AI Agent. This ensures that autonomous triggers are treated with the same priority and processing logic as user-initiated messages.

```mermaid
graph LR
    subgraph "Autonomous Sources"
        Cron["Cron Service"]
        HB["Heartbeat Service"]
    end

    subgraph "Bus Layer"
        InboundQ["s_inbound_queue<br/>(FreeRTOS Queue)"]
    end

    subgraph "Agent Layer"
        Agent["agent_loop_task"]
    end

    Cron -->|"message_bus_push_inbound()"| InboundQ
    HB -->|"message_bus_push_inbound()"| InboundQ
    InboundQ -->|"message_bus_pop_inbound()"| Agent
```

**Sources:** [main/bus/message_bus.c:8-15](), [main/bus/message_bus.c:25-41]()

---

## Configuration

Autonomous behaviors are governed by constants in the system configuration and memory management:

| Constant | Default Value | Description |
|----------|---------------|-------------|
| `MIMI_BUS_QUEUE_LEN` | (System Defined) | Depth of the message queues [main/bus/message_bus.c:13-14]() |
| `MIMI_CRON_MAX_JOBS` | 16 | Maximum number of concurrent cron jobs |
| `MIMI_CRON_CHECK_INTERVAL_MS` | 60000 | Polling frequency for the cron task |
| `MIMI_HEARTBEAT_INTERVAL_MS` | 1800000 | Polling frequency (30 min) for heartbeat |

**Sources:** [main/bus/message_bus.c:13-14](), [main/cron/cron_service.h:29-32]()

---

