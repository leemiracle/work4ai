<!-- source: DeepWiki mcp.deepwiki.com · repo eracle/OpenOutreach · extra page Connection Status Detection · fetched 2026-11-17 -->

# Connection Status Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crm/models/lead.py](crm/models/lead.py)
- [linkedin/actions/status.py](linkedin/actions/status.py)
- [linkedin/tasks/check_pending.py](linkedin/tasks/check_pending.py)
- [linkedin/tasks/scheduler.py](linkedin/tasks/scheduler.py)
- [tests/test_reconcile.py](tests/test_reconcile.py)

</details>



## Purpose and Scope

This document describes the connection status detection system, centered around the `get_connection_status` function and the `CheckPendingLane`. The system reliably determines a LinkedIn profile's connection state during campaign execution using a hybrid detection strategy that combines Voyager API data with browser UI inspection. It also implements an exponential backoff strategy for re-checking pending invitations to optimize browser usage and respect rate limits.

---

## Overview

The connection status detection logic is primarily invoked by the `CheckPendingLane` (handled by `handle_check_pending`) when a profile is in the `PENDING` state. The goal is to verify if a previously sent connection invitation has been accepted, remains pending, or has been withdrawn/rejected.

**Key Components:**
- **`get_connection_status`**: The core action function that performs API and UI checks.
- **`handle_check_pending`**: The task handler that orchestrates the check for a specific campaign.
- **Exponential Backoff**: A mechanism to double the wait time between checks if a profile remains in the `PENDING` state.
- **`ProfileState`**: The enumeration used to track the lifecycle (e.g., `PENDING`, `CONNECTED`, `QUALIFIED`).

**Sources:** [linkedin/actions/status.py:90-93](), [linkedin/tasks/check_pending.py:1-8]()

---

## Detection Strategy

The system implements a tiered approach to verify status, prioritizing API efficiency while falling back to UI accuracy.

### 1. API-First Verification
The system first attempts to retrieve the connection degree via the Voyager API. This is handled by `_fetch_degree`, which tries two distinct decorations:
1. **Full Profile Scrape**: Uses `api.get_profile` which performs a `FullProfileWithEntities` request. This also updates the local `profile` dictionary with fresh data [linkedin/actions/status.py:33-37]().
2. **Lightweight Fallback**: If the degree is missing from the full scrape, it calls `api.get_connection_degree` for a `TopCardSupplementary` endpoint lookup [linkedin/actions/status.py:39-41]().

If the API reports `degree == 1`, the status is immediately returned as `ProfileState.CONNECTED` [linkedin/actions/status.py:107-109]().

### 2. UI-Layer Fallback
If the API reports degree 2, 3, or `None`, the system performs a UI inspection via `_inspect_ui`. This involves navigating to the profile page [linkedin/actions/status.py:54-56]().

| Indicator | Detected Element | Resulting State |
| :--- | :--- | :--- |
| **Pending Button** | `[aria-label*="Pending"]` | `ProfileState.PENDING` |
| **Connect Button** | `SELECTORS["invite_to_connect"]` | `ProfileState.QUALIFIED` |
| **More Menu** | `SELECTORS["connect_option"]` inside "More" | `ProfileState.QUALIFIED` |
| **No Indicators** | Absence of both Pending and Connect | `ProfileState.QUALIFIED` |

**Sources:** [linkedin/actions/status.py:12-17](), [linkedin/actions/status.py:48-72]()

---

## Technical Implementation and Data Flow

The following diagram bridges the Natural Language concepts to the specific Code Entities involved in the status detection pipeline.

```mermaid
graph TD
    subgraph "Task Scheduling (Code Entity Space)"
        SCHEDULER["linkedin/tasks/scheduler.py"]
        RECONCILE["reconcile()"]
        PLAN_PENDING["plan_check_pending_window()"]
    end

    subgraph "Execution Layer (Code Entity Space)"
        HANDLER["handle_check_pending()"]
        STATUS_FUNC["get_connection_status()"]
        FETCH_DEGREE["_fetch_degree()"]
        INSPECT_UI["_inspect_ui()"]
    end

    subgraph "Persistence (Code Entity Space)"
        DEAL_MODEL["crm.models.deal.Deal"]
        STATE_SETTER["set_profile_state()"]
    end

    RECONCILE --> PLAN_PENDING
    PLAN_PENDING -- "Creates TaskType.CHECK_PENDING" --> SCHEDULER
    SCHEDULER -- "Daemon triggers" --> HANDLER
    
    HANDLER --> STATUS_FUNC
    STATUS_FUNC --> FETCH_DEGREE
    FETCH_DEGREE -- "Voyager API" --> STATUS_FUNC
    STATUS_FUNC --> INSPECT_UI
    
    INSPECT_UI -- "Playwright Locators" --> STATUS_FUNC
    STATUS_FUNC -- "Returns ProfileState" --> HANDLER
    
    HANDLER -- "If still PENDING" --> BACKOFF["_double_backoff()"]
    BACKOFF --> STATE_SETTER
    STATE_SETTER -- "Updates next_check_pending_at" --> DEAL_MODEL
```
**Diagram: Connection Status Logic Flow**

**Sources:** [linkedin/tasks/scheduler.py:198-218](), [linkedin/tasks/check_pending.py:46-78](), [linkedin/actions/status.py:90-112]()

---

## CheckPendingLane and Backoff Logic

The `CheckPendingLane` does not have a fixed daily cap like Connect or Follow-up lanes; instead, it scales based on the number of "due" deals [linkedin/tasks/scheduler.py:214-216]().

### Exponential Backoff
When a profile is checked and remains in the `PENDING` state, the system applies an exponential backoff to avoid excessive profile visits.

1. **Initial Wait**: Defined by `CAMPAIGN_CONFIG["check_pending_recheck_after_hours"]` (typically 24 hours) [linkedin/tasks/check_pending.py:39-40]().
2. **Doubling**: Every time a check results in `PENDING`, the `backoff_hours` for that specific `Deal` is doubled [linkedin/tasks/check_pending.py:41-42]().
3. **Re-stamping**: The `set_profile_state` function triggers a hook that updates `next_check_pending_at` using the new backoff value [linkedin/tasks/check_pending.py:71-78]().

### Task Handling
The `handle_check_pending` function performs the following steps:
1. Identifies the oldest-due `PENDING` deal for the campaign [linkedin/tasks/check_pending.py:23-35]().
2. Converts the `Lead` to a profile dictionary [linkedin/tasks/check_pending.py:61-62]().
3. Calls `get_connection_status`.
4. If a `SkipProfile` exception occurs (e.g., profile deleted), the state is set to `FAILED` [linkedin/tasks/check_pending.py:66-69]().
5. Updates the profile state in the CRM [linkedin/tasks/check_pending.py:78]().

**Sources:** [linkedin/tasks/check_pending.py:23-78](), [linkedin/tasks/scheduler.py:20-23]()

---

## Summary of State Transitions

The detection logic facilitates the following transitions in the `ProfileState` machine:

| From State | Detection Result | To State | Action Taken |
| :--- | :--- | :--- | :--- |
| `PENDING` | API Degree 1 | `CONNECTED` | Ready for `FollowUpLane` |
| `PENDING` | UI "Pending" | `PENDING` | Double backoff, schedule next check |
| `PENDING` | UI "Connect" | `QUALIFIED` | Invitation was withdrawn/expired; can re-attempt |
| `PENDING` | Profile Missing | `FAILED` | Stop processing this lead |

**Sources:** [linkedin/actions/status.py:107-112](), [linkedin/tasks/check_pending.py:64-78](), [crm/models/lead.py:139-144]()

---

