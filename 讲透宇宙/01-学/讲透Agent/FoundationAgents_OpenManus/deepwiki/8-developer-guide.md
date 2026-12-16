<!-- source: DeepWiki mcp.deepwiki.com · repo FoundationAgents/OpenManus · page 8 Developer Guide · fetched 2026-11-13 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_zh.md](README_zh.md)
- [app/tool/chart_visualization/README_ja.md](app/tool/chart_visualization/README_ja.md)
- [app/tool/chart_visualization/README_ko.md](app/tool/chart_visualization/README_ko.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This guide provides an overview of OpenManus development concepts and workflows for developers who want to extend, customize, or contribute to the project. It covers the development environment setup, codebase structure, extension mechanisms, and contribution guidelines.

**Scope**: This page provides a high-level overview of development concepts. For detailed instructions on specific tasks, see:
- Development environment setup: [8.1](#8.1)
- Architecture patterns and design principles: [8.2](#8.2)
- Creating custom tools: [8.3](#8.3)
- Creating custom agents: [8.4](#8.4)
- Integration patterns: [8.5](#8.5)

For general system architecture and user-facing documentation, see [System Architecture Overview](#1.2) and [Getting Started](#1.1).

---

## Development Environment Overview

OpenManus requires Python 3.12 and supports two installation methods: conda and uv (recommended for faster dependency resolution). The project uses a configuration-based architecture where behavior is controlled through `config.toml` files.

### Quick Setup Summary

| Component | Requirement | Installation |
|-----------|-------------|--------------|
| Python | 3.12 | `conda create -n open_manus python=3.12` or `uv venv --python 3.12` |
| Dependencies | See requirements.txt | `pip install -r requirements.txt` or `uv pip install -r requirements.txt` |
| Browser Tools (Optional) | Playwright | `playwright install` |
| Data Visualization (Optional) | Node.js ≥18 | See chart_visualization README |
| Configuration | config.toml | Copy from `config/config.example.toml` |

For complete setup instructions including environment variables, development tools, and optional components, see [Development Setup](#8.1).

**Sources**: [README.md:30-90](), [requirements.txt:1-43]()

---

## Codebase Structure

The OpenManus repository is organized into functional modules that separate concerns between agents, tools, configuration, and utilities.

### Directory Organization

```mermaid
graph TB
    Root["OpenManus/"]
    
    subgraph "Entry Points"
        Main["main.py<br/>Manus agent entry"]
        RunMCP["run_mcp.py<br/>MCP agent entry"]
        RunFlow["run_flow.py<br/>Multi-agent flow"]
    end
    
    subgraph "Core Application"
        App["app/"]
        AppAgent["app/agent/<br/>Agent implementations"]
        AppTool["app/tool/<br/>Tool implementations"]
        AppMCP["app/mcp/<br/>MCP client/server"]
        AppSandbox["app/sandbox/<br/>Daytona integration"]
    end
    
    subgraph "Configuration"
        ConfigDir["config/"]
        ConfigToml["config.toml<br/>Runtime config"]
        ConfigExample["config.example.toml<br/>Template"]
        MCPJson["mcp.json<br/>MCP server definitions"]
    end
    
    subgraph "Infrastructure"
        LLMDir["app/llm/<br/>LLM abstraction"]
        ConfigPy["app/config.py<br/>Config singleton"]
        Utils["app/utils/<br/>Utilities"]
    end
    
    Root --> Main
    Root --> RunMCP
    Root --> RunFlow
    Root --> App
    Root --> ConfigDir
    
    App --> AppAgent
    App --> AppTool
    App --> AppMCP
    App --> AppSandbox
    App --> LLMDir
    App --> ConfigPy
    App --> Utils
    
    ConfigDir --> ConfigToml
    ConfigDir --> ConfigExample
    ConfigDir --> MCPJson
```

### Key Module Responsibilities

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `app/agent/` | Agent implementations inheriting from BaseAgent | `base_agent.py`, `tool_call_agent.py`, `manus.py`, `browser_agent.py` |
| `app/tool/` | Tool implementations inheriting from BaseTool | `browser/`, `web_search/`, `python_execute/`, `chart_visualization/` |
| `app/mcp/` | MCP protocol client and server | `mcp_client.py`, `mcp_server.py` |
| `app/sandbox/` | Daytona sandbox integration | `sandbox_tools_base.py`, `sandbox_browser.py`, `sandbox_shell.py` |
| `app/llm/` | Multi-provider LLM abstraction | `llm.py`, `token_counter.py`, `bedrock_adapter.py` |
| `app/config.py` | Configuration singleton and Pydantic models | Config class and settings models |
| `config/` | Configuration files | `config.toml`, `config.example.toml`, `mcp.json` |

**Sources**: Repository structure analysis, [README.md:30-150]()

---

## Development Workflow

The typical development workflow for extending OpenManus involves understanding the architecture, implementing extensions, testing, and submitting contributions.

### Development Lifecycle

```mermaid
graph LR
    Setup["1. Environment Setup<br/>(uv/conda + deps)"]
    Config["2. Configuration<br/>(config.toml)"]
    Study["3. Study Architecture<br/>(inheritance hierarchy)"]
    Implement["4. Implement Extension<br/>(tool or agent)"]
    Test["5. Local Testing<br/>(pytest + manual)"]
    PreCommit["6. Pre-commit Checks<br/>(pre-commit run --all-files)"]
    PR["7. Submit PR<br/>(GitHub)"]
    
    Setup --> Config
    Config --> Study
    Study --> Implement
    Implement --> Test
    Test --> PreCommit
    PreCommit --> PR
    
    Test -.->|Issues| Implement
    PreCommit -.->|Failures| Implement
```

### Development Iteration Pattern

When developing custom tools or agents, the typical iteration pattern follows:

1. **Identify Extension Point**: Determine whether to extend `BaseTool`, `ToolCallAgent`, or integrate via MCP
2. **Implement Interface**: Create class inheriting from base and implement required methods
3. **Register Component**: Add to `ToolCollection` or agent initialization
4. **Update Configuration**: Add settings to `config.toml` if needed
5. **Test Locally**: Run entry point scripts with test prompts
6. **Validate**: Run `pytest` for unit tests and `pre-commit` for code quality

**Sources**: [README.md:151-158]()

---

## Extension Points

OpenManus provides three primary extension mechanisms for developers to add functionality without modifying core code.

### Custom Tools Extension

Tools are the primary mechanism for adding capabilities to agents. All tools inherit from `BaseTool` and implement a standard interface.

```mermaid
graph TB
    Dev["Developer Creates"]
    
    subgraph "Tool Development"
        Inherit["Extend BaseTool<br/>in app/tool/"]
        DefineParams["Define Parameters<br/>(Pydantic model)"]
        ImplExecute["Implement execute()<br/>(async method)"]
        ReturnResult["Return ToolResult<br/>(output, is_error, base64_image)"]
    end
    
    subgraph "Registration"
        AddCollection["Add to ToolCollection<br/>(initialization)"]
        UpdateAgent["Update Agent<br/>(tool availability)"]
    end
    
    subgraph "Usage"
        LLMCall["LLM generates tool call"]
        Execute["Agent executes tool"]
        Memory["Result added to memory"]
    end
    
    Dev --> Inherit
    Inherit --> DefineParams
    DefineParams --> ImplExecute
    ImplExecute --> ReturnResult
    ReturnResult --> AddCollection
    AddCollection --> UpdateAgent
    UpdateAgent --> LLMCall
    LLMCall --> Execute
    Execute --> Memory
```

**Key Classes for Tool Development**:
- `BaseTool`: Abstract base class defining tool interface
- `ToolResult`: Standard return type containing output, error status, and optional image data
- `ToolCollection`: Registry managing available tools for agents

For detailed implementation guide, see [Creating Custom Tools](#8.3).

**Sources**: Architecture diagrams, tool ecosystem analysis

### Custom Agents Extension

Agents orchestrate tools to complete complex tasks. Custom agents extend `ToolCallAgent` or `BaseAgent` with specialized prompts and tool sets.

```mermaid
graph TB
    Dev["Developer Creates"]
    
    subgraph "Agent Development"
        Choose["Choose Base Class<br/>(ToolCallAgent or BaseAgent)"]
        SystemPrompt["Define System Prompt<br/>(_init_system_prompt)"]
        SelectTools["Select Tool Set<br/>(_init_tools)"]
        ImplHooks["Implement Hooks<br/>(optional overrides)"]
    end
    
    subgraph "Registration"
        AddEntry["Add Entry Point<br/>(e.g., run_custom.py)"]
        ConfigOpt["Add Config Options<br/>(config.toml)"]
    end
    
    subgraph "Execution"
        InitAgent["Initialize Agent<br/>(with LLM + tools)"]
        ThinkAct["Think-Act Cycle<br/>(agent loop)"]
        Cleanup["Cleanup Resources<br/>(async context)"]
    end
    
    Dev --> Choose
    Choose --> SystemPrompt
    SystemPrompt --> SelectTools
    SelectTools --> ImplHooks
    ImplHooks --> AddEntry
    AddEntry --> ConfigOpt
    ConfigOpt --> InitAgent
    InitAgent --> ThinkAct
    ThinkAct --> Cleanup
```

**Key Classes for Agent Development**:
- `BaseAgent`: Abstract base with message management and lifecycle
- `ToolCallAgent`: Extends BaseAgent with tool execution framework
- `Manus`, `MCPAgent`, `DataAnalysis`: Example specialized agents
- `Config`: Provides agent-specific configuration sections

For detailed implementation guide, see [Creating Custom Agents](#8.4).

**Sources**: Architecture diagrams, agent hierarchy analysis

### Integration Patterns

Beyond tools and agents, OpenManus supports integration through MCP protocol and sandbox environments.

| Integration Type | Use Case | Implementation |
|------------------|----------|----------------|
| **MCP Client** | Consume remote tools from external MCP servers | `MCPClients` class, `mcp.json` configuration |
| **MCP Server** | Expose OpenManus tools to external systems | `MCPServer` class, FastMCP wrapper |
| **Sandbox Tools** | Execute code in isolated Daytona environments | `SandboxToolsBase`, Daytona API integration |
| **External Services** | Call APIs or spawn subprocesses | Tool implementation with `httpx`, `subprocess` |

For detailed patterns and examples, see [Integration Patterns](#8.5).

**Sources**: MCP architecture diagram, sandbox architecture diagram

---

## Architecture Patterns

OpenManus employs several architectural patterns that developers should understand when extending the system.

### Key Patterns Overview

| Pattern | Implementation | Purpose |
|---------|----------------|---------|
| **Singleton** | `Config` class | Single source of configuration across application |
| **Inheritance Hierarchy** | `BaseAgent` → `ToolCallAgent` → specialized agents | Polymorphic agent behavior |
| **Polymorphism** | `BaseTool` interface | Uniform tool execution |
| **Async/Await** | All agent and tool methods | Non-blocking I/O operations |
| **Context Managers** | `async with` for resources | Automatic cleanup (browser, sandbox, MCP) |
| **Dependency Injection** | LLM and tools passed to agents | Testable, configurable components |

### Configuration Singleton Pattern

```mermaid
graph LR
    subgraph "Application Startup"
        Entry["main.py or run_*.py"]
        ImportConfig["Import config module"]
        Access["Access Config.instance()"]
    end
    
    subgraph "Config Singleton"
        First["First call:<br/>Load config.toml"]
        Parse["Parse TOML"]
        Validate["Pydantic validation"]
        Cache["Cache instance"]
        Subsequent["Subsequent calls:<br/>Return cached"]
    end
    
    subgraph "Configuration Models"
        LLMSettings["LLMSettings"]
        BrowserSettings["BrowserSettings"]
        SandboxSettings["SandboxSettings"]
        MCPSettings["MCPSettings"]
    end
    
    Entry --> ImportConfig
    ImportConfig --> Access
    Access --> First
    First --> Parse
    Parse --> Validate
    Validate --> Cache
    Cache --> Subsequent
    
    Validate --> LLMSettings
    Validate --> BrowserSettings
    Validate --> SandboxSettings
    Validate --> MCPSettings
```

The `Config` class implements lazy initialization, loading configuration only when first accessed. All configuration is validated using Pydantic models at load time.

For detailed architecture patterns including agent hierarchy, tool polymorphism, and async execution, see [Architecture Patterns](#8.2).

**Sources**: Configuration diagram from system architecture

---

## Contributing Guidelines

OpenManus welcomes contributions from the community. Follow these guidelines to ensure smooth integration of your contributions.

### Contribution Process

1. **Fork and Clone**: Fork the repository and clone your fork locally
2. **Create Branch**: Create a feature branch from `main`
3. **Install Pre-commit**: Run `pip install pre-commit && pre-commit install`
4. **Make Changes**: Implement your feature or fix
5. **Test Changes**: Run `pytest` and manual testing
6. **Pre-commit Check**: Run `pre-commit run --all-files` before committing
7. **Submit PR**: Create a pull request with clear description

### Code Quality Standards

OpenManus uses pre-commit hooks to enforce code quality:

```bash
# Install pre-commit hooks (one time)
pip install pre-commit
pre-commit install

# Run checks before committing
pre-commit run --all-files
```

Pre-commit hooks typically include:
- Code formatting (black, isort)
- Linting (flake8, mypy)
- YAML/TOML validation
- Trailing whitespace removal

### Testing Requirements

When contributing code, ensure:
- **Unit Tests**: Add tests for new tools or utility functions in `tests/`
- **Integration Tests**: Test agent workflows with new tools
- **Manual Testing**: Run entry points (`main.py`, `run_mcp.py`) with test scenarios
- **Documentation**: Update relevant wiki pages or docstrings

**Sources**: [README.md:151-158]()

---

## Testing Strategy

OpenManus uses pytest for automated testing and manual testing for agent workflows.

### Test Organization

```mermaid
graph TB
    subgraph "Automated Tests"
        UnitTests["Unit Tests<br/>(tests/)"]
        ToolTests["Tool Tests<br/>(test tool execution)"]
        ConfigTests["Config Tests<br/>(test validation)"]
        UtilTests["Utility Tests<br/>(test helpers)"]
    end
    
    subgraph "Integration Tests"
        AgentTests["Agent Tests<br/>(test agent loops)"]
        MCPTests["MCP Tests<br/>(test client/server)"]
        SandboxTests["Sandbox Tests<br/>(test Daytona integration)"]
    end
    
    subgraph "Manual Tests"
        EntryTests["Entry Point Tests<br/>(main.py scenarios)"]
        FlowTests["Multi-Agent Tests<br/>(run_flow.py scenarios)"]
        MCPManual["MCP Server Tests<br/>(run_mcp.py scenarios)"]
    end
    
    Pytest["pytest command"] --> UnitTests
    Pytest --> ToolTests
    Pytest --> ConfigTests
    Pytest --> UtilTests
    
    Pytest --> AgentTests
    Pytest --> MCPTests
    Pytest --> SandboxTests
    
    Manual["Developer Testing"] --> EntryTests
    Manual --> FlowTests
    Manual --> MCPManual
```

### Running Tests

| Test Type | Command | Purpose |
|-----------|---------|---------|
| All Tests | `pytest` | Run all automated tests |
| Specific Module | `pytest tests/test_module.py` | Test single module |
| With Coverage | `pytest --cov=app` | Generate coverage report |
| Async Tests | Requires `pytest-asyncio` | Test async agent/tool methods |

**Dependencies**: The project includes `pytest~=8.3.5` and `pytest-asyncio~=0.25.3` in requirements.

**Sources**: [requirements.txt:28-29]()

---

## Development Resources

### Repository Structure Reference

Key files for developers to review:

| File | Purpose |
|------|---------|
| `app/agent/base_agent.py` | Base agent implementation and lifecycle |
| `app/agent/tool_call_agent.py` | Tool execution framework |
| `app/tool/base_tool.py` | Tool interface definition |
| `app/llm/llm.py` | LLM abstraction layer |
| `app/config.py` | Configuration system |
| `config/config.example.toml` | Configuration template and documentation |

### Community and Support

- **GitHub Issues**: Bug reports and feature requests
- **Pull Requests**: Code contributions
- **Discord**: Community discussion at https://discord.gg/DYn29wFk9z
- **Email**: Contact maintainers at mannaandpoem@gmail.com

### Related Documentation

For specific development tasks, refer to these child pages:
- **[8.1] Development Setup**: Detailed environment setup, dependencies, and development tools
- **[8.2] Architecture Patterns**: Deep dive into design patterns and architectural decisions
- **[8.3] Creating Custom Tools**: Step-by-step guide for implementing tools
- **[8.4] Creating Custom Agents**: Tutorial for building specialized agents
- **[8.5] Integration Patterns**: MCP integration, sandbox usage, and external service patterns

**Sources**: [README.md:151-165]()

---

