<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex-security · page 6 MCP App and Deep Scan Engine · fetched 2026-11-19 -->

# MCP App and Deep Scan Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/.codex-plugin/plugin.json](plugins/codex-security/.codex-plugin/plugin.json)
- [plugins/codex-security/mcp-app/server.ts](plugins/codex-security/mcp-app/server.ts)
- [plugins/codex-security/mcp-app/src/executable-path.ts](plugins/codex-security/mcp-app/src/executable-path.ts)
- [plugins/codex-security/mcp-app/src/python_command.ts](plugins/codex-security/mcp-app/src/python_command.ts)
- [plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts](plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts)
- [plugins/codex-security/mcp-app/src/server/handoff-tools.ts](plugins/codex-security/mcp-app/src/server/handoff-tools.ts)
- [plugins/codex-security/mcp-app/src/server/tool-annotations.ts](plugins/codex-security/mcp-app/src/server/tool-annotations.ts)
- [plugins/codex-security/mcp-app/src/workbench-client.ts](plugins/codex-security/mcp-app/src/workbench-client.ts)
- [plugins/codex-security/mcp-app/tests/test_artifact_storage.ts](plugins/codex-security/mcp-app/tests/test_artifact_storage.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_stdio_lifecycle.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_stdio_lifecycle.ts)
- [plugins/codex-security/mcp-app/tests/test_mcp_app_smoke.ts](plugins/codex-security/mcp-app/tests/test_mcp_app_smoke.ts)
- [plugins/codex-security/mcp-app/tests/test_python_command.ts](plugins/codex-security/mcp-app/tests/test_python_command.ts)
- [plugins/codex-security/mcp-app/tests/test_start_scan_errors.ts](plugins/codex-security/mcp-app/tests/test_start_scan_errors.ts)
- [plugins/codex-security/references/artifact-storage.md](plugins/codex-security/references/artifact-storage.md)
- [plugins/codex-security/skills/deep-security-scan/SKILL.md](plugins/codex-security/skills/deep-security-scan/SKILL.md)
- [plugins/codex-security/skills/deep-security-scan/agents/openai.yaml](plugins/codex-security/skills/deep-security-scan/agents/openai.yaml)
- [plugins/codex-security/skills/security-diff-scan/agents/openai.yaml](plugins/codex-security/skills/security-diff-scan/agents/openai.yaml)
- [plugins/codex-security/skills/security-scan/agents/openai.yaml](plugins/codex-security/skills/security-scan/agents/openai.yaml)
- [plugins/codex-security/skills/track-findings/agents/openai.yaml](plugins/codex-security/skills/track-findings/agents/openai.yaml)
- [sdk/typescript/src/executable-path.ts](sdk/typescript/src/executable-path.ts)

</details>



## Purpose and Scope

The `plugins/codex-security/mcp-app` directory contains the Model Context Protocol (MCP) server implementation, artifact tools, the workbench client bridge, and the deep scan orchestration engine. This app exposes standardized JSON-RPC tools and resources that allow LLM agents and IDE hosts to control security scans, manage worker coordination, and exchange structured artifacts [plugins/codex-security/mcp-app/server.ts:1-47]().

This is a parent page providing a high-level overview. For detailed technical specifications, refer to the child pages linked throughout.

## Architecture and Big Picture

The MCP application bridges natural language instructions from an LLM agent with internal Python workbench helpers and TypeScript execution primitives. The server initializes tool and resource registrations over `stdio`, routing operations through the workbench client interface [plugins/codex-security/mcp-app/src/workbench-client.ts:23-54]().

### Natural Language Space to Code Entity Space: MCP Tool Dispatch

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["User Request: Run Deep Security Scan"]
        LLM["LLM Agent"]
    end

    subgraph "MCP Integration Layer"
        Server["plugins/codex-security/mcp-app/server.ts: McpServer"]
        Tools["plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts: registerCompactArtifactTools"]
    end

    subgraph "Code Entity Space"
        Workbench["plugins/codex-security/mcp-app/src/workbench-client.ts: runWorkbench()"]
        Coordinator["plugins/codex-security/mcp-app/src/deep-scan/registry.ts: DeepScanCoordinator"]
    end

    NL --> LLM
    LLM -->|"call_tool('start_codex_security_deep_scan')"| Server
    Server --> Tools
    Tools --> Workbench
    Workbench --> Coordinator
```
Sources: [plugins/codex-security/mcp-app/server.ts:1-47](), [plugins/codex-security/mcp-app/src/workbench-client.ts:23-54](), [plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts:76-167]()

### Natural Language Space to Code Entity Space: Deep Scan Engine

```mermaid
graph TD
    subgraph "Natural Language Space"
        ScanReq["Exhaustive Multi-Pass Audit"]
    end

    subgraph "Orchestration Layer"
        Engine["plugins/codex-security/mcp-app/src/deep-scan/engine.ts: startDeepScanEngine"]
        Store["plugins/codex-security/mcp-app/src/deep-scan/store.ts: WorkbenchDeepScanStore"]
    end

    subgraph "Execution Layer"
        Sandbox["plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts: resolveDeepWorkerParentSandbox"]
        Registry["plugins/codex-security/mcp-app/src/deep-scan/registry.ts: DeepScanCoordinatorRegistry"]
    end

    ScanReq --> Engine
    Engine --> Store
    Engine --> Sandbox
    Sandbox --> Registry
```
Sources: [plugins/codex-security/mcp-app/server.ts:29-41](), [plugins/codex-security/mcp-app/src/deep-scan/registry.ts:1-35]()

---

## 6.1 MCP Server, Tools, and Launchers

The MCP server implementation (`server.ts`) registers tools, resources, and stdio communication handlers. It integrates compact artifact management tools, handoff verification tools, and workbench process bridging. Launch scripts like `launch_codex_security_mcp` establish execution environments and wire dependencies.

For details, see [MCP Server, Tools, and Launchers](#6.1).

Sources: [plugins/codex-security/mcp-app/server.ts:1-47](), [plugins/codex-security/mcp-app/src/server/handoff-tools.ts:42-102]()

---

## 6.2 Deep Scan Coordinator and Workers

The deep scan engine (`deep-scan/`) coordinates iterative standard security scans. It manages worker execution loops, iteration stop conditions, registries, templates, and same-fix detection while handling errors and maintaining scan stores.

For details, see [Deep Scan Coordinator and Workers](#6.2).

Sources: [plugins/codex-security/mcp-app/server.ts:28-45](), [plugins/codex-security/skills/deep-security-scan/SKILL.md:1-14]()

---

## 6.3 Worker Execution and Sandboxing

Worker execution relies on `CodexSdkWorkerExecutor` and permission preflight checks. Deep workers operate under strict read-only permission profiles, verifying parent sandboxes and interacting with the `cs_artifacts` server.

For details, see [Worker Execution and Sandboxing](#6.3).

Sources: [plugins/codex-security/mcp-app/server.ts:34-40]()

---

## 6.4 Artifact Drafts and Validation

Artifact management governs draft recovery, validation of deep-scan artifacts, coverage publication, and schema loading. It enforces strict contract rules and finite-write guarantees for scan outputs.

For details, see [Artifact Drafts and Validation](#6.4).

Sources: [plugins/codex-security/mcp-app/src/server/compact-artifact-tools.ts:38-45]()

---

