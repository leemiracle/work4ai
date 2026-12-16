<!-- source: DeepWiki mcp.deepwiki.com · repo astral-sh/uv · page 10 Authentication and Security · fetched 2026-11-19 -->

# Authentication and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-auth/Cargo.toml](crates/uv-auth/Cargo.toml)
- [crates/uv-auth/src/cache.rs](crates/uv-auth/src/cache.rs)
- [crates/uv-auth/src/credentials.rs](crates/uv-auth/src/credentials.rs)
- [crates/uv-auth/src/index.rs](crates/uv-auth/src/index.rs)
- [crates/uv-auth/src/keyring.rs](crates/uv-auth/src/keyring.rs)
- [crates/uv-auth/src/middleware.rs](crates/uv-auth/src/middleware.rs)
- [crates/uv-auth/src/providers.rs](crates/uv-auth/src/providers.rs)
- [crates/uv-auth/src/realm.rs](crates/uv-auth/src/realm.rs)

</details>



This page provides an overview of how `uv` manages authentication and security for package registries, cloud services, and distribution. `uv` incorporates multiple authentication mechanisms ranging from standard HTTP Basic authentication to advanced cloud-provider signing and OIDC-based trusted publishing flows.

As a parent page, this section focuses on credential resolution, storage backends, security features, and the `uv auth` CLI utilities at a high level. Detailed coverage on HTTP authentication middleware, credential stores, keyring integration, TLS, and publishing flows appear in the dedicated child pages:
- [HTTP Authentication and Credential Management](#10.1)
- [Package Publishing](#10.2)

---

## System Overview

Authentication in `uv` is handled primarily by the `uv-auth` crate, which provides an HTTP middleware layer (`AuthMiddleware`) and unified credential management with caching (`CredentialsCache`) and extensible backend providers [crates/uv-auth/src/middleware.rs:175-195](), [crates/uv-auth/src/cache.rs:35-42](). This system is designed to fetch and apply credentials from various sources in a secure, hierarchical manner.

The credential resolution flow includes:

1. In-memory cache (`CredentialsCache`) for shared `Authentication` objects scoped by URL realms and usernames.
2. Credentials embedded directly in URLs.
3. `.netrc` file support for legacy credential storage.
4. System or subprocess keyring integration through `KeyringProvider`.
5. Plaintext TOML credential files via `TextCredentialStore`.
6. Cloud-provider signing via `S3EndpointProvider`, `GcsEndpointProvider`, and `AzureEndpointProvider`.
7. Special platform token injection like Hugging Face tokens (`HuggingFaceProvider`).

This layered approach allows transparent, flexible, and optimized authentication across multiple backend services, including package registries and object storages.

### Credential Resolution Logic

This diagram shows the high-level natural language workflow alongside the key code entities involved in resolving credentials when `uv` makes network requests.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User / Environment"]
        Index["Package Index (PyPI/Private)"]
        Cloud["Cloud Provider (S3/GCS/Azure)"]
    end

    subgraph "CodeEntitySpace"
        AM["AuthMiddleware"]
        CC["CredentialsCache"]
        KP["KeyringProvider"]
        TS["TextCredentialStore"]
        EP_S3["S3EndpointProvider"]
        EP_GCS["GcsEndpointProvider"]
        EP_AZ["AzureEndpointProvider"]
        HF_P["HuggingFaceProvider"]
    end

    User -->|"uv install / publish"| AM
    AM -->|"1. Check Memory Cache"| CC
    AM -->|"2. Check URL Credentials"| AM
    AM -->|"3. Check .netrc"| AM
    AM -->|"4. Check Keyring"| KP
    AM -->|"5. Check Config File"| TS
    AM -->|"6. Check Cloud Signing"| EP_S3
    AM -->|"6. Check Cloud Signing"| EP_GCS
    AM -->|"6. Check Cloud Signing"| EP_AZ
    AM -->|"7. Check HF Provider"| HF_P
    AM -->|"8. Request with Headers/Signature"| Index
    AM --> Cloud
```

Sources: [crates/uv-auth/src/middleware.rs:175-195](), [crates/uv-auth/src/credentials.rs:207-227](), [crates/uv-auth/src/keyring.rs:17-73](), [crates/uv-auth/src/middleware.rs:15-27](), [crates/uv-auth/src/providers.rs:43-60]()

---

## HTTP Authentication and Credential Management

The core HTTP authentication integration is implemented as an asynchronous middleware struct called `AuthMiddleware`. It intercepts outbound HTTP requests and applies authentication headers or signatures as appropriate [crates/uv-auth/src/middleware.rs:175-195]().

Credentials are resolved in the following prioritized sources:

- **In-Memory Cache (`CredentialsCache`)**: Uses a trie-based URL cache and realm/user grouping for efficient lookup, avoiding repeated credential fetches [crates/uv-auth/src/cache.rs:35-42]().
- **URL Embedded Credentials**: Parses basic auth credentials directly from URLs via `Credentials::from_url` [crates/uv-auth/src/credentials.rs:225-228]().
- **`.netrc` Files**: Loaded lazily with read-only fallback if no file exists; supports host-based matching via `NetrcMode` [crates/uv-auth/src/middleware.rs:45-81]().
- **System or Subprocess Keyring (`KeyringProvider`)**: Supports native OS keyrings or subprocess calls to `keyring` executable with secure credential storage and retrieval [crates/uv-auth/src/keyring.rs:17-73]().
- **Plaintext Credential Store (`TextCredentialStore`)**: Allows storing credentials in a user-editable local TOML file, auto-loaded asynchronously through `TextStoreMode` [crates/uv-auth/src/middleware.rs:84-142]().

For more details, see [HTTP Authentication and Credential Management](#10.1).

Sources: [crates/uv-auth/src/middleware.rs:45-195](), [crates/uv-auth/src/keyring.rs:17-73](), [crates/uv-auth/src/cache.rs:35-42](), [crates/uv-auth/src/credentials.rs:225-228]()

---

## Package Publishing

`uv publish` leverages the authentication infrastructure to securely upload artifacts to package indices, often PyPI or private registries. This includes support for bearer tokens (`Credentials::Bearer`) as well as trusted publishing via OIDC, enabling passwordless CI/CD workflows [crates/uv-auth/src/credentials.rs:32-37]().

Credentials are scoped to individual package indices or multi-index configurations via the `Indexes` and `AuthPolicy` abstractions [crates/uv-auth/src/index.rs:22-61]().

Publishing operations involve:

- Token management integrated with the `uv auth` CLI.
- Secure upload steps with bearer or basic HTTP authentication.
- Support for multi-index token reuse or separate authentication.

For comprehensive guidance, see [Package Publishing](#10.2).

Sources: [crates/uv-auth/src/credentials.rs:32-37](), [crates/uv-auth/src/index.rs:22-61]()

---

## Security Architectures

### Credential Storage Backends

`uv` implements several backends for credential persistence, balancing convenience and security:

| Backend        | Code Entity             | Description                                                 |
|----------------|------------------------|-------------------------------------------------------------|
| **System Keyring** | `KeyringProvider`          | Uses the native OS keyring or subprocess call to store and retrieve credentials securely [crates/uv-auth/src/keyring.rs:34-38](). |
| **Local TOML Store** | `TextCredentialStore`       | A plaintext TOML file for credential storage, mainly for development or fallback [crates/uv-auth/src/middleware.rs:84-142](). |

These backends are wrapped and queried by `AuthMiddleware` during request processing.

Sources: [crates/uv-auth/src/middleware.rs:84-195](), [crates/uv-auth/src/keyring.rs:34-38](), [crates/uv-auth/src/credentials.rs:24-37]()

---

### Code Entity Mapping: Security Components

Below is a class diagram mapping how security and authentication entities relate within the `uv` Rust codebase.

```mermaid
classDiagram
    class AuthMiddleware {
        +netrc: NetrcMode
        +text_store: TextStoreMode
        +keyring: Option~KeyringProvider~
        +cache: Arc~CredentialsCache~
        +s3_credential_state: Mutex~S3CredentialState~
        +gcs_credential_state: Mutex~GcsCredentialState~
        +azure_credential_state: Mutex~AzureCredentialState~
        +indexes: Indexes
        +only_authenticated: bool
    }
    class Credentials {
        <<enumeration>>
        Basic
        Bearer
    }
    class KeyringProvider {
        +backend: KeyringProviderBackend
        +store(url, credentials)
        +remove(url, username)
    }
    class TextCredentialStore {
        +load_default_store()
        +read(path)
    }
    class CredentialsCache {
        +realms: RwLock~FxHashMap~
        +urls: RwLock~UrlTrie~
        +fetches: FxOnceMap~FetchUrl, Authentication~
        +store_credentials_from_url()
        +get_realm()
        +get_url()
    }
    class Realm {
        +scheme: SmallString
        +host: Option~SmallString~
        +port: Option~u16~
    }

    AuthMiddleware ..> Credentials : Uses
    AuthMiddleware ..> KeyringProvider : Calls
    AuthMiddleware ..> TextCredentialStore : Loads
    AuthMiddleware ..> CredentialsCache : Updates, Queries
    CredentialsCache ..> Realm : Uses for caching keys
    KeyringProvider ..> Credentials : Returns credentials
```

Sources: [crates/uv-auth/src/middleware.rs:175-195](), [crates/uv-auth/src/credentials.rs:24-37](), [crates/uv-auth/src/keyring.rs:17-118](), [crates/uv-auth/src/cache.rs:35-42](), [crates/uv-auth/src/realm.rs:25-30]()

---

## Security Features

- **Redacted Logging**: All sensitive credentials such as tokens or passwords are wrapped by safe URL wrappers from `uv-redacted` to prevent leaking secrets in logs or tracing output [crates/uv-auth/src/middleware.rs:12]().
- **Credential Scoping by Realm**: Credentials are indexed by `Realm` — a domain, scheme, and port triple — to prevent leaking credentials across unrelated hosts or scheme changes [crates/uv-auth/src/realm.rs:25-30]().
- **Cloud Provider Signing**: Native support for AWS S3 (`S3EndpointProvider`), Google Cloud Storage (`GcsEndpointProvider`), and Azure endpoints (`AzureEndpointProvider`) integrates `reqsign` signers via dedicated endpoint providers. These include caching the expensive signer initialization to optimize repeated requests [crates/uv-auth/src/providers.rs:62-175]().
- **Hugging Face Token Support**: Automatic injection of bearer tokens for the Hugging Face hub by detecting environment variables via `HuggingFaceProvider`, supporting modern private model accesses [crates/uv-auth/src/providers.rs:21-60]().
- **CI Environment Awareness**: Detects Dependabot environment by inspecting environment variables (`DEPENDABOT`) via `IS_DEPENDABOT` to adapt authentication behavior, improving automation friendliness [crates/uv-auth/src/middleware.rs:30-31]().

These features combine to ensure security best practices while maintaining seamless developer and automation experiences.

Sources: [crates/uv-auth/src/middleware.rs:12-195](), [crates/uv-auth/src/cache.rs:35-42](), [crates/uv-auth/src/credentials.rs:24-37](), [crates/uv-auth/src/providers.rs:21-175](), [crates/uv-auth/src/realm.rs:25-30]()

---

## The `uv auth` CLI

`uv` exposes credential management commands for login, logout, and token handling through its `uv auth` CLI front-end. This utility interfaces with the credential caches, keyring backends, and plaintext stores to allow users and automated systems to manage credentials securely and conveniently.

The CLI supports:

- Storing credentials interactively or via environment.
- Clearing cached credentials.
- Printing tokens for use with other tools.
- Integrating with OS-native keyrings when available.

See the dedicated child page [HTTP Authentication and Credential Management](#10.1) for detailed CLI usage, configuration options, and security considerations.

Sources: [crates/uv-auth/src/keyring.rs:75-132]()

---

This page is a high-level overview. For in-depth details, refer to the child pages:

- [HTTP Authentication and Credential Management](#10.1)
- [Package Publishing](#10.2)

---

# Summary Diagram: Natural Language Features to Core Code Entities

```mermaid
graph TD
    UI["User / CLI (`uv auth`, `uv install`, `uv publish`)"]
    AM["AuthMiddleware (crates/uv-auth/src/middleware.rs)"]
    CC["CredentialsCache (crates/uv-auth/src/cache.rs)"]
    KP["KeyringProvider (crates/uv-auth/src/keyring.rs)"]
    TS["TextCredentialStore (crates/uv-auth/src/middleware.rs)"]
    RP["Realm (crates/uv-auth/src/realm.rs)"]
    PV["Preview Features (uv_preview)"]
    EP["Endpoint Providers (S3/GCS/Azure) (crates/uv-auth/src/providers.rs)"]
    HF["HuggingFaceProvider (crates/uv-auth/src/providers.rs)"]
    CD["Credential Data Structures (`Credentials`, `Authentication`) (crates/uv-auth/src/credentials.rs)"]
    PKG["Package Index / Cloud Services"]

    UI --> AM
    AM --> CC
    AM --> KP
    AM --> TS
    AM --> EP
    AM --> HF
    AM --> PV
    AM --> RP
    CC --> CD
    KP --> CD
    TS --> CD
    EP --> CD
    HF --> CD
    AM --> PKG
```

Sources: [crates/uv-auth/src/middleware.rs:175-195](), [crates/uv-auth/src/cache.rs:35-42](), [crates/uv-auth/src/keyring.rs:17-73](), [crates/uv-auth/src/providers.rs:21-175](), [crates/uv-auth/src/realm.rs:25-30](), [crates/uv-auth/src/credentials.rs:24-37]()

---

# End of "10. Authentication and Security" page

---

