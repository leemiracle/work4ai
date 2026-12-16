<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-fakenet-ng · page 5 Listeners System · fetched 2026-11-16 -->

# Listeners System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fakenet/configs/debug.ini](fakenet/configs/debug.ini)
- [fakenet/listeners/ProxyListener.py](fakenet/listeners/ProxyListener.py)
- [fakenet/listeners/__init__.py](fakenet/listeners/__init__.py)

</details>



This document covers the FakeNet-NG listener architecture, which provides service emulation for intercepted network traffic. The listeners system implements protocol-specific service handlers that respond to client requests, creating realistic network service environments for malware analysis. For details about specific protocol implementations, see [Proxy Listener](#5.1), [HTTP Listener](#5.2), [Network Protocol Listeners](#5.3), and [Communication Protocol Listeners](#5.4).

## Architecture Overview

The listeners system operates as a modular service emulation layer that receives traffic from the diverters and provides appropriate protocol responses. The system is built around a plugin-based architecture where each listener implements a specific network protocol or service.

### Core Components

The listener architecture consists of several key components working together:

```mermaid
graph TB
    subgraph "Traffic Flow"
        Diverter["Diverter<br/>(Traffic Interception)"]
        ProxyTCP["ProxyTCPListener<br/>Port 38926"]
        ProxyUDP["ProxyUDPListener<br/>Port 38926"]
    end
    
    subgraph "Protocol Detection"
        GetTopListener["get_top_listener()<br/>Function"]
        TasteMethod["listener.taste()<br/>Method"]
        SSLDetector["ssl_detector.looks_like_ssl()"]
    end
    
    subgraph "Service Handlers"
        HTTPListener["HTTPListener<br/>Port 80, 443"]
        DNSListener["DNSListener<br/>Port 53"]
        SMTPListener["SMTPListener<br/>Port 25"]
        FTPListener["FTPListener<br/>Port 21"]
        RawListener["RawListener<br/>Port 1337"]
        Others["IRCListener, TFTPListener<br/>POPListener"]
    end
    
    subgraph "Server Infrastructure"
        ThreadedTCPServer["ThreadedTCPServer<br/>socketserver.ThreadingMixIn"]
        ThreadedUDPServer["ThreadedUDPServer<br/>socketserver.ThreadingMixIn"]
        TCPHandler["ThreadedTCPRequestHandler"]
        UDPHandler["ThreadedUDPRequestHandler"]
    end
    
    Diverter --> ProxyTCP
    Diverter --> ProxyUDP
    
    ProxyTCP --> GetTopListener
    ProxyUDP --> GetTopListener
    GetTopListener --> TasteMethod
    GetTopListener --> SSLDetector
    
    TasteMethod --> HTTPListener
    TasteMethod --> DNSListener
    TasteMethod --> SMTPListener
    TasteMethod --> FTPListener
    TasteMethod --> RawListener
    TasteMethod --> Others
    
    ProxyTCP --> ThreadedTCPServer
    ProxyUDP --> ThreadedUDPServer
    ThreadedTCPServer --> TCPHandler
    ThreadedUDPServer --> UDPHandler
```

Sources: [fakenet/listeners/ProxyListener.py:1-362](), [fakenet/listeners/__init__.py:1-17]()

### Listener Discovery and Loading

The listener system uses a module-based discovery mechanism where all available listeners are imported through the `__init__.py` file:

| Listener Module | Protocol | Default Port | Purpose |
|-----------------|----------|--------------|---------|
| `HTTPListener` | TCP | 80, 443 | Web server emulation |
| `DNSListener` | UDP | 53 | DNS resolution service |
| `SMTPListener` | TCP | 25 | Email sending service |
| `FTPListener` | TCP | 21 | File transfer service |
| `IRCListener` | TCP | 6667 | Chat protocol service |
| `TFTPListener` | UDP | 69 | Trivial file transfer |
| `POPListener` | TCP | 110 | Email retrieval service |
| `RawListener` | TCP/UDP | 1337 | Generic echo service |
| `ProxyListener` | TCP/UDP | 38926 | Protocol detection router |

Sources: [fakenet/listeners/__init__.py:3-12](), [fakenet/configs/debug.ini:31-70]()

## Protocol Detection and Routing System

The `ProxyListener` class serves as the central traffic routing system, implementing intelligent protocol detection through the `get_top_listener()` function and individual listener `taste()` methods.

### Traffic Processing Pipeline

```mermaid
flowchart TD
    IncomingPacket["Incoming Network Packet"]
    
    subgraph "ProxyListener Processing"
        RecvData["remote_sock.recv(BUF_SZ, MSG_PEEK)"]
        SSLCheck["ssl_detector.looks_like_ssl(data)"]
        SSLWrap["sslwrapper.wrap_socket()"]
        GetListener["get_top_listener(config, data, listeners, diverter)"]
    end
    
    subgraph "Protocol Detection Loop"
        TasteLoop["for listener in listeners:"]
        CallTaste["confidence = listener.taste(data, dport)"]
        CompareConfidence["if confidence > top_confidence"]
        UpdateTop["top_listener = listener"]
    end
    
    subgraph "Connection Establishment"
        CreateSocket["ThreadedTCPClientSocket()"]
        ConnectListener["listener_sock.connect()"]
        MapPorts["diverterListenerCallbacks.mapProxySportToOrigSport()"]
        ProxyData["Bidirectional data proxying"]
    end
    
    IncomingPacket --> RecvData
    RecvData --> SSLCheck
    SSLCheck -->|"SSL Detected"| SSLWrap
    SSLCheck -->|"Plain Text"| GetListener
    SSLWrap --> GetListener
    
    GetListener --> TasteLoop
    TasteLoop --> CallTaste
    CallTaste --> CompareConfidence
    CompareConfidence -->|"Higher Confidence"| UpdateTop
    UpdateTop --> TasteLoop
    CompareConfidence -->|"Lower Confidence"| TasteLoop
    TasteLoop -->|"All Listeners Tested"| CreateSocket
    
    CreateSocket --> ConnectListener
    ConnectListener --> MapPorts
    MapPorts --> ProxyData
```

Sources: [fakenet/listeners/ProxyListener.py:164-183](), [fakenet/listeners/ProxyListener.py:185-277]()

### SSL/TLS Handling

The proxy listener implements comprehensive SSL/TLS support through the `SSLWrapper` class and `ssl_detector` utilities:

```mermaid
graph LR
    subgraph "SSL Detection"
        IncomingData["Incoming Data"]
        SSLDetector["ssl_detector.looks_like_ssl()"]
        PlainText["Plain Text Path"]
        SSLPath["SSL/TLS Path"]
    end
    
    subgraph "SSL Processing"
        SSLWrapper["SSLWrapper<br/>config: cert_dir, static_ca"]
        WrapSocket["wrap_socket(remote_sock)"]
        DecryptedData["Decrypted Data"]
    end
    
    subgraph "Certificate Management"
        CertDir["cert_dir: configs/temp_certs"]
        StaticCA["static_ca configuration"]
        CACert["ca_cert, ca_key files"]
    end
    
    IncomingData --> SSLDetector
    SSLDetector -->|"No SSL Headers"| PlainText
    SSLDetector -->|"SSL Headers Detected"| SSLPath
    
    SSLPath --> SSLWrapper
    SSLWrapper --> WrapSocket
    WrapSocket --> DecryptedData
    
    SSLWrapper --> CertDir
    SSLWrapper --> StaticCA
    SSLWrapper --> CACert
```

Sources: [fakenet/listeners/ProxyListener.py:56-63](), [fakenet/listeners/ProxyListener.py:213-222]()

## Request Handler Architecture

The listener system implements separate request handlers for TCP and UDP protocols, each designed to handle the specific requirements of their respective transport protocols.

### TCP Request Processing

The `ThreadedTCPRequestHandler` manages persistent connections with bidirectional data flow:

```mermaid
sequenceDiagram
    participant Client
    participant TCPHandler as "ThreadedTCPRequestHandler"
    participant SSLWrapper as "SSLWrapper"
    participant GetTopListener as "get_top_listener()"
    participant TargetListener as "Selected Listener"
    participant ClientSocket as "ThreadedTCPClientSocket"
    
    Client->>TCPHandler: "TCP Connection + Data"
    TCPHandler->>TCPHandler: "recv(BUF_SZ, MSG_PEEK)"
    TCPHandler->>SSLWrapper: "looks_like_ssl(data)"
    
    alt SSL Detected
        SSLWrapper->>TCPHandler: "wrap_socket(remote_sock)"
        TCPHandler->>TCPHandler: "ssl_remote_sock.recv(BUF_SZ)"
    end
    
    TCPHandler->>GetTopListener: "get_top_listener(config, data, listeners)"
    GetTopListener->>TargetListener: "listener.taste(data, dport)"
    TargetListener->>GetTopListener: "confidence score"
    GetTopListener->>TCPHandler: "top_listener"
    
    TCPHandler->>ClientSocket: "ThreadedTCPClientSocket(local_ip, listener.port)"
    ClientSocket->>TargetListener: "connect()"
    TCPHandler->>TCPHandler: "mapProxySportToOrigSport()"
    
    loop Bidirectional Proxy
        TCPHandler->>ClientSocket: "remote_q.put(client_data)"
        ClientSocket->>TargetListener: "sock.send(data)"
        TargetListener->>ClientSocket: "response_data"
        ClientSocket->>TCPHandler: "listener_q.put(response_data)"
        TCPHandler->>Client: "send(response_data)"
    end
```

Sources: [fakenet/listeners/ProxyListener.py:185-277](), [fakenet/listeners/ProxyListener.py:114-157]()

### UDP Request Processing

The `ThreadedUDPRequestHandler` handles stateless UDP communications with a simpler request-response pattern:

```mermaid
flowchart TD
    UDPPacket["UDP Packet from Client"]
    ExtractData["data = request[0]<br/>remote_sock = request[1]"]
    LogPacket["logger.debug('Received UDP packet')"]
    GetTopListener["get_top_listener(config, data, listeners)"]
    
    subgraph "UDP Socket Handling"
        CreateSocket["socket.socket(AF_INET, SOCK_DGRAM)"]
        BindSocket["sock.bind((local_ip, 0))"]
        GetNewPort["new_sport = sock.getsockname()[1]"]
        MapPort["mapProxySportToOrigSport('UDP', orig_src_port, new_sport)"]
    end
    
    SendToListener["sock.sendto(data, (local_ip, listener.port))"]
    ReceiveReply["reply = sock.recv(BUF_SZ)"]
    CloseSocket["sock.close()"]
    SendReply["remote_sock.sendto(reply, (orig_src_ip, orig_src_port))"]
    
    UDPPacket --> ExtractData
    ExtractData --> LogPacket
    LogPacket --> GetTopListener
    GetTopListener --> CreateSocket
    CreateSocket --> BindSocket
    BindSocket --> GetNewPort
    GetNewPort --> MapPort
    MapPort --> SendToListener
    SendToListener --> ReceiveReply
    ReceiveReply --> CloseSocket
    CloseSocket --> SendReply
```

Sources: [fakenet/listeners/ProxyListener.py:278-321]()

## Configuration Integration

The listener system integrates with FakeNet-NG's INI-based configuration system, allowing fine-grained control over listener behavior and deployment.

### Configuration Structure

Each listener can be configured with specific parameters through dedicated configuration sections:

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        ConfigFile["debug.ini"]
        FakeNetSection["[FakeNet]<br/>DivertTraffic: Yes"]
        DiverterSection["[Diverter]<br/>DefaultTCPListener, DefaultUDPListener"]
    end
    
    subgraph "Listener Sections"
        DNSConfig["[DNS Server]<br/>Port: 53, Protocol: UDP<br/>ResponseA, ResponseMX"]
        RawTCPConfig["[RawTCPListener]<br/>Port: 1337, Protocol: TCP<br/>UseSSL: No"]
        SMTPConfig["[SMTPListener]<br/>Port: 25, Protocol: TCP<br/>UseSSL: No"]
        POPConfig["[POPServer]<br/>Port: 110, Protocol: TCP<br/>Timeout: 30"]
    end
    
    subgraph "ProxyListener Config"
        ProxyConfig["ProxyListener Configuration<br/>cert_dir, networkmode<br/>static_ca, ca_cert, ca_key"]
    end
    
    ConfigFile --> FakeNetSection
    ConfigFile --> DiverterSection
    ConfigFile --> DNSConfig
    ConfigFile --> RawTCPConfig
    ConfigFile --> SMTPConfig
    ConfigFile --> POPConfig
    
    DiverterSection --> ProxyConfig
```

### Listener Initialization Process

The `ProxyListener.__init__()` method demonstrates the configuration-driven initialization pattern used across the listener system:

| Configuration Key | Purpose | Default Value |
|-------------------|---------|---------------|
| `protocol` | Transport protocol (TCP/UDP) | Required |
| `port` | Listen port number | Required |
| `ipaddr` | Bind IP address | Required |
| `cert_dir` | SSL certificate directory | `configs/temp_certs` |
| `networkmode` | Network operation mode | None |
| `static_ca` | Use static CA certificate | `No` |
| `ca_cert` | CA certificate file path | None |
| `ca_key` | CA private key file path | None |

Sources: [fakenet/listeners/ProxyListener.py:25-46](), [fakenet/configs/debug.ini:31-70]()

The listeners system provides the core service emulation capabilities that make FakeNet-NG effective for dynamic malware analysis, with the `ProxyListener` serving as the intelligent traffic router that ensures each network protocol receives appropriate handling through specialized listener implementations.

---

