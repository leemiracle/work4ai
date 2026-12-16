<!-- source: DeepWiki mcp.deepwiki.com · repo gradio-app/gradio · page 7 Special Features · fetched 2026-11-19 -->

# Special Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [gradio/__init__.py](gradio/__init__.py)
- [gradio/blocks.py](gradio/blocks.py)
- [gradio/chat_interface.py](gradio/chat_interface.py)
- [gradio/data_classes.py](gradio/data_classes.py)
- [gradio/events.py](gradio/events.py)
- [gradio/external.py](gradio/external.py)
- [gradio/flagging.py](gradio/flagging.py)
- [gradio/helpers.py](gradio/helpers.py)
- [gradio/processing_utils.py](gradio/processing_utils.py)
- [gradio/queueing.py](gradio/queueing.py)
- [gradio/route_utils.py](gradio/route_utils.py)
- [gradio/routes.py](gradio/routes.py)
- [gradio/test_data/blocks_configs.py](gradio/test_data/blocks_configs.py)
- [gradio/utils.py](gradio/utils.py)
- [js/spa/test/test_chatinterface_streaming_echo.spec.ts](js/spa/test/test_chatinterface_streaming_echo.spec.ts)
- [test/test_blocks.py](test/test_blocks.py)
- [test/test_chat_interface.py](test/test_chat_interface.py)
- [test/test_components.py](test/test_components.py)
- [test/test_external.py](test/test_external.py)
- [test/test_flagging.py](test/test_flagging.py)
- [test/test_helpers.py](test/test_helpers.py)
- [test/test_interfaces.py](test/test_interfaces.py)
- [test/test_processing_utils.py](test/test_processing_utils.py)
- [test/test_queueing.py](test/test_queueing.py)
- [test/test_routes.py](test/test_routes.py)
- [test/test_utils.py](test/test_utils.py)

</details>



This page documents specialized features in Gradio that extend the core functionality beyond basic app creation and deployment. These features include:

- **Share URLs and Tunneling**: Create temporary public URLs for local Gradio apps
- **Flagging System**: Collect and log user feedback on predictions  
- **MCP Server Integration**: Expose Gradio apps as Model Context Protocol (MCP) servers for LLM tool calling
- **Deep Links**: Share URLs that preserve the current state of all components
- **Analytics and Monitoring**: Built-in performance tracking for API endpoints

For information about the core Python architecture including Interface and Blocks, see [Core Python Architecture](#2). For deployment options, see [Deployment Options](#6.3). For details on the flagging system specifically, see [Flagging System](#7.1). For MCP server integration details, see [MCP Server Integration](#7.2).

## Share URLs and Tunneling

The share URL system allows developers to create temporary public URLs (e.g., `https://abc123.gradio.live`) for locally running Gradio apps. This is implemented through a tunneling mechanism using the `frpc` (Fast Reverse Proxy Client) binary.

### Architecture

```mermaid
graph TB
    LocalApp["Local Gradio App<br/>localhost:7860"]
    SetupTunnel["setup_tunnel()<br/>gradio.networking"]
    Tunnel["Tunnel instance<br/>gradio.tunneling.Tunnel"]
    FrpcBinary["frpc binary<br/>~/.cache/huggingface/gradio/frpc"]
    GradioAPI["Gradio API Server<br/>api.gradio.app/v3/tunnel-request"]
    ShareServer["Share Server<br/>remote_host:remote_port"]
    PublicURL["Public Share URL<br/>*.gradio.live"]
    
    LocalApp -->|"launch(share=True)"| SetupTunnel
    SetupTunnel -->|"HTTP GET"| GradioAPI
    GradioAPI -->|"Returns host, port, cert"| SetupTunnel
    SetupTunnel -->|"Creates"| Tunnel
    Tunnel -->|"download_binary()"| FrpcBinary
    FrpcBinary -->|"Start subprocess"| ShareServer
    ShareServer -->|"stdout: start proxy success"| Tunnel
    Tunnel -->|"Returns URL"| PublicURL
    PublicURL -.->|"Routes HTTP traffic"| LocalApp
```

### Implementation Components

#### Tunnel Class

The `Tunnel` class [gradio/tunneling.py:63-194]() manages the lifecycle of a tunnel connection:

| Component | Purpose | Details |
|-----------|---------|---------|
| Binary Download | Get platform-specific `frpc` | Downloads from HuggingFace CDN [gradio/tunneling.py:83-111]() |
| Checksum Verification | Security validation | Verifies SHA256 against known hashes [gradio/tunneling.py:102-110]() |
| Subprocess Management | Run `frpc` process | Uses `subprocess.Popen` with stdout/stderr pipes [gradio/tunneling.py:150-152]() |
| URL Parsing | Extract public URL | Reads stdout for "start proxy success" message [gradio/tunneling.py:156-193]() |
| Cleanup | Terminate tunnel | Registered with `atexit` [gradio/tunneling.py:153]() |

Constructor parameters [gradio/tunneling.py:64-81]():
- `remote_host`, `remote_port`: Share server endpoint
- `local_host`, `local_port`: Local Gradio app endpoint  
- `share_token`: Unique authentication token
- `share_server_tls_certificate`: Optional TLS certificate path

#### Setup Function

The `setup_tunnel()` function [gradio/networking.py:22-61]() orchestrates tunnel creation:

```mermaid
sequenceDiagram
    participant App as Gradio App
    participant Setup as setup_tunnel()
    participant API as api.gradio.app
    participant Tunnel as Tunnel instance
    
    App->>Setup: launch(share=True)
    Setup->>API: GET /v3/tunnel-request
    API->>Setup: {host, port, root_ca}
    Setup->>Setup: Save certificate to<br/>.gradio/certificate.pem
    Setup->>Tunnel: Create instance
    Tunnel->>Tunnel: download_binary()
    Tunnel->>Tunnel: start_tunnel()
    Tunnel->>Setup: share_url
    Setup->>App: Return URL
```

Key steps:
1. Queries `GRADIO_API_SERVER` for available share server [gradio/networking.py:36-43]()
2. Downloads and stores TLS root CA certificate [gradio/networking.py:40-43]()
3. Creates `Tunnel` instance with server details [gradio/networking.py:51-58]()
4. Returns the generated public URL

#### Binary Management

[gradio/tunneling.py:26-52]() defines platform-specific binary handling:

```python
BINARY_REMOTE_NAME = f"frpc_{platform.system().lower()}_{machine.lower()}"
BINARY_URL = f"https://cdn-media.huggingface.co/frpc-gradio-{VERSION}/{BINARY_REMOTE_NAME}"
BINARY_PATH = str(BINARY_FOLDER / BINARY_FILENAME)
```

Supported platforms include Linux (amd64, arm64, 386), macOS (amd64, arm64), Windows (amd64, 386), and FreeBSD.

### Security Considerations

- **Checksum Verification**: All binaries verified against SHA256 checksums [gradio/tunneling.py:102-110]()
- **TLS Encryption**: Connections use TLS with certificate validation [gradio/tunneling.py:142-149]()
- **Random Subdomains**: `--sd random` flag generates unpredictable URLs [gradio/tunneling.py:136]()
- **Automatic Cleanup**: Tunnels terminated on app shutdown [gradio/tunneling.py:117-121]()
- **Timeout Protection**: 30-second timeout for tunnel establishment [gradio/tunneling.py:54]()

### Integration Example

[test/test_tunneling.py:14-20]() demonstrates basic usage:

```python
io = Interface(lambda x: x, "number", "number")
io.launch(show_error=True, prevent_thread_lock=True)
share_url = networking.setup_tunnel(
    io.server_name, io.server_port, io.share_token, 
    io.share_server_address, None
)
```

Sources: [gradio/tunneling.py:1-194](), [gradio/networking.py:1-77](), [test/test_tunneling.py:1-21]()

## Flagging System

The flagging system allows users to flag input-output pairs for review, providing a built-in feedback mechanism. This is primarily used in `gr.Interface` applications.

### Flagging Modes

[gradio/interface.py:388-398]() defines three flagging modes:

| Mode | Environment Variable | User Interface | Behavior |
|------|---------------------|----------------|----------|
| `"never"` | `GRADIO_FLAGGING_MODE=never` | No flag button | Flagging disabled |
| `"manual"` | `GRADIO_FLAGGING_MODE=manual` | Flag button(s) shown | User clicks to flag |
| `"auto"` | `GRADIO_FLAGGING_MODE=auto` | Submit button flags | Every submission flagged |

Configuration precedence [gradio/interface.py:388-398]():
1. `flagging_mode` parameter in `Interface.__init__()`
2. `GRADIO_FLAGGING_MODE` environment variable
3. Default: `"manual"`

### Callback Architecture

```mermaid
graph TB
    User["User Interaction<br/>(Click flag button)"]
    Interface["gr.Interface"]
    AttachFlagging["attach_flagging_events()"]
    FlaggingCallback["FlaggingCallback<br/>Abstract Base"]
    CSVLogger["CSVLogger<br/>Default"]
    CustomCallback["Custom Implementation"]
    Setup["setup(components, dir)"]
    Flag["flag(data, flag_option)"]
    Storage["Storage Backend"]
    
    User --> Interface
    Interface --> AttachFlagging
    AttachFlagging --> FlaggingCallback
    FlaggingCallback --> CSVLogger
    FlaggingCallback --> CustomCallback
    FlaggingCallback --> Setup
    FlaggingCallback --> Flag
    CSVLogger --> Storage
    CustomCallback --> Storage
```

#### FlaggingCallback Interface

The base `FlaggingCallback` class [gradio/flagging.py]() (imported at [gradio/interface.py:31]()) defines:

- `setup(components: list[Component], flagging_dir: str)`: Initialize storage
- `flag(data: list[Any], flag_option: str | None)`: Process flagged data

#### CSVLogger Implementation

[gradio/interface.py:415-419]() shows default behavior:

```python
if flagging_callback is None:
    flagging_callback = CSVLogger()

self.flagging_callback = flagging_callback
self.flagging_dir = flagging_dir
```

CSVLogger features:
- Writes to `{flagging_dir}/log.csv` by default
- One row per flagged submission
- Columns: timestamp, input values, output values, flag label
- Creates directory if missing [gradio/interface.py:419]()

#### Setup Invocation

[gradio/interface.py:466-475]() calls setup based on interface type:

```python
if self.flagging_mode != "never":
    if self.interface_type == InterfaceTypes.UNIFIED:
        self.flagging_callback.setup(self.input_components, self.flagging_dir)
    elif self.interface_type == InterfaceTypes.INPUT_ONLY:
        pass
    else:
        self.flagging_callback.setup(
            self.input_components + self.output_components,
            self.flagging_dir
        )
```

### Flagging Options

[gradio/interface.py:400-413]() configures available flag labels:

| Input Format | Example | UI Display |
|--------------|---------|------------|
| `None` | Default | Single "Flag" button |
| List of strings | `["Good", "Bad"]` | "Flag as Good", "Flag as Bad" buttons |
| List of tuples | `[("👍", "good"), ("👎", "bad")]` | "👍", "👎" buttons, storing "good"/"bad" values |

The `flagging_options` parameter controls what labels/values are stored when flagging.

### UI Integration

#### Button Rendering

[gradio/interface.py:551-552]() creates flag buttons:

```python
def render_flag_btns(self) -> list[Button]:
    return [Button(label) for label, _ in self.flagging_options]
```

Buttons appear in different locations based on interface type:
- **Standard**: Output column [gradio/interface.py:656-658]()
- **Unified**: Input column [gradio/interface.py:606-608]()
- **INPUT_ONLY**: No flag buttons (can't flag without outputs)

#### Event Attachment

[gradio/interface.py:529]() attaches flagging events:

```python
self.attach_flagging_events(flag_btns, _clear_btn, _submit_event)
```

This connects each flag button's click event to the flagging callback.

### Special Cases

#### State Components

[gradio/interface.py:269-274]() disables flagging with State:

```python
if cache_examples:
    warnings.warn(
        "Cache examples cannot be used with state inputs and outputs. "
        "Setting cache_examples to False."
    )
self.cache_examples = False
```

Rationale: `gr.State` values are not serializable to CSV format, so flagging is disabled when State components are present.

#### Interface Types

Different interface types handle flagging differently [gradio/interface.py:194-201]():

- **STANDARD**: Flags inputs + outputs
- **INPUT_ONLY**: Flagging disabled (no outputs to flag)
- **OUTPUT_ONLY**: Flags generated outputs
- **UNIFIED**: Flags current component values

Sources: [gradio/interface.py:84-677](), [gradio/flagging.py]() (referenced at [gradio/interface.py:31]())

## MCP Server Integration

The Model Context Protocol (MCP) integration enables Gradio apps to function as tool servers for Large Language Models. LLMs can discover and call Gradio functions as tools, with automatic schema generation from Python type hints and docstrings.

### Architecture Overview

```mermaid
graph TB
    subgraph "Gradio Application"
        Interface["gr.Interface or<br/>gr.Blocks"]
        Functions["Python Functions"]
        Docstrings["Docstrings +<br/>Type Hints"]
        BlockFns["BlockFunction<br/>instances"]
        APIInfo["API Info<br/>get_api_info()"]
    end
    
    subgraph "GradioMCPServer"
        MCPServerClass["GradioMCPServer<br/>gradio.mcp"]
        CreateServer["create_mcp_server()"]
        ToolMapping["tool_to_endpoint<br/>mapping"]
        MCPServer["mcp.Server<br/>instance"]
    end
    
    subgraph "MCP Endpoints"
        ListTools["@server.list_tools()"]
        CallTool["@server.call_tool()"]
        ListResources["@server.list_resources()"]
        ReadResource["@server.read_resource()"]
        ListPrompts["@server.list_prompts()"]
    end
    
    subgraph "Transport Layer"
        StreamableHTTP["StreamableHTTPSessionManager<br/>/gradio_api/mcp/"]
        SSE["SSE Transport<br/>/gradio_api/mcp/messages"]
    end
    
    subgraph "MCP Clients"
        Claude["Claude Desktop"]
        Cursor["Cursor IDE"]
        Other["Other MCP Clients"]
    end
    
    Interface --> Functions
    Functions --> Docstrings
    Functions --> BlockFns
    Interface --> APIInfo
    BlockFns --> MCPServerClass
    APIInfo --> MCPServerClass
    MCPServerClass --> CreateServer
    CreateServer --> ToolMapping
    CreateServer --> MCPServer
    MCPServer --> ListTools
    MCPServer --> CallTool
    MCPServer --> ListResources
    MCPServer --> ReadResource
    MCPServer --> ListPrompts
    
    ListTools --> StreamableHTTP
    CallTool --> StreamableHTTP
    ListResources --> StreamableHTTP
    ReadResource --> StreamableHTTP
    ListPrompts --> StreamableHTTP
    
    ListTools --> SSE
    CallTool --> SSE
    
    StreamableHTTP --> Claude
    StreamableHTTP --> Cursor
    StreamableHTTP --> Other
    SSE --> Claude
```

### Enabling the MCP Server

[gradio/blocks.py]() (referenced) supports two activation methods:

**Method 1: Launch Parameter**
```python
demo.launch(mcp_server=True)
```

**Method 2: Environment Variable**
```bash
export GRADIO_MCP_SERVER=True
```

When enabled, [gradio/mcp.py:46-123]() initializes the server:

```python
class GradioMCPServer:
    def __init__(self, blocks: "Blocks"):
        self.blocks = blocks
        self.api_info = self.blocks.get_api_info()
        self.mcp_server = self.create_mcp_server()
        self.tool_to_endpoint = self.get_tool_to_endpoint()
```

### Tool Generation Pipeline

```mermaid
graph LR
    Endpoint["API Endpoint<br/>e.g., /predict"]
    BlockFn["BlockFunction"]
    GetName["Extract Function Name"]
    Sanitize["Sanitize to<br/>MCP Format"]
    Prefix["Add Space Prefix"]
    Docstring["Parse Docstring"]
    TypeHints["Extract Type Hints"]
    Schema["Generate JSON Schema"]
    Tool["MCP Tool Definition"]
    
    Endpoint --> BlockFn
    BlockFn --> GetName
    GetName --> Sanitize
    Sanitize --> Prefix
    BlockFn --> Docstring
    BlockFn --> TypeHints
    Docstring --> Schema
    TypeHints --> Schema
    Prefix --> Tool
    Schema --> Tool
```

#### Tool Name Generation

[gradio/mcp.py:174-197]() creates tool names:

```python
def get_tool_to_endpoint(self) -> dict[str, str]:
    tool_to_endpoint = {}
    for endpoint_name in self.api_info["named_endpoints"]:
        block_fn = self.get_block_fn_from_endpoint_name(endpoint_name)
        fn_name = (
            getattr(block_fn.fn, "__name__", None)
            or (hasattr(block_fn.fn, "__class__") 
                and getattr(block_fn.fn.__class__, "__name__", None))
            or endpoint_name.lstrip("/")
        )
        tool_name = self.tool_prefix + fn_name
        tool_name = self.valid_and_unique_tool_name(
            tool_name, set(tool_to_endpoint.keys())
        )
        tool_to_endpoint[tool_name] = endpoint_name
```

Name sanitization [gradio/mcp.py:156-172]():
- Converts to alphanumeric + underscores only
- Truncates to 120 characters (leaving room for uniqueness suffix)
- Adds numeric suffix if name conflicts exist
- Prefixes with Space ID on Hugging Face Spaces [gradio/mcp.py:79-80]()

#### Schema Generation

[gradio/mcp.py:457-469]() (in `list_tools()`) generates schemas:

```python
description, parameters = self.get_fn_description(block_fn, tool_name)
schema, _ = self.get_input_schema(tool_name, parameters)

tools.append(
    self.types.Tool(
        name=tool_name,
        description=description,
        inputSchema=schema,
        _meta=tool_meta,
    )
)
```

The schema includes:
- Parameter names from function signature
- Parameter types from type hints
- Parameter descriptions from docstring
- Default values from component `.value` attributes
- Required vs optional indicators

### Tool Execution Flow

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Server as GradioMCPServer
    participant Prepare as _prepare_tool_call_args
    participant Convert as convert_strings_to_filedata
    participant GrClient as gradio_client.Client
    participant App as Gradio App
    participant Post as postprocess_output_data
    
    Client->>Server: call_tool(name, arguments)
    Server->>Prepare: Validate & prepare
    Prepare->>Convert: Convert file strings
    Convert->>Prepare: FileData objects
    Prepare->>Server: endpoint, args, headers
    Server->>GrClient: _get_or_create_client()
    Server->>GrClient: submit(args, api_name)
    
    alt With progress_token
        loop Status Updates
            App->>GrClient: SSE: JOINING_QUEUE
            GrClient->>Server: StatusUpdate
            Server->>Client: send_progress_notification
            App->>GrClient: SSE: IN_QUEUE
            GrClient->>Server: StatusUpdate  
            Server->>Client: send_progress_notification
            App->>GrClient: SSE: PROCESSING
            GrClient->>Server: StatusUpdate
            Server->>Client: send_progress_notification
        end
    end
    
    App->>GrClient: Final output
    GrClient->>Server: job.result() or update.outputs
    Server->>Post: Process outputs
    Post->>Server: MCP content
    Server->>Client: CallToolResult
```

#### Argument Preparation

[gradio/mcp.py:235-279]() prepares arguments:

```python
def _prepare_tool_call_args(
    self, name: str, arguments: dict[str, Any]
) -> tuple[str, list[Any], dict[str, str], "BlockFunction"]:
    selected_tools = self.get_selected_tools_from_request()
    _, filedata_positions = self.get_input_schema(name)
    processed_kwargs = self.convert_strings_to_filedata(
        arguments, filedata_positions
    )
    endpoint_name = self.tool_to_endpoint.get(name)
    block_fn = self.get_block_fn_from_endpoint_name(endpoint_name)
    
    parameters_info = self.api_info["named_endpoints"][endpoint_name]["parameters"]
    processed_args = client_utils.construct_args(
        parameters_info,
        (),
        processed_kwargs,
    )
```

Key steps:
1. Validate tool is selected (if tool filtering enabled)
2. Identify which parameters are file inputs
3. Convert base64/URL strings to FileData objects
4. Construct positional arguments in correct order

#### Client Management

[gradio/mcp.py:212-233]() creates or reuses client:

```python
def _get_or_create_client(self) -> Client:
    if self._client_instance is None:
        context_request = self.mcp_server.request_context.request
        route_path = self.get_route_path(context_request)
        root_url = route_utils.get_root_url(
            request=context_request,
            route_path=route_path,
            root_path=self.root_path,
        )
        self._client_instance = Client(
            self.local_url or root_url,
            download_files=False,
            verbose=False,
            analytics_enabled=False,
            ssl_verify=False,
        )
    return self._client_instance
```

This uses `gradio_client.Client` to call the app's own API, enabling:
- Consistent preprocessing/postprocessing
- Queue integration  
- Progress tracking
- Authentication handling

#### Execution Paths

[gradio/mcp.py:384-433]() implements two execution paths:

**Without Progress Tracking** [gradio/mcp.py:281-292]():
```python
async def _execute_tool_without_progress(self, job: Any) -> list[Any]:
    result = await run_sync(job.result)
    return [result]
```

**With Progress Tracking** [gradio/mcp.py:326-370]():
```python
async def _execute_tool_with_progress(
    self, job: Any, progress_token: str
) -> dict[str, Any]:
    step = 0
    async for update in job:
        if update.type == "status":
            message = self._format_progress_message(update)
            await self.mcp_server.request_context.session.send_progress_notification(
                progress_token=progress_token,
                progress=step,
                message=message,
            )
            step += 1
```

Progress is tracked when:
- MCP client provides `progressToken` in meta [gradio/mcp.py:396-397]()
- Gradio function uses queue [gradio/mcp.py:408]()

#### Output Processing

[gradio/mcp.py:679-854]() (in `postprocess_output_data()`) converts outputs:

| Output Type | MCP Content Type | Processing |
|-------------|-----------------|------------|
| FileData (image) | `ImageContent` | Extracts image, gets MIME type, encodes base64 |
| FileData (other) | `TextContent` + URL | Returns file URL as text |
| Plain text | `TextContent` | Direct text content |
| Structured data | `TextContent` (JSON) | JSON serialization |

[test/test_mcp.py:74-118]() shows example outputs:
- Images become `ImageContent` with base64 data
- Files become text with clickable URLs
- Multiple outputs can be returned in content array

### File Handling

#### Input File Conversion

[gradio/mcp.py:800-858]() converts file inputs:

```python
def convert_strings_to_filedata(
    self, data: dict[str, Any], filedata_positions: list[list[str | int]]
) -> dict[str, Any]:
    for position in filedata_positions:
        # Navigate to file parameter
        current = data
        for key in position[:-1]:
            current = current[key]
        
        # Convert string to FileData
        file_string = current[position[-1]]
        if file_string.startswith("data:"):
            # Base64 data URI
            file_data = self.save_base64_to_temp_file(file_string)
        elif file_string.startswith(("http://", "https://")):
            # Already a URL
            file_data = FileData(path=file_string, url=file_string)
        else:
            raise ValueError("Invalid file format")
        
        current[position[-1]] = file_data.model_dump()
```

Supported formats:
- `data:image/png;base64,...` - Base64 encoded files
- `http://...` or `https://...` - Remote file URLs

[test/test_mcp.py:56-72]() validates this conversion.

#### File Upload Tool

For convenience, MCP clients that only support STDIO transport can use an auxiliary file upload tool [js/core/src/api_docs/MCPSnippet.svelte:185-195]():

```json
{
  "mcpServers": {
    "upload_files_to_gradio": {
      "command": "uvx",
      "args": [
        "--from", "gradio[mcp]",
        "gradio", "upload-mcp",
        "<GRADIO_URL>",
        "<UPLOAD_DIRECTORY>"
      ]
    }
  }
}
```

This tool uploads local files and returns URLs usable in subsequent tool calls.

### Advanced MCP Features

#### Resources

[gradio/mcp.py:472-506]() implements MCP resources for data exposure:

```python
@server.list_resources()
async def list_resources() -> list[self.types.Resource]:
    for block_fn in block_functions:
        if block_fn.fn._mcp_type == "resource":
            uri_template = block_fn.fn._mcp_uri_template
            resources.append(
                self.types.Resource(
                    uri=uri_template,
                    name=block_fn.fn.__name__,
                    description=description,
                    mimeType=block_fn.fn._mcp_mime_type,
                )
            )
```

Resources are defined with `@gr.mcp.resource()` decorator [guides/10_mcp/01_building-mcp-server-with-gradio.md:210-222]():
- Can be static (`uri="greeting://"`) or templated (`uri="greeting://{name}"`)
- Support text and binary data (images, PDFs, etc.)
- Accessed via `read_resource()` endpoint [gradio/mcp.py:541-606]()

#### Prompts

[gradio/mcp.py:608-636]() implements MCP prompts for reusable templates:

```python
@server.list_prompts()
async def list_prompts() -> list[self.types.Prompt]:
    for block_fn in block_functions:
        if block_fn.fn._mcp_type == "prompt":
            prompts.append(
                self.types.Prompt(
                    name=block_fn.fn.__name__,
                    description=description,
                    arguments=[
                        self.types.PromptArgument(
                            name=param_name,
                            description=param_desc,
                            required=not has_default,
                        )
                        for param_name, has_default in params
                    ]
                )
            )
```

Prompts are defined with `@gr.mcp.prompt()` decorator [guides/10_mcp/01_building-mcp-server-with-gradio.md:223-231]() and return structured messages.

#### Tool Selection

[gradio/mcp.py:141-154]() enables selective tool exposure:

```python
def get_selected_tools_from_request(self) -> list[str] | None:
    context_request = self.mcp_server.request_context.request
    query_params = dict(getattr(context_request, "query_params", {}))
    if "tools" in query_params:
        tools = query_params["tools"].split(",")
        full_tool_names = [self.tool_prefix + tool for tool in tools]
        return full_tool_names
    return None
```

Clients can filter tools using query parameter:
```
https://example.com/gradio_api/mcp/?tools=tool1,tool2,tool3
```

This is useful for:
- Creating specialized MCP endpoints
- Limiting LLM token usage
- Organizing tools by category

[test/test_mcp.py:200-244]() validates this functionality.

#### State Component Handling

[gradio/mcp.py:199-210]() warns about `gr.State`:

```python
def warn_about_state_inputs(self) -> None:
    for _, endpoint_name in self.tool_to_endpoint.items():
        block_fn = self.get_block_fn_from_endpoint_name(endpoint_name)
        if block_fn and any(isinstance(input, State) for input in block_fn.inputs):
            warnings.warn(
                "This MCP server includes a tool that has a gr.State input, which will not be "
                "updated between tool calls. The original, default value of the State will be "
                "used each time."
            )
```

State components are automatically filtered from tool parameters [gradio/mcp.py:403-415]():
```python
processed_args = self.insert_empty_state(block_fn.inputs, processed_args)
# ... execute function ...
output_data = self.pop_returned_state(block_fn.outputs, output_data)
```

This prevents state from appearing in tool schemas while still allowing functions that use state internally.

### Transport Layers

#### Streamable HTTP

[gradio/mcp.py:86-122]() configures Streamable HTTP transport:

```python
manager = self.StreamableHTTPSessionManager(
    app=self.mcp_server, json_response=False, stateless=True
)

async def handle_streamable_http(
    scope: Scope, receive: Receive, send: Send
) -> None:
    path = scope.get("path", "")
    if not path.endswith(("/gradio_api/mcp", "/gradio_api/mcp/http")):
        response = Response(content="Path not found", status_code=404)
        await response(scope, receive, send)
        return
    await manager.handle_request(scope, receive, send)
```

Accessible at: `/gradio_api/mcp/`

Configuration example [js/core/src/api_docs/MCPSnippet.svelte:86-97]():
```json
{
  "mcpServers": {
    "gradio": {
      "url": "https://example.com/gradio_api/mcp/"
    }
  }
}
```

#### SSE/STDIO Transport

For clients that only support STDIO (e.g., Claude Desktop), [js/core/src/api_docs/MCPSnippet.svelte:99-106]() generates:

```json
{
  "mcpServers": {
    "gradio": {
      "command": "npx",
      "args": [
        "mcp-remote",
        "https://example.com/gradio_api/mcp/",
        "--transport", "streamable-http"
      ]
    }
  }
}
```

This uses `mcp-remote` as a bridge between STDIO and HTTP.

### UI Integration

[js/core/src/api_docs/ApiDocs.svelte:56-92]() adds MCP tab to API docs:

```typescript
let current_language: "python" | "javascript" | "bash" | "mcp" = "python";

const langs = [
    ["python", "Python", python],
    ["javascript", "JavaScript", javascript],
    ["bash", "cURL", bash],
    ["mcp", "MCP", mcp]
] as const;
```

[js/core/src/api_docs/MCPSnippet.svelte:1-677]() provides:
- Tool listing with expand/collapse
- Tool selection checkboxes
- Transport selection (Streamable HTTP vs STDIO)
- Configuration snippet generation
- Analytics display per tool [js/core/src/api_docs/MCPSnippet.svelte:222-236]()
- File upload tool toggle [js/core/src/api_docs/MCPSnippet.svelte:304-326]()

Sources: [gradio/mcp.py:1-1018](), [test/test_mcp.py:1-371](), [js/core/src/api_docs/ApiDocs.svelte:1-690](), [js/core/src/api_docs/MCPSnippet.svelte:1-677](), [guides/10_mcp/01_building-mcp-server-with-gradio.md:1-258]()

## Deep Links

Deep links allow users to share URLs that preserve the current state of all components in a Gradio app. This creates shareable snapshots of the interface with specific input values pre-filled.

### Activation Logic

```mermaid
graph TD
    Launch["demo.launch()"]
    CheckParam{"deep_link<br/>parameter?"}
    IsString{"Is string?"}
    IsTrue{"Is True?"}
    CheckSpace{"Running on<br/>HF Spaces?"}
    CreateButton["Create DeepLinkButton"]
    NoButton["deep_link = None"]
    
    Launch --> CheckParam
    CheckParam -->|"Provided"| IsString
    CheckParam -->|"None"| CheckSpace
    CheckParam -->|"False"| NoButton
    IsString -->|"Yes"| CreateButton
    IsString -->|"No"| IsTrue
    IsTrue -->|"Yes"| CreateButton
    IsTrue -->|"No"| NoButton
    CheckSpace -->|"Yes (SPACE_ID set)"| CreateButton
    CheckSpace -->|"No"| NoButton
```

[gradio/interface.py:179-187]() implements activation:

```python
if isinstance(deep_link, str):
    deep_link = DeepLinkButton(value=deep_link, render=False, interactive=False)
elif deep_link is True:
    deep_link = DeepLinkButton(render=False, interactive=False)
if utils.get_space() and deep_link is None:
    deep_link = DeepLinkButton(render=False, interactive=False)
if deep_link is False:
    deep_link = None
```

Configuration options:
- `deep_link=True`: Enable with auto-generated URL
- `deep_link="custom_url"`: Enable with custom URL base
- `deep_link=False`: Explicitly disable
- `deep_link=None`: Auto-enable on Hugging Face Spaces

### Button Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Initialized: deep_link created
    Initialized --> Activated: self.deep_link.activate()
    Activated --> Rendered: Rendered in UI
    Rendered --> NonInteractive: Initially grayed out
    NonInteractive --> Interactive: After submission completes
    Interactive --> Updated: User clicks, URL updates
    Updated --> Interactive: Can click again
```

#### Initialization

[gradio/interface.py:479-480]() activates the button during render:

```python
if self.deep_link:
    self.deep_link.activate()
```

#### Rendering Locations

The button is rendered in multiple locations based on interface type:

**Input-Only Interfaces** [gradio/interface.py:583-585]():
```python
if self.deep_link and self.interface_type == InterfaceTypes.INPUT_ONLY:
    self.deep_link.render()
```

**Unified Interfaces** [gradio/interface.py:599-600]():
```python
if self.deep_link:
    self.deep_link.render()
```

**Standard Interfaces** [gradio/interface.py:641-642]():
```python
if self.deep_link:
    self.deep_link.render()
```

#### State Updates

[gradio/interface.py:530-537]() makes button interactive after submission:

```python
if _submit_event and self.deep_link:
    _submit_event.then(
        lambda: DeepLinkButton(interactive=True),
        inputs=None,
        outputs=[self.deep_link],
        js=True,
        api_visibility="undocumented",
    )
```

This JavaScript-based update:
1. Runs after the submit event completes
2. Sets `interactive=True` on the button
3. Enables user to click and copy the URL
4. Uses `js=True` for client-side execution (no server roundtrip)

### URL Generation

The deep link URL includes:
- Base URL of the Gradio app
- Query parameters encoding component states
- Component IDs and their current values

When a user loads a deep link URL:
1. Query parameters are parsed
2. Component values are restored
3. Interface displays with pre-filled inputs
4. User can immediately submit or modify

### Use Cases

| Use Case | Description | Example |
|----------|-------------|---------|
| Demo Sharing | Share specific examples | Designer shares a generated image with specific prompts |
| Bug Reports | Reproduce issues | User reports error with exact inputs that caused it |
| Documentation | Link to examples | Tutorial links to pre-filled demo |
| Tutorials | Step-by-step guides | Course materials with interactive examples |
| Collaboration | Share configurations | Team member shares parameter settings |

Sources: [gradio/interface.py:179-187](), [gradio/interface.py:479-537](), [gradio/interface.py:583-642]()

## Analytics and Monitoring

Gradio includes built-in analytics for tracking API endpoint performance, accessible via the `/monitoring/summary` endpoint. This provides real-time insights into function execution metrics.

### Event Analytics Collection

```mermaid
graph LR
    Event["Event Created"]
    Push["Queue.push()"]
    RecordQueued["Record 'queued' status"]
    Processing["Event Processing Starts"]
    RecordProcessing["Record 'processing' status"]
    Complete["Event Completes"]
    RecordComplete["Record 'success' or 'failed'<br/>+ process_time"]
    Analytics["event_analytics dict"]
    
    Event --> Push
    Push --> RecordQueued
    RecordQueued --> Analytics
    Processing --> RecordProcessing
    RecordProcessing --> Analytics
    Complete --> RecordComplete
    RecordComplete --> Analytics
```

[gradio/queueing.py:148-153]() initializes tracking:

```python
self.event_analytics: dict[str, dict[str, float | str | None]] = {}
self.cached_event_analytics_summary = {"functions": {}}
self.event_count_at_last_cache = 0
self.ANAYLTICS_CACHE_FREQUENCY = int(
    os.getenv("GRADIO_ANALYTICS_CACHE_FREQUENCY", "1")
)
```

### Per-Event Tracking

[gradio/queueing.py:391-397]() records data when event is queued:

```python
self.event_analytics[event._id] = {
    "time": time.time(),
    "status": "queued",
    "process_time": None,
    "function": fn.api_name,
    "session_hash": body.session_hash,
}
```

[gradio/queueing.py:465]() updates status to "processing":
```python
self.event_analytics[event._id]["status"] = "processing"
```

[gradio/queueing.py:793-822]() records completion:
```python
await run_sync(self.compute_analytics_summary, self.event_analytics)
if "functions" not in self.cached_event_analytics_summary:
    self.cached_event_analytics_summary["functions"] = {}

# Update process time tracking
self.process_time_per_fn[fn].add(end - start)

# Update event analytics with final status
self.event_analytics[awake_events[0]._id]["status"] = "success" if success else "failed"
self.event_analytics[awake_events[0]._id]["process_time"] = end - start
```

### Summary Computation

[gradio/queueing.py:175-201]() computes summary statistics:

```python
def compute_analytics_summary(self, event_analytics):
    if (
        len(event_analytics) - self.event_count_at_last_cache
        >= self.ANAYLTICS_CACHE_FREQUENCY
    ):
        df = self._get_df(event_analytics)
        self.event_count_at_last_cache = len(event_analytics)
        grouped = df.groupby("function")
        metrics = {"functions": {}}
        for fn_name, fn_df in grouped:
            status = fn_df["status"].values
            success = np.sum(status == "success")
            failure = np.sum(status == "failed")
            total = success + failure
            success_rate = success / total if total > 0 else None
            percentiles = np.percentile(fn_df["process_time"].values, [50, 90, 99])
            metrics["functions"][fn_name] = {
                "success_rate": success_rate,
                "process_time_percentiles": {
                    "50th": percentiles[0],
                    "90th": percentiles[1],
                    "99th": percentiles[2],
                },
                "total_requests": fn_df.shape[0],
            }
        self.cached_event_analytics_summary = metrics
    return self.cached_event_analytics_summary
```

#### Computed Metrics

| Metric | Calculation | Purpose |
|--------|-------------|---------|
| Success Rate | successful / (successful + failed) | Reliability indicator |
| P50 Latency | 50th percentile of process times | Typical performance |
| P90 Latency | 90th percentile of process times | Upper bound for most requests |
| P99 Latency | 99th percentile of process times | Worst-case scenarios |
| Total Requests | Count of all events | Usage volume |

#### Caching Strategy

[gradio/queueing.py:176-179]() implements frequency-based caching:
- Summary recalculated every N events
- N controlled by `GRADIO_ANALYTICS_CACHE_FREQUENCY` environment variable
- Default: recalculate every 1 event [gradio/queueing.py:151-153]()
- Reduces computational overhead for high-traffic apps

[test/test_queueing.py:114-152]() validates caching behavior:
```python
monkeypatch.setenv("GRADIO_ANALYTICS_CACHE_FREQUENCY", 2)
# First request: summary empty
event_analytics = tc.get("/monitoring/summary").json()
assert event_analytics == {"functions": {}}
# After 2 requests: summary computed
client.predict("a", api_name="/predict")
client.predict("a", api_name="/predict")
event_analytics = tc.get("/monitoring/summary").json()
assert "predict" in event_analytics["functions"]
```

### UI Display

#### Endpoint Details

[js/core/src/api_docs/EndpointDetail.svelte:11-43]() displays inline analytics:

```svelte
{#if analytics && api_name && analytics[api_name]}
    {@const endpoint_analytics = analytics[api_name]}
    {@const p50 = endpoint_analytics.process_time_percentiles["50th"]}
    <span class="analytics-inline">
        <span class="analytics-content">
            <span class="analytics-text-wrapper">
                {endpoint_analytics.total_requests} requests ({Math.round(
                    success_rate * 100
                )}% successful, p50: {format_latency(p50)})
            </span>
            <div class="analytics-tooltip">
                <PercentileChart {p50} {p90} {p99} />
            </div>
        </span>
    </span>
{/if}
```

Features:
- Success rate with color coding [js/core/src/api_docs/utils.ts:150-157]():
  - Green: > 90% success
  - Orange: 10-90% success
  - Red: < 10% success
- P50 latency shown inline
- Tooltip with percentile chart on hover [js/core/src/api_docs/PercentileChart.svelte]()

#### MCP Tool Analytics

[js/core/src/api_docs/MCPSnippet.svelte:222-236]() displays per-tool metrics:

```svelte
{#if analytics[tool.meta.endpoint_name]}
    {@const endpoint_analytics = analytics[tool.meta.endpoint_name]}
    {@const p50 = endpoint_analytics.process_time_percentiles["50th"]}
    <div class="tool-analytics-wrapper">
        <span class="tool-analytics">
            {endpoint_analytics.total_requests} requests ({Math.round(
                success_rate * 100
            )}% successful, p50: {format_latency(p50)})
        </span>
    </div>
{/if}
```

#### Latency Formatting

[js/core/src/api_docs/utils.ts:145-148]() formats latency values:

```typescript
export function format_latency(val: number): string {
    if (val < 1) return `${Math.round(val * 1000)} ms`;
    return `${val.toFixed(2)} s`;
}
```

Examples:
- 0.005 → "5 ms"
- 0.250 → "250 ms"
- 1.234 → "1.23 s"
- 45.678 → "45.68 s"

### API Access

The `/monitoring/summary` endpoint [gradio/queueing.py]() (referenced) returns JSON:

```json
{
  "functions": {
    "predict": {
      "success_rate": 0.95,
      "process_time_percentiles": {
        "50th": 0.123,
        "90th": 0.456,
        "99th": 1.234
      },
      "total_requests": 1000
    },
    "generate": {
      "success_rate": 0.88,
      "process_time_percentiles": {
        "50th": 2.345,
        "90th": 5.678,
        "99th": 12.345
      },
      "total_requests": 500
    }
  }
}
```

This endpoint can be used for:
- External monitoring dashboards
- Alerting systems
- Performance analysis tools
- Capacity planning

Sources: [gradio/queueing.py:148-201](), [gradio/queueing.py:391-822](), [test/test_queueing.py:114-152](), [js/core/src/api_docs/EndpointDetail.svelte:1-116](), [js/core/src/api_docs/MCPSnippet.svelte:176-236](), [js/core/src/api_docs/utils.ts:145-157]()

---

