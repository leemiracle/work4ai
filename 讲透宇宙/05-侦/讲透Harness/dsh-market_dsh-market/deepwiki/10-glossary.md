<!-- source: DeepWiki mcp.deepwiki.com · repo dsh-market/dsh-market · page 10 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [client/client.js](client/client.js)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/backup.ts](src/backup.ts)
- [src/check.ts](src/check.ts)
- [src/client/Diagnostics.tsx](src/client/Diagnostics.tsx)
- [src/client/market-data.ts](src/client/market-data.ts)
- [src/hot.ts](src/hot.ts)
- [src/install.ts](src/install.ts)
- [src/order.ts](src/order.ts)
- [src/patch.ts](src/patch.ts)
- [src/pnpm-compat.ts](src/pnpm-compat.ts)
- [src/profile.ts](src/profile.ts)
- [src/routes.ts](src/routes.ts)
- [src/verify.ts](src/verify.ts)
- [tests/backup.spec.ts](tests/backup.spec.ts)
- [tests/check.spec.ts](tests/check.spec.ts)
- [tests/client/diagnostics-panels.spec.tsx](tests/client/diagnostics-panels.spec.tsx)
- [tests/flows.spec.ts](tests/flows.spec.ts)
- [tests/hot.spec.ts](tests/hot.spec.ts)
- [tests/install.spec.ts](tests/install.spec.ts)
- [tests/market-data.spec.ts](tests/market-data.spec.ts)
- [tests/patch.spec.ts](tests/patch.spec.ts)
- [tests/pnpm-compat.spec.ts](tests/pnpm-compat.spec.ts)
- [tests/profile.spec.ts](tests/profile.spec.ts)
- [tests/themes.spec.ts](tests/themes.spec.ts)
- [tests/verify.spec.ts](tests/verify.spec.ts)

</details>



This glossary defines technical terms, domain-specific concepts, and architectural components used within the `dsh-market` codebase.

## Core Domain Concepts

### Profile
A directory containing a specific DeepSeek Harness (DSH) configuration, including a `package.json` manifest, a `pnpm-lock.yaml` file, and a `node_modules` tree. The market operates within the context of an "active profile".
*   **Implementation:** Resolved via `profileDir` in [src/profile.ts:16-20](). It defaults to `$DSH_HOME/profiles/<name>` or `~/.dsh/profiles/<name>`.
*   **Code Pointers:** `src/profile.ts` handles all filesystem interactions with the profile.

### Bundle
A DSH-specific plugin packaging format. A package is considered a bundle if its `package.json` contains a `dsh.bundle` property [src/profile.ts:131-139](). Bundles typically include a `cordis.patch.yml` file which describes how the plugin is wired into the DSH runtime.
*   **Official Bundles:** The market hides internal DSH bundles (e.g., `@deepseek-ai/dsh-base`) from the user-facing list using the `INBOX_BUNDLES` set [src/profile.ts:29-33]().

### Hot-Mounting
 The process of activating a plugin in the current running DSH process without requiring a full restart.
*   **Mechanism:** It creates ephemeral YAML files in the `.dsh-market/` directory and uses a specialized `MarketHotTree` (extending the Cordis `Include` class) to inject the plugin into the live composition [src/hot.ts:78-86]().
*   **Limitations:** Only "simple" patches (containing only `id` and `name` inserts) can be hot-mounted [src/hot.ts:110-139](). Patches with complex logic or config blocks fall back to **Restart Activation**.

### User Patch Layer (`cordis.patch.yml`)
A file located at the root of the profile directory used to persist plugin toggles and configuration overrides.
*   **Role:** The market writes to this file to enable or disable plugins permanently [src/patch.ts:115-128]().
*   **Protection:** Certain core modules are "protected" and cannot be disabled via the UI to prevent bricking the profile [src/patch.ts:27-31]().

---

## Technical Abbreviations & Terms

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **HMR** | Hot Module Replacement. In DSH, this refers to the ability of the loader to re-compose the plugin tree when `cordis.patch.yml` changes without a process restart. | [src/routes.ts:147-149]() |
| **NDJSON** | Newline Delimited JSON. Used by the `pnpm` progress reporter to stream installation events to the host, which are then proxied to the client. | [src/dsh-cli.ts:145-160]() |
| **SSRF** | Server-Side Request Forgery. The backup system implements hardening against this when interacting with WebDAV servers. | [src/backup.ts:210-230]() |
| **Boot ID** | A unique string generated at host startup. The client uses this to detect if the host has restarted. | [src/dsh-cli.ts:40-41]() |

---

## Architecture & Data Flow

### Host-Client Bridge
The system is split into a **Host** (Node.js/Cordis plugin) and a **Client** (React/Browser). They communicate via a REST API.

#### Diagram: Natural Language to Code Entity Mapping (API & Orchestration)

Title: "HTTP API to Service Mapping"
```mermaid
graph TD
    subgraph "Browser (Client Space)"
        UI["MarketSection.tsx"]
        Poll["Polling Loop (/status)"]
    end

    subgraph "Host (Server Space)"
        R["src/routes.ts"]
        subgraph "Services"
            CLI["src/dsh-cli.ts (pnpm execution)"]
            HOT["src/hot.ts (Hot Mounting)"]
            PROF["src/profile.ts (FS Operations)"]
            VER["src/verify.ts (Activation State)"]
        end
    end

    UI -- "POST /dsh-market/install" --> R
    Poll -- "GET /dsh-market/status" --> R
    
    R -- "calls runDshPlugin()" --> CLI
    R -- "calls hotMount()" --> HOT
    R -- "calls readInstalled()" --> PROF
    R -- "calls verifyActivation()" --> VER
```
**Sources:** [src/routes.ts:135-155](), [src/hot.ts:29-37](), [src/dsh-cli.ts:92-100]()

---

## Plugin Lifecycle States

The `ActivationState` determines how a plugin is displayed and what actions are available.

| State | Meaning | Code Logic |
| :--- | :--- | :--- |
| `live` | Running in the current process (via Hot-Mount or standard boot). | [src/verify.ts:161-170]() |
| `restart` | Installed in `node_modules` and added to `dsh.profile.bundles`, but not currently running. | [src/verify.ts:186-192]() |
| `inert` | Installed in `node_modules` but not registered as a DSH bundle (e.g., a library or client-only shim). | [src/verify.ts:200-205]() |
| `broken` | Listed as a bundle but missing a DSH manifest or its entry file (e.g., `index.js`) is missing. | [src/verify.ts:172-180]() |
| `disabled` | Explicitly turned off by the user in `cordis.patch.yml` or the market's internal state. | [src/verify.ts:145-152]() |

#### Diagram: Installation Data Flow

Title: "Installation Logic & Validation Flow"
```mermaid
graph TD
    subgraph "Command Execution"
        A["withHoistRecovery()"] --> B["runDshPlugin('pnpm add')"]
    end

    subgraph "Post-Install Validation"
        B --> C["retargetCollections()"]
        C --> D["validateAddedPlugins()"]
        D --> E{"Checks"}
        E -- "Missing lib/?" --> F["removeBroken()"]
        E -- "ID Conflict?" --> G["removeBroken()"]
        E -- "Valid?" --> H["hotMount() / scheduleRestart()"]
    end

    subgraph "Persistence"
        H --> I["restoreManifestDeps() (on failure)"]
        H --> J["writeMarketState()"]
    end
```
**Sources:** [src/install.ts:48-86](), [src/install.ts:108-138](), [src/profile.ts:78-94]()

---

## Key Files & Functions Reference

### Registry & Discovery
*   `RegistryPlugin`: Interface defining the shape of a plugin in the catalog [src/client/market-data.ts:13-32]().
*   `loadRegistry()`: Fetches the curated plugin list from the remote URL or local snapshot [src/registry.ts:14-16]().

### Process & Package Management
*   `runDshPlugin()`: The primary wrapper for spawning `pnpm` commands within the DSH environment [src/dsh-cli.ts:92-100]().
*   `withHoistRecovery()`: A wrapper that catches common `pnpm` errors (like major version drift or release age violations) and attempts automatic repair [src/install.ts:48-98]().
*   `scheduleRestart()`: Triggers a host process restart by spawning a detached helper process [src/restart.ts:35-40]().

### State & Configuration
*   `MarketState`: Durable state stored in `.dsh-market/state.json`, tracking user-disabled plugins and custom groups [src/hot.ts:163-170]().
*   `MarketConfig`: Configuration for the host plugin, including the `allowRestart` safety toggle [src/routes.ts:68-75]().

### Diagnostics
*   `analyzeProfile()`: Performs static analysis of the profile to detect version mismatches, duplicate loader IDs, and orphan patches [src/check.ts:27-30]().
*   `conflictingEntryIds()`: Checks if a new plugin's IDs clash with already installed bundles [src/profile.ts:170-185]().