<!-- source: DeepWiki mcp.deepwiki.com · repo goldmansachs/gs-quant · page 2 Getting Started · fetched 2026-11-12 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/README.md](.claude/skills/README.md)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [gs_quant/api/gs/countries.py](gs_quant/api/gs/countries.py)
- [gs_quant/api/gs/risk.py](gs_quant/api/gs/risk.py)
- [gs_quant/api/risk.py](gs_quant/api/risk.py)
- [gs_quant/config.ini](gs_quant/config.ini)
- [gs_quant/config/utils.py](gs_quant/config/utils.py)
- [gs_quant/markets/screens.py](gs_quant/markets/screens.py)
- [gs_quant/mcp/README.md](gs_quant/mcp/README.md)
- [gs_quant/mcp/__init__.py](gs_quant/mcp/__init__.py)
- [gs_quant/mcp/__main__.py](gs_quant/mcp/__main__.py)
- [gs_quant/mcp/client.py](gs_quant/mcp/client.py)
- [gs_quant/mcp/config.py](gs_quant/mcp/config.py)
- [gs_quant/mcp/dependencies.py](gs_quant/mcp/dependencies.py)
- [gs_quant/mcp/middleware.py](gs_quant/mcp/middleware.py)
- [gs_quant/session.py](gs_quant/session.py)
- [versioneer.py](versioneer.py)

</details>



This document walks through the initial setup, environment configuration, authentication workflows, and development standards for `gs-quant`. It provides the technical foundation for interacting with the Goldman Sachs Marquee platform.

## Installation

`gs-quant` requires Python 3.9 or greater [README.md:13-13](). It is distributed via PyPI and can be installed using the standard package manager.

```bash
pip install gs-quant
```

For developers contributing to the library or running the full test suite, additional dependencies are required:
```bash
pip install gs-quant[test]
```

Sources: [README.md:11-20](), [.gitlab-ci.yml:40-40]()

## Environment Configuration

The library uses a `config.ini` file to manage environment-specific endpoints. This allows the same code to point to different stages of the Marquee infrastructure by simply changing the `Environment` enum.

### Configuration Structure
The configuration defines several key domains for each environment [gs_quant/config.ini:1-27]():
*   **AppDomain**: The primary API gateway (e.g., `https://api.gs.com`).
*   **AuthURL**: The OAuth2 token endpoint (e.g., `https://idfs.gs.com/as/token.oauth2`).
*   **MdsDomainEast / MdsWebDomain**: Specific endpoints for Market Data Services.

### Environment Selection
Environments are defined by the `Environment` enum in `gs_quant.session.py` [gs_quant/session.py:57-61]():
*   `Environment.PROD`: Production environment.
*   `Environment.QA`: Quality Assurance/Testing environment.
*   `Environment.DEV`: Internal development environment.

Sources: [gs_quant/config.ini:1-27](), [gs_quant/session.py:56-61]()

## Authentication with GsSession

`GsSession` is the central class for managing the lifecycle of an API connection. It handles OAuth2 credential exchange, token refreshing, and provides the transport layer for all API clients.

### Session Initialization
The standard way to initialize a global session is via the `GsSession.use()` method:

```python
from gs_quant.session import GsSession, Environment

GsSession.use(
    Environment.PROD,
    client_id='YOUR_CLIENT_ID',
    client_secret='YOUR_CLIENT_SECRET',
    application='my-analytics-app'
)
```

### Internal Implementation
When a session is initialized, it configures a `CustomHttpAdapter` [gs_quant/session.py:63-83]() which uses a specialized `ssl_context` to handle secure connections and certificate verification via `certifi` [gs_quant/session.py:76-76]().

The session exposes two interfaces for making requests:
1.  **Synchronous**: Accessible via `GsSession.current.sync` (returns `_SyncSessionAPI`) [gs_quant/session.py:91-186]().
2.  **Asynchronous**: Accessible via `GsSession.current.async_` (returns `_AsyncSessionAPI`) [gs_quant/session.py:188-285]().

### Request Flow Diagram
The following diagram illustrates how a high-level API call (e.g., `GsCountryApi`) flows through the `GsSession` transport layer.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant API as "GsCountryApi"
    participant Session as "GsSession (current)"
    participant Sync as "_SyncSessionAPI"
    participant Auth as "OAuth2 Handler"
    participant GS as "Goldman Sachs API"

    User->>API: get_country('US')
    API->>Session: current.sync.get('/countries/US')
    Session->>Sync: get(...)
    Sync->>Session: _get(...)
    Note over Session: Check Token Validity
    alt Token Expired
        Session->>Auth: _authenticate()
        Auth->>GS: POST /as/token.oauth2
        GS-->>Auth: Access Token
    end
    Session->>GS: GET /v1/countries/US (with Bearer Token)
    GS-->>Session: JSON Response
    Session-->>User: Country Object (Deserialized)
```

Sources: [gs_quant/session.py:91-285](), [gs_quant/api/gs/countries.py:36-38]()

## Development and Test Suite

### Running Tests
The project uses `pytest` for its test suite. Tests are located in the `gs_quant/test` directory.

To run the tests locally:
```bash
export PYTHONPATH=.
pytest gs_quant/test
```

The CI/CD pipeline runs tests against multiple Python versions (e.g., Python 3.10) using a RHEL8-based image [ .gitlab-ci.yml:31-33]().

### Code Style
The project follows **PEP 8** standards [CONTRIBUTING.md:55-56](). 
*   **Copyright Headers**: Every modified file must contain the Apache 2.0 header and a copyright line [CONTRIBUTING.md:34-38]().
*   **DCO**: Contributors must submit a Developer Certificate of Origin (DCO) before their first pull request [CONTRIBUTING.md:59-82]().

Sources: [CONTRIBUTING.md:25-56](), [.gitlab-ci.yml:31-47]()

## CI/CD and Publishing Workflow

The library uses GitLab CI for automated testing and publishing.

### Pipeline Stages
1.  **test**: Executes the `pytest` suite [ .gitlab-ci.yml:16-16]().
2.  **clmscan**: Scans for license compliance and security vulnerabilities [ .gitlab-ci.yml:17-17]().
3.  **etch_upload**: Handles the publishing of artifacts to internal and external repositories [ .gitlab-ci.yml:18-18]().

### Internal vs External Publishing
Internal builds are published to a private PyPI mirror at `pypi.site.gs.com` [ .gitlab-ci.yml:11-12](). External releases are pushed to PyPI after passing internal compliance checks.

Sources: [.gitlab-ci.yml:1-47]()

## MCP Server and Skills (Experimental)

`gs-quant` now includes an experimental Model Context Protocol (MCP) server that exposes quantitative tools to LLM agents.

### Server Setup
The server can be started using the `gs_quant.mcp` module. It supports two authentication modes:
*   **local**: Uses a single set of credentials for all requests [gs_quant/mcp/README.md:122-127]().
*   **passthrough**: Forwards user authentication (cookies/JWT) from the client [gs_quant/mcp/README.md:136-148]().

```bash
python -m gs_quant.mcp server --auth local --client-id $ID --client-secret $SECRET
```

### Code Entity Association (MCP)
This diagram maps the MCP server concepts to the underlying code implementation.

```mermaid
graph TD
    subgraph "MCP Server (gs_quant.mcp)"
        CLI["__main__.py (Typer CLI)"]
        Config["McpServiceConfig (config.py)"]
        Server["FastMCP Server"]
        Middleware["Auth Middleware (middleware.py)"]
    end

    subgraph "Core Integration"
        Tools["mcp_tool (tools.py)"]
        Deps["depends_user_session (dependencies.py)"]
        Sess["GsSession (session.py)"]
    end

    CLI --> Config
    CLI --> Server
    Server --> Middleware
    Middleware --> Sess
    Tools --> Deps
    Deps --> Sess
```

Sources: [gs_quant/mcp/README.md:1-150](), [gs_quant/mcp/__main__.py:91-153](), [gs_quant/mcp/dependencies.py:1-20]()

---

