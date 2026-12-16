<!-- source: DeepWiki mcp.deepwiki.com · repo agent-infra/sandbox · page 5 SDK Reference · fetched 2026-11-16 -->

# SDK Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [sdk/js/__test__/cjs.test.ts](sdk/js/__test__/cjs.test.ts)
- [sdk/js/__test__/esm.test.mjs](sdk/js/__test__/esm.test.mjs)
- [sdk/js/src/Client.ts](sdk/js/src/Client.ts)
- [sdk/js/src/api/resources/index.ts](sdk/js/src/api/resources/index.ts)
- [sdk/js/src/api/types/index.ts](sdk/js/src/api/types/index.ts)
- [sdk/js/src/index.ts](sdk/js/src/index.ts)
- [sdk/python/agent_sandbox/__init__.py](sdk/python/agent_sandbox/__init__.py)
- [sdk/python/agent_sandbox/client.py](sdk/python/agent_sandbox/client.py)
- [sdk/python/agent_sandbox/types/__init__.py](sdk/python/agent_sandbox/types/__init__.py)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
- [website/docs/public/v1/openapi.json](website/docs/public/v1/openapi.json)

</details>



This section documents the official Software Development Kits (SDKs) for programmatic interaction with AIO Sandbox. The SDKs provide language-idiomatic interfaces that abstract the underlying REST API, offering type-safe operations for sandbox management, shell execution, file operations, browser automation, code execution, and MCP integration.

For detailed documentation of individual SDKs, see:
- [Python SDK](#5.1) — Document Python SDK installation, usage patterns, sync/async clients, and all service modules
- [TypeScript/JavaScript SDK](#5.2) — Document TypeScript SDK installation, usage patterns, and API methods
- [SDK Architecture](#5.3) — Explain the internal architecture of SDKs including raw clients, high-level clients, type system, and response handling
- [SDK Generation with Fern](#5.4) — Explain how SDKs are auto-generated from OpenAPI specifications using Fern

For REST API documentation without SDK abstraction, see [REST API Overview](#3.2).

---

## Available SDKs

AIO Sandbox provides two primary official client libraries, both auto-generated from the OpenAPI specification to ensure consistent alignment with the Sandbox Service.

| Language | Package Name | Registry | Python Version | Node Version |
|----------|--------------|----------|----------------|--------------|
| **Python** | `agent-sandbox` | PyPI | >=3.8 | N/A |
| **JavaScript/TypeScript** | `@agent-infra/sandbox` | npm | N/A | >=18.0.0 |

All SDKs are **auto-generated from the OpenAPI specification** using Fern, ensuring consistent interfaces and guaranteed alignment with the REST API at [website/docs/public/v1/openapi.json:1-6]().

Sources: [sdk/python/pyproject.toml:5-26](), [sdk/js/package.json:2-54]()

---

## SDK Architecture Overview

The following diagram illustrates how SDKs provide layered abstractions over the REST API, mapping high-level client classes to the underlying service modules.

### SDK to Code Entity Mapping
```mermaid
graph TB
    subgraph "Application Layer"
        App["User Application<br/>(Python/JS code)"]
    end
    
    subgraph "SDK Layer (Code Entities)"
        subgraph "Python: agent_sandbox"
            PyClient["Class: Sandbox / AsyncSandbox"]
            PyWrapper["Class: SyncClientWrapper"]
            
            subgraph "Service Clients"
                PyShell["Class: ShellClient"]
                PyFile["Class: FileClient"]
                PyBrowser["Class: BrowserClient"]
                PyJupyter["Class: JupyterClient"]
            end
        end
        
        subgraph "JS: @agent-infra/sandbox"
            JSClient["Class: SandboxClient"]
            JSProvider["Class: VolcengineProvider"]
        end
    end
    
    subgraph "Service Layer (Sandbox Container)"
        FastAPI["FastAPI App<br/>(openapi.json)"]
    end
    
    App --> PyClient
    App --> JSClient
    
    PyClient --> PyWrapper
    PyWrapper --> PyShell
    PyWrapper --> PyFile
    PyWrapper --> PyBrowser
    
    PyShell --> FastAPI
    JSClient --> FastAPI
    JSProvider --> FastAPI
```

**Key Architecture Principles:**

1. **Separation of Concerns**: Each SDK module maps to a specific API endpoint group (e.g., `shell` maps to `/v1/shell/*`) [sdk/python/agent_sandbox/client.py:85-102]().
2. **Type Safety**: Over 170 types (like `ShellCommandResult` or `FileReadResult`) are generated from OpenAPI schema definitions [sdk/python/agent_sandbox/types/__init__.py:9-178]().
3. **Transport Abstraction**: SDKs handle HTTP details (headers, authentication via `SyncClientWrapper`, and serialization) internally [sdk/python/agent_sandbox/client.py:74-83]().

Sources: [sdk/python/agent_sandbox/client.py:31-100](), [sdk/python/agent_sandbox/types/__init__.py:9-178](), [website/docs/public/v1/openapi.json:9-106]()

---

## SDK Module Organization

The SDKs are organized into modules that correspond to the functional areas of the sandbox.

### Service Module Mapping
```mermaid
graph LR
    subgraph "Python SDK (agent_sandbox)"
        S_Client["Class: Sandbox"]
        S_Shell["Property: shell"]
        S_File["Property: file"]
        S_Browser["Property: browser"]
        S_Jupyter["Property: jupyter"]
    end
    
    subgraph "REST API Operation IDs"
        Op_Shell["exec_command_v1_shell_exec_post"]
        Op_File["read_file_v1_file_read_post"]
        Op_Ctx["get_sandbox_context_v1_sandbox_get"]
    end
    
    S_Client -->|"sandbox.get_context()"| Op_Ctx
    S_Shell -->|"shell.exec_command()"| Op_Shell
    S_File -->|"file.read()"| Op_File
```

**Module Responsibilities:**

- **`sandbox`**: Context retrieval and package listings [website/docs/public/v1/openapi.json:9-68]().
- **`shell`**: Command execution and session management [website/docs/public/v1/openapi.json:69-182]().
- **`file`**: File I/O, search, and `str_replace_editor` operations [sdk/python/agent_sandbox/client.py:129-134]().
- **`browser`**: Screenshot capture, GUI actions, and CDP access [sdk/python/agent_sandbox/client.py:161-167]().
- **`jupyter` / `nodejs`**: Stateful and stateless code execution [sdk/python/agent_sandbox/client.py:137-150]().
- **`mcp`**: Model Context Protocol tool listing and invocation [sdk/python/agent_sandbox/client.py:152-158]().

Sources: [sdk/python/agent_sandbox/client.py:83-100](), [website/docs/public/v1/openapi.json:9-220]()

---

## Type System and Code Generation

All SDK types are auto-generated from the OpenAPI specification to ensure type safety. The Python SDK utilizes Pydantic for validation, while the TypeScript SDK provides full interface definitions.

- **Python Types**: Includes models such as `ShellCommandResult`, `FileReadResult`, and `SandboxResponse` [sdk/python/agent_sandbox/types/__init__.py:9-178]().
- **TypeScript Types**: Exported from `@agent-infra/sandbox/api/types` [sdk/js/src/api/types/index.ts:1-163]().

Sources: [sdk/python/agent_sandbox/types/__init__.py:1-178](), [sdk/js/src/api/types/index.ts:1-163]()

---

## Provider System for Cloud Deployment

The JavaScript SDK includes a specialized **provider system** for managing remote sandbox instances on cloud platforms, specifically Volcengine VEFAAS.

- **`VolcengineProvider`**: Manages the lifecycle of sandboxes (create, delete, get, list) via the Volcengine API.
- **`SandboxClient`**: The main entry point for interacting with an active sandbox instance [sdk/js/src/Client.ts:32-52]().

**Example Usage (JS):**
```typescript
import { SandboxClient } from '@agent-infra/sandbox';

const client = new SandboxClient({
  baseUrl: 'http://localhost:8080'
});

const context = await client.sandbox.getContext();
```

Sources: [sdk/js/src/Client.ts:32-144](), [sdk/js/__test__/esm.test.mjs:22-26]()

---

## Package Dependencies

### Python SDK (`agent-sandbox`)
| Dependency | Purpose |
|------------|---------|
| `httpx[socks]` | Async HTTP client with proxy support [sdk/python/pyproject.toml:28-28]() |
| `pydantic` | Data validation and settings management [sdk/python/pyproject.toml:29-29]() |
| `volcengine-python-sdk` | Integration with Volcengine cloud services [sdk/python/pyproject.toml:31-31]() |

### JavaScript SDK (`@agent-infra/sandbox`)
- **Runtime**: Zero-dependency for the core API (uses native `fetch`).
- **Engines**: Requires Node.js versions compatible with modern fetch API.
- **Module Support**: Provides both CommonJS and ESM exports [sdk/js/__test__/cjs.test.ts:8-17](), [sdk/js/__test__/esm.test.mjs:5-13]().

Sources: [sdk/python/pyproject.toml:27-32](), [sdk/js/__test__/cjs.test.ts:1-30]()

---

## Next Steps

For detailed information on using each SDK:

- **[Python SDK](#5.1)**: Installation, API reference, and async usage.
- **[TypeScript/JavaScript SDK](#5.2)**: Installation and provider configuration.
- **[SDK Architecture](#5.3)**: Deep dive into the `ClientWrapper` and generated types.
- **[SDK Generation with Fern](#5.4)**: How to update SDKs when the API changes.

---

