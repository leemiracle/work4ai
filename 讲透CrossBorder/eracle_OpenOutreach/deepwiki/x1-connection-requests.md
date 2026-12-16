<!-- source: DeepWiki mcp.deepwiki.com · repo eracle/OpenOutreach · extra page Connection Requests · fetched 2026-11-17 -->

# Connection Requests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linkedin/actions/connect.py](linkedin/actions/connect.py)
- [linkedin/actions/message.py](linkedin/actions/message.py)
- [linkedin/tasks/connect.py](linkedin/tasks/connect.py)
- [tests/browser/__init__.py](tests/browser/__init__.py)
- [tests/browser/conftest.py](tests/browser/conftest.py)
- [tests/browser/test_connect_selectors.py](tests/browser/test_connect_selectors.py)

</details>



## Purpose and Scope

This document explains the `send_connection_request` action, which automates sending LinkedIn connection invitations through browser UI interaction. This page covers the UI interaction strategies, button location logic, fallback strategies (`_connect_direct` vs `_connect_via_more`), and weekly invitation limit detection.

For checking whether a connection request has been accepted, see [Connection Status Detection](4.2.4). For messaging already-connected profiles, see [Follow-up Messaging](4.2.5).

**Sources:** [linkedin/actions/connect.py:1-145]()

---

## Overview

The `send_connection_request()` function sends LinkedIn connection invitations **without notes** by simulating button clicks in the browser. The system currently prioritizes speed and safety by avoiding custom messages during connection requests, focusing instead on high-quality follow-up messages once a connection is established.

The function performs the following steps:
1. **Strategy Selection**: Attempts to find a "Connect" button directly on the page.
2. **Fallback Logic**: If no direct button is found, it attempts to locate one within the "More" actions dropdown.
3. **Request Submission**: Clicks the final confirmation button (e.g., "Send now").
4. **Limit Detection**: Monitors the UI for LinkedIn's weekly invitation limit warning.
5. **State Transition**: Returns `ProfileState.PENDING` on success or `ProfileState.QUALIFIED` if no actionable button was found.

**Sources:** [linkedin/actions/connect.py:37-60]()

---

## Connection Request Flow

The following diagram maps the natural language flow of a connection attempt to the specific code entities and functions in `linkedin/actions/connect.py`.

```mermaid
graph TB
    subgraph "Logic: linkedin/actions/connect.py"
        START["send_connection_request()"]
        DIRECT["_connect_direct()"]
        MORE["_connect_via_more()"]
        SEND["_click_without_note()"]
        LIMIT["_check_weekly_invitation_limit()"]
    end

    subgraph "UI Elements: SELECTORS"
        S_DIRECT["invite_to_connect"]
        S_MORE["more_button"]
        S_OPT["connect_option"]
        S_SEND["send_now"]
        S_LIMIT["weekly_limit"]
    end

    START --> DIRECT
    DIRECT -- "Found" --> SEND
    DIRECT -- "Not Found" --> MORE
    
    MORE -- "Found" --> SEND
    MORE -- "Not Found" --> EXIT_QUALIFIED["Return ProfileState.QUALIFIED"]

    SEND --> LIMIT
    
    DIRECT -.-> S_DIRECT
    MORE -.-> S_MORE
    MORE -.-> S_OPT
    SEND -.-> S_SEND
    LIMIT -.-> S_LIMIT

    LIMIT -- "Limit Detected" --> ERR["raise ReachedConnectionLimit"]
    LIMIT -- "Success" --> EXIT_PENDING["Return ProfileState.PENDING"]
```

**Diagram: Connection Request State Flow**

**Sources:** [linkedin/actions/connect.py:37-120]()

---

## UI Interaction Strategies

LinkedIn's profile page layout varies based on connection status and profile type. The system uses two primary button-finding strategies.

### Strategy 1: Direct Connect Button
The `_connect_direct()` function attempts to locate a visible "Connect" button directly in the profile's "top card" section.

**Selector Logic:** [linkedin/actions/connect.py:13-17]()
* `[aria-label*="Invite"][aria-label*="to connect"]:visible`
* `button:has(span:text-is("Connect")):visible`

If an error toast (e.g., "You can't connect with this member") appears after clicking, the system raises a `SkipProfile` exception.

**Sources:** [linkedin/actions/connect.py:68-82]()

### Strategy 2: More Actions Dropdown (Fallback)
If no direct button is visible, `_connect_via_more()` interacts with the "More" overflow menu.

1. **Locate More Button**: Uses selectors like `button[aria-label="More"]:visible` or `button[id*="overflow"]:visible`. [linkedin/actions/connect.py:19-24]()
2. **Find Connect Option**: Once the menu is open, it looks for "Connect" within the dropdown list using ARIA labels and text matches. [linkedin/actions/connect.py:25-32]()

**Sources:** [linkedin/actions/connect.py:85-107]()

---

## Task Handling and Orchestration

Connection requests are managed by the `handle_connect` task. This task interacts with the database to track attempts and manage the lead lifecycle.

```mermaid
graph LR
    TASK["handle_connect()<br/>linkedin/tasks/connect.py"]
    STRAT["ConnectStrategy"]
    API_STATUS["get_connection_status()"]
    API_CONN["send_connection_request()"]
    DB_DEAL["set_profile_state()"]
    DB_LIMIT["mark_exhausted()"]

    TASK --> STRAT
    TASK --> API_STATUS
    API_STATUS -- "Is Already Pending/Connected" --> DB_DEAL
    API_STATUS -- "Is Qualified" --> API_CONN
    
    API_CONN -- "Success" --> DB_DEAL
    API_CONN -- "Limit Reached" --> DB_LIMIT
    API_CONN -- "No Button Found" --> INC["increment_connect_attempts()"]
```

**Diagram: Task Orchestration and Persistence**

### Connection Attempts and Disqualification
The system allows for `MAX_CONNECT_ATTEMPTS = 3`. If `send_connection_request` returns `ProfileState.QUALIFIED` (meaning no button was found) three times, the lead is disqualified with the reason "Unreachable: no Connect button".

**Sources:** [linkedin/tasks/connect.py:24-113]()

---

## Connection Limit Detection

LinkedIn imposes weekly limits. The system detects this via the `_check_weekly_invitation_limit` function which looks for the `ip-fuse-limit-alert__warning` class.

**Behavior when limit is hit:**
1. A `ReachedConnectionLimit` exception is raised. [linkedin/actions/connect.py:65]()
2. The `handle_connect` task catches this and calls `session.linkedin_profile.mark_exhausted(ActionLog.ActionType.CONNECT)`. [linkedin/tasks/connect.py:120-122]()
3. This prevents the daemon from scheduling further connection tasks for that profile until the limit resets.

**Sources:** [linkedin/actions/connect.py:62-66](), [linkedin/tasks/connect.py:120-123]()

---

## Key Selectors and Data Structures

| Selector Key | Target Element | File Reference |
| :--- | :--- | :--- |
| `weekly_limit` | `div[class*="ip-fuse-limit-alert__warning"]` | [linkedin/actions/connect.py:12]() |
| `invite_to_connect` | Direct "Connect" button in top card | [linkedin/actions/connect.py:13]() |
| `more_button` | "More" or "Overflow" button | [linkedin/actions/connect.py:19]() |
| `connect_option` | "Connect" item inside "More" menu | [linkedin/actions/connect.py:25]() |
| `send_now` | Confirmation button ("Send now" / "Send without a note") | [linkedin/actions/connect.py:33]() |

### Profile State Outcomes
The function returns different `ProfileState` values based on the interaction result:
* **`ProfileState.PENDING`**: Request was successfully submitted. [linkedin/actions/connect.py:59]()
* **`ProfileState.QUALIFIED`**: No connect button was found (triggers retry logic). [linkedin/actions/connect.py:53]()

**Sources:** [linkedin/actions/connect.py:11-34](), [linkedin/actions/connect.py:37-60]()

---

## Regression Testing

Selectors are validated against real LinkedIn page snapshots using Playwright. Tests auto-discover HTML fixtures in `tests/fixtures/pages/connect/` to ensure that UI changes by LinkedIn are caught early.

**Key Test Cases:**
* `test_connect_text_in_top_card`: Verifies "Connect" text exists. [tests/browser/test_connect_selectors.py:55]()
* `test_invite_to_connect_selector`: Validates the primary connection selector. [tests/browser/test_connect_selectors.py:63]()
* `test_status_more_dump_has_connect_option`: Validates the fallback dropdown selector. [tests/browser/test_connect_selectors.py:95]()

**Sources:** [tests/browser/test_connect_selectors.py:1-134]()

---

