<!-- source: DeepWiki mcp.deepwiki.com · repo Ebony-Vinyl/dsh-our-free-model · extra page Vault: Seals, Shards & Host Gating · fetched 2026-12-01 -->

# Vault: Seals, Shards & Host Gating

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/eac-seal-migration.md](docs/eac-seal-migration.md)
- [docs/issue-49-desktop-trust.md](docs/issue-49-desktop-trust.md)
- [scripts/mint-eac-seal-test.mjs](scripts/mint-eac-seal-test.mjs)
- [scripts/mint-eac-seal.mjs](scripts/mint-eac-seal.mjs)
- [scripts/trust-test.mjs](scripts/trust-test.mjs)
- [src/trust.js](src/trust.js)
- [src/vault-anchor.js](src/vault-anchor.js)
- [src/vault-data.js](src/vault-data.js)
- [src/vault.js](src/vault.js)

</details>



This page documents the cryptographic storage, shard derivation, host gating logic, and request trust fences protecting the co-paid lane in the codebase. It details how sensitive credentials are split across static files (`[src/vault-data.js]()` and `[src/vault-anchor.js]()`), reassembled securely via `[src/vault.js]()`, guarded against unauthorized runtime environments, and protected on the HTTP transport level via `[src/trust.js]()`.

---

## 1. Credential Sealing and Sharding Architecture

The co-paid lane's credentials and relay endpoints are never stored in plaintext within the package `[src/vault.js:4-5]()`. Instead, they reside at rest as an AES-256-GCM ciphertext (`LANE_SEAL`), while the decryption key is entirely absent from static storage `[src/vault.js:5-8]()`. The key is dynamically derived at unlock time from three masked shards split across two separate files: `[src/vault-data.js]()` and `[src/vault-anchor.js]()` `[src/vault.js:8-9]()`.

### Shard Unmasking & Key Derivation Flow

Each shard object contains a base64 seed `s` and masked shard data `w` `[src/vault-data.js:2-3](), [src/vault-anchor.js:2]().` The derivation pipeline proceeds through the following functions:

1. **`unmaskShard()`**: Takes a masked shard and its seed, applying an HKDF stream derived using `MASK_PEPPER` (`d21f0a5c7be94f13a68d20e4c9b73f58`) to XOR-unmask the raw bytes `[src/vault.js:38-39](), [src/vault.js:84-90]()`.
2. **`sealedShards()`**: Collects two shards from `LANE_SHARDS` and one from `LANE_ANCHOR` into a deterministic fixed array order `[src/vault.js:97-99](), [src/vault-anchor.js:2](), [src/vault-data.js:2-3]()`.
3. **`deriveSealKey()`**: Concatenates the unmasked shards as Initial Keying Material (IKM) and executes `crypto.hkdfSync()` with `HKDF_SALT` and `HKDF_INFO` to produce a 32-byte AES-256 key `[src/vault.js:31-33](), [src/vault.js:110-113]()`.
4. **`openSealWith()`**: Verifies and decrypts `LANE_SEAL` using AES-256-GCM with authenticated additional data (`SEAL_AAD = 'ofm-eac-desktop/v1'`), returning either a `direct` credential `{u, k}` or a `worker` gateway secret `{u, s}` `[src/vault.js:34](), [src/vault.js:126-135](), [src/vault.js:136-144]()`.

```mermaid
graph TD
    subgraph "Shard Storage Space"
        DataModule["LANE_SHARDS\n[src/vault-data.js:2-3]()"]
        AnchorModule["LANE_ANCHOR\n[src/vault-anchor.js:2]()"]
    end

    subgraph "Cryptographic Kernel Space"
        DataModule --> Unmask["unmaskShard()\n[src/vault.js:84-90]()"]
        AnchorModule --> Unmask
        Unmask --> Gather["sealedShards()\n[src/vault.js:97-99]()"]
        Gather --> Derive["deriveSealKey()\n[src/vault.js:110-113]()"]
        Derive --> Open["openSealWith()\n[src/vault.js:136-144]()"]
    end

    Open --> Result["Plaintext Credential\n({u, k} or {u, s})"]

    style DataModule fill:#fff,stroke:#333,stroke-width:2px
    style AnchorModule fill:#fff,stroke:#333,stroke-width:2px
    style Unmask fill:#fff,stroke:#333,stroke-width:2px
    style Gather fill:#fff,stroke:#333,stroke-width:2px
    style Derive fill:#fff,stroke:#333,stroke-width:2px
    style Open fill:#fff,stroke:#333,stroke-width:2px
    style Result fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram 1:** Seal Key Derivation Data Flow bridging storage entities to cryptographic routines.
Sources: `[src/vault.js:84-144](), [src/vault-anchor.js:2](), [src/vault-data.js:2-3]()`

---

## 2. Host Gating & Shell Flavors

Derivation alone does not open the seal. The runtime checks whether the calling process matches an approved host environment via `detectSealedHost()` `[src/vault.js:11-18]()`. If the environment does not match, the co-paid lane remains completely dark (no routes, no roster entries, no ciphertext execution) `[src/vault.js:16-18]()`.

### Host Detection Rules

The `detectSealedHost()` function inspects `process.env`, `process.execPath`, `process.argv`, and a kernel-supplied `profileName` to classify the host into one of three flavors `[src/vault.js:73-81]()`:

* **`FLAVOR_AIO`**: Tauri desktop shell (`com.deepseek.dsh.desktop.aio` in `DSH_HOME`, bundled `node.exe` under `resources\node\`, and `web-desktop` argument) `[src/vault.js:42](), [src/vault.js:74-77]()`.
* **`FLAVOR_WEB`**: Web profile contexts (`profileName === 'web'` or `'web-desktop'`) `[src/vault.js:44](), [src/vault.js:78]()`.
* **`FLAVOR_HARNESS`**: Electron desktop host (`profileName === 'desktop'` or `'tauri'`) `[src/vault.js:43](), [src/vault.js:79]()`.

```mermaid
graph TD
    ProcessContext["Process State\n({env, execPath, argv, profileName})\n[src/vault.js:73-81]()"] --> GateCheck{"detectSealedHost()\n[src/vault.js:73-81]()"}

    GateCheck -- "DSH_HOME AIO + node.exe + web-desktop" --> FlavorAIO["FLAVOR_AIO\n[src/vault.js:42, 74-77]()"]
    GateCheck -- "profileName === web / web-desktop" --> FlavorWeb["FLAVOR_WEB\n[src/vault.js:44, 78]()"]
    GateCheck -- "profileName === desktop / tauri" --> FlavorHarness["FLAVOR_HARNESS\n[src/vault.js:43, 79]()"]
    GateCheck -- "No Match" --> NullResult["null (Lane Dark)\n[src/vault.js:80]()"]

    FlavorAIO --> Unlock["unlockSealedLane()"]
    FlavorWeb --> Unlock
    FlavorHarness --> Unlock

    style ProcessContext fill:#fff,stroke:#333,stroke-width:2px
    style GateCheck fill:#fff,stroke:#333,stroke-width:2px
    style FlavorAIO fill:#fff,stroke:#333,stroke-width:2px
    style FlavorWeb fill:#fff,stroke:#333,stroke-width:2px
    style FlavorHarness fill:#fff,stroke:#333,stroke-width:2px
    style NullResult fill:#fff,stroke:#333,stroke-width:2px
    style Unlock fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram 2:** Host Gating Decision Tree mapping runtime parameters to shell flavors.
Sources: `[src/vault.js:42-45](), [src/vault.js:73-81]()`

---

## 3. Seal Minting and Offline Tooling

The offline CLI utility `[scripts/mint-eac-seal.mjs]()` generates new seal pairs from a private configuration JSON file `[scripts/mint-eac-seal.mjs:1-14](), [docs/eac-seal-migration.md:6-14]()`.

### Minting Constraints & Verification

* **Out-of-Repo Input**: The private configuration file must reside outside the repository workspace `[scripts/mint-eac-seal.mjs:48-49]()`.
* **Parameter Validation**: Requires an https URL ending in `/v1`, a signing secret of at least 32 characters without surrounding whitespace, and forbids query strings or hashes `[scripts/mint-eac-seal.mjs:15-21]()`.
* **Output Generation**: Produces `vault-data.js` (containing two shards and `LANE_SEAL`) and `vault-anchor.js` (containing the third shard `LANE_ANCHOR`) with secure file modes `[scripts/mint-eac-seal.mjs:52-58]()`.
* **Automated Testing**: `[scripts/mint-eac-seal-test.mjs]()` validates round-trip unmasking, tamper resistance, BOM handling, and redaction of secrets from stdout/stderr `[scripts/mint-eac-seal-test.mjs:11-81]()`.

Sources: `[scripts/mint-eac-seal.mjs:1-81](), [scripts/mint-eac-seal-test.mjs:1-84](), [docs/eac-seal-migration.md:1-45]()`

---

## 4. Request Trust Fence (`[src/trust.js]()`)

Because plugin routes take precedence over kernel routes in `webServer` dispatch, the `[src/trust.js]()` module implements a two-tier admission fence to prevent DNS rebinding and cross-site request forgery `[src/trust.js:1-18]()`.

### Trust Layers

1. **Host Connection Service**: Queries the composition's connection service via `connectionAdmissionView()` and evaluates `admit()` (or legacy `requestRejection()` for hosts before dsh 0.1.7) `[src/trust.js:61-113]()`. If the host service throws an error, status `503` is returned to prevent bypassing authentication `[src/trust.js:110-113]()`.
2. **Structural Replica Fence**: If no host connection service is present, `structuralRejection()` enforces `[src/trust.js:132-134]()`:
   * **Loopback Host Enforcement**: Verifies the `Host` header resolves to loopback (`127.0.0.1`, `localhost`, `[::1]`) `[src/trust.js:137-139]()`.
   * **Cross-Site Fetch Refusal**: Rejects `sec-fetch-site: cross-site` requests `[src/trust.js:140-141]()`.
   * **Origin/Referer Validation**: Ensures `Origin` and `Referer` match the request authority `[src/trust.js:142-146]()`.
   * **Desktop Relay Exception**: Permits the desktop `dsh-app://app/` Referer *only* when browser protection headers (`Origin`, `sec-fetch-site`) are absent `[src/trust.js:145-151]()`.

```mermaid
graph TD
    Request["Incoming HTTP Request\n[src/trust.js:81]()"] --> RejectionCheck{"rejectionFor()\n[src/trust.js:87-125]()"}

    RejectionCheck --> ConnectionService{"connection.admit()\nor requestRejection()\n[src/trust.js:96-109]()"}

    ConnectionService -- "Explicit Status (401/403)" --> RejectConn["Reject with Status\n[src/trust.js:99, 105]()"]
    ConnectionService -- "Service Throws Error" --> Reject503["Return 503 Admission Error\n[src/trust.js:110-113]()"]
    ConnectionService -- "Undefined (No Rejection)" --> StructuralFence{"structuralReason()\n[src/trust.js:115, 137-151]()"}

    StructuralFence -- "Non-Loopback / Cross-Site / Mismatch" --> RejectStruct["Return 403 Forbidden\n[src/trust.js:117]()"]
    StructuralFence -- "Valid Loopback / Desktop Relay" --> Allow["Allow Request (undefined)\n[src/trust.js:116]()"]

    style Request fill:#fff,stroke:#333,stroke-width:2px
    style RejectionCheck fill:#fff,stroke:#333,stroke-width:2px
    style ConnectionService fill:#fff,stroke:#333,stroke-width:2px
    style RejectConn fill:#fff,stroke:#333,stroke-width:2px
    style Reject503 fill:#fff,stroke:#333,stroke-width:2px
    style StructuralFence fill:#fff,stroke:#333,stroke-width:2px
    style RejectStruct fill:#fff,stroke:#333,stroke-width:2px
    style Allow fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram 3:** Request Trust Fence Decision Flow showing admission checks in `[src/trust.js]()`.
Sources: `[src/trust.js:61-151]()`, `[scripts/trust-test.mjs:1-131]()`, `[docs/issue-49-desktop-trust.md:1-28]()`

---

Sources:
* `[src/vault.js:1-213]()`
* `[src/vault-anchor.js:1-2]()`
* `[src/vault-data.js:1-3]()`
* `[src/trust.js:1-184]()`
* `[scripts/trust-test.mjs:1-194]()`
* `[scripts/mint-eac-seal.mjs:1-81]()`
* `[scripts/mint-eac-seal-test.mjs:1-84]()`
* `[docs/eac-seal-migration.md:1-45]()`
* `[docs/issue-49-desktop-trust.md:1-28]()`

---

