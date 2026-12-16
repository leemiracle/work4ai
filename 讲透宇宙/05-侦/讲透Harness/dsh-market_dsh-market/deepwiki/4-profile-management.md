<!-- source: DeepWiki mcp.deepwiki.com · repo dsh-market/dsh-market · page 4 Profile Management · fetched 2026-11-13 -->

# Profile Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/profile.ts](src/profile.ts)
- [src/routes.ts](src/routes.ts)
- [tests/flows.spec.ts](tests/flows.spec.ts)
- [tests/profile.spec.ts](tests/profile.spec.ts)

</details>



The Profile Management system oversees the physical structure and manifest state of DeepSeek Harness (DSH) profiles. It treats the profile's `package.json` as the source of truth for installed plugins while providing robust mechanisms for filesystem resolution, atomic backups, and logical grouping of plugins.

### Profile Structure and Manifests

A DSH profile is a directory containing a `package.json` manifest, a `node_modules` tree, and a `pnpm-lock.yaml` file. The market distinguishes between "in-box" bundles (official DSH components) and community plugins to ensure core system stability while allowing full extensibility.

| Entity | Role |
| :--- | :--- |
| `profileDir` | Resolves the profile path using `DSH_HOME` or explicit overrides for DSH Desktop. |
| `INBOX_BUNDLES` | A hardcoded set of official packages (e.g., `@deepseek-ai/dsh-base`) hidden from standard plugin lists. |
| `readManifestDeps` | Reads the raw dependency map, used primarily for rollback snapshots. |
| `restoreManifestDeps` | Performs "manifest surgery" to remove ghost dependencies left by failed `pnpm` operations. |

**Diagram: Profile Resolution and Manifest Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User / DSH Desktop"]
        ProfileName["Profile Name (e.g., 'web')"]
    end

    subgraph "Code Entity Space"
        PD["profileDir()"]
        ENV["process.env.DSH_HOME"]
        PK["package.json"]
        RMD["readManifestDeps()"]
        RTD["restoreManifestDeps()"]
    end

    User --> PD
    ProfileName --> PD
    ENV -.-> PD
    PD --> PK
    PK --> RMD
    RMD -- "Snapshot" --> RTD
    RTD -- "Direct Write" --> PK
```
Sources: [src/profile.ts:16-20](), [src/profile.ts:29-33](), [src/profile.ts:56-65](), [src/profile.ts:78-94]()

For details on how the market interacts with the profile filesystem, see [Profile Filesystem & Manifest Operations](#4.1).

---

### Backup & Restore

The backup system enables users to export their entire plugin configuration into a portable `ProfileBackup` format. This includes the manifest dependencies, the `MarketState` (groups and toggles), and the bundle load order. 

The system supports multiple backends:
*   **Local/WebDAV:** Uploads and downloads with SSRF hardening and DNS-rebinding protection.
*   **GitHub Gist:** Synchronizes profile state to a private or public Gist for cross-device persistence.

The restoration process uses a `mergeRestoreManifest` strategy to reconcile backed-up versions with currently installed plugins, ensuring that core system dependencies are never accidentally deleted during a restore.

For details on schema versions and sync providers, see [Backup & Restore](#4.2).

Sources: [src/routes.ts:41-47](), [src/backup.ts:42-44]()

---

### Plugin Groups & MarketState

Users can organize their installed plugins into named **Groups**. This allows for batch operations, such as enabling all "Developer Tools" or disabling all "Social Integration" plugins at once. 

The state is persisted in `.dsh-market/state.json` via the `MarketState` interface, which tracks:
*   **Disabled Set:** A list of plugins explicitly turned off by the user.
*   **Groups Map:** Associations between group names and lists of plugin IDs.
*   **Group Order:** The visual sorting of groups in the UI.

The system also enforces **Theme Exclusivity**: only one theme-category plugin can be active at a time within the market state.

**Diagram: Market State Management**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UI["UI Toggle / Grouping"]
        Disk["Disk Storage"]
    end

    subgraph "Code Entity Space"
        MS["MarketState Interface"]
        RMS["readMarketState()"]
        WMS["writeMarketState()"]
        STATE[".dsh-market/state.json"]
        GRP["groups.ts"]
    end

    UI --> GRP
    GRP --> WMS
    WMS --> STATE
    STATE --> RMS
    RMS --> MS
```
Sources: [src/routes.ts:16-19](), [src/hot.ts:17-18](), [src/groups.ts:19-19]()

For details on group operations and state persistence, see [Plugin Groups & MarketState](#4.3).

---

### Child Pages
*   **[Profile Filesystem & Manifest Operations](#4.1)**: Deep dive into `pnpm-workspace.yaml` management, lockfile commit extraction, and the `INBOX_BUNDLES` concept.
*   **[Backup & Restore](#4.2)**: Technical details on `createProfileBackup`, WebDAV hardening, and atomic manifest rollback.
*   **[Plugin Groups & MarketState](#4.3)**: Details on the `MarketState` schema, `GroupSwitchState` UI logic, and theme management rules.

---

