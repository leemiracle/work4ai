<!-- source: DeepWiki mcp.deepwiki.com · repo Ebony-Vinyl/dsh-our-free-model · page 9 Distribution: Feed, Updater & Hot Reload · fetched 2026-12-01 -->

# Distribution: Feed, Updater & Hot Reload

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/build-manifest.mjs](scripts/build-manifest.mjs)
- [scripts/engine-payload-test.mjs](scripts/engine-payload-test.mjs)
- [scripts/feed-test.mjs](scripts/feed-test.mjs)
- [scripts/fixtures/README.md](scripts/fixtures/README.md)
- [scripts/fixtures/updater-1.3.1.mjs](scripts/fixtures/updater-1.3.1.mjs)
- [scripts/fixtures/updater-2.5.9.mjs](scripts/fixtures/updater-2.5.9.mjs)
- [scripts/freetier-gate-test.mjs](scripts/freetier-gate-test.mjs)
- [scripts/sniff-test.mjs](scripts/sniff-test.mjs)
- [scripts/updater-test.mjs](scripts/updater-test.mjs)
- [src/feed.js](src/feed.js)
- [src/probe.js](src/probe.js)
- [src/updater.js](src/updater.js)

</details>



This page provides a high-level overview of how the `dsh-our-free-model` plugin manages its own distribution, including checking for new releases, applying signed updates, hot reloading the plugin without requiring a full `dsh` restart, and managing remote announcements. This self-distribution mechanism ensures users always have access to the latest features and bug fixes.

The system is composed of three main parts:
*   A **Release Feed & Manifest** that publishes version metadata and file integrity hashes signed via Ed25519 [feed/manifest.json:1-169](), [src/updater.js:37-135]().
*   An **In-App Updater & Hot Reload** mechanism that downloads, verifies, stages, backs up, and replaces files atomically before reloading the plugin runtime [src/updater.js:1-26](), [src/reload.js:1-125]().
*   An **Announcement Feed Backend** for polling, validating, caching, and serving remote in-app announcements [src/feed.js:1-26]().

For detailed information on each component, please refer to their respective child pages:
- [Release Feed & Manifest Building](#9.1)
- [Updater & Hot Reload](#9.2)
- [Announcement Feed Backend](#9.3)

---

## Release Feed & Manifest Building

The release feed is a crucial component for the plugin's self-update capability. It consists of a `manifest.json` file that lists all files belonging to a specific release, along with their sizes and SHA-256 hashes [feed/manifest.json:1-169](). This manifest is signed with an Ed25519 private key, and the plugin verifies this signature using a pinned public key (`PINNED_MANIFEST_PUBLIC_KEY`) to ensure authenticity and integrity [src/updater.js:70-135]().

The manifest build process (`scripts/build-manifest.mjs`) hashes every shipped file, handles Line Feed (LF) normalization, and computes digests before signing [scripts/build-manifest.mjs:1-126]().

For details on the `manifest.json` format, manifest building, integrity checks, and fixtures, see [Release Feed & Manifest Building](#9.1).

### Manifest Structure
```mermaid
graph TD
    A["feed/manifest.json"] --> B["version (string)"]
    A --> C["base (string)"]
    A --> D["publishedAt (ISO 8601)"]
    A --> E["notes (string)"]
    A --> F["files (array)"]
    A --> G["signature (base64 string)"]
    F --> H["File Object"]
    H --> I["path (string)"]
    H --> J["size (number)"]
    H --> K["sha256 (string)"]
```
Sources: [feed/manifest.json:1-169]()

### Manifest Signing and Verification
```mermaid
graph TD
    subgraph "Release Process"
        A["Plugin Files"] --> B["scripts/build-manifest.mjs"]
        B --> C["Calculate SHA-256 & Size"]
        C --> D["Generate Unsigned Manifest"]
        D --> E["Sign Manifest (Ed25519 Private Key)"]
        E --> F["Signed manifest.json"]
    end

    subgraph "Updater Process"
        G["PluginUpdater (src/updater.js)"] --> H["Fetch manifest.json"]
        H --> I["Verify Manifest Signature (Ed25519 Public Key)"]
        I -- "Valid Signature" --> J["Parse Manifest"]
        I -- "Invalid Signature" --> K["Reject Update"]
    end

    F --> H
```
Sources: [src/updater.js:37-135](), [scripts/build-manifest.mjs:1-126]()

---

## Updater & Hot Reload

The plugin's in-app updater, implemented in `src/updater.js`, handles checking for, downloading, and applying new plugin versions [src/updater.js:1-26](). The update flow is designed to be robust against failures, ensuring that the plugin remains in a consistent state (either the old version or the new one):

1.  **Download**: Files are downloaded to a staging directory under the data directory [src/updater.js:1-20]().
2.  **Verify**: SHA-256 hashes are checked against the verified manifest before touching installed files [src/updater.js:1-20]().
3.  **Backup & Replace**: The installed package is backed up, and replacements are written via `<file>.ofm-new` and renamed atomically [src/updater.js:1-20]().
4.  **Reload**: `src/reload.js` executes `selfReload()` to re-import and activate the updated module graph [src/reload.js:1-125]().

Managed mode installations and legacy upgrade paths are also supported to handle package-manager constraints [scripts/updater-test.mjs:49-65]().

For a detailed explanation of the update and hot reload mechanisms, see [Updater & Hot Reload](#9.2).

### Updater Flow
```mermaid
graph TD
    A["PluginUpdater.check()"] --> B{"New Version Available?"}
    B -- "Yes" --> C["PluginUpdater.apply()"]
    C --> D["Download Files to Staging"]
    D --> E["Verify SHA-256 Hashes"]
    E -- "Success" --> F["Backup Current Plugin"]
    F --> G["Replace Files (Atomic Swap)"]
    G --> H["Verify Installed Files"]
    H -- "Success" --> I["selfReload() (src/reload.js)"]
    H -- "Failure" --> J["Rollback to Backup"]
    E -- "Failure" --> K["Discard Staged Files"]
    B -- "No" --> L["No Update Needed"]
```
Sources: [src/updater.js:1-26](), [scripts/updater-test.mjs:19-20]()

---

## Announcement Feed Backend

The `src/feed.js` module manages remote announcements displayed within the plugin's UI [src/feed.js:1-26](). The backend handles fail-open polling, validation, caching, and acknowledgement state management without resetting user history when feeds update [src/feed.js:1-26]().

For more information on announcement polling, validation rules, and the GitHub device-flow feedback client, see [Announcement Feed Backend](#9.3).

### Announcement Feed Process
```mermaid
graph TD
    A["src/feed.js"] --> B["Fetch Announcements"]
    B --> C["Parse Announcement Data"]
    C --> D["Check Acknowledged State"]
    D -- "New/Unacknowledged" --> E["Display in UI"]
    D -- "Acknowledged" --> F["Do Not Display"]
    A --> G["Refresh Mechanism"]
    G --> B
```
Sources: [src/feed.js:1-26]()

---

