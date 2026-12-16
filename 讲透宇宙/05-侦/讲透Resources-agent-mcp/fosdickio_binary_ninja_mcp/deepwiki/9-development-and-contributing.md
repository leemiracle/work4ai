<!-- source: DeepWiki mcp.deepwiki.com · repo fosdickio/binary_ninja_mcp · page 9 Development and Contributing · fetched 2026-11-16 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs_for_llms/bn_docs_plugins.html](docs_for_llms/bn_docs_plugins.html)
- [plugin.json](plugin.json)

</details>



This page provides an overview of how to contribute to the Binary Ninja MCP project. It covers the repository structure, common development tasks, testing workflows, and contribution guidelines. For detailed information about specific development topics, see the child pages: [Development Setup](#9.1), [Plugin Architecture for Developers](#9.2), [Adding New MCP Tools](#9.3), and [Binary Ninja Plugin Development Reference](#9.4).

---

## Repository Structure

The Binary Ninja MCP repository is organized into three primary development areas, each representing a different layer of the system architecture.

```mermaid
graph TB
    Root["binary_ninja_mcp<br/>Repository Root"]
    
    PluginDir["plugin/<br/>Binary Ninja Plugin Layer"]
    PluginInit["__init__.py<br/>BinaryNinjaMCP"]
    PluginServer["mcp_server.py<br/>MCPServer"]
    PluginEndpoints["endpoints.py<br/>BinaryNinjaEndpoints"]
    PluginOps["operations.py<br/>BinaryOperations"]
    PluginConfig["config.py<br/>Config"]
    
    BridgeDir["bridge/<br/>MCP Bridge Layer"]
    BridgePy["binja_mcp_bridge.py<br/>FastMCP server + 64 tools"]
    
    ScriptsDir["scripts/<br/>Setup & Installation"]
    Installer["mcp_client_installer.py"]
    AutoSetup["auto_setup.py"]
    
    DocsDir["docs_for_llms/<br/>LLM Context Documentation"]
    
    ConfigFiles["Configuration Files"]
    PluginJSON["plugin.json<br/>Plugin Metadata"]
    ReqTxt["requirements.txt<br/>Python Dependencies"]
    
    Root --> PluginDir
    Root --> BridgeDir
    Root --> ScriptsDir
    Root --> DocsDir
    Root --> ConfigFiles
    
    PluginDir --> PluginInit
    PluginDir --> PluginServer
    PluginDir --> PluginEndpoints
    PluginDir --> PluginOps
    PluginDir --> PluginConfig
    
    BridgeDir --> BridgePy
    
    ScriptsDir --> Installer
    ScriptsDir --> AutoSetup
    
    ConfigFiles --> PluginJSON
    ConfigFiles --> ReqTxt
```

**Sources:** [README.md:20-25](), [plugin.json:1-21]()

### Key Components

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Plugin Entry Point | `plugin/__init__.py` | Initializes `BinaryNinjaMCP` class, manages server lifecycle, UI integration |
| HTTP Server | `plugin/mcp_server.py` | `MCPServer` class running on port 9009 |
| API Endpoints | `plugin/endpoints.py` | `BinaryNinjaEndpoints` class providing HTTP endpoint handlers |
| Core Operations | `plugin/operations.py` | `BinaryOperations` class implementing Binary Ninja API interactions |
| MCP Bridge | `bridge/binja_mcp_bridge.py` | FastMCP server exposing 64 tools to LLM clients |
| Client Installer | `scripts/mcp_client_installer.py` | Automated MCP client configuration |
| Auto Setup | `scripts/auto_setup.py` | Plugin installation hook for automatic client setup |

**Sources:** [README.md:20-25](), [plugin.json:1-21]()

---

## Development Areas

Contributors can enhance Binary Ninja MCP in several areas, depending on their interests and expertise.

```mermaid
graph LR
    Contribute["Contribution Areas"]
    
    Tools["MCP Tools<br/>bridge/binja_mcp_bridge.py"]
    Plugin["Plugin Features<br/>plugin/*.py"]
    Setup["Installation<br/>scripts/*.py"]
    Docs["Documentation<br/>docs_for_llms/"]
    
    ToolsDetail["Add new analysis capabilities<br/>Enhance existing tools<br/>Improve error handling"]
    PluginDetail["HTTP endpoints<br/>Binary operations<br/>UI integration"]
    SetupDetail["Client detection<br/>Configuration generation<br/>Cross-platform support"]
    DocsDetail["Usage examples<br/>API documentation<br/>LLM context"]
    
    Contribute --> Tools
    Contribute --> Plugin
    Contribute --> Setup
    Contribute --> Docs
    
    Tools --> ToolsDetail
    Plugin --> PluginDetail
    Setup --> SetupDetail
    Docs --> DocsDetail
```

**Sources:** [README.md:212-214]()

### Adding New MCP Tools

The most common contribution area is adding new MCP tools to expose additional Binary Ninja capabilities. Each tool in [bridge/binja_mcp_bridge.py]() corresponds to an HTTP endpoint in [plugin/endpoints.py]() and often requires new methods in [plugin/operations.py](). See [Adding New MCP Tools](#9.3) for detailed guidance.

### Enhancing Plugin Features

Core plugin enhancements involve modifying [plugin/mcp_server.py](), [plugin/endpoints.py](), or [plugin/operations.py](). This includes adding new HTTP endpoints, improving multi-binary management, or extending Binary Ninja API integration.

### Improving Installation and Setup

The automated setup system in [scripts/auto_setup.py]() and [scripts/mcp_client_installer.py]() can be enhanced to support additional MCP clients, improve cross-platform compatibility, or add more robust error handling.

### Documentation Contributions

Documentation improvements help both human developers and LLM clients understand the system. The [docs_for_llms/]() directory contains context documentation for LLM clients, while code comments and docstrings benefit human maintainers.

**Sources:** [README.md:212-214]()

---

## Development Setup Overview

Before contributing, you need a working development environment with Binary Ninja installed and the plugin source code available for modification. The development setup process includes:

1. Cloning the repository
2. Installing Binary Ninja (Commercial or Ultimate for testing automation)
3. Setting up the plugin for development (symlink or manual install)
4. Installing Python dependencies
5. Configuring your IDE or editor

See [Development Setup](#9.1) for complete step-by-step instructions, including IDE configuration for debugging and hot-reloading techniques.

**Sources:** [README.md:27-91](), [docs_for_llms/bn_docs_plugins.html:2633-2641]()

---

## Understanding the Codebase

The system follows a three-tier architecture where each tier has distinct responsibilities. Understanding this architecture is essential for effective contributions.

```mermaid
graph TB
    subgraph "Tier 1: LLM Clients"
        Clients["MCP Clients<br/>Cline, Claude, Cursor, etc."]
    end
    
    subgraph "Tier 2: MCP Bridge"
        BridgeFile["binja_mcp_bridge.py"]
        FastMCP["FastMCP Framework"]
        Tools["64 Tool Definitions"]
        
        BridgeFile --> FastMCP
        BridgeFile --> Tools
    end
    
    subgraph "Tier 3: Binary Ninja Plugin"
        PluginInit2["__init__.py<br/>BinaryNinjaMCP"]
        ServerClass["mcp_server.py<br/>MCPServer<br/>localhost:9009"]
        EndpointsClass["endpoints.py<br/>BinaryNinjaEndpoints"]
        OpsClass["operations.py<br/>BinaryOperations"]
        
        PluginInit2 -->|creates| ServerClass
        ServerClass -->|uses| EndpointsClass
        EndpointsClass -->|delegates to| OpsClass
        OpsClass -->|calls| BNAPI["Binary Ninja API"]
    end
    
    Clients -->|MCP JSON-RPC| BridgeFile
    Tools -->|HTTP requests| ServerClass
    
    style BridgeFile fill:#f9f9f9
    style ServerClass fill:#f9f9f9
    style EndpointsClass fill:#f9f9f9
    style OpsClass fill:#f9f9f9
```

**Sources:** [README.md:20-25]()

### Request Processing Flow

Understanding how a request flows through the system helps identify where to make changes:

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Bridge as binja_mcp_bridge.py<br/>FastMCP Tool
    participant Server as mcp_server.py<br/>MCPServer.do_GET/POST
    participant Endpoints as endpoints.py<br/>BinaryNinjaEndpoints
    participant Ops as operations.py<br/>BinaryOperations
    participant BN as Binary Ninja API
    
    Client->>Bridge: tool_name(args)
    Bridge->>Bridge: _call_server_http(endpoint, params)
    Bridge->>Server: GET/POST /endpoint?params
    Server->>Server: parse_path(), parse query
    Server->>Endpoints: method(param1, param2)
    Endpoints->>Ops: helper_method()
    Ops->>BN: bv.get_function_at()
    BN-->>Ops: Function object
    Ops-->>Endpoints: formatted result
    Endpoints-->>Server: JSON response
    Server-->>Bridge: HTTP response
    Bridge-->>Client: MCP response
```

**Sources:** [README.md:20-25]()

For detailed architectural information, including class relationships and design patterns, see [Plugin Architecture for Developers](#9.2).

---

## Common Development Tasks

### Adding a New MCP Tool

To add a new MCP tool that exposes Binary Ninja functionality:

1. **Define the tool in bridge layer** ([bridge/binja_mcp_bridge.py]())
   - Add `@mcp.tool()` decorated function
   - Implement `_call_server_http()` call to corresponding endpoint

2. **Add HTTP endpoint in plugin** ([plugin/endpoints.py]())
   - Add method to `BinaryNinjaEndpoints` class
   - Parse parameters, call `BinaryOperations` methods
   - Format response as JSON

3. **Implement core logic** ([plugin/operations.py]())
   - Add method to `BinaryOperations` class if needed
   - Use Binary Ninja API to perform operation
   - Handle errors and edge cases

See [Adding New MCP Tools](#9.3) for complete walkthrough with examples.

**Sources:** [README.md:129-181]()

### Modifying HTTP Endpoints

The HTTP server in [plugin/mcp_server.py:1-200]() handles all HTTP requests. The `MCPServer` class extends `http.server.BaseHTTPRequestHandler` and routes requests to `BinaryNinjaEndpoints` methods.

To modify endpoint behavior:

1. Locate the handler method in [plugin/endpoints.py]()
2. Modify parameter parsing, operation calls, or response formatting
3. Test with both direct HTTP requests and MCP bridge calls

Example endpoint structure:
```python
def endpoint_method(self, param1, param2=None):
    """Handler for /endpoint_name"""
    try:
        # Parse and validate parameters
        # Call BinaryOperations methods
        result = self.operations.some_operation(param1, param2)
        return {"status": "success", "data": result}
    except Exception as e:
        return {"status": "error", "message": str(e)}
```

**Sources:** [README.md:182-210]()

### Extending BinaryOperations

The `BinaryOperations` class in [plugin/operations.py]() provides the core Binary Ninja API interactions. When adding new functionality:

1. Add method to `BinaryOperations` class
2. Use `self.current_view` to access the active `BinaryView`
3. Handle cases where no binary is loaded
4. Implement proper error handling
5. Document parameters and return values

Common patterns in `BinaryOperations`:
- Multi-binary management via `register_binary_view()`, `select_binary()`, `list_binaries()`
- Function lookup via `get_function_by_name_or_address()`
- Type system access via `current_view.types`
- String and data variable enumeration

**Sources:** [README.md:129-181]()

---

## Testing Your Changes

### Local Testing Workflow

```mermaid
graph TB
    Edit["Edit Source Code"]
    Reload["Reload Plugin in Binary Ninja"]
    Test["Test via MCP Client or HTTP"]
    Debug["Debug if Needed"]
    Verify["Verify All Use Cases"]
    
    Edit --> Reload
    Reload --> Test
    Test --> Debug
    Debug --> Edit
    Test --> Verify
    Verify -->|Issues Found| Edit
    Verify -->|Success| Commit["Commit Changes"]
    
    style Edit fill:#f9f9f9
    style Test fill:#f9f9f9
    style Verify fill:#f9f9f9
```

**Sources:** [docs_for_llms/bn_docs_plugins.html:2633-2641]()

### Testing Methods

| Method | Use Case | Setup Required |
|--------|----------|----------------|
| Python Console Reload | Quick iteration on Python code | `import importlib; importlib.reload(module)` |
| HTTP Direct | Test endpoints without MCP client | `curl http://localhost:9009/endpoint` |
| MCP Client | End-to-end testing | MCP client configured and running |
| Binary Ninja Headless | Automated testing | Commercial/Ultimate license |

### Hot-Reloading Plugin Code

For rapid development, use the following pattern in Binary Ninja's Python console:

```python
import plugin.operations
import importlib
importlib.reload(plugin.operations)
# Test your changes
```

Note: Some plugin types (Architectures, BinaryViews) cannot be reloaded during a running session and require Binary Ninja restart.

**Sources:** [docs_for_llms/bn_docs_plugins.html:2633-2641]()

### Testing HTTP Endpoints Directly

Test endpoints without going through the MCP bridge:

```bash
# Example: Test decompile endpoint
curl "http://localhost:9009/decompile?name=main"

# Example: Test with POST data
curl -X POST "http://localhost:9009/defineTypes" \
  -H "Content-Type: application/json" \
  -d '{"type_string": "struct MyStruct { int x; int y; };"}'
```

**Sources:** [README.md:182-210]()

### Testing with MCP Clients

End-to-end testing requires:
1. Binary Ninja running with plugin loaded
2. MCP server started (green status indicator)
3. MCP client configured and connected
4. Binary loaded in Binary Ninja

Test by prompting the LLM client to use Binary Ninja MCP tools.

**Sources:** [README.md:92-123]()

---

## Contribution Process

### Workflow Overview

```mermaid
graph LR
    Fork["Fork Repository"]
    Clone["Clone Your Fork"]
    Branch["Create Feature Branch"]
    Develop["Develop & Test"]
    Commit["Commit Changes"]
    Push["Push to Fork"]
    PR["Create Pull Request"]
    Review["Code Review"]
    Merge["Merge to Main"]
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Develop
    Develop --> Commit
    Commit --> Push
    Push --> PR
    PR --> Review
    Review -->|Changes Requested| Develop
    Review -->|Approved| Merge
```

**Sources:** [README.md:212-214]()

### Submission Guidelines

1. **Fork and Clone**: Fork the repository on GitHub and clone your fork locally

2. **Create Branch**: Create a descriptive feature branch
   ```bash
   git checkout -b feature/add-symbol-search-tool
   ```

3. **Develop**: Make your changes following the code structure patterns

4. **Test**: Verify your changes work correctly using local testing methods

5. **Commit**: Write clear commit messages describing your changes
   ```bash
   git commit -m "Add symbol search MCP tool and endpoint"
   ```

6. **Push**: Push your branch to your fork
   ```bash
   git push origin feature/add-symbol-search-tool
   ```

7. **Pull Request**: Create a pull request on GitHub with:
   - Clear description of changes
   - Explanation of testing performed
   - Any relevant issue numbers

**Sources:** [README.md:212-214]()

### Code Style and Standards

- Follow existing code organization patterns
- Use descriptive variable and function names
- Add docstrings to new functions and classes
- Handle errors gracefully with appropriate error messages
- Test edge cases (no binary loaded, invalid parameters, etc.)

### What to Include in Pull Requests

- **Description**: Explain what changes were made and why
- **Testing**: Describe how you tested the changes
- **Documentation**: Update README.md if adding new tools
- **Examples**: Provide usage examples for new features

**Sources:** [README.md:212-214]()

---

## Development Resources

### Binary Ninja Plugin Development

For general Binary Ninja plugin development information beyond the scope of this project, see [Binary Ninja Plugin Development Reference](#9.4). This includes:

- Binary Ninja API documentation
- Plugin architecture concepts
- UI plugin development
- Native plugin development
- Binary Ninja specific debugging techniques

**Sources:** [docs_for_llms/bn_docs_plugins.html:2610-2939]()

### MCP Protocol Resources

- [FastMCP Documentation](https://github.com/jlowin/fastmcp) - Framework used by the bridge layer
- [MCP Specification](https://modelcontextprotocol.io/) - Official Model Context Protocol specification

### Project-Specific Documentation

- [README.md]() - Installation, usage, and capabilities reference
- [plugin.json]() - Plugin metadata and configuration
- Child pages of this section provide detailed development guides

**Sources:** [README.md:1-214]()

---

## Getting Help

When developing Binary Ninja MCP:

- **Issues**: Check existing GitHub issues or create a new one
- **Questions**: Review the README.md and related wiki pages first
- **Code Examples**: Look at existing MCP tools in [bridge/binja_mcp_bridge.py]() for patterns
- **Binary Ninja Help**: Refer to [Binary Ninja Plugin Development Reference](#9.4)

**Sources:** [README.md:212-214]()

---

