<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/craft-ai-integrations · page 2 Core Domain Model (craft-ai-core) · fetched 2026-11-16 -->

# Core Domain Model (craft-ai-core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-core/src/lib.rs](crates/ai-core/src/lib.rs)
- [crates/ai-core/src/spec.rs](crates/ai-core/src/spec.rs)
- [crates/ai-native/src/paths.rs](crates/ai-native/src/paths.rs)
- [crates/ai-native/src/shared.rs](crates/ai-native/src/shared.rs)

</details>



The `craft-ai-core` crate provides the shared data model and foundational abstractions for AI capabilities across all Craft applications [crates/ai-core/src/lib.rs:1-6]. Designed to be completely Wasm-safe, it contains no I/O operations and no asynchronous runtime dependencies [crates/ai-core/src/lib.rs:4-5]. It defines the core types, strongly typed identifiers, error structures, and validation logic that applications and adapters build against [crates/ai-core/src/lib.rs:1-30].

```mermaid
graph TD
  sub0["Natural Language Space"] --> sub1["Code Entity Space"]
  sub1 --> A[""IDs & Secrets""]
  sub1 --> B[""Connections & Specs""]
  sub1 --> C[""Jobs & Payloads""]
  sub1 --> D[""Picks & Store""]

  A --> A1[""crate::ids (AppId, ConnectionId, JobId, ModelId, RoleId, SecretRef)""]
  A --> A2[""crate::secret (SecretString)""]
  B --> B1[""crate::connection (Connection, Auth, Billing, Locality)""]
  B --> B2[""crate::spec (Spec, Flow, Call)""]
  C --> C1[""crate::provider (Provider trait)""]
  C --> C2[""crate::job (JobSnapshot, JobState, Event)""]
  C --> C3[""crate::payload (Payload, PayloadHandle)""]
  D --> D1[""crate::picks (Catalog, Pick)""]
  D --> D2[""crate::store (StoreFile)""]
```
*Diagram 1: Bridging high-level domain concepts to `craft-ai-core` modules and structs.*

**Sources:**
- `crates/ai-core/src/lib.rs:1-30`

---

## 2.1 Provider Trait, Jobs and Payloads

The primary integration contract for executing AI tasks is defined by the `Provider` trait alongside asynchronous job lifecycles and media payload handling abstractions [crates/ai-core/src/lib.rs:17,20,28]. Providers process `Request` inputs and track progress through state machines emitting `Event` streams [crates/ai-core/src/lib.rs:17,20]. Payloads manage different data formats—ranging from inline text and binary buffers to deferred `PayloadHandle` references [crates/ai-core/src/lib.rs:17].

For a detailed technical breakdown of provider capabilities, model declarations, error classifications, and job snapshot structures, see [Provider Trait, Jobs and Payloads](#2.1).

**Sources:**
- `crates/ai-core/src/lib.rs:17-20`
- `crates/ai-core/src/lib.rs:28`

---

## 2.2 Connections, Drafts and Endpoint Specs

External services and local runtimes are configured via `Connection` objects, which bundle authentication methods (`Auth`), billing details (`Billing`), and locality markers (`Locality`) [crates/ai-core/src/lib.rs:21-22]. User-facing modifications are managed through validated `ConnectionDraft` structures [crates/ai-core/src/lib.rs:67]. Furthermore, non-OpenAI compliant APIs are supported via a declarative spec engine defined in `spec.rs` and the `spec/` module [crates/ai-core/src/lib.rs:27].

For detailed information regarding connection validation rules, strict endpoint parsing, loopback security, and declarative spec definitions, see [Connections, Drafts and Endpoint Specs](#2.2).

**Sources:**
- `crates/ai-core/src/lib.rs:21-27`
- `crates/ai-core/src/lib.rs:67`

---

## 2.3 Model Folders, Picks and Store Abstractions

Application workflows require curated selections of models and persistent state representations. The `picks` module handles model presets and curated catalogs (`Catalog` and `Pick`), while `model_folders.rs` defines folder discovery rules (`ModelFolder`) [crates/ai-core/src/lib.rs:25-26,73,75]. The launcher's versioned shared state is governed by `StoreFile` schemas defined in `store.rs` [crates/ai-core/src/lib.rs:25].

For specifics on folder scanning heuristics, pick resolution logic, and persistent store file schemas, see [Model Folders, Picks and Store Abstractions](#2.3).

**Sources:**
- `crates/ai-core/src/lib.rs:25-26`
- `crates/ai-core/src/lib.rs:73-75`

---

```mermaid
graph TD
  sub0["Natural Language Space"] --> sub1["Code Entity Space"]
  sub1 --> REQ[""Request (crates/ai-core/src/request.rs)""]
  sub1 --> PROV[""Provider::start (crates/ai-core/src/provider.rs)""]
  sub1 --> SNAP[""JobSnapshot (crates/ai-core/src/job.rs)""]
  sub1 --> STOR[""StoreFile (crates/ai-core/src/store.rs)""]
  sub1 --> PICK[""Catalog (crates/ai-core/src/picks.rs)""]

  REQ -->|"passed to"| PROV
  PROV -->|"returns"| SNAP
  STOR -->|"configures"| PROV
  PICK -->|"filters via"| REQ
```
*Diagram 2: Core domain data flow linking request generation, provider execution, and persistence stores.*

**Sources:**
- `crates/ai-core/src/lib.rs:20-28`
- `crates/ai-core/src/lib.rs:55-61`

---

