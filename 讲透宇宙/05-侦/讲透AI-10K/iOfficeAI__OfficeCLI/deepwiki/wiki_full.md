# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_zh.md](README_zh.md)
- [SKILL.md](SKILL.md)
- [assets/ppt-process.webp](assets/ppt-process.webp)
- [src/officecli/BatchTypes.cs](src/officecli/BatchTypes.cs)
- [src/officecli/CommandBuilder.Add.cs](src/officecli/CommandBuilder.Add.cs)
- [src/officecli/CommandBuilder.Batch.cs](src/officecli/CommandBuilder.Batch.cs)
- [src/officecli/CommandBuilder.Dump.cs](src/officecli/CommandBuilder.Dump.cs)
- [src/officecli/CommandBuilder.Help.cs](src/officecli/CommandBuilder.Help.cs)
- [src/officecli/CommandBuilder.Set.cs](src/officecli/CommandBuilder.Set.cs)
- [src/officecli/CommandBuilder.cs](src/officecli/CommandBuilder.cs)
- [src/officecli/Core/Installer.cs](src/officecli/Core/Installer.cs)
- [src/officecli/Core/OutputFormatter.cs](src/officecli/Core/OutputFormatter.cs)
- [src/officecli/Core/SkillInstaller.cs](src/officecli/Core/SkillInstaller.cs)
- [src/officecli/Core/UpdateChecker.cs](src/officecli/Core/UpdateChecker.cs)
- [src/officecli/McpInstaller.cs](src/officecli/McpInstaller.cs)
- [src/officecli/McpServer.cs](src/officecli/McpServer.cs)
- [src/officecli/Program.cs](src/officecli/Program.cs)
- [src/officecli/ResidentServer.cs](src/officecli/ResidentServer.cs)
- [src/officecli/officecli.csproj](src/officecli/officecli.csproj)

</details>



OfficeCLI is an open-source, single-binary command-line toolset engineered to enable seamless interaction with Microsoft Office documents (`.docx`, `.xlsx`, `.pptx`) without requiring installation of Microsoft Office or any external dependencies [src/officecli/officecli.csproj:13-16](), [README.md:1-13](). It empowers AI agents and developers to create, read, analyze, and modify Office files in a consistent, unified environment across Windows, macOS, and Linux [README.md:3-9](), [README.md:144-163]().

The tool is designed with an "AI-first" philosophy, providing high-fidelity HTML rendering so agents can visually inspect document layouts, alongside a structured command-line interface that replaces complex programming libraries with simple CLI verbs [README.md:3-9](), [README.md:144-163]().

Sources: [src/officecli/officecli.csproj:13-16](), [README.md:1-13]()

---

## Three-Layer Architecture

OfficeCLI’s architecture is structured around three distinct abstraction layers corresponding to different levels of Office document manipulation, allowing users and AI agents to select the precise level of control needed [SKILL.md:26-32]():

| Layer | Name | Description | Typical Commands |
| :--- | :--- | :--- | :--- |
| **L1** | **Read & Inspect** | High-level semantic views of content: text, outlines, stats, and formatting issues. | `view`, `get`, `query`, `validate` |
| **L2** | **DOM Operations** | Structured path-based manipulation of document elements (e.g., paragraphs, slides, cells). | `add`, `set`, `move`, `remove`, `batch` |
| **L3** | **Raw XML** | Direct XPath and part-based access to underlying OpenXML parts for granular control. | `raw`, `raw-set` |

OfficeCLI encourages using higher layers (L1 and L2) for most tasks, reserving L3 for specialized scenarios where no semantic API exists [SKILL.md:28-29]().

### Architecture Mapping: Natural Language to Code Entities

The following diagram bridges user-facing command inputs to the internal code entities managing document lifecycle and command execution.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["officecli_add_report.docx"]
        NL2["FileExtension_.pptx_.docx_.xlsx"]
        NL3["ElementPath_/body/p[1]"]
    end

    subgraph "CodeEntitySpace"
        CE1["Program.cs"]
        CE2["ResidentServer.cs"]
        CE3["IDocumentHandler.cs"]
        CE4["DocumentNode.cs"]
        CE5["CommandBuilder.cs"]
    end

    NL1 --> CE1
    CE1 --> CE5
    NL2 --> CE3
    CE5 -- "TryConnect" --> CE2
    CE2 -- "owns" --> CE3
    NL3 -- "resolves_to" --> CE4
    CE3 -- "manipulates" --> CE4
```
Sources: [src/officecli/Program.cs:45-101](), [src/officecli/ResidentServer.cs:14-22](), [src/officecli/CommandBuilder.cs:15-67]()

---

## Supported Formats

OfficeCLI includes first-class support for the three dominant OpenXML document types, each managed by a specialized handler implementing `IDocumentHandler` [README.md:173-177]():

*   **Word (`.docx`)**: Manages paragraphs, runs, tables, headers/footers, content controls (SDT), watermarks, table of contents (TOC), and Right-to-Left (RTL) cascading text layouts [README.md:176-177]().
*   **Excel (`.xlsx`)**: Supports cell manipulation, sheet management, conditional formatting, data validation, and a built-in evaluator for 350+ formulas [README.md:178-179]().
*   **PowerPoint (`.pptx`)**: Handles slides, shapes, animations, transitions, and an embedded rendering engine for generating interactive HTML/SVG previews [README.md:180-182]().

Sources: [README.md:173-177]()

---

## AI Integration and MCP Server

OfficeCLI is engineered as an AI-native interface, enabling Large Language Models (LLMs) to control Office documents programmatically through standardized protocols [README.md:3-5]().

1.  **Model Context Protocol (MCP) Server**: OfficeCLI runs as an MCP server via `officecli mcp`, providing a standardized JSON-RPC interface for agents in environments like Claude Desktop, Cursor, and VS Code [src/officecli/McpServer.cs:19-22](), [src/officecli/Program.cs:134-136]().
2.  **Skill System**: Bundled `SKILL.md` files provide AI agents with domain-specific instructions for workflows such as financial modeling, academic writing, and advanced Morph animations [SKILL.md:30-31](), [src/officecli/officecli.csproj:44-47]().
3.  **Resident Mode**: To maintain high throughput during multi-step AI editing sessions, OfficeCLI utilizes a `ResidentServer` background process to keep documents cached in memory, eliminating repetitive disk I/O overhead [src/officecli/ResidentServer.cs:14-28](), [SKILL.md:52-59]().

### AI Agent Workflow and Code Integration

This sequence diagram illustrates how tool calls flow from an AI agent through the MCP and Resident servers to the document handler implementation.

```mermaid
sequenceDiagram
    participant Agent as "AI_Agent"
    participant MCP as "McpServer.cs"
    participant Resident as "ResidentServer.cs"
    participant Handler as "IDocumentHandler"

    Agent->>MCP: "Call Tool (add chart)"
    MCP->>Resident: "Request Command via Named Pipe"
    Resident->>Handler: "Execute DOM Operation (ApplyBatchItems)"
    Handler-->>Resident: "Result (JSON/Success)"
    Resident-->>MCP: "Response Envelope (WrapEnvelope)"
    MCP-->>Agent: "Tool Result (data/warnings)"
```
Sources: [src/officecli/McpServer.cs:114-124](), [src/officecli/ResidentServer.cs:54-74](), [src/officecli/CommandBuilder.Batch.cs:50-99](), [src/officecli/Core/OutputFormatter.cs:165-181]()

---

## Documentation Roadmap

*   **[Getting Started](#1.1)** — Installation instructions, platform build targets, and first-run usage covering `install.sh`, `install.ps1`, the Python SDK, and the npm package [README.md:82-83]().
*   **[CLI Command Reference](#1.2)** — Complete reference for CLI verbs (`create`, `view`, `get`, `query`, `set`, `add`, `remove`, `move`, `swap`, `batch`, `open`, `close`, `save`, `watch`), including `CommandBuilder.cs` and the three-layer help system [SKILL.md:40-46](), [src/officecli/CommandBuilder.Batch.cs:18-31]().
*   **[MCP Server and AI Integration](#1.3)** — Detailed documentation on operating the Model Context Protocol server (`McpServer.cs`), client installation routines (`McpInstaller.cs`, `SkillInstaller.cs`), and the specialized skills library [src/officecli/McpServer.cs:19-22](), [src/officecli/McpInstaller.cs:1-10](), [src/officecli/officecli.csproj:44-47]().

Sources:
[src/officecli/officecli.csproj:1-58](), [SKILL.md:1-129](), [README.md:1-200](), [src/officecli/Program.cs:1-170](), [src/officecli/CommandBuilder.cs:1-115](), [src/officecli/ResidentServer.cs:1-135](), [src/officecli/McpServer.cs:1-136](), [src/officecli/CommandBuilder.Batch.cs:1-130](), [src/officecli/Core/OutputFormatter.cs:136-192]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/publish-npm.yml](.github/workflows/publish-npm.yml)
- [.github/workflows/publish-sdk.yml](.github/workflows/publish-sdk.yml)
- [.github/workflows/sdk-smoke.yml](.github/workflows/sdk-smoke.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTING.zh.md](CONTRIBUTING.zh.md)
- [LICENSE](LICENSE)
- [build.sh](build.sh)
- [build/officecli.entitlements](build/officecli.entitlements)
- [dev-install.sh](dev-install.sh)
- [examples/ppt/diagram.md](examples/ppt/diagram.md)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [npm/README.md](npm/README.md)
- [npm/install.js](npm/install.js)
- [npm/lib/install-binary.js](npm/lib/install-binary.js)
- [npm/officecli.js](npm/officecli.js)
- [npm/package.json](npm/package.json)
- [sdk/node/README.md](sdk/node/README.md)
- [sdk/node/demo.js](sdk/node/demo.js)
- [sdk/node/index.d.ts](sdk/node/index.d.ts)
- [sdk/node/index.js](sdk/node/index.js)
- [sdk/node/package.json](sdk/node/package.json)
- [sdk/node/smoke.js](sdk/node/smoke.js)
- [sdk/python/README.md](sdk/python/README.md)
- [sdk/python/demo.py](sdk/python/demo.py)
- [sdk/python/officecli.py](sdk/python/officecli.py)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
- [sdk/python/smoke.py](sdk/python/smoke.py)

</details>



This page provides technical documentation for installing, building, targeting platforms, and initial usage of OfficeCLI. It details the installation scripts (`install.sh` [install.sh:1](), `install.ps1` [install.ps1:1]()), the local build script (`build.sh` [build.sh:1]()), the developer installation script (`dev-install.sh` [dev-install.sh:1]()), the GitHub Actions CI/CD pipeline (`.github/workflows/build.yml` [.github/workflows/build.yml:1]()), the Python SDK (`sdk/python/officecli.py` [sdk/python/officecli.py:1]()), and the Node.js/npm package (`sdk/node/index.js` [sdk/node/index.js:1]()).

---

## Installation and Deployment

OfficeCLI distributes self-contained single-file executables across multiple operating systems and architectures. Installation is automated via platform-specific shell and PowerShell scripts that detect environment parameters, fetch the correct binary, verify cryptographic integrity via SHA256 checksums, and configure AI agent skills.

### Automated Installation (`install.sh` & `install.ps1`)

`install.sh` (Unix) and `install.ps1` (Windows) handle binary acquisition, checksum validation, and local setup.

#### Key Implementation Details of `install.sh`:
- **Platform Discovery**: Uses `uname -s` and `uname -m` to evaluate the OS and CPU architecture, specifically detecting `musl` libc implementations to target Alpine Linux with `officecli-linux-alpine-*` assets [install.sh:49-91]().
- **Version Resolution**: The `resolve_version` function discovers the latest release tag by following HTTP redirects from `https://d.officecli.ai/releases/latest` or GitHub, ensuring downloads pull from immutable versioned paths rather than mutable cache pointers [install.sh:33-46](), [install.sh:102-111]().
- **Integrity Verification**: Fetches `SHA256SUMS` and performs a column-exact match using `awk` against the downloaded asset before execution [install.sh:124-147]().
- **Atomic Upgrade**: Stages the incoming binary as `.new` alongside the target, grants execution permissions, and performs an atomic rename to prevent corruption of running processes [install.sh:189-195]().
- **macOS Gatekeeper Handling**: On macOS (`Darwin`), it clears the `com.apple.quarantine` extended attribute and applies an ad-hoc code signature (`codesign -s -`) [install.sh:196-200]().

#### Windows Installation (`install.ps1`):
The PowerShell script mirrors these steps on Windows, resolving architecture via `$env:PROCESSOR_ARCHITEW6432` or `$env:PROCESSOR_ARCHITECTURE` [install.ps1:2-7](), installing the binary to `$env:LOCALAPPDATA\OfficeCLI` [install.ps1:152](), and updating the user's `PATH` environment variable [install.ps1:161-165]().

```mermaid
graph LR
    subgraph "RemoteStorage"
        Mirror["d.officecli.ai (Primary Mirror)"]
        GitHub["GitHub Releases / Raw"]
    end

    subgraph "Installer[install.sh]"
        ResolveVersion["resolve_version"]
        FetchWithFallback["fetch_with_fallback"]
        ChecksumVerify["Checksum Verification (awk)"]
    end

    subgraph "FileSystem"
        StagedBin["Staged Binary (.new)"]
        LocalBin["Local Binary (~/.local/bin/officecli)"]
    end

    ResolveVersion --> Mirror
    FetchWithFallback --> Mirror
    FetchWithFallback -- "Fallback" --> GitHub
    FetchWithFallback --> ChecksumVerify
    ChecksumVerify --> StagedBin
    StagedBin -- "Atomic mv" --> LocalBin
```

**Sources:** [install.sh:1-215](), [install.ps1:1-170]()

---

## Build Process and Platform Targets

OfficeCLI targets `.NET 10.0` and is compiled as a trimmed, self-contained single-file application [build.sh:60](), [.github/workflows/build.yml:53-56]().

### Local Build and Dev-Install (`build.sh` & `dev-install.sh`)
Developers can compile binaries locally using `build.sh` or install directly to their local path via `dev-install.sh`:
- **RID Selection**: Automatically detects the host **Runtime Identifier (RID)** (e.g., `osx-arm64`, `linux-x64`) [build.sh:8-33](), [dev-install.sh:8-40]().
- **Publishing**: Invokes `dotnet publish` with optimizations and PDB generation [build.sh:60](), [dev-install.sh:45]().
- **macOS Entitlements & JIT**: On macOS, self-contained .NET applications require executable memory mapping (`allow-jit`). The build pipeline applies `build/officecli.entitlements` during codesigning to prevent CoreCLR startup failures (`HRESULT: 0x80070008`) [.github/workflows/build.yml:91-100]().
- **Atomic Staging**: Binaries are compiled to a temporary directory, staged as `.new`, signed, and atomically renamed to prevent `ETXTBSY` text segment locks on active processes [build.sh:57-79](), [dev-install.sh:44-73]().

### CI/CD Pipeline (`.github/workflows/build.yml`)
The GitHub Actions workflow automates multi-platform publishing:
- **Matrix Strategy**: Builds across 8 RIDs concurrently, including musl-based Alpine Linux distributions [.github/workflows/build.yml:14-40]().
- **Notarization**: macOS binaries are zipped and submitted to Apple's notarization service using `xcrun notarytool` [.github/workflows/build.yml:102-118]().
- **Smoke Tests**: Executes comprehensive validation commands in CI to ensure document creation, modification, and queries operate correctly [.github/workflows/build.yml:120-167]().

```mermaid
graph TD
    subgraph "SourceSpace"
        CSProj["src/officecli/officecli.csproj"]
        CSFiles["C# Source Files"]
        Entitlements["build/officecli.entitlements"]
    end

    subgraph "BuildEngine[build.sh / build.yml]"
        DotnetPublish["dotnet publish -c Release -r RID"]
        CodeSign["codesign --options runtime --entitlements"]
    end

    subgraph "OutputSpace"
        Binary["officecli Executable"]
    end

    CSProj --> DotnetPublish
    CSFiles --> DotnetPublish
    DotnetPublish --> CodeSign
    Entitlements --> CodeSign
    CodeSign --> Binary
```

**Sources:** [build.sh:1-123](), [dev-install.sh:1-83](), [.github/workflows/build.yml:1-167]()

---

## First Run, AI Integration, and SDKs

OfficeCLI provides high-fidelity document interaction and includes lightweight SDK wrappers for Python and Node.js that communicate with the resident server over named pipes.

### Python SDK Quickstart (`sdk/python/officecli.py`)
The Python SDK connects directly to the running resident pipe without spawning external CLI processes per command:
- **Pipe Addressing**: Computes the pipe name via SHA-256 hashing of the absolute file path [sdk/python/officecli.py:128-138]().
- **Transport**: Utilizes Unix domain sockets (`socket.AF_UNIX`) on Unix systems and named pipes (`\\.\pipe\...`) on Windows [sdk/python/officecli.py:134-137]().
- **Resident Lifecycle**: Manages process lifecycles via `officecli.create()` and `officecli.open()` [sdk/python/officecli.py:17-22]().

```python
import officecli

# create() spawns the officecli resident server
with officecli.create("report.xlsx", "--force") as doc:
    # send() forwards a command dictionary over the named pipe
    doc.send({"command": "set", "path": "/Sheet1/A1", "props": {"text": "Hello"}})
    doc.send({"command": "save"})
```

### Node.js Package (`sdk/node/index.js`)
The Node.js SDK mirrors the Python architecture, offering an asynchronous API for document management:
- **Auto-Installation**: The npm package (`@officecli/officecli`) fetches the appropriate native binary during `postinstall` [npm/package.json:34]().
- **IPC Communication**: Implements `sendOnce` to transmit newline-delimited JSON commands over named pipes with configurable retry policies [sdk/node/index.js:137-160]().

```mermaid
graph TD
    subgraph "ClientSpace"
        PythonSDK["officecli.py (Python SDK)"]
        NodeSDK["index.js (Node.js SDK)"]
    end

    subgraph "IPC_Layer"
        NamedPipe["Named Pipe / Unix Socket"]
    end

    subgraph "ServerSpace"
        ResidentServer["ResidentServer.cs"]
        CommandBuilder["CommandBuilder.cs"]
    end

    PythonSDK -- "JSON Request Line" --> NamedPipe
    NodeSDK -- "JSON Request Line" --> NamedPipe
    NamedPipe --> ResidentServer
    ResidentServer --> CommandBuilder
```

**Sources:** [sdk/python/officecli.py:1-160](), [sdk/node/index.js:1-160](), [npm/package.json:1-54]()

---

# Page: CLI Command Reference

# CLI Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [src/officecli/BatchTypes.cs](src/officecli/BatchTypes.cs)
- [src/officecli/BlankDocCreator.cs](src/officecli/BlankDocCreator.cs)
- [src/officecli/CommandBuilder.Add.cs](src/officecli/CommandBuilder.Add.cs)
- [src/officecli/CommandBuilder.Batch.cs](src/officecli/CommandBuilder.Batch.cs)
- [src/officecli/CommandBuilder.Dump.cs](src/officecli/CommandBuilder.Dump.cs)
- [src/officecli/CommandBuilder.Help.cs](src/officecli/CommandBuilder.Help.cs)
- [src/officecli/CommandBuilder.Import.cs](src/officecli/CommandBuilder.Import.cs)
- [src/officecli/CommandBuilder.Set.cs](src/officecli/CommandBuilder.Set.cs)
- [src/officecli/CommandBuilder.View.cs](src/officecli/CommandBuilder.View.cs)
- [src/officecli/CommandBuilder.cs](src/officecli/CommandBuilder.cs)
- [src/officecli/Core/CsvSepDeclaration.cs](src/officecli/Core/CsvSepDeclaration.cs)
- [src/officecli/Core/HtmlScreenshot.cs](src/officecli/Core/HtmlScreenshot.cs)
- [src/officecli/Core/Installer.cs](src/officecli/Core/Installer.cs)
- [src/officecli/Core/IssueSubtypes.cs](src/officecli/Core/IssueSubtypes.cs)
- [src/officecli/Core/OutputFormatter.cs](src/officecli/Core/OutputFormatter.cs)
- [src/officecli/Core/SkillInstaller.cs](src/officecli/Core/SkillInstaller.cs)
- [src/officecli/Core/TemplateMerger.cs](src/officecli/Core/TemplateMerger.cs)
- [src/officecli/Core/UpdateChecker.cs](src/officecli/Core/UpdateChecker.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.CheckGeneralPrecision.cs](src/officecli/Handlers/Excel/ExcelHandler.CheckGeneralPrecision.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.CheckNumericOverflow.cs](src/officecli/Handlers/Excel/ExcelHandler.CheckNumericOverflow.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Import.cs](src/officecli/Handlers/Excel/ExcelHandler.Import.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.View.cs](src/officecli/Handlers/Excel/ExcelHandler.View.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.View.cs](src/officecli/Handlers/Pptx/PowerPointHandler.View.cs)
- [src/officecli/Handlers/Word/WordHandler.View.cs](src/officecli/Handlers/Word/WordHandler.View.cs)
- [src/officecli/McpInstaller.cs](src/officecli/McpInstaller.cs)
- [src/officecli/McpServer.cs](src/officecli/McpServer.cs)
- [src/officecli/Program.cs](src/officecli/Program.cs)
- [src/officecli/ResidentClient.cs](src/officecli/ResidentClient.cs)
- [src/officecli/ResidentServer.cs](src/officecli/ResidentServer.cs)
- [src/officecli/officecli.csproj](src/officecli/officecli.csproj)

</details>



This page provides a comprehensive technical reference for the OfficeCLI command-line interface (CLI). It documents the implementation of all CLI command verbs, including `create`, `view`, `get`, `query`, `set`, `add`, `remove`, `move`, `swap`, `batch`, `open`, `close`, `save`, `watch`, `goto`, `mark`, `raw`, `validate`, `dump`, `import`, and `refresh`. Detailed coverage spans the primary command construction logic found in `CommandBuilder.cs` and its partial files, the document initialization mechanisms in `BlankDocCreator.cs`, and the structured three-layer help navigation system.

---

## Command Architecture

OfficeCLI's CLI is structured using the `System.CommandLine` library but is extended significantly with a custom dispatch mechanism to enable efficient document editing via a resident background process and sophisticated context-aware help.

### Command Construction and Registration

The central CLI definition is within the static partial class `CommandBuilder` [src/officecli/CommandBuilder.cs:13-140](). This file consolidates the construction of the root command and all subcommands.

- The root command (`officecli`) includes a global `--json` option flag to output responses AI-friendly in JSON form [src/officecli/CommandBuilder.cs:17-25]().
- Subcommands such as `open`, `close`, `view`, `get`, `set`, `add`, `remove`, `move`, `batch`, `watch`, `raw`, and `validate` are registered, each with detailed options and argument validation [src/officecli/CommandBuilder.cs:27-140]().
- The `open` command initiates a "resident" process that locks and holds the document in memory for fast repeated commands [src/officecli/CommandBuilder.cs:27-65]().
- The `close` command instructs the resident process to commit changes and terminate [src/officecli/CommandBuilder.cs:69-115]().
- The `BlankDocCreator` class is used for the `create` verb to generate minimal viable OpenXML documents for `.docx`, `.xlsx`, and `.pptx` [src/officecli/BlankDocCreator.cs:11-33]().

| Class | Role |
|-------|------|
| `CommandBuilder` | Builds the full CLI command tree and binds each verb to an action delegate. Handles argument validation and resident mode by routing commands appropriately. |
| `BlankDocCreator` | Generates new blank documents of supported formats with correct OpenXML initialization to pass format readers. |
| `OutputFormatter` | Encodes output uniformly in JSON envelope format or plaintext for CLI consumers and AI agents. |
| `ResidentServer` and `ResidentClient` | Implements the resident workflow keeping documents open locked with IPC over named pipes for fast command execution. |

Sources: [src/officecli/CommandBuilder.cs:13-140](), [src/officecli/BlankDocCreator.cs:11-33](), [src/officecli/Core/OutputFormatter.cs:136-151]().

### Command Execution and Resident Dispatch

Commands received by the CLI progress through layered dispatch:
1. Help Filtering: Early detection for help commands and early-dispatched utilities.
2. Resident Connection Attempt: Attempts connection to a resident server process via `ResidentClient.TryConnect` [src/officecli/CommandBuilder.cs:47-49]().
3. Handler Opening: If no resident exists, the document opens directly via `DocumentHandlerFactory.Open(...)`.
4. Command Execution: The handler executes the verb-specific logic.
5. Output Formatting: Responses are wrapped by `OutputFormatter` into consistent JSON envelopes [src/officecli/Core/OutputFormatter.cs:181-185]().

Diagram: CLI Execution and Dispatch Flow
```mermaid
graph TD
    A["MainArgsProgram[Program.cs]"] --> B{"HelpOrEarlyDispatch"}
    B -- "Yes" --> C["HelpCommandsOrEarlyCommands"]
    B -- "No" --> D["CommandBuilder.BuildRootCommand"]
    D --> E["SafeRunWrapper"]
    E --> F["ResidentClient.TryConnect"]
    F -- "Connected" --> G["SendViaNamedPipeToResidentServer"]
    F -- "NoResident" --> H["DocumentHandlerFactory.Open"]
    G --> I["ResidentServer.HandleRequest"]
    H --> I["HandlerExecutesCommand"]
    I --> J["OutputFormatter.WrapEnvelope"]
    J --> K["ConsoleOutput"]
```
Sources: [src/officecli/Program.cs:75-142](), [src/officecli/CommandBuilder.cs:13-78](), [src/officecli/ResidentServer.cs:14-113](), [src/officecli/Core/OutputFormatter.cs:181-185]().

---

## Three-Layer Help Navigation System

OfficeCLI provides a schema-driven help system supporting a three-tiered navigation model optimized for human users and AI agents.

| Layer | Description | Example Command |
|-------|-------------|-----------------|
| **Layer 1: Verb Overview** | Lists supported elements for a format and verb | `officecli help docx add` |
| **Layer 2: Element Detail** | Shows properties for a specified element and verb | `officecli help docx add paragraph` |
| **Layer 3: Property Detail** | Shows detailed formatting rules, units, and examples | `officecli help docx paragraph` |

This layered help is implemented via `CommandBuilder.BuildHelpCommand` [src/officecli/CommandBuilder.Help.cs:105-128]() which parses combinations like `[format] [verb] [element]` or `[format] [element]`.

Diagram: Help System Data Flow
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        HelpCall["officecliHelpCall"]
    end
    subgraph "CodeEntitySpace"
        HelpDispatcher["CommandBuilder.BuildHelpCommand"]
        SchemaLoader["SchemaHelpLoader"]
        SchemaHelpFlatRenderer["SchemaHelpFlatRenderer"]
        OutputFormatter["OutputFormatter.WrapEnvelope"]
    end
    subgraph "OutputSpace"
        TextOutput["TextConsoleOutput"]
        JsonOutput["JsonConsoleOutput"]
    end

    HelpCall --> HelpDispatcher
    HelpDispatcher --> SchemaLoader
    SchemaLoader --> SchemaHelpFlatRenderer
    SchemaHelpFlatRenderer --> OutputFormatter
    OutputFormatter --> TextOutput
    OutputFormatter --> JsonOutput
```
Sources: [src/officecli/CommandBuilder.Help.cs:14-128](), [src/officecli/Help/SchemaHelpFlatRenderer.cs:1-10]().

---

## CLI Command Verbs Reference and Details

### `create`
Creates a new blank Office document file (.docx, .xlsx, or .pptx). Delegates to `BlankDocCreator.Create()` [src/officecli/BlankDocCreator.cs:15-33]().
- **Excel**: Creates a `WorkbookPart` with a single "Sheet1" worksheet and stamps a default theme and stylesheet [src/officecli/BlankDocCreator.cs:89-132]().
- **Word**: Creates a document with a `mainDocumentPart`, modern compatibility mode, and locale-aware BiDi support [src/officecli/BlankDocCreator.cs:135-153]().
- **PowerPoint**: Initializes slide master, layout, and theme parts for a minimal presentation [src/officecli/BlankDocCreator.cs:155-180]().
- **Plugins**: Supports delegating creation to format-handler plugins via `TryCreateViaPlugin` [src/officecli/BlankDocCreator.cs:43-87]().

Sources: [src/officecli/BlankDocCreator.cs:15-180]().

### `view`
Displays document content in various modes: `text`, `annotated`, `outline`, `stats`, `issues`, `html`, `svg`, `screenshot`, `pdf`, `forms` [src/officecli/CommandBuilder.View.cs:12-36]().
- **`text` mode (Excel)**: Renders cells as `<A1>=<value>`, tab-separated [src/officecli/CommandBuilder.View.cs:15](), implemented in `ExcelHandler.ViewAsText` [src/officecli/Handlers/Excel/ExcelHandler.View.cs:16-80]().
- **`screenshot` / `html` / `pdf`**: Captures previews, exports outputs, or opens local web browser previews [src/officecli/CommandBuilder.View.cs:24-34]().

Sources: [src/officecli/CommandBuilder.View.cs:12-102](), [src/officecli/Handlers/Excel/ExcelHandler.View.cs:16-80]().

### `get` and `query`
- `get` retrieves a single document node by exact DOM path.
- `query` retrieves multiple document nodes matching a selector expression.

Sources: [src/officecli/CommandBuilder.cs:13-140]().

### `set` and `add`
- `set` modifies existing nodes with property assignments or text replacement.
- `add` inserts new elements, enforcing structural validation. Both collect advisory warnings into the JSON envelope via `WarningContext` [src/officecli/Core/OutputFormatter.cs:79-99]().

Sources: [src/officecli/Core/OutputFormatter.cs:79-99]().

### `remove`, `move`, `swap`
Perform structural modifications to elements, paths, and positions.

Sources: [src/officecli/CommandBuilder.cs:13-140]().

### `batch`
Executes multiple commands from a JSON array in a single pass [src/officecli/CommandBuilder.Batch.cs:18-44](). Uses `DeferSave=true` in non-resident mode to serialize OpenXML parts once at the end.

Sources: [src/officecli/CommandBuilder.Batch.cs:18-116]().

### `open`, `close`, `save`
Manage the resident process and document persistence. `open` starts or attaches to a resident process [src/officecli/CommandBuilder.cs:27-78](), `close` flushes and stops it [src/officecli/CommandBuilder.cs:83-126](), and `save` flushes changes while keeping the resident warm.

Sources: [src/officecli/CommandBuilder.cs:27-126]().

### `watch`, `goto`, `mark`
Provide live HTML previews, synchronization via server-sent events, and advisory path annotations in the browser [src/officecli/Core/OutputFormatter.cs:136-151]().

Sources: [src/officecli/CommandBuilder.cs:13-140]().

### `raw`, `validate`, `dump`, `import`, `refresh`
Support direct OpenXML structure manipulation, schema validation, batch script emission, external data ingestion, and cache discarding.

Sources: [src/officecli/CommandBuilder.cs:13-140]().

---

## Data Flow: Command Verbs to Code Entities

Diagram: Natural Language Space to Code Entity Space
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        V_CREATE["createVerb"]
        V_VIEW["viewVerb"]
        V_BATCH["batchVerb"]
    end

    subgraph "CodeEntitySpace"
        CB["CommandBuilder.cs"]
        BDC["BlankDocCreator.cs"]
        DHF["DocumentHandlerFactory.cs"]
        RS["ResidentServer.cs"]
        OF["OutputFormatter.cs"]
        BE["BatchExecutor.cs"]
    end

    V_CREATE --> CB --> BDC
    V_VIEW --> CB --> DHF
    V_BATCH --> CB --> RS
    RS --> BE
    DHF --> OF
```
Sources: [src/officecli/CommandBuilder.cs:13-140](), [src/officecli/BlankDocCreator.cs:11-33](), [src/officecli/ResidentServer.cs:14-113](), [src/officecli/Core/OutputFormatter.cs:136-185]().

---

## Technical Implementation Notes

### Resident Server Lifecycle (`ResidentServer.cs`)
- **Dirty Tracking**: Tracks `_dirty` state to determine when an idle-autosave is required [src/officecli/ResidentServer.cs:22-28]().
- **Shutdown Invariant**: Uses two independent `CancellationTokenSource` instances (`_mainCts` and `_pingCts`) to ensure ping responders outlive handler disposal [src/officecli/ResidentServer.cs:37-53]().

Sources: [src/officecli/ResidentServer.cs:14-113]().

### Output Formatting (`OutputFormatter.cs`)
- **JSON Envelope**: Standardizes `success`, `data`, and `warnings` structures across commands [src/officecli/Core/OutputFormatter.cs:181-185]().
- **Warning Context**: Utilizes `[ThreadStatic]` storage for capturing thread-local warnings [src/officecli/Core/OutputFormatter.cs:79-99]().

Sources: [src/officecli/Core/OutputFormatter.cs:79-99](), [src/officecli/Core/OutputFormatter.cs:136-185]().

---

# Page: MCP Server and AI Integration

# MCP Server and AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/skill-parity.yml](.github/workflows/skill-parity.yml)
- [SKILL.md](SKILL.md)
- [skills/morph-ppt-3d/SKILL.md](skills/morph-ppt-3d/SKILL.md)
- [skills/morph-ppt/SKILL.md](skills/morph-ppt/SKILL.md)
- [skills/morph-ppt/reference/morph-helpers.py](skills/morph-ppt/reference/morph-helpers.py)
- [skills/officecli-academic-paper/SKILL.md](skills/officecli-academic-paper/SKILL.md)
- [skills/officecli-data-dashboard/SKILL.md](skills/officecli-data-dashboard/SKILL.md)
- [skills/officecli-docx/SKILL.md](skills/officecli-docx/SKILL.md)
- [skills/officecli-financial-model/SKILL.md](skills/officecli-financial-model/SKILL.md)
- [skills/officecli-pitch-deck/SKILL.md](skills/officecli-pitch-deck/SKILL.md)
- [skills/officecli-pptx/SKILL.md](skills/officecli-pptx/SKILL.md)
- [skills/officecli-word-form/SKILL.md](skills/officecli-word-form/SKILL.md)
- [skills/officecli-xlsx/SKILL.md](skills/officecli-xlsx/SKILL.md)
- [skills/officecli/SKILL.md](skills/officecli/SKILL.md)
- [src/officecli/CommandBuilder.Help.cs](src/officecli/CommandBuilder.Help.cs)
- [src/officecli/Core/Installer.cs](src/officecli/Core/Installer.cs)
- [src/officecli/Core/SkillInstaller.cs](src/officecli/Core/SkillInstaller.cs)
- [src/officecli/Core/UpdateChecker.cs](src/officecli/Core/UpdateChecker.cs)
- [src/officecli/McpInstaller.cs](src/officecli/McpInstaller.cs)
- [src/officecli/Program.cs](src/officecli/Program.cs)
- [src/officecli/officecli.csproj](src/officecli/officecli.csproj)

</details>



## Purpose and Scope

This page details how OfficeCLI operates as a Model Context Protocol (MCP) server and deploys AI guidance packages to agent environments. It covers the core transport layer (`McpServer.cs`), client registration (`McpInstaller.cs`), skill deployment (`SkillInstaller.cs`), structural prompt engineering (`SKILL.md`), and the comprehensive skills library supporting specialized document workflows (`officecli-pptx`, `officecli-docx`, `officecli-xlsx`, `morph-ppt`, `morph-ppt-3d`, `pitch-deck`, `academic-paper`, `financial-model`, `data-dashboard`, and `word-form`).

Sources: [src/officecli/Program.cs:130-146](), [src/officecli/Core/SkillInstaller.cs:15-116]()

---

## 1. MCP Server Implementation

The MCP server in OfficeCLI allows AI agents (such as Claude, Cursor, VS Code Copilot, and LM Studio) to invoke OfficeCLI commands directly via JSON-RPC 2.0 messages over standard input and output streams. This eliminates per-request process startup latency and maintains execution context.

### Architecture and Data Flow

When launched with the `officecli mcp` command, the application invokes the MCP server loop [src/officecli/Program.cs:130-135](). The server parses incoming stream lines, manages protocol handshakes (`initialize`), lists available execution tools (`tools/list`), and executes tool calls (`tools/call`) [src/officecli/CommandBuilder.Help.cs:47-56]().

**Diagram: MCP Request Pipeline**
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    User["User: 'Add slide to report.pptx'"]
    AIAgent["AI Agent (Claude, Cursor, VS Code, LM Studio)"]
  end

  subgraph "MCPServer (src/officecli/Program.cs)"
    McpRun["McpServer.RunAsync()"]
    McpHandler["HandleToolsCall()"]
    McpExecute["ExecuteTool()"]
  end

  subgraph "CoreCommandLayer"
    Factory["DocumentHandlerFactory.Open()"]
    Handler["IDocumentHandler.Add()"]
    BatchApply["CommandBuilder.ApplyBatchItems()"]
  end

  User --> AIAgent
  AIAgent -- "JSON-RPC: tools/call" --> McpRun
  McpRun --> McpHandler
  McpHandler --> McpExecute
  McpExecute -- "file = 'report.pptx', operation = add" --> BatchApply
  BatchApply --> Factory
  BatchApply --> Handler
  Handler -- "Success result" --> BatchApply
  BatchApply -- "JSON-RPC response" --> McpExecute
  McpExecute -- "JSON-RPC response" --> McpRun
  McpRun -- "stdio" --> AIAgent
```
Sources: [src/officecli/Program.cs:130-135](), [src/officecli/CommandBuilder.Help.cs:47-56]()

### Key Components

| Component | Role | File / Lines |
| :--- | :--- | :--- |
| **MCP Entrypoint** | Spawns JSON-RPC 2.0 stdio event loops for agent communication. | [src/officecli/Program.cs:130-135]() |
| **Tool Definition** | Exposes the single `command` interface passing strings to the CLI parser. | [SKILL.md:48-48]() |
| **Early Dispatch Help** | Provides usage instructions for MCP and integration commands. | [src/officecli/CommandBuilder.Help.cs:44-88]() |

Sources: [src/officecli/Program.cs:130-135](), [src/officecli/CommandBuilder.Help.cs:44-88](), [SKILL.md:48-48]()

---

## 2. MCP Registration and Installation

OfficeCLI includes automated registration tools (`McpInstaller.cs` and `Installer.cs`) to configure local AI clients and establish fallback bindings.

### Overview of Targets

Supported clients and environments include Claude Code, GitHub Copilot, Cursor, LM Studio, and OpenCode [src/officecli/CommandBuilder.Help.cs:55-55](), [src/officecli/Core/Installer.cs:46-53]().

**Diagram: MCP Configuration Deployment**
```mermaid
graph TD
  CLI["User: officecli install target"]
  Install["Installer.Run()"]
  McpFallback["Installer.InstallMcpFallback()"]
  McpInstaller["McpInstaller.Install()"]
  ClaudeCfg["~/.claude/settings.json"]
  CursorCfg["~/.cursor/mcp.json"]
  VSCodeCfg["~/.vscode/mcp.json"]
  LMStudioDir["~/.cache/lm-studio/extensions/plugins/mcp/officecli"]

  CLI --> Install
  Install --> McpFallback
  McpFallback --> McpInstaller
  McpInstaller -- "claude" --> ClaudeCfg
  McpInstaller -- "cursor" --> CursorCfg
  McpInstaller -- "vscode" --> VSCodeCfg
  McpInstaller -- "lms" --> LMStudioDir
```
Sources: [src/officecli/Core/Installer.cs:55-113](), [src/officecli/CommandBuilder.Help.cs:44-88]()

---

## 3. Skill System and Deployment

The Skill System embeds structural guides (`SKILL.md`) into the application binary via MSBuild embedded resource globs [src/officecli/officecli.csproj:47-49](). These files instruct AI agents on command syntax, help-first conventions, shell escaping, and output validation.

### Skill Management Commands

Managed via `SkillInstaller.cs`, the CLI exposes several commands to inspect and deploy skills:

| Command | Action | File / Lines |
| :--- | :--- | :--- |
| `officecli skills install` | Installs base and specialized SKILL.md files to detected agents. | [src/officecli/CommandBuilder.Help.cs:57-68]() |
| `officecli skills list` | Lists all available sub-skills and their integration status. | [src/officecli/Core/SkillInstaller.cs:115-140]() |
| `officecli load_skill <name>` | Outputs a specific skill's text guide directly to stdout. | [src/officecli/CommandBuilder.Help.cs:69-78]() |

Sources: [src/officecli/CommandBuilder.Help.cs:57-78](), [src/officecli/Core/SkillInstaller.cs:115-140](), [src/officecli/officecli.csproj:47-49]()

---

## 4. Full Skills Library

OfficeCLI bundles ten specialized skill modules covering standard and advanced document types. Each skill provides domain-specific schema pointers and styling rules.

| Skill Name | Description | Trigger Example |
| :--- | :--- | :--- |
| `pptx` | Base PowerPoint skill for slides, shapes, and charts. | "slide decks / presentations" [src/officecli/Core/SkillInstaller.cs:72-72]() |
| `word` | Base Word skill for paragraphs, tables, and TOC. | "Word docs, reports, letters, memos" [src/officecli/Core/SkillInstaller.cs:73-73]() |
| `excel` | Base Excel skill for cells, formulas, and sheets. | "spreadsheets, financial models, dashboards" [src/officecli/Core/SkillInstaller.cs:74-74]() |
| `word-form` | Fillable forms, content controls, and protected docs. | "fillable forms, content controls, protected docs" [src/officecli/Core/SkillInstaller.cs:75-75]() |
| `morph-ppt` | Cross-slide Morph animation and continuous motion. | "cross-slide Morph animation / continuous motion" [src/officecli/Core/SkillInstaller.cs:76-76]() |
| `morph-ppt-3d` | 3D Morph decks using GLB models and camera controls. | "3D Morph decks (GLB models, camera)" [src/officecli/Core/SkillInstaller.cs:77-77]() |
| `pitch-deck` | Fundraising and investor deck structuring. | "fundraising / investor decks (seed, Series A/B/C)" [src/officecli/Core/SkillInstaller.cs:78-78]() |
| `academic-paper` | Journal papers, theses, and formal citation formatting. | "academic papers / research reports" [src/officecli/Core/SkillInstaller.cs:79-79]() |
| `data-dashboard` | Executive and analytical multi-element dashboards. | "data dashboards" [src/officecli/Core/SkillInstaller.cs:80-80]() |
| `financial-model` | 3-statement models, projections, and cell color-coding. | "financial models / projections" [src/officecli/Core/SkillInstaller.cs:81-81]() |

Sources: [src/officecli/Core/SkillInstaller.cs:49-82]()

---

## 5. Summary: Mapping AI Systems to Code Entities

**Diagram: AI to Code Entity Mapping**
```mermaid
graph TD
  subgraph "AIAgentInterfaces"
    Claude["Claude (.claude/settings.json)"]
    Cursor["Cursor (.cursor/mcp.json)"]
    VSCode["VS Code (.vscode/settings.json)"]
  end

  subgraph "RegistrationLogic (src/officecli/Core/Installer.cs)"
    InstallerRun["Installer.Run()"]
    InstallMcp["Installer.InstallMcpFallback()"]
    McpInstallerWrite["McpInstaller.Install()"]
  end

  subgraph "SkillLogic (src/officecli/Core/SkillInstaller.cs)"
    SkillInstall["SkillInstaller.Install()"]
    RefreshInstalled["SkillInstaller.RefreshInstalled()"]
  end

  subgraph "BackgroundService (src/officecli/Core/UpdateChecker.cs)"
    CheckBg["UpdateChecker.CheckInBackground()"]
  end

  Claude --> InstallerRun
  Cursor --> InstallerRun
  VSCode --> InstallerRun

  InstallerRun --> InstallMcp
  InstallMcp --> McpInstallerWrite
  InstallerRun --> SkillInstall
  CheckBg --> RefreshInstalled
```
Sources: [src/officecli/Core/Installer.cs:55-113](), [src/officecli/Core/SkillInstaller.cs:15-116](), [src/officecli/Core/UpdateChecker.cs:46-84]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/officecli/BatchTypes.cs](src/officecli/BatchTypes.cs)
- [src/officecli/CommandBuilder.Add.cs](src/officecli/CommandBuilder.Add.cs)
- [src/officecli/CommandBuilder.Batch.cs](src/officecli/CommandBuilder.Batch.cs)
- [src/officecli/CommandBuilder.Dump.cs](src/officecli/CommandBuilder.Dump.cs)
- [src/officecli/CommandBuilder.Plugins.cs](src/officecli/CommandBuilder.Plugins.cs)
- [src/officecli/CommandBuilder.Set.cs](src/officecli/CommandBuilder.Set.cs)
- [src/officecli/CommandBuilder.cs](src/officecli/CommandBuilder.cs)
- [src/officecli/Core/DocumentLimits.cs](src/officecli/Core/DocumentLimits.cs)
- [src/officecli/Core/IDocumentHandler.cs](src/officecli/Core/IDocumentHandler.cs)
- [src/officecli/Core/OutputFormatter.cs](src/officecli/Core/OutputFormatter.cs)
- [src/officecli/Core/Plugins/DumpReaderInvoker.cs](src/officecli/Core/Plugins/DumpReaderInvoker.cs)
- [src/officecli/Core/Plugins/ExporterInvoker.cs](src/officecli/Core/Plugins/ExporterInvoker.cs)
- [src/officecli/Core/Plugins/FormatHandlerProxy.cs](src/officecli/Core/Plugins/FormatHandlerProxy.cs)
- [src/officecli/Core/Plugins/FormatHandlerSession.cs](src/officecli/Core/Plugins/FormatHandlerSession.cs)
- [src/officecli/Core/Plugins/PluginManifest.cs](src/officecli/Core/Plugins/PluginManifest.cs)
- [src/officecli/Core/Plugins/PluginProcess.cs](src/officecli/Core/Plugins/PluginProcess.cs)
- [src/officecli/Core/Plugins/PluginRegistry.cs](src/officecli/Core/Plugins/PluginRegistry.cs)
- [src/officecli/Handlers/DocumentHandlerFactory.cs](src/officecli/Handlers/DocumentHandlerFactory.cs)
- [src/officecli/McpServer.cs](src/officecli/McpServer.cs)
- [src/officecli/ResidentServer.cs](src/officecli/ResidentServer.cs)

</details>



The Core Architecture of OfficeCLI provides a unified, format-agnostic infrastructure for interacting with Microsoft Office documents (`.docx`, `.xlsx`, `.pptx`). It abstracts the complexities of the OpenXML SDK into a consistent set of interfaces and data models, enabling high-level semantic queries and mutations across Word, Excel, and PowerPoint.

## System Design Overview

The architecture is built on a three-layer model:

1. **Semantic Layer**: Provides human-readable and AI-friendly views of document content (e.g., text, outlines, or issues) via methods like `ViewAsText()` and `ViewAsAnnotated()` [src/officecli/Core/Plugins/FormatHandlerProxy.cs:28-42]().
2. **Query Layer**: Implements a path-based DOM (Document Object Model) for precise addressing, retrieval (`get`/`query`), and modification (`set`/`add`/`remove`) [src/officecli/Core/Plugins/FormatHandlerProxy.cs:63-122]().
3. **Raw Layer**: Offers direct XML access and part manipulation for low-level operations that bypass semantic abstractions [src/officecli/Core/Plugins/FormatHandlerProxy.cs:150-153]().

These layers collectively support complex manipulation workflows while enabling fallback to raw XML or plugins when necessary.

### Bridging Natural Language to Code Entities

The following diagrams illustrate how natural language input maps down to concrete code entities in OfficeCLI's core.

**Document Handler Selection**

This flow shows how a file path extension is dispatched to a specific handler implementing the `IDocumentHandler` interface through the `DocumentHandlerFactory` [src/officecli/Handlers/DocumentHandlerFactory.cs:12-98]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User command: open file.docx or file.pptx"]
        B["User command: add paragraph, set cell, query slide"]
    end

    subgraph "Code Entity Space"
        DF["DocumentHandlerFactory.Open(filePath)"]
        IH["IDocumentHandler Interface"]
        WH["WordHandler (.docx)"]
        EH["ExcelHandler (.xlsx)"]
        PH["PowerPointHandler (.pptx)"]
        FHP["FormatHandlerProxy (Plugins)"]
    end

    A -->|File extension| DF
    B -->|Operation call| IH
    DF --> IH
    IH <|-- WH
    IH <|-- EH
    IH <|-- PH
    IH <|-- FHP
```

Sources: [src/officecli/Handlers/DocumentHandlerFactory.cs:12-98](), [src/officecli/Core/IDocumentHandler.cs:12-65](), [src/officecli/Core/Plugins/FormatHandlerProxy.cs:20-160]()

**Document State to Output Formatting**

This diagram traces how internal document representations flow to CLI output, optionally formatted in JSON with warnings.

```mermaid
graph LR
    subgraph "Internal Document Representation"
        DN["DocumentNode (universal DTO)"]
    end

    subgraph "Formatting and Serialization"
        OF["OutputFormatter"]
        WC["WarningContext (captures warnings)"]
        JSC["AppJsonContext (System.Text.Json serialization)"]
    end

    subgraph "CLI Output"
        JSON["JSON envelope"]
        TXT["Plain text output"]
    end

    DN --> OF
    WC --> OF
    OF --> JSC --> JSON
    OF --> TXT
```

The `OutputFormatter` leverages `System.Text.Json` with pre-generated source code via `AppJsonContext` for efficient serialization [src/officecli/Core/OutputFormatter.cs:101-135](). It also integrates runtime warnings collected during document operations via `WarningContext`, wrapping responses in a structured envelope [src/officecli/Core/OutputFormatter.cs:79-99](), [src/officecli/Core/OutputFormatter.cs:181-193]().

Sources: [src/officecli/Core/OutputFormatter.cs:79-134](), [src/officecli/Core/OutputFormatter.cs:136-193]()

---

## Shared Infrastructure Components

### IDocumentHandler Interface and Factory

At the core lies the `IDocumentHandler` interface, a formal contract implemented by each document format handler. It defines the three-layer API including `ViewAsText()`, `Get()`, `Query()`, `Set()`, `Add()`, and `Remove()`. `DocumentHandlerFactory` validates file integrity (rejecting 0-byte files and decompression bombs) and selects the appropriate handler based on extension [src/officecli/Handlers/DocumentHandlerFactory.cs:12-65]().

For in-depth details on interface methods, plugin extension via `FormatHandlerProxy`, and rendering abstractions, see [Document Handler Interface and Factory](#2.1).

Sources: [src/officecli/Core/IDocumentHandler.cs:12-65](), [src/officecli/Handlers/DocumentHandlerFactory.cs:12-156](), [src/officecli/Core/Plugins/FormatHandlerProxy.cs:20-160]()

### DocumentNode and Path System

`DocumentNode` is the canonical data model representing any document element. It provides a path string using a 1-based XPath-like syntax for stable addressing and a format dictionary for property values. 

For specifics on the universal structure, path normalization, selector parsing, and OpenXML element mapping, see [DocumentNode and Path System](#2.2).

Sources: [src/officecli/Core/OutputFormatter.cs:25-31](), [src/officecli/Core/Plugins/FormatHandlerProxy.cs:63-81]()

### Resident Mode and Batch Execution

To improve performance, OfficeCLI uses a **Resident Mode** background process (`ResidentServer`) that keeps documents in memory via named pipes, avoiding repeated open/save costs [src/officecli/ResidentServer.cs:14-75](). The **Batch Execution** system (`CommandBuilder.Batch.cs`) allows replaying multiple operations in a single cycle with lenient JSON mappings [src/officecli/CommandBuilder.Batch.cs:50-116](), [src/officecli/BatchTypes.cs:9-65]().

For operational details, IPC protocols, and `AtomicPackageWriter`, see [Resident Mode and Batch Execution](#2.3).

Sources: [src/officecli/ResidentServer.cs:14-135](), [src/officecli/CommandBuilder.Batch.cs:50-116](), [src/officecli/BatchTypes.cs:9-65]()

### Cross-Cutting Utilities and Subsystems

OfficeCLI includes a broad set of shared infrastructure components handling specialized domains:

- **Shared Utilities and Helpers**: Cross-cutting tools including `ParseHelpers`, `EmuConverter`, `GenericXmlQuery`, and `RawXmlHelper`. See [Shared Utilities and Helpers](#2.4).
- **Chart Infrastructure**: Shared chart subsystem (`ChartHelper`, `ChartExBuilder`, `ChartPresets`, `FormulaParser`). See [Chart Infrastructure](#2.5).
- **Live Preview (Watch Server)**: SSE relay and WatchNotifier IPC for live-reload browser previews. See [Live Preview: Watch Server](#2.6).
- **Formula Evaluator and Dynamic Arrays**: Built-in Excel formula evaluation engine for write-time numeric cache population. See [Formula Evaluator and Dynamic Arrays](#2.7).
- **Diagram System**: Mermaid-to-native-shapes diagram compiler (`MermaidParser`, `DiagramCompiler`). See [Diagram System](#2.8).
- **Markdown, Import, and Template Merging**: Content ingestion paths including MarkdownParser and CSV/TSV import. See [Markdown, Import, and Template Merging](#2.9).

---

## Core Subsystems Summary

| Subsystem | Responsibility | Key Files |
| :--- | :--- | :--- |
| **Document Handlers** | Format dispatch, plugin proxying, and core CRUD. | `DocumentHandlerFactory.cs`, `FormatHandlerProxy.cs` |
| **Path System** | DOM path addressing, 1-based indexing, and selectors. | `OutputFormatter.cs`, `CommandBuilder.Set.cs` |
| **Resident & Batch** | In-memory background server and multi-command batch execution. | `ResidentServer.cs`, `CommandBuilder.Batch.cs` |
| **Shared Utilities** | Unit conversion, color resolution, and raw XML manipulation. | `RawXmlHelper.cs`, `OutputFormatter.cs` |
| **Chart Infrastructure** | Chart building, presets, and SVG rendering across handlers. | `CommandBuilder.GetQuery.cs` |
| **Live Preview** | SSE relay and IPC for browser-based live-reload previews. | `ResidentServer.cs`, `CommandBuilder.cs` |
| **Formula Engine** | Excel formula evaluation and numeric cache population. | `ResidentServer.cs` |
| **Diagram System** | Mermaid-to-native-shapes diagram compilation. | `CommandBuilder.Add.cs` |
| **Ingestion & Templates** | Markdown parsing, CSV/TSV import, and template merging. | `CommandBuilder.Batch.cs` |

Please refer to the dedicated child pages for deep dives into each subsystem:

- [Document Handler Interface and Factory](#2.1)
- [DocumentNode and Path System](#2.2)
- [Resident Mode and Batch Execution](#2.3)
- [Shared Utilities and Helpers](#2.4)
- [Chart Infrastructure](#2.5)
- [Live Preview: Watch Server](#2.6)
- [Formula Evaluator and Dynamic Arrays](#2.7)
- [Diagram System](#2.8)
- [Markdown, Import, and Template Merging](#2.9)

---

Sources: [src/officecli/Handlers/DocumentHandlerFactory.cs:12-156](), [src/officecli/ResidentServer.cs:14-135](), [src/officecli/CommandBuilder.Batch.cs:50-116](), [src/officecli/Core/OutputFormatter.cs:136-193]()

---

# Page: Document Handler Interface and Factory

# Document Handler Interface and Factory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/officecli/CommandBuilder.Plugins.cs](src/officecli/CommandBuilder.Plugins.cs)
- [src/officecli/CommandBuilder.Refresh.cs](src/officecli/CommandBuilder.Refresh.cs)
- [src/officecli/Core/DocumentLimits.cs](src/officecli/Core/DocumentLimits.cs)
- [src/officecli/Core/IDocumentHandler.cs](src/officecli/Core/IDocumentHandler.cs)
- [src/officecli/Core/NativeRenderFailure.cs](src/officecli/Core/NativeRenderFailure.cs)
- [src/officecli/Core/Plugins/DumpReaderInvoker.cs](src/officecli/Core/Plugins/DumpReaderInvoker.cs)
- [src/officecli/Core/Plugins/ExporterInvoker.cs](src/officecli/Core/Plugins/ExporterInvoker.cs)
- [src/officecli/Core/Plugins/FormatHandlerProxy.cs](src/officecli/Core/Plugins/FormatHandlerProxy.cs)
- [src/officecli/Core/Plugins/FormatHandlerSession.cs](src/officecli/Core/Plugins/FormatHandlerSession.cs)
- [src/officecli/Core/Plugins/PluginManifest.cs](src/officecli/Core/Plugins/PluginManifest.cs)
- [src/officecli/Core/Plugins/PluginProcess.cs](src/officecli/Core/Plugins/PluginProcess.cs)
- [src/officecli/Core/Plugins/PluginRegistry.cs](src/officecli/Core/Plugins/PluginRegistry.cs)
- [src/officecli/Core/PowerPointPngBackend.cs](src/officecli/Core/PowerPointPngBackend.cs)
- [src/officecli/Core/Rendering/IRenderer.cs](src/officecli/Core/Rendering/IRenderer.cs)
- [src/officecli/Core/Rendering/RenderCapabilities.cs](src/officecli/Core/Rendering/RenderCapabilities.cs)
- [src/officecli/Core/Rendering/RenderOptions.cs](src/officecli/Core/Rendering/RenderOptions.cs)
- [src/officecli/Core/Rendering/RenderOutputKind.cs](src/officecli/Core/Rendering/RenderOutputKind.cs)
- [src/officecli/Core/Rendering/RenderResult.cs](src/officecli/Core/Rendering/RenderResult.cs)
- [src/officecli/Core/Rendering/RendererRegistry.cs](src/officecli/Core/Rendering/RendererRegistry.cs)
- [src/officecli/Core/WordHtmlRefresh.cs](src/officecli/Core/WordHtmlRefresh.cs)
- [src/officecli/Core/WordPdfBackend.cs](src/officecli/Core/WordPdfBackend.cs)
- [src/officecli/Core/WordTocBuilder.cs](src/officecli/Core/WordTocBuilder.cs)
- [src/officecli/Handlers/DocumentHandlerFactory.cs](src/officecli/Handlers/DocumentHandlerFactory.cs)
- [src/officecli/Handlers/Rendering/BasicRenderers.cs](src/officecli/Handlers/Rendering/BasicRenderers.cs)

</details>



The **Document Handler** system provides the core abstraction in OfficeCLI for multi-format document manipulation across Word (`.docx`), Excel (`.xlsx`), and PowerPoint (`.pptx`). It decouples consumers—such as CLI commands, resident servers, and AI agents—from format-specific OpenXML APIs through a unified interface, dynamic plugin proxies, and a modular rendering subsystem.

---

## IDocumentHandler and Three-Layer Architecture

Every document format is exposed through implementations of the `IDocumentHandler` interface [src/officecli/Core/IDocumentHandler.cs:65-127](). The interface is structured around a three-layer architecture separating semantic views, structured queries, and raw XML access.

### 1. Semantic Layer
The semantic layer exposes high-level text summaries, outlines, and structural diagnostics without exposing underlying XML schemas:
- `ViewAsText(...)`: Renders document content as plain text, supporting line bounds and (for Excel) cell ranges [src/officecli/Core/IDocumentHandler.cs:70-70]().
- `ViewAsAnnotated(...)`: Renders text interleaved with structural annotations [src/officecli/Core/IDocumentHandler.cs:71-71]().
- `ViewAsOutline()` / `ViewAsStats()`: Extract structural hierarchies and statistical summaries [src/officecli/Core/IDocumentHandler.cs:72-73]().
- `ViewAsIssues(...)`: Returns structural, formatting, or accessibility warnings as `DocumentIssue` collections [src/officecli/Core/IDocumentHandler.cs:79-79]().

### 2. Query Layer
The query layer abstracts documents into trees of `DocumentNode` objects navigable by 1-based XPath-style path expressions:
- `Get(path, depth)`: Retrieves a single document node at the specified path up to a given depth [src/officecli/Core/IDocumentHandler.cs:82-82]().
- `Query(selector)`: Evaluates path selectors to return matching node lists [src/officecli/Core/IDocumentHandler.cs:83-83]().
- `Set(path, properties)`: Updates attributes on targeted nodes and returns unapplied property names [src/officecli/Core/IDocumentHandler.cs:87-87]().
- `Add(parentPath, type, position, properties)`: Appends or inserts child elements [src/officecli/Core/IDocumentHandler.cs:88-88]().
- `Remove(path, properties)`: Deletes elements or records tracked revisions (`w:del`) [src/officecli/Core/IDocumentHandler.cs:94-94]().
- `Move(...)` / `CopyFrom(...)`: Relocates or duplicates node subtrees [src/officecli/Core/IDocumentHandler.cs:95-96]().

### 3. Raw Layer and Utilities
The raw layer provides low-level XML access and validation:
- `Raw(...)`: Extracts raw XML strings for target parts [src/officecli/Core/IDocumentHandler.cs:99-99]().
- `RawSet(...)`: Modifies part XML via XPath actions [src/officecli/Core/IDocumentHandler.cs:100-100]().
- `AddPart(...)`: Creates secondary package parts (charts, headers, footers) and returns their relationship IDs [src/officecli/Core/IDocumentHandler.cs:105-105]().
- `Validate()`: Evaluates package conformance against OpenXML schemas [src/officecli/Core/IDocumentHandler.cs:110-110]().
- `TryExtractBinary(...)`: Extracts embedded binary payloads (media, OLE objects) to disk [src/officecli/Core/IDocumentHandler.cs:121-121]().
- `Save()`: Flushes memory state back to disk in editable mode [src/officecli/Core/IDocumentHandler.cs:126-126]().

Sources: [src/officecli/Core/IDocumentHandler.cs:58-127]()

---

## DocumentHandlerFactory and Dispatch

`DocumentHandlerFactory` controls document instantiation, path validation, decompression-bomb defenses, and automatic file repair [src/officecli/Handlers/DocumentHandlerFactory.cs:12-138]().

### Pre-Open Validation and Repair Pipeline
Before dispatching to handlers, `DocumentHandlerFactory.Open` executes several validation and repair checks:
1. **Argument Guard**: Rejects empty paths with an explicit error code (`file_required`) [src/officecli/Handlers/DocumentHandlerFactory.cs:23-30]().
2. **Existence & Size Check**: Verifies that the file exists and is non-zero in length (`file_not_found`, `corrupt_file`) [src/officecli/Handlers/DocumentHandlerFactory.cs:32-52]().
3. **Decompression Bomb Guard**: Inspects native OOXML zip structures to prevent denial-of-service via inflated compression ratios [src/officecli/Handlers/DocumentHandlerFactory.cs:56-64]().
4. **Dangling Relationship Repair**: Detects and strips dangling package relationships that would otherwise crash OpenXML SDK traversal [src/officecli/Handlers/DocumentHandlerFactory.cs:82-94]().
5. **Encoding Correction**: Automatically repairs invalid XML declarations (`encoding="ascii"`) produced by tools like `python-pptx` [src/officecli/Handlers/DocumentHandlerFactory.cs:102-118]().

### Extension Dispatch
Once validated, `DocumentHandlerFactory` inspects file extensions to instantiate the correct handler or delegate to plugin proxies:
- `.docx` → `WordHandler`
- `.xlsx` → `ExcelHandler`
- `.pptx` → `PowerPointHandler`
- Unrecognized extensions → Delegates to `PluginRegistry` / `FormatHandlerProxy`

**Factory Dispatch Architecture**
```mermaid
graph TD
    "UserRequest"["IDocumentHandler Open(string filePath, bool editable)"] --> "PathCheck"["Validate File Path & Size"]
    "PathCheck" --> "BombGuard"["GuardDecompressionBomb()"]
    "BombGuard" --> "RelRepair"["StripDanglingPackageRels()"]
    "RelRepair" --> "ExtLookup"["Path.GetExtension(filePath)"]
    
    subgraph "CodeEntitySpace" ["Code Entity Space"]
        "ExtLookup" -- ".docx" --> "Word"["WordHandler"]
        "ExtLookup" -- ".xlsx" --> "Excel"["ExcelHandler"]
        "ExtLookup" -- ".pptx" --> "Pptx"["PowerPointHandler"]
        "ExtLookup" -- "Foreign Ext" --> "Plugin"["PluginRegistry.FindFor()"]
        "Plugin" --> "Proxy"["FormatHandlerProxy"]
    end

    "Word" --> "Interface"[/"IDocumentHandler"/]
    "Excel" --> "Interface"
    "Pptx" --> "Interface"
    "Proxy" --> "Interface"
```
Sources: [src/officecli/Handlers/DocumentHandlerFactory.cs:12-170]()

---

## Plugin System

OfficeCLI supports external format handlers, dump readers, and exporters through a JSON-RPC subprocess protocol over standard input/output (`plugins/plugin-protocol.md`).

### Key Components
- **`PluginManifest`**: Deserializes plugin metadata, capabilities, supported extensions, target native formats, and verb-specific timeout budgets [src/officecli/Core/Plugins/PluginManifest.cs:51-118]().
- **`PluginRegistry`**: Discovers plugin executables across environment variables, user profiles (`~/.officecli/plugins`), local directories, and the system `PATH` [src/officecli/Core/Plugins/PluginRegistry.cs:14-127]().
- **`FormatHandlerSession`**: Manages the subprocess lifecycle, asynchronous stderr heartbeat monitoring, and JSON request/response dispatch [src/officecli/Core/Plugins/FormatHandlerSession.cs:29-144]().
- **`FormatHandlerProxy`**: Wraps `FormatHandlerSession` to implement `IDocumentHandler`, translating semantic views, queries, and mutations into protocol messages [src/officecli/Core/Plugins/FormatHandlerProxy.cs:20-121]().
- **`DumpReaderInvoker` & `ExporterInvoker`**: Handle conversion pipelines for ingestion (dumping foreign formats into native batch streams) and export [src/officecli/Core/Plugins/DumpReaderInvoker.cs:24-52](), [src/officecli/Core/Plugins/ExporterInvoker.cs:15-30]().

**Plugin Delegation Flow**
```mermaid
graph LR
    "User"["CLI Invocation"] --> "Factory"["DocumentHandlerFactory"]
    "Factory" --> "Registry"["PluginRegistry.FindFor()"]
    "Registry" --> "Resolved"["ResolvedPlugin"]
    "Resolved" --> "Session"["FormatHandlerSession"]
    
    subgraph "CodeEntitySpace" ["Code Entity Space"]
        "Session" --> "Proxy"["FormatHandlerProxy"]
        "Proxy" --> "IDH"[/"IDocumentHandler"/]
    end
```
Sources: [src/officecli/Core/Plugins/FormatHandlerProxy.cs:20-121](), [src/officecli/Core/Plugins/FormatHandlerSession.cs:29-144](), [src/officecli/Core/Plugins/PluginRegistry.cs:14-127]()

---

## Rendering Abstraction

The rendering subsystem provides a pluggable mechanism to render documents into static or interactive output formats (such as HTML, SVG, or text snapshots) across handlers.

### Key Interfaces and Classes
- **`IRenderer`**: Interface defining document rendering capabilities across formats and output types.
- **`RendererRegistry`**: Central registry storing registered renderers by format, `RenderOutputKind` (Html, Svg, Text), and `RenderMode` (Static, Live).
- **`RenderCapabilities`**: Describes output constraints, pagination support, and feature tiers for each registered renderer.
- **`RenderingBootstrap`**: Registers built-in HTML/SVG/text renderers during application startup (e.g., in `WordHtmlRefresh`) [src/officecli/Core/WordHtmlRefresh.cs:39-44]().

**Rendering Dispatch Architecture**
```mermaid
graph TD
    "RenderCall"["RendererRegistry.Default.Resolve()"] --> "RegistryLookup"["Match Format, OutputKind, RenderMode"]
    
    subgraph "CodeEntitySpace" ["Code Entity Space"]
        "RegistryLookup" --> "IRenderer"["IRenderer Implementation"]
        "IRenderer" --> "Capabilities"["RenderCapabilities check"]
        "IRenderer" --> "Output"["RenderResult (HTML/SVG/Text)"]
    end
```
Sources: [src/officecli/Core/WordHtmlRefresh.cs:37-45]()

---

## Summary of Core Handlers and Proxies

| Class / Component | Role / Responsibility | Source File |
| :--- | :--- | :--- |
| `IDocumentHandler` | Unified interface for three-layer document operations | [src/officecli/Core/IDocumentHandler.cs:65-127]() |
| `DocumentHandlerFactory` | Central instantiation, validation, and repair chokepoint | [src/officecli/Handlers/DocumentHandlerFactory.cs:12-138]() |
| `FormatHandlerProxy` | `IDocumentHandler` bridge for external plugins | [src/officecli/Core/Plugins/FormatHandlerProxy.cs:20-121]() |
| `FormatHandlerSession` | Stdin/stdout JSON-RPC process manager and watchdog | [src/officecli/Core/Plugins/FormatHandlerSession.cs:29-144]() |
| `PluginRegistry` | Multi-path plugin discovery and caching | [src/officecli/Core/Plugins/PluginRegistry.cs:14-127]() |
| `RendererRegistry` | Storage and resolution of `IRenderer` implementations | [src/officecli/Core/WordHtmlRefresh.cs:39-44]() |

Sources: [src/officecli/Core/IDocumentHandler.cs:65-127](), [src/officecli/Handlers/DocumentHandlerFactory.cs:12-138](), [src/officecli/Core/Plugins/FormatHandlerProxy.cs:20-121]()

---

# Page: DocumentNode and Path System

# DocumentNode and Path System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/officecli/CommandBuilder.GetQuery.cs](src/officecli/CommandBuilder.GetQuery.cs)
- [src/officecli/Core/AttributeFilter.cs](src/officecli/Core/AttributeFilter.cs)
- [src/officecli/Core/GenericXmlQuery.cs](src/officecli/Core/GenericXmlQuery.cs)
- [src/officecli/Core/MutationSelectorGuard.cs](src/officecli/Core/MutationSelectorGuard.cs)
- [src/officecli/Core/SchemaOrder.cs](src/officecli/Core/SchemaOrder.cs)
- [src/officecli/Core/SelectorCommaSplit.cs](src/officecli/Core/SelectorCommaSplit.cs)
- [src/officecli/Core/TypedAttributeFallback.cs](src/officecli/Core/TypedAttributeFallback.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Query.RowWhere.cs](src/officecli/Handlers/Excel/ExcelHandler.Query.RowWhere.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Selector.cs](src/officecli/Handlers/Excel/ExcelHandler.Selector.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Selector.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Selector.cs)
- [src/officecli/Handlers/Word/WordHandler.Helpers.TextEffect.cs](src/officecli/Handlers/Word/WordHandler.Helpers.TextEffect.cs)
- [src/officecli/Handlers/Word/WordHandler.Selector.cs](src/officecli/Handlers/Word/WordHandler.Selector.cs)

</details>



The **DocumentNode** and **Path System** form the cornerstone of OfficeCLI's universal document interaction framework. They provide a normalized, DOM-like abstraction layer over the heterogeneous OpenXML structures of Word (.docx), Excel (.xlsx), and PowerPoint (.pptx) documents. This system enables AI agents, CLI commands, and internal libraries to query, mutate, and navigate office documents using consistent 1-based XPath-style addressing with attribute selectors and normalized path syntax.

---

## The DocumentNode Data Structure

`DocumentNode` is the canonical tree node DTO used across all document formats. Every entity in a document's object model—be it a slide, paragraph, table cell, chart, or shape—is represented as a `DocumentNode`.

| Property | Type | Description |
|---|---|---|
| `Path` | `string` | Unique XPath-style address of this node (e.g., `/slide[1]/shape[2]`). |
| `Type` | `string` | Semantic element type (e.g., "paragraph", "cell", "chart"). |
| `Text` | `string?` | The plain textual content, when applicable. |
| `Preview` | `string?` | Concise summary string for CLI display (e.g., table header names).|
| `Style` | `string?` | Named style applied (e.g., "Heading1", "Accent1"). |
| `ChildCount`| `int` | Number of immediate children in the structure. |
| `Format` | `Dictionary<string, object?>` | Key-value styling and metadata (e.g., width, bold, color). |
| `Children` | `List<DocumentNode>` | List of nested `DocumentNode` objects, populated according to query depth. |

This design facilitates uniform processing and serialization of document content during querying and mutation. The `Format` dictionary stores strongly-typed properties that render the node's appearance or define behaviors.

Sources: [src/officecli/Core/GenericXmlQuery.cs:172-180]()

---

## DOM Path Addressing

OfficeCLI uses an XPath-inspired, 1-based indexing scheme reminiscent of XML XPath but tailored to the semantics and structures of Office OpenXML documents.

### PowerPoint Paths
PowerPoint documents are modeled as hierarchical trees of slides and shapes.
- `/slide[1]` — The first slide.
- `/slide[1]/shape[2]` — The second shape on the first slide.
- `/slide[1]/table[1]/tr[1]/tc[1]` — The first cell of the first row in the first table.

The `PowerPointHandler` uses `ParseShapeSelector` to decompose these paths, identifying slide numbers and element types via regex, while handling CSS-style descendant combinators like `slide chart` [src/officecli/Handlers/Pptx/PowerPointHandler.Selector.cs:98-157]().

Sources: [src/officecli/Handlers/Pptx/PowerPointHandler.Selector.cs:98-157]()

### Excel Paths
Excel paths support both DOM-style and native Excel `Sheet!Ref` notation.
- `/Sheet1/A1` — Cell A1 on Sheet1.
- `Sheet1!A1:B5` — A range normalized to a DOM path during processing.
- `row[Salary>5000]` — A column-predicate selector that matches data rows within tables by header name.

Excel navigation uses `ParseCellSelector` to handle sheet prefixes (including quoted names) and cell coordinates [src/officecli/Handlers/Excel/ExcelHandler.Selector.cs:19-60](), alongside column-predicate row matching [src/officecli/Handlers/Excel/ExcelHandler.Query.RowWhere.cs:13-25]().

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Selector.cs:19-60](), [src/officecli/Handlers/Excel/ExcelHandler.Query.RowWhere.cs:13-25]()

### Word Paths
Word documents are linear and navigated through paragraphs and tables.
- `/body/p[1]` — First paragraph in the document body.
- `/table[1]/tr[2]/tc[1]` — Second row, first cell of the first table.

The `WordHandler` uses specialized navigation logic to resolve element indices and parent-child relationships within the linear OpenXML structure. For Word paragraphs, a stable `paraId` attribute is preferred over positional indexing to ensure paths remain valid across edits [src/officecli/Core/GenericXmlQuery.cs:78-81]().

Sources: [src/officecli/CommandBuilder.GetQuery.cs:15-16](), [src/officecli/Core/GenericXmlQuery.cs:78-81]()

---

## Selector Parsing and Attribute Filtering

The `AttributeFilter` class implements a CSS-like selector engine. It parses conditions like `[fill=#FF0000]` or `[size>=24pt]` into `Condition` records [src/officecli/Core/AttributeFilter.cs:9-143]().

### Supported Operators
- `=` (Equal), `!=` (Not Equal)
- `~=` (Contains/Regex)
- `>=`, `<=`, `>`, `<` (Numeric comparison)
- `[attr]` (Exists)

### Validation and Suggestions
If a selector is malformed (e.g., unclosed brackets), `AttributeFilter` throws a `CliException` with a `Suggestion` to help the user or AI agent correct the path [src/officecli/Core/AttributeFilter.cs:99-110](). It enforces strict validation to ensure operators are not corrupted during parsing [src/officecli/Core/AttributeFilter.cs:127-132](). Wildcards (`*`) are explicitly rejected in attribute values, guiding users to use the `~=` operator for contains-like matches [src/officecli/Core/AttributeFilter.cs:145-156](). Top-level commas and grouping are managed via `SelectorCommaSplit` [src/officecli/Core/SelectorCommaSplit.cs:13-83]().

Sources: [src/officecli/Core/AttributeFilter.cs:9-156](), [src/officecli/Core/SelectorCommaSplit.cs:13-83]()

---

## Mapping Paths to OpenXML Elements

### Scheme A: Curated Handlers
Each handler (Word, Excel, PPTX) contains specialized logic to map semantic types (like "shape" or "cell") to specific OpenXML classes. For example, `ExcelHandler` maps `row` selectors to `Row` elements and handles row/column shifting when the document structure changes [src/officecli/Handlers/Excel/ExcelHandler.Query.RowWhere.cs:13-25](). The `PowerPointHandler` also handles complex selector parsing, including stripping combinator prefixes like `table > ` to resolve the actual element type [src/officecli/Handlers/Pptx/PowerPointHandler.Selector.cs:138-145]().

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Query.RowWhere.cs:13-25](), [src/officecli/Handlers/Pptx/PowerPointHandler.Selector.cs:138-145]()

### Scheme B: Generic XML Fallback
If an element type is not recognized by the curated handler, `GenericXmlQuery` acts as a fallback. It traverses the OpenXML tree using XML local names and attributes, allowing for "raw" access to the underlying XML structure [src/officecli/Core/GenericXmlQuery.cs:10-49](). This fallback also includes logic for stable-id path segments for Word paragraphs, preferring `p[@paraId=X]` over positional indexes [src/officecli/Core/GenericXmlQuery.cs:78-81]().

Sources: [src/officecli/Core/GenericXmlQuery.cs:10-81]()

### Schema-Correct Insertion
When mutating documents (e.g., via `set` or `add`), OfficeCLI ensures that new elements are placed in the correct order defined by the OOXML XSD [src/officecli/Core/SchemaOrder.cs:10-44](). The `SchemaOrder` utility determines the authoritative sequence to prevent document corruption [src/officecli/Core/SchemaOrder.cs:45-136](). Additionally, `TypedAttributeFallback` provides a generic mechanism for setting attributes on child elements using dotted-key notation (e.g., `ind.firstLine=240`), validating against the OpenXML SDK to ensure schema correctness [src/officecli/Core/TypedAttributeFallback.cs:41-147]().

Sources: [src/officecli/Core/SchemaOrder.cs:10-136](), [src/officecli/Core/TypedAttributeFallback.cs:41-147]()

---

## Mutation Safety: The Selector Guard

To prevent catastrophic accidental edits (e.g., `remove cell` deleting every cell in a workbook), the `MutationSelectorGuard` enforces that all `set`, `remove`, and `move` commands use **scoped** paths (`/`-scoped or Excel `Sheet!Ref` notation), leaving bare type selectors exclusively to read-only `query` operations [src/officecli/Core/MutationSelectorGuard.cs:9-58]().

Sources: [src/officecli/Core/MutationSelectorGuard.cs:9-58]()

---

# Diagrams

## Diagram 1: Selector Parsing and Filtering Flow

This diagram bridges Natural Language Space to Code Entity Space by showing how a raw string selector is processed by the core system into a filtered set of `DocumentNode` objects.

```mermaid
graph TD
  subgraph "Natural Language Space"
    Input[""shape[fill=#FF0000][text~=Report]""]
  end

  subgraph "Code Entity Space"
    Parser["AttributeFilter.Parse(selector)"]
    Conds["List<Condition>"]
    Handler["IDocumentHandler.Get(path)"]
    AttrMatch["AttributeFilter.Matches(node, conditions)"]
    Result["DocumentNode"]
  end

  Input --> Parser
  Parser --> Conds
  Handler --> AttrMatch
  Conds --> AttrMatch
  AttrMatch --> Result
```
Sources: [src/officecli/Core/AttributeFilter.cs:99-143](), [src/officecli/CommandBuilder.GetQuery.cs:57-58]()

## Diagram 2: Excel Path Resolution and Normalization

This diagram maps the natural Excel cell addressing to the internal `ExcelHandler` execution entities.

```mermaid
graph LR
  subgraph "Natural Language Space"
    ExcelRef[""Sheet1!A1""]
  end

  subgraph "Code Entity Space"
    Selector["ExcelHandler.ParseCellSelector()"]
    BangIdx["SelectorCommaSplit.TopLevelIndexOf(selector, '!')"]
    WS["ExcelHandler.GetWorksheets()"]
    RowMatch["ExcelHandler.QueryRowsByColumnPredicate()"]
  end

  ExcelRef --> Selector
  Selector --> BangIdx
  BangIdx --> WS
  WS --> RowMatch
```
Sources: [src/officecli/Handlers/Excel/ExcelHandler.Selector.cs:19-60](), [src/officecli/Handlers/Excel/ExcelHandler.Query.RowWhere.cs:60-88](), [src/officecli/Core/SelectorCommaSplit.cs:31-52]()

## Diagram 3: DocumentNode Creation and Path Generation

This diagram illustrates the process of creating a `DocumentNode` from an `OpenXmlElement` and generating its canonical path, highlighting the conditional branching for Word paragraphs.

```mermaid
graph TD
    OpenXmlElement[("OpenXmlElement")]
    PathSegmentGeneration{{"Path Segment Generation"}}
    WordParagraphCheck{{"Is Wordprocessing.Paragraph with ParagraphId?"}}
    StableIdPath["/parent/p[@paraId=X]"]
    PositionalPath["/parent/element[N]"]
    ElementToNode["GenericXmlQuery.ElementToNode(element, path, depth)"]
    DocumentNode[("DocumentNode")]

    OpenXmlElement --> PathSegmentGeneration
    PathSegmentGeneration --> WordParagraphCheck
    WordParagraphCheck -- "Yes" --> StableIdPath
    WordParagraphCheck -- "No" --> PositionalPath
    StableIdPath --> ElementToNode
    PositionalPath --> ElementToNode
    ElementToNode --> DocumentNode
```
Sources: [src/officecli/Core/GenericXmlQuery.cs:51-88](), [src/officecli/Core/GenericXmlQuery.cs:172-180]()

---

## Summary of Core Path Utilities

| Class | Purpose | Key Method |
|---|---|---|
| `AttributeFilter` | Parses and evaluates `[key=val]` filters. | `Parse()`, `Matches()` [src/officecli/Core/AttributeFilter.cs:99-143]() |
| `SelectorCommaSplit` | Handles union selectors (e.g., `p, table`) correctly regarding nested brackets. | `SplitTopLevelCommas()` [src/officecli/Core/SelectorCommaSplit.cs:54-82]() |
| `GenericXmlQuery` | Fallback engine for unrecognized XML elements and path generation. | `Query()`, `ElementToNode()` [src/officecli/Core/GenericXmlQuery.cs:24-49](), [src/officecli/Core/GenericXmlQuery.cs:172-180]() |
| `MutationSelectorGuard` | Prevents unscoped global mutations. | `EnsureScoped()` [src/officecli/Core/MutationSelectorGuard.cs:37-58]() |
| `SchemaOrder` | Ensures XML elements are inserted in XSD-compliant order. | `Place()` [src/officecli/Core/SchemaOrder.cs:129-136]() |
| `MsysPathHint` | Restores paths that may have been mangled by MSYS/Git Bash path conversion. | `Restore()` [src/officecli/CommandBuilder.GetQuery.cs:31]() |
| `TypedAttributeFallback` | Sets attributes on child elements using dotted-key notation with schema validation. | `TrySet()` [src/officecli/Core/TypedAttributeFallback.cs:84-147]() |

Sources:
- [src/officecli/Core/AttributeFilter.cs:14-16]()
- [src/officecli/Core/SelectorCommaSplit.cs:13-83]()
- [src/officecli/Core/GenericXmlQuery.cs:1-49]()
- [src/officecli/Core/MutationSelectorGuard.cs:9-58]()
- [src/officecli/Core/SchemaOrder.cs:45-136]()
- [src/officecli/CommandBuilder.GetQuery.cs:31]()
- [src/officecli/Core/TypedAttributeFallback.cs:41-147]()

---

# Page: Resident Mode and Batch Execution

# Resident Mode and Batch Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/officecli/BatchTypes.cs](src/officecli/BatchTypes.cs)
- [src/officecli/CommandBuilder.Add.cs](src/officecli/CommandBuilder.Add.cs)
- [src/officecli/CommandBuilder.Batch.cs](src/officecli/CommandBuilder.Batch.cs)
- [src/officecli/CommandBuilder.Dump.cs](src/officecli/CommandBuilder.Dump.cs)
- [src/officecli/CommandBuilder.Save.cs](src/officecli/CommandBuilder.Save.cs)
- [src/officecli/CommandBuilder.Set.cs](src/officecli/CommandBuilder.Set.cs)
- [src/officecli/CommandBuilder.cs](src/officecli/CommandBuilder.cs)
- [src/officecli/Core/AtomicPackageWriter.cs](src/officecli/Core/AtomicPackageWriter.cs)
- [src/officecli/Core/BatchCompat.cs](src/officecli/Core/BatchCompat.cs)
- [src/officecli/Core/BatchExecutor.cs](src/officecli/Core/BatchExecutor.cs)
- [src/officecli/Core/OutputFormatter.cs](src/officecli/Core/OutputFormatter.cs)
- [src/officecli/Core/ResidentFlushPolicy.cs](src/officecli/Core/ResidentFlushPolicy.cs)
- [src/officecli/McpServer.cs](src/officecli/McpServer.cs)
- [src/officecli/ResidentServer.cs](src/officecli/ResidentServer.cs)

</details>



This section details the mechanisms OfficeCLI uses to optimize performance and reduce I/O overhead when executing multiple operations on a single document. It covers **Resident Mode**—a background server that maintains document state in memory across commands via named pipes with adaptive autosaving—and **Batch Execution**, which processes multiple operations in a single open/save cycle with robust compatibility shims and crash-atomic persistence.

---

## 1. Resident Mode Architecture and Lifecycle

Resident Mode bypasses the overhead of repeated file open and close cycles by running a background server process (`ResidentServer`) that holds an active `IDocumentHandler` instance in memory [src/officecli/ResidentServer.cs:14-16](). Clients communicate with the server via Named Pipes managed by `ResidentClient` [src/officecli/ResidentClient.cs:10-11]().

### 1.1 Named Pipe Management and IPC

The server identifies documents by their absolute file path, computing a deterministic pipe name from a SHA256 hash of the normalized path [src/officecli/ResidentServer.cs:137-148](). Two distinct named pipes are used per session:
1. **Main Pipe** (`officecli-<hash>`): Accepts serialized command requests handled sequentially under a `SemaphoreSlim` lock (`_commandLock`) [src/officecli/ResidentServer.cs:54-55]().
2. **Ping Pipe** (`officecli-<hash>-ping`): Handles lightweight pings (`__ping__`) [src/officecli/ResidentClient.cs:25](), timeout adjustments (`__set-idle-timeout__`) [src/officecli/ResidentClient.cs:134](), and graceful shutdowns (`__close__`) [src/officecli/ResidentClient.cs:160]() out-of-band from the main command queue.

Sources: [src/officecli/ResidentServer.cs:14-16](), [src/officecli/ResidentServer.cs:54-55](), [src/officecli/ResidentServer.cs:137-148](), [src/officecli/ResidentClient.cs:10-11](), [src/officecli/ResidentClient.cs:25](), [src/officecli/ResidentClient.cs:134](), [src/officecli/ResidentClient.cs:160]()

### 1.2 Concurrency, Dirty Tracking, and Adaptive Autosave

Commands are processed under strict mutual exclusion to ensure DOM consistency:
- **`_commandLock`**: A `SemaphoreSlim(1, 1)` serializes requests entering `ResidentServer` [src/officecli/ResidentServer.cs:54-55]().
- **`_dirty` Flag**: Latched to `true` when mutations occur (via `PromoteToEditable`), indicating un-flushed in-memory modifications [src/officecli/ResidentServer.cs:23-28]().
- **Flush Policies**: Controlled by `OFFICECLI_RESIDENT_FLUSH` (or legacy `OFFICECLI_RESIDENT_IDLE_SAVE_SECONDS`), supporting four modes: `each` (flush before every mutation returns), `auto` (idle-debounced, adaptive interval: $\text{clamp}(4 \times \text{EMA}(\text{save duration}), 2\text{s}, 10\text{s})$), fixed seconds, and `off` [src/officecli/ResidentServer.cs:114-130]().
- **Idle Watchdog**: Defaults to a 12-minute timeout [src/officecli/ResidentServer.cs:93](), which can be dynamically upgraded via `__set-idle-timeout__` from `open` commands [src/officecli/CommandBuilder.cs:46-50](). When elapsed, the server flushes changes and disposes the handler.

```mermaid
sequenceDiagram
    participant CLI as "CommandBuilder.cs"
    participant RC as "ResidentClient.cs"
    participant RS as "ResidentServer.cs"
    participant DH as "IDocumentHandler"
    participant APW as "AtomicPackageWriter.cs"

    CLI->>RC: "TrySend(filePath, request)"
    RC->>RS: Named Pipe: "ResidentRequest"
    RS->>RS: Acquire "_commandLock" (SemaphoreSlim)
    RS->>DH: Execute mutation / query
    DH-->>RS: Execution Result & WarningContext
    RS->>RC: "ResidentResponse" (JSON + ExitCode)
    
    Note over RS: Background Watchdogs
    RS->>RS: "RunAutosaveWatchdogAsync()" [Adaptive 2-10s]
    alt "_dirty == true"
        RS->>APW: "Flush(package, path, ...)"
        APW->>FS: Crash-atomic File.Replace
    end
```
Sources: [src/officecli/ResidentServer.cs:23-130](), [src/officecli/ResidentClient.cs:10-171](), [src/officecli/CommandBuilder.cs:46-50](), [src/officecli/Core/AtomicPackageWriter.cs:18-82]()

---

## 2. Crash-Atomic Persistence: `AtomicPackageWriter`

To prevent data loss or truncated documents caused by process termination or crashes during a write operation, `AtomicPackageWriter` handles persistence for background flushes [src/officecli/Core/AtomicPackageWriter.cs:7-17]().

### 2.1 Implementation Flow

1. **Sibling Temp File Creation**: Serializes the in-memory package `MemoryStream` to a unique sibling temporary file (`.<filename>.savetmp-<guid>`) in the target directory [src/officecli/Core/AtomicPackageWriter.cs:31-37]().
2. **Buffer Flush**: Flushes the file stream buffer to ensure OS-level commit [src/officecli/Core/AtomicPackageWriter.cs:41-52]().
3. **Optional Post-Processing**: Invokes any registered in-place zip modifications against the temporary file [src/officecli/Core/AtomicPackageWriter.cs:53]().
4. **Lock Release and Atomic Swap**: Temporarily releases the file lock, then executes `File.Replace` (or `File.Move` if the target was unlinked externally) to atomically substitute the temp file for the destination [src/officecli/Core/AtomicPackageWriter.cs:54-67]().

```mermaid
graph TD
    MemoryStream["MemoryStream package"] -->|CopyTo| TempFile["FileStream .target.savetmp-<guid>"]
    TempFile -->|Flush| OSBuffer["OS Storage Buffer"]
    OSBuffer -->|PostProcessTemp| PostProc["Optional Zip Post-Processing"]
    PostProc -->|Release Lock & Atomic Replace| FileReplace["File.Replace(tmp, path, null)"]
    FileReplace -->|Fallback if missing| FileMove["File.Move(tmp, path)"]
```
Sources: [src/officecli/Core/AtomicPackageWriter.cs:18-82]()

---

## 3. Batch Execution Engine

Batch execution processes a JSON array of operations in a single open/save cycle, dramatically reducing overhead for AI agents generating or modifying complex documents [src/officecli/CommandBuilder.Batch.cs:19-25]().

### 3.1 Data Models and Converters (`BatchTypes.cs`)

Inputs are parsed into `BatchItem` objects via custom JSON converters [src/officecli/BatchTypes.cs:67-113]():
- **`BatchItemConverter`**: Maps command names, targets (`path`, `parent`), properties, and metadata [src/officecli/BatchTypes.cs:71-111]().
- **`LenientStringDictionaryConverter`**: Parses the `props` field accepting both JSON objects (`{"bold": "true"}`) and legacy array forms (`["bold=true"]`), aligning with single-command CLI parameters [src/officecli/BatchTypes.cs:9-64]().

### 3.2 Compatibility and Replay Shims (`BatchCompat.cs`)

`BatchCompat` handles schema evolution and ID collisions during batch replay:
- **Newline Semantics v2**: Dumps starting with `{"command":"meta","dumpVersion":1}` trigger a backward-compatibility shim translating legacy docx soft breaks (`\n`) into `\v`, while v2 preserves `\n` for paragraph bounds and `\v` for soft breaks [src/officecli/Core/BatchCompat.cs:7-67]().
- **Numbering ID Remapping (`RemapNumberingIds`)**: Resolves conflicts when replaying numbering definitions (`w:abstractNum`, `w:num`) into a target document that already contains matching IDs [src/officecli/Core/BatchCompat.cs:76-146](). It walks the batch, detects collisions against existing and previously defined IDs, assigns fresh sequential IDs, and rewrites all subsequent references in the batch [src/officecli/Core/BatchCompat.cs:78-84]().

Sources: [src/officecli/BatchTypes.cs:7-131](), [src/officecli/Core/BatchCompat.cs:25-146]()

### 3.3 Execution Pipeline (`ApplyBatchItems`)

The shared execution entry point `ApplyBatchItems` iterates through the batch items, applying them against an open `IDocumentHandler` instance [src/officecli/CommandBuilder.Batch.cs:62-116]().

```mermaid
graph TD
    subgraph "Natural Language Space / AI Agent"
    CLI_Input["officecli batch doc.docx --commands '[...]'"]
    MCP_Call["tools/call batch"]
    end

    subgraph "Code Entity Space: CommandBuilder.Batch.cs"
    BatchItems["List<BatchItem> items"]
    Compat["BatchCompat.PrepareForReplay()"]
    Remap["BatchCompat.RemapNumberingIds()"]
    ApplyLoop["ApplyBatchItems(handler, items, ...)"]
    ExecuteItem["ExecuteBatchItem(handler, item)"]
    end

    subgraph "Core Handlers & Storage"
    WordHandler["WordHandler / IDocumentHandler"]
    WarningCtx["WarningContext.Begin() / End()"]
    Disk["AtomicPackageWriter / Disk"]
    end

    CLI_Input --> BatchItems
    MCP_Call --> BatchItems
    BatchItems --> Compat
    Compat --> Remap
    Remap --> ApplyLoop
    ApplyLoop -->|Iterate items| WarningCtx
    WarningCtx --> ExecuteItem
    ExecuteItem --> WordHandler
    WordHandler --> Disk
```
Sources: [src/officecli/CommandBuilder.Batch.cs:62-116](), [src/officecli/Core/BatchCompat.cs:41-87]()

---

## Summary

Resident Mode and Batch Execution provide high-throughput interfaces for programmatic and AI-driven document manipulation. **Resident Server** maintains state across calls via named pipes and adaptive autosaving, protected by crash-atomic file operations (`AtomicPackageWriter`). **Batch Execution** unifies multi-command script execution across CLI, MCP, and Resident transports, backed by robust parsing (`BatchTypes.cs`) and compatibility shims (`BatchCompat.cs`).

Sources:
- `src/officecli/CommandBuilder.cs:27-115`
- `src/officecli/ResidentServer.cs:14-130`
- `src/officecli/ResidentClient.cs:10-200`
- `src/officecli/BatchTypes.cs:7-131`
- `src/officecli/Core/BatchCompat.cs:25-146`
- `src/officecli/CommandBuilder.Batch.cs:62-116`
- `src/officecli/Core/AtomicPackageWriter.cs:18-82`

---

# Page: Shared Utilities and Helpers

# Shared Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [schemas/help/_shared/table.docx-pptx.json](schemas/help/_shared/table.docx-pptx.json)
- [src/officecli/Core/ColorMath.cs](src/officecli/Core/ColorMath.cs)
- [src/officecli/Core/DelimitedText.cs](src/officecli/Core/DelimitedText.cs)
- [src/officecli/Core/FileSource.cs](src/officecli/Core/FileSource.cs)
- [src/officecli/Core/GenericXmlQuery.cs](src/officecli/Core/GenericXmlQuery.cs)
- [src/officecli/Core/HtmlPreviewHelper.cs](src/officecli/Core/HtmlPreviewHelper.cs)
- [src/officecli/Core/HyperlinkUriValidator.cs](src/officecli/Core/HyperlinkUriValidator.cs)
- [src/officecli/Core/ImageSource.cs](src/officecli/Core/ImageSource.cs)
- [src/officecli/Core/LocaleFontRegistry.cs](src/officecli/Core/LocaleFontRegistry.cs)
- [src/officecli/Core/OfficeCliMetadata.cs](src/officecli/Core/OfficeCliMetadata.cs)
- [src/officecli/Core/SchemaOrder.cs](src/officecli/Core/SchemaOrder.cs)
- [src/officecli/Core/SpacingConverter.cs](src/officecli/Core/SpacingConverter.cs)
- [src/officecli/Core/SsrfGuard.cs](src/officecli/Core/SsrfGuard.cs)
- [src/officecli/Core/ThemeColorResolver.cs](src/officecli/Core/ThemeColorResolver.cs)
- [src/officecli/Core/TrackingPropertyDictionary.cs](src/officecli/Core/TrackingPropertyDictionary.cs)
- [src/officecli/Core/TypedAttributeFallback.cs](src/officecli/Core/TypedAttributeFallback.cs)
- [src/officecli/Handlers/Word/WordHandler.Helpers.TextEffect.cs](src/officecli/Handlers/Word/WordHandler.Helpers.TextEffect.cs)

</details>



This page details the cross-cutting utility classes and helper engines that provide unified parsing, unit conversion, XML querying, schema validation, resource resolution, and safety guards used across the OfficeCLI codebase. These utilities serve foundational roles for PowerPoint, Excel, and Word handlers, ensuring consistent handling of units, colors, spacing, XML structure, security boundaries, and style semantics irrespective of document format.

---

## 2.4.1 Unit, Spacing, and Property Parsing

Several static utility classes convert user-facing string inputs such as `2.54cm`, `12pt`, `#FF0000`, or boolean flags into the strongly typed values required by OpenXML SDK objects.

### EmuConverter

`EmuConverter` manages conversion of coordinate units to and from EMUs (English Metric Units), the internal DrawingML standard where $1\text{ inch} = 914,400\text{ EMUs}$.

- **Supported units:** `cm`, `in`, `pt`, `px`, and raw EMU integers.
- **Conversions:** Parsing string forms into EMU integers and formatting integers back to human-readable strings for `DocumentNode` output.
- **Special cases:** Bare numbers without units are treated as point values to match layout expectations.

```mermaid
flowchart LR
    UserInput["UserInputString[\"2.54cm\"]"] --> ParseEmu["EmuConverter.ParseEmu(string)"]
    ParseEmu --> EmuInt["EmuInteger[\"914400\"]"]
    EmuInt --> FormatEmu["EmuConverter.FormatEmu(int)"]
    FormatEmu --> OutputNode["FormattedString[\"2.54cm\"]"]
```

Sources: `[src/officecli/Core/EmuConverter.cs:17-101]()`

### SpacingConverter

`SpacingConverter` provides a unified spacing parser and formatter for Word and PowerPoint paragraph layouts, accepting flexible unit-qualified strings (`12pt`, `0.5cm`, `0.5in`) and returning unified unit-suffixed output strings `[src/officecli/Core/SpacingConverter.cs:9-30]`.

- **Word Spacing (`spaceBefore`/`spaceAfter`):** Parses lengths into Word twips (`uint`), validating non-negative constraints `[src/officecli/Core/SpacingConverter.cs:45-51]`. Signed variants (`ParseWordSpacingSigned`) handle negative indents permitted by `ST_SignedTwipsMeasure` schemas `[src/officecli/Core/SpacingConverter.cs:64-68]`.
- **PowerPoint Spacing:** Converts lengths into hundredths-of-a-point integer values (`CT_TextSpacing`), enforcing overflow guards `[src/officecli/Core/SpacingConverter.cs:87-101]`.
- **Line Spacing:** Handles multipliers (`1.5x`, `150%`) and fixed point or centimeter sizes for Word and PowerPoint engines `[src/officecli/Core/SpacingConverter.cs:18-28]`.

Sources: `[src/officecli/Core/SpacingConverter.cs:30-152]()`

### ParseHelpers and DrawingColorBuilder

`ParseHelpers` offers normalization for flexible user inputs including boolean flags, font sizes, and color names. `DrawingColorBuilder` constructs DrawingML (`a:`) color elements (`a:srgbClr`, `a:schemeClr`, `a:sysClr`) and parses complex color transform suffixes like `accent1+lumMod50+lumOff20` `[src/officecli/Core/DrawingColorBuilder.cs:15-115]()`.

Sources: `[src/officecli/Core/ParseHelpers.cs:14-158]()`, `[src/officecli/Core/DrawingColorBuilder.cs:1-150]()`

### TypedAttributeFallback

`TypedAttributeFallback` provides a generic dotted-key mechanism for setting OOXML attributes on child elements of a known parent container (e.g., `ind.firstLine=240` resolving to `<w:ind w:firstLine="240"/>`) `[src/officecli/Core/TypedAttributeFallback.cs:9-68]`. It validates attribute-element pairs against the OpenXML SDK by round-tripping through temporary XML fragments, rejecting unrecognized inputs to prevent schema corruption `[src/officecli/Core/TypedAttributeFallback.cs:26-31]`.

Sources: `[src/officecli/Core/TypedAttributeFallback.cs:41-147]()`

---

## 2.4.2 XML Query, Manipulation, and Schema Ordering

### GenericXmlQuery

The fallback engine for traversing the OpenXML element tree when semantic handler logic is unavailable.

- **Namespace Handling:** Automatically maps prefixes like `a:`, `p:`, `w:`, `m:` to standard URIs `[src/officecli/Core/GenericXmlQuery.cs:39-43]()`.
- **Attribute Extraction:** Reads direct XML attributes and child `val` attributes into `DocumentNode` dictionaries `[src/officecli/Core/GenericXmlQuery.cs:139-164]()`.
- **Recursion Guard:** Enforces `DocumentLimits.EnsureDepth` to prevent stack overflows on pathologically deep XML `[src/officecli/Core/GenericXmlQuery.cs:56-59]()`.

Sources: `[src/officecli/Core/GenericXmlQuery.cs:14-165]()`

### RawXmlHelper

Provides a direct bridge between raw XML mutation commands and the OpenXML package, executing actions such as `append`, `prepend`, `insertbefore`, `insertafter`, `replace`, `remove`, and `setattr` while propagating namespace declarations and handling `mc:Ignorable` compatibility blocks `[src/officecli/Core/RawXmlHelper.cs:27-144]()`.

Sources: `[src/officecli/Core/RawXmlHelper.cs:27-144]()`

### SchemaOrder

`SchemaOrder` ensures SDK-authoritative schema-order placement for children added via generic reflection fallbacks or hand-rolled inserters `[src/officecli/Core/SchemaOrder.cs:11-34]`. Because strict OOXML schema validation rejects out-of-order sibling elements, `SchemaOrder` inspects the SDK's compiled particle comparator (`CompiledParticle.Compare`) via reflection to position newly added elements correctly without disrupting existing foreign or unknown elements `[src/officecli/Core/SchemaOrder.cs:29-52]`.

Sources: `[src/officecli/Core/SchemaOrder.cs:45-136]()`

---

## 2.4.3 Resource Resolution and Safety Guards

### ImageSource and FileSource

`ImageSource` and `FileSource` resolve media, models, spreadsheets, and raster assets from local paths, Data URIs, or HTTP(S) URLs into seekable streams and content types `[src/officecli/Core/ImageSource.cs:20-43]()`, `[src/officecli/Core/FileSource.cs:17-36]()`.

- **Magic-Byte Sniffing:** `ImageSource` validates raster file headers (PNG, JPEG, GIF, BMP, TIFF) to ensure declared extensions match underlying binary payloads `[src/officecli/Core/FileSource.cs:78-95]()`.
- **Bounded Streams:** Enforces size constraints and safety limits across all remote streams `[src/officecli/Core/FileSource.cs:107-113]()`.

```mermaid
flowchart TD
    SourceInput["SourceInputString[\"https://...\" or \"file.png\"]"] --> CheckType["ImageSource.Resolve()"]
    CheckType -->|LocalPath| Sniff["FileSource.ResolveFile()"]
    CheckType -->|RemoteURL| SSRF["SsrfGuard.CreateGuardedHandler()"]
    SSRF --> ReadBound["SsrfGuard.ReadBounded()"]
    Sniff --> StreamOutput["SeekableMemoryStream[\"Stream & ContentType\"]"]
    ReadBound --> StreamOutput
```

Sources: `[src/officecli/Core/ImageSource.cs:20-168]()`, `[src/officecli/Core/FileSource.cs:17-126]()`

### SsrfGuard

`SsrfGuard` provides shared Server-Side Request Forgery protection for every HTTP/HTTPS fetch operation across `ImageSource` and `FileSource` `[src/officecli/Core/SsrfGuard.cs:11-23]`. It validates resolved IP addresses at connect time across redirect hops, blocking loopback, private networks (`RFC1918`), link-local metadata endpoints (`169.254.0.0/16`), unique-local IPv6 ranges, and enforces a strict 100MB remote payload ceiling (`MaxRemoteBytes`) `[src/officecli/Core/SsrfGuard.cs:36-112]`.

Sources: `[src/officecli/Core/SsrfGuard.cs:23-141]()`

### HyperlinkUriValidator

`HyperlinkUriValidator` acts as a cross-handler allowlist for user-supplied hyperlink URI schemes, preventing malicious injections (`javascript:`, `vbscript:`, data exfiltration vectors) while allowing benign external and internal routing schemes (`http`, `https`, `mailto`, `ftp`, `file`, `about`, `ppaction`) `[src/officecli/Core/HyperlinkUriValidator.cs:7-57]`.

Sources: `[src/officecli/Core/HyperlinkUriValidator.cs:23-89]()`

---

## 2.4.4 Document Configuration, Internationalization, and State Tracking

### LocaleFontRegistry

`LocaleFontRegistry` maps document locale tags (e.g., `zh-CN`, `ar-SA`, `ja`) to default font triples (Latin, EastAsian, ComplexScript) and determines reading direction (`IsRightToLeft`) to configure newly initialized blank documents correctly `[src/officecli/Core/LocaleFontRegistry.cs:6-146]()`.

Sources: `[src/officecli/Core/LocaleFontRegistry.cs:20-210]()`

### TrackingPropertyDictionary

`TrackingPropertyDictionary` wraps property dictionaries to record which keys handlers actually access during execution (`TryGetValue`, `ContainsKey`, indexers), enabling precise detection of unsupported property warnings without relying on brittle pre-flight schema checks `[src/officecli/Core/TrackingPropertyDictionary.cs:4-38]()`.

Sources: `[src/officecli/Core/TrackingPropertyDictionary.cs:45-163]()`

### HtmlPreviewHelper

`HtmlPreviewHelper` provides shared HTML entity encoding and data-URI conversion routines (including fallback SVG placeholders for non-renderable metafiles like WMF/EMF/TIFF) used by PowerPoint, Word, and Excel preview pipelines `[src/officecli/Core/HtmlPreviewHelper.cs:10-101]()`.

Sources: `[src/officecli/Core/HtmlPreviewHelper.cs:12-102]()`

---

## 2.4.5 Specialized Handlers and Formula Maintenance

### FormulaRefShifter

Maintains spreadsheet formula integrity during structural modifications by rewriting formula text when rows or columns are inserted or deleted, converting invalid references into `#REF!` errors while skipping string literals and structured table tokens `[src/officecli/Core/FormulaRefShifter.cs:20-139]()`.

Sources: `[src/officecli/Core/FormulaRefShifter.cs:43-165]()`

---

## Summary: Natural Language Space to Code Entity Mapping

### User Input to Unit/Color Parser Mapping

```mermaid
graph TD
    UserString["UserStringInput[\"2.54cm\" / \"skyblue\" / \"true\" / \"12pt\"]"] --> EmuConv["EmuConverter.ParseEmu()"]
    UserString --> ColorRes["ParseHelpers.TryResolveColorInput()"]
    UserString --> BoolSafe["ParseHelpers.IsTruthySafe()"]
    UserString --> FontParse["ParseHelpers.ParseFontSize()"]

    EmuConv --> ResEmu["EmuInteger[\"914400\"]"]
    ColorRes --> ResColor["HexColorString[\"F0F8FF\"]"]
    BoolSafe --> ResBool["Boolean[\"true\"]"]
    FontParse --> ResFont["PointSize[\"12\"]"]

    subgraph Core_Namespace
    EmuConv
    ColorRes
    BoolSafe
    FontParse
    end
```

### Resource Security and Safety Flow

```mermaid
flowchart TD
    RemoteURL["RemoteUrlString[\"https://example.com/model.glb\"]"] --> GuardCreate["SsrfGuard.CreateGuardedHandler()"]
    GuardCreate --> ResolveIP["Dns.GetHostAddressesAsync()"]
    ResolveIP --> CheckPublic["SsrfGuard.IsPublicAddress()"]
    CheckPublic -->|Valid| ReadStream["SsrfGuard.ReadBounded()"]
    ReadStream --> SizeCheck["MaxRemoteBytesCheck[\"<= 100MB\"]"]
    SizeCheck --> StreamResult["SeekableMemoryStream"]

    subgraph Security_Infrastructure
    GuardCreate
    CheckPublic
    ReadStream
    end
```

Sources: `[src/officecli/Core/ImageSource.cs:27-43]()`, `[src/officecli/Core/SsrfGuard.cs:23-141]()`

---

# Page: Chart Infrastructure

# Chart Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/excel/charts/charts-boxwhisker.xlsx](examples/excel/charts/charts-boxwhisker.xlsx)
- [examples/excel/charts/charts-extended.xlsx](examples/excel/charts/charts-extended.xlsx)
- [examples/excel/charts/charts-histogram.xlsx](examples/excel/charts/charts-histogram.xlsx)
- [examples/ppt/charts/charts-scatter.md](examples/ppt/charts/charts-scatter.md)
- [examples/ppt/video.md](examples/ppt/video.md)
- [examples/word/formulas.docx](examples/word/formulas.docx)
- [examples/word/formulas.md](examples/word/formulas.md)
- [examples/word/formulas.py](examples/word/formulas.py)
- [examples/word/formulas.sh](examples/word/formulas.sh)
- [src/officecli/CommandBuilder.Check.cs](src/officecli/CommandBuilder.Check.cs)
- [src/officecli/CommandBuilder.Raw.cs](src/officecli/CommandBuilder.Raw.cs)
- [src/officecli/Core/Chart/ChartExBuilder.Setter.cs](src/officecli/Core/Chart/ChartExBuilder.Setter.cs)
- [src/officecli/Core/Chart/ChartExBuilder.cs](src/officecli/Core/Chart/ChartExBuilder.cs)
- [src/officecli/Core/Chart/ChartExResources.cs](src/officecli/Core/Chart/ChartExResources.cs)
- [src/officecli/Core/Chart/ChartExStyleBuilder.cs](src/officecli/Core/Chart/ChartExStyleBuilder.cs)
- [src/officecli/Core/Chart/ChartHelper.Axis.cs](src/officecli/Core/Chart/ChartHelper.Axis.cs)
- [src/officecli/Core/Chart/ChartHelper.Builder.cs](src/officecli/Core/Chart/ChartHelper.Builder.cs)
- [src/officecli/Core/Chart/ChartHelper.Reader.cs](src/officecli/Core/Chart/ChartHelper.Reader.cs)
- [src/officecli/Core/Chart/ChartHelper.Setter.cs](src/officecli/Core/Chart/ChartHelper.Setter.cs)
- [src/officecli/Core/Chart/ChartHelper.SetterHelpers.cs](src/officecli/Core/Chart/ChartHelper.SetterHelpers.cs)
- [src/officecli/Core/Chart/ChartHelper.cs](src/officecli/Core/Chart/ChartHelper.cs)
- [src/officecli/Core/Chart/ChartPresets.cs](src/officecli/Core/Chart/ChartPresets.cs)
- [src/officecli/Core/Chart/ChartSvgRenderer.CxExtract.cs](src/officecli/Core/Chart/ChartSvgRenderer.CxExtract.cs)
- [src/officecli/Core/Chart/ChartSvgRenderer.cs](src/officecli/Core/Chart/ChartSvgRenderer.cs)
- [src/officecli/Core/DrawingColorBuilder.cs](src/officecli/Core/DrawingColorBuilder.cs)
- [src/officecli/Core/Formula/FormulaParser.cs](src/officecli/Core/Formula/FormulaParser.cs)
- [src/officecli/Core/OfficeDefaultFonts.cs](src/officecli/Core/OfficeDefaultFonts.cs)
- [src/officecli/Core/OfficeDefaultThemeColors.cs](src/officecli/Core/OfficeDefaultThemeColors.cs)
- [src/officecli/Core/SchemaKeyNormalizer.cs](src/officecli/Core/SchemaKeyNormalizer.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.CheckOverflow.cs](src/officecli/Handlers/Excel/ExcelHandler.CheckOverflow.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Charts.cs](src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Charts.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Pictures.cs](src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Pictures.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Shapes.cs](src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Shapes.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs](src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Chart.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Chart.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Charts.cs](src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Charts.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.Charts.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.Charts.cs)
- [src/officecli/Handlers/Word/WordBatchEmitter.Charts.cs](src/officecli/Handlers/Word/WordBatchEmitter.Charts.cs)
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Charts.cs](src/officecli/Handlers/Word/WordHandler.HtmlPreview.Charts.cs)

</details>



The Chart Infrastructure is a shared subsystem used across all three format handlers—PowerPoint (`pptx`), Excel (`xlsx`), and Word (`docx`). Its purpose is to provide a unified, consistent API for creating, modifying, reading, and previewing charts in Office documents independently of the host file format, abstracting low-level OpenXML schema details into semantic properties.

## Core Components and Architecture

The subsystem is organized around several core static and instance classes handling different aspects of chart creation, styling, and rendering:

| Class / Component | Responsibility |
| :--- | :--- |
| `ChartHelper` | Central static entry point for chart creation, property parsing, and type detection. [src/officecli/Core/Chart/ChartHelper.cs:13-14]() |
| `ChartHelper.Builder` | Constructs `ChartSpace`, `PlotArea`, series collections, and axes from properties. [src/officecli/Core/Chart/ChartHelper.Builder.cs:14-19]() |
| `ChartHelper.Setter` | Mutates existing charts and series via operations like `AddSeries` and `ApplySeriesRangeRefs`. [src/officecli/Core/Chart/ChartHelper.Setter.cs:22-117]() |
| `ChartHelper.Reader` | Extracts chart geometry, properties, and series into universal `DocumentNode` trees. [src/officecli/Core/Chart/ChartHelper.Reader.cs:31-32]() |
| `ChartExBuilder` | Implements extended chart types including histograms, funnels, treemaps, sunbursts, and box-whisker charts. [src/officecli/Core/Chart/ChartExBuilder.cs:20-21]() |
| `ChartPresets` | Provides standard chart configuration templates and layout defaults. |
| `FormulaParser` | Bidirectional converter between LaTeX math syntax and Office Math (OMML) for document equations. [src/officecli/Core/Formula/FormulaParser.cs:9-10]() |
| `DrawingColorBuilder` | Translates color specifications (themes, hex values, tints) into OpenXML drawing fills. |
| `ChartSvgRenderer` | Renders vector SVG previews of standard and extended charts for HTML output views. [src/officecli/Core/Chart/ChartSvgRenderer.cs:18-19]() |

Sources: [src/officecli/Core/Chart/ChartHelper.cs:13-14](), [src/officecli/Core/Chart/ChartHelper.Builder.cs:14-19](), [src/officecli/Core/Chart/ChartHelper.Setter.cs:22-117](), [src/officecli/Core/Chart/ChartHelper.Reader.cs:31-32](), [src/officecli/Core/Chart/ChartExBuilder.cs:20-21](), [src/officecli/Core/Formula/FormulaParser.cs:9-10](), [src/officecli/Core/Chart/ChartSvgRenderer.cs:18-19]()

---

## Natural Language Space to Code Entity Space

The following architecture diagram bridges user-facing command-line properties with their underlying OpenXML SDK code entities.

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["chartType"]
    B["title"]
    C["data / values"]
    D["majorGridlines"]
    E["axisMin / axisMax"]
    F["direction"]
    G["seriesN.color"]
    H["seriesN.trendline"]
    I["seriesN.errorBars"]
    J["seriesN.dataLabels"]
  end

  subgraph "Code Entity Space"
    A1["C.BarChart / C.LineChart / C.PieChart"]
    B1["C.Title / Drawing.Text"]
    C1["C.BarChartSeries / C.NumberLiteral"]
    D1["C.MajorGridlines / C.ShapeProperties"]
    E1["C.Scaling / C.MinAxisValue / C.MaxAxisValue"]
    F1["C.TextProperties / Drawing.Level1ParagraphProperties"]
    G1["C.ChartShapeProperties / Drawing.SolidFill"]
    H1["C.Trendline"]
    I1["C.ErrorBars"]
    J1["C.DataLabels"]
  end

  A -->|ChartHelper.ParseChartType| A1
  B -->|ChartHelper.BuildChartTitle| B1
  C -->|ChartHelper.AddSeries| C1
  D -->|ChartHelper.ReadChartProperties| D1
  E -->|ChartHelper.BuildAxisNode| E1
  F -->|ChartHelper.ReadChartProperties| F1
  G -->|ChartHelper.ApplySeriesColor| G1
  H -->|ChartHelper.BuildTrendline| H1
  I -->|ChartHelper.BuildErrorBars| I1
  J -->|ChartHelper.ApplyDataLabels| J1
```

Sources: [src/officecli/Core/Chart/ChartHelper.Builder.cs:21-34](), [src/officecli/Core/Chart/ChartHelper.Setter.cs:22-77](), [src/officecli/Core/Chart/ChartHelper.Reader.cs:31-50](), [src/officecli/Core/Chart/ChartHelper.Axis.cs:44-118](), [src/officecli/Core/Chart/ChartHelper.Setter.cs:48-69](), [src/officecli/Core/Chart/ChartHelper.SetterHelpers.cs:63-134]()

---

## Chart Mutation and Data Flow

Mutations such as adding series or updating references execute through `ChartHelper.Setter`. The sequence below illustrates how a series is appended and configured.

```mermaid
sequenceDiagram
  participant H as "FormatHandler"
  participant S as "ChartHelper.Setter"
  participant P as "ChartPart"

  H->>S: "AddSeries(chartPart, properties)"
  S->>P: "GetFirstChild<C.Chart>()"
  S->>P: "GetFirstChild<C.PlotArea>()"
  S->>P: "Elements<OpenXmlCompositeElement>() (chartTypeEl)"
  S->>P: "Elements<OpenXmlCompositeElement>() (existing series)"
  S->>P: "CloneNode(existing[^1])"
  Note over S: "Remove cloned <c:spPr>"
  S->>S: "ApplySeriesColor(newSer, color)"
  Note over S: "Renumber c:idx / c:order"
  S->>P: "Remove() / InsertAfter() (C.SeriesText)"
  S->>P: "RemoveAllChildren() / AppendChild() (C.Values)"
  S->>P: "InsertAfter(newSer, existing[^1])"
  P-->>S: "Save()"
  S-->>H: "Return newIdx + 1"
```

Sources: [src/officecli/Core/Chart/ChartHelper.Setter.cs:22-47](), [src/officecli/Core/Chart/ChartHelper.Setter.cs:71-73](), [src/officecli/Core/Chart/ChartHelper.Setter.cs:103-105](), [src/officecli/Core/Chart/ChartHelper.Setter.cs:48-69](), [src/officecli/Core/Chart/ChartHelper.Setter.cs:76-83](), [src/officecli/Core/Chart/ChartHelper.Setter.cs:87-98]()

---

## Key Implementation Subsystems

### Chart Type Normalization and Parsing
Input chart types pass through `ParseChartType` to normalize modifiers (such as 3D variants, stacking, and percent-stacking). [src/officecli/Core/Chart/ChartHelper.cs:17-65]()
- **Detection**: `DetectChartType` inspects `PlotArea` composite children to determine the active chart representation. [src/officecli/Core/Chart/ChartHelper.Reader.cs:87-88]()
- **3D Constraints**: 3D chart variations require an additional third axis ID (`axId`) bound to a `c:serAx` in the plot area to satisfy OpenXML schema rules. [src/officecli/Core/Chart/ChartHelper.Builder.cs:119-124]()

Sources: [src/officecli/Core/Chart/ChartHelper.cs:17-65](), [src/officecli/Core/Chart/ChartHelper.Reader.cs:87-88](), [src/officecli/Core/Chart/ChartHelper.Builder.cs:119-124]()

### Data Series and Range References
The subsystem processes both inline literal values and external cell references:
1. **Unified String format**: `data="Name1:v1,v2;Name2:v3,v4"` represents series data cleanly across serialization boundaries. [src/officecli/Handlers/Pptx/PptxBatchEmitter.Charts.cs:61-84]()
2. **Coalesced Single-Series**: Pie and doughnut chart builders combine multiple single-value series into a unified N-point series structure. [src/officecli/Core/Chart/ChartHelper.Builder.cs:81-104]()
3. **Range Linking**: `ApplySeriesRangeRefs` converts literal point data into `c:numRef` or `c:strRef` nodes pointing to workbook cell ranges. [src/officecli/Core/Chart/ChartHelper.Setter.cs:117-138]()

Sources: [src/officecli/Handlers/Pptx/PptxBatchEmitter.Charts.cs:61-84](), [src/officecli/Core/Chart/ChartHelper.Builder.cs:81-104](), [src/officecli/Core/Chart/ChartHelper.Setter.cs:117-138]()

### Axis Management
Axes are queried and addressed via semantic roles: `category`, `value`, `value2`, or `series`. [src/officecli/Core/Chart/ChartHelper.Axis.cs:22-38]()
- **Signed Overflow Handling**: `SafeAxisIdVal` reads string-encoded axis IDs safely when unsigned limits overflow. [src/officecli/Core/Chart/ChartHelper.Reader.cs:15-29]()
- **Scaling & Units**: Axis metadata readback includes `min`, `max`, `logBase`, `majorUnit`, and `minorUnit`. [src/officecli/Core/Chart/ChartHelper.Axis.cs:112-129]()

Sources: [src/officecli/Core/Chart/ChartHelper.Axis.cs:22-38](), [src/officecli/Core/Chart/ChartHelper.Reader.cs:15-29](), [src/officecli/Core/Chart/ChartHelper.Axis.cs:112-129]()

---

## SVG Rendering Pipeline

The `ChartSvgRenderer` coordinates vector graphic previews for HTML rendering pipelines across PowerPoint and Excel handlers.

```mermaid
graph TD
  subgraph "Preview Handlers"
    A["ExcelHandler.ViewAsHtml()"]
    B["PowerPointHandler.RenderChart()"]
    C["CollectSheetCharts()"]
  end

  subgraph "Chart Infrastructure"
    D["ChartSvgRenderer"]
    E["ChartSvgRenderer.CxExtract"]
  end

  A --> C
  C --> D
  B --> D
  D --> E
```

Sources: [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Charts.cs:33-42](), [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Charts.cs:52-70](), [src/officecli/Core/Chart/ChartSvgRenderer.cs:14-16]()

- **Color Palettes**: Uses `OfficeDefaultThemeColors.DefaultChartSeriesPalette` alongside generated shade variants. [src/officecli/Core/Chart/ChartSvgRenderer.cs:23-55]()
- **Extended Charts**: `ChartSvgRenderer.CxExtract.cs` extracts advanced chart schemas including histograms, funnels, treemaps, sunbursts, and box-whisker diagrams. [src/officecli/Core/Chart/ChartSvgRenderer.cs:15-16]()

Sources: [src/officecli/Core/Chart/ChartSvgRenderer.cs:23-55](), [src/officecli/Core/Chart/ChartSvgRenderer.cs:15-16]()

---

# Page: Live Preview: Watch Server

# Live Preview: Watch Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/officecli/CommandBuilder.Goto.cs](src/officecli/CommandBuilder.Goto.cs)
- [src/officecli/CommandBuilder.Mark.cs](src/officecli/CommandBuilder.Mark.cs)
- [src/officecli/CommandBuilder.Watch.cs](src/officecli/CommandBuilder.Watch.cs)
- [src/officecli/Core/DisplayText.cs](src/officecli/Core/DisplayText.cs)
- [src/officecli/Core/PathIdentity.cs](src/officecli/Core/PathIdentity.cs)
- [src/officecli/Core/TextEscape.cs](src/officecli/Core/TextEscape.cs)
- [src/officecli/Core/Watch/WatchMark.cs](src/officecli/Core/Watch/WatchMark.cs)
- [src/officecli/Core/Watch/WatchNotifier.cs](src/officecli/Core/Watch/WatchNotifier.cs)
- [src/officecli/Core/Watch/WatchServer.cs](src/officecli/Core/Watch/WatchServer.cs)
- [src/officecli/Resources/watch-overlay.js](src/officecli/Resources/watch-overlay.js)
- [src/officecli/Resources/watch-sse-core.js](src/officecli/Resources/watch-sse-core.js)

</details>



The Watch Server subsystem provides live-reload browser previews for OfficeCLI documents (`.pptx`, `.xlsx`, `.docx`) as they are manipulated through CLI commands. It decouples the long-running relay process from file operations and command execution via platform-native named pipes and Server-Sent Events (SSE).

---

## Architecture Overview

The live preview system consists of two primary components communicating asynchronously:

- **`WatchServer`**: A standalone process hosting a local TCP/HTTP server and SSE endpoint. It never directly opens or writes to the underlying document file [src/officecli/Core/Watch/WatchServer.cs:4-6](). It caches the latest rendered HTML snapshot [src/officecli/Core/Watch/WatchServer.cs:35](), maintains live in-memory selection and advisory marks [src/officecli/Core/Watch/WatchServer.cs:65-81](), and broadcasts updates to browsers.
- **`WatchNotifier`**: An IPC client utility used by individual CLI command processes to push HTML updates, query selections, or execute scroll commands over named pipes [src/officecli/Core/Watch/WatchNotifier.cs:19-22]().

```mermaid
sequenceDiagram
    participant CLI as "CommandBuilder.Watch.cs (CLI)"
    participant Notifier as "WatchNotifier (IPC Client)"
    participant WS as "WatchServer (SSE Relay)"
    participant Browser as "watch-sse-core.js (Browser)"

    CLI->>CLI: "Execute IDocumentHandler mutation"
    CLI->>Notifier: "WatchNotifier.NotifyIfWatching(filePath, message)"
    Notifier->>WS: "NamedPipeClientStream (JSON Write)"
    WS->>WS: "Update _currentHtml cache & version"
    WS-->>Notifier: "Pipe ACK"
    WS->>Browser: "SSE Event 'update' (JSON)"
    Browser->>Browser: "_replaceDocumentBody or wordDiffUpdate"
```

Sources:
[src/officecli/Core/Watch/WatchServer.cs:21-45]()
[src/officecli/Core/Watch/WatchNotifier.cs:19-53]()
[src/officecli/CommandBuilder.Watch.cs:83-99]()

---

## WatchServer Implementation and IPC Protocol

The `WatchServer` class manages client connections, named pipe routing, idle watchdogs, and state synchronization [src/officecli/Core/Watch/WatchServer.cs:21-137]().

### Key Components & Data Structures
- **Named Pipe Naming**: The pipe name is derived using `PathIdentity.Canonical()` and a SHA256 hash prefixed with `officecli-watch-` [src/officecli/Core/Watch/WatchServer.cs:142-151]().
- **In-Memory State**: 
  - `_currentHtml` stores the active HTML rendering snapshot [src/officecli/Core/Watch/WatchServer.cs:35]().
  - `_currentSelection` tracks active element paths selected across connected browser clients [src/officecli/Core/Watch/WatchServer.cs:65]().
  - `_currentMarks` stores advisory annotations (`WatchMark`) [src/officecli/Core/Watch/WatchMark.cs:29-62]().
- **Idle Watchdog**: Automatically shuts down the server after an inactivity period configurable via `OFFICECLI_WATCH_IDLE_SECONDS` (defaulting to 5 minutes) [src/officecli/Core/Watch/WatchServer.cs:119-129]().

Sources:
[src/officecli/Core/Watch/WatchServer.cs:21-151]()

---

## Incremental HTML Patching and Browser Sync

Browser-side synchronization is split across two concatenated scripts loaded as embedded resources:
- **Layer 1 (`watch-sse-core.js`)**: Handles the SSE `EventSource` connection on `/events`, DOM node replacement, script execution preservation via `_executeScripts()`, and Word diff/patching [src/officecli/Resources/watch-sse-core.js:1-40]().
- **Layer 2 (`watch-overlay.js`)**: Manages selection synchronization, Excel green border bounding boxes (`_selOverlay`), and advisory mark rendering [src/officecli/Resources/watch-overlay.js:1-96]().

Layer 1 invokes `window._watchReapplyHook()` after every DOM mutation, which Layer 2 binds to `reapplyDecorations()` [src/officecli/Resources/watch-sse-core.js:16-18](), [src/officecli/Resources/watch-overlay.js:8-13]().

Sources:
[src/officecli/Resources/watch-sse-core.js:1-93]()
[src/officecli/Resources/watch-overlay.js:1-96]()
[src/officecli/Core/Watch/WatchServer.cs:90-100]()

---

## Marks, Selection, and Navigation (`goto`)

The watch server supports runtime metadata management through dedicated subcommands attached to `watch` [src/officecli/CommandBuilder.Watch.cs:27-30]() and routed via `WatchNotifier` [src/officecli/Core/Watch/WatchNotifier.cs:106-160]():

- **Selection Querying**: `WatchNotifier.QuerySelection(filePath)` fetches the active element paths from the running watch process [src/officecli/Core/Watch/WatchNotifier.cs:106-134](), enabling commands like `mark selected` [src/officecli/CommandBuilder.Mark.cs:124-132]().
- **Marks (`WatchMark`)**: Advisory annotations (`find`, `color`, `note`, `tofix`) stored in memory on `WatchServer` [src/officecli/Core/Watch/WatchMark.cs:29-62](). If a find target vanishes from the DOM, the mark is flagged as `stale`.
- **Navigation (`goto`)**: Validates a target element path against the cached HTML snapshot via `WatchNotifier.TryScroll(filePath, selector)` before broadcasting a scroll event [src/officecli/Core/Watch/WatchNotifier.cs:64-97](), [src/officecli/CommandBuilder.Goto.cs:39-75]().

Sources:
[src/officecli/CommandBuilder.Watch.cs:12-104]()
[src/officecli/Core/Watch/WatchNotifier.cs:106-160]()
[src/officecli/Core/Watch/WatchMark.cs:29-62]()
[src/officecli/CommandBuilder.Goto.cs:13-84]()

---

## System Architecture and Component Mapping

```mermaid
graph LR
  subgraph "Natural Language Space"
    CLI_Subcmd["CLI Watch Subcommands ('mark', 'goto', 'unmark')"]
  end

  subgraph "Code Entity Space"
    CB_Watch["CommandBuilder.Watch.cs"]
    CB_Mark["CommandBuilder.Mark.cs"]
    CB_Goto["CommandBuilder.Goto.cs"]
    W_Notifier["WatchNotifier.cs"]
    W_Server["WatchServer.cs"]
    W_Mark["WatchMark.cs"]
  end

  CLI_Subcmd --> CB_Watch
  CB_Watch --> CB_Mark
  CB_Watch --> CB_Goto
  CB_Mark --> W_Notifier
  CB_Goto --> W_Notifier
  W_Notifier --> W_Server
  W_Server --> W_Mark
```

Sources:
[src/officecli/CommandBuilder.Watch.cs:1-124]()
[src/officecli/CommandBuilder.Mark.cs:21-135]()
[src/officecli/CommandBuilder.Goto.cs:23-84]()
[src/officecli/Core/Watch/WatchNotifier.cs:19-160]()
[src/officecli/Core/Watch/WatchServer.cs:21-151]()
[src/officecli/Core/Watch/WatchMark.cs:29-62]()

---

## IPC Protocol Data Flow Diagram

```mermaid
classDiagram
    class WatchServer {
        -string _filePath
        -string _pipeName
        -int _port
        -List~NetworkStream~ _sseClients
        -string _currentHtml
        -List~string~ _currentSelection
        -List~WatchMark~ _currentMarks
        +RunAsync(CancellationToken token)
        -Task HandlePipeConnection(NamedPipeServerStream pipe)
    }

    class WatchNotifier {
        +NotifyIfWatching(string filePath, WatchMessage message)
        +TryScroll(string filePath, string selector)
        +QuerySelection(string filePath)
        +AddMark(string filePath, MarkRequest request)
    }

    class WatchMark {
        +string Id
        +string Path
        +string? Find
        +string? Color
        +string? Note
        +string? Tofix
        +bool Stale
    }

    class WatchMessage {
        +string Action
        +string? Html
        +string? Target
        +string? ScrollTo
    }

    WatchNotifier ..> WatchServer : "TCP/Named Pipe IPC"
    WatchServer o-- WatchMark : "Manages in-memory"
    WatchNotifier ..> WatchMessage : "Serializes"
```

Sources:
[src/officecli/Core/Watch/WatchServer.cs:21-82]()
[src/officecli/Core/Watch/WatchNotifier.cs:19-159]()
[src/officecli/Core/Watch/WatchMark.cs:29-82]()

---

# Page: Formula Evaluator and Dynamic Arrays

# Formula Evaluator and Dynamic Arrays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [schemas/help/xlsx/colbreak.json](schemas/help/xlsx/colbreak.json)
- [schemas/help/xlsx/column.json](schemas/help/xlsx/column.json)
- [schemas/help/xlsx/row.json](schemas/help/xlsx/row.json)
- [schemas/help/xlsx/rowbreak.json](schemas/help/xlsx/rowbreak.json)
- [src/officecli/Core/Formula/FormulaEvaluator.Complex.cs](src/officecli/Core/Formula/FormulaEvaluator.Complex.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.Functions.cs](src/officecli/Core/Formula/FormulaEvaluator.Functions.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.Helpers.cs](src/officecli/Core/Formula/FormulaEvaluator.Helpers.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.References.cs](src/officecli/Core/Formula/FormulaEvaluator.References.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.Regression.cs](src/officecli/Core/Formula/FormulaEvaluator.Regression.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.Securities.cs](src/officecli/Core/Formula/FormulaEvaluator.Securities.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.SpecialFunctions.cs](src/officecli/Core/Formula/FormulaEvaluator.SpecialFunctions.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.Spill.cs](src/officecli/Core/Formula/FormulaEvaluator.Spill.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.SpillLambda.cs](src/officecli/Core/Formula/FormulaEvaluator.SpillLambda.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.Statistics.cs](src/officecli/Core/Formula/FormulaEvaluator.Statistics.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.Statistics2.cs](src/officecli/Core/Formula/FormulaEvaluator.Statistics2.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.Statistics3.cs](src/officecli/Core/Formula/FormulaEvaluator.Statistics3.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.cs](src/officecli/Core/Formula/FormulaEvaluator.cs)
- [src/officecli/Core/Formula/ModernFunctionQualifier.cs](src/officecli/Core/Formula/ModernFunctionQualifier.cs)
- [src/officecli/Core/Formula/SharedFormulaResolver.cs](src/officecli/Core/Formula/SharedFormulaResolver.cs)
- [src/officecli/Core/FormulaRefShifter.cs](src/officecli/Core/FormulaRefShifter.cs)
- [src/officecli/Core/NumericText.cs](src/officecli/Core/NumericText.cs)
- [src/officecli/Core/WorksheetBloatFilter.cs](src/officecli/Core/WorksheetBloatFilter.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.DynamicArray.cs](src/officecli/Handlers/Excel/ExcelHandler.DynamicArray.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.FormulaCache.cs](src/officecli/Handlers/Excel/ExcelHandler.FormulaCache.cs)

</details>



The purpose of this section is to detail the built-in Excel formula evaluation engine (`FormulaEvaluator` partials) within OfficeCLI. This engine provides write-time formula evaluation to populate numeric caches for headless readers, complex numbers, iterative financial solvers (`RATE`/`IRR`/`XIRR`), statistical distributions, securities, regression functions, formula cache hygiene, dynamic arrays/spill handling, `SharedFormulaResolver`, and `ModernFunctionQualifier` supporting modern array constructs like `LAMBDA`, `LET`, `MAP`, and `FILTER`.

---

## Formula Evaluation Architecture & Data Flow

The formula evaluation engine is centralized in `FormulaEvaluator.cs` and distributed across 15 specialized partial files to manage the implementation of over 350 built-in Excel functions [src/officecli/Core/Formula/FormulaEvaluator.Functions.cs:13-14](). 

### Core Data Structures

*   **`FormulaResult`**: A unified record structure representing the output of any evaluation pass. It holds scalar numeric, string, boolean, error strings (`#DIV/0!`, `#REF!`, etc.), arrays, ranges (`RangeData`), and lambda values [src/officecli/Core/Formula/FormulaEvaluator.cs:15-26](). It provides coercion helpers like `AsNumber()`, `AsString()`, and `ToCellValueText()` [src/officecli/Core/Formula/FormulaEvaluator.cs:53-107]().
*   **`RangeData`**: Represents a 2D grid of `FormulaResult` cells corresponding to a range reference or array block. It tracks origin coordinates (`BaseRow`, `BaseCol`) and sheet contexts (`BaseSheet`) to correctly resolve relative functions like `ROW()` and `COLUMN()` even when produced dynamically via `OFFSET` [src/officecli/Core/Formula/FormulaEvaluator.cs:124-140]().
*   **`RefArg`**: An unresolved cell or area reference record utilized by volatile functions such as `INDIRECT` and `OFFSET` to manipulate reference bounds prior to cell dereferencing [src/officecli/Core/Formula/FormulaEvaluator.References.cs:9-16]().

### Function Dispatch and Error Propagation

Function evaluation is dispatched through `EvalFunction(string name, List<object> args)` [src/officecli/Core/Formula/FormulaEvaluator.Functions.cs:13-36](). By default, arguments are checked for error propagation unless the function is listed in `ErrorTransparentFns` (such as `IF`, `ISERROR`, `IFERROR`, `COUNTBLANK`, etc., which inspect error states explicitly) [src/officecli/Core/Formula/FormulaEvaluator.Helpers.cs:49-58](). Implicit array spilling is supported for scalar functions lifted over array arguments [src/officecli/Core/Formula/FormulaEvaluator.Functions.cs:29-34]().

```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        Input["=SUM(A1:B10) * 1.05"]
    end

    subgraph "Code Entity Space (Core/Formula)"
        Parser["FormulaEvaluator.Parse()"]
        Exec["FormulaEvaluator.Evaluate()"]
        Result["FormulaResult.record"]
        RefRes["FormulaEvaluator.ResolveRef()"]
        Disp["FormulaEvaluator.EvalFunction()"]
        FR_Number["FormulaResult.Number()"]
        FR_Str["FormulaResult.Str()"]
        FR_Bool["FormulaResult.Bool()"]
        FR_Error["FormulaResult.Error()"]
        FR_Array["FormulaResult.Array()"]
        FR_Area["FormulaResult.Area()"]
        FR_Blank["FormulaResult.Blank()"]
    end

    subgraph "Data Space (ExcelHandler)"
        Cell["x:c (Cell)"]
        Value["x:v (Value Cache)"]
    end

    Input --> Parser
    Parser --> Exec
    Exec --> RefRes
    RefRes --> Exec
    Exec --> Disp
    Disp --> Exec
    Disp --> FR_Number
    Disp --> FR_Str
    Disp --> FR_Bool
    Disp --> FR_Error
    Disp --> FR_Array
    Disp --> FR_Area
    Disp --> FR_Blank
    Result --> Value
    Value --> Cell
```
Sources: [src/officecli/Core/Formula/FormulaEvaluator.cs:15-107](), [src/officecli/Core/Formula/FormulaEvaluator.References.cs:110-146](), [src/officecli/Core/Formula/FormulaEvaluator.Functions.cs:13-36](), [src/officecli/Core/Formula/FormulaEvaluator.Helpers.cs:13-16]().

---

## Specialized Subsystems: Statistics, Complex Numbers, and Solvers

### Statistical Distributions and Special Functions
The statistical engine relies on high-precision special functions implemented in `FormulaEvaluator.SpecialFunctions.cs`:
*   **Lanczos Log-Gamma (`GammaLn`)**: Accurate to $\sim 1e-15$ for $x > 0$ using a 7-term Lanczos approximation [src/officecli/Core/Formula/FormulaEvaluator.SpecialFunctions.cs:22-41]().
*   **Incomplete Gamma Integrals (`RegGammaP`, `RegGammaQ`)**: Evaluated via converging series and continued fraction expansions to maintain precision within cache-staleness thresholds [src/officecli/Core/Formula/FormulaEvaluator.SpecialFunctions.cs:50-94]().
*   **Error Function (`Erf`, `Erfc`)**: Derived via incomplete gamma relations [src/officecli/Core/Formula/FormulaEvaluator.SpecialFunctions.cs:132-136]().
*   **Inverse Standard Normal (`InvNormCdf`)**: Implemented via Acklam's rational approximation followed by Halley refinement [src/officecli/Core/Formula/FormulaEvaluator.SpecialFunctions.cs:148-157]().

Statistical distribution wrappers (`NORM.DIST`, `GAMMA.DIST`, `CHISQ.DIST`, `POISSON.DIST`, `EXPON.DIST`, `BETA.DIST`, and Student-t `T.DIST`) reside in `FormulaEvaluator.Statistics.cs` [src/officecli/Core/Formula/FormulaEvaluator.Statistics.cs:8-156]().

Sources: [src/officecli/Core/Formula/FormulaEvaluator.SpecialFunctions.cs:10-157](), [src/officecli/Core/Formula/FormulaEvaluator.Statistics.cs:23-156]().

---

## Dynamic Arrays, Spilling, and Modern Functions

OfficeCLI supports modern Excel dynamic array formulas. When an expression evaluates to an array (e.g., `SEQUENCE(5)`), it spills into neighboring cells [src/officecli/Core/Formula/FormulaEvaluator.Spill.cs:9-14]().

### Spill Metadata and `ModernFunctionQualifier`
Excel 365 requires specific OOXML attributes for dynamic arrays:
1.  **`t="array"`**: Marks the `CellFormula` element as an array formula [src/officecli/Core/Formula/ModernFunctionQualifier.cs:74-80]().
2.  **`ref`**: Specifies the bounding range of the spill region (e.g., `A1:A5`) [src/officecli/Core/Formula/ModernFunctionQualifier.cs:95-98]().
3.  **`_xlfn.` Prefix**: Modern functions are namespaced in XML (e.g., `_xlfn.SEQUENCE`, `_xlfn.UNIQUE`) so older Excel versions or strict readers recognize them [src/officecli/Core/Formula/ModernFunctionQualifier.cs:9-14](). Worksheet-only functions like `FILTER` require `_xlfn._xlws.` [src/officecli/Core/Formula/ModernFunctionQualifier.cs:67-71]().

The `ModernFunctionQualifier` class categorizes functions into `XlfnFunctions`, `XlwsFunctions`, and `DynamicArrayFunctions` [src/officecli/Core/Formula/ModernFunctionQualifier.cs:20-92](). It also scans formulas via `IsDynamicArrayFormula` to determine if spill metadata is mandatory [src/officecli/Core/Formula/ModernFunctionQualifier.cs:102-139]().

```mermaid
graph TD
    subgraph "User Input"
        FormulaInput["=SEQUENCE(3,2)"]
    end

    subgraph "FormulaEvaluator.cs"
        Eval["EvaluateFormula()"]
        EvalSequence["EvalSequence()"]
        MakeArea["MakeArea()"]
        FormulaResultArea["FormulaResult { IsRange: true }"]
    end

    subgraph "ExcelHandler.DynamicArray.cs"
        ProcessSpill["ProcessDynamicArraySpill()"]
        SetCellFormula["CellFormula.Set()"]
        SetCellRef["CellFormula.Ref = 'A1:B3'"]
        SetCellType["CellFormula.Type = 'array'"]
    end

    subgraph "OOXML Output"
        CellElement["<c r='A1'>"]
        FormulaElement["<f t='array' ref='A1:B3'>_xlfn.SEQUENCE(3,2)</f>"]
        ValueElement["<v>1</v>"]
    end

    FormulaInput --> Eval
    Eval --> EvalSequence
    EvalSequence --> MakeArea
    MakeArea --> FormulaResultArea
    FormulaResultArea --> ProcessSpill
    ProcessSpill --> SetCellFormula
    SetCellFormula --> SetCellRef
    SetCellFormula --> SetCellType
    SetCellFormula --> CellElement
    SetCellRef --> FormulaElement
    SetCellType --> FormulaElement
    FormulaResultArea --> ValueElement
    ValueElement --> CellElement
```
Sources: [src/officecli/Core/Formula/ModernFunctionQualifier.cs:20-139](), [src/officecli/Core/Formula/FormulaEvaluator.Spill.cs:79-114](), [src/officecli/Core/Formula/FormulaEvaluator.cs:15-26]().

### Lambda and Functional Programming
The evaluator supports higher-order functional expressions including `LAMBDA`, `LET`, `MAP`, `BYROW`, `BYCOL`, `SCAN`, and `MAKEARRAY` [src/officecli/Core/Formula/FormulaEvaluator.SpillLambda.cs](). `LAMBDA` expressions capture parameter bindings and unevaluated syntax tokens inside `FormulaResult` [src/officecli/Core/Formula/FormulaEvaluator.cs:23-26]().

Sources: [src/officecli/Core/Formula/ModernFunctionQualifier.cs:20-139](), [src/officecli/Core/Formula/FormulaEvaluator.Spill.cs:9-160](), [src/officecli/Core/Formula/FormulaEvaluator.SpillLambda.cs]().

---

## Formula Cache Hygiene & Reference Shifting

### L1 vs L2 Cache Hygiene Policy
Because OfficeCLI does not maintain a persistent cross-cell dependency graph during mutation, writing data to a cell does not automatically trigger downstream formula updates. To protect headless readers (such as `openpyxl` or `pandas.read_excel`) from consuming stale or incorrect cached values (`<v>`), OfficeCLI executes a **Formula Cache Hygiene Sweep** during persist operations [src/officecli/Handlers/Excel/ExcelHandler.FormulaCache.cs:12-24]().

*   **L2 (Active)**: If the evaluator's current computed result disagrees with the cached `<v>`, and the function is not differentially verified, the cache is dropped. This forces Excel to recalculate upon opening [src/officecli/Handlers/Excel/ExcelHandler.FormulaCache.cs:29-31]().
*   **L1 (Verified)**: If every function called in the formula belongs to `FormulaCacheL1Allowlist`, OfficeCLI writes the freshly evaluated value directly [src/officecli/Handlers/Excel/ExcelHandler.FormulaCache.cs:32-39](). The allowlist is intentionally empty by default and expands only after rigorous differential validation against real Excel outputs [src/officecli/Handlers/Excel/ExcelHandler.FormulaCache.cs:52-54]().

### Sweep Budgeting and Interruption
Sweeps are bounded by `FormulaSweepBudget` (default 5 seconds, configurable via `OFFICECLI_FORMULA_SWEEP_BUDGET_SECONDS`) to prevent long pauses on large workbooks [src/officecli/Handlers/Excel/ExcelHandler.FormulaCache.cs:95-98](). Background saves can poll `SweepYieldRequested`; if a foreground command arrives, the sweep yields safely, sets `fullCalcOnLoad`, and flags `LastSweepTruncatedByYield` so subsequent idle passes finish the work [src/officecli/Handlers/Excel/ExcelHandler.FormulaCache.cs:103-122]().

### Formula Reference Shifting (`FormulaRefShifter`)
When rows or columns are inserted, deleted, or reordered, `FormulaRefShifter` parses formula text using token-aware walkers (`WalkFormulaTokens`) that skip string literals and bracketed structured references, updating cell and range references to maintain referential integrity [src/officecli/Core/FormulaRefShifter.cs:14-139]().

Sources: [src/officecli/Handlers/Excel/ExcelHandler.FormulaCache.cs:12-122](), [src/officecli/Core/FormulaRefShifter.cs:14-139]().

---

# Page: Diagram System

# Diagram System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ppt/diagram.pptx](examples/ppt/diagram.pptx)
- [examples/ppt/diagram.py](examples/ppt/diagram.py)
- [examples/ppt/diagram.sh](examples/ppt/diagram.sh)
- [examples/ppt/pie.mmd](examples/ppt/pie.mmd)
- [schemas/help/docx/diagram.json](schemas/help/docx/diagram.json)
- [schemas/help/pptx/diagram.json](schemas/help/pptx/diagram.json)
- [src/officecli/Core/Diagram/DiagramCompiler.cs](src/officecli/Core/Diagram/DiagramCompiler.cs)
- [src/officecli/Core/Diagram/DiagramModel.cs](src/officecli/Core/Diagram/DiagramModel.cs)
- [src/officecli/Core/Diagram/DiagramStyles.cs](src/officecli/Core/Diagram/DiagramStyles.cs)
- [src/officecli/Core/Diagram/FlowchartLayout.cs](src/officecli/Core/Diagram/FlowchartLayout.cs)
- [src/officecli/Core/Diagram/MermaidImageRenderer.cs](src/officecli/Core/Diagram/MermaidImageRenderer.cs)
- [src/officecli/Core/Diagram/MermaidParser.cs](src/officecli/Core/Diagram/MermaidParser.cs)
- [src/officecli/Core/Diagram/SequenceLayout.cs](src/officecli/Core/Diagram/SequenceLayout.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Diagram.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Diagram.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Diagram.cs](src/officecli/Handlers/Word/WordHandler.Add.Diagram.cs)

</details>



The Diagram System is a Mermaid-to-native-shapes compiler that allows users to insert editable diagrams into PowerPoint and Word documents using Mermaid DSL syntax. It supports two primary execution paths: a **Native Synthesizer** that maps Mermaid entities to DrawingML shapes and connectors, and an **Image Renderer** that uses a headless browser or `mmdc` to generate high-fidelity PNGs for complex Mermaid types (e.g., Gantt, Pie, ER diagrams).

## Architecture Overview

The system follows a pipeline architecture: parsing the domain-specific language (DSL), performing geometric layout in a format-agnostic space (centimetres), and finally emitting format-specific OpenXML.

### Data Flow: DSL to Shapes
The following diagram illustrates the transition from Natural Language/DSL space into the Code Entity Space.

**Diagram Compilation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language / DSL Space"
        Input["Mermaid Text (mermaid/text/dsl/src)"]
    end

    subgraph "Code Entity Space: Core.Diagram"
        Parser["MermaidParser.Parse()"]
        Compiler["DiagramCompiler.Compile()"]
        Graph["DiagramGraph (Semantic IR)"]
        Layout["FlowchartLayout / SequenceLayout"]
        IR["LaidOutGraph (Geometric IR)"]
    end

    subgraph "Code Entity Space: Handlers"
        PptHandler["PowerPointHandler.AddDiagramNative()"]
        WordHandler["WordHandler.AddDiagramNative()"]
        DML["DrawingML (Native Shapes)"]
    end

    Input --> Parser
    Parser --> Graph
    Graph --> Compiler
    Compiler --> Layout
    Layout --> IR
    IR --> PptHandler
    IR --> WordHandler
    PptHandler --> DML
    WordHandler --> DML
```
Sources: [src/officecli/Core/Diagram/DiagramCompiler.cs:18-35](), [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Diagram.cs:64-126](), [src/officecli/Handlers/Word/WordHandler.Add.Diagram.cs:66-110]()

## Key Components

### 1. MermaidParser (Tokenizer)
The `MermaidParser` performs a regex-based pass over the input text to build a `DiagramGraph`. It supports Unicode identifiers, allowing for non-English labels (e.g., CJK characters) [src/officecli/Core/Diagram/MermaidParser.cs:25-31]().
*   **Node Shapes:** Maps syntax like `([text])` to `FlowShape.Stadium` or `{{text}}` to `FlowShape.Hexagon` [src/officecli/Core/Diagram/MermaidParser.cs:34-47]().
*   **Edges:** Handles chained edges (`A --> B --> C`), pipe labels (`A -->|label| B`), and group expansions (`A & B --> C`) [src/officecli/Core/Diagram/MermaidParser.cs:13-18]().
Sources: [src/officecli/Core/Diagram/MermaidParser.cs:13-18](), [src/officecli/Core/Diagram/MermaidParser.cs:25-31](), [src/officecli/Core/Diagram/MermaidParser.cs:34-47]()

### 2. DiagramCompiler (Layout Engine)
The `DiagramCompiler` acts as the orchestrator. It detects the diagram type (e.g., `flowchart` vs `sequenceDiagram`) and dispatches to the appropriate layout engine [src/officecli/Core/Diagram/DiagramCompiler.cs:18-35]().
Sources: [src/officecli/Core/Diagram/DiagramCompiler.cs:18-35]()

### 3. Layout Engines (Geometry)
These classes calculate absolute coordinates (in cm) for nodes, edges, and labels.
*   **FlowchartLayout:** Implements a Sugiyama-style layered layout. It performs cycle breaking, ranking, crossing reduction via barycenter heuristics, and orthogonal edge routing [src/officecli/Core/Diagram/FlowchartLayout.cs:10-21]().
*   **SequenceLayout:** Handles lifelines and message passing. It maps participants to `PlacedNode` boxes and messages to `RoutedEdge` arrows [src/officecli/Core/Diagram/SequenceLayout.cs:37-43]().
Sources: [src/officecli/Core/Diagram/FlowchartLayout.cs:10-21](), [src/officecli/Core/Diagram/SequenceLayout.cs:37-43]()

### 4. MermaidImageRenderer (PNG Fallback)
For diagram types not supported by the native synthesizer (e.g., `gantt`, `pie`, `classDiagram`), the system uses `MermaidImageRenderer`.
*   **Execution Order:** It attempts to use `mmdc` (Mermaid CLI) first, then falls back to a Chrome-family browser via `HtmlScreenshot` to render the JS and screenshot it [src/officecli/Core/Diagram/MermaidImageRenderer.cs:19-32]().
*   **Regenerability:** The Mermaid source is stamped into the image's Alt-Text (prefixed with `mermaid:`) so the diagram remains editable/regenerable by the CLI [src/officecli/Core/Diagram/MermaidImageRenderer.cs:84-86]().
*   **Styling:** Supports `theme`, `layout` (e.g., `elk`), and `look` (e.g., `handDrawn`) by injecting frontmatter via `ComposeSource` [src/officecli/Core/Diagram/MermaidImageRenderer.cs:124-133]().
Sources: [src/officecli/Core/Diagram/MermaidImageRenderer.cs:19-32](), [src/officecli/Core/Diagram/MermaidImageRenderer.cs:84-86](), [src/officecli/Core/Diagram/MermaidImageRenderer.cs:124-133]()

## Implementation Details

### PowerPoint Integration
In `PowerPointHandler`, diagrams are "ADD-only synthesizers." Once added, they become a standard `GroupShape` containing native shapes and connectors [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Diagram.cs:17-23]().

**PowerPoint Diagram Placement Logic**
```mermaid
graph TD
    subgraph "Placement Logic (AddDiagramNative)"
        Start["Receive LaidOutGraph"]
        CheckPoster{"Is poster=true?"}
        SetSlide["SetSlideSizeCm(natW, natH)"]
        FitBox["Calculate Scale (sc) to Fit Slide"]
        Center["Calculate Offsets (ox, oy) for Centering"]
        Loop["Iterate Nodes/Edges"]
        Convert["cm -> EMU (Emu function)"]
        Emit["AcquireShapeId & Add Group"]
    end

    Start --> CheckPoster
    CheckPoster -- Yes --> SetSlide
    CheckPoster -- No --> FitBox
    FitBox --> Center
    SetSlide --> Loop
    Center --> Loop
    Loop --> Convert
    Convert --> Emit
```
Sources: [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Diagram.cs:17-23](), [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Diagram.cs:92-121]()

### Word Integration
In `WordHandler`, diagrams are emitted as floating `w:drawing` anchors. Unlike PowerPoint, Word has no "slide" to resize, so diagrams are scaled to fit the section's text-area width by default [src/officecli/Handlers/Word/WordHandler.Add.Diagram.cs:25-28]().
*   **Grouping:** The entire diagram is wrapped in a single group (`wpg:wgp`) so the user can move or resize the diagram as a single unit [schemas/help/docx/diagram.json:21]().
*   **Font Scaling:** Font sizes are "baked" into the shapes based on the final scale factor to ensure text fits the shrunken/enlarged boxes [src/officecli/Handlers/Word/WordHandler.Add.Diagram.cs:94-101]().
Sources: [schemas/help/docx/diagram.json:21](), [src/officecli/Handlers/Word/WordHandler.Add.Diagram.cs:25-28](), [src/officecli/Handlers/Word/WordHandler.Add.Diagram.cs:94-101]()

### Theme Mapping
The `DiagramStyles` class provides format-agnostic visual styles. It maps `FlowShape` enums to OOXML preset geometry names (e.g., `rect`, `diamond`, `can`) and hex colors [src/officecli/Core/Diagram/DiagramStyles.cs:16-35]().
Sources: [src/officecli/Core/Diagram/DiagramStyles.cs:16-35]()

## Usage and Properties

| Property | Alias | Type | Description |
| :--- | :--- | :--- | :--- |
| `mermaid` | `text`, `dsl` | string | Inline Mermaid source code. |
| `src` | `path` | string | Path to a `.mmd` file containing the source. |
| `render` | - | enum | `auto` (default), `native`, `image`. |
| `width` | - | length | Explicit width to fit the diagram into. |
| `poster` | - | bool | Controls page/slide growth for long diagrams. |
| `theme` | - | string | Mermaid color theme (image render only). |
| `layout` | - | string | Flowchart layout engine (image render only): `dagre` or `elk`. |

Sources: [schemas/help/pptx/diagram.json:22-162](), [schemas/help/docx/diagram.json:22-140]()

## Technical Limitations
*   **Add-Only:** Diagrams do not persist as "Diagram Objects" in the OpenXML. They are expanded into basic shapes. Consequently, `get`, `set`, and `query` operations target the resulting `group` node [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Diagram.cs:17-23]().
*   **Native Support:** The native synthesizer currently only supports `flowchart`/`graph` and `sequenceDiagram` [src/officecli/Core/Diagram/DiagramCompiler.cs:22-35]().
*   **Image Dependencies:** `render=image` requires `mmdc` or a Chromium-based browser to be present on the host system [src/officecli/Core/Diagram/MermaidImageRenderer.cs:19-29]().
Sources: [src/officecli/Core/Diagram/DiagramCompiler.cs:22-35](), [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Diagram.cs:17-23](), [src/officecli/Core/Diagram/MermaidImageRenderer.cs:19-29]()

---

# Page: Markdown, Import, and Template Merging

# Markdown, Import, and Template Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [schemas/help/docx/markdown.json](schemas/help/docx/markdown.json)
- [src/officecli/BlankDocCreator.cs](src/officecli/BlankDocCreator.cs)
- [src/officecli/CommandBuilder.Import.cs](src/officecli/CommandBuilder.Import.cs)
- [src/officecli/Core/CsvSepDeclaration.cs](src/officecli/Core/CsvSepDeclaration.cs)
- [src/officecli/Core/Markdown/MarkdownModel.cs](src/officecli/Core/Markdown/MarkdownModel.cs)
- [src/officecli/Core/Markdown/MarkdownParser.cs](src/officecli/Core/Markdown/MarkdownParser.cs)
- [src/officecli/Core/TemplateMerger.cs](src/officecli/Core/TemplateMerger.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Import.cs](src/officecli/Handlers/Excel/ExcelHandler.Import.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Markdown.cs](src/officecli/Handlers/Word/WordHandler.Add.Markdown.cs)
- [src/officecli/ResidentClient.cs](src/officecli/ResidentClient.cs)

</details>



This page covers the content ingestion and transformation paths in OfficeCLI: parsing and expanding Markdown subsets into native OOXML elements (`MarkdownParser`, `MarkdownModel`, `WordHandler.Add.Markdown.cs`), high-performance CSV and TSV spreadsheet imports (`CommandBuilder.Import.cs`, `ExcelHandler.Import.cs`, `CsvSepDeclaration`), and template-based document creation via placeholder replacement (`TemplateMerger.cs`).

---

## 2.9.1 Markdown Ingestion and Compilation

OfficeCLI provides a format-neutral Markdown parsing subsystem designed specifically for AI-generated text. Rather than implementing full CommonMark, `MarkdownParser` targets the structured subset typically emitted by LLMs (ATX headings, paragraphs, lists, fenced code blocks, GFM pipe tables, blockquotes, thematic breaks, and inline formatting).

### Core Components and Semantic IR
* `MarkdownParser`: A zero-dependency static parser defined in `[src/officecli/Core/Markdown/MarkdownParser.cs:30-132]()`. It uses regular expressions to tokenize block and inline structures. Unrecognized tokens gracefully degrade to plain paragraphs without throwing exceptions.
* `MarkdownDocument`: The semantic Intermediate Representation (IR) defined in `[src/officecli/Core/Markdown/MarkdownModel.cs:20-116]`. It houses a collection of `MdBlock` entities (`MdHeading`, `MdParagraph`, `MdList`, `MdCodeBlock`, `MdBlockQuote`, `MdTable`, `MdHorizontalRule`) and `MdSpan` inline representations.
* Word Integration (`WordHandler.Add.Markdown`): Implemented in `[src/officecli/Handlers/Word/WordHandler.Add.Markdown.cs:32-131]`, this add-only handler maps semantic IR blocks into real WordprocessingML elements (`Paragraph`, `Table`, etc.) at a designated `parentPath`.

```mermaid
graph TD
    MD["Markdown Text / File"] --> MP["MarkdownParser.Parse() [src/officecli/Core/Markdown/MarkdownParser.cs:86-88]"]
    MP --> IR["MarkdownDocument [src/officecli/Core/Markdown/MarkdownModel.cs:20-23]"]
    IR --> WH["WordHandler.AddMarkdown() [src/officecli/Handlers/Word/WordHandler.Add.Markdown.cs:32-33]"]
    WH --> OX["WordprocessingML Elements [src/officecli/Handlers/Word/WordHandler.Add.Markdown.cs:131-150]"]

    subgraph "Natural Language Space"
        MD
    end
    subgraph "Code Entity Space"
        MP
        IR
        WH
        OX
    end
```
*Sources: `[src/officecli/Core/Markdown/MarkdownParser.cs:30-132]`, `[src/officecli/Core/Markdown/MarkdownModel.cs:20-116]`, `[src/officecli/Handlers/Word/WordHandler.Add.Markdown.cs:32-131]`*

### Word Expansion Mechanics
When executing `add --type markdown` (or aliases `md`, `text`), the engine follows a deferred-save and two-phase rendering strategy to ensure performance across large documents:
1. **Parsing**: Input text (either inline via `--prop markdown=...` or from file via `--prop src=...`) is parsed into a `MarkdownDocument` [src/officecli/Handlers/Word/WordHandler.Add.Markdown.cs:34-48]().
2. **Deferred Persistence**: `DeferSave` is temporarily set to `true` to prevent intermediate document serialization during multi-block loops [src/officecli/Handlers/Word/WordHandler.Add.Markdown.cs:97-98]().
3. **Block Translation**: Blocks are appended sequentially. Inline formatting (`**bold**`, `*italic*`, `` `code` ``, `~~strike~~`, `[text](url)`) is buffered and applied in a second phase to optimize DOM navigation overhead [src/officecli/Handlers/Word/WordHandler.Add.Markdown.cs:60-65]().
4. **Atomicity & Diagnostics**: A snapshot of pre-existing children allows complete rollback if a block expansion fails. Diagnostics such as unsupported properties or missing styles are harvested and reported back [src/officecli/Handlers/Word/WordHandler.Add.Markdown.cs:111-128]().

Help schemas for this feature are documented in `[schemas/help/docx/markdown.json:1-54]()`.

*Sources: `[src/officecli/Core/Markdown/MarkdownParser.cs:30-132]`, `[schemas/help/docx/markdown.json:1-54]`*

---

## 2.9.2 CSV and TSV Import

The `import` command ingests delimited text data into Excel worksheets (.xlsx). It handles automatic delimiter detection, Excel-specific separator declarations, and high-performance row upserting.

### Architecture and Data Flow
* Command Routing: `[src/officecli/CommandBuilder.Import.cs:12-51]()` defines the CLI interface (`import`), handling argument parsing for `--file`, `--stdin`, `--format`, `--delimiter`, `--decimal`, `--header`, and `--start-cell`.
* Spreadsheet Injection: `[src/officecli/Handlers/Excel/ExcelHandler.Import.cs:25-131]()` performs worksheet lookup, coordinate bounds validation against Excel limits (`ExcelMaxRow = 1048576`, `ExcelMaxCol = 16384`) [src/officecli/Handlers/Excel/ExcelHandler.Import.cs:84-95](), and sparse-row indexing.
* Separator Declaration: `[src/officecli/Core/CsvSepDeclaration.cs:17-45]()` scans and strips Excel's legacy `sep=X` header line before parsing row data.

```mermaid
graph TD
    CLI["officecli import [src/officecli/CommandBuilder.Import.cs:27-40]"] --> CB["CommandBuilder.Import [src/officecli/CommandBuilder.Import.cs:40-51]"]
    CB --> SD["CsvSepDeclaration.TryRead() [src/officecli/Core/CsvSepDeclaration.cs:25-44]"]
    SD --> EH["ExcelHandler.Import() [src/officecli/Handlers/Excel/ExcelHandler.Import.cs:25-27]"]
    EH --> BC["Dimension Bounds & Upsert [src/officecli/Handlers/Excel/ExcelHandler.Import.cs:81-116]"]
    BC --> XML["SheetData / Worksheet [src/officecli/Handlers/Excel/ExcelHandler.Import.cs:55-58]"]

    subgraph "Natural Language Space"
        CLI
    end
    subgraph "Code Entity Space"
        CB
        SD
        EH
        BC
        XML
    end
```
*Sources: `[src/officecli/CommandBuilder.Import.cs:12-127]`, `[src/officecli/Handlers/Excel/ExcelHandler.Import.cs:25-131]`, `[src/officecli/Core/CsvSepDeclaration.cs:17-45]`*

### Key Import Rules and Optimizations
* **Delimiter Precedence**: Delimiters are resolved in order of precedence: explicit `--delimiter` flag > file-embedded `sep=X` declaration > `--format` flag (`csv` or `tsv`) > file extension inference > default comma [src/officecli/CommandBuilder.Import.cs:103-127]().
* **Row Upserting**: To prevent duplicate `<row r="N">` corruption, `ExcelHandler.Import` indexes existing rows and performs sorted insertion or reuse rather than appending redundant elements [src/officecli/Handlers/Excel/ExcelHandler.Import.cs:97-118]().
* **DOS Hardening**: Requests exceeding 1,048,576 rows or 16,384 columns (XFD) are rejected immediately prior to DOM manipulation to avoid infinite loops or memory exhaustion [src/officecli/Handlers/Excel/ExcelHandler.Import.cs:81-95]().

*Sources: `[src/officecli/CommandBuilder.Import.cs:12-127]`, `[src/officecli/Handlers/Excel/ExcelHandler.Import.cs:25-131]`, `[src/officecli/Core/CsvSepDeclaration.cs:17-45]`*

---

## 2.9.3 Template-Based Document Creation

OfficeCLI supports generating documents from pre-formatted templates by binding JSON data structures to `{{key}}` placeholders via `[src/officecli/Core/TemplateMerger.cs:19-158]()`.

### JSON Flattening and Placeholder Resolution
1. **Data Parsing**: `TemplateMerger.ParseMergeData()` reads inline JSON strings or `.json` files into a `JsonObject` [src/officecli/Core/TemplateMerger.cs:39-64]().
2. **Two-Pass Flattening**:
   * *Pass 1*: Literal top-level keys take precedence (e.g., `{"a.b": "X"}` matches `{{a.b}}` directly) [src/officecli/Core/TemplateMerger.cs:68-76]().
   * *Pass 2*: Nested objects are flattened into dot-paths (`a.b`) and arrays into bracket notation (`items[0]`, `items[1]`) [src/officecli/Core/TemplateMerger.cs:77-88]().
3. **Format Agnosticism**: The core `TemplateMerger` routine traverses container parts across Word (`.docx`), Excel (`.xlsx`), and PowerPoint (`.pptx`) packages, replacing matched placeholders in text runs and shapes while preserving surrounding formatting.
4. **Safety Enforcement**: The merger refuses to overwrite an existing output path unless the `force` flag is explicitly asserted [src/officecli/Core/TemplateMerger.cs:157-166]().

*Sources: `[src/officecli/Core/TemplateMerger.cs:19-158]`*

---

# Page: PowerPoint Handler (.pptx)

# PowerPoint Handler (.pptx)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/officecli/Core/DrawingEffectsHelper.cs](src/officecli/Core/DrawingEffectsHelper.cs)
- [src/officecli/Core/ElementRollback.cs](src/officecli/Core/ElementRollback.cs)
- [src/officecli/Core/EmuConverter.cs](src/officecli/Core/EmuConverter.cs)
- [src/officecli/Core/RawXmlHelper.cs](src/officecli/Core/RawXmlHelper.cs)
- [src/officecli/Core/WordIndentAliases.cs](src/officecli/Core/WordIndentAliases.cs)
- [src/officecli/Handlers/ExcelHandler.cs](src/officecli/Handlers/ExcelHandler.cs)
- [src/officecli/Handlers/PowerPointHandler.cs](src/officecli/Handlers/PowerPointHandler.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Text.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Text.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Effects.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Effects.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.RunFormat.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.RunFormat.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs](src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Shape.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.Shape.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Table.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.Table.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs](src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.Filters.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.Filters.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.Media.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.Media.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.Notes.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.Notes.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.Resources.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.Resources.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.Shape.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.Shape.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.cs)

</details>



The `PowerPointHandler` is a partial-class system providing comprehensive support for reading, writing, and previewing Microsoft PowerPoint `.pptx` files [src/officecli/Handlers/PowerPointHandler.cs:12-14](). Implementing the `IDocumentHandler` interface [src/officecli/Handlers/PowerPointHandler.cs:12-13](), it exposes a path-based semantic API over the complex OpenXML Presentation Document model. This handler enables AI agents and CLI users to inspect and mutate presentation content, including slides, shapes, placeholders, animations, tables, charts, 3D models, and slide transitions.

Each aspect of the handler’s functionality is organized into focused partial class files, coordinating to parse, build, modify, and preview presentation components with fidelity and performance in mind.

---

## Architecture Overview

To manage the intricate structure of PowerPoint files, the handler subdivides responsibilities into dedicated source files, layered by task:

- **Query Layer:** Implements the path-based `Get()` and `Query()` APIs that traverse slides, shapes, and other elements to produce the uniform `DocumentNode` data model tree [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:18-28]().
- **Mutation Layer:** Supports atomic `Set()` and `Add()` operations for updating or inserting elements across a wide range of types [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:15-16](), [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs:15-18]().
- **Property Management:** Applies detailed shape properties, fills, and effects through dedicated subsystems [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs:13-17]().
- **Animation & Slide Management:** Handles slide animation effects, transitions, and slide lifecycle operations [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:12-16]().
- **HTML Preview Generation:** Renders slides to HTML/CSS/SVG for live previews [src/officecli/Handlers/PowerPointHandler.cs:12-13]().
- **Batch Emitter:** Transcribes a live presentation into a sequence of CLI commands for document reconstruction via `PptxBatchEmitter` [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:19-20]().

The following diagram bridges natural language inputs and CLI commands to the underlying `PowerPointHandler` code entities:

Title: PowerPointHandler System Architecture
```mermaid
graph TD
    subgraph "NaturalLanguage/CLI Space"
        CLI["CLI Command"] --> CLICmd["officecli pptx get/set/add"]
        Path["Target Path"] --> DOMPath["DOM Path: /slide[1]/shape[2]"]
    end

    subgraph "Code Entity Space (PowerPointHandler)"
        PptxHandler["PowerPointHandler.cs"]
        PptxQuery["PowerPointHandler.Query.cs"]
        PptxNodeBuilder["PowerPointHandler.NodeBuilder.cs"]
        PptxAddShape["PowerPointHandler.Add.Shape.cs"]
        PptxSet["PowerPointHandler.Set.cs"]
        PptxShapeProps["PowerPointHandler.ShapeProperties.cs"]
        PptxAnimations["PowerPointHandler.Animations.cs"]
        PptxBatchEmit["PptxBatchEmitter.cs"]
    end

    CLICmd --> PptxHandler
    DOMPath --> PptxQuery
    PptxQuery --> PptxNodeBuilder
    PptxHandler --> PptxAddShape
    PptxHandler --> PptxSet
    PptxSet --> PptxShapeProps
    PptxAddShape --> PptxAnimations
    PptxHandler --> PptxBatchEmit

    PptxNodeBuilder -- "Creates" --> DocumentNode["DocumentNode"]
    PptxSet -- "Updates" --> OpenXmlPresentation["DocumentFormat.OpenXml.Presentation"]
    PptxBatchEmit -- "Generates" --> BatchItems["BatchItems"]
```

**Sources:** [src/officecli/Handlers/PowerPointHandler.cs:12-16](), [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:18-28](), [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:111-118](), [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:15-16](), [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:19-20]()

---

## Core Subsystems

### 3.1. Reading and Querying Slides
This subsystem interprets the presentation package and traverses its OpenXML parts to build a tree of `DocumentNode` instances. The core entrypoint is `Get(string path, int depth = 1)` in `PowerPointHandler.Query.cs`, which normalizes paths and materializes node hierarchies [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:18-25](). Child nodes and containers are built via helper routines in `NodeBuilder.cs` [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:111-118](), resolving placeholder inheritance, theme colors, and layout properties.

For details, see [Reading and Querying Slides](#3.1).

**Sources:** [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:18-28](), [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:111-118]()

---

### 3.2. Modifying Presentations: Set and Add
This subsystem provides a path-driven mutation API for updates (`Set()`) and insertions (`Add()`). Property dictionaries are routed to target elements via `Set()` [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:15-16](), while shape and connector additions are handled by specialized partials like `Add.Shape.cs` and `Add.Misc.cs` [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs:15-18](), [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs:17-22](). It also manages shape IDs, structural movements, and atomic rollbacks.

For details, see [Modifying Presentations: Set and Add](#3.2).

**Sources:** [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:15-16](), [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs:15-18](), [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs:17-22]()

---

### 3.3. Shape Properties, Fill, and Effects
Visual properties, fills, outlines, and effects are managed through `ShapeProperties.cs` and related utility modules. The handler distinguishes between attribute-level run properties and child-level elements [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs:52-64](), supporting shadows, glows, reflections, and raw drawing effects with strict schema ordering [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:94-109]().

For details, see [Shape Properties, Fill, and Effects](#3.3).

**Sources:** [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs:52-64](), [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:94-109]()

---

### 3.4. Animations, Comments, and Slide Management
Temporal sequences, timing trees, and slide-level operations are coordinated across animation and management partials. `PowerPointHandler.Animations.cs` validates animation parameters, durations, classes, and transitions [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:20-52](), while slide lifecycle helpers handle reordering, master/layout bindings, and morph transitions.

For details, see [Animations, Comments, and Slide Management](#3.4).

**Sources:** [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:20-52]()

---

### 3.5. HTML and SVG Preview Generation
The preview subsystem converts presentation models into visual representations via `ViewAsHtml()`, `RenderSlideHtml()`, and `ViewAsSvg()`. It resolves theme colors, placeholder inheritance, and applies layout styles to generate web-compatible previews.

For details, see [HTML and SVG Preview Generation](#3.5).

**Sources:** [src/officecli/Handlers/PowerPointHandler.cs:12-16]()

---

### 3.6. Pptx Batch Emitter (dump)
`PptxBatchEmitter` and its partial classes serialize a live presentation package into a replayable sequence of CLI batch commands (`dump --format batch`) [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:19-79](). It handles resource emission, deferred slide links, and auxiliary parts filtering.

For details, see [Pptx Batch Emitter (dump)](#3.6).

**Sources:** [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:19-79]()

---

## Path Resolution Flow

The handler maps incoming CLI paths to specific OpenXML presentation elements or packaging parts using dedicated resolution patterns.

| Path Pattern | Resolved Element Type | Primary Resolver Method |
| :--- | :--- | :--- |
| `/slide[N]` | `SlidePart` | `GetSlideParts()` [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:100-101]() |
| `/slide[N]/shape[M]` | `Shape` | `ResolveShape()` [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Shape.cs:24-24]() |
| `/slide[N]/group[K]` | `GroupShape` | `ResolveSlideOrGroupAddParent()` [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs:21-21]() |
| `/slidemaster[N]` | `SlideMasterPart` | `TryResolveMasterOrLayoutShapeParent()` [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs:56-58]() |
| `/slidelayout[N]` | `SlideLayoutPart` | `TryResolveMasterOrLayoutShapeParent()` [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs:56-58]() |

Title: PowerPoint Path Resolution Flow
```mermaid
graph LR
    InputPath["Input Path String"] --> Matcher["Path Matcher & Normalizer"]
    Matcher -- "/slide[N]" --> GetSlideParts["GetSlideParts()"]
    Matcher -- "/slide[N]/shape[M]" --> ResolveShape["ResolveShape()"]
    Matcher -- "/slide[N]/group[K]" --> ResolveParent["ResolveSlideOrGroupAddParent()"]
    Matcher -- "/slidemaster[N]" --> ResolveMaster["TryResolveMasterOrLayoutShapeParent()"]
    
    GetSlideParts --> Parts["OpenXML SlidePart"]
    ResolveShape --> Parts
    ResolveParent --> Parts
    ResolveMaster --> Parts
```

**Sources:** [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:100-101](), [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Shape.cs:24-24](), [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs:21-21](), [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs:56-58]()

---

## Summary Table: PowerPointHandler Partial Classes

| File Name | Primary Responsibilities |
| :--- | :--- |
| `PowerPointHandler.cs` | Core class, file streams, modification tracking, shape ID allocation [src/officecli/Handlers/PowerPointHandler.cs:12-144]() |
| `PowerPointHandler.Query.cs` | Path-based `Get()` and `Query()` traversal across slides and metadata [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:16-125]() |
| `PowerPointHandler.NodeBuilder.cs` | `DocumentNode` tree construction, text alignment, effect unrolling [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:14-140]() |
| `PowerPointHandler.Add.Shape.cs` | Shape, textbox, and group container insertions [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs:15-115]() |
| `PowerPointHandler.Set.cs` | Property updates, filter matching, find-and-replace, range operations [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:15-115]() |
| `PowerPointHandler.ShapeProperties.cs` | Run/shape attributes, line styles, underline/strike validation [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs:13-120]() |
| `PowerPointHandler.Animations.cs` | Animation validators, classes, durations, and transitions [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:12-110]() |
| `PptxBatchEmitter.cs` | Presentation-to-Batch command emission and auxiliary tracking [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:19-106]() |

**Sources:** [src/officecli/Handlers/PowerPointHandler.cs:12-144](), [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:16-125](), [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:14-140](), [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs:15-115](), [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:15-115](), [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs:13-120](), [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:12-110](), [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:19-106]()

---

# Page: Reading and Querying Slides

# Reading and Querying Slides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [schemas/help/pptx/theme.json](schemas/help/pptx/theme.json)
- [src/officecli/CommandBuilder.GetQuery.cs](src/officecli/CommandBuilder.GetQuery.cs)
- [src/officecli/Core/AttributeFilter.cs](src/officecli/Core/AttributeFilter.cs)
- [src/officecli/Core/DrawingEffectsHelper.cs](src/officecli/Core/DrawingEffectsHelper.cs)
- [src/officecli/Core/ElementRollback.cs](src/officecli/Core/ElementRollback.cs)
- [src/officecli/Core/EmuConverter.cs](src/officecli/Core/EmuConverter.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Query.RowWhere.cs](src/officecli/Handlers/Excel/ExcelHandler.Query.RowWhere.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Selector.cs](src/officecli/Handlers/Excel/ExcelHandler.Selector.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Text.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Text.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Effects.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Effects.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.Geometry.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.Geometry.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.RunFormat.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.RunFormat.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs](src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.PresetAdjustGuides.cs](src/officecli/Handlers/Pptx/PowerPointHandler.PresetAdjustGuides.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Selector.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Selector.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Shape.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.Shape.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Table.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.Table.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs](src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Theme.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Theme.cs)
- [src/officecli/Handlers/Word/WordHandler.Selector.cs](src/officecli/Handlers/Word/WordHandler.Selector.cs)

</details>



The PowerPoint handler in OfficeCLI presents a comprehensive traversal and querying infrastructure, bridging the OpenXML SDK's hierarchical slide structure with the universal `DocumentNode` data model. This enables users and AI agents to access, filter, and inspect presentation content flexibly.

This page covers the key implementation details in `PowerPointHandler.Query.cs` and `PowerPointHandler.NodeBuilder.cs`, focusing on how presentation data is traversed, queried, and materialized into `DocumentNode` trees.

---

## Core Navigation API: `Get()` and `Query()`

At the user's entry point, two primary read operations exist:

- `Get(string path, int depth = 1)`: Resolves a specific absolute path within the presentation to a single `DocumentNode` or subtree [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:18-19]().
- `Query(string selector)`: Uses a CSS-like selector string to find all matching nodes, returning a flat list of `DocumentNode`s.

### `Get()` Path Resolution
The `Get()` function, defined in `PowerPointHandler.Query.cs`, parses the input path string and resolves it into the corresponding OpenXML elements. It performs several normalization steps:
1. **Casing Normalization**: `NormalizePptxPathSegmentCasing` ensures case-insensitive matching [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:22]().
2. **Cell Path Normalization**: `NormalizeCellPath` handles Excel-style cell references for tables [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:23]().
3. **ID Resolution**: `ResolveIdPath` maps `@id=123` selectors to positional indices [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:24]().
4. **Predicate Resolution**: `ResolveLastPredicates` handles `[last()]` logic [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:25]().

**Key path scopes include:**
- **Root (`/`)**: Returns the `presentation` node with global metadata like slide size (converted via `EmuConverter.FormatEmuPaired`), theme fonts, and core document properties (Title, Author, etc.) [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:26-98]().
- **Slide (`/slide[n]`)**: Targets slide `n` (1-based), extracts slide-level properties, background, header/footer, and transition details [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:100-139]().
- **Slide Master/Layout**: Loads master and layout slides via `TryResolveMasterOrLayoutShapeParent`, supporting forms like `/slidemaster[1]/slidelayout[2]` [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs:56-118]().

### `Query()` Selector Syntax
`Query()` routes through `AttributeFilter.FilterSelector` to find elements matching criteria like `shape[width>5cm]`. For PowerPoint, this is often used for batch operations or content discovery. The `Set` method also uses this filtering engine to dispatch property updates to multiple targets [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:31-52]().

Sources:
- `src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:18-98`
- `src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs:56-118`
- `src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:31-52`

---

## Node Construction: Building `DocumentNode` Trees

`PowerPointHandler.NodeBuilder.cs` focuses on walking OpenXML parts and converting them into rich `DocumentNode` objects.

### Slide Child Nodes Construction
The method `GetSlideChildNodes` enumerates all visual elements on a slide by accessing its `ShapeTree` [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:111-118](). It calls `BuildChildNodesIntoContainer`, which traverses elements in **declared order** to preserve true Z-order stacking, descending into `GroupShape` elements recursively [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:125-144]().

**Element-to-Node Conversion Table:**

| Method | Input OpenXML Type | Features Extracted |
| :--- | :--- | :--- |
| `ShapeToNode` | `Shape` | Position, geometry, text, placeholder info, fill & effects. |
| `TableToNode` | `GraphicFrame` | Rows, columns, cell children, table styles. |
| `PictureToNode` | `Picture` | Blip reference, compression state, alt text. |
| `ChartToNode` | `GraphicFrame` | Chart type, data series, titles. |
| `GroupToNode` | `GroupShape` | Recursive descent into nested shape nodes. |
| `ConnectorToNode` | `ConnectionShape` | Geometry, endpoints, and connected shape IDs. |

### Placeholder Property Inheritance
Shapes referencing layout or master placeholders (e.g., `<p:ph type="title">`) do not always carry local visual properties. The system traverses the inheritance chain (Slide → Layout → Master) to resolve "effective" properties like font size or color [schemas/help/pptx/shape.json:20-25]().

### Text Properties and Placeholder Resolution
Text properties are read from `Drawing.ParagraphProperties` and `Drawing.RunProperties`. `MapTextAlignToFriendly` converts OOXML alignment values to canonical friendly tokens (e.g., "l" to "left") [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:20-31](). `EmitParagraphBreakProps` surfaces properties like `eaLnBrk` (East-Asian line break) and `fontAlgn` to ensure round-tripping of CJK-specific settings [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:40-50]().

Dynamic fields like slide numbers or dates (`<a:fld type="slidenum">`) are identified by `IsDynamicSlideFieldTypeStatic` [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs:128-134](). The `evaluated` property on a `DocumentNode` indicates if all such fields have cached text for rendering [schemas/help/pptx/shape.json:32-37]().

Sources:
- `src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:20-50`
- `src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:111-144`
- `src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs:128-134`

---

## Animation and Timing Tree Correlation

PowerPoint animations are represented in a separate timing structure (`<p:timing>`) that references visual shapes by ID.

### Timing Tree Model
The timing tree binds elements purely by the ID string (`spid`). `GetAnimationTargetSpId` resolves the OOXML ID attribute for shapes, pictures, or groups to correlate them with the timing tree [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:153-161]().

**Animation Validation:**
Properties are validated during reading/writing to ensure schema correctness:
- **Duration/Delay**: Must be non-negative integers in milliseconds [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:54-72]().
- **Repeat**: Supports positive integers or "indefinite" [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:77-86]().
- **Chart Build**: Normalizes aliases like `bySeries` to canonical OOXML tokens like `series` [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:112-137]().

Sources:
- `src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:54-161`

---

## Visual Reconstruction and Effects

### Geometry and Adjustments
OfficeCLI reconstructs preset shape geometry (e.g., `roundRect`, `star5`). It also reads "adjust handles" (`adj`), which control parametric proportions like arrow head size or corner radius via `a:prstGeom/a:avLst` [schemas/help/pptx/shape.json:61-102]().

### Drawing Effects
The handler serializes effects into composite strings. To ensure consistency, hex colors are coerced to 8-digit hex (`#RRGGBBAA`) for shadow and glow effects [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:53-84](). Any unhandled effects are preserved via `effectsRaw` XML passthrough to ensure round-trip fidelity [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:86-109]().

### Custom Geometry Reconstruction
For shapes with custom geometry, the system reads the `a:custGeom` element. This includes parsing `a:pathLst` for paths and `a:gdLst` for guide definitions, allowing for the reconstruction of complex vector shapes.

Sources:
- `src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:53-109`

---

## Diagrams

### Reading and Querying: Data Flow Overview
```mermaid
graph TD
  A["User / AI Agent"] --> B{{"PowerPointHandler.Get(path)"}}
  A --> C{{"PowerPointHandler.Query(selector)"}}

  B --> D["NormalizePptxPathSegmentCasing()"]
  D --> E["ResolveIdPath() / ResolveLastPredicates()"]
  E --> F["PowerPointHandler.NodeBuilder.BuildChildNodesIntoContainer()"]
  
  F --> G["Traverse OpenXML:\nShapeTree / GroupShape"]
  G --> H["Resolve Placeholder Inheritance\n(Layout/Master)"]
  G --> I["GetAnimationTargetSpId()\n(Timing Tree Correlation)"]
  G --> J["Extract Text Properties\n(Paragraphs, Runs, Fields)"]
  G --> K["Reconstruct Custom Geometry"]
  
  F --> L["Materialize DocumentNode Tree"]
  L --> B_Return["Return DocumentNode"]
  
  C --> M["AttributeFilter.FilterSelector()"]
  M --> N["Iterate SlideParts"]
  N --> F
  L --> C_Return["Return List<DocumentNode>"]

  subgraph "PowerPointHandler.Query.cs"
    B
    D
    E
    B_Return
    C_Return
  end

  subgraph "PowerPointHandler.NodeBuilder.cs"
    F
    G
    H
    I
    J
    K
    L
  end
```
**Title:** Reading and Querying Slides: Data Flow Overview
Sources: `src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:18-158]`, `src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:111-144]`, `src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:153-161]`, `src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:20-50]`, `src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs:128-134`

### OpenXML to DocumentNode Mapping
```mermaid
graph TD
  subgraph "OpenXML Element Space"
    OpenXML_Presentation["DocumentFormat.OpenXml.Presentation.Presentation"]
    OpenXML_SlidePart["DocumentFormat.OpenXml.Packaging.SlidePart"]
    OpenXML_Shape["DocumentFormat.OpenXml.Presentation.Shape"]
    OpenXML_GraphicFrame["DocumentFormat.OpenXml.Presentation.GraphicFrame"]
    OpenXML_GroupShape["DocumentFormat.OpenXml.Presentation.GroupShape"]
    OpenXML_ConnectionShape["DocumentFormat.OpenXml.Presentation.ConnectionShape"]
    OpenXML_ParagraphProperties["DocumentFormat.OpenXml.Drawing.ParagraphProperties"]
    OpenXML_RunProperties["DocumentFormat.OpenXml.Drawing.RunProperties"]
    OpenXML_Field["DocumentFormat.OpenXml.Drawing.Field"]
    OpenXML_CustomGeometry["DocumentFormat.OpenXml.Drawing.CustomGeometry"]
  end

  subgraph "OfficeCLI Code Entity Space"
    PowerPointHandler_Get["PowerPointHandler.Get()"]
    PowerPointHandler_NodeBuilder["PowerPointHandler.NodeBuilder.cs"]
    DocumentNode["OfficeCli.Core.DocumentNode"]
    MapTextAlignToFriendly["PowerPointHandler.MapTextAlignToFriendly()"]
    EmitParagraphBreakProps["PowerPointHandler.EmitParagraphBreakProps()"]
    IsDynamicSlideFieldTypeStatic["PowerPointHandler.IsDynamicSlideFieldTypeStatic()"]
    EnsureEightDigitHexForEffect["PowerPointHandler.EnsureEightDigitHexForEffect()"]
  end

  PowerPointHandler_Get --> PowerPointHandler_NodeBuilder
  
  PowerPointHandler_NodeBuilder --> |"ShapeToNode()"| OpenXML_Shape
  PowerPointHandler_NodeBuilder --> |"TableToNode() / ChartToNode()"| OpenXML_GraphicFrame
  PowerPointHandler_NodeBuilder --> |"GroupToNode() (Recursive)"| OpenXML_GroupShape
  PowerPointHandler_NodeBuilder --> |"ConnectorToNode()"| OpenXML_ConnectionShape

  OpenXML_Shape --> DocumentNode
  OpenXML_GraphicFrame --> DocumentNode
  OpenXML_GroupShape --> DocumentNode
  OpenXML_ConnectionShape --> DocumentNode

  OpenXML_ParagraphProperties --> MapTextAlignToFriendly
  OpenXML_ParagraphProperties --> EmitParagraphBreakProps
  OpenXML_RunProperties --> DocumentNode
  OpenXML_Field --> IsDynamicSlideFieldTypeStatic
  OpenXML_CustomGeometry --> DocumentNode

  MapTextAlignToFriendly --> DocumentNode
  EmitParagraphBreakProps --> DocumentNode
  IsDynamicSlideFieldTypeStatic --> DocumentNode
  EnsureEightDigitHexForEffect --> DocumentNode
```
**Title:** OpenXML to DocumentNode Mapping
Sources: `src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:111-144]`, `src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:100-139]`, `src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:20-31]`, `src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:40-50]`, `src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs:128-134]`, `src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:53-84`

---

Sources:
- `src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:18-158`
- `src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:16-144`
- `src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:20-161`
- `src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs:56-134`
- `src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:31-52`
- `schemas/help/pptx/shape.json:20-102`

---

# Page: Modifying Presentations: Set and Add

# Modifying Presentations: Set and Add

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [schemas/help/docx/table-column.json](schemas/help/docx/table-column.json)
- [schemas/help/pptx/table-cell.json](schemas/help/pptx/table-cell.json)
- [schemas/help/pptx/table-column.json](schemas/help/pptx/table-column.json)
- [schemas/help/pptx/table-row.json](schemas/help/pptx/table-row.json)
- [schemas/help/pptx/table.json](schemas/help/pptx/table.json)
- [src/officecli/Core/DrawingEffectsHelper.cs](src/officecli/Core/DrawingEffectsHelper.cs)
- [src/officecli/Core/ElementRollback.cs](src/officecli/Core/ElementRollback.cs)
- [src/officecli/Core/EmuConverter.cs](src/officecli/Core/EmuConverter.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Media.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Media.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Text.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Text.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Effects.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Effects.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.RunFormat.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.RunFormat.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.ShapeId.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.ShapeId.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Mutations.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Mutations.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs](src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Media.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.Media.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Shape.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.Shape.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Table.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.Table.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs](src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs)
- [src/officecli/Handlers/Word/WordHandler.Mutations.cs](src/officecli/Handlers/Word/WordHandler.Mutations.cs)

</details>



## Purpose and Scope

This page details the path-based mutation API for PowerPoint presentations (`.pptx` files) in OfficeCLI. It covers the two core mutation methods exposed by the `PowerPointHandler` class: `Set()` for updating existing elements and `Add()` for inserting new elements. This includes shapes, textboxes, tables, charts, pictures, media, 3D models, zooms, transitions, OLE objects, as well as structural mutations (move, copy, remove), shape ID management, and atomic rollback patterns.

OfficeCLI adopts a path-based addressing scheme resembling XPath for selecting and mutating parts of a PowerPoint file.
- `Set(path, properties)` updates properties on existing elements located by the path.
- `Add(parentPath, type, position, properties)` inserts new elements as children of the parent path.

Sources: [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:15-17](), [src/officecli/Handlers/Pptx/PowerPointHandler.Add.cs:17-19]()

---

## Mutation Overview and Data Flow

The mutation flow begins with path normalization and resolution before properties are applied to the OpenXML DOM. Persistence is managed via `MarkModified()` ensuring transactional safety.

Title: NaturalLanguageToCodeEntitySpace
```mermaid
graph TD
    "NaturalLanguageInput" -->|"CommandBuilder.cs"| CLICommand["CommandBuilder"]
    CLICommand -->|"PowerPointHandler.Set"| SetCore["PowerPointHandler.SetCore"]
    CLICommand -->|"PowerPointHandler.Add"| AddMethod["PowerPointHandler.AddShape"]
    SetCore -->|"PowerPointHandler.Set.cs"| PathNorm["NormalizePptxPathSegmentCasing"]
    PathNorm -->|"PowerPointHandler.Query.cs"| PathResolve["ResolveIdPath"]
    PathResolve -->|"OfficeCli.Core.AttributeFilter"| FilterEngine["AttributeFilter.FilterSelector"]
    FilterEngine -->|"PowerPointHandler.ShapeProperties.cs"| OpenXmlDom["Drawing.RunProperties"]
```
Sources: [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:17-21](), [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs:36-39]()

---

## The Add() API

`Add()` is a multi-dispatch method based on the requested element `type`. It normalizes inputs, resolves the insertion `parentPath`, and delegates per-type insertion logic.

### Supported Types and Dispatch

| Type | Description | Implementation Method |
|-------|-------------|----------------------|
| `slide` | Add a new slide copied from a layout | `AddSlide` |
| `shape`, `textbox` | Add a geometric shape or text box | `AddShape` |
| `picture`, `image`, `img` | Embed an image | `AddPicture` |
| `chart` | Insert a chart | `AddChart` |
| `table` | Add a table | `AddTable` |
| `animation`, `animate` | Add an animation effect | `AddAnimation` |
| `paragraph`, `para` | Add paragraph to text body | `AddParagraph` |
| `run` | Add text run | `AddRun` |
| `zoom`, `slidezoom` | Add slide zoom link | `AddZoom` |
| `3dmodel`, `model3d` | Add a 3D model (GLB) | `AddModel3D` |
| `connector` | Add a connector shape | `AddConnector` |
| `equation` | Add an OMML equation | `AddEquation` |
| `notes`, `note` | Add notes to a slide | `AddNotes` |
| `video`, `audio`, `media` | Add video or audio media | `AddMedia` |
| `group` | Add a group of shapes | `AddGroup` |
| `placeholder`, `ph` | Add a placeholder | `AddPlaceholder` |
| `row`, `tr` | Add a table row | `AddRow` |
| `col`, `column` | Add a table column | `AddColumn` |
| `cell`, `tc` | Add a table cell | `AddCell` |

Sources: [src/officecli/Handlers/Pptx/PowerPointHandler.Add.cs:53-113]()

### Key Add Implementations

#### 1. Adding Shapes and Master/Layout Integration
`AddShape` supports multiple shape containers: slide, slide master, slide layout, or nested groups.
- Resolves parent containers via `TryResolveMasterOrLayoutShapeParent` [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs:43-51]() or group segment matching [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs:61-83]().
- Acquires unique shape IDs via `AcquireShapeId` [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs:118-118]().
- Appends new elements to `insertContainer` (`ShapeTree` or `GroupShape`) [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs:35-41]().

Sources: [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs:15-130](), [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs:56-118]()

#### 2. Adding Connectors and Equations
- `AddConnector` calculates bounding boxes from connected shapes if `from` or `to` IDs are provided [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs:72-93](). Directionality is encoded via `flipH` and `flipV` attributes [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs:94-97]().
- `AddEquation` parses LaTeX/formula strings to OMML using `FormulaParser.ParseLenient` [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Text.cs:42-47]() and wraps them in an `a14:m` element with required namespace declarations [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Text.cs:82-117]().

Sources: [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs:17-112](), [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Text.cs:18-121]()

---

## The Set() API

`Set()` modifies properties on existing elements identified by a normalized path.

### Mutation Flow Inside Set()

1. **Normalize Path**: Canonicalizes casing and resolves IDs via `NormalizePptxPathSegmentCasing` and `ResolveIdPath` [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:19-21]().
2. **Content Filter Routing**: Evaluates selectors containing content filters using `AttributeFilter.FilterSelector` [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:31-42]().
3. **Find and Range Execution**: Routes text search and replace via `ProcessPptFind` or offset-based formatting via `ProcessPptRange` [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:72-112]().
4. **Property Dispatch**: Updates attributes or child nodes on presentation metadata or targeted shape elements [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:125-140]().

Title: SetDispatchFlow
```mermaid
graph TD
    A["SetCore(path, properties)"] --> B{"Is content filter path?"}
    B -- "Yes" --> C["AttributeFilter.FilterSelector"]
    C --> D["Set target paths recursively"]
    B -- "No" --> E{"Has find / range property?"}
    E -- "Yes" --> F["ProcessPptFind or ProcessPptRange"]
    E -- "No" --> G["Resolve SlidePart / Shape / Paragraph / Run"]
    G --> H["SetRunOrShapeProperties"]
```
Sources: [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:15-140]()

---

## Specialized Subsystems

### Animations and Transitions
OfficeCLI validates animation properties before writing to the timing tree.
- `ValidateAnimationClass`: Restricts classes to `entrance`, `exit`, `emphasis`, or `motion` [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:46-52]().
- `ValidateAnimationDuration` / `Delay`: Enforces non-negative integer milliseconds [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:54-73]().
- `NormalizeChartBuild`: Maps aliases like `bySeries` to canonical tokens like `series` [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:112-137]().

Sources: [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:20-155]()

### Shape ID Management and Atomic Rollback
- Shape IDs are allocated uniquely via `AcquireShapeId` within the owning `ShapeTree` [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs:118-118]().
- Mutations are wrapped inside `MarkModified()`, ensuring that exceptions abort incomplete DOM modifications and maintain file integrity prior to persistence.

Sources: [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:15-17](), [src/officecli/Handlers/Pptx/PowerPointHandler.Mutations.cs:16-18]()

---

## Key Code Entities

Title: CodeEntityArchitectureMap
```mermaid
graph LR
    SubSet["PowerPointHandler.Set.cs"] -->|routes| SubSetShape["PowerPointHandler.Set.Shape.cs"]
    SubAdd["PowerPointHandler.Add.cs"] -->|routes| SubAddShape["PowerPointHandler.Add.Shape.cs"]
    SubAddShape -->|uses| Helpers["PowerPointHandler.Helpers.cs"]
    SubSetShape -->|uses| ShapeProps["PowerPointHandler.ShapeProperties.cs"]
    SubSet -->|validates| Animations["PowerPointHandler.Animations.cs"]
```

| File Path | Primary Role |
|---|---|
| `src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs` | Entry point for `Set()`, metadata and path dispatch. |
| `src/officecli/Handlers/Pptx/PowerPointHandler.Add.cs` | Entry point for `Add()`, type dispatch routing. |
| `src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs` | Shape and container creation logic. |
| `src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs` | DrawML properties, fills, lines, and run attributes. |
| `src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs` | Animation validation and timing tree management. |
| `src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs` | Unit parsing and Master/Layout resolution helpers. |

Sources: [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:15-20](), [src/officecli/Handlers/Pptx/PowerPointHandler.Add.cs:15-20](), [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs:15-20](), [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs:11-20](), [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:11-20](), [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs:11-20]()

---

# Page: Shape Properties, Fill, and Effects

# Shape Properties, Fill, and Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [schemas/help/_shared/comment.json](schemas/help/_shared/comment.json)
- [schemas/help/_shared/hyperlink.json](schemas/help/_shared/hyperlink.json)
- [schemas/help/docx/hyperlink.json](schemas/help/docx/hyperlink.json)
- [schemas/help/pptx/comment.json](schemas/help/pptx/comment.json)
- [schemas/help/pptx/hyperlink.json](schemas/help/pptx/hyperlink.json)
- [schemas/help/pptx/run.json](schemas/help/pptx/run.json)
- [schemas/help/xlsx/comment.json](schemas/help/xlsx/comment.json)
- [schemas/help/xlsx/hyperlink.json](schemas/help/xlsx/hyperlink.json)
- [src/officecli/Core/DrawingEffectsHelper.cs](src/officecli/Core/DrawingEffectsHelper.cs)
- [src/officecli/Core/ElementRollback.cs](src/officecli/Core/ElementRollback.cs)
- [src/officecli/Core/EmuConverter.cs](src/officecli/Core/EmuConverter.cs)
- [src/officecli/Core/ExcelStyleManager.cs](src/officecli/Core/ExcelStyleManager.cs)
- [src/officecli/Core/ParseHelpers.cs](src/officecli/Core/ParseHelpers.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Text.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Text.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Background.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Background.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Comments.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Comments.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Effects.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Effects.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Fill.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Fill.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.RunFormat.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.RunFormat.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Hyperlinks.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Hyperlinks.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs](src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Shape.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.Shape.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Table.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.Table.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs](src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs)

</details>



This page provides a technical deep dive into how OfficeCLI applies visual properties, fills, and effects to shapes and text runs within PowerPoint presentations. The system leverages a set of partial classes and shared utilities (`ShapeProperties.cs`, `Fill.cs`, `Background.cs`, `Effects.cs`, `Hyperlinks.cs`, and `DrawingEffectsHelper.cs`) to bridge high-level property dictionaries to complex OpenXML element trees.

## Overview of Property Application

Property application in `PowerPointHandler` is primarily managed through `SetRunOrShapeProperties` [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs:137-138](). This function iterates through a dictionary of key-value pairs and dispatches them to specialized handlers for text, fonts, colors, fills, effects, and geometric transformations.

The data flow from natural language CLI or AI agent input to OpenXML elements follows layered dispatch and validation to preserve atomicity and schema compliance.

### Property Dispatch Architecture

Title: "Property Dispatch Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Input["Property Dictionary (e.g., 'fill': 'FF0000', 'shadow': '000000-5-45-10-50')"]
    end

    subgraph "CodeEntitySpace_PowerPointHandler"
        Dispatch["SetRunOrShapeProperties()"]
        FillHandler["ApplyShapeFill()"]
        EffectsHandler["ApplyShapeShadow / ApplyGlow / ApplyReflection"]
        TextHandler["SetRunOrShapeProperties: Run/Para properties"]
        HyperlinkHandler["ApplyRunHyperlink() / ApplyShapeHyperlink()"]
    end

    subgraph "OpenXMLSpace"
        SolidFill["a:solidFill"]
        GradientFill["a:gradFill"]
        BlipFill["a:blipFill (Image)"]
        OuterShadow["a:outerShdw"]
        Glow["a:glow"]
        Reflection["a:reflection"]
        RunProps["a:rPr (TextCharacterProperties)"]
        ShapeProps["p:spPr (ShapeProperties)"]
        HyperlinkEl["a:hlinkClick"]
    end

    Input --> Dispatch
    Dispatch -- "key: 'fill'" --> FillHandler
    Dispatch -- "key: 'shadow' / 'glow' / 'reflection' / 'softEdge'" --> EffectsHandler
    Dispatch -- "text properties (bold, color, size, etc.)" --> TextHandler
    Dispatch -- "key: 'link'/ 'tooltip'" --> HyperlinkHandler
    
    FillHandler --> ShapeProps
    EffectsHandler --> ShapeProps
    TextHandler --> RunProps
    HyperlinkHandler --> HyperlinkEl
    HyperlinkEl -.-> SlidePartHyperlinkRelationship[("SlidePart's HyperlinkRelationship")]
```

Sources: [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs:137-250](), [src/officecli/Handlers/Pptx/PowerPointHandler.Fill.cs:14-60](), [src/officecli/Handlers/Pptx/PowerPointHandler.Effects.cs:10-130](), [src/officecli/Handlers/Pptx/PowerPointHandler.Hyperlinks.cs:14-55]()

---

## Fills and Backgrounds

OfficeCLI supports several fill types for shapes and slides, including solid colors, gradients, image (blip) fills, and no fill. These are implemented mainly in `PowerPointHandler.Fill.cs` and `PowerPointHandler.Background.cs`.

### Shape Fill Application

The `ApplyShapeFill` method supports:

- **Solid fill** with a hex or theme color.
- **Gradient fill** with 2 or 3 stops and optional angle.
- **Image fill** using Blip and BlipFill with brightness and contrast adjustments.
- **No fill** to remove existing fills.

The fill element is inserted into the `ShapeProperties` (`spPr`) in a strict schema order: `xfrm` → `prstGeom`/`custGeom` → `fill` → `ln` → `effectLst` [src/officecli/Handlers/Pptx/PowerPointHandler.Fill.cs:14-34]().

### Color Resolution

Colors are parsed by `DrawingColorBuilder.BuildColorElement` [src/officecli/Handlers/Pptx/PowerPointHandler.Fill.cs:40-41]() which builds appropriate OpenXML `a:` namespace elements:

| Input Type | Example | Resulting Element | Notes |
| :--- | :--- | :--- | :--- |
| Hex RGB | `FF0000` | `a:srgbClr` | Supports 8-digit hex for alpha [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:60-84]() |
| Theme name | `accent1` | `a:schemeClr` | Supports modifiers like `+lumMod` [src/officecli/Handlers/Pptx/PowerPointHandler.Fill.cs:75-90]() |
| System Color| `window` | `a:sysClr` | Resolves to `lastClr` for round-trip [src/officecli/Handlers/Pptx/PowerPointHandler.Fill.cs:111-120]() |
| Preset Color| `black` | `a:prstClr` | Resolves to named-color hex or raw name [src/officecli/Handlers/Pptx/PowerPointHandler.Fill.cs:121-129]() |
| None | `none` | `a:noFill` | Clears existing fill elements |

Sources: [src/officecli/Handlers/Pptx/PowerPointHandler.Fill.cs:40-93](), [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:60-84](), [src/officecli/Handlers/Pptx/PowerPointHandler.Fill.cs:108-142]()

### Slide Backgrounds

Slide background handling differs as backgrounds reside inside `CommonSlideData` [src/officecli/Handlers/Pptx/PowerPointHandler.Background.cs:90-91](). The method `ApplyBackground` allows solid colors, gradients, image fills, and clearing backgrounds on slides, slide layouts, or masters.

- **Atomicity**: Builds the background element before removing old backgrounds to ensure the document isn't left in a corrupt state on validation failure [src/officecli/Handlers/Pptx/PowerPointHandler.Background.cs:93-96]().
- **Local Images**: Rejects HTTP/HTTPS URLs to force local image path usage, avoiding network dependencies during mutation [src/officecli/Handlers/Pptx/PowerPointHandler.Background.cs:111-115]().
- **Mutation**: `MaybeMutateExistingBackgroundImage` updates image properties (alpha, scale, mode) in-place if the image itself hasn't changed [src/officecli/Handlers/Pptx/PowerPointHandler.Background.cs:37-45]().

Sources: [src/officecli/Handlers/Pptx/PowerPointHandler.Background.cs:15-180]()

---

## Visual Effects

Effects such as shadows, glows, reflections, and soft edges are applied to shapes’ or runs’ effect lists.

### Effect Properties Mapping

| Effect | CLI Property | OOXML Element | Implementation Detail |
| :--- | :--- | :--- | :--- |
| Shadow | `shadow` | `a:outerShdw` | Parses `color-blur-angle-dist-opacity` [src/officecli/Handlers/Pptx/PowerPointHandler.Effects.cs:13-35]() |
| Glow | `glow` | `a:glow` | Radius in points, alpha in opacity [src/officecli/Handlers/Pptx/PowerPointHandler.Effects.cs:39-65]() |
| Reflection | `reflection` | `a:reflection` | Supports presets (tight, half, full) [src/officecli/Handlers/Pptx/PowerPointHandler.Effects.cs:91-135]() |
| Soft Edge | `softEdge` | `a:softEdge` | Radius converted to EMU [src/officecli/Handlers/Pptx/PowerPointHandler.Effects.cs:139-148]() |

### DrawingEffectsHelper Utility

The `DrawingEffectsHelper` shared utility (used by PPTX and XLSX) centralizes the creation of complex effect elements [src/officecli/Core/DrawingEffectsHelper.cs:1-50](). It handles the mapping of standard CLI string specs into the nested child elements (like `a:srgbClr` or `a:schemeClr`) required by effect definitions.

Sources: [src/officecli/Handlers/Pptx/PowerPointHandler.Effects.cs:1-166](), [src/officecli/Core/DrawingEffectsHelper.cs:1-50]()

---

## Text Properties and Hyperlinks

### Run and Paragraph Formatting

Formatting can be targeted at the shape level (applying to all text) or specific runs/paragraphs via DOM paths like `/slide[1]/shape[2]/p[1]/r[1]` [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Shape.cs:18-22]().

- **Run Property Attributes**: Simple attributes like `sz` (size), `b` (bold), `i` (italic), and `u` (underline) are validated against schema-defined sets before application [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs:58-90]().
- **Character Property Cloning**: `CopyCharacterProps` [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Shape.cs:76-83]() is used to sync properties between `a:rPr` and `a:endParaRPr` to ensure consistent formatting even in empty paragraphs.
- **East Asian Support**: The system emits `eaLnBrk` and `fontAlgn` [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:34-51]() to support CJK text wrapping and alignment.

### Hyperlink Handling

Hyperlinks are managed via `ApplyRunHyperlink` and `ApplyShapeHyperlink`.

- **Resolution**: `ResolveHyperlinkTarget` converts strings like `nextslide`, `firstslide`, or `https://...` into appropriate `HyperlinkRelationship` types [src/officecli/Handlers/Pptx/PowerPointHandler.Hyperlinks.cs:60-118]().
- **Persistence**: Hyperlinks are stored in the `SlidePart`'s relationship collection, and the resulting `rId` is stamped onto the `a:hlinkClick` element [src/officecli/Handlers/Pptx/PowerPointHandler.Hyperlinks.cs:120-138]().

### Hyperlink Entity Relationship Diagram

Title: "Hyperlink Relationship Model"
```mermaid
graph LR
    subgraph "SlidePart_XML_Rels"
        Rel["HyperlinkRelationship (rId)"]
    end

    subgraph "ShapeXML_slideN_xml"
        Shape["p:sp"]
        TextBody["p:txBody"]
        Run["a:r"]
        RunProps["a:rPr"]
        HyperlinkEl["a:hlinkClick (r:id='rId')"]
    end

    Shape --> TextBody
    TextBody --> Run
    Run --> RunProps
    RunProps --> HyperlinkEl
    HyperlinkEl -.-> Rel
```

Sources: [src/officecli/Handlers/Pptx/PowerPointHandler.Hyperlinks.cs:14-140](), [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Shape.cs:21-69]()

---

## Summary of Key Classes

| Class/Partial File | Role |
| :--- | :--- |
| `PowerPointHandler.ShapeProperties.cs` | Dispatcher for all shape/run visual attributes [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs:1-120](). |
| `PowerPointHandler.Fill.cs` | Logic for solid, gradient, and blip fills [src/officecli/Handlers/Pptx/PowerPointHandler.Fill.cs:1-140](). |
| `PowerPointHandler.Background.cs` | Slide-level background management [src/officecli/Handlers/Pptx/PowerPointHandler.Background.cs:1-180](). |
| `PowerPointHandler.Effects.cs` | Shadow, Glow, Reflection, and Soft Edge application [src/officecli/Handlers/Pptx/PowerPointHandler.Effects.cs:1-166](). |
| `PowerPointHandler.Hyperlinks.cs` | Relationship-based hyperlink management [src/officecli/Handlers/Pptx/PowerPointHandler.Hyperlinks.cs:1-140](). |
| `DrawingColorBuilder.cs` | Shared utility for building `a:srgbClr` and `a:schemeClr`. |
| `ExcelStyleManager.cs` | Manages cell styles (font, fill, border) for Excel spreadsheets [src/officecli/Core/ExcelStyleManager.cs:36-74](). |

Sources: [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs:1-120](), [src/officecli/Handlers/Pptx/PowerPointHandler.Fill.cs:1-140](), [src/officecli/Handlers/Pptx/PowerPointHandler.Background.cs:1-180](), [src/officecli/Handlers/Pptx/PowerPointHandler.Effects.cs:1-166](), [src/officecli/Handlers/Pptx/PowerPointHandler.Hyperlinks.cs:1-140](), [src/officecli/Core/ExcelStyleManager.cs:36-74]()

---

# Page: Animations, Comments, and Slide Management

# Animations, Comments, and Slide Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ppt/transitions/transitions-bands.md](examples/ppt/transitions/transitions-bands.md)
- [examples/ppt/transitions/transitions-basic.md](examples/ppt/transitions/transitions-basic.md)
- [examples/ppt/transitions/transitions-directional.md](examples/ppt/transitions/transitions-directional.md)
- [examples/ppt/transitions/transitions-dynamic.md](examples/ppt/transitions/transitions-dynamic.md)
- [examples/ppt/transitions/transitions-dynamic.pptx](examples/ppt/transitions/transitions-dynamic.pptx)
- [examples/ppt/transitions/transitions-dynamic.sh](examples/ppt/transitions/transitions-dynamic.sh)
- [examples/ppt/transitions/transitions-modern.md](examples/ppt/transitions/transitions-modern.md)
- [examples/ppt/transitions/transitions-modern.pptx](examples/ppt/transitions/transitions-modern.pptx)
- [examples/ppt/transitions/transitions-modern.sh](examples/ppt/transitions/transitions-modern.sh)
- [examples/ppt/transitions/transitions-morph.md](examples/ppt/transitions/transitions-morph.md)
- [examples/ppt/transitions/transitions-random.md](examples/ppt/transitions/transitions-random.md)
- [examples/ppt/transitions/transitions-shapes.md](examples/ppt/transitions/transitions-shapes.md)
- [examples/ppt/transitions/transitions-shapes.pptx](examples/ppt/transitions/transitions-shapes.pptx)
- [examples/ppt/transitions/transitions-shapes.sh](examples/ppt/transitions/transitions-shapes.sh)
- [examples/ppt/transitions/transitions-timing.md](examples/ppt/transitions/transitions-timing.md)
- [schemas/help/docx/toc.json](schemas/help/docx/toc.json)
- [schemas/help/pptx/notes.json](schemas/help/pptx/notes.json)
- [schemas/help/pptx/slide.json](schemas/help/pptx/slide.json)
- [schemas/help/pptx/slidelayout.json](schemas/help/pptx/slidelayout.json)
- [schemas/help/pptx/slidemaster.json](schemas/help/pptx/slidemaster.json)
- [schemas/help/pptx/transition.json](schemas/help/pptx/transition.json)
- [schemas/help/xlsx/sheet.json](schemas/help/xlsx/sheet.json)
- [src/officecli/Handlers/Excel/ExcelHandler.Set.RowsCols.cs](src/officecli/Handlers/Excel/ExcelHandler.Set.RowsCols.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Set.Sheet.cs](src/officecli/Handlers/Excel/ExcelHandler.Set.Sheet.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Slide.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Slide.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.Path.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.Path.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Notes.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Notes.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Resolve.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Resolve.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Slide.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.Slide.cs)

</details>



## Purpose and Scope

This page documents the technical implementation of PowerPoint animations, modern threaded comments, speaker notes, and slide-level lifecycle operations within the `PowerPointHandler` partial-class system of OfficeCLI. It covers how entrance/exit/emphasis effects are compiled into OpenXML timing trees, how speaker notes and modern threaded comments are structured, and how slide masters, layouts, advanced transitions (including Morph), and bulk slide operations are managed.

---

## Animation System

The animation system compiles user animation requests into OpenXML's complex animation timing tree located under a presentation slide's `<p:timing>` element. Effects include shape entrance, exit, and emphasis animations, motion paths, and chart build behaviors [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:14-160]().

### Animation Property Validation and Normalization

Robust validation prevents malformed animation blocks and schema corruption. Dedicated validators check properties before insertion:
- **Animation Classes**: Restricted to `"entrance"`, `"exit"`, `"emphasis"`, and `"motion"` [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:20-21]().
- **Duration and Delay**: Must be non-negative integers representing milliseconds [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:54-72]().
- **Repeat Count**: Accepts positive integer strings or `"indefinite"` [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:77-86]().
- **Chart Builds**: Validates build types such as `"asWhole"`, `"series"`, `"category"`, `"seriesEl"`, and `"categoryEl"` via `NormalizeChartBuild` [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:112-146]().

### Timing Tree Construction

When an animation is attached, `EnsureTimingTree` verifies that the slide contains a valid `<p:timing>` structure. Timing nodes are wrapped using OpenXML SDK classes such as `CommonTimeNode`, `ParallelTimeNode`, and `SequenceTimeNode`, targeting the primary click sequence (`<p:seq>` with node type `"click"`).

### Animation and Transition Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_ANIM["Set('/slide[1]/shape[1]', '--prop animation=entrance-fade-500')"]
        NL_TRANS["Set('/slide[1]', '--prop transition=morph')"]
    end

    subgraph "Code Entity Space (PowerPointHandler)"
        VAL["ValidateAnimationProperties() [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:20-97]()"]
        ENS["EnsureTimingTree() [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:14-50]()"]
        ADD_ANIM["AddAnimation() [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:153-220]()"]
        APP_TRANS["ApplyTransition() [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Slide.cs:286-350]()"]
        
        subgraph "OpenXML Presentation Elements"
            TIMING["p:timing"]
            SEQ["p:seq (Click)"]
            TRNS["p:transition"]
        end
    end

    NL_ANIM --> VAL
    VAL --> ENS
    ENS --> ADD_ANIM
    ADD_ANIM --> TIMING
    TIMING --> SEQ

    NL_TRANS --> APP_TRANS
    APP_TRANS --> TRNS
```
Sources: [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:14-220](), [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Slide.cs:286-350]()

---

## Modern Threaded Comments

OfficeCLI implements modern threaded comments in PowerPoint via `PowerPointHandler.ModernComments.cs`. These are stored inside dedicated `PowerPointCommentPart` elements linked to slide parts, referencing authors managed by the presentation's `CommentAuthorsPart`.

- **Threading**: Supports parent-child relationships via the `parent` property to form discussion threads.
- **Positioning**: Anchored using coordinate properties (`x` and `y`) mapped to slide geometry.
- **Author Resolution**: Automatically provisions or locates entries in the `CommentAuthorsPart` corresponding to the `--prop author=...` argument.

Sources: [src/officecli/Handlers/Pptx/PowerPointHandler.Add.cs:103-104]()

---

## Speaker Notes Implementation

Speaker notes are maintained inside a `NotesSlidePart` associated with each individual slide. The system provides robust lookup and text manipulation helpers to handle varying placeholder configurations across different template generators.

### Finding and Mutating Notes

Because legacy decks and third-party generators (such as `python-pptx`) occasionally assign arbitrary index attributes to notes body placeholders, OfficeCLI identifies the notes body strictly by its placeholder type (`PlaceholderValues.Body`) rather than relying on a hardcoded index [src/officecli/Handlers/Pptx/PowerPointHandler.Notes.cs:15-26]().

- **`FindNotesBodyShape(ShapeTree? spTree)`**: Locates the first shape carrying `PlaceholderValues.Body` [src/officecli/Handlers/Pptx/PowerPointHandler.Notes.cs:24-25]().
- **`GetNotesText(NotesSlidePart notesPart)`**: Aggregates text from all body paragraphs across one or more notes body shapes [src/officecli/Handlers/Pptx/PowerPointHandler.Notes.cs:47-57]().
- **`SetNotesText(NotesSlidePart notesPart, string text)`**: Clears redundant body placeholders, provisions a notes shape if none exists with a collision-free shape ID, and populates the text paragraphs [src/officecli/Handlers/Pptx/PowerPointHandler.Notes.cs:89-137]().
- **`ApplyNotesDirection(NotesSlidePart notesPart, string value)`**: Applies RTL or LTR paragraph properties (`<a:pPr rtl="1"/>`) and body properties (`rtlCol="1"`) for Arabic and Hebrew review support [src/officecli/Handlers/Pptx/PowerPointHandler.Notes.cs:140-148]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_NOTES["Set('/slide[1]/notes', '--prop text=SpeakerNotes --prop direction=rtl')"]
    end

    subgraph "Code Entity Space (PowerPointHandler.Notes.cs)"
        SET_NOTES["SetNotesByPath() [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Slide.cs:18-64]()"]
        FIND_BODY["FindNotesBodyShape() [src/officecli/Handlers/Pptx/PowerPointHandler.Notes.cs:24-25]()"]
        SET_TEXT["SetNotesText() [src/officecli/Handlers/Pptx/PowerPointHandler.Notes.cs:89-137]()"]
        SET_DIR["ApplyNotesDirection() [src/officecli/Handlers/Pptx/PowerPointHandler.Notes.cs:140-148]()"]
        
        subgraph "OpenXML Package Parts"
            NSP["NotesSlidePart"]
            NSLIDE["p:notesSlide"]
            SP_TREE["p:cSld/p:spTree"]
        end
    end

    NL_NOTES --> SET_NOTES
    SET_NOTES --> FIND_BODY
    FIND_BODY --> SET_TEXT
    SET_TEXT --> SET_DIR
    SET_DIR --> NSP
    NSP --> NSLIDE
    NSLIDE --> SP_TREE
```
Sources: [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Slide.cs:18-64](), [src/officecli/Handlers/Pptx/PowerPointHandler.Notes.cs:15-148]()

---

## Slide and Master Management

Slide-level operations govern the presentation lifecycle: adding, removing, reordering, and modifying slide masters and layouts.

### Slide Lifecycle Operations

| Operation | Command Verb / API | Implementation Details |
|-----------|--------------------|------------------------|
| **Add Slide** | `Add('/slide')` | Creates a new `SlidePart`, binds a resolved `SlideLayoutPart`, provisions default shape trees, and parses shorthand title/text properties [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Slide.cs:13-125]() |
| **Remove Slide** | `Remove('/slide[N]')` | Deletes the `SlidePart` and unregisters its entry from the presentation's `SlideIdList` |
| **Reorder Slides**| `Move` / `Swap` | Manipulates sequence entries within the presentation `SlideIdList` |
| **Slide Masters** | `Get`/`Set` `/slidemaster[N]` | Accesses slide master definitions and master-level background shapes [schemas/help/pptx/slidemaster.json]() |
| **Slide Layouts** | `Get`/`Set` `/slidelayout[M]` | Accesses layout definitions, layout types, and default placeholder bindings [schemas/help/pptx/slidelayout.json]() |

### Master and Layout Mutation

Properties on slide masters and layouts can be updated via path selectors such as `/slidemaster[N]` or `/slidelayout[M]`, or their nested shape containers [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Slide.cs:66-100]().
- **`SetMasterShapeByPath`**: Resolves master or layout parts by positional index and dispatches updates to their underlying shape trees or background properties [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Slide.cs:66-100]().
- **Path Normalization**: `NormalizePptxPathSegmentCasing` ensures segment identifiers like `/SLIDEMASTER[1]/SHAPE[2]` normalize correctly to lowercase matching patterns [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.Path.cs:30-38]().

Sources: [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Slide.cs:13-125](), [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Slide.cs:66-142](), [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.Path.cs:30-38]()

---

## Advanced Transitions and Slide Properties

Slide transitions and timing configurations are governed by slide-level attributes and transition elements [schemas/help/pptx/transition.json]().

- **Transition Shorthand**: OfficeCLI supports combined tokens such as `transition=push-right-1500`, which encodes type, direction, and duration in a single string [schemas/help/pptx/transition.json:8-10]().
- **Morph Transitions**: When `transition=morph` is applied, `AutoPrefixMorphNames` automatically stamps matching shape identifiers (`!!`) to establish cross-slide shape continuity [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Slide.cs:103-108]().
- **Auto-Advance**: Controlled via `advanceTime` (milliseconds) and `advanceClick` (boolean flags) stored on the slide element [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Slide.cs:109-112]().

Sources: [schemas/help/pptx/transition.json:1-16](), [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Slide.cs:103-112]()

---

# Page: HTML and SVG Preview Generation

# HTML and SVG Preview Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/officecli/CommandBuilder.Check.cs](src/officecli/CommandBuilder.Check.cs)
- [src/officecli/CommandBuilder.Raw.cs](src/officecli/CommandBuilder.Raw.cs)
- [src/officecli/Core/Chart/ChartSvgRenderer.cs](src/officecli/Core/Chart/ChartSvgRenderer.cs)
- [src/officecli/Core/TableStyles/Families/DarkStyle1.cs](src/officecli/Core/TableStyles/Families/DarkStyle1.cs)
- [src/officecli/Core/TableStyles/Families/DarkStyle2.cs](src/officecli/Core/TableStyles/Families/DarkStyle2.cs)
- [src/officecli/Core/TableStyles/Families/LightStyle1.cs](src/officecli/Core/TableStyles/Families/LightStyle1.cs)
- [src/officecli/Core/TableStyles/Families/LightStyle2.cs](src/officecli/Core/TableStyles/Families/LightStyle2.cs)
- [src/officecli/Core/TableStyles/Families/LightStyle3.cs](src/officecli/Core/TableStyles/Families/LightStyle3.cs)
- [src/officecli/Core/TableStyles/Families/MediumStyle1.cs](src/officecli/Core/TableStyles/Families/MediumStyle1.cs)
- [src/officecli/Core/TableStyles/Families/MediumStyle2.cs](src/officecli/Core/TableStyles/Families/MediumStyle2.cs)
- [src/officecli/Core/TableStyles/Families/MediumStyle3.cs](src/officecli/Core/TableStyles/Families/MediumStyle3.cs)
- [src/officecli/Core/TableStyles/Families/MediumStyle4.cs](src/officecli/Core/TableStyles/Families/MediumStyle4.cs)
- [src/officecli/Core/TableStyles/Families/ThemedStyle1.cs](src/officecli/Core/TableStyles/Families/ThemedStyle1.cs)
- [src/officecli/Core/TableStyles/Families/ThemedStyle2.cs](src/officecli/Core/TableStyles/Families/ThemedStyle2.cs)
- [src/officecli/Core/TableStyles/TableStyleResolver.cs](src/officecli/Core/TableStyles/TableStyleResolver.cs)
- [src/officecli/Core/TableStyles/TableStyleTypes.cs](src/officecli/Core/TableStyles/TableStyleTypes.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.CheckOverflow.cs](src/officecli/Handlers/Excel/ExcelHandler.CheckOverflow.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Charts.cs](src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Charts.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Pictures.cs](src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Pictures.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Shapes.cs](src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Shapes.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs](src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Charts.cs](src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Charts.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Css.cs](src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Css.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Shapes.cs](src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Shapes.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Tables.cs](src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Tables.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Text.cs](src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Text.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.cs](src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.StyleList.cs](src/officecli/Handlers/Pptx/PowerPointHandler.StyleList.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.SvgPreview.cs](src/officecli/Handlers/Pptx/PowerPointHandler.SvgPreview.cs)
- [src/officecli/Handlers/Pptx/SpacingPercentExtensions.cs](src/officecli/Handlers/Pptx/SpacingPercentExtensions.cs)
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Charts.cs](src/officecli/Handlers/Word/WordHandler.HtmlPreview.Charts.cs)
- [src/officecli/Resources/preview.css](src/officecli/Resources/preview.css)
- [src/officecli/Resources/preview.js](src/officecli/Resources/preview.js)

</details>



The HTML and SVG preview pipeline in OfficeCLI converts OpenXML presentation, spreadsheet, and document packages into high-fidelity, self-contained visual representations. This page details the implementation of `ViewAsHtml()`, `RenderSlideHtml()`, `ViewAsSvg()`, shape/table/chart/text rendering, theme color resolution, placeholder inheritance, `TableStyleResolver` built-in styles, and frontend assets (`preview.css`/`preview.js`).

## Overview of the Preview Pipeline

OfficeCLI generates previews by traversing the underlying OpenXML parts and translating structures into absolute-positioned HTML containers, embedded SVGs, and inline CSS. The primary entry points across handlers are:

*   **`PowerPointHandler.ViewAsHtml()`**: Produces a multi-slide presentation preview with a sidebar, thumbnail navigation, responsive scaling, and speaker notes. It utilizes `InvariantCultureScope` to enforce dot-decimal formatting across all culture configurations [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.cs:72-79]().
*   **`ExcelHandler.ViewAsHtml()`**: Generates a grid-based spreadsheet view with sheet tabs, style arrays, and overlapping chart overlays [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs:151-153]().
*   **`WordHandler.ViewAsHtml()`**: Renders sequential document flows, paragraph styling cascades, and tables.

### Data Flow and Transformation

1.  **Theme Resolution**: Document-level color schemes (accents, text, hyperlinks) are resolved via `ResolveThemeColorMap()` in PowerPoint [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.cs:90]() and `GetExcelThemeColors()` / `ResolveThemeColor()` in Excel [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs:67-117]().
2.  **Coordinate Transformation**: English Metric Units (EMUs) are converted to points (`pt`) using `Units.EmuToPt()` for absolute CSS positioning [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Shapes.cs:134-143]().
3.  **Placeholder Inheritance**: When a shape lacks explicit geometry, `SlideComposition.ResolveInheritedPosition()` traverses layout and master placeholder hierarchies [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Shapes.cs:93-104]().
4.  **Resource Embedding**: Media assets are converted to base64 data URIs via `BlipToDataUri()` and helper methods [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Css.cs:48]().

Sources:
* [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.cs:72-90]()
* [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs:67-153]()
* [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Shapes.cs:93-143]()

## Component Rendering Logic

### Shape and CSS Rendering
Shapes are mapped to HTML `<div>` elements with specific property evaluations:
*   **Fill Resolution**: `GetShapeFillCss()` handles `solidFill`, `gradFill`, and `blipFill` (images supporting tiling, scaling, stretch insets, and `srcRect` crops) [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Css.cs:23-120]().
*   **Hyperlinks**: External URLs are wrapped in `<a>` anchors after validation through `Core.HyperlinkUriValidator.IsSafeScheme()` to block script injection [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Shapes.cs:45-73]().
*   **Zero-Thickness Lines**: Collapsed dimensions (`cx == 0` or `cy == 0`) with outlines or preset lines (`prst="line"`) are routed to `RenderConnector()` to preserve vector line semantics [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Shapes.cs:25-38](), [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Shapes.cs:110-125]().

Sources:
* [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Css.cs:23-120]()
* [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Shapes.cs:25-125]()

### Text and Font Handling
*   **Autofit**: Shapes utilizing `spAutoFit` are assigned `min-height` and `height:auto` rules to prevent text clipping [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Shapes.cs:127-135]().
*   **CJK Fallback**: `ResolveDocCjkFallback()` and `ResolveDocCjkFallbackStatic()` inspect theme font schemes (`EastAsianFont`) to construct locale-aware CSS font-family fallback chains [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.cs:23-65]().
*   **Paragraph Properties**: `RenderTextBody()` processes `NormalAutoFit` font scaling, line-spacing reductions, and default tab intervals (`defTabSz`) [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Text.cs:36-59]().

Sources:
* [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Shapes.cs:127-135]()
* [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.cs:23-65]()
* [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Text.cs:36-59]()

### Table Rendering and Styles
*   **TableStyleResolver**: PowerPoint tables leverage `TableStyleResolver` to apply 74 built-in style families (e.g., `DarkStyle1`, `MediumStyle4`), computing cell-level fills, text colors, and borders according to banding and header configuration flags [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Tables.cs:55-60](). `TableStyleResolver.Resolve()` delegates to family-specific builders like `ThemedStyle1.Build()` or `DarkStyle2.Build()` [src/officecli/Core/TableStyles/TableStyleResolver.cs:48-63](), applying region merge rules [src/officecli/Core/TableStyles/TableStyleResolver.cs:70-125]().
*   **Geometry & Auto-Grow**: Tables evaluate row heights (`TableRow.Height`) and grid widths (`TableGrid`), expanding dynamically beyond the declared graphic frame `cy` bounds when necessary [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Tables.cs:36-54]().

Sources:
* [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Tables.cs:36-60]()
* [src/officecli/Core/TableStyles/TableStyleResolver.cs:48-125]()

### Chart Infrastructure and SVG Rendering
Charts are rendered into SVGs using `ChartSvgRenderer`:
*   **Extraction**: `ExtractChartInfo()` (for standard `c:chart`) and `ExtractCxChartInfo()` (for Office 2016 extended chart types like histograms and sunbursts) parse chart components into a unified `ChartInfo` model [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Charts.cs:49-70]().
*   **Theming**: `ChartSvgRenderer.BuildThemeAccentColors()` derives series colors from theme accents, generating shade variants for cyclic series coloring [src/officecli/Core/Chart/ChartSvgRenderer.cs:38-55]().
*   **Excel Overlays**: Excel charts are rendered as absolute overlay cards positioned via `TwoCellAnchor` coordinates, incorporating partial-column offset calculations (`ChartColOffsetPt`) [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Charts.cs:18-95]().

Sources:
* [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Charts.cs:49-70]()
* [src/officecli/Core/Chart/ChartSvgRenderer.cs:38-55]()
* [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Charts.cs:18-95]()

## SVG Preview Generation (`ViewAsSvg`)

For single-slide or vector rendering requirements, `PowerPointHandler.ViewAsSvg(int slideNum)` generates standalone, self-contained SVG documents [src/officecli/Handlers/Pptx/PowerPointHandler.SvgPreview.cs:31-81](). 
*   **ViewBox Scale**: Coordinate spaces are projected from presentation EMUs to pixels (`EmuPerPx = 6350.0`), mapping standard widescreen dimensions directly to 1920×1080 viewBox coordinates [src/officecli/Handlers/Pptx/PowerPointHandler.SvgPreview.cs:20-29]().
*   **Element Dispatch**: `RenderSlideElementsSvg()` iterates through the shape tree (`Shape`, `ConnectionShape`, `Picture`, `GraphicFrame`, `GroupShape`, and `AlternateContent`), filtering out hidden elements (`IsHidden`) and delegating rendering to respective SVG subroutines [src/officecli/Handlers/Pptx/PowerPointHandler.SvgPreview.cs:106-140]().

Sources:
* [src/officecli/Handlers/Pptx/PowerPointHandler.SvgPreview.cs:20-140]()

## System Integration Diagrams

### Pipeline Flow: Document to HTML
This diagram maps high-level preview requests to the concrete code entities handling the transformation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["Request HTML Preview"]
        DocLoad["Document Parsing"]
        CoordConv["Unit Conversion (EMU to Pt)"]
        AssetProc["Asset Embedding (Base64)"]
        FinalHTML["Browser Preview"]
    end

    subgraph "Code Entity Space"
        ViewAsHtml["PowerPointHandler.ViewAsHtml()"]
        ResolveTheme["PowerPointHandler.ResolveThemeColorMap()"]
        EmuToPt["Units.EmuToPt()"]
        BlipToDataUri["PowerPointHandler.BlipToDataUri()"]
        RenderShape["PowerPointHandler.RenderShape()"]
        RenderText["PowerPointHandler.RenderTextBody()"]
        ChartSvg["ChartSvgRenderer.RenderChartSvgContent()"]
    end

    UserReq --> ViewAsHtml
    ViewAsHtml --> ResolveTheme
    ViewAsHtml --> RenderShape
    RenderShape --> EmuToPt
    RenderShape --> RenderText
    RenderShape --> BlipToDataUri
    ViewAsHtml --> ChartSvg
    ViewAsHtml --> FinalHTML
```
Sources:
* [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.cs:72-90]()
* [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Shapes.cs:134-143]()
* [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Css.cs:48]()
* [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Shapes.cs:11-15]()
* [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Text.cs:15-20]()
* [src/officecli/Core/Chart/ChartSvgRenderer.cs]()

### Shape Rendering Decision Tree
How `PowerPointHandler` dispatches different OpenXML elements during HTML and SVG generation.

```mermaid
graph TD
    subgraph "Rendering Logic"
        Element["OpenXmlElement"]
        IsLine{"Is prst='line'?"}
        IsTable{"Is a:tbl?"}
        IsChart{"Is c:chart?"}
        IsPic{"Is p:pic?"}
        
        RenderConnector["PowerPointHandler.RenderConnector()"]
        RenderTable["PowerPointHandler.RenderTable()"]
        RenderChart["PowerPointHandler.RenderChart()"]
        RenderShape["PowerPointHandler.RenderShape()"]
        RenderPicture["PowerPointHandler.RenderPicture()"]
    end

    Element --> IsLine
    IsLine -- "Yes" --> RenderConnector
    IsLine -- "No" --> IsTable
    IsTable -- "Yes" --> RenderTable
    IsTable -- "No" --> IsChart
    IsChart -- "Yes" --> RenderChart
    IsChart -- "No" --> IsPic
    IsPic -- "Yes" --> RenderPicture
    IsPic -- "No" --> RenderShape
```
Sources:
* [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Shapes.cs:21-40]()
* [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Tables.cs:18-23]()
* [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Charts.cs:20-43]()
* [src/officecli/Handlers/Pptx/PowerPointHandler.SvgPreview.cs:106-127]()

### Table Style Resolution Architecture
The mechanism by which `TableStyleResolver` determines table styling from style identifiers and document themes.

```mermaid
graph TD
    subgraph "Table Style Resolution"
        Input["styleIdOrName, CellPosition, themeColors"]
        ResolveFamilyAccent["TableStyleRegistry.Resolve(styleIdOrName)"]
        BuildDefinition["TableStyleResolver.BuildDefinition(family, accent)"]
        MergeRegions["TableStyleResolver.MergeRegions(def, pos, themeColors)"]
        Output["ResolvedCell (Fill, TextColor, Borders)"]

        BuildDefinition --> ThemedStyle1["ThemedStyle1.Build(accent)"]
        BuildDefinition --> ThemedStyle2["ThemedStyle2.Build(accent)"]
        BuildDefinition --> LightStyle1["LightStyle1.Build(accent)"]
        BuildDefinition --> LightStyle2["LightStyle2.Build(accent)"]
        BuildDefinition --> LightStyle3["LightStyle3.Build(accent)"]
        BuildDefinition --> MediumStyle1["MediumStyle1.Build(accent)"]
        BuildDefinition --> MediumStyle2["MediumStyle2.Build(accent)"]
        BuildDefinition --> MediumStyle3["MediumStyle3.Build(accent)"]
        BuildDefinition --> MediumStyle4["MediumStyle4.Build(accent)"]
        BuildDefinition --> DarkStyle1["DarkStyle1.Build(accent)"]
        BuildDefinition --> DarkStyle2["DarkStyle2.Build(accent)"]

        Input --> ResolveFamilyAccent
        ResolveFamilyAccent --> BuildDefinition
        BuildDefinition --> MergeRegions
        MergeRegions --> Output
    end
```
Sources:
* [src/officecli/Core/TableStyles/TableStyleResolver.cs:28-125]()

## Preview Resources and Performance

### UI Assets: `preview.css` and `preview.js`
*   **`preview.css`**: Defines styling for sidebars, slide containers, speaker notes, and responsive breakpoint handling for narrow viewports (`max-width: 900px`) [src/officecli/Resources/preview.css:1-227]().
*   **`preview.js`**: Manages client-side scaling (`scaleSlides`), thumbnail synchronization (`setActiveThumb`), keyboard navigation, and fullscreen presentation modes [src/officecli/Resources/preview.js:1-161]().

### Excel Style Materialization
To avoid performance degradation from $O(N)$ XML element searches over large workbooks, `ExcelHandler` implements `RenderStyleArrays`. This class materializes `CellFormat`, `Font`, `Fill`, and `Border` collections into indexed arrays once per `ViewAsHtml()` execution for fast O(1) lookups [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs:37-51]().

Sources:
* [src/officecli/Resources/preview.css:1-227]()
* [src/officecli/Resources/preview.js:1-161]()
* [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs:37-51]()

---

# Page: Pptx Batch Emitter (dump)

# Pptx Batch Emitter (dump)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/officecli/Core/Chart/ChartHelper.Axis.cs](src/officecli/Core/Chart/ChartHelper.Axis.cs)
- [src/officecli/Core/Chart/ChartHelper.Builder.cs](src/officecli/Core/Chart/ChartHelper.Builder.cs)
- [src/officecli/Core/Chart/ChartHelper.Reader.cs](src/officecli/Core/Chart/ChartHelper.Reader.cs)
- [src/officecli/Core/Chart/ChartHelper.Setter.cs](src/officecli/Core/Chart/ChartHelper.Setter.cs)
- [src/officecli/Core/Chart/ChartHelper.SetterHelpers.cs](src/officecli/Core/Chart/ChartHelper.SetterHelpers.cs)
- [src/officecli/Core/Chart/ChartHelper.cs](src/officecli/Core/Chart/ChartHelper.cs)
- [src/officecli/Core/DrawingColorBuilder.cs](src/officecli/Core/DrawingColorBuilder.cs)
- [src/officecli/Core/RawXmlHelper.cs](src/officecli/Core/RawXmlHelper.cs)
- [src/officecli/Core/SchemaKeyNormalizer.cs](src/officecli/Core/SchemaKeyNormalizer.cs)
- [src/officecli/Core/WordIndentAliases.cs](src/officecli/Core/WordIndentAliases.cs)
- [src/officecli/Handlers/ExcelHandler.cs](src/officecli/Handlers/ExcelHandler.cs)
- [src/officecli/Handlers/PowerPointHandler.cs](src/officecli/Handlers/PowerPointHandler.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.Table.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.Table.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.Charts.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.Charts.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.Filters.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.Filters.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.Media.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.Media.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.Notes.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.Notes.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.Resources.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.Resources.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.Shape.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.Shape.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.Table.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.Table.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.cs)
- [src/officecli/Handlers/Word/WordBatchEmitter.Charts.cs](src/officecli/Handlers/Word/WordBatchEmitter.Charts.cs)

</details>



## Purpose and Scope

The PowerPoint Batch Emitter subsystem is responsible for serializing a live, in-memory presentation package (`PresentationDocument`) into a deterministic, replayable sequence of `BatchItem` operations [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:19-76](). Triggered via the CLI command `dump --format batch`, this engine inspects the presentation structure through the querying interface, resolves OpenXML parts, and emits a structured set of `add`, `set`, and `remove` commands [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:78-106](). 

This page details the architectural design of `PptxBatchEmitter` and its partial class suite (`Shape`, `Media`, `Charts`, `Table`, `Notes`, `Filters`, `Resources`, and `AuxParts`), explaining how complex layout references, shape hierarchies, charts, and media binaries are captured and reconstructed during batch execution.

---

## Emitter Architecture and Execution Flow

The batch emission process is coordinated by the entry point `EmitPptx` inside `PptxBatchEmitter.cs` [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:76](). It relies on a stateful carry record called `SlideEmitContext` to track deferred operations, warning collections, and ID remapping contexts [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:27-61]().

The following diagram bridges the high-level intent ("Dump presentation to batch sequence") to the concrete code entities executing the task:

```mermaid
graph TD
    UserReq[""CLI: dump --format batch""] --> Handler[""PowerPointHandler: _doc""]
    Handler --> EmitMethod[""PptxBatchEmitter.EmitPptx(PowerPointHandler)""]
    
    subgraph "Initialization Phase"
        EmitMethod --> ClearSlides[""remove /slide[*]""]
        ClearStage[""EmitThemeRaw / EmitNotesMasterRaw / EmitMasterRaw / EmitLayoutRaw""] --> DimProps[""EmitPresentationProps""]
    end
    
    subgraph "Slide Iteration Loop"
        EmitMethod --> SlideLoop[""For slideNum = 1 to SlideCount""]
        SlideLoop --> AddSlide[""add slide (layout=...) format propagation""]
        AddSlide --> ShapeTraversal[""PptxBatchEmitter.Shape.cs / EmitShape / EmitPlaceholder""]
    end

    EmitMethod --> DeferredQueue[""SlideEmitContext.DeferredLinks (replayed post-slides)""]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```

### Sources
- `src/officecli/Handlers/Pptx/PptxBatchEmitter.cs` [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:1-127]()
- `src/officecli/Handlers/PowerPointHandler.cs` [src/officecli/Handlers/PowerPointHandler.cs:63-121]()

---

## State Management and `SlideEmitContext`

The `SlideEmitContext` record encapsulates transient execution state across a single document dump operation [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:27-61](). It manages several critical responsibilities:

1. **Deferred Links (`DeferredLinks`)**: Intra-presentation slide jumps (e.g., shape-level hyperlinks pointing to `slide[3]`) cannot be evaluated until all target slides have been successfully added to the target deck [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:33-36](). These are captured during shape/run emission and appended as post-processing `set` commands at the conclusion of `EmitPptx` [src/officecli/Handlers/Pptx/PptxBatchEmitter.Shape.cs:33-55]().
2. **Timing Target Conservation (`SlideTimingSpTgtIds`)**: PowerPoint animations reference target shapes via raw identifiers inside `<p:spTgt spid="N"/>` elements [src/officecli/Handlers/Pptx/PptxBatchEmitter.Shape.cs:24-33](). The context caches these IDs to prevent shape-ID auto-assignment from breaking animation timelines [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:38-46]().
3. **Group Child ID Allocation**: Descendants of grouped shapes are assigned unique, deterministic identifiers starting from a high base (`GroupChildIdBase = 2_000_000_000u`) to avoid collisions with top-level authored shape IDs [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:48-60]().

### Sources
- `src/officecli/Handlers/Pptx/PptxBatchEmitter.cs` [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:27-61]()
- `src/officecli/Handlers/Pptx/PptxBatchEmitter.Shape.cs` [src/officecli/Handlers/Pptx/PptxBatchEmitter.Shape.cs:33-55]()

---

## Resource and Structural Initialization Order

Before individual slide content is processed, global package definitions and baseline layout metadata are emitted to ensure structural parity [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:91-105]().

```mermaid
graph TD
    Start[""EmitPptx Entry""] --> ResTheme[""EmitThemeRaw: theme1.xml""]
    ResTheme --> ResNotes[""EmitNotesMasterRaw: notesMaster1.xml""]
    ResNotes --> ResMaster[""EmitMasterRaw: slideMasterN.xml""]
    ResMaster --> ResLayout[""EmitLayoutRaw: slideLayoutN.xml""]
    ResLayout --> ResProps[""EmitPresentationProps: sldSz (dimensions)""]
    ResProps --> SlideSeq[""Iterate Slides via SlideCount""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

- **Theme & Masters**: Raw XML parts for themes, notes masters, slide masters, and slide layouts are injected prior to any slide creation. This guarantees that per-slide layout references (`sld@layout="rId4"`) resolve successfully against the source's layout namespace rather than a default blank template [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:91-99]().
- **Presentation Dimensions**: `EmitPresentationProps` records root-level custom presentation sizing (`sldSz`), ensuring that non-standard aspect ratios (4:3, A4, custom banners) survive the round-trip instead of falling back to widescreen defaults [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:101-105]().

### Sources
- `src/officecli/Handlers/Pptx/PptxBatchEmitter.cs` [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:76-127]()

---

## Subsystem Partials and Specialized Emitters

The emitter implementation is split across specialized partial files to handle distinct OpenXML element domains.

```mermaid
graph TD
    MainEmitter[""PptxBatchEmitter.cs""] --> PShape[""PptxBatchEmitter.Shape.cs<br/>(Shapes, Text, Paragraphs, Runs)""]
    MainEmitter --> PMedia[""PptxBatchEmitter.Media.cs<br/>(Pictures, Base64 URIs, Blip Companions)""]
    MainEmitter --> PChart[""PptxBatchEmitter.Charts.cs<br/>(Semantic data= strings, Waterfall reversal)""]
    MainEmitter --> PTable[""PptxBatchEmitter.Table.cs<br/>(Grid spans, Cell properties)""]
    MainEmitter --> PNotes[""PptxBatchEmitter.Notes.cs<br/>(Speaker notes paragraphs)""]
    MainEmitter --> PFilters[""PptxBatchEmitter.Filters.cs<br/>(PptxSkipKeys, Effective Property Filtering)""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

### 1. Shape and Text Processing (`PptxBatchEmitter.Shape.cs`)
Handles standard shapes, textboxes, placeholders, and freeform connectors. It implements a per-paragraph collapse heuristic: single-run text bodies are compressed into inline attributes, while multi-run paragraphs generate discrete `add run` operations [src/officecli/Handlers/Pptx/PptxBatchEmitter.Shape.cs:10-16](). It also strips run-only properties (such as `lang`, `textFill`, and underline formatting) from paragraph-level set bags to prevent incorrect property inheritance across multiple runs [src/officecli/Handlers/Pptx/PptxBatchEmitter.Shape.cs:57-107]().

### 2. Media and Pictures (`PptxBatchEmitter.Media.cs`)
Pictures are extracted and serialized using inline data URIs (`src="data:<contentType>;base64,<bytes>"`) with no size thresholds [src/officecli/Handlers/Pptx/PptxBatchEmitter.Media.cs:10-22](). It preserves binary companion parts (such as `.wdp` high-definition layers or SVG fallbacks) by pinning source relationship IDs, and captures layout placeholder bindings to maintain geometry during replay [src/officecli/Handlers/Pptx/PptxBatchEmitter.Media.cs:38-51]().

### 3. Charts and Data Series (`PptxBatchEmitter.Charts.cs`)
Reconstructs semantic `data="Name1:v1,v2;Name2:v3,v4"` strings from underlying series children [src/officecli/Handlers/Pptx/PptxBatchEmitter.Charts.cs:10-22](). For complex chart types like waterfalls, the emitter reverses the OpenXML cumulative delta encoding to prevent double-application during replay [src/officecli/Handlers/Pptx/PptxBatchEmitter.Charts.cs:88-125](). Internal format records (such as axis title styles) are pulled from `InternalFormat` maps to ensure visual fidelity [src/officecli/Handlers/Pptx/PptxBatchEmitter.Charts.cs:24-36]().

### Sources
- `src/officecli/Handlers/Pptx/PptxBatchEmitter.cs` [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:1-127]()
- `src/officecli/Handlers/Pptx/PptxBatchEmitter.Shape.cs` [src/officecli/Handlers/Pptx/PptxBatchEmitter.Shape.cs:1-135]()
- `src/officecli/Handlers/Pptx/PptxBatchEmitter.Media.cs` [src/officecli/Handlers/Pptx/PptxBatchEmitter.Media.cs:1-140]()
- `src/officecli/Handlers/Pptx/PptxBatchEmitter.Charts.cs` [src/officecli/Handlers/Pptx/PptxBatchEmitter.Charts.cs:1-130]()

---

## Filtering and Normalization (`PptxBatchEmitter.Filters.cs`)

To prevent internal query-side diagnostics and volatile package identifiers from polluting batch scripts, `PptxBatchEmitter.Filters.cs` maintains a strict exclusion set known as `PptxSkipKeys` [src/officecli/Handlers/Pptx/PptxBatchEmitter.Filters.cs:15-100]().

Key filtered attributes include:
- **Volatile Metadata**: Revision numbers, modification timestamps, and last-modified-by authors [src/officecli/Handlers/Pptx/PptxBatchEmitter.Filters.cs:41-43]().
- **Computed Diagnostics**: Derived child counts, layout classifications (`isTitle`), and evaluated field caches [src/officecli/Handlers/Pptx/PptxBatchEmitter.Filters.cs:36-39]().
- **Redundant Animation Keys**: Compound shape-level animation strings are filtered out because fine-grained individual animation rows are emitted separately [src/officecli/Handlers/Pptx/PptxBatchEmitter.Filters.cs:62-70]().
- **Spreadsheet/Table Merges**: Get-side table continuation markers (`hmerge`, `vmerge`) are stripped, relying instead on canonical anchor properties like `gridSpan` and `rowSpan` [src/officecli/Handlers/Pptx/PptxBatchEmitter.Filters.cs:81-95]().

### Sources
- `src/officecli/Handlers/Pptx/PptxBatchEmitter.Filters.cs` [src/officecli/Handlers/Pptx/PptxBatchEmitter.Filters.cs:1-124]()

---

# Page: Excel Handler (.xlsx)

# Excel Handler (.xlsx)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/officecli/Handlers/Excel/ExcelHandler.Add.Cells.cs](src/officecli/Handlers/Excel/ExcelHandler.Add.Cells.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Add.cs](src/officecli/Handlers/Excel/ExcelHandler.Add.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs](src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Query.cs](src/officecli/Handlers/Excel/ExcelHandler.Query.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs](src/officecli/Handlers/Excel/ExcelHandler.Remove.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Set.cs](src/officecli/Handlers/Excel/ExcelHandler.Set.cs)

</details>



The `ExcelHandler` is a comprehensive partial-class system dedicated to reading, writing, and querying Excel SpreadsheetML (`.xlsx`) files. It provides a rich API to traverse workbook structures, mutate sheets, ranges, cells, charts, pivot tables, and other embedded entities while preserving OpenXML schema integrity and Excel behavioral nuances. This handler implements the universal `IDocumentHandler` interface to integrate seamlessly into the OfficeCLI architecture.

## Purpose and Scope

The `ExcelHandler` manages core `.xlsx` features and exposes a path-based API to access or modify individual workbook elements. It splits its implementation across focused file modules:

- **Querying**: `ExcelHandler.Query.cs` and related selector parsers [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:1-140]()
- **Mutations & Additions**: `ExcelHandler.Add.cs`, `ExcelHandler.Set.cs`, and format-specific helpers [src/officecli/Handlers/Excel/ExcelHandler.Add.cs:1-164](), [src/officecli/Handlers/Excel/ExcelHandler.Set.cs:1-131]()
- **Removals**: `ExcelHandler.Remove.cs` with structural and formula reference shifting [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:1-137]()
- **Utilities**: `ExcelHandler.Helpers.cs` for unit conversions, color mappings, and range expansions [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:1-152]()

As a parent page, this document provides a high-level overview of the subsystem. Detailed technical breakdowns are delegated to dedicated child pages.

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:1-140](), [src/officecli/Handlers/Excel/ExcelHandler.Add.cs:1-164](), [src/officecli/Handlers/Excel/ExcelHandler.Set.cs:1-131](), [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:1-137](), [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:1-152]()

---

## Architecture and Natural-to-Code Entity Mapping

The `ExcelHandler` controls a `SpreadsheetDocument` instance from the OpenXML SDK, mapping spreadsheet semantics into the universal `DocumentNode` tree model. It supports multiple addressing schemes, including DOM-style XPath paths (`/Sheet1/row[1]/cell[1]`), Excel native bang notation (`Sheet1!A1:D10`) via `NormalizeExcelPath` [src/officecli/Handlers/Excel/ExcelHandler.Set.cs:81-82](), and whole-column/row reference expansions (`B:B`, `1:1`) via `TryExpandAxisRef` [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:29-59]().

### Diagram: Excel Concepts to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Sheet and Cell Paths (e.g. Sheet1!A1)"]
        B["Cell Styles & Formatting"]
        C["Charts, Tables, Drawings"]
        D["Named Ranges and Defined Names"]
        E["Conditional Formatting"]
        F["Data Validation"]
    end

    subgraph "Code Entity Space"
        A1["NormalizeExcelPath() in ExcelHandler.Set.cs"]
        A2["FindWorksheet() in ExcelHandler.Set.cs"]
        B1["ExcelStyleManager (Core/ExcelStyleManager.cs)"]
        C1["DrawingsPart in ExcelHandler.Query.cs / ExcelHandler.Add.cs"]
        C2["ChartHelper (Core/Chart/ChartHelper.cs)"]
        D1["DefinedNames collection in ExcelHandler.Query.cs / ExcelHandler.Add.cs"]
        E1["AddCf() in ExcelHandler.Add.cs"]
        E2["AddDataBar() in ExcelHandler.Add.cs"]
        F1["AddValidation() in ExcelHandler.Add.cs"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    C --> C1
    C --> C2
    D --> D1
    E --> E1
    E --> E2
    F --> F1
```
Sources: [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:29-59](), [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:16-116](), [src/officecli/Handlers/Excel/ExcelHandler.Add.cs:63-137](), [src/officecli/Handlers/Excel/ExcelHandler.Set.cs:81-83]()

---

## Subsystems and Child Page Index

The Excel handling subsystem is organized into seven key functional areas covered by child pages:

### 4.1 Reading and Querying Workbooks
Covers `ExcelHandler.Query.cs`, `Query.Cf.cs`, `Query.RowWhere.cs`, `Selector.cs`, and helper partials. Implements `Get()` and `Query()` traversal, bang-notation path normalization, sparse-range cell materialization, Shared String Table (SST) resolution, style extraction, conditional formatting readback, and drawing anchor parsing.
- For details, see [Reading and Querying Workbooks](#4.1).

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:1-140]()

### 4.2 Modifying Workbooks: Add and Set
Covers `ExcelHandler.Add.*` and `Set.*` partials for sheets, rows, columns, cells, ranges, charts, tables, slicers, pictures, shapes, conditional formatting, data validation, named ranges, autofilter/sort options, structural shifts, CSV imports, and in-cell rich-value images.
- For details, see [Modifying Workbooks: Add and Set](#4.2).

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Add.cs:1-164](), [src/officecli/Handlers/Excel/ExcelHandler.Set.cs:1-131](), [src/officecli/Handlers/Excel/ExcelHandler.Add.Cells.cs:1-129]()

### 4.3 Removing Elements and Formula Integrity
Covers `ExcelHandler.Remove.cs` and `SheetShift.cs` for deleting rows, columns, sheets, and objects with index shift propagation. Tracks formula references, handles `#REF!` warnings via `FormulaRefShifter`, and maintains formula cache hygiene.
- For details, see [Removing Elements and Formula Integrity](#4.3).

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:1-137]()

### 4.4 Style Management
Covers `ExcelStyleManager` and how cell styles (fonts, fills, borders, alignments, number formats) are stored within the Stylesheet, deduplicated, and applied via `StyleIndex`. Also includes differential formats (DXF) and conditional formatting rule type catalogues.
- For details, see [Style Management](#4.4).

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:104-120]()

### 4.5 Excel HTML Preview and Checks
Covers HTML preview generation via `ViewAsHtml()`, grid rendering, `RenderStyleArrays` cell style resolution, chart SVG overlays, shape/picture rendering, overflow/precision checks (`CheckOverflow`, `CheckGeneralPrecision`, `CheckNumericOverflow`), and number formatting via `ExcelDataFormatter`.
- For details, see [Excel HTML Preview and Checks](#4.5).

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:65-95]()

### 4.6 Pivot Tables, Slicers, and OLE
Covers the `PivotTableHelper` subsystem (definition, cache, parsing, settings, readback, and rendering), slicer support, and embedded-object handling via `OleHelper`.
- For details, see [Pivot Tables, Slicers, and OLE](#4.6).

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Add.cs:106-136]()

### 4.7 Excel Batch Emitter (dump)
Covers `ExcelBatchEmitter` and `DumpSupport` for serializing an active workbook into replayable batch operations, node/cell/sheet helpers, chart cache preservation, and worksheet bloat filtering.
- For details, see [Excel Batch Emitter (dump)](#4.7).

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:1-73]()

---

## Internal Data Flow

```mermaid
graph LR
    subgraph "Input Processing"
        Path["Path String"]
        Props["Properties Dict"]
        Norm["NormalizeExcelPath()"]
    end
    subgraph "Dispatch Logic"
        Filter["AttributeFilter.FilterSelector()"]
        Add["ExcelHandler.Add() Switch"]
        Set["ExcelHandler.Set() Switch"]
        Remove["ExcelHandler.Remove() Switch"]
    end
    subgraph "OpenXML Mutation"
        Sheet["WorksheetPart"]
        Style["WorkbookStylesPart"]
        Workbook["WorkbookPart"]
    end

    Path --> Norm
    Norm --> Filter
    Filter --> Set
    Filter --> Remove
    Norm --> Add
    Set --> Sheet
    Set --> Style
    Set --> Workbook
    Add --> Sheet
    Add --> Style
    Add --> Workbook
    Remove --> Sheet
    Remove --> Workbook
```
Sources: [src/officecli/Handlers/Excel/ExcelHandler.Set.cs:36-83](), [src/officecli/Handlers/Excel/ExcelHandler.Add.cs:19-64](), [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:17-64]()

---

# Page: Reading and Querying Workbooks

# Reading and Querying Workbooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [schemas/help/docx/body.json](schemas/help/docx/body.json)
- [schemas/help/xlsx/range.json](schemas/help/xlsx/range.json)
- [src/officecli/CommandBuilder.GetQuery.cs](src/officecli/CommandBuilder.GetQuery.cs)
- [src/officecli/Core/AttributeFilter.cs](src/officecli/Core/AttributeFilter.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Add.Cells.cs](src/officecli/Handlers/Excel/ExcelHandler.Add.Cells.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Add.cs](src/officecli/Handlers/Excel/ExcelHandler.Add.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs](src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Query.RowWhere.cs](src/officecli/Handlers/Excel/ExcelHandler.Query.RowWhere.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Query.cs](src/officecli/Handlers/Excel/ExcelHandler.Query.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs](src/officecli/Handlers/Excel/ExcelHandler.Remove.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Selector.cs](src/officecli/Handlers/Excel/ExcelHandler.Selector.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Set.cs](src/officecli/Handlers/Excel/ExcelHandler.Set.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Selector.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Selector.cs)
- [src/officecli/Handlers/Word/WordHandler.Selector.cs](src/officecli/Handlers/Word/WordHandler.Selector.cs)

</details>



The Excel handler provides a robust API for navigating and extracting data from `.xlsx` workbooks. It bridges the gap between Excel's native coordinate-based notation (e.g., `Sheet1!A1`) and the hierarchical DOM path system used throughout OfficeCLI (e.g., `/Sheet1/A1`). This page covers core querying, navigation, selector resolution, column-predicate row matching, and data extraction implemented primarily in `ExcelHandler.Query.cs`, `ExcelHandler.Query.Cf.cs`, `ExcelHandler.Query.RowWhere.cs`, `ExcelHandler.Selector.cs`, and `ExcelHandler.Helpers.cs` [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:1-17](), [src/officecli/Handlers/Excel/ExcelHandler.Query.RowWhere.cs:1-12](), [src/officecli/Handlers/Excel/ExcelHandler.Selector.cs:1-12]().

## Path Normalization and Bang Notation

Excel addresses cells and ranges using the familiar `[SheetName!]A1` coordinate notation (called "bang" notation). Internally, OfficeCLI uses a slash-separated DOM-style path syntax (e.g., `/Sheet1/A1`). The method `NormalizeExcelPath` converts input paths in bang notation to the canonical slash-based notation used internally [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:20-20]().

The normalization handles various cases:

| Input Notation | Normalized DOM Path | Description |
| :------------- | :------------------ | :---------- |
| `Sheet1!A1` | `/Sheet1/A1` | Single cell |
| `Sheet1!A1:D10` | `/Sheet1/A1:D10` | Cell range |
| `Sheet1!1:1` | `/Sheet1/row[1]` | Whole row selection (Expansion) |
| `Sheet1!A:A` | `/Sheet1/col[A]` | Whole column selection (Expansion) |

### Axis Expansion
The handler supports lenient input aliases for whole-column (`B:B`, `A:C`) and whole-row (`1:1`, `2:5`) references. The `TryExpandAxisRef` helper expands these spans into canonical `col[X]` or `row[N]` segments, limited to a maximum span of 1024 to prevent accidental mass-mutation of empty grids [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:29-59]().

### Path Resolution Flow

Title: "Excel Path Normalization Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        RawPath["UserPathInput (\"Sheet1!B2\")"]
    end

    subgraph "Code Entity Space"
        Entry["ExcelHandler.Get(path)"]
        PathNorm["ExcelHandler.NormalizeExcelPath(path)"]
        ResolveIdx["ExcelHandler.ResolveSheetIndexInPath(path)"]
        SheetLookup["ExcelHandler.FindWorksheet(sheetName)"]
        BuildNode["DocumentNode Builder"]
    end

    RawPath --> Entry
    Entry --> PathNorm
    PathNorm --> ResolveIdx
    ResolveIdx --> SheetLookup
    SheetLookup --> BuildNode
```
Sources: [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:16-21](), [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:29-59]()

---

## The Query API: `Get` and `Query`

### `Get()` Method
`Get()` is the primary method for retrieving a single `DocumentNode` [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:16-17](). It handles:
*   **Root path (`/`)**: Returns a `"workbook"` node containing core package properties (Title, Author, Subject, etc.), workbook-level settings, and child nodes for each sheet [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:22-69]().
*   **Collection Listing**: Bare paths like `/namedrange`, `/sheet`, or `/table` return list nodes (e.g., `sheet_list`), allowing agents to discover top-level collections without knowing names [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:76-141]().
*   **Cell Resolution**: Maps coordinates to `Cell` elements, extracting values and formulas [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:189-210]().

### Cell Materialization
Excel stores only non-empty cells. For queries targeting ranges, the handler materializes virtual nodes for sparse areas. This ensures that a request for `/Sheet1/A1:B2` always returns four nodes, even if some cells are physically absent from the XML [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:189-210]().

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:16-141](), [src/officecli/CommandBuilder.GetQuery.cs:28-58]()

---

## Column-Predicate Row Matching

The `ExcelHandler.Query.RowWhere.cs` partial implements column-predicate row matching (e.g., `row[Salary>5000]`), allowing agents and users to address data rows by a column's header name or column letter [src/officecli/Handlers/Excel/ExcelHandler.Query.RowWhere.cs:13-25]().
*   **ListObject Auto-Binding**: Real `ListObject` definitions (`TableDefinitionPart`) provide authoritative column names and ranges [src/officecli/Handlers/Excel/ExcelHandler.Query.RowWhere.cs:93-112]().
*   **Header Sniffing Fallback**: When no real `ListObject` covers the range, `DetectTables` provides a header-sniff heuristic to resolve column names [src/officecli/Handlers/Excel/ExcelHandler.Query.RowWhere.cs:116-124]().
*   **Expression Evaluation**: `QueryRowsByColumnPredicate` leverages `AttributeFilter.LeafConditions` and expression trees to evaluate boolean conditions across rows [src/officecli/Handlers/Excel/ExcelHandler.Query.RowWhere.cs:60-65]().

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Query.RowWhere.cs:13-124](), [src/officecli/Core/AttributeFilter.cs:99-115]()

---

## Selector Parsing and Matching

Selector parsing is handled by `ExcelHandler.Selector.cs` and `AttributeFilter.cs`.
*   **Cell Selectors**: `ParseCellSelector` parses sheet prefixes, column restrictions, value conditions (`=`, `!=`), type conditions, and pseudo-selectors like `:contains()`, `:empty`, and `:has(formula)` [src/officecli/Handlers/Excel/ExcelHandler.Selector.cs:19-130]().
*   **Operator Engine**: `AttributeFilter` supports operators including `=`, `!=`, `~=` (contains), `>=`, `<=`, `>`, `<`, and exists [src/officecli/Core/AttributeFilter.cs:10-45]().

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Selector.cs:19-130](), [src/officecli/Core/AttributeFilter.cs:10-150]()

---

## SST Resolution, Style Extraction, and Conditional Formatting

### Shared String Table (SST)
Excel optimizes repeated strings by storing them in a central table. When a cell's `DataType` is `SharedString`, the handler resolves the integer index against the `SharedStringTablePart` to retrieve the literal text [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:189-210]().

### Style Management & Conditional Formatting
*   **Style Extraction**: Cell styles (font, fill, border, alignment, number format) are stored in the stylesheet and deduplicated via `StyleIndex`.
*   **Conditional Formatting Readback**: `Query.Cf.cs` reads back conditional formatting rules (e.g., `databar`, `colorscale`, `iconset`, `cellis`) and populates them into node properties for query readback.
*   **Unit Converters**: `ParseRowHeightPoints` and `ParseMarginInches` handle unit qualification (points, inches, cm, mm) [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:65-95](), [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:125-152]().

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:189-210](), [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:65-152]()

---

## Drawing Anchors and Elements

Charts, Pictures, and Shapes are managed via `DrawingsPart` and positioned using spreadsheet drawing anchors (`xdr:twoCellAnchor`, `xdr:oneCellAnchor`).
*   **Anchor Resolution**: The handler resolves anchors to determine cell coverage and absolute coordinates [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:250-280]().

### System Diagram: Code Entity Space

Title: "Excel Query and Attribute Filtering Architecture"
```mermaid
graph LR
    subgraph "Natural Language Space"
        NLQuery["Query Expression (\"/Sheet1/cell[value>50]\")"]
    end

    subgraph "Code Entity Space"
        EH["ExcelHandler (ExcelHandler.Query.cs)"]
        Sel["ExcelHandler.Selector (ExcelHandler.Selector.cs)"]
        RowW["ExcelHandler.RowWhere (ExcelHandler.Query.RowWhere.cs)"]
        AF["AttributeFilter (AttributeFilter.cs)"]
        WSP["WorksheetPart & SheetData"]
    end

    NLQuery --> EH
    EH --> Sel
    EH --> RowW
    Sel --> AF
    RowW --> AF
    EH --> WSP
```
Sources: [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:16-141](), [src/officecli/Handlers/Excel/ExcelHandler.Selector.cs:19-130](), [src/officecli/Handlers/Excel/ExcelHandler.Query.RowWhere.cs:13-124](), [src/officecli/Core/AttributeFilter.cs:99-115]()

---

# Page: Modifying Workbooks: Add and Set

# Modifying Workbooks: Add and Set

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [schemas/help/_shared/picture.json](schemas/help/_shared/picture.json)
- [schemas/help/docx/paragraph.json](schemas/help/docx/paragraph.json)
- [schemas/help/docx/run.json](schemas/help/docx/run.json)
- [schemas/help/pptx/moderncomment.json](schemas/help/pptx/moderncomment.json)
- [schemas/help/pptx/ole.json](schemas/help/pptx/ole.json)
- [schemas/help/xlsx/cell.json](schemas/help/xlsx/cell.json)
- [schemas/help/xlsx/namedrange.json](schemas/help/xlsx/namedrange.json)
- [schemas/help/xlsx/ole.json](schemas/help/xlsx/ole.json)
- [schemas/help/xlsx/picture.json](schemas/help/xlsx/picture.json)
- [schemas/help/xlsx/pivottable.json](schemas/help/xlsx/pivottable.json)
- [schemas/help/xlsx/shape.json](schemas/help/xlsx/shape.json)
- [schemas/help/xlsx/slicer.json](schemas/help/xlsx/slicer.json)
- [schemas/help/xlsx/table.json](schemas/help/xlsx/table.json)
- [src/officecli/Handlers/Excel/ExcelHandler.Add.Cells.cs](src/officecli/Handlers/Excel/ExcelHandler.Add.Cells.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Add.Cf.cs](src/officecli/Handlers/Excel/ExcelHandler.Add.Cf.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Add.Chart.cs](src/officecli/Handlers/Excel/ExcelHandler.Add.Chart.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Add.Drawings.cs](src/officecli/Handlers/Excel/ExcelHandler.Add.Drawings.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Add.Tables.cs](src/officecli/Handlers/Excel/ExcelHandler.Add.Tables.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Add.cs](src/officecli/Handlers/Excel/ExcelHandler.Add.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Helpers.Chart.cs](src/officecli/Handlers/Excel/ExcelHandler.Helpers.Chart.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Helpers.ConditionalFormat.cs](src/officecli/Handlers/Excel/ExcelHandler.Helpers.ConditionalFormat.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Helpers.Drawing.cs](src/officecli/Handlers/Excel/ExcelHandler.Helpers.Drawing.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Helpers.Ole.cs](src/officecli/Handlers/Excel/ExcelHandler.Helpers.Ole.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Helpers.TableStyle.cs](src/officecli/Handlers/Excel/ExcelHandler.Helpers.TableStyle.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Helpers.Validation.cs](src/officecli/Handlers/Excel/ExcelHandler.Helpers.Validation.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs](src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Query.cs](src/officecli/Handlers/Excel/ExcelHandler.Query.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs](src/officecli/Handlers/Excel/ExcelHandler.Remove.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.RichValueImage.cs](src/officecli/Handlers/Excel/ExcelHandler.RichValueImage.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Set.Cells.cs](src/officecli/Handlers/Excel/ExcelHandler.Set.Cells.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Set.Drawings.cs](src/officecli/Handlers/Excel/ExcelHandler.Set.Drawings.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Set.Ranges.cs](src/officecli/Handlers/Excel/ExcelHandler.Set.Ranges.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Set.Tables.cs](src/officecli/Handlers/Excel/ExcelHandler.Set.Tables.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Set.cs](src/officecli/Handlers/Excel/ExcelHandler.Set.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Slicer.cs](src/officecli/Handlers/Excel/ExcelHandler.Slicer.cs)

</details>



The mutation subsystem for Excel workbooks provides a robust path-based API for structural and cell-level modifications. Implemented across partial classes such as `ExcelHandler.Add.cs`, `ExcelHandler.Set.cs`, `ExcelHandler.Remove.cs`, and their format-specific companion modules, this subsystem manages everything from sheet creation and cell updates to named ranges, OLE embeddings, conditional formatting, and structural shifts.

---

## 1. Architecture and Mutation Data Flow

The mutation engine processes incoming property dictionaries and paths through a standardized pipeline: normalization, path resolution, pre-flight safety validation, format-specific dispatch, and OpenXml manipulation.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["CLI: set /Sheet1/A1 --prop value=42"]
        NL2["CLI: add /Sheet1 --type namedrange --prop name=Total --prop ref=Sheet1!A1"]
    end

    subgraph "CodeEntitySpace"
        NL1 --> SetMethod["ExcelHandler.Set(path, properties)"]
        NL2 --> AddMethod["ExcelHandler.Add(parentPath, type, position, properties)"]
        
        SetMethod --> SetCore["ExcelHandler.SetCore()"]
        AddMethod --> AddCore["ExcelHandler.AddCore()"]
        
        SetCore --> Norm["NormalizeExcelPath() & ResolveSheetIndexInPath()"]
        AddCore --> Norm
        
        Norm --> FilterCheck{"AttributeFilter.IsContentFilterPath()?"}
        FilterCheck -->|Yes| SelectorEngine["AttributeFilter.FilterSelector()"]
        FilterCheck -->|No| DirectDispatch["Direct Path & Type Dispatch"]
        
        SelectorEngine --> TargetLoop["Iterate Filtered Targets"]
        TargetLoop --> HandlerDispatch["Execute Cell/Range/Object Handler"]
        DirectDispatch --> HandlerDispatch
    end

    subgraph "OpenXmlEntitySpace"
        HandlerDispatch --> OpenXmlDoc["DocumentFormat.OpenXml.Spreadsheet.*"]
        OpenXmlDoc --> PartSave["Part.Save() / Workbook.Save()"]
    end
```
Sources: `[src/officecli/Handlers/Excel/ExcelHandler.Set.cs:36-83]`, `[src/officecli/Handlers/Excel/ExcelHandler.Add.cs:19-36]()`

### Pipeline Stages
1. **Normalization & Resolution**: Paths are processed by `NormalizeExcelPath` and `ResolveSheetIndexInPath` to convert relative or shorthand path segments into absolute canonical forms `[src/officecli/Handlers/Excel/ExcelHandler.Set.cs:81-82]()`.
2. **Selector Filtering**: When path expressions carry content filters (e.g., `/Sheet1/cell[value>5000]`), `AttributeFilter.FilterSelector` evaluates the expression tree, narrowing down targets before applying updates `[src/officecli/Handlers/Excel/ExcelHandler.Set.cs:41-73]()`.
3. **Format-Boundary Guard**: `Add` explicitly intercepts element types belonging to other document formats (e.g., `slide`, `paragraph`, `section`) and throws informative exceptions to prevent cross-format corruption `[src/officecli/Handlers/Excel/ExcelHandler.Add.cs:44-61]()`.
4. **State Tracking**: Modifications are wrapped in `MarkModified()` to ensure dirty flags and package save states are correctly managed `[src/officecli/Handlers/Excel/ExcelHandler.Set.cs:36]`, `[src/officecli/Handlers/Excel/ExcelHandler.Add.cs:19]()`.

---

## 2. Adding Elements (`ExcelHandler.Add.*`)

The `Add` subsystem routes element creation requests based on the requested `--type`. It coordinates part allocation, relationship mapping, and default property assignment.

### Sheet and Grid Additions
* **Sheets (`AddSheet`)**: Manages `WorksheetPart` creation, collection appending, and position insertion `[src/officecli/Handlers/Excel/ExcelHandler.Add.Cells.cs:20-128]()`. It implements a **placeholder claim** mechanism: if a pristine workbook containing only the default `Sheet1` receives an `Add` for a matching sheet name, it claims and configures the existing sheet rather than failing on a duplicate name collision `[src/officecli/Handlers/Excel/ExcelHandler.Add.Cells.cs:41-90]()`.
* **Grid Components (`AddRow`, `AddCol`, `AddCell`)**: Appends or inserts rows, columns, and individual cells into `SheetData` while preserving sparse range materialization rules.

### Named Ranges and References (`AddNamedRange`)
`AddNamedRange` validates defined names against strict OpenXML specifications (`§18.2.5`):
* Enforces identifier naming rules starting with letters or underscores (`\p{L}`) and disallows spaces or cell reference collisions `[src/officecli/Handlers/Excel/ExcelHandler.Add.Tables.cs:52-60]()`.
* Rejects single-letter reserved identifiers `R` and `C` to prevent conflicts with R1C1 notation `[src/officecli/Handlers/Excel/ExcelHandler.Add.Tables.cs:64-66]()`.
* Strips leading `=` characters from formula references and rejects unresolvable cross-workbook references requiring missing `externalLinks` parts `[src/officecli/Handlers/Excel/ExcelHandler.Add.Tables.cs:83-104]()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL["add /Sheet1 --type namedrange --prop name=TaxRate --prop ref=Sheet1!$B$2"]
    end

    subgraph "CodeEntitySpace"
        NL --> Add["ExcelHandler.Add()"]
        Add --> AddNR["ExcelHandler.AddNamedRange()"]
        AddNR --> NameVal["Regex.IsMatch(nrName, ^[\p{L}_\\]...)"]
        NameVal --> CellRefCheck{"LooksLikeCellReference()?"}
        CellRefCheck -->|Yes| Err1["Throw ArgumentException"]
        CellRefCheck -->|No| R1C1Check{"Is Single R or C?"}
        R1C1Check -->|Yes| Err2["Throw ArgumentException"]
        R1C1Check -->|No| RefVal["ValidateDefinedNameRef()"]
    end

    subgraph "OpenXmlEntitySpace"
        RefVal --> DefName["DocumentFormat.OpenXml.Spreadsheet.DefinedName"]
        DefName --> Workbook["DefinedNames Container Append"]
    end
```
Sources: `[src/officecli/Handlers/Excel/ExcelHandler.Add.Tables.cs:20-104]()`

### Specialized Objects (`AddOle`, `AddPicture`, `AddShape`)
* **OLE Objects (`AddOle`)**: Allocates modern embedded OLE object parts, generates icon preview image parts, resolves ProgIDs via `OleHelper`, and handles anchor positioning `[src/officecli/Handlers/Excel/ExcelHandler.Add.Drawings.cs:51-140]()`. It prevents self-embedding loops by checking file path equality against the active document `[src/officecli/Handlers/Excel/ExcelHandler.Add.Drawings.cs:83-90]()`.
* **VML Shape ID Allocation**: `AllocateNextVmlShapeId` scans existing VML parts and OLE shape attributes to allocate unique `_x0000_s{N}` identifiers starting from index `1025` `[src/officecli/Handlers/Excel/ExcelHandler.Add.Drawings.cs:27-49]()`.

Sources: `[src/officecli/Handlers/Excel/ExcelHandler.Add.cs:19-164]`, `[src/officecli/Handlers/Excel/ExcelHandler.Add.Cells.cs:20-129]`, `[src/officecli/Handlers/Excel/ExcelHandler.Add.Tables.cs:20-104]`, `[src/officecli/Handlers/Excel/ExcelHandler.Add.Drawings.cs:27-140]()`

---

## 3. Modifying Elements (`ExcelHandler.Set.*`)

The `Set` subsystem handles updates to workbook metadata, sheet properties, cells, named ranges, and filter collections.

### Batch Processing and Content Filters
When a mutation path contains selectors or content predicates (e.g., `/Sheet1/cell[value>5000]`), `SetCore` delegates to `AttributeFilter.FilterSelector` to resolve matching nodes and executes updates iteratively across each target path `[src/officecli/Handlers/Excel/ExcelHandler.Set.cs:41-73]()`.

### Find and Replace
Root-level invocations (`path = "/"`) supporting `find` and `replace` properties perform workbook-wide string substitutions `[src/officecli/Handlers/Excel/ExcelHandler.Set.cs:101-111]`. The engine automatically normalizes legacy `regex=true` flags into raw-string regex prefixes (`r"..."`), maintaining parity across handlers `[src/officecli/Handlers/Excel/ExcelHandler.Set.cs:87-95]()`.

### Named Range Updates (`SetNamedRangeByPath`)
`SetNamedRangeByPath` manages modifications to existing defined names:
* Validates updated formula references and ensures sheet-qualified scoping rules `[src/officecli/Handlers/Excel/ExcelHandler.Set.Tables.cs:49-76]()`.
* Performs dependency checks on renames: scans formulas, conditional formatting rules, data validations, and chart definitions to prevent broken references before modifying the name `[src/officecli/Handlers/Excel/ExcelHandler.Set.Tables.cs:83-96]()`.

### Helper Utilities
* **Axis Reference Expansion (`TryExpandAxisRef`)**: Accepts lenient range aliases (e.g., `B:B`, `1:1`) and expands them into canonical column/row selector segments (`col[X]`, `row[N]`), enforcing a span limit of `1024` columns/rows `[src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:29-58]()`.
* **Row Height Parsing (`ParseRowHeightPoints`)**: Parses row heights given in bare numbers (points) or unit-qualified strings (`40pt`, `40px`, `1cm`, `0.5in`) via `EmuConverter` `[src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:125-151]()`.
* **Theme and Color Resolution**: Maps semantic scheme color names (`accent1`-`accent6`, `lt1`/`dk1`, `bg1`/`tx1`) to internal OOXML theme indices via `ExcelSchemeColorNameToThemeIndex` `[src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:104-120]()`.

Sources: `[src/officecli/Handlers/Excel/ExcelHandler.Set.cs:21-131]`, `[src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:29-151]`, `[src/officecli/Handlers/Excel/ExcelHandler.Set.Tables.cs:18-127]()`

---

## 4. Structural Shifts, Removals, and Formula Integrity

The removal and structural modification logic in `ExcelHandler.Remove.cs` and `SheetShift.cs` ensures document integrity during deletion operations.

* **Workbook Root Guard**: Prevents accidental deletion of the `/workbook` root container `[src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:27-30]()`.
* **Sheet Deletion Guards**: Rejects requests to remove the last remaining sheet in a workbook `[src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:113-115]()`. It also scans external worksheet parts for charts or formulas referencing the target sheet, preventing orphaned external link warnings `[src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:118-137]()`.
* **Descending Row Deletion**: During batch row removals matching selector queries, targets are ordered and deleted in **descending order** (e.g., removing row 4 before row 2) to prevent index shifting bugs during iteration `[src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:33-59]()`.

Sources: `[src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:17-137]()`

---

## 5. Summary of Mutation Targets and Schema Order

Mutations must respect Excel's strict structural schema ordering within worksheet parts to avoid XML validation errors on reload.

```mermaid
graph LR
    subgraph "WorksheetSchemaOrder"
        direction LR
        SheetPr["SheetProperties"] --> SheetViews["SheetViews"]
        SheetViews --> SheetFormatPr["SheetFormatPr"]
        SheetFormatPr --> Cols["Cols"]
        Cols --> SheetData["SheetData"]
        SheetData --> AutoFilter["AutoFilter"]
        AutoFilter --> DataValidations["DataValidations"]
    end
```
Sources: `[src/officecli/Handlers/Excel/ExcelHandler.Add.cs:19-164]()`

| Element Type | Primary Helper Class / Method | Key Supported Properties |
| :--- | :--- | :--- |
| **Sheet** | `AddSheet`, `SetSheetLevel` | `name`, `tabColor`, `hidden`, `autoFilter` |
| **Cell** | `AddCell`, `SetCell` | `value`, `formula`, `numberformat`, `font.*`, `fill` |
| **Named Range** | `AddNamedRange`, `SetNamedRangeByPath` | `name`, `ref`, `scope`, `comment`, `volatile` |
| **OLE Object** | `AddOle` | `source`, `icon`, `anchor`, `progid` |
| **Chart** | `AddChart`, `AddChartSeries` | `type`, `title`, `series`, `legend` |
| **Pivot Table** | `AddPivotTable` | `source`, `destination`, `rows`, `cols`, `values` |

Sources: `[src/officecli/Handlers/Excel/ExcelHandler.Add.cs:19-164]`, `[src/officecli/Handlers/Excel/ExcelHandler.Set.cs:36-131]`, `[src/officecli/Handlers/Excel/ExcelHandler.Add.Tables.cs:20-104]`

---

# Page: Removing Elements and Formula Integrity

# Removing Elements and Formula Integrity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [schemas/help/docx/abstractNum.json](schemas/help/docx/abstractNum.json)
- [schemas/help/docx/formfield.json](schemas/help/docx/formfield.json)
- [schemas/help/docx/instrtext.json](schemas/help/docx/instrtext.json)
- [schemas/help/docx/level.json](schemas/help/docx/level.json)
- [schemas/help/docx/num.json](schemas/help/docx/num.json)
- [schemas/help/docx/numbering.json](schemas/help/docx/numbering.json)
- [schemas/help/docx/permStart.json](schemas/help/docx/permStart.json)
- [schemas/help/docx/styles.json](schemas/help/docx/styles.json)
- [schemas/help/xlsx/colbreak.json](schemas/help/xlsx/colbreak.json)
- [schemas/help/xlsx/column.json](schemas/help/xlsx/column.json)
- [schemas/help/xlsx/row.json](schemas/help/xlsx/row.json)
- [schemas/help/xlsx/rowbreak.json](schemas/help/xlsx/rowbreak.json)
- [src/officecli/Core/Formula/SharedFormulaResolver.cs](src/officecli/Core/Formula/SharedFormulaResolver.cs)
- [src/officecli/Core/FormulaRefShifter.cs](src/officecli/Core/FormulaRefShifter.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Add.Cells.cs](src/officecli/Handlers/Excel/ExcelHandler.Add.Cells.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Add.cs](src/officecli/Handlers/Excel/ExcelHandler.Add.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.FormulaCache.cs](src/officecli/Handlers/Excel/ExcelHandler.FormulaCache.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs](src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Query.cs](src/officecli/Handlers/Excel/ExcelHandler.Query.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs](src/officecli/Handlers/Excel/ExcelHandler.Remove.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Set.cs](src/officecli/Handlers/Excel/ExcelHandler.Set.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.SheetShift.cs](src/officecli/Handlers/Excel/ExcelHandler.SheetShift.cs)
- [src/officecli/Handlers/Word/WordHandler.I18n.cs](src/officecli/Handlers/Word/WordHandler.I18n.cs)

</details>



## Overview and Scope

This page covers the technical architecture and implementation details for removing elements and maintaining formula integrity in Excel workbooks (`.xlsx`) via OfficeCLI. It focuses on `ExcelHandler.Remove.cs` [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:1-1910](), `ExcelHandler.SheetShift.cs` [src/officecli/Handlers/Excel/ExcelHandler.SheetShift.cs:1-720](), `FormulaRefShifter.cs` [src/officecli/Core/FormulaRefShifter.cs:1-587](), and formula cache maintenance in `ExcelHandler.FormulaCache.cs` [src/officecli/Handlers/Excel/ExcelHandler.FormulaCache.cs:1-393](). The subsystem handles deletions of structural elements (rows, columns, sheets) and auxiliary metadata objects (named ranges, conditional formatting, data validations, comments) with shift logic, formula tracking, `#REF!` collapse warnings, and safe cache persistence.

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:1-20](), [src/officecli/Handlers/Excel/ExcelHandler.SheetShift.cs:1-50](), [src/officecli/Core/FormulaRefShifter.cs:1-30](), [src/officecli/Handlers/Excel/ExcelHandler.FormulaCache.cs:1-20]()

---

## Structural Deletion Logic

The core removal entry point is `ExcelHandler.Remove(string path, Dictionary<string, string>? properties)` within `ExcelHandler.Remove.cs` [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:17-20](). It dispatches based on the targeted path format, protecting structural anchors like `/workbook` [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:27-30]().

### Row and Column Deletion with Shift Logic

- **Row Deletion (`row[N]`):** Removes the targeted 1-based index row and shifts all rows below it upwards. When processing batch selectors (e.g., `row[value<100]`), the engine evaluates targets via `AttributeFilter.FilterSelector` and orders matches in descending row index order. This guarantees index stability during the removal loop, preventing index-shifting collisions [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:33-53]().
- **Column Deletion (`col[X]`):** Removes the targeted column letter or index and shifts columns to the right one position to the left.
- **Sheet Deletion (`/SheetName`):** Deletes the `Sheet` element from the workbook’s `Sheets` collection and removes its associated `WorksheetPart` [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:102-111](). Enforces a minimum of one sheet per workbook [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:113-115]().

---

**Excel Removal Dispatch and Shifting**

```mermaid
graph TD
    subgraph "Code Entity Space"
        CMD["ExcelHandler.Remove(path)"]
        PARSE["Regex Path Matcher"]
        ATTR["AttributeFilter.FilterSelector()"]
        REM_ROW["RemoveCore() / row[N]"]
        REM_COL["RemoveCore() / col[X]"]
        REM_SHT["RemoveCore() / SheetName"]
    end

    subgraph "Natural Language Space"
        PATH_R["/Sheet1/row[2]"]
        PATH_C["/Sheet1/col[B]"]
        SEL["row[value<100]"]
        ACT_R["Delete Row & Shift Up"]
        ACT_C["Delete Col & Shift Left"]
    end

    PATH_R --> CMD
    PATH_C --> CMD
    SEL --> ATTR
    ATTR --> CMD
    CMD --> PARSE
    
    PARSE -- "row[N]" --> REM_ROW
    PARSE -- "col[X]" --> REM_COL
    PARSE -- "SheetName" --> REM_SHT
    
    REM_ROW -.-> ACT_R
    REM_COL -.-> ACT_C
```

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:17-115]()

---

## Formula Reference Tracking and `#REF!` Warnings

When rows, columns, or sheets are deleted, references pointing to them inside formulas must be updated or collapsed to `#REF!` to prevent silent workbook corruption.

### Sheet Deletion Guard and Cross-Reference Checks

Before removing a sheet, `ExcelHandler.Remove.cs` scans all other worksheet parts and chart definitions (`DrawingsPart`) for formula expressions (`<c:f>`) containing the target sheet's name [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:115-141](). If orphaned chart series or formula links point to the deleted sheet, the operation halts with an explicit error to prevent Excel from raising external link warnings [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:115-128](). Workbook-level named ranges (`DefinedName`) targeting the removed sheet are automatically cleaned up [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:142-152]().

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:115-152]()

---

## Sheet-Wide Range Mutations and Cascades (`SheetShift.cs`)

`ExcelHandler.SheetShift.cs` coordinates sheet-wide range rewrites whenever rows or columns are inserted, deleted, moved, or copied [src/officecli/Handlers/Excel/ExcelHandler.SheetShift.cs:1-76]().

The central coordinator `ApplySheetRangeMutations` iterates across all range-bearing OOXML structures on a worksheet:
1. **Merge Cells (`MergeCells`):** Rewrites or drops `MergeCell` references via `refMapper` [src/officecli/Handlers/Excel/ExcelHandler.SheetShift.cs:79-91]().
2. **Conditional Formatting (`ConditionalFormatting`):** Shifts `sqref` lists and rewrites rule formulas (`<Formula>`) and `ConditionalFormatValueObject` (`cfvo`) values using `ShiftCfFormula` to preserve relative offsets [src/officecli/Handlers/Excel/ExcelHandler.SheetShift.cs:93-127]().
3. **Data Validations (`DataValidations`):** Adjusts validation `sqref` ranges and constraint formulas [src/officecli/Handlers/Excel/ExcelHandler.SheetShift.cs:129-137]().
4. **AutoFilters and Tables:** Updates `AutoFilter` ranges and `TableDefinitionPart` references, totals rows, and calculated column formulas [src/officecli/Handlers/Excel/ExcelHandler.SheetShift.cs:1-19]().

Sources: [src/officecli/Handlers/Excel/ExcelHandler.SheetShift.cs:1-137]()

---

**Excel Structural Integrity Mapping**

```mermaid
graph LR
    subgraph "Logical Operations"
        DEL_S["Delete Sheet"]
        DEL_R["Delete Row"]
        DEL_C["Delete Column"]
    end

    subgraph "Internal Logic (ExcelHandler.SheetShift.cs & FormulaRefShifter.cs)"
        F_WS["ExcelHandler.FindWorksheet()"]
        MUT["ExcelHandler.ApplySheetRangeMutations()"]
        SHIFTER["FormulaRefShifter.Shift()"]
        WALK["FormulaRefShifter.WalkFormulaTokens()"]
    end

    subgraph "OpenXML Elements"
        OX_S["DocumentFormat.OpenXml.Spreadsheet.Sheet"]
        OX_WS["DocumentFormat.OpenXml.Packaging.WorksheetPart"]
        OX_R["DocumentFormat.OpenXml.Spreadsheet.Row"]
        OX_C["DocumentFormat.OpenXml.Spreadsheet.CellFormula"]
    end

    DEL_S --> F_WS
    F_WS --> OX_S
    
    DEL_R --> MUT
    MUT --> SHIFTER
    SHIFTER --> WALK
    WALK --> OX_C
    
    DEL_C --> MUT
    
    OX_R --- MUT
```

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:17-165](), [src/officecli/Handlers/Excel/ExcelHandler.SheetShift.cs:1-76](), [src/officecli/Core/FormulaRefShifter.cs:43-139]()

---

## Formula Reference Shifting: `FormulaRefShifter` Utility

`FormulaRefShifter` handles regex-based cell reference remapping for insertions and deletions [src/officecli/Core/FormulaRefShifter.cs:43-62]().

- **Token Walking (`WalkFormulaTokens`):** Streams formula text character-by-character, isolating string literals (handling Excel's `""` quote-escaping) and bracketed contents (structured references like `Table1[Col1]` or workbook prefixes like `[Book2]Sheet1!A1`) to prevent false-positive adjustments [src/officecli/Core/FormulaRefShifter.cs:88-139]().
- **Shift Directions:** Implements `ColumnsRight`, `RowsDown`, `ColumnsLeft`, and `RowsUp` via `FormulaShiftDirection` [src/officecli/Core/FormulaRefShifter.cs:14-24]().
- **Row Renumbering (`ApplyRowRenumberMap`):** Supports non-linear permutations (such as row reordering) by mapping old row indices to new ones via a dictionary [src/officecli/Core/FormulaRefShifter.cs:76-85]().

Sources: [src/officecli/Core/FormulaRefShifter.cs:43-139]()

---

## Formula Cache Hygiene and Persistence (`FormulaCache.cs`)

`ExcelHandler.FormulaCache.cs` maintains the numeric cache (`<v>` elements) inside formula cells at save time [src/officecli/Handlers/Excel/ExcelHandler.FormulaCache.cs:1-45]().

- **Stale Cache Reconciliation:** Because OfficeCLI evaluates formulas at write time without a live cross-cell dependency graph, subsequent data mutations (such as `import` commands) can leave cached formula values stale. At persistence (`FlushDirtyParts`), the handler sweeps formula cells and reconciles evaluator outputs [src/officecli/Handlers/Excel/ExcelHandler.FormulaCache.cs:46-84]().
- **L1/L2 Policy:**
  - **L2 (Active Default):** Drops stale cached `<v>` nodes so cache-trusting headless readers (e.g., `openpyxl`, `pandas`) receive an explicit null or uncomputed indicator rather than a wrong number, while ensuring `fullCalcOnLoad` is stamped [src/officecli/Handlers/Excel/ExcelHandler.FormulaCache.cs:28-31]().
  - **L1 (Allowlist):** Allows fresh values to be written for functions present on `FormulaCacheL1Allowlist` (empty by default until verified via golden-diff) [src/officecli/Handlers/Excel/ExcelHandler.FormulaCache.cs:32-53]().
- **Time Budgets and Yields:** The sweep enforces `FormulaSweepBudget` (default 5 seconds, configurable via `OFFICECLI_FORMULA_SWEEP_BUDGET_SECONDS`) and polls `SweepYieldRequested` during background resident flushes to abort gracefully without blocking incoming commands [src/officecli/Handlers/Excel/ExcelHandler.FormulaCache.cs:85-123]().

Sources: [src/officecli/Handlers/Excel/ExcelHandler.FormulaCache.cs:1-123]()

---

## Metadata Object Removal Summary

The removal subsystem also supports lexical index and name selectors for secondary metadata objects:

| Object Type | Example Path | Removal Implementation Detail |
|---|---|---|
| **Named Range** | `/namedrange[Name]` | Removes `DefinedName` from `DefinedNames` collection in Workbook [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:68-97]() |
| **Comment** | `/Sheet1/comment[N]` | Deletes indexed comments from `WorksheetCommentsPart` |
| **Data Validation** | `/Sheet1/validation[N]` | Removes a `DataValidation` element from `DataValidations` |
| **Conditional Format**| `/Sheet1/cf[N]` | Removes the numbered `ConditionalFormatting` element |
| **Sparkline** | `/Sheet1/sparkline[N]` | Removes targeted sparkline from `SparklineGroup` |

Sources: [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs:68-97]()

---

# Page: Style Management

# Style Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [schemas/help/xlsx/aboveaverage.json](schemas/help/xlsx/aboveaverage.json)
- [schemas/help/xlsx/cellis.json](schemas/help/xlsx/cellis.json)
- [schemas/help/xlsx/cfextended.json](schemas/help/xlsx/cfextended.json)
- [schemas/help/xlsx/colorscale.json](schemas/help/xlsx/colorscale.json)
- [schemas/help/xlsx/containstext.json](schemas/help/xlsx/containstext.json)
- [schemas/help/xlsx/databar.json](schemas/help/xlsx/databar.json)
- [schemas/help/xlsx/dateoccurring.json](schemas/help/xlsx/dateoccurring.json)
- [schemas/help/xlsx/duplicatevalues.json](schemas/help/xlsx/duplicatevalues.json)
- [schemas/help/xlsx/formulacf.json](schemas/help/xlsx/formulacf.json)
- [schemas/help/xlsx/topn.json](schemas/help/xlsx/topn.json)
- [schemas/help/xlsx/uniquevalues.json](schemas/help/xlsx/uniquevalues.json)
- [src/officecli/Core/ExcelStyleManager.cs](src/officecli/Core/ExcelStyleManager.cs)
- [src/officecli/Core/ParseHelpers.cs](src/officecli/Core/ParseHelpers.cs)
- [src/officecli/Core/StyleUnsupportedHints.cs](src/officecli/Core/StyleUnsupportedHints.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Background.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Background.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Fill.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Fill.cs)

</details>



The `ExcelStyleManager` is the central component responsible for managing, deduplicating, and applying cell styles within Excel workbooks [src/officecli/Core/ExcelStyleManager.cs:10-37](). It abstracts the complexity of the OpenXML `Stylesheet` and provides a robust property-based API for manipulating fonts, fills, borders, alignments, and number formats.

## Overview of Style Architecture

Excel styles are stored in a central `WorkbookStylesPart` attached to the workbook part [src/officecli/Core/ExcelStyleManager.cs:51-57](). Each cell references a `StyleIndex` — an integer index into the stylesheet's `CellFormats` (`cellXfs`) collection, which represent the full cell style definitions. This indexing allows styles to be shared and deduplicated across many cells, minimizing XML payload size and memory consumption [src/officecli/Core/ExcelStyleManager.cs:82-87]().

The primary data structures involved in style management include:
- **Stylesheet Components**: The `Stylesheet` root contains collections for Fonts (`fonts`), Fills (`fills`), Borders (`borders`), Cell Formats (`cellXfs`), Numbering Formats (`numFmts`), and Differential Formats (`differentialFormats` or DXF).
- **Deduplication**: When applying styles via `ExcelStyleManager.ApplyStyle`, existing entries in each collection are scanned for exact matches before creating new ones.
- **Style Indexing (`StyleIndex`)**: A `uint` attribute on individual `Cell` elements pointing to a specific `CellFormat` [src/officecli/Core/ExcelStyleManager.cs:82-87]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserInput["Set cell style properties (e.g. bold, fill color)"]
    end

    subgraph "Code Entity Space [src/officecli/Core/ExcelStyleManager.cs]"
        ESManager["ExcelStyleManager"]
        ApplyStyle["ApplyStyle(Cell cell, Dictionary styleProps)"]
        GetOrCreateFont["GetOrCreateFont(Stylesheet stylesheet, ...)"]
        GetOrCreateNumFmt["GetOrCreateNumFmt(Stylesheet stylesheet, string numFmtStr)"]
        GetOrCreateCellFormat["GetOrCreateCellFormat(Stylesheet stylesheet, CellFormat baseFormat, ...)"]
    end

    subgraph "OpenXML Stylesheet Components"
        Fonts["Fonts collection"]
        Fills["Fills collection"]
        Borders["Borders collection"]
        CellFormats["CellFormats collection"]
        NumberingFormats["NumberingFormats collection"]
        DifferentialFormats["DifferentialFormats collection DXF"]
    end

    UserInput --> ESManager
    ESManager --> ApplyStyle
    ApplyStyle --> GetOrCreateFont
    ApplyStyle --> GetOrCreateNumFmt
    ApplyStyle --> GetOrCreateCellFormat
    GetOrCreateFont --> Fonts
    GetOrCreateNumFmt --> NumberingFormats
    GetOrCreateCellFormat --> CellFormats
    ApplyStyle -->|returns| StyleIndex
    StyleIndex --> CellFormats
    CellFormats -.->|referenced_by| Cell["Cell.StyleIndex"]
```

Sources: [src/officecli/Core/ExcelStyleManager.cs:36-190]()

## Supported Style Properties and Parsing

`ExcelStyleManager.ApplyStyle` parses a flat dictionary of style properties (normalized case-insensitively) and maps them to underlying OOXML components [src/officecli/Core/ExcelStyleManager.cs:74-80]().

| Category | Supported Keys and Shorthands | Description |
| :--- | :--- | :--- |
| **Number Format** | `numFmt`, `numberformat`, `format` [src/officecli/Core/ExcelStyleManager.cs:92-94]() | Custom or built-in format strings (e.g., `"0%"`, `"0.00"`) |
| **Font** | `font.bold`, `font.italic`, `font.strike`, `font.underline`, `font.color`, `font.size`, `font.name` [src/officecli/Core/ExcelStyleManager.cs:102-120]() | Font styling properties. Shorthands like `bold`, `italic`, `size`, `fontsize` are supported. |
| **Fill** | `fill` [src/officecli/Core/ExcelStyleManager.cs:23-23]() | Hex RGB background color fills (e.g., `"4472C4"`). |
| **Border** | `border.all`, `border.left`, `border.right`, `border.top`, `border.bottom`, `border.color` [src/officecli/Core/ExcelStyleManager.cs:24-27]() | Border line style and per-side color configurations. |
| **Alignment** | `alignment.horizontal`, `alignment.vertical`, `alignment.wrapText` [src/officecli/Core/ExcelStyleManager.cs:32-34]() | Cell text alignment and wrapping behaviors. |

Sources: [src/officecli/Core/ExcelStyleManager.cs:14-35](), [src/officecli/Core/ExcelStyleManager.cs:90-120]()

## Differential Formats (DXF) and Conditional Formatting

Conditional formatting rules apply styles dynamically based on cell content or formula evaluations. Unlike standard static cell styles, conditional formatting rules use **Differential Formats (DXF)** stored in the `DifferentialFormats` collection of the `Stylesheet`.

A DXF entry specifies only the *deltas* or differences relative to the cell's underlying base style. For example, if a conditional rule highlights matching cells with bold red text, the DXF object contains solely the `<font><b/><color val="FF0000"/></font>` structure without duplicating background fills or borders.

```mermaid
graph LR
    subgraph "Code Entity Space [src/officecli/Handlers/Excel/ExcelHandler.Add.Cf.cs]"
        ACF["AddCf(...)"]
        Dispatch["Rule Type Dispatcher"]
    end

    subgraph "OpenXML Stylesheet"
        CellXfs["CellFormats (Static Cell Style)"]
        Dxfs["DifferentialFormats (DXF Deltas)"]
    end
    
    Cell["Cell"] -- StyleIndex --> CellXfs
    CfRule["Conditional Formatting Rule"] -- dxfId --> Dxfs
    
    CellXfs --> FinalStyle["Rendered Cell Appearance"]
    Dxfs --> FinalStyle
    ACF --> Dispatch
```

Sources: [src/officecli/Core/ExcelStyleManager.cs:36-60](), [schemas/help/xlsx/colorscale.json:1-19]()

## Conditional Formatting Rule Type Catalogue

The OfficeCLI Excel subsystem supports a comprehensive catalogue of conditional formatting rule types, exposed via `--type` arguments on `add /SheetName/cf` commands. Each rule type maps to specific OpenXML CF elements and properties.

| Canonical Rule Type | CLI Shorthand / Aliases | Description / Key Properties | Primary Schema File |
| :--- | :--- | :--- | :--- |
| `dataBar` | `databar` | Visual data bars representing numeric magnitudes. | `schemas/help/xlsx/databar.json` [schemas/help/xlsx/databar.json:8-8]() |
| `colorScale` | `colorscale` | 2- or 3-stop color gradients (`minColor`, `midColor`, `maxColor`). | `schemas/help/xlsx/colorscale.json` [schemas/help/xlsx/colorscale.json:8-8]() |
| `cellIs` | `cellis` | Operator-based comparisons (`operator`, `value`, `value2`). | `schemas/help/xlsx/cellis.json` [schemas/help/xlsx/cellis.json:8-8]() |
| `topN` | `topn`, `top10`, `top` | Top-N or bottom-N rank highlighting (`rank`, `percent`, `bottom`). | `schemas/help/xlsx/topn.json` [schemas/help/xlsx/topn.json:8-8]() |
| `formula` | `formula`, `expression` | Formula-based evaluation per cell (`formula`, `fill`, `font.*`). | `schemas/help/xlsx/formulacf.json` [schemas/help/xlsx/formulacf.json:8-8]() |
| `aboveAverage` | `aboveaverage` | Highlights values above or below average. | `schemas/help/xlsx/aboveaverage.json` [schemas/help/xlsx/aboveaverage.json:8-8]() |
| `duplicateValues` | `duplicatevalues` | Highlights duplicate cell values in range. | `schemas/help/xlsx/duplicatevalues.json` [schemas/help/xlsx/duplicatevalues.json:8-8]() |
| `uniqueValues` | `uniquevalues` | Highlights unique cell values in range. | `schemas/help/xlsx/uniquevalues.json` [schemas/help/xlsx/uniquevalues.json:8-8]() |
| `containsText` | `containstext` | Substring matching on cell text (`text`). | `schemas/help/xlsx/containstext.json` [schemas/help/xlsx/containstext.json:8-8]() |
| `timePeriod` | `dateoccurring`, `timeperiod` | Date occurrence ranges (e.g., yesterday, last month). | `schemas/help/xlsx/dateoccurring.json` [schemas/help/xlsx/dateoccurring.json:8-8]() |
| `cfExtended` | `cfextended` | Catch-all for sub-types like `containsBlanks`, `beginsWith`, `endsWith`. | `schemas/help/xlsx/cfextended.json` [schemas/help/xlsx/cfextended.json:8-8]() |

Sources: [schemas/help/xlsx/databar.json:1-19](), [schemas/help/xlsx/colorscale.json:1-19](), [schemas/help/xlsx/cellis.json:1-21](), [schemas/help/xlsx/topn.json:1-21](), [schemas/help/xlsx/formulacf.json:1-25](), [schemas/help/xlsx/containstext.json:1-19](), [schemas/help/xlsx/uniquevalues.json:1-18](), [schemas/help/xlsx/cfextended.json:1-20]()

---

# Page: Excel HTML Preview and Checks

# Excel HTML Preview and Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/officecli/CommandBuilder.Check.cs](src/officecli/CommandBuilder.Check.cs)
- [src/officecli/CommandBuilder.Raw.cs](src/officecli/CommandBuilder.Raw.cs)
- [src/officecli/CommandBuilder.View.cs](src/officecli/CommandBuilder.View.cs)
- [src/officecli/Core/Chart/ChartSvgRenderer.cs](src/officecli/Core/Chart/ChartSvgRenderer.cs)
- [src/officecli/Core/HtmlScreenshot.cs](src/officecli/Core/HtmlScreenshot.cs)
- [src/officecli/Core/IssueSubtypes.cs](src/officecli/Core/IssueSubtypes.cs)
- [src/officecli/Handlers/Excel/ExcelDataFormatter.cs](src/officecli/Handlers/Excel/ExcelDataFormatter.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.CheckGeneralPrecision.cs](src/officecli/Handlers/Excel/ExcelHandler.CheckGeneralPrecision.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.CheckNumericOverflow.cs](src/officecli/Handlers/Excel/ExcelHandler.CheckNumericOverflow.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.CheckOverflow.cs](src/officecli/Handlers/Excel/ExcelHandler.CheckOverflow.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Charts.cs](src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Charts.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Pictures.cs](src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Pictures.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Shapes.cs](src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Shapes.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs](src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.View.cs](src/officecli/Handlers/Excel/ExcelHandler.View.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Charts.cs](src/officecli/Handlers/Pptx/PowerPointHandler.HtmlPreview.Charts.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.View.cs](src/officecli/Handlers/Pptx/PowerPointHandler.View.cs)
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Charts.cs](src/officecli/Handlers/Word/WordHandler.HtmlPreview.Charts.cs)
- [src/officecli/Handlers/Word/WordHandler.View.cs](src/officecli/Handlers/Word/WordHandler.View.cs)

</details>



## Purpose and Scope
This page documents the Excel HTML preview pipeline and spreadsheet validation checks implemented in `OfficeCLI`. It covers how workbooks are rendered into interactive, self-contained HTML via `ViewAsHtml()`, how styles are optimized using `RenderStyleArrays`, how charts and drawings are overlaid via `ChartSvgRenderer`, how `ExcelDataFormatter` formats numbers, and how quality checks (`CheckOverflow`, `CheckGeneralPrecision`, `CheckNumericOverflow`) identify layout and formatting issues.

Sources: [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs:1-51](), [src/officecli/Core/Chart/ChartSvgRenderer.cs:1-35]()

---

## Pipeline Architecture

The entry point for preview generation is `ViewAsHtml()` [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs:151](). This method orchestrates the materialization of the workbook's visual state by resolving theme colors, indexing the stylesheet for performance, and iterating through worksheets to build a tabbed browser interface.

### Data Flow: Workbook to HTML

**Excel Preview Rendering Pipeline**
```mermaid
graph TD
    subgraph "OpenXML Space"
        WB["WorkbookPart"]
        SS["Stylesheet"]
        WS["WorksheetPart"]
        DP["DrawingsPart"]
    end

    subgraph "Logic Space (ExcelHandler)"
        VAH["ViewAsHtml()"]
        RSA["RenderStyleArrays"]
        RSC["RenderSheetCharts()"]
        RSP["RenderSheetPictures()"]
        RSS["CollectSheetShapes()"]
        COV["CheckAllCellOverflow()"]
        EDF["ExcelDataFormatter"]
    end

    subgraph "Output Space"
        HTML["Self-contained HTML"]
        CSS["Inline CSS (Grid Styles)"]
        SVG["SVG Overlays (Charts/Shapes)"]
    end

    WB --> VAH
    SS --> RSA
    RSA --> VAH
    VAH --> WS
    WS --> RSC
    WS --> RSP
    WS --> RSS
    WS --> COV
    EDF --> VAH
    VAH --> HTML
    RSC --> SVG
    RSP --> SVG
    RSS --> SVG
    RSA --> CSS
```
Sources: [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs:151-153](), [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs:37-51](), [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Charts.cs:22-27]()

---

## Style Resolution and Performance

Excel workbooks frequently contain thousands of cell style permutations. To prevent $O(\text{Cells} \times \text{Styles})$ performance degradation caused by repeated OpenXML DOM traversals (where `.ElementAt(i)` requires an $O(N)$ child scan), `ExcelHandler` utilizes the `RenderStyleArrays` internal class [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs:24-30]().

### RenderStyleArrays
This class materializes the `Stylesheet` typed child collections into arrays once per `ViewAsHtml()` invocation [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs:37-51]().
*   **Collections:** `CellFormats`, `Fonts`, `Fills`, and `Borders` [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs:39-42]().
*   **Lifecycle:** These arrays never outlive the render that created them, keeping lookups safe against live DOM mutations [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs:33-34]().

### Color Resolution
Colors follow a fallback hierarchy:
1.  **Theme Colors:** Mapped via `GetExcelThemeColors()` using `ThemeColorResolver`. Missing parts default to the standard Office color palette [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs:67-79]().
2.  **Indexed Colors:** Derived from the default 64-color palette or custom overrides in `styles.xml` [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs:119-144]().
3.  **Tints/Shades:** Handled via `Core.ColorMath.ApplyTransforms`. Positive tints lighten toward white, while negative values shade toward black [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs:105-114]().

Sources: [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs:24-51](), [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs:67-117](), [src/officecli/Core/ColorMath.cs:102-146]()

---

## The Grid Renderer and Number Formatting

The grid is structured as an HTML `<table>`.

*   **Column Widths:** Converted from Excel character widths to points using `ColWidthCharToPt` (7.0017 px/char based on Calibri 11) [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs:14-22]().
*   **Cell Formatting:** Number formats are processed by `ExcelDataFormatter`, converting raw double values and format codes into formatted display strings.
*   **Formula Evaluator Integration:** The formula evaluator wires into `ExcelDataFormatter` via `NumberFormatProvider`, ensuring functions like `TEXT(value, format)` apply codes identically to formatted cells [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs:53-60]().

Sources: [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs:14-22](), [src/officecli/Handlers/Excel/ExcelDataFormatter.cs:10-70]()

---

## Chart and Drawing Overlays

Charts, shapes, and pictures are rendered as absolute-positioned SVG overlays positioned above the grid.

### Chart Rendering
`RenderSheetCharts` collects all `GraphicFrame` elements associated with charts [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Charts.cs:22-42]().
*   **Anchor Mapping:** Uses `TwoCellAnchor` to resolve boundary rows and columns [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Charts.cs:52-62]().
*   **Sub-column Precision:** `ChartColOffsetPt` computes partial-column EMU offsets to align the SVG width precisely with Excel layout [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Charts.cs:86-95]().
*   **SVG Rendering:** Delegated to `ChartSvgRenderer`, supporting regular `c:chart` and Office 2016 extended `cx:chart` elements [src/officecli/Core/Chart/ChartSvgRenderer.cs:18-35](), [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Charts.cs:101-107]().

### Shapes and Pictures
*   **Shapes (`xdr:sp`):** `CollectSheetShapes()` and `RenderShape()` build vector geometries and companion text overlays [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Shapes.cs:25-111]().
*   **Pictures (`xdr:pic`):** `CollectSheetPictures()` and `TryReadPictureDataUri()` extract embedded image streams into base64 data URIs [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Pictures.cs:24-92]().

**Code Entity Architecture: Excel Preview & Validation Subsystems**
```mermaid
classDiagram
    class ExcelHandler {
        +ViewAsHtml()
        -RenderSheetCharts()
        -RenderExcelChart()
        -CollectSheetShapes()
        -CollectSheetPictures()
        +CheckOverflow()
        +CheckGeneralPrecision()
        +CheckNumericOverflow()
    }
    class RenderStyleArrays {
        +CellFormats
        +Fonts
        +Fills
        +Borders
    }
    class ExcelDataFormatter {
        +TryFormat()
        +ToExcelSerial()
        +FromExcelSerial()
    }
    class ChartSvgRenderer {
        +ThemeAccentColors
        +DefaultColors
        +RenderChartSvgContent()
    }
    class IssueSubtypes {
        +NumericOverflow
        +GeneralPrecisionLoss
    }

    ExcelHandler ..> RenderStyleArrays : "Optimizes styles"
    ExcelHandler ..> ExcelDataFormatter : "Formats numbers"
    ExcelHandler ..> ChartSvgRenderer : "Renders vector charts"
    ExcelHandler ..> IssueSubtypes : "Reports diagnostics"
```
Sources: [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.cs:37-51](), [src/officecli/Handlers/Excel/ExcelHandler.HtmlPreview.Charts.cs:22-107](), [src/officecli/Core/Chart/ChartSvgRenderer.cs:18-35](), [src/officecli/Core/IssueSubtypes.cs:27-41]()

---

## Spreadsheet Checks and Diagnostics

To help maintain workbook data and layout integrity, `OfficeCLI` provides validation passes that inspect workbook contents and report issues via `view issues` [src/officecli/Core/IssueSubtypes.cs:13-91]().

### Overflow and Precision Checks
*   **`CheckOverflow` (`numeric_overflow`):** Scans visible numeric and date cells with explicit, width-stable number formats. If the formatted text exceeds the rendered column width budget, a warning is raised under the format bucket [src/officecli/Core/IssueSubtypes.cs:27-32]().
*   **`CheckGeneralPrecision` (`general_precision_loss`):** Identifies visible `General`-formatted numeric cells whose values exceed 11 significant digits. Excel truncates General display past this threshold or shifts to scientific notation regardless of column width, flagging a precision loss warning [src/officecli/Core/IssueSubtypes.cs:33-41]().
*   **`CheckNumericOverflow`:** Coordinates calculation limits and numeric bounds across sparse cell regions, validating that cached numeric values do not overflow range expectations.

Sources: [src/officecli/Core/IssueSubtypes.cs:27-41](), [src/officecli/Handlers/Excel/ExcelHandler.CheckOverflow.cs:1-15](), [src/officecli/Handlers/Excel/ExcelHandler.CheckGeneralPrecision.cs:1-15](), [src/officecli/Handlers/Excel/ExcelHandler.CheckNumericOverflow.cs:1-15]()

---

# Page: Pivot Tables, Slicers, and OLE

# Pivot Tables, Slicers, and OLE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/excel/pivot-tables.md](examples/excel/pivot-tables.md)
- [examples/excel/pivot-tables.py](examples/excel/pivot-tables.py)
- [examples/excel/pivot-tables.sh](examples/excel/pivot-tables.sh)
- [examples/excel/pivot-tables.xlsx](examples/excel/pivot-tables.xlsx)
- [src/officecli/Core/Chart/ChartHelper.Advanced.cs](src/officecli/Core/Chart/ChartHelper.Advanced.cs)
- [src/officecli/Core/OleHelper.cs](src/officecli/Core/OleHelper.cs)
- [src/officecli/Core/PivotTableHelper.Cache.cs](src/officecli/Core/PivotTableHelper.Cache.cs)
- [src/officecli/Core/PivotTableHelper.Definition.cs](src/officecli/Core/PivotTableHelper.Definition.cs)
- [src/officecli/Core/PivotTableHelper.Parse.cs](src/officecli/Core/PivotTableHelper.Parse.cs)
- [src/officecli/Core/PivotTableHelper.Readback.cs](src/officecli/Core/PivotTableHelper.Readback.cs)
- [src/officecli/Core/PivotTableHelper.Render.cs](src/officecli/Core/PivotTableHelper.Render.cs)
- [src/officecli/Core/PivotTableHelper.Set.cs](src/officecli/Core/PivotTableHelper.Set.cs)
- [src/officecli/Core/PivotTableHelper.cs](src/officecli/Core/PivotTableHelper.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Add.Cf.cs](src/officecli/Handlers/Excel/ExcelHandler.Add.Cf.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Add.Drawings.cs](src/officecli/Handlers/Excel/ExcelHandler.Add.Drawings.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Add.Tables.cs](src/officecli/Handlers/Excel/ExcelHandler.Add.Tables.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Helpers.Drawing.cs](src/officecli/Handlers/Excel/ExcelHandler.Helpers.Drawing.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Helpers.Validation.cs](src/officecli/Handlers/Excel/ExcelHandler.Helpers.Validation.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Set.Drawings.cs](src/officecli/Handlers/Excel/ExcelHandler.Set.Drawings.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Set.Tables.cs](src/officecli/Handlers/Excel/ExcelHandler.Set.Tables.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Slicer.cs](src/officecli/Handlers/Excel/ExcelHandler.Slicer.cs)

</details>



## Purpose and Scope

This page documents the internal architecture of OfficeCLI's advanced workbook and presentation subsystems: the `PivotTableHelper` pipeline (spanning definition, caching, parsing, property setting, readback, and literal rendering), pivot-backed slicer interop, and the `OleHelper` embedded-object management system. These subsystems handle complex OpenXML structures that bridge spreadsheet calculation caches, shape trees, and binary or packaged OLE payloads across Excel (`.xlsx`) and PowerPoint (`.pptx`) formats.

Sources: `[src/officecli/Core/PivotTableHelper.cs:1-153]()`, `[src/officecli/Core/OleHelper.cs:]()`, `[src/officecli/Handlers/Excel/ExcelHandler.Slicer.cs:1-120]()`

---

## 1. PivotTableHelper Subsystem Architecture

The pivot table feature set is managed via the static partial class `PivotTableHelper`, which coordinates between workbook-level `PivotTableCacheDefinitionPart` elements and worksheet-level `PivotTablePart` components `[src/officecli/Core/PivotTableHelper.cs:10-15]()`.

### XML Sanitization and Key Canonicalization
Pivot properties arrive from CLI flags (`--prop`), batch JSON payloads, or programmatic dictionaries with varied casing and legacy spellings. `PivotTableHelper` normalizes these inputs via a dictionary mapping `_pivotKeyAliases` (such as mapping `rowfield`, `rowfields`, and `row` to the canonical key `rows`) `[src/officecli/Core/PivotTableHelper.cs:80-149]`.

Furthermore, because Excel caches source cell text in shared items and field groups (`<s v="..."/>`), cell values containing control characters or NUL bytes can cause `XmlWriter` exceptions during save cycles. `SanitizeXmlText` filters out non-printable characters while preserving valid tabs (`U+0009`), line feeds (`U+000A`), carriage returns (`U+000D`), and standard Unicode code points `[src/officecli/Core/PivotTableHelper.cs:23-77]`:

```csharp
internal static string SanitizeXmlText(string? s)
{
    // Drops illegal XML 1.0 code units and NUL bytes before cache emission
}
```

Sources: `[src/officecli/Core/PivotTableHelper.cs:23-149]()`

### Pivot Definition and Style Management
Workbook style indexes and number formats are mapped to pivot fields via `ResolveColumnNumFmtIds` `[src/officecli/Core/PivotTableHelper.Definition.cs:20-38]()`. The `<pivotTableStyleInfo>` element is managed via `EnsurePivotTableStyle`, which sets default layout toggles (row/col headers enabled, striping disabled, last column enabled) while respecting individual mutations `[src/officecli/Core/PivotTableHelper.Definition.cs:57-71]()`.

To ensure compatibility with Excel slicers, pivot definitions set `UpdatedVersion = 4` (marking the file as saved by Excel 2010 or later), which is required for Excel to bind slicer caches correctly `[src/officecli/Core/PivotTableHelper.Definition.cs:140-153]()`.

Sources: `[src/officecli/Core/PivotTableHelper.Definition.cs:20-153]()`

### Render Pipeline and Sheet Normalization
Unlike generators that rely exclusively on definitions for Excel to evaluate on open, `RenderPivotIntoSheet` computes aggregation matrices (sum, count, average, min, max) directly from column data and writes literal cells into the target worksheet's `SheetData` `[src/officecli/Core/PivotTableHelper.Render.cs:31-38]()`. 

Because specialized and general renderers append fresh `<row>` and `<c>` elements, overlapping anchors can introduce duplicate cell references that real Excel rejects (`0x800A03EC`). `NormalizeRenderedSheetData` resolves this by merging duplicate row indices, ensuring pivot output wins, and re-sorting row and column indices `[src/officecli/Core/PivotTableHelper.Render.cs:54-98]()`.

Sources: `[src/officecli/Core/PivotTableHelper.Render.cs:31-98]()`

---

## 2. Slicer Support and Interoperability

Slicers hang off existing pivot tables and require precise cross-referencing across six distinct packaging layers, managed primarily in `ExcelHandler.Slicer.cs` `[src/officecli/Handlers/Excel/ExcelHandler.Slicer.cs:17-46]()`:

1. **`SlicerCachePart`** (workbook-level cache definition) `[src/officecli/Handlers/Excel/ExcelHandler.Slicer.cs:22-26]()`.
2. **`SlicersPart`** (worksheet-level visual definition) `[src/officecli/Handlers/Excel/ExcelHandler.Slicer.cs:27-28]()`.
3. **Workbook Extension List** registering the cache URI `{BBE1A952-AA13-448e-AADC-164F8A28A991}` `[src/officecli/Handlers/Excel/ExcelHandler.Slicer.cs:29-31]()`.
4. **Worksheet Extension List** registering the slicer list URI `{A8765BA9-456A-4dab-B4F3-ACF838C121DE}` (avoiding table-backed URI mismatches) `[src/officecli/Handlers/Excel/ExcelHandler.Slicer.cs:32-34]()`.
5. **Drawing Anchor** (`DrawingsPart`/`WorksheetDrawing`) utilizing `AlternateContent` with an `a14`/`sle` choice fallback structure `[src/officecli/Handlers/Excel/ExcelHandler.Slicer.cs:35-40]()`.

When adding a slicer via path operations, `AddSlicer` validates the target pivot table reference (supporting both path notation like `/Sheet1/pivottable[1]` and named resolution via `tableName=`) before instantiating parts or writing extension lists `[src/officecli/Handlers/Excel/ExcelHandler.Slicer.cs:67-120]()`.

Sources: `[src/officecli/Handlers/Excel/ExcelHandler.Slicer.cs:17-120]()`

---

## 3. OleHelper Embedded-Object Handling

Embedded OLE objects are supported across both workbooks (`ExcelHandler.Add.Drawings.cs`) and presentation packages via `OleHelper`.

### VML Shape ID Allocation in Excel
Legacy VML shapes and modern OLE objects share the `_x0000_s{N}` namespace inside a worksheet's `VmlDrawingPart`. Colliding IDs corrupt the workbook package. `AllocateNextVmlShapeId` scans every existing `OleObject.ShapeId` and parses VML streams to allocate a unique ID starting above Excel's conventional `1025` base `[src/officecli/Handlers/Excel/ExcelHandler.Add.Drawings.cs:27-49]()`.

```csharp
private uint AllocateNextVmlShapeId(WorksheetPart worksheet)
{
    // Scans sheet descriptors and VmlDrawingPart streams to compute max + 1
}
```

Sources: `[src/officecli/Handlers/Excel/ExcelHandler.Add.Drawings.cs:27-49]()`

### Embedding Safeguards and Parts
When embedding objects, `AddOle` extracts the source payload via `OleHelper.AddEmbeddedPart`, generates icon preview parts via `OleHelper.CreateIconPart`, and resolves ProgIDs `[src/officecli/Handlers/Excel/ExcelHandler.Add.Drawings.cs:51-117]()`. 
To prevent self-embedding corruption (where a resident session locks its own input file), `AddOle` validates path equality against the active `_filePath` and aborts if a workbook attempts to embed itself `[src/officecli/Handlers/Excel/ExcelHandler.Add.Drawings.cs:79-92]()`.

Sources: `[src/officecli/Handlers/Excel/ExcelHandler.Add.Drawings.cs:51-117]()`, `[src/officecli/Core/OleHelper.cs:]()`

---

## 4. Data Flow: Natural Language to Code Entity Space

The following diagrams bridge natural language user commands and API invocations to their corresponding internal code entities within OfficeCLI.

### Diagram 1: Pivot Table and Slicer Command Flow
```mermaid
graph TD
    CLI["CLI Command / API Request"] --> ExcelAdd["ExcelHandler.Add.Tables.cs"]
    ExcelAdd --> PivotCheck{"Type: pivottable?"}
    PivotCheck -->|Yes| PivotHelper["PivotTableHelper.cs"]
    PivotHelper --> DefBuild["PivotTableHelper.Definition.cs"]
    PivotHelper --> CacheBuild["PivotTableHelper.Cache.cs"]
    PivotHelper --> Render["PivotTableHelper.Render.RenderPivotIntoSheet"]
    Render --> Norm["NormalizeRenderedSheetData"]
    
    ExcelAdd --> SlicerCheck{"Type: slicer?"}
    SlicerCheck -->|Yes| SlicerAdd["ExcelHandler.Slicer.cs:AddSlicer"]
    SlicerAdd --> ExtList["Workbook/Worksheet ExtLst Parts"]
    SlicerAdd --> Anchor["WorksheetDrawing AlternateContent"]
```
Sources: `[src/officecli/Handlers/Excel/ExcelHandler.Add.Tables.cs:17-44]()`, `[src/officecli/Core/PivotTableHelper.cs:10-15]()`, `[src/officecli/Core/PivotTableHelper.Render.cs:31-98]()`, `[src/officecli/Handlers/Excel/ExcelHandler.Slicer.cs:67-120]()`

### Diagram 2: OLE Object Embedding Flow
```mermaid
graph TD
    Req["Add OLE Object Request"] --> AddDrawings["ExcelHandler.Add.Drawings.cs:AddOle"]
    AddDrawings --> SelfCheck["Path Equality Check against _filePath"]
    SelfCheck -->|Valid| SrcReq["OleHelper.RequireSource"]
    SrcReq --> EmbedPart["OleHelper.AddEmbeddedPart"]
    SrcReq --> IconPart["OleHelper.CreateIconPart"]
    AddDrawings --> VmlAlloc["AllocateNextVmlShapeId"]
    VmlAlloc --> VmlPart["VmlDrawingPart Registration"]
    EmbedPart --> SheetObj["Worksheet > OleObject Node"]
```
Sources: `[src/officecli/Handlers/Excel/ExcelHandler.Add.Drawings.cs:27-117]()`, `[src/officecli/Core/OleHelper.cs:]()`

---

# Page: Excel Batch Emitter (dump)

# Excel Batch Emitter (dump)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/officecli/Core/Formula/FormulaEvaluator.Complex.cs](src/officecli/Core/Formula/FormulaEvaluator.Complex.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.Functions.cs](src/officecli/Core/Formula/FormulaEvaluator.Functions.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.Helpers.cs](src/officecli/Core/Formula/FormulaEvaluator.Helpers.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.References.cs](src/officecli/Core/Formula/FormulaEvaluator.References.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.Regression.cs](src/officecli/Core/Formula/FormulaEvaluator.Regression.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.Securities.cs](src/officecli/Core/Formula/FormulaEvaluator.Securities.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.SpecialFunctions.cs](src/officecli/Core/Formula/FormulaEvaluator.SpecialFunctions.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.Spill.cs](src/officecli/Core/Formula/FormulaEvaluator.Spill.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.SpillLambda.cs](src/officecli/Core/Formula/FormulaEvaluator.SpillLambda.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.Statistics.cs](src/officecli/Core/Formula/FormulaEvaluator.Statistics.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.Statistics2.cs](src/officecli/Core/Formula/FormulaEvaluator.Statistics2.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.Statistics3.cs](src/officecli/Core/Formula/FormulaEvaluator.Statistics3.cs)
- [src/officecli/Core/Formula/FormulaEvaluator.cs](src/officecli/Core/Formula/FormulaEvaluator.cs)
- [src/officecli/Core/Formula/ModernFunctionQualifier.cs](src/officecli/Core/Formula/ModernFunctionQualifier.cs)
- [src/officecli/Core/NumericText.cs](src/officecli/Core/NumericText.cs)
- [src/officecli/Core/WorksheetBloatFilter.cs](src/officecli/Core/WorksheetBloatFilter.cs)
- [src/officecli/Handlers/Excel/ExcelBatchEmitter.Elements.cs](src/officecli/Handlers/Excel/ExcelBatchEmitter.Elements.cs)
- [src/officecli/Handlers/Excel/ExcelBatchEmitter.cs](src/officecli/Handlers/Excel/ExcelBatchEmitter.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.ChartCache.cs](src/officecli/Handlers/Excel/ExcelHandler.ChartCache.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.DumpSupport.cs](src/officecli/Handlers/Excel/ExcelHandler.DumpSupport.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.DynamicArray.cs](src/officecli/Handlers/Excel/ExcelHandler.DynamicArray.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Helpers.Cell.cs](src/officecli/Handlers/Excel/ExcelHandler.Helpers.Cell.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Helpers.Node.cs](src/officecli/Handlers/Excel/ExcelHandler.Helpers.Node.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Helpers.Sheet.cs](src/officecli/Handlers/Excel/ExcelHandler.Helpers.Sheet.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Set.Charts.cs](src/officecli/Handlers/Excel/ExcelHandler.Set.Charts.cs)

</details>



## Purpose and Scope

This page documents the technical implementation of the Excel batch emission subsystem, centered around `ExcelBatchEmitter` and `ExcelHandler.DumpSupport.cs`. This subsystem serializes an Excel workbook (`.xlsx`) into a sequence of replayable CLI batch operations (`add`, `set`, `import`). It handles sparse-grid representation, baseline CSV data importing, corrective type-casting overlays, formula preservation, style enumeration, chart cache handling, and worksheet bloat filtering.

Sources: `[src/officecli/Handlers/Excel/ExcelBatchEmitter.cs:15-34]`, `[src/officecli/Handlers/Excel/ExcelHandler.DumpSupport.cs:13-22]()`

---

## Architecture and Serialization Strategy

Unlike PowerPoint (`.pptx`) and Word (`.docx`) documents—which follow ordered child-list document models—Excel workbooks are sparse 2D data grids addressed via paths like `/Sheet1/A1`. Emitting 100,000 individual `add cell` commands would severely degrade performance and result in bloated batch scripts. 

To solve this, `ExcelBatchEmitter` employs a multi-layered serialization strategy:
1. **Workbook and Sheet Settings**: Emits workbook-level properties, calculation settings, and sheet metadata (`[src/officecli/Handlers/Excel/ExcelBatchEmitter.cs:126-126]()`).
2. **Value Baseline via Import**: Bulk cell values are serialized into a CSV data baseline (`import`), replayed efficiently through `ExcelHandler.Import` (`[src/officecli/Handlers/Excel/ExcelBatchEmitter.cs:19-19]()`).
3. **Corrective Set Layer**: Emits corrective `set` operations for cells where CSV import type-detection would misinterpret values (e.g., text-formatted numbers like `"123"`, booleans like `"TRUE"`, ISO date strings, quote-prefixed strings, error values, and array formulas) (`[src/officecli/Handlers/Excel/ExcelBatchEmitter.cs:20-24]()`).
4. **Format & Style Layer**: Emits row heights, column widths, merged ranges, conditional formatting, and run-length grouped cell styles (`[src/officecli/Handlers/Excel/ExcelBatchEmitter.cs:25-27]()`).
5. **Deferred Element Passes**: Tables, charts, sparklines, and drawings are emitted in secondary passes after data sheets are fully established to ensure valid cross-sheet reference resolution (`[src/officecli/Handlers/Excel/ExcelBatchEmitter.Elements.cs:15-35]()`).

```mermaid
graph TD
    UserCommand[""dump --format batch""] --> ExcelEmit[""ExcelBatchEmitter.EmitExcel()""]
    ExcelEmit --> WbSettings[""EmitWorkbookSettings()""]
    ExcelEmit --> SheetBaseline[""CSV Import Baseline""]
    SheetBaseline --> CorrectiveSet[""Corrective set Layer (Types/Formulas)""]
    CorrectiveSet --> FormatLayer[""Format & Style Layer (Styles/Merges)""]
    FormatLayer --> ElementPass[""EmitSheetElements() & EmitChartsPass()""]
    
    subgraph "Code Entity Space"
        ExcelEmit
        WbSettings
        SheetBaseline
        CorrectiveSet
        FormatLayer
        ElementPass
    end

    Sources: ["src/officecli/Handlers/Excel/ExcelBatchEmitter.cs:15-35", "src/officecli/Handlers/Excel/ExcelBatchEmitter.Elements.cs:15-35"]
```

Sources: `[src/officecli/Handlers/Excel/ExcelBatchEmitter.cs:15-34]`, `[src/officecli/Handlers/Excel/ExcelBatchEmitter.Elements.cs:15-35]()`

---

## Dump Support and Enumeration Layer

The read-only enumeration surface resides inside `ExcelHandler.DumpSupport.cs`, providing the lower-level API required by `ExcelBatchEmitter` to inspect sheets, rows, cells, and workbook nodes without modifying state.

### Key Enumeration Functions
* `GetDumpSheetNames()`: Returns worksheet names in workbook tab order (`[src/officecli/Handlers/Excel/ExcelHandler.DumpSupport.cs:23-24]()`).
* `GetDumpWorkbookNode()`: Serializes workbook settings (`date1904`, calculation mode, active tab, structure locks) and core package properties (`title`, `author`, `subject`) into a `/workbook` `DocumentNode` (`[src/officecli/Handlers/Excel/ExcelHandler.DumpSupport.cs:30-46]()`).
* `GetDumpRowNodes(string sheetName)`: Iterates through all rows and populated/styled cells in a sheet. It bypasses standard bulk extraction limits to retain styled-empty cells (`<c s="1"/>`), ensuring visual formatting like filled header bands or bordered empty grids are preserved (`[src/officecli/Handlers/Excel/ExcelHandler.DumpSupport.cs:59-64]()`).

```mermaid
graph TD
    DumpEntry[""ExcelBatchEmitter.EmitExcel()""] --> GetSheets[""ExcelHandler.GetDumpSheetNames()""]
    DumpEntry --> GetWb[""ExcelHandler.GetDumpWorkbookNode()""]
    DumpEntry --> GetRows[""ExcelHandler.GetDumpRowNodes(sheetName)""]
    
    subgraph "ExcelHandler.DumpSupport.cs"
        GetSheets
        GetWb
        GetRows
        GetRows --> FormulaEval[""FormulaEvaluator Per Sheet""]
        GetRows --> CellNode[""CellToNode() Serialization""]
    end

    Sources: ["src/officecli/Handlers/Excel/ExcelHandler.DumpSupport.cs:23-70"]
```

Sources: `[src/officecli/Handlers/Excel/ExcelHandler.DumpSupport.cs:13-70]()`

---

## Sheet Elements and Advanced Emitters

`ExcelBatchEmitter.Elements.cs` coordinates the emission of complex sheet-level structures. Because these elements often rely on underlying data cells, their generation is carefully ordered.

### Element Processing Sequence
1. **Tables**: Transcribes `/Sheet/table[N]` nodes into `add` table commands, handling header rows, totals rows, and totals row functions via `MapTotalsRowFunction` (`[src/officecli/Handlers/Excel/ExcelBatchEmitter.Elements.cs:79-130]()`).
2. **Conditional Formats & Validations**: Serializes rules and data validation parameters.
3. **Sparklines & Drawings**: Emits sparkline groups, pictures, shapes, and OLE objects.
4. **Deferred Charts Pass (`EmitChartsPass`)**: Charts and extended chart types (`ChartEx`) are emitted last. This ensures that cross-sheet series references (e.g., `Sheet2!$B$2:$B$5` referenced from a chart on `Sheet1`) successfully resolve against pre-populated numeric caches (`[src/officecli/Handlers/Excel/ExcelBatchEmitter.Elements.cs:68-75]()`).
5. **AutoFilter Criteria**: Inspects `<filterColumn>` children under sheet autofilters and re-emits them using `add --type autofilter` (`[src/officecli/Handlers/Excel/ExcelBatchEmitter.Elements.cs:44-60]()`).

Sources: `[src/officecli/Handlers/Excel/ExcelBatchEmitter.Elements.cs:15-130]()`

---

## Cell, Sheet, and Path Helpers

Serialization and re-hydration rely on specialized utility methods for path normalization, text decoding, and sheet validation.

### Path Normalization
`NormalizeExcelPath` standardizes native Excel notation (such as `Sheet1!A1` or `Sheet1!1:1`) into absolute DOM paths (`/Sheet1/A1` or `/Sheet1/row[1]`), handling single-quote escaping for sheet names containing spaces or special characters (`[src/officecli/Handlers/Excel/ExcelHandler.Helpers.Sheet.cs:101-125]()`).

### Phonetic Guide Filtering
`RstTextWithoutPhonetic` extracts text from shared-string items (`<si>`) or inline strings (`<is>`) while stripping out `<rPh>` phonetic guide elements. This prevents Japanese or Chinese ruby text annotations from duplicating base character strings during readback (`[src/officecli/Handlers/Excel/ExcelHandler.Helpers.Cell.cs:41-55]()`).

Sources: `[src/officecli/Handlers/Excel/ExcelHandler.Helpers.Sheet.cs:101-158]`, `[src/officecli/Handlers/Excel/ExcelHandler.Helpers.Cell.cs:41-55]()`

---

## Chart Cache Handling and Worksheet Bloat Filtering

### Chart Cache Handling
When exporting charts, `ExcelBatchEmitter` ensures numeric caches (`numCache`) are fully populated. If a chart series points to external or remote ranges, the emitter embeds serialized data points so that headless viewers or non-recalculating spreadsheet software render the chart correctly without requiring an immediate full-recalculation pass.

### Worksheet Bloat Filtering
To prevent performance degradation on large spreadsheets, OfficeCLI integrates worksheet bloat filters (`WorksheetBloatFilter.cs`). During dump operations, empty or redundant XML nodes (such as unstyled, unpopulated cells generated by external editors) are pruned from the DOM tree. Conversely, styled empty cells (`<c s="N"/>`) are explicitly retained when they carry formatting attributes (`customFormat`, borders, or background fills) to prevent visual regression during round-trips (`[src/officecli/Handlers/Excel/ExcelHandler.DumpSupport.cs:126-128]()`).

Sources: `[src/officecli/Handlers/Excel/ExcelHandler.DumpSupport.cs:120-133]`, `[src/officecli/Core/WorksheetBloatFilter.cs]()`

---

# Page: Word Handler (.docx)

# Word Handler (.docx)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [schemas/help/docx/picture.json](schemas/help/docx/picture.json)
- [schemas/help/docx/revision.json](schemas/help/docx/revision.json)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Table.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Table.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.AuxParts.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.AuxParts.cs)
- [src/officecli/Handlers/Word/WordBatchEmitter.AuxParts.cs](src/officecli/Handlers/Word/WordBatchEmitter.AuxParts.cs)
- [src/officecli/Handlers/Word/WordBatchEmitter.Paragraph.cs](src/officecli/Handlers/Word/WordBatchEmitter.Paragraph.cs)
- [src/officecli/Handlers/Word/WordBatchEmitter.Resources.cs](src/officecli/Handlers/Word/WordBatchEmitter.Resources.cs)
- [src/officecli/Handlers/Word/WordBatchEmitter.Table.cs](src/officecli/Handlers/Word/WordBatchEmitter.Table.cs)
- [src/officecli/Handlers/Word/WordBatchEmitter.cs](src/officecli/Handlers/Word/WordBatchEmitter.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Media.cs](src/officecli/Handlers/Word/WordHandler.Add.Media.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Misc.cs](src/officecli/Handlers/Word/WordHandler.Add.Misc.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Table.cs](src/officecli/Handlers/Word/WordHandler.Add.Table.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Text.cs](src/officecli/Handlers/Word/WordHandler.Add.Text.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.cs](src/officecli/Handlers/Word/WordHandler.Add.cs)
- [src/officecli/Handlers/Word/WordHandler.Helpers.cs](src/officecli/Handlers/Word/WordHandler.Helpers.cs)
- [src/officecli/Handlers/Word/WordHandler.ImageHelpers.cs](src/officecli/Handlers/Word/WordHandler.ImageHelpers.cs)
- [src/officecli/Handlers/Word/WordHandler.Navigation.cs](src/officecli/Handlers/Word/WordHandler.Navigation.cs)
- [src/officecli/Handlers/Word/WordHandler.Set.Element.cs](src/officecli/Handlers/Word/WordHandler.Set.Element.cs)
- [src/officecli/Handlers/Word/WordHandler.Set.Revision.cs](src/officecli/Handlers/Word/WordHandler.Set.Revision.cs)
- [src/officecli/Handlers/Word/WordHandler.Set.cs](src/officecli/Handlers/Word/WordHandler.Set.cs)
- [src/officecli/Handlers/WordHandler.cs](src/officecli/Handlers/WordHandler.cs)

</details>



The `WordHandler` is a partial-class system implementing the `IDocumentHandler` interface (`[src/officecli/Handlers/WordHandler.cs:11-12]()`) to manage Microsoft Word `.docx` documents. It provides comprehensive support for querying, navigating, and mutating document structures based on an XPath-like path addressing scheme. The handler translates high-level CLI and API commands into precise OpenXML element operations, covering paragraphs, tables, styles, headers/footers, and advanced Word-specific features.

---

### Architecture Overview

The `WordHandler` implementation is partitioned across multiple partial class files, each responsible for a distinct subsystem of the document lifecycle:

| File | Responsibility |
| :--- | :--- |
| `WordHandler.Navigation.cs` | Implements document path parsing, element resolution, and tree navigation. Includes performance caches for paragraph indexing [src/officecli/Handlers/Word/WordHandler.Navigation.cs:15-24](). |
| `WordHandler.Query.cs` | Implements the `Get()` and `Query()` APIs to build and return `DocumentNode` representations and handle binary extractions. |
| `WordHandler.Add.cs` | Core logic for inserting new elements, handling positional insert flags (`--before`, `--after`) and indexing [src/officecli/Handlers/Word/WordHandler.Add.cs:18-54](). |
| `WordHandler.Set.cs` | Entry point for updating element properties, find-and-replace, and revision tracking dispatch [src/officecli/Handlers/Word/WordHandler.Set.cs:70-125](). |
| `WordHandler.Helpers.cs` | Internal utilities for unit conversion (twips, EMUs), BCP-47 language validation, and host part relationship resolution [src/officecli/Handlers/Word/WordHandler.Helpers.cs:19-79](). |
| `WordHandler.Add.Text.cs` | Specialized logic for adding paragraphs and rich text runs, including newline normalization and style resolution [src/officecli/Handlers/Word/WordHandler.Add.Text.cs:13-74](). |
| `WordHandler.Add.Table.cs` | Advanced table construction supporting default border seeding, grid parsing, and cell properties [src/officecli/Handlers/Word/WordHandler.Add.Table.cs:45-126](). |
| `WordHandler.Add.Misc.cs` | Methods for inserting comments, bookmarks, and complex range markers [src/officecli/Handlers/Word/WordHandler.Add.Misc.cs:13-69](). |
| `WordHandler.Set.Element.cs` | Per-element property setters for bookmarks, comments, and Content Controls (SDT) [src/officecli/Handlers/Word/WordHandler.Set.Element.cs:31-120](). |
| `WordBatchEmitter.cs` | Logic for converting a live document into a replayable sequence of CLI commands for `dump --format batch` [src/officecli/Handlers/Word/WordBatchEmitter.Paragraph.cs:11-48](). |

Sources:
[src/officecli/Handlers/WordHandler.cs:11-12](), [src/officecli/Handlers/Word/WordHandler.Navigation.cs:15-24](), [src/officecli/Handlers/Word/WordHandler.Add.cs:18-54](), [src/officecli/Handlers/Word/WordHandler.Set.cs:70-125](), [src/officecli/Handlers/Word/WordHandler.Helpers.cs:19-79](), [src/officecli/Handlers/Word/WordHandler.Add.Text.cs:13-74](), [src/officecli/Handlers/Word/WordHandler.Add.Table.cs:45-126](), [src/officecli/Handlers/Word/WordHandler.Add.Misc.cs:13-69](), [src/officecli/Handlers/Word/WordHandler.Set.Element.cs:31-120](), [src/officecli/Handlers/Word/WordBatchEmitter.Paragraph.cs:11-48]()

---

### System Mapping: Natural Language to Code Entities

The diagram below bridges natural language user requests and selectors to the internal `WordHandler` code entities and target OpenXML elements.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserCmd[""add paragraph style=Heading1""]
        UserPath[""/body/p[5]/r[2]""]
        UserQuery[""query p:contains('Summary')""]
    end

    subgraph "Code_Entity_Space"
        WordHandler[""WordHandler.cs""]
        GetAPI[""Get(path)""]
        AddPara[""AddParagraph()""]
        SetAPI[""Set(path, props)""]
        Nav[""NavigateToElement()""]
    end

    subgraph "OpenXML_Space"
        W_P[""w:p (Paragraph)""]
        W_R[""w:r (Run)""]
        W_Styles[""w:styles (StyleDefinitionsPart)""]
    end

    UserCmd --> AddPara
    UserPath --> Nav
    UserQuery --> GetAPI
    AddPara --> W_P
    Nav --> W_R
    GetAPI --> Nav
    SetAPI --> Nav
    W_P --> W_Styles
```

Sources:
[src/officecli/Handlers/Word/WordHandler.Navigation.cs:118-140](), [src/officecli/Handlers/Word/WordHandler.Add.Text.cs:13-74](), [src/officecli/Handlers/Word/WordHandler.Set.cs:70-125](), [src/officecli/Handlers/Word/WordHandler.Add.cs:18-54]()

---

### Navigation and Path Addressing Overview

The handler uses a 1-based XPath-style addressing scheme to locate elements within the OpenXML package structure (`[src/officecli/Handlers/Word/WordHandler.Navigation.cs:118-140]()`).

```mermaid
graph LR
    Path[""/body/p[3]/r[1]""]
    Nav[""WordHandler.Navigation.cs""]
    
    subgraph "OpenXML_Structure"
        Body[""MainDocumentPart.Document.Body""]
        Para[""Paragraph [3]""]
        Run[""Run [1]""]
    end

    Path --> Nav
    Nav --> Body
    Body --> Para
    Para --> Run
```

- **Root Segments**: Supports `/body`, `/styles`, `/header[n]`, `/footer[n]`, `/numbering`, and `/comments` (`[src/officecli/Handlers/Word/WordHandler.Navigation.cs:118-140]()`).
- **Performance Caches**: Utilizes `_lastBodyParagraph` and `_bodyParaCount` caches to prevent $O(n^2)$ penalties during large batch replays (`[src/officecli/Handlers/Word/WordHandler.Navigation.cs:15-24]()`).
- **Style Indexing**: Employs a lazily built `_styleByIdCache` to perform $O(1)$ style-chain resolution per based-on hop (`[src/officecli/Handlers/WordHandler.cs:21-76]()`).

Sources:
[src/officecli/Handlers/Word/WordHandler.Navigation.cs:15-140](), [src/officecli/Handlers/WordHandler.cs:21-76]()

---

### Sub-Topics and Child Pages

#### 1. Reading and Querying Documents
Covering `WordHandler.Navigation.cs` and `Query.cs`, this section details path parsing, body caches, element resolution, and selectors (`[src/officecli/Handlers/Word/WordHandler.Navigation.cs:15-140]()`). It supports multiple view modes (`text`, `annotated`, `outline`, `stats`, `issues`), sections, styles, numbering, footnotes, and document settings.
For details, see [Reading and Querying Documents](#5.1).

#### 2. Modifying Documents: Add and Set
Covering `WordHandler.Add.*`, `Set.*`, and helper methods (`[src/officecli/Handlers/Word/WordHandler.Set.cs:70-125]`, `[src/officecli/Handlers/Word/WordHandler.Add.cs:18-54]()`), this subsystem handles paragraphs, runs, tables, structure, headers/footers, watermarks, content controls (SDT), find-and-replace, tracked revisions, and Twips unit parsing.
For details, see [Modifying Documents: Add and Set](#5.2).

#### 3. Text, Media, Fields, and Form Fields
Managing rich text run formatting, image embedding and sizing via `ImageHelpers` (`[src/officecli/Handlers/Word/WordHandler.ImageHelpers.cs]()`), mutations, Markdown conversion, and field codes (`TOC`, `PAGE`, `SEQ`, `IF`) via `Helpers.Field` and `SeqEval`, this subsystem also controls legacy form fields and internationalization settings.
For details, see [Text, Media, Fields, and Form Fields](#5.3).

#### 4. Word HTML Preview
The Word HTML preview pipeline renders `.docx` files through `ViewAsHtml()` and `ViewAsHtmlCore()`, utilizing `HtmlRenderContext`, the ECMA-376 style cascade (`StyleList.cs`), element renderers, list marker CSS, pagination, and `FontMetricsReader`.
For details, see [Word HTML Preview](#5.4).

#### 5. Word Batch Emitter (dump)
`WordBatchEmitter` and its partials (`Paragraph`, `Table`, `Charts`, `Fields`, `Resources`, `AuxParts`, `Filters`) convert a live document into a replayable batch sequence (`[src/officecli/Handlers/Word/WordBatchEmitter.Paragraph.cs:11-48]()`), incorporating raw XML canonicalization (`[src/officecli/Handlers/Word/WordBatchEmitter.Resources.cs:71-133]()`) and unsupported-feature warnings.
For details, see [Word Batch Emitter (dump)](#5.5).

Sources:
[src/officecli/Handlers/Word/WordHandler.Navigation.cs:15-140](), [src/officecli/Handlers/Word/WordHandler.Set.cs:70-125](), [src/officecli/Handlers/Word/WordHandler.Add.cs:18-54](), [src/officecli/Handlers/Word/WordBatchEmitter.Paragraph.cs:11-48](), [src/officecli/Handlers/Word/WordBatchEmitter.Resources.cs:71-133]()

---

# Page: Reading and Querying Documents

# Reading and Querying Documents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [schemas/help/_shared/root-metadata.json](schemas/help/_shared/root-metadata.json)
- [schemas/help/docx/document.json](schemas/help/docx/document.json)
- [schemas/help/docx/section.json](schemas/help/docx/section.json)
- [schemas/help/pptx/presentation.json](schemas/help/pptx/presentation.json)
- [schemas/help/xlsx/workbook.json](schemas/help/xlsx/workbook.json)
- [src/officecli/CommandBuilder.View.cs](src/officecli/CommandBuilder.View.cs)
- [src/officecli/Core/HtmlScreenshot.cs](src/officecli/Core/HtmlScreenshot.cs)
- [src/officecli/Core/IssueSubtypes.cs](src/officecli/Core/IssueSubtypes.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.CheckGeneralPrecision.cs](src/officecli/Handlers/Excel/ExcelHandler.CheckGeneralPrecision.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.CheckNumericOverflow.cs](src/officecli/Handlers/Excel/ExcelHandler.CheckNumericOverflow.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Set.Workbook.cs](src/officecli/Handlers/Excel/ExcelHandler.Set.Workbook.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.View.cs](src/officecli/Handlers/Excel/ExcelHandler.View.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Table.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Table.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Presentation.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.Presentation.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.View.cs](src/officecli/Handlers/Pptx/PowerPointHandler.View.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Misc.cs](src/officecli/Handlers/Word/WordHandler.Add.Misc.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Structure.cs](src/officecli/Handlers/Word/WordHandler.Add.Structure.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Table.cs](src/officecli/Handlers/Word/WordHandler.Add.Table.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Text.cs](src/officecli/Handlers/Word/WordHandler.Add.Text.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.cs](src/officecli/Handlers/Word/WordHandler.Add.cs)
- [src/officecli/Handlers/Word/WordHandler.Helpers.cs](src/officecli/Handlers/Word/WordHandler.Helpers.cs)
- [src/officecli/Handlers/Word/WordHandler.Navigation.DocSettings.cs](src/officecli/Handlers/Word/WordHandler.Navigation.DocSettings.cs)
- [src/officecli/Handlers/Word/WordHandler.Navigation.cs](src/officecli/Handlers/Word/WordHandler.Navigation.cs)
- [src/officecli/Handlers/Word/WordHandler.Query.cs](src/officecli/Handlers/Word/WordHandler.Query.cs)
- [src/officecli/Handlers/Word/WordHandler.SeqEval.cs](src/officecli/Handlers/Word/WordHandler.SeqEval.cs)
- [src/officecli/Handlers/Word/WordHandler.Set.Dispatch.cs](src/officecli/Handlers/Word/WordHandler.Set.Dispatch.cs)
- [src/officecli/Handlers/Word/WordHandler.Set.DocSettings.cs](src/officecli/Handlers/Word/WordHandler.Set.DocSettings.cs)
- [src/officecli/Handlers/Word/WordHandler.Set.Element.cs](src/officecli/Handlers/Word/WordHandler.Set.Element.cs)
- [src/officecli/Handlers/Word/WordHandler.Set.SectionLayout.cs](src/officecli/Handlers/Word/WordHandler.Set.SectionLayout.cs)
- [src/officecli/Handlers/Word/WordHandler.Set.cs](src/officecli/Handlers/Word/WordHandler.Set.cs)
- [src/officecli/Handlers/Word/WordHandler.View.cs](src/officecli/Handlers/Word/WordHandler.View.cs)

</details>



This leaf page details the reading, navigation, and querying subsystem for `.docx` documents in OfficeCLI, implemented primarily across `WordHandler.Navigation.cs`, `WordHandler.Query.cs`, and associated helper files. It covers DOM path parsing, caching strategies, element resolution, `Get()` and `Query()` APIs, view modes, and specialized attribute resolution.

## Navigation and Path System

OfficeCLI uses a 1-based XPath-like path addressing system tailored to the Word document model. The document root is `/`, with major content structures addressed using stable canonical paths such as `/body` for main content, `/styles` for styles, `/numbering` for lists, and `/header[n]` or `/footer[n]` for headers and footers [src/officecli/Handlers/Word/WordHandler.Navigation.cs:118-131]().

### Implementation Details

The path is parsed into `PathSegment` objects describing simple element selectors, positional indices, and attribute filters [src/officecli/Handlers/Word/WordHandler.Navigation.cs:118-120](). The core resolution method `NavigateToElement` recursively traverses the OpenXML DOM to resolve nodes like paragraphs, tables, styles, footnotes, endnotes, comments, headers, and footers.

| Path Prefix | Target OpenXML Part or Element Type | Reference |
| :---------- | :---------------------------------- | :-------- |
| `/body` | `MainDocumentPart.Document.Body` | [src/officecli/Handlers/Word/WordHandler.Navigation.cs:123-131]() |
| `/styles` | `StyleDefinitionsPart.Styles` | [src/officecli/Handlers/Word/WordHandler.Navigation.cs:133-141]() |
| `/header[n]` | `MainDocumentPart.HeaderParts[n-1].Header` | [src/officecli/Handlers/Word/WordHandler.Navigation.cs:143-156]() |
| `/footer[n]` | `MainDocumentPart.FooterParts[n-1].Footer` | [src/officecli/Handlers/Word/WordHandler.Navigation.cs:157-170]() |
| `/numbering` | `MainDocumentPart.NumberingDefinitionsPart.Numbering` | [src/officecli/Handlers/Word/WordHandler.Navigation.cs:171-174]() |
| `/bookmark[name]` | A specific `BookmarkStart` in the document | [src/officecli/Handlers/Word/WordHandler.Navigation.cs:330-345]() |

### Navigation Performance and Caching

To prevent quadratic cost ($O(N^2)$) during sequential or batch paragraph additions, `WordHandler` maintains an append-monotonic body cache via `_lastBodyParagraph` and `_bodyParaCount` [src/officecli/Handlers/Word/WordHandler.Navigation.cs:15-23](). 

- **`BodyCacheGuard`**: A disposable struct that invalidates the append and body child index caches upon exiting mutation methods [src/officecli/Handlers/Word/WordHandler.Navigation.cs:33-45]().
- **`NavCacheClearGuard`**: Clears run, row, and cell navigation child-index caches on exit when a `Set` operation modifies container child counts (e.g., `set text`) [src/officecli/Handlers/Word/WordHandler.Navigation.cs:47-62](). Property-only sets whose keys exist in `NavCacheSafeSetKeys` leave the guard disarmed to maintain cache efficiency during bulk property application [src/officecli/Handlers/Word/WordHandler.Set.cs:29-68]().

Sources:
- [src/officecli/Handlers/Word/WordHandler.Navigation.cs:15-62]()
- [src/officecli/Handlers/Word/WordHandler.Navigation.cs:118-174]()
- [src/officecli/Handlers/Word/WordHandler.Set.cs:29-68]()

---

## Get() and Query() APIs

OfficeCLI exposes reading APIs `Get(string path, int depth=1)` and `Query(string selector)` to inspect document content and resolve specific elements [src/officecli/Handlers/Word/WordHandler.Query.cs:95-96]().

### Get(string path, int depth)

The `Get` method resolves a single path to a `DocumentNode` representation [src/officecli/Handlers/Word/WordHandler.Query.cs:95-96](). It handles several specialized constructs:
- **Root Node `/`**: Returns a synthetic root node with children representing `/body`, `/styles`, `/header[n]`, `/footer[n]`, `/numbering`, `/footnotes`, `/endnotes`, and `/comments` [src/officecli/Handlers/Word/WordHandler.Navigation.cs:118-131]().
- **Watermark `/watermark`**: Extracts watermark text, color, font, rotation, and opacity properties from VML shapes identified by `WaterMark` in headers [src/officecli/Handlers/Word/WordHandler.Query.cs:156-200]().
- **OLE Objects `/ole[n]`**: Intercepts root-level or parent-scoped OLE object paths and resolves them against a flattened list of embedded objects within runs [src/officecli/Handlers/Word/WordHandler.Query.cs:113-127]().
- **Binary Extraction**: Supports `officecli get --save <dest>` on nodes with backing binary parts (pictures, OLE objects, media). `TryExtractBinary` iterates candidate host parts (main document, headers, footers) to locate the target relationship ID and unwrap CFB `Ole10Native` payloads if necessary [src/officecli/Handlers/Word/WordHandler.Query.cs:31-91]().
- **Revisions `/revision[n]`**: Routes tracked changes through `TryGetRevisionNode` to extract insertions, deletions, and property change records [src/officecli/Handlers/Word/WordHandler.Query.cs:136-140]().

### Query(string selector)

The `Query` API accepts CSS-like selectors, enumerating matching OpenXML elements, filtering by attributes (e.g., `[bold=true]`), and using `IsToggleOn` helpers to correctly evaluate toggle flags where the absence of a value implies `true` [src/officecli/Handlers/Word/WordHandler.Navigation.cs:109-116]().

Sources:
- [src/officecli/Handlers/Word/WordHandler.Navigation.cs:109-131]()
- [src/officecli/Handlers/Word/WordHandler.Query.cs:31-140]()

---

## View Modes and Content Resolution

The Word handler supports multiple view modes implemented in `WordHandler.View.cs` to output document state in various text and structural formats.

### Mode Comparison

| Mode | Description |
| :--- | :--- |
| `text` | Clean text output, stripping formatting markers. |
| `annotated` | Text output augmented with inline style markers, run properties, and path annotations. |
| `outline` | Structural hierarchical view displaying headings and outline levels. |
| `stats` | Document metrics (word count, paragraph count, table count, element breakdowns). |
| `issues` | Validation diagnostics identifying schema errors or structural anomalies. |

### System Mapping: Query Resolution and Natural Language Space

Query Resolution Flow
```mermaid
graph TD
    UserQuery["User Query"] --> GetAPI["WordHandler.Get()"]
    UserQuery --> QueryAPI["WordHandler.Query()"]
    GetAPI --> Nav["WordHandler.Navigation.NavigateToElement()"]
    QueryAPI --> Nav
    Nav --> DOM["OpenXML DOM"]
    DOM --> ParagraphClass["DocumentFormat.OpenXml.Wordprocessing.Paragraph"]
    DOM --> RunClass["DocumentFormat.OpenXml.Wordprocessing.Run"]
```
Sources:
- [src/officecli/Handlers/Word/WordHandler.Query.cs:95-96]()
- [src/officecli/Handlers/Word/WordHandler.Navigation.cs:118-120]()

Natural Language Space to Code Entity Space
```mermaid
graph LR
    subgraph NaturalLanguageConcepts["Natural Language Space"]
        ConceptStyle["Paragraph Style"]
        ConceptBorder["Table Border"]
        ConceptWatermark["Watermark"]
        ConceptRevision["Tracked Change"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ConceptStyle --> AddPara["WordHandler.AddParagraph()"]
        ConceptBorder --> AddTbl["WordHandler.AddTable()"]
        ConceptWatermark --> SetWatermark["WordHandler.SetWatermarkPath()"]
        ConceptRevision --> SetRev["WordHandler.SetRevisionsBySelector()"]
    end

    subgraph OpenXMLClasses["OpenXML Classes"]
        AddPara --> OpenXmlStyle["ParagraphStyleId"]
        AddTbl --> OpenXmlBorders["TableBorders"]
        SetWatermark --> OpenXmlPict["Picture"]
        SetRev --> OpenXmlChange["RunTrackChangeType"]
    end
```
Sources:
- [src/officecli/Handlers/Word/WordHandler.Add.Text.cs:13-74]()
- [src/officecli/Handlers/Word/WordHandler.Add.Table.cs:45-98]()
- [src/officecli/Handlers/Word/WordHandler.Set.Dispatch.cs:19-94]()

---

## Specialized Resolution Logic

### Toggle Elements and Lenient Width Parsing
Word toggle elements (Bold, Italic, Strike, Caps, etc.) evaluate as `ON` when the element exists and its `w:val` attribute is omitted or truthy (`w:val="1"`, `w:val="true"`), and `OFF` when explicitly set to `0`, `false`, or `off` [src/officecli/Handlers/Word/WordHandler.Navigation.cs:69-116](). `SafeWidth` helpers leniently parse width-bearing attributes (e.g., `w:tblInd`, `w:tcMar`) to prevent `FormatException` exceptions when producers emit decimal strings [src/officecli/Handlers/Word/WordHandler.Navigation.cs:75-88]().

### Host Part Resolution
Relationships such as hyperlinks or embedded objects reside in part-specific `.rels` files (Main Document, Header, Footer, Footnotes, Endnotes, or Comments). `ResolveHostPart` walks ancestor elements to locate the correct `OpenXmlPart`, ensuring that external relationships are registered in the appropriate `.rels` file (e.g., `word/_rels/comments.xml.rels`) [src/officecli/Handlers/Word/WordHandler.Helpers.cs:36-69]().

Sources:
- [src/officecli/Handlers/Word/WordHandler.Navigation.cs:69-116]()
- [src/officecli/Handlers/Word/WordHandler.Helpers.cs:36-69]()

---

# Page: Modifying Documents: Add and Set

# Modifying Documents: Add and Set

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [schemas/help/docx/footer.json](schemas/help/docx/footer.json)
- [schemas/help/docx/header.json](schemas/help/docx/header.json)
- [schemas/help/docx/section.json](schemas/help/docx/section.json)
- [schemas/help/docx/style.json](schemas/help/docx/style.json)
- [schemas/help/docx/table-cell.json](schemas/help/docx/table-cell.json)
- [schemas/help/docx/table-row.json](schemas/help/docx/table-row.json)
- [schemas/help/docx/table.json](schemas/help/docx/table.json)
- [schemas/help/pptx/paragraph.json](schemas/help/pptx/paragraph.json)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Table.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Table.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Misc.cs](src/officecli/Handlers/Word/WordHandler.Add.Misc.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Structure.cs](src/officecli/Handlers/Word/WordHandler.Add.Structure.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Table.cs](src/officecli/Handlers/Word/WordHandler.Add.Table.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Text.cs](src/officecli/Handlers/Word/WordHandler.Add.Text.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.cs](src/officecli/Handlers/Word/WordHandler.Add.cs)
- [src/officecli/Handlers/Word/WordHandler.Helpers.SectionTable.cs](src/officecli/Handlers/Word/WordHandler.Helpers.SectionTable.cs)
- [src/officecli/Handlers/Word/WordHandler.Helpers.Style.cs](src/officecli/Handlers/Word/WordHandler.Helpers.Style.cs)
- [src/officecli/Handlers/Word/WordHandler.Helpers.cs](src/officecli/Handlers/Word/WordHandler.Helpers.cs)
- [src/officecli/Handlers/Word/WordHandler.Navigation.cs](src/officecli/Handlers/Word/WordHandler.Navigation.cs)
- [src/officecli/Handlers/Word/WordHandler.Query.cs](src/officecli/Handlers/Word/WordHandler.Query.cs)
- [src/officecli/Handlers/Word/WordHandler.Set.Dispatch.cs](src/officecli/Handlers/Word/WordHandler.Set.Dispatch.cs)
- [src/officecli/Handlers/Word/WordHandler.Set.DocDefaults.cs](src/officecli/Handlers/Word/WordHandler.Set.DocDefaults.cs)
- [src/officecli/Handlers/Word/WordHandler.Set.Element.cs](src/officecli/Handlers/Word/WordHandler.Set.Element.cs)
- [src/officecli/Handlers/Word/WordHandler.Set.SectionLayout.cs](src/officecli/Handlers/Word/WordHandler.Set.SectionLayout.cs)
- [src/officecli/Handlers/Word/WordHandler.Set.cs](src/officecli/Handlers/Word/WordHandler.Set.cs)

</details>



This page details the implementation of document mutation in the Word handler (`.docx`). It covers the insertion of new elements via `Add()`, the modification of existing elements via `Set()`, and the supporting logic for unit conversions, schema ordering, and the find-and-replace engine.

## Overview of Mutation Architecture

The Word mutation system is primarily contained within:

- **WordHandler.Add.cs**: Dispatches insertion requests to specialized private methods based on the `type` parameter (e.g., `AddParagraph`, `AddTable`, `AddPicture`) [src/officecli/Handlers/Word/WordHandler.Add.cs:18-112]().
- **WordHandler.Set.cs**: Handles property updates for existing nodes, batch updates via selectors, find-and-replace operations, and specialized set paths [src/officecli/Handlers/Word/WordHandler.Set.cs:14-83]().
- **WordHandler.Helpers.cs**: Provides critical utilities including unit conversions in Twips, safe parsing of attributes, and resolving host parts for relationships [src/officecli/Handlers/Word/WordHandler.Helpers.cs:105-156]().
- **WordHandler.Set.Element.cs**: Contains granular logic for updating specific OpenXML element types (Paragraphs, SDTs, Bookmarks, Comments) [src/officecli/Handlers/Word/WordHandler.Set.Element.cs:1-160]().

The system operates on the OpenXML SDK data model, using a normalized 1-based XPath-style document addressing system. This enables precise targeting of paragraphs, runs, tables, charts, pictures, headers/footers, footnotes, TOC, watermarks, content controls (Structured Document Tags), and revision markers.

---

## The Add Engine

The entry point for insertion is the `Add()` method in `WordHandler.Add.cs`. It takes the parent path, type of element to insert, relative insert position, and a dictionary of target properties [src/officecli/Handlers/Word/WordHandler.Add.cs:18-40]().

### Key Responsibilities of `Add()`:

- **Path Normalization**: Property keys are normalized to case-insensitive lookup using `StringComparer.OrdinalIgnoreCase` [src/officecli/Handlers/Word/WordHandler.Add.cs:29-40]().
- **Parent Resolution**: Resolves the parent OpenXmlElement (e.g., `/body`, `/styles`, `/numbering`, or `/footnote[N]`). It specifically handles footnote/endnote bodies so block-level adds land inside the note content [src/officecli/Handlers/Word/WordHandler.Add.cs:58-85]().
- **Cache Management**: Clears the `BodyChildIndex` cache on body-level additions to prevent stale navigation. It also uses a `BodyCacheGuard` to invalidate caches on exit for positional inserts (`--after`/`--before`) [src/officecli/Handlers/Word/WordHandler.Add.cs:135-149]().
- **Validation**: Enforces schema-valid parent-child relationships via `ValidateParentChild` [src/officecli/Handlers/Word/WordHandler.Add.cs:144-144]().

### Supported Insertable Element Types

| Element Type | Method | Key Properties/Notes |
| :--- | :--- | :--- |
| **paragraph** | `AddParagraph` | Supports `style`, `align`, `direction` (RTL), and `textAlignment` [src/officecli/Handlers/Word/WordHandler.Add.Text.cs:13-101]() |
| **table** | `AddTable` | Supports `rows`, `cols`, `colwidths`, and CSV `data` injection [src/officecli/Handlers/Word/WordHandler.Add.Table.cs:45-147]() |
| **section** | `AddSection` | Handles section breaks (`nextPage`, `continuous`) and geometry [src/officecli/Handlers/Word/WordHandler.Add.Structure.cs:79-135]() |
| **comment** | `AddComment` | Supports modern threaded comments and range-based spans [src/officecli/Handlers/Word/WordHandler.Add.Misc.cs:13-70]() |
| **header/footer** | `AddHeader` / `AddFooter` | Manages part creation and recovers orphaned references from round-trips [src/officecli/Handlers/Word/WordHandler.Add.Structure.cs:38-62]() |

### Schema Integrity: Body and Section Ordering

Adding elements to the Word body requires preserving OOXML required element order: all body elements must appear before the final `<w:sectPr>` (SectionProperties). The system handles this by ensuring `SectionProperties` remains at the end of the body collection [src/officecli/Handlers/Word/WordHandler.Add.Structure.cs:137-140](). Additionally, `InsertSectPrChildInOrder` is used to maintain strict schema ordering for child elements within `SectionProperties` (e.g., placing `columns` after `lineNumbers`) [src/officecli/Handlers/Word/WordHandler.Add.Structure.cs:125-135]().

### Add Operation Data Flow

Title: "AddParagraphDataFlow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["UserCommand: add /body paragraph text='Hello'"]
    end

    subgraph "CodeEntitySpace"
        WH_Add["WordHandler.Add()"]
        WH_AddPara["WordHandler.AddParagraph()"]
        AssignParaId["AssignParaId()"]
        OpenXML_Body["DocumentFormat.OpenXml.Wordprocessing.Body"]
        OpenXML_P["DocumentFormat.OpenXml.Wordprocessing.Paragraph"]
    end

    User -->|Dispatches| WH_Add
    WH_Add -->|TypeMatch| WH_AddPara
    WH_AddPara -->|GeneratesID| AssignParaId
    WH_AddPara -->|Inserts| OpenXML_P
    OpenXML_Body -->|Parent| OpenXML_P
```
Sources: [src/officecli/Handlers/Word/WordHandler.Add.cs:18-112](), [src/officecli/Handlers/Word/WordHandler.Add.Text.cs:13-20]()

---

## The Set Engine and Find-and-Replace

The `Set()` method in `WordHandler.Set.cs` supports mutating existing document elements' properties.

### Supported Set Modes

1.  **Direct Path Set**: For fully qualified paths, it resolves the target element and applies mutations [src/officecli/Handlers/Word/WordHandler.Set.cs:47-55]().
2.  **Batch Set via Selector**: Paths containing content filters (e.g., `/body/p[bold=true]`) invoke `AttributeFilter.FilterSelector` to find matching nodes [src/officecli/Handlers/Word/WordHandler.Set.cs:62-83]().
3.  **Find and Replace**: Triggered when the `find` key is present. It performs text transformations while preserving run-level formatting [src/officecli/Handlers/Word/WordHandler.Set.cs:86-120]().
4.  **Revision Actions**: Specialized dispatch for `revision.action=accept|reject` via `SetRevisionByNativePath` [src/officecli/Handlers/Word/WordHandler.Set.cs:31-55]().

### Specialized Set Paths

Certain paths trigger specialized handling in `WordHandler.Set.Dispatch.cs`:
-   **Watermarks**: Method `SetWatermarkPath` modifies VML shapes in headers using regex-based XML updates for `text`, `color`, `font`, `rotation`, and `opacity` [src/officecli/Handlers/Word/WordHandler.Set.Dispatch.cs:19-82]().
-   **Charts**: `SetChartPath` handles chart position and series-level data updates [src/officecli/Handlers/Word/WordHandler.Set.Dispatch.cs:114-145]().
-   **Chart Axes**: `SetChartAxisPath` routes to `ChartHelper.SetAxisProperties` [src/officecli/Handlers/Word/WordHandler.Set.Dispatch.cs:96-112]().

### Set Property Dispatch Diagram

Title: "SetPropertyDispatchAndTargeting"
```mermaid
graph LR
    subgraph Input
        Path["Path: /body/p[1]"]
        Props["Properties: { align: 'center', style: 'Heading1' }"]
    end

    subgraph "CodeEntitySpace"
        WH_Set["WordHandler.Set()"]
        Nav["NavigateToElement(path)"]
        SetPara["SetElementParagraph()"]
        SetSdt["SetElementSdt()"]
        SetComm["SetElementComment()"]
        Paragraph["Paragraph (w:p)"]
        Sdt["SdtBlock (w:sdt)"]
        Comment["Comment (w:comment)"]
    end

    Path --> WH_Set
    WH_Set --> Nav
    Nav -->|ResolvedElement| WH_Set
    Props --> WH_Set
    WH_Set -->|paragraphType| SetPara
    WH_Set -->|sdtType| SetSdt
    WH_Set -->|commentType| SetComm
    SetPara --> Paragraph
    SetSdt --> Sdt
    SetComm --> Comment
```
Sources: [src/officecli/Handlers/Word/WordHandler.Set.cs:14-61](), [src/officecli/Handlers/Word/WordHandler.Set.Element.cs:31-160]()

---

## Specialized Mutation Logic

### Table Construction (`AddTable`)
The `AddTable` method in `WordHandler.Add.Table.cs` initializes tables with default borders (Single, size 4) unless `skipDefaultBorders` is specified [src/officecli/Handlers/Word/WordHandler.Add.Table.cs:48-83](). It supports:
-   **Data Injection**: Accepts CSV-style strings, local file paths, or Data-URIs [src/officecli/Handlers/Word/WordHandler.Add.Table.cs:100-113]().
-   **Column Sizing**: Parses `colWidths` into `TableGrid` definitions [src/officecli/Handlers/Word/WordHandler.Add.Table.cs:149-157]().

### Structured Document Tags (SDT)
`SetElementSdt` allows modifying content controls. It supports updating the `alias`, `tag`, `lock` state (e.g., `sdtContentLocked`), and replacing the internal text content for both `SdtBlock` and `SdtRun` [src/officecli/Handlers/Word/WordHandler.Set.Element.cs:121-160]().

### Modern Comments and Extended Properties
Word supports modern threaded comments via the `word/commentsExtended.xml` part. The `SetElementComment` method handles the `done` or `resolved` property by mapping the comment's first paragraph `paraId` to an entry in the extended comments part [src/officecli/Handlers/Word/WordHandler.Set.Element.cs:101-113]().

### Relationship Resolution
Because relationships (hyperlinks, images, charts) are scoped to specific parts (Main Document, Headers, Footers, Comments), the system uses `ResolveHostPart` to ensure relationships are registered in the correct `.rels` file (e.g., `word/_rels/comments.xml.rels`) [src/officecli/Handlers/Word/WordHandler.Helpers.cs:36-69]().

---

## Unit Systems and Conversions

The Word handler operates primarily in **Twips** (1/1440th of an inch) for layout and **Half-Points** for font sizes.

| Unit | Context | Implementation |
| :--- | :--- | :--- |
| **Twips** | Indents, Margins, Widths | `ParseTwips()` and `FormatTwipsToCm()` [src/officecli/Handlers/Word/WordHandler.Helpers.cs:109-113]() |
| **OnOff** | Bold, Italic, BiDi | `IsToggleOn()` (navigation) and `TryReadOnOff()` (defensive reading) [src/officecli/Handlers/Word/WordHandler.Navigation.cs:64-90](), [src/officecli/Handlers/Word/WordHandler.Helpers.cs:143-148]() |
| **BCP-47** | Language Tags | `LangBcp47IsValid()` using `Core.Bcp47LanguageTag` [src/officecli/Handlers/Word/WordHandler.Helpers.cs:19-26]() |

### Safe Attribute Reading
To prevent crashes on malformed producer files (e.g., decimals in integer fields), `SafeWidth` uses `ParseHelpers.LenientInt` to truncate values [src/officecli/Handlers/Word/WordHandler.Navigation.cs:49-63]().

---

Sources:
- [src/officecli/Handlers/Word/WordHandler.Navigation.cs:49-90]()
- [src/officecli/Handlers/Word/WordHandler.Add.cs:18-149]()
- [src/officecli/Handlers/Word/WordHandler.Add.Text.cs:13-101]()
- [src/officecli/Handlers/Word/WordHandler.Add.Table.cs:45-157]()
- [src/officecli/Handlers/Word/WordHandler.Add.Structure.cs:38-135]()
- [src/officecli/Handlers/Word/WordHandler.Add.Misc.cs:13-135]()
- [src/officecli/Handlers/Word/WordHandler.Set.cs:14-120]()
- [src/officecli/Handlers/Word/WordHandler.Set.Element.cs:31-160]()
- [src/officecli/Handlers/Word/WordHandler.Set.Dispatch.cs:19-145]()
- [src/officecli/Handlers/Word/WordHandler.Helpers.cs:19-156]()

---

# Page: Text, Media, Fields, and Form Fields

# Text, Media, Fields, and Form Fields

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [schemas/help/docx/field.json](schemas/help/docx/field.json)
- [src/officecli/Core/FindHelpers.cs](src/officecli/Core/FindHelpers.cs)
- [src/officecli/Core/WordNumFmtRenderer.cs](src/officecli/Core/WordNumFmtRenderer.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.FindReplace.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.FindReplace.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.Text.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.Text.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Mutations.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Mutations.cs)
- [src/officecli/Handlers/Word/WordBatchEmitter.Fields.cs](src/officecli/Handlers/Word/WordBatchEmitter.Fields.cs)
- [src/officecli/Handlers/Word/WordBatchEmitter.Filters.cs](src/officecli/Handlers/Word/WordBatchEmitter.Filters.cs)
- [src/officecli/Handlers/Word/WordHandler.FormFields.cs](src/officecli/Handlers/Word/WordHandler.FormFields.cs)
- [src/officecli/Handlers/Word/WordHandler.Helpers.Field.cs](src/officecli/Handlers/Word/WordHandler.Helpers.Field.cs)
- [src/officecli/Handlers/Word/WordHandler.Helpers.FindReplace.cs](src/officecli/Handlers/Word/WordHandler.Helpers.FindReplace.cs)
- [src/officecli/Handlers/Word/WordHandler.Helpers.RunFormat.cs](src/officecli/Handlers/Word/WordHandler.Helpers.RunFormat.cs)
- [src/officecli/Handlers/Word/WordHandler.Helpers.Text.cs](src/officecli/Handlers/Word/WordHandler.Helpers.Text.cs)
- [src/officecli/Handlers/Word/WordHandler.Mutations.cs](src/officecli/Handlers/Word/WordHandler.Mutations.cs)

</details>



This section details the implementation of rich text manipulation, image embedding, structural mutations, markdown parsing, field codes, legacy form fields, and internationalization within the Word processing handler (`WordHandler`) and related core components.

---

## Rich Text and Run Manipulation

The `WordHandler.Add.Text.cs` and helper files manage the creation and formatting of paragraphs and runs, translating semantic properties into OpenXML `RunProperties` and `ParagraphProperties`.

### Paragraph Properties, Spacing, and Styles
When adding or configuring paragraphs, the handler handles style resolution, alignment via `Justification`, line spacing, and indentation rules. Line spacing supports custom line rules such as `exact`, `atLeast`, and `auto`, along with line-based suffixes parsed via `TryParseLinesSuffix` [src/officecli/Handlers/Word/WordHandler.Helpers.RunFormat.cs:25-37](). Line spacing rules distinguish between exact heights and minimum thresholds to prevent font clipping [src/officecli/Handlers/Word/WordHandler.Helpers.RunFormat.cs:44-55]().

Underline styles and paragraph tabs are rigorously validated against strict allowlists before OpenXML emission, preventing invalid enum serialization exceptions [src/officecli/Handlers/Word/WordHandler.Helpers.RunFormat.cs:58-104](). Tab stops are configured via `ApplyTabsShorthand` which parses coordinate, alignment, and leader tokens [src/officecli/Handlers/Word/WordHandler.Helpers.RunFormat.cs:106-148]().

### Run Properties and Toggle Elements
OOXML toggle elements (Bold, Italic, Strike, etc.) are evaluated using boolean logic where an element is active if it exists and its value is not explicitly false [src/officecli/Handlers/Word/WordHandler.Navigation.cs:50-57](). The handler utilizes `IsToggleOn` to ensure consistent round-tripping across `get` and `add` operations [src/officecli/Handlers/Word/WordHandler.Navigation.cs:73-84]().

Newline semantics are handled robustly via materialization passes where soft line breaks (`<w:br/>` or `CarriageReturn`) translate to literal `\v` characters during text manipulation, and paragraph boundaries translate to `\n` splits [src/officecli/Handlers/Word/WordHandler.Helpers.FindReplace.cs:58-72]().

**Sources:**
[src/officecli/Handlers/Word/WordHandler.Helpers.RunFormat.cs:25-148]()
[src/officecli/Handlers/Word/WordHandler.Navigation.cs:50-84]()
[src/officecli/Handlers/Word/WordHandler.Helpers.FindReplace.cs:58-72]()

---

## Image Embedding and Sizing

Image handling is coordinated between `WordHandler.Add.Media.cs` and `WordHandler.ImageHelpers.cs`.

### Image Insertion Pipeline
The pipeline resolves image sources (local files, remote URLs, or Data URIs) and embeds them into the appropriate host package part (`MainDocumentPart`, header/footer parts, etc.).

Title: Word Image Insertion and Part Resolution
```mermaid
graph TD
    A["Add(parentPath, 'picture', props)"] --> B["ResolveHostPart(parent)"]
    B --> C["AddImagePart to Host (Main/Header/Footer)"]
    C --> D["ImageSource.Resolve(src)"]
    D --> E{"'anchor' prop true?"}
    E -- "No" --> F["CreateImageRun (Inline)"]
    E -- "Yes" --> G["CreateAnchorImageRun (Floating)"]
    F --> H["DW.Inline"]
    G --> I["DW.Anchor"]
    H --> J["Wrap in Run/Paragraph"]
    I --> J
```
**Sources:**
[src/officecli/Handlers/Word/WordHandler.Add.Media.cs:16-130]()
[src/officecli/Handlers/Word/WordHandler.ImageHelpers.cs:16-162]()

### Positioning, Wrapping, and Polygons
For floating images (`DW.Anchor`), the subsystem supports text wrapping modes (`square`, `tight`, `through`, `topAndBottom`, `none`), relative positioning (`hPos`/`vPos`), z-index ordering via `relativeHeight`, and custom wrapping polygons parsed via `BuildWrapPolygon` [src/officecli/Handlers/Word/WordHandler.ImageHelpers.cs:98-162]() [schemas/help/docx/picture.json:125-134]().

**Sources:**
[src/officecli/Handlers/Word/WordHandler.Add.Media.cs:16-130]()
[src/officecli/Handlers/Word/WordHandler.ImageHelpers.cs:16-162]()
[schemas/help/docx/picture.json:125-134]()

---

## Structural Mutations and Navigation

### Move, Copy, and Remove
Mutations are handled atomically via `WordHandler.Mutations.cs` and `PowerPointHandler.Mutations.cs`:
- **Remove & Selectors**: Supports content filters and selector-based batch removals executed in reverse document order (descending positional index) to prevent unintended index shifting [src/officecli/Handlers/Word/WordHandler.Mutations.cs:35-62]() [src/officecli/Handlers/PowerPointHandler.Mutations.cs:34-61]().
- **Container Guards**: `IsProtectedContainerPath` and `IsProtectedSectPrPath` protect critical structural elements (such as `/body`, `/styles`, and the final `<w:sectPr>`) from accidental deletion or document corruption [src/officecli/Handlers/Word/WordHandler.Mutations.cs:64-82]() [src/officecli/Handlers/PowerPointHandler.Mutations.cs:28-33]().
- **Idempotent Style & Watermark Removals**: Deleting style definitions or `/watermark` handles missing targets gracefully with soft successes [src/officecli/Handlers/Word/WordHandler.Mutations.cs:84-114]().

### Navigation Caching
Performance during batch operations is maintained through a monotonic body cache (`_lastBodyParagraph`, `_bodyParaCount`), governed by `BodyCacheGuard` which invalidates caches strictly after mutation execution [src/officecli/Handlers/Word/WordHandler.Navigation.cs:15-36]().

**Sources:**
[src/officecli/Handlers/Word/WordHandler.Mutations.cs:18-130]()
[src/officecli/Handlers/Pptx/PowerPointHandler.Mutations.cs:16-94]()
[src/officecli/Handlers/Word/WordHandler.Navigation.cs:15-36]()

---

## Advanced Features: Markdown, Form Fields, and Field Codes

### Markdown-to-OOXML Conversion
Markdown processing via `WordHandler.Add.Markdown.cs` expands Markdown into native WordprocessingML elements in an atomic, add-only operation:
1. `MarkdownParser.Parse()` builds a semantic `MarkdownDocument` IR [src/officecli/Handlers/Word/WordHandler.Add.Markdown.cs:48-48]().
2. Blocks (`MdHeading`, `MdParagraph`, `MdList`, etc.) are mapped to corresponding `WordHandler.Add` calls [src/officecli/Handlers/Word/WordHandler.Add.Markdown.cs:131-160]().
3. Inline formatting and rollbacks ensure package consistency upon failure [src/officecli/Handlers/Word/WordHandler.Add.Markdown.cs:66-111]().

Title: Markdown to Word Conversion Flow
```mermaid
graph TD
    A["Markdown Text"] --> B["MarkdownParser.Parse()"];
    B --> C["MarkdownDocument (Semantic IR)"];
    C --> D["Iterate MdBlocks"];
    D -- "MdHeading" --> E["AddHeading()"];
    D -- "MdParagraph" --> F["AddParagraph()"];
    D -- "MdList" --> G["AddList()"];
    D -- "MdCodeBlock" --> H["AddCodeBlock()"];
    D -- "MdTable" --> I["AddTable()"];
    E & F & G & H & I --> K["Collect Pending Inline Formatting"];
    K --> L["ApplyInlineFormatting()"];
    L --> M["WordprocessingML Elements"];
```
**Sources:**
[src/officecli/Handlers/Word/WordHandler.Add.Markdown.cs:31-160]()

### Form Fields
Legacy form fields (`FORMTEXT`, `FORMCHECKBOX`, `FORMDROPDOWN`) are managed via `WordHandler.FormFields.cs`:
- **Discovery & Conversion**: `FindFormFields()` and `FormFieldToNode()` extract structural metadata (`name`, `enabled`, `helpText`, `statusText`, macros, and `calcOnExit`) [src/officecli/Handlers/Word/WordHandler.FormFields.cs:17-62]().
- **Type-Specific Properties**: Handles text inputs (`maxLength`, `textType`, `textFormat`), checkboxes (`checked`, `default`, `checkBoxSize`), and dropdowns (`items`, `result`, `default` indices) [src/officecli/Handlers/Word/WordHandler.FormFields.cs:68-121]().

**Sources:**
[src/officecli/Handlers/Word/WordHandler.FormFields.cs:17-133]()
[schemas/help/docx/formfield.json]()

### Internationalization and Numbering
Internationalization and numbering definitions are managed through `WordNumFmtRenderer` and list management utilities:
- **Numbering Renderer**: `WordNumFmtRenderer.Render()` translates 1-based numeric counters into localized numbering glyphs (`w:numFmt`), covering roman numerals, CJK counting systems, enameled circles, Arabic/Hebrew abjads, and specialized Eastern scripts [src/officecli/Core/WordNumFmtRenderer.cs:14-132]().
- **Bidirectional Text**: Setting `direction=rtl` applies `<w:bidi/>` to paragraph properties and propagates RTL properties to member runs [src/officecli/Handlers/Word/WordHandler.Add.Text.cs:102-135]().

**Sources:**
[src/officecli/Core/WordNumFmtRenderer.cs:14-132]()
[src/officecli/Handlers/Word/WordHandler.Add.Text.cs:102-135]()

### Field Codes (TOC, PAGE, SEQ, IF)
Complex fields (`fldChar` chains: begin, instrText, separate, result, end) are handled via `WordHandler.Helpers.Field.cs` and `WordBatchEmitter.Fields.cs`:
- **Field Spans**: `GetCrossParagraphFieldSpanRanges()` and SDT-scoped equivalents detect complex fields spanning multiple paragraphs (such as multi-entry Table of Contents) to ensure they are preserved during batch emission rather than collapsed incorrectly [src/officecli/Handlers/Word/WordHandler.Helpers.Field.cs:32-140]().
- **Properties & Formatting**: Fields support `fieldType`, `name`, `instruction`, `format`, `vertAlign`, and `fldLock` [schemas/help/docx/field.json:17-125](). Result run formatting keys (`FieldResultFormatKeys`) ensure that styling applied to cached result runs round-trips with high fidelity [src/officecli/Handlers/Word/WordBatchEmitter.Fields.cs:17-94]().

**Sources:**
[src/officecli/Handlers/Word/WordHandler.Helpers.Field.cs:32-140]()
[src/officecli/Handlers/Word/WordBatchEmitter.Fields.cs:17-114]()
[schemas/help/docx/field.json:1-125]()

---

## Technical Mapping: Logic to OpenXML

The following diagram maps high-level CLI mutation requests to the specific partial classes and OpenXML entities involved.

Title: Word Mutation and Text Processing Mapping
```mermaid
graph LR
    subgraph "CLI Command Space"
        C1["add picture"]
        C2["set /body/p[1] --prop direction=rtl"]
        C3["remove /body/p[1]"]
        C4["add markdown --text '# Hello'"]
        C5["add formfield --type text --name MyField"]
        C6["add field --fieldType PAGE"]
    end

    subgraph "WordHandler Entity Space"
        direction TB
        M1["WordHandler.Add.Media.cs"]
        M2["WordHandler.Add.Text.cs"]
        M3["WordHandler.Mutations.cs"]
        M4["WordHandler.Add.Markdown.cs"]
        M5["WordHandler.FormFields.cs"]
        M6["WordHandler.Helpers.Field.cs"]
        H1["WordHandler.ImageHelpers.cs"]
        G1["BodyCacheGuard"]
        P1["MarkdownParser.cs"]
    end

    subgraph "OpenXML Entity Space"
        E1["DW.Inline / DW.Anchor"]
        E2["W.ParagraphProperties (w:bidi)"]
        E3["W.Body (Structural Remove)"]
        E4["W.Paragraph / W.Run"]
        E5["W.FormFieldData / W.FieldChar"]
        E6["W.FieldChar / W.InstrText"]
    end

    C1 --> M1
    M1 --> H1
    H1 --> E1
    C2 --> M2
    M2 --> E2
    C3 --> M3
    M3 --> G1
    G1 --> E3
    C4 --> M4
    M4 --> P1
    M4 --> M2
    M2 --> E4
    C5 --> M5
    M5 --> E5
    C6 --> M6
    M6 --> E6
```
**Sources:**
[src/officecli/Handlers/Word/WordHandler.Add.Media.cs:16-130]()
[src/officecli/Handlers/Word/WordHandler.Add.Text.cs:102-135]()
[src/officecli/Handlers/Word/WordHandler.Mutations.cs:18-62]()
[src/officecli/Handlers/Word/WordHandler.Navigation.cs:15-36]()
[src/officecli/Handlers/Word/WordHandler.Add.Markdown.cs:31-160]()
[src/officecli/Handlers/Word/WordHandler.FormFields.cs:17-133]()
[src/officecli/Handlers/Word/WordHandler.Helpers.Field.cs:32-140]()
[schemas/help/docx/field.json:1-125]()

---

# Page: Word HTML Preview

# Word HTML Preview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/officecli/Core/ColorMath.cs](src/officecli/Core/ColorMath.cs)
- [src/officecli/Core/FontMetricsReader.cs](src/officecli/Core/FontMetricsReader.cs)
- [src/officecli/Core/HtmlPreviewHelper.cs](src/officecli/Core/HtmlPreviewHelper.cs)
- [src/officecli/Core/ThemeColorResolver.cs](src/officecli/Core/ThemeColorResolver.cs)
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Css.cs](src/officecli/Handlers/Word/WordHandler.HtmlPreview.Css.cs)
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Markers.cs](src/officecli/Handlers/Word/WordHandler.HtmlPreview.Markers.cs)
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Shapes.cs](src/officecli/Handlers/Word/WordHandler.HtmlPreview.Shapes.cs)
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Tables.cs](src/officecli/Handlers/Word/WordHandler.HtmlPreview.Tables.cs)
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Text.cs](src/officecli/Handlers/Word/WordHandler.HtmlPreview.Text.cs)
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.cs](src/officecli/Handlers/Word/WordHandler.HtmlPreview.cs)
- [src/officecli/Handlers/Word/WordHandler.StyleList.cs](src/officecli/Handlers/Word/WordHandler.StyleList.cs)

</details>



## Purpose and Scope

The Word HTML preview pipeline renders `.docx` documents into self-contained, fully-styled HTML previews. Implemented across a set of partial classes rooted in `WordHandler` (`WordHandler.HtmlPreview.cs`, `WordHandler.HtmlPreview.Css.cs`, `WordHandler.HtmlPreview.Text.cs`, `WordHandler.HtmlPreview.Tables.cs`, `WordHandler.HtmlPreview.Shapes.cs`, and `WordHandler.HtmlPreview.Markers.cs`) [src/officecli/Handlers/Word/WordHandler.HtmlPreview.cs:16-17](), alongside shared core infrastructure like `FontMetricsReader` [src/officecli/Core/FontMetricsReader.cs:16-16]() and `ColorMath` [src/officecli/Core/ColorMath.cs:11-11](), the engine manages complex Word features including paragraphs, tables, floating shapes, charts, list marker CSS, headers/footers, footnote/endnote references, CJK line-breaking metrics, and the ECMA-376 style cascade.

---

## 1. Entry Point and Rendering Context

The primary entry point for HTML preview generation is `ViewAsHtml()`, which delegates safely to `ViewAsHtmlCore()` inside an `InvariantCultureScope` [src/officecli/Handlers/Word/WordHandler.HtmlPreview.cs:125-131]().

### `HtmlRenderContext`
The nested class `HtmlRenderContext` encapsulates all transient state during document traversal [src/officecli/Handlers/Word/WordHandler.HtmlPreview.cs:19-20]():
- **Footnotes and Endnotes**: Tracks reference collections (`FootnoteRefs`, `EndnotesRefs`) and section-relative numbering counters (`FnCountInSection`, `FnRestartEachSection`, `FnLabels`) [src/officecli/Handlers/Word/WordHandler.HtmlPreview.cs:21-35]().
- **Image Host Resolution**: `ImageHostPart` holds the active OpenXML part (`MainDocumentPart` for body items, or specific `HeaderPart`/`FooterPart` hosts) so image relationships are correctly resolved via data URIs [src/officecli/Handlers/Word/WordHandler.HtmlPreview.cs:37-43]().
- **Table-Style Run Properties**: `CurrentCellTableStyleRunProps` stores table style run properties (`rPr`) for the active cell during cell rendering [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Css.cs:56]().
- **CJK Line-Break & Tab Tracking**: Accumulates line widths (`LineWidthPt`, `LineAccumPt`), default font sizes (`DefaultFontSizePt`), and tab alignments (`CurrentParagraphTabIndex`, `CurrentParagraphTabSegmentStart`, `CurrentParagraphAlignedTab`, `CurrentAlignedTabAlign`) [src/officecli/Handlers/Word/WordHandler.HtmlPreview.cs:58-88]().

Sources:
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.cs:16-131]()

---

## 2. ECMA-376 Style Cascade (`StyleList.cs`)

Run and paragraph properties follow the ECMA-376 §17.7.2 style cascade. This is implemented by `ResolveEffectiveRunPropertiesCore` [src/officecli/Handlers/Word/WordHandler.StyleList.cs:34-36]():

1. **Doc Defaults**: Merges document-level defaults (`StyleDefinitionsPart.Styles.DocDefaults`) [src/officecli/Handlers/Word/WordHandler.StyleList.cs:40-43]().
2. **Table-Style Layers**: Merges active table style run properties (`CurrentCellTableStyleRunProps`) when rendering inside a styled table cell [src/officecli/Handlers/Word/WordHandler.StyleList.cs:45-59]().
3. **Paragraph Style Inheritance Chain**: Walks the `basedOn` pointer hierarchy of paragraph styles (`ParagraphStyleId`) from derived styles up to base styles, merging properties from base to derived [src/officecli/Handlers/Word/WordHandler.StyleList.cs:61-120]().
4. **Character Styles (rStyle)**: Traverses the `rStyle` basedOn chain for character-level overrides [src/officecli/Handlers/Word/WordHandler.StyleList.cs:122-143]().

Sources:
- [src/officecli/Handlers/Word/WordHandler.StyleList.cs:15-143]()

---

## 3. Theme, Colors, and Font Metrics

### Color Resolution & Transforms
Theme colors are resolved via `GetThemeColors()` which queries the document's `ThemePart` [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Css.cs:74-85](). If a theme part is missing, it falls back to the canonical Office palette (`_officeDefaultThemeFallback`) [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Css.cs:69-94](). Color transformations (tint, shade, `lumMod`, `lumOff`, alpha) are handled by `ColorMath.ApplyTransforms()` [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Css.cs:120-122](), [src/officecli/Core/ColorMath.cs:102-146]().

### Font Metrics Reader
`FontMetricsReader` parses TrueType/OpenType font files (`.ttf`/`.ttc`) to extract the exact line-height ratio needed to scale CSS line boxes accurately [src/officecli/Core/FontMetricsReader.cs:9-16]():
- **Latin Font Ratio**: Calculated from `hhea` table metrics: $\text{ratio} = \frac{\text{ascender} + |\text{descender}| + \max(0, \text{lineGap})}{\text{unitsPerEm}}$ [src/officecli/Core/FontMetricsReader.cs:12](), [src/officecli/Core/FontMetricsReader.cs:49-54]().
- **CJK Font Ratio**: Detects CJK code pages via OS/2 table range bits and applies Word-compatible padding formulas to match layout baselines [src/officecli/Core/FontMetricsReader.cs:13-15](), [src/officecli/Core/FontMetricsReader.cs:40-47]().

Sources:
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Css.cs:28-122]()
- [src/officecli/Core/ColorMath.cs:102-146]()
- [src/officecli/Core/FontMetricsReader.cs:9-60]()

---

## 4. Paragraph, Tab, and List Marker Rendering

### Paragraph Content & Tabs
- `ParagraphHasLeaderTab()` inspects tab stops for dot, hyphen, or underscore leaders to enable dot-leader flex spans (e.g., in Tables of Contents) [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Text.cs:36-48]().
- `ParagraphHasAlignedTab()` detects classic three-part header layouts ("Left \t Center \t Right") and activates a flex band model (`has-aligned-tab`) to position segments precisely across the line [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Text.cs:61-102]().

### List Marker CSS Generation
`BuildListMarkerCss()` scans body paragraphs for numbering properties (`numId`, `ilvl`), retrieves symbol run properties (`NumberingSymbolRunProperties`), and emits precise CSS rules (`li.marker-{numId}-{ilvl}` and `::marker`) [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Markers.cs:23-68](). Custom string markers (such as Unicode glyphs ★ or ▶) are injected directly via `list-style-type` strings [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Markers.cs:44-63]().

Sources:
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Text.cs:36-102]()
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Markers.cs:23-85]()

---

## 5. Tables, Shapes, and Drawings Rendering

### Table Layout & Borders
`RenderTableHtml()` manages table generation, including cell margins (`tblCellMar`), borders (with style fallbacks via `ResolveTableStyleBorders`), conditional formatting bitmasks (`tblLook`), and floating table positioning (`TablePositionProperties` mapped to CSS `float` and margins) [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Tables.cs:26-119]().

### Drawings & VML Shapes
`RenderDrawingHtml()` routes embedded drawings:
- **Charts**: Dispatches chart references (`c:chart`) to SVG rendering engines [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Shapes.cs:144-150]().
- **Text Boxes and Groups**: Processes `wsp`, `wgp`, and `txbxContent` nodes [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Shapes.cs:51-56]().
- **VML Horizontal Rules**: Detects `v:rect` or `v:line` shapes with `o:hr="t"`, extracting fill color, thickness, width percentage, and alignment to emit semantic HTML `<hr>` elements [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Shapes.cs:69-121]().

Sources:
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Tables.cs:26-128]()
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Shapes.cs:34-150]()

---

## Data Flow Summary

Title: Word HTML Generation Pipeline
```mermaid
flowchart LR
    DOCX["OpenXmlWord Document"]
    ViewAsHtml["WordHandler.ViewAsHtml()"]
    HtmlRenderContext["HtmlRenderContext (_ctx)"]
    StyleResolver["ResolveEffectiveRunPropertiesCore"]
    ParagraphRenderer["RenderParagraphContentHtml()"]
    TableRenderer["RenderTableHtml()"]
    DrawingRenderer["RenderDrawingHtml()"]
    ListMarkerCss["BuildListMarkerCss()"]
    OutputHtml["HTML StringBuilder"]

    DOCX --> ViewAsHtml
    ViewAsHtml --> HtmlRenderContext
    HtmlRenderContext --> StyleResolver
    HtmlRenderContext --> ParagraphRenderer
    HtmlRenderContext --> TableRenderer
    HtmlRenderContext --> DrawingRenderer
    ViewAsHtml --> ListMarkerCss
    ParagraphRenderer --> OutputHtml
    TableRenderer --> OutputHtml
    DrawingRenderer --> OutputHtml
    ListMarkerCss --> OutputHtml
    ViewAsHtml --> OutputHtml
```
Sources:
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.cs:16-131]()
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Css.cs:28-122]()
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Text.cs:36-102]()
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Tables.cs:26-119]()
- [src/officecli/Handlers/Word/WordHandler.StyleList.cs:34-143]()
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Markers.cs:23-68]()

---

## Bridging Natural Language Space to Code Entity Space

### HTML Preview Concepts to `WordHandler` Code Entities

Title: Word HTML Preview Code Mapping
```mermaid
flowchart LR
    subgraph NL ["Natural Language Concepts"]
        HTMLGen["HTML Preview Entry Point"]
        StyleCascade["ECMA-376 Style Cascade"]
        TabFlex["Tab Stop Alignment Bands"]
        FontMetrics["TrueType Line-Height Metrics"]
        ListCss["List Marker CSS Generator"]
    end

    subgraph CS ["Code Entity Space (WordHandler & Core)"]
        WH["WordHandler.ViewAsHtmlCore()"]
        ResolveProps["ResolveEffectiveRunPropertiesCore"]
        AlignedTab["ParagraphHasAlignedTab()"]
        MetricsReader["FontMetricsReader.GetLineHeightRatio()"]
        MarkerCss["BuildListMarkerCss()"]
    end

    HTMLGen --> WH
    StyleCascade --> ResolveProps
    TabFlex --> AlignedTab
    FontMetrics --> MetricsReader
    ListCss --> MarkerCss
```
Sources:
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.cs:125-131]()
- [src/officecli/Handlers/Word/WordHandler.StyleList.cs:34-36]()
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Text.cs:61-102]()
- [src/officecli/Core/FontMetricsReader.cs:24-60]()
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Markers.cs:23-68]()

### Drawing & Table Subsystem Concepts to Code Entities

Title: Word Drawing and Table Subsystem Mapping
```mermaid
flowchart LR
    subgraph NL ["Natural Language Concepts"]
        TableBorders["Table Border & Margin Resolver"]
        VmlHr["VML Horizontal Rule Renderer"]
        ThemeResolver["Theme Color & Transform Engine"]
        ContextState["Render Context Tracking"]
    end

    subgraph CS ["Code Entity Space"]
        RenderTbl["WordHandler.RenderTableHtml()"]
        RenderHr["WordHandler.RenderVmlHorizontalRule()"]
        ColorRes["ThemeColorResolver & ColorMath"]
        ContextClass["WordHandler.HtmlRenderContext"]
    end

    TableBorders --> RenderTbl
    VmlHr --> RenderHr
    ThemeResolver --> ColorRes
    ContextState --> ContextClass
```
Sources:
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Tables.cs:26-50]()
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.Shapes.cs:69-121]()
- [src/officecli/Core/ThemeColorResolver.cs:33-81]()
- [src/officecli/Handlers/Word/WordHandler.HtmlPreview.cs:19-103]()

---

# Page: Word Batch Emitter (dump)

# Word Batch Emitter (dump)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [schemas/help/docx/field.json](schemas/help/docx/field.json)
- [schemas/help/docx/picture.json](schemas/help/docx/picture.json)
- [schemas/help/docx/revision.json](schemas/help/docx/revision.json)
- [src/officecli/Core/FindHelpers.cs](src/officecli/Core/FindHelpers.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.FindReplace.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.FindReplace.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.Text.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.Text.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.AuxParts.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.AuxParts.cs)
- [src/officecli/Handlers/Word/WordBatchEmitter.AuxParts.cs](src/officecli/Handlers/Word/WordBatchEmitter.AuxParts.cs)
- [src/officecli/Handlers/Word/WordBatchEmitter.Fields.cs](src/officecli/Handlers/Word/WordBatchEmitter.Fields.cs)
- [src/officecli/Handlers/Word/WordBatchEmitter.Filters.cs](src/officecli/Handlers/Word/WordBatchEmitter.Filters.cs)
- [src/officecli/Handlers/Word/WordBatchEmitter.Paragraph.cs](src/officecli/Handlers/Word/WordBatchEmitter.Paragraph.cs)
- [src/officecli/Handlers/Word/WordBatchEmitter.Resources.cs](src/officecli/Handlers/Word/WordBatchEmitter.Resources.cs)
- [src/officecli/Handlers/Word/WordBatchEmitter.Table.cs](src/officecli/Handlers/Word/WordBatchEmitter.Table.cs)
- [src/officecli/Handlers/Word/WordBatchEmitter.cs](src/officecli/Handlers/Word/WordBatchEmitter.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Media.cs](src/officecli/Handlers/Word/WordHandler.Add.Media.cs)
- [src/officecli/Handlers/Word/WordHandler.Helpers.FindReplace.cs](src/officecli/Handlers/Word/WordHandler.Helpers.FindReplace.cs)
- [src/officecli/Handlers/Word/WordHandler.Helpers.Text.cs](src/officecli/Handlers/Word/WordHandler.Helpers.Text.cs)
- [src/officecli/Handlers/Word/WordHandler.ImageHelpers.cs](src/officecli/Handlers/Word/WordHandler.ImageHelpers.cs)
- [src/officecli/Handlers/Word/WordHandler.Set.Revision.cs](src/officecli/Handlers/Word/WordHandler.Set.Revision.cs)
- [src/officecli/Handlers/WordHandler.cs](src/officecli/Handlers/WordHandler.cs)

</details>



## Overview and Purpose

The Word Batch Emitter is implemented as a static partial class collection centered around `WordBatchEmitter` in `src/officecli/Handlers/Word/WordBatchEmitter.cs` [src/officecli/Handlers/Word/WordBatchEmitter.cs:30-31](). Its primary purpose is to walk an opened `WordHandler` document tree and serialize it into a sequence of `BatchItem` instructions. When replayed against a blank document of the same format, these instructions reconstruct the original document state. 

The mechanism relies on OpenXML schema reflection and format key transscription: leaf properties that `Get` operations extract are mapped to `Add` and `Set` verbs without requiring per-property hardcoded translation logic [src/officecli/Handlers/Word/WordBatchEmitter.cs:13-20]. The system supports both full-document generation (`/`) and granular subtree scopes (such as `/body`, `/styles`, `/numbering`, `/theme`, or specific paragraph/table indices like `/body/p[1]`) [src/officecli/Handlers/Word/WordBatchEmitter.cs:45-95].

```mermaid
graph TD
    UserCMD[""User CLI: officecli dump --format batch""] --> Entry[""WordBatchEmitter.EmitWordWithWarnings()""]
    Entry --> Route{""Select Path Scope""}
    Route -->|"/root"| FullDoc[""EmitStyles, EmitNumbering, EmitBody""]
    Route -->|"/body/p[N]"| SubTree[""EmitParagraph()""]
    Route -->|"/theme /settings"| RawParts[""EmitThemeRaw / EmitSettingsRaw""]
    
    FullDoc --> BatchSeq[""List<BatchItem> Sequence""]
    SubTree --> BatchSeq
    RawParts --> BatchSeq

    Sources: ["src/officecli/Handlers/Word/WordBatchEmitter.cs:73-95"]
```

Sources: `[src/officecli/Handlers/Word/WordBatchEmitter.cs:8-31]`, `[src/officecli/Handlers/Word/WordBatchEmitter.cs:73-95]`

---

## Paragraph and Numbering Emission

Paragraph-level serialization is handled in `src/officecli/Handlers/Word/WordBatchEmitter.Paragraph.cs`. The core function `EmitParagraph` inspects the node returned by `word.Get(sourcePath)` [src/officecli/Handlers/Word/WordBatchEmitter.Paragraph.cs:50-54], checks for special structural constructs (such as display equations, inline section breaks, table of contents paragraphs, and textboxes), and filters formatting properties to ensure idempotency.

A key concern during paragraph emission is numbering inheritance [src/officecli/Handlers/Word/WordBatchEmitter.Paragraph.cs:18-30]. When a paragraph inherits its `numId` and `numLevel` from a style (`ResolveNumPrFromStyle`) rather than declaring direct `w:numPr`, emitting those properties explicitly on `add p` would promote inherited properties to explicit overrides on replay. `ApplyNumberingInheritanceFilters` inspects the `numInherited` flag and strips those properties when necessary [src/officecli/Handlers/Word/WordBatchEmitter.Paragraph.cs:30-48]:

```csharp
private static void ApplyNumberingInheritanceFilters(IDictionary<string, string> props, DocumentNode pNode)
{
    bool numInherited = pNode.Format.TryGetValue("numInherited", out var niVal)
        && string.Equals(niVal?.ToString(), "true", StringComparison.OrdinalIgnoreCase);
    if (numInherited)
    {
        props.Remove("numId");
        props.Remove("numLevel");
        props.Remove("numFmt");
        props.Remove("listStyle");
        props.Remove("start");
    }
    // ...
}
```

```mermaid
graph TD
    ParagraphNode[""DocumentNode: Paragraph""] --> CheckInherit[""ApplyNumberingInheritanceFilters()""]
    CheckInherit --> HasNumInherited{""numInherited == true?""}
    HasNumInherited -->|Yes| StripNum[""Remove numId, numLevel, numFmt, listStyle, start""]
    HasNumInherited -->|No| CheckDangling[""Check IsNumIdDefined()""]
    StripNum --> EmitAddP[""Emit add p BatchItem""]
    CheckDangling -->|Dangling ID| StripDangling[""Remove dangling numId to prevent Add failure""]
    CheckDangling -->|Valid ID| EmitAddP
    StripDangling --> EmitAddP

    Sources: ["src/officecli/Handlers/Word/WordBatchEmitter.Paragraph.cs:30-123"]
```

Sources: `[src/officecli/Handlers/Word/WordBatchEmitter.Paragraph.cs:8-48]`, `[src/officecli/Handlers/Word/WordBatchEmitter.Paragraph.cs:50-123]`

---

## Table and Cell Structure Decomposition

Tables are emitted via `src/officecli/Handlers/Word/WordBatchEmitter.Table.cs`. The helper `EmitTable` recursively walks table rows and cells, handling nested tables with recursion protection (`DocumentLimits.EnsureDepth`) [src/officecli/Handlers/Word/WordBatchEmitter.Table.cs:102-111].

For individual table cells, `EnumerateCellDirectChildren` parses the raw XML of a cell to extract top-level block children (`<w:p>`, `<w:tbl>`, `<w:sdt>`, `<w:customXml>`) in document order, accounting for XML nesting depth [src/officecli/Handlers/Word/WordBatchEmitter.Table.cs:22-46]. Additionally, `TableHasRowLevelSdt` checks for row-level content controls (such as `<w15:repeatingSection>`), routing them through a raw XML insertion path when typed handlers cannot represent them directly [src/officecli/Handlers/Word/WordBatchEmitter.Table.cs:76-100].

```mermaid
graph TD
    TableCall[""EmitTable()""] --> CheckDepth[""DocumentLimits.EnsureDepth(depth)""]
    CheckDepth --> ReadXml[""Word.RawElementXml(sourcePath)""]
    ReadXml --> CheckRowSdt{""TableHasRowLevelSdt?""}
    CheckRowSdt -->|Yes & No Ext Rel| RawInsert[""Add raw-set BatchItem (insertbefore sectPr)""]
    CheckRowSdt -->|No| IterateRows[""Enumerate <w:tr> children""]
    IterateRows --> IterateCells[""Enumerate <w:tc> children""]
    IterateCells --> CellBlocks[""EnumerateCellDirectChildren()""]

    Sources: ["src/officecli/Handlers/Word/WordBatchEmitter.Table.cs:22-145"]
```

Sources: `[src/officecli/Handlers/Word/WordBatchEmitter.Table.cs:22-46]`, `[src/officecli/Handlers/Word/WordBatchEmitter.Table.cs:76-145]`

---

## Field Processing and Rich Results

Field codes (such as `TOC`, `PAGE`, `SEQ`, `IF`) and their cached results are processed by `src/officecli/Handlers/Word/WordBatchEmitter.Fields.cs`. 

When a field's cached result contains multiple text runs with distinct formatting properties, `ResultRunsAreRich` detects the variance [src/officecli/Handlers/Word/WordBatchEmitter.Fields.cs:114-126]. If the runs share a uniform signature, the emitter uses `FieldAddSupportedFormatKeys` to forward properties like bold, italic, underline, vertical alignment, and custom font hints into the typed `add field` command [src/officecli/Handlers/Word/WordBatchEmitter.Fields.cs:71-94]. If the results are rich (heterogeneously formatted), the emitter falls back to a verbatim raw-set chain to avoid style leakage across runs [src/officecli/Handlers/Word/WordBatchEmitter.Fields.cs:106-113].

Sources: `[src/officecli/Handlers/Word/WordBatchEmitter.Fields.cs:17-104]`, `[src/officecli/Handlers/Word/WordBatchEmitter.Fields.cs:114-126]`

---

## Resources, AuxParts, and XML Canonicalization

Resources and auxiliary parts are handled in `src/officecli/Handlers/Word/WordBatchEmitter.Resources.cs`. This module focuses heavily on byte-for-byte idempotency during round-tripping via `CanonicalizeRawXml` [src/officecli/Handlers/Word/WordBatchEmitter.Resources.cs:71-133].

Open-XML SDK operations often propagate root namespace declarations onto child elements or normalize bidi-aware attributes (such as `<w:ind w:left="...">` versus `<w:ind w:start="...">`) [src/officecli/Handlers/Word/WordBatchEmitter.Resources.cs:11-25]. `CanonicalizeRawXml` parses the part XML, strips redundant child namespace declarations that match the root scope, normalizes bidi indent attributes using schema-order sorting rules (`s_indAttrOrder`), and stabilizes root attribute sorting [src/officecli/Handlers/Word/WordBatchEmitter.Resources.cs:26-126].

Sources: `[src/officecli/Handlers/Word/WordBatchEmitter.Resources.cs:11-133]`

---

## Filters and Unsupported-Feature Warnings

`src/officecli/Handlers/Word/WordBatchEmitter.Filters.cs` defines `SkipKeys`, a collection of format keys that must be dropped during emission [src/officecli/Handlers/Word/WordBatchEmitter.Filters.cs:14-100]. These include derived properties (`basedOn.path`), internal runtime flags (`_hyperlinkParent`, `_spanOpen`, `_hasPgNum`, `numInherited`), and unstable document-internal relationship identifiers (`relId`) [src/officecli/Handlers/Word/WordBatchEmitter.Filters.cs:16-94].

When un-roundtrippable elements are encountered (such as OLE embedded-object runs that lack an external carrier file), `DocxUnsupportedWarning` records the element path and reason [src/officecli/Handlers/Word/WordBatchEmitter.cs:33-41]. The CLI surfaces these warnings as non-fatal diagnostic logs while ensuring the host container is successfully emitted [src/officecli/Handlers/Word/WordBatchEmitter.cs:33-41].

Sources: `[src/officecli/Handlers/Word/WordBatchEmitter.Filters.cs:14-100]`, `[src/officecli/Handlers/Word/WordBatchEmitter.cs:33-41]`

---

# Page: Help Schemas and Documentation System

# Help Schemas and Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [schemas/help/_schema.json](schemas/help/_schema.json)
- [schemas/help/docx/chart-axis.json](schemas/help/docx/chart-axis.json)
- [schemas/help/docx/chart-series.json](schemas/help/docx/chart-series.json)
- [schemas/help/docx/chart.json](schemas/help/docx/chart.json)
- [schemas/help/docx/raw.json](schemas/help/docx/raw.json)
- [schemas/help/pptx/animation.json](schemas/help/pptx/animation.json)
- [schemas/help/pptx/chart-axis.json](schemas/help/pptx/chart-axis.json)
- [schemas/help/pptx/chart-series.json](schemas/help/pptx/chart-series.json)
- [schemas/help/pptx/chart.json](schemas/help/pptx/chart.json)
- [schemas/help/pptx/raw.json](schemas/help/pptx/raw.json)
- [schemas/help/xlsx/chart-axis.json](schemas/help/xlsx/chart-axis.json)
- [schemas/help/xlsx/chart-series.json](schemas/help/xlsx/chart-series.json)
- [schemas/help/xlsx/chart.json](schemas/help/xlsx/chart.json)
- [schemas/help/xlsx/raw.json](schemas/help/xlsx/raw.json)
- [src/officecli/Help/SchemaHelpLoader.cs](src/officecli/Help/SchemaHelpLoader.cs)
- [src/officecli/Help/SchemaHelpRenderer.cs](src/officecli/Help/SchemaHelpRenderer.cs)

</details>



The Help Schemas and Documentation System is the self-describing metadata engine of OfficeCLI. It powers the built-in three-layer CLI help system by maintaining a comprehensive catalogue of 152 JSON schema files located in the `schemas/help/` directory. These schemas define document elements, operations (`add`, `set`, `get`, `query`, `remove`), path patterns, and property dictionaries across all supported formats (`docx`, `xlsx`, `pptx`).

For detailed technical specifications, see the child pages:
- [Schema Help Loader and Renderers](#6.1) — Covers `SchemaHelpLoader`, `SchemaHelpRenderer`, `SchemaHelpFlatRenderer`, the `_schema.json` meta-schema, shared-vs-format override resolution, and the `--output-schema-crc` parity check.
- [Element Schema Catalogue](#6.2) — Covers the per-format element schemas for `docx`, `pptx`, `xlsx`, and `_shared` definitions.

---

## 6.1 Schema Help Loading and Resolution

The help system resolves user-supplied format and element tokens at runtime using embedded assembly resources. `SchemaHelpLoader` handles format alias normalization (mapping tokens like `word` to `docx`, `excel` to `xlsx`, and `ppt` or `powerpoint` to `pptx`) and scans manifest resources to locate the appropriate JSON files [src/officecli/Help/SchemaHelpLoader.cs:13-75]().

Once a schema file is located, `SchemaHelpRenderer` and `SchemaHelpFlatRenderer` process the `JsonDocument` to produce either human-readable formatted text or raw JSON for programmatic inspection by AI agents and CLI wrappers [src/officecli/Help/SchemaHelpRenderer.cs:12-35]().

```mermaid
graph TD
    User["CLI User / AI Agent"] -->|"officecli help [format] [element]"| Dispatcher["Help Dispatcher"]
    Dispatcher -->|"IsKnownFormat()"| SchemaHelpLoader["SchemaHelpLoader.cs: SchemaHelpLoader"]
    SchemaHelpLoader -->|"NormalizeFormat()"| Manifest["Embedded Manifest Resources"]
    Manifest -->|"LoadSchema()"| Doc["JsonDocument (schemas/help/*)"]
    Doc -->|"RenderHuman() / RenderJson()"| Output["CLI Output Text / JSON"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class User,Dispatcher,SchemaHelpLoader,Manifest,Doc,Output default;
```
*Figure 6.1: High-level request flow from user command execution through `SchemaHelpLoader` to the rendering engine.*

Sources:
- `src/officecli/Help/SchemaHelpLoader.cs`
- `src/officecli/Help/SchemaHelpRenderer.cs`

---

## 6.2 Element Schema Catalogue and Shared Definitions

The schema catalogue comprises 152 JSON files structured hierarchically. At the root of the help schema directory lies `_schema.json`, which defines the meta-schema structure for all element definitions. Format-specific directories (`docx/`, `xlsx/`, `pptx/`) define element-level rules, while `_shared/` contains common mix-ins for entities like charts, tables, and text runs.

For example, chart elements span all three formats but share common property baselines while allowing format-specific overrides [schemas/help/pptx/chart.json:1-138](), [schemas/help/xlsx/chart.json:1-119](), [schemas/help/docx/chart.json:1-42](). Specialized subsystems—such as PowerPoint animations (`schemas/help/pptx/animation.json:1-110]()`) and chart series (`schemas/help/pptx/chart-series.json:1-48]()`, `schemas/help/xlsx/chart-series.json:1-52]()`)—document advanced mutation parameters and path requirements.

```mermaid
graph TD
    Meta["_schema.json (Meta-Schema)"] --> Shared["_shared/ (Common Mix-ins)"]
    Shared --> DocxShared["_shared/chart, _shared/chart-series"]
    Shared --> PptxShared["_shared/chart-axis"]
    
    Meta --> Pptx["pptx/ Directory"]
    Pptx --> PptxChart["chart.json"]
    Pptx --> PptxAnim["animation.json"]
    Pptx --> PptxSeries["chart-series.json"]

    Meta --> Xlsx["xlsx/ Directory"]
    Xlsx --> XlsxChart["chart.json"]
    Xlsx --> XlsxAxis["chart-axis.json"]

    Meta --> Docx["docx/ Directory"]
    Docx --> DocxChart["chart.json"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class Meta,Shared,DocxShared,PptxShared,Pptx,PptxChart,PptxAnim,PptxSeries,Xlsx,XlsxChart,XlsxAxis,Docx,DocxChart default;
```
*Figure 6.2: Structural hierarchy of help schemas connecting `_schema.json` and `_shared` modules to format-specific element definitions.*

Sources:
- `schemas/help/_schema.json`
- `schemas/help/pptx/chart.json`
- `schemas/help/xlsx/chart.json`
- `schemas/help/docx/chart.json`
- `schemas/help/pptx/animation.json`
- `schemas/help/pptx/chart-series.json`
- `schemas/help/xlsx/chart-series.json`
- `schemas/help/xlsx/chart-axis.json`
- `schemas/help/pptx/chart-axis.json`
- `schemas/help/docx/chart-axis.json`
- `schemas/help/docx/chart-series.json`

---

# Page: Schema Help Loader and Renderers

# Schema Help Loader and Renderers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [schemas/help/_schema.json](schemas/help/_schema.json)
- [schemas/help/docx/chart-axis.json](schemas/help/docx/chart-axis.json)
- [schemas/help/docx/chart-series.json](schemas/help/docx/chart-series.json)
- [schemas/help/docx/chart.json](schemas/help/docx/chart.json)
- [schemas/help/docx/comment.json](schemas/help/docx/comment.json)
- [schemas/help/docx/endnote.json](schemas/help/docx/endnote.json)
- [schemas/help/docx/fieldchar.json](schemas/help/docx/fieldchar.json)
- [schemas/help/docx/footnote.json](schemas/help/docx/footnote.json)
- [schemas/help/docx/pagebreak.json](schemas/help/docx/pagebreak.json)
- [schemas/help/docx/ptab.json](schemas/help/docx/ptab.json)
- [schemas/help/docx/raw.json](schemas/help/docx/raw.json)
- [schemas/help/docx/sdt.json](schemas/help/docx/sdt.json)
- [schemas/help/pptx/animation.json](schemas/help/pptx/animation.json)
- [schemas/help/pptx/chart-axis.json](schemas/help/pptx/chart-axis.json)
- [schemas/help/pptx/chart-series.json](schemas/help/pptx/chart-series.json)
- [schemas/help/pptx/chart.json](schemas/help/pptx/chart.json)
- [schemas/help/pptx/raw.json](schemas/help/pptx/raw.json)
- [schemas/help/xlsx/chart-axis.json](schemas/help/xlsx/chart-axis.json)
- [schemas/help/xlsx/chart-series.json](schemas/help/xlsx/chart-series.json)
- [schemas/help/xlsx/chart.json](schemas/help/xlsx/chart.json)
- [schemas/help/xlsx/raw.json](schemas/help/xlsx/raw.json)
- [schemas/help/xlsx/validation.json](schemas/help/xlsx/validation.json)
- [src/officecli/Help/SchemaHelpFlatRenderer.cs](src/officecli/Help/SchemaHelpFlatRenderer.cs)
- [src/officecli/Help/SchemaHelpLoader.cs](src/officecli/Help/SchemaHelpLoader.cs)
- [src/officecli/Help/SchemaHelpRenderer.cs](src/officecli/Help/SchemaHelpRenderer.cs)

</details>



## Purpose and Scope
This page details the implementation of the OfficeCLI help documentation subsystem. It covers the JSON meta-schema (`_schema.json`), the runtime loading and resolution logic in `SchemaHelpLoader.cs`, the formatting renderers (`SchemaHelpRenderer.cs` and `SchemaHelpFlatRenderer.cs`), shared-versus-format override resolution, and document/schema integrity verification via `--output-schema-crc`.

---

## 1. Meta-Schema Architecture (`_schema.json`)

All format-specific help schemas under `schemas/help/docx/`, `schemas/help/xlsx/`, and `schemas/help/pptx/` conform to the root meta-schema defined in `schemas/help/_schema.json`. 

The meta-schema enforces strict validation rules across the 152 JSON schema files, specifying mandatory fields:
* `format`: Target format identifier (`docx`, `xlsx`, or `pptx`).
* `element`: Target element name (e.g., `paragraph`, `chart`, `cell`).
* `operations`: Supported CRUD/Query operations (`add`, `set`, `get`, `query`, `remove`).
* `paths`: Stable and positional XPath-style addressing rules.
* `properties`: Dictionary of settable, gettable, or addable properties with types, aliases, and descriptions.
* `extends`: Array of inherited shared definitions (e.g., `_shared/chart`, `_shared/chart-axis`).

Sources: `[schemas/help/_schema.json](), [schemas/help/pptx/chart.json:1-138](), [schemas/help/xlsx/chart.json:1-119]()`

---

## 2. Schema Loading and Resolution (`SchemaHelpLoader.cs`)

`SchemaHelpLoader` is responsible for locating, loading, and normalizing help schemas embedded as assembly resources. It resolves format aliases (such as `word` -> `docx`, `excel` -> `xlsx`, `ppt` -> `pptx`) and element path aliases.

```mermaid
graph TD
    A["User Command: officecli help word p"] --> B["SchemaHelpLoader.IsKnownFormat(input)"]
    B -->|Format Alias| C["SchemaHelpLoader.NormalizeFormat(input)"]
    C --> D["SchemaHelpLoader.LoadSchema(format, element)"]
    D --> E["SchemaHelpLoader.OpenSchemaStream(format, match)"]
    E --> F["JsonDocument.Parse(ms)"]
    
    sub: "Code Entities"
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```
*Figure 1: Natural Language to Code Entity Space mapping for schema help resolution.*

### Key Functions and Data Flow
* **`ManifestIndex`**: Lazily builds a case-insensitive dictionary mapping canonical resource paths (`schemas/help/{format}/{element}.json`) to MSBuild embedded resource identifiers [src/officecli/Help/SchemaHelpLoader.cs:33-55]().
* **`NormalizeFormat(string input)`**: Maps user tokens (including aliases like `word`, `excel`, `powerpoint`) to canonical `docx`, `xlsx`, or `pptx` strings, throwing an `InvalidOperationException` with closest-match suggestions on failure [src/officecli/Help/SchemaHelpLoader.cs:17-90]().
* **`LoadSchema(string format, string element)`**: Handles root path translation (`/` maps to `document`, `workbook`, or `presentation`), exact filename matching, and `elementAliases` resolution [src/officecli/Help/SchemaHelpLoader.cs:115-162]().

Sources: `[src/officecli/Help/SchemaHelpLoader.cs:1-162]()`

---

## 3. Hierarchical & Flat Help Rendering

OfficeCLI provides multiple renderers to output help schemas for human consumption or programmatic parsing.

### `SchemaHelpFlatRenderer`
`SchemaHelpFlatRenderer` generates a grep-friendly or NDJSON/JSON-array dump of every format, element, and property across the corpus [src/officecli/Help/SchemaHelpFlatRenderer.cs:1-391]().

* **`RenderAll(string? onlyFormat)`**: Produces flat text lines prefixed with `ELEM` (element summary) or `PROP` (property detail), including 5-character operation bitmasks (`asgqr` for add, set, get, query, remove) [src/officecli/Help/SchemaHelpFlatRenderer.cs:24-75]().
* **`RenderAllJsonl(string? onlyFormat)`**: Streams newline-delimited JSON records (NDJSON) for ingestion by `jq` or external scripts [src/officecli/Help/SchemaHelpFlatRenderer.cs:88-95]().
* **`RenderAllJsonArray(string? onlyFormat)`**: Serializes the complete record corpus as a single JSON array [src/officecli/Help/SchemaHelpFlatRenderer.cs:119-125]().

```mermaid
graph TD
    A["CLI Request: officecli help all --jsonl"] --> B["SchemaHelpFlatRenderer.RenderAllJsonl(onlyFormat)"]
    B --> C["SchemaHelpFlatRenderer.EnumerateRecords(onlyFormat)"]
    C --> D["SchemaHelpLoader.LoadSchema(format, element)"]
    D --> E["SchemaHelpFlatRenderer.BuildElementRecord(format, element, doc)"]
    D --> F["SchemaHelpFlatRenderer.BuildPropertyRecords(format, element, doc)"]
    E --> G["JsonObject.ToJsonString(JsonlOptions)"]
    F --> G
    
    sub: "Code Entities"
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
```
*Figure 2: Natural Language to Code Entity Space mapping for NDJSON flat help generation.*

Sources: `[src/officecli/Help/SchemaHelpFlatRenderer.cs:1-391]()`

---

## 4. Shared-vs-Format Override Resolution and Parity Check

### Override Resolution
Schemas frequently inherit properties and constraints from shared base definitions declared in the `extends` property (e.g., `_shared/chart`, `_shared/chart-axis`) [schemas/help/pptx/chart.json:68-72](). During loading, format-specific properties override or extend shared attributes. For example, `pptx/chart.json` defines pptx-specific readback tokens and element cardinality while inheriting common chart properties from `_shared/chart`.

### Parity Check (`--output-schema-crc`)
To ensure that client runtimes, SDKs, and offline AI skill bundles (`SKILL.md`) remain synchronized with the compiled C# schema definitions, OfficeCLI implements a CRC32 parity check via `--output-schema-crc`. This computes a checksum over the loaded schema corpus manifest and compares it against expected build artifacts.

Sources: `[src/officecli/Help/SchemaHelpLoader.cs:156-162](), [schemas/help/pptx/chart.json:68-72]()`

---

# Page: Element Schema Catalogue

# Element Schema Catalogue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [schemas/help/_shared/chart-axis.json](schemas/help/_shared/chart-axis.json)
- [schemas/help/_shared/chart-series.json](schemas/help/_shared/chart-series.json)
- [schemas/help/_shared/chart.json](schemas/help/_shared/chart.json)
- [schemas/help/_shared/equation.json](schemas/help/_shared/equation.json)
- [schemas/help/_shared/ole.json](schemas/help/_shared/ole.json)
- [schemas/help/_shared/paragraph.json](schemas/help/_shared/paragraph.json)
- [schemas/help/_shared/picture.json](schemas/help/_shared/picture.json)
- [schemas/help/_shared/picture.pptx-xlsx.json](schemas/help/_shared/picture.pptx-xlsx.json)
- [schemas/help/_shared/run.json](schemas/help/_shared/run.json)
- [schemas/help/_shared/shape.json](schemas/help/_shared/shape.json)
- [schemas/help/_shared/table-cell.json](schemas/help/_shared/table-cell.json)
- [schemas/help/_shared/table-row.json](schemas/help/_shared/table-row.json)
- [schemas/help/_shared/table.json](schemas/help/_shared/table.json)
- [schemas/help/_shared/table.pptx-xlsx.json](schemas/help/_shared/table.pptx-xlsx.json)
- [schemas/help/docx/equation.json](schemas/help/docx/equation.json)
- [schemas/help/docx/footer.json](schemas/help/docx/footer.json)
- [schemas/help/docx/header.json](schemas/help/docx/header.json)
- [schemas/help/docx/ole.json](schemas/help/docx/ole.json)
- [schemas/help/docx/style.json](schemas/help/docx/style.json)
- [schemas/help/docx/table-cell.json](schemas/help/docx/table-cell.json)
- [schemas/help/docx/table-row.json](schemas/help/docx/table-row.json)
- [schemas/help/docx/table.json](schemas/help/docx/table.json)
- [schemas/help/docx/watermark.json](schemas/help/docx/watermark.json)
- [schemas/help/pptx/connector.json](schemas/help/pptx/connector.json)
- [schemas/help/pptx/equation.json](schemas/help/pptx/equation.json)
- [schemas/help/pptx/group.json](schemas/help/pptx/group.json)
- [schemas/help/pptx/media.json](schemas/help/pptx/media.json)
- [schemas/help/pptx/model3d.json](schemas/help/pptx/model3d.json)
- [schemas/help/pptx/moderncomment.json](schemas/help/pptx/moderncomment.json)
- [schemas/help/pptx/ole.json](schemas/help/pptx/ole.json)
- [schemas/help/pptx/paragraph.json](schemas/help/pptx/paragraph.json)
- [schemas/help/pptx/picture.json](schemas/help/pptx/picture.json)
- [schemas/help/pptx/placeholder.json](schemas/help/pptx/placeholder.json)
- [schemas/help/pptx/shape.json](schemas/help/pptx/shape.json)
- [schemas/help/pptx/textbox.json](schemas/help/pptx/textbox.json)
- [schemas/help/pptx/zoom.json](schemas/help/pptx/zoom.json)
- [schemas/help/xlsx/autofilter.json](schemas/help/xlsx/autofilter.json)
- [schemas/help/xlsx/conditionalformatting.json](schemas/help/xlsx/conditionalformatting.json)
- [schemas/help/xlsx/namedrange.json](schemas/help/xlsx/namedrange.json)
- [schemas/help/xlsx/ole.json](schemas/help/xlsx/ole.json)
- [schemas/help/xlsx/picture.json](schemas/help/xlsx/picture.json)
- [schemas/help/xlsx/pivottable.json](schemas/help/xlsx/pivottable.json)
- [schemas/help/xlsx/shape.json](schemas/help/xlsx/shape.json)
- [schemas/help/xlsx/slicer.json](schemas/help/xlsx/slicer.json)
- [schemas/help/xlsx/sort.json](schemas/help/xlsx/sort.json)
- [schemas/help/xlsx/table.json](schemas/help/xlsx/table.json)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Model3D.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Model3D.cs)
- [src/officecli/Handlers/Pptx/SlideComposition.cs](src/officecli/Handlers/Pptx/SlideComposition.cs)

</details>



## Purpose and Scope

The Element Schema Catalogue documents the per-format element schemas (`docx`, `pptx`, `xlsx`) and cross-cutting `_shared` definitions located under `schemas/help/`. These JSON-based schema files serve as the single source of truth for OfficeCLI. They govern supported operations (`add`, `set`, `get`, `query`, `remove`), valid DOM path selectors (`stable`, `positional`, `byAttribute`), property aliases, type enforcement (`strict`, `report`, `lenient`), and readback serialization rules. 

AI agents, MCP server integrations, and the CLI help navigation system all query these schemas to understand how commands map to underlying OpenXML document structures.

Sources: `schemas/help/pptx/shape.json:1-21()`, `schemas/help/docx/style.json:1-19()`

---

## Architecture and Shared Definitions (`_shared`)

OfficeCLI avoids schema duplication by defining cross-format base definitions in `schemas/help/_shared/`. Format-specific element schemas (such as `pptx/shape.json` or `xlsx/picture.json`) inherit these properties using the `"extends"` key.

```mermaid
graph TD
    JsonSchema[""schemas/help/_shared/*.json""] --> |"Defines Base Properties"| FormatSchema[""schemas/help/{format}/{element}.json""]
    FormatSchema --> |"Parsed By"| SchemaHelpLoader[""SchemaHelpLoader.cs""]
    SchemaHelpLoader --> |"Feeds"| CLIHelp[""SchemaHelpRenderer.cs""]
    SchemaHelpLoader --> |"Feeds"| CommandBuilder[""CommandBuilder.cs""]
    
    subgraph NaturalLanguageSpace
        AI[""AI Agent Prompts""]
        CLI[""CLI User Help""]
    end
    
    subgraph CodeEntitySpace
        AI --> CommandBuilder
        CLI --> SchemaHelpRenderer
    end
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Schema Loading and Natural Language to Code Entity Mapping.*

Sources: `schemas/help/pptx/shape.json:21-21()`, `schemas/help/pptx/picture.json:20-24()`, `schemas/help/docx/table-cell.json:22-22()`

---

## PowerPoint Element Schemas (`pptx`)

PowerPoint element schemas handle slides, shapes, connectors, placeholders, groups, pictures, and charts. They account for PowerPoint's complex inheritance model across master, layout, and slide layers.

### Shape and Placeholder Schemas
* **`pptx/shape.json`**: Governs general vector shapes. Defines properties like `geometry` (preset shapes like `rect`, `roundRect`, `ellipse`), `adj` (parametric adjustment handles), `opacity`, `textFill`, and `textWarp`. It supports inheritance resolution (`effective.*` keys) walked up the `placeholder → layout → master` chain [schemas/help/pptx/shape.json:20-30()].
* **`pptx/placeholder.json`**: Manages typed placeholders (`phType=title`, `body`, `subtitle`, `date`, `footer`, etc.). Addresses nodes via binding IDs (`placeholder[@idx=K]`) which remain stable across edits [schemas/help/pptx/placeholder.json:16-18()].
* **`pptx/connector.json`**: Handles straight, elbow, and curved connectors. The `from` and `to` properties accept frame indices or DOM paths (e.g., `/slide[1]/shape[@name=BoxA]`) to auto-attach endpoints [schemas/help/pptx/connector.json:17-30()].
* **`pptx/group.json`**: Groups existing shapes on a slide. The `shapes` property accepts comma-separated shape indices or DOM paths, while `ungroup=true` flomates member transforms back to slide-absolute coordinates [schemas/help/pptx/group.json:16-28()].

```mermaid
graph TD
    SlideComposition[""SlideComposition.cs""] --> |"Walks Hierarchy"| Master[""Slide Master""]
    Master --> |"Inherits Type"| Layout[""Slide Layout""]
    Layout --> |"Inherits Slot Index"| Slide[""Slide Shape Tree""]
    Slide --> |"Resolves via"| ShapeSchema[""pptx/shape.json / placeholder.json""]

    subgraph CodeEntitySpace
        SlideComposition
    end

    subgraph NaturalLanguageSpace
        User[""CLI / MCP Agent Query""] --> SlideComposition
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: PowerPoint Slide Composition and Placeholder Inheritance.*

Sources: `schemas/help/pptx/shape.json:1-102()`, `schemas/help/pptx/connector.json:1-35()`, `schemas/help/pptx/group.json:1-33()`, `schemas/help/pptx/placeholder.json:1-61()`, `src/officecli/Handlers/Pptx/SlideComposition.cs:43-83()`

---

## Word Element Schemas (`docx`)

Word schemas govern document flow structure, including paragraphs, runs, sections, tables, cells, and styles.

* **`docx/style.json`**: Manages paragraph, character, table, and numbering styles (`w:style`). Key properties include `id` (unique `w:styleId`), `name`, `basedOn`, `next`, `linked`, and `qFormat` for the quick styles gallery [schemas/help/docx/style.json:20-146()]. Built-in styles bypass `customStyle=true` validation.
* **`docx/table.json`**: Governs table-level properties (`w:tblPr`), including `colWidths`, `direction` (`rtl`/`ltr`), `align`, `cellSpacing`, `layout`, and `tblLook` (conditional-formatting bitmask) [schemas/help/docx/table.json:39-207()].
* **`docx/table-cell.json`**: Controls individual cell properties (`w:tc`). Properties like `width` accept twips, percentages (`25%`), `auto`, or `nil`. Run-level formatting properties (`font`, `size`, `bold`, `color`) applied to a cell automatically propagate to all inner runs and paragraph mark properties [schemas/help/docx/table-cell.json:21-38()].

Sources: `schemas/help/docx/style.json:1-146()`, `schemas/help/docx/table.json:1-208()`, `schemas/help/docx/table-cell.json:1-38()`

---

## Excel Element Schemas (`xlsx`)

Excel schemas handle workbooks, sheets, cells, tables, charts, shapes, and conditional formatting rules.

* **`xlsx/shape.json`** & **`xlsx/picture.json`**: Manage floating objects anchored to worksheet cells. Cell anchor notation (e.g., `anchor=B2:F7`) or numeric row/column offsets (`x`, `y`, `width`, `height`) position shapes and pictures within the grid [schemas/help/xlsx/shape.json:19-20(), schemas/help/xlsx/picture.json:19-24()].
* **Conditional Formatting & Tables**: Excel schemas incorporate rule-type catalogues for conditional formatting (color scales, data bars, icon sets) and table autofilters, ensuring strict formula and range validation.

Sources: `schemas/help/xlsx/shape.json:1-64()`, `schemas/help/xlsx/picture.json:1-37()`

---

## Schema Enforcement and Data Flow

When a user or AI agent executes an OfficeCLI command with properties (e.g., `--prop size=14pt`), the command execution pipeline validates inputs against the schema definition.

```mermaid
sequenceDiagram
    participant User as AI Agent / CLI User
    participant Cmd as CommandBuilder.cs
    participant Schema as SchemaHelpLoader
    participant Handler as Document Handler (.docx/.pptx/.xlsx)

    User->>Cmd: officecli set --path ... --prop size=14pt
    Cmd->>Schema: Lookup property definition for element
    Schema--|>>Cmd: Return type=font-size, enforcement=strict/report
    Cmd->>Handler: Validate & parse value (EmuConverter / SpacingConverter)
    Handler->>Handler: Mutate OpenXML DOM Element
    Handler--|>>User: Execution Success / Readback Confirmation
```
*Figure 3: Command Execution and Schema Enforcement Data Flow.*

### Enforcement Levels
* **`strict`**: Invalid property values or types cause immediate command failure with error reporting.
* **`report`**: Values are normalized or reported back in canonical units during `get` operations.
* **`lenient`**: Aliases and alternative formats (such as color names vs hex codes) are automatically canonicalized.

Sources: `schemas/help/pptx/shape.json:22-31()`

---

# Page: Examples and Templates

# Examples and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/word/revisions.docx](examples/word/revisions.docx)
- [examples/word/revisions.md](examples/word/revisions.md)
- [examples/word/revisions.sh](examples/word/revisions.sh)

</details>



## Purpose and Scope

This page provides a high-level overview of the OfficeCLI examples and templates repository (`examples/`), which spans 381 files across Word (`word/`), Excel (`excel/`), and PowerPoint (`ppt/`) formats [examples/README.md:1-13](). It bridges user intent and automated document generation by offering parallel CLI (`.sh`) and SDK (`.py`) scripts alongside generated artifacts (`.docx`, `.xlsx`, `.pptx`) and a comprehensive gallery of presentation style templates. 

For deep technical dives, refer to the child pages:
- **[Examples Gallery](#7.1)** — Detailed walkthrough of the four-file example sets (`.md`, `.sh`, `.py`, artifact) and format-specific features (formulas, charts, pivot tables, animations, and tracked revisions).
- **[Style Templates and Palettes](#7.2)** — Organization of the `ppt/templates/styles/` library, design philosophies, build scripts, and palette categories [examples/README.md:63]().

---

## The Examples Gallery Overview

The `examples/` directory houses complete, executable demonstrations of OfficeCLI capabilities [examples/README.md:1-3](). Every example adheres to a standardized four-file structure ensuring parity between command-line usage and Python SDK automation [examples/README.md:66-75]():

| File Extension | Role |
|---|---|
| `.<ext>` | Generated output document (`.docx`, `.xlsx`, or `.pptx`) [examples/README.md:73]() |
| `.md` | Markdown walkthrough detailing techniques and commands [examples/README.md:70]() |
| `.sh` | CLI build script invoking the `officecli` binary directly [examples/README.md:71]() |
| `.py` | SDK build script invoking the `officecli` Python SDK (`import officecli`) [examples/README.md:72]() |

For a comprehensive breakdown of Word, Excel, and PowerPoint examples—including advanced features like revision tracking (`revisions.sh`), sparklines, and morph transitions—see [Examples Gallery](#7.1).

Sources: [examples/README.md:1-75](), [examples/word/revisions.sh:1-41]()

---

## PowerPoint Style Templates Library

The `ppt/templates/styles/` directory contains professional design templates organized by visual palettes (Dark, Light, Warm, Vivid, BW, and Mixed) [examples/README.md:63](). Each template folder contains:
- `template.pptx` — The master presentation file with predefined layouts and theme settings.
- `style.md` — Design philosophy, font pairings, and use-case documentation.
- `build.sh` — Standalone shell script demonstrating programmatic deck generation.

For detailed template breakdowns, quick-reference indexes, and palette categories, see [Style Templates and Palettes](#7.2).

Sources: [examples/README.md:63]()

---

## Natural Language Space to Code Entity Space

AI agents and automated pipelines translate high-level design or document requests into precise OfficeCLI command sequences or SDK calls. The following diagrams bridge natural language intent to internal codebase entities.

### Diagram 1: Presentation Generation and Template Pipeline

```mermaid
graph TD
    User["User: 'Create a dark tech pitch deck'"] --> AINL["AI Agent / officecli-pptx SKILL.md"]
    AINL --> TemplateSelection["Select Template from ppt/templates/styles/"]
    TemplateSelection --> TemplatePath["template.pptx"]
    
    subgraph "Code Entity Space"
        TemplatePath --> PptHandlerQuery["PowerPointHandler.Query.cs"]
        PptHandlerQuery --> DocumentNodeTree["DocumentNode Tree"]
        DocumentNodeTree --> PathSelector["/slide[1]/shape[@name='Title']"]
    end

    PathSelector --> SetCmd["OfficeCLI set --path ..."]
    SetCmd --> PptHandlerSet["PowerPointHandler.Set.cs"]
```

Sources: [examples/README.md:63](), [skills/officecli-pptx/SKILL.md:18-28]()

### Diagram 2: Script Execution and Batch Processing Engine

```mermaid
graph LR
    subgraph "Scripting Space"
        ShellScript["build.sh / revisions.sh"]
        PythonScript["revisions.py"]
        BatchPipe["batch <<EOF JSON-RPC"]
    end

    subgraph "OfficeCLI Core"
        CLI["Program.cs"]
        BatchExecutor["BatchExecutor.cs"]
        McpServer["McpServer.cs"]
    end

    subgraph "Format Handlers"
        PptHandler["PowerPointHandler.cs"]
        ExcelHandler["ExcelHandler.cs"]
        WordHandler["WordHandler.cs"]
    end

    ShellScript --> CLI
    PythonScript --> CLI
    BatchPipe --> McpServer
    CLI --> BatchExecutor
    McpServer --> BatchExecutor
    BatchExecutor --> PptHandler
    BatchExecutor --> ExcelHandler
    BatchExecutor --> WordHandler
```

Sources: [examples/README.md:66-75](), [examples/word/revisions.sh:39-52]()

---

## Child Pages

- **[Examples Gallery](#7.1)** — Detailed analysis of Word, Excel, and PowerPoint examples, including code patterns for `revisions.sh` and charts.
- **[Style Templates and Palettes](#7.2)** — Complete index of PowerPoint templates, palette structures, and AI design guidelines.

Sources: [examples/README.md:1-126]()

---

# Page: Examples Gallery

# Examples Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/excel/cell-formatting.md](examples/excel/cell-formatting.md)
- [examples/excel/charts.md](examples/excel/charts.md)
- [examples/excel/charts.py](examples/excel/charts.py)
- [examples/excel/charts.sh](examples/excel/charts.sh)
- [examples/excel/charts.xlsx](examples/excel/charts.xlsx)
- [examples/excel/charts/charts-bar.md](examples/excel/charts/charts-bar.md)
- [examples/excel/charts/charts-bubble.md](examples/excel/charts/charts-bubble.md)
- [examples/excel/charts/charts-extended.md](examples/excel/charts/charts-extended.md)
- [examples/excel/charts/charts-line.md](examples/excel/charts/charts-line.md)
- [examples/excel/charts/charts-pie.md](examples/excel/charts/charts-pie.md)
- [examples/excel/conditional-formatting.md](examples/excel/conditional-formatting.md)
- [examples/excel/conditional-formatting.py](examples/excel/conditional-formatting.py)
- [examples/excel/conditional-formatting.sh](examples/excel/conditional-formatting.sh)
- [examples/excel/conditional-formatting.xlsx](examples/excel/conditional-formatting.xlsx)
- [examples/ppt/3d-model.pptx](examples/ppt/3d-model.pptx)
- [examples/ppt/3d-model.sh](examples/ppt/3d-model.sh)
- [examples/ppt/pictures/pictures-basic.md](examples/ppt/pictures/pictures-basic.md)
- [examples/ppt/presentation.pptx](examples/ppt/presentation.pptx)
- [examples/ppt/presentation.sh](examples/ppt/presentation.sh)
- [examples/ppt/shapes/shapes-basic.md](examples/ppt/shapes/shapes-basic.md)
- [examples/ppt/shapes/shapes-connectors.md](examples/ppt/shapes/shapes-connectors.md)
- [examples/ppt/tables/tables-basic.md](examples/ppt/tables/tables-basic.md)
- [examples/ppt/tables/tables-borders.md](examples/ppt/tables/tables-borders.md)
- [examples/ppt/tables/tables-financial.md](examples/ppt/tables/tables-financial.md)
- [examples/ppt/tables/tables-merged.md](examples/ppt/tables/tables-merged.md)
- [examples/ppt/tables/tables-rows-cols.md](examples/ppt/tables/tables-rows-cols.md)
- [examples/ppt/tables/tables-styled.md](examples/ppt/tables/tables-styled.md)
- [examples/ppt/textboxes/textboxes-advanced.md](examples/ppt/textboxes/textboxes-advanced.md)
- [examples/ppt/textboxes/textboxes-basic.md](examples/ppt/textboxes/textboxes-basic.md)
- [examples/word/content-controls.docx](examples/word/content-controls.docx)
- [examples/word/content-controls.md](examples/word/content-controls.md)
- [examples/word/content-controls.py](examples/word/content-controls.py)
- [examples/word/content-controls.sh](examples/word/content-controls.sh)
- [examples/word/document-formatting.docx](examples/word/document-formatting.docx)
- [examples/word/document-formatting.md](examples/word/document-formatting.md)
- [examples/word/document-formatting.py](examples/word/document-formatting.py)
- [examples/word/document-formatting.sh](examples/word/document-formatting.sh)
- [examples/word/fields.docx](examples/word/fields.docx)
- [examples/word/fields.md](examples/word/fields.md)
- [examples/word/fields.py](examples/word/fields.py)
- [examples/word/fields.sh](examples/word/fields.sh)
- [examples/word/numbering.docx](examples/word/numbering.docx)
- [examples/word/numbering.md](examples/word/numbering.md)
- [examples/word/numbering.sh](examples/word/numbering.sh)
- [examples/word/paragraph-formatting.docx](examples/word/paragraph-formatting.docx)
- [examples/word/paragraph-formatting.md](examples/word/paragraph-formatting.md)
- [examples/word/paragraph-formatting.py](examples/word/paragraph-formatting.py)
- [examples/word/paragraph-formatting.sh](examples/word/paragraph-formatting.sh)
- [examples/word/pictures.docx](examples/word/pictures.docx)
- [examples/word/pictures.md](examples/word/pictures.md)
- [examples/word/pictures.py](examples/word/pictures.py)
- [examples/word/revisions.docx](examples/word/revisions.docx)
- [examples/word/revisions.md](examples/word/revisions.md)
- [examples/word/revisions.sh](examples/word/revisions.sh)
- [examples/word/run-formatting.docx](examples/word/run-formatting.docx)
- [examples/word/run-formatting.md](examples/word/run-formatting.md)
- [examples/word/run-formatting.sh](examples/word/run-formatting.sh)
- [examples/word/tables.docx](examples/word/tables.docx)
- [examples/word/tables.md](examples/word/tables.md)
- [examples/word/tables.pptx](examples/word/tables.pptx)
- [examples/word/tables.sh](examples/word/tables.sh)
- [examples/word/tables.xlsx](examples/word/tables.xlsx)
- [examples/word/textbox.docx](examples/word/textbox.docx)
- [examples/word/textbox.md](examples/word/textbox.md)
- [examples/word/textbox.py](examples/word/textbox.py)
- [examples/word/textbox.sh](examples/word/textbox.sh)

</details>



## Purpose and Scope
This page documents the structural design, verification workflows, and technical walkthroughs of the OfficeCLI `examples/` gallery (`examples/README.md:1-126`). The gallery serves as both a user-facing showcase and an integration test suite comprising 381 files across Word (`word/`), Excel (`excel/`), and PowerPoint (`ppt/`) directories. Each example demonstrates a distinct subset of OpenXML surface areas through equivalent CLI and SDK scripts, accompanied by pre-generated binary artifacts (`.docx`, `.xlsx`, `.pptx`).

---

## 1. The Four-File Artifact Architecture (Manifest & Twins)

Every standard capability in the examples gallery ships as a synchronized four-file set (`examples/README.md:66-79`). This dual-execution model ensures that the `officecli` command-line interface and the `officecli` Python SDK remain 100% feature-parity twins.

| File Pattern | Role / Execution Engine | Target Component / SDK Class |
|--------------|------------------------|------------------------------|
| `<name>.md` | Documentation walkthrough and OpenXML concept mapping | Markdown documentation parser |
| `<name>.sh` | Shell execution script using the CLI binary | `CommandBuilder.cs` / CLI executable |
| `<name>.py` | Python execution script using the SDK | `officecli` Python package (`import officecli`) |
| `<name>.<ext>` | Pre-generated binary document artifact | `.docx`, `.xlsx`, or `.pptx` |

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    sub5 --> sub6
    UserDoc["MarkdownWalkthrough: <name>.md"] --> DocParser["DocumentationRenderer"]
    ShellScript["ShellExecution: <name>.sh"] --> CLIParser["CommandBuilder: officecli binary"]
    PythonScript["PythonSDK: <name>.py"] --> SDKBridge["PythonModule: officecli package"]
    CLIParser --> HandlerDispatch["DocumentHandlerFactory: Dispatch"]
    SDKBridge --> HandlerDispatch
    HandlerDispatch --> OpenXMLOutput["BinaryArtifact: <name>.<ext>"]
```
*Sources: `examples/README.md:66-79`*

---

## 2. Word Examples Walkthrough (.docx)

The Word examples under `examples/word/` exercise complex text manipulation, pagination, tables, content controls, and tracked revisions.

### Tracked Revisions (`revisions.sh`)
The revision engine demonstrates run-level, paragraph-level, table-level, and section-level change tracking (`examples/word/revisions.sh:5-30`). Changes are applied by specifying revision metadata properties (`revision.type`, `revision.author`, `revision.date`) alongside standard modifications.
* **Run Scope (`w:ins`, `w:del`, `w:rPrChange`):** `officecli set` injects insertion or deletion wrappers around specific runs (`examples/word/revisions.sh:7-11`). Formatting changes on existing runs implicitly generate `w:rPrChange` elements containing the previous run properties.
* **Paired Moves (`w:moveFrom` / `w:moveTo`):** Linked by a shared `revision.id`, establishing source and destination anchors for relocated text blocks (`examples/word/revisions.sh:11`).
* **Table and Section Mutations (`w:tblPrChange`, `w:trPrChange`, `w:tcPrChange`, `w:sectPrChange`):** Structural table edits record property alterations with author attributions (`examples/word/revisions.sh:17-25`).

```mermaid
graph TD
    sub1["NaturalLanguageSpace"]
    sub2["CodeEntitySpace"]
    sub1 --> sub2
    CliCommand["CLICommand: officecli set /body/p[N]/r[1]"] --> ParseHelper["ParseHelpers: Attribute Mapping"]
    ParseHelper --> WordHandlerSet["WordHandler.Set.cs: ApplyRevision"]
    WordHandlerSet --> RevCheck{"Revision Type?"}
    RevCheck -->|ins| InsertNode["OpenXmlElement: w:ins"]
    RevCheck -->|del| DeleteNode["OpenXmlElement: w:del / w:delText"]
    RevCheck -->|format| PropChange["OpenXmlElement: w:rPrChange"]
    InsertNode --> DocDom["DocumentDom: document.xml"]
    DeleteNode --> DocDom
    PropChange --> DocDom
```
*Sources: `examples/word/revisions.sh:1-136`*

### Complex Tables (`tables.sh`)
The tables showcase demonstrates vertical merging (`vmerge`), horizontal grid spans (`gridspan`), cell shading (`shd`), and fine-grained border control (`examples/word/tables.sh:28-106`). 
* **Vertical Merging:** Setting `--prop vmerge=restart` on the initial cell and `--prop vmerge=continue` on subsequent rows causes the Word handler to construct appropriate `w:vMerge` XML attributes (`examples/word/tables.sh:42-49`).
* **Horizontal Grid Spans:** `--prop gridspan=N` automatically collapses adjacent `<w:tc>` elements and updates the table grid structure (`examples/word/tables.sh:91-95`).

---

## 3. Excel Examples Walkthrough (.xlsx)

Excel examples under `examples/excel/` cover numeric formatting, advanced charts, conditional formatting, data validation, and pivot tables.

### Cell Formatting and Conditional Formatting
* **Cell Property Surface:** Workbooks execute full cell property matrices (fonts, fills, borders, number formats) via `ExcelStyleManager` and cell coordinate indexing (`examples/README.md:29`).
* **Conditional Formatting:** Demonstrates data bars, color scales, and rule-based highlights mapped through `Query.Cf.cs` and style differential formats (DXF) (`examples/README.md:30`).
* **Pivot Tables and Slicers:** The `PivotTableHelper` subsystem constructs pivot definitions, cache definitions, and field layouts, paired with slicer configurations (`examples/README.md:35-36`).

---

## 4. PowerPoint Examples Walkthrough (.pptx)

PowerPoint examples under `examples/ppt/` demonstrate layout positioning, shapes, connectors, textboxes, picture manipulation, and transition effects.

### Shapes and Connectors (`shapes-connectors.md`)
Slide topologies link anchor shapes using directional connectors (`examples/ppt/shapes/shapes-connectors.md:19-22`).
* **Connector Presets:** Supports `straight`, `elbow`, and `curve` geometry types (`examples/ppt/shapes/shapes-connectors.md:21`).
* **Stable Path Resolution:** The CLI `add` command returns an `@id` path (e.g., `/slide[1]/shape[@id=M]`) which remains stable across subsequent insertions, avoiding positional index shifts (`examples/ppt/shapes/shapes-connectors.md:28-32`).

### Advanced Textboxes (`textboxes-advanced.md`)
* **Per-Paragraph Overrides:** Individual paragraphs within a textbox override shape-level defaults for alignment (`align`) and line spacing (`lineSpacing`) (`examples/ppt/textboxes/textboxes-advanced.md:21-22`).
* **Paragraph Indents:** Exposes `marginLeft`, `marginRight`, and `indent` (first-line indent, supporting negative values for hanging indents) (`examples/ppt/textboxes/textboxes-advanced.md:58`).

### Pictures (`pictures-basic.md`)
* **Source Supply Vectors:** Accepts direct disk file paths, inline base64 data URIs (`data:image/...;base64,...`), and named resources with compression controls (`compressionState=print`) (`examples/ppt/pictures/pictures-basic.md:20-50`).
* **Crop and Rotation:** Supports symmetric, vertical/horizontal, and four-value per-edge cropping (`crop=L,T,R,B`), alongside clockwise and counter-clockwise rotation angles (`rotation=30`) (`examples/ppt/pictures/pictures-basic.md:57-94`).

---
Sources:
- `examples/README.md:1-126`
- `examples/word/revisions.sh:1-136`
- `examples/word/textbox.sh:1-113`
- `examples/ppt/shapes/shapes-connectors.md:1-147`
- `examples/word/tables.md:1-153`
- `examples/word/tables.sh:1-106`
- `examples/ppt/textboxes/textboxes-advanced.md:1-156`
- `examples/ppt/shapes/shapes-basic.md:1-154`
- `examples/ppt/pictures/pictures-basic.md:1-175`

---

# Page: Style Templates and Palettes

# Style Templates and Palettes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/ppt/pictures/pictures-basic.md](examples/ppt/pictures/pictures-basic.md)
- [examples/ppt/shapes/shapes-basic.md](examples/ppt/shapes/shapes-basic.md)
- [examples/ppt/shapes/shapes-connectors.md](examples/ppt/shapes/shapes-connectors.md)
- [examples/ppt/tables/tables-basic.md](examples/ppt/tables/tables-basic.md)
- [examples/ppt/tables/tables-borders.md](examples/ppt/tables/tables-borders.md)
- [examples/ppt/tables/tables-financial.md](examples/ppt/tables/tables-financial.md)
- [examples/ppt/tables/tables-merged.md](examples/ppt/tables/tables-merged.md)
- [examples/ppt/tables/tables-rows-cols.md](examples/ppt/tables/tables-rows-cols.md)
- [examples/ppt/tables/tables-styled.md](examples/ppt/tables/tables-styled.md)
- [examples/ppt/textboxes/textboxes-advanced.md](examples/ppt/textboxes/textboxes-advanced.md)
- [examples/ppt/textboxes/textboxes-basic.md](examples/ppt/textboxes/textboxes-basic.md)
- [examples/word/revisions.docx](examples/word/revisions.docx)
- [examples/word/revisions.md](examples/word/revisions.md)
- [examples/word/revisions.sh](examples/word/revisions.sh)
- [examples/word/tables.md](examples/word/tables.md)
- [skills/morph-ppt/SKILL.md](skills/morph-ppt/SKILL.md)
- [skills/morph-ppt/reference/morph-helpers.py](skills/morph-ppt/reference/morph-helpers.py)
- [skills/officecli-academic-paper/SKILL.md](skills/officecli-academic-paper/SKILL.md)
- [skills/officecli-data-dashboard/SKILL.md](skills/officecli-data-dashboard/SKILL.md)
- [skills/officecli-docx/SKILL.md](skills/officecli-docx/SKILL.md)
- [skills/officecli-financial-model/SKILL.md](skills/officecli-financial-model/SKILL.md)
- [skills/officecli-pitch-deck/SKILL.md](skills/officecli-pitch-deck/SKILL.md)
- [skills/officecli-pptx/SKILL.md](skills/officecli-pptx/SKILL.md)
- [skills/officecli-word-form/SKILL.md](skills/officecli-word-form/SKILL.md)
- [skills/officecli-xlsx/SKILL.md](skills/officecli-xlsx/SKILL.md)

</details>



This section details the technical organization and implementation of the style template library located under `examples/ppt/templates/`. These templates provide a standardized foundation for AI agents and developers to generate professional PowerPoint presentations with consistent design philosophies, color palettes, and structural layouts.

---

## 1. Design Philosophy and Directory Structure

The style templates reside in the `examples/ppt/templates/styles/` directory [examples/README.md:63-63](). Each template is a self-contained design unit following a strict organizational pattern to ensure reproducibility and clear reference for both human users and AI agents.

### Template Components

Each template folder contains three key artifacts:

1. **`style.md`**  
   This markdown file documents the design philosophy, target audience, and visual characteristics of the style. It serves as a narrative guide describing the intended mood, color scheme, and thematic concepts (e.g., minimalist product or high-contrast corporate) [skills/officecli-pptx/SKILL.md:63-63]().

2. **`build.sh`**  
   A reference shell script illustrating the step-by-step construction of the template using OfficeCLI commands [examples/README.md:63-63](). It demonstrates the canonical process to produce `template.pptx` from scratch, involving:
   - Creating a new presentation container via `officecli create` [examples/word/revisions.sh:50-50]().
   - Adding slides with specific backgrounds and layout properties [skills/officecli-pptx/SKILL.md:72-72]().
   - Adding shapes with precise properties such as `x`, `y`, `font`, `size`, and `color` [skills/officecli-pptx/SKILL.md:73-73]().
   - Setting transitions like `morph` [skills/morph-ppt/SKILL.md:33-33]().

3. **`template.pptx`**  
   A pre-generated PowerPoint file representing the final visual master. This file ensures fidelity and provides a stable source for AI agents to query layout options and shape naming conventions [skills/officecli-pptx/SKILL.md:73-73]().

Sources:
[examples/README.md:63-63](),
[skills/officecli-pptx/SKILL.md:63-73](),
[skills/morph-ppt/SKILL.md:33-33]()

---

## 2. Palette Categories and Design References

Templates are categorized into palette categories to assist AI agents in selecting appropriate designs. These categories act as calibrated seeds that agents can blend, adapt, or diverge from based on user requirements [skills/officecli-pptx/SKILL.md:63-63]():

* **Dark**: High-impact, dark backgrounds (brightness < 30%) with bright accent colors for high-contrast presentation environments [skills/officecli-pptx/SKILL.md:82-82]().
* **Light**: Clean, neutral, or white backgrounds (brightness > 70%) optimized for standard projection [skills/officecli-pptx/SKILL.md:82-82]().
* **Warm**: Earthy tones evoking warmth, suitable for narrative and human-centric decks.
* **Vivid**: Saturated, energetic colors for high-energy product launches and keynotes.
* **BW**: High-contrast monochromatic palettes for formal or academic outputs.
* **Mixed**: Hybrid palettes combining neutral bases with striking accent contrasts.

Sources:
[skills/officecli-pptx/SKILL.md:63-82]()

---

## 3. The Quick-Lookup System (`INDEX.md`)

At the root of the style directory sits an `INDEX.md` registry file. This file indexes available templates, matching natural language style queries to specific directory paths. The `McpServer` and AI agents use this registry to rapidly verify brand colors, font pairings, and template availability [skills/officecli-pptx/SKILL.md:63-63]().

Sources:
[skills/officecli-pptx/SKILL.md:63-63]()

---

## 4. Data Flow: From Template to Presentation

The process of leveraging a style template involves mapping user intent to structured code commands that manipulate OpenXML components via the CLI and SDK layers.

### Diagram: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserIntent["UserIntent_Request"]
        Agent["AIAgent_ClaudeCursor"]
    end

    subgraph "TemplateLibrary_Styles"
        Index["INDEX_md_Registry"]
        StyleMD["style_md_Philosophy"]
        BuildScript["build_sh_ReferenceScript"]
        TemplatePPTX["template_pptx_Master"]
    end

    subgraph "CodeEntitySpace_OfficeCLI"
        OfficeCLIBinary["officecli_binary"]
        PptxSkill["skills_officecli_pptx_SKILL_md"]
        PptxHelp["officecli_help_pptx"]
        PowerPointHandler["PowerPointHandler_cs"]
        CmdBuilder["CommandBuilder_cs"]
    end

    UserIntent --> Agent
    Agent -- "Consults" --> Index
    Index -- "Refers to" --> StyleMD
    Agent -- "Learns Syntax" --> PptxSkill
    PptxSkill -- "Authoritative Reference" --> PptxHelp [skills/officecli-pptx/SKILL.md:28-28]
    Agent -- "Executes Command" --> OfficeCLIBinary
    OfficeCLIBinary -- "Builds Verb" --> CmdBuilder
    CmdBuilder -- "Invokes" --> PowerPointHandler
```

Sources:
[skills/officecli-pptx/SKILL.md:19-28](),
[examples/README.md:43-63]()

### Diagram: Semantic Path Resolution to OpenXML

```mermaid
graph LR
    subgraph "CodeEntitySpace_Path"
        Path["SemanticPath_Slide1_Shape2"]
    end

    subgraph "CodeEntitySpace_Handlers"
        Query["PowerPointHandler_Query_cs"]
        NodeBuilder["PowerPointHandler_NodeBuilder_cs"]
        ResolvePH["ResolvePlaceholder_Method"]
    end

    subgraph "OpenXML_Structure"
        SlideXML["slide1_xml"]
        ShapeNode["p_sp_OpenXmlElement"]
    end

    Path --> Query
    Query --> NodeBuilder
    NodeBuilder --> ResolvePH
    ResolvePH --> SlideXML
    SlideXML --> ShapeNode
```

Sources:
[skills/officecli-pptx/SKILL.md:32-32]()

---

## 5. Usage Patterns and Automation

### Creating a Presentation from a Template
To clone a template and initialize an output presentation:
```bash
officecli create --template examples/ppt/templates/styles/palette-name/template.pptx output.pptx
```

### Automated Batch Execution
Each template's `build.sh` script utilizes `officecli batch` with a heredoc to execute multiple operations in a single resident session, minimizing I/O overhead [skills/officecli-pptx/SKILL.md:36-36]():

```bash
cat <<EOF | officecli batch "$FILE"
[
  {"command": "add", "parent": "/slide[1]", "type": "shape", "props": {"text": "Title", "size": "36"}},
  {"command": "set", "path": "/slide[1]", "props": {"transition": "morph"}}
]
EOF
```

### Morph and Stable IDs
Templates designed for smooth transitions utilize the `transition=morph` property [skills/morph-ppt/SKILL.md:33-33](). To ensure the Morph engine interpolates elements correctly across slides, shapes must maintain consistent names (e.g., `@name='!!actor'`) [skills/morph-ppt/SKILL.md:54-55]().

Sources:
[skills/officecli-pptx/SKILL.md:36-36](),
[skills/morph-ppt/SKILL.md:33-55]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/officecli/BatchTypes.cs](src/officecli/BatchTypes.cs)
- [src/officecli/CommandBuilder.Add.cs](src/officecli/CommandBuilder.Add.cs)
- [src/officecli/CommandBuilder.Batch.cs](src/officecli/CommandBuilder.Batch.cs)
- [src/officecli/CommandBuilder.Dump.cs](src/officecli/CommandBuilder.Dump.cs)
- [src/officecli/CommandBuilder.Set.cs](src/officecli/CommandBuilder.Set.cs)
- [src/officecli/CommandBuilder.cs](src/officecli/CommandBuilder.cs)
- [src/officecli/Core/DrawingEffectsHelper.cs](src/officecli/Core/DrawingEffectsHelper.cs)
- [src/officecli/Core/ElementRollback.cs](src/officecli/Core/ElementRollback.cs)
- [src/officecli/Core/EmuConverter.cs](src/officecli/Core/EmuConverter.cs)
- [src/officecli/Core/OutputFormatter.cs](src/officecli/Core/OutputFormatter.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Add.Cells.cs](src/officecli/Handlers/Excel/ExcelHandler.Add.Cells.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Add.cs](src/officecli/Handlers/Excel/ExcelHandler.Add.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs](src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Query.cs](src/officecli/Handlers/Excel/ExcelHandler.Query.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Remove.cs](src/officecli/Handlers/Excel/ExcelHandler.Remove.cs)
- [src/officecli/Handlers/Excel/ExcelHandler.Set.cs](src/officecli/Handlers/Excel/ExcelHandler.Set.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Table.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Table.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Text.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Text.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Effects.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Effects.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.RunFormat.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.RunFormat.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs](src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Shape.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.Shape.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Table.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.Table.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs](src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Misc.cs](src/officecli/Handlers/Word/WordHandler.Add.Misc.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Table.cs](src/officecli/Handlers/Word/WordHandler.Add.Table.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.Text.cs](src/officecli/Handlers/Word/WordHandler.Add.Text.cs)
- [src/officecli/Handlers/Word/WordHandler.Add.cs](src/officecli/Handlers/Word/WordHandler.Add.cs)
- [src/officecli/Handlers/Word/WordHandler.Helpers.cs](src/officecli/Handlers/Word/WordHandler.Helpers.cs)
- [src/officecli/Handlers/Word/WordHandler.Navigation.cs](src/officecli/Handlers/Word/WordHandler.Navigation.cs)
- [src/officecli/Handlers/Word/WordHandler.Set.Element.cs](src/officecli/Handlers/Word/WordHandler.Set.Element.cs)
- [src/officecli/Handlers/Word/WordHandler.Set.cs](src/officecli/Handlers/Word/WordHandler.Set.cs)
- [src/officecli/McpServer.cs](src/officecli/McpServer.cs)
- [src/officecli/ResidentServer.cs](src/officecli/ResidentServer.cs)

</details>



This page provides definitions for codebase-specific terminology, domain jargon, and OpenXML concepts utilized within OfficeCLI. It serves as a technical reference for onboarding engineers to understand how natural language requests map to specific internal implementations.

## Core System Terms

### 1. Three-Layer Architecture
OfficeCLI uses a three-layer design pattern to abstract document manipulation from user commands:

- **Semantic Layer:** Handles high-level commands such as `add slide`, `set cell`, or `remove paragraph`. Each Office format handler implements semantic logic through `IDocumentHandler` interfaces. These commands operate on rich, typed abstractions.
- **Query Layer:** Implements path-based addressing similar to XPath, but uses 1-based indices matching user mental models (e.g., `/slide[1]/shape[2]`). It is responsible for locating document elements and resolving selectors with attribute filters. Implementation is found in `*.Query.cs` files.
- **Raw Layer:** Direct manipulation of OpenXML SDK elements for low-level changes. This often involves writing attributes or child elements directly to the OpenXML DOM.

Sources:
[src/officecli/Handlers/Excel/ExcelHandler.Set.cs:19-55](), [src/officecli/Handlers/Word/WordHandler.Set.cs:14-85](), [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:1-50]()

---

### 2. DocumentNode
`DocumentNode` serves as the universal, format-agnostic in-memory representation of any Office document element. It acts as the "common intermediate representation" enabling consistent processing and JSON serialization.

Key fields:
- `Path`: The unique 1-based XPath-like address.
- `Type`: The kind of element (e.g., "slide", "cell", "paragraph").
- `Format`: A key-value map for properties and styles.
- `Children`: Nested nodes representing child elements.

Sources:
[src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:111-118](), [src/officecli/Handlers/Word/WordHandler.Navigation.cs:118-131](), [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:1-50]()

---

### 3. DOM Path (1-based XPath)
OfficeCLI uses a custom XPath-like addressing scheme:
- Indexed paths are 1-based (not zero).
- Paths use element types and occurrences, e.g., `/slide[1]/shape[2]/r[1]`.
- Excel supports familiar notation like `/Sheet1/A1` or whole-column aliases like `B:B`.
- Paths may incorporate attribute filters like `/body/p[size>14pt]`.

Sources:
[src/officecli/Handlers/Excel/ExcelHandler.Set.cs:21-34](), [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:29-59](), [src/officecli/Handlers/Word/WordHandler.Set.cs:53-68]()

---

### 4. Resident Mode
Resident Mode is an optimization where OfficeCLI runs a long-lived background process (`ResidentServer`) that keeps the document loaded in memory to eliminate repeated unzip overhead.

- `ResidentServer.cs` manages the document lifecycle, adaptive autosave, and idle shutdown timers.
- `ResidentClient.cs` provides the IPC interface via named pipes.
- Verbs: `open`, `close`, `save`.

Sources:
[src/officecli/CommandBuilder.cs:27-78](), [src/officecli/CommandBuilder.cs:83-126](), [src/officecli/ResidentServer.cs:14-76]()

---

## Domain & OpenXML Jargon

### EMU (English Metric Unit)
EMU is the fundamental measurement unit in Office drawing schemas.
- 1 inch = 914,400 EMUs.
- 1 cm = 360,000 EMUs.
- `EmuConverter` handles conversions from strings (e.g., "2.5cm", "72pt") to integer EMUs.

Sources:
[src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:40-51](), [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:142-147]()

---

### Toggle Elements
In WordprocessingML, properties like Bold (`<w:b/>`) are "toggle" elements. They are considered "ON" if the element exists and its `w:val` attribute is absent or truthy.
- `IsToggleOn(OpenXmlElement? e)` in `WordHandler.Navigation.cs` handles this logic.

Sources:
[src/officecli/Handlers/Word/WordHandler.Navigation.cs:64-116]()

---

### Twips
A unit of measurement used mainly in Word (Twentieth of a Point).
- 1 point = 20 twips; 1 inch = 1440 twips.
- Used extensively in paragraph and table sizing.

Sources:
[src/officecli/Handlers/Word/WordHandler.Helpers.cs:105-114]()

---

### Orphaned Reference
A relationship ID (`r:id`) in an XML element that points to a non-existent part. This often happens during "dump and replay" operations where a section reference is materialised before its target part. OfficeCLI detects these to prevent "already exists" errors.

Sources:
[src/officecli/Handlers/Word/WordHandler.Add.Misc.cs:110-125]()

---

## Technical Mapping Diagrams

### 1. Semantic Command Dispatch
This diagram maps the flow from a high-level natural language intent to the specific code entities responsible for the modification, bridging natural language space to code entity space.

```mermaid
graph TD
    User[""User/AI Agent: set /slide[1]/shape[1] text='Hello'"""] --> CB[""CommandBuilder.cs: BuildRootCommand""]
    CB --> SafeRun[""CommandBuilder.cs: SafeRun""]
    SafeRun --> DHF[""DocumentHandlerFactory.cs""]
    DHF --> PptxH[""PowerPointHandler.cs""]

    subgraph "PowerPointHandler Mutation Pipeline"
        PptxH --> PptxSet[""PowerPointHandler.Set.cs: SetCore""]
        PptxSet --> PptxShape[""PowerPointHandler.Set.Shape.cs: SetShapeProperties""]
        PptxShape --> SDK[""DocumentFormat.OpenXml SDK""]
    end
```

Sources:
[src/officecli/CommandBuilder.cs:15-35](), [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:1-40](), [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs:1-120]()

---

### 2. Excel Path and Unit Resolution
This diagram bridges the "Natural Language Space" of units and sheet addresses to the "Code Entity Space" of parsers and OpenXML wrappers.

```mermaid
graph TD
    Input[""Natural Language: /Sheet1/row[1] height='30pt'"""] --> ExcelSet[""ExcelHandler.Set.cs: SetCore""]
    ExcelSet --> Norm[""ExcelHandler.Set.cs: NormalizeExcelPath""]
    Norm --> FindWS[""ExcelHandler.Set.cs: FindWorksheet""]
    FindWS --> RowH[""ExcelHandler.Helpers.cs: ParseRowHeightPoints""]
    RowH --> EmuC[""EmuConverter.cs: ParseEmu""]
    EmuC --> RowXML[""DocumentFormat.OpenXml.Spreadsheet.Row""]
```

Sources:
[src/officecli/Handlers/Excel/ExcelHandler.Set.cs:36-83](), [src/officecli/Handlers/Excel/ExcelHandler.Helpers.cs:125-152]()

---

### 3. Word Paragraph Creation and Styling
This diagram illustrates the process of adding a paragraph in Word, including how text and style properties are handled.

```mermaid
graph TD
    NL[""Natural Language: Add paragraph with text 'Hello' and style 'Heading1'"""] --> AddP[""WordHandler.Add.Text.cs: AddParagraph""]
    AddP --> SplitLines[""WordHandler.Add.Text.cs: Line Splitter""]
    AddP --> NewPara[""DocumentFormat.OpenXml.Wordprocessing.Paragraph""]
    AddP --> AssignID[""WordHandler.Add.Text.cs: AssignParaId""]
    AddP --> ResolveStyle[""WordHandler.Add.Text.cs: Style Resolver""]
    ResolveStyle --> StyleIdExists[""WordHandler.Add.Text.cs: StyleIdExists""]
    AddP --> AppendText[""WordHandler.Add.Text.cs: AppendTextWithBreaks""]
    AppendText --> NewRun[""DocumentFormat.OpenXml.Wordprocessing.Run""]
    NewPara --> ParentElement[""OpenXmlElement""]
```

Sources:
[src/officecli/Handlers/Word/WordHandler.Add.Text.cs:13-95](), [src/officecli/Handlers/Word/WordHandler.Add.Text.cs:51]()

---

## Glossary Table

| Term | Context | Definition | Code Pointer |
| :--- | :--- | :--- | :--- |
| **SST** | Excel | Shared String Table: A central table of unique strings referenced by index. | [src/officecli/Handlers/Excel/ExcelHandler.Query.cs:1-50]() |
| **SectPr** | Word | Section Properties: Defines page size, margins, and headers/footers. | [src/officecli/Handlers/Word/WordHandler.Set.cs:1-68]() |
| **Run (r)** | Word/PPTX | A contiguous text block with uniform formatting. | [src/officecli/Handlers/Word/WordHandler.Add.Text.cs:13-50]() |
| **Series (ser)** | Charts | A single data set in a chart (e.g., one bar in a bar chart). | [src/officecli/CommandBuilder.Add.cs:1-50]() |
| **Revision** | Word | A tracked change (insertion, deletion, or property change). | [src/officecli/Handlers/Word/WordHandler.Set.cs:95-125]() |
| **Sparkline** | Excel | A tiny, in-cell chart representation. | [src/officecli/Handlers/Excel/ExcelHandler.Add.cs:150-164]() |
| **NamedRange** | Excel | A human-readable alias for a cell range. | [src/officecli/Handlers/Excel/ExcelHandler.Add.cs:74-76]() |
| **BodyCacheGuard**| Word | A scope that invalidates paragraph caches after mutation. | [src/officecli/Handlers/Word/WordHandler.Navigation.cs:38-45]() |
| **NavCacheClearGuard** | Word | A scope that clears run/row/cell navigation child-index caches on exit, used when a mutation might rewrite a container's child set. | [src/officecli/Handlers/Word/WordHandler.Navigation.cs:57-62]() |
| **NavCacheSafeSetKeys** | Word | A `HashSet` of property keys whose `Set` operation only modifies properties and does not add or remove structural elements. | [src/officecli/Handlers/Word/WordHandler.Set.cs:29-46]() |
| **Compound Line Value** | PowerPoint | A shorthand string format for line properties (color, width, dash style), e.g., "FF0000:1.5:dash". | [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs:41-50]() |
| **DrawingRunPropertyAttrs** | PowerPoint | A `HashSet` of attribute names for `CT_TextCharacterProperties` in DrawingML. | [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs:58-64]() |
| **ResidentServer** | Core | Long-lived IPC background server keeping documents in memory. | [src/officecli/ResidentServer.cs:14-76]() |

Sources:
[src/officecli/Handlers/Word/WordHandler.Navigation.cs](), [src/officecli/Handlers/Excel/ExcelHandler.Set.cs](), [src/officecli/Handlers/Word/WordHandler.Set.cs](), [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs](), [src/officecli/ResidentServer.cs]()