<!-- source: DeepWiki mcp.deepwiki.com · repo daytonaio/daytona · page 3 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/en/getting-started.mdx](apps/docs/src/content/docs/en/getting-started.mdx)
- [apps/docs/src/content/docs/en/python-sdk/async/async-daytona.mdx](apps/docs/src/content/docs/en/python-sdk/async/async-daytona.mdx)
- [apps/docs/src/content/docs/en/python-sdk/async/async-sandbox.mdx](apps/docs/src/content/docs/en/python-sdk/async/async-sandbox.mdx)
- [apps/docs/src/content/docs/en/python-sdk/async/async-snapshot.mdx](apps/docs/src/content/docs/en/python-sdk/async/async-snapshot.mdx)
- [apps/docs/src/content/docs/en/python-sdk/sync/daytona.mdx](apps/docs/src/content/docs/en/python-sdk/sync/daytona.mdx)
- [apps/docs/src/content/docs/en/python-sdk/sync/sandbox.mdx](apps/docs/src/content/docs/en/python-sdk/sync/sandbox.mdx)
- [apps/docs/src/content/docs/en/python-sdk/sync/snapshot.mdx](apps/docs/src/content/docs/en/python-sdk/sync/snapshot.mdx)
- [apps/docs/src/content/docs/en/tools/cli.mdx](apps/docs/src/content/docs/en/tools/cli.mdx)
- [apps/docs/src/content/docs/en/typescript-sdk/index.mdx](apps/docs/src/content/docs/en/typescript-sdk/index.mdx)
- [apps/docs/src/content/docs/en/typescript-sdk/sandbox.mdx](apps/docs/src/content/docs/en/typescript-sdk/sandbox.mdx)
- [apps/docs/src/content/docs/en/typescript-sdk/snapshot.mdx](apps/docs/src/content/docs/en/typescript-sdk/snapshot.mdx)
- [apps/docs/tools/update-cli-reference.js](apps/docs/tools/update-cli-reference.js)
- [libs/sdk-python/src/daytona/_async/daytona.py](libs/sdk-python/src/daytona/_async/daytona.py)
- [libs/sdk-python/src/daytona/_async/sandbox.py](libs/sdk-python/src/daytona/_async/sandbox.py)
- [libs/sdk-python/src/daytona/_sync/daytona.py](libs/sdk-python/src/daytona/_sync/daytona.py)
- [libs/sdk-python/src/daytona/_sync/sandbox.py](libs/sdk-python/src/daytona/_sync/sandbox.py)
- [libs/sdk-python/src/daytona/common/daytona.py](libs/sdk-python/src/daytona/common/daytona.py)
- [libs/sdk-typescript/jest.config.js](libs/sdk-typescript/jest.config.js)
- [libs/sdk-typescript/runtime-tests/.gitignore](libs/sdk-typescript/runtime-tests/.gitignore)
- [libs/sdk-typescript/runtime-tests/README.md](libs/sdk-typescript/runtime-tests/README.md)
- [libs/sdk-typescript/src/Daytona.ts](libs/sdk-typescript/src/Daytona.ts)
- [libs/sdk-typescript/src/Sandbox.ts](libs/sdk-typescript/src/Sandbox.ts)
- [libs/sdk-typescript/src/__tests__/Daytona.test.ts](libs/sdk-typescript/src/__tests__/Daytona.test.ts)
- [libs/sdk-typescript/src/utils/Runtime.ts](libs/sdk-typescript/src/utils/Runtime.ts)

</details>



This page provides quick-start guides for using Daytona to create and run code in isolated sandboxes. It covers the basic workflow of initializing a client, creating a sandbox, executing code, and cleaning up resources across different interfaces.

**Scope**: This page focuses on the fundamental "hello world" workflows. For detailed information about specific features:
- SDK capabilities and advanced features → See [Using the SDK](#3.1) or [SDK Reference](#8)
- Dashboard web interface → See [Using the Dashboard](#3.2)
- CLI commands → See [Using the CLI](#3.3)
- AI Agent Integration → See [MCP Server Integration](#3.4)

---

## Overview

Daytona provides several primary interfaces for managing sandboxes:
- **SDKs**: Programmatic control in Python, TypeScript, Go, Ruby, and Java [apps/docs/src/content/docs/en/getting-started.mdx:15-17]().
- **Dashboard**: A visual web interface for resource management [apps/docs/src/content/docs/en/getting-started.mdx:10-13]().
- **CLI**: A powerful command-line tool for terminal-based workflows [apps/docs/src/content/docs/en/tools/cli.mdx:11-14]().
- **MCP Server**: Model Context Protocol integration for AI agents (Claude, Cursor, etc.) [apps/docs/src/content/docs/en/getting-started.mdx:74-76]().

All interfaces interact with the same underlying API and share common concepts like sandboxes, snapshots, and volumes.

```mermaid
graph LR
    User["User/Developer/AI Agent"]
    
    User --> SDKs["SDKs<br/>(Python, TS, Go, Ruby, Java)"]
    User --> Dashboard["Web Dashboard<br/>(React SPA)"]
    User --> CLI["CLI<br/>(Go binary)"]
    User --> MCP["MCP Server<br/>(AI Integration)"]
    
    SDKs --> API["Daytona API<br/>(apps/api)"]
    Dashboard --> API
    CLI --> API
    MCP --> API
    
    API --> Sandbox["Sandbox<br/>(Isolated Container)"]
```

**Diagram: Client Interfaces to Sandbox**

Sources: [apps/docs/src/content/docs/en/getting-started.mdx:10-82]()

---

## Prerequisites

Before using Daytona, you need:

| Requirement | How to Obtain |
|-------------|---------------|
| Daytona Account | Create at [app.daytona.io](https://app.daytona.io) |
| API Key | Generate in the Dashboard [libs/sdk-python/src/daytona/_sync/daytona.py:173-179]() |
| SDK/CLI Installed | Install via package manager (see below) |

**Environment Variables**:
The SDKs support configuration via environment variables:

```bash
export DAYTONA_API_KEY="your-api-key"
export DAYTONA_API_URL="https://app.daytona.io/api"
export DAYTONA_TARGET="us"  # Region: 'us' or 'eu'
```

Sources: [libs/sdk-python/src/daytona/_sync/daytona.py:156-161](), [libs/sdk-typescript/src/utils/Runtime.ts:1-50](), [libs/sdk-typescript/src/Daytona.ts:59-65]()

---

## Quick Start: SDKs

Daytona provides SDKs for multiple languages to programmatically manage sandboxes.

### Basic Creation Example

| Language | Package Manager | Initialization |
| :--- | :--- | :--- |
| **Python** | `pip install daytona` | `daytona = Daytona()` [libs/sdk-python/src/daytona/_sync/daytona.py:65-67]() |
| **TypeScript** | `npm install @daytona/sdk` | `const daytona = new Daytona()` [libs/sdk-typescript/src/Daytona.ts:69-75]() |
| **Go** | `go get github.com/daytonaio/daytona/libs/sdk-go` | `client, err := daytona.NewClient()` [apps/docs/src/content/docs/en/getting-started.mdx:167]() |
| **Ruby** | `gem install daytona` | `daytona = Daytona::Daytona.new` [apps/docs/src/content/docs/en/getting-started.mdx:186-187]() |

### Python Example
```python
from daytona import Daytona

daytona = Daytona()
sandbox = daytona.create()
# Run Python code directly
response = sandbox.process.code_run('print("Hello from Daytona")')
print(response.result)
```

### TypeScript Example
```typescript
import { Daytona } from '@daytona/sdk';

const daytona = new Daytona();
const sandbox = await daytona.create();
// Run TypeScript/JS code directly
const response = await sandbox.process.codeRun('console.log("Hello from Daytona")');
console.log(response.result);
```

**Core SDK Flow**:

```mermaid
graph TD
    Daytona["Daytona Client (libs/sdk-typescript/src/Daytona.ts)"]
    Config["DaytonaConfig (libs/sdk-typescript/src/Daytona.ts)"]
    Params["CreateSandboxBaseParams (libs/sdk-typescript/src/Daytona.ts)"]
    Sandbox["Sandbox Instance (libs/sdk-typescript/src/Sandbox.ts)"]
    Process["Process Service (libs/sdk-typescript/src/Process.ts)"]
    
    Daytona -->|"1. Initialize"| Config
    Daytona -->|"2. create(params)"| Params
    Params -->|"3. Returns"| Sandbox
    Sandbox -->|"4. Access"| Process
    Process -->|"5. codeRun() / code_run()"| Result["Execution Result"]
```

**Diagram: SDK Interaction Flow**

Sources: [apps/docs/src/content/docs/en/getting-started.mdx:133-152](), [libs/sdk-python/src/daytona/_sync/daytona.py:53-92](), [libs/sdk-typescript/src/Daytona.ts:157-183](), [libs/sdk-python/src/daytona/_sync/sandbox.py:52-97]()

---

## Quick Start: CLI

The Daytona CLI provides command-line access to manage the lifecycle of sandboxes and snapshots [apps/docs/src/content/docs/en/tools/cli.mdx:11-13]().

### Installation
- **Mac**: `brew install daytonaio/cli/daytona` [apps/docs/src/content/docs/en/tools/cli.mdx:24]()
- **Linux**: `sudo curl -fL https://github.com/daytonaio/daytona/releases/latest/download/daytona-linux-amd64 -o /usr/local/bin/daytona` [apps/docs/src/content/docs/en/tools/cli.mdx:41-43]()
- **Windows**: `powershell -Command "irm https://get.daytona.io/windows | iex"` [apps/docs/src/content/docs/en/tools/cli.mdx:54]()

### Common Commands
```bash
# Log in to your account
daytona login --api-key YOUR_API_KEY

# Create a new sandbox
daytona create --name my-sandbox --cpu 2 --memory 4096

# Execute a command in a sandbox
daytona exec my-sandbox -- ls -la

# List all active sandboxes
daytona list
```

For details, see [Using the CLI](#3.3) and [CLI Reference](#11).

Sources: [apps/docs/src/content/docs/en/tools/cli.mdx:62-210](), [apps/docs/src/content/docs/en/getting-started.mdx:23-63]()

---

## Quick Start: Dashboard

The [Daytona Dashboard](https://app.daytona.io/) is the primary visual interface for:
- Monitoring sandbox states [apps/docs/src/content/docs/en/getting-started.mdx:12-13]().
- Managing API keys and Organization settings [apps/docs/src/content/docs/en/getting-started.mdx:12-13]().
- Viewing usage and resource allocations [apps/docs/src/content/docs/en/getting-started.mdx:12-13]().

For details, see [Using the Dashboard](#3.2) and [Dashboard Interface](#10).

Sources: [apps/docs/src/content/docs/en/getting-started.mdx:10-13]()

---

## MCP Server Integration

Daytona supports the **Model Context Protocol (MCP)**, allowing AI agents like Claude, Cursor, and Windsurf to execute code directly within your sandboxes [apps/docs/src/content/docs/en/getting-started.mdx:74-76]().

### Setup
```bash
# Initialize MCP for a specific agent
daytona mcp init [claude/cursor/windsurf]
```

For details, see [MCP Server Integration](#3.4).

Sources: [apps/docs/src/content/docs/en/getting-started.mdx:78-82](), [apps/docs/src/content/docs/en/tools/cli.mdx:239-262]()

---

## Sandbox Lifecycle States

Sandboxes transition through various states defined in the `SandboxState` enum to optimize resource usage [libs/sdk-typescript/src/Daytona.ts:11-14]().

| State | Description |
| :--- | :--- |
| **Started** | Sandbox is running and accessible for code execution [libs/sdk-python/src/daytona/_sync/sandbox.py:76-78](). |
| **Stopped** | Process is halted; disk state is preserved [libs/sdk-python/src/daytona/_sync/sandbox.py:76-78](). |
| **Archived** | Filesystem is backed up; no active compute cost [apps/docs/src/content/docs/en/tools/cli.mdx:76-81](). |
| **Deleted** | All resources and data are permanently removed [apps/docs/src/content/docs/en/tools/cli.mdx:140-144](). |

Users can configure `autoStopInterval`, `autoArchiveInterval`, and `autoDeleteInterval` during creation to manage lifecycle automatically [libs/sdk-typescript/src/Daytona.ts:148-150]().

Sources: [libs/sdk-typescript/src/Daytona.ts:142-156](), [libs/sdk-python/src/daytona/_sync/sandbox.py:52-97](), [apps/docs/src/content/docs/en/tools/cli.mdx:76-151]()

---

