<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/craft-ai-integrations · page 7 Persistence, Secrets and Consent (craft-ai-native) · fetched 2026-11-16 -->

# Persistence, Secrets and Consent (craft-ai-native)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-client/src/tools.rs](crates/ai-client/src/tools.rs)
- [crates/ai-client/tests/picks.rs](crates/ai-client/tests/picks.rs)
- [crates/ai-client/tests/recommended.rs](crates/ai-client/tests/recommended.rs)
- [crates/ai-core/src/lib.rs](crates/ai-core/src/lib.rs)
- [crates/ai-native/src/catalog_file.rs](crates/ai-native/src/catalog_file.rs)
- [crates/ai-native/src/lib.rs](crates/ai-native/src/lib.rs)
- [crates/ai-native/src/paths.rs](crates/ai-native/src/paths.rs)
- [crates/ai-native/src/shared.rs](crates/ai-native/src/shared.rs)

</details>



This page provides a high-level overview of `craft-ai-native`, the desktop-only persistence, secret management, and consent tracking crate within the `craft-ai-integrations` workspace [crates/ai-native/src/lib.rs:1-4](). Because this crate performs direct file system and operating system API calls, it is strictly isolated from Wasm targets [crates/ai-native/src/lib.rs:1-3] and relies on `craft-ai-core` for pure data models. 

For full technical specifications, file schemas, and concurrency implementation details, refer to the child pages:
- [Shared Store and Atomic File Writes](#7.1)
- [Secret Stores and Consent Ledger](#7.2)

```mermaid
graph TD
    subcode["Code Entity Space"]
        PR["paths::ai_dir()"] --> ST["shared::SharedStore"]
        PR --> CF["catalog_file::CatalogFile"]
        ST --> SF["store.rs (StoreFile)"]
        CF --> CT["picks::Catalog"]
    end
    
    subnl["Natural Language Space"] --> subcode
```
**Figure 1:** *Bridge from conceptual file layout to code structures in `craft-ai-native`.*

Sources: `crates/ai-native/src/paths.rs:31-36`, `crates/ai-native/src/shared.rs:74-78`, `crates/ai-native/src/catalog_file.rs:27-31`

---

## 7.1 Shared Store and Atomic File Writes

The `craft-ai-native` crate manages filesystem path resolution via `paths.rs` [crates/ai-native/src/paths.rs:1-14] and coordinates multi-process access to the launcher's connection database using `SharedStore` [crates/ai-native/src/shared.rs:1-15]. Paths adapt to operating system standards (`%LOCALAPPDATA%` on Windows, `Application Support` on macOS, and `$XDG_CONFIG_HOME` on Linux) with support for the `CRAFT_AI_DIR` environment override [crates/ai-native/src/paths.rs:4-13].

Writes to the shared store and related log files are serialized using file locks and atomic file replacement strategies (writing to a temporary file before renaming) to ensure that partial writes, crashes, or concurrent updates from multiple apps never corrupt state [crates/ai-native/src/lib.rs:15-22, crates/ai-native/src/shared.rs:6-9]. 

For comprehensive coverage of path resolution rules, locked updates, rotation policies for `HistoryFile`, and concurrency tests, see [Shared Store and Atomic File Writes](#7.1).

Sources: `crates/ai-native/src/paths.rs:1-75`, `crates/ai-native/src/shared.rs:1-146`, `crates/ai-native/src/lib.rs:15-23`

---

## 7.2 Secret Stores and Consent Ledger

Secrets (such as API keys) and privacy consents are handled via pluggable backends and local ledgers. The `secrets` module provides the `SecretStore` trait alongside implementations for OS keychains, passphrase-encrypted files, environment variables, in-memory test stores, and layered chains [crates/ai-native/src/lib.rs:9]. A strict invariant prevents secret values from leaking into logs, error messages, or cleartext files [crates/ai-native/src/lib.rs:15-18].

```mermaid
graph TD
    subcode["Code Entity Space"]
        SS["secrets::SecretStore"] --> OS["secrets::KeychainStore"]
        SS --> FS["secrets::EncryptedFileStore"]
        SS --> MS["secrets::MemoryStore"]
        SS --> LS["secrets::LayeredStore"]
        CL["ConsentFile"] --> CORE["consent::ConsentLedger"]
    end

    subnl["Secret & Consent Architecture"] --> subcode
```
**Figure 2:** *Mapping secret store implementations and consent ledgers to code entities.*

Sources: `crates/ai-native/src/lib.rs:9-12`, `crates/ai-native/src/secrets.rs:1-1` (impls in module), `crates/ai-native/src/consent_file.rs:1-10`

The consent ledger (`ConsentFile`) tracks user permissions and disclosures per application [crates/ai-native/src/lib.rs:11]. Damage to the consent file forces the application to re-prompt the user rather than failing catastrophically [crates/ai-native/src/lib.rs:11].

For detailed implementation patterns of `SecretStore` backends and the exact consent ledger file format, see [Secret Stores and Consent Ledger](#7.2).

Sources: `crates/ai-native/src/lib.rs:9-12`, `crates/ai-native/src/consent_file.rs:1-15`

---

