<!-- source: DeepWiki mcp.deepwiki.com · repo openinterpreter/openinterpreter · page 9 SDKs and External Integrations · fetched 2026-11-19 -->

# SDKs and External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-runtime-build.yml](.github/workflows/python-runtime-build.yml)
- [.github/workflows/python-runtime-release.yml](.github/workflows/python-runtime-release.yml)
- [.github/workflows/python-sdk-release.yml](.github/workflows/python-sdk-release.yml)
- [codex-rs/exec/src/event_processor_with_human_output_tests.rs](codex-rs/exec/src/event_processor_with_human_output_tests.rs)
- [codex-rs/exec/src/event_processor_with_jsonl_output.rs](codex-rs/exec/src/event_processor_with_jsonl_output.rs)
- [codex-rs/exec/src/event_processor_with_jsonl_output_tests.rs](codex-rs/exec/src/event_processor_with_jsonl_output_tests.rs)
- [codex-rs/exec/src/exec_events.rs](codex-rs/exec/src/exec_events.rs)
- [codex-rs/exec/tests/event_processor_with_json_output.rs](codex-rs/exec/tests/event_processor_with_json_output.rs)
- [codex-rs/exec/tests/suite/add_dir.rs](codex-rs/exec/tests/suite/add_dir.rs)
- [codex-rs/exec/tests/suite/agents_md.rs](codex-rs/exec/tests/suite/agents_md.rs)
- [scripts/format.py](scripts/format.py)
- [sdk/python-runtime/README.md](sdk/python-runtime/README.md)
- [sdk/python/README.md](sdk/python/README.md)
- [sdk/python/_runtime_setup.py](sdk/python/_runtime_setup.py)
- [sdk/python/docs/api-reference.md](sdk/python/docs/api-reference.md)
- [sdk/python/docs/faq.md](sdk/python/docs/faq.md)
- [sdk/python/docs/getting-started.md](sdk/python/docs/getting-started.md)
- [sdk/python/examples/README.md](sdk/python/examples/README.md)
- [sdk/python/notebooks/sdk_walkthrough.ipynb](sdk/python/notebooks/sdk_walkthrough.ipynb)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
- [sdk/python/scripts/update_sdk_artifacts.py](sdk/python/scripts/update_sdk_artifacts.py)
- [sdk/python/src/openai_codex/__init__.py](sdk/python/src/openai_codex/__init__.py)
- [sdk/python/src/openai_codex/api.py](sdk/python/src/openai_codex/api.py)
- [sdk/python/src/openai_codex/generated/notification_registry.py](sdk/python/src/openai_codex/generated/notification_registry.py)
- [sdk/python/src/openai_codex/generated/v2_all.py](sdk/python/src/openai_codex/generated/v2_all.py)
- [sdk/python/src/openai_codex/types.py](sdk/python/src/openai_codex/types.py)
- [sdk/python/tests/test_artifact_workflow_and_binaries.py](sdk/python/tests/test_artifact_workflow_and_binaries.py)
- [sdk/python/tests/test_async_client_behavior.py](sdk/python/tests/test_async_client_behavior.py)
- [sdk/python/tests/test_client_rpc_methods.py](sdk/python/tests/test_client_rpc_methods.py)
- [sdk/python/tests/test_contract_generation.py](sdk/python/tests/test_contract_generation.py)
- [sdk/python/tests/test_public_api_runtime_behavior.py](sdk/python/tests/test_public_api_runtime_behavior.py)
- [sdk/python/tests/test_public_api_signatures.py](sdk/python/tests/test_public_api_signatures.py)
- [sdk/python/tests/test_real_app_server_integration.py](sdk/python/tests/test_real_app_server_integration.py)
- [sdk/python/uv.lock](sdk/python/uv.lock)
- [sdk/typescript/README.md](sdk/typescript/README.md)
- [sdk/typescript/eslint.config.js](sdk/typescript/eslint.config.js)
- [sdk/typescript/samples/basic_streaming.ts](sdk/typescript/samples/basic_streaming.ts)
- [sdk/typescript/src/codex.ts](sdk/typescript/src/codex.ts)
- [sdk/typescript/src/codexOptions.ts](sdk/typescript/src/codexOptions.ts)
- [sdk/typescript/src/events.ts](sdk/typescript/src/events.ts)
- [sdk/typescript/src/exec.ts](sdk/typescript/src/exec.ts)
- [sdk/typescript/src/index.ts](sdk/typescript/src/index.ts)
- [sdk/typescript/src/items.ts](sdk/typescript/src/items.ts)
- [sdk/typescript/src/thread.ts](sdk/typescript/src/thread.ts)
- [sdk/typescript/src/threadOptions.ts](sdk/typescript/src/threadOptions.ts)
- [sdk/typescript/src/turnOptions.ts](sdk/typescript/src/turnOptions.ts)
- [sdk/typescript/tests/abort.test.ts](sdk/typescript/tests/abort.test.ts)
- [sdk/typescript/tests/codexExecSpy.ts](sdk/typescript/tests/codexExecSpy.ts)
- [sdk/typescript/tests/exec.test.ts](sdk/typescript/tests/exec.test.ts)
- [sdk/typescript/tests/responsesProxy.ts](sdk/typescript/tests/responsesProxy.ts)
- [sdk/typescript/tests/run.test.ts](sdk/typescript/tests/run.test.ts)
- [sdk/typescript/tests/runStreamed.test.ts](sdk/typescript/tests/runStreamed.test.ts)

</details>



Open Interpreter (Codex) is designed to be consumed not just as a standalone CLI or TUI, but as an embedded agent within larger systems. Integration is achieved through high-level SDKs (TypeScript and Python), standardized protocols for editor support, and a dedicated network security layer.

## TypeScript SDK

The `@openai/codex-sdk` package is the primary vehicle for integrating Open Interpreter into Node.js applications, such as Electron-based IDEs or automated backend workflows [sdk/typescript/README.md:1-13](). 

The SDK operates by wrapping the `codex` Rust binary and communicating via a JSONL event bridge over stdin/stdout [sdk/typescript/README.md:5-6](). This ensures that the agent's logic remains consistent between the CLI and external integrations.

### Key Components
*   **`Codex` Class**: The main entry point for configuring the environment, including API keys, base URLs, and global configuration overrides [sdk/typescript/src/codex.ts:15-30]().
*   **`Thread` Class**: Manages a conversation session. It provides the `run()` method for simple request-response cycles and `runStreamed()` for real-time event processing [sdk/typescript/src/thread.ts:41-139]().
*   **`CodexExec`**: An internal utility that handles the `spawn` of the Rust process and the parsing of the JSONL stream into TypeScript objects [sdk/typescript/src/exec.ts:63-227]().

For implementation details, see [TypeScript SDK](#9.1).

## Python SDK

The `openai-codex` Python package allows for deep integration into Python-based data science workflows, automation scripts, and backend services [sdk/python/README.md:1-12]().

### Key Components
*   **`Codex` Client**: Manages authentication (ChatGPT, Device Code, or API Key) and lifecycle [sdk/python/README.md:31-60]().
*   **`Thread` Management**: Allows starting new threads or resuming existing ones from the local state database [sdk/python/README.md:19-29]().
*   **App Server Integration**: Unlike the TypeScript SDK which wraps the CLI, the Python SDK can also communicate with the `app-server` daemon via JSON-RPC 2.0 [sdk/python/tests/test_client_rpc_methods.py:1-50]().

For implementation details, see [Python SDK](#9.2).

## ACP and Editor Integration

Open Interpreter supports the **Agent Client Protocol (ACP)**, allowing it to function as a drop-in replacement for OpenAI Codex in supported editors like Zed.

*   **ACP Server**: The `acp-server` crate implements the protocol, enabling editors to treat Open Interpreter as a local agent that can read files, run commands, and provide code suggestions [codex-rs/exec/tests/event_processor_with_json_output.rs:1-30]().
*   **Event Mapping**: The system uses `EventProcessorWithJsonOutput` to translate internal Rust events into the standardized JSON formats required by external clients [codex-rs/exec/src/event_processor_with_jsonl_output.rs:58-140]().

For details on protocol specs and editor setup, see [ACP and Editor Integration](#9.3).

## Network Proxy

Security is a core pillar of external integration. The `network-proxy` crate provides a local network policy enforcement layer that intercepts agent traffic to ensure compliance with security boundaries.

### Capabilities
*   **Protocol Support**: Provides both an HTTP proxy and a SOCKS5 proxy to intercept outgoing tool-generated traffic.
*   **Policy Enforcement**: Implements an allow/deny system for domains and Unix sockets, preventing unauthorized data exfiltration during tool use.
*   **Integration with Sandbox**: The proxy integrates with the platform-specific sandboxes (Bubblewrap, Seatbelt) to ensure the agent's only path to the internet is through the controlled proxy.

For configuration details and security architecture, see [Network Proxy](#9.4).

## Architecture: SDK to Core Bridge

The following diagrams illustrate how the SDKs bridge the "Natural Language Space" of the user to the "Code Entity Space" of the Rust core.

### SDK Execution Flow (TypeScript)
```mermaid
graph TD
    subgraph "TypeScript (Natural Language Space)"
        User["User Input"] --> Thread["Thread.run() [sdk/typescript/src/thread.ts]"]
        Thread --> CodexExec["CodexExec.run() [sdk/typescript/src/exec.ts]"]
    end

    subgraph "Rust Core (Code Entity Space)"
        CodexExec -- "spawn('codex exec --experimental-json')" --> Main["run_main [codex-rs/exec/src/main.rs]"]
        Main --> Proc["EventProcessorWithJsonOutput [codex-rs/exec/src/event_processor_with_jsonl_output.rs]"]
        Proc --> JSONL["Stdout (JSONL Events)"]
    end

    JSONL -- "readline" --> CodexExec
    CodexExec --> Thread
```
**Sources:** [sdk/typescript/src/thread.ts:70-112](), [sdk/typescript/src/exec.ts:86-184](), [codex-rs/exec/src/event_processor_with_jsonl_output.rs:81-115]()

### Protocol Translation (Rust)
```mermaid
graph LR
    subgraph "Internal Events"
        SN["ServerNotification [codex-app-server-protocol]"]
    end

    subgraph "Translation Layer [codex-rs/exec/src/event_processor_with_jsonl_output.rs]"
        SN --> Map["map_item_with_id"]
        Map --> TE["ThreadEvent [codex-rs/exec/src/exec_events.rs]"]
    end

    subgraph "External Output"
        TE -- "serde_json::to_string" --> Stdout["JSONL Line"]
    end
```
**Sources:** [codex-rs/exec/src/event_processor_with_jsonl_output.rs:141-180](), [codex-rs/exec/src/exec_events.rs:9-37]()

## Integration Summary Table

| Integration Type | Primary Interface | Data Format | Use Case |
| :--- | :--- | :--- | :--- |
| **TypeScript SDK** | `npm @openai/codex-sdk` | JSONL over Stdio | Custom JS/TS Apps, Electron |
| **Python SDK** | `pip openai-codex` | JSON-RPC 2.0 / Stdio | Data Science, Python Automation |
| **ACP Server** | `codex --acp` | JSON-RPC 2.0 | Zed, VS Code, JetBrains |
| **Network Proxy** | `HTTP_PROXY` / `ALL_PROXY` | HTTP/SOCKS5 | Security Sandboxing, Air-gapping |

**Sources:** [sdk/typescript/README.md:1-6](), [sdk/python/README.md:1-12](), [codex-rs/exec/src/exec_events.rs:9-37]()

---

