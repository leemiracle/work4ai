<!-- source: DeepWiki mcp.deepwiki.com · repo next-1688/1688-shopkeeper · page 2 Core Infrastructure · fetched 2026-11-17 -->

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

