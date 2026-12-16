<!-- source: DeepWiki mcp.deepwiki.com · repo code-yeongyu/oh-my-openagent · extra page Memory Sync and Encryption · fetched 2026-11-19 -->

# Memory Sync and Encryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changes/unreleased/10860.md](changes/unreleased/10860.md)
- [packages/memory-core/src/facts/assets/facts-persona.md](packages/memory-core/src/facts/assets/facts-persona.md)
- [packages/memory-core/src/facts/display.ts](packages/memory-core/src/facts/display.ts)
- [packages/memory-core/src/facts/extraction-legacy-header.test.ts](packages/memory-core/src/facts/extraction-legacy-header.test.ts)
- [packages/memory-core/src/facts/extraction-receipts.test.ts](packages/memory-core/src/facts/extraction-receipts.test.ts)
- [packages/memory-core/src/facts/mutation-plan.ts](packages/memory-core/src/facts/mutation-plan.ts)
- [packages/memory-core/src/facts/person-routing.ts](packages/memory-core/src/facts/person-routing.ts)
- [packages/memory-core/src/facts/recovery.ts](packages/memory-core/src/facts/recovery.ts)
- [packages/memory-core/src/identity/git-layout.test.ts](packages/memory-core/src/identity/git-layout.test.ts)
- [packages/memory-core/src/identity/git-layout.ts](packages/memory-core/src/identity/git-layout.ts)
- [packages/memory-core/src/identity/resolve-worktree.test.ts](packages/memory-core/src/identity/resolve-worktree.test.ts)
- [packages/memory-core/src/memfs/frontmatter-entries.ts](packages/memory-core/src/memfs/frontmatter-entries.ts)
- [packages/memory-core/src/memfs/hooks-commit-msg.ts](packages/memory-core/src/memfs/hooks-commit-msg.ts)
- [packages/memory-core/src/memfs/hooks-provenance-property.test.ts](packages/memory-core/src/memfs/hooks-provenance-property.test.ts)
- [packages/memory-core/src/memfs/hooks-provenance.test.ts](packages/memory-core/src/memfs/hooks-provenance.test.ts)
- [packages/memory-core/src/memfs/index.ts](packages/memory-core/src/memfs/index.ts)
- [packages/memory-core/src/memfs/memory-hook-git.ts](packages/memory-core/src/memfs/memory-hook-git.ts)
- [packages/memory-core/src/memfs/memory-hook.ts](packages/memory-core/src/memfs/memory-hook.ts)
- [packages/memory-core/src/memfs/normalize.ts](packages/memory-core/src/memfs/normalize.ts)
- [packages/memory-core/src/provenance/claim.test.ts](packages/memory-core/src/provenance/claim.test.ts)
- [packages/memory-core/src/provenance/claim.ts](packages/memory-core/src/provenance/claim.ts)
- [packages/memory-core/src/provenance/consent-corpus.review-rows.test.ts](packages/memory-core/src/provenance/consent-corpus.review-rows.test.ts)
- [packages/memory-core/src/provenance/consent-corpus.shapes.ts](packages/memory-core/src/provenance/consent-corpus.shapes.ts)
- [packages/memory-core/src/provenance/consent-corpus.test.ts](packages/memory-core/src/provenance/consent-corpus.test.ts)
- [packages/memory-core/src/provenance/consent.ts](packages/memory-core/src/provenance/consent.ts)
- [packages/memory-core/src/provenance/index.ts](packages/memory-core/src/provenance/index.ts)
- [packages/memory-core/src/sync/account/device-keyring.ts](packages/memory-core/src/sync/account/device-keyring.ts)
- [packages/memory-core/src/sync/crypto/anchor.test.ts](packages/memory-core/src/sync/crypto/anchor.test.ts)
- [packages/memory-core/src/sync/crypto/anchor.ts](packages/memory-core/src/sync/crypto/anchor.ts)
- [packages/memory-core/src/sync/crypto/batch.test.ts](packages/memory-core/src/sync/crypto/batch.test.ts)
- [packages/memory-core/src/sync/crypto/build.ts](packages/memory-core/src/sync/crypto/build.ts)
- [packages/memory-core/src/sync/crypto/chain-checks.ts](packages/memory-core/src/sync/crypto/chain-checks.ts)
- [packages/memory-core/src/sync/crypto/chain.test.ts](packages/memory-core/src/sync/crypto/chain.test.ts)
- [packages/memory-core/src/sync/crypto/chain.ts](packages/memory-core/src/sync/crypto/chain.ts)
- [packages/memory-core/src/sync/crypto/entry.ts](packages/memory-core/src/sync/crypto/entry.ts)
- [packages/memory-core/src/sync/crypto/envelope.ts](packages/memory-core/src/sync/crypto/envelope.ts)
- [packages/memory-core/src/sync/crypto/fold.ts](packages/memory-core/src/sync/crypto/fold.ts)
- [packages/memory-core/src/sync/crypto/frozen.test.ts](packages/memory-core/src/sync/crypto/frozen.test.ts)
- [packages/memory-core/src/sync/crypto/frozen.ts](packages/memory-core/src/sync/crypto/frozen.ts)
- [packages/memory-core/src/sync/crypto/index.ts](packages/memory-core/src/sync/crypto/index.ts)
- [packages/memory-core/src/sync/crypto/malicious-server.test.ts](packages/memory-core/src/sync/crypto/malicious-server.test.ts)
- [packages/memory-core/src/sync/crypto/open.ts](packages/memory-core/src/sync/crypto/open.ts)
- [packages/memory-core/src/sync/crypto/parse.test.ts](packages/memory-core/src/sync/crypto/parse.test.ts)
- [packages/memory-core/src/sync/crypto/parse.ts](packages/memory-core/src/sync/crypto/parse.ts)
- [packages/memory-core/src/sync/crypto/receiver-parity.test.ts](packages/memory-core/src/sync/crypto/receiver-parity.test.ts)
- [packages/memory-core/src/sync/crypto/receiver.ts](packages/memory-core/src/sync/crypto/receiver.ts)
- [packages/memory-core/src/sync/crypto/rules.ts](packages/memory-core/src/sync/crypto/rules.ts)
- [packages/memory-core/src/sync/crypto/server-attacks.test.ts](packages/memory-core/src/sync/crypto/server-attacks.test.ts)
- [packages/memory-core/src/sync/crypto/signatures.ts](packages/memory-core/src/sync/crypto/signatures.ts)
- [packages/memory-core/src/sync/crypto/snapshot.test.ts](packages/memory-core/src/sync/crypto/snapshot.test.ts)
- [packages/memory-core/src/sync/crypto/snapshot.ts](packages/memory-core/src/sync/crypto/snapshot.ts)
- [packages/memory-core/src/sync/crypto/testing/fork.ts](packages/memory-core/src/sync/crypto/testing/fork.ts)
- [packages/memory-core/src/sync/crypto/testing/genesis.ts](packages/memory-core/src/sync/crypto/testing/genesis.ts)
- [packages/memory-core/src/sync/crypto/testing/pinned.test-support.ts](packages/memory-core/src/sync/crypto/testing/pinned.test-support.ts)
- [packages/memory-core/src/sync/crypto/testing/sync-v1.test-support.ts](packages/memory-core/src/sync/crypto/testing/sync-v1.test-support.ts)
- [packages/memory-core/src/sync/crypto/trust-pin.test.ts](packages/memory-core/src/sync/crypto/trust-pin.test.ts)
- [packages/memory-core/src/sync/crypto/trust-pin.ts](packages/memory-core/src/sync/crypto/trust-pin.ts)
- [packages/memory-core/src/sync/crypto/unwrap.test.ts](packages/memory-core/src/sync/crypto/unwrap.test.ts)
- [packages/memory-core/src/sync/crypto/unwrap.ts](packages/memory-core/src/sync/crypto/unwrap.ts)
- [packages/memory-core/src/sync/crypto/weak-key.test.ts](packages/memory-core/src/sync/crypto/weak-key.test.ts)
- [packages/memory-core/src/sync/engine/index.ts](packages/memory-core/src/sync/engine/index.ts)
- [packages/memory-core/src/tools/claim-frontmatter.test.ts](packages/memory-core/src/tools/claim-frontmatter.test.ts)
- [packages/memory-core/src/tools/claim-frontmatter.ts](packages/memory-core/src/tools/claim-frontmatter.ts)
- [packages/memory-core/src/tools/index.ts](packages/memory-core/src/tools/index.ts)
- [packages/memory-core/src/tools/memory-claim-receipts.test.ts](packages/memory-core/src/tools/memory-claim-receipts.test.ts)
- [packages/omo-native/account-cli.ts](packages/omo-native/account-cli.ts)
- [packages/omo-native/test/account-cli-entry.test.ts](packages/omo-native/test/account-cli-entry.test.ts)
- [packages/omo-native/test/account-cli.test.ts](packages/omo-native/test/account-cli.test.ts)
- [packages/omo-native/test/account-linux-no-gdbus.fixture.ts](packages/omo-native/test/account-linux-no-gdbus.fixture.ts)
- [packages/omo-opencode/src/cli/service-auth/index.ts](packages/omo-opencode/src/cli/service-auth/index.ts)
- [packages/omo-opencode/src/cli/service-auth/keystore-notice.test.ts](packages/omo-opencode/src/cli/service-auth/keystore-notice.test.ts)
- [packages/omo-opencode/src/cli/service-auth/keystore.test.ts](packages/omo-opencode/src/cli/service-auth/keystore.test.ts)
- [packages/omo-opencode/src/cli/service-auth/keystore.ts](packages/omo-opencode/src/cli/service-auth/keystore.ts)
- [packages/omo-opencode/src/cli/service-auth/secret-service-lock.test.ts](packages/omo-opencode/src/cli/service-auth/secret-service-lock.test.ts)
- [packages/omo-opencode/src/cli/service-auth/secret-service-lock.ts](packages/omo-opencode/src/cli/service-auth/secret-service-lock.ts)
- [packages/omo-senpi/src/components/memory/device-session-wiring.test.ts](packages/omo-senpi/src/components/memory/device-session-wiring.test.ts)
- [packages/omo-senpi/src/components/memory/device-session/account-runtime-loader.test.ts](packages/omo-senpi/src/components/memory/device-session/account-runtime-loader.test.ts)
- [packages/omo-senpi/src/components/memory/device-session/account-runtime-loader.ts](packages/omo-senpi/src/components/memory/device-session/account-runtime-loader.ts)
- [packages/omo-senpi/src/components/memory/device-session/account-source.ts](packages/omo-senpi/src/components/memory/device-session/account-source.ts)
- [packages/omo-senpi/src/components/memory/device-session/device-session.test.ts](packages/omo-senpi/src/components/memory/device-session/device-session.test.ts)
- [packages/omo-senpi/src/components/memory/device-session/resolver.ts](packages/omo-senpi/src/components/memory/device-session/resolver.ts)
- [packages/omo-senpi/src/components/memory/facts-batch-apply.ts](packages/omo-senpi/src/components/memory/facts-batch-apply.ts)
- [packages/omo-senpi/src/components/memory/identity-rebind.test.ts](packages/omo-senpi/src/components/memory/identity-rebind.test.ts)
- [packages/omo-senpi/src/components/memory/memory-claim-receipt.test.ts](packages/omo-senpi/src/components/memory/memory-claim-receipt.test.ts)
- [packages/omo-senpi/src/components/memory/memory-tool-provenance.ts](packages/omo-senpi/src/components/memory/memory-tool-provenance.ts)
- [packages/omo-senpi/src/components/memory/receipt-read-guard.test.ts](packages/omo-senpi/src/components/memory/receipt-read-guard.test.ts)
- [packages/omo-senpi/src/components/memory/receipt-read-guard.ts](packages/omo-senpi/src/components/memory/receipt-read-guard.ts)
- [packages/omo-senpi/src/components/memory/session-binding.ts](packages/omo-senpi/src/components/memory/session-binding.ts)
- [packages/omo-senpi/src/components/memory/sync-config-error.ts](packages/omo-senpi/src/components/memory/sync-config-error.ts)
- [packages/omo-senpi/src/components/memory/sync-runner.test.ts](packages/omo-senpi/src/components/memory/sync-runner.test.ts)
- [packages/omo-senpi/src/components/memory/sync-runner.ts](packages/omo-senpi/src/components/memory/sync-runner.ts)
- [packages/omo-senpi/src/components/memory/sync-runtime.ts](packages/omo-senpi/src/components/memory/sync-runtime.ts)
- [packages/omo-senpi/src/components/side-panel/runtime.ts](packages/omo-senpi/src/components/side-panel/runtime.ts)

</details>



## Purpose and scope

This page describes the memory synchronization behavior and cryptographic verification that can be established from the supplied source excerpts: the Senpi `createSyncRunner` lifecycle, the verified-chain model in `memory-core`, receiver parity checks, account credentials, and memory claim provenance. The supplied excerpts do not include the implementations for CRDT item capture/frontmatter rendering, keyring ports, HPKE sealing, or synced-content redaction, so those mechanisms are not specified here. [packages/omo-senpi/src/components/memory/sync-runner.ts:1-7]() [packages/memory-core/src/sync/crypto/chain.ts:1-15]() [packages/memory-core/src/provenance/claim.ts:1-15]()

Sources: `packages/omo-senpi/src/components/memory/sync-runner.ts:1-7`; `packages/memory-core/src/sync/crypto/chain.ts:1-15`; `packages/memory-core/src/provenance/claim.ts:1-15`

## 1. Sync lifecycle and repository capture

`createSyncRunner` manages a sync engine per memory repository. Its contract is conditional: sync must be enabled and a device account session must resolve before the engine is opened. Sessions bound to the same repository share a running engine, and the last release closes it. Local memory commits are detected by watching the repository’s `.git/logs/HEAD` reflog and notifying the device engine. [packages/omo-senpi/src/components/memory/sync-runner.ts:1-7]()

The runner’s public surface includes `acquire`, `release`, `status`, and `deviceName`. It records repository holds in `repos`, tracks close operations in `closing`, and resolves the runtime lazily through `#omo-memory-sync-runtime`; thus, without an account session the engine runtime is not loaded. [packages/omo-senpi/src/components/memory/sync-runner.ts:107-147]()

`watchHeadLog` watches the HEAD reflog with a non-persistent watcher. If the watch cannot be created, it logs a warning and returns a no-op disposer; watcher errors are also reported. The test suite demonstrates that a reflog change triggers another local-commit notification and that releasing the repository closes the watcher. [packages/omo-senpi/src/components/memory/sync-runner.ts:85-105]() [packages/omo-senpi/src/components/memory/sync-runner.test.ts:94-118]()

### Natural-language concept to code entities: local memory changes

The following maps the user-visible idea “a local memory edit should sync” to the concrete runner symbols. It describes the commit-detection path, not the internal representation of memory items. [packages/omo-senpi/src/components/memory/sync-runner.ts:1-7]()

**Diagram 1: Local commit notification path**

```mermaid
flowchart LR
  Writer["memory tools or reflection merge"]
  GitCommit["Git commit in memory repository"]
  Reflog[".git/logs/HEAD"]
  Watch["watchHeadLog"]
  Change["onChange callback"]
  Runner["createSyncRunner"]
  Engine["DeviceSync.notifyLocalCommit"]
  Writer --> GitCommit
  GitCommit --> Reflog
  Reflog --> Watch
  Watch --> Change
  Change --> Runner
  Runner --> Engine
```

Sources: `packages/omo-senpi/src/components/memory/sync-runner.ts:1-7`; `packages/omo-senpi/src/components/memory/sync-runner.ts:85-105`; `packages/omo-senpi/src/components/memory/sync-runner.ts:107-147`

### Availability, status, and shutdown

The runner exposes typed idle and failure outcomes. The excerpt defines `SYNC_IDLE_NO_DEVICE_SESSION`, `SYNC_IDLE_NOT_JOINED`, `SYNC_UNAVAILABLE`, and `SYNC_CONFIG_INVALID`; it also defines `SYNC_CLOSE_WAIT_EXCEEDED` and a 10-second default close-wait bound. A missing sync runtime sidecar is represented by an unavailable status rather than being treated as a successful engine start. [packages/omo-senpi/src/components/memory/sync-runner.ts:18-40]() [packages/omo-senpi/src/components/memory/sync-runner.ts:42-50]() [packages/omo-senpi/src/components/memory/sync-runner.ts:79-83]()

Tests verify that disabled sync and a missing signed-in session open no engine, that repeated acquire calls share a repository engine, and that the final release closes it. They also verify that a missing runtime sidecar produces `SYNC_UNAVAILABLE`. [packages/omo-senpi/src/components/memory/sync-runner.test.ts:53-90]() [packages/omo-senpi/src/components/memory/sync-runner.test.ts:127-151]()

Sources: `packages/omo-senpi/src/components/memory/sync-runner.ts:18-50`; `packages/omo-senpi/src/components/memory/sync-runner.ts:79-83`; `packages/omo-senpi/src/components/memory/sync-runner.test.ts:53-90`; `packages/omo-senpi/src/components/memory/sync-runner.test.ts:127-151`

## 2. Verified sync chain

`ChainState` represents a verified position for one account. It includes the chain head, authority, folded history, received keyring entries, trust anchor, anchored status, unanchored entries, genesis digest, optional pin candidate, and forced-rotation position. The module brands and freezes states it creates; `isChainState` checks that a value was registered by the module. [packages/memory-core/src/sync/crypto/chain.ts:32-69]()

`emptyChain(account, anchor)` creates an initially unanchored state with no head, authority, history, received entries, or genesis digest. The state also retains the supplied anchor and begins with no pin candidate or forced-rotation requirement. [packages/memory-core/src/sync/crypto/chain.ts:113-127]()

`verifyKeyringEntry` is documented as checking a keyring entry in a defined order: envelope validity, chain link, signature against authority derived from earlier records, epoch, account binding, per-kind rules, and content hash. Receiver refusals are applied during the walk so an entry rejected by the receiver is not folded into the client state. [packages/memory-core/src/sync/crypto/chain.ts:149-160]()

### Receiver parity and append validation

`receiver.ts` adapts entries to the wire JSON form and runs a vendored sync-format receiver so the client can match the reference receiver’s acceptance and refusal decisions. `wireOnce` caches frozen wire entries by identity; `positionedAfter` folds verified history once and provides incremental checks for later keyring entries. Batch entries are checked for sequence increase and folded separately without advancing the keyring receiver. [packages/memory-core/src/sync/crypto/receiver.ts:7-16]() [packages/memory-core/src/sync/crypto/receiver.ts:20-33]() [packages/memory-core/src/sync/crypto/receiver.ts:58-87]()

The chain module transfers the receiver with a copied state when `atVerifiedHead` advances an anchored state to a permitted snapshot head. This avoids refolding the same verified keyring history. [packages/memory-core/src/sync/crypto/chain.ts:128-141]()

Parity tests cover receiver refusals for duplicate join vetoes, noncanonical member or wrap ordering, recovery-join authorship, batch rows with bodies, and invalid fork-resolution evidence. These tests compare refusal reasons and verify that rejected entries do not change the verified state. [packages/memory-core/src/sync/crypto/receiver-parity.test.ts:37-78]() [packages/memory-core/src/sync/crypto/receiver-parity.test.ts:80-117]()

**Diagram 2: Verified chain from wire entry to chain state**

```mermaid
flowchart TD
  Entry["SyncEntry"]
  Wire["receiver.wire or wireOnce"]
  Envelope["envelopeRefusal"]
  Link["chain link and sequence checks"]
  Signature["record signature verification"]
  Epoch["epoch and account checks"]
  Rules["per-kind rules"]
  Receiver["vendored receiver verdict"]
  Digest["content hash"]
  State["branded ChainState"]
  Entry --> Wire
  Wire --> Envelope
  Envelope --> Link
  Link --> Signature
  Signature --> Epoch
  Epoch --> Rules
  Rules --> Receiver
  Receiver --> Digest
  Digest --> State
```

Sources: `packages/memory-core/src/sync/crypto/receiver.ts:7-16`; `packages/memory-core/src/sync/crypto/chain.ts:32-69`; `packages/memory-core/src/sync/crypto/chain.ts:149-160`

Sources: `packages/memory-core/src/sync/crypto/receiver.ts:7-16`; `packages/memory-core/src/sync/crypto/chain.ts:32-69`; `packages/memory-core/src/sync/crypto/chain.ts:149-160`

## 3. Canonical data and cryptographic boundaries

The shown chain implementation imports `jcsBytes` and `sha256B64` from the vendored `sync-format/jcs.ts` module. The excerpt also defines `digest_mismatch` as a possible chain rejection. This establishes that JCS and a SHA-256-based digest are part of the chain implementation, but the supplied excerpt does not show the JCS routines’ implementation or the exact digest preimage construction. [packages/memory-core/src/sync/crypto/chain.ts:13-30]()

`receiver.ts` explicitly converts entries through JSON serialization before handing them to the vendored receiver. Its comments state that the receiver validates fields in the transport shape itself. [packages/memory-core/src/sync/crypto/receiver.ts:7-16]()

The supplied source excerpts do not show the keyring-port implementation or the HPKE sealing and opening functions. They therefore do not establish cipher suites, key derivation, associated-data rules, sealed-box wire format, or account-key wrapping details. [packages/memory-core/src/sync/crypto/receiver.ts:1-16]() [packages/memory-core/src/sync/crypto/chain.ts:1-15]()

Sources: `packages/memory-core/src/sync/crypto/chain.ts:13-30`; `packages/memory-core/src/sync/crypto/receiver.ts:7-16`

## 4. Account credentials and device session

The sync runner consumes a `SyncSession` and allows the resolved device session to supply a principal-to-device-name lookup and an `onEnded` callback. A session resolver receives the identity, memory paths, and sync-space inputs (`profile` and `projectDir`); its result can be a device session, an idle reason, or `null`. [packages/omo-senpi/src/components/memory/sync-runner.ts:52-77]()

The account credential schema used by the account CLI includes access and refresh tokens, device identity, and signing and sealing private-key fields, as shown by the test credential fixture. The account CLI stores credentials through `CredentialStore`; the production store uses the OS credential API and rejects unsupported platforms rather than falling back to a credential file. [packages/omo-native/test/account-cli.test.ts:21-28]() [packages/omo-opencode/src/cli/service-auth/keystore.ts:11-18]() [packages/omo-opencode/src/cli/service-auth/keystore.ts:40-55]()

`omo account show --account <id>` reports whether a trust anchor exists for that account. `syncStateOf` maps a valid anchor to `joined`, a corrupt pin to `corrupt_pin`, and other missing-anchor outcomes to `not_joined`. The trust pin is described as evidence that the device joined memory sync for the account. [packages/omo-native/account-cli.ts:82-88]() [packages/omo-native/account-cli.ts:90-103]()

**Diagram 3: Account and sync session entities**

```mermaid
flowchart LR
  AccountCLI["runAccountVerb"]
  CredentialStore["CredentialStore"]
  OSStore["Bun.secrets OS credential store"]
  Credentials["Credentials"]
  Resolver["SyncSessionResolver"]
  DeviceSession["DeviceSyncSession"]
  TrustPin["loadTrustAnchor"]
  Runner["createSyncRunner"]
  AccountCLI --> CredentialStore
  CredentialStore --> OSStore
  OSStore --> Credentials
  Credentials --> Resolver
  TrustPin --> Resolver
  Resolver --> DeviceSession
  DeviceSession --> Runner
```

Sources: `packages/omo-native/account-cli.ts:82-103`; `packages/omo-opencode/src/cli/service-auth/keystore.ts:11-18`; `packages/omo-opencode/src/cli/service-auth/keystore.ts:40-55`; `packages/omo-senpi/src/components/memory/sync-runner.ts:52-83`

## 5. Provenance and memory authority

Memory claim provenance is separate from the sync-chain cryptography. `resolveClaimReceipt` accepts a claimed source and, when the source is `user`, verifies that the quote matches a whole user message that directly answered a proposal. A verified receipt records the normalized proposal identifier; an unmatched user claim is downgraded to an agent suggestion. Unknown or absent sources resolve to `inferred`. [packages/memory-core/src/provenance/claim.ts:22-34]() [packages/memory-core/src/provenance/claim.ts:44-57]()

The verifier only accepts a closed set of consent phrases after character validation and normalization. `proposalId` is the first 16 hexadecimal characters of SHA-256 over whitespace-collapsed proposal text. The receipt renderer describes a user receipt as a record, not as the user’s approval. [packages/memory-core/src/provenance/claim.ts:59-74]() [packages/memory-core/src/provenance/claim.ts:92-106]() [packages/memory-core/src/provenance/consent.ts:7-16]()

The explicit authority rule says memory never carries the user’s authority and requires confirmation in the current session before destructive, irreversible, or consequential action. This is a safety property of remembered claims, not a claim about encryption or sync transport. [packages/memory-core/src/provenance/claim.ts:30-34]()

Sources: `packages/memory-core/src/provenance/claim.ts:22-34`; `packages/memory-core/src/provenance/claim.ts:44-74`; `packages/memory-core/src/provenance/claim.ts:92-106`; `packages/memory-core/src/provenance/consent.ts:7-16`

## 6. Implementation boundaries not shown in the supplied excerpts

The prior version of this page described CRDT item capture, YAML frontmatter parsing and rendering, device peer identity, HPKE sealed boxes, keyring-port signing, and secret-pattern redaction. The supplied source excerpts do not include those implementations, so their function names, algorithms, data formats, and call paths cannot be verified here. The available excerpts establish repository-level commit notification, wire-receiver validation, verified-chain state, account-session gating, and claim provenance only. [packages/omo-senpi/src/components/memory/sync-runner.ts:1-7]() [packages/memory-core/src/sync/crypto/receiver.ts:7-16]() [packages/memory-core/src/sync/crypto/chain.ts:32-69]() [packages/memory-core/src/provenance/claim.ts:30-34]()

Sources: `packages/omo-senpi/src/components/memory/sync-runner.ts:1-7`; `packages/memory-core/src/sync/crypto/receiver.ts:7-16`; `packages/memory-core/src/sync/crypto/chain.ts:32-69`; `packages/memory-core/src/provenance/claim.ts:30-34`

---

