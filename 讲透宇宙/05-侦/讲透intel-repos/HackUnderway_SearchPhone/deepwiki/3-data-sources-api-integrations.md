<!-- source: DeepWiki mcp.deepwiki.com · repo HackUnderway/SearchPhone · page 3 Data Sources & API Integrations · fetched 2026-11-19 -->

# Data Sources & API Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example.env](example.env)
- [search_phone.py](search_phone.py)

</details>



SearchPhone is designed as a modular OSINT aggregator that queries six distinct external data sources to build a comprehensive profile of a target phone number. The tool utilizes a mix of commercial APIs (requiring keys) and open-access endpoints to gather telecommunications data, web mentions, code repository leaks, and infostealer intelligence.

The orchestration of these sources is managed by the `PhoneOSINT` class, which dispatches requests concurrently to minimize total execution time [search_phone.py:51-68]().

### Integration Overview

The following diagram illustrates the relationship between the `PhoneOSINT` orchestrator and the external services it consumes.

**System Data Flow & Code Entities**
```mermaid
graph TD
    subgraph "SearchPhone Core"
        A["PhoneOSINT Class"]
        B["analyze_phone()"]
    end

    subgraph "Validation & Carrier"
        C["phonenumbers lib"]
        D["Numverify API"]
    end

    subgraph "Web & Social"
        E["SerpAPI (Google)"]
        F["DuckDuckGo API"]
        G["Reddit JSON API"]
    end

    subgraph "Technical & Intelligence"
        H["GitHub REST API"]
        I["Hudson Rock Cavalier"]
    end

    A --> B
    B -- "validate_phone()" --> C
    B -- "check_numverify()" --> D
    B -- "search_google()" --> E
    B -- "search_duckduckgo()" --> F
    B -- "search_reddit()" --> G
    B -- "search_github()" --> H
    B -- "check_hudsonrock()" --> I
```
Sources: [search_phone.py:51-68](), [search_phone.py:328-348]()

---

### 1. Carrier & Validation APIs
SearchPhone performs a two-tier validation process. First, it uses the local `phonenumbers` library (a Python port of Google's libphonenumber) to parse the input into E.164 format and extract basic geocoding and timezone data [search_phone.py:75-92](). Second, it queries the **Numverify API** (`apilayer.net`) to retrieve authoritative carrier name and line type (e.g., mobile, landline) [search_phone.py:94-118]().

For details, see [Carrier & Validation APIs](#3.1).

Sources: [search_phone.py:75-92](), [search_phone.py:94-118]()

### 2. Web Search Integrations
To identify the digital footprint of a number, the tool integrates three search engines:
*   **SerpAPI (Google):** Uses a multi-format OR query (e.g., `"+123456789" OR "123456789"`) to maximize hit rates across indexed web pages [search_phone.py:162-174]().
*   **DuckDuckGo:** Provides an additional layer of web results via the `api.duckduckgo.com` endpoint [search_phone.py:228-245]().
*   **Reddit:** Queries `reddit.com/r/all/search.json` to find mentions of the phone number within social media threads [search_phone.py:205-226]().

For details, see [Web Search Integrations](#3.2).

Sources: [search_phone.py:162-203](), [search_phone.py:205-245]()

### 3. GitHub Code Search
The `search_github()` method utilizes the **GitHub REST API v3** to search for the phone number within public code repositories [search_phone.py:247-276](). This is particularly useful for identifying developers who may have hardcoded contact information in configuration files or documentation. The integration requires a `GITHUB_TOKEN` and returns repository names, file paths, and direct links to the code [search_phone.py:266-271]().

For details, see [GitHub Code Search](#3.3).

Sources: [search_phone.py:247-276](), [example.env:4-4]()

### 4. Infostealer Intelligence (Hudson Rock)
SearchPhone integrates with the **Hudson Rock Cavalier API** to check if the target number is associated with compromised credentials or malware infections [search_phone.py:120-160](). This check is unique as it requires no API key. The `check_hudsonrock()` method queries the `search-by-username` endpoint and returns data regarding stealer families, compromised corporate services, and computer names [search_phone.py:131-146]().

For details, see [Infostealer Intelligence (Hudson Rock)](#3.4).

Sources: [search_phone.py:120-160](), [README.md:38-38]()

---

### Data Source Summary Table

| Source | Method Name | API Key Required | Primary Data Points |
| :--- | :--- | :--- | :--- |
| **phonenumbers** | `validate_phone` | No | E.164 Format, Timezone, Region |
| **Numverify** | `check_numverify` | Yes | Carrier, Line Type, Location |
| **SerpAPI** | `search_google` | Yes | Snippets, Links, Global Web Mentions |
| **Reddit** | `search_reddit` | No | Subreddit threads, User posts |
| **GitHub** | `search_github` | Yes | Repositories, File paths, Code leaks |
| **Hudson Rock** | `check_hudsonrock` | No | Malware logs, Compromised services |

Sources: [search_phone.py:54-68](), [README.md:33-38]()

---

