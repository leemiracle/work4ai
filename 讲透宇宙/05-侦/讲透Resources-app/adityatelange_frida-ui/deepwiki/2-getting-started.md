<!-- source: DeepWiki mcp.deepwiki.com · repo adityatelange/frida-ui · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [frida_ui/server.py](frida_ui/server.py)
- [setup.py](setup.py)

</details>



This page guides you through installing frida-ui, launching the web server, and connecting to target devices. It covers installation methods, version compatibility requirements, command-line options, and device setup procedures for both USB and network connections.

For information about the overall system architecture and how components interact, see [Overview](#1). For detailed workflow examples after initial setup, see [Core Workflows](#5).

---

## Prerequisites

Before installing frida-ui, ensure your environment meets the following requirements:

| Requirement | Details |
|------------|---------|
| Python Version | Python 3.7 or higher |
| Package Manager | One of: `uv` (recommended), `pipx`, or `pip` |
| Target Device | Android or iOS device with `frida-server` binary (installation covered below) |
| Network/USB Access | Either USB with ADB or network connectivity to target device |

**Sources:** [README.md:69-72](), [setup.py:42]()

---

## Installation Methods

### Package Installation

Frida-ui is distributed via PyPI and can be installed using modern Python package managers. The recommended approach uses `uv` for isolated tool installation:

```bash
# Recommended: Install using uv
uv tool install frida-ui

# Alternative: Install using pipx (isolated environment)
pipx install frida-ui

# Alternative: Install using pip (global or virtualenv)
pip install frida-ui
```

After installation, the `frida-ui` command becomes available as a console script entry point defined in [setup.py:32-36]().

**Diagram: Installation Flow**

```mermaid
graph TB
    PyPI["PyPI Repository<br/>frida-ui package"]
    
    subgraph "Installation Tools"
        UV["uv tool install<br/>(recommended)"]
        PIPX["pipx install<br/>(isolated)"]
        PIP["pip install<br/>(global/venv)"]
    end
    
    subgraph "Installed Package"
        PkgDir["frida_ui/<br/>Python package"]
        Entry["Console Script<br/>'frida-ui' → server:main"]
        Deps["Dependencies<br/>fastapi, uvicorn<br/>frida, pydantic"]
        Static["static/ directory<br/>HTML, CSS, JS"]
    end
    
    PyPI --> UV
    PyPI --> PIPX
    PyPI --> PIP
    
    UV --> PkgDir
    PIPX --> PkgDir
    PIP --> PkgDir
    
    PkgDir --> Entry
    PkgDir --> Deps
    PkgDir --> Static
    
    User["User"] -->|"$ frida-ui"| Entry
    Entry -->|"executes"| Main["server.py:main()"]
```

**Sources:** [README.md:74-87](), [setup.py:26-36]()

---

### Version Compatibility

The Frida Python library version installed with frida-ui **must match** the `frida-server` binary version running on your target device. Version mismatches will cause connection failures or runtime errors.

**Specifying Frida Version**

To install frida-ui with a specific Frida version:

```bash
# With uv (using --with flag)
uv tool install frida-ui --with frida==16.7.19

# From source (bleeding edge) with custom Frida version
uv tool install git+https://github.com/adityatelange/frida-ui --with frida==16.7.19

# With pip (install Frida separately first)
pip install frida==16.7.19
pip install frida-ui
```

**Version Verification Process**

```mermaid
graph LR
    Install["Install frida-ui<br/>with Frida version X"]
    Download["Download frida-server<br/>version X for device"]
    Check{{"Versions<br/>match?"}}
    Success["Connection<br/>Successful"]
    Fail["Connection<br/>Failed"]
    
    Install --> Check
    Download --> Check
    Check -->|"Yes"| Success
    Check -->|"No"| Fail
```

The server prints the detected Frida version on startup at [server.py:243](), allowing you to verify the installed version before connecting to devices.

**Sources:** [README.md:82-101](), [server.py:243]()

---

## Launching the Application

### Basic Launch

Start the frida-ui web server using the default configuration:

```bash
frida-ui
```

This launches the server on `http://127.0.0.1:8000` using the default parameters defined in [server.py:229-231]().

### Command-Line Options

The `frida-ui` command accepts the following arguments:

| Option | Default | Description |
|--------|---------|-------------|
| `--host` | `127.0.0.1` | Host address to bind the server |
| `--port` | `8000` | Port number for the web server |
| `--reload` | `False` | Enable auto-reload for development (hot reloading) |

**Example with custom options:**

```bash
frida-ui --host 127.0.0.1 --port 8000 --reload
```

**Diagram: Server Startup Sequence**

```mermaid
sequenceDiagram
    participant User
    participant CLI as "frida-ui<br/>console script"
    participant Main as "server.py:main()"
    participant Parser as "argparse.ArgumentParser"
    participant FridaMgr as "FridaManager"
    participant Uvicorn as "uvicorn.run()"
    participant FastAPI as "FastAPI app"
    
    User->>CLI: $ frida-ui --host 127.0.0.1 --port 8000
    CLI->>Main: Execute entry point
    Main->>Parser: Parse arguments
    Parser-->>Main: args (host, port, reload)
    
    Note over Main: FridaManager initialized<br/>at module load time<br/>(server.py:23-28)
    
    Main->>Main: Print startup info<br/>(server.py:240-244)
    Main->>Uvicorn: uvicorn.run()<br/>"frida_ui.server:app"
    Uvicorn->>FastAPI: Load application
    FastAPI->>FastAPI: Mount /static directory<br/>(server.py:21)
    FastAPI-->>Uvicorn: App ready
    Uvicorn-->>User: Server listening on<br/>http://127.0.0.1:8000
```

**Sources:** [server.py:225-254](), [setup.py:32-36]()

---

### Accessing the Web Interface

Once the server is running, open your web browser and navigate to:

```
http://localhost:8000
```

The root endpoint `/` serves the static `index.html` file from [server.py:31-33](), which loads the complete single-page application including JavaScript and CSS assets from the `/static` mount point.

**Sources:** [server.py:18-33]()

---

## Target Device Setup

Before frida-ui can interact with applications, you must have `frida-server` running on your target device. The setup process differs based on connection method.

### Connection Architecture Overview

```mermaid
graph TB
    subgraph "Developer Machine"
        Browser["Web Browser<br/>localhost:8000"]
        Server["FastAPI Server<br/>server.py"]
        FridaMgr["FridaManager<br/>frida_manager.py"]
        FridaLib["Frida Python Library<br/>frida.*"]
    end
    
    subgraph "Connection Methods"
        USB["USB Connection<br/>via ADB"]
        Network["Network Connection<br/>TCP/IP"]
    end
    
    subgraph "Target Device"
        FridaServer["frida-server process<br/>listening on port"]
        Apps["Target Applications"]
    end
    
    Browser -->|"HTTP"| Server
    Server -->|"delegates"| FridaMgr
    FridaMgr -->|"uses"| FridaLib
    
    FridaLib -.->|"Option 1"| USB
    FridaLib -.->|"Option 2"| Network
    
    USB -.-> FridaServer
    Network -.-> FridaServer
    
    FridaServer -.->|"instruments"| Apps
```

**Sources:** [README.md:123-165]()

---

### Option 1: USB Connection (via ADB)

This method requires Android Debug Bridge (ADB) installed on the developer machine.

**Step 1: Download frida-server Binary**

Visit the [Frida releases page](https://github.com/frida/frida/releases) and download the appropriate binary:

- Match the version to your installed Frida Python library
- Select the correct architecture for your device (e.g., `frida-server-16.7.19-android-arm64.xz`)

Common architectures:
- `arm64`: Modern 64-bit ARM devices (most common)
- `arm`: 32-bit ARM devices (older)
- `x86_64`: x86 64-bit emulators
- `x86`: 32-bit emulators

**Step 2: Extract and Push to Device**

```bash
# Extract the compressed binary
unxz frida-server-16.7.19-android-arm64.xz

# Rename for convenience
mv frida-server-16.7.19-android-arm64 frida-server

# Push to device temporary directory
adb push frida-server /data/local/tmp/
```

**Step 3: Run frida-server on Device**

```bash
# Make executable
adb shell "chmod 755 /data/local/tmp/frida-server"

# Run in daemon mode (-D flag)
adb shell "/data/local/tmp/frida-server -D"
```

The `-D` flag runs frida-server as a daemon in the background.

**Step 4: Verify ADB Connection**

```bash
# Check device is visible
adb devices
```

Output should show your device with status "device":
```
List of devices attached
XXXXXXXXXX      device
```

Frida-ui automatically detects USB-connected devices when listing devices via the `/api/devices` endpoint at [server.py:36-38]().

**Sources:** [README.md:127-150]()

---

### Option 2: Network Connection (Remote Device)

This method does not require ADB and works across network boundaries.

**Step 1: Start frida-server with Network Listener**

On the target device, run frida-server with network binding:

```bash
./frida-server -l 0.0.0.0:27042 -D
```

Parameters:
- `-l 0.0.0.0:27042`: Listen on all interfaces on port 27042 (default Frida port)
- `-D`: Daemon mode

**Step 2: Add Remote Device in frida-ui**

In the web interface, use the device controls to add a remote device:

1. Click the "+" button in the device dropdown header
2. Enter the device IP address and port (e.g., `192.168.1.100:27042`)
3. The device is added via POST request to `/api/devices/remote` endpoint at [server.py:46-53]()

**Remote Device Management**

The `FridaManager` class maintains a `remote_devices` dictionary to track manually added network devices, as referenced in the backend architecture diagrams. Remote devices can be removed via DELETE request to `/api/devices/remote/{device_id}` at [server.py:56-62]().

**Diagram: Remote Device Registration Flow**

```mermaid
sequenceDiagram
    participant UI as "Browser UI"
    participant API as "POST /api/devices/remote"
    participant FridaMgr as "FridaManager.add_remote_device()"
    participant Frida as "frida.get_device_manager()"
    participant Remote as "frida-server<br/>192.168.x.x:27042"
    
    UI->>API: POST {host, port}
    API->>FridaMgr: add_remote_device(host, port)
    FridaMgr->>Frida: add_remote_device("host:port")
    Frida->>Remote: Connect via TCP
    Remote-->>Frida: Connection established
    Frida-->>FridaMgr: Device object
    FridaMgr->>FridaMgr: Store in remote_devices dict
    FridaMgr-->>API: device_info {id, name, type, ...}
    API-->>UI: Device added to list
```

**Sources:** [README.md:152-165](), [server.py:41-62]()

---

## Initial Device Connection

### Device Discovery

After launching frida-ui and setting up frida-server, the web interface displays available devices in the top header dropdown.

**Device Sources:**
1. **Local Devices**: Automatically discovered by Frida (USB devices via ADB, local emulators)
2. **Remote Devices**: Manually added network devices stored in `FridaManager.remote_devices`

The device list is fetched via GET request to `/api/devices` at [server.py:36-38](), which delegates to `FridaManager.list_devices()`.

**Device Selection:**

1. Click the device dropdown in the header
2. Select your target device
3. The selection persists to `localStorage` using the `DEVICE_KEY` constant (see [Frontend Architecture](#3) for details)

**Sources:** [server.py:36-38](), [README.md:169]()

---

### Application Discovery

Once a device is selected, frida-ui fetches the list of installed applications and running processes:

**API Endpoints:**
- **Applications**: GET `/api/devices/{device_id}/apps` at [server.py:73-78]()
- **Processes**: GET `/api/devices/{device_id}/processes` at [server.py:65-70]()

Both endpoints delegate to the `FridaManager` class methods (`list_applications()` and `list_processes()`).

**Application List Features:**
- Searchable sidebar with real-time filtering
- Displays application names and identifiers
- Separates installed apps from running processes
- Selection persists across sessions

**Sources:** [server.py:65-78](), [README.md:170]()

---

## Verification

### Confirming Successful Setup

After completing the setup, verify your installation works correctly:

**Checklist:**

| Step | Expected Result | Troubleshooting |
|------|----------------|-----------------|
| Server starts | Console shows `Starting frida-ui on http://...` and Frida version | Check Python 3.7+ installed, dependencies installed |
| Browser loads UI | Dark theme interface with device dropdown and sidebar | Check `http://localhost:8000` accessible, no browser console errors |
| Device appears | Device visible in dropdown with system info | Verify `frida-server` running, ADB connection or network reachable |
| Apps load | Applications visible in sidebar when device selected | Check frida-server version matches Python library version |

**Console Output on Successful Start:**

```
[+] Starting frida-ui on http://127.0.0.1:8000
[+] Using Frida version: 16.7.19
[+] Press CTRL+C to stop the server
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

The startup sequence prints the detected Frida version from `frida_mgr.version` at [server.py:243]().

**Sources:** [server.py:240-254]()

---

### Next Steps

With frida-ui successfully installed and connected to a device, you can:

1. **Select an application** from the sidebar
2. **Write or load Frida scripts** in the editor
3. **Attach to running processes** or **spawn new instances**
4. **Monitor real-time console output** from injected scripts

For detailed workflow documentation, see:
- [Session Lifecycle Management](#5.2) for attach/spawn/spawn_and_run operations
- [Script Injection and Execution](#5.3) for script creation and CodeShare integration
- [Message Handling and Console Output](#5.4) for debugging output

For troubleshooting common issues, see [Troubleshooting](#8).

**Sources:** [README.md:167-194]()

---

