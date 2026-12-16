# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to GhidraMCP, explaining its purpose as a Model Context Protocol (MCP) server that exposes Ghidra reverse-engineering capabilities to Large Language Models (LLMs) and AI agents. It summarizes the core operating modes, repository layout, and links to detailed child pages for setup and configuration.

For installation prerequisites and setup, see [Installation and Setup](#1.1). For Ghidra plugin installation, see [Plugin Installation in Ghidra](#1.2). For MCP client configuration, see [MCP Client Configuration](#1.3).

**Sources:** [README.md:11-12]()

## What is GhidraMCP

GhidraMCP is an MCP server implementation that enables LLMs and AI agents to autonomously perform reverse engineering tasks within Ghidra `[README.md:11-12]()`. The system bridges MCP-compatible clients with Ghidra's deep analysis engine, exposing core functionalities like decompilation, disassembly, symbol renaming, and cross-reference analysis `[README.md:17-23]`.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["LLM / AI Agent"]
        Client["MCP Client<br/>(Claude, Cline, VS Code)"]
    end

    subgraph ProtocolSpace["Transport Layer"]
        Transport["stdio / streamable-http"]
    end

    subgraph CodeEntitySpace["GhidraMCP Backend"]
        PythonServer["src/ghidra_mcp/server.py<br/>FastMCP Server"]
        JavaPlugin["extension/src/main/java/ghidra/ghidramcp/GhidraMCPPlugin.java<br/>BackendHttpServer"]
        GhidraCore["Ghidra 12.1.4 API<br/>DecompInterface / SymbolTable"]
    end

    Client -->|"MCP Requests"| Transport
    Transport -->|"JSON-RPC / HTTP"| PythonServer
    PythonServer -->|"HTTP / PyGhidra"| JavaPlugin
    JavaPlugin -->|"Java API Calls"| GhidraCore
```

**Diagram: GhidraMCP System Architecture Bridge**

**Sources:** [README.md:11-23](), [README.md:53-78]()

## Operating Modes

GhidraMCP supports two primary operating modes to fit different reverse engineering workflows:

1. **GUI Plugin Mode (HTTP)**: The Java plugin (`GhidraMCPPlugin.java`) runs inside a live interactive Ghidra GUI instance, exposing an embedded HTTP server (`BackendHttpServer.java`) on port 8080. The Python MCP server (`src/ghidra_mcp/server.py`) talks to this HTTP server to query and mutate the active program `[README.md:33-40]`, `[README.md:53-69]`.
2. **Headless Mode (PyGhidra)**: GhidraMCP can import, analyze, and manipulate binaries entirely headlessly using `PyGhidra` (`headless.py`), without requiring a running Ghidra GUI. This mode boots Ghidra in-process via Python 3.10–3.13 and loads the extension JAR `[README.md:107-115]`.

**Sources:** [README.md:33-40](), [README.md:107-115]()

## Repository Layout

The codebase is organized into three primary directories:

| Directory | Role & Contents |
|-----------|-----------------|
| `extension/` | Java source code for the Ghidra plugin, Gradle build scripts (`build.gradle`), and HTTP server components `[README.md:116-121]()`. |
| `src/ghidra_mcp/` | Python package implementing the FastMCP server (`server.py`), CLI (`__main__.py`), backend client (`client.py`), and headless runner (`headless.py`). |
| `tests/` | Pytest suite containing unit tests, integration tests, and sample binary fixtures. |

**Sources:** [README.md:116-128]()

## Child Pages

For comprehensive details on specific topics, refer to the following child pages:
- [Installation and Setup](#1.1) — Guide users through installing the Ghidra extension and the `ghidra-mcp` Python package (`uvx`/`pip`), system prerequisites (Ghidra 12.1.4, Java 21, Python 3.10–3.13), and verification steps.
- [Plugin Installation in Ghidra](#1.2) — Step-by-step instructions for installing and enabling the GhidraMCP extension in Ghidra (`File` > `Install Extensions`, `Configure` > `Developer`) and configuring the HTTP server port.
- [MCP Client Configuration](#1.3) — Configure MCP clients (VS Code, Claude Code/Desktop, Cline, 5ire) for `stdio` and `streamable-http` transports.

**Sources:** [README.md:24-115]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [README.md](README.md)
- [extension/extension.properties](extension/extension.properties)

</details>



## Purpose and Scope

This page provides comprehensive instructions for installing and configuring the GhidraMCP system components. It covers the setup of required prerequisites (Ghidra 12.1.4, Java 21, and Python 3.10–3.13), installing the Ghidra extension plugin (`GhidraMCPPlugin`), setting up the `ghidra-mcp` Python package via `uvx` or `pip`, configuring various MCP clients (such as VS Code and Claude Code) for both `stdio` and `streamable-http` transports, executing headless analysis using PyGhidra, and compiling the extension from source.

```mermaid
flowchart TB
    subgraph "SystemSetupWorkflow"
        direction TB
        A["VerifyPrerequisites\nGhidra12.1.4 / Python3.10-3.13 / Java21"] --> B["InstallGhidraExtension\nFile > Install Extensions"]
        B --> C["ConfigurePluginOptions\nEdit > Tool Options > GhidraMCP HTTP Server"]
        C --> D["InstallPythonPackage\nuvx or pip install"]
        D --> E["ConfigureMCPClient\nstdio or streamable-http"]
    end
```
Sources: [README.md:26-40](), [README.md:53-77]()

---

## Prerequisites

Before setting up GhidraMCP, ensure your environment meets the core dependency requirements:

| Requirement | Version / Specification | Purpose |
|-------------|-------------------------|---------|
| **Ghidra** | Version 12.1.4 | Target reverse engineering environment and API provider [README.md:27]() |
| **Python** | Version 3.10–3.13 (Python 3.13 recommended via [.python-version:1]()) | Executes the `ghidra-mcp` server package [README.md:28](), [README.md:108]() |
| **Java** | Version 21 | Required by Gradle to compile the Ghidra extension from source [README.md:118]() |
| **Package Manager** | `uv` / `uvx` or `pip` | Installs and runs the Python MCP server package [README.md:28]() |

Sources: [README.md:26-29](), [.python-version:1]()

---

## Installing and Configuring the Ghidra Plugin

The Ghidra extension exposes an HTTP backend server (`BackendHttpServer`) inside the running Ghidra GUI instance, allowing the Python MCP server to query core analysis services (`GhidraAnalysisService`).

### Step-by-Step Extension Installation

1. Download the release archive (e.g., `ghidra_12.1.4_PUBLIC_<date>_GhidraMCP.zip`) from the [GitHub Releases page](https://github.com/LaurieWired/GhidraMCP/releases) [README.md:31-36]().
2. Launch Ghidra [README.md:33]().
3. Navigate to `File` → `Install Extensions` [README.md:34]().
4. Click the `+` button and select the downloaded ZIP file [README.md:35-36]().
5. Restart Ghidra to complete the installation [README.md:37]().
6. Open `File` → `Configure` → `Developer` and ensure `GhidraMCPPlugin` is checked and enabled [README.md:38]().
7. *(Optional)* Configure the HTTP server port via `Edit` → `Tool Options` → `GhidraMCP HTTP Server` (defaults to port `8080`) [README.md:39](), [README.md:69]().

```mermaid
flowchart LR
    subgraph "GhidraEnvironmentSpace"
        direction TB
        A["GhidraApp"] --> B["GhidraMCPPlugin.java"]
        B --> C["BackendHttpServer"]
        C --> D["GhidraAnalysisService"]
    end
```
Sources: [README.md:31-40](), [extension/extension.properties:1-5]()

Sources: [README.md:31-40](), [extension/extension.properties:1-5]()

---

## Installing the `ghidra-mcp` Python Package

The Python package `ghidra-mcp` can be executed directly without manual local cloning using Astral's `uvx`, or installed via `pip`.

### Using `uvx` (Recommended)
`uvx` fetches and executes the package directly from GitHub in an isolated environment:
```bash
uvx --from git+https://github.com/LaurieWired/GhidraMCP ghidra-mcp --ghidra-server http://127.0.0.1:8080/
```
Sources: [README.md:53-67]()

### Using `pip`
Alternatively, install the package manually into your active Python environment:
```bash
pip install git+https://github.com/LaurieWired/GhidraMCP
```
Once installed, invoke the command-line entry point:
```bash
ghidra-mcp --ghidra-server http://127.0.0.1:8080/
```
Sources: [README.md:28]()

---

## Configuring MCP Clients

MCP clients communicate with `ghidra-mcp` using either standard I/O (`stdio`) or streamable HTTP transports (`streamable-http`).

```mermaid
flowchart TB
    subgraph "ClientTransportSpace"
        direction TB
        C1["VSCodeOrClaudeConfig"] -->|StdioTransport| P1["ghidra-mcp stdio"]
        C2["RemoteClient"] -->|StreamableHttpTransport| P2["ghidra-mcp --transport streamable-http"]
    end
```
Sources: [README.md:50-77](), [README.md:83-98]()

### VS Code Configuration
Add the server configuration to your workspace file at `.vscode/mcp.json` or through the Command Palette (`MCP: Add Server`) [README.md:79-80]():
```json
{
  "servers": {
    "ghidra": {
      "type": "stdio",
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/LaurieWired/GhidraMCP",
        "ghidra-mcp",
        "--ghidra-server",
        "http://127.0.0.1:8080/"
      ]
    }
  }
}
```
Sources: [README.md:82-98]()

### Claude Code Configuration
Run the following command in your terminal to register the MCP server with Claude Code [README.md:100-105]():
```bash
claude mcp add ghidra -- uvx --from git+https://github.com/LaurieWired/GhidraMCP ghidra-mcp --ghidra-server http://127.0.0.1:8080/
```
Sources: [README.md:100-105]()

### Streamable HTTP Transport Setup
For clients that connect via a network URL rather than spawning a subprocess, launch the MCP server explicitly with streamable HTTP enabled [README.md:71-77]`:
```bash
uvx --from git+https://github.com/LaurieWired/GhidraMCP ghidra-mcp --transport streamable-http --mcp-host 127.0.0.1 --mcp-port 8081 --ghidra-server http://127.0.0.1:8080/
```
Then configure your MCP client to connect to `http://127.0.0.1:8081/mcp` [README.md:77]().

Sources: [README.md:50-77](), [README.md:79-105]()

---

## Headless Mode (PyGhidra)

`ghidra-mcp` supports operating in headless mode using [PyGhidra](https://pypi.org/project/pyghidra/), eliminating the need for a running Ghidra GUI [README.md:107-108]().

### Requirements for Headless Execution
* Python 3.10–3.13 [README.md:108]()
* The `GHIDRA_INSTALL_DIR` environment variable set to your Ghidra 12.1.4 installation directory [README.md:108]()
* The GhidraMCP extension built or available (or provided via `--extension-jar /path/to/GhidraMCP.jar`) [README.md:108]()

### Running Headless MCP Server
```bash
uvx --python 3.13 --from "ghidra-mcp[headless] @ git+https://github.com/LaurieWired/GhidraMCP" ghidra-mcp --headless --binary /path/to/target
```
* Use `--project DIR` to persist the Ghidra project and save modifications between runs [README.md:114]().
* On macOS, build Ghidra's native decompiler components once by running `$GHIDRA_INSTALL_DIR/support/gradle/gradlew buildNatives` [README.md:114]().

Sources: [README.md:107-114]()

---

## Building from Source

To compile the Java Ghidra extension plugin from the source repository:

1. Set the `GHIDRA_INSTALL_DIR` environment variable to point to your local Ghidra 12.1.4 installation path [README.md:116-117]().
2. Execute the Gradle build task using Java 21 [README.md:118]():
   ```bash
   cd extension && $GHIDRA_INSTALL_DIR/support/gradle/gradlew buildExtension
   ```
3. Locate the generated distribution ZIP bundle and artifacts under `extension/dist/`, which include [README.md:121-127]():
   * `lib/GhidraMCP.jar` [README.md:124]()
   * `extension.properties` [README.md:125]()
   * `Module.manifest` [README.md:126]()

Sources: [README.md:116-128](), [extension/extension.properties:1-5]()

---

# Page: Plugin Installation in Ghidra

# Plugin Installation in Ghidra

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/enable_plugin.png](images/enable_plugin.png)
- [images/new_plugins_found.png](images/new_plugins_found.png)

</details>



This page provides step-by-step instructions for installing and enabling the GhidraMCP extension within Ghidra. The extension embeds an HTTP server (`BackendHttpServer`) via `GhidraMCPPlugin`, exposing Ghidra's reverse-engineering capabilities through a REST API to the Python MCP server (`ghidra-mcp`).

For client configuration details, see [MCP Client Configuration](#1.3). For building the plugin from source, see [Build System and CI](#5.1).

## Prerequisites

Before installing the GhidraMCP extension, verify that your environment meets the required software and runtime versions:

| Requirement | Version / Details | Purpose |
|------------|-------------------|---------|
| Ghidra | Version 12.1.4 | The plugin is compiled and bound against the Ghidra 12.1.4 API |
| Java Runtime | JDK 21 | Required runtime environment for Ghidra 12.1.4 and the plugin |
| Operating System | Windows, macOS, or Linux | Platform supported by Ghidra and Java 21 |

**Sources:** [README.md:26-30](), [README.md:116-121]()

---

## Extension Package Structure

The GhidraMCP release artifact is distributed as a ZIP package conforming to Ghidra's extension specification. 

```mermaid
graph TB
    ReleaseZip["GhidraMCP Release ZIP<br/>(ghidra_12.1.4_PUBLIC_*.zip)"]
    
    subgraph "Extension Archive Layout"
        LibDir["lib/"]
        PluginJar["lib/GhidraMCP.jar"]
        ExtProps["extension.properties"]
        ModManifest["Module.manifest"]
    end
    
    subgraph "Code Entity Space"
        PluginClass["GhidraMCPPlugin.class"]
        ServerClass["BackendHttpServer.class"]
        ServiceClass["GhidraAnalysisService.class"]
    end
    
    ReleaseZip --> LibDir
    ReleaseZip --> ExtProps
    ReleaseZip --> ModManifest
    
    LibDir --> PluginJar
    PluginJar --> PluginClass
    PluginJar --> ServerClass
    PluginJar --> ServiceClass
    
    ExtProps -.->|"Metadata validation"| PluginJar
    ModManifest -.->|"Module declaration"| PluginJar
```

*Diagram: Bridging the release archive layout to internal Java classes like `GhidraMCPPlugin`, `BackendHttpServer`, and `GhidraAnalysisService`.*

**Package Components:**
- **`lib/GhidraMCP.jar`**: The core compiled Java archive containing plugin entry points, HTTP handlers, and transaction executors.
- **`extension.properties`**: Metadata file defining extension name, version compatibility, and author details.
- **`Module.manifest`**: Declares the package as a valid Ghidra module extension.

**Sources:** [README.md:31-36](), [README.md:116-125]()

---

## Installation Procedure

### Step 1: Obtain the Extension Archive
Download the appropriate release ZIP (e.g., `ghidra_12.1.4_PUBLIC_<date>_GhidraMCP.zip`) from the [GhidraMCP Releases page](https://github.com/LaurieWired/GhidraMCP/releases). Keep the ZIP file intact; do not manually unpack it.

**Sources:** [README.md:31-36]()

### Step 2: Use the Ghidra Extension Manager

```mermaid
sequenceDiagram
    participant User
    participant GhidraGUI as "Ghidra UI"
    participant ExtMgr as "ExtensionManager"
    participant FS as "File System"
    
    User->>GhidraGUI: "Launch Ghidra"
    activate GhidraGUI
    User->>GhidraGUI: "Select File -> Install Extensions"
    GhidraGUI->>ExtMgr: "Open Extension Dialog"
    activate ExtMgr
    User->>ExtMgr: "Click '+' button"
    ExtMgr->>FS: "Prompt file selection"
    User->>FS: "Select ghidra_12.1.4_*_GhidraMCP.zip"
    FS-->>ExtMgr: "Return archive path"
    ExtMgr->>ExtMgr: "Validate extension.properties"
    ExtMgr->>FS: "Extract contents to ~/.ghidra/..."
    ExtMgr-->>GhidraGUI: "Installation successful"
    deactivate ExtMgr
    deactivate GhidraGUI
```

1. Launch Ghidra.
2. Navigate to **`File`** → **`Install Extensions`**.
3. Click the **`+`** button in the top right corner of the Extension Manager dialog.
4. Select the downloaded `ghidra_12.1.4_PUBLIC_<date>_GhidraMCP.zip` file.
5. Click **`OK`** to confirm installation. Ghidra will unpack the extension into your user extension directory.
6. Restart Ghidra to ensure classes are loaded into the JVM classpath.

**Sources:** [README.md:33-37]()

---

## Enabling the Plugin and Configuring Tool Options

```mermaid
graph TB
    subgraph "Natural Language Space"
        UIConfig["File -> Configure -> Developer"]
        UIOptions["Edit -> Tool Options -> GhidraMCP HTTP Server"]
    end
    
    subgraph "Code Entity Space"
        PluginReg["GhidraMCPPlugin registration"]
        ServerInit["BackendHttpServer bind port"]
    end
    
    UIConfig -->|"Enables"| PluginReg
    UIOptions -->|"Configures"| ServerInit
```

*Diagram: Mapping UI configuration pathways to underlying extension components.*

### Enabling the Plugin
Newly installed extensions are disabled by default. To activate the plugin:
1. Open Ghidra and open a project/tool.
2. Navigate to **`File`** → **`Configure`**.
3. Select the **Developer** category in the configuration sidebar.
4. Locate **`GhidraMCPPlugin`** and check its selection box.
5. Click **`OK`**. This triggers the plugin initialization lifecycle, starting the embedded HTTP server.

### Configuring the HTTP Server Port
By default, the embedded server listens on port `8080`. To modify this port:
1. Navigate to **`Edit`** → **`Tool Options`**.
2. Expand the options tree and select **`GhidraMCP HTTP Server`**.
3. Adjust the port property as needed.
4. Restart Ghidra or reload the tool options for the change to take effect. Ensure your Python MCP client configuration matches this port via `--ghidra-server`.

**Sources:** [README.md:38-40]()

---

## Post-Installation Verification

Verify that the extension is fully operational by performing the following checks:
1. **Console Logs**: Inspect the Ghidra application log/console for successful server startup messages indicating the HTTP server is bound to the configured port.
2. **Endpoint Test**: With a binary loaded in Ghidra, query the server via `curl` to ensure JSON responses are returned correctly:
   ```bash
   curl http://127.0.0.1:8080/list_functions
   ```

**Sources:** [README.md:39-40]()

---

# Page: MCP Client Configuration

# MCP Client Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/ghidra_mcp/cli.py](src/ghidra_mcp/cli.py)

</details>



This page details the configuration procedures for connecting Model Context Protocol (MCP) clients—such as VS Code, Claude Code, Claude Desktop, Cline, and 5ire—to the `ghidra-mcp` server. It covers both `stdio` and `streamable-http` transports, command-line arguments, environment parameters, and integration flows.

Sources: `README.md:48-115`, `src/ghidra_mcp/cli.py:26-108`

## Overview of Transports and Execution Patterns

`ghidra-mcp` supports two primary communication transports for MCP clients:
1. **`stdio` Transport**: The client spawns `ghidra-mcp` as a subprocess, communicating bidirectionally over standard input/output streams. This is the default and preferred mechanism for local clients like VS Code and Claude Desktop.
2. **`streamable-http` Transport** (superseding legacy `sse` transport): The user runs `ghidra-mcp` as a standalone HTTP server (`src/ghidra_mcp/cli.py:34-46`), and the client connects via remote HTTP streams.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ClientUser["LLMClientUser"]
    end
    subgraph "CodeEntitySpace"
        CLIEntryPoint["ghidra_mcp.cli.main()"]
        ServerFactory["ghidra_mcp.server.create_server()"]
        BackendClient["ghidra_mcp.backend.GhidraBackend"]
        JavaServer["BackendHttpServer.java"]
    end
    ClientUser -->|"spawns subprocess"| CLIEntryPoint
    CLIEntryPoint -->|"invokes"| ServerFactory
    ServerFactory -->|"delegates queries"| BackendClient
    BackendClient -->|"HTTP requests"| JavaServer
```
*Figure 1.1: Bridging client invocation to `ghidra_mcp.cli` and `BackendHttpServer`.*

Sources: `README.md:48-78`, `src/ghidra_mcp/cli.py:34-46`

## VS Code Configuration

VS Code integrates with MCP servers via workspace configuration files (`.vscode/mcp.json`) or through the Command Palette (`MCP: Add Server`) [README.md:79-80].

### Workspace Configuration (`.vscode/mcp.json`)

To configure `ghidra-mcp` in VS Code using the `stdio` transport, add the following entry to your workspace configuration [README.md:82-97]:

```json
{
  "servers": {
    "ghidra": {
      "type": "stdio",
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/LaurieWired/GhidraMCP",
        "ghidra-mcp",
        "--ghidra-server",
        "http://127.0.0.1:8080/"
      ]
    }
  }
}
```

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        VSCodeUser["VSCodeDeveloper"]
    end
    subgraph "CodeEntitySpace"
        VSCJson[".vscode/mcp.json"]
        UvxRunner["uvx --from git+https://... ghidra-mcp"]
        CliMain["ghidra_mcp.cli.main()"]
        Backend["ghidra_mcp.backend.GhidraBackend"]
    end
    VSCodeUser -->|"edits"| VSCJson
    VSCJson -->|"spawns"| UvxRunner
    UvxRunner -->|"executes"| CliMain
    CliMain -->|"probes health"| Backend
```
*Figure 1.2: VS Code initialization flow mapping configuration to `ghidra_mcp.cli.main`.*

Sources: `README.md:79-98`, `src/ghidra_mcp/cli.py:111-128`

## Claude Code & Claude Desktop Configuration

### Claude Code

Claude Code registers the MCP server via the command-line interface [README.md:100-105]:

```bash
claude mcp add ghidra -- uvx --from git+https://github.com/LaurieWired/GhidraMCP ghidra-mcp --ghidra-server http://127.0.0.1:8080/
```

### Claude Desktop

Claude Desktop uses a JSON configuration file located under platform-specific application support directories (e.g., `~/Library/Application Support/Claude/claude_desktop_config.json` on macOS) [README.md:53-67]:

```json
{
  "mcpServers": {
    "ghidra": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/LaurieWired/GhidraMCP",
        "ghidra-mcp",
        "--ghidra-server",
        "http://127.0.0.1:8080/"
      ]
    }
  }
}
```

Sources: `README.md:48-106`

## Cline and 5ire Configuration (Streamable HTTP & Stdio)

For clients that connect to a URL endpoint rather than launching a local subprocess (such as Cline configured for remote servers), you must start the `ghidra-mcp` server manually with `streamable-http` transport [README.md:71-77]:

```bash
uvx --from git+https://github.com/LaurieWired/GhidraMCP ghidra-mcp --transport streamable-http --mcp-host 127.0.0.1 --mcp-port 8081 --ghidra-server http://127.0.0.1:8080/
```

Then, configure your client to connect to `http://127.0.0.1:8081/mcp` [README.md:77].

Sources: `README.md:71-78`, `src/ghidra_mcp/cli.py:34-46`

## CLI Parameters and Configuration Options

The `ghidra-mcp` command-line utility (`src/ghidra_mcp/cli.py`) accepts several flags to customize its runtime behavior, transports, timeouts, and headless PyGhidra parameters [src/ghidra_mcp/cli.py:26-108]:

| Argument | Type / Choices | Default | Description |
|----------|---------------|---------|-------------|
| `--ghidra-server` | URL | `http://127.0.0.1:8080/` | GhidraMCP Java backend HTTP server URL [src/ghidra_mcp/cli.py:29-32] |
| `--transport` | `stdio`, `streamable-http`, `sse` | `stdio` | MCP transport mechanism (`sse` is deprecated) [src/ghidra_mcp/cli.py:34-38] |
| `--mcp-host` | Host string | `127.0.0.1` | Bind host for HTTP transports [src/ghidra_mcp/cli.py:40-43] |
| `--mcp-port` | Integer | `8081` | Bind port for HTTP transports [src/ghidra_mcp/cli.py:44-46] |
| `--connect-timeout` | Float | `2.0` (default) | Backend connection timeout in seconds [src/ghidra_mcp/cli.py:48-52] |
| `--timeout` | Float | `30.0` (default) | Backend read timeout in seconds [src/ghidra_mcp/cli.py:54-58] |
| `--headless` | Flag | `False` | Run Ghidra in-process via PyGhidra instead of GUI [src/ghidra_mcp/cli.py:60-63] |
| `--binary` | Path | `None` | Binary file to import and analyze in headless mode [src/ghidra_mcp/cli.py:64-64] |

Sources: `src/ghidra_mcp/cli.py:26-108`

## Verification and Troubleshooting

1. **Verify Ghidra Plugin**: Ensure `GhidraMCPPlugin` is loaded and active under **File** > **Configure** > **Developer** in Ghidra [README.md:38].
2. **Test Backend Reachability**:
   ```bash
   curl http://127.0.0.1:8080/list_functions
   ```
3. **Inspect Logs**: Since `stdio` transport utilizes standard output for MCP protocol JSON messages, all diagnostic logging from `ghidra_mcp` is directed to `sys.stderr` [src/ghidra_mcp/cli.py:117-120].

Sources: `README.md:38`, `src/ghidra_mcp/cli.py:117-120`

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java](extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java)
- [src/ghidra_mcp/backend.py](src/ghidra_mcp/backend.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the GhidraMCP architecture, detailing the overall layering from MCP clients down to the core Ghidra API. GhidraMCP enables Large Language Models (LLMs) to perform autonomous binary analysis and reverse engineering by translating MCP tool calls into backend operations [README.md:12-15](). 

As a parent page, this section summarizes the system layers and core operating paradigms. For detailed explorations of individual subsystems, refer to the child pages linked below.

Sources: [README.md:12-15]()

---

## Overall System Layering

The GhidraMCP architecture spans multiple distinct execution boundaries, mapping natural language agent interactions into precise code entity invocations across a Python-to-Java bridge.

### Diagram: System Architecture Layers
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        LLM["LLM Agent Client"]
    end
    
    subgraph MCPClientLayer["MCP Client Layer"]
        Client["MCP Protocol Client"]
    end
    
    subgraph PythonServerLayer["Python Server Layer (src/ghidra_mcp/)"]
        FastMCP["server.py / FastMCP"]
        BackendClient["backend.py:GhidraBackend"]
    end
    
    subgraph JavaBackendLayer["Java Backend Layer (extension/)"]
        HTTPServer["BackendHttpServer.java"]
        AnalysisService["GhidraAnalysisService.java"]
    end
    
    subgraph GhidraAPISpace["Ghidra API Space"]
        GhidraCore["Ghidra SRE Core APIs"]
    end
    
    LLM -->|"Natural Language Prompt"| Client
    Client -->|"MCP Protocol Request"| FastMCP
    FastMCP -->|"Python Tool Handler"| BackendClient
    BackendClient -->|"Loopback HTTP POST/GET"| HTTPServer
    HTTPServer --> AnalysisService
    AnalysisService --> GhidraCore
```
Sources: [README.md:12-67](), [src/ghidra_mcp/backend.py:27-55](), [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:32-57]()

---

## 2.1. Component Interaction

A request originates from an LLM prompt, flows through the MCP protocol into Python tool handlers (`server.py`), and is dispatched via an HTTP client (`backend.py`) using structured JSON envelopes (`BackendHttpServer.java`). The Java backend processes requests against the active program via `GhidraAnalysisService` and returns serialized results or standard error codes.

For detailed end-to-end tracing of tool calls, protocol envelopes, and error propagation, see [Component Interaction](#2.1).

Sources: [src/ghidra_mcp/backend.py:54-95](), [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:88-124]()

---

## 2.2. GUI Mode vs Headless Mode

GhidraMCP supports dual operating modes. In **GUI Mode**, the Java plugin (`GhidraPlugin`) attaches to an active Ghidra user session via `GuiProgramProvider`, exposing live project state and UI context. In **Headless Mode**, `ghidra-mcp` boots Ghidra in-process using `PyGhidra` and loads the extension JAR without requiring a graphical interface.

### Diagram: Tool Execution Dataflow (Natural Language to Code Entities)
```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
        Prompt["User Prompt: 'Decompile main'"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        Tool["server.py:@mcp.tool()"]
        Client["backend.py:GhidraBackend"]
        Route["BackendHttpServer.java:registerRoutes()"]
        Service["GhidraAnalysisService.java:decompileByName()"]
    end
    
    Prompt --> Tool
    Tool --> Client
    Client --> Route
    Route --> Service
```
Sources: [README.md:107-114](), [src/ghidra_mcp/backend.py:27-55](), [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:88-124]()

For a deeper comparison of program provider abstractions, capabilities negotiation (`/health`, `gui_context`), and execution trade-offs, see [GUI Mode vs Headless Mode](#2.2).

Sources: [README.md:107-114](), [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:138-157]()

---

## 2.3. Integration with LLMs

LLM agents interface with GhidraMCP through standardized tool definitions and prompt conventions. The Python MCP server supports multiple transport mechanisms (`stdio`, `streamable-http`, and legacy `sse`) to accommodate various client environments like VS Code, Claude Code, and Claude Desktop. Pagination and structured outputs ensure LLMs can handle large binary codebases efficiently.

For complete details on transport configurations, prompting strategies, and pagination workflows, see [Integration with LLMs](#2.3).

Sources: [README.md:48-78]()

---

# Page: Component Interaction

# Component Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extension/src/main/java/com/lauriewired/ghidramcp/http/Json.java](extension/src/main/java/com/lauriewired/ghidramcp/http/Json.java)
- [extension/src/main/java/com/lauriewired/ghidramcp/http/Request.java](extension/src/main/java/com/lauriewired/ghidramcp/http/Request.java)
- [src/ghidra_mcp/backend.py](src/ghidra_mcp/backend.py)
- [src/ghidra_mcp/server.py](src/ghidra_mcp/server.py)

</details>



## Purpose and Scope

This page traces a tool call end-to-end across the GhidraMCP architecture: starting from an MCP protocol request received by the Python MCP server (`src/ghidra_mcp/server.py`), routed through the HTTP backend client (`src/ghidra_mcp/backend.py`), parsed via HTTP request utilities (`extension/src/main/java/com/lauriewired/ghidramcp/http/Request.java`), formatted with the JSON response envelope (`extension/src/main/java/com/lauriewired/ghidramcp/http/Json.java`), executed against the Ghidra API, and finally propagated back as a response or error.

Sources: [src/ghidra_mcp/server.py:1-51](), [src/ghidra_mcp/backend.py:1-95](), [extension/src/main/java/com/lauriewired/ghidramcp/http/Json.java:1-41](), [extension/src/main/java/com/lauriewired/ghidramcp/http/Request.java:1-90]()

## End-to-End Architecture and Code Mapping

The following diagram bridges the natural language concepts of the tool execution flow to the exact code entities responsible for each phase in the Python and Java layers.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["MCP Protocol Request"] --> B["Python Tool Handler"]
        B --> C["HTTP Request to Backend"]
        C --> D["JSON Envelope & Request Parsing"]
        D --> E["Ghidra API Execution"]
        E --> F["Response / Error Propagation"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CP["FastMCP / server.py:create_server()"] --> BP["GhidraBackend.request() / backend.py"]
        BP --> HS["BackendHttpServer / Request.parse()"]
        HS --> JS["Json.success() / Json.error()"]
        JS --> GS["GhidraAnalysisService / Ghidra APIs"]
        GS --> CP
    end

    A -.-> CP
    B -.-> CP
    C -.-> BP
    D -.-> HS
    E -.-> GS
    F -.-> CP
```

Sources: [src/ghidra_mcp/server.py:26-51](), [src/ghidra_mcp/backend.py:54-95](), [extension/src/main/java/com/lauriewired/ghidramcp/http/Request.java:23-31](), [extension/src/main/java/com/lauriewired/ghidramcp/http/Json.java:25-40]()

## MCP Protocol Request and Python Tool Handler

When an LLM client invokes an MCP tool (for example, `get_program_info` or `list_functions`), the request is received by the Python MCP server created via `create_server()` in `src/ghidra_mcp/server.py` [src/ghidra_mcp/server.py:26-37]().

The server uses `FastMCP` to register tools. Each tool wraps a call to the backend client via helper functions `get()` and `post()`, which delegate to `GhidraBackend.request()` [src/ghidra_mcp/server.py:40-51](). If a `BackendError` is raised by the backend client, it is caught and translated into an MCP `ToolError` [src/ghidra_mcp/server.py:41-44]().

```mermaid
graph LR
    Client["MCPClient"] --> FastMCP["FastMCP('ghidra-mcp')<br/>server.py:37"]
    FastMCP --> ToolFunc["@mcp.tool()<br/>server.py:54"]
    ToolFunc --> CallHelper["call() / get()<br/>server.py:40-47"]
    CallHelper --> BackendReq["GhidraBackend.request()<br/>backend.py:54"]
```

Sources: [src/ghidra_mcp/server.py:26-51]()

## HTTP Request and Backend Client

The Python backend client (`src/ghidra_mcp/backend.py`) manages communication with the Java backend over HTTP using `requests.Session` [src/ghidra_mcp/backend.py:36-38](). The `GhidraBackend` class provides `.get()` and `.post()` methods that construct URLs and dispatch requests [src/ghidra_mcp/backend.py:48-52]().

```mermaid
graph TB
    subgraph PythonBackend["GhidraBackend Class"]
        Req["GhidraBackend.request()<br/>backend.py:54"]
        Sess["requests.Session<br/>backend.py:36"]
        ErrHandling["Exception Handling<br/>backend.py:58-94"]
    end

    Req --> Sess
    Sess -->|HTTP GET/POST| JavaServer["Java Backend HttpServer"]
    JavaServer -->|JSON Response| ErrHandling
    ErrHandling -->|Valid Data| ReturnData["Return body.get('data')<br/>backend.py:94"]
    ErrHandling -->|Error Envelope| RaiseErr["Raise BackendError<br/>backend.py:87-93"]
```

The `GhidraBackend.request()` method handles network errors (`requests.ConnectionError`, `requests.Timeout`), parses JSON responses, and validates the response envelope [src/ghidra_mcp/backend.py:58-94](). If the JSON payload contains `"success": false`, it extracts the error code and message, raising a `BackendError` [src/ghidra_mcp/backend.py:87-93](). For headless operation, `DeferredBackend` subclasses `GhidraBackend` to wait until the Ghidra instance and analysis are fully initialized [src/ghidra_mcp/backend.py:108-136]().

Sources: [src/ghidra_mcp/backend.py:27-136]()

## JSON Envelope and Request Parsing

On the Java backend, incoming HTTP exchanges are parsed using `Request.parse()` (`extension/src/main/java/com/lauriewired/ghidramcp/http/Request.java`), which merges query parameters and form-encoded request bodies into a unified parameter map [src/ghidra_mcp/http/Request.java:13-31]().

```mermaid
graph TB
    Exchange["HttpExchange"] --> Parse["Request.parse(exchange)<br/>Request.java:23"]
    Parse --> Query["getRawQuery()<br/>Request.java:25"]
    Parse --> Body["getRequestBody()<br/>Request.java:26"]
    Query --> Decode["decodeInto()<br/>Request.java:33"]
    Body --> Decode
    Decode --> ParamMap["Request params map<br/>Request.java:17"]
```

Parameter extraction methods (`required()`, `optional()`, `intParam()`, `offset()`, `limit()`) validate inputs and throw `McpException` when parameters are missing or malformed [src/ghidra_mcp/http/Request.java:49-90]().

Responses are serialized using `Json` (`extension/src/main/java/com/lauriewired/ghidramcp/http/Json.java`), which formats payloads into a standard JSON envelope [src/ghidra_mcp/http/Json.java:10-40](). Successful executions wrap data with `Json.success(data)` (`{"success": true, "data": ...}`) [src/ghidra_mcp/http/Json.java:25-30](), while errors wrap messages using `Json.error(code, message)` (`{"success": false, "error": {"code": ..., "message": ...}}`) [src/ghidra_mcp/http/Json.java:32-40]().

Sources: [extension/src/main/java/com/lauriewired/ghidramcp/http/Request.java:1-90](), [extension/src/main/java/com/lauriewired/ghidramcp/http/Json.java:1-41]()

## Ghidra API Execution and Response Propagation

The following diagram details the code entity interactions during Ghidra API execution and error propagation back to the client.

```mermaid
graph TB
    subgraph ExecutionFlow["Execution & Propagation Flow"]
        H["BackendHttpServer Route Handler"] --> R["Request.parse()"]
        R --> S["GhidraAnalysisService / Plugin Logic"]
        S --> G["Ghidra Core APIs / Program / Decompiler"]
        G --> JSucc["Json.success(data)"]
        G --> JErr["McpException / Json.error()"]
        JSucc --> Resp["HTTP 200 OK + JSON Envelope"]
        JErr --> RespErr["HTTP Error / Error Envelope"]
        Resp --> PyClient["GhidraBackend.request()"]
        RespErr --> PyClient
        PyClient --> PyErr["BackendError"]
        PyErr --> ToolErr["ToolError"]
        ToolErr --> MCPClient["MCP Client"]
    end
```

Sources: [extension/src/main/java/com/lauriewired/ghidramcp/http/Json.java:25-40](), [extension/src/main/java/com/lauriewired/ghidramcp/http/Request.java:23-31](), [src/ghidra_mcp/backend.py:54-94](), [src/ghidra_mcp/server.py:40-44]()

---

# Page: GUI Mode vs Headless Mode

# GUI Mode vs Headless Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java](extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java)
- [extension/src/main/java/com/lauriewired/ghidramcp/gui/GuiProgramProvider.java](extension/src/main/java/com/lauriewired/ghidramcp/gui/GuiProgramProvider.java)
- [extension/src/main/java/com/lauriewired/ghidramcp/headless/HeadlessBackend.java](extension/src/main/java/com/lauriewired/ghidramcp/headless/HeadlessBackend.java)
- [src/ghidra_mcp/headless.py](src/ghidra_mcp/headless.py)

</details>



## Purpose and Scope
This page provides a detailed technical comparison of the two execution modes supported by GhidraMCP: attaching to a running, interactive Ghidra GUI instance via an HTTP plugin, versus instantiating a standalone headless analysis environment using PyGhidra. It covers the `ProgramProvider` abstraction layer, capabilities negotiation (`/health`, `gui_context`), threading models (Swing EDT vs headless threads), and practical trade-offs.

---

## 1. Execution Mode Architecture
GhidraMCP supports two primary workflows depending on how the reverse-engineering environment is initialized:

1. **GUI Mode**: Ghidra is run interactively by a human analyst. The user installs the `GhidraMCPPlugin`, which boots a `BackendHttpServer` inside the JVM and exposes tools via `GuiProgramProvider`. LLM clients interact with the exact program and cursor location currently open in the GUI.
2. **Headless Mode**: The Python client launches Ghidra programmatically via PyGhidra (`HeadlessPyGhidraLauncher`), loads a target binary, executes headless auto-analysis, and embeds `HeadlessBackend` [extension/src/main/java/com/lauriewired/ghidramcp/headless/HeadlessBackend.java:12-26] to host the HTTP server without a graphical interface.

### Diagram: GUI Mode Entity Mapping
```mermaid
graph TD
    User["HumanAnalyst"] -->|Interacts| GhidraGUI["Ghidra GUI & PluginTool"]
    GhidraGUI -->|Delegates to| GuiProgProv["GuiProgramProvider"]
    GuiProgProv -->|Reads/Writes EDT| EDT["Swing Event Dispatch Thread"]
    GuiProgProv -->|Accesses Service| CodeViewer["CodeViewerService & ProgramManager"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: extension/src/main/java/com/lauriewired/ghidramcp/gui/GuiProgramProvider.java:25-96*

---

## 2. ProgramProvider Abstraction and Capabilities Negotiation
The Java backend decouples tool request handlers from the execution environment through the `ProgramProvider` interface [extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:14-41]. This abstraction defines how programs are fetched, how write operations are synchronized, and what contextual capabilities are advertised.

### Capabilities and Health Probing
During client initialization or health checks (`/health`), the server reports its runtime capabilities. 
* `gui_context`: Advertised exclusively by `GuiProgramProvider` via `CAP_GUI_CONTEXT` [extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:17]. It indicates that cursor positions (`getCurrentAddress()`) and active GUI selections are accessible.
* In headless mode, capabilities are restricted, and attempting to query GUI-specific context throws an `McpException.unsupported()` error [extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:27-29].

```java
public interface ProgramProvider {
	String CAP_GUI_CONTEXT = "gui_context";

	Program getProgram();
	String mode();
	Set<String> capabilities();
	// ...
}
```
*Sources: extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:14-41*

---

## 3. GUI Mode Mechanics
In GUI mode, `GuiProgramProvider` acts as a bridge between HTTP requests and the active Ghidra `PluginTool` [extension/src/main/java/com/lauriewired/ghidramcp/gui/GuiProgramProvider.java:25-96].

### Threading and Swing Synchronization
Ghidra's UI components and program mutations require execution on the Swing Event Dispatch Thread (EDT). `GuiProgramProvider.runWrite()` intercepts write actions and safely dispatches them to the EDT using `SwingUtilities.invokeAndWait()` if called from an external HTTP worker thread:

```java
	@Override
	public <T> T runWrite(Supplier<T> action) {
		if (SwingUtilities.isEventDispatchThread()) {
			return action.get();
		}
		// Dispatches safely to EDT...
		SwingUtilities.invokeAndWait(() -> { ... });
	}
```
*Sources: extension/src/main/java/com/lauriewired/ghidramcp/gui/GuiProgramProvider.java:68-95*

---

## 4. Headless Mode Mechanics
Headless mode is managed by Python (`src/ghidra_mcp/headless.py`), which orchestrates JVM lifecycle startup, binary import, and analysis via PyGhidra [src/ghidra_mcp/headless.py:47-142].

### Diagram: Headless Mode Entity Mapping
```mermaid
graph TD
    PythonCLI["Python MCP Server"] -->|Invokes Launcher| PyGhidraLauncher["HeadlessPyGhidraLauncher"]
    PyGhidraLauncher -->|Boots JVM & Loads Jar| JPype["JPype Runtime"]
    JPype -->|Starts Server| HeadlessBackendCls["HeadlessBackend.start()"]
    HeadlessBackendCls -->|Wraps Program| HeadlessProv["HeadlessProgramProvider"]
    HeadlessProv -->|Serves Endpoints| BackendServer["BackendHttpServer"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: extension/src/main/java/com/lauriewired/ghidramcp/headless/HeadlessBackend.java:12-26, src/ghidra_mcp/headless.py:124-157*

### Stdout Protection and Session Management
Because Ghidra/JVM startup outputs extensive diagnostic logs to standard output, `protect_stdout()` redirects file descriptor `1` to `2` (stderr) to protect the MCP JSON-RPC protocol stream running over stdio [src/ghidra_mcp/headless.py:38-44]. The `HeadlessSession` class manages project persistence, analysis state, and graceful teardown [src/ghidra_mcp/headless.py:47-116].

---

## 5. Trade-Offs Summary

| Dimension | GUI Mode (`GuiProgramProvider`) | Headless Mode (`HeadlessProgramProvider`) |
| :--- | :--- | :--- |
| **Interactivity** | Fully interactive; user can view decompilation and edits live in Ghidra GUI. | Non-interactive; pure background analysis session. |
| **Contextual Awareness** | High (`gui_context` enabled; tracks current cursor/listing location) [extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:17] [extension/src/main/java/com/lauriewired/ghidramcp/gui/GuiProgramProvider.java:50-60]. | Low/None (relies on explicit addresses passed in tool calls). |
| **Concurrency & Threading** | Requires synchronization with the Swing EDT for writes [extension/src/main/java/com/lauriewired/ghidramcp/gui/GuiProgramProvider.java:68-95]. | Operates in a dedicated JVM headless context without UI thread contention. |
| **Startup Overhead** | Requires Ghidra GUI to be manually launched and configured with the plugin. | Launched automatically on demand via PyGhidra scripts or `ghidra-mcp` CLI options. |

*Sources: extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:14-41, extension/src/main/java/com/lauriewired/ghidramcp/gui/GuiProgramProvider.java:25-96, src/ghidra_mcp/headless.py:47-116*

---

# Page: Integration with LLMs

# Integration with LLMs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/ghidra_mcp/server.py](src/ghidra_mcp/server.py)

</details>



This leaf page details how LLM agents interact with GhidraMCP through the Model Context Protocol (MCP). It covers the prompt instructions provided to LLMs, the supported transport mechanisms (`stdio`, `streamable-http`, and deprecated `sse`), pagination conventions for list tools, and the translation from natural language requests to specific backend code entities.

---

## Tool Instructions and Prompting

When the `FastMCP` server initializes, it embeds system-level instructions that guide LLM agents on how to interact with the target binary, format addresses, handle pagination, and select appropriate tools. These instructions are defined in `src/ghidra_mcp/server.py`:

```python
INSTRUCTIONS = """\
Tools for reverse engineering the program open in Ghidra. Call get_program_info first to confirm
which binary you are working on. Addresses are hex strings such as "0x401000". List tools are
paginated: pass offset/limit and check has_more. Prefer the address-based tools for modifications,
since function names can be ambiguous.
"""
```

The LLM is prompted to:
1. Call `get_program_info()` first to establish binary context.
2. Format addresses as hexadecimal strings (e.g., `"0x401000"`).
3. Handle pagination parameters (`offset`, `limit`) and check `has_more` flags for list endpoints.
4. Prefer address-based tools over name-based tools when performing mutations to avoid ambiguity.

Sources: [src/ghidra_mcp/server.py:16-21]()

---

## Transport Options

GhidraMCP supports multiple transport layers to accommodate different MCP client architectures. The transport protocol is specified via command-line arguments when launching the Python server.

### Stdio Transport (`stdio`)
The default transport mechanism used when clients (such as Claude Desktop or VS Code) spawn `ghidra-mcp` as a subprocess. Communication occurs over standard input and output pipes.
- **Configuration**: Managed automatically by the MCP client via JSON configuration files [README.md:53-98]().

### Streamable HTTP Transport (`streamable-http`)
A modern transport option enabling HTTP-based communication between the MCP client and the GhidraMCP server.
- **Usage**: Launched via the CLI with `--transport streamable-http` [README.md:71-77]().

### Deprecated SSE Transport (`sse`)
An older transport mechanism utilizing Server-Sent Events over HTTP. While supported for legacy clients (like Cline), it is deprecated in favor of `streamable-http`.
- **Usage**: Launched with `--transport sse --mcp-host 127.0.0.1 --mcp-port 8081` [README.md:71-77]().

**Transport Options Overview**

| Transport | CLI Argument | Client Integration | Status |
|-----------|--------------|--------------------|--------|
| `stdio` | `--transport stdio` (default) | Subprocess pipes (Claude Desktop, VS Code, 5ire) | Active / Default |
| `streamable-http` | `--transport streamable-http` | Remote HTTP server connection | Active / Recommended |
| `sse` | `--transport sse` | Remote SSE endpoint (`/sse`) | Deprecated |

Sources: [README.md:53-78](), [src/ghidra_mcp/server.py:26-37]()

---

## Pagination Conventions

To handle large binaries efficiently without exhausting LLM context windows, all collection and listing tools in GhidraMCP implement strict pagination conventions. 

As defined in `src/ghidra_mcp/server.py`, tools like `list_functions`, `list_classes`, `list_segments`, `list_imports`, `list_exports`, and `list_strings` accept `offset` and `limit` integer parameters:

```python
@mcp.tool()
def list_functions(offset: int = 0, limit: int = 100, filter: str | None = None) -> Result:
    """List functions (name and entry address), optionally filtered by a case-insensitive
    substring of the name."""
    return get("functions", offset=offset, limit=limit, filter=filter)
```

LLM agents are instructed to inspect the returned pagination metadata (including `has_more`) and recursively issue subsequent calls incrementing the `offset` by `limit` until all records are retrieved.

Sources: [src/ghidra_mcp/server.py:16-21](), [src/ghidra_mcp/server.py:63-116]()

---

## Natural Language to Code Entity Mapping

LLMs bridge natural language user intents and binary code entities by mapping high-level requests to `@mcp.tool()` definitions inside `src/ghidra_mcp/server.py`, which subsequently forward requests to the Java backend HTTP endpoints.

Title: "Natural Language to MCP Tool Dispatch"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserQuery["User: \"Decompile the main function\""]
        LLMDecision["LLM: Select decompile_function"]
    end
    
    subgraph "MCPServerLayer"
        MCPTool["@mcp.tool()<br/>decompile_function(name)"]
        BackendClient["GhidraBackend.request()<br/>POST /decompile"]
    end
    
    subgraph "CodeEntitySpace"
        JavaEndpoint["BackendHttpServer<br/>/decompile"]
        GhidraAPI["DecompInterface.decompileFunction()"]
    end
    
    UserQuery -->|"Prompt Intent"| LLMDecision
    LLMDecision -->|"Tool Invocation"| MCPTool
    MCPTool -->|"HTTP Request"| BackendClient
    BackendClient -->|"Route"| JavaEndpoint
    JavaEndpoint -->|"API Execution"| GhidraAPI
```
Sources: [src/ghidra_mcp/server.py:16-147]()

Title: "Detailed End-to-End Tool Call Flow"
```mermaid
sequenceDiagram
    participant Agent as "LLM Agent"
    participant FastMCP as "FastMCP (server.py)"
    participant Tool as "Tool Handler (@mcp.tool)"
    participant Backend as "GhidraBackend"
    participant JavaServer as "BackendHttpServer"
    
    Agent->>FastMCP: "List functions with filter 'crypt'"
    FastMCP->>Tool: search_functions_by_name(query="crypt", offset=0, limit=100)
    Tool->>Backend: get("functions", offset=0, limit=100, filter="crypt")
    Backend->>JavaServer: GET /functions?offset=0&limit=100&filter=crypt
    JavaServer-->>Backend: JSON Page response
    Backend-->>Tool: Result dict
    Tool-->>FastMCP: Formatted tool result
    FastMCP-->>Agent: JSON response containing function list
```
Sources: [src/ghidra_mcp/server.py:37-80]()

---

# Page: GhidraMCP Java Extension

# GhidraMCP Java Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extension/Module.manifest](extension/Module.manifest)
- [extension/extension.properties](extension/extension.properties)
- [extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java](extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java)

</details>



## Purpose and Scope

This section provides an overview of the GhidraMCP Java extension located under `extension/`. The Java extension serves as the core backend bridge, translating incoming HTTP requests from the Python client into operations on Ghidra's internal analysis APIs and program database. It can be executed either as an interactive plugin within the Ghidra GUI or embedded within a headless PyGhidra workflow.

```mermaid
graph TB
    subgraph "Natural Language Space"
        PythonClient[""Python MCP Server Client""]
        InteractiveUser[""Reverse Engineer GUI""]
        HeadlessRunner[""PyGhidra Headless Runner""]
    end
    
    subgraph "Code Entity Space"
        Plugin[""GhidraMCPPlugin<br/>com.lauriewired.GhidraMCPPlugin""]
        Server[""BackendHttpServer<br/>com.lauriewired.ghidramcp.http.BackendHttpServer""]
        GuiProv[""GuiProgramProvider<br/>com.lauriewired.ghidramcp.gui.GuiProgramProvider""]
    end
    
    InteractiveUser -->|"Loads Plugin"| Plugin
    HeadlessRunner -->|"Inits PyGhidra"| Server
    Plugin -->|"Instantiates"| Server
    Plugin -->|"Configures Port"| Plugin
    Server -->|"Queries Program"| GuiProv
    PythonClient -->|"HTTP Loopback"| Server

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources:
- [extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java:16-52]()
- [extension/extension.properties:1-5]()

---

## Extension Architecture Overview

The Java extension is structured around modular components responsible for network communication, program provider abstractions, and core analysis execution. The entry point registers tool options for configuring the loopback listening port and manages the lifecycle of the HTTP server.

```mermaid
sequenceDiagram
    participant Ghidra as ""Ghidra Framework""
    participant Plugin as ""GhidraMCPPlugin<br/>com.lauriewired.GhidraMCPPlugin""
    participant Server as ""BackendHttpServer<br/>com.lauriewired.ghidramcp.http.BackendHttpServer""
    participant Provider as ""GuiProgramProvider<br/>com.lauriewired.ghidramcp.gui.GuiProgramProvider""

    Ghidra->>Plugin: ""init()""
    activate Plugin
    Plugin->>Plugin: ""options.getInt(PORT_OPTION_NAME, DEFAULT_PORT)""
    Plugin->>Provider: ""new GuiProgramProvider(tool)""
    Provider-->>Plugin: ""provider instance""
    Plugin->>Server: ""new BackendHttpServer(provider)""
    Server-->>Plugin: ""server instance""
    Plugin->>Server: ""start(port)""
    activate Server
    Server-->>Plugin: ""HTTP listener active""
    deactivate Server
    deactivate Plugin

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources:
- [extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java:39-52]()

---

## 3.1. HTTP Server and Endpoints

The HTTP server component handles incoming requests from the Python client over loopback, parsing query parameters and JSON payloads, routing requests to the appropriate analysis service methods, and serializing responses into standard envelope structures.

For details on `BackendHttpServer`, routing, request parsing, JSON serialization, success/error response envelopes, and the complete set of HTTP endpoints, see [HTTP Server and Endpoints](#3.1).

Sources:
- [extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java:44-51]()

---

## 3.2. GhidraAnalysisService and Core Model

The core analysis service encapsulates GUI-independent program inspection and modification logic, including listings, decompilation, disassembly, cross-references, memory reads, and database mutations. It manages thread safety, transactions via `WriteExecutor`, data pagination through `Page`, and structured error reporting via `McpException`.

For details on the analysis service, model records, pagination helpers, error codes, and transaction handling, see [GhidraAnalysisService and Core Model](#3.2).

Sources:
- [extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1-62]()

---

## 3.3. GUI Plugin and Headless Backend

The extension supports two main execution modes: an interactive GUI plugin (`GhidraMCPPlugin`) using `GuiProgramProvider` to track the active tool window and cursor, and a headless backend (`HeadlessBackend`) used by PyGhidra to analyze binaries without launching the full Swing interface.

For details on plugin lifecycle, tool options, Swing threading, and headless initialization, see [GUI Plugin and Headless Backend](#3.3).

Sources:
- [extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java:16-62]()
- [extension/extension.properties:1-5]()

---

# Page: HTTP Server and Endpoints

# HTTP Server and Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java](extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java)
- [extension/src/main/java/com/lauriewired/ghidramcp/http/Json.java](extension/src/main/java/com/lauriewired/ghidramcp/http/Json.java)
- [extension/src/main/java/com/lauriewired/ghidramcp/http/Request.java](extension/src/main/java/com/lauriewired/ghidramcp/http/Request.java)

</details>



## Purpose and Scope
This page documents the HTTP server infrastructure implemented in the `com.lauriewired.ghidramcp.http` package. It covers `BackendHttpServer`, request routing, parsing query and form parameters via `Request`, JSON serialization via `Json`, the standardized success/error response envelope, and the complete set of HTTP endpoints exposed to the Python client.

Sources: [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:1-158](), [extension/src/main/java/com/lauriewired/ghidramcp/http/Json.java:1-41](), [extension/src/main/java/com/lauriewired/ghidramcp/http/Request.java:1-90]()

## BackendHttpServer Architecture and Threading
`BackendHttpServer` acts as the loopback-only HTTP backend used by the Python server (`ghidra-mcp`). It binds exclusively to loopback interfaces (`127.0.0.1`, `localhost`, `[::1]`) and processes incoming requests sequentially on a dedicated single-thread executor named `GhidraMCP-HTTP`.

```mermaid
flowchart TD
    subgraph "Code Entity Space: BackendHttpServer"
        server["BackendHttpServer"]
        exec["ExecutorService<br/>(GhidraMCP-HTTP)"]
        http["HttpServer"]
        req["Request"]
        json["Json"]
    end
    
    client["Python Client<br/>(ghidra-mcp)"] -->|HTTP Request| http
    http --> exec
    exec --> server
    server -->|Parse Parameters| req
    server -->|Serialize Envelope| json
    json -->|HTTP Response| client
```

Sources: [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:32-86]()

## Request Parsing
Incoming HTTP requests combine parameters from both the URL query string and form-encoded bodies. The `Request` class decodes UTF-8 parameters and provides robust validation helpers for extracting typed arguments.

```mermaid
flowchart TD
    subgraph "Code Entity Space: Request Parsing"
        exchange["HttpExchange"]
        query["exchange.getRequestURI().getRawQuery()"]
        body["exchange.getRequestBody().readAllBytes()"]
        decode["Request.decodeInto()"]
        reqObj["Request"]
    end
    
    exchange --> query
    exchange --> body
    query --> decode
    body --> decode
    decode --> reqObj
```

Sources: [extension/src/main/java/com/lauriewired/ghidramcp/http/Request.java:23-47]()

Key methods exposed by `Request`:
- `optional(String name)`: Returns the string value or `null`.
- `required(String name)`: Throws an `McpException` if missing or empty.
- `present(String name)`: Ensures the parameter is present even if empty.
- `intParam(String name, int defaultValue)`: Parses integers with fallback and error handling.
- `offset()` and `limit(int defaultValue)`: Pagination helpers.

Sources: [extension/src/main/java/com/lauriewired/ghidramcp/http/Request.java:49-90]()

## JSON Serialization and Response Envelope
All responses from `BackendHttpServer` adhere to a strict envelope format defined in the `Json` class, utilizing Gson with lower-case with underscores field naming policy and null serialization enabled.

```mermaid
flowchart LR
    subgraph "Code Entity Space: Json Envelope"
        succ["Json.success(Object data)"]
        err["Json.error(String code, String message)"]
        gson["GsonBuilder<br/>(LOWER_CASE_WITH_UNDERSCORES)"]
    end
    
    succ --> gson
    err --> gson
```

Sources: [extension/src/main/java/com/lauriewired/ghidramcp/http/Json.java:14-41]()

## HTTP Endpoints Reference
The server registers a comprehensive suite of GET and POST endpoints mapped via `Route` records to `GhidraAnalysisService`.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Server health, version, and program info |
| `/program_info` | GET | Program metadata and summary |
| `/functions` | GET | List functions with optional filter and pagination |
| `/classes` | GET | List classes |
| `/namespaces` | GET | List namespaces |
| `/segments` | GET | List memory segments |
| `/imports` | GET | List imported symbols |
| `/exports` | GET | List exported symbols |
| `/data` | GET | List defined data |
| `/strings` | GET | List defined strings with optional filter |
| `/function` | GET | Get function by address |
| `/current_address` | GET | Get GUI current address |
| `/current_function` | GET | Get function at current address |
| `/decompile` | GET | Decompile function by name |
| `/decompile_function` | GET | Decompile function by address |
| `/disassemble_function` | GET | Disassemble function at address |
| `/xrefs_to` | GET | Get cross-references pointing to address |
| `/xrefs_from` | GET | Get cross-references originating from address |
| `/function_xrefs` | GET | Get function cross-references |
| `/function_calls` | GET | Get function call tree / references |
| `/read_memory` | GET | Read raw memory bytes |
| `/rename_function` | POST | Rename function by old name |
| `/rename_function_by_address` | POST | Rename function by address |
| `/rename_data` | POST | Rename data at address |
| `/rename_variable` | POST | Rename local variable |
| `/set_decompiler_comment` | POST | Set pre-comment in decompiler |
| `/set_disassembly_comment` | POST | Set EOL comment in disassembly |
| `/set_function_prototype` | POST | Set function signature/prototype |
| `/set_local_variable_type` | POST | Set local variable data type |

Sources: [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:88-124]()

---

# Page: GhidraAnalysisService and Core Model

# GhidraAnalysisService and Core Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java](extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java)
- [extension/src/main/java/com/lauriewired/ghidramcp/core/McpException.java](extension/src/main/java/com/lauriewired/ghidramcp/core/McpException.java)
- [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java](extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java)
- [extension/src/main/java/com/lauriewired/ghidramcp/core/Page.java](extension/src/main/java/com/lauriewired/ghidramcp/core/Page.java)
- [tests/test_headless_integration.py](tests/test_headless_integration.py)

</details>



This page details the GUI-independent analysis service (`GhidraAnalysisService`), which encapsulates all reverse-engineering, inspection, and mutation logic shared between the Ghidra GUI plugin and headless execution modes. It also documents the core data models (`Model`), pagination helpers (`Page`), structured error handling (`McpException`), and thread/transaction execution (`WriteExecutor`).

## Overview and GUI Independence

`GhidraAnalysisService` provides all analysis and annotation capabilities operating directly on an explicitly supplied Ghidra `Program` instance [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:43-47](). Because it does not rely on `PluginTool`, `ProgramManager`, or Swing UI components, it is shared identically by `GuiProgramProvider` and `HeadlessProgramProvider`.

```mermaid
graph TD
    subgraph "Clients"
        GuiPlugin["GuiProgramProvider"]
        HeadlessSession["HeadlessProgramProvider"]
    end
    
    subgraph "Core Analysis Layer"
        Service["GhidraAnalysisService"]
        Executor["WriteExecutor"]
    end
    
    subgraph "Ghidra API"
        Program["Program"]
        Decomp["DecompInterface"]
        Listing["Listing / Memory / SymbolTable"]
    end
    
    GuiPlugin --> Service
    HeadlessSession --> Service
    Service --> Executor
    Service --> Program
    Service --> Decomp
    Service --> Listing
```

**Sources**: [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:43-80]()

## Listings, Program Info, and Pagination

`GhidraAnalysisService` exposes comprehensive program metrics, symbol listings, segments, imports, exports, and functions. All list-based operations return a paginated container via `Page<T>` [extension/src/main/java/com/lauriewired/ghidramcp/core/Page.java:10]().

### Pagination Architecture (`Page` and `Page.Builder`)

To prevent overwhelming clients or memory with exhaustive database traversals, `Page.Builder` counts every matching item across a collection while materializing only the window specified by `offset` and `limit` [extension/src/main/java/com/lauriewired/ghidramcp/core/Page.java:27-50](). Limits are clamped to `MAX_LIMIT` (2,000 items) [extension/src/main/java/com/lauriewired/ghidramcp/core/Page.java:12-16]().

```mermaid
sequenceDiagram
    participant Service as "GhidraAnalysisService"
    participant Builder as "Page.Builder<T>"
    participant Program as "Program Database"
    
    Service->>Builder: "new Page.Builder<>(offset, limit)"
    Service->>Program: "Iterate functions/symbols"
    loop For each item
        Program-->>Service: "Function or Symbol"
        Service->>Builder: "builder.offer(() -> ref)"
        activate Builder
        Builder->>Builder: "Check total >= offset and items.size() < limit"
        Builder->>Builder: "Increment total"
        deactivate Builder
    end
    Service->>Builder: "builder.build()"
    Builder-->>Service: "Page<T> (items, offset, limit, total, hasMore)"
```

**Sources**: [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:118-172](), [extension/src/main/java/com/lauriewired/ghidramcp/core/Page.java:10-51]()

## Decompilation, Disassembly, and Memory Operations

### Decompilation Pipeline
Decompilation leverages Ghidra's `DecompInterface` configured with a default timeout (`DECOMPILE_TIMEOUT_SECONDS = 60`) and character limits (`MAX_DECOMPILE_CHARS = 200_000`) [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:49-51]().

### Memory Reads and Gaps
Memory inspections via `readMemory()` retrieve raw byte arrays and format them into hexadecimal and ASCII representations [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java:69-71](). If unmapped regions or read failures are encountered, `MemoryGap` records detail the starting address, ending address, and reason (e.g., `"unmapped"`) [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java:66-68](). Reads exceeding `MAX_READ_LENGTH` (4096 bytes) throw an `McpException` [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:51]().

**Sources**: [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:43-880](), [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java:1-85]()

## Mutations and WriteExecutor Transaction Handling

Program mutations (such as renaming functions, setting prototypes, or updating variable types) modify the underlying Ghidra database and therefore require strict thread marshalling and database transaction boundaries.

### WriteExecutor Interface

`GhidraAnalysisService` abstracts thread/transaction control via the `WriteExecutor` functional interface [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:62-64](). Implementations ensure that modifications execute on the appropriate thread (such as the Swing EDT in GUI mode or headless transaction context).

```mermaid
sequenceDiagram
    participant Caller as "API Handler"
    participant Service as "GhidraAnalysisService"
    participant Executor as "WriteExecutor"
    participant DB as "Program Database"
    
    Caller->>Service: "renameFunction(program, oldName, newName)"
    Service->>Executor: "writeExecutor.execute(() -> { startTransaction(); ... })"
    activate Executor
    Executor->>DB: "program.startTransaction(...)"
    DB-->>Executor: "Transaction ID"
    Executor->>DB: "Perform mutation (e.g., func.setName())"
    DB-->>Executor: "Success/Failure"
    Executor->>DB: "program.endTransaction(txId, commit)"
    Executor-->>Service: "Return result record"
    deactivate Executor
    Service-->>Caller: "Renamed record"
```

**Sources**: [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:62-80]()

## Structured Errors (`McpException`) and Core Records (`Model`)

### McpException Error Codes
Failures during analysis or mutation are raised as `McpException`, carrying a stable machine-readable error code, an HTTP status code, and a descriptive message [extension/src/main/java/com/lauriewired/ghidramcp/core/McpException.java:6-29]().

| Error Code | HTTP Status | Helper Method | Description |
|------------|-------------|---------------|-------------|
| `NO_PROGRAM` | 409 | `McpException.noProgram()` | No active program open |
| `MISSING_PARAMETER` | 400 | `McpException.missingParameter(name)` | Required argument omitted |
| `INVALID_PARAMETER` | 400 | `McpException.invalidParameter(msg)` | Validation failure or out-of-bounds length |
| `BAD_ADDRESS` | 400 | `McpException.badAddress(addr)` | Malformed or unparseable address string |
| `FUNCTION_NOT_FOUND` | 404 | `McpException.functionNotFound(what)` | Target function does not exist |
| `DECOMPILE_FAILED` | 500 | `McpException.decompileFailed(msg)` | Decompiler engine failure or timeout |
| `OPERATION_FAILED` | 500 | `McpException.failed(msg, cause)` | General database or transaction error |

**Sources**: [extension/src/main/java/com/lauriewired/ghidramcp/core/McpException.java:1-78]()

### Model Records
All response data shapes are defined as immutable Java records inside `Model.java` [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java:8-85](). These records are serialized to JSON (using snake_case naming conventions) before returning to HTTP and MCP clients. Key models include:
- `ProgramInfo`: High-level binary metadata, entry points, hashes, and architecture specs [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java:21-27]()
- `FunctionInfo`: Detailed function boundaries, signatures, and calling conventions [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java:16-19]()
- `Decompilation`: Pseudocode text, function reference, and truncation status [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java:42-43]()
- `MemoryRead`: Raw hex/ascii data buffers and `MemoryGap` lists [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java:69-71]()

**Sources**: [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java:1-85]()

---

# Page: GUI Plugin and Headless Backend

# GUI Plugin and Headless Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java](extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java)
- [extension/src/main/java/com/lauriewired/ghidramcp/gui/GuiProgramProvider.java](extension/src/main/java/com/lauriewired/ghidramcp/gui/GuiProgramProvider.java)
- [extension/src/main/java/com/lauriewired/ghidramcp/headless/HeadlessBackend.java](extension/src/main/java/com/lauriewired/ghidramcp/headless/HeadlessBackend.java)
- [extension/src/main/java/com/lauriewired/ghidramcp/headless/HeadlessProgramProvider.java](extension/src/main/java/com/lauriewired/ghidramcp/headless/HeadlessProgramProvider.java)

</details>



This page details the implementation of the two operational execution environments supported by the GhidraMCP Java extension: the interactive GUI plugin mode (`GhidraMCPPlugin` and `GuiProgramProvider`) and the script-driven headless mode (`HeadlessBackend` and `HeadlessProgramProvider`).

---

## 1. GhidraMCPPlugin Lifecycle and Tool Options

The `GhidraMCPPlugin` class integrates the MCP HTTP backend directly into the Ghidra CodeBrowser user interface [extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java:16-24]. It is annotated with `@PluginInfo`, classifying it under the developer analysis category and marking it as a released extension [extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java:16-23].

### Tool Options Configuration
During construction, the plugin registers a configurable tool option for the HTTP server port under the category `GhidraMCP HTTP Server` with the default port `8080` [extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java:26-37]:

* **Category Name:** `GhidraMCP HTTP Server` [extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java:26]
* **Option Name:** `Server Port` [extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java:27]
* **Default Value:** `8080` [extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java:28]

### Initialization and Disposal Lifecycle
* **`init()`**: Overrides the base plugin initialization method to read the configured port from tool options, instantiate `BackendHttpServer` backed by a `GuiProgramProvider`, and start the HTTP server on loopback (`127.0.0.1`) [extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java:39-52]. If port binding fails (e.g., due to port contention or another running instance), an error message is logged via `Msg.error` [extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java:48-51].
* **`dispose()`**: Cleans up resources by calling `BackendHttpServer.stop()` when the plugin is closed or unloaded [extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java:54-61].

```mermaid
graph TD
  A["Ghidra GUI Application"] -->|Loads Plugin| B["GhidraMCPPlugin (GhidraMCPPlugin.java)"]
  B -->|Configures Options| C["Tool Options (Server Port)"]
  B -->|Initializes Server| D["BackendHttpServer (BackendHttpServer.java)"]
  B -->|Supplies Context| E["GuiProgramProvider (GuiProgramProvider.java)"]
  E -->|Queries Program| F["ProgramManager"]
  E -->|Queries Location| G["CodeViewerService"]
```

Sources: `[extension/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1-62]`, `[extension/src/main/java/com/lauriewired/ghidramcp/gui/GuiProgramProvider.java:1-96]`

---

## 2. GuiProgramProvider and Swing Threading

`GuiProgramProvider` implements the `ProgramProvider` interface to bridge the HTTP server to the currently active program and cursor location in the Ghidra GUI [extension/src/main/java/com/lauriewired/ghidramcp/gui/GuiProgramProvider.java:25-31].

### Core Methods and Capabilities
* **`getProgram()`**: Retrieves the active program from the `ProgramManager` service provided by the `PluginTool` [extension/src/main/java/com/lauriewired/ghidramcp/gui/GuiProgramProvider.java:34-37].
* **`mode()`**: Returns the string identifier `"gui"` [extension/src/main/java/com/lauriewired/ghidramcp/gui/GuiProgramProvider.java:39-42].
* **`capabilities()`**: Exposes the `CAP_GUI_CONTEXT` capability flag in a capabilities `Set` [extension/src/main/java/com/lauriewired/ghidramcp/gui/GuiProgramProvider.java:44-47].
* **`getCurrentAddress()`**: Queries the `CodeViewerService` for the user's current cursor position in the listing view [extension/src/main/java/com/lauriewired/ghidramcp/gui/GuiProgramProvider.java:50-59]. Throws an `McpException` if the service is missing or no location is selected [extension/src/main/java/com/lauriewired/ghidramcp/gui/GuiProgramProvider.java:52-58].
* **`getDataDataTypeService()`**: Returns the `DataTypeManagerService` from the underlying tool [extension/src/main/java/com/lauriewired/ghidramcp/gui/GuiProgramProvider.java:63-65].

### Swing Thread Dispatching (`runWrite`)
Because Ghidra's Swing user interface and database mutations require execution on the Swing Event Dispatch Thread (EDT), `GuiProgramProvider` implements thread confinement enforcement via `runWrite()` [extension/src/main/java/com/lauriewired/ghidramcp/gui/GuiProgramProvider.java:68-95]:

1. Checks whether the current thread is already the Event Dispatch Thread using `SwingUtilities.isEventDispatchThread()` [extension/src/main/java/com/lauriewired/ghidramcp/gui/GuiProgramProvider.java:69].
2. If true, executes the action immediately [extension/src/main/java/com/lauriewired/ghidramcp/gui/GuiProgramProvider.java:70].
3. If false, marshals the execution to the EDT synchronously using `SwingUtilities.invokeAndWait()`, capturing any runtime exceptions or interruption states and translating them into appropriate `McpException` failures [extension/src/main/java/com/lauriewired/ghidramcp/gui/GuiProgramProvider.java:72-94].

Sources: `[extension/src/main/java/com/lauriewired/ghidramcp/gui/GuiProgramProvider.java:1-96]`

---

## 3. HeadlessBackend and HeadlessProgramProvider

For headless analysis workflows driven by Python through PyGhidra and JPype, the extension provides lightweight headless execution entry points.

### HeadlessBackend
`HeadlessBackend` is a static utility class that boots an embedded `BackendHttpServer` bound to a specific single program instance without requiring a full GUI `PluginTool` [extension/src/main/java/com/lauriewired/ghidramcp/headless/HeadlessBackend.java:9-25]. 
* **`start(Program program, int port)`**: Instantiates a `BackendHttpServer` wrapping a `HeadlessProgramProvider` and starts it on the specified port [extension/src/main/java/com/lauriewired/ghidramcp/headless/HeadlessBackend.java:21-25]. Passing port `0` directs the server to select an ephemeral free port [extension/src/main/java/com/lauriewired/ghidramcp/headless/HeadlessBackend.java:18-20].

### HeadlessProgramProvider
`HeadlessProgramProvider` implements `ProgramProvider` for non-GUI environments where the Python launcher owns the program's lifecycle [extension/src/main/java/com/lauriewired/ghidramcp/headless/HeadlessProgramProvider.java:10-20]:
* **`getProgram()`**: Returns the single `Program` instance supplied during construction [extension/src/main/java/com/lauriewired/ghidramcp/headless/HeadlessProgramProvider.java:22-25].
* **`mode()`**: Returns `"headless"` [extension/src/main/java/com/lauriewired/ghidramcp/headless/HeadlessProgramProvider.java:27-30].
* **`capabilities()`**: Returns an empty capability set (omitting GUI-specific capabilities) [extension/src/main/java/com/lauriewired/ghidramcp/headless/HeadlessProgramProvider.java:32-35].
* **`runWrite()`**: Executes write actions directly without thread marshaling since headless scripts run outside the Swing event loop [extension/src/main/java/com/lauriewired/ghidramcp/headless/HeadlessProgramProvider.java:38-40].

```mermaid
graph TD
  A["Python Headless Runner (headless.py)"] -->|Invokes via PyGhidra| B["HeadlessBackend (HeadlessBackend.java)"]
  B -->|Instantiates Server| C["BackendHttpServer (BackendHttpServer.java)"]
  B -->|Passes Program| D["HeadlessProgramProvider (HeadlessProgramProvider.java)"]
  D -->|Direct Access| E["Program (ghidra.program.model.listing.Program)"]
```

Sources: `[extension/src/main/java/com/lauriewired/ghidramcp/headless/HeadlessBackend.java:1-26]`, `[extension/src/main/java/com/lauriewired/ghidramcp/headless/HeadlessProgramProvider.java:1-41]`

---

# Page: Python MCP Server (ghidra_mcp)

# Python MCP Server (ghidra_mcp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bridge_mcp_ghidra.py](bridge_mcp_ghidra.py)
- [src/ghidra_mcp/__init__.py](src/ghidra_mcp/__init__.py)
- [src/ghidra_mcp/__main__.py](src/ghidra_mcp/__main__.py)

</details>



## Purpose and Scope

The `ghidra_mcp` Python package serves as the Model Context Protocol (MCP) server implementation and client bridge for Ghidra. Located in `src/ghidra_mcp/`, it provides the command-line interface, MCP tool definitions, HTTP backend client communication, and PyGhidra headless launching capabilities. 

This is a parent page providing a high-level overview of the Python package. For specific implementation details and reference material, consult the child pages:
- For all exposed tools and pagination, see [MCP Tools](#4.1).
- For command-line flags, options, and transports, see [CLI and Configuration](#4.2).
- For HTTP client behavior, error handling, and headless execution, see [Backend Client and Headless Runner](#4.3).

Sources: [src/ghidra_mcp/__init__.py:1-3](), [src/ghidra_mcp/__main__.py:1-3](), [bridge_mcp_ghidra.py:1-20]()

## Package Architecture and Entry Points

The Python package exposes multiple entry points for backwards compatibility and modern packaging standards. The primary package execution flows through `src/ghidra_mcp/__main__.py`, which invokes the CLI main function [src/ghidra_mcp/__main__.py:1-3](). Additionally, `bridge_mcp_ghidra.py` acts as a legacy entry point script that safely falls back to importing `ghidra_mcp.cli.main` [bridge_mcp_ghidra.py:1-20]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        A["Legacy Script Execution"]
        B["Package Invocation"]
        C["Command Line Interface"]
    end
    
    subgraph "Code Entity Space"
        D["bridge_mcp_ghidra.py"]
        E["src/ghidra_mcp/__main__.py"]
        F["ghidra_mcp.cli:main"]
    end
    
    A --> D
    B --> E
    D --> F
    E --> F
```

**Entry Point Resolution Flow**

Sources: [bridge_mcp_ghidra.py:1-20](), [src/ghidra_mcp/__main__.py:1-3]()

## Core Modules Overview

The package is organized into several key modules handling distinct responsibilities within the MCP server lifecycle:

```mermaid
graph TB
    subgraph "Natural Language Space"
        S1["CLI Argument Parser"]
        S2["MCP Tool Server"]
        S3["Backend HTTP Client"]
        S4["Headless PyGhidra Bootstrapper"]
    end
    
    subgraph "Code Entity Space"
        E1["src/ghidra_mcp/cli.py"]
        E2["src/ghidra_mcp/server.py"]
        E3["src/ghidra_mcp/backend.py"]
        E4["src/ghidra_mcp/headless.py"]
    end
    
    S1 -.-> E1
    S2 -.-> E2
    S3 -.-> E3
    S4 -.-> E4
```

**Component Mapping to Code Entities**

- **CLI (`src/ghidra_mcp/cli.py`)**: Manages command-line argument parsing, transport options (`stdio`, `streamable-http`), host/port bindings, and headless configuration parameters. For details, see [CLI and Configuration](#4.2).
- **MCP Server (`src/ghidra_mcp/server.py`)**: Defines the FastMCP server instance and registers all reverse-engineering tools categorized into program info, listings, decompilation, cross-references, memory, and modifications. For details, see [MCP Tools](#4.1).
- **Backend Client (`src/ghidra_mcp/backend.py`)**: Implements `GhidraBackend` and `DeferredBackend` to handle HTTP communication with the Java backend, error codes, and health/capability probing. For details, see [Backend Client and Headless Runner](#4.3).
- **Headless Runner (`src/ghidra_mcp/headless.py`)**: Boots Ghidra dynamically using PyGhidra, loads the extension JAR, and sets up in-process analysis. For details, see [Backend Client and Headless Runner](#4.3).

Sources: [src/ghidra_mcp/__init__.py:1-3](), [src/ghidra_mcp/__main__.py:1-3](), [bridge_mcp_ghidra.py:1-20]()

---

# Page: MCP Tools

# MCP Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ghidra_mcp/server.py](src/ghidra_mcp/server.py)

</details>



## Purpose and Scope

This page documents the MCP tools defined in `src/ghidra_mcp/server.py`, which form the core interface exposed by the Python MCP server to Large Language Model (LLM) clients [src/ghidra_mcp/server.py:1-21](). These tools map natural language requests from LLMs into structured HTTP operations against the Ghidra backend, encompassing program metadata, listing pagination, decompilation, cross-references, memory reading, and binary modifications.

Sources: [src/ghidra_mcp/server.py:1-21]()

## Server Initialization and Capabilities

The MCP server is instantiated via `create_server()`, which accepts a `GhidraBackend` instance, network parameters, and an optional set of server capabilities [src/ghidra_mcp/server.py:26-36](). 

Depending on whether `gui_context` is present in the capabilities (or if the backend is in headless mode where capabilities are inferred as `None`), certain GUI-only tools—specifically `get_current_address` and `get_current_function`—are dynamically registered or omitted [src/ghidra_mcp/server.py:34-39](). All tools wrap backend calls using a helper closure that intercepts `BackendError` exceptions and re-raises them as FastMCP `ToolError` exceptions [src/ghidra_mcp/server.py:40-45]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        llm["LLM Client Request"]
    end

    subgraph "Code Entity Space: src/ghidra_mcp/server.py"
        cs["create_server()"] --> check{"gui_context in capabilities?"}
        check -->|Yes| regGUI["Register GUI Tools<br/>get_current_address<br/>get_current_function"]
        check -->|No| skipGUI["Skip GUI Tools"]
        regGUI --> fastmcp["FastMCP('ghidra-mcp')"]
        skipGUI --> fastmcp
    end

    subgraph "Code Entity Space: Backend"
        fastmcp -->|"backend.request()"| gb["GhidraBackend"]
    end

    llm --> cs
```

Sources: [src/ghidra_mcp/server.py:26-51]()

## Tool Categories

The MCP tools in `server.py` are grouped into several distinct categories based on their function within the reverse engineering workflow.

```mermaid
graph TD
    subgraph "Code Entity Space: MCP Tools Categories"
        srv["create_server()"] --> prog["Program Info<br/>get_program_info()"]
        srv --> lists["Listings & Metadata<br/>list_functions<br/>list_classes<br/>list_segments<br/>list_strings"]
        srv --> decomp["Decompilation & Disassembly<br/>decompile_function<br/>disassemble_function"]
        srv --> xrefs["Cross-References<br/>get_xrefs_to<br/>get_xrefs_from"]
        srv --> mem["Memory & Modifications<br/>read_memory<br/>rename_function"]
    end
```

Sources: [src/ghidra_mcp/server.py:54-167]()

### 1. Program Information
* `get_program_info()`: Queries the backend for high-level metadata regarding the target binary, including name, format, language/architecture, compiler spec, image base, address range, size, entry points, and hashes [src/ghidra_mcp/server.py:54-58]().

Sources: [src/ghidra_mcp/server.py:54-58]()

### 2. Listings and Enumerations
Listing tools expose paginated collections of elements from the binary database.
* `list_functions(offset, limit, filter)`: Enumerates functions by name and entry address with case-insensitive substring filtering [src/ghidra_mcp/server.py:62-66]().
* `list_methods(offset, limit)`: Deprecated wrapper returning only function names [src/ghidra_mcp/server.py:68-72]().
* `search_functions_by_name(query, offset, limit)`: Searches functions matching a query substring [src/ghidra_mcp/server.py:74-79]().
* `list_classes(offset, limit)`: Lists fully-qualified class namespaces [src/ghidra_mcp/server.py:81-84]().
* `list_namespaces(offset, limit)`: Lists non-global namespaces [src/ghidra_mcp/server.py:87-89]().
* `list_segments(offset, limit)`: Lists memory blocks with address range, size, and permissions [src/ghidra_mcp/server.py:91-94]().
* `list_imports(offset, limit)` / `list_exports(offset, limit)`: Lists imported external symbols and exported symbols/entry points [src/ghidra_mcp/server.py:96-104]().
* `list_data_items(offset, limit)` / `list_strings(offset, limit)`: Lists defined data structures and strings with optional substring filtering [src/ghidra_mcp/server.py:106-115]().

Sources: [src/ghidra_mcp/server.py:60-116]()

### 3. Decompilation, Disassembly, and Functions
* `get_function_by_address(address)`: Retrieves metadata for the function containing or starting at a specific address [src/ghidra_mcp/server.py:119-123]().
* `get_current_address()` / `get_current_function()`: GUI-only tools returning the current active cursor location or active function within the Ghidra UI window [src/ghidra_mcp/server.py:125-136]().
* `decompile_function(name)` / `decompile_function_by_address(address)`: Translates binary functions into C pseudocode via Ghidra's decompiler [src/ghidra_mcp/server.py:137-146]().
* `disassemble_function(address, offset, limit)`: Retrieves structured instruction listings including address, raw bytes, mnemonic, and comments [src/ghidra_mcp/server.py:148-152]().

Sources: [src/ghidra_mcp/server.py:117-153]()

### 4. Cross-References and Modifications
* `get_xrefs_to(address, offset, limit)` / `get_xrefs_from(address, offset, limit)`: Queries inbound and outbound references for given addresses [src/ghidra_mcp/server.py:156-164]().
* Additional tools handle modifications such as renaming functions/variables, setting types, and updating comments (defined further down in `server.py`).

Sources: [src/ghidra_mcp/server.py:154-167]()

## Pagination and Error Handling Semantics

All listing endpoints enforce strict pagination semantics using `offset` and `limit` integer parameters, returning dictionary structures containing items and continuation metadata (such as `has_more`) [src/ghidra_mcp/server.py:18-20](). 

Error handling is unified through the internal `call()` function wrapper. When a `BackendError` occurs during HTTP transport to the Ghidra backend, it is caught and re-raised as an MCP `ToolError`, ensuring that LLM clients receive clean, descriptive failure states without stack traces leaking from the transport layer [src/ghidra_mcp/server.py:40-44]().

Sources: [src/ghidra_mcp/server.py:18-20](), [src/ghidra_mcp/server.py:40-44]()

---

# Page: CLI and Configuration

# CLI and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ghidra_mcp/__main__.py](src/ghidra_mcp/__main__.py)
- [src/ghidra_mcp/cli.py](src/ghidra_mcp/cli.py)

</details>



## 1. Overview and Purpose

The `ghidra-mcp` package provides a command-line interface implemented in [src/ghidra_mcp/cli.py:1-219]() and invoked via [src/ghidra_mcp/__main__.py:1-3](). This CLI serves as the entry point for running the Model Context Protocol (MCP) server, bridging LLM clients to Ghidra either by connecting to a running Ghidra GUI instance via HTTP (`GhidraBackend`) or by spinning up Ghidra in-process via PyGhidra (`DeferredBackend` and `HeadlessSession`).

Sources: [src/ghidra_mcp/__main__.py:1-3](), [src/ghidra_mcp/cli.py:1-25]()

---

## 2. Core CLI Arguments and Transports

The `build_parser()` function at [src/ghidra_mcp/cli.py:26-108]() constructs the `argparse.ArgumentParser` defining global options, backend connection targets, network bindings, timeouts, and execution modes.

### Argument Reference

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--ghidra-server` | `str` | `DEFAULT_GHIDRA_SERVER` ([src/ghidra_mcp/backend.py]() / `http://127.0.0.1:8080/`) | Target URL for the GhidraMCP backend HTTP plugin in GUI mode. |
| `--transport` | `str` | `"stdio"` | MCP transport method (`stdio`, `streamable-http`, `sse`). `'sse'` is deprecated in favor of `'streamable-http'`. |
| `--mcp-host` | `str` | `"127.0.0.1"` | Bind host for HTTP-based MCP transports. |
| `--mcp-port` | `int` | `8081` | Bind port for HTTP-based MCP transports. |
| `--connect-timeout` | `float` | `DEFAULT_CONNECT_TIMEOUT` | HTTP connection timeout in seconds when communicating with the backend. |
| `--timeout` | `float` | `DEFAULT_READ_TIMEOUT` | HTTP read timeout in seconds for backend requests. |

```mermaid
flowchart TB
    subgraph NaturalLanguage["Natural Language Space"]
        CliUser["CLI User / LLM Client"]
    end

    subgraph CodeSpace["Code Entity Space"]
        MainEntryPoint["main() <br/> src/ghidra_mcp/cli.py:111-128"]
        Parser["build_parser() <br/> src/ghidra_mcp/cli.py:26-108"]
        GuiRunner["run_gui() <br/> src/ghidra_mcp/cli.py:130-150"]
        HeadlessRunner["run_headless() <br/> src/ghidra_mcp/cli.py:153-199"]
    end

    CliUser -->|"Invokes python -m ghidra_mcp"| MainEntryPoint
    MainEntryPoint --> Parser
    Parser -->|"args.headless == False"| GuiRunner
    Parser -->|"args.headless == True"| HeadlessRunner

    style MainEntryPoint fill:#f9f,stroke:#333,stroke-width:2px
    style Parser fill:#f9f,stroke:#333,stroke-width:2px
    style GuiRunner fill:#f9f,stroke:#333,stroke-width:2px
    style HeadlessRunner fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [src/ghidra_mcp/cli.py:26-59]()

---

## 3. Headless Mode Option Group

When running with `--headless`, Ghidra is initialized in-process via PyGhidra rather than relying on an external GUI application plugin [src/ghidra_mcp/cli.py:60-62](). The headless option group defines configuration parameters for binary ingestion, project management, analysis control, environment overrides, and readiness timeouts [src/ghidra_mcp/cli.py:60-107]().

### Headless Arguments

| Argument | Type | Description |
|----------|------|-------------|
| `--headless` | `action="store_true"` | Enables headless execution mode [src/ghidra_mcp/cli.py:63](). |
| `--binary` | `Path` | Target binary file to import/open (required when `--headless` is set) [src/ghidra_mcp/cli.py:64,114-115](). |
| `--project` | `Path` | Ghidra project directory to create or reuse (defaults to a temporary directory) [src/ghidra_mcp/cli.py:66-69](). |
| `--project-name` | `str` | Ghidra project name (defaults to `<binary>_ghidra_mcp`) [src/ghidra_mcp/cli.py:71-72](). |
| `--no-analyze` | `action="store_true"` | Skips automatic program analysis upon loading [src/ghidra_mcp/cli.py:74-75](). |
| `--save` / `--discard` | mutually exclusive | Controls whether changes are saved on exit. `--save` is default when `--project` is specified; `--discard` is default for temporary projects [src/ghidra_mcp/cli.py:76-89](). |
| `--ghidra-install-dir` | `Path` | Ghidra installation root directory (defaults to `$GHIDRA_INSTALL_DIR` or last-run install) [src/ghidra_mcp/cli.py:90-94](). |
| `--extension-jar` | `Path` | Custom `GhidraMCP.jar` path to load instead of the extension installed in Ghidra [src/ghidra_mcp/cli.py:95-99](). |
| `--language` | `str` | Explicit Ghidra language ID (e.g., `x86:LE:64:default`) [src/ghidra_mcp/cli.py:100](). |
| `--compiler` | `str` | Explicit Ghidra compiler spec ID (e.g., `gcc`) [src/ghidra_mcp/cli.py:101](). |
| `--ready-timeout` | `float` | Maximum time in seconds a tool call waits for loading/analysis to complete before failing (default: `30.0`) [src/ghidra_mcp/cli.py:102-107](). |

```mermaid
flowchart TD
    subgraph HeadlessArgParsing["Headless Argument Processing"]
        ParseArgs["parser.parse_args() <br/> src/ghidra_mcp/cli.py:113"]
        CheckBinary["args.headless and args.binary is None <br/> src/ghidra_mcp/cli.py:114"]
        ErrorExit["parser.error() <br/> src/ghidra_mcp/cli.py:115"]
        BuildHeadlessOptions["HeadlessOptions() <br/> src/ghidra_mcp/cli.py:159-169"]
        InitDeferredBackend["DeferredBackend() <br/> src/ghidra_mcp/cli.py:170"]
        StartSession["HeadlessSession.start() <br/> src/ghidra_mcp/cli.py:173"]
    end

    ParseArgs --> CheckBinary
    CheckBinary -->|"True"| ErrorExit
    CheckBinary -->|"False"| BuildHeadlessOptions
    BuildHeadlessOptions --> InitDeferredBackend
    InitDeferredBackend --> StartSession

    style ParseArgs fill:#f9f,stroke:#333,stroke-width:2px
    style CheckBinary fill:#f9f,stroke:#333,stroke-width:2px
    style BuildHeadlessOptions fill:#f9f,stroke:#333,stroke-width:2px
    style StartSession fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [src/ghidra_mcp/cli.py:60-107,113-115,159-173]()

---

## 4. Execution Flow: GUI vs. Headless Mode

The `main()` function entry point at [src/ghidra_mcp/cli.py:111-128]() configures logging to `sys.stderr` to keep `sys.stdout` clean for the MCP `stdio` stream [src/ghidra_mcp/cli.py:117-120](). It inspects `args.headless` to branch execution between `run_gui()` [src/ghidra_mcp/cli.py:130]() and `run_headless()` [src/ghidra_mcp/cli.py:153]().

- **GUI Mode (`run_gui`)**: Instantiates `GhidraBackend`, probes server health and capabilities, and launches the MCP server via `create_server()` and `serve()` [src/ghidra_mcp/cli.py:130-150]().
- **Headless Mode (`run_headless`)**: Wraps configuration into `HeadlessOptions`, initializes a `DeferredBackend`, starts a `HeadlessSession` on the main thread, and spawns the MCP server in a daemon thread so clients can initialize while analysis runs [src/ghidra_mcp/cli.py:153-199]().

Sources: [src/ghidra_mcp/cli.py:111-199]()

---

# Page: Backend Client and Headless Runner

# Backend Client and Headless Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ghidra_mcp/backend.py](src/ghidra_mcp/backend.py)
- [src/ghidra_mcp/headless.py](src/ghidra_mcp/headless.py)

</details>



The purpose and scope of this section is to detail the Python backend communication layer (`src/ghidra_mcp/backend.py`) and the in-process headless bootstrapping runner (`src/ghidra_mcp/headless.py`). It covers HTTP client abstractions (`GhidraBackend` and `DeferredBackend`), error propagation via `BackendError`, health probing mechanisms, and how `HeadlessSession` initializes PyGhidra, configures the JVM classpath, and loads the Java extension for headless operation.

---

## GhidraBackend and DeferredBackend Architecture

The Python MCP server interacts with Ghidra through an HTTP client layer defined in `src/ghidra_mcp/backend.py`. The base client class, `GhidraBackend`, manages an HTTP session using `requests.Session()` with environment proxying disabled for loopback reliability (`src/ghidra_mcp/backend.py:27-39`). 

When running in headless mode, the Java backend HTTP server is not immediately online because Ghidra requires time to boot the JVM, import binaries, and run analysis. To handle this, `DeferredBackend` subclasses `GhidraBackend` to defer requests until the backend is fully initialized and a base URL is provided (`src/ghidra_mcp/backend.py:108-137`).

```mermaid
graph TD
    sub5[""src/ghidra_mcp/backend.py""]
    sub6[""src/ghidra_mcp/backend.py""]
    sub7[""src/ghidra_mcp/backend.py""]

    Client[""MCP Tool Handler""] -->|Calls| GB[""GhidraBackend.request()""]
    GB -->|HTTP GET/POST| JavaHttp[""BackendHttpServer (Java)""]
    
    sub5 -->|Base Class| GB
    sub6 -->|Subclass| DB[""DeferredBackend""]
    DB -->|Waits on threading.Event| ReadyCheck[""DeferredBackend._ready.wait()""]
    ReadyCheck -->|Ready| GB
    
    sub7 -->|Health Check| Health[""GhidraBackend.health()""]
```
*Figure 4.3.1: Code entity interaction for `GhidraBackend` and `DeferredBackend`.*

Sources: `src/ghidra_mcp/backend.py`

---

## BackendError Codes and Request Handling

The client communicates with the backend via JSON envelopes containing `success`, `data`, and optional `error` payloads. The `GhidraBackend.request()` method parses these responses and handles networking exceptions, translating them into structured `BackendError` exceptions (`src/ghidra_mcp/backend.py:54-95`).

```
+-------------------------------------------------------------------+
|                        GhidraBackend.request()                    |
+-------------------------------------------------------------------+
        |
        +---> requests.ConnectionError ---> raise BackendError("BACKEND_UNAVAILABLE")
        |
        +---> requests.Timeout -----------> raise BackendError("BACKEND_TIMEOUT")
        |
        +---> non-JSON response ----------> raise BackendError("BAD_RESPONSE")
        |
        +---> body["success"] == false ---> raise BackendError(error["code"], error["message"])
```

The exception class `BackendError` stores the backend error `code`, message, and optional HTTP status code (`src/ghidra_mcp/backend.py:17-25`). Timeout configurations default to 5.0 seconds for connection establishment and 90.0 seconds for read operations to accommodate long-running decompiler tasks (`src/ghidra_mcp/backend.py:11-14`).

Sources: `src/ghidra_mcp/backend.py`

---

## Health Probing and Capability Negotiation

To verify connectivity and retrieve server status, `GhidraBackend` implements the `health()` method (`src/ghidra_mcp/backend.py:96-106`). This method temporarily overrides the timeout to a quick probe duration (2.0 seconds) and performs a `GET` request against the `health` endpoint. If the backend is unreachable or returns an error, `health()` catches the exception and returns `None` instead of raising an error.

```python
# GhidraBackend.health excerpt
def health(self, timeout: float = 2.0) -> dict | None:
    saved = self.timeout
    self.timeout = (timeout, timeout)
    try:
        return self.get("health")
    except BackendError:
        return None
    finally:
        self.timeout = saved
```
*(Reference: `src/ghidra_mcp/backend.py:96-106`)*

Sources: `src/ghidra_mcp/backend.py`

---

## Headless Bootstrapping via PyGhidra (`headless.py`)

Headless mode is orchestrated by `src/ghidra_mcp/headless.py`, which boots Ghidra in-process using PyGhidra, loads the extension JAR, and initializes a headless backend instance.

### Key Components

- **`HeadlessOptions`**: A dataclass holding configuration options such as `binary`, `project_dir`, `analyze`, `save`, `ghidra_install_dir`, and `extension_jar` (`src/ghidra_mcp/headless.py:25-36`).
- **`protect_stdout()`**: Reassigns file descriptor 1 to standard error so that verbose JVM and Ghidra logging does not corrupt the MCP transport stream on `stdout`, while providing Python with a private stdout duplicate (`src/ghidra_mcp/headless.py:38-45`).
- **`HeadlessSession`**: Manages the lifecycle of the JVM, project, program, and backend server (`src/ghidra_mcp/headless.py:47-116`).

```mermaid
graph TD
    sub8[""src/ghidra_mcp/headless.py""]
    sub9[""src/ghidra_mcp/headless.py""]
    sub10[""src/ghidra_mcp/headless.py""]

    CLI[""CLI Runner""] -->|Instantiates| HO[""HeadlessOptions""]
    CLI -->|Passes Options| HS[""HeadlessSession""]
    HS -->|Calls| StartJVM[""HeadlessSession._start_jvm()""]
    StartJVM -->|Launches| PyGhidra[""HeadlessPyGhidraLauncher""]
    PyGhidra -->|Loads Jar & Restricts| VMArgs[""RESTRICTED_EXTENSIONS_PROPERTY""]
    HS -->|Instantiates via JPype| BackendClass[""com.lauriewired.ghidramcp.headless.HeadlessBackend""]
    
    sub8 -->|Manages Lifecycle| HS
    sub9 -->|Configures Options| HO
    sub10 -->|Redirects FD 1| ProtectStdout[""protect_stdout()""]
```
*Figure 4.3.2: Headless initialization and PyGhidra class loading flow.*

### JVM Startup and Extension Loading

During `HeadlessSession._start_jvm()`, the launcher checks for PyGhidra (`src/ghidra_mcp/headless.py:124-131`), instantiates `HeadlessPyGhidraLauncher`, and configures the JVM classpath (`src/ghidra_mcp/headless.py:133-141`). If an explicit extension JAR is specified, it sets the system property `ghidra.extensions.classpath.restricted` to `true` to prevent pre-installed system extensions from shadowing the requested extension build (`src/ghidra_mcp/headless.py:18-19, 134-139`). JPype is then used to locate and instantiate the Java `HeadlessBackend` class (`src/ghidra_mcp/headless.py:143-156`).

Sources: `src/ghidra_mcp/headless.py`

---

# Page: Build, Packaging and Testing

# Build, Packaging and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a high-level overview of the build, packaging, and testing infrastructure for GhidraMCP. The project employs a dual build system comprising a Java Gradle extension for Ghidra and a modern Python package (`uv`/`pyproject.toml`) for the MCP server, backed by a comprehensive GitHub Actions CI pipeline and pytest test suite.

For deep technical details, see the child pages:
- [Build System and CI](#5.1)
- [Testing](#5.2)

Sources: [.github/workflows/build.yml:1-60](), [pyproject.toml:1-44]()

## Build System and CI

GhidraMCP requires building two distinct components: the Java extension located under `extension/` and the Python package configured via `pyproject.toml`. The Java build uses Gradle to compile the extension and generate a release ZIP via `gradle buildExtension` [.github/workflows/build.yml:40-41](), while Python packaging is managed using `uv` and Hatchling [.github/workflows/build.yml:43-44](), [pyproject.toml:1-3]().

The continuous integration workflow is defined in `.github/workflows/build.yml` [.github/workflows/build.yml:1-60](). It provisions JDK 21 [.github/workflows/build.yml:19-23](), Gradle 8.14 [.github/workflows/build.yml:25-28](), and `uv` [.github/workflows/build.yml:30-31](), downloads a specified Ghidra release [.github/workflows/build.yml:33-37](), builds both artifacts, executes the pytest suite with the headless extension [.github/workflows/build.yml:46-47](), and assembles a unified release artifact directory [.github/workflows/build.yml:49-60]().

For detailed instructions on Gradle tasks, environment variables like `GHIDRA_INSTALL_DIR`, Python lockfiles, and CI steps, see [Build System and CI](#5.1).

Sources: [.github/workflows/build.yml:1-60](), [pyproject.toml:1-44]()

Diagram: Build and CI Pipeline Architecture
```mermaid
flowchart TD
    subgraph "CI Pipeline [.github/workflows/build.yml]"
        A["Checkout Code"] --> B["Setup JDK 21 & Gradle 8.14"]
        B --> C["Download & Extract Ghidra"]
        C --> D["Build Java Extension<br/>extension/gradle buildExtension"]
        C --> E["Build Python Package<br/>uv build"]
        D & E --> F["Run Pytest Suite<br/>uv run --extra headless pytest"]
        F --> G["Assemble Release Directory<br/>GHIDRA_INSTALL_DIR"]
    end
    
    subgraph "Artifacts"
        D --> Z1["extension/dist/*.zip"]
        E --> Z2["dist/*.whl"]
    end
```

Sources: [.github/workflows/build.yml:1-60]()

## Testing

The testing framework for GhidraMCP is built on top of `pytest` (configured in `pyproject.toml`) [pyproject.toml:34-44]() and includes unit tests for the backend, server, and CLI components, alongside headless end-to-end integration tests using `pyghidra` [pyproject.toml:24-25,42-44](). The test suite uses custom markers (such as `ghidra` for tests requiring `GHIDRA_INSTALL_DIR`) [pyproject.toml:44-44]() and leverages sample binary fixtures (ELF/EXE/C binaries) to validate analysis features and tool invocations.

For details on conftest fixtures, running headless integration tests, and sample binary generation scripts, see [Testing](#5.2).

Sources: [.github/workflows/build.yml:46-47](), [pyproject.toml:32-44]()

Diagram: Test Suite Structure
```mermaid
flowchart LR
    subgraph "Test Suite [pyproject.toml]"
        TP["pytest (testpaths = tests)"] --> U["Unit Tests<br/>(Backend / Server / CLI)"]
        TP --> H["Headless Integration Tests<br/>(pyghidra & headless extra)"]
        H --> FX["Binary Fixtures<br/>(ELF / EXE / C Samples)"]
    end
```

Sources: [.github/workflows/build.yml:46-47](), [pyproject.toml:32-44]()

---

# Page: Build System and CI

# Build System and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [extension/build.gradle](extension/build.gradle)
- [extension/settings.gradle](extension/settings.gradle)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document details the build system, dependency management, and continuous integration pipeline for GhidraMCP. It covers the Gradle-based Java extension build under `extension/` [extension/build.gradle:1-33](), Python packaging via `pyproject.toml` and `uv.lock` [pyproject.toml:1-44](), and the GitHub Actions CI workflow defined in `.github/workflows/build.yml` [.github/workflows/build.yml:1-60]().

---

## Gradle Java Extension Build (`extension/`)

The Java backend extension is built using Gradle. The build script `extension/build.gradle` discovers the local Ghidra installation via the `GHIDRA_INSTALL_DIR` environment variable or project property, and delegates extension packaging to Ghidra's built-in `buildExtension.gradle` script [.github/workflows/build.yml:39-41](), [extension/build.gradle:8-25]().

### Configuration and Tasks

The `extension/build.gradle` file defines how the extension is compiled and packaged:
- **`ghidraInstallDir` Resolution**: Checks `System.env.GHIDRA_INSTALL_DIR` first, then falls back to project properties [extension/build.gradle:10-18](). If neither is provided, it throws a `GradleException` [extension/build.gradle:17]().
- **`distributeExtension` Task**: Applies the Ghidra support script `support/buildExtension.gradle` located in the Ghidra installation directory and depends on `:buildExtension` [extension/build.gradle:20-25]().
- **Exclusions**: Excludes `.idea/` directories from the final extension archive via `buildExtension.exclude` [extension/build.gradle:33]().

```mermaid
graph TB
    subgraph "Gradle Build Engine"
        Env["System.env.GHIDRA_INSTALL_DIR<br/>extension/build.gradle:10"] --> Check["ghidraInstallDir<br/>extension/build.gradle:8"]
        Check --> Apply["apply from: support/buildExtension.gradle<br/>extension/build.gradle:23"]
        Apply --> Dep["dependsOn :buildExtension<br/>extension/build.gradle:24"]
        Dep --> Task["distributeExtension<br/>extension/build.gradle:20"]
        Task --> Exclude["buildExtension.exclude '.idea/**'<br/>extension/build.gradle:33"]
    end
    
    Exclude --> Out["GhidraMCP Extension ZIP<br/>extension/dist/"]

    subgraph "Code Entities"
        BGradle["extension/build.gradle"] --> SGradle["extension/settings.gradle"]
    end
```
*Figure 1: Gradle Build Architecture for GhidraMCP Extension.*

**Sources**: [extension/build.gradle:1-33](), [extension/settings.gradle:1]()

---

## Python Packaging and Dependencies (`pyproject.toml`, `uv.lock`)

Python components (`src/ghidra_mcp/`) are packaged using Hatchling as the build backend, configured via `pyproject.toml` [pyproject.toml:1-44](). Dependency resolution and environment locking are handled by `uv` using `uv.lock` [uv.lock:1-75]().

### Project Metadata and Optional Dependencies

- **Build System**: Uses `hatchling>=1.25` with build backend `hatchling.build` [pyproject.toml:1-3]().
- **Core Package**: Named `ghidra-mcp` with version `2.0.0` [pyproject.toml:6-7](), including Python requirement `>=3.10` [pyproject.toml:13]().
- **Dependencies**: Requires `mcp>=1.30,<2` and `requests>=2.32,<3` [pyproject.toml:14-17]().
- **Optional Dependencies**: The `headless` extra group includes `pyghidra>=3.1` for headless PyGhidra execution [pyproject.toml:24-25]().
- **CLI Entry Point**: Maps the `ghidra-mcp` command to `ghidra_mcp.cli:main` [pyproject.toml:27-28]().
- **Development Group**: Includes `pytest>=8` for testing [pyproject.toml:33-34]().

```mermaid
graph LR
    subgraph "Python Packaging Space"
        PyProj["pyproject.toml<br/>[project]"] --> Hatch["hatchling.build<br/>pyproject.toml:3"]
        PyProj --> Deps["mcp, requests<br/>pyproject.toml:14-17"]
        PyProj --> Extra["headless = [pyghidra]<br/>pyproject.toml:24-25"]
        PyProj --> Script["ghidra-mcp = ghidra_mcp.cli:main<br/>pyproject.toml:27-28"]
        UvLock["uv.lock<br/>uv.lock:1-3"] --> Deps
    end
```
*Figure 2: Python Package Layout and Dependency Wiring.*

**Sources**: [pyproject.toml:1-44](), [uv.lock:1-75]()

---

## GitHub Actions Pipeline and CI/CD (`.github/workflows/build.yml`)

The GitHub Actions workflow automates testing, extension building, and artifact assembly on every push and pull request to the `main` branch [.github/workflows/build.yml:1-8]().

### Pipeline Stages

1. **Environment Initialization**: Sets `GHIDRA_VERSION: 12.1.4` and `GHIDRA_DATE: 20260921` [.github/workflows/build.yml:12-15]().
2. **Setup Tools**: Configures JDK 21 (Temurin distribution) [.github/workflows/build.yml:19-23](), Gradle 8.14 [.github/workflows/build.yml:25-28](), and `uv` [.github/workflows/build.yml:30-31]().
3. **Download Ghidra**: Downloads the official Ghidra 12.1.4 release archive, extracts it, and exports `GHIDRA_INSTALL_DIR` [.github/workflows/build.yml:33-38]().
4. **Build Java Extension**: Runs `gradle buildExtension` inside the `extension/` working directory [.github/workflows/build.yml:39-41]().
5. **Build Python Package**: Runs `uv build` to create source distributions and wheels [.github/workflows/build.yml:43-44]().
6. **Execute Tests**: Runs `uv run --extra headless pytest -v` to execute unit and headless integration tests [.github/workflows/build.yml:46-47]().
7. **Assemble Release**: Collects the compiled extension ZIP, Python wheels/sdist, and `bridge_mcp_ghidra.py` into a `release/` folder [.github/workflows/build.yml:49-55]().
8. **Upload Artifacts**: Uploads `GhidraMCP-artifact` using `actions/upload-artifact@v4` [.github/workflows/build.yml:56-60]().

```mermaid
graph TD
    subgraph "CI Pipeline Workflow (.github/workflows/build.yml)"
        Trigger["push / pull_request to main<br/>.github/workflows/build.yml:3-7"] --> Checkout["actions/checkout@v4<br/>.github/workflows/build.yml:17"]
        Checkout --> Setup["setup-java@v4 & setup-gradle@v4 & setup-uv@v6<br/>.github/workflows/build.yml:19-31"]
        Setup --> Download["wget Ghidra 12.1.4 & 7z x<br/>.github/workflows/build.yml:33-37"]
        Download --> GradleBuild["working-directory: extension<br/>gradle buildExtension<br/>.github/workflows/build.yml:39-41"]
        GradleBuild --> PyBuild["uv build<br/>.github/workflows/build.yml:43-44"]
        PyBuild --> PyTest["uv run --extra headless pytest -v<br/>.github/workflows/build.yml:46-47"]
        PyTest --> Assemble["mkdir release & copy artifacts<br/>.github/workflows/build.yml:49-55"]
        Assemble --> Upload["actions/upload-artifact@v4<br/>.github/workflows/build.yml:56-60"]
    end
```
*Figure 3: GitHub Actions Build Pipeline Sequence.*

**Sources**: [.github/workflows/build.yml:1-60]()

---

## Summary of Artifacts

| Component | Build Tool | Output Path | Description |
|-----------|------------|-------------|-------------|
| Java Extension | Gradle (`buildExtension`) | `extension/dist/*.zip` | Ghidra plugin bundle |
| Python Package | Hatchling / `uv build` | `dist/*.whl`, `dist/*.tar.gz` | `ghidra-mcp` library |
| Bridge Script | Manual copy | `bridge_mcp_ghidra.py` | Legacy Python entry point |

**Sources**: [.github/workflows/build.yml:49-55](), [extension/build.gradle:1-33]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java](extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java)
- [tests/conftest.py](tests/conftest.py)
- [tests/fixtures/build_fixtures.sh](tests/fixtures/build_fixtures.sh)
- [tests/fixtures/sample.c](tests/fixtures/sample.c)
- [tests/fixtures/sample_x86_64.elf](tests/fixtures/sample_x86_64.elf)
- [tests/fixtures/sample_x86_64.exe](tests/fixtures/sample_x86_64.exe)
- [tests/test_backend.py](tests/test_backend.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_headless_integration.py](tests/test_headless_integration.py)
- [tests/test_server.py](tests/test_server.py)

</details>



This page documents the test suite for GhidraMCP, located under the `tests/` directory. The test architecture covers unit tests for the Python backend client, MCP tool server logic, CLI argument parsing, and a headless end-to-end integration test suite running against real Ghidra binaries compiled via a portable Zig toolchain.

Sources: `tests/conftest.py:1-66`(), `tests/test_backend.py:1-68`(), `tests/test_server.py:1-61`(), `tests/test_cli.py:1-20`(), `tests/test_headless_integration.py:1-167`()

---

## Pytest Test Suite Architecture and Conftest Fixtures

The testing framework uses `pytest` and relies on shared fixtures defined in `tests/conftest.py`. The primary mock fixture is `FakeBackend`, which instantiates a local `ThreadingHTTPServer` running a dynamic request handler to simulate the Java backend (`BackendHttpServer`).

```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["tests/conftest.py::FakeBackend"] -->|spawns| B["http.server.ThreadingHTTPServer"]
    B -->|parses query/body| C["tests/conftest.py::FakeBackend.Handler"]
    C -->|looks up path in| D["FakeBackend.routes"]
    D -->|returns JSON envelope or callable| E["Client Test Assertion"]
    end

    Sources: tests/conftest.py:9-66()
```

`FakeBackend` records all incoming requests into `self.requests` and returns pre-configured status codes and JSON envelopes via helper methods like `fake_backend.ok(path, data)` and `fake_backend.fail(path, status, code, message)`.

Sources: `tests/conftest.py:9-66()`

---

## Unit Testing Suite (Backend, Server, and CLI)

Unit tests run independently of a real Ghidra installation by exercising the Python package components against mocks and stubs.

### Backend Client Tests (`tests/test_backend.py`)
Validates `GhidraBackend` and `DeferredBackend` logic:
- `test_success_returns_data()` [tests/test_backend.py:6-9](): Verifies successful JSON extraction from the backend success envelope.
- `test_error_envelope_raises_with_code()` [tests/test_backend.py:11-18](): Ensures backend error responses raise `BackendError` preserving error codes (e.g., `FUNCTION_NOT_FOUND`) and HTTP statuses.
- `test_plain_text_response_is_reported_as_old_plugin()` [tests/test_backend.py:20-25](): Detects legacy plain-text responses and maps them to `BAD_RESPONSE`.
- `test_deferred_backend_ready()` [tests/test_backend.py:63-67]() and `test_deferred_backend_not_ready()` [tests/test_backend.py:47-52](): Tests lazy readiness polling states (`NOT_READY`, `HEADLESS_FAILED`).

### Server and Tool Tests (`tests/test_server.py`)
Validates tool dispatching, capability-based registration, and exception translation:
- `test_gui_tools_registered_when_available_or_unknown()` [tests/test_server.py:22-26]() / `test_gui_tools_hidden_in_headless()` [tests/test_server.py:28-32](): Asserts that `GUI_ONLY_TOOLS` are filtered out when capabilities explicitly exclude GUI contexts.
- `test_backend_error_becomes_tool_error()` [tests/test_server.py:34-39](): Translates `BackendError` exceptions raised by the backend into FastMCP `ToolError` instances.
- `test_rename_variable_requires_function_identity()` [tests/test_server.py:57-60](): Validates client-side parameter validation for required context arguments.

### CLI Tests (`tests/test_cli.py`)
Validates command-line interface arguments via `build_parser()`:
- `test_defaults()` [tests/test_cli.py:6-11](): Asserts default transport is `stdio`, default host is `127.0.0.1`, and timeouts meet minimum thresholds.
- `test_streamable_http_transport_accepted()` [tests/test_cli.py:13-15]() and `test_unknown_transport_rejected()` [tests/test_cli.py:17-19](): Verifies valid transport enumeration and `SystemExit` behavior for unknown transports.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    F["tests/test_backend.py"] -->|tests| G["ghidra_mcp.backend.GhidraBackend"]
    F -->|tests| H["ghidra_mcp.backend.DeferredBackend"]
    I["tests/test_server.py"] -->|tests| J["ghidra_mcp.server.create_server"]
    I -->|validates| K["ghidra_mcp.server.GUI_ONLY_TOOLS"]
    L["tests/test_cli.py"] -->|tests| M["ghidra_mcp.cli.build_parser"]
    end

    Sources: tests/test_backend.py:1-68(), tests/test_server.py:1-61(), tests/test_cli.py:1-20()
```

Sources: `tests/test_backend.py:1-68`(), `tests/test_server.py:1-61`(), `tests/test_cli.py:1-20()`

---

## Headless End-to-End Integration Tests

Integration tests in `tests/test_headless_integration.py` execute full analysis cycles against a live embedded Ghidra instance initialized via PyGhidra.

```mermaid
sequenceDiagram
    participant P as pytest.fixture (headless)
    participant H as HeadlessSession (headless.py)
    participant B as DeferredBackend
    participant M as FastMCP Server
    participant G as Ghidra API / Extension JAR

    P->>H: start() with HeadlessOptions & extension_jar
    H->>G: Launch PyGhidra & load GhidraMCP.jar
    H->>B: set_ready(backend_url)
    P->>M: create_server(backend, capabilities=set())
    loop Integration Tests
        P->>M: call_tool(tool_name, args)
        M->>B: HTTP GET/POST request
        B->>G: GhidraAnalysisService execution
        G-->>B: JSON Envelope Result
        B-->>M: Parsed Dict/Page
        M-->>P: MCP Tool Response / ToolError
    end
    P->>H: close()
```

### Skipped Condition & Binary Matrix
The module-scoped `headless` fixture [tests/test_headless_integration.py:32-54]() parameterizes tests across both ELF and PE sample binaries:
- Skipped automatically if `GHIDRA_INSTALL_DIR` environment variable is unset [tests/test_headless_integration.py:23-27]().
- Skipped if the compiled extension JAR (`GhidraMCP.jar`) is missing from `extension/build/libs/` [tests/test_headless_integration.py:23-27]().

### Covered Behaviors
- Program Metadata & Sections: `test_program_info` [tests/test_headless_integration.py:68-80]() verifies architecture IDs (`x86:LE:64:default`), checksums, and function count integrity.
- Pagination & Filtering: `test_list_functions_pagination_and_filter` [tests/test_headless_integration.py:82-90]() checks offset/limit bounds and substring searches.
- Disassembly & Decompilation: `test_decompile_by_name_and_address` [tests/test_headless_integration.py:92-98]() and `test_disassembly_stays_inside_function_body` [tests/test_headless_integration.py:100-109]().
- Memory Reads: `test_strings_and_read_memory` [tests/test_headless_integration.py:124-133]() locates fixture secret strings in memory and reads exact byte sequences.
- Modifications & Mutations: `test_rename_and_annotate_round_trip` [tests/test_headless_integration.py:151-167]() validates renaming functions and applying function prototypes transactionally via `GhidraAnalysisService` [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:1-80]().

Sources: `tests/test_headless_integration.py:1-167`(), `extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:1-80`()

---

## C/ELF/EXE Sample Fixtures and build_fixtures.sh

The integration test fixtures are compiled from a canonical C source file (`tests/fixtures/sample.c`) designed to exercise specific reverse engineering primitives: exported functions (`add_numbers`, `mul_numbers`), custom checksum routines, function pointers, and embedded string literals (`GhidraMCP-fixture-secret`).

### Build Script (`tests/fixtures/build_fixtures.sh`)
The fixtures are regenerated using `tests/fixtures/build_fixtures.sh`, which leverages a portable Zig toolchain fetched via `uvx`:

```bash
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

zigcc() {
    uvx --from ziglang python -m ziglang cc "$@"
}

zigcc -target x86_64-linux-gnu -O1 -g0 -fno-inline -o sample_x86_64.elf sample.c
zigcc -target x86_64-windows-gnu -O1 -g0 -fno-inline -o sample_x86_64.exe sample.c
```

Compilation flags (`-O1 -g0 -fno-inline`) ensure predictable function boundaries, non-inlined function bodies for call-graph tests, and reproducible disassembly structures across Linux (ELF) and Windows (PE) targets.

Sources: `tests/fixtures/build_fixtures.sh:1-14`(), `tests/fixtures/sample.c:1-49`()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java](extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java)
- [src/ghidra_mcp/server.py](src/ghidra_mcp/server.py)

</details>



This page serves as the entry point to the complete interface reference for the two primary layers of the GhidraMCP system: the Java backend's HTTP API and the Python server's Model Context Protocol (MCP) tool interface. These interfaces bridge natural language requests from LLM clients down to concrete Ghidra API operations.

For details, see [HTTP API Reference](#6.1) and [MCP Tool Reference](#6.2).

Sources: [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:32-72](), [src/ghidra_mcp/server.py:26-38]()

## Interface Layering and Architecture

The GhidraMCP architecture separates protocol handling from reverse-engineering logic by translating high-level MCP tool invocations into HTTP requests destined for the Java backend [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:88-124](), [src/ghidra_mcp/server.py:40-51]().

```mermaid
cluster "Natural Language Space" {
  "LLM Client"
}

cluster "Code Entity Space" {
  "ghidra_mcp/server.py:create_server()"
  "BackendHttpServer.java:BackendHttpServer()"
}

"LLM Client" --> "ghidra_mcp/server.py:create_server()" : "Invokes MCP tool"
"ghidra_mcp/server.py:create_server()" --> "BackendHttpServer.java:BackendHttpServer()" : "HTTP request"
```
*Figure 1: Translating natural language client requests to Java backend code entities.*

Sources: [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:52-56](), [src/ghidra_mcp/server.py:26-31]()

## HTTP API Reference

The Java backend (`BackendHttpServer`) exposes a loopback-only REST interface over HTTP [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:32-37](). Routes are registered via `registerRoutes()`, mapping GET and POST paths to `GhidraAnalysisService` methods or health metrics [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:88-124]().

```mermaid
cluster "Code Entity Space" {
  "BackendHttpServer.java:registerRoutes()"
  "GhidraAnalysisService.java"
}

"BackendHttpServer.java:registerRoutes()" --> "GhidraAnalysisService.java" : "Delegates analysis"
```
*Figure 2: HTTP routing and service delegation mapping.*

For a comprehensive per-endpoint reference—including methods, paths, parameters, response data shapes, and error codes—see [HTTP API Reference](#6.1).

Sources: [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:88-124]()

## MCP Tool Reference

The Python MCP server (`ghidra_mcp`) exposes tools defined in `server.py` using `FastMCP` [src/ghidra_mcp/server.py:26-37](). These tools handle argument validation, forward requests to `GhidraBackend`, and translate `BackendError` exceptions into MCP `ToolError` instances [src/ghidra_mcp/server.py:40-45]().

For a complete reference covering signatures, parameters, return types, backend endpoint mappings, and usage examples, see [MCP Tool Reference](#6.2).

Sources: [src/ghidra_mcp/server.py:7-11](), [src/ghidra_mcp/server.py:26-51]()

---

# Page: HTTP API Reference

# HTTP API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extension/src/main/java/com/lauriewired/ghidramcp/core/McpException.java](extension/src/main/java/com/lauriewired/ghidramcp/core/McpException.java)
- [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java](extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java)
- [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java](extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java)

</details>



This page documents the per-endpoint reference for the Java backend of GhidraMCP, implemented in `extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java` [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:1-158](). These endpoints provide a loopback-only REST API utilized by the Python MCP server (`ghidra-mcp`) to perform program analysis and modifications.

## Server Overview and Security Model

The backend HTTP server binds exclusively to the loopback address (`127.0.0.1`, `localhost`, `[::1]`) to prevent unauthorized remote access [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:32-36](). Requests are processed sequentially on a dedicated single-threaded executor (`GhidraMCP-HTTP`) to ensure thread safety when interacting with Ghidra's APIs [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:63-68]().

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        PythonServer["Python MCP Server"] -->|"HTTP Request"| HttpServer
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        HttpServer["BackendHttpServer<br/>(extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java)"] -->|"Delegates Routes"| AnalysisService["GhidraAnalysisService<br/>(GhidraAnalysisService.java)"]
        AnalysisService -->|"Transaction Execution"| Provider["ProgramProvider<br/>(ProgramProvider.java)"]
        Provider -->|"Read/Write"| GhidraAPI["Ghidra API / Program"]
    end
```
Sources: [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:32-68]()

## Request Conventions and Error Handling

All endpoints expect query parameters for `GET` requests or form-encoded/JSON parameters for `POST` requests. Pagination is handled uniformly across listing endpoints via `offset` and `limit` query parameters [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:94-114]().

Errors are encapsulated via `McpException`, which maps specific error codes to HTTP status codes [extension/src/main/java/com/lauriewired/ghidramcp/core/McpException.java:6-78]().

| Error Code | HTTP Status | Description |
|------------|-------------|-------------|
| `NO_PROGRAM` | 409 | No program is currently open in Ghidra [extension/src/main/java/com/lauriewired/ghidramcp/core/McpException.java:31-33]() |
| `MISSING_PARAMETER` | 400 | Required query or form parameter is missing [extension/src/main/java/com/lauriewired/ghidramcp/core/McpException.java:35-37]() |
| `INVALID_PARAMETER` | 400 | Parameter value is malformed or invalid [extension/src/main/java/com/lauriewired/ghidramcp/core/McpException.java:39-41]() |
| `BAD_ADDRESS` | 400 | Address string could not be parsed [extension/src/main/java/com/lauriewired/ghidramcp/core/McpException.java:43-45]() |
| `FUNCTION_NOT_FOUND` | 404 | Target function does not exist [extension/src/main/java/com/lauriewired/ghidramcp/core/McpException.java:47-49]() |
| `NOT_FOUND` | 404 | Generic resource not found [extension/src/main/java/com/lauriewired/ghidramcp/core/McpException.java:51-53]() |
| `AMBIGUOUS_NAME` | 409 | Multiple entities match the given name [extension/src/main/java/com/lauriewired/ghidramcp/core/McpException.java:55-57]() |
| `NAME_CONFLICT` | 409 | Naming collision during modification [extension/src/main/java/com/lauriewired/ghidramcp/core/McpException.java:59-61]() |
| `UNSUPPORTED` | 501 | Operation is not supported in current mode [extension/src/main/java/com/lauriewired/ghidramcp/core/McpException.java:63-65]() |
| `DECOMPILE_FAILED` | 500 | Decompiler engine failure [extension/src/main/java/com/lauriewired/ghidramcp/core/McpException.java:67-69]() |
| `OPERATION_FAILED` | 500 | General internal operation failure [extension/src/main/java/com/lauriewired/ghidramcp/core/McpException.java:71-77]() |

Sources: [extension/src/main/java/com/lauriewired/ghidramcp/core/McpException.java:1-78]()

## Information Retrieval Endpoints

```mermaid
flowchart LR
    subgraph CodeEntitySpace["Code Entity Space"]
        GetRoute["BackendHttpServer.get()"] --> AnalysisService["GhidraAnalysisService"]
        AnalysisService --> ModelRec["Model Records (Model.java)"]
    end
```
Sources: [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:126-128](), [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java:1-85]()

### `/health`
- **Method:** `GET`
- **Parameters:** None (does not require an open program)
- **Response Data Shape:** JSON object containing `status`, `version`, `ghidra_version`, `mode`, `capabilities`, and `program` metadata [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:91](), [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:138-157]()
- **Error Codes:** None

### `/program_info`
- **Method:** `GET`
- **Parameters:** None
- **Response Data Shape:** `Model.ProgramInfo` record (executable format, language ID, compiler spec, processor, endianness, memory size, entry points, hashes) [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java:21-27](), [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:92]()
- **Error Codes:** `NO_PROGRAM`

### `/functions`
- **Method:** `GET`
- **Parameters:** `filter` (optional), `offset` (default: 0), `limit` (default: 100)
- **Response Data Shape:** Paged list of `Model.FunctionInfo` records [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:94]()
- **Error Codes:** `NO_PROGRAM`

### `/classes`, `/namespaces`, `/segments`, `/imports`, `/exports`, `/data`, `/strings`
- **Methods:** `GET`
- **Parameters:** `offset` (default: 0), `limit` (default: 100); `/strings` also supports `filter` [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:95-101]()
- **Response Data Shape:** Paged collections corresponding to `Model.Segment`, `Model.SymbolRef`, `Model.DataItem`, `Model.StringItem`, etc. [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java:29-40]()
- **Error Codes:** `NO_PROGRAM`

### Current State Endpoints
- **`/current_address`** (`GET`): Returns a JSON map with `address` from `ProgramProvider.getCurrentAddress()` [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:104]().
- **`/current_function`** (`GET`): Returns `Model.FunctionInfo` for the function enclosing the current address [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:105]().

Sources: [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:91-105](), [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java:1-85]()

## Code Analysis Endpoints

### `/decompile` and `/decompile_function`
- **Methods:** `GET`
- **Parameters:** `/decompile` requires `name`; `/decompile_function` requires `address` [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:106-107]()
- **Response Data Shape:** `Model.Decompilation` containing function reference, C source code string, and truncation flag [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java:42-43]()
- **Error Codes:** `MISSING_PARAMETER`, `FUNCTION_NOT_FOUND`, `DECOMPILE_FAILED`, `NO_PROGRAM`

### `/disassemble_function`
- **Method:** `GET`
- **Parameters:** `address` (required), `offset`, `limit` (default: 500) [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:108]()
- **Response Data Shape:** List of `Model.InstructionLine` records (address, bytes, instruction, comment) [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java:45-47]()
- **Error Codes:** `MISSING_PARAMETER`, `BAD_ADDRESS`, `NO_PROGRAM`

### Cross-Reference and Memory Read Endpoints
- **`/xrefs_to`**, **`/xrefs_from`**, **`/function_xrefs`**, **`/function_calls`**: Retrieve inbound/outbound references and call graphs as `Model.XrefTo`, `Model.XrefFrom`, `Model.Caller`, and `Model.Callee` [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:110-113](), [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java:49-64]().
- **`/read_memory`**: Reads raw binary bytes at `address` for `length` bytes (default 64), returning `Model.MemoryRead` with hex, ascii, and memory gaps [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:114](), [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java:69-71]().

Sources: [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:106-114](), [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java:42-71]()

## Modification Endpoints

All modification endpoints execute within write transactions managed via `ProgramProvider.runWrite()` [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:54]().

### Renaming and Commenting
- **`/rename_function`**, **`/rename_function_by_address`**, **`/rename_data`**, **`/rename_variable`**: Perform symbol and variable renaming, returning `Model.Renamed` records [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:116-119](), [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java:73-74]().
- **`/set_decompiler_comment`**, **`/set_disassembly_comment`**: Attach pre-comments or end-of-line comments at specific addresses, returning `Model.CommentSet` [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:120-121](), [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java:76-77]().

### Type and Signature Operations
- **`/set_function_prototype`**: Updates a function signature given `function_address` and `prototype`, returning `Model.PrototypeSet` [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:122](), [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java:79-80]().
- **`/set_local_variable_type`**: Modifies local variable types within a function, returning `Model.VariableTypeSet` [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:123](), [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java:82-84]().

Sources: [extension/src/main/java/com/lauriewired/ghidramcp/http/BackendHttpServer.java:116-124](), [extension/src/main/java/com/lauriewired/ghidramcp/core/Model.java:73-84]()

---

# Page: MCP Tool Reference

# MCP Tool Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ghidra_mcp/server.py](src/ghidra_mcp/server.py)

</details>



This page provides a comprehensive reference for all Model Context Protocol (MCP) tools defined in `src/ghidra_mcp/server.py`. These tools expose Ghidra's reverse-engineering capabilities to LLM clients through `FastMCP`, translating MCP tool calls into HTTP requests executed by `GhidraBackend`.

## Tool Architecture and Data Flow

The MCP server is instantiated via `create_server()` in `src/ghidra_mcp/server.py`, which configures a `FastMCP` instance with specific tool instructions and conditional tool registration based on backend capabilities (such as `gui_context`). When an LLM invokes an MCP tool, the request is intercepted by `FastMCP`, forwarded to the appropriate closure, and dispatched through `GhidraBackend.request()`. Any `BackendError` raised by the backend is caught and translated into an MCP `ToolError`.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        LLM["LLM Client"]
    end
    
    subgraph "FastMCPLayer"
        FastMCP["FastMCP('ghidra-mcp')"]
        Tool["@mcp.tool() Functions"]
    end
    
    subgraph "CodeEntitySpace"
        ServerPy["src/ghidra_mcp/server.py:create_server()"]
        Backend["src/ghidra_mcp/backend.py:GhidraBackend"]
        HttpServer["BackendHttpServer / HTTP Plugin"]
    end
    
    LLM -->|"MCP Request"| FastMCP
    FastMCP --> Tool
    Tool --> ServerPy
    ServerPy --> Backend
    Backend -->|"HTTP Request"| HttpServer
```

Sources: [src/ghidra_mcp/server.py:26-51]()

## Program and Listing Tools

Listing tools support pagination via `offset` and `limit` parameters, and optional case-insensitive substring filtering via `filter`.

### get_program_info

```python
get_program_info() -> Result
```

- **Description**: Identify the target program: name, format, language/architecture, compiler spec, image base, address range, size, entry points, and hashes.
- **Backend Mapping**: `GET /program_info`
- **Parameters**: None.
- **Returns**: A dictionary containing program metadata.

Sources: [src/ghidra_mcp/server.py:54-59]()

### list_functions

```python
list_functions(offset: int = 0, limit: int = 100, filter: str | None = None) -> Result
```

- **Description**: List functions (name and entry address), optionally filtered by a case-insensitive substring of the name.
- **Backend Mapping**: `GET /functions`
- **Parameters**:
  - `offset` (int): Starting index (default: `0`).
  - `limit` (int): Maximum records to return (default: `100`).
  - `filter` (str | None): Optional substring filter.
- **Returns**: Paginated list of function records.

Sources: [src/ghidra_mcp/server.py:62-67]()

### list_methods

```python
list_methods(offset: int = 0, limit: int = 100) -> list[str]
```

- **Description**: Deprecated wrapper around `list_functions`. Returns function names only.
- **Backend Mapping**: `GET /functions`
- **Parameters**: `offset`, `limit`.
- **Returns**: List of function name strings.

Sources: [src/ghidra_mcp/server.py:68-73]()

### search_functions_by_name

```python
search_functions_by_name(query: str, offset: int = 0, limit: int = 100) -> Result
```

- **Description**: Search for functions whose name contains the given substring (case-insensitive). Raises a `ToolError` if `query` is empty.
- **Backend Mapping**: `GET /functions`
- **Parameters**: `query`, `offset`, `limit`.

Sources: [src/ghidra_mcp/server.py:74-80]()

### list_classes and list_namespaces

```python
list_classes(offset: int = 0, limit: int = 100) -> Result
list_namespaces(offset: int = 0, limit: int = 100) -> Result
```

- **Description**: `list_classes` retrieves class namespaces (fully qualified names). `list_namespaces` retrieves all non-global namespaces.
- **Backend Mapping**: `GET /classes`, `GET /namespaces`
- **Parameters**: `offset`, `limit`.

Sources: [src/ghidra_mcp/server.py:81-90]()

### list_segments, list_imports, list_exports, list_data_items, list_strings

```python
list_segments(offset: int = 0, limit: int = 100) -> Result
list_imports(offset: int = 0, limit: int = 100) -> Result
list_exports(offset: int = 0, limit: int = 100) -> Result
list_data_items(offset: int = 0, limit: int = 100) -> Result
list_strings(offset: int = 0, limit: int = 200, filter: str | None = None) -> Result
```

- **Description**: Retrieve memory blocks, imported symbols, exported symbols, defined data items, and defined strings respectively.
- **Backend Mapping**: `GET /segments`, `GET /imports`, `GET /exports`, `GET /data`, `GET /strings`

Sources: [src/ghidra_mcp/server.py:91-116]()

## Function, Decompilation, and Navigation Tools

### get_function_by_address

```python
get_function_by_address(address: str) -> Result
```

- **Description**: Get the function at or containing an address: name, signature, body range, calling convention.
- **Backend Mapping**: `GET /function`
- **Parameters**: `address` (hex string, e.g., `"0x401000"`).

Sources: [src/ghidra_mcp/server.py:119-124]()

### GUI-Only Tools (`get_current_address`, `get_current_function`)

```python
get_current_address() -> Result
get_current_function() -> Result
```

- **Description**: Registered conditionally if `gui_context` capability is present in backend health check. Retrieves the currently selected address or function in the Ghidra GUI listing.
- **Backend Mapping**: `GET /current_address`, `GET /current_function`

Sources: [src/ghidra_mcp/server.py:125-136]()

### decompile_function, decompile_function_by_address, disassemble_function

```python
decompile_function(name: str) -> Result
decompile_function_by_address(address: str) -> Result
disassemble_function(address: str, offset: int = 0, limit: int = 500) -> Result
```

- **Description**: Decompiles functions or retrieves instruction disassembly streams with pagination.
- **Backend Mapping**: `GET /decompile`, `GET /decompile_function`, `GET /disassemble_function`

Sources: [src/ghidra_mcp/server.py:137-153]()

## Cross-References and Tool Mapping Summary

```mermaid
graph TD
    Server["src/ghidra_mcp/server.py"] -->|"get()"| XrefsTo["get_xrefs_to"]
    Server -->|"get()"| XrefsFrom["get_xrefs_from"]
    Server -->|"get()"| FnXrefs["get_function_xrefs"]
    
    XrefsTo -->|"GET /xrefs_to"| Backend["GhidraBackend"]
    XrefsFrom -->|"GET /xrefs_from"| Backend
    FnXrefs -->|"GET /function_xrefs"| Backend
```

Sources: [src/ghidra_mcp/server.py:154-167]()

| MCP Tool Name | HTTP Method | Endpoint | Description |
| :--- | :--- | :--- | :--- |
| `get_program_info` | GET | `/program_info` | Target binary metadata |
| `list_functions` | GET | `/functions` | Paginated function list |
| `list_methods` | GET | `/functions` | Function names only (deprecated) |
| `search_functions_by_name` | GET | `/functions` | Substring function search |
| `list_classes` | GET | `/classes` | Class namespaces |
| `list_namespaces` | GET | `/namespaces` | Non-global namespaces |
| `list_segments` | GET | `/segments` | Memory blocks |
| `list_imports` | GET | `/imports` | Imported symbols |
| `list_exports` | GET | `/exports` | Exported symbols |
| `list_data_items` | GET | `/data` | Defined data items |
| `list_strings` | GET | `/strings` | Defined strings |
| `get_function_by_address` | GET | `/function` | Function details by address |
| `get_current_address` | GET | `/current_address` | GUI selected address (conditional) |
| `get_current_function` | GET | `/current_function` | GUI selected function (conditional) |
| `decompile_function` | GET | `/decompile` | Decompile by name |
| `decompile_function_by_address` | GET | `/decompile_function` | Decompile by address |
| `disassemble_function` | GET | `/disassemble_function` | Instruction disassembly stream |
| `get_xrefs_to` | GET | `/xrefs_to` | References pointing to address |
| `get_xrefs_from` | GET | `/xrefs_from` | References originating from address |

Sources: [src/ghidra_mcp/server.py:1-167]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java](extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java)
- [extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java](extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java)
- [src/ghidra_mcp/server.py](src/ghidra_mcp/server.py)
- [tests/test_headless_integration.py](tests/test_headless_integration.py)

</details>



## Purpose and Scope
This page defines codebase-specific terms, architectural components, classes, interfaces, and environment concepts utilized across the GhidraMCP project. Each entry provides technical context, implementation roles, and direct code pointers to facilitate navigation between natural language architecture descriptions and concrete code entities.

---

## 1. Protocol and Framework Terms

### MCP (Model Context Protocol)
An open standard protocol developed for securely connecting AI models to external data sources and execution tools. In GhidraMCP, the protocol defines the schema under which LLM clients discover and invoke reverse-engineering capabilities.
* Sources: `README.md:11-12()`

### FastMCP
A high-level Python framework provided by the `mcp` library that simplifies defining tools, managing server lifecycles, and handling transport serialization. It is instantiated in `create_server` to host the `ghidra-mcp` tool registry [src/ghidra_mcp/server.py:7-37]().
* Sources: `src/ghidra_mcp/server.py:7-37()`

### ToolError
A specific exception class imported from `mcp.server.fastmcp.exceptions` that is raised by MCP tool handlers when an operation fails (e.g., invalid addresses or missing functions). When raised, FastMCP translates it into a structured error response for the LLM client [tests/test_headless_integration.py:16()]().
* Sources: `tests/test_headless_integration.py:16()`, `src/ghidra_mcp/server.py:8-44()`

---

## 2. Python Client and Transport Architecture

### GhidraBackend
The client interface responsible for routing HTTP requests from the Python MCP server tier to the Java backend server running inside Ghidra [src/ghidra_mcp/server.py:10-42]().
* Sources: `src/ghidra_mcp/server.py:10-42()`

### DeferredBackend
A concrete implementation of the backend client that manages connection retries and startup delays, allowing the MCP server to start before the Ghidra analysis session or HTTP plugin is fully initialized [tests/test_headless_integration.py:35-39]().
* Sources: `tests/test_headless_integration.py:35-39()`

### BackendError
A custom Python exception raised by backend client calls when the Java HTTP server returns an error envelope, HTTP failure status, or execution fault [src/ghidra_mcp/server.py:10-44]().
* Sources: `src/ghidra_mcp/server.py:10-44()`

### Transports (stdio / streamable-http / sse)
The communication channels supported by `ghidra-mcp`. `stdio` communicates via standard input/output streams for local IDE integrations; `streamable-http` exposes modern HTTP endpoints; and `sse` represents legacy server-sent events [README.md:74-86]().
* Sources: `README.md:74-86()`

---

## 3. Java Server and Extension Components

### GhidraMCPPlugin
The primary Ghidra plugin lifecycle class that registers the extension within the Ghidra GUI workspace and coordinates server initialization [README.md:38]().
* Sources: `README.md:38()`

### BackendHttpServer
The embedded Java HTTP server component residing within the extension that handles incoming REST requests, parses parameters, performs JSON serialization, and returns standardized success/error envelopes.

### ProgramProvider
A core Java interface that abstracts how backend requests acquire the target `Program`, determine execution mode capabilities (such as `gui_context`), and execute write operations [extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:14-41]().
* Sources: `extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:14-41()`

### GuiProgramProvider
A concrete implementation of `ProgramProvider` tied to an active Ghidra GUI workspace, managing Swing thread synchronization and tracking the user's current cursor and selection address.

### HeadlessBackend / HeadlessProgramProvider
The headless execution infrastructure that enables Ghidra analysis and RPC execution via `PyGhidra` without launching graphical user interface windows [README.md:107-112]().
* Sources: `README.md:107-112()`

---

## 4. Core Analysis and Execution Abstractions

### GhidraAnalysisService
A GUI-independent core service class that implements listings, decompilation, disassembly, cross-reference queries, memory reads, and function mutations against a supplied `Program` [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:43-80]().
* Sources: `extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:43-80()`

### WriteExecutor
A functional interface nested inside `GhidraAnalysisService` that enforces thread-safe execution of program-modifying actions on the required background or Swing thread [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:62-64]().
* Sources: `extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:62-64()`

### McpException
A structured exception class used by the Java backend to raise specific error codes (such as `BAD_ADDRESS` or `FUNCTION_NOT_FOUND`) that are propagated across the HTTP boundary [extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:28]().
* Sources: `extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:28()`, `tests/test_headless_integration.py:145-147()`

### Page
A generic pagination helper class used in listings to encapsulate result lists, offsets, limits, and pagination metadata (`has_more`) [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:118-126]().
* Sources: `extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:118-126()`

### Model records
Immutable Java record data structures defined under `com.lauriewired.ghidramcp.core.Model` that represent serialized domain objects such as `ProgramInfo`, `FunctionRef`, `Segment`, and `SymbolRef` [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:11]().
* Sources: `extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:11()`

---

## 5. Build, Packaging, and Environment Concepts

### PyGhidra
A Python bridge library that embeds Ghidra's Java environment into Python processes, enabling headless binary loading, analysis, and script automation [README.md:107-108]().
* Sources: `README.md:107-108()`

### GHIDRA_INSTALL_DIR
An environment variable that points to the root directory of a valid Ghidra 12.1.4 installation, required by both Gradle builds and headless Python execution [README.md:27, 108, 117]().
* Sources: `README.md:27, 108, 117()`

### buildExtension
A custom Gradle task invoked via the Ghidra distribution's gradle wrapper to compile the Java extension and package its distribution bundle (`GhidraMCP.zip`) [README.md:118-121]().
* Sources: `README.md:118-121()`

### uv / uvx
A modern, high-performance Python package installer and runner utilized to execute `ghidra-mcp` directly from Git repositories or local checkouts without manual virtual environment provisioning [README.md:28, 56, 111]().
* Sources: `README.md:28, 56, 111()`

---

## 6. Domain and Reverse Engineering Concepts

### Program
Ghidra's core data structure representing an analyzed binary database, enclosing its memory layout, symbol tables, function manager, data types, and properties [extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:8]().
* Sources: `extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:8()`

### Decompilation
The process of transforming low-level processor p-code or assembly instructions into structured C pseudocode using Ghidra's integrated decompiler engine [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:15-16]().
* Sources: `extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:15-16()`

### Xrefs (Cross-references)
Pointers tracking relationships between memory addresses, indicating where specific functions, instructions, or data references are utilized or referenced across the binary.

### Segments
Contiguous memory blocks representing distinct regions of a loaded binary (e.g., `.text`, `.data`, `.bss`) possessing associated access permissions and sizes [extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:154-161]().
* Sources: `extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:154-161()`

### gui_context capability
An optional capability string (`gui_context`) negotiated during health checks that dictates whether GUI-specific tools (such as retrieving the active cursor location) are exposed by the server [extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:16-17] [src/ghidra_mcp/server.py:12-38]().
* Sources: `extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:16-17()`, `src/ghidra_mcp/server.py:12-38()`

---

## 7. Architecture to Code Entity Mapping

To bridge natural language descriptions with concrete code entities across the codebase, the following diagrams illustrate how abstract concepts map to actual classes and functions.

Diagram Title: "Component Mapping from Conceptual Space to Code Entities"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["MCPFramework"] --> B["PythonServerClient"]
        B --> C["JavaBackendServer"]
        C --> D["AnalysisEngine"]
    end

    subgraph "CodeEntitySpace"
        A --> E["FastMCP_in_server.py"]
        B --> F["GhidraBackend_in_backend.py"]
        C --> G["BackendHttpServer_in_Java"]
        D --> H["GhidraAnalysisService_in_GhidraAnalysisService.java"]
        H --> I["ProgramProvider_in_ProgramProvider.java"]
    end
```
* Sources: `src/ghidra_mcp/server.py:7-42()`, `extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:43-80()`, `extension/src/main/java/com/lauriewired/ghidramcp/core/ProgramProvider.java:14-41()`

Diagram Title: "Execution Flow Mapping for Tool Calls"
```mermaid
graph LR
    subgraph "RequestSpace"
        R["LLMToolCall"] --> S["create_server_Function"]
    end

    subgraph "ExecutionSpace"
        S --> T["ToolError_Handling"]
        S --> U["GhidraAnalysisService_getProgramInfo"]
        U --> V["WriteExecutor_runWrite"]
    end
```
* Sources: `src/ghidra_mcp/server.py:26-44()`, `extension/src/main/java/com/lauriewired/ghidramcp/core/GhidraAnalysisService.java:62-112()`