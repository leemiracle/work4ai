<!-- source: DeepWiki mcp.deepwiki.com · repo firerpa/lamda · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [properties.local.example](properties.local.example)
- [setup.py](setup.py)

</details>



This document provides an overview of how to set up and start using the LAMDA framework, an Android automation and reverse engineering tool. LAMDA enables programmatic control of Android devices through a client-server architecture, with the server component running on Android and a Python client SDK for interaction.

For detailed installation instructions, see [Installation](#2.1). For complete configuration options, see [Configuration](#2.2).

## System Architecture

LAMDA follows a client-server architecture that enables remote control of Android devices:

```mermaid
graph TD
    Client["Python Client Application"] --> SDK["LAMDA Python SDK"]
    SDK --> RPC["gRPC Communication Layer"]
    RPC --> Server["LAMDA Server (on Android)"]
    Server --> Android["Android Device APIs"]
```

Sources: [README.md:25-26](), [setup.py:10-11]()

## Core Components

LAMDA consists of several interconnected components that work together to provide comprehensive Android automation capabilities:

```mermaid
graph TD
    subgraph "Client Side"
        Device["lamda.Device"] --> UiStub["device.ui (UiAutomatorStub)"]
        Device --> AppStub["device.app (ApplicationStub)"]
        Device --> FileStub["device.file (FileStub)"]
        Device --> ShellStub["device.shell (ShellStub)"]
        Device --> ProxyStub["device.proxy (ProxyStub)"]
        Device --> SettingsStub["device.settings (SettingsStub)"]
    end
    
    subgraph "Communication"
        gRPC["gRPC Protocol"]
    end
    
    subgraph "Server Side"
        LAMDAServer["LAMDA Server Service"] --> UiService["UI Automation Service"]
        LAMDAServer --> AppService["Application Management"]
        LAMDAServer --> FileService["File Operations"]
        LAMDAServer --> ShellService["Shell Execution"]
        LAMDAServer --> ProxyService["Proxy Services"]
        LAMDAServer --> SettingsService["Settings Management"]
    end
    
    Device --> gRPC
    gRPC --> LAMDAServer
```

Sources: [README.md:32-33](), [setup.py:46-51]()

## Prerequisites

Before getting started with LAMDA, ensure you have:

- Python 3.6-3.12 installed on your client machine
- Android device (physical or emulator) with Android 6.0-15
- Root access on the Android device
- Network connectivity between client and Android device

Sources: [README.md:8-10](), [setup.py:13]()

## Installing the Python Client

The LAMDA Python client can be installed using pip:

```
pip install lamda
```

For additional features including Frida support:

```
pip install lamda[full]
```

Sources: [setup.py:15-20]()

## Server Setup

The LAMDA server component must be installed and running on your Android device. The server provides the API endpoints and services that the Python client communicates with.

You can download the server from the official repository and install it on your Android device. Once installed, the server will run as a service in the background.

## Basic Configuration

The server can be configured using a properties file located at `/data/properties.local` or `/data/usr/properties.local`. This file contains various configuration options for the server.

### Key Configuration Options

| Option | Description | Example |
|--------|-------------|---------|
| `port` | Listening port for the server | `port=65000` |
| `brandname` | Name displayed in remote desktop | `brandname=FIRERPA` |
| `logfile` | Location for log files | `logfile=/data/local/tmp/server.log` |
| `cert` | Base64-encoded SSL certificate for secure communication | `cert=BASE64_ENCODED_CERTIFICATE` |
| `ssl-web-credential` | Password for remote desktop | `ssl-web-credential=your_password` |

Sources: [properties.local.example:14-31]()

### Network Configuration

LAMDA supports various network features including proxies and VPN:

```
# Global proxy configuration
gproxy.enable=true
gproxy.type=http-connect
gproxy.host=172.1.1.1
gproxy.port=8080
```

Sources: [properties.local.example:86-97]()

## Connecting to a Device

To connect to a device using the Python client:

```python
from lamda import Device

# Connect to a device using its IP address and port
device = Device("192.168.1.100", port=65000)

# Verify the connection
if device.is_alive():
    print("Successfully connected to the device")
else:
    print("Failed to connect to the device")
```

For secure connections using SSL:

```python
device = Device(
    "192.168.1.100", 
    port=65000,
    ssl=True, 
    password="your_password"
)
```

## Basic Operations

### UI Automation

```python
# Take a screenshot
screenshot = device.ui.screenshot()
screenshot.save("screen.png")

# Click on coordinates
device.ui.click(x=500, y=800)

# Find element by text and click it
element = device.ui.find_element_by_text("Login")
element.click()
```

### Application Management

```python
# Install an application
device.app.install("/path/to/app.apk")

# Launch an application
device.app.launch("com.example.app")

# Stop an application
device.app.stop("com.example.app")
```

### File Operations

```python
# Upload a file to the device
device.file.push("local_file.txt", "/sdcard/remote_file.txt")

# Download a file from the device
device.file.pull("/sdcard/file.txt", "downloaded_file.txt")
```

### Shell Commands

```python
# Execute a shell command
result = device.shell.execute("ls -la /sdcard/")
print(result.output)
```

## Connection Workflow

The following diagram illustrates the typical workflow when using LAMDA:

```mermaid
sequenceDiagram
    participant Client as "Python Client"
    participant SDK as "LAMDA SDK"
    participant Server as "LAMDA Server"
    participant Android as "Android System"
    
    Client->>SDK: Create Device instance
    SDK->>Server: Establish gRPC connection
    Server->>SDK: Connection established
    Client->>SDK: Call API method (e.g., screenshot)
    SDK->>Server: Send gRPC request
    Server->>Android: Execute operation
    Android->>Server: Return result
    Server->>SDK: Send response
    SDK->>Client: Return result to application
```

## Next Steps

Now that you have LAMDA set up and running, you can explore more advanced features:

- For detailed UI automation capabilities, see [UI Automation](#3.2)
- For application management, see [Application Management](#3.3)
- For network traffic analysis and manipulation, see [Network Features](#3.4)
- For tools like MITM proxy and Frida integration, see [Tools and Utilities](#4)
- For extending LAMDA with custom functionality, see [Extension System](#5)

Sources: [README.md:31-33]()

---

