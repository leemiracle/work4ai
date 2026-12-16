<!-- source: DeepWiki mcp.deepwiki.com · repo geohot/qira · page 6 IDA Integration · fetched 2026-11-16 -->

# IDA Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida/bin/qira_ida66_linux.plx](ida/bin/qira_ida66_linux.plx)
- [ida/bin/qira_ida66_linux.plx64](ida/bin/qira_ida66_linux.plx64)
- [ida/build.sh](ida/build.sh)
- [ida/libs/mac_libwebsockets.a](ida/libs/mac_libwebsockets.a)
- [ida/python/qira.py](ida/python/qira.py)
- [ida/template.cpp](ida/template.cpp)
- [middleware/arch.py](middleware/arch.py)
- [web/client/ida.js](web/client/ida.js)

</details>



This page documents the integration between QIRA (QEMU Interactive Runtime Analyser) and IDA Pro. This integration allows bidirectional communication between QIRA's dynamic analysis environment and IDA Pro's static analysis capabilities, enabling synchronized navigation, sharing of metadata (such as comments and names), and enhanced reverse engineering workflow.

For information about the IDA plugin specifically, see [IDA Plugin](#6.1).

## Overview of IDA Integration

QIRA's IDA integration provides a bridge between dynamic and static analysis, allowing:

1. Synchronized navigation - Moving in one tool updates the other
2. Shared metadata - Comments and names created in one tool are reflected in the other
3. Visual cues - Execution paths can be visualized in IDA
4. Integrated workflow - Combine dynamic execution insights with static analysis capabilities

### Integration Architecture

```mermaid
flowchart TD
    subgraph "IDA Pro"
        IDAPlugin["IDA Plugin (C++ or Python)"]
        IDAHooks["IDA API Hooks"]
        IDAViews["IDA Views"]
    end
    
    subgraph "Communication"
        WebSockets["WebSocket Server (Port 3003)"]
    end
    
    subgraph "QIRA Web UI"
        JSClient["ida.js Client"]
        UIComponents["Web UI Components"]
        TracingEngine["Tracing Engine"]
    end
    
    IDAPlugin <--> WebSockets
    WebSockets <--> JSClient
    
    IDAPlugin --> IDAHooks
    IDAHooks --> IDAViews
    
    JSClient --> UIComponents
    UIComponents --> TracingEngine
    
    IDAHooks -.-> |"cursor_position, names, comments"| IDAPlugin
    JSClient -.-> |"addresses, tags, trails"| UIComponents
```

Sources: [ida/template.cpp:451-489](), [web/client/ida.js:1-44](), [ida/python/qira.py:24-56]()

## Communication Protocol

The IDA integration uses WebSockets for bidirectional communication between QIRA and IDA Pro. This allows for real-time updates without polling or frequent HTTP requests.

### Communication Flow

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Plugin as "IDA Plugin"
    participant WS as "WebSocket Server (Port 3003)"
    participant Client as "ida.js Client"
    participant QIRA as "QIRA Web UI"
    
    Note over Plugin: On IDA startup
    Plugin->>WS: Start WebSocket server
    
    Note over Client: On QIRA startup
    Client->>WS: Connect to WebSocket
    WS->>Plugin: Connection established
    
    Note over IDA: User navigates in IDA
    IDA->>Plugin: cursor_position changes
    Plugin->>WS: "setiaddr 0xADDRESS"
    WS->>Client: "setiaddr 0xADDRESS"
    Client->>QIRA: Update Session.set("iaddr")
    
    Note over QIRA: User navigates in QIRA
    QIRA->>Client: Session.get('iaddr') changes
    Client->>WS: "setaddress 0xADDRESS"
    WS->>Plugin: "setaddress 0xADDRESS"
    Plugin->>IDA: jumpto(address)
    
    Note over IDA: User adds name/comment in IDA
    IDA->>Plugin: name/comment changed
    Plugin->>WS: "setname 0xADDR NAME" or "setcmt 0xADDR COMMENT"
    WS->>Client: "setname 0xADDR NAME" or "setcmt 0xADDR COMMENT"
    Client->>QIRA: stream.emit("settags", ...)
```

Sources: [ida/template.cpp:434-448](), [ida/template.cpp:379-417](), [web/client/ida.js:14-38]()

## Message Types

The IDA integration uses a simple text-based protocol for communication. These messages are exchanged via WebSockets between QIRA and IDA.

| Direction      | Message Format          | Description                                    |
|----------------|-------------------------|------------------------------------------------|
| QIRA → IDA     | `setaddress 0xADDRESS`  | Navigate IDA to specified address              |
| QIRA → IDA     | `setname 0xADDR NAME`   | Set name/symbol for specified address          |
| QIRA → IDA     | `setcmt 0xADDR COMMENT` | Set comment for specified address              |
| QIRA → IDA     | `settrail CLNUM,ADDR;...` | Set address trail for visualizing execution  |
| IDA → QIRA     | `setiaddr 0xADDRESS`    | Notify QIRA about instruction address in IDA   |
| IDA → QIRA     | `setdaddr 0xADDRESS`    | Notify QIRA about data address in IDA          |
| IDA → QIRA     | `setname 0xADDR NAME`   | Notify QIRA about name change in IDA           |
| IDA → QIRA     | `setcmt 0xADDR COMMENT` | Notify QIRA about comment change in IDA        |

Sources: [ida/template.cpp:419-427](), [web/client/ida.js:55-90](), [ida/python/qira.py:57-65]()

## Plugin Implementation

QIRA offers two implementations of the IDA plugin:

1. **C++ Plugin** - The main implementation with full functionality
2. **Python Plugin** - An alternative implementation with similar capabilities

### C++ Plugin Architecture

```mermaid
classDiagram
    class IDAP_init {
        +int init(void)
        Initializes plugin
        Hooks UI notification point
        Starts WebSocket thread
    }
    
    class IDAP_term {
        +void term(void)
        Unhooks notifications
        Exits WebSocket thread
    }
    
    class IDAP_run {
        +void run(int arg)
        Manually sends names and comments
    }
    
    class hook {
        +int hook(void*, int, va_list)
        Tracks cursor position
        Updates current address
    }
    
    class websocket_thread {
        +int thread(void*)
        Runs WebSocket server
        Processes messages
    }
    
    class queue_hdr {
        +queue_item* head
        +queue_item* foot
        Message queue for WebSocket
    }
    
    class callback_qira {
        +int callback(context, wsi, reason, user, in, len)
        Handles WebSocket messages
        Processes commands from QIRA
    }

    IDAP_init --> hook
    IDAP_init --> websocket_thread
    websocket_thread --> callback_qira
    callback_qira --> thread_safe_set_name
    callback_qira --> thread_safe_set_cmt
    callback_qira --> thread_safe_jump_to
    hook --> update_address
```

Sources: [ida/template.cpp:500-539](), [ida/template.cpp:429-448](), [ida/template.cpp:134-334]()

### Key Plugin Functions

The C++ plugin implements several key functions to handle synchronization:

| Function | Purpose |
|----------|---------|
| `init_queue` | Initializes the message queue for asynchronous communication |
| `hook` | Monitors IDA cursor changes and updates QIRA with current address |
| `update_address` | Sends current address from IDA to QIRA via WebSocket |
| `send_names` | Sends symbol names from IDA to QIRA |
| `send_comments` | Sends comments from IDA to QIRA |
| `thread_safe_jump_to` | Thread-safe function to navigate to an address in IDA |
| `thread_safe_set_name` | Thread-safe function to set a name in IDA |
| `thread_safe_set_cmt` | Thread-safe function to set a comment in IDA |
| `ws_send` | Adds message to queue for asynchronous sending via WebSocket |

Sources: [ida/template.cpp:44-132](), [ida/template.cpp:234-251](), [ida/template.cpp:379-417]()

## Client-Side Integration

The client-side integration is handled by `ida.js`, which establishes a WebSocket connection to the IDA plugin and provides an interface for QIRA's web UI to communicate with IDA.

### Key JavaScript Functions

| Function | Purpose |
|----------|---------|
| `do_ida_socket` | Establishes WebSocket connection to IDA plugin |
| `send_cmd` | Sends commands to IDA via WebSocket |
| `onmessage` handler | Processes messages from IDA and updates QIRA UI |

Sources: [web/client/ida.js:3-43](), [web/client/ida.js:45-53]()

### Reactive Data Flow

The client uses Meteor's reactive data system (Deps) to automatically send updates to IDA when relevant data changes in QIRA:

1. When the current instruction address changes in QIRA, it's sent to IDA
2. When tags (names, comments) are updated in QIRA, they're sent to IDA
3. When a trail of addresses is generated in QIRA, it's sent to IDA for visualization

Sources: [web/client/ida.js:55-90]()

## Python Plugin Alternative

In addition to the C++ plugin, QIRA also provides a Python implementation of the IDA plugin. This implementation offers similar functionality but uses Python's IDA API.

### Python Plugin Structure

```mermaid
classDiagram
    class qiraplugin_t {
        +int init()
        +void run(int arg)
        +void term()
    }
    
    class MyIDAViewWrapper {
        +void OnViewCurpos()
        Tracks cursor position
    }
    
    class idbhook {
        +int cmt_changed(a, b)
        Handles comment changes
    }
    
    class idphook {
        +int renamed(ea, new_name, local_name)
        Handles name changes
    }
    
    class uihook {
        +int current_tform_changed(a1, a2)
        Tracks UI form changes
    }
    
    class QiraServer {
        +void handleMessage()
        +void handleConnected()
        +void handleClose()
    }
    
    qiraplugin_t --> idbhook
    qiraplugin_t --> idphook
    qiraplugin_t --> uihook
    qiraplugin_t --> QiraServer
    uihook --> MyIDAViewWrapper
    QiraServer --> handle_message_queue
```

Sources: [ida/python/qira.py:114-159](), [ida/python/qira.py:67-112](), [ida/python/qira.py:809-819]()

## Setting Up and Using the IDA Integration

To use the IDA integration, the following steps are required:

1. **Install the IDA Plugin**:
   - The plugin binary must be placed in the IDA Pro plugins directory
   - The build script (`ida/build.sh`) can be used to compile the plugin for different platforms

2. **Start IDA Pro with the Plugin**:
   - The plugin should automatically load when IDA starts
   - You can verify it's loaded by looking for "QIRA server" in the Plugins menu

3. **Start QIRA**:
   - When QIRA's web UI loads, it will automatically attempt to connect to the IDA plugin
   - A successful connection will be indicated in the browser console

4. **Usage**:
   - Navigation in either tool will be synchronized
   - Names and comments created in either tool will be reflected in the other
   - Trail visualization can be used to see execution paths in IDA

Sources: [ida/build.sh:1-36](), [ida/template.cpp:500-539](), [web/client/ida.js:55-60]()

## Technical Implementation Details

### WebSocket Communication

The IDA plugin listens for WebSocket connections on port 3003. The plugin uses the libwebsockets library to handle WebSocket communication.

```mermaid
flowchart TD
    subgraph "IDA Plugin"
        WSThread["websocket_thread"] --> WSContext["libwebsocket_context"]
        WSContext --> Protocols["protocols Array"]
        Protocols --> HTTP["callback_http"]
        Protocols --> QIRA["callback_qira"]
        QIRA --> MsgQueue["Message Queue (gq)"]
    end
    
    subgraph "Message Handling"
        QIRA --> SetAddr["setaddress Handler"]
        QIRA --> SetName["setname Handler"]
        QIRA --> SetCmt["setcmt Handler"]
        QIRA --> SetTrail["settrail Handler"]
    end
    
    subgraph "IDA API"
        SetAddr --> JumpTo["thread_safe_jump_to"]
        SetName --> SetIDName["thread_safe_set_name"]
        SetCmt --> SetIDCmt["thread_safe_set_cmt"]
        SetTrail --> SetColors["set_trail_colors"]
    end
    
    WSOut["ws_send"] --> MsgQueue
    Hook["hook Function"] --> WSOut
```

Sources: [ida/template.cpp:451-499](), [ida/template.cpp:337-363](), [ida/template.cpp:134-334]()

### Thread-Safe IDA API Calls

Since the WebSocket server runs in a separate thread, the plugin needs to make thread-safe calls to the IDA API. This is achieved using UI request objects that execute in the main IDA thread.

The plugin defines thread-safe versions of key IDA API functions:

```
thread_safe_set_item_color
thread_safe_set_name
thread_safe_set_cmt
thread_safe_jump_to
```

Each of these functions creates a UI request object that safely executes the corresponding IDA API call in the main thread.

Sources: [ida/template.cpp:138-188](), [ida/template.cpp:236-251]()

### Message Queue

The plugin implements a simple message queue to handle asynchronous sending of messages over WebSockets. This ensures that messages are properly queued and sent when the WebSocket connection is not busy.

The queue consists of:
- `queue_hdr` structure containing head and foot pointers
- `queue_item` structure containing the message and its length
- `enqueue` and `dequeue` functions to manage the queue

Sources: [ida/template.cpp:27-36](), [ida/template.cpp:44-122](), [ida/template.cpp:337-363]()

## Limitations and Considerations

1. **Platform Compatibility**: The C++ plugin has been tested primarily on Linux and macOS platforms.

2. **IDA Pro Version Compatibility**: The plugin may require adjustments for different versions of IDA Pro.

3. **Performance**: The synchronization can slow down IDA Pro when working with large binaries or when rapidly navigating through code.

4. **Security**: The WebSocket server listens on localhost only, but there is no authentication mechanism. Be aware of potential security implications when running both tools on a shared system.

Sources: [ida/build.sh:4-15](), [ida/template.cpp:466-467]()

---

