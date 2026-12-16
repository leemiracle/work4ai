<!-- source: DeepWiki mcp.deepwiki.com · repo HackUnderway/SearchPhone · page 2 Architecture & Core Design · fetched 2026-11-19 -->

# Architecture & Core Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [search_phone.py](search_phone.py)

</details>



The `SearchPhone` architecture is built around a centralized orchestration class, `PhoneOSINT`, which manages a four-phase pipeline to collect, validate, and report data associated with a phone number. The system utilizes a concurrent execution model to minimize latency when querying multiple external APIs and web engines.

## The PhoneOSINT Class

The `PhoneOSINT` class [search_phone.py:51-78]() serves as the primary engine of the tool. Upon instantiation, it performs two critical setup tasks:
1.  **Credential Management**: It loads API keys for Numverify, SerpAPI, and GitHub from environment variables into a structured dictionary [search_phone.py:54-58]().
2.  **State Initialization**: It prepares a `results` dictionary to store findings from various sources, including `hudsonrock`, `google`, and `github` [search_phone.py:60-68]().

For a deep dive into the class structure and the full lifecycle of a search, see **[PhoneOSINT Class & Execution Pipeline](#2.1)**.

**Sources:** [search_phone.py:51-78]()

## Execution Pipeline & Concurrency

SearchPhone operates through a strictly ordered four-phase pipeline managed by the `analyze_phone` method [search_phone.py:276-324]().

### 1. Configuration & Validation
Before any network requests are dispatched, the input number is passed to `validate_phone()` [search_phone.py:75-92](). This phase uses the `phonenumbers` library to normalize the input into E.164 and international formats. Even if validation fails, the tool is designed to proceed with a best-effort search.

For details on parsing and normalization, see **[Phone Number Validation](#2.2)**.

### 2. Concurrent Data Acquisition
The core of the tool's performance lies in its use of `concurrent.futures.ThreadPoolExecutor` [search_phone.py:298-307](). SearchPhone dispatches requests to six different data sources simultaneously with a `max_workers=6` configuration.

| Source | Method | Code Entity |
| :--- | :--- | :--- |
| **Carrier Info** | Numverify | `check_numverify` [search_phone.py:94-118]() |
| **Infostealer Intel** | Hudson Rock | `check_hudsonrock` [search_phone.py:120-160]() |
| **Web Search** | Google (SerpAPI) | `search_google` [search_phone.py:162-198]() |
| **Social Search** | Reddit | `search_reddit` [search_phone.py:228-249]() |
| **Code Search** | GitHub | `search_github` [search_phone.py:200-226]() |
| **Alternative Web** | DuckDuckGo | `search_duckduckgo` [search_phone.py:251-274]() |

### 3. Reporting & Persistence
Once the `ThreadPoolExecutor` completes (or hits its timeout), the results are passed to `display_results()` for terminal output [search_phone.py:326-384]() and then persisted to disk via `export_results()` (JSON) and `export_pdf()` [search_phone.py:386-488]().

For details on the threading model and timeout handling, see **[Concurrency & Request Orchestration](#2.3)**.

**Sources:** [search_phone.py:75-92](), [search_phone.py:276-324](), [search_phone.py:298-307]()

## System Architecture Overview

The following diagram illustrates the relationship between the `PhoneOSINT` orchestrator and its subsystems.

### Component Relationship Diagram
```mermaid
graph TD
    subgraph "Execution Controller"
        PO["class PhoneOSINT"]
        AP["analyze_phone()"]
    end

    subgraph "Validation Subsystem"
        VP["validate_phone()"]
        PNL["phonenumbers library"]
    end

    subgraph "Concurrency Layer"
        TPE["ThreadPoolExecutor(max_workers=6)"]
    end

    subgraph "Data Connectors"
        CN["check_numverify()"]
        CHR["check_hudsonrock()"]
        SG["search_google()"]
        SGH["search_github()"]
        SR["search_reddit()"]
        SDG["search_duckduckgo()"]
    end

    PO --> AP
    AP --> VP
    VP --> PNL
    AP --> TPE
    TPE --> CN
    TPE --> CHR
    TPE --> SG
    TPE --> SGH
    TPE --> SR
    TPE --> SDG
```
**Sources:** [search_phone.py:51-78](), [search_phone.py:298-307](), [search_phone.py:276-324]()

## Data Flow: Input to Artifacts

This diagram bridges the natural language concepts of "Searching" and "Reporting" to the specific code entities that handle the data transformation.

### Data Flow Diagram
```mermaid
sequenceDiagram
    participant U as User Input
    participant P as PhoneOSINT.analyze_phone()
    participant V as validate_phone()
    participant T as ThreadPoolExecutor
    participant E as export_results()

    U->>P: raw_number string
    P->>V: parse(number)
    V-->>P: info dict (e164, carrier, country)
    
    rect rgb(240, 240, 240)
    Note over P, T: Concurrency Phase
    P->>T: submit(check_numverify, ...)
    P->>T: submit(search_google, ...)
    P->>T: submit(check_hudsonrock, ...)
    T-->>P: as_completed(future)
    end

    P->>E: self.results dict
    E-->>P: "reports/phone_{num}_{ts}.json"
```
**Sources:** [search_phone.py:276-324](), [search_phone.py:386-407](), [search_phone.py:75-92]()

---

