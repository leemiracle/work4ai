<!-- source: DeepWiki mcp.deepwiki.com · repo atom0s/XiPackets · page 4 World Client-to-Server Packets (GP_CLI_COMMAND_*) · fetched 2026-11-16 -->

# World Client-to-Server Packets (GP_CLI_COMMAND_*)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [world/client/0x0073/README.md](world/client/0x0073/README.md)
- [world/client/0x0096/README.md](world/client/0x0096/README.md)
- [world/client/0x0102/README.md](world/client/0x0102/README.md)
- [world/client/0x010B/README.md](world/client/0x010B/README.md)
- [world/client/0x010E/README.md](world/client/0x010E/README.md)
- [world/client/0x011D/README.md](world/client/0x011D/README.md)
- [world/client/README.md](world/client/README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of all World Client-to-Server (`C -> S`) packets (`GP_CLI_COMMAND_*`). These opcodes govern player-initiated interactions, state changes, telemetry, and system actions transmitted from the Final Fantasy XI client to the World server. Symbol names and structures are recovered from PS2 beta symbols and documented under `world/client/` [world/client/README.md:1-79]().

For detailed analysis, structures, and field breakdowns, refer to the themed child sections below.

---

## 4.1. Session, Movement and Entity Requests

The session and movement packet group handles client initialization, connection verification, periodic telemetry, spatial updates, and character state requests upon entering a zone. 

Core opcodes in this category include:
- `GP_CLI_COMMAND_LOGIN` (`0x000A`) and `GP_CLI_COMMAND_LOGOUT` (`0x000B`) for session lifecycle [world/client/README.md:16-17]().
- `GP_CLI_COMMAND_GAMEOK` (`0x000C`) confirming zone-in completion [world/client/README.md:18]().
- `GP_CLI_COMMAND_POS` (`0x0015`) transmitting precise player coordinates, rotation, and movement states [world/client/README.md:22]().
- `GP_CLI_COMMAND_MAPRECT` (`0x005E`) requesting map visibility and regional coordinate boundaries [world/client/README.md:62]().

For details, see [Session, Movement and Entity Requests](#4.1).

Sources: `world/client/README.md:16-62`

---

## 4.2. Player Actions and Combat Requests

Player actions such as spellcasting, weapon skills, job abilities, and menu selections are coordinated via centralized action dispatch packets. 

The primary driver is `GP_CLI_COMMAND_ACTION` (`0x001A`), which packs target specifiers, action IDs, and sub-buffers (`ActionID`/`ActionBuf`) to inform the server of desired combat or interaction behavior [world/client/README.md:25](). Related support packets handle inventory dumps, friend verification, and state confirmation during active combat routines (`0x001B`, `0x0028`) [world/client/README.md:26-30]().

For details, see [Player Actions and Combat Requests](#4.2).

Sources: `world/client/README.md:25-30`

---

## 4.3. Items, Trade, Shops and Synthesis

Inventory management, container updates, trading workflows, NPC shop interactions, and synthesis requests are managed within this packet range. 

A notable packet in this subset is `GP_CLI_COMMAND_COMBINE_ASK` (`0x0096`), which transmits crafting ingredients, crystal selection, and inventory slot references. Due to client limitations, material stacks are flattened into up to 8 ingredient slots, and a lightweight packet hash (`HashNo`) is calculated to prevent simple tampering [world/client/0x0096:12-113]().

```mermaid
graph TD
    Title["Synthesis Request Flow to _GP_COMBINE_ASK"]
    Client["Client Craft UI"] -->|Flatten 8 slots & Crystal| CombineAsk["GP_CLI_COMMAND_COMBINE_ASK (0x0096)"]
    CombineAsk -->|Sort item IDs & calculate HashNo| HashLogic["_GP_COMBINE_ASK::HashNo"]
    HashLogic -->|Transmit packet| Server["World Server Handler"]

    style Title fill:none,stroke:none
```

For details, see [Items, Trade, Shops and Synthesis](#4.3).

Sources: `world/client/README.md:31-43`, `world/client/0x0096/README.md:12-113`

---

## 4.4. Social, Group and Search Systems

Social coordination relies on group management packets, search comments, friend lists, and blacklists. Party and alliance adjustments are handled via opcodes like `GP_CLI_COMMAND_GROUP_CHANGE` (`0x0073`), which processes structural modifications across party, linkshell, and alliance systems using specific identifiers (`UniqueNo`, `ActIndex`, `Kind`) [world/client/0x0073:15-72]().

For details, see [Social, Group and Search Systems](#4.4).

Sources: `world/client/README.md:68-79`, `world/client/0x0073/README.md:15-72`

---

## 4.5. Mog House, Key Items and Quests

Personal housing layouts, storage container grids, key item flags, and progression systems like Records of Eminence reward redemptions are handled in this category. For example, reward claims for completed Records of Eminence objectives are transmitted using packet `0x010E`, sending a normalized `ObjectiveId` [world/client/0x010E:12-47]().

For details, see [Mog House, Key Items and Quests](#4.5).

Sources: `world/client/README.md:66`, `world/client/0x010E/README.md:12-47`

---

## 4.6. Modern Client Opcodes (0x00C0-0x011D)

Post-PS2 expansions introduced dedicated configuration and action packets for features such as Blue Mage spells, Automaton attachments, Monstrosity instincts, bazaar controls, and movement mechanics like `/jump` (`0x011D`) [world/client/0x011D:10-12]().

For instance, packet `0x0102` handles job configuration updates by applying specific index offsets (e.g., subtracting `512` for Blue Magic spells or `8192` for Automaton items) before serializing payload arrays [world/client/0x0102:12-147](). Bazaar state adjustments use packets like `GP_CLI_COMMAND_BAZAAR_CLOSE` (`0x010B`) to toggle pricing editing windows [world/client/0x010B:10-50]().

```mermaid
graph TD
    Title["Job Configuration Normalization Flow (Packet 0x0102)"]
    UI["Client UI Action"] -->|Blue Magic / Automaton / Monstrosity| Packet0102["packet_t (0x0102) Data"]
    Packet0102 -->|Subtract Normalization Offset (-512 / -8192)| NormalizedID["Normalized Spell / Item ID"]
    NormalizedID -->|Populate Slot Array| ServerInput["World Server Processing"]

    style Title fill:none,stroke:none
```

For details, see [Modern Client Opcodes (0x00C0-0x011D)](#4.6).

Sources: `world/client/0x0102/README.md:12-147`, `world/client/0x010B/README.md:10-50`, `world/client/0x011D/README.md:10-12`

---

