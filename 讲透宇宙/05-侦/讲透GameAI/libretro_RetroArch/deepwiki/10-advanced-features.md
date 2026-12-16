<!-- source: DeepWiki mcp.deepwiki.com · repo libretro/RetroArch · page 10 Advanced Features · fetched 2026-11-12 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cheevos/cheevos.c
- cheevos/cheevos.h
- cheevos/cheevos_client.c
- cheevos/cheevos_client.h
- cheevos/cheevos_locals.h
- cheevos/cheevos_menu.c
- cheevos/cheevos_menu.h
- network/cloud_sync/google_drive.c
- network/cloud_sync/s3.c
- network/cloud_sync/webdav.c
- network/cloud_sync_driver.c
- network/cloud_sync_driver.h
- network/netplay/README
- network/netplay/netplay.h
- network/netplay/netplay_defines.h
- network/netplay/netplay_frontend.c
- network/netplay/netplay_nsnetservice.m
- network/netplay/netplay_private.h
- tasks/task_cloudsync.c

</details>



This page provides a high-level overview of RetroArch's advanced feature set, which extends the frontend's capabilities beyond basic emulation. These features include synchronized online multiplayer, achievement tracking, cloud-based save synchronization, and deep internationalization.

Advanced features are typically implemented as asynchronous background tasks using the `retro_task_t` system to ensure the main runloop remains responsive. [tasks/tasks_internal.h:1-100]()

## Netplay System

Netplay is RetroArch's implementation of online multiplayer, allowing users to play games together over a network by synchronizing game states between instances.

### Architecture
The netplay system uses a client-server model where one instance acts as the host and others connect as clients. It utilizes a sophisticated rollback architecture, maintaining a ring of state buffers to synchronize deterministic cores. [network/netplay/README:20-40](). To facilitate connections through firewalls, RetroArch supports MITM (Man-In-The-Middle) relay servers and NAT traversal (UPnP/PMP). [network/netplay/netplay_frontend.c:208-214](), [network/natt.c:1-50]().

### Technical Components
*   **Protocol**: Defined by `netplay_cmd` constants such as `NETPLAY_CMD_INPUT`, `NETPLAY_CMD_SYNC`, and `NETPLAY_CMD_CRC` for state verification. [network/netplay/netplay_private.h:95-201]()
*   **Discovery**: Supports LAN scanning via `DISCOVERY_QUERY_MAGIC` to find local rooms. [network/netplay/netplay_frontend.c:141-143]()
*   **Spectating**: Allows users to join sessions without sending input via `NETPLAY_CMD_SPECTATE`. [network/netplay/netplay_private.h:128-130]()

```mermaid
flowchart TB
    subgraph "Netplay Logic (Code Entities)"
        A["netplay_frontend.c"] -->|"Manages"| B["netplay_t (State Struct)"]
        B --> C["netplay_private.h (Command Protocol)"]
        A --> D["natt.c (NAT Traversal / UPnP)"]
        A --> E["netplay_rooms_parse (Lobby API)"]
    end
    
    subgraph "Communication Layer"
        F["net_socket.h (TCP/UDP)"]
        G["mitm_server_t (Relay Servers)"]
        H["Discord Presence (HAVE_DISCORD)"]
    end

    A --- F
    B --- G
    B --- H
```

For detailed technical information on synchronization, relay servers, and NAT traversal, see **[Netplay System](#10.1)**.

Sources: [network/netplay/netplay_frontend.c:132-211](), [network/netplay/netplay_private.h:95-201](), [network/netplay/README:1-60]()

## RetroAchievements Integration

RetroArch integrates with the RetroAchievements.org API to provide trophy-like achievements for classic games. This system relies on the `rcheevos` library to evaluate memory-based triggers in real-time.

### Integration Points
The integration is primarily handled in `cheevos.c`, which manages the client logic, and `cheevos_client.c`, which handles HTTP API communication via `rc_client_t`. [cheevos/cheevos.c:83-115]()

*   **Hardcore Mode**: Managed via `hardcore_allowed` and `hardcore_being_enabled` flags to disable features like savestates and cheats. [cheevos/cheevos_locals.h:122-125]()
*   **Memory Mapping**: The `rc_libretro_memory_regions_t` structure maps achievement addresses to core memory. [cheevos/cheevos_locals.h:86]()
*   **Rich Presence**: Uses `rcheevos_get_richpresence` to generate status strings based on in-game memory values. [cheevos/cheevos.h:59]()

For technical details on the evaluation engine and API communication, see **[RetroAchievements Integration](#10.2)**.

Sources: [cheevos/cheevos.c:1-115](), [cheevos/cheevos_locals.h:83-130](), [cheevos/cheevos_client.c:92-144]()

## Cloud Sync and Online Features

RetroArch supports modern online features including cloud-based save synchronization and an integrated online updater for cores, assets, and databases.

### Cloud Synchronization
The cloud sync system uses a state machine (`task_cloud_sync_phase`) to handle asynchronous uploads and downloads to various backends. [tasks/task_cloudsync.c:46-55]()

| Backend | Implementation Detail |
| :--- | :--- |
| **WebDAV** | Generic support via `webdav_state_t` with Digest/Basic auth. [network/cloud_sync/webdav.c:49-65]() |
| **S3** | Amazon S3 and Cloudflare R2 support with multipart upload logic. [network/cloud_sync/s3.c:29-80]() |
| **Google Drive** | Integrated driver for Google storage via `google_drive.c`. |
| **Conflict Resolution** | Managed via `conflict_resolution` modes (keep local vs server). [tasks/task_cloudsync.c:86-88]() |

### Online Updater
The online updater leverages the task system to fetch manifest files and compressed packages. It includes automated core updating, thumbnail downloading, and playlist database management. [tasks/tasks_internal.h:1-200]()

```mermaid
flowchart LR
    subgraph "Cloud Sync Pipeline"
        A["task_cloudsync.c"] -->|"State Machine"| B["task_cloud_sync_state_t"]
        B --> C{"cloud_sync_driver.h"}
        C --> D["webdav.c"]
        C --> E["s3.c"]
        C --> F["google_drive.c"]
    end
```

For details on sync backends and conflict resolution, see **[Cloud Sync and Online Features](#10.3)**.

Sources: [tasks/task_cloudsync.c:46-92](), [network/cloud_sync/webdav.c:49-94](), [network/cloud_sync/s3.c:55-80]()

## Internationalization (i18n)

RetroArch features a robust message hash system that supports dozens of languages, including non-Latin scripts.

### The Message Hash System
UI strings are never hardcoded as literals in the menu drivers. Instead, they are referenced via the `MSG_HASH()` macro, which retrieves the appropriate translation from a language-specific header file. [intl/msg_hash_us.h:1-50]()

### Translation Maturity
The project tracks translation progress and approval status in `progress.h`. Several languages maintain 100% translation coverage, ensuring a localized experience across the global user base. [intl/progress.h:33-163]()

Sources: [intl/progress.h:1-164](), [intl/msg_hash_us.h:1-100]()

---

