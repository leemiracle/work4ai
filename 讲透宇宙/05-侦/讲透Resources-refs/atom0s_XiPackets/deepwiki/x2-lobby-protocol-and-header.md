<!-- source: DeepWiki mcp.deepwiki.com · repo atom0s/XiPackets · extra page Lobby Protocol and Header · fetched 2026-11-16 -->

# Lobby Protocol and Header

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lobby/CharacterInfo.md](lobby/CharacterInfo.md)
- [lobby/Protocol.md](lobby/Protocol.md)
- [lobby/S2C_0x0005_ResponseKey.md](lobby/S2C_0x0005_ResponseKey.md)
- [lobby/S2C_0x000B_ResponseNextLogin.md](lobby/S2C_0x000B_ResponseNextLogin.md)
- [lobby/S2C_0x0020_ResponseChrInfo2.md](lobby/S2C_0x0020_ResponseChrInfo2.md)
- [lobby/S2C_0x0023_ResponseWorldList.md](lobby/S2C_0x0023_ResponseWorldList.md)

</details>



## Purpose and Scope
This page documents the low-level transport and header specification of the Final Fantasy XI PlayOnline `lobby` server protocol. It details the TCP connection lifecycle managed via `GcMainSys`, the fixed 32-byte packet header format (including the `IXFF` magic constant in the terminator field), MD5 session keying mechanics, and the end-to-end request/response transaction flows.

---

## 1. Lobby Network Fundamentals and Connection Initialization

The lobby protocol operates over a TCP socket connecting to port `54001` [lobby/Protocol.md:19-20] via domain resolution of `ffxi00.pol.com` [lobby/Protocol.md:25]. When the client initializes, core networking pointers are maintained inside the `GcMainSys` game object [lobby/Protocol.md:21]. The lobby TCP socket instance is stored at `GcMainSys->pTcpObject`, while IP addresses and ports for downstream services (such as the cache/search server at `GcMainSys->pCacheClient`) are tracked globally [lobby/Protocol.md:23].

The client creates a non-blocking TCP socket with customized socket options for buffer management (`SO_RCVBUF` and `SO_SNDBUF` set to `0x10000`) before establishing the connection [lobby/Protocol.md:36-61]:

```cpp
const auto host = ::gethostbyname("ffxi00.pol.com");
sockaddr_in addr{};
std::memcpy(&addr.sin_addr, host->h_addr_list[0], host->h_length);
const auto sock = ::socket(AF_INET, SOCK_STREAM, IPPROTO_TCP);
u_long arg = 1;
::ioctlsocket(sock, FIONBIO, &arg);
::setsockopt(sock, SOL_SOCKET, SO_DEBUG, reinterpret_cast<const char*>(&arg), 4);
::setsockopt(sock, SOL_SOCKET, SO_REUSEADDR, reinterpret_cast<const char*>(&arg), 4);
arg = 0x10000;
::setsockopt(sock, SOL_SOCKET, SO_RCVBUF, reinterpret_cast<const char*>(&arg), 4);
::setsockopt(sock, SOL_SOCKET, SO_SNDBUF, reinterpret_cast<const char*>(&arg), 4);
::connect(sock, reinterpret_cast<const struct sockaddr*>(&addr), sizeof(sockaddr_in));
```

Sources: [lobby/Protocol.md:19-61]()

---

## 2. Lobby Packet Header Structure

Every packet transmitted across the lobby TCP stream begins with a mandatory 32-byte header. Across server responses such as `ResponseChrInfo2`, `ResponseWorldList`, `ResponseNextLogin`, and `ResponseKey`, this header layout remains constant [lobby/S2C_0x0020_ResponseChrInfo2.md:43-62], [lobby/S2C_0x0023_ResponseWorldList.md:26-44], [lobby/S2C_0x000B_ResponseNextLogin.md:19-43], [lobby/S2C_0x0005_ResponseKey.md:17-36]:

```cpp
struct lobby_header_t
{
    uint32_t            packet_size;                // Total packet size in bytes
    uint32_t            terminator;                 // Magic constant (e.g., 0x49584646 / "IXFF")
    uint32_t            command;                    // Command or OpCode number
    uint8_t             identifer[16];              // MD5 hash or session identifier
};
```

### Header Field Breakdown
- **`packet_size` (`uint32_t`)**: The total size of the packet including the 32-byte header.
- **`terminator` (`uint32_t`)**: Functions as a magic constant validation check, typically populated with the ASCII string value `IXFF` (`0x49584646`) [lobby/S2C_0x0020_ResponseChrInfo2.md:146-148].
- **`command` (`uint32_t`)**: The opcode identifying the specific message type (e.g., `0x0005` for `ResponseKey` [lobby/S2C_0x0005_ResponseKey.md:7], `0x0020` for `ResponseChrInfo2` [lobby/S2C_0x0020_ResponseChrInfo2.md:7]).
- **`identifer` (`uint8_t[16]`)**: A 16-byte buffer holding session verification data or MD5 hash tracking identifiers (often initialized with string patterns like `HASH` in reverse-engineered traces) [lobby/S2C_0x0020_ResponseChrInfo2.md:146-148].

Sources: [lobby/S2C_0x0020_ResponseChrInfo2.md:43-62], [lobby/S2C_0x0023_ResponseWorldList.md:26-44], [lobby/S2C_0x000B_ResponseNextLogin.md:19-43], [lobby/S2C_0x0005_ResponseKey.md:17-36]()

---

## 3. MD5 Session Keying and Authentication

Following the initial `RequestLobbyLogin` transmission from the client, the lobby server validates the PlayOnline authentication ticket and responds with `ResponseKey` (`0x0005`) [lobby/Protocol.md:73-74], [lobby/S2C_0x0005_ResponseKey.md:7-12]. 

This packet delivers the cryptographic session parameters:
- **`key` (`uint32_t`)**: An MD5 session key utilized by the client for payload verification and hashing in subsequent requests [lobby/S2C_0x0005_ResponseKey.md:33,47-49].
- **`excode_server` (`uint32_t`)**: Bitmask flags indicating the expansion packs available on the server [lobby/S2C_0x0005_ResponseKey.md:34,51-53].
- **`excode_server2` (`uint32_t`)**: Additional service bit flags indicating registered extra features (e.g., security tokens, additional mog gardern/wardrobe containers) [lobby/S2C_0x0005_ResponseKey.md:35,55-57].

Sources: [lobby/Protocol.md:73-74], [lobby/S2C_0x0005_ResponseKey.md:7-57]()

---

## 4. Overall Request/Response Sequence

Communication over port `54001` strictly follows a synchronous request/response pattern driven entirely by client requests; the lobby server never initiates unsolicited transmissions [lobby/Protocol.md:65].

### Diagram: Lobby Initialization and Login Flow

```mermaid
graph TD
    subgraph "Code Entity Space"
        GcMainSys["GcMainSys::pTcpObject"]
        ReqLogin["RequestLobbyLogin"]
        RespKey["ResponseKey (0x0005)"]
        ReqChr["RequestGetChr"]
        RespChr["ResponseChrInfo2 (0x0020)"]
    end

    subgraph "Natural Language Space"
        Client["Lobby Client"] -->|Connects via TCP 54001| Server["Lobby Server"]
        Client -->|Sends Authentication Ticket| ReqLogin
        Server -->|Returns MD5 Key & Expansions| RespKey
        Client -->|Requests Content IDs| ReqChr
        Server -->|Returns lpkt_chr_info2 Array| RespChr
    end

    GcMainSys --- Client
```
Sources: [lobby/Protocol.md:19-79], [lobby/S2C_0x0020_ResponseChrInfo2.md:28-62], [lobby/S2C_0x0005_ResponseKey.md:16-36]()

### Diagram: Character Selection and World Hand-off

```mermaid
graph TD
    subgraph "Code Entity Space"
        ReqSel["RequestSelectChr"]
        RespNext["ResponseNextLogin (0x000B)"]
        WorldConn["Game & Search Servers"]
    end

    subgraph "Natural Language Space"
        Client["Lobby Client"] -->|Selects Character Slot| ReqSel
        Server["Lobby Server"] -->|Sends server_ip & cache_ip| RespNext
        Client -->|Disconnects Lobby & Connects| WorldConn
    end
```
Sources: [lobby/Protocol.md:91-97], [lobby/S2C_0x000B_ResponseNextLogin.md:19-43]()

---

## 5. Notes.md Oddities and Implementation Quirks

- **Zero-Character Edge Cases**: While `ResponseChrInfo2` theoretically supports an empty character list (`packet_size = 0x20`), PlayOnline client enforcement logic blocks execution if no valid content IDs or creation slots exist [lobby/S2C_0x0020_ResponseChrInfo2.md:14-16].
- **Server ID Representation**: Identifiers like `ffxi_id` and `ffxi_id_world` combine to map accounts across specific game worlds, requiring careful bit-shifting (e.g., combining high and low bytes across `ffxi_id_world_tbl`) [lobby/S2C_0x0020_ResponseChrInfo2.md:30-37].
- **Unused Fields**: Several structures such as `TC_OPERATION_MAKE` embed legacy fields (e.g., `gen_flag`, `world_no`) that are initialized by the server but ignored or unused by the modern client implementation [lobby/CharacterInfo.md:115-155].

Sources: [lobby/S2C_0x0020_ResponseChrInfo2.md:14-37], [lobby/CharacterInfo.md:115-155]()

---

