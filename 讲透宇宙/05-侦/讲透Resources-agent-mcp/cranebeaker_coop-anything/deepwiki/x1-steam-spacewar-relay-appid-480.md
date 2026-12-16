<!-- source: DeepWiki mcp.deepwiki.com · repo cranebeaker/coop-anything · extra page Steam Spacewar Relay (AppID 480) · fetched 2026-11-16 -->

# Steam Spacewar Relay (AppID 480)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/coop-networking/SKILL.md](.claude/skills/coop-networking/SKILL.md)
- [games/poppy-playtime/NOTES.md](games/poppy-playtime/NOTES.md)
- [games/poppy-playtime/README.md](games/poppy-playtime/README.md)
- [playbook/networking-steam-spacewar.md](playbook/networking-steam-spacewar.md)

</details>



## Purpose and Scope
This section details how co-op mods utilize Steam's free sample application, **Spacewar (AppID 480)**, to establish secure P2P messaging, lobbies, and friend joins without requiring port forwarding, public IP addresses, or custom server infrastructure. It covers dynamic loading via the flat C API, manual dispatch event loops, and robust fallback patterns [playbook/networking-steam-spacewar.md:1-29]().

Sources: `playbook/networking-steam-spacewar.md:1-29`

---

## Dynamic Loading and the Flat C API
To maintain clean repositories (such as GPL-compliant codebases) and avoid binding to specific C++ SDK versions or import libraries, mods load `steam_api.dll` (or `steam_api64.dll`) dynamically at runtime using `LoadLibrary` and `GetProcAddress` [playbook/networking-steam-spacewar.md:79-85](). 

The flat C API provides plain `__cdecl` functions that accept interface pointers as their first argument [playbook/networking-steam-spacewar.md:81-85](). 

```
+-------------------------------------------------------------+
|               "GameModBinary" (Mod Core)                    |
|  - LoadLibrary("steam_api.dll")                             |
|  - GetProcAddress("SteamAPI_InitFlat")                      |
|  - GetProcAddress("SteamAPI_ManualDispatch_Init")           |
+------------------------------+------------------------------+
                               | resolves exports
                               v
+-------------------------------------------------------------+
|             "steam_api.dll" (AppID 480 Runtime)             |
|  - Manages Steamworks Context                               |
|  - Exposes ISteamMatchmaking & ISteamNetworkingMessages     |
+-------------------------------------------------------------+
```

### Essential Exported Symbols
The integration relies on specific flat API exports retrieved via `GetProcAddress` [playbook/networking-steam-spacewar.md:87-108]():
- Initialization: `SteamAPI_InitFlat`, `SteamAPI_IsSteamRunning`, `SteamAPI_GetHSteamPipe` [playbook/networking-steam-spacewar.md:90-93]()
- Manual Dispatch: `SteamAPI_ManualDispatch_Init`, `SteamAPI_ManualDispatch_RunFrame`, `SteamAPI_ManualDispatch_GetNextCallback`, `SteamAPI_ManualDispatch_FreeLastCallback`, `SteamAPI_ManualDispatch_GetAPICallResult` [playbook/networking-steam-spacewar.md:90-93]()
- Interface Getters: `SteamAPI_SteamUser_v023`, `SteamAPI_SteamMatchmaking_v009`, `SteamAPI_SteamFriends_v018`, `SteamAPI_SteamNetworkingMessages_SteamAPI_v002`, `SteamAPI_SteamNetworkingUtils_SteamAPI_v004` [playbook/networking-steam-spacewar.md:96-98]()

Sources: `playbook/networking-steam-spacewar.md:32-41`, `playbook/networking-steam-spacewar.md:79-112`

---

## Manual Dispatch Event Loop
Instead of using C++ `CCallback` helper classes which require rigid headers, mods process Steam callbacks manually by polling the local Steam pipe every frame [playbook/networking-steam-spacewar.md:114-116]().

```
+-----------------------------------------------------------------+
|             "ManualDispatchLoop" (Every Game Frame)             |
|  1. pipe = SteamAPI_GetHSteamPipe()                             |
|  2. SteamAPI_ManualDispatch_RunFrame(pipe)                      |
|  3. while SteamAPI_ManualDispatch_GetNextCallback(pipe, &msg)   |
+---------------------------------+-------------------------------+
                                  |
                                  v
+-----------------------------------------------------------------+
|                    "Callback Dispatcher"                        |
|  - If msg.callback == 703 (SteamAPICallCompleted_t):            |
|    Call SteamAPI_ManualDispatch_GetAPICallResult(...)           |
|  - Else: Handle callback payload directly                       |
|  - SteamAPI_ManualDispatch_FreeLastCallback(pipe)               |
+-----------------------------------------------------------------+
```

### Key Callback Identifiers
Incoming callback IDs are processed inside the manual dispatch loop:
- `GameLobbyJoinRequested` (ID: `333`) [playbook/networking-steam-spacewar.md:136]()
- `LobbyEnter` (ID: `504`) [playbook/networking-steam-spacewar.md:138]()
- `LobbyCreated` (ID: `513`) [playbook/networking-steam-spacewar.md:140]()
- `SteamAPICallCompleted` (ID: `703`) [playbook/networking-steam-spacewar.md:141]()
- `SteamNetworkingMessagesSessionRequest` (ID: `1251`) [playbook/networking-steam-spacewar.md:142]()

Sources: `playbook/networking-steam-spacewar.md:114-144`

---

## Lobbies and P2P Messaging Flow
Steam networking utilizes `ISteamMatchmaking` to establish game lobbies (`steam_appid.txt` set to `480`) and `ISteamNetworkingMessages` to exchange chunked or continuous payloads directly via 64-bit SteamIDs [playbook/networking-steam-spacewar.md:15-24]().

```
+---------------------+                      +---------------------+
|    "HostClient"     |                      |    "PeerClient"     |
+----------+----------+                      +----------+----------+
           |                                            |
           | 1. SteamAPI_ISteamMatchmaking_CreateLobby  |
           +------------------------------------------->| 2. Join via Invite / ID
           |    (Type: Friends-Only, AppID 480)         |
           |                                            |
           | 3. SteamAPI_ISteamNetworkingMessages_      |
           |    SendMessageToUser(PeerSteamID, ...)     |
           +------------------------------------------->|
           |                                            | ReceiveMessagesOnChannel(...)
           |<-------------------------------------------+
           | 4. AcceptSessionWithUser(...)              |
+----------+----------+                      +----------+----------+
```

Sources: `playbook/networking-steam-spacewar.md:15-24`, `playbook/networking-steam-spacewar.md:100-108`

---

