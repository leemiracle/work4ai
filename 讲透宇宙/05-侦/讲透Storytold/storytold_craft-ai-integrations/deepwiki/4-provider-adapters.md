<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/craft-ai-integrations · page 4 Provider Adapters · fetched 2026-11-16 -->

# Provider Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-bfl/Cargo.toml](crates/ai-bfl/Cargo.toml)
- [crates/ai-bfl/src/http.rs](crates/ai-bfl/src/http.rs)
- [crates/ai-comfyui/src/http.rs](crates/ai-comfyui/src/http.rs)
- [crates/ai-sam3/Cargo.toml](crates/ai-sam3/Cargo.toml)
- [crates/ai-sam3/src/lib.rs](crates/ai-sam3/src/lib.rs)
- [crates/ai-seedance/Cargo.toml](crates/ai-seedance/Cargo.toml)
- [crates/ai-seedance/src/http.rs](crates/ai-seedance/src/http.rs)
- [crates/ai-vertex/Cargo.toml](crates/ai-vertex/Cargo.toml)
- [crates/ai-vertex/src/lib.rs](crates/ai-vertex/src/lib.rs)

</details>



The provider adapters layer bridges the abstract `Provider` interface defined in `craft-ai-core` with concrete remote hosted APIs and local runtimes. All adapters share uniform hardening conventions—such as centralized TLS configuration, explicit proxy routing, disabled HTTP redirects, and bounded response body reading—enforced through `craft-ai-http`. 

As a parent overview, this page summarizes the hosted and local provider families. For implementation specifics, consult the per-adapter child pages.

```mermaid
graph TD
    ProviderTrait["craft-ai-core::Provider"] --> OpenAi["craft-ai-openai"]
    ProviderTrait --> Vertex["craft-ai-vertex::VertexProvider"]
    ProviderTrait --> Bfl["craft-ai-bfl::Http"]
    ProviderTrait --> Seedance["craft-ai-seedance::Http"]
    ProviderTrait --> Declarative["craft-ai-declarative"]
    OpenAi --> HttpLayer["craft-ai-http"]
    Vertex --> HttpLayer
    Bfl --> HttpLayer
    Seedance --> HttpLayer
    Declarative --> HttpLayer
```
Sources: `crates/ai-vertex/src/lib.rs:1-94`, `crates/ai-seedance/src/http.rs:1-27`, `crates/ai-bfl/src/http.rs:1-29`

---

## 4.1 OpenAI-Compatible Adapter
The `ai-openai` crate provides standard chat and completion capabilities compatible with OpenAI and OpenAI-like endpoints (`chat.rs`, `jobs.rs`, `http.rs`). It supports custom endpoint overrides, custom headers, and is accompanied by the sibling `ai-artcraft` adapter.

For details, see [OpenAI-Compatible Adapter](#4.1).

Sources: `crates/ai-openai/Cargo.toml:1-22`

---

## 4.2 Image and Video Providers (Vertex, BFL, Seedance)
Specialized media generation adapters handle multimodal and image/video pipelines:
- **Google Vertex (`ai-vertex`)**: Express-mode Gemini image generation using `x-goog-api-key` headers [crates/ai-vertex/src/lib.rs:1-122] with strict API address validation [crates/ai-vertex/src/lib.rs:66-75].
- **Black Forest Labs (`ai-bfl`)**: FLUX image and video integration authenticating via `x-key` headers [crates/ai-bfl/src/http.rs:1-64].
- **BytePlus ModelArk (`ai-seedance`)**: Seedance video generation using bounded Bearer-auth HTTP requests [crates/ai-seedance/src/http.rs:1-77].

All three adapters enforce strict response size ceilings (e.g., 48MB for Vertex images [crates/ai-vertex/src/lib.rs:138-146], 1MB for BFL/Ark replies [crates/ai-seedance/src/http.rs:45-54]) and reject automatic redirection.

For details, see [Image and Video Providers (Vertex, BFL, Seedance)](#4.2).

```mermaid
graph TD
    Req["Request"] --> Validate["Endpoint::parse & Address Check"]
    Validate --> Ureq["ureq::AgentBuilder"]
    Ureq --> Tls["craft-ai-http::tls_config()"]
    Ureq --> Prox["craft-ai-http::proxy_for()"]
    Ureq --> NoRedir["max_redirects(0)"]
    NoRedir --> BoundedRead["take(limit).read_to_end()"]
```
Sources: `crates/ai-vertex/src/lib.rs:54-94`, `crates/ai-seedance/src/http.rs:11-27`, `crates/ai-bfl/src/http.rs:13-29`

---

## 4.3 Declarative Adapters
The `ai-declarative` crate allows providers to be described entirely through data files (`flow.rs`, `http.rs`), defining endpoints, parameters, and transformation rules without writing custom Rust boilerplate per provider.

For details, see [Declarative Adapters](#4.3).

Sources: `crates/ai-declarative/Cargo.toml:1-22`

---

## 4.4 Shared HTTP Layer (`craft-ai-http`)
Centralizes all HTTP client initialization across adapters. It manages root TLS certificates (`tls_config()`), environment proxy resolution (`proxy_for()`), and enforces workspace-wide security invariants like disabled redirect following and strict content length limits.

For details, see [Shared HTTP Layer (craft-ai-http)](#4.4).

Sources: `crates/ai-vertex/src/lib.rs:76-86`, `crates/ai-seedance/src/http.rs:13-21`, `crates/ai-bfl/src/http.rs:15-23`

---

