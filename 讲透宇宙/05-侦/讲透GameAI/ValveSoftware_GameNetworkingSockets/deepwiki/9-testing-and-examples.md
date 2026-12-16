<!-- source: DeepWiki mcp.deepwiki.com · repo ValveSoftware/GameNetworkingSockets · page 9 Testing and Examples · fetched 2026-11-12 -->

# Testing and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/example_chat.cpp
- src/common/crypto.cpp
- src/common/crypto.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel_misc.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp
- tests/make_test_certs.py
- tests/stun_server.py
- tests/test_connection.cpp
- tests/test_crypto.cpp
- tests/test_p2p.cpp
- tests/test_p2p.py
- tests/test_pki.cpp

</details>



This document provides an overview of the test suite and example applications included with the GameNetworkingSockets library. These tools help verify the library's functionality, demonstrate proper usage patterns, and provide reference implementations for common networking scenarios.

For information about testing network conditions in your own application, see [Network Statistics and Diagnostics](#6).

## Testing Framework Overview

The library includes a common testing framework that provides utilities for initialization, logging, and test execution. This is defined in the `tests/test_common.h` and `tests/test_common.cpp` files.

```mermaid
classDiagram
    class TEST_Functions {
        +TEST_Init(identity)
        +TEST_InitLog(filename)
        +TEST_Printf(format, ...)
        +TEST_Fatal(format, ...)
        +TEST_PumpCallbacks()
        +TEST_Kill()
    }
    
    class TestUtils {
        +DebugOutput(type, message)
    }
    
    TEST_Functions --> TestUtils
```

The framework provides several key functions:
- `TEST_Init`: Initializes the library with a specified identity.
- `TEST_InitLog`: Sets up logging to a file.
- `TEST_Printf`: Outputs formatted text to logs.
- `TEST_PumpCallbacks`: Processes callbacks from the library.
- `TEST_Fatal`: Reports fatal errors and exits.
- `TEST_Kill`: Shuts down the library.

Sources: [tests/test_connection.cpp:1-17](), [tests/test_p2p.cpp:1-15]()

## Connection Tests

The connection tests in `tests/test_connection.cpp` validate the core functionality of the library, including connection establishment, message delivery, and performance under various network conditions.

### Basic Connection Test Flow

The connection tests create a client and server using `SFakePeer` [tests/test_connection.cpp:46-174](), establish a connection, and exchange `TestMsg` [tests/test_connection.cpp:36-44]() structures.

```mermaid
sequenceDiagram
    participant Client as "SFakePeer (Client)"
    participant Server as "SFakePeer (Server)"
    
    Note over Client,Server: Setup Phase
    Client->>Client: Reset()
    Server->>Server: Reset()
    Server->>Server: CreateListenSocketIP
    Client->>Client: ConnectByIPAddress
    
    Note over Client,Server: Connection Phase
    Client->>Server: Connection Request
    Server->>Client: Accept Connection
    
    Note over Client,Server: Test Phase
    Client->>Server: SendRandomMessage()
    Server->>Client: SendRandomMessage()
    
    Note over Client,Server: Verification Phase
    Client->>Client: Recv() & Verify MsgNum
    Server->>Server: Recv() & Verify MsgNum
    
    Note over Client,Server: Cleanup Phase
    Client->>Server: CloseConnection()
    Server->>Client: CloseConnection()
```

Sources: [tests/test_connection.cpp:179-240](), [tests/test_connection.cpp:486-566]()

### Network Condition Testing

The library provides extensive capabilities to simulate various network conditions via the `k_ESteamNetworkingConfig_FakePacket*` configuration values [tests/test_connection.cpp:375-383](). The `TestNetworkConditions` function tests connections under specific rates, loss, and lag [tests/test_connection.cpp:362-484]().

| Configuration Option | Description |
|----------------------|-------------|
| `k_ESteamNetworkingConfig_FakePacketLoss_Send` | Percentage of packets to drop (outbound) |
| `k_ESteamNetworkingConfig_FakePacketLag_Send` | Additional latency in ms (outbound) |
| `k_ESteamNetworkingConfig_FakePacketReorder_Send` | Percentage of packets to reorder (outbound) |

Sources: [tests/test_connection.cpp:375-383](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp:5-10]()

## P2P and NAT Testing

The P2P tests demonstrate peer-to-peer connection establishment, NAT traversal, and message exchange. These tests often utilize a Python orchestration framework.

For details, see [P2P Testing](#9.2).

### Mock Network Infrastructure
The library includes a sophisticated mock network system for testing P2P scenarios without real hardware. This system uses `TEST_mocknetwork_config_t` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h:72-82]() to define:
- **NAT Gateways**: Defined by `TEST_mocknetwork_gateway_t` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h:31-49](), supporting NAT types like `Symmetric` and `FullCone`.
- **Network Interfaces**: Defined by `TEST_mocknetwork_interface_t` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h:51-70]().

### P2P Test Orchestration
The `tests/test_p2p.py` script manages the lifecycle of P2P tests by running three processes: two clients and a dummy signaling service [tests/test_p2p.py:3-4](). It also monitors ICE counters (e.g., `TEST_ICE_ctr_...`) to verify the route type [tests/test_p2p.py:123-128]().

```mermaid
graph TD
    subgraph "Python Orchestrator (test_p2p.py)"
        PY[test_p2p.py]
    end

    subgraph "Processes"
        SIG[trivial_signaling_server]
        C1[test_p2p --client]
        C2[test_p2p --server]
        STUN[stun_server.py]
    end

    PY -->|Spawns| SIG
    PY -->|Spawns| STUN
    PY -->|Spawns| C1
    PY -->|Spawns| C2
    
    C1 <-->|Signaling| SIG
    C2 <-->|Signaling| SIG
    C1 -->|STUN/TURN| STUN
    C2 -->|STUN/TURN| STUN
    C1 <-->|P2P Data| C2
```

Sources: [tests/test_p2p.py:77-135](), [tests/test_p2p.cpp:157-191](), [tests/stun_server.py:1-7]()

## Example Applications

### Chat Example Application
The chat example demonstrates a simple client-server application. It covers basic library initialization via `GameNetworkingSockets_Init` [examples/example_chat.cpp:97]() and connection handling.

For details, see [Chat Example Application](#9.1).

### Cryptography and PKI Tests
The library includes specific tests for its security layer:
- **test_crypto.cpp**: Validates AES-GCM encryption, Base64 encoding, and hex processing [tests/test_crypto.cpp:75-172](). It uses NIST test vectors for validation [tests/test_crypto.cpp:176-185]().
- **test_pki.cpp**: Tests the certificate store and Public Key Infrastructure (PKI). It simulates certificate generation [tests/test_pki.cpp:15-40]() and revocation [tests/test_pki.cpp:101-102]().

Sources: [tests/test_crypto.cpp:5-20](), [tests/test_pki.cpp:1-13]()

## Summary of Test Executables

| File | Purpose | Key Symbols |
|------|---------|-------------|
| `test_connection.cpp` | Core protocol and lane testing | `SFakePeer`, `TestMsg` |
| `test_p2p.cpp` | P2P and NAT traversal testing | `ITrivialSignalingClient`, `PrintRouteInfo` |
| `test_crypto.cpp` | Cryptographic primitive validation | `CCrypto::HexEncode`, `AES_GCM_EncryptContext` |
| `test_pki.cpp` | Certificate and identity validation | `CertStore_AddCertFromBase64`, `CMsgSteamDatagramCertificate` |
| `example_chat.cpp` | High-level API usage example | `ChatServer`, `ChatClient` |

Sources: [tests/test_connection.cpp:24-29](), [tests/test_p2p.cpp:27-34](), [src/common/crypto.h:74-111](), [examples/example_chat.cpp:231-617]()

---

