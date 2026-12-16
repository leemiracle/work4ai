<!-- source: DeepWiki mcp.deepwiki.com · repo tadata-org/fastapi_mcp · page 10 Migration and Upgrade Guide · fetched 2026-11-19 -->

# Migration and Upgrade Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document guides users through breaking changes and migration paths between different versions of fastapi-mcp. It covers major API changes, deprecated features, and the recommended upgrade process.

For information about current configuration options, see [Configuration](#3). For deployment patterns using the latest API, see [Deployment Patterns](#4).

---

## Version History Overview

The fastapi-mcp library has undergone significant architectural evolution to provide a more FastAPI-native, efficient, and flexible integration with the Model Context Protocol. The following timeline shows the major versions and their key characteristics:

```mermaid
timeline
    title fastapi-mcp Version Evolution
    section 0.1.x
        Code Generation Era : CLI-based tool generation : Separate generated code
    section 0.2.0
        Class-Based API : FastApiMCP class introduced : Runtime integration : Endpoint filtering added
    section 0.3.0
        ASGI Transport : Direct ASGI communication : base_url removed : OAuth support added
    section 0.4.0
        HTTP Transport : Streamable HTTP (recommended) : mount() deprecated : Stateful sessions
```

**Sources:** [CHANGELOG.md:1-174](), [pyproject.toml:7]()

---

## Breaking Changes Summary

The following table summarizes all breaking changes across versions:

| Version | Breaking Change | Impact | Migration Effort |
|---------|----------------|--------|------------------|
| 0.4.0 | `mount()` deprecated, use `mount_http()` or `mount_sse()` | High - affects all deployments | Low - simple method rename |
| 0.3.0 | `base_url` parameter removed | Medium - affects explicit URL configs | Low - remove parameter |
| 0.2.0 | Function-based API removed (`add_mcp_server`, etc.) | High - complete API change | High - full code rewrite |
| 0.2.0 | Custom tools via `@mcp.tool()` removed | Medium - affects custom tool users | Medium - alternative approaches |
| 0.1.2 | CLI code generation removed | High - complete paradigm shift | High - migration to runtime integration |

**Sources:** [CHANGELOG.md:8-103]()

---

## Migration from 0.1.x to 0.2.0

Version 0.2.0 represented a fundamental shift from a code generation tool to a runtime integration library. This was the most significant breaking change in the project's history.

### Architectural Change

```mermaid
graph LR
    subgraph "0.1.x Architecture"
        CLI["CLI Tool<br/>fastapi-mcp generate"]
        Generated["Generated MCP Server Code"]
        Deploy["Separate Deployment"]
        CLI --> Generated
        Generated --> Deploy
    end
    
    subgraph "0.2.0+ Architecture"
        FastAPIApp["FastAPI Application"]
        FastApiMCPClass["FastApiMCP Class"]
        MountMethod["mount() Method"]
        Runtime["Runtime Integration"]
        FastAPIApp --> FastApiMCPClass
        FastApiMCPClass --> MountMethod
        MountMethod --> Runtime
    end
    
    style FastApiMCPClass fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Sources:** [CHANGELOG.md:81-105](), [CHANGELOG.md:137-153]()

### Code Migration Example

**Before (0.1.x):**
```bash
# Generate MCP server code
fastapi-mcp generate app:app --output mcp_server.py

# Run generated server separately
fastapi-mcp run mcp_server.py
```

**After (0.2.0+):**
```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()

# Create MCP instance
mcp = FastApiMCP(app)

# Mount to app
mcp.mount()
```

### Removed Features

The following features were removed in 0.2.0:

| Removed Feature | 0.1.x Usage | 0.2.0+ Alternative |
|-----------------|-------------|-------------------|
| CLI commands | `fastapi-mcp generate/run/install` | Use `FastApiMCP` class directly |
| Code generation | Generated separate files | Runtime integration |
| `add_mcp_server()` | Function-based API | `FastApiMCP(app)` class instantiation |
| `create_mcp_server()` | Function-based API | `FastApiMCP(app)` class instantiation |
| `@mcp.tool()` decorator | Custom tool registration | Use FastAPI endpoints exclusively |

**Sources:** [CHANGELOG.md:102-105](), [CHANGELOG.md:151-153]()

### Migration Steps

1. **Remove CLI dependencies**: Uninstall any CLI-based workflows
2. **Update imports**: Change to `from fastapi_mcp import FastApiMCP`
3. **Refactor initialization**: Replace function calls with class instantiation
4. **Convert custom tools**: Move custom tool logic to FastAPI endpoints
5. **Update deployment**: Deploy as single application instead of separate services

**Sources:** [CHANGELOG.md:81-105]()

---

## Migration from 0.2.x to 0.3.0

Version 0.3.0 introduced ASGI transport by default, eliminating the need for explicit `base_url` configuration and improving performance through direct ASGI communication.

### Transport Layer Evolution

```mermaid
graph TB
    subgraph "0.2.x Transport"
        BaseURL["base_url parameter<br/>required"]
        HTTPClient["HTTP Client<br/>External requests"]
        FastAPI_Old["FastAPI App"]
        BaseURL --> HTTPClient
        HTTPClient -->|"HTTP calls"| FastAPI_Old
    end
    
    subgraph "0.3.0+ Transport"
        NoBaseURL["No base_url needed"]
        ASGITransport["ASGITransport<br/>httpx.AsyncClient"]
        FastAPI_New["FastAPI App"]
        NoBaseURL --> ASGITransport
        ASGITransport -->|"Direct ASGI calls"| FastAPI_New
    end
```

**Sources:** [CHANGELOG.md:66-79](), [README.md:44](), [README.md:93]()

### Code Migration Example

**Before (0.2.x):**
```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()

# base_url was required
mcp = FastApiMCP(app, base_url="http://localhost:8000")
mcp.mount()
```

**After (0.3.0+):**
```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()

# base_url removed - uses ASGI transport by default
mcp = FastApiMCP(app)
mcp.mount()
```

### Custom HTTP Client Configuration

If you need custom HTTP client configuration (e.g., custom base URL for separate deployment), use the `http_client` parameter:

**After (0.3.0+) with custom client:**
```python
import httpx
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()

# Custom HTTP client for separate deployment
custom_client = httpx.AsyncClient(
    base_url="https://api.example.com",
    timeout=30.0
)

mcp = FastApiMCP(app, http_client=custom_client)
mcp.mount()
```

For more details, see [HTTP Client Configuration](#3.4) and [Separate-App Deployment](#4.2).

### New Features in 0.3.0+

- **OAuth 2.1 Support**: Added `AuthConfig` and `OAuthMetadata` for MCP-compliant authentication
- **HTTP Header Forwarding**: Pass authentication headers from MCP clients to FastAPI endpoints
- **Improved Timeout Handling**: Default timeout increased from 5 to 10 seconds

**Sources:** [CHANGELOG.md:66-79](), [CHANGELOG.md:56-65]()

### Migration Checklist

- [ ] Remove `base_url` parameter from `FastApiMCP` initialization
- [ ] If using separate deployment, configure `http_client` with custom `AsyncClient`
- [ ] Test that ASGI transport works with your FastAPI dependencies
- [ ] Consider adding OAuth configuration if using authentication (see [Authentication Configuration](#3.3))

**Sources:** [CHANGELOG.md:74-75]()

---

## Migration from 0.3.x to 0.4.0

Version 0.4.0 introduced HTTP transport as the recommended approach, following the MCP specification that positions HTTP as the standard transport protocol. The `mount()` method is deprecated in favor of explicit transport methods.

### Transport Method Deprecation

```mermaid
graph TD
    subgraph "0.3.x API"
        Mount_Old["mount()<br/>(SSE transport)"]
        SSE_Old["SSE Endpoint<br/>/sse"]
        Mount_Old --> SSE_Old
    end
    
    subgraph "0.4.0+ API"
        Mount_HTTP["mount_http()<br/>(Recommended)"]
        Mount_SSE["mount_sse()<br/>(Legacy)"]
        Mount_Deprecated["mount()<br/>(⚠️ Deprecated)"]
        
        HTTP_Endpoint["HTTP Endpoint<br/>/mcp"]
        SSE_Endpoint["SSE Endpoint<br/>/sse"]
        
        Mount_HTTP --> HTTP_Endpoint
        Mount_SSE --> SSE_Endpoint
        Mount_Deprecated -.->|"Still works"| SSE_Endpoint
    end
    
    style Mount_Deprecated fill:#ffcccc,stroke:#ff0000,stroke-width:2px
    style Mount_HTTP fill:#ccffcc,stroke:#00aa00,stroke-width:2px
```

**Sources:** [CHANGELOG.md:8-20](), [README.md:78]()

### Code Migration Example

**Before (0.3.x):**
```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()
mcp = FastApiMCP(app)

# Old way - SSE transport
mcp.mount()
```

**After (0.4.0+) - Recommended:**
```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()
mcp = FastApiMCP(app)

# New way - HTTP transport (recommended)
mcp.mount_http()
```

**After (0.4.0+) - Legacy SSE:**
```python
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

app = FastAPI()
mcp = FastApiMCP(app)

# Explicit SSE transport for backward compatibility
mcp.mount_sse()
```

### Transport Comparison

| Feature | HTTP (`mount_http()`) | SSE (`mount_sse()`) |
|---------|----------------------|---------------------|
| **Status** | ✅ Recommended | 🔄 Legacy/Compatibility |
| **Protocol** | Streamable HTTP | Server-Sent Events |
| **Endpoint** | `/mcp` | `/sse` |
| **Session Management** | `StreamableHTTPSessionManager` | `MemoryObjectSendStream` |
| **MCP Spec Alignment** | Standard | Backward compatible |
| **Client Support** | Modern MCP clients, LLMs | Older MCP clients |
| **Statefulness** | ✅ Stateful sessions | ✅ Stateful sessions |

**Sources:** [CHANGELOG.md:8-20](), [README.md:81]()

### New Features in 0.4.0

Both transport methods now support **stateful session management**, allowing for:
- Persistent session state across tool calls
- Better resource management
- Session-specific context

For detailed transport information, see [HTTP Transport (Recommended)](#5.1) and [SSE Transport (Legacy)](#5.2).

### Migration Checklist

- [ ] Replace `mcp.mount()` with `mcp.mount_http()` (recommended) or `mcp.mount_sse()` (legacy)
- [ ] Update client configurations to use `/mcp` endpoint for HTTP transport
- [ ] If using SSE transport explicitly, verify `/sse` endpoint still works
- [ ] Test stateful session behavior with your application
- [ ] Plan for eventual removal of `mount()` method in future versions

**Sources:** [CHANGELOG.md:14-15]()

---

## Deprecation Timeline

```mermaid
gantt
    title Deprecation and Removal Schedule
    dateFormat YYYY-MM
    axisFormat %Y-%m
    
    section mount()
    Introduced & Working :2024-03, 2024-11
    Deprecated :milestone, 2024-11, 0d
    Still Functional :2024-11, 2025-06
    Planned Removal :milestone, 2025-06, 0d
    
    section base_url
    Introduced & Working :2024-03, 2024-09
    Removed :crit, milestone, 2024-09, 0d
    
    section Function API
    Introduced & Working :2024-03, 2024-07
    Removed :crit, milestone, 2024-07, 0d
    
    section CLI Tools
    Introduced & Working :2024-03, 2024-06
    Removed :crit, milestone, 2024-06, 0d
```

**Sources:** [CHANGELOG.md:1-174]()

### Currently Deprecated

| Feature | Deprecated In | Removal Timeline | Alternative |
|---------|--------------|------------------|-------------|
| `mount()` | 0.4.0 | Future version (TBD) | `mount_http()` or `mount_sse()` |

### Previously Removed

| Feature | Removed In | Reason |
|---------|-----------|--------|
| `base_url` parameter | 0.3.0 | ASGI transport eliminates need |
| Function-based API | 0.2.0 | Class-based API more flexible |
| CLI tools | 0.1.2 | Runtime integration replaces code generation |
| Custom `@mcp.tool()` decorator | 0.2.0 | Use FastAPI endpoints instead |

**Sources:** [CHANGELOG.md:74-75](), [CHANGELOG.md:102-105]()

---

## Forward Compatibility Guidelines

To minimize migration effort in future upgrades, follow these best practices:

### Use Explicit Transport Methods

```python
# ✅ Good - explicit and future-proof
mcp.mount_http()

# ⚠️ Avoid - deprecated
mcp.mount()
```

### Pin Dependency Versions

In `pyproject.toml` or `requirements.txt`:

```toml
# Pin to minor version for stability
dependencies = [
    "fastapi-mcp>=0.4.0,<0.5.0"
]
```

### Monitor Changelog

Check the [CHANGELOG.md]() file regularly for:
- New deprecation notices
- Breaking changes in upcoming versions
- New features and migration paths

**Sources:** [CHANGELOG.md:1-174](), [pyproject.toml:28-39]()

### Test with Upcoming Versions

Use dependency ranges to test pre-release versions:

```bash
# Install latest version including pre-releases
uv add fastapi-mcp --prerelease=allow
```

### Use Type Hints

The library provides complete type hints. Enable type checking to catch API changes early:

```bash
mypy your_code.py
```

**Sources:** [pyproject.toml:43]()

---

## Version-Specific Configuration Changes

### Authentication Configuration Evolution

```mermaid
graph LR
    subgraph "0.1.x - 0.2.x"
        NoAuth["No built-in auth"]
    end
    
    subgraph "0.3.0+"
        AuthConfig["AuthConfig class"]
        OAuth["OAuthMetadata"]
        HTTPRequestInfo["HTTPRequestInfo"]
        
        AuthConfig --> OAuth
        AuthConfig --> HTTPRequestInfo
    end
    
    subgraph "0.3.1+"
        HeaderForward["Configurable header forwarding"]
        AuthConfig --> HeaderForward
    end
```

**Version 0.3.0** introduced:
- `AuthConfig` class for OAuth 2.1 configuration
- `OAuthMetadata` for client registration
- `HTTPRequestInfo` for passing request context

**Version 0.3.1** added:
- Configurable HTTP header forwarding

**Version 0.3.6** improved:
- Configurable HTTP header forwarding with more options

For current authentication setup, see [Authentication Configuration](#3.3).

**Sources:** [CHANGELOG.md:56-65](), [CHANGELOG.md:29-35]()

### Endpoint Filtering Evolution

```mermaid
graph TB
    subgraph "0.1.x"
        NoFilter["No filtering<br/>All endpoints exposed"]
    end
    
    subgraph "0.2.0+"
        Include["include_operations<br/>include_tags"]
        Exclude["exclude_operations<br/>exclude_tags"]
    end
```

**Version 0.2.0** introduced endpoint filtering:
- `include_operations`: Whitelist by operation ID
- `exclude_operations`: Blacklist by operation ID
- `include_tags`: Whitelist by FastAPI tags
- `exclude_tags`: Blacklist by FastAPI tags

For current filtering options, see [Endpoint Filtering](#3.1).

**Sources:** [CHANGELOG.md:92-97]()

---

## Upgrade Process Recommendation

Follow this systematic approach when upgrading:

### 1. Review Changes
```bash
# Check changelog for your version range
git log v0.3.0..v0.4.0 CHANGELOG.md
```

### 2. Update Dependencies
```bash
# Using uv (recommended)
uv add fastapi-mcp@0.4.0

# Using pip
pip install --upgrade fastapi-mcp==0.4.0
```

### 3. Run Tests
```bash
# Run your test suite
pytest tests/

# Check for deprecation warnings
pytest tests/ -W default
```

### 4. Update Code
Apply changes based on version-specific migration sections above.

### 5. Verify Deployment
Test in staging environment before production deployment.

**Sources:** [README.md:53-63](), [pyproject.toml:70-73]()

---

## Getting Help

If you encounter issues during migration:

1. **Check the Changelog**: [CHANGELOG.md]() documents all changes
2. **Review Examples**: The [examples directory](https://github.com/tadata-org/fastapi_mcp/tree/main/examples) shows current patterns
3. **Join the Community**: [MCParty Slack](https://join.slack.com/t/themcparty/shared_invite/zt-30yxr1zdi-2FG~XjBA0xIgYSYuKe7~Xg)
4. **Open an Issue**: [GitHub Issues](https://github.com/tadata-org/fastapi_mcp/issues)

**Sources:** [README.md:106-108](), [pyproject.toml:58]()

---

## Summary

The fastapi-mcp library has evolved significantly:

- **0.1.x → 0.2.0**: Paradigm shift from code generation to runtime integration
- **0.2.x → 0.3.0**: Performance improvement with ASGI transport
- **0.3.x → 0.4.0**: Alignment with MCP specification via HTTP transport

Current best practices:
- Use `FastApiMCP` class-based API
- Use `mount_http()` for new deployments
- Use `mount_sse()` only for legacy client compatibility
- Leverage ASGI transport for performance
- Configure authentication via `AuthConfig`

**Sources:** [CHANGELOG.md:1-174](), [README.md:66-98]()