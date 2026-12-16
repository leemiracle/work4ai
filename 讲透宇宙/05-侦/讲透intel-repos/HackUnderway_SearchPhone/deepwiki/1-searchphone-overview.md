<!-- source: DeepWiki mcp.deepwiki.com · repo HackUnderway/SearchPhone · page 1 SearchPhone — Overview · fetched 2026-11-19 -->

# SearchPhone — Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/Demo_SearchPhone.png](assets/Demo_SearchPhone.png)
- [assets/Demo_SearchPhone_Update.png](assets/Demo_SearchPhone_Update.png)

</details>



SearchPhone is a comprehensive Open Source Intelligence (OSINT) tool designed to automate the discovery and analysis of information linked to a specific phone number [README.md:1-5](). Developed by **Hack Underway**, it serves security researchers and investigators by aggregating data from multiple web sources, social media platforms, code repositories, and threat intelligence feeds into a single, unified report [README.md:115-117]().

The tool is written in Python and is optimized for terminal-based execution on security-focused Linux distributions like Kali Linux and Parrot OS, as well as Windows and Arch Linux [README.md:85-92]().

### Core Purpose
The primary goal of SearchPhone is to reduce the manual effort required to perform phone number OSINT. Instead of manually searching different engines and APIs, the tool dispatches concurrent requests to various providers to identify:
*   **Identity & Location:** Carrier details, line types, and geographic registration [README.md:19-23]().
*   **Digital Footprint:** Mentions in public code (GitHub), social discussions (Reddit), and general web indexes (Google/DuckDuckGo) [README.md:20-22]().
*   **Security Risk:** Potential compromise by info-stealer malware via specialized intelligence APIs [README.md:24]().

---

### System Data Flow: From Input to Intelligence
The following diagram illustrates how the `PhoneOSINT` class orchestrates the transition from a raw phone number input to a structured intelligence report.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "User Input Space"
        Input["Raw Phone Number String"]
    end

    subgraph "Code Entity Space: search_phone.py"
        Orchestrator["PhoneOSINT Class"]
        Validator["validate_phone()"]
        Executor["ThreadPoolExecutor"]
        Reporter["export_results() & export_pdf()"]
    end

    subgraph "External Data Space"
        APIs["Numverify, SerpAPI, GitHub, Hudson Rock"]
    end

    Input -->|"Passed to"| Orchestrator
    Orchestrator -->|"Phase 1: Validation"| Validator
    Validator -->|"Uses phonenumbers lib"| Orchestrator
    Orchestrator -->|"Phase 2: Concurrency"| Executor
    Executor -->|"Parallel Requests"| APIs
    APIs -->|"JSON Data"| Executor
    Executor -->|"Aggregated Results"| Reporter
```
**Sources:** [search_phone.py:51-78](), [README.md:17-27]()

---

### Key Components & Capabilities

SearchPhone is built around a four-phase execution pipeline: Configuration, Validation, Data Acquisition, and Reporting.

| Component | Responsibility | Primary Code Entity |
| :--- | :--- | :--- |
| **Orchestrator** | Manages the lifecycle of a search, from loading `.env` keys to final output. | `PhoneOSINT` [search_phone.py:51]() |
| **Validator** | Normalizes input into E.164 format and performs initial geocoding. | `validate_phone()` [search_phone.py:80]() |
| **Data Engine** | Dispatches 6+ concurrent search tasks using a thread pool. | `analyze_phone()` [search_phone.py:270]() |
| **Reporting** | Generates terminal, JSON, and PDF artifacts. | `display_results()` [search_phone.py:327]() |

For a deep dive into how these features work, see [Features & Capabilities](#1.2).

---

### High-Level Architecture
The system uses a non-blocking architecture to ensure that a slow response from one API (e.g., a complex Google search) does not delay the results from faster sources like the Hudson Rock infostealer check.

**Execution Pipeline Architecture**
```mermaid
sequenceDiagram
    participant U as User
    participant P as PhoneOSINT
    participant V as Validation (phonenumbers)
    participant E as ThreadPoolExecutor
    participant S as Data Sources (6 APIs)
    participant R as Reporting

    U->>P: Run search_phone.py
    P->>P: load_dotenv()
    P->>V: validate_phone(number)
    V-->>P: Normalized E.164 Number
    P->>E: submit() all search tasks
    par Concurrent Execution
        E->>S: search_google()
        E->>S: search_github()
        E->>S: check_numverify()
        E->>S: check_hudsonrock()
        E->>S: search_duckduckgo()
        E->>S: search_reddit()
    end
    S-->>E: Return Data
    E-->>P: Aggregated Results
    P->>R: export_results() & export_pdf()
```
**Sources:** [search_phone.py:270-325](), [search_phone.py:520-530]()

---

### Getting Started Summary
To use SearchPhone, users must provide their own API keys for Numverify, SerpAPI, and GitHub. These are stored in a local `.env` file which the tool loads at runtime [README.md:29-39]().

*   **Requirements:** Python 3.8+ and dependencies listed in `requirements.txt` [README.md:12-14]().
*   **Setup:** Copy `example.env` to `.env` and populate the `NUMVERIFY_KEY`, `SERPAPI_KEY`, and `GITHUB_TOKEN` [README.md:44-72]().

For detailed installation steps and platform-specific instructions, see [Getting Started](#1.1).

---

### Support and Licensing
SearchPhone is released under the **MIT License**, allowing for broad modification and distribution [LICENSE:1-21](). Technical support and community inquiries are directed to `info@hackunderway.com` [README.md:108-109]().

---

