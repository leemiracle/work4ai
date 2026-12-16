<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/friTap · page 7 Python API Reference · fetched 2026-11-16 -->

# Python API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent/windows/sspi.ts](agent/windows/sspi.ts)
- [create_legacy_agent/package.json](create_legacy_agent/package.json)
- [create_standalone_release/__init__.py](create_standalone_release/__init__.py)
- [create_standalone_release/android.py](create_standalone_release/android.py)
- [create_standalone_release/createRelease.py](create_standalone_release/createRelease.py)
- [create_standalone_release/friTap_release_template.py](create_standalone_release/friTap_release_template.py)
- [create_standalone_release/pcap.py](create_standalone_release/pcap.py)
- [docs/advanced/patterns.md](docs/advanced/patterns.md)
- [docs/api/cli.md](docs/api/cli.md)
- [docs/api/python.md](docs/api/python.md)
- [docs/getting-started/concepts.md](docs/getting-started/concepts.md)
- [docs/troubleshooting/common-issues.md](docs/troubleshooting/common-issues.md)
- [friTap/__init__.py](friTap/__init__.py)
- [friTap/_ssl_log.js](friTap/_ssl_log.js)
- [friTap/_ssl_log_legacy.js](friTap/_ssl_log_legacy.js)
- [friTap/about.py](friTap/about.py)
- [friTap/friTap.py](friTap/friTap.py)
- [friTap/ssl_logger.py](friTap/ssl_logger.py)
- [package.json](package.json)

</details>



This document provides complete reference documentation for friTap's Python API, specifically the `SSL_Logger` class. This API enables programmatic SSL/TLS traffic analysis and key extraction, allowing integration of friTap capabilities into larger security analysis workflows, automated testing pipelines, and custom tooling.

For command-line usage, see [CLI Reference](#8). For platform-specific considerations, see [Platform Support](#4).

## Overview

The Python API is exposed through a single primary class:

```python
from friTap import SSL_Logger
```

The `SSL_Logger` class provides programmatic access to all friTap functionality, including:
- Process attachment and spawning
- SSL/TLS library detection and hooking
- Key extraction and traffic decryption
- Multi-process handling
- Pattern-based and offset-based hooking
- Custom Frida script integration

**Sources:** [friTap/__init__.py:5](), [friTap/ssl_logger.py:46]()

## SSL_Logger Class Architecture

### Class Structure

```mermaid
graph TB
    subgraph "SSL_Logger Class"
        Constructor["__init__()<br/>(line 48)"]
        
        subgraph "Configuration"
            Config["Instance Variables<br/>app, pcap_name, keylog,<br/>mobile, patterns, etc."]
            SessionData["session_data<br/>(JSON metadata)"]
        end
        
        subgraph "Core Methods"
            Start["start_fritap_session()<br/>(line 769)"]
            Finish["finish_fritap()"]
            Init["init_fritap()"]
            InstallSig["install_signal_handler()"]
            Inspect["inspect_libraries()"]
        end
        
        subgraph "Callback Methods"
            OnDetach["on_detach()"]
            OnMessage["on_fritap_message()"]
            OnCustom["on_custom_hook_message()"]
            OnChild["on_child_added()"]
            OnSpawn["on_spawn_added()"]
        end
        
        subgraph "Instrumentation"
            Instrument["instrument()"]
            InstrumentSingle["instrument_single()"]
        end
        
        subgraph "Output Processing"
            PCAP["pcap_obj<br/>(PCAP class)"]
            KeylogFile["keylog_file"]
            JSONFile["json_file"]
        end
    end
    
    Constructor --> Config
    Constructor --> Init
    Start --> Instrument
    Instrument --> OnMessage
    OnMessage --> PCAP
    OnMessage --> KeylogFile
    OnMessage --> JSONFile
    OnDetach --> Finish
    
    style Constructor fill:#f9f9f9
    style Start fill:#f9f9f9
    style OnMessage fill:#f9f9f9
```

**Sources:** [friTap/ssl_logger.py:46-154](), [friTap/ssl_logger.py:175-215]()

### Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant SSL_Logger
    participant Frida
    participant Device
    participant Process
    participant Agent
    
    User->>SSL_Logger: __init__(app, pcap_name, ...)
    SSL_Logger->>SSL_Logger: init_fritap()
    SSL_Logger->>SSL_Logger: Setup logging
    SSL_Logger->>SSL_Logger: Initialize PCAP/keylog files
    
    User->>SSL_Logger: start_fritap_session()
    SSL_Logger->>Frida: get_device()
    Frida->>Device: Connect
    
    alt spawn=True
        SSL_Logger->>Device: spawn(app)
        Device->>Process: Create process
        SSL_Logger->>Device: attach(pid)
    else spawn=False
        SSL_Logger->>Device: attach(app)
    end
    
    Device->>Process: Attach
    SSL_Logger->>SSL_Logger: instrument(process)
    SSL_Logger->>Agent: Load _ssl_log.js
    SSL_Logger->>Agent: script.load()
    
    Agent->>SSL_Logger: send("offset_hooking")
    SSL_Logger->>Agent: recv with offsets_data
    Agent->>SSL_Logger: send("pattern_hooking")
    SSL_Logger->>Agent: recv with pattern_data
    
    SSL_Logger->>SSL_Logger: Set running=True
    Agent->>SSL_Logger: on_fritap_message()
```

**Sources:** [friTap/ssl_logger.py:769-912](), [friTap/ssl_logger.py:592-767]()

## Constructor Parameters

### SSL_Logger.__init__()

```python
def __init__(self, app, pcap_name=None, verbose=False, spawn=False, 
             keylog=False, enable_spawn_gating=False, spawn_gating_all=False, 
             enable_child_gating=False, mobile=False, live=False, 
             environment_file=None, debug_mode=False, full_capture=False, 
             socket_trace=False, host=False, offsets=None, debug_output=False, 
             experimental=False, anti_root=False, payload_modification=False,
             enable_default_fd=False, patterns=None, custom_hook_script=None, 
             json_output=None, install_lsass_hook=True, timeout=None)
```

### Required Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `app` | `str` | Target application identifier: process name, PID, or package name (mobile) |

### Output Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pcap_name` | `str` | `None` | Path to PCAP file for decrypted traffic output |
| `keylog` | `str` or `bool` | `False` | Path to NSS Key Log format file for TLS keys |
| `json_output` | `str` | `None` | Path to JSON file for session metadata |
| `live` | `bool` | `False` | Create named pipe `/tmp/sharkfin` for Wireshark live analysis |

### Process Control Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `spawn` | `bool` | `False` | Spawn new process instead of attaching to existing |
| `mobile` | `bool` or `str` | `False` | Enable mobile mode; `True` for default device or device ID string |
| `host` | `str` or `bool` | `False` | Remote Frida server address (e.g., `"192.168.1.100:27042"`) |
| `environment_file` | `str` | `None` | JSON file with environment variables for spawned processes |

### Multi-Process Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `enable_spawn_gating` | `bool` | `False` | Intercept child processes matching target app name |
| `spawn_gating_all` | `bool` | `False` | Intercept ALL newly spawned processes (use with caution) |
| `enable_child_gating` | `bool` | `False` | Intercept child processes via fork/clone |

### Hooking Strategy Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `patterns` | `str` | `None` | JSON file path for pattern-based hooking (stripped libraries) |
| `offsets` | `str` | `None` | JSON file path for offset-based hooking (known memory layouts) |
| `custom_hook_script` | `str` | `None` | Path to custom Frida script loaded before friTap hooks |

### Advanced Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `verbose` | `bool` | `False` | Enable verbose output to console |
| `debug_mode` | `bool` | `False` | Enable Chrome Inspector debugging on port 1337 |
| `debug_output` | `bool` | `False` | Enable debug logging without Chrome Inspector |
| `full_capture` | `bool` | `False` | Capture full network packets (requires tcpdump on mobile) |
| `socket_trace` | `bool` or `str` | `False` | Enable socket tracing; if `str`, write to file |
| `experimental` | `bool` | `False` | Enable experimental features (e.g., Wine support, ncrypt hooks) |
| `anti_root` | `bool` | `False` | Enable anti-root detection bypass (Android only) |
| `payload_modification` | `bool` | `False` | Enable capabilities to modify decrypted payloads |
| `enable_default_fd` | `bool` | `False` | Use default socket info (127.0.0.1:1234→2345) when FD lookup fails |
| `install_lsass_hook` | `bool` | `True` | Hook LSASS process for Schannel key extraction (Windows) |
| `timeout` | `int` | `None` | Timeout in seconds for process suspension |

**Sources:** [friTap/ssl_logger.py:48-154]()

## Core Methods

### start_fritap_session()

Starts the friTap analysis session by connecting to the device, attaching to or spawning the target process, and loading the Frida agent.

```python
def start_fritap_session(self) -> tuple[frida.core.Process, frida.core.Script]
```

**Returns:** Tuple of `(process, script)` - The Frida process object and loaded script object.

**Behavior:**
1. Connects to device (local, USB, or remote)
2. Enables spawn/child gating if configured
3. Spawns or attaches to target process
4. Loads and instruments process with Frida agent
5. Sets up message handlers
6. Returns process and script objects

**Example:**
```python
logger = SSL_Logger(app="firefox", keylog="keys.log")
logger.install_signal_handler()
process, script = logger.start_fritap_session()

# Keep running
while logger.running:
    time.sleep(1)
```

**Sources:** [friTap/ssl_logger.py:769-912]()

---

### install_signal_handler()

Installs signal handlers for graceful shutdown on SIGINT (Ctrl+C) and SIGTERM.

```python
def install_signal_handler(self) -> None
```

**Behavior:**
- Registers handler for `SIGINT` and `SIGTERM`
- On signal: calls `finish_fritap()`, performs cleanup, exits

**Example:**
```python
logger = SSL_Logger(app="firefox", keylog="keys.log")
logger.install_signal_handler()  # Handle Ctrl+C gracefully
logger.start_fritap_session()
```

**Sources:** [friTap/ssl_logger.py:913-926]()

---

### finish_fritap()

Performs cleanup and finalizes output files.

```python
def finish_fritap(self) -> None
```

**Behavior:**
1. Sets `running = False`
2. Closes keylog file if open
3. Finalizes PCAP file
4. Writes JSON session data if configured
5. Performs platform-specific cleanup

**Called by:** Signal handlers, detach callbacks

**Sources:** [friTap/ssl_logger.py:927-954]()

---

### inspect_libraries()

Lists loaded libraries in the target process for debugging hooking issues.

```python
def inspect_libraries(self) -> str
```

**Returns:** Formatted string with library information including names, base addresses, and SSL-related exports.

**Example:**
```python
logger = SSL_Logger(app="firefox")
process, script = logger.start_fritap_session()
libs = logger.inspect_libraries()
print(libs)
# Output:
# Loaded modules:
# libssl.so.3 (0x7f1234567000)
#   - SSL_read
#   - SSL_write
#   - SSL_CTX_new
```

**Sources:** [friTap/ssl_logger.py:955-973]()

## Callback Methods

### on_fritap_message()

Main message handler for Frida agent messages containing intercepted SSL/TLS data and keys.

```python
def on_fritap_message(self, job, message: dict, data: bytes) -> None
```

**Parameters:**
- `job`: Job object (for AndroidFridaManager integration)
- `message`: Dictionary containing message metadata
- `data`: Binary data (decrypted traffic or key material)

**Message Types:**

| contentType | Description | Data Format |
|-------------|-------------|-------------|
| `"console"` | Informational messages | N/A |
| `"console_dev"` | Debug messages | N/A |
| `"datalog"` | Decrypted SSL/TLS traffic | Binary payload |
| `"keylog"` | TLS key material | NSS Key Log format string |

**Datalog Message Structure:**
```python
{
    "contentType": "datalog",
    "ssl_session_id": int,
    "function": str,  # "SSL_read" or "SSL_write"
    "src_addr": int or str,
    "src_port": int,
    "dst_addr": int or str,
    "dst_port": int,
    "ss_family": "AF_INET" or "AF_INET6"
}
```

**Keylog Message Structure:**
```python
{
    "contentType": "keylog",
    "keylog": str  # e.g., "CLIENT_RANDOM abc123... def456..."
}
```

**Sources:** [friTap/ssl_logger.py:381-560]()

---

### on_detach()

Callback invoked when Frida detaches from target process.

```python
def on_detach(self, reason: str) -> None
```

**Parameters:**
- `reason`: Detachment reason string (e.g., `"process-terminated"`, `"connection-terminated"`)

**Behavior:**
- Logs detachment reason
- Calls `finish_fritap()`
- Performs cleanup

**Sources:** [friTap/ssl_logger.py:217-226]()

---

### on_child_added()

Callback for child processes when `enable_child_gating=True`.

```python
def on_child_added(self, child: frida.core.Child) -> None
```

**Sources:** [friTap/ssl_logger.py:582-585]()

---

### on_spawn_added()

Callback for spawned processes when `enable_spawn_gating=True` or `spawn_gating_all=True`.

```python
def on_spawn_added(self, spawn: frida.core.Spawn) -> None
```

**Sources:** [friTap/ssl_logger.py:587-590]()

---

### on_custom_hook_message()

Message handler for custom Frida scripts loaded via `custom_hook_script` parameter.

```python
def on_custom_hook_message(self, message: dict, data: bytes) -> None
```

**Sources:** [friTap/ssl_logger.py:564-579]()

## Instance Properties

### State Properties

| Property | Type | Description |
|----------|------|-------------|
| `running` | `bool` | Whether friTap session is currently active |
| `startup` | `bool` | Whether in startup phase (for handshake with agent) |
| `device` | `frida.core.Device` | Frida device object |
| `process` | `frida.core.Process` | Attached/spawned process object |
| `script` | `frida.core.Script` | Loaded Frida script object |

### Output Objects

| Property | Type | Description |
|----------|------|-------------|
| `pcap_obj` | `PCAP` or `None` | PCAP writer instance |
| `keylog_file` | `TextIO` or `None` | Opened keylog file handle |
| `json_file` | `TextIO` or `None` | Opened JSON output file handle |

### Data Structures

| Property | Type | Description |
|----------|------|-------------|
| `keydump_Set` | `set` | De-duplication set for key log entries |
| `traced_Socket_Set` | `set` | Set of traced sockets for display filters |
| `traced_scapy_socket_Set` | `set` | Set of traced sockets for BPF filters |
| `session_data` | `dict` | JSON session metadata structure |

**Sources:** [friTap/ssl_logger.py:94-153]()

## Message Flow Architecture

```mermaid
graph TB
    subgraph "Target Process"
        App["Application Code"]
        SSL["SSL/TLS Library"]
        Agent["Frida Agent<br/>_ssl_log.js"]
    end
    
    subgraph "Hooks"
        ReadHook["SSL_read Hook"]
        WriteHook["SSL_write Hook"]
        KeyHook["Key Callback Hook"]
    end
    
    subgraph "Python Host - SSL_Logger"
        OnMessage["on_fritap_message()"]
        
        subgraph "Message Router"
            ConsoleHandler["Console Messages"]
            DatalogHandler["Datalog Messages"]
            KeylogHandler["Keylog Messages"]
        end
        
        subgraph "Output Writers"
            PCAPWriter["PCAP.log_plaintext_payload()"]
            KeylogWriter["keylog_file.write()"]
            JSONWriter["session_data.append()"]
        end
    end
    
    App --> SSL
    SSL --> ReadHook
    SSL --> WriteHook
    SSL --> KeyHook
    
    ReadHook --> Agent
    WriteHook --> Agent
    KeyHook --> Agent
    
    Agent -->|"send(message, data)"| OnMessage
    
    OnMessage --> ConsoleHandler
    OnMessage --> DatalogHandler
    OnMessage --> KeylogHandler
    
    DatalogHandler --> PCAPWriter
    KeylogHandler --> KeylogWriter
    DatalogHandler --> JSONWriter
    KeylogHandler --> JSONWriter
    
    style OnMessage fill:#f9f9f9
    style Agent fill:#f9f9f9
```

**Sources:** [friTap/ssl_logger.py:381-560]()

## Usage Examples

### Basic Key Extraction

```python
from friTap import SSL_Logger
import time

logger = SSL_Logger(
    app="firefox",
    keylog="firefox_keys.log",
    verbose=True
)

logger.install_signal_handler()
logger.start_fritap_session()

# Run until interrupted
while logger.running:
    time.sleep(1)
```

### Mobile Application Analysis

```python
from friTap import SSL_Logger

def analyze_android_app(package: str, output_dir: str):
    logger = SSL_Logger(
        app=package,
        pcap_name=f"{output_dir}/{package}.pcap",
        keylog=f"{output_dir}/{package}_keys.log",
        json_output=f"{output_dir}/{package}_session.json",
        mobile=True,
        spawn=True,
        enable_spawn_gating=True,
        anti_root=True,
        verbose=True
    )
    
    logger.install_signal_handler()
    process, script = logger.start_fritap_session()
    
    print(f"Analyzing {package} (PID: {process.pid})")
    
    while logger.running:
        time.sleep(1)
    
    return logger.session_data

# Usage
result = analyze_android_app("com.example.app", "/tmp/analysis")
print(f"Captured {result['statistics']['total_bytes_captured']} bytes")
```

**Sources:** [friTap/ssl_logger.py:46-154](), [docs/api/python.md:105-145]()

### Pattern-Based Hooking

```python
from friTap import SSL_Logger

logger = SSL_Logger(
    app="libflutter.so",
    keylog="flutter_keys.log",
    patterns="flutter_patterns.json",  # Generated by BoringSecretHunter
    mobile=True,
    spawn=True,
    debug_output=True  # See pattern matching
)

logger.install_signal_handler()
logger.start_fritap_session()

while logger.running:
    time.sleep(1)
```

### Custom Message Handler

```python
from friTap import SSL_Logger

class CustomSSLLogger(SSL_Logger):
    def on_fritap_message(self, job, message, data):
        # Call parent handler
        super().on_fritap_message(job, message, data)
        
        # Custom processing
        if message.get("type") == "send":
            payload = message.get("payload", {})
            if payload.get("contentType") == "datalog":
                # Custom traffic analysis
                self.analyze_traffic(payload, data)
    
    def analyze_traffic(self, metadata, data):
        print(f"Analyzing {len(data)} bytes from {metadata['function']}")
        # Custom logic here

logger = CustomSSLLogger(
    app="firefox",
    verbose=True
)

logger.install_signal_handler()
logger.start_fritap_session()
```

**Sources:** [friTap/ssl_logger.py:381-560]()

### Library Inspection

```python
from friTap import SSL_Logger

logger = SSL_Logger(app="firefox")
process, script = logger.start_fritap_session()

# List loaded libraries
library_info = logger.inspect_libraries()
print(library_info)

# Process will be detached, use for inspection only
```

**Sources:** [friTap/ssl_logger.py:955-973]()

### Remote Device Analysis

```python
from friTap import SSL_Logger

logger = SSL_Logger(
    app="com.example.app",
    host="192.168.1.100:27042",  # Remote frida-server
    keylog="remote_keys.log",
    mobile=True,
    verbose=True
)

logger.install_signal_handler()
logger.start_fritap_session()
```

## Integration Patterns

### Automated Testing Pipeline

```mermaid
graph LR
    subgraph "CI/CD Pipeline"
        TestRunner["Test Runner"]
        FriTapWrapper["friTap Wrapper"]
        Analysis["Traffic Analysis"]
        Reporter["Report Generator"]
    end
    
    subgraph "friTap"
        SSL_Logger
        PCAP["PCAP Output"]
        Keylog["Key Log"]
        JSON["JSON Metadata"]
    end
    
    TestRunner --> FriTapWrapper
    FriTapWrapper --> SSL_Logger
    SSL_Logger --> PCAP
    SSL_Logger --> Keylog
    SSL_Logger --> JSON
    
    PCAP --> Analysis
    Keylog --> Analysis
    JSON --> Analysis
    
    Analysis --> Reporter
    Reporter --> TestRunner
```

**Example:**
```python
import subprocess
import json
from friTap import SSL_Logger

def test_app_tls_behavior(app_command: str) -> dict:
    """Test framework integration"""
    
    # Start application in background
    app_process = subprocess.Popen(app_command, shell=True)
    
    # Analyze with friTap
    logger = SSL_Logger(
        app=app_process.pid,
        keylog="/tmp/test_keys.log",
        json_output="/tmp/test_session.json",
        verbose=False,
        timeout=30  # 30 second timeout
    )
    
    logger.install_signal_handler()
    logger.start_fritap_session()
    
    # Wait for timeout
    while logger.running:
        time.sleep(1)
    
    # Parse results
    with open("/tmp/test_session.json") as f:
        results = json.load(f)
    
    # Cleanup
    app_process.terminate()
    
    return {
        "tls_sessions": results["statistics"]["total_sessions"],
        "bytes_captured": results["statistics"]["total_bytes_captured"],
        "libraries_used": results["statistics"]["libraries_detected"]
    }
```

**Sources:** [friTap/ssl_logger.py:119-141]()

### Malware Analysis Framework

```python
from friTap import SSL_Logger
import hashlib
import os

class MalwareAnalyzer:
    def __init__(self, sample_path: str, analysis_dir: str):
        self.sample_path = sample_path
        self.analysis_dir = analysis_dir
        self.sample_hash = self._hash_sample()
        
    def _hash_sample(self) -> str:
        with open(self.sample_path, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    
    def analyze_tls_behavior(self) -> dict:
        """Capture TLS behavior of malware sample"""
        
        output_prefix = f"{self.analysis_dir}/{self.sample_hash}"
        
        logger = SSL_Logger(
            app=self.sample_path,
            pcap_name=f"{output_prefix}.pcap",
            keylog=f"{output_prefix}_keys.log",
            json_output=f"{output_prefix}_session.json",
            spawn=True,
            enable_spawn_gating=True,  # Catch C2 subprocesses
            enable_child_gating=True,
            full_capture=True,  # Full network capture
            socket_trace=f"{output_prefix}_sockets.txt",
            timeout=300  # 5 minute analysis
        )
        
        logger.install_signal_handler()
        logger.start_fritap_session()
        
        while logger.running:
            time.sleep(1)
        
        return logger.session_data
```

### Multi-Target Analysis

```python
from friTap import SSL_Logger
import threading

class MultiTargetAnalyzer:
    def __init__(self):
        self.loggers = []
        
    def analyze_target(self, target: str, output_prefix: str):
        """Analyze single target in thread"""
        logger = SSL_Logger(
            app=target,
            keylog=f"{output_prefix}_keys.log",
            pcap_name=f"{output_prefix}.pcap",
            verbose=False
        )
        
        logger.install_signal_handler()
        logger.start_fritap_session()
        
        while logger.running:
            time.sleep(1)
    
    def analyze_multiple(self, targets: list[str]):
        """Analyze multiple targets concurrently"""
        threads = []
        
        for i, target in enumerate(targets):
            t = threading.Thread(
                target=self.analyze_target,
                args=(target, f"/tmp/target_{i}")
            )
            t.start()
            threads.append(t)
        
        # Wait for all analyses to complete
        for t in threads:
            t.join()

# Usage
analyzer = MultiTargetAnalyzer()
analyzer.analyze_multiple(["firefox", "chrome", "curl"])
```

## Error Handling

The `SSL_Logger` class may raise various exceptions:

| Exception | Cause | Handling |
|-----------|-------|----------|
| `frida.ProcessNotFoundError` | Target process not found | Verify process name/PID |
| `frida.ServerNotRunningError` | frida-server not running (mobile) | Start frida-server on device |
| `frida.TransportError` | Connection issues | Check device connection |
| `frida.PermissionDeniedError` | Insufficient privileges | Run with sudo/root |
| `IOError` / `BrokenPipeError` | Live pipe closed | Handle in `on_fritap_message()` |
| `FileNotFoundError` | Output directory doesn't exist | Create directory before instantiation |

**Example:**
```python
from friTap import SSL_Logger
import frida

try:
    logger = SSL_Logger(
        app="com.example.app",
        mobile=True,
        keylog="keys.log"
    )
    logger.install_signal_handler()
    logger.start_fritap_session()
    
except frida.ServerNotRunningError:
    print("Error: frida-server not running on device")
    print("Start it with: adb shell su -c '/data/local/tmp/frida-server &'")
    
except frida.ProcessNotFoundError as e:
    print(f"Error: Process not found: {e}")
    print("Available processes:")
    import subprocess
    subprocess.run(["frida-ps", "-U"])
    
except frida.PermissionDeniedError:
    print("Error: Permission denied. Run with sudo or check device root access")
    
except Exception as e:
    print(f"Unexpected error: {e}")
```

**Sources:** [friTap/friTap.py:385-444]()

## Logging Configuration

The `SSL_Logger` class uses Python's `logging` module with custom formatters. Log levels are configured during initialization:

```python
# Debug mode: Sets logging level to DEBUG
logger = SSL_Logger(app="firefox", debug_mode=True)  # or debug_output=True

# Default: Sets logging level to INFO
logger = SSL_Logger(app="firefox")
```

### Custom Logging Setup

```python
import logging
from friTap import SSL_Logger

# Configure before creating SSL_Logger
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = SSL_Logger(app="firefox", keylog="keys.log")
```

**Sources:** [friTap/ssl_logger.py:158-173](), [friTap/fritap_utility.py:30-80]()

## Session Metadata (JSON Output)

When `json_output` parameter is provided, `SSL_Logger` writes comprehensive session metadata:

### Structure

```python
session_data = {
    "friTap_version": str,
    "session_info": {
        "start_time": str,  # ISO format
        "target_app": str,
        "mobile": bool,
        "spawn": bool,
        "verbose": bool,
        "live": bool,
        "debug": bool
    },
    "ssl_sessions": list,
    "connections": [
        {
            "timestamp": str,
            "function": str,  # "SSL_read" or "SSL_write"
            "ssl_session_id": int,
            "src_addr": str,
            "src_port": int,
            "dst_addr": str,
            "dst_port": int,
            "ss_family": str,
            "data_length": int
        }
    ],
    "key_extractions": [
        {
            "timestamp": str,
            "type": "key_extraction",
            "key_data": str  # NSS Key Log format
        }
    ],
    "errors": [
        {
            "timestamp": str,
            "type": str,
            "description": str,
            "stack": str
        }
    ],
    "statistics": {
        "total_sessions": int,
        "total_connections": int,
        "total_bytes_captured": int,
        "libraries_detected": list[str]
    }
}
```

**Access:**
```python
logger = SSL_Logger(app="firefox", json_output="session.json")
logger.start_fritap_session()

# Access during runtime
print(logger.session_data["statistics"])

# Written to file on finish_fritap()
```

**Sources:** [friTap/ssl_logger.py:119-153](), [friTap/ssl_logger.py:451-518]()

## Thread Safety

The `SSL_Logger` class is **not thread-safe** for concurrent access to the same instance. For multi-target analysis:

1. **Create separate instances per thread**
2. **Use separate output files per instance**
3. **Do not share `SSL_Logger` instances across threads**

See the Multi-Target Analysis example above for proper concurrent usage.

**Sources:** Analysis of class structure [friTap/ssl_logger.py:46-153]()

---

