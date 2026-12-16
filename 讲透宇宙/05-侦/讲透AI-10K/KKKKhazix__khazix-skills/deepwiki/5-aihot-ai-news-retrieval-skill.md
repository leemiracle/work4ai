<!-- source: DeepWiki mcp.deepwiki.com · repo KKKKhazix/khazix-skills · page 5 aihot: AI News Retrieval Skill · fetched 2026-11-19 -->

# aihot: AI News Retrieval Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [aihot/SKILL.md](aihot/SKILL.md)

</details>



The `aihot` skill serves as a real-time bridge between the AI Agent and [aihot.virxact.com](https://aihot.virxact.com), a curated hub for AI industry news and daily reports. It allows the agent to fetch the latest AI developments, model releases, and research papers without relying on stale training data.

### Purpose and Scope
The primary goal of `aihot` is to provide the agent with a "live" sense of the AI industry. It eliminates "brain rot" caused by training data cutoffs by querying a public REST API for real-time updates [aihot/SKILL.md:3-8](). The skill supports retrieving structured daily reports, filtered item streams, and keyword-based searches across five distinct categories.

---

## Content Categories & Data Modes

The skill categorizes AI news into five specific buckets to allow for granular retrieval. When querying the `items` endpoint, these categories can be used to filter results.

### Content Categories
| Category Slug | Display Label (Chinese) | Description |
|---|---|---|
| `ai-models` | 模型发布/更新 | New LLMs, weights, or architecture releases. |
| `ai-products` | 产品发布/更新 | New AI tools, software updates, and product launches. |
| `industry` | 行业动态 | Funding news, company pivots, and regulatory updates. |
| `paper` | 论文研究 | ArXiv highlights and academic breakthroughs. |
| `tip` | 技巧与观点 | Prompt engineering tips and industry expert opinions. |

**Sources:** [aihot/SKILL.md:126-134]()

### Data Modes: Selected vs. All
The system operates under a strict **Routing Priority** rule to ensure users receive high-quality information by default [aihot/SKILL.md:29-35]().

1.  **Selected Mode (`mode=selected`)**: The default "Main Menu." Contains high-quality, human-curated items. This is used for broad queries like "What's new in AI today?" [aihot/SKILL.md:39]().
2.  **All Mode (`mode=all`)**: Includes the full firehose of data, including minor items. This is only triggered when the user explicitly asks for "all," "full," or "complete" lists [aihot/SKILL.md:41]().

---

## System Architecture & Code Entities

The following diagrams illustrate how natural language triggers map to specific API endpoints and logic within the `aihot` ecosystem.

### Logic Flow: Natural Language to API Routing
This diagram shows how the Agent parses user intent to select the correct `aihot` resource.

```mermaid
graph TD
    User["User Natural Language Input"] --> Router{"Intent Router Logic"}
    
    Router -- "Explicit 'Daily Report' (日报)" --> DailyEP["GET /api/public/daily"]
    Router -- "Broad Query (e.g., 'What happened?')" --> SelectedEP["GET /api/public/items?mode=selected"]
    Router -- "Explicit 'All/Full' (全部)" --> AllEP["GET /api/public/items?mode=all"]
    Router -- "Specific Category (e.g., 'Papers')" --> CategoryEP["GET /api/public/items?category=paper"]
    
    DailyEP --> DailyHandler["Daily Report Processor"]
    SelectedEP --> StreamHandler["Item Stream Processor"]
    AllEP --> StreamHandler
    CategoryEP --> StreamHandler

    subgraph "Code Entity Space (aihot/SKILL.md)"
        DailyHandler
        StreamHandler
    end
```
**Sources:** [aihot/SKILL.md:37-49](), [aihot/SKILL.md:71-74]()

### Request Lifecycle & Constraints
This diagram maps the technical constraints (UA requirements, rate limits) to the execution flow.

```mermaid
sequenceDiagram
    participant A as Agent (Skill Execution)
    participant N as Nginx (aihot.virxact.com)
    participant S as Backend API

    Note over A: Set User-Agent (Mozilla/5.0...)
    A->>N: curl -H "User-Agent: $UA" /api/public/items
    
    alt Missing User-Agent
        N-->>A: 403 Forbidden (Blacklist)
    else Valid User-Agent
        N->>S: Forward Request
        S-->>N: JSON Data (max 100 items)
        N-->>A: 200 OK
    end

    Note over A: 200ms delay if serial pagination
```
**Sources:** [aihot/SKILL.md:12-25](), [aihot/SKILL.md:64-67]()

---

## Child Pages

For detailed technical implementation and API specifications, refer to the following child pages:

### [5.1 aihot API Reference](#)
Comprehensive documentation of the REST API hosted at `aihot.virxact.com`.
- **Daily Endpoints**: Details on `/daily`, `/daily/{date}`, and `/dailies` for historical archives [aihot/SKILL.md:54-58]().
- **Item Streams**: Deep dive into the `/items` parameters including `since` (7-day window), `take` (limit 100), and `cursor` for pagination [aihot/SKILL.md:59-67]().
- **OpenAPI**: Link to the full `openapi.yaml` specification [aihot/SKILL.md:67]().

### [5.2 aihot Integration & Routing Logic](#)
Detailed logic for developers integrating this skill into new agents.
- **Routing Priority**: Rules for when to favor `items?mode=selected` over the `daily` endpoint [aihot/SKILL.md:29-35]().
- **Technical Requirements**: User-Agent string requirements to bypass Nginx protections and rate-limiting behaviors [aihot/SKILL.md:14-25]().
- **Search Logic**: Implementation of the `q` parameter for server-side keyword searching across titles and summaries [aihot/SKILL.md:47-48]().
- **Installation**: Details on the `install.sh` script for rapid deployment [aihot/SKILL.md:200]().

---

