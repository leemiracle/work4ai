<!-- source: DeepWiki mcp.deepwiki.com · repo crystal-lang/crystal · extra page Sockets and WebSockets · fetched 2026-11-17 -->

# Sockets and WebSockets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/std/data/static_file_handler/foo/bar.txt](spec/std/data/static_file_handler/foo/bar.txt)
- [spec/std/data/static_file_handler/test.txt.gz](spec/std/data/static_file_handler/test.txt.gz)
- [spec/std/http/server/handlers/error_handler_spec.cr](spec/std/http/server/handlers/error_handler_spec.cr)
- [spec/std/http/server/handlers/handler_spec.cr](spec/std/http/server/handlers/handler_spec.cr)
- [spec/std/http/server/handlers/log_handler_spec.cr](spec/std/http/server/handlers/log_handler_spec.cr)
- [spec/std/http/server/handlers/static_file_handler_spec.cr](spec/std/http/server/handlers/static_file_handler_spec.cr)
- [spec/std/http/server/handlers/websocket_handler_spec.cr](spec/std/http/server/handlers/websocket_handler_spec.cr)
- [spec/std/http/server/request_processor_spec.cr](spec/std/http/server/request_processor_spec.cr)
- [spec/std/http/server/response_spec.cr](spec/std/http/server/response_spec.cr)
- [spec/std/http/server/server_spec.cr](spec/std/http/server/server_spec.cr)
- [spec/std/http/web_socket_spec.cr](spec/std/http/web_socket_spec.cr)
- [spec/std/openssl/ssl/server_spec.cr](spec/std/openssl/ssl/server_spec.cr)
- [spec/std/socket/address_spec.cr](spec/std/socket/address_spec.cr)
- [spec/std/socket/addrinfo_spec.cr](spec/std/socket/addrinfo_spec.cr)
- [spec/std/socket/socket_spec.cr](spec/std/socket/socket_spec.cr)
- [spec/std/socket/spec_helper.cr](spec/std/socket/spec_helper.cr)
- [spec/std/socket/tcp_server_spec.cr](spec/std/socket/tcp_server_spec.cr)
- [spec/std/socket/tcp_socket_spec.cr](spec/std/socket/tcp_socket_spec.cr)
- [spec/std/socket/udp_socket_spec.cr](spec/std/socket/udp_socket_spec.cr)
- [spec/std/socket/unix_server_spec.cr](spec/std/socket/unix_server_spec.cr)
- [spec/std/socket/unix_socket_spec.cr](spec/std/socket/unix_socket_spec.cr)
- [spec/support/ssl.cr](spec/support/ssl.cr)
- [src/http/server.cr](src/http/server.cr)
- [src/http/server/context.cr](src/http/server/context.cr)
- [src/http/server/handler.cr](src/http/server/handler.cr)
- [src/http/server/handlers/error_handler.cr](src/http/server/handlers/error_handler.cr)
- [src/http/server/handlers/log_handler.cr](src/http/server/handlers/log_handler.cr)
- [src/http/server/handlers/static_file_handler.cr](src/http/server/handlers/static_file_handler.cr)
- [src/http/server/handlers/static_file_handler.html](src/http/server/handlers/static_file_handler.html)
- [src/http/server/handlers/websocket_handler.cr](src/http/server/handlers/websocket_handler.cr)
- [src/http/server/request_processor.cr](src/http/server/request_processor.cr)
- [src/http/server/response.cr](src/http/server/response.cr)
- [src/http/web_socket.cr](src/http/web_socket.cr)
- [src/http/web_socket/protocol.cr](src/http/web_socket/protocol.cr)
- [src/lib_c/x86_64-windows-msvc/c/netioapi.cr](src/lib_c/x86_64-windows-msvc/c/netioapi.cr)
- [src/openssl/ssl/server.cr](src/openssl/ssl/server.cr)
- [src/socket/address.cr](src/socket/address.cr)
- [src/socket/addrinfo.cr](src/socket/addrinfo.cr)
- [src/socket/ip_socket.cr](src/socket/ip_socket.cr)
- [src/socket/tcp_server.cr](src/socket/tcp_server.cr)
- [src/socket/tcp_socket.cr](src/socket/tcp_socket.cr)
- [src/socket/udp_socket.cr](src/socket/udp_socket.cr)
- [src/socket/unix_server.cr](src/socket/unix_server.cr)
- [src/socket/unix_socket.cr](src/socket/unix_socket.cr)

</details>



This page details Crystal's implementation of network sockets, including TCP, UDP, and UNIX domain sockets, as well as the `Addrinfo` resolution mechanism and the WebSocket protocol. It covers the core classes, their functionalities, and how they interact to provide robust networking capabilities.

## Socket Addresses and Address Resolution

Crystal provides an abstraction for network addresses through the `Socket::Address` hierarchy. This allows for handling different types of network endpoints uniformly.

### `Socket::Address`

The `Socket::Address` abstract struct [src/socket/address.cr:5-73]() serves as the base for all socket address types. It defines common properties like `family` (e.g., `Family::INET`, `Family::INET6`, `Family::UNIX`) and `size`.

It provides class methods for parsing addresses from `LibC::Sockaddr*` pointers [src/socket/address.cr:11-42]() and from URIs [src/socket/address.cr:44-67](). The URI parsing supports `ip://`, `tcp://`, `udp://` for IP addresses and `unix://` for UNIX domain sockets [src/socket/address.cr:53-62]().

Sources:
- [src/socket/address.cr:5-73]()
- [spec/std/socket/address_spec.cr:6-34]()

### `Socket::IPAddress`

The `Socket::IPAddress` struct [src/socket/address.cr:75-175]() represents IPv4 and IPv6 addresses. It stores the IP address and port number. Key features include:
- **Initialization**: Can be created from a string IP address and port [src/socket/address.cr:116-146]() or from a `LibC::SockaddrIn*` or `LibC::SockaddrIn6*` pointer [src/socket/address.cr:148-175]().
- **IPv6 Zone IDs**: Supports scoped/zoned IPv6 link-local addresses (e.g., `fe80::abcd%eth0`), handling both interface names and numerical indices for zone identification [src/socket/address.cr:126-141]().
- **String Representation**: Provides `to_s` and `address` methods for formatted output of IP addresses and ports [spec/std/socket/address_spec.cr:87-127]().
- **Domain Resolution**: `IPAddress` itself does not resolve domain names; it expects a literal IP address. For domain resolution, `Addrinfo.resolve` should be used [src/socket/address.cr:81-84]().

Sources:
- [src/socket/address.cr:75-175]()
- [spec/std/socket/address_spec.cr:36-147]()

### `Socket::UNIXAddress`

The `Socket::UNIXAddress` struct represents addresses for UNIX domain sockets, which are identified by a filesystem path [spec/std/socket/address_spec.cr:23-26]().

Sources:
- [src/socket/address.cr:18-18]()
- [spec/std/socket/address_spec.cr:23-26]()

### `Socket::Addrinfo`

The `Socket::Addrinfo` struct [src/socket/addrinfo.cr:20-26]() is responsible for resolving domain names and service names into a list of `Addrinfo` objects, each containing a `Socket::Address` and other socket-related information (family, type, protocol).

**Resolution Process**:
- The `self.resolve` method [src/socket/addrinfo.cr:49-96]() takes a domain, service, and optional parameters like family, type, protocol, and timeout.
- It uses `Crystal::System::Addrinfo.getaddrinfo` [src/socket/addrinfo.cr:150-159]() internally to perform the system-level lookup.
- Domain names are first converted to IDNA encoding using `URI::Punycode.to_ascii` [src/socket/addrinfo.cr:154]().
- It can yield multiple `Addrinfo` results, as a single domain might resolve to several IP addresses.
- Error handling is designed to allow trying multiple addresses before raising an exception [src/socket/addrinfo.cr:65-82]().

**Concurrency**:
- On most platforms, DNS queries are synchronous and block the thread [src/socket/addrinfo.cr:8-13]().
- On Windows 8 and higher, DNS queries are resolved asynchronously [src/socket/addrinfo.cr:14-16]().

**Convenience Methods**:
- `self.tcp(domain, service)` [src/socket/addrinfo.cr:171-173]() resolves for TCP sockets (stream type, TCP protocol).

Sources:
- [src/socket/addrinfo.cr:20-173]()
- [spec/std/socket/addrinfo_spec.cr:1-50]()

## Socket Types

Crystal provides classes for common socket types: TCP, UDP, and UNIX domain sockets. All socket classes inherit from a base `Socket` class.

### `Socket::TCPSocket`

The `Socket::TCPSocket` class implements client-side TCP connections.
- **Initialization**:
    - `TCPSocket.new(family)`: Creates a new TCP socket ready to be connected.
    - `TCPSocket.new(host, port, ...)`: Connects to a remote TCP server, performing DNS resolution via `Addrinfo.tcp`.
- **`open` method**: Provides a block-based API for managing socket lifecycle, ensuring the socket is closed after use.
- **TCP Options**:
    - `tcp_nodelay?` and `tcp_nodelay=`: Control the Nagle algorithm.
    - `tcp_keepalive_idle`, `tcp_keepalive_interval`, `tcp_keepalive_count`: Configure TCP keep-alive settings.

Sources:
- [src/socket/tcp_socket.cr:1-115]()
- [spec/std/socket/tcp_socket_spec.cr:1-100]()

### `Socket::TCPServer`

The `Socket::TCPServer` class implements server-side TCP functionality and includes the `Socket::Server` module.
- **Initialization**:
    - `TCPServer.new(family)`: Creates a new server socket.
    - `TCPServer.new(host, port, ...)`: Binds the server to a specific host and port, then starts listening for connections using `Addrinfo.tcp`.
    - `TCPServer.new(port, ...)`: Binds to all local interfaces on the specified port.
- **`accept?`**: Accepts an incoming client connection, returning a `TCPSocket` for the client or `nil` if the server is closed.

Sources:
- [src/socket/tcp_server.cr:1-126]()
- [spec/std/socket/tcp_server_spec.cr:1-80]()

### `Socket::UDPSocket`

The `Socket::UDPSocket` class provides User Datagram Protocol (UDP) socket functionality.
- **Initialization**: `UDPSocket.new(family)` creates a new UDP socket.
- **Sending/Receiving**:
    - `send(message)`: Sends a message to the connected peer.
    - `receive(max_message_size)`: Receives a text message and the sender's `IPAddress`.
- **Multicast Options**:
    - `multicast_loopback?` and `multicast_loopback=`: Control loopback for multicast packets.
    - `multicast_hops` and `multicast_hops=`: Control the hop limit (TTL).

Sources:
- [src/socket/udp_socket.cr:1-190]()
- [spec/std/socket/udp_socket_spec.cr:1-100]()

### `Socket::UNIXSocket` and `Socket::UNIXServer`

UNIX domain socket implementations for client (`UNIXSocket`) and server (`UNIXServer`) connections via local file paths. `UNIXServer` automatically cleans up existing files upon initialization and deletion [src/socket/unix_server.cr:40-105]().

Sources:
- [src/socket/unix_socket.cr:1-50]()
- [src/socket/unix_server.cr:24-106]()
- [spec/std/socket/unix_socket_spec.cr:1-60]()
- [spec/std/socket/unix_server_spec.cr:1-60]()

## WebSocket Protocol Implementation

Crystal's standard library includes a robust implementation of the WebSocket protocol, enabling both client and server-side WebSocket communication.

### `HTTP::WebSocket::Protocol`

The `HTTP::WebSocket::Protocol` class [src/http/web_socket/protocol.cr:13-49]() handles the low-level framing and unframing of WebSocket messages according to RFC 6455.

**Key Components**:
- **`GUID`**: A constant string used in the WebSocket handshake [src/http/web_socket/protocol.cr:14]().
- **`Flags` enum**: Defines frame flags like `FINAL`, `RSV1`, `RSV2`, `RSV3` [src/http/web_socket/protocol.cr:17-22]().
- **`Opcode` enum**: Defines frame opcodes such as `CONTINUATION`, `TEXT`, `BINARY`, `CLOSE`, `PING`, `PONG` [src/http/web_socket/protocol.cr:24-31]().
- **`PacketInfo` record**: Stores information about a received packet (opcode, size, final flag) [src/http/web_socket/protocol.cr:36-39]().

**Sending and Receiving**:
- `send(data : String)` and `send(data : Bytes)`: Send text or binary payloads [src/http/web_socket/protocol.cr:102-108]().
- `receive(buffer : Bytes)`: Reads an incoming frame into the buffer and returns `PacketInfo` [src/http/web_socket/protocol.cr:122-132]().
- `read_header` and `write_header`: Parse and construct frame headers [src/http/web_socket/protocol.cr:134-147](), [src/http/web_socket/protocol.cr:185-211]().

Sources:
- [src/http/web_socket/protocol.cr:13-263]()
- [spec/std/http/web_socket_spec.cr:1-211]()

### `HTTP::WebSocket`

The `HTTP::WebSocket` class [src/http/web_socket.cr:5-195]() provides a higher-level API for WebSocket communication, wrapping `HTTP::WebSocket::Protocol`. It supports block-based event callbacks (`on_ping`, `on_pong`, `on_message`, `on_binary`, `on_close`) and message streaming (`stream`) [src/http/web_socket.cr:57-76](), [src/http/web_socket.cr:126-131]().

Sources:
- [src/http/web_socket.cr:5-195]()
- [spec/std/http/web_socket_spec.cr:1-861]()

### `HTTP::WebSocketHandler`

The `HTTP::WebSocketHandler` class [src/http/server/handlers/websocket_handler.cr:17-93]() integrates WebSockets into `HTTP::Server`. It validates handshake headers (`Upgrade`, `Connection`, `Sec-WebSocket-Key`, `Sec-WebSocket-Version`), computes `Sec-WebSocket-Accept` using `WebSocket::Protocol.key_challenge`, sets the response status to `switching_protocols`, and yields to the user block with an upgraded `IO` stream [src/http/server/handlers/websocket_handler.cr:23-72]().

Sources:
- [src/http/server/handlers/websocket_handler.cr:17-93]()
- [spec/std/http/server/handlers/websocket_handler_spec.cr:1-50]()

### Diagram: WebSocket Communication Flow

```mermaid
graph TD
    subgraph Client["Client Entities"]
        C["HTTP::WebSocket.new"] -->|"1. Initiates Handshake"| WS_CLIENT_PROTOCOL["HTTP::WebSocket::Protocol"]
        WS_CLIENT_PROTOCOL -->|"2. Sends WebSocket Frames"| IO_CLIENT["IO"]
        IO_CLIENT -->|"3. Receives WebSocket Frames"| WS_CLIENT_PROTOCOL
        WS_CLIENT_PROTOCOL -->|"4. Processes Frames"| C
    end

    subgraph Server["Server Entities"]
        HTTP_SERVER["HTTP::Server"] -->|"A. Receives HTTP Request"| WS_HANDLER["HTTP::WebSocketHandler"]
        WS_HANDLER -->|"B. Checks Upgrade Request"| WS_HANDLER_VALIDATION["websocket_upgrade_request?"]
        WS_HANDLER_VALIDATION -- No --> NEXT_HANDLER["Call Next HTTP Handler"]
        WS_HANDLER_VALIDATION -- Yes --> WS_HANDLER_HANDSHAKE["Perform Handshake"]
        WS_HANDLER_HANDSHAKE -->|"C. Upgrades IO"| IO_SERVER["HTTP::Server::Response#upgrade"]
        IO_SERVER -->|"D. Creates Server Protocol"| WS_SERVER_PROTOCOL["HTTP::WebSocket::Protocol"]
        WS_SERVER_PROTOCOL -->|"E. Creates WebSocket Session"| WS_SERVER_SESSION["HTTP::WebSocket"]
        WS_SERVER_SESSION -->|"F. Processes Frames"| WS_SERVER_PROTOCOL
        WS_SERVER_PROTOCOL -->|"G. Sends WebSocket Frames"| IO_SERVER
    end

    IO_CLIENT <-->|"TCP/TLS Connection"| IO_SERVER
```
Diagram: WebSocket Communication Flow
Sources:
- [src/http/web_socket.cr:5-55]()
- [src/http/web_socket/protocol.cr:13-120]()
- [src/http/server/handlers/websocket_handler.cr:17-73]()

### Diagram: `HTTP::WebSocket` Message Processing

```mermaid
graph TD
    A["HTTP::WebSocket#receive?"] --> B["HTTP::WebSocket::Protocol#read_header"]
    B --> C["HTTP::WebSocket::Protocol#read_opcode"]
    C -- "Opcode::PING" --> D["Call @on_ping handler"]
    C -- "Opcode::PONG" --> E["Call @on_pong handler"]
    C -- "Opcode::CLOSE" --> F["Call @on_close handler"]
    C -- "TEXT/BINARY/CONTINUATION" --> G["HTTP::WebSocket::Protocol#read_payload"]
    G --> H{"Is Frame Final?"}
    H -- No --> I["Append payload to @current_message"]
    H -- Yes --> J{"Determine Message Type"}
    J -- Text Message --> K["Convert @current_message to String"]
    J -- Binary Message --> L["Return @current_message as Bytes"]
    K --> M["Call @on_message handler"]
    L --> N["Call @on_binary handler"]
    M --> O["Return String message"]
    N --> P["Return Bytes message"]
    I --> A
    D --> A
    E --> A
    F --> Q["Set @closed = true, Break loop"]
    Q --> R["Return nil"]
```
Diagram: `HTTP::WebSocket` Message Processing
Sources:
- [src/http/web_socket.cr:183-209]()
- [src/http/web_socket/protocol.cr:120-242]()

---

