<!-- source: DeepWiki mcp.deepwiki.com · repo RetroPortingToolKit/snesrecomp · page 5 Netplay and Lobby · fetched 2026-11-16 -->

# Netplay and Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [docs/LAUNCHER_DESIGN.md](docs/LAUNCHER_DESIGN.md)
- [docs/RECOMP_NET.md](docs/RECOMP_NET.md)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [runner/recomp_net.cmake](runner/recomp_net.cmake)
- [tests/auth/secret_path_test.c](tests/auth/secret_path_test.c)

</details>



The `snesrecomp` multiplayer architecture provides online and LAN netplay capabilities built around modular transport layers, WebSocket-driven lobby matchmaking, and dual-mode execution support (delay-sync and state-rollback). Core networking components are integrated via optional submodules and C runtime wrappers.

For deep technical details, see the child pages:
- [Lobby Client and Host Integration](#5.1)
- [Delay-Sync and Rollback Netcode](#5.2)
- [recomp-net Submodule and Accounts](#5.3)

---

## Netplay Architecture Overview

The following diagram illustrates how the game runtime connects to the underlying netplay subsystems, CMake configuration hooks, and transport modules.

```mermaid
graph TD
    subgraph "Game Target"
        M[MainLoop] -->|Calls| SNP[snes_netplay.h]
        SNP -->|Barrier Admit| HBA[snes_host_barrier_admit]
    end
    subgraph "Build Integration"
        CM[runner/recomp_net.cmake] -->|Adds Submodule| RNET[lib/recomp-net]
        CM -->|Adds Submodule| RB[lib/retcomm-rbengine]
    end
    subgraph "Transports & Lobbies"
        RNET -->|LAN UDP / Direct| LAN[rnet_session_start_lan]
        RNET -->|ICE / libjuice| ICE[rnet_session_start_ice]
        ICE -->|Turn / Stun| COT[Coturn Server]
    end

    SNP -.->|Links| RNET
    HBA -.->|Rollback Probes| RB
```
*Diagram: Netplay system architecture mapping to code components.*

Sources: `docs/RECOMP_NET.md:1-167]`, `runner/recomp_net.cmake:1-158]()`

---

## 5.1 Lobby Client and Host Integration

Lobby integration bridges external matchmaking interfaces (such as the MotK WebSocket lobby protocol or the Dear ImGui UI launcher) with the local game runtime. It manages room creation, seat caps, automatch parameters, mod configuration plans, and LAN discovery mechanisms.

Games interact with the lobby through standardized client routines that handle seat claims, direct UDP handoffs, and rematch signaling without cluttering core game code. For comprehensive protocol specs, room states, and launcher handoffs, see [Lobby Client and Host Integration](#5.1).

Sources: `docs/LAUNCHER_DESIGN.md:1-66]()`, `docs/RECOMP_NET.md:124-139]()`

---

## 5.2 Delay-Sync and Rollback Netcode

Execution synchronization is handled via two primary admittance models: default **delay-sync** and opt-in **state-rollback** (`SNES_NET_MODE=rollback`). The `snes_netplay` engine loop coordinates frame pacing, input staging, and remote lead calculations.

The runtime utilizes barrier admission checks via `snes_host_barrier_admit()` to control simulation ticks, pausing simulation and preserving held frames during starvation events [docs/RECOMP_NET.md:89-122](). Rollback integration (`lib/retcomm-rbengine`) relies on state snapshot digests, boundary rings, and divergence probes to resynchronize states when dropped packets or desyncs occur. For implementation specifics, loop structures, and starvation parameters, see [Delay-Sync and Rollback Netcode](#5.2).

Sources: `docs/RECOMP_NET.md:11-167]`, `runner/recomp_net.cmake:113-135]()`

---

## 5.3 recomp-net Submodule and Accounts

Netplay capabilities are packaged as modular git submodules rooted at `lib/recomp-net` and `lib/retcomm-rbengine` [.gitmodules:1-9](). Projects enable these features declaratively in their build configurations using helper functions defined in CMake scripts [runner/recomp_net.cmake:137-158]().

Network traversal supports both direct LAN configurations and WAN connections via ICE/libjuice with STUN/TURN server integration [docs/RECOMP_NET.md:54-66](). Additionally, account subsystem handlers securely manage credentials, handling persistent path configuration, automatic retry policies during network disconnects, and legacy path migration [tests/auth/secret_path_test.c:1-127](). For complete submodule setup instructions and authentication details, see [recomp-net Submodule and Accounts](#5.3).

Sources: `docs/RECOMP_NET.md:20-66]`, `runner/recomp_net.cmake:1-158]`, `tests/auth/secret_path_test.c:1-127]`, `.gitmodules:1-10]()`

---

