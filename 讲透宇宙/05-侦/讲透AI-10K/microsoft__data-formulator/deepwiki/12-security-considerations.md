<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/data-formulator · page 12 Security Considerations · fetched 2026-11-19 -->

# Security Considerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.template](.env.template)
- [docker-compose.yml](docker-compose.yml)
- [py-src/data_formulator/agents/reasoning_log.py](py-src/data_formulator/agents/reasoning_log.py)
- [py-src/data_formulator/auth/gateways/oidc_gateway.py](py-src/data_formulator/auth/gateways/oidc_gateway.py)
- [py-src/data_formulator/auth/token_store.py](py-src/data_formulator/auth/token_store.py)
- [py-src/data_formulator/sandbox/docker_sandbox.py](py-src/data_formulator/sandbox/docker_sandbox.py)
- [py-src/data_formulator/sandbox/local_sandbox.py](py-src/data_formulator/sandbox/local_sandbox.py)
- [py-src/data_formulator/sandbox/not_a_sandbox.py](py-src/data_formulator/sandbox/not_a_sandbox.py)
- [py-src/data_formulator/security/path_safety.py](py-src/data_formulator/security/path_safety.py)
- [py-src/data_formulator/security/sanitize.py](py-src/data_formulator/security/sanitize.py)
- [src/app/AuthButton.tsx](src/app/AuthButton.tsx)
- [src/app/OidcCallback.tsx](src/app/OidcCallback.tsx)
- [src/app/oidcConfig.ts](src/app/oidcConfig.ts)
- [src/views/SourceTableShelf.tsx](src/views/SourceTableShelf.tsx)
- [tests/backend/agents/test_reasoning_logger.py](tests/backend/agents/test_reasoning_logger.py)
- [tests/backend/auth/test_oidc_gateway.py](tests/backend/auth/test_oidc_gateway.py)
- [tests/backend/auth/test_token_store.py](tests/backend/auth/test_token_store.py)
- [tests/backend/security/test_confined_dir_extended.py](tests/backend/security/test_confined_dir_extended.py)
- [tests/backend/security/test_global_model_security.py](tests/backend/security/test_global_model_security.py)
- [tests/frontend/unit/app/OidcCallback.test.tsx](tests/frontend/unit/app/OidcCallback.test.tsx)
- [tests/frontend/unit/app/getAccessToken.test.ts](tests/frontend/unit/app/getAccessToken.test.ts)

</details>



This document describes the security architecture and mechanisms implemented in Data Formulator to protect against common vulnerabilities, manage sensitive credentials, and ensure safe execution of user-provided and AI-generated code. Data Formulator implements a defense-in-depth model across session isolation, credential management, input sanitization, code sandboxing, and log filtering.

---

## Security Architecture Overview

Data Formulator's security model is designed to handle sensitive data and API keys in multi-user environments.

```mermaid
graph TB
    subgraph "Client Layer (Browser)"
        UI["React UI"]
        Vault["Credential Vault<br/>(Browser Memory)"]
    end

    subgraph "Backend Layer (Flask)"
        Auth["Auth Gateway<br/>(OIDC/OAuth2)"]
        Sanitize["SensitiveDataFilter<br/>(Log Sanitization)"]
        Routes["API Routes<br/>(Session Isolated)"]
    end

    subgraph "Execution Layer"
        LocalSB["LocalSandbox<br/>(Audit Hooks)"]
        DockerSB["DockerSandbox<br/>(Containerized)"]
        Confined["ConfinedDir<br/>(Path Safety)"]
    end

    UI -->|"Session Cookies / Bearer"| Auth
    Vault -->|"Temporary Headers"| Routes
    Routes -->|"Audit Log"| Sanitize
    Routes -->|"Code Execution"| LocalSB
    Routes -->|"Code Execution"| DockerSB
    LocalSB --> Confined
    DockerSB --> Confined
```

**Sources**: [py-src/data_formulator/security/sanitize.py:1-172](), [py-src/data_formulator/sandbox/local_sandbox.py:106-158](), [src/app/oidcConfig.ts:1-188]()

---

## Session and Identity Management

### Authentication Modes
Data Formulator supports three primary identity models configured via the `AUTH_PROVIDER` environment variable [.env.template:107-124]():

1.  **Anonymous (Default)**: No login required; uses browser-generated IDs.
2.  **Frontend OIDC (PKCE)**: The browser handles the OAuth2 flow. Tokens are stored in `localStorage` via `oidc-client-ts` [src/app/oidcConfig.ts:153-164]().
3.  **Backend OIDC (Confidential Client)**: The server handles the code exchange using `OIDC_CLIENT_SECRET`. Tokens are stored in a server-side `TokenStore` and never exposed to the browser [py-src/data_formulator/auth/gateways/oidc_gateway.py:6-18]().

### Session Isolation
All data operations are isolated by `session_id`. For local deployments, workspaces are stored in `DATA_FORMULATOR_HOME/workspaces/` [.env.template:40-48](). In multi-user authenticated modes, the system ensures that users can only access their own workspace directories [py-src/data_formulator/security/path_safety.py:1-40]().

**Sources**: [src/app/oidcConfig.ts:59-62](), [py-src/data_formulator/auth/gateways/oidc_gateway.py:139-168](), [.env.template:21-30]()

---

## Credential Vault and API Key Management

Data Formulator prevents API key leakage through a tiered management strategy:

### Global vs. User Models
*   **Global Models**: Configured via environment variables (e.g., `OPENAI_API_KEY`). These are resolved server-side by the `ModelRegistry`. The frontend only sees a `is_global: true` flag and never handles the actual key [tests/backend/security/test_global_model_security.py:36-52]().
*   **User Models**: Users can provide their own keys in the UI. These are stored in the frontend state and passed in the request header, but are **never** logged by the backend.

### SSRF Protection
To prevent the server from being used as an SSRF proxy, the `DF_ALLOWED_API_BASES` environment variable defines a glob-pattern allowlist for custom model endpoints [.env.template:88-104](). The server validates the `api_base` against this list before initiating any request [tests/backend/security/test_global_model_security.py:128-149]().

**Sources**: [tests/backend/security/test_global_model_security.py:107-127](), [.env.template:64-85](), [py-src/data_formulator/security/sanitize.py:115-146]()

---

## Code Sandboxing

Code execution is the most sensitive operation in Data Formulator. The system provides two primary sandbox implementations defined by the `SANDBOX` environment variable [.env.template:11]().

### Local Sandbox (Subprocess + Audit Hooks)
The `LocalSandbox` executes Python code in a persistent warm worker process [py-src/data_formulator/sandbox/local_sandbox.py:29-40](). It uses `sys.addaudithook` to enforce a strict security policy at the Python runtime level:

*   **File Access**: Restricts `open()` calls to the `_allowed_workspace` directory and standard library paths [py-src/data_formulator/sandbox/local_sandbox.py:112-120]().
*   **Network**: Blocks `socket.connect`, `socket.bind`, and related networking calls to prevent data exfiltration [py-src/data_formulator/sandbox/local_sandbox.py:139-141]().
*   **Process Control**: Blocks `os.system`, `subprocess`, and `fork` to prevent escaping the sandbox [py-src/data_formulator/sandbox/local_sandbox.py:122-136]().
*   **Environment Scrubbing**: Sensitive environment variables (containing "KEY", "SECRET", "TOKEN") are deleted in the worker process before code execution [py-src/data_formulator/sandbox/local_sandbox.py:43-48]().

### Docker Sandbox
For higher isolation, the `DockerSandbox` runs code in a transient container [py-src/data_formulator/sandbox/docker_sandbox.py:48-64]().
*   **Read-Only Mounts**: The workspace directory is mounted as `ro` (read-only) [py-src/data_formulator/sandbox/docker_sandbox.py:161]().
*   **Resource Limits**: Enforces `--memory 512m`, `--cpus 1`, and `--pids-limit 256` [py-src/data_formulator/sandbox/docker_sandbox.py:142-148]().
*   **Ephemeral**: The container is removed (`--rm`) immediately after execution [py-src/data_formulator/sandbox/docker_sandbox.py:144]().

**Sources**: [py-src/data_formulator/sandbox/local_sandbox.py:106-158](), [py-src/data_formulator/sandbox/docker_sandbox.py:104-135]()

---

## Path Safety and Log Sanitization

### ConfinedDir
The `ConfinedDir` utility (and related path safety checks) ensures that file operations are restricted to the workspace root. It prevents directory traversal attacks (e.g., `../../etc/passwd`) by resolving absolute paths and verifying they reside within the designated `DATA_FORMULATOR_HOME` [py-src/data_formulator/security/path_safety.py:1-40]().

### SensitiveDataFilter (Log Sanitization)
The system uses a `SensitiveDataFilter` to scrub logs before they are written to disk or shown in the UI. 
*   **Credential Redaction**: Uses regex patterns to identify and mask strings that look like API keys, Bearer tokens, or passwords [py-src/data_formulator/security/sanitize.py:177-183]().
*   **Error Sanitization**: The `sanitize_error_message` function strips internal stack traces and file paths, returning only the final exception summary to the client [py-src/data_formulator/security/sanitize.py:166-174]().
*   **LLM Error Classification**: Maps complex provider errors (e.g., 429 Rate Limit, 401 Unauthorized) to generic, safe messages to avoid leaking upstream implementation details [py-src/data_formulator/security/sanitize.py:149-163]().

```mermaid
graph LR
    RawLog["Raw Log Entry / Error"]
    Traceback["_extract_traceback_summary()"]
    Regex["Regex Redaction<br/>(Keys/Tokens)"]
    HTML["html.escape()"]
    SafeLog["Safe Log Output"]

    RawLog --> Traceback
    Traceback --> Regex
    Regex --> HTML
    HTML --> SafeLog
```

**Sources**: [py-src/data_formulator/security/sanitize.py:25-42](), [py-src/data_formulator/security/sanitize.py:115-146](), [py-src/data_formulator/security/sanitize.py:177-183]()

---

## Multi-User Safety Checks

When deployed in multi-user modes, Data Formulator enforces additional restrictions [.env.template:14-20]():
*   **DISABLE_DATA_CONNECTORS**: Can be set to `true` to prevent users from connecting to external databases (PostgreSQL, MySQL, etc.), which reduces the risk of credential exposure in anonymous deployments.
*   **DISABLE_CUSTOM_MODELS**: Prevents users from adding their own LLM endpoints, forcing the use of server-side configured global models.
*   **FLASK_SECRET_KEY**: Must be set to a persistent value to ensure that session cookies and agent code signatures remain valid across server restarts [.env.template:21-30]().

**Sources**: [.env.template:1-30](), [py-src/data_formulator/auth/gateways/oidc_gateway.py:194-201]()

---

