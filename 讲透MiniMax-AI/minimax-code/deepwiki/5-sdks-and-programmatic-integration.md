<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/minimax-code · page 5 SDKs and Programmatic Integration · fetched 2026-12-14 -->

# SDKs and Programmatic Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-sdk-release.yml](.github/workflows/python-sdk-release.yml)
- [packages/code-sdk-python/CHANGELOG.md](packages/code-sdk-python/CHANGELOG.md)
- [packages/code-sdk-python/README.md](packages/code-sdk-python/README.md)
- [packages/code-sdk-python/RELEASING.md](packages/code-sdk-python/RELEASING.md)
- [packages/code-sdk-python/pyproject.toml](packages/code-sdk-python/pyproject.toml)
- [packages/code-sdk-python/scripts/release_check.py](packages/code-sdk-python/scripts/release_check.py)
- [packages/code-sdk-python/src/minimax_code/__init__.py](packages/code-sdk-python/src/minimax_code/__init__.py)
- [packages/code-sdk-python/tests/test_release_check.py](packages/code-sdk-python/tests/test_release_check.py)
- [packages/code-sdk-python/uv.lock](packages/code-sdk-python/uv.lock)

</details>



## Purpose and Scope

The SDKs and Programmatic Integration layer provides official programmatic interfaces for driving the MiniMax Code (`mcode`) agent from external applications, CI/CD pipelines, and custom agent architectures. Rather than coupling directly to internal database states or runtime modules, both official SDKs communicate with the CLI via a stable subprocess boundary using the `stream-json` protocol and a strict exit-code contract. 

This parent page summarizes the integration architecture, shared protocol patterns, and the two official client libraries: the TypeScript SDK (`@minimax-ai/code-sdk`) and the Python SDK (`minimax_code`).

Sources:
- `packages/code-sdk-python/README.md:5-8` [packages/code-sdk-python/README.md]()

---

## Programmatic Integration Architecture

Both SDKs operate on a unified design principle: **one Turn equals one CLI subprocess execution**. When a client invokes a run or stream operation, the SDK invokes `mcode exec --output-format=stream-json` [packages/code-sdk-python/README.md:6-8], passing prompts and configuration via stdin or arguments, and consuming incremental structured events from stdout. State persistence across multi-turn sessions is managed by passing the session identifier (`--session <id>`) to subsequent process invocations.

### Diagram: SDK-to-CLI Subprocess Bridge

```mermaid
graph TD
    ClientCode["ClientCode"] -->|Calls run / runStreamed| SDKDriver["MCode / Thread (client.py / mcode.ts)"]
    SDKDriver -->|Spawns Subprocess| CLIProcess["mcode exec --output-format=stream-json"]
    CLIProcess -->|Streams JSON Lines| EventParser["StreamedTurn / EventParser"]
    EventParser -->|Yields Typed Events| ClientCode
    
    subgraph "Natural Language Space"
        ClientCode
    end

    subgraph "Code Entity Space"
        SDKDriver
        CLIProcess
        EventParser
    end
```

Sources:
- `packages/code-sdk-python/README.md:6-12` [packages/code-sdk-python/README.md]()

---

## Stream-JSON Protocol and Exit-Code Contract

Communication relies on newline-delimited JSON (`stream-json`) events emitted by the CLI during execution. These events include item state changes (`item.started`, `item.updated`, `item.completed`), tool invocations, and final status events like `exec.completed` or `turn.failed`.

The CLI returns well-defined exit codes upon completion, which both SDKs map to structured, typed error classes (such as invocation errors, protocol mismatches, validation failures, and timeout aborts).

### Diagram: Turn Execution and Event Flow

```mermaid
graph TD
    UserPrompt["UserPromptRequest"] -->|ThreadRun| MCodeExec["mcode exec Subprocess"]
    MCodeExec -->|Stdout Stream| StreamJsonParser["StreamJson Event Stream"]
    StreamJsonParser -->|Parsed Event| EventFilter["Event Normalization Filter"]
    EventFilter -->|Final Turn Result| ThreadReturn["Turn Object / Usage Stats"]

    subgraph "Natural Language Space"
        UserPrompt
    end

    subgraph "Code Entity Space"
        MCodeExec
        StreamJsonParser
        EventFilter
        ThreadReturn
    end
```

Sources:
- `packages/code-sdk-python/README.md:76-82` [packages/code-sdk-python/README.md]()

---

## 5.1 Python SDK (`minimax_code`)

The Python SDK (`minimax_code`) mirrors the TypeScript SDK capabilities, providing both asynchronous (`MCode`, `Thread`, `StreamedTurn`) and synchronous (`SyncMCode`, `SyncThread`) APIs for Python 3.10+ environments [packages/code-sdk-python/README.md:11-20, 102-110]. It manages automatic process lifecycle handling, signal-based cancellation (`SIGTERM`), workspace directory pinning, and comprehensive exception taxonomies [packages/code-sdk-python/README.md:85-98].

For complete details on client initialization, session resumption, type definitions, error handling, testing suites, and release validation workflows, see [Python SDK (minimax_code)](#5.1).

Sources:
- `packages/code-sdk-python/README.md:1-154` [packages/code-sdk-python/README.md]()
- `packages/code-sdk-python/src/minimax_code/__init__.py:3-32` [packages/code-sdk-python/src/minimax_code/__init__.py]()

---

## 5.2 TypeScript Code SDK

The TypeScript SDK (`@minimax-ai/code-sdk`) provides native programmatic integration for Node.js environments (`packages/code-sdk`). It features zero runtime dependencies, ESM support with CommonJS backward compatibility via `require()`, robust CLI path resolution strategies, and strict TypeScript typing for all execution options and event payloads.

For complete details on driver mechanics in `mcode.ts`, argument building, thread/turn contracts, package publishing, and contribution guidance, see [TypeScript Code SDK](#5.2).

Sources:
- `packages/code-sdk-python/pyproject.toml:1-25` [packages/code-sdk-python/pyproject.toml]()

---

