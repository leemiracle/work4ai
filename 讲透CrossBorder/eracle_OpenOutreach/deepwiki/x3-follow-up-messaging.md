<!-- source: DeepWiki mcp.deepwiki.com · repo eracle/OpenOutreach · extra page Follow-up Messaging · fetched 2026-11-17 -->

# Follow-up Messaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat/migrations/0002_add_linkedin_sync_fields.py](chat/migrations/0002_add_linkedin_sync_fields.py)
- [chat/models.py](chat/models.py)
- [linkedin/actions/connect.py](linkedin/actions/connect.py)
- [linkedin/actions/conversations.py](linkedin/actions/conversations.py)
- [linkedin/actions/message.py](linkedin/actions/message.py)
- [linkedin/api/messaging/__init__.py](linkedin/api/messaging/__init__.py)
- [linkedin/api/messaging/conversations.py](linkedin/api/messaging/conversations.py)
- [linkedin/api/messaging/send.py](linkedin/api/messaging/send.py)
- [linkedin/api/messaging/utils.py](linkedin/api/messaging/utils.py)
- [linkedin/db/chat.py](linkedin/db/chat.py)
- [linkedin/tasks/follow_up.py](linkedin/tasks/follow_up.py)
- [tests/tasks/__init__.py](tests/tasks/__init__.py)
- [tests/tasks/test_tasks.py](tests/tasks/test_tasks.py)

</details>



## Purpose and Scope

This document covers the **follow-up messaging action** in OpenOutreach, which sends personalized messages to LinkedIn profiles that have accepted connection requests. The messaging functionality is implemented in `linkedin/actions/message.py` and `linkedin/tasks/follow_up.py`, providing a robust agentic workflow that manages message persistence, cooldowns, and dual delivery strategies (Direct Thread vs. API Fallback).

For details on message content generation, see [Template System]() and [AI-Powered Content Generation]().

---

## Overview

Follow-up messaging is managed by the `FollowUpLane` (orchestrated via `handle_follow_up`). Unlike initial connection requests, follow-ups are governed by an LLM-based agent that decides whether to send a nudge, wait, or mark the deal as completed based on the conversation history.

### Main Entry Points

| Entity | Role | Source |
|:---|:---|:---|
| `handle_follow_up` | Task handler that selects eligible deals and executes the agent. | [linkedin/tasks/follow_up.py:71-127]() |
| `send_raw_message` | High-level action that attempts delivery via UI or API. | [linkedin/actions/message.py:66-79]() |
| `_send_message` | UI-based delivery via the `/messaging/thread/new/` URL. | [linkedin/actions/message.py:81-120]() |
| `_send_message_via_api` | Fallback delivery using the Voyager Messaging API. | [linkedin/actions/message.py:122-154]() |

**Sources:** [linkedin/tasks/follow_up.py:71-127](), [linkedin/actions/message.py:66-154]()

---

## Messaging Workflow

The system follows a "pull" model where the oldest connected deals are checked for eligibility based on a calculated "nudge cooldown."

### Logical Flow of Follow-up Task

```mermaid
graph TB
    START["handle_follow_up()"] --> LIMIT["Check ActionLog.FOLLOW_UP limit"]
    LIMIT -->|Limit Reached| SKIP_SLOT["Skip Slot"]
    
    LIMIT -->|Available| NEXT_DEAL["_next_followup_deal()"]
    NEXT_DEAL -->|None Eligible| SKIP_SLOT
    
    NEXT_DEAL -->|Found| AGENT["run_follow_up_agent()"]
    AGENT --> DECISION{Agent Decision}
    
    DECISION -->|wait| BUMP["deal.save() (Bumps update_date)"]
    DECISION -->|mark_completed| STATE_COMP["Set ProfileState.COMPLETED"]
    
    DECISION -->|send_message| RAW_SEND["send_raw_message()"]
    RAW_SEND -->|Success| SYNC["sync_conversation()"]
    SYNC --> RECORD["Record ActionLog"]
    
    RAW_SEND -->|Fail| STATE_QUAL["Set ProfileState.QUALIFIED (Retry)"]
```

**Sources:** [linkedin/tasks/follow_up.py:71-127]()

---

## Eligibility and Cooldowns

OpenOutreach prevents spamming by scaling the silence required between messages based on the number of unanswered nudges.

### Nudge Cooldown Logic
The function `_too_soon_to_nudge` calculates the required delay:
- **Formula**: `unanswered_count * 3 days`.
- **1 unanswered nudge**: 3-day wait.
- **3 unanswered nudges**: 9-day wait.

If a lead has replied since the last outgoing message, the `unanswered_count` resets to zero for the purpose of the current sequence.

**Sources:** [linkedin/tasks/follow_up.py:30-49](), [linkedin/tasks/follow_up.py:18-18]()

---

## Messaging Strategies

OpenOutreach implements two strategies for sending LinkedIn messages, providing robustness through fallback behavior. Note that name-based search has been deprecated in favor of URN-based direct navigation.

### Strategy Comparison

| Strategy | Implementation | Method | UI/API Path |
|:---|:---|:---|:---|
| **Direct Thread** | `_send_message` | Playwright UI | `.../messaging/thread/new/?recipient=<URN>` |
| **API Fallback** | `_send_message_via_api` | Voyager API | `voyagerMessagingDashMessengerMessages` |

### Direct Thread Interaction (`_send_message`)
This strategy navigates directly to a new thread for the recipient's URN. It uses `SELECTOR_CHAINS` to find the compose area, which provides resilience against LinkedIn's frequent class name changes.

1. **Navigation**: Uses `encode_urn` to prepare the URL [linkedin/actions/message.py:97-98]().
2. **Typing**: Uses `human_type` with randomized delays (10ms-50ms) to simulate real typing [linkedin/actions/message.py:107-112]().
3. **Submission**: Locates the send button via semantic selectors (e.g., `button[type="submit"]`) [linkedin/actions/message.py:35-41]().

**Sources:** [linkedin/actions/message.py:81-120](), [linkedin/actions/message.py:15-42]()

### API Fallback (`_send_message_via_api`)
If the UI interaction fails, the system attempts to use the internal Voyager API.
1. **Conversation Resolution**: Calls `find_conversation_urn`. If not found in recent history, it uses `find_conversation_urn_via_navigation` to "capture" the URN from network traffic [linkedin/actions/message.py:140-143]().
2. **Payload Construction**: Generates a UUID `originToken` and a hex `trackingId` to satisfy LinkedIn's deduplication logic [linkedin/api/messaging/send.py:39-55]().
3. **Execution**: Sends a POST request to the `createMessage` action [linkedin/api/messaging/send.py:57-60]().

**Sources:** [linkedin/actions/message.py:122-154](), [linkedin/api/messaging/send.py:21-74]()

---

## Message Persistence and Sync

Messages are synchronized between LinkedIn and the local Django database to provide context to the LLM agent.

### Data Flow: Syncing Conversations

```mermaid
graph LR
    subgraph "LinkedIn Code Space"
        API["PlaywrightLinkedinAPI"]
        CONV["find_conversation_urn()"]
        FETCH["fetch_messages()"]
    end

    subgraph "Database Space"
        DB_MSG["ChatMessage (Django Model)"]
        DEAL["Deal.chat_summary (JSON)"]
    end

    API --> CONV
    CONV --> FETCH
    FETCH -- "parse_message_element()" --> DB_MSG
    DB_MSG -- "update_chat_summary()" --> DEAL
```

### ChatMessage Model
Messages are stored in the `ChatMessage` model. The `linkedin_urn` field is used for deduplication, ensuring that messages fetched multiple times do not create duplicate records.

- **`linkedin_urn`**: The `entityUrn` from the Voyager API [chat/models.py:53-57]().
- **`is_outgoing`**: Boolean flag indicating if the message was sent by the user or received from the lead [chat/models.py:58-62]().
- **`creation_date`**: The `deliveredAt` timestamp from LinkedIn [chat/models.py:49-52]().

**Sources:** [linkedin/db/chat.py:17-105](), [chat/models.py:11-62]()

---

## Error Handling

The system treats messaging failures as a signal to reset the profile's state. If `send_raw_message` returns `False`, the deal is moved back to `ProfileState.QUALIFIED`. This allows the system to re-verify the connection status in the next `CheckPending` cycle, effectively "resetting" the profile for a retry if the connection is still valid.

**Sources:** [linkedin/tasks/follow_up.py:101-105]()

---

