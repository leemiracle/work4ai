<!-- source: DeepWiki mcp.deepwiki.com · repo atom0s/XiPackets · page 3 World Server-to-Client Packets (GP_SERV_COMMAND_*) · fetched 2026-11-16 -->

# World Server-to-Client Packets (GP_SERV_COMMAND_*)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [world/server/0x00B4/README.md](world/server/0x00B4/README.md)
- [world/server/0x00CA/README.md](world/server/0x00CA/README.md)
- [world/server/0x011A/README.md](world/server/0x011A/README.md)
- [world/server/0x011B/README.md](world/server/0x011B/README.md)
- [world/server/0x011C/README.md](world/server/0x011C/README.md)
- [world/server/0x011E/README.md](world/server/0x011E/README.md)
- [world/server/README.md](world/server/README.md)

</details>



Server-to-client world packets (`GP_SERV_COMMAND_*`) comprise opcodes ranging from `0x0005` to `0x011E`. These packets drive all real-time updates in the world simulation, including entity spawning, movement interpolation, combat execution, inventory modifications, chat distribution, and configuration synchronization.

The following architecture diagram illustrates how raw incoming world packets are routed from the low-level network stream into specific command handlers within the client runtime:

```mermaid
graph TD
    Net["WorldServerStream"] -->|RawPacketBuffer| Callback["gcZoneRecvCallback"]
    Callback -->|CommandLookup| Table["pCommandRunTbl"]
    Table -->|0x000A| RecvLogIn["RecvLogIn"]
    Table -->|0x000D| RecvCharPc["RecvCharPc"]
    Table -->|0x0017| RecvStdChat["RecvStdChat"]
    Table -->|0x00B4| RecvConf["RecvConf"]
```
Sources: `world/server/README.md:16-54`

---

## 3.1. Session, Zoning and Entity Updates

Session and zoning packets govern the transition of players across world boundaries, zone loading states, and the authoritative tracking of Player Characters (PCs) and Non-Player Characters (NPCs). These opcodes handle synchronization parameters when entering or leaving zones (`0x0005`-`0x000B`) and manage entity lifecycle insertions, updates, and removals (`0x000D`, `0x000E`, `0x0011`).

For detailed structure layouts and reversing notes, see [Session, Zoning and Entity Updates](#3.1).

Sources: `world/server/README.md:16-24`

---

## 3.2. Chat, Messages and GM Commands

Chat and messaging opcodes handle text communication across standard channels (say, shout, link shell, party), system messages (`0x0009`), TELLs, TALKs, and Game Master broadcasts or command executions (`0x0012`, `0x0013`). These packets interact closely with client-side text buffers and DAT-based message string tables.

For detailed structure layouts and reversing notes, see [Chat, Messages and GM Commands](#3.2).

Sources: `world/server/README.md:19-28`, `world/server/README.md:42-45`

---

## 3.3. Combat and Actions

Combat opcodes handle the complex calculations of `GP_SERV_COMMAND_BATTLE2` (`0x0028`), which coordinates action selection, targeting, main-to-calculation passes, and combat results (`MainToCalc`, `BattleTarget`, `BattleResult`). They also control status effects, weapon skill animations, procs, reacts, and skillchains alongside related action notification opcodes (`0x0057`, `0x0063`).

For detailed structure layouts and reversing notes, see [Combat and Actions](#3.3).

Sources: `world/server/README.md:43-48`

---

## 3.4. Inventory, Shops and Trading

Inventory management, container limits (`0x001C` `GP_SERV_COMMAND_ITEM_MAX`), item attributes, trades (`0x0021`-`0x0025`), and NPC shop interactions (`0x003C`-`0x003F`) are driven by this packet group. They synchronize local inventory slots with server-side authoritative item structures.

For detailed structure layouts and reversing notes, see [Inventory, Shops and Trading](#3.4).

Sources: `world/server/README.md:31-40`

---

## 3.5. Bazaar, Auction House and Economy

Economy-focused opcodes handle player bazaars, shopping observers (`0x0106`, `0x0108`), auction house listings, bids, history logs, and guild merchant transactions. 

For detailed structure layouts and reversing notes, see [Bazaar, Auction House and Economy](#3.5).

Sources: `world/server/README.md:1-54`

---

## 3.6. Character, Configuration and Social Systems

This category encompasses job and mastery definitions (`0x001B`), client configuration state (`0x00B4` `GP_SERV_COMMAND_CONFIG`), chat filters (`SAVE_CONF`), inspect and bazaar commentary displays (`0x00CA` `GP_SERV_COMMAND_INSPECT_MESSAGE`), as well as party, linkshell, and search packets (`0x0067`, `0x0075`, `0x0082`-`0x0086`).

The mapping between configuration systems and their target server callbacks is represented below:

```mermaid
graph TD
    Subsys["Configuration & Social Modules"] --> ConfPkt["GP_SERV_COMMAND_CONFIG"]
    Subsys --> InspPkt["GP_SERV_COMMAND_INSPECT_MESSAGE"]
    ConfPkt --> H1["FsChatFilterServerCallback"]
    ConfPkt --> H2["RecvConf"]
    InspPkt --> H3["RecvInspectMessage"]
    InspPkt --> H4["CTkInspect::RecvBazar"]
```
Sources: `world/server/0x00B4/README.md:5-6`, `world/server/0x00CA/README.md:5-6`

For detailed structure layouts and reversing notes, see [Character, Configuration and Social Systems](#3.6).

Sources: `world/server/0x00B4/README.md:1-150`, `world/server/0x00CA/README.md:1-96`

---

## 3.7. Modern and Extended Opcodes (0x00C8-0x011E)

Post-PS2 era additions and extended mechanics utilize opcodes in the `0x00C8`-`0x011E` range. These include features such as Records of Eminence, Monstrosity, job emotes and sit chairs (`0x011A` `jobemotes_t`), style lock verification (`0x011B`, `0x011C`), and player jumping (`0x011E`).

```cpp
// Example: GP_SERV_COMMAND_0x011A layout overview
struct jobemotes_t
{
    uint32_t WAR : 1;
    uint32_t MNK : 1;
    // ...
};
```
Sources: `world/server/0x011A/README.md:21-46`, `world/server/0x011B/README.md:22-33`, `world/server/0x011C/README.md:22-34`, `world/server/0x011E/README.md:19-30`

For detailed structure layouts and reversing notes, see [Modern and Extended Opcodes (0x00C8-0x011E)](#3.7).

Sources: `world/server/0x011A/README.md:1-109`, `world/server/0x011B/README.md:1-73`, `world/server/0x011C/README.md:1-67`, `world/server/0x011E/README.md:1-51`

---

