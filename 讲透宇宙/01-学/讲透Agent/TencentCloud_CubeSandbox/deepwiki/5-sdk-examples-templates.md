<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/CubeSandbox · page 5 SDK, Examples & Templates · fetched 2026-11-13 -->

# SDK, Examples & Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/integrations/index.md](docs/guide/integrations/index.md)
- [docs/guide/integrations/openai-agents-sdk.md](docs/guide/integrations/openai-agents-sdk.md)
- [docs/zh/guide/integrations/index.md](docs/zh/guide/integrations/index.md)
- [docs/zh/guide/integrations/openai-agents-sdk.md](docs/zh/guide/integrations/openai-agents-sdk.md)
- [examples/volume/s3/README.md](examples/volume/s3/README.md)
- [examples/volume/s3/README.zh.md](examples/volume/s3/README.zh.md)
- [examples/volume/s3/volume-s3.conf.example](examples/volume/s3/volume-s3.conf.example)
- [sdk/python/.gitignore](sdk/python/.gitignore)
- [sdk/python/README.md](sdk/python/README.md)
- [sdk/python/README.zh.md](sdk/python/README.zh.md)
- [sdk/python/cubesandbox/__init__.py](sdk/python/cubesandbox/__init__.py)
- [sdk/python/cubesandbox/_commands.py](sdk/python/cubesandbox/_commands.py)
- [sdk/python/cubesandbox/_config.py](sdk/python/cubesandbox/_config.py)
- [sdk/python/cubesandbox/_exceptions.py](sdk/python/cubesandbox/_exceptions.py)
- [sdk/python/cubesandbox/_filesystem.py](sdk/python/cubesandbox/_filesystem.py)
- [sdk/python/cubesandbox/_models.py](sdk/python/cubesandbox/_models.py)
- [sdk/python/cubesandbox/_stream.py](sdk/python/cubesandbox/_stream.py)
- [sdk/python/cubesandbox/_transport.py](sdk/python/cubesandbox/_transport.py)
- [sdk/python/cubesandbox/_volume.py](sdk/python/cubesandbox/_volume.py)
- [sdk/python/cubesandbox/sandbox.py](sdk/python/cubesandbox/sandbox.py)
- [sdk/python/docs/volume.md](sdk/python/docs/volume.md)
- [sdk/python/docs/volume.zh.md](sdk/python/docs/volume.zh.md)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
- [sdk/python/tests/conftest.py](sdk/python/tests/conftest.py)
- [sdk/python/tests/test_sandbox.py](sdk/python/tests/test_sandbox.py)

</details>



This page provides a high-level overview of how developers and AI agents interact with CubeSandbox. CubeSandbox is wire-compatible with the E2B API, allowing it to leverage the existing E2B SDK ecosystem while providing its own native SDKs for Python, Go, and Node.js. These SDKs facilitate interaction with the sandbox lifecycle, code execution, and advanced features like L7 network policies and hundred-millisecond granularity memory snapshots.

## Developer Interface & SDKs

CubeSandbox provides official SDKs in `sdk/python/`, `sdk/go/`, and `sdk/node/` that simplify interaction with the `CubeAPI` REST gateway. While compatible with E2B, the native SDKs expose Cube-specific capabilities such as event-level snapshot rollback and fine-grained egress control [sdk/python/README.md:119-122]().

### Interaction Flow
The system is divided into a **Control Plane** for lifecycle management (creating/deleting VMs) and a **Data Plane** for high-frequency execution (running code via the `envd` agent). The SDKs communicate with the Control Plane via `CubeAPI` (port 3000) and the Data Plane via `CubeProxy` (ports 80/443).

**SDK to MicroVM Request Flow**
```mermaid
graph TD
    subgraph "Client_Space"
        SDK_Client[SDK Client] -- "Sandbox.create()" --> CubeAPI_Axum_3000[CubeAPI (Axum):3000]
        SDK_Client -- "sandbox.run_code()" --> CubeProxy_Nginx_80_443[CubeProxy (Nginx):80/443]
    end
    subgraph "Control_Plane"
        CubeAPI_Axum_3000 -- "gRPC:CreateSandbox" --> CubeMaster_Scheduler[CubeMaster Scheduler]
        CubeMaster_Scheduler -- "gRPC:CreateSandbox" --> Cubelet_Agent[Cubelet Agent]
    end
    subgraph "Data_Plane_Node"
        CubeProxy_Nginx_80_443 -- "WSS/HTTP Routing" --> envd_Agent_Process[envd Agent Process]
        Cubelet_Agent -- "containerd shim v2" --> CubeShim_Rust[CubeShim (Rust)]
        CubeShim_Rust -- "ttrpc vsock" --> cube_agent_PID_1[cube-agent (PID 1)]
        cube_agent_PID_1 -- "fork/exec" --> envd_Agent_Process
    end
```
*Sources: [sdk/python/README.md:29-34](), [sdk/python/cubesandbox/sandbox.py:123-124](), [sdk/python/cubesandbox/_commands.py:19-20](), [sdk/python/cubesandbox/_filesystem.py:20-20]()*

For detailed SDK configuration, authentication setup, and language-specific APIs, see **[Python, Go & Node.js SDKs](#5.1)**.

## Example Projects

The `examples/` directory contains a variety of end-to-end projects demonstrating how to use CubeSandbox for AI agent workflows, automated browsing, and resource-intensive training.

| Example Category | Description | Key Components |
|:---|:---|:---|
| **Quickstart** | Basic sandbox creation, Python execution, and shell commands. | `Sandbox.create` [sdk/python/cubesandbox/sandbox.py:184-199](), `run_code` [sdk/python/README.md:50-67](), `commands.run` [sdk/python/cubesandbox/_commands.py:40-49]() |
| **Browsing** | Remote-controlled Chromium via Playwright and CDP. | `browser-sandbox` example |
| **AI Agents** | Integration with LLM frameworks like LangChain, Claude Code, and OpenAI. | `LangChain` [docs/guide/integrations/index.md:52-52](), `Claude Code` [docs/guide/integrations/index.md:51-51](), `OpenAI Agents SDK` [docs/guide/integrations/index.md:53-53]() |
| **Advanced Networking** | L7 Egress policies with credential injection and domain filtering. | `network` parameter in `Sandbox.create` [sdk/python/cubesandbox/sandbox.py:194-194](), `Rule`, `Match`, `Action`, `Inject` classes [sdk/python/cubesandbox/_policy.py:1-12]() |
| **Snapshots** | Memory snapshotting, pausing, and resuming sandboxes. | `sandbox.pause()` [sdk/python/README.md:100-103](), `Sandbox.connect()` [sdk/python/README.md:106-107]() |

For a full list of projects and setup instructions, see **[End-to-End Example Projects](#5.2)**.

## Sandbox Templates

Templates are the blueprint for CubeSandbox instances. They are built from OCI (Docker) images and define the MicroVM's resource constraints and guest environment.

### Template Lifecycle
The `cubemastercli` tool converts standard container images into optimized MicroVM templates stored in the `TemplateCenter`. The SDKs reference these via `template_id` during sandbox creation [sdk/python/cubesandbox/sandbox.py:138-138]().

**Template Management System**
```mermaid
graph TD
    subgraph "Image_Registry"
        OCI_Image[OCI Image] -- "e.g., sandbox-code:latest" --> Registry_Server[Registry Server]
    end
    subgraph "CubeMaster_Orchestrator"
        TemplateCenter[Template Center] --> CubeDB_Metadata[CubeDB (Metadata)]
    end
    subgraph "CLI_Tooling"
        cubemastercli_tpl[cubemastercli tpl]
    end

    Registry_Server -- "pull image" --> cubemastercli_tpl
    cubemastercli_tpl -- "tpl create-from-image" --> TemplateCenter
    TemplateCenter -- "provides templateID" --> Sandbox_Creation[Sandbox.create(templateID)]
```
*Sources: [sdk/python/cubesandbox/sandbox.py:186-186](), [sdk/python/cubesandbox/_template.py:1-12](), [sdk/python/cubesandbox/_models.py:300-300]()*

### Key Template Concepts
*   **Base Image**: Images like `cubesandbox-base` or `sandbox-code` provide the minimal OS and `cube-agent` required for MicroVM operation.
*   **Writable Layers**: The writable layer sizing and XFS-reflink-backed CoW volumes are managed during template instantiation.
*   **Port Exposure**: Templates specify which ports are accessible via `CubeProxy`. Standard ports include `49999` for Jupyter/code-interpreter and `49983` for `envd` data-plane RPCs [sdk/python/cubesandbox/sandbox.py:27-27](), [sdk/python/cubesandbox/_commands.py:19-19]().
*   **Template Aliases**: Users can set an alias when creating a template and create sandboxes by specifying that alias.

For details on creating and managing templates, see **[Sandbox Templates](#5.3)**.

---

## Child Pages
- **[Python, Go & Node.js SDKs](#5.1)**: Detailed API reference for the native SDKs, covering lifecycle, streaming, and L7 egress policies.
- **[End-to-End Example Projects](#5.2)**: Walkthroughs of the `examples/` directory, including AI agent integrations (LangChain, Claude Code) and sidecar patterns.
- **[Sandbox Templates](#5.3)**: Technical guide to OCI-to-Template conversion, readiness probes, and the `cubemastercli` utility.
- **[Sandbox Lifecycle, Snapshots & Persistent Storage](#5.4)**: Guide to sandbox state management (running/paused/terminated), memory snapshots, and the Volume Plugin system.
- **[E2E Testing & SDK Compatibility](#5.5)**: Overview of the `tests/e2e/sdk_compat/` framework for validating the CubeSandbox implementation against the E2B SDK contract.

---

