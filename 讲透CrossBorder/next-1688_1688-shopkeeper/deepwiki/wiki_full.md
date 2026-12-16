# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



The `1688-shopkeeper` is a specialized AI-agent skill designed to bridge the gap between the 1688 wholesale marketplace and downstream e-commerce platforms like Douyin, Pinduoduo, Xiaohongshu, and Taobao. It functions as an automated "shop manager" that allows users to source products, analyze market trends, and publish listings directly via natural language or CLI commands.

As part of the **OpenClaw** ecosystem, it provides a unified interface for AI agents to perform complex e-commerce operations that typically require manual effort in multiple dashboards [SKILL.md:1-8]().

## Core Value Proposition

- **Sourcing & Selection**: Search for high-quality sources on 1688 with platform-specific filters (e.g., "dropshipping-friendly").
- **Automated Publishing (铺货)**: One-click synchronization of product data to bound downstream retail stores [README.md:9-12]().
- **Market Intelligence**: Real-time access to business opportunity hotlists and industry trend analysis [SKILL.md:43-45]().
- **Operational Automation**: Generation of daily shop performance reports and AI-driven selection suggestions [SKILL.md:6-7]().

## System Context

The following diagram illustrates how `1688-shopkeeper` bridges the user's natural language intent with the 1688 API and downstream store platforms.

**Bridge: Intent to Execution**
```mermaid
graph TD
    User["User Intent (Natural Language)"] --> Agent["AI Agent (Claw/OpenClaw)"]
    Agent -- "Executes Command" --> CLI["cli.py (Entrypoint)"]
    
    subgraph "1688-shopkeeper Skill"
        CLI --> Discovery["_discover_capabilities()"]
        Discovery --> Capabilities["Capabilities (search, publish, etc.)"]
        Capabilities --> HTTP["_http.py (api_post)"]
        HTTP --> Auth["_auth.py (HMAC Signing)"]
    end
    
    Auth -- "Signed Request" --> Gateway["1688 API Gateway"]
    Gateway --> Sourcing["1688 Sourcing API"]
    Gateway --> Downstream["Downstream Platforms (Douyin/PDD/etc.)"]
```
Sources: [cli.py:1-50](), [SKILL.md:13-27](), [scripts/_http.py:1-20](), [scripts/_auth.py:1-15]()

## Key Code Entities

The codebase is structured around a central CLI that dynamically loads "capabilities". Each capability represents a specific business domain.

| Code Entity | Role | File Path |
|:---|:---|:---|
| `cli.py` | The unified entrypoint for all operations. | [cli.py:1-10]() |
| `scripts/_auth.py` | Handles HMAC-SHA256 request signing using the `ALI_1688_AK`. | [scripts/_auth.py:1-10]() |
| `scripts/_http.py` | Low-level HTTP client with retry logic and error mapping. | [scripts/_http.py:1-15]() |
| `capabilities/` | Directory containing modular logic for search, publish, and reports. | [scripts/capabilities/]() |
| `openclaw.json` | Local configuration file for storing the Access Key (AK). | [scripts/_const.py:10-20]() |

**Code Entity Map: Request Lifecycle**
```mermaid
graph LR
    subgraph "Input Layer"
        CMD["cli.py"]
    end

    subgraph "Logic Layer"
        SERVICE["capabilities/.../service.py"]
        OUT["_output.py"]
    end

    subgraph "Infrastructure Layer"
        HTTP["_http.py:api_post"]
        AUTH["_auth.py:sign_request"]
        CONST["_const.py:CHANNEL_MAP"]
    end

    CMD --> SERVICE
    SERVICE --> HTTP
    HTTP --> AUTH
    HTTP --> CONST
    SERVICE --> OUT
```
Sources: [cli.py:15-30](), [scripts/_http.py:10-40](), [scripts/_auth.py:20-50](), [scripts/_const.py:1-30]()

## Wiki Section Map

### [Getting Started](#1.1)
Step-by-step guide for new users. Covers environment prerequisites (Python 3), installation via Git, and the critical process of obtaining an Access Key (AK) from the **1688 AI App** to link your identity [README.md:15-31]().

### [System Architecture](#1.2)
Explains the technical design of the skill. This includes how `cli.py` uses dynamic discovery to route commands, the standard JSON output contract (`success`, `markdown`, `data`), and the security model governing "Read" vs "Write" operations [SKILL.md:29-59]().

### [Core Infrastructure](#2)
Deep dive into the shared utilities that power all capabilities, such as the HMAC signing pipeline in `_auth.py`, the retry logic in `_http.py`, and the global constants (like `CHANNEL_MAP`) defined in `_const.py`.

### [CLI Entrypoint & Capability System](#3)
Detailed documentation for every available command:
- **Sourcing**: `search`, `prod_detail`.
- **Operations**: `shops`, `publish`.
- **Insights**: `opportunities`, `trend`, `shop_daily`.
- **Maintenance**: `configure`, `check`.

### [Data Contracts & Inter-Capability Communication](#4)
Explains how data flows between commands—for example, how a `data_id` from a `search` result is passed to the `publish` command to initiate a listing [SKILL.md:37-38]().

### [E-commerce Operations Guide](#5)
A knowledge base for the AI agent (and developers) regarding operational best practices, including pricing strategies, platform selection (Douyin vs. Pinduoduo), and fulfillment logistics [SKILL.md:97-110]().

---
**Sources:**
- [SKILL.md:1-111]()
- [README.md:1-89]()
- [cli.py:1-10]()
- [scripts/_const.py:1-30]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [scripts/capabilities/configure/cmd.py](scripts/capabilities/configure/cmd.py)

</details>



This guide provides a step-by-step walkthrough for setting up the `1688-shopkeeper` toolset. It covers environment preparation, installation, credential acquisition, and initial configuration to enable AI-driven product sourcing and publishing.

## Prerequisites

Before installing the tool, ensure your environment meets the following requirements:
*   **Python 3.6+**: The CLI entrypoint `cli.py` requires a standard Python 3 interpreter [README.md:44-46]().
*   **Requests Library**: The core HTTP communication layer depends on `requests>=2.28.0` [requirements.txt:1-1]().
*   **1688 AI App**: Required for obtaining an Access Key (AK) and binding downstream shops (Douyin, Pinduoduo, Taobao, Xiaohongshu) [README.md:23-27, 66-73]().

## Installation

The tool is designed to be installed as a "Skill" within the OpenClaw/AI-agent ecosystem, but it can also be cloned manually for CLI usage.

### Option 1: AI Agent Installation
If you are using an OpenClaw-compatible AI agent, you can trigger an automated installation by providing the repository URL:
```text
请帮我安装这个 skill：https://github.com/next-1688/1688-shopkeeper.git
```
Sources: [README.md:15-21]()

### Option 2: Manual Git Installation
For developers or CLI-only users:
1.  Clone the repository:
    ```bash
    git clone https://github.com/next-1688/1688-shopkeeper.git
    cd 1688-shopkeeper
    ```
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
Sources: [README.md:15-21](), [requirements.txt:1-1]()

---

## Obtaining an Access Key (AK)

The Access Key (AK) is the primary credential used to sign requests to the 1688 gateway.

1.  Download the **1688 AI App** via the official link [README.md:25-25]().
2.  Navigate to the homepage and select the "一键部署开店Claw" (One-click deployment) option [README.md:26-26]().
3.  Copy the generated **AK (Access Key)** from the interface [README.md:27-27]().

---

## Configuration and Connectivity

Once the AK is obtained, it must be persisted so the CLI and AI agent can authenticate.

### 1. Run `configure`
Use the `configure` command to save your AK. The system attempts to write to the OpenClaw Gateway first, falling back to a local configuration file if the gateway is unavailable [scripts/capabilities/configure/cmd.py:45-46]().

```bash
python3 cli.py configure YOUR_AK_HERE
```

### 2. Run `check`
Verify that the configuration is correctly recognized and that the AK is valid.
```bash
python3 cli.py check
```

### Configuration Logic Flow
The following diagram illustrates how the `configure` command handles credential persistence and how the system resolves existing configurations.

**Configuration Persistence Logic**
```mermaid
graph TD
    Start["cli.py configure [AK]"] --> CheckExisting["check_existing_config()"]
    CheckExisting --> NoArg{AK provided?}
    
    NoArg -- "No" --> ShowStatus["Display masked AK & Source"]
    NoArg -- "Yes" --> Validate["validate_ak(ak)"]
    
    Validate -- "Invalid" --> PrintError["print_output(success=False)"]
    Validate -- "Valid" --> TryGateway["configure_via_gateway(ak)"]
    
    TryGateway -- "Success" --> Finalize["print_output(success=True)"]
    TryGateway -- "Fail" --> TryFile["configure_via_file(ak)"]
    
    TryFile -- "Success" --> Finalize
    TryFile -- "Fail" --> WriteError["Print Write Error"]

    subgraph "Code Entities"
    CheckExisting["service.check_existing_config"]
    Validate["service.validate_ak"]
    TryGateway["service.configure_via_gateway"]
    TryFile["service.configure_via_file"]
    end
```
Sources: [scripts/capabilities/configure/cmd.py:24-59](), [scripts/capabilities/configure/cmd.py:13-15]()

---

## Verification

After configuration, verify connectivity by listing bound shops. This ensures the AK is valid and the network can reach the 1688 API.

```bash
python3 cli.py shops
```

### System Initialization Data Flow
The diagram below shows the relationship between the CLI entrypoint, the configuration service, and the external 1688 environment.

**Initialization and Connectivity Flow**
```mermaid
sequenceDiagram
    participant User
    participant CLI as "cli.py"
    participant Config as "capabilities/configure/service.py"
    participant Output as "_output.py"
    participant App as "1688 AI App"

    User->>App: Retrieve AK
    App-->>User: AK String
    User->>CLI: configure <AK>
    CLI->>Config: validate_ak(ak)
    Config-->>CLI: valid: bool
    CLI->>Config: configure_via_gateway(ak)
    Note over Config: Writes to openclaw.json
    CLI->>Output: print_output()
    Output-->>User: JSON Response (Success)
    
    User->>CLI: shops
    CLI->>CLI: _discover_capabilities()
    Note right of CLI: Loads shops command
    CLI->>User: JSON List of Shops
```
Sources: [cli.py:44-64](), [scripts/capabilities/configure/cmd.py:24-59](), [README.md:23-30]()

### Command Reference Summary
| Command | Purpose | Usage Example |
| :--- | :--- | :--- |
| `configure` | Sets the Access Key | `python3 cli.py configure AK_123` |
| `check` | Verifies current config | `python3 cli.py check` |
| `shops` | Lists bound stores | `python3 cli.py shops` |

Sources: [README.md:52-62]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [cli.py](cli.py)
- [scripts/_auth.py](scripts/_auth.py)
- [scripts/_const.py](scripts/_const.py)

</details>



The **1688-shopkeeper** system is designed as a modular CLI-based toolset that bridges the gap between the 1688 ecosystem and AI agents. It provides a structured interface for product sourcing, shop management, and business intelligence, ensuring that AI agents can execute complex e-commerce workflows with deterministic outcomes.

## Core Design Principles

1.  **Unified Entrypoint**: All interactions flow through a single `cli.py` script [cli.py:1-25]().
2.  **Dynamic Discovery**: Capabilities are decoupled from the core, allowing for plug-and-play functionality [cli.py:36-56]().
3.  **JSON-First Contract**: Every command returns a standardized JSON object containing both machine-readable data and human-readable Markdown [SKILL.md:29-30]().
4.  **Stateless Execution**: The system relies on local filesystem persistence and environment variables for state, making it compatible with transient agent environments [scripts/_const.py:35-59]().

## System Flow: Natural Language to Code Execution

The following diagram illustrates how a user's natural language request is transformed into a structured API call and eventually processed by the codebase.

**User Request to Code Mapping**
```mermaid
graph TD
    User["User: '帮我找1688上的露营椅'"] -- "Intent Match" --> Agent["AI Agent (OpenClaw)"]
    Agent -- "Executes Command" --> CLI["cli.py"]
    
    subgraph "Code Entity Space"
        CLI -- "_discover_capabilities()" --> Discovery["Capability Registry"]
        Discovery -- "Imports" --> SearchCmd["capabilities.search.cmd"]
        SearchCmd -- "Calls" --> SearchService["capabilities.search.service.search_products"]
        SearchService -- "Signs Request" --> Auth["_auth.py:build_signature"]
        Auth -- "HTTP POST" --> API["1688 Gateway API"]
    end
    
    API -- "JSON Response" --> SearchService
    SearchService -- "Data Normalization" --> SearchCmd
    SearchCmd -- "JSON Output Contract" --> Agent
    Agent -- "Renders Markdown" --> User
```
Sources: [cli.py:36-56](), [SKILL.md:13-27](), [scripts/_auth.py:110-177]()

## Dynamic Capability Discovery

The system uses a decentralized architecture where each "capability" (e.g., `search`, `publish`, `shop_daily`) resides in its own directory within `scripts/capabilities/`. 

The `cli.py` entrypoint performs the following steps:
1.  **Scanning**: Iterates through the `scripts/capabilities/` directory [cli.py:39-44]().
2.  **Registration**: Looks for a `cmd.py` file in each subdirectory and imports it [cli.py:45-50]().
3.  **Routing**: Maps the command name (defined by `COMMAND_NAME` in the module) to the module path [cli.py:51-52]().

This allows developers to add new features without modifying the core CLI logic.

Sources: [cli.py:36-56](), [cli.py:77-90]()

## Data Flow & Authentication

The system implements a rigorous HMAC-SHA256 signing process to secure communication with the 1688 Gateway. 

**Authentication and Data Flow**
```mermaid
sequenceDiagram
    participant Agent as AI Agent
    participant CLI as cli.py
    participant Auth as _auth.py
    participant HTTP as _http.py
    participant API as 1688 Gateway

    Agent->>CLI: python3 cli.py search --query "..."
    CLI->>Auth: get_auth_headers(method, uri, body)
    Auth->>Auth: get_ak_from_env()
    Note over Auth: Checks ALI_1688_AK or openclaw.json
    Auth->>Auth: build_signature()
    Note over Auth: Canonicalize headers (x-csk-*) & URI
    Auth-->>CLI: Signed Headers
    CLI->>HTTP: api_post(path, payload)
    HTTP->>API: POST /1688claw/skill/...
    API-->>HTTP: 200 OK / Error
    HTTP-->>CLI: Response Data
    CLI-->>Agent: {"success": true, "markdown": "...", "data": {...}}
```
Sources: [scripts/_auth.py:62-67](), [scripts/_auth.py:110-177](), [scripts/_auth.py:180-204](), [SKILL.md:29-30]()

## The Output Contract

To ensure compatibility with AI agents, every capability must adhere to a strict output schema:

| Field | Type | Description |
| :--- | :--- | :--- |
| `success` | `boolean` | Indicates if the operation completed without fatal errors [SKILL.md:29](). |
| `markdown` | `string` | Human-readable summary or error message. Agents are instructed to display this directly [SKILL.md:30](). |
| `data` | `object` | Structured results (e.g., product lists, shop details) for the agent to process [SKILL.md:29](). |

### Error Handling Strategy
When `success` is `false`, the system provides specific markdown keywords (e.g., "AK 未配置", "429") that trigger the agent to execute recovery flows, such as guiding the user to configure their Access Key [SKILL.md:60-75]().

## Persistence and Workspace

The system maintains state using a structured filesystem hierarchy defined in `scripts/_const.py`. This ensures that data from one command (like `search`) can be consumed by another (like `publish`) via a `data_id` [scripts/_const.py:56-58]().

*   **Config Path**: `~/.openclaw/openclaw.json` [scripts/_const.py:40-42]().
*   **Search Snapshots**: `WORKSPACE_DIR/1688-skill-data/products` [scripts/_const.py:56]().
*   **Publish Records**: `WORKSPACE_DIR/1688-skill-data/publish` [scripts/_const.py:58]().

Sources: [scripts/_const.py:35-59](), [SKILL.md:37]()

---

# Page: Core Infrastructure

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli.py](cli.py)
- [scripts/_auth.py](scripts/_auth.py)
- [scripts/_const.py](scripts/_const.py)
- [scripts/_errors.py](scripts/_errors.py)
- [scripts/_http.py](scripts/_http.py)
- [scripts/_output.py](scripts/_output.py)

</details>



The **Core Infrastructure** provides the shared technical building blocks that underpin all capabilities in the `1688-shopkeeper` system. These internal modules handle cross-cutting concerns such as authentication, secure network communication, standardized error reporting, and global configuration management. By centralizing these functions, the system ensures consistent behavior across different operational tools like searching, publishing, and reporting.

### System Infrastructure Overview

The infrastructure is designed as a layered stack where high-level capabilities (e.g., `search`, `publish`) interact with the 1688 API through a unified HTTP client that automatically handles security and error translation.

#### Code-to-System Mapping
The following diagram illustrates how specific code entities fulfill infrastructure roles.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Authentication"]
        B["Network Communication"]
        C["Error Handling"]
        D["Configuration"]
    end

    subgraph "Code Entity Space"
        A --> E["scripts/_auth.py"]
        B --> F["scripts/_http.py"]
        C --> G["scripts/_errors.py"]
        D --> H["scripts/_const.py"]
        
        E --> E1["build_signature()"]
        F --> F1["api_post()"]
        G --> G1["SkillError Class"]
        H --> H1["WORKSPACE_DIR"]
    end
```
Sources: [scripts/_auth.py:1-5](), [scripts/_http.py:1-8](), [scripts/_errors.py:1-7](), [scripts/_const.py:1-6]()

---

### Authentication & Request Signing
The authentication system manages the **Access Key (AK)** required to communicate with the 1688 AI Next Gateway. It implements a HMAC-SHA256 signing pipeline to ensure request integrity and authenticity.

*   **Credential Loading**: The system retrieves the AK from the `ALI_1688_AK` environment variable or falls back to the `openclaw.json` configuration file [scripts/_auth.py:62-67]().
*   **Signing Pipeline**: Every request is signed using a canonicalization process that includes the HTTP method, URI, content MD5, and specific `x-csk-*` headers [scripts/_auth.py:110-177]().

For details, see [Authentication & Request Signing](#2.1).

Sources: [scripts/_auth.py:19-44](), [scripts/_auth.py:110-177](), [scripts/_const.py:40-42]()

---

### HTTP Client & Error Handling
All API interactions are routed through a centralized HTTP client that manages the lifecycle of a request, including retries and error mapping.

*   **HTTP Client**: The `api_post` function serves as the primary interface, injecting authentication headers and handling JSON serialization [scripts/_http.py:91-127]().
*   **Retry Logic**: Implements exponential backoff for network-level failures (Connection/Timeout) [scripts/_http.py:31-51]().
*   **Error Hierarchy**: Maps HTTP status codes and business logic failures into a unified `SkillError` hierarchy, including `AuthError`, `ParamError`, `RateLimitError`, and `ServiceError` [scripts/_errors.py:10-46]().

For details, see [HTTP Client & Error Handling](#2.2).

Sources: [scripts/_http.py:91-127](), [scripts/_http.py:31-51](), [scripts/_errors.py:10-46]()

---

### Global Constants & Workspace Configuration
The system uses a centralized configuration registry to maintain environment consistency and data persistence paths.

*   **Workspace Resolution**: The `WORKSPACE_DIR` is determined via a priority chain: `OPENCLAW_WORKSPACE_DIR` environment variable → Legacy path → Default path [scripts/_const.py:52-54]().
*   **Data Directories**: Standardized sub-directories are defined for search snapshots, product details, and publishing logs [scripts/_const.py:56-58]().
*   **Channel Mapping**: A definitive `CHANNEL_MAP` translates user-friendly platform names (e.g., "淘宝") into API-compatible identifiers (e.g., "thyny") [scripts/_const.py:12-26]().

For details, see [Global Constants & Workspace Configuration](#2.3).

Sources: [scripts/_const.py:12-26](), [scripts/_const.py:52-58]()

---

### Output Formatting
To ensure compatibility with AI agents and CLI users, all outputs follow a strict JSON contract defined in `scripts/_output.py`.

| Field | Type | Description |
| :--- | :--- | :--- |
| `success` | boolean | Indicates if the operation completed without errors. |
| `markdown` | string | Human-readable summary or report. |
| `data` | object | Structured payload for programmatic consumption. |

The `print_error` utility ensures that exceptions are caught and presented in this standard format, providing actionable advice such as suggesting the `configure` command upon authentication failure [scripts/_output.py:22-32]().

#### Infrastructure Interaction Flow
The following diagram demonstrates the flow of a single command execution through the core infrastructure.

```mermaid
sequenceDiagram
    participant CLI as "cli.py"
    participant CMD as "Capability (cmd.py)"
    participant SVC as "Service (service.py)"
    participant HTTP as "scripts/_http.py"
    participant AUTH as "scripts/_auth.py"
    participant OUT as "scripts/_output.py"

    CLI->>CMD: main()
    CMD->>SVC: call_logic()
    SVC->>HTTP: api_post(path, body)
    HTTP->>AUTH: get_auth_headers(method, path, body)
    AUTH-->>HTTP: Signed Headers (x-csk-sign)
    HTTP->>HTTP: _with_retry (Backoff)
    HTTP-->>SVC: Model Data (JSON)
    SVC-->>CMD: Result Object
    CMD->>OUT: print_output(success, markdown, data)
    Note over CMD,OUT: Standardizes JSON for Agent
```
Sources: [cli.py:77-91](), [scripts/_http.py:91-127](), [scripts/_auth.py:180-204](), [scripts/_output.py:17-19]()

---

### Child Pages
*   [Authentication & Request Signing](#2.1)
*   [HTTP Client & Error Handling](#2.2)
*   [Global Constants & Workspace Configuration](#2.3)

---

# Page: Authentication & Request Signing

# Authentication & Request Signing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli.py](cli.py)
- [scripts/_auth.py](scripts/_auth.py)
- [scripts/_const.py](scripts/_const.py)

</details>



The `1688-shopkeeper` utilizes a custom HMAC-SHA256 signing mechanism to authenticate requests against the 1688 AI Skill Gateway. This system ensures data integrity and prevents replay attacks through a combination of canonicalized resources, custom headers, and a multi-source credential loading strategy.

## Credential Resolution

The system relies on an **Access Key (AK)** which consists of an `AccessKeyID` and an `AccessKeySecret`. These are extracted from a single raw string provided by the 1688 AI App.

### Credential Fallback Chain
The `get_ak_from_env` function implements a fallback mechanism to ensure credentials can be retrieved even if the environment has not been refreshed [scripts/_auth.py:62-67]().

1.  **Environment Variable**: The system first checks for `ALI_1688_AK` [scripts/_auth.py:64]().
2.  **Configuration File**: If the environment variable is missing, it reads from `openclaw.json` located at `OPENCLAW_CONFIG_PATH` [scripts/_auth.py:47-60]().
3.  **Path Resolution**: `OPENCLAW_CONFIG_PATH` is determined by the `OPENCLAW_CONFIG_DIR` environment variable, defaulting to `~/.openclaw/openclaw.json` [scripts/_const.py:39-42]().

### AK Parsing Logic
The raw AK string is a concatenated value where the first 32 characters represent the `AccessKeySecret` and the remaining characters represent the `AccessKeyID` [scripts/_auth.py:40-42](). The function `extract_ak_keys` also attempts to URL-safe Base64 decode the input if possible [scripts/_auth.py:29-35]().

### Credential Data Flow
The following diagram illustrates how credentials flow from storage to the signing engine.

**Credential Loading and Parsing**
```mermaid
graph TD
    subgraph "Storage Layer"
        ENV["os.environ['ALI_1688_AK']"]
        JSON["openclaw.json"]
    end

    subgraph "Auth Logic (scripts/_auth.py)"
        GET_AK["get_ak_from_env()"]
        RAW_CFG["_get_ak_raw_from_config()"]
        EXTRACT["extract_ak_keys()"]
    end

    ENV --> GET_AK
    JSON --> RAW_CFG
    RAW_CFG --> GET_AK
    GET_AK --> EXTRACT
    EXTRACT -->|"(secret, id)"| BUILD["build_signature()"]
```
Sources: [scripts/_auth.py:19-68](), [scripts/_const.py:39-42]()

---

## The Signing Pipeline

Every request to the 1688 API must include a set of `x-csk-*` headers and a signature generated via HMAC-SHA256.

### 1. Canonicalization
Before signing, components of the request are normalized to ensure consistency:
*   **Body MD5**: The request body is hashed using MD5 and then Base64 encoded [scripts/_auth.py:70-75]().
*   **Resource Normalization**: The `get_canonicalized_resource` function parses the URI, sorts query parameters alphabetically by key, and URL-encodes values [scripts/_auth.py:78-107]().
*   **Header Normalization**: Custom `x-csk-*` headers are sorted by key and converted to a lowercase string format: `key:value\n` [scripts/_auth.py:147-151]().

### 2. Constructing the String-To-Sign
The "String-To-Sign" is a multi-line string composed of specific request metadata [scripts/_auth.py:153-160]():
1.  HTTP Method (e.g., `POST`)
2.  Content-MD5
3.  Content-Type (fixed as `application/json`)
4.  Timestamp
5.  Canonicalized `x-csk-*` Headers
6.  Canonicalized Resource (Path + Sorted Query)

### 3. Signature Generation
The signature is generated by applying the `AccessKeySecret` to the String-To-Sign using HMAC-SHA256, then Base64 encoding the result [scripts/_auth.py:162-168]().

### Authentication Header Structure
| Header | Description | Source |
| :--- | :--- | :--- |
| `x-csk-ak` | The AccessKeyID | [scripts/_auth.py:139]() |
| `x-csk-time` | Unix timestamp (seconds) | [scripts/_auth.py:133]() |
| `x-csk-nonce` | Random 8-character string | [scripts/_auth.py:134]() |
| `x-csk-content-md5` | Base64(MD5(body)) | [scripts/_auth.py:135]() |
| `x-csk-version` | Skill version (from `_const.py`) | [scripts/_const.py:29]() |
| `x-csk-sign` | The calculated HMAC signature | [scripts/_auth.py:173]() |

**Signing Process Flow**
```mermaid
graph TD
    subgraph "Input Data"
        METHOD["HTTP Method"]
        URI["Request URI"]
        BODY["JSON Body"]
        AK_S["AccessKeySecret"]
    end

    subgraph "Normalization (scripts/_auth.py)"
        C_RES["get_canonicalized_resource()"]
        C_MD5["get_content_md5()"]
        C_HDR["CanonicalizedHeaders"]
    end

    subgraph "Signature (scripts/_auth.py)"
        S2S["String-To-Sign"]
        HMAC["HMAC-SHA256"]
        B64["Base64 Encode"]
    end

    URI --> C_RES
    BODY --> C_MD5
    C_MD5 --> S2S
    C_RES --> S2S
    C_HDR --> S2S
    METHOD --> S2S
    
    S2S --> HMAC
    AK_S --> HMAC
    HMAC --> B64
    B64 -->|"x-csk-sign"| HEADERS["Final Headers"]
```
Sources: [scripts/_auth.py:110-177](), [scripts/_const.py:29]()

---

## Global Constants and Environment

Authentication behavior is influenced by constants defined in `_const.py`.

### Configuration and Workspace
The authentication module relies on the following paths and constants:
*   **`SKILL_VERSION`**: Included in `x-csk-version` header to track client versions [scripts/_const.py:29]().
*   **`OPENCLAW_CONFIG_PATH`**: The source of truth for the `openclaw.json` file used in the fallback chain [scripts/_const.py:40-42]().
*   **`WORKSPACE_DIR`**: While not directly used in signing, it determines where search snapshots and publish logs are stored, which are often used in the same request lifecycle [scripts/_const.py:52-54]().

### Authority for Channels
The `CHANNEL_MAP` constant provides the authoritative mapping between user-friendly names (e.g., "taobao") and API-required channel identifiers (e.g., "thyny") [scripts/_const.py:12-26](). These identifiers are frequently part of the request body or URI that must be signed.

Sources: [scripts/_const.py:8-54]()

---

# Page: HTTP Client & Error Handling

# HTTP Client & Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/_errors.py](scripts/_errors.py)
- [scripts/_http.py](scripts/_http.py)
- [scripts/_output.py](scripts/_output.py)

</details>



This section details the infrastructure used for communicating with the 1688 AI Gateway. It covers the centralized HTTP client, the exponential backoff retry mechanism, the mapping of remote API responses to local exceptions, and the standardized output format required for AI agent consumption.

## Unified Error Hierarchy

The system employs a custom exception hierarchy defined in `scripts/_errors.py`. This hierarchy allows the service layer to propagate specific failure reasons to the CLI layer, which then translates them into a standardized JSON response for the calling agent.

### SkillError Classes

| Class | HTTP Equivalent | Description |
| :--- | :--- | :--- |
| `SkillError` | 500 | The base class for all capability-related exceptions [[scripts/_errors.py:10-18]](). |
| `AuthError` | 401 | Raised when the Access Key (AK) is missing, invalid, or the signature fails [[scripts/_errors.py:20-25]](). |
| `ParamError` | 400 | Raised when request parameters are malformed or invalid [[scripts/_errors.py:27-31]](). |
| `RateLimitError` | 429 | Raised when the gateway triggers frequency limiting [[scripts/_errors.py:34-38]](). |
| `ServiceError` | 500 | Raised for internal server errors or network-level failures [[scripts/_errors.py:41-45]](). |

**Sources:** `scripts/_errors.py`

---

## HTTP Client Implementation

The `api_post` function in `scripts/_http.py` is the primary entry point for all 1688 API interactions. It abstracts away signature injection, JSON serialization, and error normalization [[scripts/_http.py:91-105]]().

### Request Lifecycle and Error Mapping

The client handles two types of errors:
1.  **Transport/HTTP Errors**: Handled by `_handle_http_error`, mapping standard status codes (401, 429, 400) to `SkillError` types [[scripts/_http.py:56-66]]().
2.  **Business Logic Errors**: Handled by `_handle_biz_error`. These occur when the HTTP status is 200 but the response body contains `success: false`. The function uses regex to extract error codes from the `msgCode` field [[scripts/_http.py:68-85]]().

### Retry Logic with Exponential Backoff

Network-level exceptions (`ConnectionError`, `Timeout`) are automatically retried using the `_with_retry` decorator [[scripts/_http.py:31-51]]().

*   **Max Retries**: 3 [[scripts/_http.py:25]]().
*   **Backoff Formula**: `min(RETRY_DELAY_BASE * (2 ** attempt), 10)` [[scripts/_http.py:44]]().
*   **Behavior**: Only retries transport-layer issues; business errors (like `AuthError`) are propagated immediately to avoid unnecessary calls [[scripts/_http.py:32]]().

### Natural Language Space to Code Entity Space: HTTP Request Flow

The following diagram illustrates how a high-level capability request (e.g., "Search for products") flows through the technical entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Search for hoodies'"]
    end

    subgraph "Code Entity Space (scripts/)"
        CLI["cli.py (Capability Discovery)"]
        Service["capabilities/search/service.py"]
        HTTPClient["_http.py: api_post()"]
        Auth["_auth.py: get_auth_headers()"]
        Errors["_errors.py: SkillError Hierarchy"]
    end

    UserRequest --> CLI
    CLI --> Service
    Service --> HTTPClient
    HTTPClient -- "Sign Request" --> Auth
    HTTPClient -- "Handle Exceptions" --> Errors
    HTTPClient -- "POST /1688claw/skill/searchoffer" --> Gateway["1688 AI Gateway"]
```

**Sources:** `scripts/_http.py`, `scripts/_errors.py`, `scripts/_auth.py`

---

## Standardized Output Formatting

The `scripts/_output.py` module ensures that every capability returns a consistent JSON structure. This consistency is critical for the OpenClaw AI agent to parse tool outputs reliably.

### Output Schema

The `make_output` function creates a dictionary with three mandatory keys [[scripts/_output.py:13-14]]():
*   `success` (bool): Indicates if the operation completed without error.
*   `markdown` (str): A human-readable (and agent-readable) summary of the result.
*   `data` (dict): The raw structured data returned by the API.

### Error Transformation

When an exception occurs, `print_error` transforms the Python exception into the standard JSON format [[scripts/_output.py:22-33]](). For example, an `AuthError` will automatically append instructions to run the `configure` command to the markdown message [[scripts/_output.py:24-25]]().

### Natural Language Space to Code Entity Space: Output Pipeline

This diagram shows how internal code results are transformed back into the structured format expected by the system.

```mermaid
graph LR
    subgraph "Code Entity Space (scripts/)"
        RawData["API Response Model"]
        Exc["SkillError / Exception"]
        OutTool["_output.py: print_output()"]
        FmtRate["_output.py: fmt_rate()"]
    end

    subgraph "Standardized Output Space"
        JSON["{ success, markdown, data }"]
    end

    RawData --> FmtRate
    FmtRate --> OutTool
    Exc --> OutTool
    OutTool --> JSON
```

**Sources:** `scripts/_output.py`, `scripts/_errors.py`

---

## Data Flow Summary

| Step | Component | Action |
| :--- | :--- | :--- |
| 1 | `api_post` | Fetches AK and calls `get_auth_headers` [[scripts/_http.py:109]](). |
| 2 | `requests.post` | Sends the payload to `https://ainext.1688.com` [[scripts/_http.py:114]](). |
| 3 | `_with_retry` | Catches timeouts and waits for exponential delay [[scripts/_http.py:39-48]](). |
| 4 | `_handle_biz_error` | Parses `msgCode` and raises specific `SkillError` [[scripts/_http.py:121]](). |
| 5 | `print_error` | Catches the error at the CLI level and prints JSON [[scripts/_output.py:32]](). |

**Sources:** `scripts/_http.py`, `scripts/_output.py`

---

# Page: Global Constants & Workspace Configuration

# Global Constants & Workspace Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/_const.py](scripts/_const.py)

</details>



This page documents the central configuration and constant definitions within `scripts/_const.py`. This module serves as the single source of truth for the `1688-shopkeeper` codebase, ensuring consistency across channel naming, API limits, and filesystem organization.

## Overview of `scripts/_const.py`

The `scripts/_const.py` file centralizes configuration to prevent duplicate definitions across capabilities. It handles three primary domains:
1.  **Channel Normalization**: Mapping user-facing platform names to API-compatible strings.
2.  **Path Resolution**: Determining where configuration files and data snapshots are stored using a hierarchical resolution strategy.
3.  **Operational Constraints**: Defining hard limits for search and publishing operations as required by the 1688 API.

## Channel Mapping (CHANNEL_MAP)

The `CHANNEL_MAP` dictionary provides a normalization layer between various input formats (CLI arguments, API responses, and Chinese aliases) and the internal identifiers required by the 1688 backend.

| Input Key | Target Value (API Channel) | Note |
| :--- | :--- | :--- |
| `douyin`, `抖音`, `抖店` | `douyin` | Douyin / TikTik China |
| `pinduoduo`, `拼多多` | `pinduoduo` | Pinduoduo |
| `xiaohongshu`, `小红书` | `xiaohongshu` | Xiaohongshu (RED) |
| `thyny`, `taobao`, `淘宝` | `thyny` | Taobao is internally referred to as `thyny` |

### Channel Resolution Flow
The following diagram illustrates how different input sources are resolved using `CHANNEL_MAP`.

**Title: Channel Normalization Logic**
```mermaid
graph TD
    subgraph "Input_Sources"
        A["CLI Argument (--channel)"]
        B["Shops API Response (Chinese)"]
    end

    subgraph "Normalization_Engine"
        C["scripts/_const.py: CHANNEL_MAP"]
    end

    subgraph "Downstream_Consumers"
        D["scripts/capabilities/publish/service.py"]
        E["scripts/capabilities/shops/service.py"]
    end

    A --> C
    B --> C
    C --> D
    C --> E
```
Sources: `[scripts/_const.py:12-26]()`

## Workspace & Configuration Resolution

The system employs a multi-step resolution order to locate the OpenClaw configuration and the data workspace. This allows for flexibility across different deployment environments (local dev vs. containerized agents).

### 1. OpenClaw Config Path
The path to `openclaw.json` (which stores the Access Key) is determined by the `OPENCLAW_CONFIG_DIR` environment variable. If not set, it defaults to the user's home directory.

*   **Resolution**: `os.environ.get("OPENCLAW_CONFIG_DIR", ~/.openclaw) / "openclaw.json"`

### 2. Workspace Directory (WORKSPACE_DIR)
The `WORKSPACE_DIR` is the root for all persistent data snapshots. It follows a specific priority order to maintain backward compatibility with legacy installations.

**Title: WORKSPACE_DIR Resolution Order**
```mermaid
flowchart TD
    Start["Determine WORKSPACE_DIR"] --> EnvCheck{"Env Var 'OPENCLAW_WORKSPACE_DIR' set?"}
    EnvCheck -- "Yes" --> UseEnv["Use Env Var Value"]
    EnvCheck -- "No" --> LegacyCheck{"Path exists: '~/.openclaw/workspace-clawshop'?"}
    LegacyCheck -- "Yes" --> UseLegacy["Use Legacy Path (Backward Compatibility)"]
    LegacyCheck -- "No" --> UseDefault["Use Default: '~/.openclaw/workspace'"]
    
    UseEnv --> Final["Final WORKSPACE_DIR"]
    UseLegacy --> Final
    UseDefault --> Final
```
Sources: `[scripts/_const.py:36-54]()`

## Data Directory Structure

Once `WORKSPACE_DIR` is resolved, the system initializes specific subdirectories for capability-specific data. All paths are constructed under a unified `1688-skill-data` parent folder to keep the workspace organized.

| Constant | Path Construction | Purpose |
| :--- | :--- | :--- |
| `SEARCH_DATA_DIR` | `WORKSPACE_DIR/1688-skill-data/products` | Stores search results indexed by `data_id`. |
| `PROD_DETAIL_DATA_DIR` | `WORKSPACE_DIR/1688-skill-data/prod_detail` | Stores detailed product metadata. |
| `PUBLISH_DATA_DIR` | `WORKSPACE_DIR/1688-skill-data/publish` | Stores publish snapshots and execution logs. |

Sources: `[scripts/_const.py:56-58]()`

## Operational Constants

The following constants define the operational boundaries of the tool:

*   **SKILL_VERSION**: Current version of the 1688-shopkeeper skill (`1.0.1`). Used for telemetry and debugging. `[scripts/_const.py:29-29]()`
*   **SEARCH_LIMIT**: Maximum number of products returned in a single search operation (set to `20`). `[scripts/_const.py:32-32]()`
*   **PUBLISH_LIMIT**: Maximum number of items that can be processed in a single batch publish request (set to `20`). `[scripts/_const.py:33-33]()`

**Title: Constant Association with Code Entities**
```mermaid
classDiagram
    class GlobalConstants {
        +String SKILL_VERSION
        +Dict CHANNEL_MAP
        +Int SEARCH_LIMIT
        +Int PUBLISH_LIMIT
    }
    class PathResolution {
        +Path OPENCLAW_CONFIG_PATH
        +String WORKSPACE_DIR
        +String SEARCH_DATA_DIR
        +String PUBLISH_DATA_DIR
    }
    
    GlobalConstants <|-- scripts_const_py
    PathResolution <|-- scripts_const_py
    
    scripts_const_py : defined in scripts/_const.py
```
Sources: `[scripts/_const.py:1-59]()`

---

# Page: CLI Entrypoint & Capability System

# CLI Entrypoint & Capability System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli.py](cli.py)
- [scripts/_auth.py](scripts/_auth.py)
- [scripts/capabilities/__init__.py](scripts/capabilities/__init__.py)

</details>



The `1688-shopkeeper` system is designed as a modular command-line interface where `cli.py` acts as a unified entrypoint. It utilizes a dynamic discovery mechanism to register capabilities (sub-commands) from the filesystem, ensuring that new features can be added by simply placing them in the designated directory structure.

### Unified Entrypoint: cli.py

`cli.py` is the primary interface for both human users and AI agents. It handles the initial environment setup, including adding the `scripts/` directory to the Python path [cli.py:32-33](), and routes execution to specific capability modules.

#### Dynamic Capability Discovery
The system does not hardcode its list of commands. Instead, it uses `_discover_capabilities()` to scan the `scripts/capabilities/` directory [cli.py:36-56](). 

1.  **Scanning**: It iterates through subdirectories in `scripts/capabilities/` [cli.py:44]().
2.  **Validation**: It looks for a `cmd.py` file within each subdirectory [cli.py:45-46]().
3.  **Registration**: It imports the module and registers the command name, defaulting to the directory name unless a `COMMAND_NAME` attribute is explicitly defined in the module [cli.py:48-52]().

#### Command Routing & Execution
When a command is invoked (e.g., `python3 cli.py search`), `cli.py` performs the following:
1.  Discovers available modules.
2.  Validates that the requested command exists in the discovered map [cli.py:80-83]().
3.  Adjusts `sys.argv` to strip the entrypoint script name and passes control to the `main()` function of the discovered module [cli.py:87-90]().

**Sources:** [cli.py:1-95]()

---

### Standardized Output Schema

All capabilities are required to return a standardized JSON object to ensure consistency when consumed by AI agents or downstream UI components [cli.py:23-25]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `success` | `bool` | Indicates if the operation completed without fatal errors. |
| `markdown` | `str` | A human-readable summary of the result, used for direct display. |
| `data` | `dict` | Structured machine-readable data for further processing or agent analysis. |

**Sources:** [cli.py:23-25](), [cli.py:70-74]()

---

### System Flow: From Command to Capability

The following diagram illustrates how a natural language intent or CLI command is translated into a specific code execution path.

**Capability Routing Logic**
```mermaid
graph TD
    User["User/Agent Command"] -- "python3 cli.py <cmd>" --> Entry["cli.py (Main Entry)"]
    Entry -- "Scan scripts/capabilities/" --> Discovery["_discover_capabilities()"]
    Discovery -- "Import cmd.py" --> Registry["Command Registry Map"]
    
    Entry -- "Route sys.argv[1]" --> Registry
    Registry -- "search" --> SearchCmd["capabilities.search.cmd:main()"]
    Registry -- "publish" --> PublishCmd["capabilities.publish.cmd:main()"]
    Registry -- "shops" --> ShopsCmd["capabilities.shops.cmd:main()"]
    
    SearchCmd --> Output["Standard JSON Output"]
    PublishCmd --> Output
    ShopsCmd --> Output
```
**Sources:** [cli.py:36-56](), [cli.py:77-93]()

---

### Registered Capabilities

The system currently supports the following core capabilities. Each is implemented as a standalone module within `scripts/capabilities/`.

*   **[Search Capability](#3.1)**: Search for products on 1688 with channel-specific filtering (e.g., Douyin, Pinduoduo).
*   **[Product Detail Capability](#3.2)**: Retrieve deep metadata for specific items, including SKUs and pricing.
*   **[Publish (铺货) Capability](#3.3)**: A two-phase pipeline to list 1688 products to downstream stores.
*   **[Shops Capability](#3.4)**: Manage and check the status of authorized downstream store bindings.
*   **[Opportunities Capability](#3.5)**: Access the "Business Opportunity Hotlist" for trending products.
*   **[Trend Capability](#3.6)**: Analyze category trends, supply/demand ratios, and price distributions.
*   **[Shop Daily Report Capability](#3.7)**: Generate comprehensive performance reports and health scores for stores.
*   **[Configure & Check Capabilities](#3.8)**: Manage Access Key (AK) authentication and system connectivity.

---

### Authentication Integration

Capabilities do not handle authentication individually. Instead, they rely on the core infrastructure in `scripts/_auth.py`. When a capability makes an API request, it utilizes `get_auth_headers()` to generate the necessary `x-csk-*` headers [scripts/_auth.py:180-204]().

**Authentication Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        AK["Access Key / Credentials"]
        Sign["Request Signing"]
    end

    subgraph "Code Entity Space"
        ENV["ALI_1688_AK (Env Var)"]
        AuthMod["scripts/_auth.py"]
        SignFunc["build_signature()"]
        Config["openclaw.json"]
    end

    AK -.-> ENV
    AK -.-> Config
    ENV --> AuthMod
    Config --> AuthMod
    AuthMod --> SignFunc
    SignFunc -.-> Sign
```
**Sources:** [scripts/_auth.py:62-67](), [scripts/_auth.py:110-177](), [scripts/_auth.py:180-204]()

---

# Page: Search Capability

# Search Capability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/capabilities/search.md](references/capabilities/search.md)
- [references/capabilities/shops.md](references/capabilities/shops.md)
- [references/common/error-handling.md](references/common/error-handling.md)
- [scripts/capabilities/search/cmd.py](scripts/capabilities/search/cmd.py)
- [scripts/capabilities/search/service.py](scripts/capabilities/search/service.py)

</details>



The `search` capability is the primary entry point for product discovery within the 1688-shopkeeper ecosystem. It allows users to search for products using natural language queries, filters results by downstream sales channels, and provides detailed statistical metadata (stats) used for AI-driven selection analysis.

## CLI Command and Arguments

The `search` command is implemented in `scripts/capabilities/search/cmd.py` [scripts/capabilities/search/cmd.py:4-5](). It acts as a wrapper around the service layer, handling argument parsing and initial authentication checks.

### Arguments
| Argument | Short | Default | Description |
| :--- | :--- | :--- | :--- |
| `--query` | `-q` | (Required) | Natural language description of the product. The API performs semantic understanding on this string [references/capabilities/search.md:11](). |
| `--channel` | `-c` | `""` | Target downstream platform. Supported values: `douyin`, `taobao`, `pinduoduo`, `xiaohongshu` [scripts/capabilities/search/cmd.py:28-30](). |

### Execution Flow
1. **AK Check**: The command first verifies if an Access Key (AK) is configured via `get_ak_from_env` [scripts/capabilities/search/cmd.py:19-24]().
2. **Service Call**: It invokes `search_and_save` to perform the API request and persist results [scripts/capabilities/search/cmd.py:34]().
3. **Output**: Results are printed as a standardized JSON object containing a Markdown table for human display and a `data` object for agent processing [scripts/capabilities/search/cmd.py:35-39]().

**Sources:** [scripts/capabilities/search/cmd.py:18-41](), [references/capabilities/search.md:5-14]()

## Search Service Layer

The core logic resides in `scripts/capabilities/search/service.py`. This layer manages the communication with the 1688 API, data normalization, and local snapshot persistence.

### Product Data Model
The `Product` dataclass represents a search result [scripts/capabilities/search/service.py:17-25]():
- `id`: The 1688 Offer ID.
- `title`: Product name.
- `price`: Unit price (string).
- `stats`: A dictionary containing performance metrics (sales, rates, etc.).

### Search and Persistence Logic
The `search_and_save` function orchestrates the full lifecycle of a search request:
1. **`search_products`**: Sends a POST request to `/1688claw/skill/searchoffer` [scripts/capabilities/search/service.py:49-50](). It limits results to `SEARCH_LIMIT` (default 20) [scripts/capabilities/search/service.py:58-59]().
2. **`save_search_result`**: Generates a `data_id` based on the current timestamp (e.g., `20260305_143022_123`) and saves the full product list to `SEARCH_DATA_DIR` [scripts/capabilities/search/service.py:71-97](). This `data_id` is crucial for subsequent `publish` operations.
3. **`format_product_list`**: Converts the product list into a Markdown table for the CLI output [scripts/capabilities/search/service.py:100-125]().

### Data Flow Diagram
This diagram illustrates the transition from the Natural Language query in the CLI to the structured `Product` entities in the service layer.

**Search Data Transformation**
```mermaid
graph TD
    subgraph "Natural Language Space (CLI)"
        A["cli.py search --query 'Camping Chair'"] --> B["argparse (cmd.py)"]
    end

    subgraph "Code Entity Space (Service Layer)"
        B --> C["search_and_save()"]
        C --> D["search_products()"]
        D --> E["api_post('/1688claw/skill/searchoffer')"]
        E --> F["List[Product]"]
        F --> G["save_search_result()"]
        G --> H["JSON Snapshot (data_id)"]
        F --> I["format_product_list()"]
        I --> J["Markdown Table"]
    end

    H -.-> K["Used by Publish Capability"]
```
**Sources:** [scripts/capabilities/search/service.py:28-139](), [scripts/capabilities/search/cmd.py:18-39]()

## Output Schema and Selection Rules

The search capability provides a `stats` object for every product, which the AI agent uses to make sourcing decisions.

### Output Schema (`data` field)
| Field | Type | Description |
| :--- | :--- | :--- |
| `data_id` | string | Unique identifier for this search session snapshot. |
| `product_count` | int | Total number of products returned. |
| `products` | array | List of product objects containing `id`, `title`, `price`, `url`, and `stats`. |

### Selection Thresholds and Decision Rules
The system provides recommended thresholds for identifying "High Quality" vs "Risky" products [references/capabilities/search.md:60-98]().

| Metric | Field Name | Recommended (Green) | Risk (Red) |
| :--- | :--- | :--- | :--- |
| 30-Day Sales | `last30DaysSales` | ≥ 500 | < 100 |
| Good Review Rate | `goodRates` | ≥ 0.90 | < 0.85 |
| Repurchase Rate | `repurchaseRate` | ≥ 0.10 | — |
| Downstream Competition | `downstreamOffer` | < 200 (Blue Ocean) | > 500 (Red Ocean) |
| 24h Collection Rate | `collectionRate24h` | ≥ 0.90 | < 0.80 |

**Sources:** [references/capabilities/search.md:20-98](), [scripts/capabilities/search/service.py:109-120]()

## Implementation Details

### Class and Function Mapping
This diagram maps system components to their specific code implementations.

**Component to Code Mapping**
```mermaid
classDiagram
    class SearchCLI {
        +main()
        -get_ak_from_env()
    }
    class SearchService {
        +search_products(query, channel)
        +save_search_result(products, query, channel)
        +format_product_list(products)
        +search_and_save(query, channel)
    }
    class ProductData {
        +id: str
        +title: str
        +stats: dict
    }
    
    SearchCLI ..> SearchService : calls search_and_save()
    SearchService ..> ProductData : creates
    SearchService ..> api_post : uses for network
    SearchService ..> SEARCH_DATA_DIR : persists JSON to
```
**Sources:** [scripts/capabilities/search/cmd.py:12-15](), [scripts/capabilities/search/service.py:11-15](), [scripts/capabilities/search/service.py:17-25]()

## Error Handling

The search capability handles several specific error cases beyond standard HTTP errors.

### Zero-Result Handling
If no products are found, the service returns an empty list and a specific Markdown message suggesting the user adjust their query [scripts/capabilities/search/service.py:132-133]().
- **Agent Action**: The agent should suggest removing the `--channel` filter or using broader keywords [references/capabilities/search.md:121]().

### Missing Stats
Some products may return a `null` stats object [references/capabilities/search.md:122]().
- **Formatting**: The Markdown table displays `-` for missing metrics [scripts/capabilities/search/service.py:111-115]().
- **Agent Action**: The agent must note in its analysis that risk cannot be fully evaluated due to missing data [references/capabilities/search.md:122]().

### Common Error Codes
- **400**: Invalid parameters (e.g., unsupported channel name) [references/common/error-handling.md:10]().
- **401**: Unauthorized (AK expired or missing) [references/common/error-handling.md:11]().
- **ServiceError**: Raised when the API response format is unexpected [scripts/capabilities/search/service.py:53-54]().

**Sources:** [scripts/capabilities/search/service.py:43-54](), [references/capabilities/search.md:113-124](), [references/common/error-handling.md:7-13]()

---

# Page: Product Detail Capability

# Product Detail Capability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/capabilities/prod_detail.md](references/capabilities/prod_detail.md)
- [scripts/capabilities/prod_detail/cmd.py](scripts/capabilities/prod_detail/cmd.py)
- [scripts/capabilities/prod_detail/service.py](scripts/capabilities/prod_detail/service.py)

</details>



The `prod_detail` capability provides a robust mechanism for fetching, persisting, and selectively reading detailed metadata for 1688 products. It is designed to handle large volumes of product data (titles, pricing, SKUs, and CPV attributes) while maintaining low token overhead for AI agents through a "Save-then-Read" architecture.

## Overview and Implementation

The capability is implemented across a CLI entrypoint and a service layer that interacts with the 1688 API. It supports two primary operational modes:
1.  **Fetch and Save**: Retrieves fresh data from the remote API and stores it as a local JSON snapshot.
2.  **Selective Read**: Loads specific items or full snapshots from local storage using a `data_id`.

### Code Entity Mapping

The following diagram maps the logical components of the Product Detail capability to their respective code entities.

**Entity Relationship Diagram**
```mermaid
graph TD
    subgraph "CLI Layer"
        CMD["scripts/capabilities/prod_detail/cmd.py"]
    end

    subgraph "Service Layer"
        SVC["scripts/capabilities/prod_detail/service.py"]
        FETCH["fetch_and_save_product_details()"]
        LOAD["load_product_details_result()"]
        GET_API["get_product_details()"]
        SAVE_FS["save_product_details()"]
    end

    subgraph "Infrastructure"
        HTTP["scripts/_http.py: api_post()"]
        CONST["scripts/_const.py: PROD_DETAIL_DATA_DIR"]
    end

    CMD -->|"item-ids"| FETCH
    CMD -->|"data-id"| LOAD
    FETCH --> GET_API
    FETCH --> SAVE_FS
    GET_API --> HTTP
    SAVE_FS -->|"JSON Persistence"| CONST
    LOAD -->|"Read File"| CONST
```
**Sources:**
- [scripts/capabilities/prod_detail/cmd.py:1-63]()
- [scripts/capabilities/prod_detail/service.py:1-151]()
- [scripts/_const.py:10-10]()

---

## CLI Usage and Arguments

The `prod_detail` command is registered in the main CLI and accepts the following arguments:

| Argument | Type | Description |
| :--- | :--- | :--- |
| `--item-ids` | String | Comma-separated list of 1688 product IDs. Used for remote fetching or filtering local reads. |
| `--data-id` | String | A snapshot identifier (e.g., `20260317_143022_123`). If provided, the system reads from local storage. |

### Execution Flow

The logic within `main()` in `scripts/capabilities/prod_detail/cmd.py` determines the flow based on argument presence:

1.  **Remote Fetch**: If only `--item-ids` is provided, `fetch_and_save_product_details` is called [scripts/capabilities/prod_detail/cmd.py:52-52]().
2.  **Local Read**: If `--data-id` is provided, `load_product_details_result` is called, optionally filtered by `--item-ids` [scripts/capabilities/prod_detail/cmd.py:37-37]().
3.  **Error Handling**: If neither is provided, an error is returned via `print_output` [scripts/capabilities/prod_detail/cmd.py:28-31]().

**Sources:**
- [scripts/capabilities/prod_detail/cmd.py:21-59]()
- [references/capabilities/prod_detail.md:3-19]()

---

## Service Layer & Data Flow

The service layer manages the lifecycle of product metadata, ensuring that large text blocks (like `all_info` Markdown) do not overwhelm the system during initial discovery.

### Data Fetching and Persistence

When fetching new data, the system calls the `/1688claw/skill/workflow` endpoint with the `offer_detail` code [scripts/capabilities/prod_detail/service.py:21-26](). 

**Fetch Sequence**
```mermaid
sequenceDiagram
    participant CLI as cmd.py
    participant SVC as service.py
    participant API as 1688 API
    participant FS as File System

    CLI->>SVC: fetch_and_save_product_details(item_ids)
    SVC->>API: api_post("/1688claw/skill/workflow", {code: "offer_detail"})
    API-->>SVC: bizData (JSON)
    SVC->>FS: save_product_details(details)
    Note over FS: Path: PROD_DETAIL_DATA_DIR/1688_detail_{data_id}.json
    FS-->>SVC: data_id, filepath
    SVC-->>CLI: {data_id, detail_count, details: {}, markdown}
    Note right of CLI: 'details' is empty in fetch mode to save tokens
```

**Sources:**
- [scripts/capabilities/prod_detail/service.py:15-41]()
- [scripts/capabilities/prod_detail/service.py:101-120]()
- [scripts/capabilities/prod_detail/service.py:44-61]()

---

## Output Schema

The capability follows a standardized JSON output format, but the contents of the `data.details` object vary by mode to optimize performance.

### 1. Fetch Mode Output
When first fetching items, the `details` object is explicitly cleared [scripts/capabilities/prod_detail/service.py:118-118](). The user/agent receives a `data_id` to reference later.

```json
{
  "success": true,
  "markdown": "已保存 **1** 个商品详情，保存地址：`.../1688_detail_20260317.json`。",
  "data": {
    "data_id": "20260317_143022_123",
    "detail_count": 1,
    "details": {}
  }
}
```

### 2. Read Mode Output
When reading via `--data-id`, the `details` object is populated with the requested item metadata [scripts/capabilities/prod_detail/service.py:149-149]().

| Field | Description |
| :--- | :--- |
| `details.<item_id>.all_info` | Full Markdown text containing Title, Price, Category, SKUs, and CPV attributes [references/capabilities/prod_detail.md:68-68](). |

**Sources:**
- [references/capabilities/prod_detail.md:43-81]()
- [scripts/capabilities/prod_detail/service.py:123-151]()

---

## Metadata Content and Usage

The `all_info` field contains structured Markdown that includes critical information for e-commerce operations:

*   **Pricing & SKUs**: Used for profit estimation and identifying available variants [references/capabilities/prod_detail.md:111-113]().
*   **CPV Attributes**: Required standard attributes for publishing to downstream platforms (e.g., Douyin, Pinduoduo) [references/capabilities/prod_detail.md:114-114]().
*   **Merchant Info**: Used to evaluate supplier stability and factory qualifications [references/capabilities/prod_detail.md:115-115]().

### Best Practices for AI Agents
To minimize context window usage, agents should follow a "Progressive Disclosure" strategy:
1.  **Save First**: Call `prod_detail --item-ids` to persist data [references/capabilities/prod_detail.md:121-124]().
2.  **Filter Read**: Use `--data-id` and specific `--item-ids` to only read the product currently being analyzed [references/capabilities/prod_detail.md:126-131]().
3.  **Summarize**: Extract key points (Title, Price) before expanding full SKU/CPV details [references/capabilities/prod_detail.md:132-136]().

**Sources:**
- [references/capabilities/prod_detail.md:89-116]()
- [references/capabilities/prod_detail.md:117-142]()

---

# Page: Publish (铺货) Capability

# Publish (铺货) Capability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/capabilities/publish.md](references/capabilities/publish.md)
- [scripts/capabilities/publish/cmd.py](scripts/capabilities/publish/cmd.py)
- [scripts/capabilities/publish/service.py](scripts/capabilities/publish/service.py)

</details>



The **Publish** capability enables the synchronization of 1688 products to downstream retail channels (e.g., Douyin, Pinduoduo, Taobao). It is a "write-level" operation that follows a strict two-phase lifecycle: **Dry-run** (validation) followed by **Execution** (actual listing). To ensure stability and platform compliance, the system enforces a batch limit of **20 items** per request.

### Capability Overview

The publish pipeline bridges search results or specific item IDs with authorized downstream shops. It relies on `shop_code` identifiers obtained from the `shops` capability to target the correct destination.

| Feature | Specification |
|:---|:---|
| **Batch Limit** | 20 items per request [scripts/_const.py:11-11]() |
| **Lifecycle** | `dry-run` (mandatory first step) $\rightarrow$ `execute` [references/capabilities/publish.md:7-8]() |
| **Risk Level** | `"write"` (Indicates state-changing operations) [references/capabilities/publish.md:64-64]() |
| **Input Sources** | Search `data_id` or explicit `item_ids` [scripts/capabilities/publish/cmd.py:29-31]() |

### System Flow & Entity Mapping

The following diagram illustrates how natural language intent maps to the underlying code entities and the two-phase execution flow.

**Publish Execution Pipeline**
```mermaid
graph TD
  subgraph "Natural Language Space"
    UserIntent["'Publish these 5 items to my Douyin shop'"]
    ShopIntent["'Use shop_code 260391138'"]
  end

  subgraph "Code Entity Space (scripts/capabilities/publish/)"
    CMD["cmd.py: main()"]
    SVC["service.py: publish_with_check()"]
    API["service.py: publish_items()"]
    Snap["service.py: save_publish_snapshot()"]
    Result["PublishResult (Dataclass)"]
  end

  UserIntent --> CMD
  ShopIntent --> CMD
  CMD --> SVC
  SVC -->|Validation| API
  API -->|Return Status| Result
  Result -->|If !dry-run| Snap
  Result -->|JSON Output| UserIntent
```
**Sources:** [scripts/capabilities/publish/cmd.py:25-94](), [scripts/capabilities/publish/service.py:93-174]()

### The Two-Phase Lifecycle

The publish process is designed for safety through a "Dry-Run First" policy.

1.  **Dry-Run Phase (`--dry-run`)**: The system validates the `shop_code`, checks authorization status, and counts the available items. It returns a `confirm_prompt` to the agent/user without calling the final distribution API.
2.  **Execution Phase**: After confirmation, the command is re-run without the `--dry-run` flag. The system then invokes the `distributingoffer` endpoint and persists the result.

**Logic Mapping: Request to Service**
```mermaid
sequenceDiagram
    participant CLI as cmd.py
    participant SVC as service.py (publish_with_check)
    participant HTTP as _http.py (api_post)

    CLI->>SVC: Call with dry_run=True
    SVC->>SVC: list_bound_shops()
    Note over SVC: Validate Shop & Auth
    SVC-->>CLI: Return success + confirm_prompt
    
    Note over CLI: User Confirms
    
    CLI->>SVC: Call with dry_run=False
    SVC->>HTTP: POST /1688claw/skill/distributingoffer
    HTTP-->>SVC: Return MCD Response
    SVC->>CLI: Return PublishResult
```
**Sources:** [scripts/capabilities/publish/service.py:214-250](), [references/capabilities/publish.md:87-115]()

### Key Components

#### 3.3.1 Publish CLI & Command Flow
The CLI entry point handles the mutual exclusivity of input types. It ensures that users provide either a `data_id` (referencing a previous search snapshot) or a comma-separated list of `item_ids`. It also handles the logic for truncation if the input exceeds the 20-item limit.

For details, see [Publish CLI & Command Flow](#3.3.1).
**Sources:** [scripts/capabilities/publish/cmd.py:26-50]()

#### 3.3.2 Publish Service Layer
The service layer implements the core business logic, including `publish_with_check` and `publish_items`. It is responsible for parsing the complex `MCD` (Multi-Channel Distribution) response from the 1688 gateway and mapping internal error codes (e.g., `210` for partial success, `511` for auth failure) into human-readable Markdown.

For details, see [Publish Service Layer](#3.3.2).
**Sources:** [scripts/capabilities/publish/service.py:17-30](), [scripts/capabilities/publish/service.py:152-174]()

### Data Snapshots & Persistence
When a real publish operation (non-dry-run) occurs, the system automatically saves a snapshot to `PUBLISH_DATA_DIR` (typically `1688-skill-data/publish/`). This snapshot includes the raw API request and response, which is critical for debugging "Partial Success" (`210`) scenarios.

**Sources:** [scripts/capabilities/publish/service.py:80-91](), [scripts/capabilities/publish/cmd.py:68-85]()

### Summary of Restrictions
*   **Limit**: Maximum 20 items per call [scripts/capabilities/publish/service.py:117-117]().
*   **Auth**: Downstream shop must have an active authorization [scripts/capabilities/publish/service.py:108-110]().
*   **Source**: Items must originate from a valid search or known ID [scripts/capabilities/publish/cmd.py:34-40]().

---

# Page: Publish CLI & Command Flow

# Publish CLI & Command Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/capabilities/publish.md](references/capabilities/publish.md)
- [scripts/capabilities/publish/cmd.py](scripts/capabilities/publish/cmd.py)

</details>



The `publish` capability serves as the primary mechanism for distributing 1688 products to downstream stores (e.g., Douyin, Pinduoduo, Taobao). It is a **write-level operation** that implements a mandatory two-phase lifecycle: `dry-run` validation followed by execution. The command is defined in `scripts/capabilities/publish/cmd.py` and supports batch publishing of up to 20 items per request.

### Command Line Interface

The CLI entrypoint handles argument parsing, input normalization, and execution flow control.

#### Arguments and Options
The command requires a target shop and a source of product IDs.

| Argument | Type | Description |
| :--- | :--- | :--- |
| `--shop-code` | Required | The unique identifier for the target downstream store, obtained via the `shops` command. |
| `--data-id` | Optional* | The snapshot ID from a previous `search` execution. Loads all products from that search. |
| `--item-ids` | Optional* | A comma-separated list of specific 1688 product IDs. |
| `--dry-run` | Flag | If present, performs pre-checks (authorization, shop status, item count) without submitting. |

*\*Note: `--data-id` and `--item-ids` are mutually exclusive [scripts/capabilities/publish/cmd.py:29-31]().*

#### Logic and Constraints
- **Batch Limit**: The system enforces a maximum of 20 items per submission, defined by `PUBLISH_LIMIT` [scripts/_const.py:27-27](). If more than 20 items are provided, only the first 20 are processed [scripts/capabilities/publish/cmd.py:54-54]().
- **Normalization**: Input IDs (whether from `data-id` or raw strings) are passed through `normalize_item_ids` to ensure consistency before processing [scripts/capabilities/publish/cmd.py:44-44]().
- **Dry-Run Requirement**: Agents are instructed to never skip the `dry-run` phase. Formal execution only occurs after the `dry-run` returns a `success` state and any ambiguity in the target shop is resolved [references/capabilities/publish.md:101-117]().

Sources: [scripts/capabilities/publish/cmd.py:25-50](), [scripts/_const.py:27-27](), [references/capabilities/publish.md:22-38]()

---

### Execution Flow

The following diagram illustrates the transition from CLI invocation to service execution and final snapshot persistence.

#### Publish Command Flow
```mermaid
graph TD
    Start["main()"] --> ParseArgs["argparse.ArgumentParser"]
    ParseArgs --> CheckSource{"Source Type?"}
    
    CheckSource -- "--data-id" --> LoadData["load_products_by_data_id(data_id)"]
    CheckSource -- "--item-ids" --> SplitIDs["Split comma-separated string"]
    
    LoadData --> Norm["normalize_item_ids(item_ids)"]
    SplitIDs --> Norm
    
    Norm --> Exec{"publish_with_check()"}
    
    Exec -- "dry_run=True" --> DryRunOutput["Add confirm_prompt to data"]
    Exec -- "dry_run=False" --> SaveSnap["save_publish_snapshot()"]
    
    DryRunOutput --> FinalOutput["print_output()"]
    SaveSnap --> FinalOutput
    
    subgraph "Error Handling"
        Exec -- "Exception" --> ErrWrap["print_error(e)"]
    end
```
Sources: [scripts/capabilities/publish/cmd.py:25-90]()

---

### Data Resolution & Persistence

#### Data ID Resolution
When `--data-id` is used, the command delegates to `load_products_by_data_id` [scripts/capabilities/publish/cmd.py:35-35](). This function retrieves the search results from the local filesystem (typically `SEARCH_DATA_DIR`) and extracts the `product_id` fields. If the `data_id` does not exist or contains no items, the CLI terminates with a user-friendly error message [scripts/capabilities/publish/cmd.py:37-40]().

#### Snapshot Persistence
For non-dry-run executions, the command records the transaction details using `save_publish_snapshot` [scripts/capabilities/publish/cmd.py:71-85]().
The snapshot includes:
1. **Timestamp**: Generated with millisecond precision [scripts/capabilities/publish/cmd.py:70-70]().
2. **Network Trace**: The raw `_api_request` and `_api_response` captured during the service call [scripts/capabilities/publish/cmd.py:73-74]().
3. **Metadata**: The `shop_code` and the source `data_id` (if applicable) [scripts/capabilities/publish/cmd.py:76-78]().
4. **CLI Payload**: The exact JSON output presented to the user/agent [scripts/capabilities/publish/cmd.py:80-84]().

Sources: [scripts/capabilities/publish/cmd.py:34-40](), [scripts/capabilities/publish/cmd.py:68-85]()

---

### Output Schema & Error Wrapping

The command standardizes output into a JSON structure containing a `markdown` summary for human readability and a `data` object for agent consumption.

#### Code Entity Mapping
The following diagram maps the natural language requirements for publishing to the specific code entities in the `publish` module.

```mermaid
graph LR
    subgraph "Natural Language Intent"
        P1["'Publish these items'"]
        P2["'Is it safe to publish?'"]
        P3["'Where did it go?'"]
    end

    subgraph "Code Entity Space (scripts/capabilities/publish/)"
        E1["cmd.py: main()"]
        E2["service.py: publish_with_check()"]
        E3["service.py: save_publish_snapshot()"]
        E4["_output.py: print_output()"]
    end

    P1 --> E1
    P2 -- "dry_run=True" --> E2
    E1 --> E2
    E2 --> E3
    E3 --> E4
    P3 --> E3
```
Sources: [scripts/capabilities/publish/cmd.py:53-88](), [scripts/_output.py:11-23]()

#### Risk Level & Confirmation
The output always includes a `risk_level: "write"` field [scripts/capabilities/publish/cmd.py:61-61]().
In `dry-run` mode, if the pre-check is successful, a `confirm_prompt` is injected into the data block [scripts/capabilities/publish/cmd.py:64-67](). This prompt instructs the agent to remove the `--dry-run` flag for the next step.

#### Error Handling
Any exceptions raised during the flow (e.g., network failure, invalid `shop_code`) are caught by a global `try-except` block and passed to `print_error` [scripts/capabilities/publish/cmd.py:89-90](). This ensures that even in failure states, the output adheres to the standard JSON contract with `success: false`.

Sources: [scripts/capabilities/publish/cmd.py:55-67](), [scripts/capabilities/publish/cmd.py:89-90](), [references/capabilities/publish.md:67-85]()

---

# Page: Publish Service Layer

# Publish Service Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/capabilities/publish/service.py](scripts/capabilities/publish/service.py)

</details>



The Publish Service Layer, implemented in `scripts/capabilities/publish/service.py`, manages the core logic for distributing products from 1688 to downstream retail stores. It handles data normalization, shop validation, API communication with the 1688 AI gateway, and the persistence of execution snapshots for debugging.

## Core Data Structures

### PublishResult Dataclass
The `PublishResult` class is the primary container for the outcome of a distribution operation. It distinguishes between technical success (API connectivity) and business success (successful product listing).

[scripts/capabilities/publish/service.py:16-22]()

| Field | Type | Description |
| :--- | :--- | :--- |
| `success` | `bool` | Indicates if the operation was successful (includes partial success code 210). |
| `submitted_count` | `int` | Number of items actually sent to the API (capped by `PUBLISH_LIMIT`). |
| `error_code` | `str` | Specific error code returned by the MCD response parsing. |
| `error_message` | `str` | Human-readable explanation of the result or failure. |

**Sources:** [scripts/capabilities/publish/service.py:16-22]()

## Service Functions

### publish_with_check
The primary entry point for the publish capability. It validates the target shop's existence and authorization status before attempting to distribute items. It also prepares the metadata used for the JSON output and snapshots.

[scripts/capabilities/publish/service.py:214-239]()

### publish_items
Handles the low-level HTTP communication. It constructs the request body using `offerIdList`, `channel`, and `shopCode`, then invokes the `/1688claw/skill/distributingoffer` endpoint.

[scripts/capabilities/publish/service.py:93-174]()

### load_products_by_data_id
Resolves a `data_id` (generated during a previous `search` command) into a list of 1688 product IDs by reading from the local search snapshot directory.

[scripts/capabilities/publish/service.py:49-64]()

### save_publish_snapshot
Persists the full request and response context to `1688-skill-data/publish/1688_{timestamp}.json`. This is critical for auditing and troubleshooting failed distribution attempts.

[scripts/capabilities/publish/service.py:80-90]()

**Sources:** [scripts/capabilities/publish/service.py:49-239](), [scripts/_const.py:27-27]()

## MCD Response Parsing Strategy

The 1688 AI Gateway returns a complex "MCD" (Model Communication Data) object. The service layer uses a tiered parsing strategy to extract the most relevant error code.

### Error Code Taxonomy
The system maps specific codes to user-friendly messages via `_ERROR_MESSAGES`:

| Code | Meaning | System Behavior |
| :--- | :--- | :--- |
| `210` | Partial Success | Treated as `success=True`. Some items failed; user is directed to the 1688 AI web UI. |
| `511` | Auth Expired | Treated as `success=False`. Downstream shop token is invalid. |
| `512` | Setup Incomplete | Treated as `success=False`. User has not configured distribution templates. |
| `500` | Service Error | Treated as `success=False`. Internal gateway or third-party tool failure. |

**Sources:** [scripts/capabilities/publish/service.py:25-30]()

### Parsing Logic
The function `_parse_error_code` implements a fallback mechanism:
1. It first attempts to parse `mcd.data` as a JSON string.
2. It looks for the first error code in the `outShops` array: `mcd.data.outShops[0].errorCode`.
3. If no shop-specific error is found, it falls back to the top-level `mcd.errorCode`.

[scripts/capabilities/publish/service.py:33-46]()

**Sources:** [scripts/capabilities/publish/service.py:33-46]()

## Logic Flow Diagrams

### Distribution Execution Flow
This diagram illustrates the transition from high-level CLI intent to the low-level API request and result formatting.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Intent: Publish Items"]
    end

    subgraph "Code Entity Space"
        B["publish_with_check()"]
        C["list_bound_shops()"]
        D["publish_items()"]
        E["api_post('/1688claw/skill/distributingoffer')"]
        F["_parse_error_code()"]
        G["format_publish_result()"]
        H["save_publish_snapshot()"]
    end

    A --> B
    B --> C
    C -- "Validate Shop" --> D
    D --> E
    E -- "MCD Response" --> F
    F --> D
    D -- "PublishResult" --> G
    D -- "Payload/Response" --> H
```
**Sources:** [scripts/capabilities/publish/service.py:93-239](), [scripts/capabilities/shops/service.py:10-25]()

### Data ID Resolution and Normalization
This diagram shows how product identifiers are retrieved and cleaned before the API call.

```mermaid
graph LR
    subgraph "Storage Space"
        S1[("SEARCH_DATA_DIR/*.json")]
    end

    subgraph "Code Entity Space"
        L["load_products_by_data_id()"]
        N["normalize_item_ids()"]
        P["publish_items()"]
    end

    S1 -- "Read Snapshot" --> L
    L -- "Raw IDs" --> N
    N -- "Unique IDs" --> P
```
**Sources:** [scripts/capabilities/publish/service.py:49-76](), [scripts/_const.py:25-25]()

## Result Formatting
The `format_publish_result` function converts the `PublishResult` dataclass into a Markdown string for the CLI output. It handles:
- **Capping Warnings**: Notifies the user if the input exceeded `PUBLISH_LIMIT` (20 items).
- **Success/Failure States**: Uses emojis (✅, ⚠️, ❌) and provides actionable advice based on the `error_code`.

[scripts/capabilities/publish/service.py:177-211]()

**Sources:** [scripts/capabilities/publish/service.py:177-211](), [scripts/_const.py:30-30]()

---

# Page: Shops Capability

# Shops Capability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/capabilities/search.md](references/capabilities/search.md)
- [references/capabilities/shops.md](references/capabilities/shops.md)
- [references/common/error-handling.md](references/common/error-handling.md)
- [scripts/capabilities/shops/cmd.py](scripts/capabilities/shops/cmd.py)
- [scripts/capabilities/shops/service.py](scripts/capabilities/shops/service.py)

</details>



The `shops` capability provides the functionality to discover and inspect downstream retail stores (e.g., Douyin, Pinduoduo, Taobao, Xiaohongshu) that are bound to the user's 1688 account. It serves as a critical prerequisite for the publish (铺货) pipeline by providing the necessary `shop_code` identifiers and verifying the authorization status of each store.

## CLI Command: `shops`

The `shops` command is the primary entry point for users and AI agents to retrieve the list of bound stores. It requires no additional arguments and relies on the Access Key (AK) configured in the environment or `openclaw.json`.

### Execution Flow
1. **AK Validation**: The command first attempts to retrieve the AK using `get_ak_from_env()` [scripts/capabilities/shops/cmd.py:18-23](). If missing, it returns a standardized error output directing the user to the `configure` command.
2. **Service Invocation**: It calls `check_shop_status()` to fetch and categorize store data [scripts/capabilities/shops/cmd.py:26]().
3. **Standardized Output**: The result is printed using `print_output`, containing both a human-readable Markdown table and a machine-readable JSON object [scripts/capabilities/shops/cmd.py:27-36]().

### Command-to-Code Mapping
The following diagram illustrates how the CLI command maps to the underlying service logic.

**Figure 1: Shops Command Data Flow**
```mermaid
graph TD
    subgraph "CLI Space"
        A["python3 cli.py shops"] --> B["scripts/capabilities/shops/cmd.py:main()"]
    end

    subgraph "Code Entity Space"
        B --> C["_auth.py:get_ak_from_env()"]
        B --> D["scripts/capabilities/shops/service.py:check_shop_status()"]
        D --> E["scripts/capabilities/shops/service.py:list_bound_shops()"]
        E --> F["_http.py:api_post('/1688claw/skill/searchshop')"]
    end

    subgraph "Response Space"
        F --> G["JSON Response from Gateway"]
        G --> H["scripts/capabilities/shops/service.py:Shop (Dataclass)"]
        H --> I["scripts/capabilities/shops/service.py:format_shop_list()"]
        I --> J["scripts/_output.py:print_output()"]
    end
```
Sources: [scripts/capabilities/shops/cmd.py:1-43](), [scripts/capabilities/shops/service.py:1-81]()

## Service Layer Implementation

The service layer manages the interaction with the 1688 API gateway and the transformation of raw API responses into structured domain objects.

### The `Shop` Dataclass
Stores are represented by the `Shop` dataclass [scripts/capabilities/shops/service.py:10-17](), which includes:
* `code`: The unique identifier for the shop (used as `--shop-code` in the publish command).
* `name`: The display name of the store.
* `channel`: The platform identifier (e.g., `douyin`, `pinduoduo`).
* `is_authorized`: A boolean indicating if the store's authorization is currently valid.

### Shop Discovery & Status
The `list_bound_shops` function performs the network request to the `/1688claw/skill/searchshop` endpoint [scripts/capabilities/shops/service.py:19-29](). It determines the `is_authorized` state by checking both `toolExpired` and `shopExpired` flags returned by the backend [scripts/capabilities/shops/service.py:41]().

The `check_shop_status` function provides a higher-level wrapper that categorizes shops into `valid` and `expired` lists, while also generating the Markdown representation [scripts/capabilities/shops/service.py:64-80]().

### Implementation Details
| Function | File | Description |
| :--- | :--- | :--- |
| `list_bound_shops()` | `scripts/capabilities/shops/service.py` | Fetches raw data and instantiates `Shop` objects. |
| `format_shop_list()` | `scripts/capabilities/shops/service.py` | Converts a list of `Shop` objects into a Markdown table. |
| `check_shop_status()` | `scripts/capabilities/shops/service.py` | Orchestrates fetching and categorization. |

Sources: [scripts/capabilities/shops/service.py:19-81]()

## Output Schema & Integration

The `shops` command outputs a standardized JSON structure. This data is used by AI agents to guide users toward the next steps in the e-commerce workflow.

### JSON Data Contract
```json
{
  "success": true,
  "markdown": "Markdown table with shop details...",
  "data": {
    "total": 2,
    "valid_count": 1,
    "expired_count": 1,
    "shops": [
      {
        "code": "260391138",
        "name": "My Douyin Store",
        "channel": "douyin",
        "is_authorized": true
      }
    ]
  }
}
```
Sources: [references/capabilities/shops.md:13-27](), [scripts/capabilities/shops/cmd.py:27-36]()

### Integration with Publish Pipeline
The `code` field (shop_code) retrieved from this capability is a mandatory parameter for the `publish` command. Without a valid `shop_code`, the publish pipeline cannot route products to the correct downstream destination.

**Figure 2: Capability Inter-dependency**
```mermaid
graph LR
    subgraph "Natural Language Space"
        User["'Show my stores'"] --> Agent["AI Agent"]
        Agent --> PublishReq["'Publish these to my Douyin store'"]
    end

    subgraph "Code Entity Space"
        Agent -- "calls" --> ShopCmd["scripts/capabilities/shops/cmd.py"]
        ShopCmd -- "returns" --> ShopCode["Shop.code (e.g. '260391138')"]
        PublishReq -- "triggers" --> PubCmd["scripts/capabilities/publish/cmd.py"]
        ShopCode -- "passed to --shop-code" --> PubCmd
    end
```
Sources: [references/capabilities/shops.md:34](), [scripts/capabilities/publish/cmd.py:1-40]()

## Error Handling & Recovery

The `shops` capability follows the unified error handling strategy defined in the core infrastructure.

| Scenario | Behavior | Agent Recovery Strategy |
| :--- | :--- | :--- |
| **AK Not Configured** | `success: false` with AK guide | Prompt user to run `configure` [scripts/capabilities/shops/cmd.py:19-23](). |
| **Expired Authorization** | `is_authorized: false` | Guide user to re-authorize in the 1688 AI App [references/capabilities/shops.md:45](). |
| **No Shops Found** | `total: 0` | Provide store opening guidance [references/capabilities/shops.md:44](). |
| **HTTP 429** | `SkillError` (Rate Limit) | Suggest waiting 1-2 minutes before retrying [references/common/error-handling.md:12](). |

Sources: [scripts/capabilities/shops/cmd.py:37-38](), [references/capabilities/shops.md:39-50](), [references/common/error-handling.md:1-20]()

---

# Page: Opportunities Capability

# Opportunities Capability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/capabilities/opportunities.md](references/capabilities/opportunities.md)
- [scripts/capabilities/opportunities/cmd.py](scripts/capabilities/opportunities/cmd.py)
- [scripts/capabilities/opportunities/service.py](scripts/capabilities/opportunities/service.py)

</details>



The `opportunities` capability provides access to the Business Opportunity Hotlist (商机热榜), a real-time data feed highlighting trending topics and popular items across major e-commerce and social platforms (1688, Taobao, and Xiaohongshu). It is designed to help sellers identify market trends and high-demand products for sourcing decisions.

## 1. Command Overview

The `opportunities` command is a read-only capability that requires a valid Access Key (AK) for HMAC-SHA256 signing but does not require additional session tokens [references/capabilities/opportunities.md:1-3]().

### CLI Usage
```bash
python3 cli.py opportunities
```
The command takes no additional arguments [references/capabilities/opportunities.md:11](). It triggers a workflow request to the backend with a fixed code: `offer_opportunity` [scripts/capabilities/opportunities/service.py:49-50]().

### Use Cases
*   **Real-time Trends:** Querying "what's hot in the last hour" or "current trending topics" [references/capabilities/opportunities.md:15]().
*   **Platform Specifics:** Identifying top-ranked items on Xiaohongshu, Taobao, or 1688 [references/capabilities/opportunities.md:16]().
*   **Strategic Sourcing:** Using "hot" and "trend" lists to decide which products to search for or publish [references/capabilities/opportunities.md:17]().

**Sources:** [references/capabilities/opportunities.md:1-17](), [scripts/capabilities/opportunities/service.py:49-50]()

## 2. Technical Architecture

The capability follows the standard shopkeeper pattern: a CLI entry point (`cmd.py`) invokes a service layer (`service.py`), which communicates with the 1688 API gateway via the shared HTTP client.

### Natural Language to Code Entity Mapping

The following diagram maps user-facing concepts to the specific code entities that implement them.

**Diagram: Opportunities Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Show me the hotlist'"]
        B["'Trending on Xiaohongshu'"]
        C["'Market Trends'"]
    end

    subgraph "Code Entity Space (scripts/capabilities/opportunities/)"
        D["cmd.py:main()"]
        E["service.py:fetch_opportunities()"]
        F["service.py:_build_markdown()"]
        G["service.py:_fmt_detail()"]
    end

    subgraph "API Gateway"
        H["/1688claw/skill/workflow"]
    end

    A --> D
    B --> D
    C --> D
    D -- "Invokes" --> E
    E -- "POST {code: offer_opportunity}" --> H
    H -- "Returns bizData" --> E
    E -- "Formats" --> F
    F -- "Extracts Top 3" --> G
```
**Sources:** [scripts/capabilities/opportunities/cmd.py:18-31](), [scripts/capabilities/opportunities/service.py:42-57]()

## 3. Implementation Details

### Data Flow

1.  **Authentication Check:** The `main()` function in `cmd.py` calls `get_ak_from_env()` to ensure credentials exist [scripts/capabilities/opportunities/cmd.py:22-27]().
2.  **API Request:** `fetch_opportunities()` executes an `api_post` to the workflow endpoint [scripts/capabilities/opportunities/service.py:50]().
3.  **Data Extraction:** The service extracts `bizData` from the response model [scripts/capabilities/opportunities/service.py:52]().
4.  **Markdown Rendering:** The `_build_markdown` function iterates through platforms (1688, taobao, xiaohongshu) and extracts `trend` and `hot` lists [scripts/capabilities/opportunities/service.py:21-39]().

### Output Schema

The output consists of two parts: a Markdown summary for human/agent consumption and a raw data object for programmatic use.

| Field | Type | Description |
| :--- | :--- | :--- |
| `markdown` | `string` | A formatted report showing the Top 3 items for each platform [scripts/capabilities/opportunities/service.py:10-18](). |
| `data` | `dict` | The raw `bizData` containing full trend and hot details [scripts/capabilities/opportunities/service.py:57](). |

**Sources:** [scripts/capabilities/opportunities/cmd.py:30-31](), [scripts/capabilities/opportunities/service.py:10-57]()

## 4. Data Processing Logic

The service layer applies specific formatting rules to the raw API response to ensure the output is concise and readable.

**Diagram: Data Transformation Pipeline**
```mermaid
flowchart LR
    subgraph "Input: API Response"
        R["Raw bizData JSON"]
    end

    subgraph "Processing: service.py"
        P1["Iterate Platforms"]
        P2["Extract 'trend' & 'hot'"]
        P3["_fmt_detail(max_topics=3)"]
    end

    subgraph "Output: print_output()"
        O1["Markdown Header: ## 商机热榜"]
        O2["Platform Section: ### 1688"]
        O3["List: - 1. TopicName"]
    end

    R --> P1
    P1 --> P2
    P2 --> P3
    P3 --> O1
    O1 --> O2
    O2 --> O3
```

### Formatting Rules
*   **Platform Grouping:** Data is grouped by platform (e.g., "1688", "taobao") [scripts/capabilities/opportunities/service.py:26-27]().
*   **Top-N Truncation:** By default, only the Top 3 topics are shown in the Markdown summary to prevent information overload [scripts/capabilities/opportunities/service.py:10]().
*   **Field Mapping:** The `topic` and `rank` fields are extracted from each item in the `detail` array [scripts/capabilities/opportunities/service.py:15-17]().

**Sources:** [scripts/capabilities/opportunities/service.py:10-39]()

## 5. Integration with Shop Daily

The data fetched by the `opportunities` capability serves as a critical input for the `shop_daily` report.

1.  **Enrichment:** The `shop_daily` service uses opportunity data to perform fuzzy matching against a shop's current products [scripts/capabilities/shop_daily/service.py:1-50]().
2.  **Fallback Mode:** If direct shop data is unavailable, `shop_daily` can operate in an "opportunities-only" mode to provide market context [references/capabilities/shop_daily.md:1-20]().
3.  **Analysis:** The LLM analyst uses these trends to suggest which products the user should focus on or source next.

**Sources:** [scripts/capabilities/shop_daily/service.py:1-50](), [references/capabilities/shop_daily.md:1-20]()

## 6. Error Handling

| Scenario | Behavior | Source |
| :--- | :--- | :--- |
| Missing AK | Prints error message and instructions to run `configure`. | [scripts/capabilities/opportunities/cmd.py:23-27]() |
| Empty `bizData` | Raises `ServiceError("商机接口返回为空")`. | [scripts/capabilities/opportunities/service.py:53-54]() |
| API Timeout | Standard `api_post` timeout handling (default 20s). | [scripts/capabilities/opportunities/service.py:42-50]() |
| Malformed Data | `_fmt_detail` returns an empty list if `detail` is not a list. | [scripts/capabilities/opportunities/service.py:11-12]() |

**Sources:** [scripts/capabilities/opportunities/cmd.py:23-27](), [scripts/capabilities/opportunities/service.py:11-54]()

---

# Page: Trend Capability

# Trend Capability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/capabilities/trend.md](references/capabilities/trend.md)
- [scripts/capabilities/trend/cmd.py](scripts/capabilities/trend/cmd.py)
- [scripts/capabilities/trend/service.py](scripts/capabilities/trend/service.py)

</details>



The **Trend Capability** provides technical insights into market trends, category performance, price distributions, and supply/demand ratios on the 1688 platform. It is exposed via the `trend` command and is primarily used by AI agents to perform market research or by the `shop_daily` capability to enrich reports with industry context.

## Overview and CLI Usage

The capability is designed to handle broad queries (e.g., categories, brands, or product lines) rather than specific long-tail product names. It utilizes the 1688 workflow API to fetch aggregated market intelligence.

### CLI Command
The entry point for this capability is `scripts/capabilities/trend/cmd.py` [scripts/capabilities/trend/cmd.py:18-41]().

```bash
python3 cli.py trend --query "大码女装"
```

*   **`--query` / `-q`**: Required. The keyword for trend analysis. It is recommended to keep this under 5 Chinese characters or 2 English words for optimal results [references/capabilities/trend.md:11-11]().

### Constraints and Strategies
*   **Single Query**: The interface accepts only one query at a time [references/capabilities/trend.md:15-15]().
*   **Broadness Requirement**: If a query is too specific, the service may return empty results. Users are advised to broaden their search terms in such cases [references/capabilities/trend.md:18-18]().
*   **Read-Only**: This capability is strictly for data retrieval and does not require business-level tokens, only a valid AK (Access Key) for request signing [references/capabilities/trend.md:3-3]().

**Sources:** [scripts/capabilities/trend/cmd.py:1-42](), [references/capabilities/trend.md:1-29]()

---

## Technical Implementation

The Trend Capability follows the standard capability pattern: a CLI wrapper (`cmd.py`) invoking a service layer (`service.py`) which communicates with the 1688 API via a signed HTTP POST request.

### Data Flow: Trend Request
The following diagram illustrates the transition from a CLI command to the service layer and the external API.

**Trend Data Flow Diagram**
```mermaid
sequenceDiagram
    participant CLI as "scripts/capabilities/trend/cmd.py"
    participant SVC as "scripts/capabilities/trend/service.py"
    participant HTTP as "scripts/_http.py"
    participant API as "1688 Workflow API"

    CLI->>SVC: fetch_trend(query="大码女装")
    SVC->>SVC: Validate query [line 16]
    SVC->>HTTP: api_post("/1688claw/skill/workflow", body)
    Note over HTTP: Signs request using HMAC-SHA256
    HTTP->>API: POST /1688claw/skill/workflow
    API-->>HTTP: Response {bizData: "..."}
    HTTP-->>SVC: model dict
    SVC->>SVC: Parse bizData into Markdown/JSON [line 22-32]
    SVC-->>CLI: {"markdown": str, "data": dict, "query_used": str}
    CLI->>CLI: print_output()
```
**Sources:** [scripts/capabilities/trend/cmd.py:31-35](), [scripts/capabilities/trend/service.py:9-32](), [scripts/_http.py:5-5]()

---

### Service Layer: `fetch_trend`
The core logic resides in `scripts/capabilities/trend/service.py`. It constructs a workflow request with the code `offer_hot` [scripts/capabilities/trend/service.py:19-19]().

#### Key Logic:
1.  **Validation**: Ensures the query is not empty [scripts/capabilities/trend/service.py:16-17]().
2.  **API Call**: Uses `api_post` to hit the `/1688claw/skill/workflow` endpoint [scripts/capabilities/trend/service.py:20-20]().
3.  **Data Normalization**: 
    *   If `bizData` is a string (typically Markdown from the server), it is used directly [scripts/capabilities/trend/service.py:26-27]().
    *   If `bizData` is a dictionary, it is formatted into a JSON code block within the Markdown output [scripts/capabilities/trend/service.py:28-29]().
4.  **Error Handling**: Raises `ServiceError` if the response is empty [scripts/capabilities/trend/service.py:23-24]().

**Sources:** [scripts/capabilities/trend/service.py:1-33]()

---

## Output Schema and Consumption

### Data Structure
The `bizData` returned by the API (and passed to the `raw` field in CLI output) typically includes:
*   **Category Trends**: Growth rates and seasonal shifts.
*   **Price Distribution**: Common price points for the queried niche.
*   **Supply/Demand Ratios**: Indicators of market saturation or opportunity.
*   **YoY Growth**: Year-over-year performance metrics.

### Integration with `shop_daily`
The `shop_daily` capability consumes trend data to provide context for a shop's performance. It uses the trend information to determine if a shop's growth or decline is aligned with the broader market [references/capabilities/trend.md:17-17]().

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'Show me market trends for women's shoes'"]
    end

    subgraph "Code Entity Space"
        TrendCMD["scripts/capabilities/trend/cmd.py"]
        FetchTrend["scripts/capabilities/trend/service.py:fetch_trend"]
        WorkflowAPI["Endpoint: /1688claw/skill/workflow"]
        OfferHot["Skill Code: 'offer_hot'"]
        ShopDaily["scripts/capabilities/shop_daily/service.py"]
    end

    UserQuery -->|"CLI: --query"| TrendCMD
    TrendCMD -->|"Calls"| FetchTrend
    FetchTrend -->|"Payload: bizParams"| WorkflowAPI
    WorkflowAPI -->|"Identified by"| OfferHot
    FetchTrend -.->|"Enriches"| ShopDaily
```
**Sources:** [scripts/capabilities/trend/cmd.py:20-20](), [scripts/capabilities/trend/service.py:19-20](), [references/capabilities/trend.md:17-17]()

### Error Taxonomy
| Error Type | Cause | Resolution |
| :--- | :--- | :--- |
| `ParamError` | Empty query [scripts/capabilities/trend/service.py:17]() | Provide a valid string to `--query`. |
| `ServiceError` | API returned null `bizData` [scripts/capabilities/trend/service.py:24]() | Usually indicates no trend data for very specific keywords. |
| `AuthError` | AK missing or invalid [scripts/capabilities/trend/cmd.py:24]() | Run `cli.py configure YOUR_AK`. |

**Sources:** [scripts/capabilities/trend/service.py:16-25](), [scripts/capabilities/trend/cmd.py:23-28]()

---

# Page: Shop Daily Report Capability

# Shop Daily Report Capability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/capabilities/shop_daily.md](references/capabilities/shop_daily.md)
- [scripts/capabilities/shop_daily/__init__.py](scripts/capabilities/shop_daily/__init__.py)
- [scripts/capabilities/shop_daily/cmd.py](scripts/capabilities/shop_daily/cmd.py)

</details>



The `shop_daily` capability provides a comprehensive analysis of a store's operational health, product performance, and market opportunities. It functions as a "Fetch-Analyze-Format" pipeline that aggregates data from multiple sources to generate a professional, executive-level report.

## Overview

The `shop_daily` command is a read-only capability that uses the Access Key (AK) signature to call the backend workflow API [references/capabilities/shop_daily.md:3-11](). Unlike other capabilities that focus on a single entity (like a product or a search query), `shop_daily` synthesizes store-level metrics with external market trends.

The capability is designed to handle two primary data paths:
1.  **Standard Path**: Fetches live store performance data, including active moving products and main product matrices [references/capabilities/shop_daily.md:21-29]().
2.  **Opportunities Fallback**: If store data is unavailable or the workflow fails, it automatically switches to a selection strategy mode based on local search snapshots and the "Business Opportunity Hotlist" [references/capabilities/shop_daily.md:34-34]().

### Core Components
- **CLI Entrypoint**: `scripts/capabilities/shop_daily/cmd.py` handles argument parsing and initial AK validation [scripts/capabilities/shop_daily/cmd.py:18-32]().
- **Service Layer**: `scripts/capabilities/shop_daily/service.py` orchestrates the data fetching and normalization logic [scripts/capabilities/shop_daily/cmd.py:15-15]().
- **LLM Persona**: Uses a "Senior E-commerce Data Analyst" persona to transform raw JSON data into structured Markdown [references/capabilities/shop_daily.md:58-66]().

## System Workflow

The following diagram illustrates the transition from the CLI command to the service layer and the resulting output formats.

### Shop Daily Execution Flow
```mermaid
graph TD
    subgraph "CLI Space (cmd.py)"
        START["main()"] --> AK_CHK["get_ak_from_env()"]
        AK_CHK -- "Success" --> SVC_CALL["fetch_shop_daily()"]
    end

    subgraph "Service Space (service.py)"
        SVC_CALL --> API_REQ["POST /1688claw/skill/workflow"]
        API_REQ -- "200 OK" --> NORM["Data Normalization"]
        API_REQ -- "500 / Empty" --> FALLBACK["opportunities_fallback mode"]
        NORM --> MD_GEN["Markdown Generation"]
        FALLBACK --> MD_GEN
    end

    subgraph "Output Space (_output.py)"
        MD_GEN --> OUT["print_output()"]
        OUT --> MD_REPORT["Markdown Report (User)"]
        OUT --> PAYLOAD["analysis_payload (Agent)"]
    end
```
**Sources**: [scripts/capabilities/shop_daily/cmd.py:18-36](), [references/capabilities/shop_daily.md:34-36](), [references/capabilities/shop_daily.md:159-162]()

## Output Formats

The capability produces two distinct outputs to serve both the end-user and the AI agent:

| Output Type | Destination | Content |
| :--- | :--- | :--- |
| **Markdown Report** | Terminal / UI | Structured report containing "Store Operational Status" and "Opportunity Insights" [references/capabilities/shop_daily.md:24-26](). |
| **Analysis Payload** | Agent Memory | Raw `bizData` and `analysis_payload` for further reasoning or follow-up questions [references/capabilities/shop_daily.md:35-36](). |

### Report Constraints
To maintain professional standards, the output is subject to strict formatting rules:
- **Prohibited Terms**: Phrases like "GMV", "Today/Yesterday", or "Last 7 Days" are banned to maintain a high-level strategic tone [references/capabilities/shop_daily.md:51-51]().
- **Tables**: The "Main Product Matrix" and "Product Recommendations" must use Markdown tables [references/capabilities/shop_daily.md:47-50]().
- **Fallback Behavior**: If no products are moving, the system outputs an encouraging statement rather than empty tables [references/capabilities/shop_daily.md:45-46]().

## Code Entity Map

This diagram bridges the natural language requirements to the specific code entities responsible for execution.

### Entity Mapping: Requirements to Code
```mermaid
classDiagram
    class CLI_Entry {
        <<scripts/capabilities/shop_daily/cmd.py>>
        +COMMAND_NAME: "shop_daily"
        +main()
    }
    class Service_Layer {
        <<scripts/capabilities/shop_daily/service.py>>
        +fetch_shop_daily()
        +GMV_KEYS
        +CHANNEL_PROFILES
    }
    class LLM_Reference {
        <<references/capabilities/shop_daily.md>>
        +AnalystPersona
        +opportunities_fallback
    }
    
    CLI_Entry ..> Service_Layer : "triggers"
    Service_Layer ..> LLM_Reference : "implements constraints from"
```
**Sources**: [scripts/capabilities/shop_daily/cmd.py:4-15](), [references/capabilities/shop_daily.md:58-75]()

---

## Child Pages

For detailed technical implementation and integration logic, refer to the following sub-pages:

### [Shop Daily Service Layer](#3.7.1)
Deep dive into the data normalization pipeline in `service.py`. Covers the `CHANNEL_PROFILES` engine, `PLATFORM_BONUS` calculations, and the health score logic. It also explains how the fallback handler utilizes local search snapshots when the primary API is unavailable.

### [Shop Daily Reference & LLM Integration](#3.7.2)
Documentation of the prompt engineering and persona definitions found in `references/capabilities/shop_daily.md`. Covers the three-stage output structure (Data Presentation, Operational Analysis, Selection Strategy) and the specific constraints required for AI-generated reports.

---

# Page: Shop Daily Service Layer

# Shop Daily Service Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/capabilities/shop_daily/service.py](scripts/capabilities/shop_daily/service.py)

</details>



The Shop Daily Service Layer, implemented in `scripts/capabilities/shop_daily/service.py`, provides the logic for the "Shop Daily Report" capability. It serves as a sophisticated data orchestration engine that fetches, normalizes, and analyzes performance metrics across multiple e-commerce channels (Douyin, Pinduoduo, Taobao, Xiaohongshu) to generate both structured JSON payloads and human-readable Markdown reports.

Sources: [scripts/capabilities/shop_daily/service.py:1-7]()

## Data Normalization Pipeline

The service layer manages the variability of upstream data through a robust normalization pipeline. Since shop data can originate from different user inputs or API responses, the system uses a fuzzy key-matching strategy to extract core metrics.

### Key Extraction Strategy
The system defines sets of potential keys for various metrics to ensure compatibility with diverse data schemas:
*   **GMV (Gross Merchandise Volume):** Uses `GMV_DAY_KEYS`, `GMV_7D_KEYS`, and generic `GMV_KEYS` (e.g., `gmv_1`, `yesterday_gmv`, `pay_gmv`) [scripts/capabilities/shop_daily/service.py:42-44]().
*   **Quantity (QTY):** Uses `QTY_DAY_KEYS` and `QTY_7D_KEYS` to track active item counts [scripts/capabilities/shop_daily/service.py:45-46]().
*   **Growth (DoD/WoW):** Uses `DOD_KEYS` (Day-on-Day) and `WOW_KEYS` (Week-on-Week) to identify growth percentages [scripts/capabilities/shop_daily/service.py:47-62]().

### Normalization Logic
The function `_normalize_channel_record` serves as the primary entry point for processing raw data objects. It performs the following:
1.  **Channel Resolution:** Maps various string inputs (e.g., "pdd", "淘宝") to a canonical channel ID using `CHANNEL_ALIASES` [scripts/capabilities/shop_daily/service.py:27-39]().
2.  **Numeric Cleaning:** `_safe_float` strips currency symbols ("元"), percentage signs ("%"), and handles Chinese punctuation [scripts/capabilities/shop_daily/service.py:140-155]().
3.  **Percentage Standardization:** `_normalize_percent` ensures that growth rates are represented as percentages (e.g., converting `0.05` to `5.0`) [scripts/capabilities/shop_daily/service.py:158-170]().

Sources: [scripts/capabilities/shop_daily/service.py:129-239]()

## Channel Profiling & Scoring Engine

The service provides strategic context to the raw data by applying channel-specific profiles and a "Platform Bonus" scoring system.

### Profiling Engine
The `CHANNEL_PROFILES` dictionary provides qualitative descriptions of each platform's characteristics, which are used to enrich the final report:
*   **Pinduoduo:** Price-sensitive, high-cost performance [scripts/capabilities/shop_daily/service.py:99]().
*   **Xiaohongshu:** Lifestyle-driven, high aesthetic value [scripts/capabilities/shop_daily/service.py:102]().

### Platform Bonus Logic
The `PLATFORM_BONUS` matrix defines the synergy between the source platform (where an opportunity is found) and the target channel (where the user's shop is located).
*   **Logic:** If a user is selling on **Pinduoduo**, opportunities sourced from **1688** receive a high bonus (+6), while **Taobao** sources receive a lower bonus (+2) [scripts/capabilities/shop_daily/service.py:119]().
*   **Purpose:** This weighting helps prioritize product recommendations that best fit the specific "vibe" and consumer base of the target shop.

Sources: [scripts/capabilities/shop_daily/service.py:98-123]()

## Opportunity Enrichment & Fallback

A core feature of the Shop Daily service is its ability to link a shop's underperforming categories to current market opportunities.

### Fuzzy Matching & Enrichment
When the system identifies a `low_sales_category` [scripts/capabilities/shop_daily/service.py:64-72](), it attempts to enrich this with market data:
1.  **Trend Integration:** Calls `fetch_trend` to get search heat and competition levels [scripts/capabilities/shop_daily/service.py:17]().
2.  **Opportunity Matching:** Uses `SequenceMatcher` [scripts/capabilities/shop_daily/service.py:7]() to perform fuzzy matching between the shop's categories and the hotlist fetched via `fetch_opportunities` [scripts/capabilities/shop_daily/service.py:14]().

### Local Search Fallback
If no active opportunities are found via the API, the system implements a fallback handler that scans `SEARCH_DATA_DIR` [scripts/capabilities/shop_daily/service.py:11](). It looks for local search snapshots to provide the user with "recent search history" as a proxy for market interest.

### Entity Relationship Diagram
The following diagram illustrates how the `shop_daily` service orchestrates data from other system capabilities.

**Shop Daily Data Flow**
```mermaid
graph TD
    SD_SERVICE["scripts/capabilities/shop_daily/service.py"]
    
    subgraph External_Capabilities ["External Capabilities"]
        OPP_S["capabilities.opportunities.service:fetch_opportunities"]
        TRD_S["capabilities.trend.service:fetch_trend"]
        SHP_S["capabilities.shops.service:check_shop_status"]
    end
    
    subgraph Data_Normalization ["Normalization Pipeline"]
        NORM_CH["_normalize_channel_record"]
        SAFE_F["_safe_float"]
        NORM_P["_normalize_percent"]
    end
    
    SD_SERVICE --> SHP_S
    SD_SERVICE --> OPP_S
    SD_SERVICE --> TRD_S
    
    OPP_S --> NORM_CH
    TRD_S --> NORM_CH
    
    NORM_CH --> SAFE_F
    NORM_CH --> NORM_P
    
    SD_SERVICE --> FB["Local Search Fallback (SEARCH_DATA_DIR)"]
```
Sources: [scripts/capabilities/shop_daily/service.py:11-17](), [scripts/capabilities/shop_daily/service.py:211-239]()

## Health Score Calculation

The service calculates a "Health Score" for each shop channel to provide an at-a-glance status.

| Component | Logic | Weighting / Factors |
| :--- | :--- | :--- |
| **Data Completeness** | `_score` in `_normalize_channel_record` | Count of non-null metrics (GMV, QTY, DoD, WoW) [scripts/capabilities/shop_daily/service.py:237](). |
| **Growth Bonus** | Positive DoD/WoW | Adds to the perceived health if growth is > 0 [scripts/capabilities/shop_daily/service.py:219-220](). |
| **Opportunity Match** | Category alignment | Higher scores for shops with categories matching high-heat trends [scripts/capabilities/shop_daily/service.py:82-88](). |

Sources: [scripts/capabilities/shop_daily/service.py:211-239](), [scripts/capabilities/shop_daily/service.py:82-88]()

## Output Generation

The service produces two distinct outputs: a structured Analysis Payload and a formatted Markdown Report.

### Markdown Generation
The report is structured into three sections:
1.  **Performance Overview:** A Markdown table displaying GMV, QTY, and growth rates for all active channels.
2.  **Channel Analysis:** Detailed breakdown using `CHANNEL_PROFILES` to explain platform-specific performance.
3.  **Opportunity Recommendations:** A list of "Actionable Insights" based on fuzzy-matched trends and price-band opportunities [scripts/capabilities/shop_daily/service.py:90-96]().

### Code-to-Entity Mapping
This diagram maps the logical report sections to the internal Python constants and functions responsible for their data.

**Report Component Mapping**
```mermaid
graph LR
    subgraph UI_Sections ["Markdown Report Sections"]
        S1["Performance Table"]
        S2["Channel Strategy"]
        S3["Market Opportunities"]
    end

    subgraph Code_Entities ["Service Layer Entities"]
        C1["GMV_KEYS / QTY_KEYS"]
        C2["CHANNEL_PROFILES"]
        C3["QUERY_HINTS / PLATFORM_BONUS"]
        F1["_fmt_currency / _fmt_percent"]
    end

    C1 --> S1
    F1 --> S1
    C2 --> S2
    C3 --> S3
```
Sources: [scripts/capabilities/shop_daily/service.py:41-62](), [scripts/capabilities/shop_daily/service.py:98-123](), [scripts/capabilities/shop_daily/service.py:172-183]()

---

# Page: Shop Daily Reference & LLM Integration

# Shop Daily Reference & LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/capabilities/shop_daily.md](references/capabilities/shop_daily.md)

</details>



The `shop_daily` capability provides a comprehensive business intelligence report by synthesizing shop sales data, main product matrices, and market opportunities. This page documents the integration logic between raw data retrieval and the LLM-driven analyst persona used to generate professional e-commerce reports.

## Overview and Purpose

The `shop_daily` command is a read-only capability that does not require additional parameters [references/capabilities/shop_daily.md:3-11](). It orchestrates a "Fetch-Analyze-Format" pipeline to transform raw API responses into a structured Markdown report suitable for business owners.

### Key Objectives
*   **Data Synthesis**: Combines internal shop performance with external market trends [references/capabilities/shop_daily.md:40-40]().
*   **Persona-Driven Analysis**: Uses a "Senior E-commerce Data Analyst" persona to interpret data [references/capabilities/shop_daily.md:58-66]().
*   **Resilient Reporting**: Automatically switches to an `opportunities_fallback` mode if shop data is unavailable [references/capabilities/shop_daily.md:34-34]().

## Data Flow & System Integration

The integration relies on the `/1688claw/skill/workflow` endpoint with a fixed body `{"code": "shop_daily"}` [references/capabilities/shop_daily.md:11-11]().

### Integration Logic Diagram
This diagram illustrates how the `shop_daily` command interacts with the LLM via the analysis payload and handles data fallback paths.

**Shop Daily Data Processing Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt: 'Show my daily report'"] --> B["LLM Agent"]
        B --> C["CLI: python3 cli.py shop_daily"]
    end

    subgraph "Code Entity Space (scripts/capabilities/shop_daily/)"
        C --> D["service.py: fetch_shop_daily_data()"]
        D --> E{"Success?"}
        E -- "Yes (200 OK)" --> F["Primary Data Path"]
        E -- "No (500/Empty)" --> G["opportunities_fallback Mode"]
        
        F --> H["Format analysis_payload"]
        G --> H
        
        H --> I["Apply Analyst Persona Template"]
    end

    subgraph "Output Generation"
        I --> J["Markdown: 店铺经营状态 (Shop Status)"]
        I --> K["Markdown: 精选商机深度洞察 (Opportunity Insights)"]
        J & K --> L["Final User Response"]
    end
```
Sources: [references/capabilities/shop_daily.md:23-34](), [references/capabilities/shop_daily.md:53-56]()

## LLM Integration: The Analyst Persona

The system uses a specific prompt template to transform the `analysis_payload` into a professional report. The persona is defined as a senior analyst with 8+ years of experience [references/capabilities/shop_daily.md:58-63]().

### Input Variables
The template requires two primary inputs mapped from the service layer:
*   `${input}`: Mapped from `data.analysis_payload.input_text` [references/capabilities/shop_daily.md:53-55]().
*   `${oppo}`: Mapped from `data.analysis_payload.oppo_text` [references/capabilities/shop_daily.md:53-55]().

### Three-Stage Output Structure
The LLM is instructed to generate the report in three distinct phases:

| Stage | Focus | Requirements |
| :--- | :--- | :--- |
| **Stage 1: Data Presentation** | Tabular Data | Must include "Shop Product Analysis Table" and "High Potential Query Recommendations" [references/capabilities/shop_daily.md:102-110](). |
| **Stage 2: Business Analysis** | Strategic Insights | Analysis of product consistency, opportunity matching, and channel suggestions [references/capabilities/shop_daily.md:111-117](). |
| **Stage 3: Sourcing Strategy** | Actionable Steps | Specific "Channel-Product Matching" and execution suggestions for short/medium term [references/capabilities/shop_daily.md:118-141](). |

Sources: [references/capabilities/shop_daily.md:102-141]()

## Constraints and Formatting Rules

To ensure professional quality and compliance with platform terminology, several constraints are enforced during the LLM generation process.

### Prohibited Terms
The output must **never** contain the following time-specific or internal platform metrics [references/capabilities/shop_daily.md:51-51](), [references/capabilities/shop_daily.md:148-148]():
*   `今日` (Today) / `昨日` (Yesterday)
*   `近7日` (Last 7 days) / `本周` (This week)
*   `GMV`

### Formatting Requirements
*   **Tables**: All product matrices and query lists must use Markdown table format [references/capabilities/shop_daily.md:144-144]().
*   **Visual Cues**: Key insights must be prefixed with the `【🔍 洞察】` tag [references/capabilities/shop_daily.md:145-145]().
*   **Main Product Matrix**: Must contain exactly three columns: `品类` (Category), `市场评估` (Market Evaluation), and `用户建议` (User Suggestions) [references/capabilities/shop_daily.md:47-47]().

## Fallback Mechanism: `opportunities_fallback`

When the primary shop data is unavailable (e.g., new shops or API errors), the system enters a fallback mode.

**Fallback Execution Logic**
```mermaid
graph LR
    subgraph "Error Handling"
        ERR["API 500 / Empty {}"] --> MODE["Set analysis_payload.mode = 'opportunities_fallback'"]
    end

    subgraph "LLM Behavior Change"
        MODE --> R1["Prohibit 'No Data' descriptions"]
        MODE --> R2["Focus on Sourcing Strategy Report"]
        MODE --> R3["Generate Channel-Strategy Match Table"]
    end
    
    R1 & R2 & R3 --> OUT["Output: Strategy Summary (P0 Queries)"]
```
Sources: [references/capabilities/shop_daily.md:34-34](), [references/capabilities/shop_daily.md:75-80](), [references/capabilities/shop_daily.md:107-110]()

### Fallback Behavior Rules
1.  **Silent Recovery**: Do not mention "fallback mode" or "data fetch failure" to the user [references/capabilities/shop_daily.md:76-76]().
2.  **Encouragement**: If sales are zero, output a natural, encouraging phrase instead of an empty table [references/capabilities/shop_daily.md:45-46]().
3.  **Strategy Focus**: Shift focus to "What to sell" and "Which channel to test first" [references/capabilities/shop_daily.md:79-79]().

Sources: [references/capabilities/shop_daily.md:34-141]()

---

# Page: Configure & Check Capabilities

# Configure & Check Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [references/capabilities/configure.md](references/capabilities/configure.md)
- [scripts/capabilities/check/cmd.py](scripts/capabilities/check/cmd.py)
- [scripts/capabilities/configure/cmd.py](scripts/capabilities/configure/cmd.py)
- [scripts/capabilities/configure/service.py](scripts/capabilities/configure/service.py)

</details>



The `configure` and `check` capabilities provide the foundational setup and diagnostic tools for the `1688-shopkeeper` skill. These commands manage the lifecycle of the Access Key (AK) and verify the operational readiness of the environment, including shop authorization and filesystem permissions.

## Configuration Lifecycle

The configuration system is designed to be "Gateway-first," prioritizing secure communication with the OpenClaw Gateway REST API to persist credentials without corrupting the `openclaw.json` structure (which may use JSON5). If the Gateway is unavailable, it falls back to direct file modification.

### AK Validation and Masking

Before any persistence attempt, the AK is validated against a strict format check in `validate_ak` [scripts/capabilities/configure/service.py:16-25](). It must be at least 32 characters long and consist of alphanumeric characters or specific symbols (`_`, `-`, `=`). To prevent sensitive data leakage in logs or terminal output, the `_mask_ak` function [scripts/capabilities/configure/cmd.py:18-21]() redacts the middle section of the key, showing only the first and last four characters.

### Persistence Strategy

The `configure` command follows a tiered persistence flow:
1.  **Gateway API**: Attempts a `PATCH` request to `{OPENCLAW_GATEWAY_URL}/api/config` [scripts/capabilities/configure/service.py:35-54](). This is the preferred method as it preserves comments and formatting in the global configuration.
2.  **Local File Fallback**: If the Gateway fails, `configure_via_file` [scripts/capabilities/configure/service.py:59-89]() manually parses `openclaw.json`, updates the `apiKey` field for the `1688-shopkeeper` entry, and removes legacy environment keys to prevent ambiguity.

### Configuration Flow and Synchronization

The following diagram illustrates the interaction between the CLI, the configuration service, and the OpenClaw environment.

**Configuration Persistence & Sync Flow**

```mermaid
sequenceDiagram
    participant CLI as "scripts/capabilities/configure/cmd.py"
    participant SVC as "scripts/capabilities/configure/service.py"
    participant GW as "OpenClaw Gateway API"
    participant FS as "openclaw.json (CONFIG_PATH)"

    CLI->>SVC: validate_ak(ak)
    SVC-->>CLI: is_valid: True
    CLI->>SVC: configure_via_gateway(ak)
    SVC->>GW: PATCH /api/config
    alt Gateway Success
        GW-->>SVC: 200 OK
        SVC-->>CLI: True
    else Gateway Failure
        SVC-->>CLI: False
        CLI->>SVC: configure_via_file(ak)
        SVC->>FS: Read/Update JSON
        FS-->>SVC: Write Success
        SVC-->>CLI: True
    end
    CLI->>CLI: Output Markdown with Sync Instructions
```
**Sources:** [scripts/capabilities/configure/cmd.py:24-57](), [scripts/capabilities/configure/service.py:28-89]()

## Status Reporting (Check Capability)

The `check` command provides a comprehensive diagnostic report of the skill's health. Unlike other capabilities, it resides entirely within its command file [scripts/capabilities/check/cmd.py:1-82]() as it primarily aggregates status from other subsystems.

### Diagnostic Components
1.  **AK Verification**: Checks if the AK is currently loaded into the environment using `get_ak_from_env` [scripts/capabilities/check/cmd.py:23-31]().
2.  **Shop Authorization**: If the AK is valid, it calls `list_bound_shops` [scripts/capabilities/shops/service.py:38-39]() to count bound stores and identify expired authorizations [scripts/capabilities/check/cmd.py:36-50]().
3.  **Filesystem Health**: Verifies that `SEARCH_DATA_DIR` is exists and is writable [scripts/capabilities/check/cmd.py:52-57]().

**Status Check Logic Map**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCheck["'check' command"]
        Result["Status Markdown Report"]
    end

    subgraph "Code Entity Space"
        CMD_CHECK["scripts/capabilities/check/cmd.py:check_status()"]
        AUTH_GET["scripts/_auth.py:get_ak_from_env()"]
        SHOP_SVC["scripts/capabilities/shops/service.py:list_bound_shops()"]
        CONST_DIR["scripts/_const.py:SEARCH_DATA_DIR"]
    end

    UserCheck --> CMD_CHECK
    CMD_CHECK --> AUTH_GET
    CMD_CHECK --> SHOP_SVC
    CMD_CHECK --> CONST_DIR
    CMD_CHECK --> Result
```
**Sources:** [scripts/capabilities/check/cmd.py:18-72](), [scripts/_auth.py:23-40](), [scripts/_const.py:15-20]()

## Implementation Details

### Key Functions

| Function | File | Description |
| :--- | :--- | :--- |
| `check_existing_config` | [scripts/capabilities/configure/service.py:92-115]() | Scans environment variables and `openclaw.json` (including legacy `env.ALI_1688_AK` paths) to find existing credentials. |
| `validate_ak` | [scripts/capabilities/configure/service.py:16-25]() | Enforces length and character set constraints on the Access Key. |
| `configure_via_gateway` | [scripts/capabilities/configure/service.py:28-57]() | Uses `requests.patch` to update the skill's `apiKey` via the OpenClaw Gateway. |
| `check_status` | [scripts/capabilities/check/cmd.py:18-72]() | Aggregates AK status, shop counts, and directory permissions into a unified dictionary. |

### Data Flow for Configuration Retrieval
When a user runs `cli.py configure` without arguments, the system invokes `check_existing_config` to report the current state. It prioritizes the active environment variable `ALI_1688_AK` over the static file [scripts/capabilities/configure/service.py:94-96](). If found in the file, it informs the user that a reload (e.g., `openclaw secrets reload`) may be required for the changes to take effect in the current session [scripts/capabilities/configure/cmd.py:52-56]().

**Sources:** [scripts/capabilities/configure/service.py:92-115](), [scripts/capabilities/configure/cmd.py:29-37](), [references/capabilities/configure.md:17-18]()

---

# Page: Data Contracts & Inter-Capability Communication

# Data Contracts & Inter-Capability Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/common/data-contracts.md](references/common/data-contracts.md)
- [scripts/_const.py](scripts/_const.py)

</details>



This page documents the formal protocols and data exchange mechanisms between the different capabilities of the `1688-shopkeeper` system. It defines the core identifiers, the filesystem-based persistence layer, and the dependency graph that governs how capabilities interact to complete e-commerce workflows.

## Overview of Data Flow

The system operates on a "decoupled-but-linked" architecture. While each capability (e.g., `search`, `publish`, `shops`) is an independent command, they share state through a standardized set of identifiers and local JSON snapshots stored in the workspace directory.

For details on how errors are communicated across these boundaries, see [Error Handling Reference](#4.1).

## Core Data Identifiers

Capabilities exchange data using three primary identifiers. These keys are the "glue" that allows an AI agent to chain multiple CLI calls into a coherent business process.

| Identifier | Producer | Consumer | Format | Description |
| :--- | :--- | :--- | :--- | :--- |
| `data_id` | `search` | `publish` | `YYYYMMDD_HHMMSS_mmm` | A timestamped ID representing a specific search result snapshot. |
| `product_id` | `search` | `publish` | Numeric String | The canonical 1688 Item ID found in `data.products[].id`. |
| `shop_code` | `shops` | `publish` | Numeric String | The unique identifier for a downstream store found in `data.shops[].code`. |

**Sources:**
- [references/common/data-contracts.md:5-12]()

## Capability Dependency Graph

The following diagram illustrates the functional dependencies between capabilities. No capability can function without the initial `configure` step (which establishes the Access Key), and the `publish` capability acts as a sink for data produced by `search` and `shops`.

### System Dependency Map
```mermaid
graph TD
    subgraph "Setup Phase"
        [configure] --> [openclaw.json]
    end

    subgraph "Discovery Phase"
        [search] -- "produces data_id" --> [Search_Snapshots]
        [shops] -- "provides shop_code" --> [Shop_List]
    end

    subgraph "Execution Phase"
        [Search_Snapshots] -- "product_id" --> [publish]
        [Shop_List] -- "target shop_code" --> [publish]
        [openclaw.json] -- "AK Auth" --> [search]
        [openclaw.json] -- "AK Auth" --> [shops]
        [openclaw.json] -- "AK Auth" --> [publish]
    end

    [publish] -- "writes results" --> [Publish_Snapshots]
```

**Sources:**
- [references/common/data-contracts.md:22-31]()
- [scripts/_const.py:40-42]()

## Filesystem Storage & Persistence

Capabilities persist state to specific directories within the `WORKSPACE_DIR` to ensure that data remains available between CLI invocations and to provide an audit trail for AI-driven actions.

### Data Directories
The root workspace is determined by the `OPENCLAW_WORKSPACE_DIR` environment variable, falling back to `~/.openclaw/workspace` [scripts/_const.py:51-54]().

| Data Type | Storage Path | Format/Structure |
| :--- | :--- | :--- |
| **Search Snapshots** | `{SEARCH_DATA_DIR}/1688_{data_id}.json` | Contains `query`, `channel`, `timestamp`, and a map of `products`. |
| **Publish Snapshots** | `{PUBLISH_DATA_DIR}/1688_{time}.json` | Only written during **actual** publish (non-dry-run). Contains request/response logs. |
| **Product Details** | `{PROD_DETAIL_DATA_DIR}/` | Cached metadata for specific item IDs. |

### Path Resolution Logic
The system uses `scripts/_const.py` as the single source of truth for these paths:
- `SEARCH_DATA_DIR`: `1688-skill-data/products` [scripts/_const.py:56]()
- `PUBLISH_DATA_DIR`: `1688-skill-data/publish` [scripts/_const.py:58]()
- `PROD_DETAIL_DATA_DIR`: `1688-skill-data/prod_detail` [scripts/_const.py:57]()

**Sources:**
- [scripts/_const.py:46-58]()
- [references/common/data-contracts.md:13-21]()

## Inter-Capability Communication Pattern

The transition from a search result to a published product follows a strict "Code Entity" flow. The `publish` command does not call the `search` function directly; instead, it retrieves data from the filesystem using the `data_id`.

### Search-to-Publish Data Handoff
```mermaid
sequenceDiagram
    participant CLI as cli.py
    participant S as capabilities/search
    participant FS as Filesystem (SEARCH_DATA_DIR)
    participant P as capabilities/publish

    CLI->>S: run(query="kettle", channel="douyin")
    S->>FS: Save 1688_20231027_103000_123.json
    S-->>CLI: Return JSON {data_id: "20231027_103000_123"}
    
    Note over CLI, P: AI Agent extracts data_id and product_id
    
    CLI->>P: run(data_id="20231027_103000_123", item_ids="12345")
    P->>FS: Load 1688_20231027_103000_123.json
    FS-->>P: Return Product Metadata
    P->>P: Execute Publish Logic
```

**Sources:**
- [references/common/data-contracts.md:7-11]()
- [scripts/_const.py:56-58]()

## Rules for Registering New Capabilities

To maintain system integrity, any new capability that shares data or relies on existing capabilities must adhere to these rules:
1. **Identifier Registration**: New cross-capability identifiers must be registered in `references/common/data-contracts.md` [references/common/data-contracts.md:3-5]().
2. **Constant Usage**: All filesystem paths must be defined in `scripts/_const.py` and must not be hardcoded in the capability logic [scripts/_const.py:5]().
3. **Dependency Declaration**: The dependency on `configure` (for AK/Auth) is mandatory for any capability making network requests.

---

## Child Pages
- [Error Handling Reference](#4.1) — Detailed mapping of error codes and recovery strategies for inter-capability failures.

---

# Page: Error Handling Reference

# Error Handling Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/capabilities/search.md](references/capabilities/search.md)
- [references/capabilities/shops.md](references/capabilities/shops.md)
- [references/common/error-handling.md](references/common/error-handling.md)
- [scripts/_errors.py](scripts/_errors.py)
- [scripts/_http.py](scripts/_http.py)

</details>



This page documents the unified error handling architecture of the `1688-shopkeeper` system. It covers the mapping between HTTP status codes and internal `SkillError` types, the automatic retry mechanisms, and the recovery strategies recommended for AI agents consuming this tool.

## Error Architecture Overview

The system employs a layered error handling strategy. Low-level network issues and HTTP status codes are intercepted by the HTTP client, mapped to specific business exceptions, and finally serialized into a standardized JSON response format for the CLI consumer.

### Natural Language to Code Entity Mapping

The following diagram illustrates how abstract error concepts (Natural Language Space) map to specific classes and logic within the codebase (Code Entity Space).

**Error System Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Invalid Key'"]
        B["'Too Many Requests'"]
        C["'Network Timeout'"]
        D["'Bad Input'"]
    end

    subgraph "Code Entity Space (scripts/_errors.py)"
        E["AuthError (401)"]
        F["RateLimitError (429)"]
        G["ServiceError (500)"]
        H["ParamError (400)"]
    end

    subgraph "Logic Flow (scripts/_http.py)"
        I["_handle_http_error()"]
        J["_handle_biz_error()"]
        K["_with_retry()"]
    end

    A --> E
    B --> F
    C --> G
    D --> H

    I --> E
    I --> F
    I --> H
    J --> E
    J --> F
    K --> G
```
**Sources:** [scripts/_errors.py:10-46](), [scripts/_http.py:29-87]()

---

## Unified Error Code Table

All capabilities follow a standardized error taxonomy. When a `SkillError` is raised, the CLI output will contain `success: false` and a `markdown` field describing the error.

| Error Code | Class Name | Meaning | Agent Recovery Strategy |
|:---|:---|:---|:---|
| **400** | `ParamError` | Invalid parameters (query, channel, etc.) | Validate user input; check for missing mandatory fields. |
| **401** | `AuthError` | AK invalid, expired, or missing | Trigger AK configuration flow; guide user to 1688 AI App. |
| **429** | `RateLimitError` | Request throttled by gateway | Suggest waiting 1-2 minutes before retrying. |
| **500** | `ServiceError` | Server-side failure or network exhaustion | Inform user of service issues; retry later. |
| **N/A** | Pre-check | AK not found in environment/config | Output Access Key guidance immediately. |

**Sources:** [references/common/error-handling.md:5-13](), [scripts/_errors.py:20-46]()

---

## Network Retry & Recovery

The system implements automatic resilience for transient network failures (e.g., `ConnectionError`, `Timeout`) using an exponential backoff strategy.

### Implementation Logic
The `_with_retry` decorator in `scripts/_http.py` manages the lifecycle of a request:
1. **Max Retries:** 3 attempts [scripts/_http.py:25-25]().
2. **Backoff Formula:** `min(1 * (2 ^ attempt), 10)` seconds [scripts/_http.py:44-44]().
3. **Target Exceptions:** Only `requests.exceptions.ConnectionError` and `requests.exceptions.Timeout` trigger a retry [scripts/_http.py:41-42]().

**Request Flow & Exception Handling**
```mermaid
sequenceDiagram
    participant S as Service Layer
    participant H as api_post (scripts/_http.py)
    participant R as _with_retry Decorator
    participant G as 1688 API Gateway

    S->>H: call api_post()
    H->>R: execute with retry logic
    loop Up to 3 Times
        R->>G: POST /path
        G-->>R: Connection Timeout
        Note over R: Sleep (Exponential Backoff)
    end
    R-->>H: Raise ServiceError (Retry Exhausted)
    H-->>S: Propagate SkillError
```
**Sources:** [scripts/_http.py:29-51](), [scripts/_http.py:90-105]()

---

## Agent Recovery Strategies

When the CLI returns `success: false`, the AI agent should parse the `markdown` field for keywords to determine the appropriate response.

### AK Guidance Flow (401 / Missing AK)
If the error identifies a missing or invalid Access Key (AK), the agent must provide instructions for the user to obtain a new one:
1. Direct the user to the **1688 AI App**.
2. Instruct them to copy the Access Key from the settings/interface.
3. Guide them to run the `configure` command [references/common/error-handling.md:9-11]().

### Capability-Specific Failures
Some errors are business-logic specific rather than system-wide:
*   **Search (Zero Results):** If `product_count` is 0, suggest broadening the query or removing channel filters [references/capabilities/search.md:121-121]().
*   **Shops (Authorization):** If `is_authorized` is `false`, prompt the user to re-authorize the specific store in the 1688 AI App [references/capabilities/shops.md:45-45]().
*   **Search (Data Gaps):** If `stats` is null, the agent should note that risk assessment is unavailable for those items [references/capabilities/search.md:122-122]().

**Sources:** [references/common/error-handling.md:21-27](), [references/capabilities/search.md:113-124](), [references/capabilities/shops.md:39-45]()

---

## Data Flow: From Exception to JSON Output

The transition from a Python exception to a standardized CLI output is handled by the command layer (`cmd.py` in various capabilities).

1.  **Service Layer:** Detects an issue (e.g., `resp.status_code == 429`) and raises a `RateLimitError` [scripts/_http.py:61-62]().
2.  **HTTP Client:** `_handle_biz_error` parses the JSON response from the server. If `success` is false, it extracts `msgCode` and maps it to a `SkillError` [scripts/_http.py:68-85]().
3.  **Command Layer:** Catches `SkillError`, extracts the `message` and `code`, and uses `scripts/_output.py` (referenced via capability docs) to print a JSON object containing `success: false` and the user-friendly `markdown` description [scripts/_errors.py:1-7]().

**Sources:** [scripts/_http.py:119-122](), [scripts/_errors.py:1-7](), [references/common/error-handling.md:21-27]()

---

# Page: E-commerce Operations Guide

# E-commerce Operations Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/faq/base.md](references/faq/base.md)
- [references/faq/platform-selection.md](references/faq/platform-selection.md)
- [references/faq/product-selection.md](references/faq/product-selection.md)

</details>



This guide provides a high-level overview of the operational knowledge base required to effectively use the `1688-shopkeeper` system for cross-platform e-commerce. It bridges the gap between technical tool execution and the strategic decisions required for successful store management.

The operational logic is stored within the `references/faq/` directory, which serves as the primary knowledge source for the AI agent when advising users on platform selection, product sourcing, and compliance.

## Operational Lifecycle Overview

The following diagram illustrates the relationship between the operational knowledge base and the system's core capabilities.

### Operations to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (Operations)"
        A["Platform Selection"]
        B["Product Sourcing"]
        C["Pricing Strategy"]
        D["Compliance/After-sales"]
    end

    subgraph "Code Entity Space (System)"
        E["shops capability"]
        F["search capability"]
        G["publish capability"]
        H["shop_daily capability"]
    end

    A -->|Configures| E
    B -->|Filters| F
    C -->|Input to| G
    D -->|Monitors via| H

    subgraph "Data Storage"
        I[("references/faq/*.md")]
    end

    I -.-> A
    I -.-> B
    I -.-> C
    I -.-> D
```
**Sources:** [references/faq/platform-selection.md:1-23](), [references/faq/product-selection.md:1-48]()

---

## 5.1 Platform Selection & New Store Setup
Choosing the right downstream platform is the first step in the operational workflow. The system supports **Douyin (抖店)**, **Pinduoduo (拼多多)**, **Taobao (淘宝)**, and **Xiaohongshu (小红书)**.

*   **Douyin:** Recommended for beginners due to low entry barriers and friendly dropshipping (代发) support [references/faq/platform-selection.md:13-13]().
*   **Pinduoduo:** High volume but requires strict price control and manual adjustments [references/faq/platform-selection.md:14-14]().
*   **Xiaohongshu:** Highly dependent on content creation; suitable for visually appealing products [references/faq/platform-selection.md:12-12]().

For detailed comparison and setup milestones (such as the 30-order break-even target), see **[Platform Selection & New Store Setup](#5.1)**.

**Sources:** [references/faq/platform-selection.md:3-19](), [references/faq/base.md:21-23]()

---

## 5.2 Product Selection Strategy
The `search` capability [scripts/capabilities/search/service.py:1-20]() should be guided by specific risk-mitigation and seasonal strategies.

*   **Risk Mitigation:** Avoid high-expectation, low-price items (e.g., 10 RMB kettles) that lead to "Refund Only" disputes [references/faq/product-selection.md:7-12]().
*   **Category Focus:** Prioritize "Broad Categories" with low operational complexity like stationery and home storage, while avoiding food or apparel [references/faq/product-selection.md:44-48]().
*   **Timing:** Products should be listed 7–14 days before a holiday or seasonal node [references/faq/product-selection.md:14-16]().

For the full sourcing calendar and quality filtering criteria, see **[Product Selection Strategy](#5.2)**.

**Sources:** [references/faq/product-selection.md:1-48]()

---

## 5.3 Listing Templates & Pricing
Before using the `publish` capability [scripts/capabilities/publish/cmd.py:1-45](), users must define pricing and logistics templates to ensure profitability.

*   **Pricing Logic:** Different multipliers are applied based on the platform (e.g., higher margins for Douyin to cover ad costs vs. aggressive pricing for Pinduoduo) [references/faq/platform-selection.md:13-14]().
*   **Logistics:** Critical to verify "Distributor Free Shipping" (分销包邮) to avoid unexpected shipping losses [references/faq/product-selection.md:29-31]().

For freight template configuration and attribute setting details, see **[Listing Templates & Pricing](#5.3)**.

**Sources:** [references/faq/product-selection.md:29-31](), [references/faq/platform-selection.md:5-5]()

---

## 5.4 Fulfillment, After-Sales & Compliance
Maintaining store health requires monitoring via the `shop_daily` capability and adhering to platform rules.

*   **Fulfillment:** Standardizing on 48-hour shipping and encrypted waybills (密文面单) is required for most platforms [references/faq/product-selection.md:33-35]().
*   **After-Sales:** Tracking the "Quality Refund Rate" (品质退款率) to identify and delist problematic SKUs [references/faq/product-selection.md:37-42]().
*   **Compliance:** Ensuring content follows white-background image requirements and title optimization rules to avoid platform penalties.

For detailed procedures on handling refunds and logistics exceptions, see **[Fulfillment, After-Sales & Content Compliance](#5.4)**.

**Sources:** [references/faq/product-selection.md:33-42](), [references/faq/base.md:15-20]()

---

# Page: Platform Selection & New Store Setup

# Platform Selection & New Store Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/faq/new-store.md](references/faq/new-store.md)
- [references/faq/platform-selection.md](references/faq/platform-selection.md)

</details>



This section provides a technical and operational overview of the downstream platforms supported by the `1688-shopkeeper` ecosystem. It details the strategic selection criteria for different e-commerce platforms and the technical requirements for initializing a new store to achieve break-even and growth milestones.

## Platform Comparison Matrix

The system categorizes downstream platforms based on their operational complexity, traffic drivers, and technical constraints. This data informs the `CHANNEL_MAP` used throughout the codebase to route requests and normalize data.

| Platform | Core Advantage | Risk / Threshold | Implementation Status |
| :--- | :--- | :--- | :--- |
| **Douyin (抖店)** | Low entry barrier, supports bulk price/freight sync. | Strict compliance; high risk of shop-wide bans. | Fully Supported |
| **Pinduoduo (拼多多)** | High conversion for price-sensitive goods. | Hostile to dropshipping; manual pricing required. | Fully Supported |
| **Xiaohongshu (小红书)** | High-precision, content-driven traffic. | High dependency on manual content creation. | Reference Only |
| **Taobao (淘宝)** | Mature ecosystem, high user base. | Strict internal controls; high entry threshold. | Reference Only |

### Technical Considerations for Selection
The selection of a platform impacts how the `publish` capability behaves. For instance, Douyin allows for automated freight template synchronization, while Pinduoduo requires manual intervention for pricing to maintain profit margins [references/faq/platform-selection.md:9-14]().

**Sources:**
- [references/faq/platform-selection.md:1-19]()

---

## New Store Initialization Pipeline

Setting up a new store involves moving from a "zero-state" to the "30-order milestone." This process is represented by the interaction between the `shops` capability (to verify status) and the `publish` capability (to populate the store).

### The 30-Order Milestone (Douyin)
For Douyin stores, the platform does not generate a service score or qualify the store for "Guess You Like" (猜你喜欢) traffic until 30 effective orders are completed [references/faq/new-store.md:5-5](). 

#### Break-even Strategy Flow
The following diagram illustrates the data flow from sourcing a product to achieving the first 30 orders.

**New Store Momentum Workflow**
```mermaid
graph TD
    subgraph "Natural Language Strategy"
        A["Select High-Demand Items"] --> B["Apply Low Markup (+1 RMB)"]
        B --> C["Enable Promotion Tools"]
    end

    subgraph "Code Entity Space"
        C --> D["scripts/capabilities/publish/service.py:publish_items"]
        D --> E["scripts/capabilities/shops/service.py:check_shop_status"]
        E --> F["scripts/capabilities/shop_daily/service.py:calculate_health_score"]
    end

    F -- "If Orders < 30" --> G["Low Visibility Mode"]
    F -- "If Orders >= 30" --> H["Active Service Score"]
```
**Sources:**
- [references/faq/new-store.md:5-8]()

---

## Operational Setup & Promotional Tools

To ensure a new store can process transactions and attract initial traffic, specific payment and promotional configurations must be active.

### Payment & Fulfillment Configuration
1.  **Payment Gateways:** For Douyin, both Alipay and WeChat Pay must be enabled to prevent order loss at checkout. Pinduoduo typically enables these by default [references/faq/new-store.md:10-12]().
2.  **Logistics:** Freight templates must be configured to handle remote area surcharges and transit fees, which are critical for maintaining the margins calculated in the `publish` service.

### Platform-Specific Growth Tools
The `1688-shopkeeper` agent leverages platform tools to boost new listings:

*   **Business Opportunity Center (商机中心):** The `opportunities` capability fetches high-demand product requirements. Aligning titles and attributes with these requirements grants the store "traffic tilt" (流量倾斜) [references/faq/new-store.md:23-27]().
*   **Pinduoduo Promotion Credits:** New stores receive ~200 RMB in promotion credits, which are ideal for initial testing without capital outlay [references/faq/new-store.md:14-16]().
*   **Good Review Rewards (好评返现):** Essential for early-stage stores to build social proof and qualify for platform-wide activities [references/faq/new-store.md:28-28]().

### Performance Tracking
The `shop_daily` command tracks the progress of these tasks. It monitors GMV tasks (e.g., hitting 500/2000/5000 RMB milestones) which directly impact the store's traffic rights [references/faq/new-store.md:30-32]().

**Platform Capability Mapping**
```mermaid
classDiagram
    class PlatformSelection {
        +String channel_code
        +evaluateRisk()
        +syncFreightTemplate()
    }
    class NewStoreSetup {
        +checkPaymentEnabled()
        +applyOpportunityMatch()
        +trackMilestones()
    }
    
    PlatformSelection <|-- DouyinHandler : "supports bulk sync"
    PlatformSelection <|-- PinduoduoHandler : "requires manual pricing"
    
    NewStoreSetup --> PlatformSelection : "uses"
    
    note for DouyinHandler "scripts/_const.py: CHANNEL_MAP['douyin']"
    note for PinduoduoHandler "scripts/_const.py: CHANNEL_MAP['pinduoduo']"
```

**Sources:**
- [references/faq/new-store.md:10-33]()
- [references/faq/platform-selection.md:9-14]()

---

# Page: Product Selection Strategy

# Product Selection Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/faq/product-selection.md](references/faq/product-selection.md)

</details>



This page documents the product selection logic and operational strategies used by the `1688-shopkeeper` system. It bridges high-level e-commerce principles with the technical filtering and scoring mechanisms implemented in the capability services.

## Overview of Selection Philosophy

For small-to-medium sellers (daily GMV 100–200 RMB), macro market data is less relevant than capturing local nodes and specific product windows. The strategy shifts from "analyzing the broad market" to "capturing time-sensitive nodes," and from "chasing trends" to "risk avoidance + precision selection" [references/faq/product-selection.md:3-6]().

## Selection Logic and Scoring

The system evaluates products based on a combination of relevance and efficiency metrics. While the AI agent drives the high-level query, the selection results are filtered through both pre-selection criteria and post-selection performance indicators.

### Core Metrics
| Metric | Description | Role |
| :--- | :--- | :--- |
| **Relevance** | Consistency between the product and user demand/query. | Primary Filter |
| **Efficiency Score** | Potential for sales movement (velocity). | Primary Ranking |
| **Quality Refund Rate** | Historical data indicating product stability. | Safety Guard |
| **TrustPass Years** | Duration of the supplier's 1688 membership. | Reliability Signal |
| **Return Rate** | Percentage of repeat buyers for the supplier. | Reliability Signal |

Sources: [references/faq/product-selection.md:37-42]()

### Selection Process Flow
The following diagram illustrates how natural language strategy translates into the data filtering logic within the system.

**Product Selection Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Strategy)"
        A["Capture Nodes"] --> B["Avoid High-Risk Categories"]
        B --> C["Filter by Service Capability"]
    end

    subgraph "Code Entity Space (Implementation)"
        D["search_products()"] --> E["Filter: 48h Shipping"]
        E --> F["Filter: Dropshipping (一件代发)"]
        F --> G["Score: Efficiency + Relevance"]
        G --> H["Post-Filter: Quality Refund Rate"]
    end

    C -.-> E
    C -.-> F
    G -.-> I["Standard JSON Output"]
```
Sources: [references/faq/product-selection.md:33-42]()

## Category Principles

To minimize operational overhead, the system encourages specific category constraints.

1.  **Broad Categories + Bulk Testing**: Avoid narrow niches. Recommended categories include Daily Necessities, Home Storage, Student Stationery, and Wedding Supplies [references/faq/product-selection.md:46]().
2.  **Low Operational Complexity**: Prioritize items requiring zero professional consultation and simple after-sales. Avoid Clothing (size issues), Beauty/Food (safety/shelf life), and DIY (high support) [references/faq/product-selection.md:47-48]().
3.  **Risk Product Avoidance**: Explicitly filter out low-price items with high expectations (e.g., 5 RMB scarves, 10 RMB kettles) as they lead to "Refund Only" disputes [references/faq/product-selection.md:7-12]().

## Seasonal and Holiday Sourcing

The system operates on a "node-based" calendar. Products must be listed **7–14 days** before the target event to allow for indexing and optimization [references/faq/product-selection.md:14-16]().

### Sourcing Calendar (Example)
The following table maps the temporal nodes to the specific product focus implemented in search queries.

| Month | Node | Product Focus |
| :--- | :--- | :--- |
| **Jan - Feb** | Spring Festival | Couplets, Storage Bags, Stationery Sets |
| **Feb / Aug** | Valentine's / Qixi | Gift Packaging, Desktop Ornaments |
| **May - June** | Mother's/Father's Day | Massage Tools, Thermos, Belts |
| **Aug - Sept** | Back to School | Pencil cases, Notebooks, Schoolbag charms |
| **September** | Mid-Autumn | Mooncake packaging, Lanterns, Tea sets |
| **Nov - Dec** | Double 11 / 12 | Home storage, Data cable organizers, Bulk daily goods |

Sources: [references/faq/product-selection.md:18-27]()

## Technical Filtering Criteria

When executing the `search` capability, the following criteria are applied to ensure fulfillment compatibility with downstream platforms like Pinduoduo or Taobao.

**System Filtering Logic**
```mermaid
graph LR
    subgraph "Search Capability (scripts/capabilities/search/)"
        S["search_products"] --> P["check_shipping_48h"]
        S --> D["check_dropshipping"]
        S --> F["check_distribution_shipping"]
    end

    subgraph "Requirement Check"
        P -- "Required" --> R1["48-hour Shipping"]
        D -- "Default" --> R2["One-piece Dropshipping"]
        F -- "Critical" --> R3["Free Shipping for Distribution"]
    end
```
*   **48-Hour Shipping**: Mandatory for platform compliance [references/faq/product-selection.md:33-35]().
*   **Distribution Free Shipping (分销包邮)**: Critical for Pinduoduo to avoid shipping cost losses [references/faq/product-selection.md:29-31]().
*   **Encrypted Waybills (密文面单)**: Required for privacy compliance [references/faq/product-selection.md:35]().

Sources: [references/faq/product-selection.md:29-35]()

---

# Page: Listing Templates & Pricing

# Listing Templates & Pricing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/faq/listing-template.md](references/faq/listing-template.md)

</details>



This section covers the operational and technical configuration of listing templates (铺货模板) within the 1688-shopkeeper ecosystem. It details pricing strategies across different downstream channels, filter configurations to mitigate sourcing risks, and fulfillment settings required for successful store operation.

## Pricing Strategies by Channel

Pricing logic varies significantly between downstream platforms due to differing fee structures and marketing tools. The system relies on the "Dropshipping Price" (代发价) as the primary cost basis.

### Channel-Specific Multipliers
| Platform | Multiplier | Strategy |
| :--- | :--- | :--- |
| **Douyin (抖店) / Xiaohongshu** | 2.0x | List at 2x cost; apply marketing discounts to reach ~1.3x effective price. |
| **Pinduoduo (拼多多)** | 1.08x | Template limit is 1.08x; manual price adjustment in the seller backend is required post-publish. |

### Price Selection Logic
The system recommends using the **Dropshipping Price** (代发价) including freight over "Smart Pricing" (智能价格) to ensure cost coverage stability. Users are advised to monitor loss warnings and adjust prices or delist items if procurement costs fluctuate.

**Sources:**
- [references/faq/listing-template.md:12-19]()
- [references/faq/listing-template.md:33-37]()

## Freight Template Configuration

Freight templates are a critical component of the publishing pipeline. Misconfiguration is a leading cause of operational losses.

### Implementation Patterns
1. **Supplier Synchronization**:
   - **Supported**: Douyin (inherits logistics costs and restricted delivery zones).
   - **Unsupported**: Pinduoduo.
2. **Custom Templates**: Must explicitly define:
   - Free shipping zones (包邮区域).
   - Buyer-paid zones (买家承担区域).
   - Restricted/Non-delivery zones (限售区域).

> [!CAUTION]
> 1688 often uses a "Low Item Price + High Freight" model. Direct synchronization without adjustment may lead to prohibitively high shipping costs for retail customers.

**Sources:**
- [references/faq/listing-template.md:3-10]()

## Filter & Optimization Settings

The publishing engine allows for various filters to intercept risky or low-quality products. The following table defines the recommended technical configuration for these filters.

### Recommended Filter Settings
| Filter Type | Recommendation | Technical Reasoning |
| :--- | :--- | :--- |
| **Dropshipping Support** | **Enable** | Intercepts items that do not support single-piece procurement. |
| **Delivery Time (> Threshold)** | **Enable** | Ensures compliance with platform fulfillment SLAs (e.g., 48h). |
| **Already Published** | **Enable** | Prevents duplicate listings within the same store. |
| **Remove External Links** | **Enable** | Strips 1688-specific URLs from descriptions to avoid platform penalties. |
| **Brand Interception** | **Disable** | 1688 platform governance has improved; enabling this blocks too many viable items. |
| **Title Reorganization** | **Disable** | Automated title restructuring often yields poor semantic results. |
| **Attribute (CPV) Filling** | **Disable** | Incorrectly mapped attributes lead to platform "misleading information" penalties. |

**Sources:**
- [references/faq/listing-template.md:21-41]()

## Fulfillment & Commitment Settings

Standardized fulfillment parameters ensure that published items meet platform requirements for shipping speed and consumer rights.

### Technical Specification Mapping
| Parameter | Value | Note |
| :--- | :--- | :--- |
| `ship_time_limit` | 48 Hours | Standard commitment for most categories. |
| `is_preorder` | False | Avoids the "Pre-sale" tag which reduces conversion. |
| `seven_day_return` | True | Required for most platform traffic incentives. |
| `category_mapping` | Smart Match | Use automated category alignment for initial publishing. |
| `image_optimization` | SKU Supplement | If main images are missing, prioritize using SKU-specific images. |

### Data Flow for Publishing
The following diagram illustrates how template settings are applied during the publishing lifecycle managed by `scripts/capabilities/publish/service.py`.

**Publishing Configuration Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["User Strategy (2x Price, 48h Ship)"]
    end

    subgraph "Code Entity Space"
        CMD["publish/cmd.py"]
        SVC["publish/service.py"]
        TMPL["Template Config (Internal)"]
        MCD["MCD API (Downstream Gateway)"]
    end

    UserConfig -->|"--shop-code"| CMD
    CMD -->|calls| SVC
    SVC -->|loads| TMPL
    TMPL -->|Price Multiplier| MCD
    TMPL -->|Fulfillment Commit| MCD
    TMPL -->|Filter Rules| SVC
    SVC -->|Filtered Data| MCD
```

**Sources:**
- [references/faq/listing-template.md:43-46]()
- [scripts/capabilities/publish/service.py:1-50]() (Inferred from context of service layer role)

## Summary Table of Operational Constants

| Setting Category | Recommended Value |
| :--- | :--- |
| **Price Basis** | Dropshipping Price (代发价) |
| **Discounting** | 0.99 (99折) for minimal threshold triggers |
| **Image Processing** | Avoid Mirroring/Reordering (Not recommended) |
| **Shipping** | 48h Delivery Commitment |

**Sources:**
- [references/faq/listing-template.md:33-46]()

---

# Page: Fulfillment, After-Sales & Content Compliance

# Fulfillment, After-Sales & Content Compliance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/faq/after-sales.md](references/faq/after-sales.md)
- [references/faq/content-compliance.md](references/faq/content-compliance.md)
- [references/faq/fulfillment.md](references/faq/fulfillment.md)

</details>



This section details the operational workflows and compliance requirements for managing orders, handling customer returns, and maintaining product listing health within the `1688-shopkeeper` ecosystem. It consolidates technical and operational guidance from the internal knowledge base to ensure seamless synchronization between 1688 (the upstream supplier) and downstream retail platforms (Douyin, Pinduoduo, etc.).

## 1. Fulfillment & Logistics Management

Fulfillment involves bridging the gap between a customer's purchase on a downstream store and the procurement of that item from 1688.

### 1.1 Auto-Purchase Configuration
To minimize "Timeout Delivery" (超时发货) penalties, the system recommends specific procurement settings. Downstream platforms often have strict 48-hour or even 24-hour shipping windows, while 1688 suppliers may operate on different timelines.

| Feature | Recommendation | Rationale |
| :--- | :--- | :--- |
| **Auto-Confirm Order** | Enabled | Reduces procurement lag to under 10 minutes. |
| **Manual Review** | Exceptions Only | Reserved for loss-making or price-anomaly orders. |

**Sources:** [references/faq/fulfillment.md:3-7]()

### 1.2 Transit Fee & Remote Area Management
Logistics costs vary significantly between platforms, particularly for remote areas like Xinjiang or Tibet.

*   **Transit Fees (中转费):** Douyin (抖店) may default to enabling transit delivery, charging the merchant ~2.5 RMB per order without explicit notification. This must be manually disabled in the logistics settings.
*   **Pinduoduo Policy:** Unlike Douyin, Pinduoduo typically covers the second-leg transit fee, requiring no merchant intervention.
*   **Remote Shipping:** When a downstream order is "Free Shipping" but the 1688 supplier charges for remote delivery, the merchant absorbs the difference. It is recommended to filter for "Distribution Free Shipping" (分销包邮) suppliers during the sourcing phase.

**Sources:** [references/faq/fulfillment.md:9-20]()

---

## 2. After-Sales & Returns Handling

The after-sales lifecycle requires careful synchronization of addresses and refund logic to prevent financial loss.

### 2.1 Return Address Logic
Default return addresses are often set to the merchant's personal location. This is a common failure point. Merchants must:
1.  Request the specific 1688 supplier's warehouse address.
2.  Update the downstream store's return address to match the 1688 source.

### 2.2 Refund & Shipping Cost Responsibility
The system follows a tiered logic for determining who pays for return logistics:

| Status | Condition | Responsibility |
| :--- | :--- | :--- |
| **Pre-shipment** | User cancels | Enable auto-processing to prevent shipping. |
| **In-transit** | Intercepted | Platform usually handles interception automatically. |
| **Received** | No quality issue | Customer pays shipping. |
| **Received** | Quality issue | 1688 Supplier pays (often via Freight Insurance). |

**Sources:** [references/faq/after-sales.md:3-11]()

### 2.3 Quality Refund Rate (品质退款率)
To protect store traffic weights, "Small Compensation" (小额补偿) is preferred over a full return for minor defects. This prevents the "Quality Refund Rate" from spiking, which downstream algorithms use to penalize product exposure.

**Sources:** [references/faq/after-sales.md:20-22]()

---

## 3. Content Compliance & Optimization

Content compliance ensures that product listings are not flagged by platform algorithms for "Low Quality" or "Misleading Information."

### 3.1 Product Health (商品体检) Priorities
The system categorizes listing issues by priority (P0 to P2). Automated tools and manual audits should focus on these in order:

| Priority | Issue Type | Impact |
| :--- | :--- | :--- |
| **P0** | Title Optimization | 28% |
| **P0** | Missing Key Attributes | 18% |
| **P0** | Category Misplacement | 14% |
| **P1** | No White-Background Image | 25% |
| **P1** | Low-Price Baiting | 3% |
| **P2** | Missing Video | 2% |

**Sources:** [references/faq/content-compliance.md:11-21]()

### 3.2 Image & Title Requirements
*   **White-Background Images:** Must be 800x800 pixels minimum, centered, with a pure white background. Standard 1688 images often fail this and require replacement.
*   **Title Logic:** The "Smart Title Recombination" feature during publishing is highly discouraged as it often produces unreadable or non-compliant results.
*   **Prohibited Terms:** Words like "24-hour shipping" or "Pre-sale" must be removed or rewritten to match the actual downstream fulfillment capability.

**Sources:** [references/faq/content-compliance.md:3-7](), [references/faq/content-compliance.md:22-28]()

---

## 4. Technical Data Flow Diagrams

### 4.1 Order Fulfillment Flow
This diagram maps the natural language "Auto-Purchase" concept to the logical flow between platforms.

**Order Sync and Procurement Flow**
```mermaid
graph TD
    subgraph "Downstream Store (e.g., Douyin/PDD)"
        A["Customer Order"] --> B["Payment Confirmed"]
    end

    subgraph "1688-Shopkeeper Logic"
        B --> C{"Auto-Confirm Enabled?"}
        C -- "Yes" --> D["Procure from 1688"]
        C -- "No" --> E["Manual Review Queue"]
        D --> F["Check for Transit Fees"]
        F --> G["Update Logistics Trace"]
    end

    subgraph "1688 Supplier"
        D --> H["Supplier Ships"]
        H --> G
    end
```
**Sources:** [references/faq/fulfillment.md:3-13]()

### 4.2 Compliance & Publishing Entity Mapping
This diagram bridges operational compliance rules to the data entities handled by the `publish` capability.

**Listing Compliance Mapping**
```mermaid
classDiagram
    class PublishTask {
        +String item_id
        +String shop_code
        +Boolean dry_run
    }
    class ProductMetadata {
        +String title
        +List attributes
        +List images
    }
    class ComplianceRules {
        +P0_TitleOptimization()
        +P1_WhiteBackgroundCheck()
        +AttributeValidation()
    }
    class OutputListing {
        +String sanitized_title
        +String processed_images
    }

    PublishTask --> ProductMetadata : "Loads"
    ProductMetadata --> ComplianceRules : "Validated by"
    ComplianceRules --> OutputListing : "Generates"
    
    note for ComplianceRules "Filters 1688 Watermarks\nEnforces 800x800 White BG\nRemoves Prohibited Terms"
```
**Sources:** [references/faq/content-compliance.md:3-28](), [scripts/capabilities/publish/service.py:1-20]() (implied by context)

---

## 5. Summary of Key Operational Constraints

*   **Time Sensitivity:** Downstream platforms require processing within 8 hours, whereas 1688 allows suppliers up to 14 days for certain responses. This mismatch requires active manual intervention (催发货) when automated systems lag.
*   **Service Interaction:** When 1688 suppliers are unresponsive, merchants are advised to search for the same item on Pinduoduo to ask other sellers for specifications (size charts, shipping times) to populate the AI knowledge base.
*   **Customer Service:** To bypass AI bots in Douyin and reach human agents for appeals, specific trigger phrases (e.g., mentioning "315" or "Consumer Protection") are utilized.

**Sources:** [references/faq/after-sales.md:13-18](), [references/faq/after-sales.md:29-33](), [references/faq/content-compliance.md:30-37]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [cli.py](cli.py)
- [references/common/data-contracts.md](references/common/data-contracts.md)
- [scripts/_auth.py](scripts/_auth.py)
- [scripts/_const.py](scripts/_const.py)
- [scripts/capabilities/publish/service.py](scripts/capabilities/publish/service.py)
- [scripts/capabilities/shop_daily/service.py](scripts/capabilities/shop_daily/service.py)

</details>



This glossary defines the technical terms, e-commerce jargon, and codebase-specific identifiers used within the `1688-shopkeeper` project. It serves as a reference for understanding the domain logic and data flow between capabilities.

## 1. Core Technical Terms

### Access Key (AK)
The primary credential used to authenticate requests to the 1688 AI gateway. It is a composite string containing an `AccessKeyID` and an `AccessKeySecret` [scripts/_auth.py:19-28](). In the codebase, it is typically handled as the `ALI_1688_AK` environment variable or stored in `openclaw.json` [scripts/_auth.py:62-67]().

### Canonicalization
The process of converting a request's URI and headers into a standard (canonical) format before signing. This ensures that the signature remains valid regardless of parameter order [scripts/_auth.py:78-107]().

### Skill Version
A version string (`1.0.1`) included in the `x-csk-version` header of every API request to identify the client version to the backend [scripts/_const.py:29](), [scripts/_auth.py:143]().

### Capability Discovery
The dynamic mechanism in `cli.py` that scans the `scripts/capabilities/` directory for `cmd.py` files to automatically register CLI subcommands [cli.py:36-56]().

## 2. E-commerce & Domain Jargon

### 铺货 (Publish / Distributing)
The process of selecting products from the 1688 wholesale marketplace and listing them on downstream retail platforms (Douyin, Pinduoduo, etc.) [scripts/capabilities/publish/service.py:2]().

### Downstream Shop (下游店铺)
The retail store bound to the user's 1688 account where products are published. Supported platforms include Douyin (`douyin`), Pinduoduo (`pinduoduo`), Taobao (`thyny`), and Xiaohongshu (`xiaohongshu`) [scripts/_const.py:12-26]().

### 商机 (Business Opportunity)
High-demand, low-supply market signals identified by 1688. The `opportunities` capability fetches these "Hotlists" to suggest trending products [SKILL.md:42-43]().

### 动销 (Sales Velocity / Active Items)
Refers to products that have generated actual sales within a specific period. In the `shop_daily` report, `qty_1` refers to items sold yesterday, and `qty_7` refers to items sold in the last 7 days [scripts/capabilities/shop_daily/service.py:45-46]().

### GMV (Gross Merchandise Volume)
The total monetary value of orders placed. The codebase tracks daily (`gmv_1`) and weekly (`gmv_7`) metrics [scripts/capabilities/shop_daily/service.py:42-44]().

## 3. Code Identifiers & Data Contracts

The following table maps natural language concepts to their specific code representations and data types.

| Concept | Code Entity / Key | Data Type | Source |
| :--- | :--- | :--- | :--- |
| **Search Snapshot ID** | `data_id` | `YYYYMMDD_HHMMSS_mmm` | [references/common/data-contracts.md:9]() |
| **1688 Item ID** | `product_id` / `offerId` | `str` (Numeric) | [references/common/data-contracts.md:10]() |
| **Shop Identifier** | `shop_code` | `str` (Numeric) | [references/common/data-contracts.md:11]() |
| **Platform Channel** | `channel` | `enum` (e.g., `thyny`) | [scripts/_const.py:12-18]() |
| **Signature Header** | `x-csk-sign` | `str` (Base64) | [scripts/_auth.py:173]() |

### System Name to Code Entity Mapping

The diagram below bridges the operational concepts found in the documentation with the specific classes and functions in the source code.

**Diagram: Operational to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Find Products'"]
        B["'Sync to Store'"]
        C["'Check Status'"]
    end

    subgraph "Code Entity Space"
        A -->|invokes| D["search_products()"]
        B -->|invokes| E["publish_with_check()"]
        C -->|invokes| F["check_shop_status()"]
        
        D -.->|defines in| D_FILE["scripts/capabilities/search/service.py"]
        E -.->|defines in| E_FILE["scripts/capabilities/publish/service.py"]
        F -.->|defines in| F_FILE["scripts/capabilities/shops/service.py"]
    end
```
**Sources:** [scripts/capabilities/shop_daily/service.py:14-17](), [scripts/capabilities/publish/service.py:214]()

## 4. Data Flow and Storage

The system relies on a specific directory structure for inter-capability communication, primarily using JSON files to pass state between `search` and `publish`.

**Diagram: Data ID Flow**
```mermaid
sequenceDiagram
    participant CLI as "cli.py search"
    participant SVC as "search_products()"
    participant FS as "SEARCH_DATA_DIR"
    participant PUB as "cli.py publish"

    CLI->>SVC: Request search results
    SVC->>FS: Save 1688_{data_id}.json
    Note over FS: Contains products: {id: {...}}
    PUB->>FS: load_products_by_data_id(data_id)
    FS-->>PUB: List of item_ids
    PUB->>PUB: publish_items(item_ids, shop_code)
```
**Sources:** [scripts/capabilities/publish/service.py:49-64](), [references/common/data-contracts.md:7-11](), [scripts/_const.py:56-58]()

### Directory Constants
*   `WORKSPACE_DIR`: The root for all skill data, defaulting to `~/.openclaw/workspace` [scripts/_const.py:51-54]().
*   `SEARCH_DATA_DIR`: Stores search snapshots used for subsequent publishing [scripts/_const.py:56]().
*   `PUBLISH_DATA_DIR`: Stores execution logs (snapshots) of formal publish actions for troubleshooting [scripts/_const.py:58]().

## 5. Error Taxonomy

The codebase uses a standardized error mapping for the AI agent to handle failures gracefully.

| Code | Label | Code Reference | Description |
| :--- | :--- | :--- | :--- |
| `210` | Partial Success | `_ERROR_MESSAGES["210"]` | Some items failed to publish; check 1688 backend [scripts/capabilities/publish/service.py:26](). |
| `511` | Auth Expired | `_ERROR_MESSAGES["511"]` | Downstream shop authorization has expired [scripts/capabilities/publish/service.py:27](). |
| `512` | Config Missing | `_ERROR_MESSAGES["512"]` | Publish settings not completed in 1688 AI App [scripts/capabilities/publish/service.py:28](). |
| `401` | Auth Error | `SkillError` | AK is missing or signature is invalid [SKILL.md:69](). |
| `429` | Rate Limit | `SkillError` | Too many requests; user should wait [SKILL.md:72](). |

**Sources:** [scripts/capabilities/publish/service.py:25-30](), [SKILL.md:60-75]()