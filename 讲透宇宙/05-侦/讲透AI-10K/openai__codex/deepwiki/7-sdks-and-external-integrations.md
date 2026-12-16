<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex · page 7 SDKs and External Integrations · fetched 2026-11-19 -->

# SDKs and External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/python/README.md](sdk/python/README.md)
- [sdk/python/docs/api-reference.md](sdk/python/docs/api-reference.md)
- [sdk/python/docs/faq.md](sdk/python/docs/faq.md)
- [sdk/python/docs/getting-started.md](sdk/python/docs/getting-started.md)
- [sdk/python/examples/README.md](sdk/python/examples/README.md)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
- [sdk/python/scripts/update_sdk_artifacts.py](sdk/python/scripts/update_sdk_artifacts.py)
- [sdk/python/src/openai_codex/__init__.py](sdk/python/src/openai_codex/__init__.py)
- [sdk/python/src/openai_codex/_message_router.py](sdk/python/src/openai_codex/_message_router.py)
- [sdk/python/src/openai_codex/api.py](sdk/python/src/openai_codex/api.py)
- [sdk/python/src/openai_codex/async_client.py](sdk/python/src/openai_codex/async_client.py)
- [sdk/python/src/openai_codex/client.py](sdk/python/src/openai_codex/client.py)
- [sdk/python/src/openai_codex/generated/notification_registry.py](sdk/python/src/openai_codex/generated/notification_registry.py)
- [sdk/python/src/openai_codex/models.py](sdk/python/src/openai_codex/models.py)
- [sdk/python/tests/test_artifact_workflow_and_binaries.py](sdk/python/tests/test_artifact_workflow_and_binaries.py)
- [sdk/python/tests/test_client_rpc_methods.py](sdk/python/tests/test_client_rpc_methods.py)
- [sdk/python/tests/test_contract_generation.py](sdk/python/tests/test_contract_generation.py)
- [sdk/python/tests/test_public_api_runtime_behavior.py](sdk/python/tests/test_public_api_runtime_behavior.py)
- [sdk/python/tests/test_public_api_signatures.py](sdk/python/tests/test_public_api_signatures.py)
- [sdk/python/uv.lock](sdk/python/uv.lock)

</details>



This page provides a high-level overview of the official SDKs and external integration packages that expose Codex capabilities to external applications. As a parent page, it focuses on high-level architecture and subsystem relationships, while detailed implementation guides and API references are deferred to the child pages.

Sources: [sdk/python/README.md:1-4](), [sdk/python/docs/api-reference.md:8-53]()

## TypeScript SDK (`@openai/codex-sdk`)

The TypeScript SDK provides a native TypeScript and JavaScript interface for interacting with Codex. It exposes the core `Codex`, `Thread`, and `Turn` APIs, supports real-time streaming events, structured outputs, and seamless session resumption across turns.

For details on package structure, event handling, and usage patterns, see [TypeScript SDK](#7.1).

Sources: [sdk/python/README.md:1-4]()

## Python SDK (`openai-codex`)

The Python SDK (`openai-codex`) offers both synchronous (`Codex`) and asynchronous (`AsyncCodex`) clients for initializing threads, running conversation turns, managing authentication (API key, ChatGPT browser login, and device codes), and streaming progress. The SDK relies on an installed `openai-codex-cli-bin` runtime dependency to execute the underlying app-server protocol.

For details on client lifecycles, generated wire models, examples, and packaging, see [Python SDK](#7.2).

Sources: [sdk/python/README.md:1-4](), [sdk/python/docs/api-reference.md:8-53](), [sdk/python/pyproject.toml:5-20](), [sdk/python/docs/getting-started.md:14-20]()

## Shell Tool MCP Package (`@openai/codex-shell-tool-mcp`)

The `@openai/codex-shell-tool-mcp` npm package provides external tool integration for shell environments. It supplies patched Bash and Zsh runtimes utilizing `EXEC_WRAPPER`, sandbox-state capabilities, and `.rules` enforcement for secure tool execution.

For details on its architecture and configuration, see [Shell Tool MCP Package](#7.3).

Sources: [sdk/python/README.md:1-4]()

## Integration Architecture

The following diagrams illustrate how external applications bridge natural language intents into concrete code entities within the Python SDK and route them through the runtime package.

### Diagram: Python Application Turn Workflow

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        UserRequest["User request"]
        PythonApp["Python application"]
        UserRequest --> PythonApp
    end
    subgraph "Python SDK Code Entities"
        Codex["Codex"]
        ThreadStart["Codex.thread_start"]
        ThreadRun["Thread.run"]
        TurnResult["TurnResult"]
        Codex --> ThreadStart --> ThreadRun --> TurnResult
    end
    subgraph "Runtime"
        RuntimePackage["openai-codex-cli-bin"]
    end
    PythonApp --> Codex
    ThreadRun --> RuntimePackage
    TurnResult --> PythonApp
```
Sources: [sdk/python/README.md:14-29](), [sdk/python/src/openai_codex/api.py:78-105](), [sdk/python/src/openai_codex/api.py:134-173]()

### Diagram: Python SDK Thread Lifecycle and Wire Types

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        App["Application"]
        Continue["Continue conversation"]
        App --> Continue
    end
    subgraph "Python SDK Code Entities"
        Client["Codex"]
        Start["thread_start"]
        Resume["thread_resume"]
        StartParams["ThreadStartParams"]
        ResumeParams["ThreadResumeParams"]
        Thread["Thread"]
        Run["Thread.run"]
        Result["TurnResult"]
        Client --> Start
        Client --> Resume
        Start --> StartParams --> Thread
        Resume --> ResumeParams --> Thread
        Thread --> Run --> Result
    end
    App --> Client
    Continue --> Resume
    Result --> App
```
Sources: [sdk/python/src/openai_codex/api.py:46-75](), [sdk/python/src/openai_codex/api.py:134-173](), [sdk/python/docs/api-reference.md:51-53](), [sdk/python/docs/api-reference.md:70-90]()

## Summary of Integration Packages

| Integration | Primary Role | Further Details |
|---|---|---|
| TypeScript SDK | TypeScript/JavaScript application integration | [TypeScript SDK](#7.1) |
| Python SDK | Synchronous and asynchronous Python client integration | [Python SDK](#7.2) |
| Shell Tool MCP Package | Shell-oriented Model Context Protocol integration | [Shell Tool MCP Package](#7.3) |

Sources: [sdk/python/README.md:1-4]()

---

