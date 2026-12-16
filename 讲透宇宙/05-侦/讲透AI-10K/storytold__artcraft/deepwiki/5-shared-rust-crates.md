<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/artcraft · page 5 Shared Rust Crates · fetched 2026-11-19 -->

# Shared Rust Crates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/AGENTS.md](crates/AGENTS.md)
- [crates/CLAUDE.md](crates/CLAUDE.md)

</details>



The shared Rust foundation under `crates/` provides common API contracts, provider integrations, database schemas, utility functions, and testing infrastructure utilized by both the Tauri desktop application (`crates/desktop/artcraft`) and the pure-native desktop client (`artcraft-native/`) [crates/AGENTS.md:1-61](). 

This architecture prevents code duplication across multiple desktop frontends and maintains a single source of truth for networking protocols, data models, and cryptographic utilities.

```mermaid
graph TD
    sub-name1["Desktop Tauri App"] -->|"uses"| c1["artcraft (crates/desktop/artcraft)"]
    sub-name2["Native egui App"] -->|"uses"| c2["artcraft-native"]
    
    c1 --> shared["Shared Crates (crates/)"]
    c2 --> shared
    
    sub-graph["Shared Crates Space"]
    shared --> api_client["crates/api_clients"]
    shared --> schema_crate["crates/schema"]
    shared --> lib_crate["crates/lib"]
    shared --> testing_crate["crates/testing"]
    shared --> vendor_crate["crates/vendor"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [crates/AGENTS.md:1-61]()*

---

## 5.1. ArtCraft API Definitions & Client

The API client infrastructure governs communication between desktop clients and the hosted ArtCraft backend services. It is split into protocol definitions (`artcraft_api_defs`), core client logic (`artcraft_client`), and provider routing (`artcraft_router`) [crates/AGENTS.md:49-56]().

For details, see [ArtCraft API Definitions & Client](#5.1).

*Sources: [crates/AGENTS.md:49-56]()*

---

## 5.2. External Provider API Clients

To support bring-your-own-account (BYO) credentials and direct integrations with third-party AI generators, the workspace maintains isolated client crates for each vendor. These include `fal_client`, `grok_api_client`/`grok_consumer_client`, `openai_sora_client`, `midjourney_client`, WorldLabs clients, `kinovi_web_client`, and `gmicloud_client` [crates/AGENTS.md:49-56]().

```mermaid
graph TD
    router["artcraft_router"] -->|dispatches| fal["fal_client"]
    router -->|dispatches| grok["grok_consumer_client"]
    router -->|dispatches| sora["openai_sora_client"]
    router -->|dispatches| mj["midjourney_client"]
    router -->|dispatches| kinovi["kinovi_web_client"]
    router -->|dispatches| gmi["gmicloud_client"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [crates/AGENTS.md:49-56]()*

For details, see [External Provider API Clients](#5.2).

*Sources: [crates/AGENTS.md:49-56]()*

---

## 5.3. Schema: Enums & Tokens

The `crates/schema` crate manages database-backed enums stored as `VARCHAR` fields (`enums`) and primary key identifiers prefixed with Stripe-like tokens (`tokens`, e.g., `user_`, `mf_`) [crates/AGENTS.md:55-56](). It includes helper macros (`impl_*`) to ensure database-to-type compatibility and test helpers for database verification.

For details, see [Schema: Enums & Tokens](#5.3).

*Sources: [crates/AGENTS.md:55-56]()*

---

## 5.4. Utility Library Crates

The `crates/lib` crate houses shared utility modules for file system operations, caching, cookie management (`cookie_store` and wrappers), HTTP headers, lightweight JSON Web Tokens (`jwt_light`), URL manipulation (`url_utils`), UUID handling (`uuid_utils`), data formatting, error structures, browser emulation, Cloudflare error mitigation, build metadata, and client identity (`artcraft_client_identity`).

For details, see [Utility Library Crates](#5.4).

*Sources: [crates/AGENTS.md:1-61]()*

---

