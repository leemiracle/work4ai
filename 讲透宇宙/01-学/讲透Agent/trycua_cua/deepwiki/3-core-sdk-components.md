<!-- source: DeepWiki mcp.deepwiki.com · repo trycua/cua · page 3 Core SDK Components · fetched 2026-11-13 -->

# Core SDK Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.prettierignore](.prettierignore)
- [.prettierrc.yaml](.prettierrc.yaml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/libs-ts.code-workspace](.vscode/libs-ts.code-workspace)
- [.vscode/settings.json](.vscode/settings.json)
- [docs/content/docs/cua-sdk/reference/runtime-support.mdx](docs/content/docs/cua-sdk/reference/runtime-support.mdx)
- [examples/streaming/typescript-node/package-lock.json](examples/streaming/typescript-node/package-lock.json)
- [examples/streaming/typescript-web/package-lock.json](examples/streaming/typescript-web/package-lock.json)
- [libs/cua-bench-rl/uv.lock](libs/cua-bench-rl/uv.lock)
- [libs/cua-bench/uv.lock](libs/cua-bench/uv.lock)
- [libs/cua/python/uv.lock](libs/cua/python/uv.lock)
- [libs/python/agent/README.md](libs/python/agent/README.md)
- [libs/python/agent/pyproject.toml](libs/python/agent/pyproject.toml)
- [libs/python/core/README.md](libs/python/core/README.md)
- [libs/python/core/pyproject.toml](libs/python/core/pyproject.toml)
- [libs/python/cua-sandbox-apps/CHANGELOG.md](libs/python/cua-sandbox-apps/CHANGELOG.md)
- [libs/python/cua-sandbox-apps/pyproject.toml](libs/python/cua-sandbox-apps/pyproject.toml)
- [libs/python/cua-sandbox-apps/uv.lock](libs/python/cua-sandbox-apps/uv.lock)
- [libs/python/cua-sandbox/CHANGELOG.md](libs/python/cua-sandbox/CHANGELOG.md)
- [libs/python/cua-sandbox/README.md](libs/python/cua-sandbox/README.md)
- [libs/python/cua-sandbox/VERSION](libs/python/cua-sandbox/VERSION)
- [libs/python/cua-sandbox/cua_sandbox/__init__.py](libs/python/cua-sandbox/cua_sandbox/__init__.py)
- [libs/python/cua-sandbox/cua_sandbox/sandbox.py](libs/python/cua-sandbox/cua_sandbox/sandbox.py)
- [libs/python/cua-sandbox/cua_sandbox/sync/__init__.py](libs/python/cua-sandbox/cua_sandbox/sync/__init__.py)
- [libs/python/cua-sandbox/pyproject.toml](libs/python/cua-sandbox/pyproject.toml)
- [libs/python/cua-sandbox/tests/test_driver_dependency.py](libs/python/cua-sandbox/tests/test_driver_dependency.py)
- [libs/python/cua-sandbox/tests/test_vm_cleanup.py](libs/python/cua-sandbox/tests/test_vm_cleanup.py)
- [libs/python/cua-sandbox/uv.lock](libs/python/cua-sandbox/uv.lock)
- [libs/python/som/CHANGELOG.md](libs/python/som/CHANGELOG.md)
- [libs/python/som/README.md](libs/python/som/README.md)
- [libs/python/som/pyproject.toml](libs/python/som/pyproject.toml)
- [libs/typescript/.gitignore](libs/typescript/.gitignore)
- [libs/typescript/README.md](libs/typescript/README.md)
- [libs/typescript/core/README.md](libs/typescript/core/README.md)
- [libs/typescript/core/package.json](libs/typescript/core/package.json)
- [libs/typescript/package.json](libs/typescript/package.json)
- [libs/typescript/pnpm-lock.yaml](libs/typescript/pnpm-lock.yaml)
- [libs/typescript/pnpm-workspace.yaml](libs/typescript/pnpm-workspace.yaml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides a high-level overview of the Python and TypeScript SDK packages that power the Cua platform. These components provide abstractions for managing sandboxed computer environments (`cua-sandbox`) [libs/python/cua-sandbox/pyproject.toml:1-4](), orchestrating AI agents (`cua-agent`) [libs/python/agent/pyproject.toml:1-9](), shared telemetry and core utilities (`cua-core` and `@trycua/core`) [libs/python/core/pyproject.toml:5-9](), and drop-in compatibility layers (`cua-e2b`).

For detailed implementation specifics, refer to the child pages:
- [Sandbox SDK](#3.1) — `cua-sandbox` Python package: Sandbox class, Image builder, ephemeral/persistent patterns, interfaces, transports, and runtime backends.
- [ComputerAgent SDK](#3.2) — ComputerAgent initialization, run() loop, tools, message format, and callbacks.
- [Agent Loops](#3.3) — `AsyncAgentConfig` protocol, `@register_agent`, provider-specific loops in `cua_agent/loops`, and selection logic.
- [Core Utilities and SOM](#3.4) — `cua-core` telemetry/logging, `@trycua/core`, SOM visual grounding library, and `cursor-motion` package.
- [Sandbox Apps Catalog](#3.5) — `cua-sandbox-apps` package: app catalog, installer pipeline, and `AppEntry`/`InstallMethod` schema.
- [cua-e2b Compatibility Layer](#3.6) — `libs/python/cua-e2b`: drop-in e2b SDK replacement backed by Cua Spaces.

---

## SDK Architecture Overview

The core SDK ecosystem bridges high-level agent orchestration with container and virtual machine execution planes.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Agent["\"Agent Orchestration\""]
        SandboxMgr["\"Sandbox Manager\""]
        Compatibility["\"E2B Compatibility\""]
    end

    subgraph "Code Entity Space"
        CA["\"ComputerAgent<br/>libs/python/agent/cua_agent/agent.py\""]
        SB["\"Sandbox<br/>libs/python/cua-sandbox/cua_sandbox/sandbox.py\""]
        E2B["\"cua-e2b<br/>libs/python/cua-e2b\""]
    end

    Agent --- CA
    SandboxMgr --- SB
    Compatibility --- E2B
```

**Sources:**  
[libs/python/agent/pyproject.toml:1-9](), [libs/python/cua-sandbox/pyproject.toml:1-4](), [libs/python/cua-sandbox/cua_sandbox/sandbox.py:1-44]()

---

## 3.1 Sandbox SDK

The `cua-sandbox` package provides ephemeral and persistent sandboxed computer environments with a unified Python API [libs/python/cua-sandbox/pyproject.toml:1-4](). It acts as a thin wrapper over the underlying `cua` SDK and `spacesd` daemons, supporting local runtimes (Docker, gVisor, QEMU, Lume) and remote connections [libs/python/cua-sandbox/README.md:1-19]().

For detailed documentation on the `Sandbox` class, image builders, runtime backends (`container`, `vm`), and OS interfaces (`.mouse`, `.keyboard`, `.shell`, `.driver`), see [Sandbox SDK](#3.1).

**Sources:**  
[libs/python/cua-sandbox/pyproject.toml:1-48](), [libs/python/cua-sandbox/README.md:1-40](), [libs/python/cua-sandbox/cua_sandbox/sandbox.py:1-44]()

---

## 3.2 ComputerAgent SDK

The `cua-agent` package provides the foundational `ComputerAgent` class and runner logic for executing computer-use loops via LiteLLM integrations [libs/python/agent/pyproject.toml:1-27](). It manages step execution, message formatting, and tool dispatches across various model providers.

For details on agent initialization, the asynchronous `run()` loop, callback handlers, and message state structures, see [ComputerAgent SDK](#3.2).

**Sources:**  
[libs/python/agent/pyproject.toml:1-27]()

---

## 3.3 Agent Loops

Agent execution logic is modularized around the `AsyncAgentConfig` protocol and registered via `@register_agent` [libs/python/agent/pyproject.toml:1-135](). The framework supports specialized providers including Anthropic, OpenAI, Gemini, Qwen, and local MLX/HuggingFace backends [libs/python/agent/pyproject.toml:30-102]().

For details on provider-specific loop implementations under `cua_agent/loops` and dynamic selection logic, see [Agent Loops](#3.3).

**Sources:**  
[libs/python/agent/pyproject.toml:30-126]()

---

## 3.4 Core Utilities and SOM

Cross-cutting infrastructure is shared across packages through `cua-core` (Python) and `@trycua/core` (TypeScript), which supply telemetry via PostHog, OpenTelemetry, and structured logging [libs/python/core/pyproject.toml:1-32](), [libs/typescript/core/package.json:1-45](). Additionally, visual grounding is supported via Set-Of-Mark (SOM) libraries and the TypeScript `cursor-motion` package [pyproject.toml:65-76](), [libs/typescript/pnpm-lock.yaml:71-88]().

For details on telemetry schemas, logging configurations, and the SOM visual grounding library, see [Core Utilities and SOM](#3.4).

**Sources:**  
[libs/python/core/pyproject.toml:1-32](), [libs/typescript/core/package.json:1-45](), [pyproject.toml:65-76](), [libs/typescript/pnpm-lock.yaml:71-88]()

---

## 3.5 Sandbox Apps Catalog

The `cua-sandbox-apps` package manages application discovery and installation pipelines within sandboxes, providing standardized `AppEntry` and `InstallMethod` schemas for automated environment provisioning.

For the complete app catalog breakdown and installer pipeline architecture, see [Sandbox Apps Catalog](#3.5).

**Sources:**  
[pyproject.toml:64-70]()

---

## 3.6 cua-e2b Compatibility Layer

To support seamless migrations, `libs/python/cua-e2b` implements a drop-in E2B SDK replacement backed by Cua Spaces, mapping legacy APIs to Cua sandbox transports.

For API mappings, coverage reports, and compatibility test harnesses, see [cua-e2b Compatibility Layer](#3.6).

**Sources:**  
[libs/python/cua-sandbox/pyproject.toml:1-12]()

---

