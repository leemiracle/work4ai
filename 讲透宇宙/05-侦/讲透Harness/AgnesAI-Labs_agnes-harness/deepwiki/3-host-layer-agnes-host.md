<!-- source: DeepWiki mcp.deepwiki.com · repo AgnesAI-Labs/agnes-harness · page 3 Host Layer (@agnes/host) · fetched 2026-11-13 -->

# Host Layer (@agnes/host)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/base/test/computer-use-locked-package.test.ts](packages/base/test/computer-use-locked-package.test.ts)
- [packages/core/src/child/factory.ts](packages/core/src/child/factory.ts)
- [packages/core/src/kernel.ts](packages/core/src/kernel.ts)
- [packages/core/src/log/session-log.ts](packages/core/src/log/session-log.ts)
- [packages/core/src/step/session.ts](packages/core/src/step/session.ts)
- [packages/core/test/fork.test.ts](packages/core/test/fork.test.ts)
- [packages/core/test/kernel.test.ts](packages/core/test/kernel.test.ts)
- [packages/daemon/test/owner-lock.test.ts](packages/daemon/test/owner-lock.test.ts)
- [packages/daemon/test/runtime-target-probe.test.ts](packages/daemon/test/runtime-target-probe.test.ts)
- [packages/host/src/session.ts](packages/host/src/session.ts)
- [packages/host/test/host.test.ts](packages/host/test/host.test.ts)
- [packages/host/test/session.test.ts](packages/host/test/session.test.ts)

</details>



## Purpose and Scope
The `@agnes/host` package provides the foundational hosting and orchestration tier for Agnes Harness (AGH). It bridges the outer daemon/CLI boundary with the inner event-sourced engine (`@agnes/core`). The host layer manages workspace binding, adapter bundling, secure storage, configuration, credentials, and host-side computer-use runtimes. 

As a parent page, this document outlines the high-level responsibilities of the host layer. For deep technical details, refer to the individual child sections:
- Configuration and Credential Store: see [Configuration and Credential Store](#3.1)
- Filesystem and Sandboxing: see [Filesystem, Sandbox and Security Enforcement](#3.2)
- Storage and Artifacts: see [Storage and Artifacts](#3.3)
- Computer Use Runtimes: see [Computer Use](#3.4)

Sources: [packages/host/src/session.ts:1-25]()

---

## 3.1 Configuration and Credential Store
The configuration and credential store subsystem manages user settings, preset allowlists, profiles, and sensitive API keys or credentials. It enforces file permission rules (ensuring private access on disk) and provides configuration locking to prevent race conditions during concurrent daemon operations. 

Workspace keys and session profiles are deterministically derived using hashing functions like `sessionKey()` in `packages/host/src/session.ts:56-59`, which computes SHA-256 digests of the current working directory combined with profile and actor attributes.

For detailed information on `ConfigurationService`, `StoredConfiguration v2`, permission enforcement, and config locking, see [Configuration and Credential Store](#3.1).

Sources: [packages/host/src/session.ts:56-59](), [packages/host/test/host.test.ts:26-38]()

---

## 3.2 Filesystem, Sandbox and Security Enforcement
Security and sandboxing within the host layer rely on fenced filesystem operations (`FencedFs`), path restriction enforcement, and platform-specific isolation layers (Sandbox L0/L1). On Windows systems, this includes specific handling of DACLs and PowerShell command execution constraints. 

Preset verification checks hard requirements—such as whether a given preset demands sandbox level L1 or specific language code runtimes—via functions like `checkPresetHardRequirements()` [packages/host/src/session.ts:79-85] before initializing sessions.

For detailed coverage of `fs-io` adapters, path fencing, sandbox levels, and platform specifics, see [Filesystem, Sandbox and Security Enforcement](#3.2).

Sources: [packages/host/src/session.ts:79-118](), [packages/daemon/test/runtime-target-probe.test.ts:44-87]()

---

## 3.3 Storage and Artifacts
Persistence in the host and core tiers utilizes SQLite-backed storage adapters ensuring durability, crash recovery, and transactional append-only ledger semantics. The log facade (`SessionLogImpl.open`) validates ledger integrity chains prior to exposing replayed state [packages/core/src/log/session-log.ts:162-188]. 

Furthermore, delegated child sessions are managed via the child-control store (`KernelChildren.createWithKind`), which enforces generation depth limits, budget microcredits, and task input hashing [packages/core/src/child/factory.ts:43-128].

For detailed explanations of SQLite storage adapters, durability guarantees, the child-control store, private artifact stores, garbage collection, and replay fixtures, see [Storage and Artifacts](#3.3).

Sources: [packages/core/src/log/session-log.ts:162-188](), [packages/core/src/child/factory.ts:43-128](), [packages/core/test/fork.test.ts:62-86]()

---

## 3.4 Computer Use
The computer-use subsystem implements host-side driver runtimes, locked packages management, remote transport wiring, and workbench UI pane integration. Locked packages are verified against manifests, cryptographically signed, and atomically activated via secure store routines (e.g., `activateLockedPackage`) [packages/base/test/computer-use-locked-package.test.ts:155-176].

For detailed information on the host computer-use driver runtime, locked package verification, remote wiring, and UI panes, see [Computer Use](#3.4).

Sources: [packages/base/test/computer-use-locked-package.test.ts:155-176]()

---

## Architecture Diagrams

### Diagram 1: Host Session Assembly and Kernel Binding Flow
This diagram bridges the natural language concepts of host session creation to concrete code entities such as `HostSession`, `sessionKey()`, `checkPresetHardRequirements()`, `Kernel`, and `SessionLogImpl`.

```mermaid
graph TD
    Client["Client / CLI Request"] -->|"createSession(cwd, preset)"| HostSession["HostSession Implementation"]
    HostSession -->|"sessionKey(profile, actor, cwd)"| SessionHash["Workspace Scope Hash"]
    HostSession -->|"checkPresetHardRequirements()"| PresetCheck["Preset & Sandbox Validation"]
    PresetCheck -->|"Assembled Bundle"| KernelCreate["Kernel.create()"]
    KernelCreate -->|"SessionLogImpl.open()"| LedgerStorage["SQLite Storage Adapter"]
    LedgerStorage -->|"verifyLedger()"| ActiveSession["Active Session Instance"]

    subgraph "Code Entity Space"
      HostSession
      SessionHash
      PresetCheck
      KernelCreate
      LedgerStorage
      ActiveSession
    end
```
Sources: [packages/host/src/session.ts:56-118](), [packages/core/src/log/session-log.ts:162-188](), [packages/core/src/kernel.ts:79-132]()

### Diagram 2: Locked Package Activation and Verification Flow
This diagram maps natural language artifact provisioning to code objects like `activateLockedPackage()`, `LockedPackageManifest`, `MemoryReceiptPort`, and runtime target probing.

```mermaid
graph TD
    Source["Package Source Directory"] -->|"parseLockedPackageManifest()"| Manifest["LockedPackageManifest"]
    Manifest -->|"verifySignature()"| SignatureCheck["Cryptographic Verification"]
    SignatureCheck -->|"MemoryReceiptPort.prepare()"| ReceiptPrepare["Prepare Operation Receipt"]
    ReceiptPrepare -->|"activateLockedPackage()"| AtomicCommit["Atomic Store Selection & LKG"]
    AtomicCommit -->|"encodeRuntimeTargetArtifact()"| ProbeLauncher["Runtime Target Probe Worker"]

    subgraph "Code Entity Space"
      Manifest
      SignatureCheck
      ReceiptPrepare
      AtomicCommit
      ProbeLauncher
    end
```
Sources: [packages/base/test/computer-use-locked-package.test.ts:155-176](), [packages/daemon/test/runtime-target-probe.test.ts:16-39]()

---

