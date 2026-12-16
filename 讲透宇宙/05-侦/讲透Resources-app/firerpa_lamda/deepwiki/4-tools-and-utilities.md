<!-- source: DeepWiki mcp.deepwiki.com · repo firerpa/lamda · page 4 Tools and Utilities · fetched 2026-11-16 -->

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

