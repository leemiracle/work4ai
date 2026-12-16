<!-- source: DeepWiki mcp.deepwiki.com · repo federicodotta/Brida · page 3 Python Pyro Server · fetched 2026-11-16 -->

# Python Pyro Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [res/bridaServicePyro.py](res/bridaServicePyro.py)

</details>



This page documents `res/bridaServicePyro.py`, the Python bridge process that sits between the Burp Suite Java extension and the Frida instrumentation runtime. It exposes a [Pyro4](https://pyro4.readthedocs.io/) RPC interface that the Java layer calls to control Frida sessions and invoke Frida script exports.

For the Java side that spawns this process and calls into it, see [BurpExtender Main Class](#2.1). For the Frida script exports that `callexportfunction` invokes, see [Frida Agent Scripts](#4).

---

## Role in the Overall Architecture

The Python server is the middle layer in Brida's three-layer architecture. It is started as a subprocess by the Java extension, listens on a configurable host/port for Pyro4 RPC calls, and translates those calls into Frida API operations.

**Architecture diagram: Python Pyro Server in context**

```mermaid
flowchart LR
    A["BurpExtender.java\n(Java)"] -->|"Pyro4 RPC"| B["BridaServicePyro\n(Python / bridaServicePyro.py)"]
    B -->|"frida Python API"| C["Frida Runtime\n(device / frida-server)"]
    C -->|"script exports_sync"| D["brida.js\n(Frida Agent)"]
    D -->|"return value"| B
    B -->|"return value"| A
```

Sources: [res/bridaServicePyro.py:1-144]()

---

## Startup and Daemon Registration

The script is launched directly from the command line by the Java extension, passing `host` and `port` as positional arguments.

[res/bridaServicePyro.py:132-144]()

The startup sequence is:

1. Replace `sys.stdout` and `sys.stderr` with `Unbuffered` wrappers (see below).
2. Read `host` from `sys.argv[1]` and `port` from `sys.argv[2]`.
3. Instantiate a `Pyro4.Daemon` bound to that host and port.
4. Instantiate `BridaServicePyro(daemon)` and register it with the daemon under the fixed object ID `BridaServicePyro`.
5. Print `"Ready."` to stdout — the Java side reads this string to know the server is accepting connections.
6. Enter `daemon.requestLoop()`, blocking until `shutdown()` is called.

**Startup sequence diagram**

```mermaid
sequenceDiagram
    participant Java as "BurpExtender.java"
    participant Py as "bridaServicePyro.py"
    participant Pyro as "Pyro4.Daemon"

    Java->>Py: "spawn subprocess(host, port)"
    Py->>Py: "sys.stdout = Unbuffered(sys.stdout)"
    Py->>Pyro: "Pyro4.Daemon(host, port)"
    Py->>Pyro: "daemon.register(bs, objectId='BridaServicePyro')"
    Py->>Java: "print('Ready.')"
    Py->>Pyro: "daemon.requestLoop()"
```

Sources: [res/bridaServicePyro.py:132-144]()

---

## `Unbuffered` Class

| Attribute | Detail |
|---|---|
| **File** | `res/bridaServicePyro.py` |
| **Lines** | [res/bridaServicePyro.py:10-20]() |
| **Purpose** | Wraps a stream so every `write` and `writelines` call is immediately followed by `flush()` |

Python's default stdout buffering causes the Java `ProcessBuilder`-based reader to block indefinitely waiting for output that never arrives. `Unbuffered` eliminates this by flushing on every write. It delegates all other attribute access to the underlying stream via `__getattr__`.

Applied at module level to both `sys.stdout` and `sys.stderr`:

[res/bridaServicePyro.py:132-133]()

---

## `BridaServicePyro` Class

Decorated with `@Pyro4.expose`, making all its public methods callable over the Pyro4 RPC connection.

[res/bridaServicePyro.py:22-129]()

The constructor stores a reference to the `Pyro4.Daemon` instance so the `shutdown()` method can stop the event loop.

### Method Summary

| Method | Signature | Purpose |
|---|---|---|
| `attach_application` | `(pid, frida_script, device, host_port_device_id)` | Attaches Frida to a running process |
| `spawn_application` | `(application_id, frida_script, device, host_port_device_id)` | Spawns and attaches to a new process |
| `resume_application` | `()` | Resumes a spawned (suspended) process |
| `reload_script` | `()` | Reloads the Frida script into the current session |
| `disconnect_application` | `()` | Kills the target process |
| `detach_application` | `()` | Detaches the Frida session without killing |
| `callexportfunction` | `(methodName, args)` | Calls a named export from the loaded Frida script |
| `shutdown` | `()` | Stops the Pyro4 daemon (one-way) |

---

## Device Selection

Both `attach_application` and `spawn_application` use the same five-branch device selection logic, driven by the `device` string parameter.

[res/bridaServicePyro.py:36-45]() (attach), [res/bridaServicePyro.py:62-71]() (spawn)

| `device` value | Frida API call | Description |
|---|---|---|
| `"local"` | `frida.get_local_device()` | Local device (e.g., same machine) |
| `"usb"` | `frida.get_usb_device()` | First USB-connected device |
| `"remote"` | `frida.get_remote_device()` | Default remote device |
| `"device"` | `frida.get_device(host_port_device_id)` | Specific device by ID |
| *(any other)* | `frida.get_device_manager().add_remote_device(host_port_device_id)` | Adds and uses a remote device by host:port |

---

## `attach_application`

[res/bridaServicePyro.py:27-55]()

1. If `pid` is numeric (checked with `.isnumeric()`), converts it to `int`; otherwise keeps it as a string (process name).
2. Selects the Frida device (see table above).
3. Calls `self.device.attach(self.pid)` to get a session.
4. Reads the script file from `frida_script` path using UTF-8 encoding via `codecs.open`.
5. Creates and loads the script into the session.

**attach flow diagram**

```mermaid
flowchart TD
    A["attach_application(pid, frida_script, device, host_port_device_id)"] --> B{"pid.isnumeric()?"}
    B -->|"yes"| C["self.pid = int(pid)"]
    B -->|"no"| D["self.pid = pid (string)"]
    C --> E["device selection"]
    D --> E
    E --> F["self.device.attach(self.pid)"]
    F --> G["codecs.open(frida_script, 'r', 'utf-8')"]
    G --> H["session.create_script(source)"]
    H --> I["script.load()"]
```

Sources: [res/bridaServicePyro.py:27-55]()

---

## `spawn_application`

[res/bridaServicePyro.py:57-86]()

The spawn flow differs from attach in that it calls `self.device.spawn([self.application_id])` to start the process, receiving a PID, then immediately attaches. The process is left **suspended** after spawn; a subsequent call to `resume_application` is required to start execution.

**spawn vs attach comparison**

```mermaid
flowchart LR
    subgraph "spawn_application"
        S1["device selection"] --> S2["device.spawn([application_id])"]
        S2 --> S3["device.attach(pid)"]
        S3 --> S4["script.load()"]
        S4 --> S5["(process suspended — await resume_application)"]
    end
    subgraph "attach_application"
        A1["device selection"] --> A2["device.attach(pid)"]
        A2 --> A3["script.load()"]
    end
```

Sources: [res/bridaServicePyro.py:27-86]()

---

## `resume_application`

[res/bridaServicePyro.py:88-92]()

Calls `self.device.resume(self.pid)`. Only meaningful after `spawn_application`, which leaves the process suspended. Called from the Java side after the Frida script has been loaded and hooks are in place.

---

## `reload_script`

[res/bridaServicePyro.py:94-102]()

Re-reads the script file from the stored `self.frida_script` path and calls `session.create_script(source)` followed by `script.load()` on the existing session. This replaces `self.script` with the new script object, allowing live updates to the Frida agent without restarting the session.

---

## `disconnect_application` and `detach_application`

| Method | Frida call | Effect |
|---|---|---|
| `disconnect_application` | `self.device.kill(self.pid)` | Terminates the target process |
| `detach_application` | `self.session.detach()` | Removes Frida instrumentation; process continues running |

Sources: [res/bridaServicePyro.py:104-112]()

---

## `callexportfunction`

[res/bridaServicePyro.py:114-124]()

This is the primary runtime RPC method. It invokes a named export from the loaded Frida script synchronously.

```
method_to_call = getattr(self.script.exports_sync, methodName)
```

`exports_sync` is the Frida Python API's synchronous view of the script's `rpc.exports` object. Any name registered in the JavaScript agent under `rpc.exports` becomes callable here.

**Argument handling:** The Java side passes a `List` object via Pyro4. To avoid serialization issues at the Python–Java boundary, the method explicitly iterates the argument list and builds a new native Python list `s` before unpacking it with `*s` in the call.

[res/bridaServicePyro.py:118-123]()

**callexportfunction data flow**

```mermaid
sequenceDiagram
    participant Java as "BurpExtender.executePyroCall()"
    participant Pyro as "BridaServicePyro.callexportfunction()"
    participant FridaSync as "script.exports_sync"
    participant JS as "rpc.exports (brida.js)"

    Java->>Pyro: "callexportfunction(methodName, args)"
    Pyro->>Pyro: "build list s from args"
    Pyro->>FridaSync: "getattr(exports_sync, methodName)(*s)"
    FridaSync->>JS: "RPC call over Frida channel"
    JS-->>FridaSync: "return value"
    FridaSync-->>Pyro: "return_value"
    Pyro-->>Java: "return_value"
```

Sources: [res/bridaServicePyro.py:114-124]()

---

## `shutdown`

[res/bridaServicePyro.py:126-129]()

Decorated with `@Pyro4.oneway`, meaning the Java caller does not wait for a response. Internally it calls `self.daemon.shutdown()`, which causes `daemon.requestLoop()` to return and the process to exit.

The `@Pyro4.oneway` decoration is necessary because once the daemon shuts down, there is no channel left to send a response over; a normal call would hang.

---

## State Held by `BridaServicePyro`

The instance accumulates state across multiple RPC calls:

| Instance variable | Set by | Used by |
|---|---|---|
| `self.daemon` | `__init__` | `shutdown` |
| `self.frida_script` | `attach_application`, `spawn_application` | `reload_script` |
| `self.pid` | `attach_application`, `spawn_application` | `resume_application`, `disconnect_application` |
| `self.device` | `attach_application`, `spawn_application` | `resume_application`, `disconnect_application` |
| `self.session` | `attach_application`, `spawn_application` | `reload_script`, `detach_application` |
| `self.script` | `attach_application`, `spawn_application`, `reload_script` | `callexportfunction` |
| `self.application_id` | `spawn_application` | (stored for reference) |

Sources: [res/bridaServicePyro.py:22-129]()

---

