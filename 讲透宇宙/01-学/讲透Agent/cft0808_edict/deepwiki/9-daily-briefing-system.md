<!-- source: DeepWiki mcp.deepwiki.com · repo cft0808/edict · page 9 Daily Briefing System (天下要闻) · fetched 2026-11-13 -->

# Daily Briefing System (天下要闻)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/zaochao/SOUL.md](agents/zaochao/SOUL.md)
- [dashboard/dashboard.html](dashboard/dashboard.html)
- [dashboard/server.py](dashboard/server.py)
- [docker/demo_data/morning_brief.json](docker/demo_data/morning_brief.json)
- [docker/demo_data/tasks_source.json](docker/demo_data/tasks_source.json)
- [scripts/fetch_morning_news.py](scripts/fetch_morning_news.py)
- [scripts/refresh_live_data.py](scripts/refresh_live_data.py)

</details>



The Daily Briefing System is an automated news aggregation and distribution pipeline. It is designed to provide the "Emperor" (the user) with a categorized summary of global events every morning. The system leverages RSS feeds, keyword-based filtering, and integration with the Feishu (Lark) notification platform to deliver timely intelligence.

The **Zaochao (早朝官)** agent, also known as the **Qin Tian Jian (钦天监)**, serves as the primary persona for this system. While the core logic resides in specialized scripts, the agent is responsible for triggering these processes and reporting progress to the Kanban system.

---

## System Architecture and Data Flow

The briefing system follows a tiered architecture involving collection, processing, and delivery.

### Collection and Processing Logic
The script `scripts/fetch_morning_news.py` is the engine of the system. It performs the following sequence:
1.  **Configuration Loading**: Reads `data/morning_brief_config.json` to determine enabled categories, custom RSS feeds, and user-defined keywords.
2.  **RSS Aggregation**: Fetches data from a predefined list of global news sources (BBC, Reuters, etc.) and user-added custom feeds.
3.  **Security Sanitization**: Uses `_safe_parse_xml` to strip `DOCTYPE` and `ENTITY` declarations to prevent XML External Entity (XXE) attacks.
4.  **Categorization and Filtering**: Matches items against `CATEGORY_KEYWORDS` for specialized topics like "Military" or "AI".
5.  **Ranking**: Sorts news items based on hits against user-defined keywords.
6.  **Persistence**: Writes the results to `data/morning_brief.json` and a date-stamped archive.

### Integration with Dashboard and Notifications
The dashboard provides a management interface for the briefing system, while the backend server handles manual triggers and external notifications.

**Daily Briefing Entity Mapping**

```mermaid
graph TD
    subgraph "Code Entity Space"
        S1["scripts/fetch_morning_news.py"]
        S2["scripts/refresh_live_data.py"]
        A1["agents/zaochao/SOUL.md"]
        B1["dashboard/server.py"]
        D1["data/morning_brief.json"]
    end

    subgraph "Natural Language Space"
        N1["Morning News Collection"]
        N2["Live Status Update"]
        N3["Zaochao Agent Role"]
        N4["Feishu Push / API"]
        N5["Briefing Storage"]
    end

    S1 <--> N1
    S2 <--> N2
    A1 <--> N3
    B1 <--> N4
    D1 <--> N5
```

Sources: [scripts/fetch_morning_news.py:1-12](), [agents/zaochao/SOUL.md:1-11](), [dashboard/server.py:8-13]()

---

## News Collection and Filtering

### RSS Feed Configuration
The system categorizes news into four primary domains. Each domain has a set of default feeds and optional keyword filters.

| Category | Default Feeds (Examples) | Keyword Filtering |
| :--- | :--- | :--- |
| **Politics (政治)** | BBC World, Reuters World | None |
| **Military (军事)** | Defense News, Reuters | `war`, `missile`, `ukraine`, `nato`, etc. |
| **Economy (经济)** | CNBC, BBC Business | None |
| **AI (AI大模型)** | Hacker News, VentureBeat AI | `llm`, `gpt`, `openai`, `deepseek`, etc. |

Sources: [scripts/fetch_morning_news.py:18-46]()

### Security and Validation
To ensure system stability and security when handling external XML data:
*   **XXE Protection**: `_safe_parse_xml` strips potentially malicious XML declarations [scripts/fetch_morning_news.py:58-70]().
*   **SSRF Protection**: Custom feed URLs are validated using `validate_url` to prevent server-side request forgery [scripts/fetch_morning_news.py:189-193]().
*   **Size Limits**: XML content is limited to 5MB to prevent memory exhaustion [scripts/fetch_morning_news.py:58-62]().

---

## The Zaochao Agent (钦天监)

The **Zaochao Agent** acts as the orchestrator for the briefing. According to its `SOUL.md`, it follows a strict 4-step execution protocol:

1.  **Search**: Uses the `web_search` skill to find 5 news items per category with a 24-hour freshness constraint [agents/zaochao/SOUL.md:7-11]().
2.  **Standardize**: Formats the findings into a specific JSON schema required by the dashboard [agents/zaochao/SOUL.md:13-37]().
3.  **Refresh**: Triggers `scripts/refresh_live_data.py` to update the global `live_status.json` [agents/zaochao/SOUL.md:39-42]().
4.  **Notify**: Pushes a notification to the user via Feishu if configured [agents/zaochao/SOUL.md:44-44]().

**Zaochao Task Execution Flow**

```mermaid
sequenceDiagram
    participant Z as Zaochao Agent (钦天监)
    participant K as Kanban (kanban_update.py)
    participant F as fetch_morning_news.py
    participant R as refresh_live_data.py
    participant D as data/morning_brief.json

    Z->>K: progress "Starting News Collection"
    Z->>F: Execute RSS/Search Fetch
    F->>D: Write JSON Output
    Z->>R: Trigger Live Data Refresh
    R->>D: Update live_status.json
    Z->>K: done "Morning Briefing Ready"
```

Sources: [agents/zaochao/SOUL.md:5-61](), [scripts/refresh_live_data.py:21-118]()

---

## Dashboard Integration and Live Status

The dashboard displays the results of the briefing by reading from `data/live_status.json`. This file is generated by `refresh_live_data.py`, which aggregates task states and the latest news metadata.

### Heartbeat and Activity Tracking
For active briefing tasks, the system calculates a "heartbeat" status based on the `updatedAt` timestamp:
*   **Active (🟢)**: Updated within 5 minutes.
*   **Warning (🟡)**: No update for 5-15 minutes.
*   **Stalled (🔴)**: No update for over 15 minutes.

Sources: [scripts/refresh_live_data.py:44-65]()

### Feishu Integration
The backend server (`dashboard/server.py`) provides endpoints to interact with the briefing system:
*   `GET /api/live-status`: Retrieves the current briefing and task metrics [dashboard/server.py:8-8]().
*   `POST /api/set-model`: Allows changing the model used by the Zaochao agent [dashboard/server.py:10-10]().

The Feishu notification (referenced in `SOUL.md`) typically includes an interactive card with a summary of the categories and a link to the local dashboard.

Sources: [dashboard/server.py:6-13](), [agents/zaochao/SOUL.md:44-44](), [scripts/refresh_live_data.py:96-115]()

---

