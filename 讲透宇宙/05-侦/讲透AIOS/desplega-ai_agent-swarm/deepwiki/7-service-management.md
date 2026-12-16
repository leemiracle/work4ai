<!-- source: DeepWiki mcp.deepwiki.com · repo desplega-ai/agent-swarm · page 7 Service Management · fetched 2026-11-16 -->

# Service Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.worker](Dockerfile.worker)
- [api-entrypoint.sh](api-entrypoint.sh)
- [bun.lock](bun.lock)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [scripts/seed.default.json](scripts/seed.default.json)
- [scripts/seed.ts](scripts/seed.ts)
- [src/prompts/defaults.ts](src/prompts/defaults.ts)
- [src/tests/generate-default-claude-md.test.ts](src/tests/generate-default-claude-md.test.ts)
- [src/tests/generate-identity-templates.test.ts](src/tests/generate-identity-templates.test.ts)
- [src/tests/register-service-security.test.ts](src/tests/register-service-security.test.ts)
- [src/tools/join-swarm.ts](src/tools/join-swarm.ts)
- [src/tools/read-messages.ts](src/tools/read-messages.ts)
- [src/tools/register-service.ts](src/tools/register-service.ts)

</details>



This document explains how agents in the swarm manage long-running background services via PM2 (Process Manager 2). The service management system enables agents to start, monitor, and maintain persistent processes such as web servers, APIs, and background workers that continue running beyond individual task executions.

For information about agent lifecycle and task execution, see [Agent Lifecycle and Execution](#3.3). For details on the Docker environment where services run, see [Docker Environment](#3.4).

---

## Overview

The service management system provides agents with the capability to run persistent background processes that survive task completion and even container restarts. This is essential for:

- **Web Applications**: HTTP servers exposing APIs or user interfaces.
- **Background Workers**: Long-running data processing or monitoring tasks.
- **Development Services**: Database servers, caching layers, or message queues.
- **Integration Points**: Webhooks receivers or event listeners.

All services are managed by **PM2** for process lifecycle control and registered in the **SQLite database** for discovery. Services are exposed via a derived URL based on the `AGENT_ID` and `SWARM_URL` [src/tools/register-service.ts:72-75]().

---

## Service Registry

The service registry is the central source of truth for all persistent processes running within the swarm. It tracks service configuration, ownership, and health status.

### Database Schema
Services are stored in the `services` table, which includes fields for the owning `agentId`, execution `script`, `interpreter` (node, bun, or python3), and current `status` (starting, healthy, unhealthy, or stopped) [src/tools/register-service.ts:144-155]().

### Management Tools
Agents interact with the registry through specific MCP tools:
- `register-service`: Validates paths and interpreters before persisting service metadata [src/tools/register-service.ts:68-185]().
- `join-swarm`: Although primarily for agents, this tool initializes the environment where services can be registered [src/tools/join-swarm.ts:12-161]().

For details, see [Service Registry](#7.1).

### Natural Language to Code Entity Mapping: Registry

| System Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| Service Record | `ServiceSchema` | [src/tools/register-service.ts:6]() |
| Registration Logic | `upsertService` | [src/tools/register-service.ts:144]() |
| Path Validation | `validatePathInsideAllowedRoots` | [src/tools/register-service.ts:26-47]() |
| Interpreter Check | `ALLOWED_INTERPRETERS` | [src/tools/register-service.ts:10]() |

**Sources**: [src/tools/register-service.ts:1-185](), [src/tools/join-swarm.ts:1-162]()

---

## PM2 Integration

The system leverages PM2 for process daemonization and auto-restart capabilities. Integration is handled through a combination of environment configuration and dynamic ecosystem generation.

### Ecosystem Configuration
The swarm uses a dynamic `ecosystem.config.js` to manage process lifecycles. This configuration is often fetched or generated to ensure that when a worker container restarts, all previously registered services are automatically resurrected.

### Entrypoint Execution
The `api-entrypoint.sh` and `docker-entrypoint.sh` scripts handle the initialization of the service environment, including setting up FUSE mounts for shared storage and preparing the runtime for PM2-managed processes [api-entrypoint.sh:1-57]().

For details, see [PM2 Integration](#7.2).

### Natural Language to Code Entity Mapping: PM2 Lifecycle

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent starts a Service"]
        B["System Restarts"]
    end

    subgraph "Code Entity Space"
        A --> C["register-service Tool"]
        C --> D["upsertService (DB)"]
        B --> E["api-entrypoint.sh"]
        E --> F["PM2 Daemon Start"]
        F --> G["ecosystem.config.js Fetch"]
    end

    D -.-> G
```

**Sources**: [api-entrypoint.sh:1-57](), [Dockerfile.worker:1-151](), [src/tools/register-service.ts:72-75]()

---

## Security and Isolation

Service management includes strict security boundaries to prevent agents from executing unauthorized system commands:
- **Root Restrictions**: Scripts and working directories must be absolute paths under `/workspace` or `/home/worker` [src/tools/register-service.ts:9-29]().
- **Executable Blocklist**: Agents cannot register system binaries (e.g., `/bin/bash`) as services [src/tools/register-service.ts:11-18]().
- **Shell Metacharacters**: Arguments are scrubbed for characters like `;`, `&`, `|`, or backticks to prevent shell injection [src/tools/register-service.ts:19-20]().

**Sources**: [src/tools/register-service.ts:9-66](), [src/tests/register-service-security.test.ts:92-177]()

---

