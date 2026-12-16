<!-- source: DeepWiki mcp.deepwiki.com · repo bokeh/bokeh · page 4 Bokeh Server · fetched 2026-11-19 -->

# Bokeh Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [conda/environment-release-build.yml](conda/environment-release-build.yml)
- [conda/environment-test-3.10.yml](conda/environment-test-3.10.yml)
- [conda/environment-test-3.11.yml](conda/environment-test-3.11.yml)
- [conda/environment-test-3.12.yml](conda/environment-test-3.12.yml)
- [conda/environment-test-3.13.yml](conda/environment-test-3.13.yml)
- [conda/environment-test-3.14.yml](conda/environment-test-3.14.yml)
- [conda/environment-test-core.yml](conda/environment-test-core.yml)
- [conda/environment-test-downstream.yml](conda/environment-test-downstream.yml)
- [conda/environment-test-minimal-deps.yml](conda/environment-test-minimal-deps.yml)
- [docs/bokeh/source/_images/examples/server/app/population.png](docs/bokeh/source/_images/examples/server/app/population.png)
- [docs/bokeh/source/_images/examples/server/app/population@2x.png](docs/bokeh/source/_images/examples/server/app/population@2x.png)
- [docs/bokeh/source/_templates/sections/footer.html](docs/bokeh/source/_templates/sections/footer.html)
- [docs/bokeh/source/docs/dev_guide/bokehjs.rst](docs/bokeh/source/docs/dev_guide/bokehjs.rst)
- [docs/bokeh/source/docs/dev_guide/documentation.rst](docs/bokeh/source/docs/dev_guide/documentation.rst)
- [docs/bokeh/source/docs/dev_guide/python.rst](docs/bokeh/source/docs/dev_guide/python.rst)
- [docs/bokeh/source/docs/dev_guide/setup.rst](docs/bokeh/source/docs/dev_guide/setup.rst)
- [docs/bokeh/source/docs/dev_guide/testing.rst](docs/bokeh/source/docs/dev_guide/testing.rst)
- [docs/bokeh/source/docs/dev_guide/writing_tests.rst](docs/bokeh/source/docs/dev_guide/writing_tests.rst)
- [docs/bokeh/source/docs/first_steps/first_steps_7.rst](docs/bokeh/source/docs/first_steps/first_steps_7.rst)
- [docs/bokeh/source/docs/gallery.json](docs/bokeh/source/docs/gallery.json)
- [docs/bokeh/source/docs/gallery.rst](docs/bokeh/source/docs/gallery.rst)
- [docs/bokeh/source/docs/user_guide/advanced/compat.rst](docs/bokeh/source/docs/user_guide/advanced/compat.rst)
- [docs/bokeh/source/docs/user_guide/output/export.rst](docs/bokeh/source/docs/user_guide/output/export.rst)
- [docs/bokeh/source/docs/user_guide/output/jupyter.rst](docs/bokeh/source/docs/user_guide/output/jupyter.rst)
- [examples/output/jupyter/ipywidgets/README.md](examples/output/jupyter/ipywidgets/README.md)
- [examples/plotting/customjs_expr.py](examples/plotting/customjs_expr.py)
- [examples/plotting/filtering.py](examples/plotting/filtering.py)
- [examples/server/app/README.md](examples/server/app/README.md)
- [pyproject.toml](pyproject.toml)
- [src/bokeh/document/__init__.py](src/bokeh/document/__init__.py)
- [src/bokeh/plotting/__init__.py](src/bokeh/plotting/__init__.py)
- [src/bokeh/sampledata/__init__.py](src/bokeh/sampledata/__init__.py)
- [src/bokeh/server/util.py](src/bokeh/server/util.py)
- [src/bokeh/server/views/app_index.html](src/bokeh/server/views/app_index.html)
- [src/bokeh/server/views/ws.py](src/bokeh/server/views/ws.py)
- [tests/codebase/test_code_quality.py](tests/codebase/test_code_quality.py)
- [tests/codebase/test_no_request_host.py](tests/codebase/test_no_request_host.py)
- [tests/unit/bokeh/server/test_util.py](tests/unit/bokeh/server/test_util.py)
- [tests/unit/bokeh/server/views/test_ws.py](tests/unit/bokeh/server/views/test_ws.py)

</details>



The Bokeh Server is a Tornado-based application server that enables Python callbacks and real-time interactivity in Bokeh visualizations. It maintains bidirectional WebSocket connections between browser clients and Python, allowing plot updates in response to UI events, streaming data, and custom Python logic. This document covers the server's architecture, connection lifecycle, and security model.

For information about embedding Bokeh content in HTML files without a server, see [Embedding and Output](#3.5). For information about general output options including Jupyter notebooks, see the User Guide documentation.

## Architecture Overview

The Bokeh Server consists of several key layers that work together to enable Python-driven interactivity:

```mermaid
graph TB
    subgraph "Client Layer"
        Browser["Browser Client<br/>(BokehJS)"]
    end
    
    subgraph "Tornado Application Layer"
        BokehTornado["BokehTornado<br/>Main application"]
        HTTPServer["HTTPServer<br/>Static files & apps"]
        WSEndpoint["/ws endpoint"]
    end
    
    subgraph "Connection Layer"
        WSHandler["WSHandler<br/>WebSocket handler"]
        AuthRequestHandler["AuthRequestHandler<br/>Authentication base"]
        ProtocolHandler["ProtocolHandler<br/>Message handling"]
    end
    
    subgraph "Session Layer"
        ServerConnection["ServerConnection<br/>Client connection"]
        Session["Session<br/>Document container"]
        ApplicationContext["ApplicationContext<br/>App management"]
    end
    
    subgraph "Protocol Layer"
        Protocol["Protocol<br/>Message definitions"]
        Receiver["Receiver<br/>Fragment assembly"]
        Messages["Messages<br/>ACK, PATCH-DOC, etc"]
    end
    
    Browser -->|"WebSocket"| WSEndpoint
    WSEndpoint --> WSHandler
    WSHandler --|"inherits"| AuthRequestHandler
    WSHandler --> ProtocolHandler
    WSHandler --> ServerConnection
    ServerConnection --> Session
    Session --> ApplicationContext
    ProtocolHandler --> Protocol
    Protocol --> Receiver
    Protocol --> Messages
    BokehTornado --> HTTPServer
    BokehTornado --> WSEndpoint
```

**Sources:** [src/bokeh/server/views/ws.py:1-362](), [tests/unit/bokeh/server/views/test_ws.py:1-168](), [pyproject.toml:19]()

## Core Components

### Tornado Application (BokehTornado)

The server runs on Tornado, an asynchronous Python web framework. The `BokehTornado` class is the main application that manages:

- **HTTP routes** for serving static files and application pages
- **WebSocket endpoints** at `/ws` for real-time communication
- **Application contexts** that instantiate Bokeh applications
- **Allowed origin lists** for WebSocket security

The application is configured with parameters including `extra_websocket_origins` to control which domains can connect, `sign_sessions` for token security, and `secret_key` for signing.

**Sources:** [tests/unit/bokeh/server/views/test_ws.py:137-142](), [src/bokeh/server/views/ws.py:111-122]()

### WebSocket Handler (WSHandler)

The `WSHandler` class in [src/bokeh/server/views/ws.py:65-362]() handles WebSocket connections from clients:

```mermaid
graph TB
    WSHandler["WSHandler"]
    
    subgraph "Initialization"
        Init["__init__<br/>receiver, handler, connection<br/>write_lock, token"]
    end
    
    subgraph "Connection Lifecycle"
        SelectSubprotocol["select_subprotocol<br/>Extract token"]
        CheckOrigin["check_origin<br/>Validate origin"]
        Open["open<br/>Verify token & create connection"]
        AsyncOpen["_async_open<br/>Create session, protocol, ACK"]
    end
    
    subgraph "Message Handling"
        OnMessage["on_message<br/>Process fragments"]
        Receive["_receive<br/>Assemble messages"]
        Handle["_handle<br/>Execute handler"]
        Schedule["_schedule<br/>Send responses"]
    end
    
    subgraph "Utilities"
        SendMessage["send_message<br/>Send to client"]
        WriteMessage["write_message<br/>Locked write"]
        OnPong["on_pong<br/>Ping response"]
        OnClose["on_close<br/>Cleanup"]
    end
    
    WSHandler --> Init
    WSHandler --> SelectSubprotocol
    WSHandler --> CheckOrigin
    WSHandler --> Open
    Open --> AsyncOpen
    WSHandler --> OnMessage
    OnMessage --> Receive
    OnMessage --> Handle
    OnMessage --> Schedule
    WSHandler --> SendMessage
    WSHandler --> WriteMessage
    WSHandler --> OnPong
    WSHandler --> OnClose
```

Key methods and their responsibilities:

| Method | Purpose | Lines |
|--------|---------|-------|
| `check_origin` | Validates request origin against allowlist | [93-122]() |
| `select_subprotocol` | Extracts JWT token from subprotocol header | [165-171]() |
| `open` | Verifies token and initiates connection | [125-163]() |
| `_async_open` | Creates session, protocol, and sends ACK | [181-223]() |
| `on_message` | Processes incoming message fragments | [225-262]() |
| `send_message` | Sends protocol messages to client | [274-288]() |
| `on_close` | Cleans up connection and notifies session | [302-309]() |

**Sources:** [src/bokeh/server/views/ws.py:65-362]()

### Session Management

Sessions represent the state of a connected client and contain the Bokeh document being displayed. The session lifecycle involves:

1. **Token Generation**: Each session has a JWT token with expiry time
2. **Session Creation**: `ApplicationContext.create_session_if_needed` creates sessions on demand
3. **Document Management**: Each session contains a `Document` with models
4. **Connection Tracking**: Multiple connections (browser tabs) can share a session

The token structure includes:
- `session_id`: Unique identifier for the session
- `session_expiry`: Unix timestamp when token expires

**Sources:** [src/bokeh/server/views/ws.py:142-155](), [src/bokeh/server/views/ws.py:200-213](), [tests/unit/bokeh/server/views/test_ws.py:150-158]()

### Protocol Layer

Communication between client and server uses a custom protocol with typed messages:

```mermaid
graph LR
    subgraph "Protocol Classes"
        Protocol["Protocol<br/>create messages"]
        Receiver["Receiver<br/>assemble fragments"]
        Message["Message<br/>base class"]
    end
    
    subgraph "Message Types"
        ACK["ACK<br/>Connection acknowledgment"]
        PatchDoc["PATCH-DOC<br/>Document updates"]
        PullDocReq["PULL-DOC-REQ<br/>Request document"]
        PullDocReply["PULL-DOC-REPLY<br/>Send document"]
        PushDoc["PUSH-DOC<br/>Update from client"]
    end
    
    Protocol --> Message
    Receiver --> Message
    Message --> ACK
    Message --> PatchDoc
    Message --> PullDocReq
    Message --> PullDocReply
    Message --> PushDoc
```

The `Receiver` class assembles WebSocket fragments into complete messages. The `ProtocolHandler` dispatches messages to appropriate handlers.

**Sources:** [src/bokeh/server/views/ws.py:205-210](), [src/bokeh/server/views/ws.py:311-327]()

## Connection Lifecycle

The following diagram shows the complete lifecycle of a WebSocket connection:

```mermaid
sequenceDiagram
    participant Browser
    participant WSHandler
    participant Token as Token Validation
    participant ApplicationContext
    participant Session
    participant Protocol
    
    Browser->>WSHandler: WebSocket Handshake<br/>Origin + Subprotocol
    WSHandler->>WSHandler: select_subprotocol<br/>Extract token
    WSHandler->>WSHandler: check_origin<br/>Validate against allowlist
    
    alt Origin not allowed
        WSHandler-->>Browser: 403 Forbidden
    end
    
    WSHandler->>Token: Verify token signature
    Token->>Token: Check expiry time
    
    alt Token invalid or expired
        WSHandler-->>Browser: Close with ProtocolError
    end
    
    WSHandler->>WSHandler: open()<br/>Connection accepted
    WSHandler->>ApplicationContext: create_session_if_needed
    ApplicationContext->>Session: Create or retrieve
    WSHandler->>Protocol: Create Protocol instance
    WSHandler->>WSHandler: Create Receiver + ProtocolHandler
    WSHandler->>Session: new_connection<br/>Create ServerConnection
    WSHandler->>Browser: Send ACK message
    
    loop Message Exchange
        Browser->>WSHandler: WebSocket fragment
        WSHandler->>WSHandler: _receive<br/>Assemble message
        WSHandler->>WSHandler: _handle<br/>Process message
        WSHandler->>Browser: Send response message
    end
    
    Browser->>WSHandler: Close connection
    WSHandler->>Session: notify_connection_lost
    WSHandler->>ApplicationContext: client_lost
```

**Sources:** [src/bokeh/server/views/ws.py:125-223](), [src/bokeh/server/views/ws.py:225-262](), [src/bokeh/server/views/ws.py:302-309]()

## Security Features

### Origin Validation

The `check_origin` method prevents unauthorized cross-origin WebSocket connections:

```python
# Pattern matching supported:
allowed_origins = [
    "example.com",           # Exact match (port 80 implied)
    "example.com:8080",      # Explicit port
    "*.example.com",         # Wildcard subdomain
    "example.com:*",         # Wildcard port
    "*"                      # Global wildcard (not recommended)
]
```

The validation logic in [src/bokeh/server/views/ws.py:93-122]():
1. Parses the `Origin` header from the WebSocket request
2. Compares against `application.websocket_origins` or `BOKEH_ALLOW_WS_ORIGIN` environment variable
3. Logs rejection if origin not allowed
4. Returns `False` to close connection with 403 status

The underlying validation uses `check_allowlist` from [src/bokeh/server/util.py:77-101]() which supports wildcard matching and prevents subdomain confusion attacks.

**Sources:** [src/bokeh/server/views/ws.py:93-122](), [src/bokeh/server/util.py:77-101](), [tests/unit/bokeh/server/views/test_ws.py:75-125]()

### Token Authentication

WebSocket connections require a JWT token passed via the `Sec-WebSocket-Protocol` header:

```mermaid
graph TD
    SelectSubprotocol["select_subprotocol"]
    ExtractToken["Extract token from<br/>subprotocol[1]"]
    Open["open"]
    GetPayload["get_token_payload"]
    CheckExpiry["Check session_expiry"]
    CheckSignature["check_token_signature"]
    
    SelectSubprotocol --> ExtractToken
    ExtractToken --> Open
    Open --> GetPayload
    GetPayload --> CheckExpiry
    CheckExpiry --> CheckSignature
    
    CheckExpiry -->|"Expired"| CloseExpired["Close: Token expired"]
    CheckSignature -->|"Invalid"| CloseInvalid["Close: Invalid signature"]
    CheckSignature -->|"Valid"| Proceed["Create connection"]
```

The token validation process in [src/bokeh/server/views/ws.py:142-155]():
1. Extracts `session_expiry` from token payload
2. Compares against current UTC time
3. Verifies signature using `sign_sessions` and `secret_key` settings
4. Closes connection if validation fails

Token generation and validation functions come from `bokeh.util.token`:
- `generate_jwt_token(session_id)` - Creates signed token
- `get_token_payload(token)` - Extracts claims
- `check_token_signature(token, signed, secret_key)` - Verifies signature
- `get_session_id(token)` - Extracts session identifier

**Sources:** [src/bokeh/server/views/ws.py:133-155](), [src/bokeh/server/views/ws.py:165-171](), [tests/unit/bokeh/server/views/test_ws.py:149-158]()

### Host Allowlist Management

The `create_hosts_allowlist` function in [src/bokeh/server/util.py:103-164]() creates validated allowlists:

```python
# Default behavior (no hosts specified)
create_hosts_allowlist(None, 5006)  # Returns ['localhost:5006']

# Explicit hosts
create_hosts_allowlist(['example.com', 'app.example.com'], 5006)
# Returns ['example.com:80', 'app.example.com:80']

# Wildcard warning
create_hosts_allowlist(['*'], 5006)  # Logs security warning
```

The function:
- Validates host format (no empty hosts, max one colon)
- Adds implicit `:80` for hosts without ports
- Logs warnings for wildcards
- Raises `ValueError` for invalid formats

**Sources:** [src/bokeh/server/util.py:103-164](), [tests/unit/bokeh/server/test_util.py:81-114]()

## Running Bokeh Server

### Command Line Interface

The primary way to run Bokeh Server is through the `bokeh serve` command:

```bash
# Serve a single script
bokeh serve app.py

# Serve with automatic browser open
bokeh serve --show app.py

# Serve a directory-based app
bokeh serve myapp/

# Custom port and address
bokeh serve app.py --port 5007 --address 0.0.0.0

# Allow specific origins
bokeh serve app.py --allow-websocket-origin=example.com
```

The server can also be configured with environment variables:
- `BOKEH_ALLOW_WS_ORIGIN` - Allowed WebSocket origins
- `BOKEH_DEV=true` - Development mode settings
- `GOOGLE_API_KEY` - For examples with maps

**Sources:** [docs/bokeh/source/docs/dev_guide/setup.rst:544-586](), [examples/server/app/README.md:1-12]()

### Application Structure

Bokeh server applications can be:

**Single Script** (e.g., `app.py`):
```python
from bokeh.plotting import curdoc, figure

p = figure()
# ... build visualization ...

def callback(attr, old, new):
    # Python callback logic
    pass

# Add to document
curdoc().add_root(p)
```

**Directory Structure** (e.g., `myapp/`):
```
myapp/
├── main.py        # Application code
├── static/        # Static assets
└── theme.yaml     # Custom theme
```

The `ApplicationContext` manages application lifecycle, creating sessions as clients connect.

**Sources:** [examples/server/app/README.md:1-166](), [docs/bokeh/source/docs/dev_guide/setup.rst:544-586]()

## Integration with Other Systems

### Jupyter Integration

Bokeh Server can embed applications in Jupyter notebooks using `show()` with special configuration:

```python
from bokeh.io import show
from bokeh.layouts import column

# For JupyterHub, may need notebook_url parameter
show(layout, notebook_url=remote_jupyter_proxy_url)
```

When running in JupyterHub, the `JUPYTER_BOKEH_EXTERNAL_URL` environment variable configures automatic URL computation. The `jupyter-server-proxy` extension is required.

**Sources:** [docs/bokeh/source/docs/user_guide/output/jupyter.rst:101-214]()

### IPyWidgets Integration

The `ipywidgets_bokeh` extension allows Jupyter widgets in Bokeh applications:

```python
from ipywidgets import FloatSlider
from ipywidgets_bokeh import IPyWidget

angle = FloatSlider(min=0, max=360, value=0)
ipywidget = IPyWidget(widget=angle)

# Add to Bokeh document
curdoc().add_root(ipywidget)
```

This enables rich Jupyter ecosystem widgets like `ipyleaflet` and `ipyvolume` in server applications.

**Sources:** [docs/bokeh/source/docs/user_guide/output/jupyter.rst:351-416](), [examples/output/jupyter/ipywidgets/README.md:1-10]()

## Message Flow

The following diagram shows how messages flow through the system during document updates:

```mermaid
graph TB
    subgraph "Client Side"
        UserAction["User Action<br/>slider change, click, etc"]
        BokehJS["BokehJS"]
    end
    
    subgraph "Network"
        WSConnection["WebSocket Connection"]
    end
    
    subgraph "Server Message Processing"
        OnMessage["on_message<br/>Receive fragment"]
        Receive["_receive<br/>Receiver.consume"]
        Handle["_handle<br/>ProtocolHandler.handle"]
        
        OnMessage --> Receive
        Receive --> Handle
    end
    
    subgraph "Session Update"
        ExecuteCallback["Execute Python Callback"]
        ModifyDocument["Modify Document Models"]
        GeneratePatch["Generate PATCH-DOC"]
    end
    
    subgraph "Response"
        Schedule["_schedule"]
        SendMessage["send_message"]
        WriteMessage["write_message<br/>with write_lock"]
    end
    
    UserAction --> BokehJS
    BokehJS -->|"PUSH-DOC"| WSConnection
    WSConnection --> OnMessage
    Handle --> ExecuteCallback
    ExecuteCallback --> ModifyDocument
    ModifyDocument --> GeneratePatch
    GeneratePatch --> Schedule
    Schedule --> SendMessage
    SendMessage --> WriteMessage
    WriteMessage --> WSConnection
    WSConnection --> BokehJS
```

The `write_lock` in [src/bokeh/server/views/ws.py:80]() ensures atomic message transmission when multiple async operations attempt to send messages simultaneously.

**Sources:** [src/bokeh/server/views/ws.py:225-262](), [src/bokeh/server/views/ws.py:290-300](), [src/bokeh/server/views/ws.py:274-288]()

## Testing Infrastructure

The server includes comprehensive tests covering:

| Test Suite | Purpose | Location |
|------------|---------|----------|
| WebSocket Handler Tests | Connection lifecycle, origin validation | [tests/unit/bokeh/server/views/test_ws.py]() |
| Utility Function Tests | Allowlist validation, host matching | [tests/unit/bokeh/server/test_util.py]() |
| Integration Tests | Full application scenarios | Various test files |

Key test patterns:

**Origin Validation Tests** [tests/unit/bokeh/server/views/test_ws.py:75-125]():
- Tests wildcards: `*`, `example.*`, `*:80`
- Tests port matching: implicit port 80, explicit ports
- Tests rejection: subdomain confusion, exact mismatches

**Utility Function Tests** [tests/unit/bokeh/server/test_util.py:41-134]():
- `check_allowlist`: Pattern matching logic
- `create_hosts_allowlist`: Host parsing and validation
- `match_host`: Individual host-pattern matching

**Sources:** [tests/unit/bokeh/server/views/test_ws.py:1-168](), [tests/unit/bokeh/server/test_util.py:1-146]()

## Configuration Options

The server supports various configuration through arguments and environment variables:

| Setting | Source | Purpose |
|---------|--------|---------|
| `extra_websocket_origins` | Application constructor | Allowed connection origins |
| `sign_sessions` | Application constructor | Enable token signing |
| `secret_key` | Application constructor | Secret for signing tokens |
| `compression_level` | WSHandler kwargs | WebSocket compression |
| `mem_level` | WSHandler kwargs | Compression memory usage |
| `BOKEH_ALLOW_WS_ORIGIN` | Environment variable | Override allowed origins |

The compression options are passed to `get_compression_options` in [src/bokeh/server/views/ws.py:173-179]() to configure per-message deflate WebSocket extension.

**Sources:** [src/bokeh/server/views/ws.py:72-88](), [src/bokeh/server/views/ws.py:111-113](), [src/bokeh/server/views/ws.py:173-179]()

---

