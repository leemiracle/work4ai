<!-- source: DeepWiki mcp.deepwiki.com · repo kingcharleslzy-ai/dsh-purge · page 5 Update and Maintenance System · fetched 2026-11-19 -->

# Update and Maintenance System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/MAINTENANCE.md](docs/MAINTENANCE.md)
- [lib/core.js](lib/core.js)
- [lib/index.js](lib/index.js)
- [lib/update.js](lib/update.js)
- [package-lock.json](package-lock.json)

</details>



The Update and Maintenance System provides the architectural foundation for safe plugin lifecycle management, remote version verification, cryptographic integrity enforcement, transactional state rollbacks, content-addressed backup deduplication, and post-update settlement within the `dsh-purge-community` ecosystem. It guarantees that updates and maintenance operations do not leave host environments or user profiles in an inconsistent state.

Sources: `[lib/index.js:3-8]`, `[docs/MAINTENANCE.md:1-14]()`

---

## Architecture Overview

The system coordinates several decoupled modules located in `lib/` to handle network communication, state validation, snapshot creation, and host reapplication logic. 

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Update Checking"] --> B["Snapshot Creation"]
        B --> C["Transactional Installation"]
        C --> D["Host Settlement"]
    end
    subgraph "Code Entity Space"
        E["lib/update.js:checkUpdate"] --> F["lib/community.js:Maintenance"]
        F --> G["lib/update-install.js:overlayFromZip"]
        G --> H["lib/settle-policy.js:settleMayReapply"]
    end
```
Sources: `[lib/update.js:30-40]`, `[lib/community.js:8-12]()`, `[lib/settle-policy.js:45-52]()`

---

## 5.1 Update Pipeline — Checking, Downloading, and Installing

The update pipeline manages the discovery, verification, and deployment of new package releases. It supports channel management separating the verified `stable` fork release channel from legacy `beta` upstream channels, handles proxy and SOCKS5 network configurations, and enforces strict SHA256 checksum validation before any payload is staged.

For detailed information on the update lifecycle, check policies, proxy integrations, and state files (`update-state.json`, `update-status.json`), see [Update Pipeline — Checking, Downloading, and Installing](#5.1).

```mermaid
sequenceDiagram
    participant User as "User/CLI"
    participant Net as "lib/update-net.js"
    participant Updater as "lib/update.js"
    participant Maint as "lib/community.js Maintenance"
    User->>Updater: "applyUpdate()"
    Updater->>Net: "requestBuffer() with timeout"
    Net-->>Updater: "Archive Buffer & SHA256"
    Updater->>Maint: "snapshot() prior to install"
    Maint-->>Updater: "Maintenance Lock Acquired"
    Updater->>Updater: "Extract and Overlay"
```
Sources: `[lib/update.js:30-56]`, `[docs/MAINTENANCE.md:33-36]()`

---

## 5.2 Backup, Rollback, and Maintenance Locks

Transactional integrity is maintained via the `Maintenance` class and content-addressed snapshotting. Before any destructive file modification or package migration occurs, a backup manifest (`manifest.json`) is generated, capturing file hashes and active configurations, while binary assets are deduplicated into `objects/`. Maintenance locks prevent concurrent execution conflicts, and rollback transactions allow recovery from failed states.

For detailed mechanics on snapshot creation, deduplication algorithms, stale lock handling, retention policies, and transactional installation pipelines, see [Backup, Rollback, and Maintenance Locks](#5.2).

Sources: `[lib/core.js:10-12]`, `[docs/MAINTENANCE.md:11-30]()`

---

## 5.3 Reapply and Settle Policies

When host applications undergo updates, restarts, or ASAR replacements, applied patches may become unlinked or invalidated. The settle policy engine evaluates the system state during startup, inspecting applied stamps (`readAppliedStamp`, `stampMatches`) and verifying host patch markers (`hostStillHasAppliedPatches`) to determine whether automatic patch reapplication or healing is required.

For details on stamp validation, settle delays, and the startup settle pipeline, see [Reapply and Settle Policies](#5.3).

Sources: `[lib/index.js:45-52]`, `[lib/core.js:1-10]()`

---

