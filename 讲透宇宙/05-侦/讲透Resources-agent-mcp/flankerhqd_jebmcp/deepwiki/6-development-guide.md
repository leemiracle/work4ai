<!-- source: DeepWiki mcp.deepwiki.com · repo flankerhqd/jebmcp · page 6 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [jeb-mcp/pyproject.toml](jeb-mcp/pyproject.toml)

</details>



This page provides an overview for developers who want to modify, extend, or contribute to the jebmcp project. It covers the development environment setup, project organization, and key concepts needed to work with the codebase.

For specific topics, see:
- Project structure and file organization: [Project Structure](#6.1)
- Python versions, dependencies, and tools: [Dependencies and Requirements](#6.2)
- Building distributions and releases: [Building and Packaging](#6.3)
- Regenerating the tool definitions: [Code Generation](#6.4)

For information about installing and configuring jebmcp for end-users, see [Quick Start](#1.1).

---

## Development Environment Overview

The jebmcp project requires a **dual-environment setup** due to its architecture. Development involves working with two distinct Python ecosystems:

| Component | Python Version | Environment | Package Manager |
|-----------|---------------|-------------|-----------------|
| FastMCP Server | Python ≥3.11 | Modern Python runtime | `uv` |
| JEB Plugin | Python 2.7/Jython | JEB Pro's Jython interpreter | N/A (no external packages) |

This separation exists because JEB Pro uses Jython 2.7 for its plugin system, which is incompatible with modern Python libraries like `fastmcp`. The FastMCP server acts as a bridge between modern MCP clients and the legacy JEB environment.

**Sources:** [README.md:10-14](), [jeb-mcp/pyproject.toml:1-12]()

---

## Repository Structure

The following diagram shows the repository layout and maps directories to their functional roles:

### Repository Layout and Component Mapping

```mermaid
graph TB
    subgraph "Repository Root"
        README["README.md<br/>(Installation instructions)"]
        GITIGNORE[".gitignore<br/>(Build artifacts exclusion)"]
        SAMPLE["sample_cline_mcp_settings.json<br/>(Example client config)"]
        ROO[".roo/mcp.json<br/>(RooCode configuration)"]
    end
    
    subgraph "jeb-mcp/"
        PYPROJECT["pyproject.toml<br/>(Package metadata, dependencies)"]
        UVLOCK["uv.lock<br/>(Dependency lock file)"]
        
        subgraph "src/jeb_mcp/"
            SERVER["server.py<br/>(FastMCP entry point)"]
            GENERATED["server_generated.py<br/>(16 MCP tool definitions)"]
            PLUGIN["MCP.py<br/>(JEB plugin, JSON-RPC server)"]
        end
    end
    
    SERVER -->|imports| GENERATED
    SERVER -->|calls via HTTP| PLUGIN
    
    PYPROJECT -->|defines dependencies for| SERVER
    PYPROJECT -->|defines dependencies for| GENERATED
    
    SAMPLE -.->|example config for| SERVER
    ROO -.->|RooCode config for| SERVER
    
    style SERVER fill:#e1f5ff
    style PLUGIN fill:#ffe1e1
    style GENERATED fill:#e1ffe1
    style PYPROJECT fill:#fff4e1
```

The repository is organized into two logical layers:

1. **Configuration Layer** (root directory): Installation guides, example configurations, and repository metadata
2. **Implementation Layer** (`jeb-mcp/src/jeb_mcp/`): The actual Python modules for both server and plugin

**Sources:** [README.md:34-48](), [jeb-mcp/pyproject.toml:1-12]()

---

## Two-Component Development Model

When developing jebmcp, you work with two independent components that communicate via HTTP:

### Component Interaction During Development

```mermaid
graph LR
    subgraph "Development Workspace"
        EDITOR["Code Editor<br/>(VS Code, etc)"]
        
        subgraph "jeb-mcp/src/jeb_mcp/"
            SERVER_PY["server.py"]
            GENERATED_PY["server_generated.py"]
            MCP_PY["MCP.py"]
        end
    end
    
    subgraph "Runtime Environment 1: Modern Python"
        UV["uv run server.py"]
        FASTMCP_RUNTIME["FastMCP Library<br/>(stdio transport)"]
        JSONRPC_CLIENT["make_jsonrpc_request()<br/>(HTTP client)"]
        
        UV -->|executes| SERVER_PY
        SERVER_PY -->|uses| FASTMCP_RUNTIME
        SERVER_PY -->|calls| JSONRPC_CLIENT
    end
    
    subgraph "Runtime Environment 2: JEB Pro"
        JEB_GUI["JEB Pro Application"]
        JYTHON["Jython 2.7 Interpreter"]
        PLUGIN_RUNTIME["MCP.py Script<br/>(running in JEB)"]
        HTTP_SERVER["HTTPServer<br/>127.0.0.1:16161"]
        
        JEB_GUI -->|executes| MCP_PY
        MCP_PY -->|runs on| JYTHON
        MCP_PY -->|starts| HTTP_SERVER
    end
    
    EDITOR -.->|edit| SERVER_PY
    EDITOR -.->|edit| GENERATED_PY
    EDITOR -.->|edit| MCP_PY
    
    JSONRPC_CLIENT -->|HTTP POST| HTTP_SERVER
    HTTP_SERVER -->|response| JSONRPC_CLIENT
    
    style EDITOR fill:#e1f5ff
    style UV fill:#e1ffe1
    style JEB_GUI fill:#ffe1e1
```

**Key Development Considerations:**

1. **FastMCP Server** (`server.py`, `server_generated.py`):
   - Can be tested independently using `uv run server.py`
   - Requires Python ≥3.11
   - Can import modern Python libraries
   - Communicates via stdio with MCP clients

2. **JEB Plugin** (`MCP.py`):
   - Must be manually loaded in JEB Pro
   - Restricted to Python 2.7 syntax and Jython-compatible code
   - Cannot use external packages (only JEB's bundled libraries)
   - Starts an HTTP server on port 16161

**Sources:** [jeb-mcp/pyproject.toml:8](), [README.md:10-14]()

---

## Development Workflow

The typical development workflow involves iterating on either the FastMCP server or the JEB plugin:

### Development Cycle

```mermaid
stateDiagram-v2
    [*] --> EditCode: Modify source files
    
    state EditCode {
        [*] --> FastMCPChanges: Edit server.py or<br/>server_generated.py
        [*] --> PluginChanges: Edit MCP.py
    }
    
    FastMCPChanges --> TestFastMCP: Run uv run server.py
    PluginChanges --> TestPlugin: Reload in JEB Pro
    
    state TestFastMCP {
        [*] --> CheckStartup: Server starts on stdio
        CheckStartup --> TestConnection: check_connection tool
        TestConnection --> TestAPICalls: Test specific tools
    }
    
    state TestPlugin {
        [*] --> LoadScript: File→Scripts→MCP.py
        LoadScript --> CheckLogger: Verify "[MCP] Server started"
        CheckLogger --> TestHTTP: curl localhost:16161/mcp
    }
    
    TestFastMCP --> ValidateIntegration: Test end-to-end
    TestPlugin --> ValidateIntegration: Test end-to-end
    
    ValidateIntegration --> Success: All tests pass
    ValidateIntegration --> EditCode: Issues found
    
    Success --> [*]
```

**Testing Checklist:**

| Test Type | Command/Action | Expected Result |
|-----------|---------------|-----------------|
| FastMCP startup | `uv run server.py` | Server starts without errors |
| Plugin startup | Run MCP.py in JEB | Logger shows "[MCP] Server started" |
| Connection | Use `check_connection` tool | Returns `{"status": "connected"}` |
| JSON-RPC direct | `curl -X POST http://127.0.0.1:16161/mcp -d '{"jsonrpc":"2.0","method":"ping","params":{},"id":1}'` | Returns `{"jsonrpc":"2.0","result":"pong","id":1}` |

**Sources:** [README.md:16-22]()

---

## Key Files and Their Roles

Understanding the purpose of each file helps navigate the codebase:

### File-to-Function Mapping

| File Path | Lines | Purpose | Can Modify? |
|-----------|-------|---------|-------------|
| `jeb-mcp/pyproject.toml` | 12 lines | Package metadata, dependencies, Python version requirements | Yes - when adding dependencies |
| `jeb-mcp/src/jeb_mcp/server.py` | ~150 lines | FastMCP server entry point, imports `server_generated.py`, implements `make_jsonrpc_request()` | Yes - for protocol changes |
| `jeb-mcp/src/jeb_mcp/server_generated.py` | ~500 lines | Auto-generated MCP tool definitions (16 tools with `@mcp.tool` decorators) | **No - auto-generated** |
| `jeb-mcp/src/jeb_mcp/MCP.py` | ~800 lines | JEB plugin implementing JSON-RPC server, APK cache, and all business logic | Yes - for new features |
| `README.md` | 132 lines | Installation guide, usage examples, demo | Yes - for documentation |
| `.gitignore` | 11 lines | Excludes build artifacts, caches, IDE files | Yes - for new artifacts |

**Critical Files for Development:**

- **`server.py`**: Modify when changing protocol translation logic or adding new HTTP client features
- **`MCP.py`**: Modify when adding new JEB API capabilities or changing business logic
- **`pyproject.toml`**: Modify when adding new Python dependencies for the FastMCP server
- **`server_generated.py`**: **Never modify manually** - regenerate using code generation tools (see [Code Generation](#6.4))

**Sources:** [jeb-mcp/pyproject.toml:1-12](), [README.md:34-48](), [.gitignore:1-11]()

---

## Package Metadata and Dependencies

The `pyproject.toml` file defines the package configuration:

```toml
[project]
name = "jeb-mcp"
version = "2.0.0"
description = "MCP server integration for JEB Decompiler (Official API)"
dependencies = [
    "fastmcp>=0.4.1",
]
requires-python = ">=3.10"

[build-system]
requires = ["setuptools"]
build-backend = "setuptools.build_meta"
```

**Key Fields:**

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `"jeb-mcp"` | Package name for distribution |
| `version` | `"2.0.0"` | Current version (update for releases) |
| `dependencies` | `["fastmcp>=0.4.1"]` | Runtime dependencies for FastMCP server |
| `requires-python` | `">=3.10"` | Minimum Python version (note: README says 3.11) |
| `build-backend` | `"setuptools.build_meta"` | Uses setuptools for building |

**Dependency Management:**

- The FastMCP server has **one external dependency**: `fastmcp>=0.4.1`
- The JEB plugin (`MCP.py`) has **zero external dependencies** (only uses JEB's bundled libraries)
- Dependencies are managed by `uv`, which creates a `uv.lock` file

**Sources:** [jeb-mcp/pyproject.toml:1-12](), [README.md:10-14]()

---

## Build Artifacts and Ignored Files

The `.gitignore` file excludes generated and temporary files:

```
*.lock
.vscode
.venv/
__pycache__/
*.py[cod]
*.egg-info/
*.egg
*.class
.venv
jeb_mcp.egg-info
*.DS_Store
```

**Ignored Categories:**

| Pattern | Description |
|---------|-------------|
| `*.lock` | Lock files (though `uv.lock` should be committed) |
| `.vscode`, `.venv/` | IDE and virtual environment directories |
| `__pycache__/`, `*.py[cod]` | Python bytecode caches |
| `*.egg-info/`, `*.egg` | Python package build artifacts |
| `*.class` | Java bytecode (from JEB testing) |
| `jeb_mcp.egg-info` | Specific package build directory |
| `*.DS_Store` | macOS filesystem metadata |

**Development Note:** When building the package with setuptools, a `jeb_mcp.egg-info` directory is created. This is automatically excluded from version control.

**Sources:** [.gitignore:1-11]()

---

## Common Development Tasks

### Adding a New Tool

To add a new MCP tool (e.g., `get_method_bytecode`):

1. **Implement in JEB Plugin** (`MCP.py`):
   - Add a new method decorated with `@jsonrpc`
   - Implement the JEB API logic
   - Test by calling via curl: `POST http://127.0.0.1:16161/mcp`

2. **Regenerate FastMCP Tools** (`server_generated.py`):
   - Use the code generation process (see [Code Generation](#6.4))
   - This creates a matching `@mcp.tool` function

3. **Update Configurations**:
   - Add the tool name to `autoApprove` lists in example configs
   - Update documentation

### Modifying Protocol Translation

To change how MCP requests are translated to JSON-RPC:

1. **Edit `server.py`**:
   - Locate the `make_jsonrpc_request()` function
   - Modify error handling, retry logic, or request formatting
   
2. **Test Independently**:
   - Run `uv run server.py`
   - Send test requests via MCP clients

### Updating Dependencies

To add a new Python dependency for the FastMCP server:

1. **Edit `pyproject.toml`**:
   ```toml
   dependencies = [
       "fastmcp>=0.4.1",
       "new-package>=1.0.0",
   ]
   ```

2. **Update Lock File**:
   ```bash
   uv lock
   ```

3. **Test Installation**:
   ```bash
   uv run server.py
   ```

**Sources:** [jeb-mcp/pyproject.toml:1-12]()

---

## Version Management

The current version is defined in `pyproject.toml`:

```toml
version = "2.0.0"
```

**Version History Context:**

- **v2.0.0**: Current version, uses official JEB API with JSON-RPC architecture
- Earlier versions may have used different architectures or unofficial APIs

When releasing a new version:

1. Update `version` in `pyproject.toml`
2. Build new distribution (see [Building and Packaging](#6.3))
3. Tag the release in version control
4. Update README.md with any new features or breaking changes

**Sources:** [jeb-mcp/pyproject.toml:3]()

---

## Testing Strategy

Since jebmcp is a bridge between systems, testing involves multiple layers:

### Testing Layers

```mermaid
graph TB
    subgraph "Unit Testing"
        TEST_PLUGIN["Test MCP.py<br/>JSON-RPC methods<br/>(manual, in JEB)"]
        TEST_SERVER["Test server.py<br/>Protocol translation<br/>(manual, via stdio)"]
    end
    
    subgraph "Integration Testing"
        TEST_HTTP["Test HTTP Connection<br/>(curl to localhost:16161)"]
        TEST_TOOLS["Test MCP Tools<br/>(via check_connection)"]
    end
    
    subgraph "End-to-End Testing"
        TEST_CLIENT["Test with Real Client<br/>(RooCode, Cline, Cursor)"]
        TEST_APK["Test on Real APK<br/>(load, decompile, analyze)"]
    end
    
    TEST_PLUGIN --> TEST_HTTP
    TEST_SERVER --> TEST_TOOLS
    TEST_HTTP --> TEST_CLIENT
    TEST_TOOLS --> TEST_CLIENT
    TEST_CLIENT --> TEST_APK
    
    style TEST_HTTP fill:#e1ffe1
    style TEST_CLIENT fill:#ffe1e1
```

**Manual Testing Commands:**

```bash
# 1. Test JEB plugin directly
curl -X POST http://127.0.0.1:16161/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"ping","params":{},"id":1}'

# 2. Test FastMCP server with check_connection tool
# (requires MCP client or manual stdio protocol)

# 3. Test end-to-end with real APK
# (use RooCode/Cline with example workflow from README)
```

**Sources:** [README.md:16-22](), [README.md:119-126]()

---

## Next Steps

For detailed information on specific development topics, see:

- **[Project Structure](#6.1)**: Detailed file-by-file breakdown of the codebase
- **[Dependencies and Requirements](#6.2)**: Complete dependency tree, version constraints, and tool requirements
- **[Building and Packaging](#6.3)**: How to build distributions, create releases, and manage versions
- **[Code Generation](#6.4)**: How `server_generated.py` is created and how to regenerate it

For architecture details, see [Architecture Overview](#1.2).

For API reference, see [API Reference](#4).

---

