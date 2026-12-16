<!-- source: DeepWiki mcp.deepwiki.com · repo eracle/OpenOutreach · extra page Profile Search · fetched 2026-11-17 -->

# Profile Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linkedin/actions/profile.py](linkedin/actions/profile.py)
- [linkedin/actions/search.py](linkedin/actions/search.py)
- [linkedin/api/client.py](linkedin/api/client.py)
- [linkedin/exceptions.py](linkedin/exceptions.py)
- [linkedin/pipeline/search.py](linkedin/pipeline/search.py)
- [linkedin/templates/prompts/search_keywords.j2](linkedin/templates/prompts/search_keywords.j2)

</details>



## Purpose and Scope

This page documents the **Profile Search** subsystem, which discovers new LinkedIn profiles by executing keyword-based searches through LinkedIn's People search interface. The system generates diverse search queries using an LLM, paginates through results, and automatically extracts profile URLs for enrichment.

For profile data extraction after discovery, see [Profile Scraping](#4.2.2). For the qualification process that determines which discovered profiles to contact, see [Bayesian Qualification](#5.1).

---

## Overview

Profile search operates as a **gap-filler lane** — the lowest-priority action in the daemon loop. It fires only when:
1. The qualification lane has no profiles to process.
2. The pipeline needs refilling (insufficient qualified profiles).

The search system maintains a persistent queue of LLM-generated search keywords in the database, cycles through them to discover new profiles, and automatically refills the queue when exhausted. Profile URLs discovered during search navigation are automatically enriched through the auto-discovery mechanism.

**Sources:** [linkedin/pipeline/search.py:13-52](), [linkedin/actions/search.py:98-106]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Daemon Orchestration"
        Daemon["daemon.py<br/>run_daemon()"]
        Schedule["LaneSchedule<br/>gap-filler logic"]
    end
    
    subgraph "Search Lane"
        SearchLane["SearchLane<br/>linkedin/lanes/search.py"]
        RunSearch["run_search()<br/>linkedin/pipeline/search.py"]
    end
    
    subgraph "Search Keyword Management"
        SearchKeywordModel["SearchKeyword<br/>linkedin/models.py"]
        GenerateKW["generate_search_keywords()<br/>linkedin/pipeline/search_keywords.py"]
        Template["search_keywords.j2<br/>linkedin/templates/prompts/"]
        LLM["ChatOpenAI<br/>temperature=0.7"]
    end
    
    subgraph "LinkedIn Search Execution"
        SearchPeople["search_people()<br/>linkedin/actions/search.py"]
        InitSearch["_initiate_search()"]
        Paginate["_paginate_to_next_page()"]
        GotoPage["goto_page()<br/>linkedin/browser/nav.py"]
    end
    
    subgraph "Auto-Discovery"
        ExtractURLs["extract_in_urls()<br/>linkedin/browser/nav.py"]
        DiscoverEnrich["discover_and_enrich()<br/>linkedin/db/leads.py"]
        VoyagerAPI["PlaywrightLinkedinAPI<br/>linkedin/api/client.py"]
    end
    
    subgraph "Data Persistence"
        CRM_DB[("crm.db<br/>SQLite")]
        Keywords_Table["SearchKeyword table<br/>(campaign, keyword, used)"]
    end
    
    Daemon --> Schedule
    Schedule --> SearchLane
    SearchLane --> RunSearch
    
    RunSearch --> SearchKeywordModel
    SearchKeywordModel --> Keywords_Table
    Keywords_Table --> CRM_DB
    
    RunSearch -->|"exhausted"| GenerateKW
    GenerateKW --> Template
    Template --> LLM
    LLM --> RunSearch
    
    RunSearch --> SearchPeople
    SearchPeople --> InitSearch
    InitSearch --> GotoPage
    SearchPeople --> Paginate
    Paginate --> GotoPage
    
    SearchPeople --> ExtractURLs
    ExtractURLs --> DiscoverEnrich
    DiscoverEnrich --> VoyagerAPI
    DiscoverEnrich --> CRM_DB
```

**Sources:** [linkedin/pipeline/search.py:13-52](), [linkedin/actions/search.py:68-106](), [linkedin/api/client.py:39-63]()

---

## Search Execution Logic

The search process is triggered by the `run_search` function within the pipeline layer. It manages the lifecycle of search keywords and delegates the browser interaction to the action layer.

### Execution Flow

```mermaid
flowchart TD
    Start["run_search(session)"] --> CheckKeywords{"Unused keywords<br/>exist in DB?"}
    
    CheckKeywords -->|No| GenerateNew["generate_search_keywords()<br/>exclude used keywords"]
    GenerateNew --> BulkCreate["SearchKeyword.bulk_create()<br/>ignore_conflicts=True"]
    BulkCreate --> FetchKeyword
    
    CheckKeywords -->|Yes| FetchKeyword["Fetch first unused keyword"]
    
    FetchKeyword --> MarkUsed["Mark keyword.used=True<br/>keyword.used_at=now()"]
    MarkUsed --> ExecuteSearch["search_people(keyword, page=1)"]
    
    ExecuteSearch --> Navigate["_initiate_search()<br/>goto_page()"]
    Navigate --> AutoDiscover["extract_in_urls()<br/>Find /in/ URLs on page"]
    AutoDiscover --> DiscoverEnrich["discover_and_enrich()<br/>scrape + create Leads"]
    
    DiscoverEnrich --> End["Return keyword"]
```

**Sources:** [linkedin/pipeline/search.py:13-52](), [linkedin/actions/search.py:98-106]()

---

## LinkedIn People Search

The core search functionality is implemented in `search_people()`, which performs direct navigation to LinkedIn's People search interface using keyword parameters.

### Search URL Construction

The function `_initiate_search` constructs a direct URL to LinkedIn's People search results.

```mermaid
sequenceDiagram
    participant Pipeline as run_search()
    participant Action as search_people()
    participant Init as _initiate_search()
    participant Nav as goto_page()
    
    Pipeline->>Action: keyword="B2B Sales"
    Action->>Init: keyword
    Init->>Init: urlencode keywords & origin
    Init->>Nav: URL: /search/results/people/?keywords=B2B+Sales...
    Nav-->>Init: Page Loaded
    Init-->>Action: Success
    Action->>Action: extract_in_urls(session.page)
    Action->>Action: discover_and_enrich(session, urls)
```

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `keywords` | Search term | The query string (e.g. "B2B Sales") |
| `origin` | `GLOBAL_SEARCH_HEADER` | LinkedIn tracking parameter |
| Base URL | `https://www.linkedin.com/search/results/people/` | People search endpoint |

**Sources:** [linkedin/actions/search.py:68-79]()

### Pagination

Pagination is handled by the `_paginate_to_next_page` function, which manipulates the `page` query parameter in the current URL.

[linkedin/actions/search.py:82-95]()

```python
def _paginate_to_next_page(session: "AccountSession", page_num: int):
    page = session.page
    current = urlparse(page.url)
    params = parse_qs(current.query)
    params["page"] = [str(page_num)]
    new_url = current._replace(query=urlencode(params, doseq=True)).geturl()

    goto_page(
        session,
        action=lambda: page.goto(new_url),
        expected_url_pattern="/search/results/",
        error_message="Pagination failed"
    )
```

Each page navigation triggers `discover_and_enrich`, ensuring all visible profiles are captured.

**Sources:** [linkedin/actions/search.py:82-95](), [linkedin/actions/search.py:102-106]()

---

## Search Keyword Management

Search keywords are generated dynamically using an LLM (typically via `generate_search_keywords`) to ensure the discovery of diverse prospects matching the campaign's context.

### SearchKeyword Model

Keywords are stored in the Django database via the `SearchKeyword` model.

**Key Fields:**
- `keyword`: The search string.
- `used`: Boolean flag indicating if the search has been performed.
- `used_at`: Timestamp of execution.
- `campaign`: Foreign key to the associated `Campaign`.

**Sources:** [linkedin/pipeline/search.py:17-48]()

### LLM-Based Generation

When the `SearchKeyword` queue for a campaign is empty, the system calls `generate_search_keywords`. This function uses the `search_keywords.j2` prompt template.

**Prompt Inputs:**
- `product_docs`: Context about the product being promoted. [linkedin/templates/prompts/search_keywords.j2:4]()
- `campaign_objective`: The goal of the outreach. [linkedin/templates/prompts/search_keywords.j2:7]()
- `exclude_keywords`: List of previously used keywords to avoid repetition. [linkedin/templates/prompts/search_keywords.j2:19-23]()

**Sources:** [linkedin/pipeline/search.py:21-37](), [linkedin/templates/prompts/search_keywords.j2:1-23]()

---

## Auto-Discovery and Enrichment

Profile discovery is integrated into the search process. Every time a search result page is loaded, the system extracts all LinkedIn profile URLs (`/in/` slugs) and processes them.

### Discovery Pipeline

1. **`extract_in_urls(page)`**: Uses CSS selectors or regex to find all links matching the profile pattern. [linkedin/actions/search.py:105]()
2. **`discover_and_enrich(session, urls)`**: Checks if the URLs are new to the database. If they are, it creates a `Lead` and triggers a scrape. [linkedin/actions/search.py:65]()
3. **`scrape_profile(session, profile)`**: Uses the `PlaywrightLinkedinAPI` to fetch full profile details via the Voyager API. [linkedin/actions/profile.py:13-27]()

### Profile Redirect Handling

LinkedIn occasionally redirects old profile slugs to new ones. The search module includes logic to detect and update these slugs in the database to maintain data integrity.

[linkedin/actions/search.py:37-46]()

```python
def _detect_profile_redirect(session, old_public_id: str) -> str | None:
    new_id = url_to_public_id(unquote(session.page.url))
    if new_id and new_id != old_public_id:
        logger.info("Profile redirect: %s → %s", old_public_id, new_id)
        return new_id
    return None
```

**Sources:** [linkedin/actions/search.py:37-46](), [linkedin/actions/search.py:29-34]()

---

## Simulation of Human Behavior

For specific profile navigation where search simulation is required (to avoid direct URL "footprints"), the `_simulate_human_search` function performs a search for the person's name and attempts to find the specific profile in the results.

[linkedin/actions/search.py:109-157]()

**Workflow:**
1. Reconstruct `full_name` from profile data.
2. Call `_initiate_search` with the name.
3. Iterate through results (up to `max_pages_to_scan`).
4. Look for the `public_identifier` in the `href` of profile links using `SELECTORS["profile_links"]`.
5. If found, it indicates the profile is reachable via search.

**Sources:** [linkedin/actions/search.py:109-157](), [linkedin/actions/search.py:12-15]()

---

## CLI and Testing

The `search.py` and `profile.py` modules can be executed directly for testing individual components of the search and scraping pipeline.

**Search Test:**
```bash
python -m linkedin.actions.search --profile <public_id>
```
*Navigates to the profile and runs discovery on the page.* [linkedin/actions/search.py:161-180]()

**Scrape Test:**
```bash
python -m linkedin.actions.profile --profile <public_id> --save-fixture
```
*Scrapes the profile via API and optionally saves the raw JSON to `fixtures/`.* [linkedin/actions/profile.py:39-62]()

**Sources:** [linkedin/actions/search.py:161-180](), [linkedin/actions/profile.py:39-62]()

---

