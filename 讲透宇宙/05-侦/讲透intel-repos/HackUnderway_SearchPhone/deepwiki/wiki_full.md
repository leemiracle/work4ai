# Page: SearchPhone — Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [example.env](example.env)
- [requirements.txt](requirements.txt)

</details>



SearchPhone is a comprehensive OSINT tool designed to aggregate linked information for a specific phone number using multiple external APIs and search engines. This guide provides technical instructions for environment setup, API configuration, and initial execution across supported platforms.

## Prerequisites & Platform Support

SearchPhone is compatible with major security-focused Linux distributions and standard operating systems. It requires **Python 3.8+** [README.md:12]().

### Verified Environments
| Distribution | Verified Version | Status |
| :--- | :--- | :--- |
| **Kali Linux** | 2026.2 | Working |
| **Parrot Security OS** | 6.3 | Working |
| **Windows** | 11 | Working |
| **BackBox** | 9 | Working |
| **Arch Linux** | 2024.12.01 | Working |

*Sources: [README.md:86-93]()*

---

## Installation Workflow

The installation process involves cloning the repository and installing the necessary Python dependencies via `pip`.

### 1. Clone the Repository
```bash
git clone https://github.com/HackUnderway/SearchPhone.git
cd SearchPhone
```
*Sources: [README.md:96-99]()*

### 2. Install Dependencies
The tool relies on several libraries for networking, data parsing, and report generation:
*   `requests`: Handles HTTP communication with OSINT APIs [requirements.txt:1]().
*   `colorama`: Manages terminal coloring [requirements.txt:2]().
*   `python-dotenv`: Loads environment variables from `.env` files [requirements.txt:3]().
*   `phonenumbers`: Google's libphonenumber port for validation [requirements.txt:4]().
*   `fpdf2`: Generates PDF reports [requirements.txt:5]().

```bash
pip install -r requirements.txt
```
*Sources: [README.md:106](), [requirements.txt:1-5]()*

---

## API Key Configuration

SearchPhone requires three specific API keys to function fully. These must be placed in a `.env` file in the project root.

### Required API Services
| Service | Purpose | Free Tier Limit |
| :--- | :--- | :--- |
| **Numverify** | Carrier lookup & line type | 100 requests/month |
| **SerpAPI** | Google Search results | 250 searches/month |
| **GitHub Token** | Code repository search | 5000 requests/hour |

*Sources: [README.md:33-38]()*

### Setup Instructions
1.  **Initialize Environment File**: Copy the template provided in the repository.
    ```bash
    cp example.env .env
    ```
2.  **Edit Credentials**: Open `.env` and replace the placeholders with your actual keys.
    ```env
    NUMVERIFY_KEY=your_numverify_api_key_here
    SERPAPI_KEY=your_serpapi_key_here
    GITHUB_TOKEN=your_github_token_here
    ```
    *Note: The Hudson Rock Infostealer Intelligence check does not require an API key [README.md:38]().*

*Sources: [README.md:44-72](), [example.env:1-4]()*

---

## Data Flow: Initialization and Configuration

The following diagram illustrates how the `PhoneOSINT` class consumes the configuration during the startup phase.

### Configuration Loading Logic
```mermaid
graph TD
    subgraph "Filesystem"
        ENV[".env file"]
        EX_ENV["example.env"]
    end

    subgraph "Code Entity Space"
        START["search_phone.py: main()"]
        LOAD["load_dotenv()"]
        INIT["PhoneOSINT.__init__"]
        DICT["self.api_keys"]
    end

    ENV -.->|"Loaded by"| LOAD
    LOAD --> START
    START -->|"Instantiates"| INIT
    INIT -->|"Populates"| DICT
    DICT -->|"NUMVERIFY_KEY"| NUM["check_numverify()"]
    DICT -->|"SERPAPI_KEY"| SERP["search_google()"]
    DICT -->|"GITHUB_TOKEN"| GH["search_github()"]
```
*Sources: [README.md:40-72](), [example.env:1-4](), [search_phone.py:51-78]()*

---

## Running the Tool

Once configured, execute the tool using the Python interpreter. The tool will prompt for a phone number in the terminal.

```bash
python3 search_phone.py
```

### Execution Sequence
1.  **Validation**: The tool uses `phonenumbers` to verify the format [README.md:19]().
2.  **Parallel Search**: It launches concurrent requests to Google, DuckDuckGo, GitHub, Reddit, Numverify, and Hudson Rock [README.md:26]().
3.  **Reporting**: Results are displayed in the terminal and automatically saved to the `reports/` directory as JSON and PDF files [README.md:25]().

### Repository Hygiene
The project is configured to prevent accidental leakage of sensitive data:
*   `.env` is ignored by git to protect your API keys [ .gitignore:4]().
*   The `reports/` directory is ignored, but the directory structure is maintained via `.gitkeep` [ .gitignore:10-12]().

*Sources: [README.md:94-103](), [ .gitignore:1-20]()*

---

# Page: Features & Capabilities

# Features & Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [search_phone.py](search_phone.py)

</details>



SearchPhone is a comprehensive OSINT tool designed to aggregate and correlate data linked to phone numbers. It utilizes a multi-threaded execution model to query diverse data sources, ranging from official telecommunication records to underground infostealer intelligence and public code repositories.

## System Feature Overview

The following diagram illustrates how the `PhoneOSINT` class orchestrates various features and maps them to specific internal methods and external service integrations.

### Feature to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Phone Validation"]
        B["Carrier Lookup"]
        C["Web Intelligence"]
        D["Threat Intelligence"]
        E["Social & Code Search"]
        F["Reporting"]
    end

    subgraph "Code Entity Space (search_phone.py)"
        A1["validate_phone()"]
        B1["check_numverify()"]
        C1["search_google()"]
        C2["search_duckduckgo()"]
        D1["check_hudsonrock()"]
        E1["search_github()"]
        E2["search_reddit()"]
        F1["export_results()"]
        F2["export_pdf()"]
    end

    A --- A1
    B --- B1
    C --- C1
    C --- C2
    D --- D1
    E --- E1
    E --- E2
    F --- F1
    F --- F2

    subgraph "External Integrations"
        A1 --> G["phonenumbers lib"]
        B1 --> H["Numverify API"]
        C1 --> I["SerpAPI (Google)"]
        D1 --> J["Hudson Rock API"]
        E1 --> K["GitHub API"]
    end
```
**Sources:** [search_phone.py:51-68](), [search_phone.py:75-92](), [search_phone.py:94-118](), [search_phone.py:120-160](), [search_phone.py:162-198](), [search_phone.py:218-245](), [search_phone.py:247-270](), [search_phone.py:272-297]().

---

## 📱 Phone Number Validation & Formatting
The tool uses the `phonenumbers` library (a Python port of Google's libphonenumber) to ensure input integrity before initiating external queries.

*   **Normalization:** Converts input into E.164 format (e.g., `+51999888777`) for consistent API querying.
*   **Geocoding:** Resolves the geographic region associated with the number prefix.
*   **Timezone Resolution:** Identifies the timezones relevant to the number's origin.

| Data Point | Implementation Detail |
| :--- | :--- |
| **Validation** | `phonenumbers.is_valid_number()` |
| **Formatting** | `phonenumbers.format_number()` (International, National, E.164) |
| **Location** | `geocoder.description_for_number()` |
| **Carrier** | `carrier.name_for_number()` |

**Sources:** [search_phone.py:12-13](), [search_phone.py:75-90]().

---

## 🛡️ Infostealer Intelligence (Hudson Rock)
One of the most critical features is the integration with the **Hudson Rock Cavalier API**. This feature checks if the target phone number has appeared in logs exfiltrated by infostealer malware (e.g., RedLine, Raccoon, Vidar).

*   **Endpoint:** `cavalier.hudsonrock.com/api/json/v2/osint-tools/search-by-username` [search_phone.py:131]().
*   **Data Returned:**
    *   `stealers`: Specific malware family names.
    *   `total_corporate_services`: Number of corporate logins compromised.
    *   `total_user_services`: Number of consumer/social logins compromised.
*   **Technical Implementation:** The `check_hudsonrock()` method cleans the number, ensuring it starts with a `+` prefix before sending the GET request [search_phone.py:127-132]().

**Sources:** [search_phone.py:120-151](), [README.md:24]().

---

## 🔍 Multi-Engine Web & Social Search
SearchPhone performs broad web intelligence gathering to find where the number is indexed publicly.

### Google Search (via SerpAPI)
The `search_google()` method constructs a complex Boolean OR query to maximize hit rates across different formatting styles:
`"phone_number" OR "e164_number" OR "clean_number"` [search_phone.py:174]().

### Reddit Social Search
The `search_reddit()` method queries `reddit.com/r/all/search.json`. It captures:
*   Post titles and URLs.
*   Subreddit names.
*   Snippet content containing the number [search_phone.py:285-295]().

### GitHub Code Search
The `search_github()` method utilizes the GitHub REST API `search/code` endpoint. This is specifically designed to find numbers accidentally committed to public repositories (e.g., in configuration files or source code) [search_phone.py:247-270]().

**Sources:** [search_phone.py:162-182](), [search_phone.py:247-270](), [search_phone.py:272-297]().

---

## 📊 Carrier & Location Data (Numverify)
For verified telecommunication data, the tool uses the **Numverify API**.
*   **Method:** `check_numverify()` [search_phone.py:94]().
*   **Capabilities:** Returns the `line_type` (mobile vs. landline) and the current `carrier` name, which is often more accurate than local library lookups as it queries real-time telco databases [search_phone.py:110-115]().

**Sources:** [search_phone.py:94-118](), [README.md:35]().

---

## 🚀 Parallel Processing Engine
To minimize latency caused by multiple network requests, SearchPhone uses a `ThreadPoolExecutor` within the `analyze_phone()` method.

### Concurrency Data Flow
```mermaid
sequenceDiagram
    participant P as analyze_phone()
    participant E as ThreadPoolExecutor
    participant S as Data Sources (Google, GitHub, Reddit, etc.)

    P->>E: submit(check_numverify)
    P->>E: submit(check_hudsonrock)
    P->>E: submit(search_google)
    P->>E: submit(search_github)
    P->>E: submit(search_reddit)
    P->>E: submit(search_duckduckgo)
    
    Note over E,S: Parallel Execution (max_workers=6)
    
    S-->>E: results
    E-->>P: as_completed() with 25s timeout
```
**Sources:** [search_phone.py:327-350]().

---

## 📄 Automated Report Generation
SearchPhone automatically persists findings in two formats inside the `reports/` directory [search_phone.py:69-73]().

1.  **JSON Export:** The `export_results()` method saves the raw dictionary structure, including metadata like timestamps and the target phone number, for programmatic consumption [search_phone.py:377-393]().
2.  **PDF Generation:** The `export_pdf()` method uses the `fpdf2` library to create a human-readable document. It includes a `clean_text()` helper to strip non-Latin characters (like emojis) that would otherwise cause encoding errors in the standard PDF fonts [search_phone.py:395-465]().

**Sources:** [search_phone.py:377-393](), [search_phone.py:395-465](), [search_phone.py:467-474]().

---

# Page: Architecture & Core Design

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

# Page: PhoneOSINT Class & Execution Pipeline

# PhoneOSINT Class & Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [search_phone.py](search_phone.py)

</details>



The `PhoneOSINT` class serves as the central engine for the SearchPhone tool. It is responsible for initializing the runtime environment, managing API credentials, validating target phone numbers, and orchestrating a multi-threaded execution pipeline to gather intelligence from disparate data sources.

## 1. Class Initialization and Setup

The class initialization sets up the necessary infrastructure for the OSINT investigation. It aggregates API keys from environment variables and prepares a standardized results dictionary to store data from the various search phases.

### Implementation Details
- **Credential Management**: API keys for `numverify`, `serpapi`, and `github` are loaded into the `self.api_keys` dictionary [search_phone.py:54-58]().
- **Result Storage**: A structured `self.results` dictionary is initialized to house data from six distinct sources: `phone_info`, `numverify`, `hudsonrock`, `google`, `github`, `reddit`, and `duckduckgo` [search_phone.py:60-68]().
- **Environment Preparation**: The constructor ensures a `reports/` directory exists on the local filesystem to store future artifacts [search_phone.py:71-73]().

**Sources:** [search_phone.py:51-78]()

---

## 2. Execution Pipeline Overview

The tool follows a rigid four-phase pipeline managed by the `analyze_phone()` method. This orchestrator ensures that data is processed in a logical sequence, from initial input validation to final report generation.

### Execution Flow Diagram
This diagram maps the logical phases of the OSINT process to the specific internal methods of the `PhoneOSINT` class.

```mermaid
graph TD
    subgraph "Phase 1: Configuration & Initialization"
        A["__init__()"] --> B["Load API Keys"]
        B --> C["Create reports/ Dir"]
    end

    subgraph "Phase 2: Validation"
        D["validate_phone()"] --> E{"Is Valid?"}
        E -- "No" --> F["Abort/Return None"]
        E -- "Yes" --> G["Store Metadata"]
    end

    subgraph "Phase 3: Concurrent Acquisition"
        G --> H["ThreadPoolExecutor (max_workers=6)"]
        H --> I1["check_numverify()"]
        H --> I2["check_hudsonrock()"]
        H --> I3["search_google()"]
        H --> I4["search_github()"]
        H --> I5["search_reddit()"]
        H --> I6["search_duckduckgo()"]
    end

    subgraph "Phase 4: Reporting"
        I1 & I2 & I3 & I4 & I5 & I6 --> J["display_results()"]
        J --> K["export_results() (JSON)"]
        K --> L["export_pdf()"]
    end

    style H stroke-width:4px
```
**Sources:** [search_phone.py:52-73](), [search_phone.py:270-335]()

---

## 3. Concurrency Model

SearchPhone utilizes a concurrent execution model to minimize the latency caused by multiple external network requests. The `analyze_phone()` method implements a `ThreadPoolExecutor` to handle data acquisition.

### Concurrency Specifications
| Component | Specification | Code Reference |
| :--- | :--- | :--- |
| **Executor** | `concurrent.futures.ThreadPoolExecutor` | [search_phone.py:289]() |
| **Worker Count** | `max_workers=6` | [search_phone.py:289]() |
| **Iteration** | `as_completed(future_to_source)` | [search_phone.py:301]() |
| **Timeout** | 25 seconds (global cap) | [search_phone.py:301]() |

### Data Acquisition Mapping
The following diagram bridges the "Data Source" concept to the specific internal "Future" objects used in the code.

```mermaid
graph LR
    subgraph "ThreadPoolExecutor Space"
        W1["Future: 'numverify'"]
        W2["Future: 'hudsonrock'"]
        W3["Future: 'google'"]
        W4["Future: 'github'"]
        W5["Future: 'reddit'"]
        W6["Future: 'duckduckgo'"]
    end

    subgraph "Code Entity Space"
        W1 --- F1["check_numverify()"]
        W2 --- F2["check_hudsonrock()"]
        W3 --- F3["search_google()"]
        W4 --- F4["search_github()"]
        W5 --- F5["search_reddit()"]
        W6 --- F6["search_duckduckgo()"]
    end

    F1 & F2 & F3 & F4 & F5 & F6 --> R["self.results Dictionary"]
```
**Sources:** [search_phone.py:289-308]()

---

## 4. Pipeline Phases

### Phase 1: Validation & Normalization
Before any external requests are dispatched, the tool uses `validate_phone()` to parse the input via the `phonenumbers` library [search_phone.py:75-92](). This phase extracts the E.164 format, which is used as the primary key for subsequent searches.

### Phase 2: Concurrent Search
The tool maps specific search functions to a dictionary of "futures" [search_phone.py:290-297]().
- **Carrier/API Search**: `check_numverify` and `check_hudsonrock`.
- **Engine Search**: `search_google`, `search_github`, `search_reddit`, and `search_duckduckgo`.

### Phase 3: Result Consolidation
As each thread completes, the `analyze_phone()` method captures the return value and updates the `self.results` object [search_phone.py:302-308](). If a source fails or times out, the error is caught locally within the search function to prevent the entire pipeline from crashing [search_phone.py:116-117](), [search_phone.py:158-160]().

### Phase 4: Output & Persistence
The final stage triggers the visualization and storage methods:
1. **Terminal Output**: `display_results()` prints color-coded findings [search_phone.py:314]().
2. **JSON Export**: `export_results()` saves the raw data to the `reports/` folder [search_phone.py:317]().
3. **PDF Export**: If `fpdf2` is installed, `export_pdf()` generates a formatted document [search_phone.py:321]().

**Sources:** [search_phone.py:75-92](), [search_phone.py:289-321](), [search_phone.py:337-438]()

---

# Page: Phone Number Validation

# Phone Number Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [search_phone.py](search_phone.py)

</details>



The `validate_phone()` method serves as the initial gateway for all OSINT operations within the `PhoneOSINT` class. It utilizes the Google-derived `phonenumbers` library to parse, normalize, and extract geographic and carrier metadata from raw input strings. This validation layer is designed to be non-blocking; while it attempts to standardize numbers into the E.164 format for subsequent API queries, the system is architected to allow execution to continue even if local validation results are incomplete.

## Validation Logic and Data Flow

Validation begins by parsing the raw input string using a provided region code (defaulting to 'PE' for Peru). The system then extracts multiple formatting styles and metadata fields to populate the `phone_info` dictionary.

### Data Mapping and Formatting
The method transforms the input into three primary formats and three metadata attributes:

| Data Point | Implementation Detail | Purpose |
| :--- | :--- | :--- |
| **E.164** | `phonenumbers.PhoneNumberFormat.E164` | Primary key for API queries (e.g., Hudson Rock, Numverify). |
| **International** | `phonenumbers.PhoneNumberFormat.INTERNATIONAL` | Human-readable display with country code. |
| **National** | `phonenumbers.PhoneNumberFormat.NATIONAL` | Regional formatting for local identification. |
| **Country** | `geocoder.description_for_number` | Geographic resolution of the number's origin. |
| **Carrier** | `carrier.name_for_number` | Identification of the original Service Provider. |
| **Timezone** | `timezone.time_zones_for_number` | Resolution of the target's likely local time offset. |

**Sources:** [search_phone.py:75-92](), [search_phone.py:82-89]()

### Validation Pipeline Diagram
The following diagram illustrates how the `PhoneOSINT.validate_phone()` method bridges raw user input into structured data entities used by the rest of the system.

**Validation Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw Input String (e.g. '+51 987...')"]
        Region["Region Code (e.g. 'PE')"]
    end

    subgraph "Code Entity Space: PhoneOSINT.validate_phone()"
        P["phonenumbers.parse()"]
        V{"phonenumbers.is_valid_number()"}
        F["phonenumbers.format_number()"]
        G["geocoder.description_for_number()"]
        C["carrier.name_for_number()"]
        T["timezone.time_zones_for_number()"]
    end

    Input --> P
    Region --> P
    P --> V
    V -- "Valid" --> F
    V -- "Valid" --> G
    V -- "Valid" --> C
    V -- "Valid" --> T
    
    F --> Info["info Dictionary (e164, national, international)"]
    G --> Info
    C --> Info
    T --> Info
    
    V -- "Invalid" --> Null["Return None"]
```
**Sources:** [search_phone.py:75-92]()

## Implementation Details

### Parsing and Error Handling
The `validate_phone()` method is wrapped in a `try-except` block to ensure that malformed strings do not crash the execution pipeline. If `phonenumbers.is_valid_number()` returns `False`, the method returns `None`, which signals the `analyze_phone()` orchestrator to handle the number as a "non-standard" entry.

**Sources:** [search_phone.py:77-80](), [search_phone.py:91-92]()

### Normalization for Downstream APIs
Normalization is critical for the success of subsequent search phases. The E.164 format generated here is specifically used to construct queries for:
*   **Numverify:** Uses the normalized number and region code [search_phone.py:101-105]().
*   **Hudson Rock:** Uses a cleaned version of the E.164 string (stripping '+' and spaces) [search_phone.py:126-129]().
*   **Google Search:** Uses the E.164 format as part of a multi-format `OR` query to maximize hit rates [search_phone.py:170-174]().

### Metadata Resolution
The system leverages specific sub-modules of the `phonenumbers` library to enrich the initial report:
*   **Geocoding:** Resolves the `country` name in English ('en') [search_phone.py:86]().
*   **Carrier Lookup:** Identifies the telco provider in English ('en') [search_phone.py:87]().
*   **Timezone:** Returns a list of possible timezones associated with the number prefix [search_phone.py:88]().

**Sources:** [search_phone.py:12-13](), [search_phone.py:86-88]()

## Component Relationship
The validation layer acts as the primary data provider for the `results['phone_info']` object, which is later consumed by both the terminal display and the PDF reporting engine.

**Data Association Diagram**
```mermaid
classDiagram
    class PhoneOSINT {
        +api_keys: dict
        +results: dict
        +validate_phone(number, region)
    }
    class phonenumbers {
        <<Library>>
        +parse()
        +is_valid_number()
        +format_number()
    }
    class ResultStore {
        +phone_info: dict
        +numverify: dict
        +hudsonrock: dict
    }

    PhoneOSINT --> phonenumbers : uses for parsing
    PhoneOSINT --> ResultStore : populates results['phone_info']
    ResultStore ..> "display_results()" : formatted output
    ResultStore ..> "export_pdf()" : sanitized report data
```
**Sources:** [search_phone.py:51-68](), [search_phone.py:75-90](), [search_phone.py:383-390]()

---

# Page: Concurrency & Request Orchestration

# Concurrency & Request Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [search_phone.py](search_phone.py)

</details>



The `SearchPhone` tool is designed for high-performance Open Source Intelligence (OSINT) gathering by utilizing parallel execution for its data acquisition phase. Instead of querying external APIs sequentially, which would result in a total latency equal to the sum of all response times, the system dispatches all queries simultaneously using a thread pool. This ensures that the total execution time is bounded by the slowest individual request rather than the cumulative total.

### Concurrency Implementation

The orchestration is managed within the `analyze_phone()` method of the `PhoneOSINT` class [search_phone.py:277-340](). It utilizes the `concurrent.futures.ThreadPoolExecutor` to manage a pool of worker threads.

#### The Executor Configuration
The tool initializes the executor with `max_workers=6` [search_phone.py:302](). This specific number corresponds to the six primary external data acquisition methods defined in the class:
1. `check_numverify`
2. `check_hudsonrock`
3. `search_google`
4. `search_github`
5. `search_reddit`
6. `search_duckduckgo`

#### Dispatch and Mapping
A dictionary named `future_to_url` is used to map `Future` objects to their respective source names [search_phone.py:303-310](). This mapping allows the orchestrator to identify which source has returned data as threads complete their tasks.

| Source Name | Method Called | File Reference |
| :--- | :--- | :--- |
| `numverify` | `self.check_numverify` | [search_phone.py:304]() |
| `hudsonrock` | `self.check_hudsonrock` | [search_phone.py:305]() |
| `google` | `self.search_google` | [search_phone.py:306]() |
| `github` | `self.search_github` | [search_phone.py:307]() |
| `reddit` | `self.search_reddit` | [search_phone.py:308]() |
| `duckduckgo` | `self.search_duckduckgo` | [search_phone.py:309]() |

**Sources:** [search_phone.py:302-310]()

### Request Orchestration Flow

The following diagram illustrates how the `analyze_phone` method orchestrates the transition from input validation to parallel data fetching and final reporting.

**Diagram: Request Orchestration Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Input (Phone Number)"]
        Parallel["Simultaneous Queries"]
        Results["Final Report"]
    end

    subgraph "Code Entity Space"
        A["analyze_phone()"]
        V["validate_phone()"]
        E["ThreadPoolExecutor(max_workers=6)"]
        F1["check_numverify()"]
        F2["check_hudsonrock()"]
        F3["search_google()"]
        F4["search_github()"]
        F5["search_reddit()"]
        F6["search_duckduckgo()"]
        AC["as_completed()"]
        D["display_results()"]
    end

    Input --> A
    A --> V
    V -- "Valid Info" --> E
    E --> F1
    E --> F2
    E --> F3
    E --> F4
    E --> F5
    E --> F6
    F1 & F2 & F3 & F4 & F5 & F6 --> AC
    AC --> D
    D --> Results
```
**Sources:** [search_phone.py:277-340](), [search_phone.py:302-322]()

### Response Handling & Timeouts

The system uses `concurrent.futures.as_completed()` to iterate over the `Future` objects as they finish [search_phone.py:313](). This allows the UI to remain responsive or process results immediately as they arrive.

#### The 25-Second Timeout
To prevent the tool from hanging indefinitely due to a stalled network connection or a slow API provider, the `as_completed` iterator is wrapped with a 25-second timeout [search_phone.py:313](). If a source does not return within this window, a `TimeoutError` is caught, and the tool proceeds with whatever data it has collected [search_phone.py:323-324]().

#### Per-Source Error Handling
Each worker thread is wrapped in a `try-except` block within the `as_completed` loop [search_phone.py:314-322](). If a specific API call fails (e.g., due to an invalid API key or network error), the exception is caught, and the error is printed to the terminal without crashing the entire orchestration process. The `self.results` dictionary for that specific source remains empty or `None`, and the tool continues to process the remaining futures.

**Sources:** [search_phone.py:313-325]()

### Data Flow & State Management

The `PhoneOSINT` class maintains an internal state in `self.results` [search_phone.py:60-68](). As each thread completes, the orchestrator updates this dictionary.

**Diagram: Data Convergence**
```mermaid
sequenceDiagram
    participant P as analyze_phone()
    participant T as ThreadPoolExecutor
    participant S as External APIs
    participant R as self.results

    P->>T: submit(search_functions)
    activate T
    T->>S: HTTP GET / API Calls
    S-->>T: JSON Responses
    T-->>P: yield Future (as_completed)
    deactivate T
    P->>R: Update self.results[source]
    Note over P,R: Loop until all 6 done or 25s timeout
```

| Feature | Implementation Detail | Reference |
| :--- | :--- | :--- |
| **Concurrency Primitive** | `ThreadPoolExecutor` | [search_phone.py:302]() |
| **Worker Count** | `max_workers=6` | [search_phone.py:302]() |
| **Timeout Guard** | `25 seconds` | [search_phone.py:313]() |
| **Iteration Method** | `as_completed(future_to_url)` | [search_phone.py:313]() |
| **State Storage** | `self.results` dictionary | [search_phone.py:60-68]() |

**Sources:** [search_phone.py:60-68](), [search_phone.py:302-325]()

---

# Page: Data Sources & API Integrations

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

# Page: Carrier & Validation APIs

# Carrier & Validation APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example.env](example.env)
- [requirements.txt](requirements.txt)
- [search_phone.py](search_phone.py)

</details>



This section details the two-stage validation and carrier identification process used by SearchPhone. The system combines local parsing via the Google-derived `phonenumbers` library with remote telco-level validation via the Numverify API to ensure data accuracy and provide detailed subscriber metadata.

## Overview of Validation Workflow

The validation process occurs in the early phases of the `PhoneOSINT` execution pipeline. It serves to normalize raw user input into the E.164 standard, which is then used as the primary identifier for all subsequent OSINT data acquisition modules (e.g., Google, GitHub, Hudson Rock).

### Data Flow Diagram: Validation & Carrier Lookup

The following diagram illustrates how the `PhoneOSINT` class coordinates between local library calls and external API requests.

**Validation Logic Flow**
```mermaid
graph TD
    subgraph "Local Validation (phonenumbers)"
        A["Input: number, region"] --> B["phonenumbers.parse()"]
        B --> C{"phonenumbers.is_valid_number()"}
        C -- "False" --> D["Return None"]
        C -- "True" --> E["Extract: E.164, Country, Carrier, Timezone"]
    end

    subgraph "Remote Validation (Numverify)"
        E --> F["check_numverify()"]
        F --> G{"API Key Present?"}
        G -- "No" --> H["Return Local Info Only"]
        G -- "Yes" --> I["GET apilayer.net/api/validate"]
        I --> J{"data.get('valid')"}
        J -- "True" --> K["Merge: location, line_type, carrier"]
    end
    
    K --> L["Final Results Object"]
    H --> L
```
**Sources:** [search_phone.py:75-92](), [search_phone.py:94-118]()

---

## 1. Local Parsing: phonenumbers Library

SearchPhone utilizes the `phonenumbers` Python library (a port of Google's libphonenumber) to perform initial normalization and metadata extraction without incurring API costs or network latency.

### Implementation Details
The `validate_phone()` method in the `PhoneOSINT` class handles the initial processing.

*   **Parsing:** It takes a raw string and a region code (defaulting to 'pe') and attempts to parse it using `phonenumbers.parse()` [search_phone.py:78]().
*   **Normalization:** If valid, the number is converted to several formats, most importantly **E.164** (e.g., +51999888777), which is used for API queries [search_phone.py:85]().
*   **Geocoding & Carrier:** The tool uses `geocoder.description_for_number()` for the country name and `carrier.name_for_number()` for the initial telco identification [search_phone.py:86-87]().

### Extracted Metadata Fields
| Field | Source Function | Description |
| :--- | :--- | :--- |
| `international` | `format_number()` | Formatted with spaces and country code. |
| `e164` | `format_number()` | Strict format used for database lookups. |
| `country` | `geocoder.description_for_number()` | Geographical region name (English). |
| `carrier` | `carrier.name_for_number()` | Known telco provider for the prefix. |
| `timezone` | `timezone.time_zones_for_number()` | List of applicable IANA time zones. |

**Sources:** [search_phone.py:75-90](), [requirements.txt:4-4]()

---

## 2. Remote Validation: Numverify API

For telco-level accuracy, SearchPhone integrates the **Numverify API** (via `apilayer.net`). This step provides "Line Type" detection (Landline vs. Mobile) and precise location data that local libraries may lack.

### API Integration Configuration
The integration requires an API key defined in the environment variables.

*   **Endpoint:** `https://apilayer.net/api/validate` [search_phone.py:100]()
*   **Authentication:** Passed via the `access_key` parameter from `self.api_keys['numverify']` [search_phone.py:102]()
*   **Rate Limits:** The free tier typically allows **100 requests per month**.
*   **Timeout:** The request is capped at 10 seconds to prevent pipeline stalls [search_phone.py:106]().

### Data Structure Mapping
The `check_numverify()` method maps the JSON response to the internal `results` dictionary.

| Code Entity (Numverify JSON) | SearchPhone Result Field | Example Value |
| :--- | :--- | :--- |
| `data.get('country_name')` | `country` | "Peru" |
| `data.get('location')` | `location` | "Lima" |
| `data.get('carrier')` | `carrier` | "Telefonica del Peru S.A.A." |
| `data.get('line_type')` | `line_type` | "mobile" |

**Sources:** [search_phone.py:94-118](), [example.env:2-2]()

---

## Entity Relationship: Validation Logic

This diagram bridges the relationship between the `PhoneOSINT` class members and the external validation entities.

**Validation Entity Map**
```mermaid
classDiagram
    class PhoneOSINT {
        +dict api_keys
        +dict results
        +validate_phone(number, region)
        +check_numverify(phone_number, region)
    }

    class phonenumbers_lib {
        <<Library>>
        +parse()
        +is_valid_number()
        +format_number()
    }

    class Numverify_API {
        <<Service>>
        +GET /validate
        +access_key
    }

    PhoneOSINT --> phonenumbers_lib : "Uses for local E.164 formatting"
    PhoneOSINT --> Numverify_API : "Calls check_numverify() via requests"
    Numverify_API ..> PhoneOSINT : "Returns line_type & location"
```

**Sources:** [search_phone.py:51-68](), [search_phone.py:75-118]()

---

# Page: Web Search Integrations

# Web Search Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example.env](example.env)
- [search_phone.py](search_phone.py)

</details>



The **Web Search Integrations** component of SearchPhone enables the tool to scan the public web and social platforms for mentions of a target phone number. By leveraging three distinct search providers—**Google (via SerpAPI)**, **DuckDuckGo**, and **Reddit**—the system can identify potential social media profiles, leaked documents, or forum discussions associated with the number.

A core feature of these integrations is the **Query Permutation Strategy** used in the Google search module, which ensures that numbers are found regardless of whether they were indexed in E.164, national, or compressed formats [search_phone.py:168-174]().

### Search Integration Architecture

The following diagram illustrates the flow from the `PhoneOSINT` orchestrator to the specific web search methods and their respective external API endpoints.

**Figure 1: Web Search Data Flow**
```mermaid
graph TD
    subgraph "PhoneOSINT Class"
        A["analyze_phone()"] --> B["ThreadPoolExecutor"]
        B --> C["search_google()"]
        B --> D["search_duckduckgo()"]
        B --> E["search_reddit()"]
    end

    subgraph "External API Space"
        C -- "HTTPS GET /search" --> API1["SerpAPI (Google)"]
        D -- "HTTPS GET /" --> API2["DuckDuckGo API"]
        E -- "HTTPS GET /r/all/search.json" --> API3["Reddit JSON API"]
    end

    API1 -- "JSON Results" --> C
    API2 -- "JSON Results" --> D
    API3 -- "JSON Results" --> E

    C -- "Append to self.results['google']" --> F["Results Aggregator"]
    D -- "Append to self.results['duckduckgo']" --> F
    E -- "Append to self.results['reddit']" --> F
```
**Sources:** [search_phone.py:51-68](), [search_phone.py:348-356](), [search_phone.py:162-237]()

---

### 1. Google Search via SerpAPI

The `search_google()` method utilizes the **SerpAPI** service to retrieve Google search results programmatically. This integration is designed for global reach, explicitly setting the language to English (`hl: 'en'`) to bypass regional restrictions [search_phone.py:181-182]().

#### Query Permutation Strategy
Phone numbers are often stored in inconsistent formats (e.g., `+1 555 123 4567` vs `15551234567`). To maximize hits, `search_google()` constructs a multi-format **OR** query [search_phone.py:168-174]():

1.  **Input Format:** The number as provided by the user.
2.  **E.164 Format:** The number prefixed with `+` and stripped of spaces.
3.  **Clean Format:** The number stripped of `+`, spaces, and hyphens.
4.  **Compressed Format:** The number with all internal spaces removed.

| Parameter | Value / Source | Description |
| :--- | :--- | :--- |
| **Endpoint** | `https://serpapi.com/search` | SerpAPI Google Search endpoint [search_phone.py:176]() |
| **API Key** | `SERPAPI_KEY` | Loaded from `.env` [search_phone.py:56](), [example.env:3]() |
| **Result Limit** | 20 | Fetches the top 20 organic results [search_phone.py:180]() |
| **Data Extracted** | Title, Link, Snippet | Parsed from `organic_results` [search_phone.py:189-193]() |

**Sources:** [search_phone.py:162-200](), [example.env:3]()

---

### 2. DuckDuckGo Integration

The `search_duckduckgo()` method provides a privacy-focused alternative to Google. Unlike the Google integration, this method does not require an API key and interacts directly with the DuckDuckGo API [search_phone.py:221-237]().

*   **Implementation:** It performs a `GET` request to `https://api.duckduckgo.com/` using the `q` parameter for the phone number and requesting `json` format [search_phone.py:225-230]().
*   **Result Handling:** It specifically looks for the `AbstractText` and `AbstractURL` fields. If an abstract is found, it is added to the `duckduckgo` results list [search_phone.py:233-237]().

**Sources:** [search_phone.py:221-237]()

---

### 3. Reddit Social Search

The `search_reddit()` method scans the Reddit platform for the target phone number. This is particularly useful for identifying numbers associated with spam, marketplace listings, or public discussions [search_phone.py:202-219]().

*   **Endpoint:** It queries `https://www.reddit.com/r/all/search.json` [search_phone.py:206]().
*   **User-Agent Requirement:** To avoid being blocked by Reddit's rate limiters, the function identifies itself with a custom `User-Agent: SearchPhone/1.0` header [search_phone.py:207]().
*   **Data Mapping:** The method iterates through the `data['children']` array, extracting the post `title`, `permalink` (prepended with the Reddit base URL), and the `selftext` (post body) [search_phone.py:212-218]().

**Sources:** [search_phone.py:202-219]()

---

### Code Entity Mapping

The following diagram maps the logical search concepts to the specific code entities within `search_phone.py`.

**Figure 2: Search Entity Mapping**
```mermaid
classDiagram
    class PhoneOSINT {
        +dict api_keys
        +dict results
        +search_google(phone_number)
        +search_reddit(phone_number)
        +search_duckduckgo(phone_number)
    }

    class SearchLogic {
        <<Logic>>
        +quote_plus(query)
        +requests.get(url, params)
        +Permutation: "num" OR "+num" OR "clean"
    }

    PhoneOSINT ..> SearchLogic : Uses
    SearchLogic ..> SerpAPI : "serpapi.com"
    SearchLogic ..> RedditAPI : "reddit.com/r/all/search.json"
    SearchLogic ..> DuckDuckGoAPI : "api.duckduckgo.com"
```
**Sources:** [search_phone.py:15](), [search_phone.py:51-68](), [search_phone.py:162-237]()

---

# Page: GitHub Code Search

# GitHub Code Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example.env](example.env)
- [search_phone.py](search_phone.py)

</details>



The `search_github()` method provides SearchPhone with the capability to identify phone number leaks, exposures, or associations within public code repositories. By leveraging the GitHub REST API v3, the tool can locate specific phone number strings inside source code, configuration files, and documentation hosted on GitHub.

### Implementation Details

The GitHub search functionality is encapsulated within the `PhoneOSINT` class. It utilizes the `api.github.com/search/code` endpoint to perform string-based lookups. Unlike general web searches, this integration focuses on technical artifacts where phone numbers might be hardcoded or included in metadata.

#### Authentication and Headers
Access to the GitHub API requires a personal access token, configured via the `GITHUB_TOKEN` environment variable [[search_phone.py:57-57](), [example.env:4-4]()]. This token is passed in the request headers using the `Authorization` field with the `Bearer` prefix [[search_phone.py:226-229]()]. The `Accept` header is set to `application/vnd.github.v3+json` to ensure compatibility with the REST API v3 [[search_phone.py:227-227]()].

#### Search Logic
The method performs the following steps:
1.  **Query Construction**: The phone number is cleaned of spaces and symbols to create a raw string for searching [[search_phone.py:223-223]()].
2.  **Request Dispatch**: A `GET` request is sent to the search endpoint with the `q` parameter containing the phone number [[search_phone.py:230-230]()].
3.  **Result Parsing**: The API returns an `items` array. The tool iterates through these items to extract repository information and file locations [[search_phone.py:234-242]()].

**Sources:** [search_phone.py:217-250](), [search_phone.py:51-58]()

### GitHub Search Data Flow

The following diagram illustrates the transition from the `PhoneOSINT` class environment to the external GitHub API and back into the `results` data structure.

**GitHub API Interaction Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        Input["Phone Number String"]
    end

    subgraph "Code Entity Space (search_phone.py)"
        OSINT["PhoneOSINT Class"]
        Method["search_github(phone_number)"]
        Token["self.api_keys['github']"]
        Clean["clean_number (String Processing)"]
        Results["self.results['github']"]
    end

    subgraph "External API (GitHub)"
        Endpoint["api.github.com/search/code"]
        REST["REST API v3"]
    end

    Input --> Method
    Method --> Clean
    Clean --> Token
    Token --> Endpoint
    Endpoint --> REST
    REST -- "JSON Response (items)" --> Method
    Method --> Results
```
**Sources:** [search_phone.py:57-58](), [search_phone.py:217-250]()

### Data Structure & Mapping

The `search_github()` method transforms the raw GitHub API response into a simplified list of dictionaries for the reporting engine.

| Field in `self.results['github']` | GitHub API Source Field | Description |
| :--- | :--- | :--- |
| `repo` | `repository['full_name']` | The owner and name of the repository (e.g., `user/repo`). |
| `path` | `path` | The specific file path within the repository where the match was found. |
| `url` | `html_url` | The direct web link to the file on GitHub. |
| `language` | `repository['language']` | The primary programming language of the repository. |

**Sources:** [search_phone.py:237-242]()

### Technical Constraints & Rate Limits

The integration is subject to GitHub's standard API rate limits for authenticated requests.

*   **Authentication**: If `GITHUB_TOKEN` is missing from the `.env` file, the method returns an empty list immediately [[search_phone.py:219-220]()].
*   **Rate Limit**: Authenticated users can typically perform up to 5,000 requests per hour. However, the **Code Search API** has a separate, more restrictive limit (often 30 requests per minute for authenticated users) which users should be aware of when running bulk OSINT tasks.
*   **Timeout**: The request is configured with a 15-second timeout to prevent the `ThreadPoolExecutor` from hanging on slow network responses [[search_phone.py:230-230]()].

**Sources:** [search_phone.py:219-230](), [search_phone.py:57-58]()

### Execution Context

The `search_github()` method is executed concurrently alongside other search engines within the `analyze_phone()` method using a `ThreadPoolExecutor` [[search_phone.py:348-356]()].

**Concurrent Execution Architecture**
```mermaid
sequenceDiagram
    participant A as analyze_phone()
    participant T as ThreadPoolExecutor
    participant G as search_github()
    participant API as api.github.com

    A->>T: submit(search_github, phone)
    T->>G: Execute in Worker Thread
    G->>API: GET /search/code (Header: GITHUB_TOKEN)
    API-->>G: 200 OK (JSON Data)
    G-->>T: Return List[Dict]
    T-->>A: as_completed() result
    A->>A: Update self.results['github']
```
**Sources:** [search_phone.py:340-360](), [search_phone.py:217-250]()

---

# Page: Infostealer Intelligence (Hudson Rock)

# Infostealer Intelligence (Hudson Rock)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [search_phone.py](search_phone.py)

</details>



The **Infostealer Intelligence** module provides critical security insights by determining if a target phone number is associated with devices compromised by infostealer malware. This integration leverages the **Hudson Rock Cavalier API**, a high-fidelity cybercrime intelligence source that tracks data exfiltrated by malware families like RedLine, Raccoon, and Vidar.

## Implementation Overview

The integration is implemented within the `PhoneOSINT` class via the `check_hudsonrock()` method. Unlike other data sources in SearchPhone, this integration does not require an API key, as it utilizes Hudson Rock's public OSINT endpoint.

### Technical Specifications
*   **Endpoint:** `https://cavalier.hudsonrock.com/api/json/v2/osint-tools/search-by-username`
*   **Method:** `GET`
*   **Authentication:** None (No API key required)
*   **Protocol:** HTTPS
*   **Timeout:** 10 seconds

Sources: [search_phone.py:120-134](), [README.md:38-38]()

---

## Data Flow & Normalization

The `check_hudsonrock()` method performs internal normalization to ensure the phone number matches the expected format of the Cavalier API, which typically expects the E.164 format (including the `+` prefix).

### Processing Logic
1.  **Sanitization:** The method removes spaces and existing `+` signs to create a `clean_number`.
2.  **Formatting:** It prepends a `+` to the cleaned string to create `formatted_number`.
3.  **Request:** The formatted number is passed as the `username` parameter in the query string.
4.  **Parsing:** The tool evaluates the `stealers` array in the JSON response to determine compromise status.

### Code-to-System Mapping
The following diagram illustrates how the `PhoneOSINT` class interacts with the Hudson Rock infrastructure.

**Figure 1: Hudson Rock Intelligence Request Flow**
```mermaid
graph TD
    subgraph "SearchPhone Core"
        A["PhoneOSINT.analyze_phone()"] -->|Calls| B["check_hudsonrock(phone_number)"]
        B --> C{"Normalization"}
        C -->|Strip '+' and ' '| D["clean_number"]
        D -->|Prepend '+'| E["formatted_number"]
    end

    subgraph "External API: Hudson Rock"
        E -->|GET ?username=...| F["cavalier.hudsonrock.com"]
        F -->|JSON Response| G{"Status Code?"}
    end

    subgraph "Response Interpretation"
        G -->|200 OK| H["Parse 'stealers' array"]
        G -->|404| I["Mark as Not Found"]
        H -->|Length > 0| J["Compromised Status"]
        H -->|Length == 0| K["Clean Status"]
    end

    J -->|Return Dict| A
    K -->|Return Dict| A
    I -->|Return Dict| A
```
Sources: [search_phone.py:125-156](), [search_phone.py:327-327]()

---

## Response Schema & Interpretation

The Cavalier API returns detailed telemetry about the compromise if a match is found. The `check_hudsonrock()` method extracts these fields into a structured dictionary for the SearchPhone reporting engine.

### Key Response Fields

| Field | Description | Code Reference |
| :--- | :--- | :--- |
| `stealers` | Array containing details of specific malware infections. | [search_phone.py:143-143]() |
| `stealer_family` | The specific malware type (e.g., RedLine, Vidar). | [search_phone.py:463-463]() |
| `computer_name` | The hostname of the infected machine. | [search_phone.py:464-464]() |
| `operating_system` | The OS version of the compromised device. | [search_phone.py:465-465]() |
| `top_logins` | High-value credentials found on the device. | [search_phone.py:467-467]() |
| `date_compromised` | The timestamp of the infection. | [search_phone.py:466-466]() |
| `total_corporate_services` | Count of business-related logins exfiltrated. | [search_phone.py:144-144]() |
| `total_user_services` | Count of personal/consumer logins exfiltrated. | [search_phone.py:145-145]() |

### Logic for Compromise Status
SearchPhone interprets the `found` status based on the presence of entries in the `stealers` list. If `len(data['stealers']) > 0`, the tool flags the number as compromised.

Sources: [search_phone.py:139-151](), [search_phone.py:461-470]()

---

## Integration in Execution Pipeline

The `check_hudsonrock` method is executed as part of the parallel data acquisition phase. It is managed by the `ThreadPoolExecutor` within the `analyze_phone` method.

**Figure 2: Concurrent Execution Entity Map**
```mermaid
graph LR
    subgraph "Code Entity Space"
        PC["class PhoneOSINT"]
        AP["analyze_phone()"]
        CHR["check_hudsonrock()"]
        TPE["ThreadPoolExecutor"]
    end

    subgraph "Natural Language Space"
        Infostealer["Infostealer Intel"]
        Parallel["Parallel Processing"]
        Cavalier["Cavalier API"]
    end

    PC --> AP
    AP --> TPE
    TPE -->|Dispatch| CHR
    CHR -.->|Queries| Cavalier
    CHR -.->|Populates| Infostealer
    TPE -.->|Enables| Parallel
```

### Execution Details
*   **Worker Dispatch:** The method is passed to `executor.submit()` along with the validated E.164 number.
*   **Result Handling:** The `as_completed()` future iterator captures the result and updates `self.results['hudsonrock']`.
*   **Error Handling:** The method contains a `try-except` block to prevent API timeouts or malformed JSON from crashing the entire search thread.

Sources: [search_phone.py:327-327](), [search_phone.py:333-345](), [search_phone.py:158-160]()

---

# Page: Output & Reporting

# Output & Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [search_phone.py](search_phone.py)

</details>



SearchPhone is designed to provide actionable intelligence through multi-format reporting. Once the `PhoneOSINT` engine completes its data acquisition phase, it processes the aggregated results for three primary consumption methods: interactive terminal display, structured JSON data for integration, and professional PDF reports for documentation.

The reporting logic is orchestrated within the `analyze_phone()` method [search_phone.py:326-364](), which triggers the display and export functions after all concurrent searches have finished.

### Reporting Architecture Overview

The following diagram illustrates how the `PhoneOSINT` class transitions from raw data collection to the final output formats.

**Data Flow to Output Entities**
```mermaid
graph TD
    subgraph "Data Aggregation"
        [PhoneOSINT.results] --> |"Dictionary"| [Report Orchestrator]
    end

    subgraph "Output Modules"
        [Report Orchestrator] --> [display_results]
        [Report Orchestrator] --> [export_results]
        [Report Orchestrator] --> [export_pdf]
    end

    subgraph "Persistence & UI"
        [display_results] --> [Terminal/Stdout]
        [export_results] --> ["reports/phone_*.json"]
        [export_pdf] --> ["reports/phone_*.pdf"]
    end

    [Terminal/Stdout] -.-> |"colorama"| [UI Rendering]
    ["reports/phone_*.json"] -.-> |"json.dump"| [Disk Storage]
    ["reports/phone_*.pdf"] -.-> |"fpdf2"| [PDF Document]
```
**Sources:** [search_phone.py:60-68](), [search_phone.py:355-364](), [search_phone.py:388-390]()

---

### Terminal Output & Display
The primary interface for SearchPhone is the command-line terminal. The tool uses the `colorama` library to provide a color-coded, readable summary of the findings.

*   **Real-time Feedback:** As `ThreadPoolExecutor` processes tasks, the terminal displays status updates for each engine (e.g., Google, GitHub, Hudson Rock) [search_phone.py:345-353]().
*   **Structured Layout:** The `display_results()` method organizes data into logical sections: Basic Information, Carrier Details, and Search Engine Hits [search_phone.py:366-435]().
*   **Visual Indicators:** Uses `Fore.GREEN` for positive hits, `Fore.RED` for errors, and `Fore.CYAN` for headers [search_phone.py:9-9](), [search_phone.py:367-375]().

For details on terminal styling and the summary logic, see **[Terminal Output & Display](#4.1)**.

**Sources:** [search_phone.py:9-9](), [search_phone.py:366-435]()

---

### JSON Report Export
For technical users who need to ingest OSINT data into other tools or databases, SearchPhone automatically generates a structured JSON file for every successful search.

*   **Naming Convention:** Files are saved in the `reports/` directory using the pattern `phone_{number}_{timestamp}.json` via the `get_filename()` helper [search_phone.py:461-465]().
*   **Schema:** The export includes a metadata envelope (timestamp, target phone) and the complete `self.results` dictionary containing raw API responses [search_phone.py:467-478]().
*   **Persistence:** The `reports/` directory is created at runtime if it does not exist [search_phone.py:72-73]().

For details on the JSON schema and directory management, see **[JSON Report Export](#4.2)**.

**Sources:** [search_phone.py:72-73](), [search_phone.py:461-478]()

---

### PDF Report Generation
SearchPhone includes a professional reporting module that generates PDF documents suitable for formal investigations.

*   **Engine:** Powered by the `fpdf2` library [search_phone.py:19-22]().
*   **Sanitization:** Includes a `clean_text()` helper to strip emojis and incompatible UTF-8 characters that would otherwise crash the PDF generation process [search_phone.py:483-485]().
*   **Graceful Fallback:** If `fpdf2` is not installed, the tool sets `PDF_AVAILABLE = False` and continues operation without crashing, notifying the user via the terminal [search_phone.py:18-25]().

For details on the PDF layout and the `FPDF` implementation, see **[PDF Report Generation](#4.3)**.

**Sources:** [search_phone.py:18-25](), [search_phone.py:480-575]()

---

### Persistence & Hygiene
SearchPhone maintains a strict separation between code and generated data. The `.gitignore` file ensures that while the `reports/` folder structure is tracked (via `.gitkeep`), the actual sensitive reports and environment secrets are never committed to version control.

| Entity | Path | Git Policy |
| :--- | :--- | :--- |
| **JSON/PDF Reports** | `reports/*` | Ignored [ .gitignore:11 ]() |
| **Directory Marker** | `reports/.gitkeep` | Tracked [ .gitignore:12 ]() |
| **Secrets** | `.env` | Ignored [ .gitignore:4 ]() |

**Sources:** [.gitignore:4-12]()

---

# Page: Terminal Output & Display

# Terminal Output & Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [search_phone.py](search_phone.py)

</details>



The `SearchPhone` tool utilizes a command-line interface (CLI) designed for high visibility and real-time feedback during multi-threaded OSINT operations. The display logic is centralized within the `PhoneOSINT` class, primarily leveraging the `colorama` library for cross-platform color support and `concurrent.futures` for asynchronous status reporting.

### Display Implementation Overview

The terminal output is structured into three distinct phases: initialization (ASCII art and status), real-time execution tracking, and the final structured data presentation via `display_results()`.

#### Initialization & Environment
Upon startup, the script initializes `colorama` with `autoreset=True` to ensure that color formatting does not bleed into subsequent terminal lines [search_phone.py:30-30](). It also checks for the availability of the `fpdf2` library, providing immediate visual feedback if PDF generation will be disabled [search_phone.py:18-25]().

#### Real-Time Status Updates
During the `analyze_phone()` execution, the tool provides real-time updates as each concurrent thread completes its task. This is handled within a `ThreadPoolExecutor` context, where the main thread iterates through `as_completed(future_to_search)` to print success or failure messages for each specific data source [search_phone.py:327-340]().

### The `display_results()` Method

The `display_results()` method is the primary engine for rendering the collected data into a readable format. It uses a combination of `Fore.CYAN`, `Fore.GREEN`, `Fore.YELLOW`, and `Fore.RED` to categorize information by severity and type [search_phone.py:356-427]().

| Section | Color Coding | Data Source / Content |
| :--- | :--- | :--- |
| **Header** | `Fore.CYAN` | Title and basic phone validation [search_phone.py:357-366]() |
| **Validation** | `Fore.GREEN` | E.164, Country, Carrier, and Timezone [search_phone.py:360-366]() |
| **Infostealer** | `Fore.RED` | Hudson Rock compromise data [search_phone.py:377-385]() |
| **Web Search** | `Fore.YELLOW` | Google, Reddit, and DuckDuckGo results [search_phone.py:392-410]() |
| **Code Search** | `Fore.CYAN` | GitHub repositories and file paths [search_phone.py:412-421]() |

**Sources:** [search_phone.py:356-427](), [search_phone.py:327-340]()

### Logic Flow: Data to Terminal

The following diagram illustrates how raw data fetched from various APIs is transformed into the color-coded terminal display.

**Terminal Rendering Pipeline**
```mermaid
graph TD
    subgraph "Data Acquisition"
        A["self.results['phone_info']"]
        B["self.results['hudsonrock']"]
        C["self.results['google']"]
        D["self.results['github']"]
    end

    subgraph "display_results() Logic"
        E["Fore.CYAN + 'INFORMACIÓN BÁSICA'"]
        F["Fore.RED + 'ALERTA INFOSTEALER'"]
        G["Fore.YELLOW + 'RESULTADOS WEB'"]
        H["Fore.CYAN + 'GITHUB CODE SEARCH'"]
    end

    subgraph "Terminal Output"
        I["E.164 / Carrier / Timezone"]
        J["Compromise Details / Services"]
        K["Snippets / Links"]
        L["Repo Names / File Paths"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
    
    E --> I
    F --> J
    G --> K
    H --> L
```
**Sources:** [search_phone.py:60-68](), [search_phone.py:356-427]()

### Export Information & Summary

At the conclusion of the terminal output, the tool calls `show_export_info()` to inform the user of the location and status of the generated report files.

#### `show_export_info()` Helper
This method provides a summary of the files created in the `reports/` directory. It uses `Fore.GREEN` to highlight the successful creation of JSON and PDF files, or `Fore.YELLOW` if a specific format (like PDF) was skipped due to missing dependencies [search_phone.py:456-465]().

#### Summary Section
The summary provides a quick tally of findings, specifically:
1.  **Hudson Rock Status**: Explicitly states if the number was found in breach databases [search_phone.py:377-380]().
2.  **Result Counts**: Displays the number of hits found on Google, GitHub, and Reddit [search_phone.py:392-421]().

**Sources:** [search_phone.py:456-465](), [search_phone.py:377-421]()

### Code Entity Association

This diagram maps the natural language display sections to the specific methods and variables in the `search_phone.py` file.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Terminal UI Section"
        Section1["Basic Info Section"]
        Section2["Infostealer Section"]
        Section3["Web Results Section"]
        Section4["Export Summary"]
    end

    subgraph "search_phone.py Entities"
        Entity1["display_results()"]
        Entity2["self.results['phone_info']"]
        Entity3["self.results['hudsonrock']"]
        Entity4["show_export_info()"]
        Entity5["ascii_art"]
    end

    Section1 --- Entity1
    Section1 --- Entity2
    Section2 --- Entity3
    Section3 --- Entity1
    Section4 --- Entity4
    Entity5 --- Entity1
```
**Sources:** [search_phone.py:33-49](), [search_phone.py:51-68](), [search_phone.py:356-427](), [search_phone.py:456-465]()

---

# Page: JSON Report Export

# JSON Report Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [search_phone.py](search_phone.py)

</details>



The `PhoneOSINT` class provides a structured mechanism for persisting intelligence gathered during the execution pipeline into machine-readable JSON files. This ensures that results from various data sources—including carrier validation, infostealer databases, and social/web searches—are captured in a standardized schema for further analysis or integration.

## Export Implementation

The export process is handled by the `export_results()` method within the `PhoneOSINT` class [search_phone.py:347-362](). This method is typically invoked at the end of the `analyze_phone()` workflow after all concurrent data acquisition phases have completed [search_phone.py:449-453]().

### The `reports/` Directory
SearchPhone uses a dedicated directory named `reports` to store all generated artifacts. The directory is initialized during class instantiation [search_phone.py:69-73](). To maintain repository hygiene while ensuring the directory exists for users, the project includes a `.gitkeep` file while ignoring the actual JSON contents via `.gitignore` [ .gitignore:8-12]().

### Naming Convention
Files are named using the `get_filename()` helper method [search_phone.py:339-345](). The naming convention follows a specific pattern to prevent collisions and provide immediate context:
`phone_{number}_{timestamp}.json`

*   **number**: The phone number as provided by the user (with spaces/plus signs removed).
*   **timestamp**: Generated using `datetime.now().strftime("%Y%m%d_%H%M%S")` [search_phone.py:341-343]().

### Data Flow: Analysis to Persistence

The following diagram illustrates how data flows from the `results` attribute to the final filesystem artifact.

**Data Persistence Workflow**
```mermaid
graph TD
    subgraph "PhoneOSINT Instance"
        A["self.results (Dictionary)"]
    end

    subgraph "export_results() Logic"
        B["get_filename('json')"]
        C["Metadata Envelope Construction"]
        D["json.dump()"]
    end

    subgraph "Filesystem"
        E["/reports/phone_12345_20231027.json"]
    end

    A --> C
    B --> D
    C --> D
    D --> E
```
**Sources:** [search_phone.py:60-68](), [search_phone.py:339-345](), [search_phone.py:347-362]()

## JSON Schema Structure

The exported JSON file contains a metadata envelope and the full payload of gathered intelligence.

### Metadata Envelope
Before writing to disk, `export_results()` wraps the raw results in a metadata object [search_phone.py:350-355]():
*   `tool`: Hardcoded as "SearchPhone - Suite OSINT".
*   `timestamp`: The exact time of the export.
*   `phone`: The input number.
*   `region`: The target region code.

### Results Schema
The core payload is stored under the `results` key and follows the structure defined in the `__init__` method [search_phone.py:60-68]().

| Key | Source Function | Description |
| :--- | :--- | :--- |
| `phone_info` | `validate_phone()` | Local parsing (E.164, carrier, timezone) via `phonenumbers` library. |
| `numverify` | `check_numverify()` | Telco-level validation data from Numverify API. |
| `hudsonrock` | `check_hudsonrock()` | Infostealer compromise data (stealers, logs, OS info). |
| `google` | `search_google()` | List of search results from SerpAPI. |
| `github` | `search_github()` | List of code repositories containing the number. |
| `reddit` | `search_reddit()` | Social mentions from Reddit. |
| `duckduckgo` | `search_duckduckgo()` | Results from DuckDuckGo API. |

**Sources:** [search_phone.py:60-68](), [search_phone.py:350-355]()

## Code Entity Mapping

This diagram maps the natural language requirements of "Exporting a Report" to the specific code entities responsible for the task.

**Entity Mapping: Export Subsystem**
```mermaid
classDiagram
    class PhoneOSINT {
        +dict results
        +str report_dir
        +get_filename(extension)
        +export_results()
        +analyze_phone()
    }

    class JSON_Report {
        +metadata
        +phone_info
        +numverify
        +hudsonrock
        +web_results
    }

    PhoneOSINT --> JSON_Report : "generates"
    PhoneOSINT : reports/ [Directory]
    PhoneOSINT : json.dump() [Standard Library]
```
**Sources:** [search_phone.py:51-73](), [search_phone.py:347-362]()

## Implementation Details

The implementation uses the standard `json` library with indentation for readability [search_phone.py:357-360]().

```python
# Implementation snippet from search_phone.py
filename = self.get_filename('json')
filepath = os.path.join(self.report_dir, filename)

report_data = {
    'metadata': {
        'tool': "SearchPhone - Suite OSINT",
        'timestamp': datetime.now().isoformat(),
        'phone': phone_number,
        'region': region
    },
    'results': self.results
}

with open(filepath, 'w', encoding='utf-8') as f:
    json.dump(report_data, f, indent=4, ensure_ascii=False)
```
**Sources:** [search_phone.py:347-360]()

---

# Page: PDF Report Generation

# PDF Report Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [search_phone.py](search_phone.py)

</details>



The `PhoneOSINT` class provides automated PDF report generation to facilitate professional documentation of OSINT investigations. This functionality is encapsulated in the `export_pdf()` method, which utilizes the `fpdf2` library to create structured, multi-page documents containing all acquired data from the validation and search phases.

## Integration & Availability Guard

The system includes a defensive import mechanism to ensure the tool remains functional even if the `fpdf2` library is missing from the environment.

| Entity | Description | Source |
|:---|:---|:---|
| `PDF_AVAILABLE` | A boolean flag set during initialization. If `fpdf` cannot be imported, this is set to `False`. | [search_phone.py:18-22]() |
| `fpdf2` | The external library used for PDF generation, specifically utilizing `FPDF`, `XPos`, and `YPos`. | [search_phone.py:19-19](), [requirements.txt:5-5]() |
| Fallback Warning | If `fpdf2` is missing, the tool prints a warning to the terminal but continues execution. | [search_phone.py:23-24]() |

## Sanitization Helper: `clean_text()`

Standard PDF fonts like Helvetica do not support the full range of UTF-8 characters, such as emojis or specific non-Latin symbols often found in web search snippets. The `clean_text()` helper method is critical for preventing generation crashes.

*   **Functionality**: It uses a regular expression to strip any character that is not a standard printable ASCII character or common punctuation.
*   **Implementation**: `re.sub(r'[^\x00-\x7F]+', '', text)` is used to remove non-ASCII characters [search_phone.py:389-391]().

Sources: [search_phone.py:388-391]()

## PDF Generation Workflow

The `export_pdf()` method follows a sequential layout process, constructing the document section by section based on the contents of `self.results`.

### Logical Layout Diagram
This diagram maps the natural language report sections to the internal data structures and formatting logic.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Title["Report Title & Timestamp"]
        PhoneInfo["Phone Identity & Region"]
        SocialData["Web & Social Results"]
        BreachData["Infostealer Status"]
    end

    subgraph "Code Entity Space"
        PDF_OBJ["FPDF Class Instance"]
        CLEAN["clean_text() Helper"]
        RESULTS["self.results Dictionary"]
        EXPORT["export_pdf() Method"]
    end

    EXPORT --> PDF_OBJ
    RESULTS -- "phone_info" --> Title
    RESULTS -- "numverify" --> PhoneInfo
    RESULTS -- "google/reddit/github" --> SocialData
    RESULTS -- "hudsonrock" --> BreachData
    
    SocialData -- "Sanitization" --> CLEAN
    BreachData -- "Sanitization" --> CLEAN
    
    CLEAN --> PDF_OBJ
```
Sources: [search_phone.py:393-524]()

### Document Structure

The generated PDF is organized into the following logical blocks:

1.  **Header and Metadata**:
    *   Sets font to `Helvetica` (Bold, size 16) for the main title [search_phone.py:403-404]().
    *   Includes the target phone number and the generation timestamp [search_phone.py:406-408]().

2.  **Phone Information Section**:
    *   Iterates through `self.results['phone_info']` (populated by `validate_phone()`) to list International/National formats, Country, Carrier, and Timezone [search_phone.py:413-420]().

3.  **Carrier/Numverify Section**:
    *   If `self.results['numverify']` contains data, it appends specific telco details like `line_type` and precise `location` [search_phone.py:423-432]().

4.  **Infostealer (Hudson Rock) Section**:
    *   Displays compromise status. If a breach is found, it iterates through the `stealers` list, detailing the `stealer_family`, `computer_name`, and `date_compromised` [search_phone.py:435-455]().

5.  **Web and Code Search Results**:
    *   **Google/DuckDuckGo**: Lists page titles and URLs [search_phone.py:458-482]().
    *   **GitHub**: Lists repository names and file paths where the number was detected [search_phone.py:485-499]().
    *   **Reddit**: Lists thread titles and direct links [search_phone.py:502-516]().

### Data Flow for PDF Creation
The following diagram illustrates how data moves from the `self.results` buffer into the final filesystem artifact.

```mermaid
sequenceDiagram
    participant P as PhoneOSINT
    participant F as FPDF Instance
    participant S as Sanitizer (clean_text)
    participant FS as Filesystem

    P->>P: check PDF_AVAILABLE
    Note over P: If False, abort export
    P->>F: __init__() & add_page()
    P->>S: Pass raw result strings
    S-->>P: Return ASCII-safe strings
    P->>F: set_font() & cell() / multi_cell()
    P->>F: output(filepath)
    F->>FS: Write to reports/phone_{num}_{ts}.pdf
```
Sources: [search_phone.py:394-402](), [search_phone.py:521-524]()

## Technical Implementation Details

*   **File Naming**: The PDF is saved in the `reports/` directory using the naming convention `phone_{number}_{timestamp}.pdf` [search_phone.py:521-523]().
*   **Positioning**: The code uses `new_x=XPos.LMARGIN` and `new_y=YPos.NEXT` to manage line breaks and alignment within the `fpdf2` framework [search_phone.py:404-404]().
*   **Multi-line Handling**: For snippets and long URLs, `multi_cell()` is used to ensure text wraps correctly within the page margins without overflowing [search_phone.py:479-479]().

Sources: [search_phone.py:393-524]()

---

# Page: Configuration & Environment

# Configuration & Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [example.env](example.env)

</details>



SearchPhone utilizes a decoupled configuration architecture where sensitive credentials and environment-specific settings are separated from the core logic. The system relies on environment variables loaded at runtime to authenticate against external OSINT providers.

### Environment Lifecycle

The application follows a standard `python-dotenv` workflow to populate the execution environment. Upon execution, the `PhoneOSINT` class initializes by reading these variables into an internal dictionary structure.

#### Configuration Flow: Natural Language to Code Entity Space

The following diagram illustrates how the system transitions from static configuration files to active memory objects used by the search methods.

**Configuration Initialization Pipeline**
```mermaid
graph TD
    subgraph "Filesystem Space"
        ENV_FILE[".env File"]
        EXAMPLE_ENV["example.env"]
    end

    subgraph "Environment Space"
        LOAD_ENV["dotenv.load_dotenv()"]
        ENV_VARS["OS Environment Variables"]
    end

    subgraph "Code Entity Space (search_phone.py)"
        INIT["PhoneOSINT.__init__"]
        API_DICT["self.api_keys (dict)"]
        
        subgraph "Search Methods"
            M_NUM["check_numverify()"]
            M_SERP["search_google()"]
            M_GIT["search_github()"]
        end
    end

    EXAMPLE_ENV -.->|"Template for"| ENV_FILE
    ENV_FILE --> LOAD_ENV
    LOAD_ENV --> ENV_VARS
    ENV_VARS -->|"os.getenv()"| INIT
    INIT --> API_DICT
    API_DICT -->|"NUMVERIFY_KEY"| M_NUM
    API_DICT -->|"SERPAPI_KEY"| M_SERP
    API_DICT -->|"GITHUB_TOKEN"| M_GIT
```
**Sources:** [example.env:1-4](), [search_phone.py:53-61]()

---

### API Key Management
SearchPhone requires three primary API keys to function at full capacity. These are defined in the `example.env` template and must be provided in a local `.env` file.

| Variable Name | Target Service | Usage in Code |
|:---|:---|:---|
| `NUMVERIFY_KEY` | Numverify | Validates carrier and line type data. |
| `SERPAPI_KEY` | SerpAPI (Google) | Executes advanced dorking queries. |
| `GITHUB_TOKEN` | GitHub API | Searches public repositories for code leaks. |

For detailed instructions on obtaining these keys and their respective free-tier limitations, see [API Key Configuration](#5.1).

**Sources:** [example.env:1-4](), [search_phone.py:56-60]()

---

### Repository & Runtime Hygiene
To ensure security and maintain a clean development environment, SearchPhone employs strict `.gitignore` rules. These rules prevent the accidental leakage of secrets (NUNCA SUBIR) and manage how reports are persisted without cluttering version control.

#### Security & Ignored Entities
The following diagram maps the `.gitignore` directives to the system components they protect.

**Repository Protection Mapping**
```mermaid
graph LR
    subgraph "Ignored by Version Control"
        ENV[".env / .env.local"]
        PYC["__pycache__ / *.pyc"]
        REPORTS_FILES["reports/*"]
        IDE[".vscode / .idea"]
    end

    subgraph "System Entities"
        SECRETS["API Credentials"]
        RUNTIME["Python Bytecode"]
        ARTIFACTS["Generated OSINT Reports"]
        CONFIG["Local Editor Settings"]
    end

    ENV --- SECRETS
    PYC --- RUNTIME
    REPORTS_FILES --- ARTIFACTS
    IDE --- CONFIG
```

**Key Hygiene Policies:**
*   **Secret Protection:** `.env` files are explicitly excluded to prevent API key exposure [ .gitignore:4-5]().
*   **Report Persistence:** The `reports/` directory is tracked via a `.gitkeep` file, but the generated JSON and PDF artifacts are excluded [ .gitignore:10-12]().
*   **Runtime Cleanup:** Python temporary files and bytecode are ignored to maintain cross-platform compatibility [ .gitignore:17-21]().

For details on managing generated artifacts and IDE-specific configurations, see [Repository & Runtime Hygiene](#5.2).

**Sources:** [ .gitignore:1-38]()

---

# Page: API Key Configuration

# API Key Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example.env](example.env)
- [requirements.txt](requirements.txt)
- [search_phone.py](search_phone.py)

</details>



The `SearchPhone` tool relies on external data providers to perform phone number validation, global web searches, and code repository analysis. This page details the environment configuration required to authenticate these requests, the data flow from `.env` files to the `PhoneOSINT` class, and the specific limits associated with each provider's free tier.

## Environment Setup and Template

SearchPhone uses the `python-dotenv` library to manage sensitive credentials outside of the source code. Configuration is managed via a `.env` file located in the project root, which is modeled after the `example.env` template.

### Required Keys

| Key | Provider | Purpose |
| :--- | :--- | :--- |
| `NUMVERIFY_KEY` | [Numverify](https://numverify.com/) | Advanced carrier lookup, line type detection (Mobile/Landline), and location validation. |
| `SERPAPI_KEY` | [SerpAPI](https://serpapi.com/) | Programmatic access to Google Search results to find the number across the clear web. |
| `GITHUB_TOKEN` | [GitHub](https://github.com/settings/tokens) | Authentication for the GitHub Search API to identify the number within public code repositories. |

**Sources:** [example.env:1-4](), [search_phone.py:54-58]()

---

## Data Flow: Initialization to Execution

The configuration process begins at script startup. The `load_dotenv()` function parses the `.env` file and injects the values into the system's environment variables. When the `PhoneOSINT` class is instantiated, it captures these values into an internal dictionary.

### Key Loading Sequence

1.  **Library Import**: `python-dotenv` is imported to handle environment parsing [search_phone.py:10]().
2.  **Global Load**: `load_dotenv()` is called at the module level before class instantiation [search_phone.py:27]().
3.  **Class Initialization**: The `PhoneOSINT.__init__` method retrieves values using `os.getenv()` and stores them in `self.api_keys` [search_phone.py:52-58]().
4.  **Conditional Execution**: Each search method (e.g., `check_numverify`, `search_google`) checks for the presence of its respective key. If the key is missing (empty string), the specific search is skipped silently [search_phone.py:96-97](), [search_phone.py:164-165]().

### Configuration Logic Diagram

```mermaid
graph TD
    subgraph "Environment_Layer"
        ENV_FILE[".env file"]
        LOAD_DOTENV["load_dotenv()"]
    end

    subgraph "Code_Entity_Space: PhoneOSINT"
        INIT["PhoneOSINT.__init__()"]
        API_DICT["self.api_keys (dict)"]
        
        subgraph "Search_Methods"
            NUM_V["check_numverify()"]
            SERP["search_google()"]
            GHT["search_github()"]
        end
    end

    ENV_FILE -->|"Parses keys"| LOAD_DOTENV
    LOAD_DOTENV -->|"os.getenv()"| INIT
    INIT -->|"Populates"| API_DICT
    
    API_DICT -->|"NUMVERIFY_KEY"| NUM_V
    API_DICT -->|"SERPAPI_KEY"| SERP
    API_DICT -->|"GITHUB_TOKEN"| GHT

    NUM_V -->|"Skip if empty"| RETURN_NONE[Return None/Empty]
    SERP -->|"Skip if empty"| RETURN_NONE
    GHT -->|"Skip if empty"| RETURN_NONE
```

**Sources:** [search_phone.py:27](), [search_phone.py:54-58](), [search_phone.py:96-97](), [search_phone.py:164-165](), [search_phone.py:202-203]()

---

## Provider Details and Limits

Each integrated service has specific requirements and free-tier constraints that impact the tool's performance and usage frequency.

### Numverify
*   **Purpose**: Validates if a number is active and provides carrier/line type data [search_phone.py:110-115]().
*   **Endpoint**: `https://apilayer.net/api/validate` [search_phone.py:100]().
*   **Free Tier**: Typically 100 requests per month.
*   **Implementation**: Accessed via `self.api_keys['numverify']` and passed as the `access_key` parameter [search_phone.py:102]().

### SerpAPI (Google Search)
*   **Purpose**: Scrapes Google Search results using complex OR queries to catch multiple phone formats [search_phone.py:174-178]().
*   **Endpoint**: `https://serpapi.com/search` [search_phone.py:176]().
*   **Free Tier**: 100 searches per month.
*   **Implementation**: Uses the `api_key` parameter in the request payload [search_phone.py:179]().

### GitHub
*   **Purpose**: Searches for the phone number within public code and text files [search_phone.py:201-210]().
*   **Endpoint**: `https://api.github.com/search/code` [search_phone.py:210]().
*   **Free Tier**: 5,000 requests per hour (authenticated).
*   **Implementation**: Sent via the `Authorization` header as a `token` [search_phone.py:212]().

### Hudson Rock (Keyless)
*   **Note**: Unlike the providers above, the Hudson Rock Cavalier API used in `check_hudsonrock()` does not require an API key for its OSINT endpoint [search_phone.py:121-124]().

**Sources:** [search_phone.py:100-106](), [search_phone.py:121-124](), [search_phone.py:176-182](), [search_phone.py:210-212]()

---

## Internal Access Patterns

The following diagram illustrates how the `PhoneOSINT` class internally routes the loaded keys to the appropriate HTTP request functions.

```mermaid
sequenceDiagram
    participant P as PhoneOSINT.__init__
    participant K as self.api_keys
    participant M as check_numverify / search_google
    participant R as requests.get()

    Note over P, K: Startup Phase
    P->>K: Store os.getenv('NUMVERIFY_KEY')
    P->>K: Store os.getenv('SERPAPI_KEY')
    
    Note over M, R: Execution Phase
    M->>K: Retrieve specific key
    alt Key exists
        K-->>M: "api_key_value"
        M->>R: Include key in params/headers
    else Key is empty
        K-->>M: ""
        M-->>M: Return early (None/[])
    end
```

**Sources:** [search_phone.py:54-58](), [search_phone.py:96-97](), [search_phone.py:164-165](), [search_phone.py:202-203]()

---

# Page: Repository & Runtime Hygiene

# Repository & Runtime Hygiene

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [example.env](example.env)

</details>



The SearchPhone repository implements strict hygiene rules to ensure that sensitive credentials remain local, generated artifacts do not clutter the version control system, and the runtime environment remains free of transient Python artifacts. These rules are primarily enforced through the `.gitignore` configuration.

## Secret Management & Environment Security

SearchPhone relies on three critical API keys to function: `NUMVERIFY_KEY`, `SERPAPI_KEY`, and `GITHUB_TOKEN`. Because these keys grant access to paid services or private data, preventing their accidental exposure is a primary design goal.

The project uses a template-based approach for configuration. Users are expected to copy `example.env` to a new file named `.env` and populate it with their actual keys. The `.gitignore` file explicitly excludes the `.env` file to prevent developers from accidentally committing secrets to the public repository.

### Environment Exclusion Rules
| File Pattern | Reason | Code Reference |
|:---|:---|:---|
| `.env` | Primary local environment file containing active API keys. | [.gitignore:4-4]() |
| `.env.local` | Alternative local override file. | [.gitignore:5-5]() |
| `example.env` | **Included** in repository as a template for new users. | [example.env:1-4]() |

> **Warning:** The `.gitignore` includes a specific warning: "SECRETS - NUNCA SUBIR" (Secrets - Never Upload) to emphasize the importance of keeping `.env` files local [.gitignore:2-3]().

**Sources:**
- [.gitignore:1-5]()
- [.gitignore:36-37]()
- [example.env:1-4]()

## Report Directory Persistence

SearchPhone generates OSINT reports in both JSON and PDF formats. These artifacts are stored in a specific `reports/` directory. To maintain the repository structure without bloating it with generated data, the project uses a "Keep Folder, Ignore Content" strategy.

### Implementation of the .gitkeep Pattern
The repository includes a hidden file at `reports/.gitkeep`. The `.gitignore` rules are configured to ignore everything within the `reports/` directory except for this specific file. This ensures that the directory exists on a fresh `git clone`, preventing runtime errors when the application attempts to write reports to a non-existent path.

### Report Handling Logic
"Natural Language Space" | "Code Entity Space"
--- | ---
Target Output Directory | `reports/` [.gitignore:10-10]()
Exclusion Rule | `reports/*` [.gitignore:11-11]()
Persistence Exception | `!reports/.gitkeep` [.gitignore:12-12]()

**Sources:**
- [.gitignore:8-12]()

## Python Runtime & Bytecode Hygiene

As a Python-based tool, SearchPhone generates compiled bytecode and temporary environment artifacts during execution. These files are platform-specific and provide no value to other users of the repository.

The `.gitignore` filters out several categories of Python artifacts:
1.  **Bytecode Caches**: The `__pycache__/` directory and `*.pyc` files are excluded to prevent cross-platform conflicts [.gitignore:17-18]().
2.  **Optimized Bytecode**: `*.pyo` and `*.pyd` files are ignored [.gitignore:19-20]().
3.  **Virtual Environments**: The `.Python` marker is excluded to ensure local environment settings do not leak [.gitignore:21-21]() .

**Sources:**
- [.gitignore:15-22]()

## Workspace & OS Artifacts

To support a diverse developer base, SearchPhone ignores metadata generated by common Integrated Development Environments (IDEs) and Operating Systems.

### IDE and Editor Exclusions
The repository ignores configuration folders for popular editors to allow developers to use their preferred tools without polluting the shared codebase:
*   **VS Code**: `.vscode/` is ignored [.gitignore:26-26]().
*   **JetBrains/PyCharm**: `.idea/` is ignored [.gitignore:27-27]().
*   **Vim**: Swap files (`*.swp`, `*.swo`) are ignored [.gitignore:28-29]().

### Operating System Metadata
Standard OS-generated files that often appear when browsing directories are explicitly excluded:
*   **macOS**: `.DS_Store` [.gitignore:34-34]().
*   **Windows**: `Thumbs.db` [.gitignore:35-35]().

### Repository Hygiene Data Flow
The following diagram illustrates how the `.gitignore` rules act as a filter between the Local Development Environment and the Remote Repository.

**Title: File Filtering and Hygiene Workflow**
```mermaid
graph TD
    subgraph "Local_Development_Environment"
        [".env"] -- "Secret Data" --> F1["Filter"]
        ["reports/phone_123.pdf"] -- "Generated Artifact" --> F1
        ["reports/.gitkeep"] -- "Directory Marker" --> F1
        ["__pycache__/"] -- "Runtime Bytecode" --> F1
        [".vscode/"] -- "IDE Config" --> F1
        ["search_phone.py"] -- "Source Code" --> F1
    end

    subgraph "Git_Index_Control"
        F1 -- "Rule: .env" --> BLOCK["EXCLUDED"]
        F1 -- "Rule: reports/*" --> BLOCK
        F1 -- "Rule: !.gitkeep" --> ALLOW["INCLUDED"]
        F1 -- "Rule: *.pyc" --> BLOCK
        F1 -- "Source Files" --> ALLOW
    end

    ALLOW --> ["Remote_GitHub_Repository"]
```

**Sources:**
- [.gitignore:1-37]()

---

# Page: Project & Community

# Project & Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



SearchPhone is an open-source OSINT tool maintained by **Hack Underway** [README.md:1-5](). It is designed to provide security researchers and investigators with a unified interface for phone number intelligence gathering. The project emphasizes transparency, community support, and collaborative development.

### Project Status & Authorship
The project was created and is currently led by **Victor Bancayan**, CEO at Hack Underway [README.md:117-117](). It is actively maintained to ensure compatibility with various Linux distributions (Kali, Parrot, BackBox, Arch) and Windows 11 [README.md:85-93]().

### Community Structure
The following diagram maps the community and support entities to the relevant communication and funding channels defined in the repository.

**Community Engagement Model**
```mermaid
graph TD
    subgraph "Support & Communication"
        Email["info@hackunderway.com"]
        Platform["Enterprise Mode (hackunderway.io)"]
    end

    subgraph "Social & Author Presence"
        VB["Victor Bancayan (JeyZeta)"]
        YT["YouTube (@JeyZetaOficial)"]
        FB["Facebook (HackUnderway)"]
    end

    subgraph "Code & Licensing"
        Repo["GitHub (HackUnderway/SearchPhone)"]
        Lic["MIT License"]
    end

    VB --> Repo
    Repo --> Lic
    VB --> Email
    VB --> Platform
```
**Sources:** [README.md:109-117](), [README.md:121-140](), [LICENSE:1-3]()

---

## 6.1 License
SearchPhone is released under the **MIT License**, granting users extensive permissions to use, modify, and distribute the software, provided the original copyright notice is maintained. The copyright is held by **Hack Underway (2024)** [LICENSE:1-3]().

For a full breakdown of the legal permissions and the warranty disclaimer, see [License](#6.1).

**Sources:** [LICENSE:1-21](), [README.md:111-113]()

---

## 6.2 Contributing & Support
The project is open to partners and community contributions [README.md:83-83](). Support is handled primarily via email, while financial sustainability is managed through multiple verified funding channels.

### Funding & Sustainability
The project utilizes the `.github/FUNDING.yml` configuration to centralize support options.

**Funding Entity Mapping**
```mermaid
graph LR
    subgraph "Codebase Configuration"
        FundingFile[".github/FUNDING.yml"]
    end

    subgraph "External Providers"
        GH["GitHub Sponsors (HackUnderway)"]
        PAT["Patreon (HackUnderway)"]
        BMC["Buy Me a Coffee (hackunderway)"]
        KF["Ko-fi (hackunderway)"]
    end

    FundingFile --> GH
    FundingFile --> PAT
    FundingFile --> BMC
    FundingFile --> KF
```
**Sources:** [.github/FUNDING.yml:1-5](), [README.md:134-146]()

### Support Channels
*   **Technical Support:** Inquiries regarding bugs or suggestions should be directed to `info@hackunderway.com` [README.md:109-109]().
*   **Enterprise OSINT:** Professional workflows and Maltego-inspired visual graphs are available via the Hack Underway Enterprise Mode platform [README.md:121-130]().

For details on how to contribute or access social links, see [Contributing & Support](#6.2).

**Sources:** [README.md:108-109](), [README.md:121-140](), [.github/FUNDING.yml:1-5]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the legal framework governing the use, modification, and distribution of the SearchPhone codebase. SearchPhone is released under the **MIT License**, a permissive free software license that encourages open-source collaboration while providing a clear disclaimer of warranty.

## 1. Legal Framework

The SearchPhone project is licensed under the MIT License, with copyright held by **Hack Underway** as of 2024 [LICENSE:1-3](). This license is designed to be short and to the point, ensuring that developers and security researchers can utilize the tool in various environments—including commercial ones—with minimal restrictions.

### 1.1 Permissions
The license explicitly grants any person obtaining a copy of the software the following rights [LICENSE:5-9]():
*   **Use**: The right to run the software for any purpose.
*   **Copy**: The right to make exact duplicates of the source code.
*   **Modify**: The right to create derivative works or alter the existing logic (e.g., adding new OSINT sources).
*   **Merge/Publish**: The right to integrate the code into other projects or make it publicly available.
*   **Distribute/Sublicense**: The right to share the software with others under these terms.
*   **Sell**: The right to sell copies of the software.

### 1.2 Conditions
The MIT License imposes only one requirement: the original copyright notice and the permission notice must be included in all copies or substantial portions of the software [LICENSE:12-13]().

**Sources:**
* [LICENSE:1-13]()

---

## 2. Warranty and Liability Disclaimer

SearchPhone is provided "as is." Given the nature of OSINT tools, which rely on third-party APIs and external data sources that may change or fail, the license includes a comprehensive disclaimer to protect the authors.

### 2.1 Disclaimer of Warranty
The authors provide no warranties of any kind, whether express or implied. This includes, but is not limited to [LICENSE:15-17]():
*   **Merchantability**: No guarantee that the software is fit for a general purpose.
*   **Fitness for a Particular Purpose**: No guarantee that the software will meet specific user requirements.
*   **Non-infringement**: No guarantee that the software does not infringe on third-party intellectual property.

### 2.2 Limitation of Liability
In no event shall Hack Underway or the authors be held liable for any claim, damages, or other liability arising from the use of SearchPhone [LICENSE:17-21](). This applies to actions in contract, tort, or otherwise, stemming from the software or its dealings.

**Sources:**
* [LICENSE:15-21]()

---

## 3. License Integration Mapping

The following diagrams illustrate how the `LICENSE` file governs the entities within the SearchPhone repository and the relationship between the legal text and the code assets.

### Entity Relationship: License Scope
This diagram maps the legal "Software" definition to the specific technical components of the SearchPhone repository.

```mermaid
graph TD
    subgraph "Natural Language Space (License Terms)"
        [MIT_License] -- "Governs" --> [Software_Grant]
        [Software_Grant] -- "Grants" --> [Permissions]
        [Software_Grant] -- "Requires" --> [Attribution]
    end

    subgraph "Code Entity Space (SearchPhone Repository)"
        [Software_Grant] -.-> [search_phone.py]
        [Software_Grant] -.-> [requirements.txt]
        [Software_Grant] -.-> [reports_directory]
        
        [search_phone.py] --> [PhoneOSINT_Class]
        [search_phone.py] --> [Main_Execution_Loop]
    end

    [Attribution] -- "Must Include" --> [LICENSE_File]
    [LICENSE_File] -- "Refers to" --> [Copyright_2024_Hack_Underway]
```
**Sources:**
* [LICENSE:1-21]()

### Data Flow: Compliance and Distribution
This diagram shows the flow of the software from the repository to a third party and where the license conditions are triggered.

```mermaid
graph LR
    subgraph "Original Repository"
        [Repo_Root] --> [LICENSE_File]
        [Repo_Root] --> [Source_Code]
    end

    [Source_Code] -- "Developer Modifies/Copies" --> [Derivative_Work]
    
    subgraph "Redistribution Process"
        [Derivative_Work] -- "Publish/Sell" --> [Third_Party_User]
        [LICENSE_File] -- "Mandatory Inclusion" --> [Third_Party_User]
    end

    [Third_Party_User] -- "Bound by" --> [Disclaimer_of_Warranty]
```
**Sources:**
* [LICENSE:5-13]()
* [LICENSE:15-21]()

---

## 4. Summary Table of License Terms

| Category | Provision | Reference |
| :--- | :--- | :--- |
| **License Type** | MIT License | [LICENSE:1]() |
| **Copyright Holder** | Hack Underway | [LICENSE:3]() |
| **Effective Date** | 2024 | [LICENSE:3]() |
| **Primary Condition** | Include copyright/permission notice in all copies | [LICENSE:12-13]() |
| **Liability** | Authors are not liable for any claims or damages | [LICENSE:17-19]() |
| **Warranty** | Provided "AS IS" without any warranty | [LICENSE:15-16]() |

**Sources:**
* [LICENSE:1-21]()

---

# Page: Contributing & Support

# Contributing & Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [README.md](README.md)

</details>



This page outlines the mechanisms for community involvement, technical support, and financial sustainability for the SearchPhone project. It details the communication channels for developers and the infrastructure supporting the project's growth.

## Support Channels

Technical support, bug reports, and feature suggestions are handled through direct communication with the core development team. Users encountering issues with API integrations or report generation should utilize the official support email.

*   **Official Support Email:** `info@hackunderway.com` [README.md:109-109]()
*   **Bug Reports:** While email is preferred, the project is open to partners for collaborative development and enterprise-level support [README.md:83-83]().

### Support Workflow Data Flow
The following diagram illustrates how support requests and contributions are processed relative to the project's organizational structure.

**Figure 1: Support and Contribution Flow**
```mermaid
graph TD
    subgraph "External Contributors"
        "User" -- "Email (info@hackunderway.com)" --> "Support_Queue"
        "Developer" -- "Fork/PR" --> "GitHub_Repo"
    end

    subgraph "Hack Underway Core"
        "Support_Queue" --> "Victor_Bancayan[Victor Bancayan CEO]"
        "GitHub_Repo" --> "Code_Review"
        "Code_Review" --> "Victor_Bancayan"
    end

    subgraph "Platform Ecosystem"
        "Victor_Bancayan" -- "Feature Updates" --> "Enterprise_Mode[hackunderway.io]"
        "Victor_Bancayan" -- "OSS Updates" --> "SearchPhone_Repo"
    end
```
**Sources:** [README.md:109-109](), [README.md:117-117](), [README.md:123-126]()

## Funding & Sustainability

SearchPhone is an open-source tool maintained by **Hack Underway**. The project utilizes several funding channels to support infrastructure costs and continued development. These are centrally configured within the repository's metadata.

### Configuration
The funding channels are defined in the `.github/FUNDING.yml` file, which enables the "Sponsor" button on the GitHub repository interface.

| Platform | Handle/URL | File Reference |
| :--- | :--- | :--- |
| **GitHub Sponsors** | `HackUnderway` | [.github/FUNDING.yml:1-1]() |
| **Patreon** | `HackUnderway` | [.github/FUNDING.yml:2-2]() |
| **Buy Me a Coffee** | `hackunderway` | [.github/FUNDING.yml:3-3]() |
| **Ko-fi** | `hackunderway` | [.github/FUNDING.yml:4-4]() |
| **Custom (Direct)** | `https://hackunderway.io` | [.github/FUNDING.yml:5-5]() |

**Sources:** [.github/FUNDING.yml:1-5](), [README.md:134-134](), [README.md:146-146]()

## Project Leadership & Social Presence

The project is led by **Victor Bancayan**, CEO of Hack Underway [README.md:117-117](). The author maintains a presence across multiple platforms for community engagement and OSINT education.

### Social Profiles
*   **Facebook:** [JeyZetaOficial](https://www.facebook.com/JeyZetaOficial) [README.md:136-136]()
*   **YouTube:** [@JeyZetaOficial](https://www.youtube.com/@JeyZetaOficial) [README.md:137-137]()
*   **Twitter/X:** [@JeyZetaOficial](https://x.com/JeyZetaOficial) [README.md:138-138]()
*   **Instagram:** [@hackunderway](https://instagram.com/hackunderway) [README.md:139-139]()
*   **TryHackMe:** [JeyZeta](https://tryhackme.com/p/JeyZeta) [README.md:140-140]()

## Enterprise Mode OSINT Platform

For professional environments requiring advanced visualization and automated workflows, the project links to the **Enterprise Mode** platform.

*   **Platform URL:** `https://hackunderway.io` [README.md:123-126]()
*   **Features:** Maltego-inspired interface, visual graphs, and professional OSINT workflows [README.md:129-129]().

### Entity Mapping: Community to Code
This diagram maps the public-facing community entities to the specific configuration files and metadata within the SearchPhone codebase.

**Figure 2: Community Metadata Mapping**
```mermaid
graph LR
    subgraph "Public Interface"
        "GitHub_Sponsor_Button[GitHub Sponsor Button]"
        "README_Badges[README Badges]"
        "Support_Contact[info@hackunderway.com]"
    end

    subgraph "Codebase Entities"
        "FUNDING_yml[.github/FUNDING.yml]"
        "README_md[README.md]"
    end

    "GitHub_Sponsor_Button" -- "Reads Config" --> "FUNDING_yml"
    "README_Badges" -- "Defined In" --> "README_md"
    "Support_Contact" -- "Documented In" --> "README_md"
    
    "FUNDING_yml" -- "github: [HackUnderway]" --> "GitHub_Sponsor_Button"
    "README_md" -- "Line 109" --> "Support_Contact"
```
**Sources:** [.github/FUNDING.yml:1-5](), [README.md:109-109](), [README.md:134-140]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [example.env](example.env)
- [requirements.txt](requirements.txt)
- [search_phone.py](search_phone.py)

</details>



This page provides definitions for codebase-specific terms, OSINT (Open Source Intelligence) jargon, and technical abbreviations used throughout the **SearchPhone** project. It serves as a reference for onboarding engineers to understand how these concepts are mapped to the implementation.

## Technical Terms & OSINT Jargon

### E.164
The international telephone numbering plan that ensures each device on the PSTN has a globally unique number. SearchPhone uses this format as the primary key for lookups.
*   **Implementation:** The `validate_phone` method uses `phonenumbers.format_number` with `phonenumbers.PhoneNumberFormat.E164` to normalize inputs [search_phone.py:75-90]().

### Infostealer Intelligence
A category of OSINT focused on data exfiltrated by malware (stealers) such as RedLine or Raccoon. SearchPhone queries the Hudson Rock Cavalier API to identify if a phone number is linked to compromised credentials or infected machines.
*   **Implementation:** Handled by the `check_hudsonrock` method [search_phone.py:120-160]().

### OSINT (Open Source Intelligence)
The practice of collecting and analyzing data from publicly available sources. SearchPhone automates this by aggregating data from Google, GitHub, Reddit, and DuckDuckGo.
*   **Implementation:** The `PhoneOSINT` class orchestrates these searches [search_phone.py:51-68]().

### Parallel Processing (Concurrency)
To minimize latency when querying multiple APIs, SearchPhone executes network requests simultaneously rather than sequentially.
*   **Implementation:** Utilizes `concurrent.futures.ThreadPoolExecutor` with a `max_workers=6` limit within the `analyze_phone` method [search_phone.py:380-410]().

---

## API & Integration Definitions

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Numverify** | A REST API providing carrier and line type (mobile/landline) validation. | `check_numverify` [search_phone.py:94-118]() |
| **SerpAPI** | A proxy service used to scrape Google Search results without being blocked. | `search_google` [search_phone.py:162-198]() |
| **Hudson Rock** | A cybercrime intelligence platform used here to check for malware compromises. | `check_hudsonrock` [search_phone.py:120-160]() |
| **libphonenumber** | Google's common Java, C++, and JavaScript library for parsing/formatting phone numbers. | `phonenumbers` import [search_phone.py:12-13]() |

---

## Code Entity Mapping

The following diagrams bridge the gap between high-level OSINT concepts and the specific Python entities in the codebase.

### Data Flow: From Input to Result Object
This diagram shows how a raw input string is transformed into the `self.results` dictionary schema.

```mermaid
graph TD
    "Input String" --> "validate_phone()"
    subgraph "Normalization Phase"
        "validate_phone()" --> "[phonenumbers.parse]"
        "[phonenumbers.parse]" --> "E.164 Format"
    end
    "E.164 Format" --> "analyze_phone()"
    subgraph "Data Acquisition (ThreadPoolExecutor)"
        "analyze_phone()" --> "check_numverify()"
        "analyze_phone()" --> "check_hudsonrock()"
        "analyze_phone()" --> "search_google()"
        "analyze_phone()" --> "search_github()"
    end
    "check_numverify()" --> "self.results['numverify']"
    "check_hudsonrock()" --> "self.results['hudsonrock']"
    "search_google()" --> "self.results['google']"
    "search_github()" --> "self.results['github']"
    
    style "self.results['numverify']" stroke-dasharray: 5 5
    style "self.results['hudsonrock']" stroke-dasharray: 5 5
```
**Sources:** [search_phone.py:60-68](), [search_phone.py:75-92](), [search_phone.py:380-410]()

### Reporting & Sanitization Logic
This diagram illustrates the transition from raw API data to a persistent PDF report, highlighting the sanitization required for the `fpdf2` library.

```mermaid
graph LR
    subgraph "Data Persistence"
        "self.results" --> "export_results()"
        "export_results()" --> "JSON File"
        "self.results" --> "export_pdf()"
    end
    
    subgraph "PDF Generation Pipeline"
        "export_pdf()" --> "clean_text()"
        "clean_text()" --> "FPDF.cell()"
        "FPDF.cell()" --> "PDF File"
    end

    subgraph "Sanitization"
        "clean_text()" -- "Removes Emojis" --> "Latin-1 Compatible String"
    end
```
**Sources:** [search_phone.py:428-442](), [search_phone.py:444-550](), [search_phone.py:445-449]()

---

## Technical Abbreviations

*   **API**: Application Programming Interface. Used to communicate with Numverify, SerpAPI, GitHub, and Hudson Rock.
*   **ASCII**: American Standard Code for Information Interchange. Used for the tool's branding in the terminal [search_phone.py:33-49]().
*   **JSON**: JavaScript Object Notation. The primary format for exporting gathered data [search_phone.py:428-442]().
*   **PDF**: Portable Document Format. The format used for generating final OSINT reports via the `fpdf2` library [search_phone.py:444-550]().
*   **UTF-8**: Unicode Transformation Format – 8-bit. The encoding used for web responses, which is sanitized to Latin-1 for PDF generation [search_phone.py:445-449]().

**Sources:** [search_phone.py:33-49](), [search_phone.py:428-442](), [search_phone.py:444-550](), [search_phone.py:445-449](), [README.md:33-38]()