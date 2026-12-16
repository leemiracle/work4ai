<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/data-formulator · page 11 Troubleshooting · fetched 2026-11-19 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/log-sanitization.mdc](.cursor/rules/log-sanitization.mdc)
- [py-src/data_formulator/error_handler.py](py-src/data_formulator/error_handler.py)
- [py-src/data_formulator/security/log_sanitizer.py](py-src/data_formulator/security/log_sanitizer.py)
- [src/views/LocalInstallUpgradePanel.tsx](src/views/LocalInstallUpgradePanel.tsx)
- [src/views/LogViewerDialog.tsx](src/views/LogViewerDialog.tsx)
- [src/views/MessageSnackbar.tsx](src/views/MessageSnackbar.tsx)
- [tests/backend/errors/test_error_handler.py](tests/backend/errors/test_error_handler.py)
- [tests/backend/security/test_log_sanitizer.py](tests/backend/security/test_log_sanitizer.py)

</details>



This page provides diagnostic guidance and solutions for common issues encountered when installing, configuring, and using Data Formulator. It covers installation problems, model configuration failures, data loading errors, AI agent issues, and runtime errors.

For information about initial setup and configuration, see [Configuration](#2.3). For development environment issues, see [Local Development Setup](#8.1).

---

## Diagnostic Tools and Logging

Data Formulator provides built-in tools to inspect the internal state and backend logs, which are essential for debugging connectivity and execution issues.

### Backend Log Viewer
For local installations, the `LogViewerDialog` provides direct access to the server logs located at `<DATA_FORMULATOR_HOME>/logs/data_formulator.log`.

*   **Access:** Click the terminal icon in the AppBar (only visible when `serverConfig.IS_LOCAL_MODE` is true) [src/views/LogViewerDialog.tsx:7-14]().
*   **Features:**
    *   **Tail Logs:** View the latest 500 lines of server output [src/views/LogViewerDialog.tsx:44]().
    *   **Saved State:** Inspect the raw JSON of the `activeWorkspace` session state [src/views/LogViewerDialog.tsx:128-148]().
    *   **Auto-Folding:** Large JSON objects in logs (like agent conversations) are automatically folded for readability [src/views/LogViewerDialog.tsx:59-81]().

### Message Snackbar and Diagnostics
The `MessageSnackbar` component tracks all system notifications, errors, and warnings.

*   **Diagnostics:** Error messages from backend agents often include a `diagnostics` payload. Clicking "diagnostics" in the snackbar reveals the full JSON metadata for the failure [src/views/MessageSnackbar.tsx:53-101]().
*   **History:** The system retains the latest 30 messages, grouped by content to prevent flooding [src/views/MessageSnackbar.tsx:149-173]().

**Sources:** [src/views/LogViewerDialog.tsx:1-15]() [src/views/MessageSnackbar.tsx:19-27]()

---

## Installation and Setup Issues

### Python Version and Dependency Conflicts
Data Formulator requires Python 3.9 or higher.

**Problem: Installation fails with dependency conflicts**
**Solution:**
1. Create a fresh virtual environment.
2. Upgrade pip: `pip install --upgrade pip`.
3. Install via `pip install data_formulator`.

### Local Install Upgrade Panel
If you are using a hosted or anonymous deployment, certain features like database connectors are disabled for security [src/views/LocalInstallUpgradePanel.tsx:5-10]().

**Problem: "Data connectors require a local install" message appears.**
**Solution:** Follow the instructions in the `LocalInstallUpgradePanel` to install locally using `uvx`:
```bash
uvx --prerelease=allow data-formulator
```
This unlocks:
*   Live database connectors (Postgres, MySQL, Kusto, etc.) [src/views/LocalInstallUpgradePanel.tsx:126-132]().
*   Persistent workspaces and agent knowledge [src/views/LocalInstallUpgradePanel.tsx:138-140]().
*   Local credential management [src/views/LocalInstallUpgradePanel.tsx:142-144]().

**Sources:** [src/views/LocalInstallUpgradePanel.tsx:32-37]() [src/views/LocalInstallUpgradePanel.tsx:125-145]()

---

## Model Configuration and Connectivity

### Model Testing Workflow

```mermaid
graph TB
    User["User adds model in<br/>ModelSelectionDialog"]
    Config["ModelConfig object<br/>[src/app/dfSlice.ts]"]
    Hash["simpleHash function<br/>generates model.id"]
    TestEndpoint["POST /test-model<br/>[py-src/data_formulator/routes/model_routes.py]"]
    GetClient["get_client function<br/>[py-src/data_formulator/agents/client_utils.py]"]
    ClientClass["Client or OpenAIClientAdapter<br/>[py-src/data_formulator/agents/client.py]"]
    LLM_API["External LLM API<br/>(OpenAI, Azure, LiteLLM)"]
    
    User --> Config
    Config --> Hash
    Hash --> TestEndpoint
    TestEndpoint --> GetClient
    GetClient --> ClientClass
    ClientClass --> LLM_API
    
    LLM_API -->|"Success"| Success["status: 'ok'"]
    LLM_API -->|"Failure"| Error["AppError / ErrorCode<br/>[py-src/data_formulator/errors.py]"]
```

**Sources:** [py-src/data_formulator/agents/client_utils.py:26-158]() [src/views/ModelSelectionDialog.tsx:79-178]()

### Unified Error Classification
The backend uses `classify_and_wrap_llm_error` to map raw exceptions from providers into structured `AppError` objects [py-src/data_formulator/error_handler.py:76-100]().

| Error Code | Common Cause | Fix |
| :--- | :--- | :--- |
| `LLM_AUTH_FAILED` | 401 Unauthorized / Invalid Key | Check `api_key` in `ModelConfig` [py-src/data_formulator/error_handler.py:57-58]() |
| `LLM_RATE_LIMIT` | 429 Too Many Requests | Wait for quota reset; `retry` flag is set to `True` [py-src/data_formulator/error_handler.py:59-60]() |
| `LLM_CONTEXT_TOO_LONG` | Input data exceeds token limit | Reduce table rows or simplify instructions [py-src/data_formulator/error_handler.py:61-62]() |
| `LLM_TIMEOUT` | Network/Connection issues | Check `api_base` URL or increase `formulateTimeoutSeconds` [py-src/data_formulator/error_handler.py:65-66]() |
| `LLM_CONTENT_FILTERED` | Responsible AI trigger | Modify prompt to avoid sensitive/flagged content [py-src/data_formulator/error_handler.py:69-70]() |

**Sources:** [py-src/data_formulator/error_handler.py:55-73]() [py-src/data_formulator/errors.py:9-30]()

---

## Security and Data Privacy

### Log Sanitization
If you are sharing logs for troubleshooting, Data Formulator automatically attempts to redact sensitive information via `SensitiveDataFilter` [py-src/data_formulator/security/log_sanitizer.py:191-192]().

*   **Redacted Data:** Passwords in URLs, `api_key`, `client_secret`, `Bearer` tokens, and `connection_string` values are replaced with `***` or `[REDACTED]` [py-src/data_formulator/security/log_sanitizer.py:41-54]().
*   **Verification:** You can verify sanitization behavior in the test suite [tests/backend/security/test_log_sanitizer.py:29-172]().

### Error Response Safety
The `classify_and_wrap_llm_error` function ensures that original exception messages containing secrets (like full connection strings) are preserved in server logs but **never** sent to the client [py-src/data_formulator/error_handler.py:76-83](). The client only receives a `safe_message` [py-src/data_formulator/error_handler.py:84]().

**Sources:** [py-src/data_formulator/security/log_sanitizer.py:107-188]() [py-src/data_formulator/error_handler.py:133-142]()

---

## AI Agent and Sandbox Issues

### Python Execution Failures
When the Analyst Agent generates Python code, it is executed in a `SandboxSession`.

*   **Problem:** Code fails with `ImportError`.
    *   **Cause:** The sandbox only allows a pre-defined set of libraries (e.g., `pandas`, `numpy`).
    *   **Solution:** The agent should automatically attempt to repair the code using the error message [py-src/data_formulator/error_handler.py:87-100]().
*   **Problem:** Sandbox execution times out.
    *   **Solution:** Increase the timeout in the application settings. This is handled by the `stream_error_event` if the backend process hangs [py-src/data_formulator/error_handler.py:107-130]().

### Streaming Warnings
During an agent session, non-fatal issues (like a failed tool call that was recovered) are sent as `warning` events in the NDJSON stream [py-src/data_formulator/error_handler.py:137-157]().

*   **Logic:** Warnings are accumulated in `flask.g` and flushed to the frontend without terminating the request [py-src/data_formulator/error_handler.py:160-184]().

**Sources:** [py-src/data_formulator/error_handler.py:107-130]() [py-src/data_formulator/error_handler.py:182-194]()

---

## Visualization and UI Troubleshooting

### Chart Rendering Pipeline

```mermaid
graph LR
    Chart["Chart object<br/>[src/app/dfSlice.ts]"]
    Assemble["assembleVegaChart<br/>[src/app/utils.tsx]"]
    VegaEmbed["vega-embed<br/>Library"]
    ErrorBound["AppError Boundary<br/>[src/app/App.tsx]"]
    
    Chart --> Assemble
    Assemble --> VegaEmbed
    VegaEmbed -->|"Render Fail"| ErrorBound
    ErrorBound --> MessageSnackbar["MessageSnackbar<br/>[src/views/MessageSnackbar.tsx]"]
```

**Common Visualization Issues:**
*   **Empty Chart:** Verify that the `prepVisTable` function is receiving data. Check the `ConceptShelf` to ensure fields are correctly mapped.
*   **Type Mismatch:** If a quantitative field is treated as nominal, Vega-Lite may fail. Use the `SelectableDataGrid` to verify inferred types [src/app/dfSlice.ts]().

**Sources:** [src/views/MessageSnackbar.tsx:103-146]() [src/app/utils.tsx]()

---

