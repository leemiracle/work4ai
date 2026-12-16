<!-- source: DeepWiki mcp.deepwiki.com · repo atom0s/XiPackets · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lobby/CharacterInfo.md](lobby/CharacterInfo.md)
- [lobby/Protocol.md](lobby/Protocol.md)
- [world/client/0x0073/README.md](world/client/0x0073/README.md)
- [world/client/0x0096/README.md](world/client/0x0096/README.md)
- [world/client/0x0102/README.md](world/client/0x0102/README.md)
- [world/client/0x010B/README.md](world/client/0x010B/README.md)
- [world/client/0x010E/README.md](world/client/0x010E/README.md)
- [world/client/0x011D/README.md](world/client/0x011D/README.md)
- [world/client/README.md](world/client/README.md)
- [world/server/0x0028/README.md](world/server/0x0028/README.md)
- [world/server/0x00B4/README.md](world/server/0x00B4/README.md)
- [world/server/0x00CA/README.md](world/server/0x00CA/README.md)
- [world/server/0x011A/README.md](world/server/0x011A/README.md)
- [world/server/0x011B/README.md](world/server/0x011B/README.md)
- [world/server/0x011C/README.md](world/server/0x011C/README.md)
- [world/server/0x011E/README.md](world/server/0x011E/README.md)
- [world/server/README.md](world/server/README.md)

</details>



This page provides technical definitions, contextual implementation details, and code pointers for core FFXI protocol jargon, macro families, data structures, and engine subsystems documented across the `XiPackets` codebase.

---

## 1. Opcodes and Protocol Macro Families

### `GP_SERV_COMMAND_*`
The macro prefix used to identify server-to-world-client packet commands [world/server/README.md:16-33](). These opcodes govern all asynchronous and synchronous state updates transmitted from the world server to connected clients, spanning IDs from `0x0005` to `0x011E`.
- **Key Files**: `world/server/README.md`

### `GP_CLI_COMMAND_*`
The macro prefix corresponding to client-to-world-server packet commands [world/client/README.md:16-30](). Recovered largely from PS2 beta debug symbols, these opcodes represent actions, telemetry, and movement requests initiated by the user.
- **Key Files**: `world/client/README.md`

### `sync`
A 16-bit packet header validation field present across world server and client packet layouts [world/client/0x0102/README.md:28-28](), [world/client/0x0096/README.md:24-24](). Used by the engine's network demuxer to verify packet alignment and stream synchronization.

Sources: `world/server/README.md`, `world/client/README.md`, `world/client/0x0102/README.md`, `world/client/0x0096/README.md`

---

## 2. Entity and Targeting Identifiers

### `UniqueNo`
The unique 32-bit server identifier assigned to every dynamic entity, non-player character (NPC), and player character (PC) within a zone [world/client/0x011D/README.md:26-26](), [world/client/0x0073/README.md:29-29](). It persists across entity updates and serves as the primary key for entity lookups.

### `ActIndex`
A 16-bit index representing an entity's slot or target index within local client memory buffers [world/client/0x011D/README.md:27-27](), [world/client/0x0073/README.md:30-30](). It links network packets directly to active actor structures (`XiAtelBuff`) in client execution tables.

### `ffxi_id`
The unique numerical identifier representing a user's content ID or persistent character entity across login and world server boundaries.

### `HideLevel`
The visibility or anonymity flag associated with a character, often manipulated via commands like `/anon` [lobby/CharacterInfo.md:196-198]() to control inspection status.

Sources: `world/client/0x011D/README.md`, `world/client/0x0073/README.md`, `lobby/CharacterInfo.md`

---

## 3. Combat and Action Structures

### `MainToCalc`
The primary internal and protocol data structure used inside `RecvBattleCalc2` (`0x0028`) to process complex combat actions, spell casting, weapon skills, and abilities [world/server/0x0028/README.md:48-89](). It aggregates caster metadata (`m_ppCasterAtel`, `m_uID`), command specifiers (`cmd_no`), and an array of target evaluation structures (`BattleTarget`).

### `cmd_no` / `cmd_arg`
Fields within `MainToCalc` defining the category of an action and its specific sub-type [world/server/0x0028/README.md:82-83](). `cmd_no` dictates whether an action is a basic attack (`1`), ranged attack (`2`), weapon skill (`3`), or spell (`4`), while `cmd_arg` holds the corresponding item, spell, or ability ID [world/server/0x0028/README.md:110-144]().

### `proc` / `react`
Sub-fields within `BattleResult` (`0x0028`) responsible for triggering secondary animation and effect triggers [world/server/0x0028/README.md:58-65](). `proc` handles secondary effects (e.g., enspells, drains), while `react` handles defensive reactive animations (e.g., spikes).

### `skillchain`
A composite combat mechanic calculated when sequential weapon skills are timed correctly. The resultant resonance and damage multipliers are transmitted via action notification packets.

```mermaid
graph TD
    A["GP_SERV_COMMAND_BATTLE2"] --> B["RecvBattleCalc2"]
    B --> C["MainToCalc"]
    C --> D["cmd_no & cmd_arg"]
    C --> E["BattleTarget"]
    E --> F["BattleResult"]
    F --> G["proc & react Effects"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for combat action processing.*

Sources: `world/server/0x0028/README.md`

---

## 4. Inventory, Items and Economy

### `Container`
An abstraction representing player inventory segments, storage lockers, satchels, or wardrobes where items and equipment are indexed.

### `GP_SHOP`
The packet family and subsystem governing NPC merchant interactions, handling shop inventory inspection, purchases, and sales requests [world/client/README.md:79-79]().

### `GuildInfo`
Metadata structures tracking guild points, daily synthesis restrictions, and guild-specific item accessibility.

Sources: `world/server/README.md`, `world/client/README.md`

---

## 5. Configuration, Housing and Client Systems

### `ConfigSys`
The client subsystem responsible for maintaining user preferences, audio settings, UI layouts, and chat filters.

### `SAVE_CONF`
The packed configuration structure embedded in `GP_SERV_CONFIG` (`0x00B4`) that serializes server-stored user flags such as `InviteFlg`, `AwayFlg`, `AnonymityFlg`, and chat message filter bitmasks (`MassageFilter`, `MassageFilter2`) [world/server/0x00B4/README.md:94-125]().

```mermaid
graph TD
    A["GP_SERV_COMMAND_CONFIG"] --> B["RecvConf / FsChatFilterServerCallback"]
    B --> C["GP_SERV_CONFIG"]
    C --> D["SAVE_CONF ConfData"]
    D --> E["filters1_t MassageFilter"]
    D --> F["filters2_t MassageFilter2"]
```
*Figure 2: Natural Language Space to Code Entity Space mapping for configuration and chat filter synchronization.*

### `Mog House` / `MyRoom`
The player housing subsystem. Layouts and furniture placements are synchronized via packets such as `MYROOM_LAYOUT` (`0x00FA`), mapping 3D grid and wall coordinates.

### `lockstyle`
A modern client feature enabled by opcodes `0x011B` and `0x011C` that overrides the visual appearance of equipped gear without altering underlying statistical attributes.

### `jobemotes_t`
Structures and flags governing job-specific emotes, resting poses, and specialized chair-sitting animations introduced in later expansions (`0x011A`).

### `DesignationNo`
The numerical identifier representing a player's active title [world/server/0x00CA/README.md:32-32](). It serves as an index into localized DAT asset files (`ROM\180\77.DAT` for JP, `ROM\180\78.DAT` for NA) to resolve string representations [world/server/0x00CA/README.md:82-83]().

### `Records of Eminence`
A modern quest and objective tracking system managed by client packets like `0x010E`, where objective IDs are normalized (offset by `-57344`) prior to transmission [world/client/0x010E/README.md:12-47]().

Sources: `world/server/0x00B4/README.md`, `world/server/0x00CA/README.md`, `world/client/0x010E/README.md`

---

## 6. Engine Architecture and Reversing Symbols

### `DAT file`
The proprietary archive format (`.DAT`) used by the FFXI client to store assets, maps, UI elements, strings, and item tables. Referenced extensively during packet reverse-engineering to validate IDs.

### `excode_server`
Internal symbols and execution stubs related to extended server-side scripting or helper services discovered in client debugging artifacts.

### `Iwasaki`
A developer name and symbol reference frequently encountered in early PS2 debug symbols and source file paths within the compiled client binaries.

### `FUNC_enQueAddSizeGet`
A critical runtime helper function utilized across client network handlers to parse variable-length packet payloads safely by calculating remaining buffer sizes.

### `gcZoneRecvCallback`
The primary packet dispatch routing callback executed by the world server engine to delegate incoming opcodes to their respective subsystem handlers.

Sources: `world/server/README.md`, `world/client/README.md`