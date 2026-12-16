<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2-r2pipe · page 2 Core Architecture and Concepts · fetched 2026-11-16 -->

# Core Architecture and Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/Makefile](python/Makefile)
- [python/examples/test2.py](python/examples/test2.py)
- [python/python-wrapper](python/python-wrapper)
- [python/r2pipe/__init__.py](python/r2pipe/__init__.py)
- [python/r2pipe/native.py](python/r2pipe/native.py)
- [python/r2pipe/open_async.py](python/r2pipe/open_async.py)
- [python/r2pipe/open_base.py](python/r2pipe/open_base.py)
- [python/r2pipe/open_sync.py](python/r2pipe/open_sync.py)
- [python/test/race.py](python/test/race.py)
- [python/test/race.sh](python/test/race.sh)

</details>



This document explains the fundamental architecture and design principles of r2pipe, focusing on the communication backends, core abstractions, and implementation patterns. The Python implementation serves as the primary reference due to its completeness and maturity. For detailed information about specific language implementations, see [Language Implementations](#3). For practical usage examples, see [Examples and Tutorials](#5).

## Fundamental r2pipe Concept

r2pipe is a communication protocol and library ecosystem that enables programmatic interaction with radare2 instances. The core principle is simple: send string commands to radare2 and receive string responses, with optional JSON parsing for structured data.

The fundamental operation is encapsulated in the `cmd()` method pattern found across all implementations:

```python
r = r2pipe.open("/bin/ls")
result = r.cmd("pd 10")        # Disassemble 10 instructions
json_data = r.cmdj("aoj")      # Analysis info as JSON object
```

**r2pipe Communication Paradigm**
```mermaid
graph TD
    ClientApp["Client Application"] --> R2PipeLib["r2pipe Library"]
    R2PipeLib --> CmdInterface["cmd() / cmdj() Interface"]
    CmdInterface --> Backend["Communication Backend"]
    Backend --> RadareInstance["radare2 Instance"]
    
    RadareInstance --> StringResponse["String Response"]
    StringResponse --> JSONParser["JSON Parser (optional)"]
    JSONParser --> ClientApp
    
    subgraph "Core Operations"
        CmdStr["r_core_cmd_str()"]
        CmdInterface --> CmdStr
    end
```

Sources: [python/r2pipe/__init__.py:18-24](), [python/r2pipe/open_base.py:265-281]()

## Communication Backends Architecture

r2pipe supports multiple communication backends, each optimized for different deployment scenarios. The backend selection is determined by the URI scheme passed to the `open()` function.

**Backend Selection and Routing**
```mermaid
graph TD
    OpenCall["r2pipe.open(uri)"] --> URIParser["URI Parser"]
    
    URIParser --> |"http://"| HTTPBackend["_cmd_http()"]
    URIParser --> |"tcp://"| TCPBackend["_cmd_tcp()"] 
    URIParser --> |"ccall://"| NativeBackend["_cmd_native()"]
    URIParser --> |"#!pipe"| PipeBackend["_cmd_pipe()"]
    URIParser --> |"file path"| ProcessBackend["_cmd_process()"]
    
    HTTPBackend --> HTTPServer["radare2 HTTP Server"]
    TCPBackend --> TCPServer["radare2 TCP Server"]
    NativeBackend --> LibrCore["libr_core.so"]
    PipeBackend --> R2PipeEnv["R2PIPE_IN/OUT env vars"]
    ProcessBackend --> R2Process["radare2 child process"]
    
    subgraph "radare2 Instances"
        HTTPServer
        TCPServer
        LibrCore
        R2PipeEnv
        R2Process
    end
```

Sources: [python/r2pipe/open_sync.py:39-44](), [python/r2pipe/open_sync.py:45-51](), [python/r2pipe/open_base.py:124-166]()

### Backend Implementation Details

| Backend | URI Pattern | Implementation Method | Use Case |
|---------|-------------|----------------------|----------|
| Process | File path | `_cmd_process()` | Local file analysis |
| HTTP | `http://host:port` | `_cmd_http()` | Remote web server |
| TCP | `tcp://host:port` | `_cmd_tcp()` | Remote TCP server |  
| Native | `ccall://file` | `_cmd_native()` | In-process library calls |
| Pipe | `#!pipe` | `_cmd_pipe()` | Parent r2 session |

### Process Backend Implementation

The process backend spawns a radare2 child process and communicates via stdin/stdout pipes:

**Process Communication Flow**
```mermaid
sequenceDiagram
    participant Client as "r2pipe Client"
    participant Process as "radare2 Process"
    participant Stdin as "process.stdin"
    participant Stdout as "process.stdout"
    
    Client->>Process: Popen(["radare2", "-q0", filename])
    Process->>Client: Initial \x00 byte
    
    Client->>Stdin: cmd + "\n" (UTF-8)
    Stdin->>Process: Command string
    Process->>Stdout: Response + \x00
    Stdout->>Client: Read until \x00 terminator
    Client->>Client: Decode UTF-8 response
```

Sources: [python/r2pipe/open_sync.py:68-91](), [python/r2pipe/open_sync.py:123-187]()

### HTTP Backend Implementation

The HTTP backend communicates with radare2's built-in web server using URL-encoded commands:

```python
def _cmd_http(self, cmd):
    quocmd = urllib.parse.quote(cmd)
    response = urlopen("{uri}/{cmd}".format(uri=self.uri, cmd=quocmd))
    return response.read().decode("utf-8", errors="ignore")
```

Sources: [python/r2pipe/open_sync.py:189-196]()

### Native Backend Implementation

The native backend uses ctypes to directly call libr_core functions, bypassing process boundaries:

**Native Library Integration**
```mermaid
graph TD
    R2PipeClient["r2pipe Client"] --> CtypesWrapper["ctypes Wrapper"]
    CtypesWrapper --> LibrCore["libr_core.so"]
    
    subgraph "Native Components"
        RCoreNew["r_core_new()"]
        RCoreCmdStr["r_core_cmd_str()"] 
        RCoreFree["r_core_free()"]
    end
    
    LibrCore --> RCoreNew
    LibrCore --> RCoreCmdStr
    LibrCore --> RCoreFree
    
    CtypesWrapper --> RCoreStruct["RCore Structure"]
    RCoreStruct --> CoreInstance["r2 core instance"]
```

Sources: [python/r2pipe/native.py:113-131](), [python/r2pipe/open_base.py:206-220]()

## Core Design Principles

### Base Class Architecture

All r2pipe implementations inherit from `OpenBase`, which provides the common interface and utility methods:

**Class Hierarchy**
```mermaid
classDiagram
    class OpenBase {
        +cmd(cmd) str
        +cmdj(cmd) dict
        +cmdJ(cmd) object
        +syscmd(cmd) str
        +quit()
        +_cmd(cmd) str*
        -cache dict
        -use_cache bool
    }
    
    class open_sync {
        +_cmd_process(cmd) str
        +_cmd_http(cmd) str  
        +_cmd_tcp(cmd) str
        +_cmd_native(cmd) str
        +_cmd_pipe(cmd) str
        -process Popen
        -conn socket
    }
    
    class open_async {
        +_cmd_process(cmd) coroutine
        +_cmd_http(cmd) coroutine
        +_cmd_tcp(cmd) coroutine
        +wait(task)
        -_loop EventLoop
        -process Process
    }
    
    OpenBase <|-- open_sync
    OpenBase <|-- open_async
```

Sources: [python/r2pipe/open_base.py:99-338](), [python/r2pipe/open_sync.py:30-206](), [python/r2pipe/open_async.py:20-219]()

### Command Execution Pattern

The core command execution follows a consistent pattern across all backends:

1. **Command Preprocessing**: Strip whitespace, replace newlines with semicolons
2. **Backend Selection**: Route to appropriate `_cmd_*()` method  
3. **Transport Layer**: Send command via chosen protocol
4. **Response Processing**: Decode response, handle termination markers
5. **JSON Parsing**: Optional parsing for `cmdj()` methods

```python
def cmd(self, cmd, **kwargs):
    res = self._cmd(cmd, **kwargs)
    if res is None:
        return None
    return res

def cmdj(self, cmd, **kwargs):
    result = self.cmd(cmd, **kwargs)
    if result == "":
        result = "{}"
    try:
        data = json.loads(result)
    except (ValueError, KeyError, TypeError) as e:
        sys.stderr.write("r2pipe.cmdj.Error: %s\n" % (e))
        data = None
    return data
```

Sources: [python/r2pipe/open_base.py:265-298]()

### Environment Detection

r2pipe automatically detects its execution context to choose appropriate backends:

```python
def in_r2():
    """Return whether r2pipe is called from radare2 environment"""
    try:
        a = int(os.environ["R2PIPE_IN"]) 
        b = int(os.environ["R2PIPE_OUT"])
        return a > 0 and b > 0
    except:
        return False
```

Sources: [python/r2pipe/__init__.py:35-44](), [python/r2pipe/open_base.py:49-58]()

## Threading and Concurrency

### Process Backend Synchronization

The process backend implements a mutex-based locking mechanism to prevent command interference in multi-threaded environments:

```python
def _cmd_process(self, cmd):
    import threading
    if not hasattr(self, '_cmd_lock'):
        self._cmd_lock = threading.Lock()
    
    with self._cmd_lock:
        # Command execution with pending buffer management
```

Sources: [python/r2pipe/open_sync.py:124-141]()

### Asynchronous Implementation

The async implementation provides coroutine-based command execution with proper event loop management:

```python  
async def _cmd_process(self, cmd, future, callback):
    cmd = cmd.strip().replace("\n", ";")
    self.process.stdin.write(bytes(cmd + "\n", "utf-8"))
    
    out = []
    while True:
        foo = await self.process.stdout.read(1)
        if foo == b"\x00":
            break
        out.append(foo)
```

Sources: [python/r2pipe/open_async.py:103-144]()

## Error Handling and Robustness

### Process Management

r2pipe implements robust process lifecycle management with proper cleanup:

```python
def quit(self):
    if hasattr(self, "process"):
        for f in [self.process.stdin, self.process.stdout]:
            if f is not None:
                f.close()
        self.process.terminate()
        self.process.wait()
```

Sources: [python/r2pipe/open_base.py:230-249]()

### Response Buffering  

The process backend maintains a pending buffer to handle partial responses and command boundaries:

```python
# Pending buffer management in _cmd_process
old_pending = self.pending
self.pending = b""

if old_pending:
    zro = old_pending.find(b"\x00")
    if zro != -1:
        out += old_pending[0:zro]
        return out.decode("utf-8", errors="ignore")
```

Sources: [python/r2pipe/open_sync.py:132-155]()

---

