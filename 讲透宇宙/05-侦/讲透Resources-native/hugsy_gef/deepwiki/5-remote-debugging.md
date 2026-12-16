<!-- source: DeepWiki mcp.deepwiki.com · repo hugsy/gef · page 5 Remote Debugging · fetched 2026-11-16 -->

# Remote Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/config.md](docs/config.md)
- [docs/index.md](docs/index.md)
- [gef.py](gef.py)
- [tests/api/misc.py](tests/api/misc.py)
- [tests/commands/gef_remote.py](tests/commands/gef_remote.py)
- [tests/utils.py](tests/utils.py)

</details>



## Purpose and Scope

This document explains GEF's remote debugging capabilities, which enable debugging processes running on remote systems or in emulated environments. GEF supports two primary remote debugging modes: `gdbserver` for native remote debugging and `qemu-user` for emulating different architectures. The `gef-remote` command provides a unified interface for establishing and managing remote debugging sessions.

For information about the testing infrastructure that uses these remote debugging capabilities, see [Testing Infrastructure](#7).

---

## Overview

GEF extends GDB's native remote debugging capabilities by automatically handling common setup tasks, managing remote session state, and adapting file path resolution for cross-system debugging. Remote debugging is essential when:

- Debugging embedded systems or IoT devices
- Analyzing binaries compiled for different architectures
- Debugging processes in isolated environments (containers, VMs)
- Working with Android/mobile applications

GEF tracks remote debugging state through the `gef.session.remote` object, which maintains connection details, local file paths, process IDs, and the debugging mode.

**Sources:** [gef.py:375-386](), [docs/index.md:61-73]()

---

## Remote Debugging Architecture

```mermaid
graph TB
    subgraph "Local System"
        GDB["GDB with GEF"]
        GEF_CMD["gef-remote command"]
        LOCAL_FILES["Local Binary Copy<br/>/tmp/gef/*"]
    end
    
    subgraph "Remote Session State"
        REMOTE_OBJ["gef.session.remote<br/>RemoteSession object"]
        MODE["mode: GDBSERVER | QEMU"]
        TARGET["target: host:port"]
        LOCAL_PATH["local: /tmp/gef/..."]
        PID["pid: process ID"]
    end
    
    subgraph "Remote Target Options"
        GDBSERVER["gdbserver<br/>Native Remote Debugging"]
        QEMU_USER["qemu-user<br/>Architecture Emulation"]
    end
    
    subgraph "Remote System / Emulator"
        REMOTE_PROC["Target Process"]
        REMOTE_FILES["Binary Files"]
    end
    
    GEF_CMD -->|"establishes connection"| REMOTE_OBJ
    REMOTE_OBJ -->|"connects via"| GDBSERVER
    REMOTE_OBJ -->|"connects via"| QEMU_USER
    GDBSERVER -->|"debugs"| REMOTE_PROC
    QEMU_USER -->|"emulates & debugs"| REMOTE_PROC
    REMOTE_OBJ -->|"downloads"| REMOTE_FILES
    REMOTE_FILES -->|"stored as"| LOCAL_FILES
    GDB -->|"reads symbols from"| LOCAL_FILES
```

**Sources:** [tests/commands/gef_remote.py:26-59](), [gef.py:710-750]()

---

## RemoteSession Object

The `RemoteSession` object tracks all state related to a remote debugging session. When a remote connection is established, GEF creates this object and stores it in `gef.session.remote`.

### RemoteSession Structure

| Attribute | Type | Description |
|-----------|------|-------------|
| `target` | `str` | Remote endpoint in format `host:port` |
| `local` | `pathlib.Path` | Local directory containing downloaded files |
| `pid` | `int` | Process ID of the remote target |
| `mode` | `str` | Debugging mode: `"GDBSERVER"` or `"QEMU"` |
| `root` | `pathlib.Path` | Root directory for path resolution |

### Session Detection

GEF provides helper functions to detect and respond to remote debugging sessions:

- `is_remote_debug()` - Returns `True` if a remote session is active
- `@only_if_gdb_target_local` - Decorator that prevents command execution in remote sessions

**Sources:** [tests/commands/gef_remote.py:37-40](), [gef.py:375-386]()

---

## The gef-remote Command

### Command Syntax

```text
gef-remote [OPTIONS] HOST PORT
```

### Options

| Option | Description |
|--------|-------------|
| `--qemu-user` | Enable QEMU user-mode emulation |
| `--qemu-binary PATH` | Specify the binary to debug (required with `--qemu-user`) |

### gdbserver Mode

For native remote debugging using `gdbserver`:

```text
# On remote system: start gdbserver
remote$ gdbserver 0.0.0.0:1234 /path/to/binary

# On local system: connect with GEF
local$ gdb -q
gef➤ gef-remote REMOTE_IP 1234
```

This mode establishes a `RemoteSession` with `mode="GDBSERVER"`. The command automatically downloads the remote binary to a local temporary directory and configures symbol resolution.

### QEMU User Mode

For cross-architecture debugging using QEMU user-mode emulation:

```text
# Start qemu-user with GDB stub
local$ qemu-x86_64 -g 1234 /path/to/binary &

# Connect with GEF
local$ gdb -q
gef➤ gef-remote --qemu-user --qemu-binary /path/to/binary localhost 1234
```

This mode establishes a `RemoteSession` with `mode="QEMU"`. The `--qemu-binary` option is required because QEMU does not provide file path information through the remote protocol.

**Sources:** [tests/commands/gef_remote.py:26-59](), [docs/index.md:61-73]()

---

## Remote vs Local Debugging Comparison

```mermaid
flowchart TB
    START["GDB Session Start"]
    CHECK_REMOTE{"is_remote_debug()"}
    
    subgraph "Local Debugging Path"
        LOCAL_FILE["Binary path from GDB<br/>gdb.current_progspace().filename"]
        LOCAL_RESOLVE["Direct file access"]
        LOCAL_MAPS["Read /proc/PID/maps"]
        LOCAL_SYMBOLS["Load symbols directly"]
    end
    
    subgraph "Remote Debugging Path"
        REMOTE_SESSION["RemoteSession object<br/>gef.session.remote"]
        DOWNLOAD["Download binary to<br/>gef.session.remote.local"]
        SEARCH_PATH["Search in remote.root<br/>Handle symlinks & versions"]
        REMOTE_SYMBOLS["Load symbols from<br/>downloaded copy"]
    end
    
    START --> CHECK_REMOTE
    CHECK_REMOTE -->|"False"| LOCAL_FILE
    CHECK_REMOTE -->|"True"| REMOTE_SESSION
    
    LOCAL_FILE --> LOCAL_RESOLVE
    LOCAL_RESOLVE --> LOCAL_MAPS
    LOCAL_MAPS --> LOCAL_SYMBOLS
    
    REMOTE_SESSION --> DOWNLOAD
    DOWNLOAD --> SEARCH_PATH
    SEARCH_PATH --> REMOTE_SYMBOLS
```

### Key Differences

| Aspect | Local Debugging | Remote Debugging |
|--------|----------------|------------------|
| File paths | Direct access to filesystem | Paths reference remote system |
| Binary location | Original location | Downloaded to `/tmp/gef/` |
| `/proc` access | Direct read | Not available |
| Symbol loading | From original files | From downloaded copies |
| Path resolution | Standard | Requires `Section.realpath` logic |

**Sources:** [gef.py:710-750](), [gef.py:375-386]()

---

## Path Resolution in Remote Sessions

One of the most complex aspects of remote debugging is resolving file paths that reference the remote filesystem. GEF implements sophisticated path resolution in the `Section.realpath` property.

### Path Resolution Algorithm

```mermaid
flowchart TD
    START["Section.realpath"]
    CHECK{"gef.session.remote<br/>is None?"}
    
    CHECK -->|"Yes<br/>(Local)"| RETURN_PATH["return self.path"]
    CHECK -->|"No<br/>(Remote)"| SEARCH["_search_for_realpath()"]
    
    SEARCH --> TRY1["Try: remote.root / path"]
    TRY1 --> EXISTS1{"File exists?"}
    EXISTS1 -->|"Yes"| RETURN1["return candidate"]
    EXISTS1 -->|"No"| TRY2["Try: Strip version suffixes<br/>e.g., libc.so.6 -> libc.so"]
    
    TRY2 --> EXISTS2{"File exists?"}
    EXISTS2 -->|"Yes"| RETURN2["return candidate"]
    EXISTS2 -->|"No"| TRY3["Try: Remove /usr prefix<br/>e.g., /usr/lib -> /lib"]
    
    TRY3 --> EXISTS3{"File exists?"}
    EXISTS3 -->|"Yes"| RETURN3["return candidate"]
    EXISTS3 -->|"No"| TRY4["Try: Remove /usr and<br/>strip versions"]
    
    TRY4 --> EXISTS4{"File exists?"}
    EXISTS4 -->|"Yes"| RETURN4["return candidate"]
    EXISTS4 -->|"No"| ERROR["raise FileNotFoundError"]
```

### Version Suffix Handling

The `_search_for_realpath_without_versions()` method handles shared libraries that include version suffixes:

- Matches pattern: `^(.*)\\.(\d*)$`
- Iteratively strips numeric suffixes
- Example: `libc.so.6` → `libc.so.6` → `libc.so`

This is necessary because GDB may report versioned library paths from the remote system, but the local copies may not include version suffixes.

### Symlink Resolution

Common scenarios handled:

1. **`/lib` vs `/usr/lib` symlinks**: Many systems symlink `/lib` to `/usr/lib`. GEF tries both paths.
2. **Multi-architecture paths**: Handles paths like `/lib/x86_64-linux-gnu/`
3. **Build-id based paths**: Resolves `.build-id/` directory structures

**Sources:** [gef.py:695-750]()

---

## Testing Infrastructure Integration

GEF's testing infrastructure extensively uses remote debugging capabilities to validate functionality across different scenarios.

### Test Utilities

The `tests/utils.py` module provides helper functions for managing remote debugging sessions in tests:

#### gdbserver Session Management

```python
# Context manager for gdbserver lifecycle
with gdbserver_session(port=1234, exe=binary):
    # gdbserver is running
    gdb.execute(f"gef-remote localhost 1234")
    # Run tests
# gdbserver is automatically stopped
```

**Implementation:**
- `start_gdbserver(exe, host, port)` - Launches `gdbserver` subprocess
- `stop_gdbserver(gdbserver)` - Terminates and waits for cleanup
- `gdbserver_session()` - Context manager combining both

#### QEMU User Session Management

```python
# Context manager for qemu-user lifecycle
with qemuuser_session(port=1234, exe=binary):
    # qemu-user is running with GDB stub
    cmd = f"gef-remote --qemu-user --qemu-binary {binary} localhost 1234"
    gdb.execute(cmd)
    # Run tests
# qemu-user is automatically stopped
```

**Implementation:**
- `start_qemuuser(exe, port)` - Launches `qemu-*` with `-g` flag
- `stop_qemuuser(process)` - Terminates emulator
- `qemuuser_session()` - Context manager combining both

**Sources:** [tests/utils.py:98-169](), [tests/commands/gef_remote.py:1-76]()

---

## Session State Verification

The `RemoteSession` object can be inspected to verify connection state:

```python
# Check if remote session is active
if gef.session.remote:
    print(f"Connected to: {gef.session.remote.target}")
    print(f"Local files: {gef.session.remote.local}")
    print(f"Mode: {gef.session.remote.mode}")
    print(f"PID: {gef.session.remote.pid}")
```

### String Representation

The `RemoteSession.__str__()` method provides a comprehensive summary:

```text
RemoteSession(target='192.168.1.100:1234', local='/tmp/gef/gef-1234', pid=5678, mode=GDBSERVER)
```

**Sources:** [tests/commands/gef_remote.py:37-40](), [tests/commands/gef_remote.py:57-59]()

---

## Standard target remote Command

GEF also supports GDB's standard `target remote` command. When this command is used instead of `gef-remote`, GEF automatically creates a `RemoteSession` object with limited information:

```text
gef➤ target remote 192.168.1.100:1234
```

This creates a `RemoteSession` with:
- `target`: Set to `:0` (placeholder)
- `pid`: Detected from connection
- `mode`: Set to `GDBSERVER`
- `local`: Generated temporary directory

**Note:** Using `target remote` provides less functionality than `gef-remote` because it cannot automatically download the binary or configure paths. The `gef-remote` command is recommended for full feature support.

**Sources:** [tests/commands/gef_remote.py:61-75]()

---

## Command Restrictions in Remote Mode

Some GEF commands require local system access and are automatically disabled during remote debugging. These commands use the `@only_if_gdb_target_local` decorator:

```python
@only_if_gdb_target_local
def do_invoke(self, argv):
    # This command only works for local debugging
    ...
```

When executed in a remote session, these commands display:

```text
[!] This command cannot work for remote sessions.
```

Commands that typically require local access include those that:
- Read from `/proc/<pid>/` directly
- Execute system commands on the target
- Modify files on the target filesystem
- Require specific kernel features

**Sources:** [gef.py:375-386]()

---

## Configuration Constants

### Default Settings

| Constant | Value | Purpose |
|----------|-------|---------|
| `GDBSERVER_DEFAULT_HOST` | `"localhost"` | Default hostname for connections |
| `GDBSERVER_DEFAULT_PORT` | `1234` | Default port for remote debugging |
| `GDBSERVER_BINARY` | `which("gdbserver")` | Path to gdbserver executable |
| `QEMU_USER_X64_BINARY` | `which("qemu-x86_64")` | Path to QEMU user emulator |

These constants are defined in the test utilities but reflect common conventions used throughout GEF's remote debugging implementation.

**Sources:** [tests/utils.py:42-48]()

---

## Troubleshooting Remote Sessions

### Common Issues

1. **Binary not found**: Ensure the remote binary path is accessible from the local system
2. **Symbol loading failures**: Verify the downloaded binary matches the remote version
3. **Path resolution errors**: Check that `gef.session.remote.root` points to the correct directory
4. **Connection timeouts**: Increase wait time after starting gdbserver/qemu-user

### Debug Mode

Enable GEF debug mode to see detailed remote session information:

```text
gef➤ gef config gef.debug True
```

This provides verbose output about path resolution attempts, file downloads, and session state changes.

**Sources:** [tests/api/misc.py:51-60]()

---

