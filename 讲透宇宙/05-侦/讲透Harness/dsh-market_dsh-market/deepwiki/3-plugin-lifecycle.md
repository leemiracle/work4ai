<!-- source: DeepWiki mcp.deepwiki.com · repo dsh-market/dsh-market · page 3 Plugin Lifecycle · fetched 2026-11-13 -->

# Plugin Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/install.ts](src/install.ts)
- [src/pnpm-compat.ts](src/pnpm-compat.ts)
- [src/routes.ts](src/routes.ts)
- [src/verify.ts](src/verify.ts)
- [tests/flows.spec.ts](tests/flows.spec.ts)
- [tests/install.spec.ts](tests/install.spec.ts)
- [tests/pnpm-compat.spec.ts](tests/pnpm-compat.spec.ts)
- [tests/verify.spec.ts](tests/verify.spec.ts)

</details>



The plugin lifecycle in `dsh-market` governs the entire journey of a plugin—from its discovery in the remote registry to its active execution within a DeepSeek Harness (DSH) profile. This lifecycle is managed by a coordination layer that bridges the React client UI with the host-side `pnpm` execution and filesystem operations.

## Lifecycle Overview

The lifecycle consists of six primary phases. The system uses a mutation lock (`withMutationLock`) to ensure that only one lifecycle-altering operation (install, update, uninstall) occurs at a time per profile.

### 1. Discovery
Plugins are discovered via a curated registry (defaulting to `awesome-dsh-plugin.com`). The host fetches this registry, caches it to minimize network overhead, and serves it to the client. If the network is unavailable, the system fallbacks to a local snapshot.
*   **Key Entity:** `loadRegistry` [src/registry.ts:14-14]()
*   **For details, see [Registry & Plugin Discovery](#3.1).**

### 2. Installation Pipeline
When a user triggers an installation, the host invokes `pnpm` via the `dsh` CLI. This process includes automatic recovery for common `pnpm` traps (like hoist pattern drifts or fresh-release safety waits) and validates that the downloaded package actually contains a valid DSH manifest and required build artifacts.
*   **Key Entity:** `withHoistRecovery` [src/install.ts:48-48]()
*   **For details, see [Installation Pipeline](#3.2).**

### 3. Activation & Hot-Mounting
After installation, plugins must be "activated." The market attempts to "hot-mount" plugins—injecting them into the running DSH process without requiring a full restart. This is achieved by generating ephemeral YAML patches that Cordis (the underlying framework) monitors via HMR (Hot Module Replacement).
*   **Key Entity:** `verifyActivation` [src/verify.ts:126-126]()
*   **For details, see [Activation & Hot-Mounting](#3.3).**

### 4. Toggling (The Patch Layer)
Users can enable or disable plugins through the UI. These toggles are persisted in the profile's `cordis.patch.yml`. The "Patch Layer" acts as the durable source of truth for plugin state, ensuring that user choices survive across application restarts.
*   **Key Entity:** `disableRow` / `enableRow` [src/patch.ts:38-38]()
*   **For details, see [Plugin Toggling & the Patch Layer](#3.4).**

### 5. Updates & Version Management
The market periodically checks for newer versions of installed plugins by querying npm or GitHub. It respects a "release age" safety margin to avoid buggy fresh releases and uses SemVer logic to determine if a version constitutes an upgrade.
*   **Key Entity:** `checkUpdates` [src/updates.ts:32-32]()
*   **For details, see [Updates & Version Management](#3.5).**

### 6. Uninstallation
Removing a plugin involves deleting it from the `package.json` dependencies, removing its files from `node_modules`, and cleaning up any orphan rows in the `cordis.patch.yml` to prevent configuration rot.
*   **Key Entity:** `runDshPlugin` with `remove` arg [src/routes.ts:133-136]()

---

## State Transition Diagram

The following diagram illustrates how a plugin moves through different logical states as perceived by the `verifyActivation` engine.

**Plugin Activation State Machine**
```mermaid
stateDiagram-v2
    [*] --> "missing" : "Discovery"
    "missing" --> "installing" : "pnpm add"
    "installing" --> "restart" : "Installed to manifest"
    "restart" --> "live" : "Hot-mount / Boot"
    "live" --> "disabled" : "User Toggle Off"
    "disabled" --> "live" : "User Toggle On"
    "live" --> "broken" : "Artifact Missing"
    "restart" --> "broken" : "Manifest Invalid"
    "live" --> [*] : "pnpm remove"
    "broken" --> [*] : "pnpm remove"
```
**Sources:** [src/verify.ts:17-32](), [src/install.ts:93-106]()

---

## Code Entity Map: Installation to Execution

This diagram bridges the natural language concepts of "Installing" and "Running" to the specific code entities that handle them.

**Installation & Activation Flow**
```mermaid
graph TD
    subgraph "Client Space (Browser)"
        [UI_Install_Button] --> |"POST /dsh-market/install"| [Routes_install]
    end

    subgraph "Host Space (Node.js)"
        [Routes_install] --> [withHoistRecovery]
        [withHoistRecovery] --> |"exec"| [pnpm_CLI]
        [pnpm_CLI] --> |"writes"| [node_modules]
        
        [node_modules] --> [validateAddedPlugins]
        [validateAddedPlugins] --> [verifyActivation]
        
        [verifyActivation] --> |"if valid"| [hotMount]
        [hotMount] --> |"writes"| [MarketHotTree_YAML]
    end

    subgraph "DSH Runtime (Cordis)"
        [MarketHotTree_YAML] --> |"HMR Watch"| [Plugin_Fiber_Active]
    end

    [Routes_install] -- "Source: src/routes.ts" --> [withHoistRecovery]
    [withHoistRecovery] -- "Source: src/install.ts" --> [pnpm_CLI]
    [verifyActivation] -- "Source: src/verify.ts" --> [hotMount]
```
**Sources:** [src/routes.ts:135-151](), [src/install.ts:48-98](), [src/hot.ts:16-18](), [src/verify.ts:126-170]()

---

## Activation States Reference

The `verifyActivation` function determines the status of a plugin by comparing the **Observed** state (what is currently running in the loader) against the **Inferred** state (what is written in the profile manifest).

| State | Description | Code Condition |
| :--- | :--- | :--- |
| `live` | Running in the current composition. | `loaderLive` is true [src/verify.ts:161-161]() |
| `restart` | Installed and scheduled for next boot, but not live now. | `inBundles` is true, but not live [src/verify.ts:135-161]() |
| `disabled` | User has explicitly turned the plugin off. | `isDisabled` flag is true [src/verify.ts:145-152]() |
| `broken` | Plugin is missing a DSH manifest or entry artifact. | `hasDshManifest` is false [src/verify.ts:162-171]() |
| `inert` | Installed as a plain dependency, not a DSH plugin. | No `dsh.bundle` or `dsh.client` [src/verify.ts:88-92]() |
| `missing` | Not found in the `node_modules` directory. | `readPkgDsh` returns null [src/verify.ts:138-140]() |

**Sources:** [src/verify.ts:17-32](), [src/verify.ts:126-170](), [tests/verify.spec.ts:44-136]()

---

