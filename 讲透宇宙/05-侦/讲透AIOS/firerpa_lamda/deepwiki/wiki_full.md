# Page: Home

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DISCLAIMER.TXT](DISCLAIMER.TXT)
- [README.md](README.md)
- [lamda/__init__.py](lamda/__init__.py)

</details>



LAMDA (Licensed Android Modular Device Automation) is a professional Android automation and reverse engineering framework designed to simplify mobile device control, application testing, and security analysis. This framework provides comprehensive programmatic access to Android devices through a client-server architecture, offering extensive capabilities for UI automation, application management, network traffic interception, and system control.

## Introduction

LAMDA is a robust Android automation solution that supports Android versions 6.0 through 15 across various environments including physical devices, emulators, and cloud platforms. The framework is built with a focus on stability, compatibility, and large-scale deployment scenarios.

```mermaid
graph TD
    subgraph "Overview"
        Client["Python Client<br>(User's Computer)"]
        Server["LAMDA Server<br>(Android Device)"]
        Features["Core Capabilities"]
    end
    
    Client <--> |"gRPC Protocol"| Server
    Server --> Features
    
    Features --> UI["UI Automation"]
    Features --> App["Application Management"]
    Features --> Net["Network Tools"]
    Features --> Sys["System Control"]
    Features --> Ext["Extensions"]
```

Sources: [README.md:24-26](), [README.md:31-33]()

## Key Features

LAMDA provides a comprehensive toolset for Android device automation and analysis:

| Category | Capabilities |
|----------|-------------|
| UI Automation | Element selection, clicking, swiping, screenshots, hierarchy inspection |
| Application Management | Installation, launching, permissions control, instrumentation |
| Network Analysis | MITM proxy, OpenVPN integration, global proxy, DNS proxying |
| System Control | Shell command execution, system properties, settings management |
| Security Tools | SELinux manipulation, certificate installation, Frida integration |
| Extensions | HTTP extensions, MCP (Model Context Protocol) support |

The framework is built to be simple to set up while providing advanced functionality for complex automation scenarios and security testing requirements.

Sources: [README.md:31-33]()

## System Architecture

LAMDA follows a client-server architecture where a Python client communicates with a server component running on an Android device.

```mermaid
flowchart TB
    subgraph "Client Side (Python)"
        PythonSDK["LAMDA Python SDK<br>v8.22"]
        Device["Device Class<br>(Main Entry Point)"]
        Stubs["Service Stubs"]
    end
    
    subgraph "Communication"
        gRPC["gRPC Protocol"]
    end
    
    subgraph "Server Side (Android)"
        LAMDAServer["LAMDA Server"]
        Services["Core Services"]
    end

    PythonSDK --> Device
    Device --> Stubs
    Stubs --> gRPC
    gRPC --> LAMDAServer
    LAMDAServer --> Services
    
    Services --> UiAutomator["UiAutomator Service"]
    Services --> AppMgmt["Application Service"]
    Services --> FileOps["File Operations Service"]
    Services --> Settings["Settings Service"]
    Services --> ShellExec["Shell Execution Service"]
    Services --> ProxySvc["Proxy Service"]
    Services --> DebugSvc["Debug Service"]
    Services --> WifiSvc["WiFi Service"]
```

Sources: [lamda/__init__.py:5](), [README.md:17-19]()

## Client-Server Communication

The client and server components communicate through a secure gRPC channel, with the client sending requests and the server executing commands on the Android device.

```mermaid
sequenceDiagram
    participant Client as Python Client
    participant Server as LAMDA Server
    participant Android as Android System
    
    Client->>Server: Send gRPC request
    Server->>Android: Execute command
    Android-->>Server: Return result
    Server-->>Client: Send gRPC response
    
    Note over Client,Server: Communication secured with TLS
```

This architecture allows for efficient, structured communication between client scripts and the Android device, enabling complex automation workflows.

Sources: [README.md:31-33]()

## Core Components

### Python Client API

The Python SDK provides a comprehensive API for interacting with Android devices programmatically. The `Device` class serves as the main entry point to access various services through specialized stubs.

For detailed documentation on the Python client API, see [Client API](#3.1).

### UI Automation

LAMDA offers powerful UI automation capabilities through its UiAutomator service, allowing precise control over UI elements for testing and automation scenarios.

For more information on UI automation features, see [UI Automation](#3.2).

### Application Management

The framework provides extensive application management features including installation, launching, permission control, and more.

For details on application management, see [Application Management](#3.3).

### Network Features

LAMDA includes various network tools for traffic interception, analysis, and modification, making it valuable for security research and testing.

For comprehensive documentation on network capabilities, see [Network Features](#3.4).

Sources: [README.md:31-33]()

## Technical Requirements

- Python 3.6 or higher
- Android device with root access (Android 6.0-15)
- Supports emulators, physical devices, and cloud platforms

Note that LAMDA requires root access on the target Android device to provide its full range of capabilities.

Sources: [README.md:7-11](), [DISCLAIMER.TXT:6-8]()

## Legal and Security Considerations

LAMDA is designed for legitimate security analysis, testing, and automation tasks. Users should be aware of potential risks and legal implications when using the framework:

- Root access requirement increases security risks
- The tool should be used on dedicated testing devices without sensitive data
- Users must comply with all applicable laws and regulations
- The tool should only be used for authorized testing and analysis

For complete information on security and legal considerations, see [Security and Legal](#7).

Sources: [DISCLAIMER.TXT:1-34]()

## Getting Started

To begin using LAMDA for your Android automation needs, refer to the following resources:

- [Getting Started](#2) - Overview of initial setup and basic usage
- [Installation](#2.1) - Detailed installation instructions
- [Configuration](#2.2) - Configuration guide for the LAMDA system

## Integration with AI and RPA Systems

LAMDA supports the Model Context Protocol (MCP), enabling integration with AI systems for automated task generation and execution. This makes it suitable for Robotic Process Automation (RPA) workflows on mobile platforms.

The FireRPA extension further enhances AI-driven automation capabilities.

For more information on AI integration, see [FireRPA Extension](#5.1).

Sources: [README.md:14-15](), [README.md:19-20]()

---

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lamda/exceptions.py](lamda/exceptions.py)
- [setup.py](setup.py)
- [tools/magisk/common/service.sh](tools/magisk/common/service.sh)
- [tools/magisk/install.sh](tools/magisk/install.sh)
- [tools/magisk/uninstall.sh](tools/magisk/uninstall.sh)

</details>



This page provides detailed instructions for installing the LAMDA framework on both your client machine (computer) and target Android device. LAMDA follows a client-server architecture where a Python client communicates with a server component running on an Android device. For configuration after installation, see [Configuration](#2.2).

## Installation Overview

```mermaid
flowchart TD
    subgraph "Computer"
        Client["LAMDA Python SDK"]
    end
    
    subgraph "Android Device"
        Server["LAMDA Server"]
        Magisk["Magisk Module"]
    end
    
    InstallPip["pip install lamda"] --> Client
    InstallSource["Install from source"] --> Client
    
    MagiskInstall["Magisk Module Installation"] --> Magisk --> Server
    
    Client -- "gRPC (port 65000)" --> Server
```

Sources: [README.md:1-43](), [setup.py:1-52]()

## System Requirements

### Client Requirements
- Python 3.6 to 3.12
- Operating System: Windows, macOS, or Linux
- Required Python packages (automatically installed with pip):
  - grpcio, grpcio-tools
  - cryptography
  - msgpack
  - asn1crypto
  - pem

### Server Requirements
- Android device with Android 6.0-15
- **Root access required**
- Magisk or KernelSU installed on the device

Sources: [README.md:7-10](), [setup.py:13-29]()

## Installing the LAMDA Client

The LAMDA client is the Python SDK that communicates with the LAMDA server on the Android device. There are two methods to install the client:

### Method 1: Using pip (Recommended)

```bash
# Basic installation
pip install lamda

# Full installation (includes Frida for dynamic instrumentation)
pip install lamda[full]
```

### Method 2: Installation from Source

```bash
# Clone the repository
git clone https://github.com/firerpa/lamda.git

# Navigate to the project directory
cd lamda

# Install the package
pip install .

# For full installation with Frida support
pip install .[full]
```

Sources: [setup.py:1-52]()

## Installing the LAMDA Server

The LAMDA server must be installed on the Android device with root access. The recommended installation method is via Magisk module.

### Installation Architecture

```mermaid
flowchart TD
    subgraph "Installation Process"
        MagiskModule["Magisk Module Installation"]
        ServerArchive["lamda-server-{ABI}.tar.gz"]
        Configuration["Configuration Files"]
        Reboot["Device Reboot"]
    end
    
    subgraph "Android File System"
        ModPath["/data/adb/modules/lamda/"]
        UsrDir["/data/usr/"]
        ConfigFiles["lamda.pem
        properties.local
        .adb_keys"]
        ServerBin["/server/bin/launch.sh"]
    end
    
    MagiskModule --> ServerArchive
    MagiskModule --> Configuration
    ServerArchive --> ModPath
    Configuration --> UsrDir --> ConfigFiles
    ModPath --> ServerBin
    MagiskModule --> Reboot
```

Sources: [tools/magisk/install.sh:1-39](), [tools/magisk/common/service.sh:1-13]()

### Method 1: Using Magisk

1. **Prepare the Server Package**:
   - Download the `lamda-server-{ABI}.tar.gz` file for your device's architecture
   - ABI typically is one of: arm64-v8a, armeabi-v7a, x86, or x86_64
   - You can find your device's ABI by running `getprop ro.product.cpu.abi` in a terminal

2. **Install the Magisk Module**:
   - Copy the server package to your device
   - Open Magisk Manager and go to Modules
   - Install the LAMDA Magisk module
   - When prompted, select the server package for your device's architecture
   - The installation script will extract the server files and configure the system

3. **Reboot the Device**:
   - After installation completes, reboot your device to activate the LAMDA server

Sources: [tools/magisk/install.sh:1-39]()

### Post-Installation Configuration

The Magisk installation creates the following important files:

| File Path | Purpose |
|-----------|---------|
| `/data/usr/lamda.pem` | Certificate file for secure communication |
| `/data/usr/properties.local` | Local properties configuration |
| `/data/usr/.adb_keys` | ADB keys for authorization |

After installation, the LAMDA server automatically starts on device boot and listens on port 65000 for client connections.

Sources: [tools/magisk/common/service.sh:1-13]()

## Verifying Installation

### Server Verification

After installation and device reboot, the LAMDA server should start automatically. You can verify the server is running by:

1. Checking if port 65000 is open on the device:
   ```
   adb shell netstat -tlnp | grep 65000
   ```

2. Looking for the LAMDA server process:
   ```
   adb shell ps -ef | grep lamda
   ```

### Client Verification

To verify the client can connect to the server:

1. Connect your device to your computer via USB
2. Enable USB debugging
3. Run a simple Python script:

```python
import lamda

# Connect to the device
device = lamda.Device("127.0.0.1")

# Get device information
info = device.status.info()
print(f"Connected to: {info.get('model')} running Android {info.get('release')}")
```

If the script executes without errors and displays your device information, both client and server are installed correctly.

## Troubleshooting

### Common Installation Issues

| Issue | Possible Solution |
|-------|------------------|
| Connection refused | Verify the server is running and port 65000 is accessible |
| Installation fails | Check device compatibility and ensure root access is available |
| Python dependency errors | Make sure you're using a compatible Python version (3.6-3.12) |
| Server doesn't start | Check logs with `adb logcat | grep lamda` |
| Certificate errors | Verify the certificate file exists at `/data/usr/lamda.pem` |

### Uninstallation

To uninstall the LAMDA server:

1. Remove the Magisk module through Magisk Manager
2. Manually remove the `/data/usr` directory if needed:
   ```
   adb shell su -c "rm -rf /data/usr"
   ```

Note: The Magisk uninstallation script does not automatically remove `/data/usr` directory.

Sources: [tools/magisk/uninstall.sh:1-4]()

## Next Steps

After successfully installing LAMDA, proceed to [Configuration](#2.2) to set up and customize the framework for your specific requirements.

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lamda/client.py](lamda/client.py)
- [lamda/exceptions.py](lamda/exceptions.py)
- [properties.local.example](properties.local.example)
- [tools/magisk/common/service.sh](tools/magisk/common/service.sh)
- [tools/magisk/install.sh](tools/magisk/install.sh)
- [tools/magisk/uninstall.sh](tools/magisk/uninstall.sh)

</details>



This page provides a comprehensive guide to configuring the LAMDA framework. It covers server-side configuration options, client settings, and service configurations. For installation instructions, see [Installation](#2.1), and for details on using the client API, refer to [Client API](#3.1).

## Configuration Overview

```mermaid
flowchart TB
    subgraph "Configuration Flow"
        Config["Configuration Files"]
        CommandLine["Command Line Arguments"]
        
        Config --> Server["LAMDA Server"]
        CommandLine --> Server
        
        Server --> Services["System Services"]
        Server --> Security["Security Settings"]
        Server --> Network["Network Configuration"]
    end
```

Sources: [properties.local.example](), [tools/magisk/common/service.sh]()

The LAMDA framework uses a hierarchical configuration system:

1. Configuration files stored on the Android device
2. Command-line arguments when launching the server
3. Default values built into the server

Command-line arguments take precedence over configuration files, which take precedence over default values.

## Configuration File Location

LAMDA primarily uses a properties file for configuration:

- Primary location: `/data/usr/properties.local`
- Secondary location: `/data/properties.local`

During Magisk module installation, the configuration files are placed in `/data/usr/`:

```
/data/usr/
├── properties.local    # Main configuration file
├── lamda.pem           # SSL certificate
└── .adb_keys           # ADB authorized keys
```

Sources: [tools/magisk/install.sh:31-36](), [properties.local.example:5-9]()

## Configuration File Format

The `properties.local` file follows a simple key-value format:

```
key=value
```

Rules for the configuration file:
- Lines starting with `#` or `;` are treated as comments
- No spaces are allowed in the key=value pair
- If duplicate configuration items exist across multiple files, the last one encountered is used

Sources: [properties.local.example:9-12]()

## Core Configuration Options

### Server Settings

| Option | Description | Default |
|--------|-------------|---------|
| `port` | LAMDA server listening port | 65000 |
| `brandname` | Display name on remote desktop (max 10 chars) | FIRERPA |
| `logfile` | Log file location | /data/local/tmp/server.log |
| `disable-client-api` | Disable Python client API | false |
| `enhanced-stealth-mode` | Enhanced protection against detection | false |
| `touch.backend` | Remote desktop touch input method | - |
| `intercept-intent` | Switch for intercepting intents | false |

Sources: [properties.local.example:14-60]()

### Security Settings

```mermaid
sequenceDiagram
    participant Client as "LAMDA Client"
    participant Server as "LAMDA Server"
    
    Note over Client,Server: Certificate-based Authentication Flow
    
    Client->>Server: Connect with TLS
    Server->>Server: Validate certificate
    
    alt Certificate valid
        Server->>Client: Request password
        Client->>Server: Send password
        Server->>Server: Validate password
        
        alt Password valid
            Server->>Client: Authentication successful
        else Password invalid
            Server->>Client: Authentication failed
        end
    else Certificate invalid
        Server->>Client: Connection rejected
    end
```

Sources: [properties.local.example:21-31](), [lamda/client.py:318-330]()

Security is configured through:

| Option | Description | Required |
|--------|-------------|----------|
| `cert` | Base64-encoded SSL certificate (lamda.pem) | No, but recommended |
| `ssl-web-credential` | Remote desktop login password (6-32 chars) | Only when cert is used |
| `allow_origin` | CORS header for web UI embedding | No |

The certificate serves two purposes:
1. Encrypting traffic between client and server
2. Enabling password authentication for the remote desktop

Sources: [properties.local.example:21-36](), [tools/magisk/common/service.sh:7-13]()

## Service Configurations

LAMDA includes several integrated services that can be configured:

```mermaid
flowchart LR
    Server["LAMDA Server"]
    
    subgraph "Network Services"
        OpenVPN["OpenVPN Service"]
        Proxy["Global Proxy"]
        Forward["Port Forwarding (frp)"]
        Tunnel["Bridge Proxy"]
        mDNS["mDNS Broadcast"]
    end
    
    subgraph "System Services"
        ADB["ADB Service"]
        SSH["SSHD Service"]
        Cron["CRONTAB Service"]
    end
    
    Server --> Network Services
    Server --> System Services
```

Sources: [properties.local.example:62-164]()

### Network Services

#### OpenVPN Configuration

| Option | Description | Default |
|--------|-------------|---------|
| `openvpn.enable` | Enable OpenVPN service | true |
| `openvpn.global` | Enable global VPN | false |
| `openvpn.proto` | Protocol (udp/tcp) | udp |
| `openvpn.cipher` | Encryption cipher | AES-256-GCM |
| `openvpn.host` | Server hostname/IP | - |
| `openvpn.port` | Server port | - |
| `openvpn.ca` | Base64 CA certificate | - |
| `openvpn.cert` | Base64 client certificate | - |
| `openvpn.key` | Base64 client key | - |
| `openvpn.tls_encryption` | TLS encryption | - |
| `openvpn.tls_key_direction` | TLS key direction | - |
| `openvpn.tls_key` | TLS key | - |

Sources: [properties.local.example:62-80]()

#### Global Proxy Configuration

| Option | Description | Default |
|--------|-------------|---------|
| `gproxy.enable` | Enable global proxy | true |
| `gproxy.type` | Proxy type (http-connect/socks5) | http-connect |
| `gproxy.host` | Proxy server address | - |
| `gproxy.port` | Proxy server port | - |
| `gproxy.login` | Proxy username | - |
| `gproxy.password` | Proxy password | - |

Sources: [properties.local.example:82-97](), [lamda/client.py:224-225]()

#### Port Forwarding (frp) Service

| Option | Description | Default |
|--------|-------------|---------|
| `fwd.enable` | Enable port forwarding | true |
| `fwd.rport` | Remote port (0 = random) | 0 |
| `fwd.host` | FRP server address | - |
| `fwd.port` | FRP server port | - |
| `fwd.protocol` | Protocol (tcp/udp) | tcp |
| `fwd.token` | Authentication token | - |

Sources: [properties.local.example:109-121]()

#### Bridge Proxy Service

| Option | Description | Default |
|--------|-------------|---------|
| `tunnel2.enable` | Enable bridge proxy | true |
| `tunnel2.login` | Username | lamda |
| `tunnel2.password` | Password | 1234 |
| `tunnel2.iface` | Outbound interface (rmnet/wlan) | - |

Sources: [properties.local.example:139-151]()

#### mDNS Broadcast Service

| Option | Description | Default |
|--------|-------------|---------|
| `mdns.enable` | Enable mDNS service | true |
| `mdns.meta` | Add TXT metadata | false |
| `mdns.name` | Broadcast domain name | DEVICEID-UNIQUE.lamda |
| `mdns.service` | Broadcast service name | lamda |

Sources: [properties.local.example:153-163]()

### System Services

#### ADB Service

| Option | Description | Default |
|--------|-------------|---------|
| `adb.enable` | Enable ADB service | true |
| `adb.directory` | Default working directory | /data/local/tmp |
| `adb.privileged` | Run ADB with root privileges | true |

When LAMDA is started with a certificate, `adb.privileged` defaults to `false` for security reasons, but can be overridden by explicit configuration.

Sources: [properties.local.example:123-137]()

#### SSHD Service

| Option | Description | Default |
|--------|-------------|---------|
| `sshd.enable` | Enable SSH service | true |

Sources: [properties.local.example:104-107]()

#### CRONTAB Service

| Option | Description | Default |
|--------|-------------|---------|
| `cron.enable` | Enable scheduled tasks | true |

Sources: [properties.local.example:99-102]()

## Client Configuration

```mermaid
flowchart TD
    subgraph "Client Configuration Flow"
        ClientInit["Device Class Initialization"]
        ConnectionParams["Connection Parameters"]
        SecureConnect["Secure Connection Establishment"]
        Interceptors["Request Interceptors"]
        
        ConnectionParams -->|"hostname, port, ssl"| ClientInit
        ClientInit --> SecureConnect
        ClientInit -->|"adds"| Interceptors
        
        Interceptors -->|"Client metadata"| ClientSessionMetadataInterceptor["ClientSessionMetadataInterceptor"]
        Interceptors -->|"Error handling"| GrpcRemoteExceptionInterceptor["GrpcRemoteExceptionInterceptor"]
        Interceptors -->|"Logging"| ClientLoggingInterceptor["ClientLoggingInterceptor"]
    end
```

Sources: [lamda/client.py:356-409]()

When configuring the Python client:

1. Connect to a LAMDA server by specifying hostname and port
2. Use TLS/SSL with a certificate for secure communication
3. Set a session identifier for request tracking

Example:
```python
from lamda import Device

# Basic connection
device = Device("192.168.1.100")

# With custom port
device = Device("192.168.1.100:65001")

# With security options
device = Device("192.168.1.100", ssl=True)
```

Client configuration is handled by interceptors that:
- Add client metadata to requests ([ClientSessionMetadataInterceptor](lamda/client.py:372-385))
- Handle remote exceptions ([GrpcRemoteExceptionInterceptor](lamda/client.py:387-408))
- Log RPC calls ([ClientLoggingInterceptor](lamda/client.py:356-370))

Sources: [lamda/client.py:356-409]()

## Command Line Configuration

The LAMDA server can be launched with command-line arguments that override the configuration file settings:

```
sh /path/to/server/bin/launch.sh [options]
```

Common command-line options:

| Option | Description | Example |
|--------|-------------|---------|
| `--port` | Server listening port | `--port=65001` |
| `--certificate` | Path to SSL certificate | `--certificate=/data/usr/lamda.pem` |

Example launch command with configuration:
```
sh /path/to/server/bin/launch.sh --port=65001 --certificate=/data/usr/lamda.pem
```

Sources: [tools/magisk/common/service.sh:7-13]()

## Troubleshooting Configuration Issues

When facing configuration issues, check:

1. File permissions - make sure configuration files are readable
2. File locations - verify files are in `/data/usr/` or `/data/`
3. File format - ensure no spaces in key=value pairs
4. Certificate validity - check if the certificate is valid and properly encoded
5. Network conflicts - ensure the configured port is not in use
6. Service conflicts - check that enabled services don't conflict

If using a Magisk module installation and configuration isn't taking effect, check:
- The module is properly installed and enabled
- The device has been rebooted after installation
- The installation script completed successfully

Sources: [tools/magisk/install.sh:38](), [lamda/exceptions.py:1-52](), [tools/magisk/uninstall.sh:1-4]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lamda/client.py](lamda/client.py)
- [lamda/rpc/services.proto](lamda/rpc/services.proto)

</details>



This document provides a comprehensive overview of the LAMDA framework's core architectural components. It explains the foundational building blocks that enable LAMDA's Android automation capabilities, including the client-server architecture, service interfaces, and key abstractions. For specific information about using the client API, see [Client API](#3.1). For details on the RPC interface implementation, see [RPC Interface](#6).

## System Architecture Overview

LAMDA follows a client-server architecture where a Python SDK client communicates with a server running on an Android device via gRPC. This design allows for stable, cross-platform remote control of Android devices.

### High-Level Architecture Diagram

```mermaid
flowchart TB
    subgraph "Client Side"
        client["Python SDK Client"]
        deviceClass["Device Class"]
        stubs["Service Stubs"]
    end
    
    subgraph "RPC Layer"
        grpc["gRPC Communication"]
    end
    
    subgraph "Server Side"
        lamda["LAMDA Server"]
        subgraph "Core Services"
            ui["UiAutomator"]
            app["Application"]
            file["File"]
            shell["Shell"]
            proxy["Proxy"]
            settings["Settings"]
            debug["Debug"]
            status["Status"]
            policy["SelinuxPolicy"]
            wifi["Wifi"]
            lock["Lock"]
            storage["Storage"]
            util["Util"]
        end
    end
    
    client --> deviceClass
    deviceClass --> stubs
    stubs --> grpc
    grpc --> lamda
    lamda --> ui & app & file & shell & proxy & settings & debug & status & policy & wifi & lock & storage & util
```

Sources: [lamda/client.py:2124-2436](), [lamda/rpc/services.proto:1-260]()

## Client Components

The client side consists of a Python SDK that provides a clean, high-level interface for interacting with Android devices.

### Device Class

The central component of the client is the `Device` class, which serves as the main entry point for all interactions with the Android device. It handles connection establishment, session management, and provides access to all service stubs.

```mermaid
classDiagram
    class Device {
        +__init__(host, port, certificate, session)
        +stub(module)
        +screenshot()
        +click()
        +application()
        +execute_script()
        +upload_file()
        +download_file()
        +press_key()
        +many more methods...
    }
    
    Device --> UiAutomatorStub
    Device --> ApplicationStub
    Device --> FileStub
    Device --> ShellStub
    Device --> ProxyStub
    Device --> SettingsStub
    Device --> StatusStub
    Device --> DebugStub
    Device --> SelinuxPolicyStub
    Device --> WifiStub
    Device --> LockStub
    Device --> StorageStub
    Device --> UtilStub
    
    class UiAutomatorStub {
        +click()
        +swipe()
        +press_key()
        +screenshot()
        +many more UI methods...
    }
    
    class ApplicationStub {
        +install_local_file()
        +current_application()
        +start_activity()
        +many more app methods...
    }
```

Sources: [lamda/client.py:2124-2436]()

### Service Stubs

The client uses service stubs to communicate with different functional areas of the server. Each stub wraps the corresponding gRPC service and provides a more Pythonic interface.

The main service stubs include:

| Service Stub | Description |
|--------------|-------------|
| UiAutomatorStub | UI automation, screen interaction, and element selection |
| ApplicationStub | App installation, management, and permission control |
| FileStub | File upload, download, and management on the device |
| ShellStub | Shell command execution on the device |
| ProxyStub | Network proxy and VPN configuration |
| SettingsStub | Android system settings management |
| DebugStub | Debugging tools including ADB integration |
| StatusStub | System status information (battery, CPU, memory, etc.) |
| SelinuxPolicyStub | SELinux policy management |
| WifiStub | WiFi network management |
| LockStub | Device locking and session management |
| StorageStub | Persistent storage functionality |
| UtilStub | Miscellaneous utility functions |

Sources: [lamda/client.py:306-1998]()

## Service Interfaces

The LAMDA system defines a comprehensive set of service interfaces that correspond to different functional areas of Android automation.

### Service Interface Structure

```mermaid
graph TD
    subgraph "RPC Services"
        UiAutomator["UiAutomator Service"]
        Application["Application Service"]
        File["File Service"]
        Shell["Shell Service"]
        Proxy["Proxy Service"]
        Settings["Settings Service"]
        Debug["Debug Service"]
        Status["Status Service"]
        SelinuxPolicy["SelinuxPolicy Service"]
        Wifi["Wifi Service"]
        Lock["Lock Service"]
        Storage["Storage Service"]
        Util["Util Service"]
    end
    
    subgraph "Example Methods"
        UiAutomator --> ui1["click()"]
        UiAutomator --> ui2["swipe()"]
        UiAutomator --> ui3["takeScreenshot()"]
        
        Application --> app1["startApplication()"]
        Application --> app2["installFromLocalFile()"]
        Application --> app3["grantPermission()"]
        
        File --> file1["uploadFile()"]
        File --> file2["downloadFile()"]
        
        Proxy --> proxy1["startOpenVPN()"]
        Proxy --> proxy2["startGproxy()"]
    end
```

Sources: [lamda/rpc/services.proto:27-260]()

### Service Method Definitions

Each service defines methods that can be called remotely. Here's an example of the methods defined for the UiAutomator service:

```
- click(ClickPointRequest) returns (Boolean)
- drag(DragPointRequest) returns (Boolean)
- swipe(SwipePointRequest) returns (Boolean)
- swipePoints(SwipePointsRequest) returns (Boolean)
- takeScreenshot(TakeScreenshotRequest) returns (Bytes)
- selectorClick(SelectorClickRequest) returns (Boolean)
- selectorExists(SelectorOnlyRequest) returns (Boolean)
- ... (and many more)
```

Sources: [lamda/rpc/services.proto:116-189]()

## UI Automation Components

UI automation is a key feature of LAMDA, enabling interaction with UI elements on the Android device.

### Selector System

The Selector system provides a way to find and interact with UI elements based on various attributes.

```mermaid
flowchart LR
    subgraph "Selector System"
        Selector["Selector"]
        ObjectUiAutomatorOpStub["ObjectUiAutomatorOpStub"]
    end
    
    subgraph "Selector Properties"
        text["text"]
        resourceId["resourceId"]
        className["className"]
        packageName["packageName"]
        description["description"]
        clickable["clickable"]
        enabled["enabled"]
        manyMore["...more attributes"]
    end
    
    subgraph "Operations"
        click["click()"]
        longClick["longClick()"]
        setText["setText()"]
        exists["exists()"]
        wait["wait_for_exists()"]
        swipe["swipe()"]
        scroll["scroll()"]
        manyMoreOps["...more operations"]
    end
    
    Device -- "creates" --> Selector
    Selector -- "instantiates" --> ObjectUiAutomatorOpStub
    ObjectUiAutomatorOpStub -- "has" --> text & resourceId & className & packageName & description & clickable & enabled & manyMore
    ObjectUiAutomatorOpStub -- "supports" --> click & longClick & setText & exists & wait & swipe & scroll & manyMoreOps
```

Sources: [lamda/client.py:411-777](), [lamda/client.py:293-297]()

### Touch Interaction

LAMDA provides a comprehensive touch interaction system for simulating gestures on the device screen.

```mermaid
classDiagram
    class TouchBuilder {
        +down(x, y, pressure, track)
        +move(x, y, pressure, track)
        +up(track)
        +wait(mills)
        +build()
    }
    
    class TouchSequence {
        +sequence: list
        +appendAction()
        +appendDown()
        +appendMove()
        +appendWait()
        +appendUp()
        +save()
        +load()
    }
    
    class TouchAction {
        +type
        +action
    }
    
    class TouchDown {
        +tid
        +x
        +y
        +pressure
    }
    
    class TouchMove {
        +tid
        +x
        +y
        +pressure
    }
    
    class TouchUp {
        +tid
    }
    
    class TouchWait {
        +wait
    }
    
    TouchBuilder --> TouchSequence : creates
    TouchSequence o-- TouchAction : contains
    TouchAction <|-- TouchDown
    TouchAction <|-- TouchMove
    TouchAction <|-- TouchUp
    TouchAction <|-- TouchWait
```

Sources: [lamda/client.py:198-236](), [lamda/client.py:332-353]()

## Application Management

LAMDA provides robust application management capabilities for controlling Android applications.

### Application Interface

```mermaid
classDiagram
    class ApplicationStub {
        +current_application()
        +enumerate_all_pkg_names()
        +enumerate_running_processes()
        +get_last_activities()
        +start_activity()
        +install_local_file()
        +get_application_by_name()
    }
    
    class ApplicationOpStub {
        +is_foreground()
        +permissions()
        +grant()
        +revoke()
        +start()
        +stop()
        +uninstall()
        +clear_cache()
        +reset()
        +attach_script()
        +detach_script()
    }
    
    ApplicationStub ..> ApplicationOpStub : creates
```

Sources: [lamda/client.py:1071-1276](), [lamda/client.py:1279-1331]()

## File Operations

The File service enables file transfers between the client and the Android device.

```mermaid
classDiagram
    class FileStub {
        +download_fd(fpath, fd)
        +upload_fd(fd, dest)
        +download_file(fpath, dest)
        +upload_file(fpath, dest)
        +delete_file(fpath)
        +file_chmod(fpath, mode)
        +file_stat(fpath)
    }
    
    FileStub --> StreamingUpload : uses
    FileStub --> StreamingDownload : uses
```

Sources: [lamda/client.py:1817-1879]()

## Network and Proxy Features

LAMDA includes networking features for controlling and monitoring network traffic on the device.

```mermaid
flowchart TB
    subgraph "Proxy Components"
        ProxyStub["ProxyStub"]
        OpenVPN["OpenVPN Profile"]
        Gproxy["Gproxy Profile"]
    end
    
    subgraph "Proxy Methods"
        isRunning["is_openvpn_running()
        is_gproxy_running()"]
        
        start["start_openvpn()
        start_gproxy()"]
        
        stop["stop_openvpn()
        stop_gproxy()"]
    end
    
    ProxyStub -- "uses" --> OpenVPN
    ProxyStub -- "uses" --> Gproxy
    ProxyStub -- "provides" --> isRunning & start & stop
```

Sources: [lamda/client.py:1717-1756](), [lamda/client.py:223-226]()

## Shell Command Execution

LAMDA provides capabilities for executing shell commands on the Android device.

```mermaid
classDiagram
    class ShellStub {
        +execute_script(script, alias, timeout)
        +execute_background_script(script, alias)
        +is_background_script_finished(tid)
        +kill_background_script(tid)
    }
```

Sources: [lamda/client.py:1625-1656]()

## Storage and Persistence

The Storage service provides a key-value storage system for persisting data.

```mermaid
classDiagram
    class StorageStub {
        +clear()
        +use(name, cryptor, **kwargs)
        +remove(name)
    }
    
    class StorageOpStub {
        +delete(key)
        +exists(key)
        +get(key, default)
        +set(key, value)
        +setex(key, value, ttl)
        +setnx(key, value)
        +expire(key, ttl)
        +ttl(key)
    }
    
    class BaseCryptor {
        +encrypt(data)
        +decrypt(data)
    }
    
    class FernetCryptor {
        +encrypt(data)
        +decrypt(data)
    }
    
    StorageStub ..> StorageOpStub : creates
    StorageOpStub --> BaseCryptor : uses
    BaseCryptor <|-- FernetCryptor
```

Sources: [lamda/client.py:1334-1417](), [lamda/client.py:1420-1438](), [lamda/client.py:306-325]()

## Communication Layer

The LAMDA system relies on gRPC for client-server communication, providing a robust and efficient remote procedure call mechanism.

```mermaid
sequenceDiagram
    participant Client as Device class
    participant Stub as Service Stub
    participant RPC as gRPC
    participant Server as LAMDA Server
    
    Client->>Stub: Call method
    Stub->>RPC: Create request
    RPC->>Server: Send request
    Server->>Server: Process request
    Server->>RPC: Send response
    RPC->>Stub: Receive response
    Stub->>Client: Return result
```

Sources: [lamda/client.py:356-409]()

### Protocol Buffer Messages

The communication is based on Protocol Buffer messages defined in the proto files. Each service method accepts a request message and returns a response message.

```mermaid
classDiagram
    class Request {
        Various request parameters
    }
    
    class Response {
        Various response data
    }
    
    class ServiceStub {
        +methodName(Request) Response
    }
    
    ServiceStub --> Request : uses
    ServiceStub --> Response : returns
```

Sources: [lamda/rpc/services.proto:1-260]()

## Session Management

LAMDA supports session management to allow exclusive control of devices and handle concurrent client connections.

```mermaid
flowchart TB
    subgraph "Lock Service"
        LockStub["LockStub"]
    end
    
    subgraph "Lock Methods"
        acquire["acquire_lock(leaseTime)"]
        refresh["refresh_lock(leaseTime)"]
        release["release_lock()"]
        getToken["get_session_token()"]
    end
    
    LockStub -- "provides" --> acquire & refresh & release & getToken
    
    Device -- "uses" --> LockStub
```

Sources: [lamda/client.py:1882-1908](), [lamda/client.py:2424-2435]()

## Extension System

LAMDA is designed to be extensible, with mechanisms for adding custom functionality.

```mermaid
classDiagram
    class CustomOcrBackend {
        +__init__(*args, **kwargs)
        +ocr(image)
    }
    
    class OcrEngine {
        +__init__(service, *args, **kwargs)
        +ocr_paddleocr(image)
        +ocr_easyocr(image)
        +ocr_custom(image)
        +ocr(screenshot)
    }
    
    class OcrOperator {
        +__init__(device, elements, **kwargs)
        +exists()
        +click()
        +click_exists()
        +screenshot()
    }
    
    Device --> OcrEngine : uses
    Device --> OcrOperator : creates
    OcrEngine ..> CustomOcrBackend : can use
```

Sources: [lamda/client.py:299-303](), [lamda/client.py:2000-2121](), [lamda/client.py:2397-2416]()

## Integration with External Tools

LAMDA integrates with various external tools for enhanced functionality.

```mermaid
flowchart TB
    subgraph "LAMDA Core"
        Device["Device Class"]
    end
    
    subgraph "External Integrations"
        Frida["Frida"]
        MITM["MITM Proxy"]
        OpenVPN["OpenVPN"]
        ADB["ADB"]
    end
    
    Device -- "integrates with" --> Frida
    Device -- "controls" --> MITM
    Device -- "configures" --> OpenVPN
    Device -- "manages" --> ADB
```

Sources: [lamda/client.py:2170-2193](), [lamda/client.py:1717-1756](), [lamda/client.py:1543-1580]()

## Core Data Types

LAMDA defines several core data types for representing UI elements, coordinates, and other entities.

| Data Type | Description |
|-----------|-------------|
| Selector | Represents a query for finding UI elements |
| Point | Represents a coordinate point on the screen |
| Bound | Represents a rectangular area on the screen |
| TouchSequence | Represents a sequence of touch actions |
| TouchAction | Represents a single touch action (down, move, up, wait) |

Sources: [lamda/client.py:198-297]()

---

# Page: Client API

# Client API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lamda/client.py](lamda/client.py)
- [setup.py](setup.py)

</details>



The LAMDA Client API provides a comprehensive Python interface for interacting with Android devices. This API allows you to automate UI interactions, manage applications, manipulate files, configure network settings, and more. This document describes the core components and functionality of the Client API, which serves as the primary means for communicating with the LAMDA server running on Android devices.

For information about UI Automation specifically, see [UI Automation](#3.2). For details on application management, see [Application Management](#3.3).

## 1. Architecture Overview

The Client API follows a structured architecture where the `Device` class serves as the central entry point for all interactions, providing access to various specialized services.

```mermaid
classDiagram
    class "Device" {
        +__init__(host, port, certificate, session)
        +stub(module)
        +session
        +frida
        +setup_ocr_backend()
    }
    
    "Device" --> "UiAutomatorStub"
    "Device" --> "ApplicationStub"
    "Device" --> "FileStub"
    "Device" --> "ProxyStub"
    "Device" --> "ShellStub"
    "Device" --> "StatusStub"
    "Device" --> "SettingsStub"
    "Device" --> "LockStub"
    "Device" --> "WifiStub"
    "Device" --> "SelinuxPolicyStub"
    "Device" --> "StorageStub"
    "Device" --> "UtilStub"
    "Device" --> "DebugStub"
    
    class "UiAutomatorStub" {
        +click()
        +swipe()
        +screenshot()
        +dump_window_hierarchy()
        +__call__()
    }
    
    class "ApplicationStub" {
        +current_application()
        +install_local_file()
        +enumerate_all_pkg_names()
        +__call__()
    }
    
    "UiAutomatorStub" --> "ObjectUiAutomatorOpStub"
    "ApplicationStub" --> "ApplicationOpStub"
```

Sources: [lamda/client.py:2123-2436]()

## 2. Connection and Setup

### 2.1 Establishing a Connection

To start using the LAMDA Client API, you first need to establish a connection with an Android device running the LAMDA server. This is done by creating an instance of the `Device` class:

```python
from lamda import Device

# Connect to a device
device = Device("192.168.1.100", port=65000)

# Connect with SSL certificate (secure connection)
device = Device("192.168.1.100", port=65000, certificate="path/to/cert.pem")

# Use with statement to acquire device lock
with Device("192.168.1.100") as device:
    # The device is locked for exclusive use within this block
    pass
```

Sources: [lamda/client.py:2123-2436]()

### 2.2 Communication Protocol

The Client API uses gRPC for communication with the LAMDA server, providing a secure and efficient communication channel.

```mermaid
sequenceDiagram
    participant "Client" as client
    participant "Device" as device
    participant "gRPC Channel" as grpc
    participant "Service Stub" as stub
    participant "LAMDA Server" as server

    client->>device: Create Device instance
    device->>grpc: Establish channel
    note over device,grpc: With interceptors for handling<br>metadata, exceptions, logging
    client->>device: Call method (e.g., screenshot())
    device->>stub: Access appropriate stub
    stub->>server: Send gRPC request
    server-->>stub: Return gRPC response
    stub-->>device: Process response
    device-->>client: Return result
```

Sources: [lamda/client.py:356-408](), [lamda/client.py:2123-2169]()

## 3. Core API Components

### 3.1 Device Class

The `Device` class is the primary entry point for all LAMDA operations. It manages the connection to the LAMDA server and provides access to all service stubs.

Key methods:

| Method | Description |
|--------|-------------|
| `stub(module)` | Gets a service stub for the specified module |
| `screenshot(quality)` | Takes a screenshot of the device |
| `click(point)` | Clicks at the specified coordinates |
| `swipe(A, B, step)` | Swipes from point A to point B |
| `application(applicationId)` | Returns an application interface |
| `execute_script(script)` | Executes a shell script on the device |
| `upload_file(src, dest)` | Uploads a file to the device |
| `download_file(src, dest)` | Downloads a file from the device |

Sources: [lamda/client.py:2123-2436]()

### 3.2 Service Stubs

Service stubs provide specialized functionality for different aspects of device interaction:

| Stub | Purpose |
|------|---------|
| `UiAutomatorStub` | UI interaction and automation |
| `ApplicationStub` | App installation, launching, and management |
| `FileStub` | File operations (upload, download, delete) |
| `ShellStub` | Execute shell commands and scripts |
| `ProxyStub` | Configure network proxies and VPN |
| `SettingsStub` | Change system settings |
| `StatusStub` | Get device status information |
| `WifiStub` | Configure and monitor WiFi connections |
| `LockStub` | Handle device locking for exclusive access |
| `SelinuxPolicyStub` | Configure SELinux policies |

Sources: [lamda/client.py:780-1997]()

## 4. UI Automation

UI automation is facilitated through the UiAutomator service, which provides methods for interacting with UI elements on the device.

### 4.1 Selectors

Selectors are used to identify UI elements by their attributes:

```python
# Create a selector for an element with text "Login"
login_button = device(text="Login")

# Create a selector with multiple criteria
element = device(text="Settings", resourceId="com.android.settings:id/title")

# Find by description
element = device(description="Open navigation drawer")

# Combine selectors
element = device(text="Home").child(resourceId="com.example.app:id/icon")
```

Sources: [lamda/client.py:293-296](), [lamda/client.py:411-584]()

### 4.2 UI Operations

Once a UI element is selected, you can perform various operations on it:

```python
# Click on an element
device(text="Login").click()

# Check if element exists
if device(text="Error").exists():
    print("Error occurred")

# Get text from element
text = device(resourceId="com.example.app:id/message").get_text()

# Input text
device(resourceId="com.example.app:id/input").set_text("Hello, world!")

# Scroll to make an element visible
device(scrollable=True).scroll_to(device(text="Settings"))
```

```mermaid
flowchart TD
    s["Selector"] -->|"click()"| c["Click element"]
    s -->|"exists()"| e["Check existence"]
    s -->|"get_text()"| t["Get text"]
    s -->|"set_text()"| i["Input text"]
    s -->|"wait_for_exists()"| w["Wait for element"]
    s -->|"drag_to()"| d["Drag element"]
    s -->|"swipe()"| sw["Swipe on element"]
    s -->|"screenshot()"| sc["Take screenshot of element"]
```

Sources: [lamda/client.py:411-777]()

## 5. Application Management

The Application service allows you to install, launch, stop, and manage Android applications.

### 5.1 Application Operations

```python
# Get the current foreground application
current_app = device.current_application()
print(f"Current application: {current_app.applicationId}")

# Get a reference to an application
app = device.application("com.example.app")

# Install an application
device.install_local_file("/sdcard/Download/app.apk")

# Start an application
app.start()

# Stop an application
app.stop()

# Uninstall an application
app.uninstall()

# Grant a permission
app.grant("android.permission.CAMERA")

# Revoke a permission
app.revoke("android.permission.CAMERA")
```

Sources: [lamda/client.py:1071-1276](), [lamda/client.py:1279-1331]()

### 5.2 Application Scripts

The Client API supports attaching scripts to applications for more advanced interactions:

```python
# Attach a script to an application
script = """
Java.perform(function() {
    console.log("Script is running!");
});
"""
app.attach_script(script)

# Call methods in the attached script
result = app.some_exported_function("arg1", "arg2")
```

Sources: [lamda/client.py:1223-1276](), [lamda/client.py:1048-1068]()

## 6. File Operations

The File service provides methods for uploading, downloading, and managing files on the device.

```python
# Upload a file
device.upload_file("local_file.txt", "/sdcard/remote_file.txt")

# Download a file
device.download_file("/sdcard/remote_file.txt", "local_copy.txt")

# Delete a file
device.delete_file("/sdcard/remote_file.txt")

# Change file permissions
device.file_chmod("/sdcard/script.sh", 0o755)

# Get file information
file_info = device.file_stat("/sdcard/data.txt")
print(f"Size: {file_info.size}, Modified: {file_info.mtime}")
```

Sources: [lamda/client.py:1817-1879]()

## 7. Network Features

The Proxy service enables configuration of network traffic interception and routing.

### 7.1 Proxy Configuration

```python
# Configure and start a global proxy
proxy_profile = GproxyProfile(
    type=GproxyType.TYPE_HTTP,
    host="192.168.1.10",
    port=8080
)
device.start_gproxy(proxy_profile)

# Stop the proxy
device.stop_gproxy()
```

### 7.2 OpenVPN Configuration

```python
# Configure and start OpenVPN
vpn_profile = OpenVPNProfile(
    config="client\ndev tun\nproto udp\n...",
    auth=OpenVPNAuth.AUTH_NONE
)
device.start_openvpn(vpn_profile)

# Stop OpenVPN
device.stop_openvpn()
```

Sources: [lamda/client.py:1717-1755]()

## 8. Other Key Features

### 8.1 Shell Command Execution

```python
# Execute a shell command
result = device.execute_script("ls -la /sdcard/")
print(f"Output: {result.stdout}")

# Execute a background script
task_id = device.execute_background_script("sleep 10; echo 'Done'")

# Check if background script is finished
is_done = device.is_background_script_finished(task_id)
```

Sources: [lamda/client.py:1625-1656]()

### 8.2 System Settings

```python
# Get a system setting
wifi_on = device.stub("Settings").get_global("wifi_on")

# Change a system setting
device.stub("Settings").put_global("wifi_on", "1")
```

Sources: [lamda/client.py:1583-1622]()

### 8.3 OCR Integration

The Client API supports Optical Character Recognition (OCR) for text detection in the UI:

```python
# Set up OCR backend
device.setup_ocr_backend("paddleocr", lang="en")

# Find text on screen
text_element = device.ocr(text="Login")
if text_element.exists():
    text_element.click()
```

Sources: [lamda/client.py:1999-2121](), [lamda/client.py:2397-2416]()

### 8.4 Touch Recording and Replay

```python
# Record a touch sequence
sequence = device.record_touch()

# Save the sequence to a file
sequence.save("touch_sequence.bin")

# Load a sequence from a file
sequence = TouchSequence()
TouchSequence.load(sequence, "touch_sequence.bin")

# Replay the sequence
device.perform_touch(sequence)
```

Sources: [lamda/client.py:106-147](), [lamda/client.py:1469-1482]()

## 9. Extending with Custom Functionality

The LAMDA Client API is designed to be extended with custom functionality:

```mermaid
flowchart LR
    subgraph "Core Client API"
        d["Device"]
        ss["Service Stubs"]
    end
    
    subgraph "Extensions"
        ocr["OCR Engine"]
        frida["Frida Integration"]
        touch["Touch Recording/Replay"]
        custom["Custom Implementations"]
    end
    
    d --> ss
    d --> ocr
    d --> frida
    d --> touch
    d --> custom
    
    custom --> |"Implement"| backend["CustomOcrBackend"]
    custom --> |"Implement"| cryptor["BaseCryptor"]
```

You can implement your own OCR backend by extending the `CustomOcrBackend` class or create custom encryption handlers by extending `BaseCryptor`.

Sources: [lamda/client.py:299-310](), [lamda/client.py:306-325]()

## 10. Error Handling

The Client API includes special exception handling that converts remote exceptions into local ones:

```mermaid
sequenceDiagram
    participant "Client" as client
    participant "Interceptor" as interceptor
    participant "Server" as server
    
    client->>server: Make API call
    server-->>interceptor: Return with error metadata
    interceptor->>interceptor: Parse exception info
    interceptor->>client: Raise equivalent local exception
```

Common exceptions include:

| Exception | Description |
|-----------|-------------|
| `UiObjectNotFoundException` | UI element not found |
| `InvalidArgumentError` | Invalid argument provided |
| `DuplicateEntryError` | Entry already exists |
| `IllegalStateException` | Operation invalid in current state |
| `UnHandledException` | Unknown or unhandled exception |

Sources: [lamda/client.py:386-408]()

## 11. Best Practices

When using the LAMDA Client API, consider these best practices:

1. **Use device locking**: Use the `with` statement to ensure exclusive access to the device
2. **Handle UI waits**: Always use `wait_for_exists()` to ensure UI elements are available before interacting with them
3. **Clean up resources**: Stop proxies, VPNs, and release locks when done
4. **Error handling**: Implement proper exception handling to make automation scripts robust
5. **Logging**: Enable debug logging when developing with `device.set_debug_log_enabled(True)`

## 12. Dependencies

The Client API depends on the following Python packages:

| Package | Purpose |
|---------|---------|
| `grpcio`, `grpcio-tools` | gRPC communication |
| `cryptography` | Security features |
| `msgpack` | Binary data serialization |
| `frida` (optional) | Dynamic instrumentation |

Sources: [setup.py:15-29]()

## 13. Thread Safety

The LAMDA Client API is not inherently thread-safe. When using it in multi-threaded applications, consider the following:

1. Create separate `Device` instances for each thread
2. Use the device locking mechanism to ensure exclusive access
3. Be careful when sharing data between threads

By following these guidelines, you can effectively use the LAMDA Client API to automate and test Android applications, perform UI interactions, manage files, and configure network settings.

---

# Page: UI Automation

# UI Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/activity_jump.py](examples/activity_jump.py)
- [examples/search_in_taobao.py](examples/search_in_taobao.py)
- [extensions/README.md](extensions/README.md)
- [extensions/firerpa.py](extensions/firerpa.py)
- [lamda/client.py](lamda/client.py)
- [lamda/rpc/uiautomator.proto](lamda/rpc/uiautomator.proto)
- [tools/debugimage.py](tools/debugimage.py)
- [tools/magisk/module.prop](tools/magisk/module.prop)

</details>



## Purpose and Scope

This document provides a comprehensive guide to automating UI interactions on Android devices using the LAMDA framework. It covers UI element selection, interaction methods, gesture simulation, and advanced UI automation techniques. For information about application management, including installation and permissions, see [Application Management](#3.3).

## Overview

The UI Automation component enables interaction with Android device screens similar to how a user would manually operate a device. It uses Android's accessibility services and UiAutomator2 framework to locate elements, perform actions, and monitor screen changes.

Sources: [lamda/client.py:780-1046]()

## Core Components

### UI Automation Architecture

```mermaid
graph TD
    subgraph "Client Side"
        A["Python Client"]
        B["Device Object"]
        C["UiAutomatorStub"]
        D["ObjectUiAutomatorOpStub"]
    end
    
    subgraph "Communication Layer"
        E["gRPC Protocol"]
    end
    
    subgraph "Server Side"
        F["LAMDA Server"]
        G["UIAutomator Service"]
        H["Accessibility Services"]
    end
    
    A --> B
    B --> C
    C --> E
    E --> F
    F --> G
    G --> H
    C -. "creates" .-> D
    
    classDef default stroke-width:1px
```

Sources: [lamda/client.py:780-1046]()

### Element Selection Workflow

```mermaid
flowchart LR
    A["Start"] --> B["Create Device Object"]
    B --> C["Create Selector"]
    C --> D{"Element\nFound?"}
    D -- "Yes" --> E["Perform Actions\non Element"]
    D -- "No" --> F["Wait, Retry or\nModify Selector"]
    F --> C
    
    classDef default stroke-width:1px
```

Sources: [lamda/client.py:296-296](), [lamda/client.py:412-566]()

## Selectors

Selectors are the primary mechanism for identifying UI elements on the screen. LAMDA provides a flexible selector system that can match elements by various attributes.

### Creating Selectors

The basic syntax for creating a selector:

```python
# Simple selector examples
d(text="Login")                    # Match by exact text
d(textContains="Log")              # Match by text substring
d(resourceId="com.example:id/btn") # Match by resource ID
d(className="android.widget.Button") # Match by class name
```

Sources: [lamda/client.py:296-296](), [lamda/client.py:412-566]()

### Selector Attributes

| Attribute | Description | Example |
|-----------|-------------|---------|
| `text` | Exact text of the element | `d(text="Login")` |
| `textContains` | Element contains this text | `d(textContains="Log")` |
| `textMatches` | Text matches regex pattern | `d(textMatches="Log.*")` |
| `textStartsWith` | Text starts with string | `d(textStartsWith="Log")` |
| `resourceId` | Element's resource ID | `d(resourceId="com.example:id/login_button")` |
| `className` | Element's class name | `d(className="android.widget.Button")` |
| `description` | Element's content description | `d(description="Login button")` |
| `descriptionContains` | Description contains text | `d(descriptionContains="Login")` |
| `packageName` | Application package name | `d(packageName="com.example.app")` |
| `enabled` | Element is enabled | `d(enabled=True)` |
| `clickable` | Element is clickable | `d(clickable=True)` |
| `longClickable` | Element can be long-clicked | `d(longClickable=True)` |
| `scrollable` | Element is scrollable | `d(scrollable=True)` |
| `instance` | Nth instance of the element | `d(text="Button").instance(2)` |

Sources: [lamda/rpc/uiautomator.proto:407-437](), [lamda/client.py:412-566]()

### Combining Selectors

Multiple attributes can be combined to create more specific selectors:

```python
# Match an enabled, clickable button with text "Login"
d(text="Login", className="android.widget.Button", enabled=True, clickable=True)

# Match a scrollable list in the settings app
d(scrollable=True, packageName="com.android.settings")
```

Sources: [lamda/client.py:412-566]()

### Hierarchical Selectors

You can navigate the UI hierarchy with child and sibling selectors:

```python
# Find a button that is a child of a layout
d(className="android.widget.LinearLayout").child(text="Submit")

# Find an element that is a sibling of another element
d(text="Username").sibling(className="android.widget.EditText")
```

Sources: [lamda/client.py:425-441]()

## Basic UI Interactions

### Element Actions

```mermaid
classDiagram
    class "ObjectUiAutomatorOpStub" {
        +click()
        +long_click()
        +set_text(text)
        +clear_text_field()
        +get_text()
        +drag_to(target)
        +wait_for_exists(timeout)
        +wait_until_gone(timeout)
        +exists()
        +info()
    }
    
    class "Selector" {
        +text: String
        +resourceId: String
        +className: String
        +description: String
        +textContains: String
        +enabled: Boolean
        +clickable: Boolean
        +scrollable: Boolean
    }
    
    "ObjectUiAutomatorOpStub" -- "Selector" : uses
    
    classDef default stroke-width:1px
```

Sources: [lamda/client.py:412-566](), [lamda/client.py:474-490]()

#### Clicking Elements

```python
# Click on an element
d(text="Login").click()

# Click if exists (doesn't raise exception if element not found)
d(text="Skip").click_exists()

# Long click
d(text="Settings").long_click()

# Click on a specific corner of an element
d(text="Image").click(corner=Corner.COR_TOPLEFT)
```

Sources: [lamda/client.py:474-490](), [lamda/client.py:490-497]()

#### Text Operations

```python
# Set text in an input field
d(resourceId="com.example:id/username").set_text("user123")

# Clear text field
d(resourceId="com.example:id/username").clear_text_field()

# Get text from an element
text = d(resourceId="com.example:id/message").get_text()
```

Sources: [lamda/client.py:452-473]()

#### Wait Operations

```python
# Wait for an element to appear (timeout in milliseconds)
d(text="Loading").wait_for_exists(10000)

# Wait for an element to disappear
d(text="Loading").wait_until_gone(10000)

# Check if element exists
if d(text="Error").exists():
    print("Error occurred")
```

Sources: [lamda/client.py:599-614]()

## Screen-Level Interactions

Beyond element-specific actions, LAMDA provides screen-level interactions.

### Touch Actions

```python
# Click at specific coordinates
d.click(Point(x=500, y=700))

# Swipe from one point to another
d.swipe(Point(x=500, y=1000), Point(x=500, y=200))

# Drag from one point to another (slower than swipe)
d.drag(Point(x=500, y=700), Point(x=700, y=700))

# Multi-point swipe
d.swipe_points(Point(x=100, y=100), Point(x=300, y=300), Point(x=500, y=100))
```

Sources: [lamda/client.py:893-920]()

### System-Level Interactions

```python
# Open notification panel
d.open_notification()

# Open quick settings
d.open_quick_settings()

# Press a hardware or virtual key
d.press_key(Key.KEY_HOME)
d.press_key(Key.KEY_BACK)

# Press a specific keycode
d.press_keycode(KeyCode.KEYCODE_ENTER)

# Set device orientation
d.set_orientation(Orientation.ORIEN_LEFT)
```

Sources: [lamda/client.py:921-933](), [lamda/client.py:1006-1020](), [lamda/client.py:993-1005]()

## Gestures and Complex Interactions

### Scroll and Fling Operations

```mermaid
flowchart LR
    A["Find Scrollable\nElement"] --> B["Select Scroll\nOperation"]
    B --> C1["scroll_from_top_to_bottom"]
    B --> C2["scroll_from_bottom_to_top"]
    B --> C3["scroll_from_left_to_right"]
    B --> C4["scroll_from_right_to_left"]
    B --> D["scroll_to(target)"]
    B --> E1["fling operations"]
    
    classDef default stroke-width:1px
```

Sources: [lamda/client.py:738-777](), [lamda/client.py:650-711]()

```python
# Scroll down (from bottom to top)
d(scrollable=True).scroll_from_bottom_to_top(steps=10)

# Scroll until an element is found
d(scrollable=True).scroll_to(d(text="Settings"))

# Fling gesture (faster than scroll)
d(scrollable=True).fling_from_bottom_to_top()

# Scroll to end of list
d(scrollable=True).scroll_from_bottom_to_top_to_end(max_swipes=10, step=20)
```

Sources: [lamda/client.py:714-777]()

### Multi-touch Gestures

```python
# Pinch out (zoom in)
d(resourceId="com.example:id/image_view").pinch_out(percent=100)

# Pinch in (zoom out)
d(resourceId="com.example:id/image_view").pinch_in(percent=50)
```

Sources: [lamda/client.py:624-639]()

### Custom Touch Sequences

Using the TouchBuilder to create complex multi-touch gestures:

```python
# Create a custom touch sequence
builder = TouchBuilder()
builder.down(x=100, y=100, track=0)  # First finger down
builder.down(x=400, y=100, track=1)  # Second finger down
builder.wait(200)  # Wait 200ms
builder.move(x=100, y=200, track=0)  # Move first finger
builder.move(x=400, y=200, track=1)  # Move second finger
builder.wait(200)
builder.up(track=0)  # First finger up
builder.up(track=1)  # Second finger up

# Execute the sequence
touch_sequence = builder.build()
d.execute_touch_sequence(touch_sequence)
```

Sources: [lamda/client.py:333-353]()

## Screen Analysis

### Taking Screenshots

```python
# Take a full screen screenshot
screenshot = d.take_screenshot(quality=90)  # Returns BytesIO object
screenshot.save("screen.jpg")

# Take a screenshot of a specific element
element_screenshot = d(resourceId="com.example:id/image").take_screenshot(quality=90)
element_screenshot.save("element.jpg")
```

Sources: [lamda/client.py:1021-1030](), [lamda/client.py:442-451]()

### Dumping Window Hierarchy

```python
# Get the XML representation of the current UI
hierarchy = d.dump_window_hierarchy()
with open("hierarchy.xml", "wb") as f:
    f.write(hierarchy.getvalue())
```

Sources: [lamda/client.py:1031-1037]()

### Finding Images on Screen

```python
# Find an image on screen
with open("target_image.png", "rb") as f:
    image_data = f.read()

bounds = d.find_similar_image(
    data=image_data,
    threshold=0.8,
    method=FindImageMethod.FIM_TEMPLATE
)

# Click on the found image
if bounds:
    center = bounds[0].center
    d.click(center)
```

Sources: [lamda/client.py:974-992](), [tools/debugimage.py:1-48]()

## UI Watchers

UI Watchers monitor the screen for specific conditions and perform actions when those conditions are met.

```python
# Register a watcher that clicks "Allow" when a permission dialog appears
d.register_click_target_selector_watcher(
    "permission_watcher",
    [d(text="Allow permissions?")],
    d(text="Allow")
)

# Enable the watcher
d.set_watcher_enabled("permission_watcher", True)

# Check if the watcher was triggered
count = d.get_watcher_triggered_count("permission_watcher")
print(f"Watcher triggered {count} times")

# Remove the watcher when no longer needed
d.remove_watcher("permission_watcher")
```

Sources: [lamda/client.py:783-892]()

## Advanced Features

### Clipboard Operations

```python
# Set clipboard content
d.set_clipboard("Text to copy")

# Get clipboard content (may not work on Android 10+)
clipboard_text = d.get_clipboard()
```

Sources: [lamda/client.py:957-969]()

### Toast Messages

```python
# Get the last toast message shown on screen
toast = d.get_last_toast()
print(f"Toast from {toast.package}: {toast.message}")
```

Sources: [lamda/client.py:881-886]()

### Device Information

```python
# Get device information
info = d.device_info()
print(f"Display: {info.displayWidth}x{info.displayHeight}")
print(f"Current app: {info.currentPackageName}")
```

Sources: [lamda/client.py:784-789](), [lamda/rpc/uiautomator.proto:439-451]()

## AI-Driven UI Automation

LAMDA includes AI-powered UI automation through the FireRPA extension, which can interpret natural language commands and execute them on the device.

```mermaid
sequenceDiagram
    participant "User" as U
    participant "FireRPA MCP Extension" as F
    participant "LAMDA Device" as D
    participant "Android UI" as A
    
    U->>F: Send natural language command
    F->>F: Process using AI prompt
    F->>D: Call appropriate UI methods
    D->>A: Execute UI actions
    A-->>D: Return results
    D-->>F: Return action status
    F-->>U: Provide execution results
    
    classDef default stroke-width:1px
```

Sources: [extensions/firerpa.py:16-204]()

### Available FireRPA UI Methods

| Method | Description |
|--------|-------------|
| `click_by_text(text)` | Click element with exact text |
| `click_by_text_contains(substring)` | Click element containing text |
| `click_by_text_matches(regex)` | Click element with text matching regex |
| `click_by_description(text)` | Click element with exact description |
| `click_by_resource_id(resource_id)` | Click element with specific resource ID |
| `set_text_by_resource_id(resource_id, text)` | Set text in input field by resource ID |
| `set_text_by_class_name(class_name, text)` | Set text in input field by class name |
| `click(pointX, pointY)` | Click at specific coordinates |
| `swipe(fromX, fromY, toX, toY)` | Swipe between coordinates |
| `drag(fromX, fromY, toX, toY)` | Drag between coordinates |

Sources: [extensions/firerpa.py:132-167]()

## Best Practices

1. **Use descriptive selectors**: Prefer using `resourceId` or unique text/description attributes over positional selectors.

2. **Handle waiting properly**: Always use appropriate wait methods (`wait_for_exists`, `wait_until_gone`) to handle dynamic content.

3. **Error handling**: Implement proper exception handling for UI operations that might fail.

4. **Use hierarchical selectors**: When dealing with complex UIs, use child/sibling relationships to precisely locate elements.

5. **Optimize performance**: Use `click_exists()` instead of checking existence and then clicking in separate operations.

6. **Verify results**: After performing an action, verify the expected state change has occurred.

7. **Use UI watchers for common dialogs**: Implement watchers for handling common system dialogs to make scripts more resilient.

Sources: [examples/search_in_taobao.py:1-51](), [lamda/client.py:412-566]()

## Example Usage Patterns

### Basic App Interaction Pattern

```python
from lamda.client import *

# Connect to device
d = Device("localhost")

# Launch an application
d.application("com.example.app").start()

# Wait for app to fully load
d(text="Welcome").wait_for_exists(10000)

# Interact with elements
d(resourceId="com.example.app:id/username").set_text("user123")
d(resourceId="com.example.app:id/password").set_text("password123")
d(text="Login").click()

# Wait for operation to complete
d(text="Dashboard").wait_for_exists(10000)
```

Sources: [examples/search_in_taobao.py:1-51]()

### Working with Lists

```python
# Find a scrollable list
list_view = d(className="android.widget.ListView", scrollable=True)

# Scroll until finding an item
list_view.scroll_to(d(text="Settings"))

# Or scroll a few times and check for item
for _ in range(5):
    if d(text="Settings").exists():
        d(text="Settings").click()
        break
    list_view.scroll_from_bottom_to_top(step=10)
```

Sources: [lamda/client.py:640-649]()

## Troubleshooting

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Element not found | Check if it's in a scrollable container and use `scroll_to()` |
| Text input doesn't work | Try clicking the field first, then use `set_text()` |
| Action times out | Increase the timeout value in wait operations |
| Gestures not working | Verify coordinates are within screen bounds |
| Wrong element selected | Make selector more specific with multiple attributes |

Sources: [lamda/client.py:599-614](), [lamda/client.py:738-777]()

---

# Page: Application Management

# Application Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lamda/client.py](lamda/client.py)
- [lamda/rpc/application.proto](lamda/rpc/application.proto)

</details>



This page documents LAMDA's Application Management component, which enables programmatic control over Android applications. This includes installing/uninstalling applications, controlling their lifecycle, managing permissions, and injecting code into applications for customized behavior.

For UI automation capabilities, see [UI Automation](#3.2).

## 1. Overview

The Application Management subsystem provides a comprehensive set of tools for controlling applications on Android devices. It acts as a bridge between the LAMDA client API and the device's application management functionality.

```mermaid
flowchart TD
    subgraph "Client Side"
        Device["Device class"]
        AppStub["ApplicationStub"]
        AppOpStub["ApplicationOpStub"]
    end
    
    subgraph "RPC Layer"
        gRPC["gRPC Channel"]
    end
    
    subgraph "Server Side"
        AppService["Application Service"]
        PackageManager["Android PackageManager"]
        ActivityManager["Android ActivityManager"]
    end
    
    Device -->|"creates"| AppStub
    AppStub -->|"returns"| AppOpStub
    AppStub -->|"sends requests"| gRPC
    AppOpStub -->|"sends requests"| gRPC
    gRPC -->|"forwards requests"| AppService
    AppService -->|"interacts with"| PackageManager
    AppService -->|"interacts with"| ActivityManager
```

Sources: [lamda/client.py:1071-1198](). [lamda/client.py:1279-1331](), [lamda/client.py:2124-2436]()

## 2. Key Components

The Application Management subsystem consists of three main components:

```mermaid
classDiagram
    class Device {
        +application(applicationId, user) ApplicationOpStub
        +current_application() ApplicationOpStub
        +enumerate_all_pkg_names() List[string]
        +enumerate_running_processes() List[ApplicationProcess]
        +get_last_activities(count) List[dict]
        +start_activity(**activity) bool
        +install_local_file(path) ApplicationInfo
    }
    
    class ApplicationStub {
        +current_application() ApplicationOpStub
        +get_application_by_name(name) ApplicationOpStub
        +enumerate_running_processes() List[ApplicationProcess]
        +enumerate_all_pkg_names() List[string]
        +get_last_activities(count) List[dict]
        +start_activity(**activity) bool
        +install_local_file(path) ApplicationInfo
        +__call__(applicationId, user) ApplicationOpStub
    }
    
    class ApplicationOpStub {
        +is_foreground() bool
        +permissions() List[string]
        +grant(permission, mode) bool
        +revoke(permission) bool
        +query_launch_activity() dict
        +is_permission_granted(permission) bool
        +clear_cache() bool
        +reset() bool
        +start() bool
        +stop() bool
        +info() ApplicationInfo
        +uninstall() bool
        +enable() bool
        +disable() bool
        +add_to_doze_mode_whitelist() bool
        +remove_from_doze_mode_whitelist() bool
        +is_installed() bool
        +attach_script(script, runtime, emit, encode, spawn, standup) bool
        +detach_script() bool
        +is_attached_script() bool
        +is_script_alive() bool
    }
    
    Device --> ApplicationStub : uses
    ApplicationStub --> ApplicationOpStub : creates
```

Sources: [lamda/client.py:1071-1198](). [lamda/client.py:1279-1331](), [lamda/client.py:2124-2436]()

## 3. Application Lifecycle Management

### 3.1 Installing and Uninstalling Applications

LAMDA provides functionality to install applications from local files on the device and uninstall them.

```mermaid
sequenceDiagram
    participant Client as "LAMDA Client"
    participant Device as "Device"
    participant AppStub as "ApplicationStub"
    participant Server as "LAMDA Server"
    participant PackageManager as "Android PackageManager"
    
    Note over Client,PackageManager: Installation Flow
    Client->>Device: install_local_file("/path/to/app.apk")
    Device->>AppStub: install_local_file("/path/to/app.apk")
    AppStub->>Server: installFromLocalFile(path="/path/to/app.apk")
    Server->>PackageManager: installPackage()
    PackageManager-->>Server: result
    Server-->>AppStub: ApplicationInfo
    AppStub-->>Device: ApplicationInfo
    Device-->>Client: ApplicationInfo
    
    Note over Client,PackageManager: Uninstallation Flow
    Client->>Device: application("com.example.app").uninstall()
    Device->>AppStub: __call__("com.example.app")
    AppStub->>Server: uninstallApplication(name="com.example.app")
    Server->>PackageManager: uninstallPackage()
    PackageManager-->>Server: result
    Server-->>AppStub: Boolean
    AppStub-->>Device: bool
    Device-->>Client: bool
```

Example usage:

```python
# Install an APK that's already on the device
device.install_local_file("/sdcard/Download/example.apk")

# Uninstall an application
device.application("com.example.app").uninstall()
```

Sources: [lamda/client.py:1175-1182](), [lamda/client.py:1322-1329]()

### 3.2 Starting and Stopping Applications

LAMDA allows you to start and stop applications programmatically.

Table: Application Lifecycle Methods

| Method | Description | Returns |
|--------|-------------|---------|
| `application(applicationId).start()` | Launches the application | Boolean |
| `application(applicationId).stop()` | Stops the application | Boolean |
| `application(applicationId).is_foreground()` | Checks if the application is currently in the foreground | Boolean |
| `current_application()` | Gets the application that is currently in the foreground | ApplicationOpStub |

Example usage:

```python
# Start an application
device.application("com.example.app").start()

# Stop an application
device.application("com.example.app").stop()

# Check if an application is in the foreground
is_foreground = device.application("com.example.app").is_foreground()

# Get the current foreground application
current_app = device.current_application()
print(f"Current app: {current_app.applicationId}")
```

Sources: [lamda/client.py:1083-1090](), [lamda/client.py:1151-1166]()

### 3.3 Enabling and Disabling Applications

Applications can be enabled or disabled. Disabling an application makes it invisible in the launcher.

```python
# Enable an application
device.application("com.example.app").enable()

# Disable an application
device.application("com.example.app").disable()
```

Sources: [lamda/client.py:1183-1194]()

### 3.4 Power Management

LAMDA provides methods to add or remove applications from the device's power-saving (doze mode) whitelist.

```python
# Add an application to the doze mode whitelist
device.application("com.example.app").add_to_doze_mode_whitelist()

# Remove an application from the doze mode whitelist
device.application("com.example.app").remove_from_doze_mode_whitelist()
```

Sources: [lamda/client.py:1199-1214]()

## 4. Permission Management

Android applications require permissions to access certain device features. LAMDA provides methods to view, grant, and revoke these permissions.

```mermaid
sequenceDiagram
    participant Client as "LAMDA Client"
    participant AppOpStub as "ApplicationOpStub"
    participant Server as "LAMDA Server"
    participant PermManager as "Android PermissionManager"
    
    Client->>AppOpStub: permissions()
    AppOpStub->>Server: getPermissions(name="com.example.app")
    Server->>PermManager: getPackagePermissions()
    PermManager-->>Server: permissions list
    Server-->>AppOpStub: ApplicationPermissions
    AppOpStub-->>Client: List[string]
    
    Client->>AppOpStub: grant("android.permission.CAMERA", GRANT_ALLOW)
    AppOpStub->>Server: grantPermission(name="com.example.app", permission="android.permission.CAMERA", mode=GRANT_ALLOW)
    Server->>PermManager: grantPermission()
    PermManager-->>Server: result
    Server-->>AppOpStub: Boolean
    AppOpStub-->>Client: bool
    
    Client->>AppOpStub: revoke("android.permission.CAMERA")
    AppOpStub->>Server: revokePermission(name="com.example.app", permission="android.permission.CAMERA")
    Server->>PermManager: revokePermission()
    PermManager-->>Server: result
    Server-->>AppOpStub: Boolean
    AppOpStub-->>Client: bool
```

Example usage:

```python
# Get all permissions for an application
permissions = device.application("com.example.app").permissions()
print(f"App permissions: {permissions}")

# Grant a permission to an application
device.application("com.example.app").grant("android.permission.CAMERA")

# Revoke a permission from an application
device.application("com.example.app").revoke("android.permission.CAMERA")

# Check if a permission is granted
is_granted = device.application("com.example.app").is_permission_granted("android.permission.CAMERA")
```

Sources: [lamda/client.py:1092-1134](), [lamda/rpc/application.proto:10-14]()

## 5. Application Information

LAMDA provides methods to get detailed information about applications, list all applications, and list running processes.

### 5.1 Getting Application Information

```python
# Get information about an application
app_info = device.application("com.example.app").info()
print(f"App version: {app_info.versionName}")
print(f"App data directory: {app_info.dataDir}")
```

The `ApplicationInfo` object contains fields such as:

Table: ApplicationInfo Fields

| Field | Description |
|-------|-------------|
| packageName | The package name of the application |
| uid | The user ID under which the application runs |
| enabled | Whether the application is enabled |
| processName | The name of the process in which the application runs |
| sourceDir | The directory where the application is installed |
| dataDir | The directory where the application stores its data |
| versionCode | The internal version code of the application |
| versionName | The user-visible version name of the application |
| activity | The current/last activity of the application |

Sources: [lamda/client.py:1167-1174](), [lamda/rpc/application.proto:68-82]()

### 5.2 Listing Applications and Processes

```python
# List all package names on the device
pkg_names = device.enumerate_all_pkg_names()
print(f"Number of installed apps: {len(pkg_names)}")

# List all running processes
processes = device.enumerate_running_processes()
for process in processes:
    print(f"Process: {process.processName}, PID: {process.pid}")
```

Sources: [lamda/client.py:1298-1304](), [lamda/rpc/application.proto:84-97]()

## 6. Activity Management

Activities are the individual screens in Android applications. LAMDA provides methods to start activities and retrieve information about current and recent activities.

### 6.1 Starting Activities

```python
# Start an activity by specifying package and component
device.start_activity(
    package="com.example.app",
    component="com.example.app.MainActivity"
)

# Start an activity with extras
device.start_activity(
    package="com.example.app",
    component="com.example.app.DetailActivity",
    extras={
        "item_id": 12345,
        "show_details": True
    }
)
```

Sources: [lamda/client.py:1312-1321](), [lamda/rpc/application.proto:34-45]()

### 6.2 Getting Recent Activities

```python
# Get the last 3 activities
recent_activities = device.get_last_activities(count=3)
for activity in recent_activities:
    print(f"Activity: {activity['component']}, Package: {activity['package']}")
```

Sources: [lamda/client.py:1305-1311](), [lamda/rpc/application.proto:47-62]()

## 7. Script Injection

LAMDA's Application Management provides powerful functionality to inject scripts into applications for dynamic manipulation and monitoring.

```mermaid
flowchart LR
    subgraph "Client Side"
        Client["LAMDA Client"]
        AppOpStub["ApplicationOpStub"]
        AppScriptRpcInt["AppScriptRpcInterface"]
    end
    
    subgraph "Server Side"
        LAMDAServer["LAMDA Server"]
        Frida["Frida/Script Injection"]
    end
    
    subgraph "Application"
        HookedApp["Hooked Application"]
        InjectedScript["Injected Script"]
    end
    
    Client -->|"attach_script()"| AppOpStub
    AppOpStub -->|"attachScript()"| LAMDAServer
    LAMDAServer -->|"injects into"| Frida
    Frida -->|"instruments"| HookedApp
    Frida -->|"loads"| InjectedScript
    InjectedScript -->|"runs inside"| HookedApp
    
    Client -->|"app.method_name()"| AppScriptRpcInt
    AppScriptRpcInt -->|"callScript()"| LAMDAServer
    LAMDAServer -->|"communicates with"| InjectedScript
    InjectedScript -->|"returns result"| LAMDAServer
    LAMDAServer -->|"returns result"| AppScriptRpcInt
    AppScriptRpcInt -->|"returns result"| Client
```

### 7.1 Attaching Scripts

Scripts can be attached to applications to extend their functionality or monitor their behavior. LAMDA supports different script runtimes.

```python
# Attach a script to an application
script_code = """
// JavaScript code to be injected
rpc.exports = {
    getAppInfo: function() {
        return {
            version: Java.use("android.os.Build$VERSION").RELEASE.value,
            time: new Date().toString()
        };
    }
};
"""

device.application("com.example.app").attach_script(
    script=script_code,
    runtime=ScriptRuntime.RUNTIME_QJS,  # Use QuickJS runtime
    spawn=False,  # Attach to already-running app
    standup=5     # Wait 5 seconds for script to load
)
```

Sources: [lamda/client.py:1223-1243](), [lamda/rpc/application.proto:21-24](), [lamda/rpc/application.proto:99-108]()

### 7.2 Interacting with Injected Scripts

Once a script is attached, you can call exported functions within the script.

```python
# Call a function exposed by the injected script
app = device.application("com.example.app")
result = app.getAppInfo()  # This calls the getAppInfo() function in the injected script
print(f"App info: {result}")
```

When you call a method on the `ApplicationOpStub` instance that doesn't exist as a native method, LAMDA routes the call to the injected script using the `AppScriptRpcInterface`.

Sources: [lamda/client.py:1048-1068](), [lamda/client.py:1271-1276](), [lamda/rpc/application.proto:110-119]()

### 7.3 Managing Script Lifecycle

```python
# Check if a script is attached
if device.application("com.example.app").is_attached_script():
    print("Script is attached")

# Check if the attached script is running
if device.application("com.example.app").is_script_alive():
    print("Script is alive")

# Detach the script
device.application("com.example.app").detach_script()
```

Sources: [lamda/client.py:1244-1270]()

## 8. Example Use Cases

### 8.1 Install, Configure, and Run an Application

```python
# Install the application
device.install_local_file("/sdcard/Download/example.apk")

# Grant necessary permissions
app = device.application("com.example.app")
app.grant("android.permission.CAMERA")
app.grant("android.permission.ACCESS_FINE_LOCATION")

# Add to doze mode whitelist to prevent sleep restrictions
app.add_to_doze_mode_whitelist()

# Start the application
app.start()

# Start a specific activity with parameters
device.start_activity(
    package="com.example.app",
    component="com.example.app.MainActivity",
    extras={"mode": "testing"}
)
```

### 8.2 Monitoring and Debugging

```python
# Attach a monitoring script
script = """
rpc.exports = {
    getNetworkRequests: function() {
        // JavaScript code to monitor network requests
        let requests = [];
        Java.perform(function() {
            // Hook URL connection classes
            Java.use("java.net.URL").openConnection.implementation = function() {
                let url = this.toString();
                requests.push({url: url, time: new Date().toString()});
                return this.openConnection();
            };
        });
        return requests;
    }
};
"""

# Attach the script
app = device.application("com.example.app")
app.attach_script(script)

# Interact with the app using UI automation...

# Get the collected network requests
network_requests = app.getNetworkRequests()
print(f"Network requests: {network_requests}")
```

### 8.3 Application Management in Automated Testing

```python
# Clean state before test
app = device.application("com.example.app")
if app.is_installed():
    app.uninstall()

# Install fresh version
device.install_local_file("/sdcard/Download/example.apk")

# Prepare app state
app.grant("android.permission.CAMERA")
app.start()

# Reset between test cases
app.clear_cache()  # Clear the cache but keep data
# Or for a complete reset:
app.reset()  # Reset all app data

# Clean up after tests
app.stop()
```

## 9. Conclusion

The Application Management component of LAMDA provides powerful tools for programmatically controlling Android applications. From installing and uninstalling applications to managing their lifecycle, permissions, and even injecting custom code, this component enables sophisticated automation and testing scenarios.

Application Management works closely with other LAMDA components such as UI Automation to provide a comprehensive solution for Android test automation and reverse engineering.

Sources: [lamda/client.py:1071-1331](), [lamda/rpc/application.proto:1-119]()

---

# Page: Network Features

# Network Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lamda/client.py](lamda/client.py)
- [lamda/rpc/policy.proto](lamda/rpc/policy.proto)
- [lamda/rpc/proxy.proto](lamda/rpc/proxy.proto)
- [lamda/rpc/settings.proto](lamda/rpc/settings.proto)
- [lamda/rpc/shell.proto](lamda/rpc/shell.proto)
- [lamda/rpc/status.proto](lamda/rpc/status.proto)
- [lamda/rpc/types.proto](lamda/rpc/types.proto)
- [tools/globalmitm/Dockerfile](tools/globalmitm/Dockerfile)
- [tools/globalmitm/entry](tools/globalmitm/entry)

</details>



This page documents the network-related features of the LAMDA framework. These features enable users to configure, intercept, modify, and analyze network traffic on Android devices. For detailed information about the MITM proxy specifically, see [MITM Proxy](#4.1).

## Overview

LAMDA provides several network capabilities that allow for extensive control over an Android device's network connections:

- Global proxy configuration
- OpenVPN integration
- MITM (Man-in-the-Middle) proxy
- DNS proxying via DNS2SOCKS
- SOCKS5 and HTTP proxy support

These features are essential for security testing, network debugging, and automating tests that require specific network configurations.

```mermaid
graph TD
    Client["Client Application"] --> LAMDA["LAMDA Python SDK"]
    LAMDA --> ProxyStub["ProxyStub"]
    
    subgraph NetworkFeatures["Network Features"]
        ProxyStub --> MITM["MITM Proxy"]
        ProxyStub --> OpenVPN["OpenVPN"]
        ProxyStub --> GProxy["Global Proxy"]
        ProxyStub --> SOCKS5["SOCKS5 Proxy"]
        SOCKS5 --> DNS2SOCKS["DNS2SOCKS"]
    end
    
    MITM --> AndroidApp["Android App"]
    OpenVPN --> AndroidApp
    GProxy --> AndroidApp
    DNS2SOCKS --> AndroidApp
    
    AndroidApp --> Internet["Internet"]
```

Sources: [lamda/client.py:67-81](), [lamda/rpc/proxy.proto:10-88]()

## Network Component Architecture

The network features are implemented as part of LAMDA's client-server architecture. The `Device` class provides access to a `ProxyStub` which handles all network-related configurations:

```mermaid
classDiagram
    class Device {
        +proxy: ProxyStub
    }
    
    class ProxyStub {
        +configure_global_proxy(GproxyProfile)
        +configure_openvpn(OpenVPNProfile)
        +start_mitm_proxy()
        +stop_mitm_proxy()
    }
    
    class GproxyProfile {
        +type: GproxyType
        +host: string
        +port: uint32
        +nameserver: string
        +bypass_local_subnet: bool
        +drop_udp: bool
        +udp_proxy: bool
        +dns_proxy: bool
    }
    
    class OpenVPNProfile {
        +proto: OpenVPNProto
        +host: string
        +port: uint32
        +cipher: OpenVPNCipher
        +ca: string
        +cert: string
        +key: string
        +tls_encryption: OpenVPNEncryption
        +tls_key_direction: OpenVPNKeyDirection
        +login: string
        +password: string
    }
    
    class GproxyType {
        SOCKS5
        HTTP_CONNECT
        HTTP_RELAY
    }
    
    class OpenVPNProto {
        TCP
        UDP
    }
    
    Device --> ProxyStub
    ProxyStub --> GproxyProfile
    ProxyStub --> OpenVPNProfile
    GproxyProfile --> GproxyType
    OpenVPNProfile --> OpenVPNProto
```

Sources: [lamda/client.py:224-225](), [lamda/rpc/proxy.proto:16-88]()

## Global Proxy Configuration

LAMDA allows configuring a global proxy for the Android device, which can route all network traffic through a specified proxy server.

### Supported Proxy Types

The framework supports three types of proxies via the `GproxyType` enum:

| Proxy Type | Description |
| ---------- | ----------- |
| SOCKS5 | Standard SOCKS5 protocol |
| HTTP_CONNECT | HTTP proxying using CONNECT method |
| HTTP_RELAY | HTTP proxying using direct relay |

### Configuration Properties

The `GproxyProfile` (alias for `GproxyConfigRequest`) allows detailed configuration of the proxy:

| Property | Type | Description |
| -------- | ---- | ----------- |
| type | GproxyType | Proxy protocol type |
| host | string | Proxy server hostname or IP |
| port | uint32 | Proxy server port |
| nameserver | string | DNS server to use |
| login | string | Username for authentication |
| password | string | Password for authentication |
| bypass_local_subnet | bool | Whether to bypass proxy for local addresses |
| drop_udp | bool | Whether to drop UDP traffic |
| udp_proxy | bool | Whether to proxy UDP traffic |
| dns_proxy | bool | Whether to proxy DNS requests |

### Network Flow for Global Proxy

When a global proxy is configured, all traffic from applications is routed through the proxy server:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Device as "Device"
    participant ProxyStub as "ProxyStub"
    participant Android as "Android System"
    participant App as "Android App"
    participant Internet as "Internet"
    
    Client->>Device: device.proxy.configure_global_proxy(profile)
    Device->>ProxyStub: configureGlobalProxy(req)
    ProxyStub->>Android: Configure system proxy
    
    App->>Android: Network request
    Android->>Internet: Proxied request
    Internet->>Android: Response
    Android->>App: Forwarded response
```

Sources: [lamda/rpc/proxy.proto:10-28](), [tools/globalmitm/entry:11-45]()

## OpenVPN Integration

LAMDA includes comprehensive OpenVPN support for routing device traffic through a VPN connection.

### OpenVPN Features

The `OpenVPNProfile` (alias for `OpenVPNConfigRequest`) class provides configuration options for OpenVPN:

| Property | Type | Description |
| -------- | ---- | ----------- |
| all_traffic | bool | Whether to route all traffic through VPN |
| proto | OpenVPNProto | TCP or UDP protocol |
| host | string | VPN server hostname or IP |
| port | uint32 | VPN server port |
| cipher | OpenVPNCipher | Encryption cipher |
| ca | string | CA certificate PEM data |
| cert | string | Client certificate PEM data |
| key | string | Client private key PEM data |
| tls_encryption | OpenVPNEncryption | TLS encryption mode |
| tls_key_direction | OpenVPNKeyDirection | TLS key direction |
| tls_key | string | TLS key data |
| auth | OpenVPNAuth | Authentication algorithm |
| login | string | Username for authentication |
| password | string | Password for authentication |

### Supported Encryption Options

OpenVPN supports various encryption ciphers and authentication methods:

| Option Type | Available Values |
| ----------- | ---------------- |
| OpenVPNCipher | AES_128_GCM, AES_256_GCM, CHACHA20_POLY1305, AES_128_CBC, AES_256_CBC |
| OpenVPNAuth | SHA1, SHA224, SHA256, SHA384, SHA512, RIPEMD160, RSA_SHA1, RSA_SHA224, RSA_SHA256, RSA_SHA384, RSA_SHA512, RSA_RIPEMD160 |
| OpenVPNEncryption | TLS_NONE, TLS_AUTH, TLS_CRYPT, TLS_CRYPT_V2 |
| OpenVPNProto | TCP, UDP |
| OpenVPNKeyDirection | KEY_DIRECTION_NONE, KEY_DIRECTION_0, KEY_DIRECTION_1 |

Sources: [lamda/rpc/proxy.proto:30-88]()

## MITM Proxy

LAMDA integrates a Man-in-the-Middle proxy for intercepting, inspecting, and modifying HTTP/HTTPS traffic.

### Global MITM Architecture

The Global MITM proxy implementation combines several tools to provide comprehensive traffic interception:

```mermaid
graph TD
    Client["Client"] --> Device["Device"]
    Device --> ProxyStub["ProxyStub"]
    
    subgraph Server["LAMDA Server"]
        ProxyStub --> GlobalMITM["Global MITM"]
        GlobalMITM --> GOST["GOST Proxy"]
        GlobalMITM --> DNS2SOCKS["DNS2SOCKS"]
    end
    
    subgraph AndroidSystem["Android System"]
        GOST --> SystemProxy["System Proxy Settings"]
        DNS2SOCKS --> SystemDNS["System DNS Settings"]
    end
    
    SystemProxy --> AppTraffic["Application Traffic"]
    SystemDNS --> DNSQueries["DNS Queries"]
    
    AppTraffic --> Internet["Internet"]
    DNSQueries --> Internet
```

### MITM Implementation Components

The MITM implementation consists of:

1. **GOST Proxy**: A versatile proxy server supporting multiple protocols
2. **DNS2SOCKS**: A utility for DNS resolution through SOCKS proxies
3. **Entry Script**: Manages the setup and configuration of proxy components

The Docker-based implementation provides a portable and consistent environment for the MITM proxy.

Sources: [tools/globalmitm/Dockerfile:1-30](), [tools/globalmitm/entry:1-52]()

### Key Features of the MITM Proxy

| Feature | Description |
| ------- | ----------- |
| HTTP/HTTPS Interception | Intercept and inspect encrypted traffic |
| Upstream Proxying | Chain with other proxies (SOCKS5, HTTP) |
| DNS Proxying | Resolve DNS through proxy for complete traffic capture |
| Web Interface | Browser-based UI for traffic inspection |
| Traffic Modification | Modify requests and responses on-the-fly |

## DNS Proxying via DNS2SOCKS

LAMDA includes DNS2SOCKS, a utility that resolves DNS queries through a SOCKS proxy. This is essential for complete traffic capture and ensuring that DNS leaks don't bypass the proxy setup.

### DNS2SOCKS Implementation

The DNS2SOCKS component is:
1. Compiled from C source during Docker build
2. Configured to listen on a random high port
3. Linked to the SOCKS5 or HTTP proxy for upstream resolution

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant DNS as "DNS2SOCKS"
    participant SOCKS as "SOCKS5 Proxy"
    participant DNSServer as "DNS Server (8.8.8.8)"
    
    App->>DNS: DNS Query (domain.com?)
    DNS->>SOCKS: Forward via SOCKS
    SOCKS->>DNSServer: DNS Query
    DNSServer->>SOCKS: DNS Response
    SOCKS->>DNS: Response via SOCKS
    DNS->>App: DNS Response (IP address)
```

Sources: [tools/globalmitm/Dockerfile:19-22](), [tools/globalmitm/entry:16-33]()

## Using Network Features in Code

The following examples demonstrate how to use LAMDA's network features in your code:

### Configuring Global Proxy

```python
from lamda import Device, GproxyProfile, GproxyType

# Connect to device
device = Device("192.168.1.100:5566")

# Configure SOCKS5 proxy
proxy_profile = GproxyProfile(
    type=GproxyType.SOCKS5,
    host="proxy.example.com",
    port=1080,
    nameserver="8.8.8.8",
    bypass_local_subnet=True,
    dns_proxy=True
)
device.proxy.configure_global_proxy(proxy_profile)

# Later, disable the proxy
device.proxy.disable_global_proxy()
```

### Setting Up OpenVPN

```python
from lamda import Device, OpenVPNProfile, OpenVPNProto, OpenVPNCipher

# Connect to device
device = Device("192.168.1.100:5566")

# Configure OpenVPN
vpn_profile = OpenVPNProfile(
    proto=OpenVPNProto.UDP,
    host="vpn.example.com",
    port=1194,
    cipher=OpenVPNCipher.AES_256_GCM,
    ca="-----BEGIN CERTIFICATE-----\n...",
    login="username",
    password="password",
    all_traffic=True
)
device.proxy.configure_openvpn(vpn_profile)

# Later, disable VPN
device.proxy.disable_openvpn()
```

Sources: [lamda/client.py:67-105](), [lamda/rpc/proxy.proto:16-88]()

## Network Tools Integration

LAMDA integrates several open-source network tools to provide its network features:

| Tool | Purpose | Integration |
| ---- | ------- | ----------- |
| GOST | Multi-protocol proxy server | Used for proxy chaining and protocol conversion |
| DNS2SOCKS | DNS over SOCKS resolver | Provides DNS resolution through proxies |
| mitmproxy | HTTP/HTTPS interception | Core of the MITM proxy functionality |

These tools are packaged in a Docker container for easy deployment and management.

Sources: [tools/globalmitm/Dockerfile:1-30]()

## Integration with LAMDA Architecture

The network features are fully integrated with the LAMDA client-server architecture:

1. **Client-side**: The Python SDK provides a clean API for configuring network features
2. **Transport**: gRPC is used for secure communication between client and server
3. **Server-side**: Network configurations are applied to the Android system

This integration allows for seamless control of network features from your automation scripts.

Sources: [lamda/client.py:67-105]()

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/README.md](tools/README.md)
- [tools/requirements.txt](tools/requirements.txt)
- [tools/startmitm.py](tools/startmitm.py)

</details>



This page provides an overview of the supporting tools and utilities that enhance LAMDA's functionality for Android automation, testing, and security analysis. These tools extend LAMDA's core capabilities by providing additional features for network traffic manipulation, dynamic code instrumentation, remote access, and multi-device management.

For detailed information about specific tools, see the dedicated pages for [MITM Proxy](#4.1), [Frida Integration](#4.2), [SSH and Remote Access](#4.3), [OpenVPN Configuration](#4.4), and [Device Farm](#4.5).

## Overview of Tools Ecosystem

LAMDA integrates with various tools to create a comprehensive Android automation and analysis platform. The following diagram illustrates the relationship between these tools and the LAMDA core system:

```mermaid
graph TB
    subgraph "LAMDA Core"
        Client[("LAMDA Client API")]
        Server[("LAMDA Server")]
        RPC[("gRPC Layer")]
    end
    
    subgraph "Networking Tools"
        MITM[("MITM Proxy")]
        OpenVPN[("OpenVPN")]
        SOCKS[("SOCKS5 Proxy")]
        DNS[("DNS2SOCKS")]
    end
    
    subgraph "Instrumentation"
        Frida[("Frida")]
        UI[("UI Automator")]
    end
    
    subgraph "Remote Access"
        SSH[("SSH Access")]
        SCP[("SCP File Transfer")]
    end
    
    subgraph "Multi-device"
        Farm[("Device Farm")]
    end
    
    Client --- RPC
    RPC --- Server
    
    Server --- MITM
    Server --- OpenVPN
    Server --- SOCKS
    Server --- DNS
    Server --- Frida
    Server --- UI
    Server --- SSH
    Server --- SCP
    
    Client --- Farm
    Farm --- Server
```

Sources: [tools/startmitm.py:1-289]()

## Network Traffic Interception and Analysis

LAMDA offers robust capabilities for intercepting, analyzing, and modifying network traffic between Android applications and the internet.

### MITM Proxy Integration

The MITM (Man-In-The-Middle) Proxy is a key component for HTTP/HTTPS traffic analysis in LAMDA. It provides:

- HTTP and HTTPS traffic interception
- Traffic viewing and modification
- Certificate management
- Authentication-protected proxy access
- Support for DNS over HTTPS (DoH)

The MITM Proxy can be configured to work in different modes, including regular proxy mode or with upstream proxies.

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant Proxy as "LAMDA MITM Proxy"
    participant CA as "Certificate Authority"
    participant Internet as "Internet"
    
    Note over App,Proxy: Setup Phase
    Proxy->>CA: Generate certificates
    Proxy->>App: Install CA certificate
    
    Note over App,Internet: Traffic Flow
    App->>Proxy: HTTP/HTTPS request
    Proxy->>Internet: Forward request
    Internet->>Proxy: Return response
    Proxy->>App: Modified response
    
    Note over Proxy: Can inspect and modify<br>all traffic in transit
```

The MITM Proxy can be started using the `startmitm.py` script, which handles:
- Certificate installation on the Android device
- Proxy configuration via LAMDA's `GproxyProfile`
- Option to target specific applications or all device traffic
- DNS configuration for complete traffic capture

Sources: [tools/startmitm.py:20-36](), [tools/startmitm.py:180-288]()

### Network Configuration Components

The network tools within LAMDA work together to provide flexible traffic routing options:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| MITM Proxy | HTTP/HTTPS interception | Via `startmitm.py` script |
| Global Proxy | Device-wide proxy settings | Via `GproxyProfile` |
| SOCKS5 Proxy | Protocol-agnostic tunneling | For applications that don't support HTTP proxies |
| DNS2SOCKS | DNS request tunneling | Routes DNS through SOCKS when using `--dns` flag |
| OpenVPN | Secure VPN tunneling | For routing all device traffic |

Sources: [tools/startmitm.py:96-104](), [tools/startmitm.py:226-228]()

## Dynamic Instrumentation with Frida

LAMDA integrates with Frida to provide dynamic code instrumentation capabilities that allow for runtime analysis and modification of Android applications.

```mermaid
graph TD
    subgraph "Frida Integration"
        FridaClient[("Frida Client")]
        FridaServer[("Frida Server")]
        Scripts[("JavaScript Scripts")]
    end
    
    subgraph "LAMDA System"
        Server[("LAMDA Server")]
        API[("LAMDA Python API")]
    end
    
    subgraph "Target"
        App[("Android Application")]
    end
    
    API-->Server
    Server-->FridaClient
    FridaClient-->Scripts
    Scripts-->FridaServer
    FridaServer-->App
```

Frida integration enables:
- Runtime function hooking
- Memory manipulation
- Java and native code instrumentation
- Bypassing security checks
- API monitoring and analysis

For detailed documentation on using Frida with LAMDA, see [Frida Integration](#4.2).

## Remote Access Capabilities

LAMDA provides secure remote access to connected Android devices through SSH and SCP protocols. This allows for:

- Remote shell access to the Android device
- Secure file transfers between host and device
- Script execution on the device
- Port forwarding for accessing device services

These capabilities are especially useful in automated testing environments or when working with remote device farms.

## Multi-Device Management with Device Farm

The Device Farm functionality allows managing and controlling multiple Android devices simultaneously. This enables:

- Parallel test execution
- Load distribution
- Device pooling and allocation

```mermaid
graph TB
    subgraph "Device Farm Management"
        Controller[("Farm Controller")]
        Scheduler[("Task Scheduler")]
        Reporter[("Results Reporter")]
    end
    
    subgraph "Devices"
        Device1[("Device 1")]
        Device2[("Device 2")]
        Device3[("Device 3")]
        DeviceN[("Device N")]
    end
    
    Controller-->Scheduler
    Scheduler-->Device1
    Scheduler-->Device2
    Scheduler-->Device3
    Scheduler-->DeviceN
    Device1-->Reporter
    Device2-->Reporter
    Device3-->Reporter
    DeviceN-->Reporter
    Reporter-->Controller
```

For more information about setting up and using the Device Farm functionality, see [Device Farm](#4.5).

## Configuration and Requirements

The LAMDA tools have specific dependencies that need to be installed for proper operation:

```
mitmproxy>=9.0.0,<=10.2.0
dnspython
httpx[socks]<0.28.0
packaging
Pillow
```

Sources: [tools/requirements.txt:1-5]()

These dependencies can be installed using pip:

```
pip install -r tools/requirements.txt
```

## Common Use Cases

The tools and utilities in LAMDA enable several common use cases:

1. **Security Testing**: Using MITM Proxy to inspect API calls and Frida to bypass certificate pinning
2. **App Automation**: Combining UI Automation with network traffic monitoring
3. **Performance Analysis**: Monitoring network traffic patterns during automated testing
4. **Reverse Engineering**: Using Frida to understand app behavior and extract algorithms
5. **Scalable Testing**: Running tests across multiple devices using Device Farm

## Conclusion

LAMDA's tools and utilities form a comprehensive ecosystem for Android device automation, testing, and security analysis. By integrating with established tools like MITM Proxy and Frida, LAMDA provides powerful capabilities that go beyond basic UI automation.

The modular architecture allows for using these tools independently or in combination, enabling complex workflows for app testing, network analysis, and reverse engineering tasks.

For detailed documentation on specific tools, see the individual pages linked in the introduction.

---

# Page: MITM Proxy

# MITM Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/globalmitm/DNS2SOCKS.c](tools/globalmitm/DNS2SOCKS.c)
- [tools/globalmitm/Dockerfile](tools/globalmitm/Dockerfile)
- [tools/globalmitm/entry](tools/globalmitm/entry)
- [tools/startmitm.py](tools/startmitm.py)

</details>



## Purpose and Scope

This document describes the MITM (Man-in-the-Middle) Proxy functionality within the LAMDA framework, which enables the interception, analysis, and manipulation of HTTP/HTTPS traffic from Android applications. The MITM Proxy component allows for transparent inspection of encrypted traffic by acting as an intermediary between the Android device and destination servers.

For information about other network features like OpenVPN configuration, see [OpenVPN Configuration](#4.4), or for general network capabilities, see [Network Features](#3.4).

## Architecture Overview

### MITM Proxy in LAMDA Ecosystem

```mermaid
flowchart TD
    subgraph "LAMDA Client"
        SDK["Python SDK"]
        Device["Device Class"]
    end

    subgraph "LAMDA Server"
        GProxy["Global Proxy Manager"]
        CertMgr["Certificate Manager"]
    end

    subgraph "MITM Components"
        Mitmweb["mitmweb Interface"]
        MITMCore["mitmproxy Core"]
        Addons["Custom Addons"]
    end

    subgraph "Android Device"
        Apps["Android Apps"]
        SystemCerts["System Certificates"]
        ProxySettings["System Proxy Settings"]
    end

    Device -- "install_ca_certificate()" --> CertMgr
    Device -- "start_gproxy()" --> GProxy
    CertMgr -- "Install CA" --> SystemCerts
    GProxy -- "Configure Proxy" --> ProxySettings
    ProxySettings -- "Route Traffic" --> MITMCore
    MITMCore -- "Intercept & Analyze" --> Apps
    MITMCore -- "Web Interface" --> Mitmweb
    Apps -- "HTTP/HTTPS Requests" --> MITMCore
    MITMCore -- "Modified Requests" --> Internet["Internet"]
```

Sources: [tools/startmitm.py:1-289]()

### Data Flow Architecture

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant Proxy as "LAMDA Proxy"
    participant MITM as "mitmproxy"
    participant Web as "Web Interface"
    participant Dest as "Destination Server"
    
    Note over App,Dest: All HTTPS traffic is decrypted, inspected, then re-encrypted
    
    App->>Proxy: HTTP/HTTPS Request
    Proxy->>MITM: Forward Request
    MITM->>Web: Display Request (Real-time)
    MITM->>Dest: Forward (possibly modified) Request
    Dest->>MITM: Response
    MITM->>Web: Display Response (Real-time)
    MITM->>Proxy: Forward Response
    Proxy->>App: Response
```

Sources: [tools/startmitm.py:240-264]()

## Core Components

### Certificate Management

The MITM Proxy requires a trusted CA certificate to be installed on the Android device to intercept HTTPS traffic. LAMDA automates this process by:

1. Generating the necessary mitmproxy CA certificate
2. Installing it on the device using the `install_ca_certificate()` method
3. Managing the certificate lifecycle (installation/removal)

```mermaid
flowchart LR
    subgraph "Certificate Setup"
        CertStore["CertStore.from_store()"]
        CAPath["ca = join(DIR, 'mitmproxy-ca-cert.pem')"]
        InstallCA["d.install_ca_certificate(ca)"]
        UninstallCA["d.uninstall_ca_certificate(ca)"]
    end

    CertStore --> CAPath
    CAPath --> InstallCA
    CAPath --> UninstallCA
```

Sources: [tools/startmitm.py:235-242](), [tools/startmitm.py:45-46]()

### Global Proxy Configuration

LAMDA uses a Global Proxy (`GproxyProfile`) to route all or selected app traffic through the MITM proxy:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `type` | Proxy type (HTTP_CONNECT) | `GproxyType.HTTP_CONNECT` |
| `nameserver` | DNS server | `1.1.1.1` or server address |
| `host` | Proxy host address | Determined automatically |
| `port` | Proxy port | Random port between 28080-58080 |
| `login` | Authentication username | Random generated |
| `password` | Authentication password | Random generated |
| `application` | Target application (optional) | None (all traffic) |
| `drop_udp` | Whether to drop UDP traffic | `True` |

Sources: [tools/startmitm.py:244-262]()

## Setup and Operation

### Basic Setup

The MITM proxy can be started using the `startmitm.py` tool. The tool handles:

1. Setting up the proxy server with appropriate configuration
2. Installing the necessary certificates
3. Configuring the device to route traffic through the proxy
4. Setting up cleanup handlers to restore normal operation when stopped

Basic usage pattern:

```
startmitm.py <device_address>[:<package_name>]
```

Sources: [tools/startmitm.py:166-175](), [tools/startmitm.py:190-228]()

### Configuration Options

The MITM proxy supports several configuration options:

| Option | Description |
|--------|-------------|
| `--mode` | Proxy mode (regular, upstream, etc.) |
| `--upstream` | Upstream proxy configuration |
| `--dns` | DNS server configuration |
| `--serial` | Target device serial number |
| `--web-port` | Web interface port |
| `--ssl-insecure` | Skip SSL verification |
| `--proxyauth` | Proxy authentication credentials |
| `CERTIFICATE` | Environment variable for SSL certificate path |
| `PROXYPORT` | Environment variable for proxy port |
| `LANIP` | Environment variable for LAN IP |

Sources: [tools/startmitm.py:179-196](), [tools/startmitm.py:265-280]()

## Advanced Features

### DNS Handling

The MITM proxy can handle various DNS configurations:

1. Regular DNS with direct resolution
2. DNS over HTTPS (DoH) proxying
3. Custom DNS servers through proxy

```mermaid
flowchart TD
    subgraph "DNS Handling"
        direction LR
        Regular["Regular DNS"]
        DoH["DNS over HTTPS (DoH)"]
        Upstream["Upstream DNS"]
        
        DNS["DNS Request"] --> Detection["DNS Type Detection"]
        Detection --> Regular
        Detection --> DoH
        Detection --> Upstream
        
        DoH --> DOHProxiedProtocol["DOHProxiedProtocol Class"]
        DOHProxiedProtocol --> DNSResponse["DNS Response"]
    end
```

Sources: [tools/startmitm.py:52-93](), [tools/startmitm.py:96-104]()

### Upstream Proxy Support

MITM proxy can be configured to forward traffic through another proxy:

```mermaid
flowchart LR
    subgraph "Upstream Proxy Configuration"
        direction LR
        URL["URL Parsing"]
        Extract["Extract Host/Port"]
        Auth["Extract Auth"]
        Mode["Set Upstream Mode"]
        
        Upstream["--upstream parameter"] --> URL
        URL --> Extract
        URL --> Auth
        Extract --> Mode
        Auth --> AuthParam["Add --upstream-auth"]
    end
```

Sources: [tools/startmitm.py:112-120]()

### Docker Container Support

The MITM proxy functionality can be containerized using Docker for portable deployment:

| Component | Purpose |
|-----------|---------|
| `Dockerfile` | Container definition with all dependencies |
| `entry` script | Entrypoint for container execution |
| `DNS2SOCKS` | Utility for DNS resolution through SOCKS proxy |
| Environment variables | Configuration through container environment |

Sources: [tools/globalmitm/Dockerfile:1-30](), [tools/globalmitm/entry:1-52]()

## Usage Examples

### Basic Traffic Capture

To capture all HTTP/HTTPS traffic from a device:

```
startmitm.py 192.168.1.100
```

For capturing traffic from a specific application:

```
startmitm.py 192.168.1.100:com.example.app
```

When using USB debugging:

```
startmitm.py 127.0.0.1
```

Sources: [tools/startmitm.py:190-202]()

### Using an Upstream Proxy

To route traffic through another proxy:

```
startmitm.py --upstream http://username:password@proxy.example.com:8080 192.168.1.100
```

The upstream proxy configuration requires specifying a DNS server:

```
startmitm.py --upstream http://proxy.example.com:8080 --dns https://dns.example.com/dns-query 192.168.1.100
```

Sources: [tools/startmitm.py:211-228]()

## Implementation Details

### Proxy Initialization Flow

The MITM proxy initialization follows this sequence:

1. Parse command line arguments and environment variables
2. Determine proxy and device configuration
3. Create device connection
4. Install CA certificate on device
5. Configure global proxy on device
6. Start mitmproxy/mitmweb process
7. Register cleanup handler

```mermaid
flowchart TD
    Start["Start"] --> Args["Parse Arguments"]
    Args --> Device["Create Device Instance"]
    Device --> CACert["Install CA Certificate"]
    CACert --> GProxy["Configure GproxyProfile"]
    GProxy --> StartProxy["Start MITM Proxy"]
    StartProxy --> Cleanup["Register Cleanup Handler"]
    Cleanup --> Running["Proxy Running"]
    
    Running -- "CTRL+C" --> CleanupHandler["Cleanup Handler"]
    CleanupHandler --> UninstallCA["Uninstall CA Certificate"]
    UninstallCA --> DisableProxy["Disable Proxy"]
    DisableProxy --> End["End"]
```

Sources: [tools/startmitm.py:232-288]()

### Connection Handling

The system supports different connection methods:

| Connection Type | Description | Configuration |
|-----------------|-------------|--------------|
| USB | Uses ADB forwarding for local connection | `usb = server in ("127.0.0.1", "::1")` |
| Network | Uses direct IP connection | Default if not USB |
| With Package | Only proxies specific app | `host, pkgName = host.split(":")` |
| Global | Proxies all device traffic | Default if no package specified |

Sources: [tools/startmitm.py:198-207](), [tools/startmitm.py:244-263]()

## Troubleshooting

### Common Issues

1. **Certificate Issues**: If HTTPS interception doesn't work, verify certificate installation using the device's security settings
2. **Connection Problems**: When using USB mode, ensure ADB forwarding is working correctly
3. **DNS Resolution Failures**: When using custom DNS, ensure the DNS server is accessible through the proxy

### Debugging Tips

- Enable verbose logging by examining the web interface
- Check the mitmproxy console for detailed traffic information
- Verify proxy settings on the device using `adb shell settings get global http_proxy`

Sources: [tools/startmitm.py:124-129]()

## Integration with LAMDA

The MITM Proxy is tightly integrated with the LAMDA framework, allowing for:

1. Programmatic control through the Python SDK
2. Automated setup and teardown during test execution
3. Integration with other network tools like OpenVPN

```mermaid
flowchart TD
    subgraph "LAMDA Python SDK"
        Device["Device Class"]
        Proxy["Proxy Methods"]
    end
    
    subgraph "MITM Integration"
        StartMITM["startmitm.py"]
        MITMWeb["mitmweb Interface"]
    end
    
    Device -- "install_ca_certificate()" --> StartMITM
    Device -- "start_gproxy()" --> StartMITM
    Device -- "stop_gproxy()" --> StartMITM
    StartMITM -- "Launch" --> MITMWeb
    MITMWeb -- "Access via browser" --> User["User/Tester"]
```

Sources: [tools/startmitm.py:33-36]()

---

# Page: Frida Integration

# Frida Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [lamda/client.py](lamda/client.py)
- [scripts/disable_flag_secure.yaml](scripts/disable_flag_secure.yaml)
- [scripts/disable_ssl_pinning_simple.yaml](scripts/disable_ssl_pinning_simple.yaml)
- [tools/adb_pubkey.py](tools/adb_pubkey.py)
- [tools/discover.py](tools/discover.py)
- [tools/fridarpc.py](tools/fridarpc.py)

</details>



This document details LAMDA's integration with Frida, a dynamic instrumentation toolkit that enables runtime manipulation of Android applications. The Frida integration provides capabilities for hooking methods, modifying application behavior, bypassing security controls, and analyzing application internals during execution.

For information about proxy services and network interception, see [MITM Proxy](#4.1).

## Overview

The LAMDA framework integrates with Frida to enable dynamic code instrumentation of Android applications. This integration allows users to:

- Inject custom JavaScript into running applications
- Hook and modify application methods
- Access internal application state
- Bypass security controls like certificate pinning
- Create two-way communication between scripts and the LAMDA client

Sources: [lamda/client.py:39-43](), [tools/fridarpc.py:1-33]()

## Architecture

```mermaid
flowchart TB
    subgraph "LAMDA Client"
        Client["Python Client"]
        FridaAPI["Frida Python API"]
        RPCInterface["AppScriptRpcInterface"]
    end
    
    subgraph "Communication Layer"
        gRPC["gRPC Channel"]
    end
    
    subgraph "LAMDA Server"
        Server["LAMDA Server"]
        FridaServer["Frida Server"]
    end
    
    subgraph "Android Application"
        App["Target Application"]
        FridaAgent["Frida Agent"]
        JSScript["JavaScript Hooks"]
    end
    
    Client --> FridaAPI
    Client --> RPCInterface
    RPCInterface --> gRPC
    gRPC --> Server
    Server --> FridaServer
    FridaServer --> FridaAgent
    FridaAgent --> JSScript
    JSScript --> App
    
    RPCInterface -.-> |"RPC Callbacks"| JSScript
```

This diagram shows how Frida is integrated into the LAMDA architecture. The LAMDA client communicates with the server via gRPC, which then uses Frida to inject JavaScript hooks into the target Android application. The AppScriptRpcInterface enables two-way communication between the client and the injected JavaScript.

Sources: [lamda/client.py:1048-1068](), [tools/fridarpc.py:1-33]()

## Script Injection Workflow

```mermaid
sequenceDiagram
    participant Client as LAMDA Client
    participant Server as LAMDA Server
    participant FridaServer as Frida Server
    participant App as Android Application
    
    Client->>Server: attach_script(script, standup, spawn)
    Server->>FridaServer: Inject script
    FridaServer->>App: Instrument application
    App-->>FridaServer: Execution continues with hooks
    App-->>Server: Script output/events
    Server-->>Client: Results
    
    Note over Client,App: For RPC communication
    Client->>Server: callScript(package, method, args)
    Server->>App: Execute method in script
    App-->>Server: Return results
    Server-->>Client: JSON response
```

This diagram illustrates the workflow of injecting a Frida script into an Android application and the subsequent communication flow between the client and the instrumented application.

Sources: [tools/fridarpc.py:26-32](), [lamda/client.py:1048-1068]()

## Core Components

### AppScriptRpcInterface

This class provides an interface for calling methods in Frida scripts injected into Android applications. It enables bidirectional communication between the LAMDA client and the JavaScript running inside the target application.

Key methods:
- `__call__`: Invokes a method in the injected JavaScript, passing arguments and receiving results

Sources: [lamda/client.py:1048-1068]()

### HookRpcRequest and HookRpcResponse

These protocol buffer messages handle communication between the LAMDA client and the Frida scripts running in the target application.

Sources: [lamda/client.py:267-268]()

### Script Configuration Format

LAMDA uses YAML files to configure Frida scripts for injection:

| Parameter | Description |
|-----------|-------------|
| enable | Whether the script is enabled |
| application | Target application package ID |
| version | Version of the target application |
| script | Base64-encoded JavaScript code |
| standup | Delay in seconds before injection |
| spawn | Whether to spawn the application |

Sources: [scripts/disable_flag_secure.yaml:1-9](), [scripts/disable_ssl_pinning_simple.yaml:1-9]()

## Using Frida Integration

### Command-line Tool

LAMDA provides a command-line tool (`fridarpc.py`) for injecting Frida scripts into Android applications:

```
python tools/fridarpc.py -d <device_ip> -a <package_id> -f <script_file> [-delay <seconds>] [-cert <certificate>]
```

Arguments:
- `-d`: IP address of the LAMDA service
- `-a`: Target application package ID
- `-f`: Path to the Frida script file
- `-delay`: Delay before attaching the script (default: 5 seconds)
- `-cert`: SSL certificate for connection (optional)

Sources: [tools/fridarpc.py:11-25]()

### Attaching Scripts in Python

To attach a Frida script to an application using the LAMDA Python client:

1. Connect to the LAMDA device
2. Get the application object
3. Detach any existing scripts (optional)
4. Attach the new script

Sources: [tools/fridarpc.py:26-32]()

### Calling JavaScript Methods from Python

Once a script is injected, you can call JavaScript methods defined in the script:

1. Get a reference to the script methods through the application object
2. Call the methods with the required arguments
3. Receive the results as Python objects

The RPC interface automatically handles serialization and deserialization of data between Python and JavaScript.

Sources: [lamda/client.py:1048-1068]()

## Example Scripts

LAMDA includes example Frida scripts for common tasks:

### Disabling FLAG_SECURE

This script bypasses Android's screen capture protection by hooking the `setFlags` method and removing the `FLAG_SECURE` flag:

Sources: [scripts/disable_flag_secure.yaml:1-9]()

### Disabling SSL Pinning

This script bypasses SSL certificate pinning by hooking the `checkServerTrusted` method and making it return without validation:

Sources: [scripts/disable_ssl_pinning_simple.yaml:1-9]()

## Script Runtime Environment

When a Frida script is injected into an application, it runs within the context of that application and has access to:

- All Java/Android APIs through Frida's Java bridging
- Native libraries and functions through Frida's NativeFunction
- Application-specific functionality and internal state

Scripts can monitor and alter the application's behavior at runtime, intercept method calls, modify arguments and return values, and access internal data.

Sources: [scripts/disable_flag_secure.yaml:1-9](), [scripts/disable_ssl_pinning_simple.yaml:1-9]()

## Technical Considerations

### Performance Impact

Extensive use of Frida for hooking can impact application performance, especially if many hooks are installed or if hooks are placed on frequently called methods.

### Compatibility

Frida's compatibility with different Android versions and device configurations may vary. Some anti-tampering measures in applications might detect and block Frida instrumentation.

### Security Implications

Using Frida to disable security features (like SSL pinning) is useful for analysis but should be done responsibly and only on applications you have permission to test.

## Troubleshooting

Common issues when working with Frida integration:

1. **Script injection failures**: Verify the application is running and accessible to Frida
2. **RPC communication errors**: Check for syntax errors in JavaScript code
3. **Anti-tampering detection**: Some applications actively detect and block Frida instrumentation

## Advanced Usage

For complex instrumentation needs, consider:

- Combining Frida scripts with LAMDA's UI automation
- Using Frida to assist with bypassing authentication
- Creating custom instrumentation for specific application behaviors
- Implementing monitors for sensitive API calls

By leveraging the Frida integration in LAMDA, you can gain powerful insights into application internals and modify application behavior for testing, analysis, and automation purposes.

---

# Page: SSH and Remote Access

# SSH and Remote Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/example_http_extension.py](extensions/example_http_extension.py)
- [extensions/example_mcp_extension.py](extensions/example_mcp_extension.py)
- [properties.local.example](properties.local.example)
- [tools/scp.sh](tools/scp.sh)
- [tools/ssh.sh](tools/ssh.sh)

</details>



This document details the SSH and remote access capabilities of the LAMDA framework, enabling secure connections to Android devices and facilitating file transfers. These features allow for headless operation, scripting, and remote administration of devices running the LAMDA server.

For network proxy configuration information, see [Network Features](#3.4) or [OpenVPN Configuration](#4.4).

## 1. SSH Service Overview

LAMDA provides an integrated SSH daemon service that allows secure shell access to the Android device. This service can be enabled through configuration settings and provides a standard SSH interface for command-line access.

```mermaid
flowchart TD
    A["Client Computer"] -->|"SSH (Port 65000)"| B["LAMDA Server"]
    B --> C["SSH Daemon Service"]
    C --> D["Android Device Shell"]
    
    subgraph "Authentication Methods"
    E["Default RSA Key"]
    F["Custom Certificate"]
    end
    
    E --> C
    F --> C
```

Sources: [properties.local.example:104-107](), [tools/ssh.sh]()

## 2. Configuring SSH Service

The SSH daemon service in LAMDA can be configured through the `properties.local` file. Below are the relevant configuration options:

```
# Whether to enable the service true | false
sshd.enable=true
```

By default, the SSH service listens on the same port as the LAMDA service (default: 65000).

### 2.1 Authentication

SSH connections are authenticated using RSA key-based authentication. LAMDA provides:

1. A default built-in RSA key (for convenience)
2. The option to use a custom certificate specified in the LAMDA configuration

When LAMDA is configured with a custom certificate (`cert` configuration), that certificate can also be used for SSH authentication.

```mermaid
sequenceDiagram
    participant Client as "SSH Client"
    participant Server as "LAMDA SSH Server"
    participant Shell as "Android Shell"
    
    Client->>Server: Connect with RSA key
    Server->>Server: Authenticate
    Server->>Shell: Establish shell session
    Client->>Shell: Execute commands
    Shell->>Client: Return command output
```

Sources: [properties.local.example:14-31](), [tools/ssh.sh:5-41]()

## 3. SSH Client Tools

LAMDA provides helper scripts to facilitate SSH and SCP connections to devices.

### 3.1 SSH Command Tool

The `ssh.sh` script simplifies connecting to LAMDA-enabled devices by handling authentication details:

| Parameter | Description | Default |
|-----------|-------------|---------|
| TARGET    | Hostname or IP address to connect to | localhost |
| PORT      | Port number for the SSH connection | 65000 |
| CERTIFICATE | Path to custom certificate file (optional) | Default built-in key |

Usage example:
```
# Connect to LAMDA on the default port
./tools/ssh.sh 192.168.1.100

# Connect with custom port
PORT=8022 ./tools/ssh.sh 192.168.1.100

# Execute remote command
./tools/ssh.sh 192.168.1.100 "ls -la /data/local/tmp"
```

Sources: [tools/ssh.sh]()

### 3.2 SCP File Transfer Tool

The `scp.sh` script enables secure file transfers to and from LAMDA-enabled devices:

| Parameter | Description | Default |
|-----------|-------------|---------|
| SOURCE    | Source file or directory path | - |
| DESTINATION | Destination path | - |
| PORT      | Port number for the SSH connection | 65000 |
| CERTIFICATE | Path to custom certificate file (optional) | Default built-in key |

Usage examples:
```
# Upload local file to device
./tools/scp.sh local_file.txt 192.168.1.100:/data/local/tmp/

# Download file from device
./tools/scp.sh 192.168.1.100:/data/local/tmp/remote_file.txt ./

# Transfer directory recursively
./tools/scp.sh -r local_directory/ 192.168.1.100:/data/local/tmp/
```

Sources: [tools/scp.sh]()

## 4. Additional Remote Access Features

Besides SSH, LAMDA offers several other remote access mechanisms that complement the SSH functionality.

### 4.1 Port Forwarding (frp)

The port forwarding service allows exposing the LAMDA service through a remote server, enabling access to devices behind NAT or firewalls.

| Configuration | Description |
|---------------|-------------|
| fwd.enable    | Enable or disable port forwarding (true/false) |
| fwd.rport     | Remote port to forward to (0 for random allocation) |
| fwd.host      | FRP server address |
| fwd.port      | FRP server port |
| fwd.protocol  | FRP protocol (tcp/udp) |
| fwd.token     | Authentication token for FRP server |

```mermaid
flowchart LR
    A["Client Computer"] -->|"Connect"| B["FRP Server<br>(fwd.host:fwd.port)"]
    B -->|"Forward Connection"| C["LAMDA Server<br>(behind NAT/firewall)"]
    
    subgraph "Device Network"
    C
    end
    
    subgraph "Public Internet"
    A
    B
    end
```

Sources: [properties.local.example:109-121]()

### 4.2 ADB Service

LAMDA includes an ADB service that provides an alternative method for device access and management:

| Configuration | Description |
|---------------|-------------|
| adb.enable    | Enable or disable ADB service (true/false) |
| adb.directory | Default working directory for ADB shell |
| adb.privileged | Run ADB with root privileges (true/false) |

**Security Note**: ADB connections do not use TLS encryption. When LAMDA is configured with a certificate, `adb.privileged` defaults to false for security reasons.

Sources: [properties.local.example:123-137]()

### 4.3 Bridge Proxy Service

The Bridge Proxy service allows forwarding network traffic through the device, useful for debugging or accessing networks the device is connected to:

| Configuration | Description |
|---------------|-------------|
| tunnel2.enable | Enable or disable Bridge Proxy (true/false) |
| tunnel2.login | Username for proxy authentication (optional) |
| tunnel2.password | Password for proxy authentication (optional) |
| tunnel2.iface | Outbound interface (rmnet for mobile data, wlan for Wi-Fi) |

Sources: [properties.local.example:139-151]()

### 4.4 mDNS Service

The mDNS Broadcast service enables device discovery on local networks:

| Configuration | Description |
|---------------|-------------|
| mdns.enable   | Enable or disable mDNS broadcast (true/false) |
| mdns.meta     | Include device metadata in broadcast (true/false) |
| mdns.name     | Broadcast domain name (default: {DEVICEID-UNIQUE}.lamda) |
| mdns.service  | Broadcast service name (default: lamda) |

```mermaid
flowchart TD
    A["LAMDA Server"] -->|"Broadcast<br>_lamda._tcp.local"| B["Local Network"]
    C["Client Computer"] -->|"Discover<br>DEVICEID.lamda"| B
    C -->|"Connect via SSH<br>or LAMDA API"| A
```

Sources: [properties.local.example:153-163]()

## 5. Integration with LAMDA Extensions

LAMDA's extension system can be used to create custom remote access solutions that complement SSH functionality. Extensions can provide web APIs or MCP (Model Context Protocol) endpoints for more specialized remote operations.

```mermaid
flowchart LR
    A["SSH/SCP"] --> D["LAMDA Server"]
    B["HTTP Extensions<br>(RESTful APIs)"] --> D
    C["MCP Extensions<br>(AI Protocol)"] --> D
    
    D --> E["Android Device"]
```

Extensions can be used to:
1. Create custom APIs for automated device management
2. Provide web interfaces for device control
3. Implement specialized protocols for specific use cases

Sources: [extensions/example_http_extension.py](), [extensions/example_mcp_extension.py]()

## 6. Security Considerations

When using SSH and remote access features with LAMDA, consider the following security aspects:

1. **Authentication**: Use custom certificates instead of default keys for production environments
2. **Password Protection**: When using a certificate, configure `ssl-web-credential` for password authentication
3. **Privilege Control**: Limit `adb.privileged` to reduce attack surface
4. **Network Security**: Consider using OpenVPN (see [OpenVPN Configuration](#4.4)) for encrypted tunneling of all connections

**Best Practice**: Disable unused remote access services to minimize attack surface.

Sources: [properties.local.example:22-31](), [properties.local.example:64-80]()

## 7. Troubleshooting

Common issues with SSH and remote access:

| Problem | Possible Solution |
|---------|------------------|
| Cannot connect to SSH | Verify `sshd.enable=true` in properties.local |
| | Check if device is reachable on port 65000 (or custom port) |
| | Ensure correct RSA key or certificate is being used |
| Permission denied | Verify you're using the correct key that matches server configuration |
| | If using custom certificate, ensure it's properly formatted |
| Cannot discover device via mDNS | Verify `mdns.enable=true` in properties.local |
| | Ensure client and device are on the same network segment |
| | Check for firewall rules blocking mDNS (UDP port 5353) |

Sources: [properties.local.example](), [tools/ssh.sh](), [tools/scp.sh]()

---

# Page: OpenVPN Configuration

# OpenVPN Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [properties.local.example](properties.local.example)
- [tools/openvpn/Dockerfile](tools/openvpn/Dockerfile)
- [tools/openvpn/config.ovpn](tools/openvpn/config.ovpn)
- [tools/openvpn/entry](tools/openvpn/entry)
- [tools/openvpn/ovpn-client-new](tools/openvpn/ovpn-client-new)
- [tools/openvpn/ovpn-client-profile](tools/openvpn/ovpn-client-profile)
- [tools/openvpn/ovpn-client-revoke](tools/openvpn/ovpn-client-revoke)
- [tools/openvpn/ovpn-server-new](tools/openvpn/ovpn-server-new)
- [tools/openvpn/vars](tools/openvpn/vars)
- [tools/socks5/Dockerfile](tools/socks5/Dockerfile)

</details>



This document provides detailed instructions for configuring and using OpenVPN with the LAMDA framework. OpenVPN integration allows you to secure network traffic between Android devices and your servers, providing an encrypted tunnel for sensitive communications. For information about other networking features such as MITM Proxy, see [Network Features](#3.4).

## Overview of OpenVPN in LAMDA

LAMDA includes built-in OpenVPN client functionality that can be configured to route all or specific application traffic through a VPN tunnel. The system supports various encryption methods, authentication schemes, and both UDP and TCP protocols.

```mermaid
flowchart TD
    subgraph "Android Device"
        LAMDA["LAMDA Server"]
        OpenVPNClient["OpenVPN Client Component"]
        Apps["Android Applications"]
    end
    
    subgraph "Network"
        OpenVPNServer["OpenVPN Server"]
        Internet["Internet Resources"]
    end
    
    LAMDA --> OpenVPNClient
    OpenVPNClient <--> OpenVPNServer
    Apps --> OpenVPNClient
    OpenVPNServer --> Internet
```

Sources: [properties.local.example:62-80](), [tools/openvpn/config.ovpn]()

## Server Setup

LAMDA includes a Docker-based OpenVPN server setup tool to simplify deployment. This server can be used for testing or production environments.

### Server Initialization

The server setup involves creating certificates, keys, and configuration files using the provided Docker image and scripts.

```mermaid
sequenceDiagram
    participant User
    participant Docker as "Docker Container"
    participant Server as "OpenVPN Server"
    
    User->>Docker: Run ovpn-server-new
    Docker->>Docker: Generate TLS keys
    Docker->>Docker: Initialize PKI
    Docker->>Docker: Create CA certificate
    Docker->>Docker: Generate DH parameters
    Docker->>Docker: Build server certificate
    Docker->>Server: Configuration ready
    User->>Server: Start OpenVPN service
```

Sources: [tools/openvpn/ovpn-server-new](), [tools/openvpn/Dockerfile]()

### Server Configuration Options

The server's behavior is controlled through the `config.ovpn` file. Key configuration parameters include:

| Parameter | Description | Example |
|-----------|-------------|---------|
| protocol | UDP or TCP protocol | `proto udp` |
| port | Listening port | `port 1190` |
| cipher | Encryption algorithm | `cipher AES-256-GCM` |
| topology | Network topology | `topology subnet` |
| server | IP range for VPN clients | `server 172.27.27.0 255.255.255.0` |

Sources: [tools/openvpn/config.ovpn]()

## Client Configuration

### Generating Client Profiles

LAMDA provides tools to generate client profiles that can be directly used in the properties file.

```mermaid
flowchart TD
    subgraph "OpenVPN Server Tools"
        CreateClient["ovpn-client-new Script"]
        GenerateProfile["ovpn-client-profile Script"]
        RevokeClient["ovpn-client-revoke Script"]
    end
    
    subgraph "Client Components"
        ClientCertificate["Client Certificate"]
        ClientKey["Client Private Key"]
        ProfileConfig["OpenVPN Profile Configuration"]
        PropertiesConfig["properties.local Configuration"]
    end
    
    CreateClient --> ClientCertificate
    CreateClient --> ClientKey
    ClientCertificate --> GenerateProfile
    ClientKey --> GenerateProfile
    GenerateProfile --> ProfileConfig
    GenerateProfile --> PropertiesConfig
    RevokeClient --> ClientCertificate
```

Sources: [tools/openvpn/ovpn-client-new](), [tools/openvpn/ovpn-client-profile](), [tools/openvpn/ovpn-client-revoke]()

### Configuring LAMDA's OpenVPN Client

To enable OpenVPN in LAMDA, you need to add specific configuration lines to the `properties.local` file. These settings control how the OpenVPN client connects and what traffic is routed through the VPN.

Example configuration:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| openvpn.proto | Protocol (udp/tcp) | `udp` |
| openvpn.cipher | Encryption algorithm | `AES-256-GCM` |
| openvpn.host | VPN server hostname/IP | `123.123.123.123` |
| openvpn.port | VPN server port | `1190` |
| openvpn.ca | Base64-encoded CA certificate | `LS0tLS1CRU...` |
| openvpn.cert | Base64-encoded client certificate | `LS0tLS1CRU...` |
| openvpn.key | Base64-encoded client private key | `LS0tLS1CRU...` |
| openvpn.global | Whether to route all traffic | `false` |
| openvpn.enable | Whether to enable OpenVPN | `true` |

Sources: [properties.local.example:62-80]()

## Using OpenVPN in LAMDA

### Connection Management

The OpenVPN client in LAMDA can be managed through the Python API or through the properties file for automatic startup.

```mermaid
flowchart TD
    subgraph "LAMDA Client API"
        DeviceObject["Device Object"]
        ProxyService["ProxyStub"]
        OpenVPNProfile["OpenVPNProfile Class"]
    end
    
    subgraph "LAMDA Server"
        ConfigParser["Configuration Parser"]
        OpenVPNClient["OpenVPN Client Implementation"]
        NetworkRouting["Network Routing"]
    end
    
    DeviceObject --> ProxyService
    ProxyService --> OpenVPNClient
    OpenVPNProfile --> ProxyService
    ConfigParser --> OpenVPNClient
    OpenVPNClient --> NetworkRouting
```

Sources: [properties.local.example:77-80]()

### Global vs. App-Specific VPN Mode

LAMDA supports two VPN routing modes:

1. **Global VPN Mode**: All device traffic is routed through the VPN tunnel
2. **App-Specific Mode**: Only traffic from specific applications is routed through the VPN

This is controlled by the `openvpn.global` parameter in the properties file.

## Automatic Startup Configuration

To configure LAMDA to automatically connect to OpenVPN when the service starts, add the OpenVPN configuration to your `properties.local` file. The `ovpn-client-profile` script generates this configuration automatically.

The typical workflow is:

1. Set up the OpenVPN server
2. Generate a client certificate with `ovpn-client-new`
3. Generate the profile with `ovpn-client-profile`
4. Copy the generated properties configuration into `properties.local`
5. Start or restart LAMDA

Sources: [tools/openvpn/ovpn-client-profile:86-130](), [properties.local.example:62-80]()

## Security Considerations

When configuring OpenVPN with LAMDA, keep the following security aspects in mind:

1. **Certificate Security**: The certificates and keys are stored as base64-encoded strings in the properties file. Ensure this file has appropriate access restrictions.

2. **TLS Encryption**: LAMDA supports additional TLS encryption on top of the OpenVPN tunnel. This is configured through the `openvpn.tls_encryption`, `openvpn.tls_key_direction`, and `openvpn.tls_key` parameters.

3. **Cipher Selection**: Choose appropriate ciphers based on your security requirements. The default is AES-256-GCM, which provides a good balance of security and performance.

Sources: [properties.local.example:69-75](), [tools/openvpn/config.ovpn:23]()

## Troubleshooting

If you encounter issues with the OpenVPN configuration:

1. Check the LAMDA server logs for OpenVPN-related messages
2. Verify that the certificates are correctly formatted and encoded
3. Ensure the OpenVPN server is accessible from the device
4. Check that the protocol and port settings match between server and client

The properties.local example file contains detailed comments that can help with proper configuration.

Sources: [properties.local.example:62-80]()

---

# Page: Device Farm

# Device Farm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tools/README.md](tools/README.md)

</details>



## Purpose and Scope

This document describes how to use LAMDA to set up and manage a device farm - a collection of multiple Android devices controlled from a single management interface. Device farms are essential for scaling automated testing, application compatibility verification, and large-scale data automation across multiple physical or virtual Android devices.

For individual device control and setup, see [Core Components](#3). For network features used in device farms, see [Network Features](#3.4).

## Device Farm Overview

A LAMDA device farm enables centralized management of multiple Android devices, allowing for parallel execution of tasks across various hardware configurations. This is particularly valuable for organizations that need to test applications across different Android versions, screen sizes, or hardware capabilities.

```mermaid
graph TD
    subgraph "Management Layer"
        Client["Client Application"]
        SDK["LAMDA Python SDK"]
        DeviceManager["Device Manager"]
    end
    
    subgraph "Communication Layer"
        gRPC["gRPC Protocol"]
    end
    
    subgraph "Device Farm"
        Device1["Device 1\nLAMDA Server"]
        Device2["Device 2\nLAMDA Server"]
        Device3["Device 3\nLAMDA Server"]
        DeviceN["Device N\nLAMDA Server"]
    end
    
    Client --> SDK
    SDK --> DeviceManager
    DeviceManager --> gRPC
    gRPC --> Device1
    gRPC --> Device2
    gRPC --> Device3
    gRPC --> DeviceN
```

Sources: [README.md:19-25]()

## Device Farm Architecture

A LAMDA device farm consists of multiple Android devices, each running the LAMDA server component. These devices connect to a central management system where the LAMDA client API orchestrates operations across the farm.

```mermaid
flowchart TD
    subgraph "Control Station"
        Controller["DeviceManager Class"]
        DevicePool["Device Pool"]
        TaskQueue["Task Queue"]
        ResultCollector["Result Collector"]
    end
    
    subgraph "Device Farm Network"
        Router["Network Router"]
    end
    
    subgraph "Android Devices"
        Device1["Device(id='dev1')\nAndroid 10"]
        Device2["Device(id='dev2')\nAndroid 11"] 
        Device3["Device(id='dev3')\nAndroid 12"]
        Device4["Device(id='dev4')\nAndroid 13"]
    end
    
    Controller --> DevicePool
    Controller --> TaskQueue
    Controller --> ResultCollector
    DevicePool --> Router
    Router --> Device1
    Router --> Device2
    Router --> Device3
    Router --> Device4
    Device1 --> ResultCollector
    Device2 --> ResultCollector
    Device3 --> ResultCollector
    Device4 --> ResultCollector
```

Sources: [README.md:27-29]()

## Setting Up a Device Farm

### Hardware Requirements

A typical LAMDA device farm requires:

1. Multiple Android devices (physical phones, tablets, or emulators)
2. Root access on all devices
3. Network connectivity for all devices (WiFi or USB)
4. Host computer running the LAMDA client

### Installation Process

To set up a device farm, follow these steps:

1. Install the LAMDA server on each Android device in the farm
2. Connect all devices to the same network or host machine
3. Configure each device with a unique identifier
4. Set up the LAMDA client on the control station

Sources: [README.md:31-33]()

## Device Management

### Device Registration and Discovery

The LAMDA SDK provides mechanisms to discover and register multiple devices in a device farm. Each device is represented by a `Device` object with a unique identifier.

```python
# Example of managing multiple devices in a farm
from lamda import Device

# Connect to multiple devices
device1 = Device(serial="DEVICE1_SERIAL")
device2 = Device(serial="DEVICE2_SERIAL")
device3 = Device(serial="DEVICE3_SERIAL")

# Add devices to a device pool
device_pool = [device1, device2, device3]
```

### Device Pooling

Device pooling allows for the logical grouping of devices based on specific criteria, such as:

- Android version
- Screen size
- Hardware capabilities
- Geographic location

```mermaid
classDiagram
    class DeviceManager {
        +list devices
        +dict device_pools
        +discover_devices()
        +create_pool(criteria)
        +assign_device(device, pool)
        +get_available_device(criteria)
        +execute_on_pool(pool_name, task)
    }
    
    class DevicePool {
        +str name
        +list devices
        +dict properties
        +add_device(device)
        +remove_device(device)
        +get_available_device()
    }
    
    class Device {
        +str serial
        +str model
        +str android_version
        +bool available
        +connect()
        +disconnect()
        +execute_task(task)
    }
    
    DeviceManager "1" --> "*" DevicePool : manages
    DevicePool "1" --> "*" Device : contains
```

Sources: [README.md:33-34]()

## Task Distribution and Execution

### Parallel Task Execution

LAMDA device farms excel at distributing tasks across multiple devices for parallel execution, significantly reducing the time required for large-scale testing or data collection operations.

```mermaid
sequenceDiagram
    participant Client as Client Application
    participant Manager as Device Manager
    participant Pool as Device Pool
    participant Device1 as Device 1
    participant Device2 as Device 2
    participant Device3 as Device 3
    
    Client->>Manager: Submit task batch
    Manager->>Pool: Get available devices
    Pool-->>Manager: Return device list
    
    par Task 1 on Device 1
        Manager->>Device1: Execute task 1
        Device1-->>Manager: Return results
    and Task 2 on Device 2
        Manager->>Device2: Execute task 2
        Device2-->>Manager: Return results
    and Task 3 on Device 3
        Manager->>Device3: Execute task 3
        Device3-->>Manager: Return results
    end
    
    Manager->>Client: Collate and return all results
```

### Task Scheduling

Task scheduling in a device farm involves:

1. Task prioritization
2. Device selection based on capability requirements
3. Load balancing across available devices
4. Handling device failures or unavailability

Sources: [README.md:35-39]()

## Monitoring and Results Collection

### Device Health Monitoring

LAMDA provides mechanisms to monitor the health and status of devices in the farm:

- Connection status
- Battery level
- Memory usage
- CPU load
- Storage availability

### Results Aggregation

Results from tasks executed across multiple devices can be aggregated and analyzed:

```python
# Example of result collection
results = {}
for device in device_pool:
    try:
        # Execute the same task on each device
        result = device.app.launch("com.example.app")
        results[device.serial] = result
    except Exception as e:
        results[device.serial] = f"Error: {str(e)}"

# Analyze results across devices
```

Sources: [README.md:42-43]()

## Advanced Device Farm Features

### Device Filtering and Selection

LAMDA device farms support filtering and selecting devices based on specific criteria:

| Selection Criteria | Description | Example |
|-------------------|-------------|---------|
| Android Version | Filter by OS version | `android_version >= "10"` |
| Model | Filter by device model | `model.startswith("Samsung")` |
| Screen Size | Filter by screen dimensions | `screen_size >= (1080, 1920)` |
| Available RAM | Filter by available memory | `available_ram >= 4096` |
| Connectivity | Filter by network connection | `has_wifi == True` |
| Custom Properties | Filter by user-defined attributes | `region == "US"` |

### Resource Optimization

Device farms can be optimized to maximize resource utilization through features such as:

- Power management (turning devices on/off as needed)
- Task queuing to ensure devices are always working
- Dynamic scaling of the device pool
- Device sharing between test suites

Sources: [README.md:19-25]()

## Use Cases for Device Farms

### Application Testing at Scale

Device farms are ideal for comprehensive application testing:

- Functional testing across multiple device configurations
- Performance benchmarking on various hardware profiles
- UI/UX testing on different screen sizes and resolutions
- Compatibility testing across Android versions

### Data Collection and Automation

For data collection and automation tasks:

- Parallel data extraction from multiple sources
- Distributed web scraping using mobile browsers
- Multi-account operation for social media platforms
- Regional data collection using devices in different locations

Sources: [README.md:27-33]()

## Best Practices and Considerations

### Device Farm Scaling

Considerations for scaling a device farm:

- Network capacity and latency
- Power and cooling requirements for physical devices
- Management overhead as the farm size increases
- Redundancy planning for device failures

### Security Considerations

Security practices for device farms:

- Isolated network for the device farm
- Regular security updates for all devices
- Access control to the farm management system
- Data sanitization between tasks

Sources: [README.md:31-39]()

## Integration with CI/CD Pipelines

LAMDA device farms can be integrated with continuous integration and deployment pipelines:

```mermaid
flowchart LR
    subgraph "CI/CD Pipeline"
        Build["Build Process"]
        Tests["Test Suite"]
        Report["Report Generation"]
        Deploy["Deployment"]
    end
    
    subgraph "LAMDA Device Farm"
        Manager["Device Manager"]
        Pool1["Android 10-11 Pool"]
        Pool2["Android 12+ Pool"]
        Pool3["Tablet Pool"]
    end
    
    Build --> Tests
    Tests --> Manager
    Manager --> Pool1
    Manager --> Pool2
    Manager --> Pool3
    Pool1 --> Report
    Pool2 --> Report
    Pool3 --> Report
    Report --> Deploy
```

Sources: [README.md:35-39]()

## Troubleshooting

Common issues and their solutions:

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Device not connecting | Network issues | Check network settings and routing |
| Task failures | Device-specific compatibility | Filter devices by compatible criteria |
| Slow performance | Overloaded devices | Implement load balancing |
| Inconsistent results | Environmental differences | Standardize device configurations |
| Device offline | Battery or power issues | Implement monitoring and alerts |

Sources: [README.md:19-25](), [README.md:42-43]()

## Conclusion

LAMDA's device farm capabilities provide a powerful solution for organizations needing to automate tasks across multiple Android devices. By centralizing management, distributing workloads, and aggregating results, device farms significantly increase efficiency and coverage for testing, data collection, and mobile automation tasks.

---

# Page: Extension System

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/activity_jump.py](examples/activity_jump.py)
- [examples/search_in_taobao.py](examples/search_in_taobao.py)
- [extensions/README.md](extensions/README.md)
- [extensions/example_http_extension.py](extensions/example_http_extension.py)
- [extensions/example_mcp_extension.py](extensions/example_mcp_extension.py)
- [extensions/firerpa.py](extensions/firerpa.py)
- [tools/scp.sh](tools/scp.sh)
- [tools/ssh.sh](tools/ssh.sh)

</details>



The Extension System in LAMDA provides a flexible mechanism to add custom functionality to the LAMDA server. This document describes the architecture, types of extensions supported, and how to develop custom extensions for the LAMDA framework.

The extension system allows developers to extend LAMDA's capabilities without modifying the core codebase, enabling both HTTP-based and Model Context Protocol (MCP) extensions.

## Extension System Overview

LAMDA's extension system is designed to be modular and pluggable, supporting two primary types of extensions:

1. **HTTP Extensions** - For handling HTTP requests and implementing RESTful APIs
2. **MCP Extensions** - For implementing Model Context Protocol functionality, enabling AI-driven automation through tool definitions

### Extension System Architecture

```mermaid
flowchart TD
    Client["Client Applications"] --> |"Makes requests to"| LAMDAServer["LAMDA Server"]
    LAMDAServer --> |"Routes to"| ExtensionSystem["Extension System"]
    ExtensionSystem --> |"Processes via"| HttpExtensions["HTTP Extensions"]
    ExtensionSystem --> |"Processes via"| McpExtensions["MCP Extensions"]
    
    HttpExtensions --> |"Implements"| HttpEndpoint["HTTP API Endpoints"]
    McpExtensions --> |"Provides"| McpTools["AI Tools"]
    McpExtensions --> |"Provides"| McpResources["Resources"]
    
    subgraph "Extension Registry"
        BaseExtension["BaseExtension Class"]
        BaseHttpExtension["BaseHttpExtension Class"]
        BaseMcpExtension["BaseMcpExtension Class"]
    end
    
    BaseExtension --> BaseHttpExtension
    BaseExtension --> BaseMcpExtension
    BaseHttpExtension --> |"Extends"| HttpExtensions
    BaseMcpExtension --> |"Extends"| McpExtensions
```

Sources: [extensions/example_http_extension.py](), [extensions/example_mcp_extension.py](). [extensions/firerpa.py]()

## Extension Base Classes

The extension system is built on a hierarchy of base classes that provide the foundation for creating custom extensions.

```mermaid
classDiagram
    class BaseExtension {
        <<abstract>>
        +register()
        +initialize()
    }
    
    class BaseHttpExtension {
        +route: string
        +http_get()
        +http_post()
        +http_put()
        +http_delete()
        +http_patch()
        +write()
    }
    
    class BaseMcpExtension {
        +route: string
        +name: string
        +version: string
    }
    
    class ExampleHttpExtension {
        +route: "/api/v1/hello-world"
        +http_get()
        +http_post()
        +http_put()
        +http_delete()
        +http_patch()
    }
    
    class ExampleMcpExtension {
        +route: "/model-context-protocol/sse/"
        +name: "example-mcp-extension"
        +version: "1.0.0"
        +greeting()
        +getprop()
        +get_file()
    }
    
    class FireRpaMcpExtension {
        +route: "/firerpa/sse/"
        +name: "firerpa"
        +version: "1.0"
        +dump_window_hierarchy()
        +take_screenshot()
        +click()
        +many other methods...
    }
    
    BaseExtension <|-- BaseHttpExtension
    BaseExtension <|-- BaseMcpExtension
    BaseHttpExtension <|-- ExampleHttpExtension
    BaseMcpExtension <|-- ExampleMcpExtension
    BaseMcpExtension <|-- FireRpaMcpExtension
```

Sources: [extensions/example_http_extension.py](). [extensions/example_mcp_extension.py](). [extensions/firerpa.py]()

## HTTP Extensions

HTTP extensions enable developers to expose custom HTTP endpoints through the LAMDA server. These extensions handle HTTP requests and provide responses for various HTTP methods.

### Creating HTTP Extensions

To create an HTTP extension:

1. Create a new Python class that inherits from `BaseHttpExtension`
2. Define a `route` attribute to specify the API endpoint path
3. Implement handlers for the HTTP methods you want to support

Example HTTP extension implementation:

```mermaid
sequenceDiagram
    participant Client as "HTTP Client"
    participant Server as "LAMDA Server"
    participant Handler as "Extension Router"
    participant Extension as "ExampleHttpExtension"
    
    Client->>Server: GET /api/v1/hello-world
    Server->>Handler: Route request
    Handler->>Extension: Find matching extension by route
    Extension->>Extension: Call http_get()
    Extension->>Handler: Return "Hello World"
    Handler->>Server: Format response
    Server->>Client: HTTP 200 "Hello World"
```

Sources: [extensions/example_http_extension.py:8-24]()

### HTTP Extension Methods

HTTP extensions can implement any of the following methods to handle different HTTP requests:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `http_get` | Handle GET requests | Retrieve resources |
| `http_post` | Handle POST requests | Create resources |
| `http_put` | Handle PUT requests | Update resources |
| `http_delete` | Handle DELETE requests | Delete resources |
| `http_patch` | Handle PATCH requests | Partially update resources |

Each method receives request arguments and can use the `self.write()` method to send responses back to the client.

Sources: [extensions/example_http_extension.py:10-24]()

## MCP Extensions (Model Context Protocol)

MCP extensions provide a mechanism for AI models to interact with the LAMDA system through defined tools and resources. This is particularly useful for AI-driven automation, allowing AI models to control Android devices through well-defined interfaces.

### Creating MCP Extensions

To create an MCP extension:

1. Create a new Python class that inherits from `BaseMcpExtension`
2. Define the required attributes:
   - `route`: The endpoint path for the extension
   - `name`: A unique name for the extension
   - `version`: The extension version
3. Implement methods decorated with `@mcp` to define tools or resources

```mermaid
flowchart TD
    Client["AI Client"] -->|"Makes request to"| SSE["Server-Sent Events Endpoint"]
    SSE -->|"Routes to"| McpExtension["MCP Extension (/route)"]
    McpExtension -->|"Processes via"| Tools["@mcp('tool') Methods"]
    McpExtension -->|"Accesses"| Resources["@mcp('resource') Methods"]
    
    Tools -->|"Uses"| Device["LAMDA Device API"]
    Resources -->|"Accesses"| FileSystem["Device File System"]
    
    McpExtension --> Responses["TextContent/ImageContent/BlobResourceContents"]
    Responses --> SSE
    SSE --> Client
```

Sources: [extensions/example_mcp_extension.py:12-28](), [extensions/firerpa.py:56-206]()

### MCP Decorators and Content Types

MCP extensions use decorators to define tools and resources:

| Decorator | Purpose | Example |
|-----------|---------|---------|
| `@mcp("tool", description="...")` | Define a tool that performs an action | `greeting()` in ExampleMcpExtension |
| `@mcp("resource", uri="...")` | Define access to a resource | `get_file()` in ExampleMcpExtension |
| `@mcp("prompt")` | Define a prompt for the AI model | `agent()` in FireRpaMcpExtension |

MCP extensions can return different content types:

- `TextContent`: Plain text responses
- `ImageContent`: Image data responses
- `BlobResourceContents`: Binary data with metadata

Sources: [extensions/example_mcp_extension.py:16-28](), [extensions/firerpa.py:61-204]()

## FireRPA Extension

The FireRPA extension is a specialized MCP extension that enables AI-driven Android automation. It provides a comprehensive set of tools for manipulating Android devices, including UI interaction, application management, and system settings.

### FireRPA Architecture

```mermaid
flowchart TD
    Client["AI Agent"] -->|"Connects to"| SSEEndpoint["/firerpa/sse/ Endpoint"]
    SSEEndpoint -->|"Routes to"| FireRPA["FireRpaMcpExtension"]
    
    subgraph "FireRPA Tools"
        UITools["UI Interaction Tools"]
        AppTools["Application Management Tools"]
        SystemTools["System Tools"]
        ClipboardTools["Clipboard Tools"]
    end
    
    FireRPA --> UITools
    FireRPA --> AppTools
    FireRPA --> SystemTools
    FireRPA --> ClipboardTools
    
    UITools -->|"Functions"| UIFunctions["
        dump_window_hierarchy
        take_screenshot
        click
        swipe
        drag
        click_by_text
        click_by_resource_id
        ...
    "]
    
    AppTools -->|"Functions"| AppFunctions["
        list_installed_application_ids
        current_top_application_info
        start_application_by_id
        stop_application_by_id
        ...
    "]
    
    SystemTools -->|"Functions"| SysFunctions["
        wake_up
        sleep
        is_screen_on
        is_screen_locked
        getprop
        ...
    "]
    
    ClipboardTools -->|"Functions"| ClipFunctions["
        get_clipboard_text
        set_clipboard_text
    "]
    
    FireRPA -->|"Provides"| Prompt["AI Agent Prompt"]
```

Sources: [extensions/firerpa.py:56-206]()

### FireRPA Capabilities

FireRPA provides a wide range of tools for Android automation:

| Category | Functions | Purpose |
|----------|-----------|---------|
| UI Interaction | `dump_window_hierarchy`, `take_screenshot`, `click`, `swipe`, `drag` | Interact with UI elements |
| Element Selection | `click_by_text`, `click_by_description`, `click_by_resource_id` | Find and click specific elements |
| Text Input | `set_text_by_resource_id`, `set_text_by_class_name` | Enter text into input fields |
| Application Management | `list_installed_application_ids`, `start_application_by_id`, `stop_application_by_id` | Manage apps |
| System Control | `wake_up`, `sleep`, `is_screen_on`, `is_screen_locked` | Control device state |
| Clipboard | `get_clipboard_text`, `set_clipboard_text` | Manage clipboard contents |
| Permissions | `list_application_permissions`, `grant_application_permission`, `revoke_application_permission` | Manage app permissions |

Sources: [extensions/firerpa.py:56-203]()

### FireRPA AI Guidance

FireRPA includes a comprehensive prompt that guides AI models on how to effectively automate Android devices. This prompt defines:

1. Operation hierarchy for element interaction
2. Best practices for UI automation
3. Text input operation guidelines
4. Quality assurance recommendations
5. Handling of special scenarios like logins and CAPTCHAs

This guidance helps ensure that AI models using FireRPA follow best practices and handle edge cases appropriately.

Sources: [extensions/firerpa.py:17-53](), [extensions/firerpa.py:204-206]()

## Developing Custom Extensions

When developing custom extensions for LAMDA, follow these general guidelines:

1. Decide on the type of extension needed (HTTP or MCP)
2. Create a new class inheriting from the appropriate base class
3. Implement the required attributes and methods
4. Place the extension file in the `extensions` directory

### Extension Registration

Extensions are automatically discovered and registered by the LAMDA server when placed in the proper directory. The server scans for extension files, instantiates the extension classes, and registers their routes and handlers.

### Extension Examples

For detailed examples of extensions, refer to:

- [extensions/example_http_extension.py]() - Basic HTTP extension example
- [extensions/example_mcp_extension.py]() - Basic MCP extension example
- [extensions/firerpa.py]() - Advanced MCP extension for AI automation

## Related Pages

For more information about using the FireRPA extension specifically, see [FireRPA Extension](#5.1).

For details on the RPC interface that underlies the extension system, see [RPC Interface](#6).

Sources: [extensions/README.md]()

---

# Page: FireRPA Extension

# FireRPA Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/activity_jump.py](examples/activity_jump.py)
- [examples/search_in_taobao.py](examples/search_in_taobao.py)
- [extensions/README.md](extensions/README.md)
- [extensions/firerpa.py](extensions/firerpa.py)

</details>



The FireRPA Extension transforms Android devices into AI-driven automation agents within the LAMDA framework. This powerful extension leverages MCP (Message Control Protocol) to expose Android automation capabilities to LLMs (Large Language Models), enabling natural language control of Android devices. For information about the broader extension system, see [Extension System](#5).

## Overview

The FireRPA Extension creates a bridge between AI models and Android device capabilities, allowing sophisticated automation tasks to be performed through natural language instructions. It provides a comprehensive set of tools specifically designed for Android interaction and automation.

```mermaid
flowchart TD
    subgraph "Client Application"
        LLM["LLM Agent"]
    end
    
    subgraph "LAMDA Framework"
        MCP["MCP Protocol"]
        FireRPA["FireRpaMcpExtension"]
        DeviceAPI["LAMDA Device API"]
    end
    
    subgraph "Android Device"
        UI["UI Elements"]
        Apps["Applications"]
        System["System Controls"]
    end
    
    LLM --> |"Natural Language Requests"| MCP
    MCP --> |"Function Calls"| FireRPA
    FireRPA --> |"Device Operations"| DeviceAPI
    DeviceAPI --> UI
    DeviceAPI --> Apps
    DeviceAPI --> System
```

Sources: [extensions/firerpa.py:56-58]()

## Architecture

The FireRPA Extension is implemented as an MCP extension that exposes a set of tools for AI-driven Android automation. It follows the BaseMcpExtension pattern and provides a structured interface for AI agents to interact with Android devices.

```mermaid
classDiagram
    class BaseMcpExtension {
        +device
        +route
        +name
        +version
    }
    
    class FireRpaMcpExtension {
        +route: "/firerpa/sse/"
        +name: "firerpa"
        +version: "1.0"
        +dump_window_hierarchy()
        +take_screenshot()
        +click()
        +swipe()
        +drag()
        +get_deviec_info()
        +multiple_other_methods()
        +agent()
    }
    
    BaseMcpExtension <|-- FireRpaMcpExtension
```

Sources: [extensions/firerpa.py:56-204]()

### Key Components

1. **Route and Endpoint**: The extension is accessible via the `/firerpa/sse/` endpoint, which can be used to communicate with the extension using Server-Sent Events (SSE).

2. **MCP Tools**: The extension provides numerous methods decorated with `@mcp("tool")`, each representing a specific Android automation capability.

3. **Agent Prompt**: A comprehensive prompt (`@mcp("prompt")`) that provides guidance to LLMs on how to effectively automate Android devices.

Sources: [extensions/firerpa.py:17-53](), [extensions/firerpa.py:204-206]()

## Functional Categories

The FireRPA Extension tools can be categorized into several functional areas:

| Category | Description | Example Methods |
|----------|-------------|----------------|
| UI Inspection | Tools for examining the device UI | `dump_window_hierarchy()`, `take_screenshot()` |
| Touch Interaction | Methods for interacting with the touchscreen | `click()`, `swipe()`, `drag()` |
| Element Selection | Finding and interacting with UI elements | `click_by_text()`, `click_by_resource_id()` |
| Text Input | Entering text into fields | `set_text_by_resource_id()`, `set_clipboard_text()` |
| Application Management | Controlling apps | `start_application_by_id()`, `stop_application_by_id()` |
| Device Control | Managing device state | `wake_up()`, `sleep()`, `press_key_code()` |
| System Information | Retrieving device info | `get_deviec_info()`, `getprop()` |

Sources: [extensions/firerpa.py:62-202]()

## UI Interaction Tools

The extension provides a comprehensive set of methods for interacting with the device's user interface, from basic touch operations to sophisticated element selection.

```mermaid
mindmap
    root["UI Interaction Tools"]
        Touch Operations
            click
            swipe
            drag
        Element Selection
            by_text
            by_text_contains
            by_text_matches
            by_description
            by_description_contains
            by_description_matches
            by_resource_id
            by_class_name
        UI Inspection
            dump_window_hierarchy
            take_screenshot
        Text Input
            set_text_by_resource_id
            set_text_by_class_name
            set_clipboard_text
            get_clipboard_text
```

Sources: [extensions/firerpa.py:62-74](), [extensions/firerpa.py:132-167]()

### Touch Operations

FireRPA provides basic touch operations for interacting with the device:

- **Click**: Performs a tap at specific coordinates (`click()`)
- **Swipe**: Executes a swipe between two points with customizable step count (`swipe()`)
- **Drag**: Performs a drag operation between two points (`drag()`)

Sources: [extensions/firerpa.py:70-80]()

### Element Selection

The extension offers multiple methods for finding and interacting with UI elements:

- **Text-based Selection**: Find elements by exact text, text containing a substring, or text matching a regex pattern
- **Description-based Selection**: Similar to text-based selection but using the element's description
- **Resource ID Selection**: Find elements by their resource ID
- **Class Name Selection**: Find elements by their class name

These methods follow a priority hierarchy as specified in the agent prompt, preferring text and description matching over other methods.

Sources: [extensions/firerpa.py:132-167]()

## Application Management

FireRPA provides tools for controlling applications on the device:

```mermaid
flowchart TB
    subgraph "Application Management"
        Start["start_application_by_id()"]
        Stop["stop_application_by_id()"]
        CheckInstalled["is_application_installed()"]
        CheckForeground["is_application_running_foreground()"]
        Permissions["list_application_permissions()"]
        Grant["grant_application_permission()"]
        Revoke["revoke_application_permission()"]
        CheckPermission["is_permission_granted()"]
    end
    
    Start --> Stop
    CheckInstalled --> Start
    Start --> CheckForeground
    Permissions --> Grant
    Permissions --> Revoke
    Grant --> CheckPermission
    Revoke --> CheckPermission
```

Sources: [extensions/firerpa.py:173-203]()

These tools allow AI agents to:

1. Start and stop applications
2. Check if applications are installed or running in the foreground
3. Manage application permissions
4. Retrieve application information

The practical usage of these capabilities can be seen in example scripts like `search_in_taobao.py` and `activity_jump.py`.

Sources: [examples/search_in_taobao.py:1-50](), [examples/activity_jump.py:1-19]()

## Device Control

The extension provides methods for controlling the device state:

- **Screen Management**: Wake up the device (`wake_up()`), turn off the screen (`sleep()`), check if the screen is on (`is_screen_on()`) or locked (`is_screen_locked()`)
- **Clipboard Handling**: Get and set clipboard content (`get_clipboard_text()`, `set_clipboard_text()`)
- **Key Input**: Simulate key presses (`press_key_code()`)
- **Toast Handling**: Display and retrieve toast messages (`show_toast()`, `get_last_toast()`)
- **Shell Access**: Execute shell scripts (`execute_shell_script_foreground()`)

Sources: [extensions/firerpa.py:89-130]()

## AI Agent Guidance

A key component of FireRPA is the comprehensive prompt provided to guide AI agents in effectively automating Android devices. This prompt is returned by the `agent()` method and includes:

1. **Operation Hierarchy**: Prioritizing different methods of element selection
2. **Best Practices**: Guidelines for effective automation
3. **Text Input Operations**: Special considerations for text input
4. **Quality Assurance**: Methods for verifying automation success
5. **Special Scenarios**: Handling login requirements, CAPTCHAs, and ambiguous instructions

Sources: [extensions/firerpa.py:17-53](), [extensions/firerpa.py:204-206]()

## Integration with LAMDA

FireRPA integrates with the LAMDA framework through:

1. **BaseMcpExtension**: Inherits from LAMDA's base MCP extension class
2. **Device API**: Uses the LAMDA Device API for Android interaction
3. **MCP Protocol**: Exposes functionality through the MCP protocol

```mermaid
sequenceDiagram
    participant Client as "AI Agent/Client"
    participant MCP as "MCP Protocol"
    participant FireRPA as "FireRpaMcpExtension"
    participant LAMDA as "LAMDA Device API"
    participant Android as "Android Device"
    
    Client->>MCP: Send natural language request
    MCP->>FireRPA: Call appropriate tool method
    FireRPA->>LAMDA: Invoke Device API method
    LAMDA->>Android: Execute operation
    Android-->>LAMDA: Return result
    LAMDA-->>FireRPA: Process result
    FireRPA-->>MCP: Format response
    MCP-->>Client: Return formatted response
```

Sources: [extensions/firerpa.py:10-13]()

## Usage Example

A typical usage pattern for FireRPA involves:

1. An AI agent receiving a task description from a user
2. The agent using the FireRPA tools to:
   - Inspect the current UI (via screenshots and hierarchy dumps)
   - Identify relevant UI elements
   - Perform appropriate actions (clicks, text input, etc.)
   - Verify results
3. The agent reporting back to the user

For example, to search for a product in Taobao (similar to the example script), an AI agent might:

1. Use `start_application_by_id()` to launch Taobao
2. Use `take_screenshot()` to see the current UI
3. Use `click_by_description()` to click the search bar
4. Use `set_text_by_resource_id()` to enter search text
5. Use `click_by_resource_id()` to click the search button

Sources: [examples/search_in_taobao.py:1-50]()

## Conclusion

The FireRPA Extension represents a powerful bridge between AI and Android automation, enabling natural language control of Android devices. By exposing a comprehensive set of tools through the MCP protocol, it allows AI agents to perform sophisticated automation tasks while following best practices for Android interaction.

---

# Page: RPC Interface

# RPC Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lamda/rpc/application.proto](lamda/rpc/application.proto)
- [lamda/rpc/policy.proto](lamda/rpc/policy.proto)
- [lamda/rpc/proxy.proto](lamda/rpc/proxy.proto)
- [lamda/rpc/services.proto](lamda/rpc/services.proto)
- [lamda/rpc/settings.proto](lamda/rpc/settings.proto)
- [lamda/rpc/shell.proto](lamda/rpc/shell.proto)
- [lamda/rpc/status.proto](lamda/rpc/status.proto)
- [lamda/rpc/types.proto](lamda/rpc/types.proto)
- [lamda/rpc/uiautomator.proto](lamda/rpc/uiautomator.proto)
- [lamda/rpc/util.proto](lamda/rpc/util.proto)
- [tools/debugimage.py](tools/debugimage.py)
- [tools/magisk/module.prop](tools/magisk/module.prop)

</details>



The RPC (Remote Procedure Call) Interface is the core communication layer that enables client-server interaction in the LAMDA framework. This document details the technical implementation of the gRPC-based services that allow the Python client SDK to remotely control and automate Android devices.

For implementation details of the client API that uses this interface, see [Client API](#3.1).

## 1. RPC Architecture Overview

The LAMDA framework uses Google's gRPC framework for client-server communication, with Protocol Buffers (protobuf) as the interface definition language. This architecture provides a high-performance, language-agnostic mechanism for remote procedure calls between the client application and the LAMDA server running on Android devices.

```mermaid
flowchart LR
    subgraph "Client Side"
        Client["Python Client"]
        SDK["LAMDA SDK"]
        Stubs["gRPC Stubs"]
    end
    
    subgraph "Transport"
        gRPC["gRPC Channel"]
    end
    
    subgraph "Server Side"
        Server["LAMDA Server"]
        Services["Service Implementations"]
        Android["Android System APIs"]
    end
    
    Client --> SDK
    SDK --> Stubs
    Stubs -- "Protobuf Messages" --> gRPC
    gRPC -- "Protobuf Messages" --> Server
    Server --> Services
    Services --> Android
```

Sources: [lamda/rpc/services.proto:1-249]()

## 2. Service Structure

The LAMDA RPC interface is organized into specialized service domains, each responsible for a specific area of functionality. All services are defined in the `lamda.rpc` package.

```mermaid
classDiagram
    class "RPC Services" {
        +Application
        +Debug
        +Proxy
        +SelinuxPolicy
        +Settings
        +Shell
        +Status
        +UiAutomator
        +Wifi
        +Util
        +File
        +Lock
        +Storage
    }
    
    "RPC Services" -- Application
    "RPC Services" -- UiAutomator
    "RPC Services" -- Proxy
    "RPC Services" -- Util
    "RPC Services" -- File
    "RPC Services" -- Settings
    "RPC Services" -- Shell
    "RPC Services" -- Status
    "RPC Services" -- SelinuxPolicy
    "RPC Services" -- Debug
    "RPC Services" -- Wifi
    "RPC Services" -- Lock
    "RPC Services" -- Storage
    
    class Application {
        +applicationInfo()
        +startApplication()
        +stopApplication()
        +installFromLocalFile()
        +uninstallApplication()
        +grantPermission()
        +revokePermission()
        +callScript()
    }
    
    class UiAutomator {
        +click()
        +swipe()
        +takeScreenshot()
        +dumpWindowHierarchy()
        +selectorClick()
        +selectorExists()
        +waitForIdle()
    }
    
    class File {
        +uploadFile()
        +downloadFile()
        +deleteFile()
        +fileChmod()
        +fileStat()
    }
    
    class Shell {
        +executeForeground()
        +executeBackground()
        +isBackgroundFinished()
        +killBackground()
    }
```

Sources: [lamda/rpc/services.proto:27-247]()

## 3. Message Types

The RPC interface uses Protocol Buffers message types to define the structure of data exchanged between client and server. Key message types include:

### 3.1 Common Types

Basic message types used throughout the RPC interface:

```mermaid
classDiagram
    class Boolean {
        +bool value
    }
    
    class Integer {
        +int64 value
    }
    
    class String {
        +string value
    }
    
    class Bytes {
        +bytes value
    }
```

Sources: [lamda/rpc/types.proto:1-26]()

### 3.2 UI Automation Types

Types specific to UI automation tasks:

| Message Type | Description | Key Fields |
|--------------|-------------|------------|
| `Point` | Represents a screen coordinate | x, y |
| `Bound` | Represents a rectangular screen area | top, left, bottom, right |
| `Selector` | Complex UI element selector | text, className, resourceId, etc. |
| `ObjInfo` | Information about a UI object | bounds, className, text, packageName, etc. |
| `DeviceInfo` | Device display information | displayHeight, displayWidth, sdkInt, etc. |

Sources: [lamda/rpc/uiautomator.proto:8-447]()

### 3.3 Application Types

Types specific to application management:

| Message Type | Description | Key Fields |
|--------------|-------------|------------|
| `ApplicationRequest` | Request to perform operation on an app | name, permission, path, user |
| `ApplicationInfo` | Information about an installed app | packageName, uid, processName, versionCode, etc. |
| `ApplicationActivityInfo` | Information about an app activity | package, action, component, etc. |
| `HookRequest` | Used for script injection into apps | package, script, runtime |

Sources: [lamda/rpc/application.proto:26-119]()

## 4. Core Services

### 4.1 Application Service

The Application service provides RPC methods to manipulate Android applications.

Key operations:
- Start/stop applications
- Install/uninstall applications
- Grant/revoke permissions
- Query application information
- Script injection into applications

```mermaid
sequenceDiagram
    participant Client as "Python Client"
    participant RPC as "RPC Layer"
    participant App as "Application Service"
    participant Android as "Android System"
    
    Client->>RPC: startApplication(ApplicationRequest)
    RPC->>App: Process request
    App->>Android: Launch application
    Android-->>App: Return result
    App-->>RPC: Boolean response
    RPC-->>Client: true/false result
```

Sources: [lamda/rpc/services.proto:27-59](), [lamda/rpc/application.proto:26-119]()

### 4.2 UI Automation Service

The UiAutomator service provides RPC methods for UI automation on Android devices.

Key operations:
- Touch interaction (click, swipe, drag)
- Screen capture
- UI element selection and interaction
- Waiting for UI state changes
- Keyboard input

Sources: [lamda/rpc/services.proto:116-189](), [lamda/rpc/uiautomator.proto:1-589]()

### 4.3 File Service

The File service provides RPC methods for file operations on the Android device.

Key operations:
- Upload files to the device
- Download files from the device
- Delete files
- Change file permissions
- Get file information

Note: The File service uses streaming RPC for efficient transfer of large files.

Sources: [lamda/rpc/services.proto:234-240]()

### 4.4 Proxy Service

The Proxy service enables network traffic manipulation and VPN configuration.

Key operations:
- Start/stop OpenVPN
- Start/stop global proxy
- Configure proxy settings for specific applications

Sources: [lamda/rpc/services.proto:71-78](), [lamda/rpc/proxy.proto:1-88]()

## 5. Client-Server Communication Flow

The RPC communication in LAMDA follows this general pattern:

```mermaid
sequenceDiagram
    participant Client as "Python Client"
    participant SDK as "LAMDA SDK"
    participant Channel as "gRPC Channel"
    participant Server as "LAMDA Server"
    participant Service as "Service Implementation"
    
    Client->>SDK: Call method (e.g., device.screenshot())
    SDK->>SDK: Prepare request message
    SDK->>Channel: Send RPC request
    Note over Channel: Serialized protobuf message
    Channel->>Server: Receive request
    Server->>Service: Route to appropriate service
    Service->>Service: Process request
    Service->>Server: Return response
    Server->>Channel: Send RPC response
    Note over Channel: Serialized protobuf message
    Channel->>SDK: Receive response
    SDK->>SDK: Process response
    SDK->>Client: Return result as Python object
```

Sources: [lamda/rpc/services.proto:1-249](), [tools/debugimage.py:32-47]()

## 6. Security and Authentication

The RPC interface supports secure communication over TLS. The client can provide a certificate for secure connections to the server.

Authentication is handled through the Lock service, which provides session management capabilities:

| Method | Description |
|--------|-------------|
| `getSessionToken` | Retrieves a session token for authentication |
| `acquireLock` | Acquires exclusive access to the device |
| `refreshLock` | Extends lock validity period |
| `releaseLock` | Releases exclusive lock on device |

Sources: [lamda/rpc/services.proto:242-247](), [tools/debugimage.py:8-29]()

## 7. Usage Example

The RPC interface is typically used through the LAMDA Python SDK, which provides a high-level API that abstracts the complexity of the underlying RPC calls.

The following example shows how an RPC call flows through the system:

1. Client code calls a method on the Device object
2. The SDK translates this into an RPC request
3. The request is sent to the server over gRPC
4. The server processes the request and returns a response
5. The SDK parses the response and returns it to the client

Example from debugimage.py:

```
d = Device(args.device, port=args.port, certificate=args.cert)
image = Image.open(d.screenshot(95))
```

In this example, `d.screenshot(95)` internally makes an RPC call to `UiAutomator.takeScreenshot()`, passing a TakeScreenshotRequest message with a quality value of 95.

Sources: [tools/debugimage.py:32-36]()

## 8. Extending the RPC Interface

The RPC interface can be extended by:

1. Adding new methods to existing services
2. Adding new message types
3. Adding entirely new services

This requires modifying the .proto files and recompiling the Protocol Buffer definitions for both client and server.

Sources: [lamda/rpc/services.proto:1-249]()

---

# Page: Security and Legal

# Security and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DISCLAIMER.TXT](DISCLAIMER.TXT)
- [SECURITY.md](SECURITY.md)
- [scripts/disable_flag_secure.yaml](scripts/disable_flag_secure.yaml)
- [scripts/disable_ssl_pinning_simple.yaml](scripts/disable_ssl_pinning_simple.yaml)

</details>



This document outlines the security considerations, potential risks, and legal aspects of using the LAMDA framework. It addresses security features, vulnerability reporting procedures, and legal disclaimers that users should be aware of before using the system.

## Security Architecture and Considerations

LAMDA operates with elevated privileges on Android devices and provides tools that can modify security-sensitive settings, which presents inherent security risks and considerations.

```mermaid
graph TD
    Client["Client Application"] -- "TLS Encrypted Communication" --> Server["LAMDA Server"]
    Server -- "Root Access" --> AndroidOS["Android OS"]
    Server -- "Privileged Operations" --> SecurityOps["Security Operations"]
    
    subgraph "SecurityOps"
        RootMgmt["Root Access Management"]
        CertMgmt["Certificate Management"]
        SELinuxPolicies["SELinux Policies"]
        FridaInject["Frida Injection"]
    end
    
    subgraph "Security Risks"
        OpenComm["Open Communication Protocols"]
        RootExp["Root Exposure"]
        CertManip["Certificate Manipulation"]
        SecurityBypass["Security Flag Bypasses"]
    end
    
    Server --> OpenComm
    RootMgmt --> RootExp
    CertMgmt --> CertManip
    FridaInject --> SecurityBypass
```

Sources: DISCLAIMER.TXT

### Key Security Risks

1. **Root Access Requirement**: LAMDA requires root access to function properly, which inherently increases device security risks.

2. **Open Communication Protocols**: The default communication protocols and certificate files are open information, potentially increasing vulnerability to intrusion.

3. **Security Bypass Capabilities**: LAMDA provides tools that can bypass security features like SSL pinning and FLAG_SECURE, which could be misused if not handled properly.

4. **Potential for Logic Errors**: The software may contain unknown bugs that could lead to data loss, system crashes, or other issues.

Sources: DISCLAIMER.TXT

### Security Tools and Bypass Mechanisms

LAMDA includes several security testing tools that should only be used in controlled environments and with proper authorization.

```mermaid
graph TD
    subgraph "Extension System"
        YamlConfigs["YAML Configurations"]
        FridaScripts["Frida JavaScript Injection"]
    end
    
    subgraph "Security Bypass Examples"
        SSLBypass["disable_ssl_pinning_simple.yaml"]
        FLAGBypass["disable_flag_secure.yaml"]
    end
    
    YamlConfigs --> SSLBypass
    YamlConfigs --> FLAGBypass
    SSLBypass -- "Overrides" --> CheckServerTrusted["RootTrustManager.checkServerTrusted()"]
    FLAGBypass -- "Modifies" --> WindowFlags["Window.setFlags()"]
```

Sources: scripts/disable_flag_secure.yaml, scripts/disable_ssl_pinning_simple.yaml

#### SSL Pinning Bypass

SSL Pinning is a security technique used by applications to prevent man-in-the-middle attacks. LAMDA includes an example script to bypass this security measure:

The script in [scripts/disable_ssl_pinning_simple.yaml]() works by overriding the `checkServerTrusted` method in Android's `RootTrustManager` class, effectively disabling certificate validation checks.

**Warning**: This should only be used for authorized security testing.

Sources: scripts/disable_ssl_pinning_simple.yaml

#### FLAG_SECURE Bypass

Android's FLAG_SECURE is a window flag that prevents screenshots or recording of secure content. LAMDA includes an example script:

The script in [scripts/disable_flag_secure.yaml]() intercepts the `setFlags` method of the Android `Window` class and removes the FLAG_SECURE flag (0x2000), allowing screenshots of otherwise protected content.

**Warning**: This should only be used for authorized security testing purposes.

Sources: scripts/disable_flag_secure.yaml

### Vulnerability Reporting

If you discover a security vulnerability within LAMDA, please report it via email to:

```
lamda.devel@gmail.com
```

Currently, only version 8.x is officially supported for security updates.

| Version | Supported          |
| ------- | ------------------ |
| 8.x     | :white_check_mark: |

Sources: SECURITY.md

## Legal Information

### Usage Disclaimer

The following legal disclaimer applies to all users of the LAMDA framework:

1. **Intended Purpose**: LAMDA is designed to enhance the efficiency of security analysis and testing personnel, application behavior analysis, and compliance checking.

2. **Non-Invasive Design**: LAMDA itself does not provide functions to invade, modify, or capture other applications' memory or network data. It integrates various open-source frameworks for security analysis.

3. **Non-Commercial**: LAMDA is provided free of charge and does not have a profit-making purpose.

4. **User Virtual Device Requirement**: Users must operate LAMDA on virtual devices or dedicated devices without privacy data.

5. **Limitation of Liability**: The developers assume no legal responsibility for any accidents, negligence, contract damage, defamation, copyright or intellectual property infringement, or any resulting losses.

Sources: DISCLAIMER.TXT

### Usage Limitations and Compliance Requirements

```mermaid
flowchart TD
    User["User"] --> Requirements["Legal Requirements"]
    
    subgraph "Requirements"
        VirtualDevice["Use only on virtual/dedicated devices"]
        LegalCompliance["Comply with local laws"]
        AuthorizedUse["Only use for authorized testing"]
        UserResponsibility["Accept full responsibility for misuse"]
    end
    
    Requirements --> Consequences["Consequences"]
    
    subgraph "Consequences"
        LegalLiability["User bears all legal liability"]
        NoDevLiability["Developer assumes no responsibility"]
        TermsChange["Terms subject to change"]
    end
```

Sources: DISCLAIMER.TXT

#### Legal Compliance

Users must comply with the following:

1. **Jurisdiction Compliance**: Users must comply with the laws and regulations of the People's Republic of China or their own country/region.

2. **Authorized Use Only**: LAMDA should only be used for legitimate learning, research, or authorized application analysis and testing.

3. **User Responsibility**: Users are solely responsible for any third-party damages resulting from misuse of the software.

Sources: DISCLAIMER.TXT

### Commercial Use Terms

LAMDA may be used for commercial purposes, but only for:
- Extending functionality through provided interfaces
- Developing derivative products

Users agree not to use LAMDA or related services/interfaces for any activity that violates local laws or harms others' interests.

Sources: DISCLAIMER.TXT

### Privacy Policy

LAMDA respects and protects user privacy and does not collect any information from user devices. All rights to launch and access, store, or transmit device data remain solely with the user.

Sources: DISCLAIMER.TXT

### Terms Updates

The developer reserves the right to:
- Change the terms of this disclaimer at any time
- Discontinue or modify part or all of the service

Changes to terms will be announced through message push, webpage announcements, or other means, and will take effect immediately without separate notification.

Sources: DISCLAIMER.TXT

## Conclusion

LAMDA is a powerful tool designed for security professionals and researchers. With its capabilities come significant responsibilities. Users must ensure they operate within legal boundaries, obtain proper authorization for testing activities, and take full responsibility for how they use the framework.

Remember that security bypasses like those demonstrated in the example scripts should never be used on production systems or applications without explicit permission, as doing so may violate laws, terms of service, or ethical guidelines.

---

# Page: Changelog

# Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.txt](CHANGELOG.txt)
- [lamda/__init__.py](lamda/__init__.py)

</details>



## Overview

This document provides a comprehensive history of all version updates to the LAMDA framework, tracking feature additions, bug fixes, performance improvements, and compatibility enhancements. Understanding the evolution of LAMDA helps users anticipate future development directions and identify when specific capabilities were introduced.

The current version of LAMDA is 8.22 as specified in [lamda/__init__.py:5]().

## Version Release Timeline

```mermaid
timeline
    title LAMDA Version Evolution
    section Recent Versions (8.x)
        8.0 : Multiple app instance support
            : Remote desktop clipboard sharing
            : YAML Frida script persistence
        8.5 : Android 15 support
            : Frida script crash logs
        8.20 : Official MCP plugin
             : Optimized Frida compatibility
        8.22 : New SQLite implementation
             : Enhanced remote desktop features
    section Major Versions (5.x-7.x)
        5.0 : Security vulnerability fixes
            : TLS for all remote services
            : Internal permission restructuring
        7.50 : Android 13/14 support
             : Fixed emulator compatibility 
        7.80 : Persistent Hook scripts
             : Data reporting capabilities
    section Early Versions (3.x)
        3.0 : Initial major release
            : Python 3.11 support
        3.150 : Interface control improvements
              : 4G proxy while on WiFi
```

Sources: [CHANGELOG.txt:1-369]()

## Feature Evolution Map

The following diagram shows how key features in LAMDA have evolved across major versions:

```mermaid
graph TD
    A["Core Framework"] --> B["UI Automation"]
    A --> C["Network Features"]
    A --> D["Application Management"]
    
    B --> E["Enhanced UI Controls\n(v3.x-5.x)"]
    C --> F["Proxy and VPN\n(v3.x-5.x)"]
    D --> G["App Installation\n(v3.x-5.x)"]
    
    E --> H["Multi-device Support\n(v5.x-7.x)"]
    F --> I["Advanced Networking\n(v5.x-7.x)"]
    G --> J["Security Features\n(v5.x-7.x)"]
    
    H --> K["Multi-app Support\n(v7.x-8.x)"]
    I --> L["Proxy Improvements\n(v7.x-8.x)"]
    J --> M["Frida Integration\n(v7.x-8.x)"]
    
    K --> N["Plugin System\n(v8.x+)"]
    L --> N
    M --> N
```

Sources: [CHANGELOG.txt:1-369]()

## Version 8.x (Current Series)

### 8.22 (Latest)
* Updated SQLite implementation
* Added coordinate and RGB display in remote desktop view
* Improved plugin setup logic

Sources: [CHANGELOG.txt:1-5](), [lamda/__init__.py:5]()

### 8.20
* Added official MCP plugin
* Optimized Frida compatibility
* Improved MCP protocol implementation
* Fixed self-recovery logic

Sources: [CHANGELOG.txt:6-11]()

### 8.18
* Rolled back Frida version with known bugs
* Added support for MCP and HTTP extension plugins

Sources: [CHANGELOG.txt:12-15]()

### 8.15
* Fixed service availability issues
* Added support for calling exported scripts using jsonrpc
* Fixed SSH user directory issues
* Updated various submodules

Sources: [CHANGELOG.txt:16-21]()

### 8.12
* Fixed touch input issues
* Added tool scripts
* Enhanced stability

Sources: [CHANGELOG.txt:22-26]()

### 8.10
* Optimized self-recovery logic
* Improved touch input compatibility

Sources: [CHANGELOG.txt:27-30]()

### 8.9
* Fixed parsing errors

Sources: [CHANGELOG.txt:31-33]()

### 8.8
* Added AMQP support for Frida data reporting
* Fixed certificate issues caused by upstream library changes
* Fixed resource release issues during service restart

Sources: [CHANGELOG.txt:34-38]()

### 8.5
* Optimized clipboard sharing logic
* Added Frida script crash logs
* Added support for Android 15

Sources: [CHANGELOG.txt:39-43]()

### 8.0
* Added full support for multiple app instances
* Added clipboard sharing in remote desktop
* Added configuration fixes for opening apps on certain device models
* Added persistent Frida scripts using YAML
* Fixed compatibility with Android 6.0 and other lower versions
* Fixed automation-related issues on higher Android versions
* Removed/renamed several methods
* Updated underlying implementation

Sources: [CHANGELOG.txt:44-53]()

## Version 7.x Series

### 7.90
* Added spawn mode support for persistent scripts
* Added log output support for persistent scripts
* Fixed `dump_window_hierarchy` method
* Fixed Frida instance retrieval logic

Sources: [CHANGELOG.txt:54-59]()

### 7.85
* Added mDNS service broadcasting
* Added support for selecting all elements matching a selector
* Added automatic retry mechanism in client
* Fixed Bound comparison logic error
* Added support for loading certificates remotely

Sources: [CHANGELOG.txt:60-66]()

### 7.80
* Improved remote screen sharing smoothness
* Added persistent Hook script support
* Added Hook RPC support
* Added data reporting support

Sources: [CHANGELOG.txt:67-72]()

### 7.76 - 7.50
Key improvements in this range:
* Enhanced OCR recognition interface
* Fixed emulator compatibility issues (Leida/Nox)
* Optimized H.264 real-time screen sharing
* Added network subscription service without requiring Frp/OpenVPN
* Added support for multi-user apps
* OpenVPN IPv6 support

Sources: [CHANGELOG.txt:73-140]()

### 7.30 - 7.15
Notable changes:
* Added toast message display interface
* DNS traffic proxying support
* Android 14 (SDK 34) support
* Fixed UI automation functions like scrolling and dragging
* Remote desktop improvements with up to 60fps support
* Improved system file operations

Sources: [CHANGELOG.txt:141-177]()

## Version 5.x Series

### 5.6 - 5.0
Version 5.0 marked a significant security update:
* Fixed a critical security vulnerability
* Implemented TLS for all remote desktop and RPC services
* Restructured internal permissions to minimize non-privileged user risk
* Added Magisk module configuration enhancements
* Added Debian subsystem support
* Improved layout export functionality

Sources: [CHANGELOG.txt:178-214]()

## Version 3.x Series

The 3.x series contained numerous incremental improvements:
* Added UI element highlighting in interface inspection
* Remote desktop touch support and English character input
* Network proxy improvements (HTTP, SOCKS5, DNS)
* Support for dual-finger zooming
* File system operation enhancements
* WebView node discovery improvements
* Added child/sibling selector support

Sources: [CHANGELOG.txt:215-369]()

## Component Update Frequency

The following diagram shows which components of the LAMDA system receive the most frequent updates across versions:

```mermaid
graph TD
    subgraph "Frequently Updated Components"
        F1["UI Automation"]
        F2["Frida Integration"]
        F3["Remote Desktop"]
        F4["Network Proxying"]
    end
    
    subgraph "Moderately Updated Components"
        M1["System Certificates"]
        M2["File Operations"]
        M3["Application Management"]
        M4["Shell Tools"]
    end
    
    subgraph "Less Frequently Updated Components"
        L1["Core Framework"]
        L2["Security Policy"]
        L3["System Settings"]
    end
```

Sources: [CHANGELOG.txt:1-369]()

## Key Feature Introduction Points

The table below shows when significant features were introduced in LAMDA:

| Version | Feature Added |
|---------|---------------|
| 8.22    | Remote desktop coordinate and RGB display |
| 8.20    | Official MCP plugin |
| 8.18    | MCP and HTTP extension plugins |
| 8.5     | Android 15 support |
| 8.0     | Multiple app instance support, YAML Frida scripts |
| 7.85    | mDNS service broadcasting |
| 7.80    | Persistent Hook scripts |
| 7.75    | OCR recognition interface |
| 7.50    | Network subscription without Frp/OpenVPN |
| 7.28    | DNS traffic proxying |
| 7.15    | Android 14 support |
| 5.0     | TLS for all remote services |
| 3.153   | Remote desktop touch support |
| 3.50    | Child/sibling selectors |

Sources: [CHANGELOG.txt:1-369]()

## Version Naming Convention

LAMDA follows a semantic versioning approach with `MAJOR.MINOR` format. Major version changes (e.g., 3.x to 5.x to 7.x to 8.x) typically indicate significant architectural changes or important security updates, while minor version updates introduce new features or fix bugs without breaking compatibility.

Sources: [CHANGELOG.txt:1-369](), [lamda/__init__.py:5]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lamda/client.py](lamda/client.py)
- [lamda/const.py](lamda/const.py)
- [properties.local.example](properties.local.example)

</details>



This page provides a comprehensive reference for constants, configuration options, and key data types used in the LAMDA framework. It serves as a technical reference for developers working with LAMDA, listing important values, options, and their meanings.

For information about the LAMDA client API, see [Client API](#3.1). For information about specific components like UI Automation or Network Features, see [Core Components](#3).

## Configuration Options

LAMDA supports extensive configuration through a `properties.local` file on the device. This section documents the available configuration options.

### Server Configuration

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `port` | Integer | 65000 | The port on which LAMDA server listens |
| `brandname` | String | FIRERPA | Brand name displayed on remote desktop (max 10 chars) |
| `cert` | Base64 String | - | Base64-encoded certificate for securing connections |
| `ssl-web-credential` | String | - | Remote desktop login password (6-32 chars) |
| `disable-client-api` | Boolean | false | Disable Python client API if set to true |
| `enhanced-stealth-mode` | Boolean | false | Enhanced protection from detection |
| `touch.backend` | String | - | Set to "system" to fix touch issues on remote desktop |
| `intercept-intent` | Boolean | false | Enable or disable intent interception |
| `logfile` | String | - | Path to log file location |
| `allow_origin` | String | - | Cross-origin resource sharing header value |

Sources: [properties.local.example:14-61]()

### Network Configuration

#### OpenVPN Configuration

| Option | Type | Description |
|--------|------|-------------|
| `openvpn.proto` | String | Protocol type (udp/tcp) |
| `openvpn.cipher` | String | Encryption cipher |
| `openvpn.host` | String | VPN server host address |
| `openvpn.port` | Integer | VPN server port |
| `openvpn.ca` | Base64 String | CA certificate |
| `openvpn.cert` | Base64 String | Client certificate |
| `openvpn.key` | Base64 String | Client key |
| `openvpn.tls_encryption` | String | TLS encryption mode |
| `openvpn.tls_key_direction` | String | TLS key direction |
| `openvpn.tls_key` | String | TLS key |
| `openvpn.global` | Boolean | Whether to enable global VPN |
| `openvpn.enable` | Boolean | Whether to enable OpenVPN service |

Sources: [properties.local.example:62-80]()

#### Proxy Configuration

| Option | Type | Description |
|--------|------|-------------|
| `gproxy.enable` | Boolean | Whether to enable the proxy service |
| `gproxy.type` | String | Proxy type (http-connect/socks5) |
| `gproxy.host` | String | Proxy server address |
| `gproxy.port` | Integer | Proxy server port |
| `gproxy.login` | String | Proxy authentication username |
| `gproxy.password` | String | Proxy authentication password |

Sources: [properties.local.example:82-97]()

#### Bridge Proxy Service

| Option | Type | Description |
|--------|------|-------------|
| `tunnel2.enable` | Boolean | Whether to enable bridge proxy service |
| `tunnel2.login` | String | Username for bridge proxy authentication |
| `tunnel2.password` | String | Password for bridge proxy authentication |
| `tunnel2.iface` | String | Outbound interface (rmnet/wlan) |

Sources: [properties.local.example:139-151]()

### Service Configuration

#### Scheduled Tasks

| Option | Type | Description |
|--------|------|-------------|
| `cron.enable` | Boolean | Whether to enable crontab service |

Sources: [properties.local.example:99-102]()

#### SSH Service

| Option | Type | Description |
|--------|------|-------------|
| `sshd.enable` | Boolean | Whether to enable SSH service |

Sources: [properties.local.example:104-107]()

#### Port Forwarding

| Option | Type | Description |
|--------|------|-------------|
| `fwd.enable` | Boolean | Whether to enable port forwarding |
| `fwd.rport` | Integer | Port to forward (0 = random) |
| `fwd.host` | String | FRP server address |
| `fwd.port` | Integer | FRP server port |
| `fwd.protocol` | String | FRP protocol |
| `fwd.token` | String | FRP authentication token |

Sources: [properties.local.example:109-122]()

#### ADB Service

| Option | Type | Description |
|--------|------|-------------|
| `adb.enable` | Boolean | Whether to enable ADB service |
| `adb.directory` | String | Default working directory for built-in ADB |
| `adb.privileged` | Boolean | Whether ADB has root privileges |

Sources: [properties.local.example:124-137]()

#### mDNS Broadcast

| Option | Type | Description |
|--------|------|-------------|
| `mdns.enable` | Boolean | Whether to enable mDNS broadcast |
| `mdns.meta` | Boolean | Whether to add TXT metadata for mDNS |
| `mdns.name` | String | Broadcast domain name |
| `mdns.service` | String | Broadcast service name |

Sources: [properties.local.example:153-164]()

## Constants Reference

### System Configuration Diagram

```mermaid
graph TD
    subgraph "Configuration Categories"
        Server["Server Configuration"]
        Network["Network Configuration"]
        Services["Service Configuration"]
    end

    subgraph "Network Configuration"
        OpenVPN["OpenVPN Settings"]
        Proxy["Proxy Settings"]
        Bridge["Bridge Proxy"]
    end

    subgraph "Service Configuration"
        ADB["ADB Service"]
        SSH["SSH Service"]
        Port["Port Forwarding"]
        MDNS["mDNS Broadcast"]
        Cron["Scheduled Tasks"]
    end

    Server --> |"port, cert, etc."| ConfigFile["properties.local"]
    Network --> |"Connection Settings"| ConfigFile
    Services --> |"Service Enablement"| ConfigFile
    
    OpenVPN --> Network
    Proxy --> Network
    Bridge --> Network
    
    ADB --> Services
    SSH --> Services
    Port --> Services
    MDNS --> Services
    Cron --> Services
```

Sources: [properties.local.example]()

### Android Permissions

LAMDA provides constants for Android permissions that can be used when working with applications.

```mermaid
classDiagram
    class "Android Permissions" {
        PERMISSION_READ_SMS
        PERMISSION_READ_CALENDAR
        PERMISSION_CAMERA
        PERMISSION_RECORD_AUDIO
        PERMISSION_ACCESS_FINE_LOCATION
        PERMISSION_READ_CONTACTS
        PERMISSION_WRITE_EXTERNAL_STORAGE
        ... 
    }
    
    class "Permission Categories" {
        Storage
        Location
        Camera
        Microphone
        Contacts
        Calendar
        Phone
        SMS
    }
    
    "Android Permissions" --> "Permission Categories" : grouped by

    class "ApplicationOpStub" {
        grant(permission, mode)
        revoke(permission)
        is_permission_granted(permission)
    }
    
    "ApplicationOpStub" --> "Android Permissions" : uses
```

Here are the Android permission constants defined in LAMDA:

| Permission Constant | Value |
|---------------------|-------|
| `PERMISSION_READ_SMS` | android.permission.READ_SMS |
| `PERMISSION_READ_CALENDAR` | android.permission.READ_CALENDAR |
| `PERMISSION_READ_CALL_LOG` | android.permission.READ_CALL_LOG |
| `PERMISSION_ACCESS_FINE_LOCATION` | android.permission.ACCESS_FINE_LOCATION |
| `PERMISSION_CAMERA` | android.permission.CAMERA |
| `PERMISSION_RECORD_AUDIO` | android.permission.RECORD_AUDIO |
| `PERMISSION_READ_CONTACTS` | android.permission.READ_CONTACTS |
| `PERMISSION_WRITE_EXTERNAL_STORAGE` | android.permission.WRITE_EXTERNAL_STORAGE |

Sources: [lamda/const.py:6-36]()

### Activity Flags

Activity flags control how Android activities are started. LAMDA provides constants for these flags:

| Flag Constant | Value (Hex) |
|---------------|-------------|
| `FLAG_ACTIVITY_NEW_TASK` | 0x10000000 |
| `FLAG_ACTIVITY_CLEAR_TOP` | 0x04000000 |
| `FLAG_ACTIVITY_SINGLE_TOP` | 0x20000000 |
| `FLAG_ACTIVITY_CLEAR_TASK` | 0x00008000 |
| `FLAG_ACTIVITY_NO_HISTORY` | 0x40000000 |
| `FLAG_ACTIVITY_NO_ANIMATION` | 0x00010000 |
| `FLAG_ACTIVITY_REORDER_TO_FRONT` | 0x00020000 |

Sources: [lamda/const.py:38-62]()

## Client API Constants and Types

LAMDA provides a rich API for interacting with Android devices. These constants and types are used throughout the client API.

### Core Enumeration Types

```mermaid
graph TD
    subgraph "Core Enum Types"
        Corner["Corner"]
        Direction["Direction"]
        GproxyType["GproxyType"]
        GrantType["GrantType"]
        Group["Group"]
        OcrEngine["OcrEngine"]
        Key["Key/Keys"]
        KeyCode["KeyCode/KeyCodes"]
        MetaKeyCode["MetaKeyCode/MetaKeyCodes"]
        OpenVPNAuth["OpenVPNAuth"]
        OpenVPNEncryption["OpenVPNEncryption"]
        OpenVPNKeyDirection["OpenVPNKeyDirection"]
        OpenVPNCipher["OpenVPNCipher"]
        OpenVPNProto["OpenVPNProto"]
        ToastDuration["ToastDuration"]
        Orientation["Orientation"]
    end

    subgraph "Profile Types"
        OpenVPNProfile["OpenVPNProfile"]
        GproxyProfile["GproxyProfile"]
    end

    subgraph "UI Interaction Types"
        TouchMove["TouchMove"]
        TouchWait["TouchWait"]
        TouchDown["TouchDown"]
        TouchUp["TouchUp"]
        TouchSequence["TouchSequence"]
        TouchAction["TouchAction"]
    end

    subgraph "UI Selection Types"
        Selector["Selector"]
        Bound["Bound"]
        Point["Point"]
    end

    TouchMove --> TouchAction
    TouchWait --> TouchAction
    TouchDown --> TouchAction
    TouchUp --> TouchAction
    TouchAction --> TouchSequence
    
    Bound --> Point : contains
    Selector --> Bound : has
```

Sources: [lamda/client.py:198-236]()

### Type Descriptions

#### Core Types

| Type | Description |
|------|-------------|
| `Corner` | Specifies corners of UI elements (e.g., COR_CENTER, COR_TOP_LEFT) |
| `Direction` | Direction for swipe operations (e.g., DIR_UP, DIR_DOWN) |
| `GproxyType` | Type of global proxy (e.g., GPROXY_HTTP, GPROXY_SOCKS5) |
| `GrantType` | Permission grant types (e.g., GRANT_ALLOW, GRANT_DENY) |
| `Group` | System settings groups (e.g., GROUP_SYSTEM, GROUP_GLOBAL) |
| `Key` | Physical hardware keys (e.g., KEY_HOME, KEY_BACK) |
| `KeyCode` | Virtual key codes (e.g., KEYCODE_ENTER, KEYCODE_BACK) |
| `MetaKeyCode` | Meta keys for key combinations (e.g., META_SHIFT_LEFT_ON) |
| `ToastDuration` | Duration for toast messages (e.g., TD_SHORT, TD_LONG) |
| `Orientation` | Screen orientation (e.g., ORIEN_LANDSCAPE, ORIEN_PORTRAIT) |

Sources: [lamda/client.py:198-221]()

#### Network Types

| Type | Description |
|------|-------------|
| `OpenVPNAuth` | Authentication modes for OpenVPN |
| `OpenVPNEncryption` | Encryption modes for OpenVPN |
| `OpenVPNKeyDirection` | Key directions for OpenVPN TLS |
| `OpenVPNCipher` | Cipher types for OpenVPN |
| `OpenVPNProto` | Transport protocols for OpenVPN |
| `OpenVPNProfile` | Configuration for OpenVPN connection |
| `GproxyProfile` | Configuration for global proxy |

Sources: [lamda/client.py:215-225]()

#### UI Interaction Types

| Type | Description |
|------|-------------|
| `TouchMove` | Represents move gesture in touch sequence |
| `TouchWait` | Represents pause in touch sequence |
| `TouchDown` | Represents finger down in touch sequence |
| `TouchUp` | Represents finger up in touch sequence |
| `TouchAction` | Container for different touch actions |
| `TouchSequence` | Complete sequence of touch actions |
| `TouchBuilder` | Helper for building touch sequences |
| `Point` | X,Y coordinates on screen |
| `Bound` | Rectangle bounds with top, left, bottom, right |
| `Selector` | Selects UI elements by various criteria |

Sources: [lamda/client.py:227-296]()

### Service and Operation Stubs

```mermaid
graph LR
    subgraph "Device Class"
        device["Device"]
    end

    subgraph "Service Stubs"
        ui["UiAutomatorStub"]
        app["ApplicationStub"]
        file["FileStub"]
        util["UtilStub"]
        debug["DebugStub"]
        proxy["ProxyStub"]
        shell["ShellStub"]
        status["StatusStub"]
        settings["SettingsStub"]
        policy["SelinuxPolicyStub"]
        lock["LockStub"]
        wifi["WifiStub"]
        storage["StorageStub"]
    end

    subgraph "Operation Stubs"
        uiObj["ObjectUiAutomatorOpStub"]
        appObj["ApplicationOpStub"]
        storageObj["StorageOpStub"]
    end

    device --> ui
    device --> app
    device --> file
    device --> util
    device --> debug
    device --> proxy
    device --> shell
    device --> status
    device --> settings
    device --> policy
    device --> lock
    device --> wifi
    device --> storage
    
    ui --> uiObj : creates
    app --> appObj : creates
    storage --> storageObj : creates
```

Sources: [lamda/client.py:412-1910]()

## RPC Interface Types

The LAMDA system uses gRPC for client-server communication. Here are the key RPC services and their corresponding client stubs:

| Service Stub | Description |
|--------------|-------------|
| `UiAutomatorStub` | UI automation operations |
| `ApplicationStub` | Application management |
| `FileStub` | File operations |
| `UtilStub` | Utility operations |
| `DebugStub` | Debugging features |
| `ProxyStub` | Network proxy management |
| `ShellStub` | Shell command execution |
| `StatusStub` | System status information |
| `SettingsStub` | System settings management |
| `SelinuxPolicyStub` | SELinux policy management |
| `LockStub` | Device locking mechanisms |
| `WifiStub` | WiFi configuration |
| `StorageStub` | Storage operations |

Sources: [lamda/client.py:780-1438]()

## Selector Reference

The `Selector` type is a key mechanism for identifying UI elements in LAMDA. It supports the following attributes:

| Attribute | Description |
|-----------|-------------|
| `text` | Element text |
| `resourceId` | Element resource ID |
| `description` | Element content description |
| `packageName` | Element package name |
| `className` | Element class name |
| `textContains` | Element text contains substring |
| `descriptionContains` | Element description contains substring |
| `textStartsWith` | Element text starts with substring |
| `descriptionStartsWith` | Element description starts with substring |
| `textMatches` | Element text matches regex |
| `descriptionMatches` | Element description matches regex |
| `resourceIdMatches` | Element resource ID matches regex |
| `packageNameMatches` | Element package name matches regex |
| `classNameMatches` | Element class name matches regex |
| `checkable` | Element is checkable |
| `clickable` | Element is clickable |
| `focusable` | Element is focusable |
| `scrollable` | Element is scrollable |
| `longClickable` | Element is long-clickable |
| `enabled` | Element is enabled |
| `checked` | Element is checked |
| `focused` | Element is focused |
| `selected` | Element is selected |
| `index` | Element index |
| `instance` | Element instance number |

Sources: [lamda/client.py:517-566]()

## Touch Interaction Reference

For recording and replaying touch interactions, LAMDA provides the `TouchSequence` and related types. Here's how they relate:

```mermaid
graph TD
    subgraph "Touch Sequence Components"
        TouchSequence["TouchSequence"]
        TouchAction["TouchAction"]
        TouchDown["TouchDown"]
        TouchUp["TouchUp"]
        TouchMove["TouchMove"]
        TouchWait["TouchWait"]
    end

    subgraph "Touch Sequence Methods"
        appendAction["appendAction"]
        appendDown["appendDown"]
        appendMove["appendMove"]
        appendWait["appendWait"]
        appendUp["appendUp"]
        save["save"]
        load["load"]
    end

    subgraph "Touch Builder"
        TouchBuilder["TouchBuilder"]
        down["down"]
        move["move"]
        up["up"]
        wait["wait"]
        build["build"]
    end

    TouchSequence --> appendAction
    TouchSequence --> appendDown
    TouchSequence --> appendMove
    TouchSequence --> appendWait
    TouchSequence --> appendUp
    TouchSequence --> save
    TouchSequence --> load
    
    TouchAction --> TouchDown
    TouchAction --> TouchUp
    TouchAction --> TouchMove
    TouchAction --> TouchWait
    
    TouchSequence --> TouchAction : contains
    
    TouchBuilder --> down
    TouchBuilder --> move
    TouchBuilder --> up
    TouchBuilder --> wait
    TouchBuilder --> build : creates TouchSequence
```

Sources: [lamda/client.py:227-353]()

## Cryptography Support

LAMDA provides cryptography support for sensitive operations:

| Class | Description |
|-------|-------------|
| `BaseCryptor` | Base class for cryptographic operations |
| `FernetCryptor` | Implementation using Fernet symmetric encryption |

Sources: [lamda/client.py:306-326]()

## Runtime Permission Constants

LAMDA defines constants for Android runtime permissions to be used with application permission management:

| Group | Examples |
|-------|----------|
| **Location** | `PERMISSION_ACCESS_FINE_LOCATION`, `PERMISSION_ACCESS_COARSE_LOCATION` |
| **Storage** | `PERMISSION_READ_EXTERNAL_STORAGE`, `PERMISSION_WRITE_EXTERNAL_STORAGE` |
| **Camera/Media** | `PERMISSION_CAMERA`, `PERMISSION_RECORD_AUDIO` |
| **Contacts** | `PERMISSION_READ_CONTACTS`, `PERMISSION_WRITE_CONTACTS` |
| **Phone** | `PERMISSION_CALL_PHONE`, `PERMISSION_READ_PHONE_STATE` |
| **SMS** | `PERMISSION_READ_SMS`, `PERMISSION_SEND_SMS` |
| **Calendar** | `PERMISSION_READ_CALENDAR`, `PERMISSION_WRITE_CALENDAR` |
| **Sensors** | `PERMISSION_BODY_SENSORS`, `PERMISSION_ACTIVITY_RECOGNITION` |

Sources: [lamda/const.py:6-36]()

## Activity Flag Constants

Constants for controlling Android activity launching behavior:

| Category | Examples |
|----------|----------|
| **Task Management** | `FLAG_ACTIVITY_NEW_TASK`, `FLAG_ACTIVITY_CLEAR_TASK` |
| **History Control** | `FLAG_ACTIVITY_NO_HISTORY`, `FLAG_ACTIVITY_CLEAR_TOP` |
| **Visual Effects** | `FLAG_ACTIVITY_NO_ANIMATION` |
| **Navigation** | `FLAG_ACTIVITY_REORDER_TO_FRONT`, `FLAG_ACTIVITY_SINGLE_TOP` |

Sources: [lamda/const.py:38-62]()

## Extension Points

LAMDA provides extension points for custom functionality:

| Extension Type | Description |
|----------------|-------------|
| `CustomOcrBackend` | Interface for custom OCR implementations |
| `BaseCryptor` | Interface for custom cryptography implementations |

Sources: [lamda/client.py:299-310]()

## Client Interceptors

LAMDA uses interceptors to modify client-server communication behavior:

| Interceptor | Purpose |
|-------------|---------|
| `ClientLoggingInterceptor` | Logs RPC calls and parameters |
| `ClientSessionMetadataInterceptor` | Adds session metadata to RPC calls |
| `GrpcRemoteExceptionInterceptor` | Converts remote exceptions to local ones |

Sources: [lamda/client.py:356-408]()