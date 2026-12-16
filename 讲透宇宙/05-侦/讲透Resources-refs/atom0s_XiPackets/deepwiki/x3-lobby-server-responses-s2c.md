<!-- source: DeepWiki mcp.deepwiki.com · repo atom0s/XiPackets · extra page Lobby Server Responses (S2C) · fetched 2026-11-16 -->

# Lobby Server Responses (S2C)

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



This page details the server-to-client (S2C) packet structures, field definitions, and runtime state transitions for the PlayOnline lobby server protocol. The lobby server operates over TCP on port `54001` (`ffxi00.pol.com`) and acts as an intermediate broker handling account authentication, character listing, world queries, and game server routing before transitioning the client to a World Server [lobby/Protocol.md:3-25]().

---

## 1. Lobby Server Response Dispatch & Architecture

When the client establishes a connection through its `GcMainSys` subsystem, incoming TCP data streams are processed into discrete packet structures [lobby/Protocol.md:19-27](). Server responses follow a standard header format containing `packet_size`, `terminator`, `command` (opcode), and an `identifer` (hash/session token) [lobby/S2C_0x0020_ResponseChrInfo2.md:44-54]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LobbyNetworkStream"] --> B["PacketDispatcher"]
    end
    subgraph "CodeEntitySpace"
        B --> C["GcMainSys"]
        C --> D["ResponseKey"]
        C --> E["ResponseChrInfo2"]
        C --> F["ResponseWorldList"]
        C --> G["ResponseNextLogin"]
    end
    style A stroke:#000,stroke-width:2px
    style B stroke:#000,stroke-width:2px
    style C stroke:#000,stroke-width:2px
    style D stroke:#000,stroke-width:2px
    style E stroke:#000,stroke-width:2px
    style F stroke:#000,stroke-width:2px
    style G stroke:#000,stroke-width:2px
```

Sources: [lobby/Protocol.md:19-27](), [lobby/S2C_0x0020_ResponseChrInfo2.md:44-61]()

---

## 2. ResponseKey (`0x0005`)

The `ResponseKey` packet is sent by the lobby server immediately following a successful client authentication request (`RequestLobbyLogin`) [lobby/Protocol.md:73-74](), [lobby/S2C_0x0005_ResponseKey.md:10-12](). It provides the MD5 session key utilized for subsequent packet hashing and bitflags representing unlocked expansions and account features [lobby/S2C_0x0005_ResponseKey.md:47-58]().

### Packet Layout (`0x0005`)
```cpp
// PS2: lpkt_key
struct packet_t
{
    uint32_t        packet_size;
    uint32_t        terminator;
    uint32_t        command;
    uint8_t         identifer[16];
    uint32_t        key;
    uint32_t        excode_server;
    uint32_t        excode_server2;
};
```
* `key`: The MD5 session key for client-side hashing [lobby/S2C_0x0005_ResponseKey.md:47-49]().
* `excode_server`: Bit flags representing installed/unlocked expansion packs [lobby/S2C_0x0005_ResponseKey.md:51-53]().
* `excode_server2`: Extended bit flags for additional services (e.g., security tokens, satchels, wardrobes) [lobby/S2C_0x0005_ResponseKey.md:55-57]().

Sources: [lobby/Protocol.md:73-74](), [lobby/S2C_0x0005_ResponseKey.md:1-58]()

---

## 3. ResponseOk / ResponseError

The server responds with an acknowledgment (`ResponseOk`) or error code upon completing mutations such as pre-character creation (`RequestCreateChrPre`), final character creation (`RequestCreateChr`), or character deletion (`RequestDeleteChr`) [lobby/Protocol.md:80-106](). These responses validate that the requested state change was successfully committed to the database before the client issues a refresh via `RequestGetChr` [lobby/Protocol.md:80-106]().

Sources: [lobby/Protocol.md:80-106]()

---

## 4. ResponseChrInfo2 (`0x0020`) and Character Information

The `ResponseChrInfo2` packet is returned when the client requests character list information (`RequestGetChr`) [lobby/Protocol.md:75-76](), [lobby/S2C_0x0020_ResponseChrInfo2.md:10-14](). Its size varies dynamically based on the number of registered content IDs and active character slots [lobby/S2C_0x0020_ResponseChrInfo2.md:8-22]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CharacterListQuery"] --> B["DatabaseLookup"]
    end
    subgraph "CodeEntitySpace"
        B --> C["packet_t"]
        C --> D["lpkt_chr_info_sub2"]
        D --> E["TC_OPERATION_MAKE"]
    end
    style A stroke:#000,stroke-width:2px
    style B stroke:#000,stroke-width:2px
    style C stroke:#000,stroke-width:2px
    style D stroke:#000,stroke-width:2px
    style E stroke:#000,stroke-width:2px
```

### Packet Layout (`0x0020`)
```cpp
// PS2: lpkt_chr_info_sub2
struct lpkt_chr_info_sub2
{
    uint32_t            ffxi_id;
    uint16_t            ffxi_id_world;
    uint16_t            worldid;
    uint16_t            status;
    uint8_t             renamef         : 1;
    uint8_t             race_change     : 1;
    uint8_t             unused          : 6;
    uint8_t             ffxi_id_world_tbl;
    char                character_name[16];
    char                world_name[16];
    TC_OPERATION_MAKE   character_info;
};

// PS2: lpkt_chr_info2
struct packet_t
{
    uint32_t            packet_size;
    uint32_t            terminator;
    uint32_t            command;
    uint8_t             identifer[16];
    uint32_t            characters;
    lpkt_chr_info_sub2  character_info[characters];
};
```

### Slot and Status Flags
* `status`:
  * `0` - `Invalid` (Slot/character is hidden) [lobby/S2C_0x0020_ResponseChrInfo2.md:104-104]()
  * `1` - `Available` (Active playable character or empty creation slot) [lobby/S2C_0x0020_ResponseChrInfo2.md:105-105]()
  * `2` - `Disabled (Unpaid)` (Content ID inactive/unpaid) [lobby/S2C_0x0020_ResponseChrInfo2.md:106-106]()
* `renamef`:
  * `0` - `No Rename Required` [lobby/S2C_0x0020_ResponseChrInfo2.md:112-112]()
  * `1` - `Rename Required` (Name displayed in yellow; rename prompt enforced) [lobby/S2C_0x0020_ResponseChrInfo2.md:113-113]()
* `race_change`:
  * `0` - `False` [lobby/S2C_0x0020_ResponseChrInfo2.md:119-119]()
  * `1` - `True` (Character flagged for race change via NPC; star rendered next to name) [lobby/S2C_0x0020_ResponseChrInfo2.md:120-120]()

### Character Information Structure (`TC_OPERATION_MAKE`)
Embedded within each `lpkt_chr_info_sub2` block is the `TC_OPERATION_MAKE` structure containing core character attributes [lobby/CharacterInfo.md:1-10]().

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
* **Race (`mon_no`)**: Valid values range from `1` (Hume Male) to `8` (Galka) [lobby/CharacterInfo.md:57-69]().
* **Jobs (`mjob_no` / `sjob_no`)**: Main and sub job identifiers (e.g., `1` for Warrior, `22` for Rune Fencer) [lobby/CharacterInfo.md:71-102]().
* **Model ID Calculations (`GrapIDTbl`)**: Slot `0` holds a composite model identifier calculated as:
  ```cpp
  uint16_t model_id = hair_no | (2 * (face_no | (mon_no << 7)));
  ```
  [lobby/CharacterInfo.md:156-176]()
* **Zone Calculation**: Full zone ID requires combining `zone_no` and `zone_no2`:
  ```cpp
  uint16_t zone_id = zone_no + ((zone_no2 & 1) << 8);
  ```
  [lobby/CharacterInfo.md:178-186]()

Sources: [lobby/S2C_0x0020_ResponseChrInfo2.md:1-141](), [lobby/CharacterInfo.md:1-252]()

---

## 5. ResponseWorldList (`0x0023`)

The `ResponseWorldList` packet supplies the array of available game worlds (servers) when queried via `RequestQueryWorldList` [lobby/Protocol.md:77-78](), [lobby/S2C_0x0023_ResponseWorldList.md:10-14]().

### Packet Layout (`0x0023`)
```cpp
// PS2: lpkt_world_name
struct lpkt_world_name
{
    uint32_t        no;
    char            name[16];
};

// PS2: lpkt_world_list
struct packet_t
{
    uint32_t        packet_size;
    uint32_t        terminator;
    uint32_t        command;
    uint8_t         identifer[16];
    uint32_t        sumofworld;
    lpkt_world_name world_name[sumofworld];
};
```
* `sumofworld`: Total number of world records returned in the array [lobby/S2C_0x0023_ResponseWorldList.md:55-57]().
* `no`: World ID number assigned to the server [lobby/S2C_0x0023_ResponseWorldList.md:65-67]().
* `name`: Null-terminated string representing the world name (e.g., "Asura", "Bahamut") [lobby/S2C_0x0023_ResponseWorldList.md:69-71]().

Sources: [lobby/Protocol.md:77-78](), [lobby/S2C_0x0023_ResponseWorldList.md:1-100]()

---

## 6. ResponseNextLogin (`0x000B`)

The `ResponseNextLogin` packet is dispatched upon successful character selection (`RequestSelectChr`) [lobby/Protocol.md:95-96](), [lobby/S2C_0x000B_ResponseNextLogin.md:10-12](). It delivers connection parameters required for the client to disconnect from the lobby server and transition directly to the designated game world server and search (cache) server [lobby/S2C_0x000B_ResponseNextLogin.md:12-14]().

### Packet Layout (`0x000B`)
```cpp
// PS2: lpkt_next_login
struct packet_t
{
    uint32_t        packet_size;
    uint32_t        terminator;
    uint32_t        command;
    uint8_t         identifer[16];
    uint32_t        ffxi_id;
    uint32_t        ffxi_id_world;
    char            character_name[16];
    uint32_t        server_id;
    uint32_t        server_ip;
    uint32_t        server_port;
    uint32_t        cache_ip;
    uint32_t        cache_port;
};
```
* `server_ip` / `server_port`: Target World Server network endpoints [lobby/S2C_0x000B_ResponseNextLogin.md:74-80]().
* `cache_ip` / `cache_port`: Target Search/Cache Server network endpoints [lobby/S2C_0x000B_ResponseNextLogin.md:82-88]().

Sources: [lobby/Protocol.md:95-96](), [lobby/S2C_0x000B_ResponseNextLogin.md:1-100]()

---

