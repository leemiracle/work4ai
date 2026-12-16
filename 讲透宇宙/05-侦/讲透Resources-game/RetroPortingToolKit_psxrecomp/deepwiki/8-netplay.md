<!-- source: DeepWiki mcp.deepwiki.com · repo RetroPortingToolKit/psxrecomp · page 8 Netplay · fetched 2026-11-16 -->

# Netplay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/BIOS_SELECTION.md](docs/BIOS_SELECTION.md)
- [docs/NETPLAY.md](docs/NETPLAY.md)
- [docs/ROLLBACK_MOTK_HOOKUP.md](docs/ROLLBACK_MOTK_HOOKUP.md)
- [runtime/include/netplay_exit_reason.h](runtime/include/netplay_exit_reason.h)
- [runtime/include/psx_lobby_client.h](runtime/include/psx_lobby_client.h)
- [runtime/include/psx_netplay.h](runtime/include/psx_netplay.h)
- [runtime/include/psx_netplay_rb.h](runtime/include/psx_netplay_rb.h)
- [runtime/src/netplay_exit_reason.c](runtime/src/netplay_exit_reason.c)
- [runtime/src/psx_lobby_client.c](runtime/src/psx_lobby_client.c)
- [runtime/src/psx_netplay.c](runtime/src/psx_netplay.c)
- [runtime/src/psx_netplay_rb.c](runtime/src/psx_netplay_rb.c)
- [runtime/src/psx_netplay_sched.c](runtime/src/psx_netplay_sched.c)
- [runtime/tests/test_netplay_exit_reason.c](runtime/tests/test_netplay_exit_reason.c)
- [runtime/tests/test_netplay_start_failure_wiring.py](runtime/tests/test_netplay_start_failure_wiring.py)

</details>



This section provides a high-level overview of the netplay system in PSXRecomp, explaining its multiplayer framework components, including lobby signaling, network transport, and the two main gameplay synchronization models: delay-sync and rollback. It connects the overall architecture to specific subsystems and offers links to detailed child pages for deeper technical insight.

---

## Purpose and Scope

Netplay in PSXRecomp enables multiplayer functionality for compatible PlayStation 1 titles using a robust networking backend called `recomp-net`. It integrates tightly with the runtime and game-specific settings to provide multiplayer synchronization with minimal desyncs.

This page outlines the principal components of netplay:

- **Lobby Signaling** for player matchmaking and session management
- **Transport Layer** utilizing the `recomp-net` library for reliable peer-to-peer communication over LAN and Internet
- **Delay-Sync vs Rollback** synchronization strategies for gameplay input coordination

More in-depth implementation details, including protocol specifics and rollback episode handling, are covered in the child pages:

- [Lobby, Transport and Session Setup](#8.1)
- [Rollback, Snapshots and Determinism](#8.2)

---

## Overview of Netplay Subsystems

### 1. Lobby Signaling and Session Setup

The lobby system manages player matchmaking, session initiation, and session metadata exchange before gameplay starts. It supports several lobby features including seat management, chat, host relay preferences, guest memory card handling, and authentication layers.

- Online lobbies utilize WebSocket signaling servers to organize matches.
- Players are assigned seats in the lobby, and the system facilitates seat swapping and spectator modes.
- The host can spectate matches by placing themselves in a special spectator slot without input.
- Memory card sharing between players, especially for games that require unique player cards, is supported.

At runtime, lobby state drives the session slot and port mappings, enabling the game to recognize which player controls which controller port.

For detailed protocol, session planning, and lobby client behavior, see [Lobby, Transport and Session Setup](#8.1).

---

### 2. Transport via recomp-net

PSXRecomp leverages the `lib/recomp-net` library as its networking foundation:

- Provides peer-to-peer connections over LAN and online networks.
- Supports multiple transports: ICE (Interactive Connectivity Establishment) for NAT traversal and TURN relay support, or direct LAN UDP.
- The runtime configures and manages low-level session details, including input packet relays, latency probing, and game-state synchronization triggers.
- Implements an input relay layer that applies input sampling and dispatches input data to be used by the game engine.

The runtime maintains a detailed netplay configuration structure (`PsxNetplayConfig`) that defines slots, delays, and transport choices, which can be overridden via environment variables for testing and CLI operation.

This approach abstracts underlying connectivity so the game logic works the same whether peers connect locally or across the internet.

---

### 3. Delay-Sync vs Rollback Synchronization Models

Two distinct gameplay synchronization modes are available to balance gameplay latency with simulation correctness:

- **Delay-Sync:** The classic lockstep model where the game waits for all inputs from players before advancing each frame, introducing fixed input delay to hide network latency.
- **Rollback:** Inspired by GGPO-style netcode, where local inputs advance immediately predicting remote inputs, with periodic resimulation ("rewinding") to correct mismatches upon receiving delayed remote input. This mode reduces input lag at the cost of increased complexity.

Rollback support is opt-in per game title and is the default in PSXRecomp's port of *Monster of the Karasuma* (MotK). Rollback requires:

- Selecting the rollback mode (`PSX_NET_MODE=rollback` or lobby toggle).
- Maintaining snapshot rings to save and restore game states.
- Hash confirmations to detect divergence, and input history tracking for replay.
- A scheduler bridge that coordinates frame admission and retry policies.

Selective FMV/videostream playback is integrated with rollback to ensure coherent state recovery during resimulation without blocking. The rollback episode engine is implemented in `runtime/src/psx_netplay_rb.*` and bounds integration with recomp-net.

Delay-sync mode remains available primarily for debugging or hosts preferring deterministic fixed lag input.

For deep technical details on rollback episodes, state snapshots, input history management, and scheduler integration, consult [Rollback, Snapshots and Determinism](#8.2).

---

## Key Architectural Concepts

### Session Slots and Seats

- The **session slot 0** is always the host. Other players fill slots sequentially.
- Slots map to player controller ports to maintain consistent input device identity.
- Host spectator mode places the host into a special silent slot 0; player slots start at 1.
- Lobby seats are compact even if sparse; the game sees controller ports as indexed by slot mappings.

### Memory Card Sharing

- Typically, the host’s memory cards are used and shared with guests in a sandboxed manner.
- For special use cases (e.g. particular games), seat 1 can bring its own memory card which is uploaded to the host and used as the match's slot-2 card.
- Guests' card writes go only to sandbox copies, leaving originals untouched.

### Dual Raster Graphics

- When netplay is active with OpenGL enabled, PSXRecomp can run a **dual raster** path:
  - Software rasterizer at 1× for deterministic VRAM and rollback correctness.
  - OpenGL rendering at a client-chosen internal resolution for quality.
- This preserves determinism while allowing peers to differ in graphics settings.

---

## Natural Language Space to Code Entities

### System Component Associations

```mermaid
flowchart TD
    LobbySignaling["Lobby Signaling\n(psx_lobby_client)"]
    Transport["Network Transport\n(lib/recomp-net)"]
    DelaySync["Delay-sync netplay\n(psx_netplay.c core lockstep)"]
    Rollback["Rollback netplay\n(psx_netplay_rb.c, snapshots, replay)"]
    Scheduler["Netplay Scheduler\n(psx_netplay_sched.c)"]
    Config["PsxNetplayConfig\ndata struct"]
    Overlay["Overlay system\n(for overlays in netplay)"]
    GameLogic["Game Runtime\n(Controller Input, Video)"]

    LobbySignaling -->|match setup| Config
    LobbySignaling -->|seat assign| Transport
    Config -->|configures| DelaySync
    Config -->|configures| Rollback
    Transport -->|input relay| DelaySync
    Transport -->|input relay| Rollback
    DelaySync --> Scheduler
    Rollback --> Scheduler
    Scheduler --> GameLogic
    Overlay --> GameLogic
```

- Lobby signaling (in `runtime/src/psx_lobby_client.c`) handles matchmaking and seat assignment.
- Transport layer built atop `recomp-net` manages session peer connectivity and reliable input relay.
- The netplay facade in `runtime/src/psx_netplay.c` schedules input publishing and frame advancement under delay-sync or rollback configured in `PsxNetplayConfig` (defined in `runtime/include/psx_netplay.h`).
- Rollback is implemented separately in `runtime/src/psx_netplay_rb.c` and tightly integrated with input history, snapshot rings, and hash confirmation (through modules like `netplay_input_hist.h`, `netplay_snap_ring.h`, `netplay_hash_confirm.h`).
- Scheduler glue in `runtime/src/psx_netplay_sched.c` connects recomp-net's scheduling protocols with PSXRecomp's runtime logic.

---

### High-level Netplay Configuration and Behavior

```mermaid
classDiagram
    class PsxNetplayConfig {
        +int enabled
        +int local_slot
        +int spectator
        +int host_spectates
        +int port_map_valid
        +int port_of_slot[9]
        +int slot_count
        +int player_count
        +uint32_t occupied_mask
        +int input_player
        +int input_delay
        +int input_prediction
        +int force_input_relay
        +int transport
        +int rollback
        +int guest_memcard
        +uint32_t session_id
        +char bind_hostport[64]
        +char peer_hostport[64]
    }

    PsxNetplayConfig "1" --> "1" PsxNetplay "Manages"
```

- `local_slot` identifies the local player's assigned slot.
- `host_spectates` enables the host spectator mode.
- `input_delay` and `input_prediction` control synchronization timing and rollback depth.
- `transport` can switch between ICE (internet-friendly relay/NAT traversal) or LAN UDP.
- `rollback` toggles rollback mode on/off for the session.
- `guest_memcard` enables guest memory card bringing feature.

---

### Session Slot and Controller Port Mapping Logic

Slots in the networking session do not necessarily directly correspond to controller ports due to host spectating:

```mermaid
flowchart TD
    Slot0["Slot 0"]
    Slot1["Slot 1"]
    Slot2["Slot 2"]
    HostSilent["Host Silent Pad (Slot 0 when host spectates)"]
    Port0["Controller Port 0"]
    Port1["Controller Port 1"]
    Port2["Controller Port 2"]

    subgraph HostSpectates_Used
        HostSilent -->|No port| None
        Slot1 --> Port0
        Slot2 --> Port1
    end

    subgraph HostSpectates_Off
        Slot0 --> Port0
        Slot1 --> Port1
        Slot2 --> Port2
    end
```
- When host spectates mode is enabled (`host_spectates=1`), the host occupies slot 0 but does not map to any controller port (silenced).
- Player slots start from slot 1 and map to controller ports starting at port 0.
- This logic is handled internally by functions like `np_slot_to_port()` and related session state in `runtime/src/psx_netplay.c` (lines 60–100).

---

## Summary of Netplay Components and Child Pages

| Topic                        | Role & Description                                                                                     | Child Page Link                         |
|------------------------------|------------------------------------------------------------------------------------------------------|---------------------------------------|
| **Lobby, Transport, Session** | Handles matchmaking, signaling, seat assignment, host relay, LAN beacon, guest sandbox, netplay config, optional auth, exit reason handling, and libjuice dependency integration. | [Lobby, Transport and Session Setup](#8.1)          |
| **Rollback, Snapshots, Determinism** | Implements rollback episodes, snapshot ring buffering, input history tracking, input hash confirmations, state digests, divergent core partitions, and scheduler bridging with recomp-net. | [Rollback, Snapshots and Determinism](#8.2)            |

---

## Further Reading

For those looking to get a detailed understanding and source references on the netplay system:

- See `runtime/include/psx_netplay.h` for the core netplay config and API interfaces.
- Lobby client implementation starts in `runtime/src/psx_lobby_client.c`.
- Rollback logic and episode state management are primarily in `runtime/src/psx_netplay_rb.c` and `runtime/include/psx_netplay_rb.h`.
- Input scheduling is layered in `runtime/src/psx_netplay_sched.c`.
- Overall network logic is coordinated in `runtime/src/psx_netplay.c`.

---

This page gives a concise architecture-level overview, connecting multiplayer matchmaking, transport, and gameplay sync strategies, while delegating technical protocol and algorithmic specifics to its children.

---

## Sources

- `runtime/src/psx_netplay.c` [1-205]()
- `runtime/src/psx_lobby_client.c` [1-158]()
- `runtime/src/psx_netplay_rb.c` [1-182]()
- `runtime/include/psx_netplay_rb.h` [1-152]()
- `runtime/src/psx_netplay_sched.c` [1-237]()
- `runtime/include/psx_netplay.h` [1-152]()
- `docs/NETPLAY.md` [1-137]()
- `docs/ROLLBACK_MOTK_HOOKUP.md` [1-113]()

---

