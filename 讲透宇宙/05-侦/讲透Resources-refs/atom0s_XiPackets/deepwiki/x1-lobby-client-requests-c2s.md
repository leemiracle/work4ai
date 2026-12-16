<!-- source: DeepWiki mcp.deepwiki.com · repo atom0s/XiPackets · extra page Lobby Client Requests (C2S) · fetched 2026-11-16 -->

# Lobby Client Requests (C2S)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lobby/C2S_0x0026_RequestLobbyLogin.md](lobby/C2S_0x0026_RequestLobbyLogin.md)
- [lobby/C2S_0x0028_RequestRenameChr.md](lobby/C2S_0x0028_RequestRenameChr.md)
- [lobby/C2S_0x002B_RequestMoveGMChr.md](lobby/C2S_0x002B_RequestMoveGMChr.md)
- [lobby/CharacterInfo.md](lobby/CharacterInfo.md)
- [lobby/Protocol.md](lobby/Protocol.md)

</details>



## Purpose and Scope

This page documents the Client-to-Server (C2S) request packets processed by the `lobby` server. These requests handle game service account authentication, character listing, creation, selection, deletion, renaming, world list queries, and GM administrative movements [lobby/Protocol.md:1-16](). Communication takes place over a TCP connection on port `54001` initialized via the `GcMainSys` object [lobby/Protocol.md:17-26]().

---

## Lobby Request Index

The following table summarizes the known C2S lobby request packets, their associated PS2 internal names, directions, and functional descriptions.

| Packet Name | OpCode / ID | Direction | Description |
| --- | --- | --- | --- |
| `RequestLobbyLogin` | `0x0026` [lobby/C2S_0x0026_RequestLobbyLogin.md:1-9]() | `C -> S` [lobby/C2S_0x0026_RequestLobbyLogin.md:1-9]() | Validates the client session, version code, and expansion flags [lobby/Protocol.md:69-73](). |
| `RequestGetChr` | *Unknown* | `C -> S` [lobby/Protocol.md:69-73]() | Requests the list of available content IDs (characters) for the account [lobby/Protocol.md:69-75](). |
| `RequestQueryWorldList` | *Unknown* | `C -> S` [lobby/Protocol.md:69-73]() | Requests the available game world/server list [lobby/Protocol.md:77-78](). |
| `RequestCreateChrPre` | *Unknown* | `C -> S` [lobby/Protocol.md:80-84]() | Pre-creation request to validate a chosen character name and world pass [lobby/Protocol.md:80-84](). |
| `RequestCreateChr` | *Unknown* | `C -> S` [lobby/Protocol.md:80-86]() | Final character creation request transmitting the `TC_OPERATION_MAKE` structure [lobby/CharacterInfo.md:1-5](), [lobby/Protocol.md:80-86](). |
| `RequestSelectChr` | *Unknown* | `C -> S` [lobby/Protocol.md:91-96]() | Selects a specific character to enter the game world [lobby/Protocol.md:91-96](). |
| `RequestDeleteChr` | *Unknown* | `C -> S` [lobby/Protocol.md:98-103]() | Requests the deletion of a specified character [lobby/Protocol.md:98-103](). |
| `RequestRenameChr` | `0x0028` [lobby/C2S_0x0028_RequestRenameChr.md:1-9]() | `C -> S` [lobby/C2S_0x0028_RequestRenameChr.md:1-9]() | Requests a character rename operation [lobby/Protocol.md:10-14](), [lobby/C2S_0x0028_RequestRenameChr.md:10-12](). |
| `RequestMoveGMChr` | `0x002B` [lobby/C2S_0x002B_RequestMoveGMChr.md:1-9]() | `C -> S` [lobby/C2S_0x002B_RequestMoveGMChr.md:1-9]() | Administrative GM request to move a character across worlds/names [lobby/Protocol.md:10-16](), [lobby/C2S_0x002B_RequestMoveGMChr.md:10-15](). |

Sources: [lobby/Protocol.md:1-108](), [lobby/CharacterInfo.md:1-5](), [lobby/C2S_0x0026_RequestLobbyLogin.md:1-9](), [lobby/C2S_0x0028_RequestRenameChr.md:1-9](), [lobby/C2S_0x002B_RequestMoveGMChr.md:1-9]()

---

## Detailed Request Specifications

### RequestLobbyLogin (`0x0026`)

The `RequestLobbyLogin` packet is sent immediately after establishing the TCP connection to the lobby server to authenticate the client session [lobby/Protocol.md:69-73](), [lobby/C2S_0x0026_RequestLobbyLogin.md:1-13]().

#### Packet Layout (`lpkt_lobby_login3`)
```cpp
struct packet_t
{
    uint32_t        packet_size;
    uint32_t        terminator;
    uint32_t        command;
    uint8_t         identifer[16];

    char            pol_account[16];
    uint8_t         client_code[8];
    uint8_t         authCode[64];
    char            versionCode[16];
    uint32_t        excode_client;
    uint32_t        unknown0000;
    uint32_t        unknown0001;
    uint32_t        unknown0002;
    uint32_t        unknown0003;
};
```
*Sources: [lobby/C2S_0x0026_RequestLobbyLogin.md:16-43]() *

#### Field Descriptions
- **`pol_account`**: PlayOnline account ID; deprecated on modern clients and nulled when `authCode` is populated [lobby/C2S_0x0026_RequestLobbyLogin.md:53-58]().
- **`client_code`**: Language and display adjustment indicator initialized via launch routines [lobby/C2S_0x0026_RequestLobbyLogin.md:59-64]().
- **`authCode`**: MD5-hashed and encrypted unique session authentication ticket generated in `polcore.dll` [lobby/C2S_0x0026_RequestLobbyLogin.md:65-71]().
- **`versionCode`**: Version string of `FFXiMain.dll` (e.g., `30220204_0`) [lobby/C2S_0x0026_RequestLobbyLogin.md:73-76]().
- **`excode_client`**: Bit flags representing locally installed expansions [lobby/C2S_0x0026_RequestLobbyLogin.md:77-80]().

Sources: [lobby/C2S_0x0026_RequestLobbyLogin.md:1-120]()

---

### Character Creation and `TC_OPERATION_MAKE`

Character creation utilizes `RequestCreateChrPre` for preliminary checks (such as name validation and world pass verification), followed by `RequestCreateChr` which embeds the `TC_OPERATION_MAKE` structure to define race, job, face, size, and nation choices [lobby/Protocol.md:80-87](), [lobby/CharacterInfo.md:1-5]().

#### Structure (`TC_OPERATION_MAKE`)
```cpp
struct TC_OPERATION_MAKE
{
    uint16_t    mon_no;
    uint8_t     mjob_no;
    uint8_t     sjob_no;
    uint16_t    face_no;
    uint8_t     town_no;
    uint8_t     gen_flag;
    uint8_t     hair_no;
    uint8_t     size;
    uint16_t    world_no;
    uint16_t    GrapIDTbl[8];
    uint8_t     zone_no;
    uint8_t     mjob_level;
    uint8_t     open_flag;
    uint8_t     GMCallCounter;
    uint16_t    version;
    uint8_t     skill1;
    uint8_t     zone_no2;
    uint8_t     TC_OPERATION_WORK_USER_RANK_LEVEL_SD_;
    uint8_t     TC_OPERATION_WORK_USER_RANK_LEVEL_BS_;
    uint8_t     TC_OPERATION_WORK_USER_RANK_LEVEL_WS_;
    uint8_t     ErrCounter;
    uint16_t    TC_OPERATION_WORK_USER_FAME_SD_COMMON_;
    uint16_t    TC_OPERATION_WORK_USER_FAME_BS_COMMON_;
    uint16_t    TC_OPERATION_WORK_USER_FAME_WS_COMMON_;
    uint16_t    TC_OPERATION_WORK_USER_FAME_DARK_GUILD_;
    uint32_t    PlayTime;
    uint32_t    get_job_flag;
    uint8_t     job_lev[16];
    uint32_t    FirstLoginDate;
    uint32_t    Gold;
    uint8_t     skill2;
    uint8_t     skill3;
    uint8_t     skill4;
    uint8_t     skill5;
    uint32_t    ChatCounter;
    uint32_t    PartyCounter;
    uint8_t     skill6;
    uint8_t     skill7;
    uint8_t     skill8;
    uint8_t     skill9;
};
```
*Sources: [lobby/CharacterInfo.md:9-53]() *

Key model identification within `GrapIDTbl[0]` is calculated client-side via [lobby/CharacterInfo.md:171-176]():
```cpp
uint16_t model_id = hair_no | (2 * (face_no | (mon_no << 7)));
```

Sources: [lobby/CharacterInfo.md:1-186](), [lobby/Protocol.md:80-90]()

---

### RequestRenameChr (`0x0028`)

The `RequestRenameChr` packet is transmitted when a character rename operation is executed [lobby/C2S_0x0028_RequestRenameChr.md:10-13]().

#### Packet Layout (`lpkt_renamechr`)
```cpp
struct packet_t
{
    uint32_t        packet_size;
    uint32_t        terminator;
    uint32_t        command;
    uint8_t         identifer[16];

    uint32_t        ffxi_id;
    uint32_t        ffxi_id_world;
    char            new_name[16];
    uint8_t         passwd[16];
};
```
*Sources: [lobby/C2S_0x0028_RequestRenameChr.md:17-38]() *

#### Field Descriptions
- **`ffxi_id`**: Unique identifier of the selected character [lobby/C2S_0x0028_RequestRenameChr.md:48-53]().
- **`ffxi_id_world`**: In-game server ID for the character [lobby/C2S_0x0028_RequestRenameChr.md:54-58]().
- **`new_name`**: The requested new name string [lobby/C2S_0x0028_RequestRenameChr.md:60-62]().
- **`passwd`**: MD5-hashed session password derived from the session `md5key` [lobby/C2S_0x0028_RequestRenameChr.md:64-68]().

Sources: [lobby/C2S_0x0028_RequestRenameChr.md:1-80]()

---

### RequestMoveGMChr (`0x002B`)

The `RequestMoveGMChr` packet is an administrative utility used for moving characters across worlds or renaming them via GM tooling [lobby/Protocol.md:10-16](), [lobby/C2S_0x002B_RequestMoveGMChr.md:10-15]().

#### Packet Layout (`lpkt_movegmchr`)
```cpp
struct packet_t
{
    uint32_t        packet_size;
    uint32_t        terminator;
    uint32_t        command;
    uint8_t         identifer[16];

    uint32_t        ffxi_id;
    uint32_t        new_worldno;
    char            new_name[16];
    uint8_t         passwd[16];
};
```
*Sources: [lobby/C2S_0x002B_RequestMoveGMChr.md:18-41]() *

Sources: [lobby/C2S_0x002B_RequestMoveGMChr.md:1-81]()

---

## Architecture and Code Entity Mapping

The following diagram bridges the natural language concepts of lobby client requests to their underlying engine objects and structures (`GcMainSys`, TCP sockets, and packet structs).

```mermaid
graph TD
    A["GameLaunch"] --> B["GcMainSys"]
    B --> C["GcMainSys_pTcpObject"]
    B --> D["ffxi00_pol_com_Socket"]
    
    C --> E["RequestLobbyLogin_0x0026"]
    C --> F["RequestGetChr"]
    C --> G["RequestCreateChr_TC_OPERATION_MAKE"]
    C --> H["RequestSelectChr"]
    C --> I["RequestRenameChr_0x0028"]
    C --> J["RequestMoveGMChr_0x002B"]

    E --> K["lpkt_lobby_login3"]
    G --> L["TC_OPERATION_MAKE"]
    I --> M["lpkt_renamechr"]
    J --> N["lpkt_movegmchr"]
```
*Sources: [lobby/Protocol.md:17-27](), [lobby/CharacterInfo.md:9-53](), [lobby/C2S_0x0026_RequestLobbyLogin.md:16-43](), [lobby/C2S_0x0028_RequestRenameChr.md:17-38](), [lobby/C2S_0x002B_RequestMoveGMChr.md:18-41]() *

---

## Client Request Flow State Machine

The state transitions and packet exchanges executed by the client state machine over the lobby TCP socket are structured as follows:

```mermaid
graph TD
    Start["InitializeSocket"] --> Login["Send_RequestLobbyLogin"]
    Login --> RecvKey["Receive_ResponseKey"]
    RecvKey --> GetChr["Send_RequestGetChr"]
    GetChr --> RecvChr["Receive_ResponseChrInfo2"]
    RecvChr --> QueryWorld["Send_RequestQueryWorldList"]
    QueryWorld --> RecvWorld["Receive_ResponseWorldList"]
    RecvWorld --> Decision{"UserAction"}
    
    Decision -->|"Select Character"| SelChr["Send_RequestSelectChr"]
    Decision -->|"Create Character"| PreCreate["Send_RequestCreateChrPre"]
    Decision -->|"Delete Character"| DelChr["Send_RequestDeleteChr"]
    
    PreCreate --> PostCreate["Send_RequestCreateChr"]
    SelChr --> NextLogin["Receive_ResponseNextLogin"]
    PostCreate --> GetChr
    DelChr --> GetChr
```
*Sources: [lobby/Protocol.md:27-106]() *

---

