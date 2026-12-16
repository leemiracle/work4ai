<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2-mcp · page 3 Core Server Implementation · fetched 2026-11-16 -->

# Core Server Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main.c](src/main.c)
- [src/r2mcp.c](src/r2mcp.c)
- [src/r2mcp.h](src/r2mcp.h)

</details>



This section provides a deep dive into the r2mcp server's internal architecture and operation. The server is implemented in C and provides a JSON-RPC 2.0 interface over stdin/stdout for communication with MCP clients. For an overview of the entire system architecture, see page [1.2]().

The core server implementation spans several source files with clear separation of concerns:

| File | Purpose |
|------|---------|
| [src/main.c]() | Entry point, command-line parsing, signal handling |
| [src/r2mcp.c]() | Event loop, message processing, request routing |
| [src/r2mcp.h]() | `ServerState` structure and public API definitions |
| [src/readbuffer.c]() | `ReadBuffer` implementation for JSON message extraction |

## Entry Point and Initialization

The server entry point is `main()` in [src/main.c:67-69](), which immediately delegates to `r2mcp_main()` at [src/main.c:71-285](). This function handles command-line argument parsing, initializes the `ServerState` structure, and starts the event loop.

### Command-Line Argument Parsing

Title: Command-Line Arguments and ServerState Initialization Flow

```mermaid
flowchart TD
    main["main()"] --> r2mcp_main["r2mcp_main()"]
    r2mcp_main --> parse["r_getopt_next() loop"]
    
    parse --> flags{Parse flags}
    flags -->|"-u url"| http["http_mode = true<br/>baseurl = url"]
    flags -->|"-m"| mini["minimode = true"]
    flags -->|"-R"| ro["readonly_mode = true"]
    flags -->|"-p"| perm["permissive_tools = true"]
    flags -->|"-s dir"| sand["sandbox = dir"]
    flags -->|"-e tool"| enable["enabled_tools list"]
    flags -->|"-S url"| svc["svc_baseurl = url"]
    flags -->|"-l file"| log["logfile = file"]
    flags -->|"-i"| ignore["ignore_analysis_level = true"]
    flags -->|"-r"| run["enable_run_command_tool = true"]
    flags -->|"-n"| noplug["loadplugins = false"]
    flags -->|"-t"| list["list_tools = true"]
    flags -->|"-T dsl"| test["dsl_tests = dsl"]
    
    parse --> init_ss["Initialize ServerState struct"]
    init_ss --> check_mode{http_mode?}
    check_mode -->|No| init_r2["r2mcp_state_init()"]
    check_mode -->|Yes| skip_r2["Skip local r2 init"]
    
    init_r2 --> load{loadplugins?}
    load -->|Yes| plugins["r_core_loadlibs()<br/>r_core_parse_radare2rc()"]
    load -->|No| cont
    plugins --> cont["Continue"]
    skip_r2 --> cont
    
    cont --> check_test{dsl_tests?}
    check_test -->|Yes| run_tests["r2mcp_run_dsl_tests()"]
    check_test -->|No| eventloop["r2mcp_eventloop()"]
    
    run_tests --> cleanup["Cleanup and exit"]
    eventloop --> cleanup
```

Sources: [src/main.c:71-285](), [src/main.c:98-189]()

The command-line parser uses `r_getopt_next()` to process flags defined at [src/main.c:96](). Key flags and their effects:

| Flag | Variable Set | Purpose |
|------|--------------|---------|
| `-u <url>` | `http_mode`, `baseurl` | Enable HTTP r2pipe client mode |
| `-m` | `minimode` | Expose minimal tool set |
| `-R` | `readonly_mode` | Expose only non-mutating tools |
| `-p` | `permissive_tools` | Allow calling non-listed tools |
| `-s <dir>` | `sandbox` | Restrict file operations to directory |
| `-e <tool>` | `enabled_tools` list | Whitelist specific tools (repeatable) |
| `-S <url>` | `svc_baseurl` | Enable supervisor service integration |
| `-l <file>` | `logfile` | Append debug logs to file |
| `-n` | `loadplugins` | Do not load radare2 plugins or rc files |
| `-r` | `enable_run_command_tool` | Enable dangerous `runCommand` tool |
| `-i` | `ignore_analysis_level` | Ignore analysis levels in tool calls |
| `-t` | `list_tools` | Print tool table and exit |
| `-T <dsl>` | `dsl_tests` | Run DSL tests and exit |

### ServerState Initialization

The `ServerState` structure is initialized at [src/main.c:199-225]() with configuration derived from command-line arguments:

```c
ServerState ss = {
    .info = {
        .name = "Radare2 MCP Connector",
        .version = R2MCP_VERSION
    },
    .capabilities = {
        .tools = true,
        .prompts = load_prompts,
        .resources = true
    },
    .instructions = "Use this server to analyze binaries with radare2",
    .initialized = false,
    .minimode = minimode,
    .readonly_mode = readonly_mode,
    // ... additional fields from command-line
};
```

Sources: [src/main.c:199-225]()

### Radare2 Core Initialization

If not running in HTTP mode, the server initializes a local `RCore` instance via `r2mcp_state_init()` at [src/r2mcp.c:106-117]():

Title: radare2 Core Initialization Flow

```mermaid
flowchart TD
    r2mcp_state_init["r2mcp_state_init(ServerState*)"] --> r_core_new["r_core_new()"]
    r_core_new --> check{core != NULL?}
    check -->|No| fail["Return false"]
    check -->|Yes| settings["r2state_settings(core)"]
    settings --> store["ss->rstate.core = core"]
    store --> logcb["r_log_add_callback(logcb, ss)"]
    logcb --> success["Return true"]
```

Sources: [src/r2mcp.c:106-117]()

The `r2state_settings()` function configures radare2 with optimal settings for MCP operation.

### Signal Handling (Unix)

On Unix systems, signal handlers are registered at [src/main.c:21-30]() to handle graceful shutdown:

```c
static void signal_handler(int signum) {
    const char msg[] = "\nInterrupt received, shutting down...\n";
    (void)write (STDERR_FILENO, msg, sizeof (msg) - 1);
    r2mcp_running_set (0);
    signal (signum, SIG_DFL);
}
```

The `setup_signals()` function at [src/main.c:21-30]() registers handlers for `SIGINT`, `SIGTERM`, `SIGHUP`, and ignores `SIGPIPE`.

Sources: [src/main.c:15-30]()

## Event Loop and Message Processing

The main event loop is implemented in `r2mcp_eventloop()` in `src/r2mcp.c`. This function runs until the global `running` flag is set to 0 (typically by a signal handler).

### Event Loop Structure

Title: r2mcp_eventloop Main Loop

```mermaid
flowchart TD
    start["r2mcp_eventloop(ServerState*)"] --> init_io["setvbuf(stdout, NULL, _IOLBF, 0)<br/>set_nonblocking_io(false)"]
    init_io --> create_buf["ReadBuffer* buffer = read_buffer_new()"]
    create_buf --> loop{running?}
    
    loop -->|Yes| read["read(STDIN_FILENO, chunk, 32768)"]
    read --> check_bytes{bytes_read}
    
    check_bytes -->|"> 0"| append["read_buffer_append(buffer, chunk, bytes_read)"]
    check_bytes -->|"== 0"| eof["EOF - stdin closed"]
    check_bytes -->|"< 0"| error["Check errno"]
    
    append --> extract_loop{Loop: extract messages}
    extract_loop --> get_msg["msg = read_buffer_get_message(buffer)"]
    get_msg --> has_msg{msg != NULL?}
    
    has_msg -->|Yes| process["process_mcp_message(ss, msg)"]
    has_msg -->|No| loop
    process --> free_msg["free(msg)"]
    free_msg --> extract_loop
    
    error --> check_errno{errno?}
    check_errno -->|"EAGAIN/EWOULDBLOCK/EINTR"| loop
    check_errno -->|Other| break["Break loop"]
    
    eof --> break
    break --> cleanup["read_buffer_free(buffer)"]
    loop -->|No| cleanup
    cleanup --> end["Return"]
```

Sources: [src/r2mcp.c:23-26](), [src/r2mcp.c:80-103]()

Key aspects of the event loop:

1. **Line-Buffered Output**: Sets stdout to line-buffered mode (`_IOLBF`) to ensure responses are visible to the client.
2. **Blocking I/O**: Uses `read()` calls on stdin, with `set_nonblocking_io(false)` ensuring synchronous processing.
3. **Message Extraction**: Attempts to extract multiple complete JSON messages from the buffer after each read.

### ReadBuffer Implementation

The `ReadBuffer` type (defined in [src/readbuffer.h]()) provides buffered reading with JSON message boundary detection. It uses brace counting to identify complete JSON objects.

Title: ReadBuffer Message Extraction

```mermaid
flowchart TD
    buffer["ReadBuffer with accumulated data"] --> get_msg["read_buffer_get_message()"]
    get_msg --> scan["Scan buffer from start"]
    scan --> count_braces["Count '{' and '}' characters"]
    count_braces --> check_balance{Braces balanced?}
    
    check_balance -->|No| no_msg["Return NULL"]
    check_balance -->|Yes| extract["Extract substring from 0 to balance point"]
    extract --> alloc["Allocate and copy message string"]
    alloc --> shift["Shift remaining data to buffer start"]
    shift --> return["Return message string"]
```

Sources: [src/r2mcp.h:6]()

### Message Processing

When a complete JSON message is extracted, it's passed to `process_mcp_message()`. The function distinguishes between:
- **Requests**: Have an `id` field, require a response.
- **Notifications**: No `id` field, do not require a response.

Title: process_mcp_message Flow

```mermaid
flowchart TD
    process["process_mcp_message(ServerState*, msg)"] --> log_in["r2mcp_log(ss, msg)"]
    log_in --> parse["request = r_json_parse(msg)"]
    parse --> check_parse{request != NULL?}
    
    check_parse -->|No| parse_err["jsonrpc_error_response(-32700, 'Parse error')"]
    parse_err --> send_err["send_response(ss, err)"]
    send_err --> end_err["return"]
    
    check_parse -->|Yes| extract["Extract id_json, method, params"]
    extract --> check_method{method != NULL?}
    
    check_method -->|No| invalid["jsonrpc_error_response(-32600, 'Invalid Request')"]
    invalid --> send_invalid["send_response(ss, err)"]
    send_invalid --> free_req["r_json_free(request)"]
    
    check_method -->|Yes| check_id{id_json exists?}
    check_id -->|Yes| is_request["Request: needs response"]
    check_id -->|No| is_notif["Notification: no response"]
    
    is_request --> handle["response = handle_mcp_request(ss, method, params, id)"]
    handle --> send_resp["send_response(ss, response)"]
    send_resp --> free_resp["free(response)"]
    free_resp --> free_req
    
    is_notif --> log_notif["Log notification type"]
    log_notif --> free_req
    
    free_req --> end["return"]
```

Sources: [src/r2mcp.c:35-48]()

## Request Routing and Dispatch

The `handle_mcp_request()` function is the central dispatcher that routes JSON-RPC methods to their appropriate handler functions.

### Method Dispatch

Title: handle_mcp_request Routing Logic

```mermaid
flowchart TD
    handle["handle_mcp_request(ss, method, params, id)"] --> cap_check["check_capabilities()"]
    cap_check --> cap_ok{Capabilities OK?}
    
    cap_ok -->|No| cap_err["jsonrpc_error_response(-32601, error, id)"]
    cap_ok -->|Yes| route{Route by method}
    
    route -->|"initialize"| init["handle_initialize(ss, params)"]
    route -->|"notifications/initialized"| notif["return NULL"]
    route -->|"ping"| ping["result = strdup('{}')"]
    route -->|"tools/list"| list_tools["handle_list_tools(ss, params)"]
    route -->|"tools/call"| call_tool["Extract tool_name, tool_args"]
    route -->|"prompts/list"| list_prompts["handle_list_prompts(ss, params)"]
    route -->|"prompts/get"| get_prompt["handle_get_prompt(ss, params)"]
    route -->|"resources/list"| res_list["result = strdup('{\"resources\":[]}')"]
    route -->|Other| unknown["jsonrpc_error_response(-32601, 'Unknown method')"]
    
    call_tool --> svc_check{svc_baseurl set?}
    svc_check -->|Yes| supervisor["Build JSON request<br/>curl_post_capture(svc_baseurl, req)"]
    svc_check -->|No| direct_call["handle_call_tool(ss, tool_name, tool_args)"]
    
    supervisor --> parse_svc["Parse supervisor response"]
    parse_svc --> svc_action{Response type?}
    svc_action -->|"error"| svc_err["jsonrpc_error_response(-32000, err)"]
    svc_action -->|"r2cmd"| r2cmd_exec["r2mcp_cmd(ss, r2cmd)<br/>jsonrpc_tooltext_response()"]
    svc_action -->|"tool/arguments"| modified_call["handle_call_tool() with modified params"]
    svc_action -->|No response| direct_call
    
    init --> wrap["result obtained"]
    ping --> wrap
    list_tools --> wrap
    direct_call --> wrap
    modified_call --> wrap
    r2cmd_exec --> wrap
    list_prompts --> wrap
    get_prompt --> wrap
    res_list --> wrap
    
    wrap --> success["jsonrpc_success_response(ss, result, id)"]
    success --> return["return response"]
    cap_err --> return
    unknown --> return
    svc_err --> return
    notif --> return
```

Sources: [src/r2mcp.c:173-226](), [src/r2mcp.c:232-263]()

### Supported Methods

The server implements the following JSON-RPC methods:

| Method | Handler Function | Purpose |
|--------|------------------|---------|
| `initialize` | `handle_initialize()` | Capability negotiation and session setup |
| `ping` | (inline) | Health check |
| `tools/list` | `handle_list_tools()` | Return available tool catalog |
| `tools/call` | `handle_call_tool()` | Execute a specific tool |
| `prompts/list` | `handle_list_prompts()` | Return available prompts |
| `prompts/get` | `handle_get_prompt()` | Get specific prompt with arguments |
| `resources/list` | (inline) | Return empty resources list |

### Capability Checks

Before dispatching, `check_capabilities()` at [src/r2mcp.c:221-226]() performs two checks:

1. **`check_cap` (Client)**: Checks if the **client** supports capabilities required by the method using `client_caps` map at [src/r2mcp.c:181-185]().
2. **`check_cap` (Server)**: Checks if the **server** exposes capabilities for the requested method prefix using `server_caps` map at [src/r2mcp.c:173-179]().

### Initialize Handler

The `handle_initialize()` function at [src/r2mcp.c:232-263]() processes the `initialize` method. It stores `client_capabilities` and `client_info` and builds a response containing `protocolVersion` (defined as `2025-06-18` at [src/r2mcp.c:16]()) and server capabilities.

Sources: [src/r2mcp.c:16](), [src/r2mcp.c:232-263]()

### Supervisor Integration

When `ss->svc_baseurl` is set (via `-S` flag), tool calls can be intercepted and sent to the supervisor service for approval via `curl_post_capture()` at [src/r2mcp.h:117](). This allows for external mediation of dangerous or sensitive tool calls.

For details on initialization, see [Entry Point and Initialization](#3.1).
For details on the event loop, see [Event Loop and Message Processing](#3.2).
For details on routing, see [Request Routing and Dispatch](#3.3).
For details on state, see [State Management (ServerState)](#3.4).
For details on logs, see [Logging and Error Handling](#3.5).

---

