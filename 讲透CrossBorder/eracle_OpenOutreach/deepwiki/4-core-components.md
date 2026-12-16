<!-- source: DeepWiki mcp.deepwiki.com · repo eracle/OpenOutreach · page 4 Core Components · fetched 2026-11-17 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linkedin/actions/__init__.py](linkedin/actions/__init__.py)
- [linkedin/tasks/__init__.py](linkedin/tasks/__init__.py)

</details>



## Purpose and Scope

This page documents the major functional components that implement LinkedIn automation in OpenOutreach. These components work together to discover, qualify, and contact leads through a coordinated pipeline of actions.

For high-level system architecture and how components interact with external systems, see [Architecture](#3). For specific implementation details of the machine learning qualification system, see [Machine Learning System](#5). For message rendering and AI content generation, see [Message Personalization](#6).

---

## Component Architecture Overview

OpenOutreach's core automation functionality is organized into five major subsystems that work together to execute the lead generation pipeline:

```mermaid
graph TB
    subgraph "Daemon Orchestration"
        Daemon["daemon.py<br/>run_daemon()"]
        LaneSchedule["LaneSchedule<br/>next_run tracking"]
    end
    
    subgraph "Lane System"
        ConnectLane["lanes/connect.py<br/>ConnectLane"]
        FollowUpLane["lanes/follow_up.py<br/>FollowUpLane"]
        CheckPendingLane["lanes/check_pending.py<br/>CheckPendingLane"]
        QualifyLane["lanes/qualify.py<br/>QualifyLane"]
        SearchLane["lanes/search.py<br/>SearchLane"]
    end
    
    subgraph "Action Modules"
        Connect["actions/connect.py<br/>send_connection_request()"]
        Message["actions/message.py<br/>send_follow_up_message()"]
        Status["actions/connection_status.py<br/>get_connection_status()"]
        Scrape["actions/profile.py<br/>scrape_profile()"]
        Search["actions/search.py<br/>search_people()"]
    end
    
    subgraph "Browser & API"
        Session["sessions/account.py<br/>AccountSession"]
        Navigation["navigation/utils.py<br/>goto_page()<br/>auto-discovery"]
        API["api/voyager.py<br/>PlaywrightLinkedinAPI"]
    end
    
    subgraph "Data Layer"
        CRM["db/crm_profiles.py<br/>Lead/Contact/Deal CRUD"]
        Models["models.py<br/>Campaign<br/>LinkedInProfile<br/>ActionLog"]
    end
    
    Daemon --> LaneSchedule
    Daemon --> ConnectLane
    Daemon --> FollowUpLane
    Daemon --> CheckPendingLane
    Daemon --> QualifyLane
    Daemon --> SearchLane
    
    ConnectLane --> Connect
    FollowUpLane --> Message
    CheckPendingLane --> Status
    QualifyLane --> Scrape
    SearchLane --> Search
    
    Connect --> Session
    Message --> Session
    Status --> Session
    Scrape --> Session
    Search --> Session
    
    Session --> Navigation
    Session --> API
    
    Connect --> CRM
    Message --> CRM
    Status --> CRM
    Scrape --> CRM
    
    CRM --> Models
```

**Diagram: Core Component Module Structure**

The components are organized into five layers:

| Layer | Purpose | Key Modules |
|-------|---------|-------------|
| **Daemon Orchestration** | Continuous loop that schedules and executes lanes across multiple campaigns | `daemon.py` |
| **Lane System** | Priority-scheduled action lanes that implement the lead pipeline | `lanes/*.py` (5 lane types) |
| **Action Modules** | Low-level LinkedIn interactions (connect, message, scrape, search) | `actions/*.py` |
| **Browser & API** | Session management, navigation utilities, Voyager API client | `sessions/`, `navigation/`, `api/` |
| **Data Layer** | CRM data model and database operations | `db/crm_profiles.py`, `models.py` |

**Sources:** `daemon.py`, `lanes/connect.py`, `lanes/follow_up.py`, `lanes/check_pending.py`, `lanes/qualify.py`, `lanes/search.py`, `actions/connect.py`, `actions/message.py`, `sessions/account.py`, `db/crm_profiles.py`

---

## Daemon Orchestration

The daemon is the central orchestrator that runs continuously, scheduling and executing lanes across multiple campaigns. It implements a priority-based scheduling system with rate limiting and failure diagnostics.

```mermaid
graph TB
    Start["run_daemon(session)"]
    Init["Initialize:<br/>- Build BayesianQualifier per campaign<br/>- Create LaneSchedule objects<br/>- Setup lane dicts"]
    
    Loop["Main Loop"]
    Time["Get current time"]
    
    CampSelect["For each campaign:<br/>Check action_fraction gating"]
    
    Major["Execute Major Lanes:<br/>1. ConnectLane<br/>2. CheckPendingLane<br/>3. FollowUpLane"]
    
    GapCheck{"Gap-filling<br/>conditions?"}
    GapQualify["QualifyLane.execute()"]
    GapSearch["SearchLane.execute()"]
    
    Reschedule["Reschedule lanes<br/>(add jitter)"]
    Sleep["Sleep 1 second"]
    
    Analytics["Periodic analytics rebuild<br/>(dbt run)"]
    Promo["Log promotional messages<br/>(rotating)"]
    
    Start --> Init
    Init --> Loop
    Loop --> Time
    Time --> CampSelect
    CampSelect --> Major
    Major --> GapCheck
    GapCheck -->|"Time available"| GapQualify
    GapQualify --> GapSearch
    GapCheck -->|"No time"| Reschedule
    GapSearch --> Reschedule
    Reschedule --> Sleep
    Sleep --> Analytics
    Analytics --> Promo
    Promo --> Loop
```

**Diagram: Daemon Main Loop Flow**

### Key Classes and Functions

**`daemon.py:LaneSchedule`**
- Tracks `next_run` timestamp for each major lane (Connect, CheckPending, FollowUp).
- `reschedule()` method adds ±20% random jitter to `min_action_interval` for human-like timing.
- One `LaneSchedule` instance per campaign.

**`daemon.py:run_daemon()`**
Main orchestration function:
1. Builds `BayesianQualifier` instances per campaign via `_build_qualifiers()`.
2. Creates `LaneSchedule` objects for each campaign's three major lanes.
3. Initializes per-campaign dictionaries for `QualifyLane` and `SearchLane`.
4. Enters continuous loop that:
   - Executes scheduled major lanes when `next_run` <= current time.
   - Fills gaps with `QualifyLane` and `SearchLane` when time available.
   - Wraps all lane executions in `failure_diagnostics()` context manager.
   - Rebuilds analytics periodically via `_rebuild_analytics()`.

### Multi-Campaign Support

The daemon supports running multiple campaigns simultaneously with two campaign types:

| Campaign Type | Gating Mechanism | Use Case |
|---------------|------------------|----------|
| **Regular** | Inverse probabilistic gating (skips with probability = `max(partner.action_fraction)`) | Primary campaigns you create |
| **Partner** | Probabilistic gating (executes with probability = `campaign.action_fraction`) | Hub-imported campaigns |

Partner campaigns have `is_partner=True` and use a shared `BayesianQualifier` with no persistent model file. Regular campaigns each get their own persistent model at `assets/models/campaign_{id}_model.joblib`.

For details, see [Campaign Orchestration](#4.1).

**Sources:** `daemon.py`

---

## Lane System

Lanes are independent action modules that execute specific steps in the lead pipeline. The daemon schedules lanes based on priority and timing constraints.

### Lane Types and Priorities

| Priority | Lane | Module | Scheduling | Rate Limit |
|----------|------|--------|------------|------------|
| 1 (Highest) | **Connect** | `lanes/connect.py` | Fixed interval | `connect_daily_limit`, `connect_weekly_limit` |
| 2 | **CheckPending** | `lanes/check_pending.py` | Fixed interval | None (read-only) |
| 3 | **FollowUp** | `lanes/follow_up.py` | Fixed interval | `follow_up_daily_limit` |
| Gap-filler | **Qualify** | `lanes/qualify.py` | When time available | None (internal only) |
| Gap-filler (Lowest) | **Search** | `lanes/search.py` | When qualify idle | None (discovery only) |

### Lane Execution Flow

```mermaid
sequenceDiagram
    participant Daemon as daemon.py
    participant Lane as Lane Instance
    participant Session as AccountSession
    participant Action as Action Module
    participant RateLimit as LinkedInProfile
    participant CRM as crm_profiles.py
    
    Daemon->>Lane: execute(session, campaign)
    Lane->>Session: Set session.campaign
    Lane->>RateLimit: can_execute(action_type)?
    RateLimit-->>Lane: True/False
    
    alt Rate limit OK
        Lane->>Action: Call action function
        Action->>Session: Browser/API operations
        Action-->>Lane: Result
        Lane->>CRM: Update profile state
        Lane->>RateLimit: record_action(action_type, campaign)
    else Rate limit exhausted
        Lane->>RateLimit: mark_exhausted(action_type)
        Lane-->>Daemon: Skip execution
    end
```

**Diagram: Lane Execution Sequence**

For details, see [LinkedIn Actions](#4.2).

**Sources:** `daemon.py`, `lanes/connect.py`, `lanes/follow_up.py`, `lanes/check_pending.py`, `lanes/qualify.py`, `lanes/search.py`

---

## Action Modules

Action modules in `actions/` implement low-level LinkedIn interactions. Each action is a standalone function that receives an `AccountSession` and returns a result.

### Action Module Map

```mermaid
graph LR
    subgraph "actions/"
        connect["connect.py<br/>send_connection_request()"]
        message["message.py<br/>send_follow_up_message()"]
        status["connection_status.py<br/>get_connection_status()"]
        scrape["profile.py<br/>scrape_profile()"]
        search["search.py<br/>search_people()"]
    end
    
    subgraph "Dependencies"
        nav["navigation/utils.py<br/>goto_page()<br/>human_type()"]
        api["api/voyager.py<br/>PlaywrightLinkedinAPI"]
        tmpl["templates/renderer.py<br/>render_template()"]
    end
    
    connect --> nav
    message --> nav
    message --> tmpl
    status --> nav
    scrape --> api
    search --> nav
```

**Diagram: Action Module Dependencies**

### Action Implementation Patterns

**Dual Strategy Pattern** (Connect, Message):
Both `send_connection_request()` and `send_follow_up_message()` implement two strategies with fallback:
1. **Primary strategy** - Direct UI interaction (button clicks).
2. **Fallback strategy** - Alternative path (More menu, direct messaging URL).

**Status Detection Hierarchy**:
1. **Fast path** - Trust `connection_degree == 1` from profile data.
2. **UI text inspection** - Look for "Pending", "1st", "1st degree" in page text.
3. **Button detection** - Presence of "Connect" button → NEW state.

For details, see [LinkedIn Actions](#4.2).

**Sources:** `actions/connect.py`, `actions/message.py`, `actions/connection_status.py`, `actions/profile.py`, `actions/search.py`, `navigation/utils.py`

---

## Navigation & Browser Control

The navigation system provides utilities for browser interaction, URL navigation, and profile discovery. It sits between high-level actions and low-level Playwright operations.

### Core Navigation Utilities

**`goto_page(session, action, expected_url_pattern)`**
Primary navigation function with auto-discovery:
1. Navigate to URL and wait for page load.
2. Extract `/in/` URLs from page content via `_extract_in_urls()`.
3. Enrich discovered profiles via `_enrich_new_urls()` (rate-limited, scrapes via Voyager API, creates Lead records).

**`human_type(locator, text)`**
Types text with human-like delays (random 50-200ms per keystroke) to prevent bot detection.

For details, see [Navigation & Browser Control](#4.3).

**Sources:** `navigation/utils.py`

---

## API Integration

The `PlaywrightLinkedinAPI` class provides structured access to LinkedIn's internal Voyager API, enabling reliable profile data extraction without brittle HTML parsing.

### Voyager API Client

The API client resolves URN references from the `included` array in Voyager responses to build flat dictionaries containing:
- Basic info (name, headline, location).
- Positions and Education history.
- Skills, languages, and certifications.

For details, see [API Integration](#4.4).

**Sources:** `api/voyager.py`, `actions/profile.py`

---

## Database Layer

The database layer provides a clean interface to the Django CRM models, abstracting database operations from business logic.

### Data Model Overview

```mermaid
erDiagram
    Campaign ||--o{ Deal : "tracks"
    Campaign ||--o{ ActionLog : "records"
    LinkedInProfile ||--o{ ActionLog : "executes"
    
    Lead ||--o| Contact : "promotes to"
    Contact ||--|| Deal : "has one"
    
    Lead {
        string website "LinkedIn URL"
        text description "JSON profile data"
        bool disqualified
    }
    
    Deal {
        FK contact_id
        FK stage_id "Maps to ProfileState"
    }
    
    LinkedInProfile {
        int connect_daily_limit
        int follow_up_daily_limit
    }
    
    ActionLog {
        string action_type
        datetime created_at
    }
```

**Diagram: CRM Data Model (Core Tables)**

### Profile State Synthesis

`get_profile()` derives state from multiple sources:
1. **Deal exists** → return Deal stage as state.
2. **No Deal, Lead.disqualified=True** → return FAILED state.
3. **No Deal, Lead exists** → return implicit "enriched" state.

For details, see [Database Layer](#4.5).

**Sources:** `db/crm_profiles.py`, `models.py`

---

