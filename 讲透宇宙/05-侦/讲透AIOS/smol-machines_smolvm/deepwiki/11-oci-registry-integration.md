<!-- source: DeepWiki mcp.deepwiki.com · repo smol-machines/smolvm · page 11 OCI Registry Integration · fetched 2026-11-16 -->

# OCI Registry Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-pack/src/detect.rs](crates/smolvm-pack/src/detect.rs)
- [crates/smolvm-registry/src/cache.rs](crates/smolvm-registry/src/cache.rs)
- [crates/smolvm-registry/src/client.rs](crates/smolvm-registry/src/client.rs)
- [crates/smolvm-registry/src/lib.rs](crates/smolvm-registry/src/lib.rs)
- [crates/smolvm-registry/src/pull.rs](crates/smolvm-registry/src/pull.rs)
- [crates/smolvm-registry/src/push.rs](crates/smolvm-registry/src/push.rs)
- [src/data/image_source.rs](src/data/image_source.rs)
- [src/image_store.rs](src/image_store.rs)
- [src/registry.rs](src/registry.rs)
- [tests/test_pack_registry.sh](tests/test_pack_registry.sh)

</details>



This page provides a high-level overview of how `smolvm` interacts with OCI-compliant registries to distribute both container images and `.smolmachine` pack artifacts. `smolvm` implements a dual-mode integration strategy: host-side distribution via the `smolvm-registry` crate and guest-side container image pulling through tools like `crane`.

For detailed low-level internals, see the child pages:
- [Registry Client, Pull and Push](#11.1) — Covers `crates/smolvm-registry` internals including `client.rs` authentication and manifest handling, blob transfer pipelines in `pull.rs` and `push.rs`, the content-addressed blob cache (`cache.rs`), peer-to-peer (P2P) blob streaming (`peer.rs`), and pack workflows.
- [Image Resolution and Credentials](#11.2) — Covers image reference resolution (`src/data/image_source.rs`), credential loading (`docker_config.rs`, `src/registry.rs`), registry mirrors (`registries.toml`), and the guest agent's container pulling mechanics versus host-side prefetch.

---

## Registry Configuration and Authentication

Configuration for OCI registries is managed at the host level in configuration files (such as `~/.config/smolvm/config.toml`) [src/registry.rs:8-9](). The configuration system distinguishes between registries storing `.smolmachine` artifacts (`[machines]`) and standard container images (`[images]`) [src/registry.rs:8-9]().

The `PullAuth` enum defines how requests are authorized [src/registry.rs:25-42]():
*   **`PullAuth::FromConfig`**: Resolves credentials from local config files or credential helpers (`docker login`) [src/registry.rs:26](), [src/registry.rs:103-125]().
*   **`PullAuth::Anonymous`**: Performs unauthenticated public pulls [src/registry.rs:29]().
*   **`PullAuth::Basic` / `Bearer` / `Identity`**: Explicit programmatic credentials (such as OAuth identity tokens or bearer tokens) [src/registry.rs:31-42]().

Hostnames and mirrors are normalized via `registry_client()` [src/registry.rs:51-127]() (e.g., mapping `docker.io` to `registry-1.docker.io`) [src/registry.rs:61-65]().

Sources: [src/registry.rs:1-135]()

---

## Overview of Registry Subsystems

### Registry Client, Pull and Push
The `smolvm-registry` crate implements the OCI Distribution Specification subset required for single-blob artifact pushes and pulls [crates/smolvm-registry/src/lib.rs:1-5](). Artifacts map to custom media types, including machine configurations and sidecar layers [crates/smolvm-registry/src/lib.rs:20-27](). 

For full details on client error handling, resumable downloads, chunked uploads, and P2P distribution, see [Registry Client, Pull and Push](#11.1).

Sources: [crates/smolvm-registry/src/lib.rs:1-126](), [crates/smolvm-registry/src/push.rs:35-124](), [crates/smolvm-registry/src/pull.rs:44-110]()

### Image Resolution and Credentials
Container image references and `.smolmachine` artifact targets are parsed and resolved across the host CLI and runtime. Credentials can be sourced from Docker configurations, environment variables, or explicit tokens.

For details on credential helper integration, mirror routing, and host-side prefetch vs guest-side pulling, see [Image Resolution and Credentials](#11.2).

Sources: [src/registry.rs:1-135](), [src/data/image_source.rs:1-91]()

---

## Registry Architecture Diagrams

### Image Pull and Storage Flow
This diagram outlines the interaction between the host control plane, OCI registries, and the guest agent during artifact and image retrieval.

```mermaid
sequenceDiagram
    participant H as "Host (AgentClient)"
    participant R as "OCI Registry"
    participant A as "Guest Agent (smolvm-agent)"
    participant S as "Storage (/storage)"

    H->>A: "AgentRequest::Pull { image, auth }"
    Note over A: "storage::ensure_dirs_exist()"
    A->>R: "Authenticate & Fetch Manifest (via crane)"
    R-->>A: "OCI Manifest"
    
    loop "For each Layer"
        A->>R: "Download Layer (via crane)"
        R-->>A: "Layer Blob"
        A->>S: "Extract to /storage/layers/<digest>"
    end
    
    A->>S: "Write Config to /storage/configs/<digest>"
    A->>S: "Write Manifest to /storage/manifests/<image>"
    A-->>H: "AgentResponse::Ok"
```
Sources: [crates/smolvm-registry/src/client.rs:135-144](), [crates/smolvm-registry/src/pull.rs:44-110]()

### Registry Integration Entity Map
This diagram links high-level architecture concepts to specific code entities across the host and registry layers, bridging natural language concepts to concrete codebase symbols.

```mermaid
graph TD
    subgraph HostSpace["Host Space (smolvm binary)"]
        RC["RegistryConfig (src/registry.rs)"]
        CL["RegistryClient (crates/smolvm-registry/src/client.rs)"]
        BC["BlobCache (crates/smolvm-registry/src/cache.rs)"]
        PU["push() (crates/smolvm-registry/src/push.rs)"]
        PL["pull() (crates/smolvm-registry/src/pull.rs)"]
    end

    subgraph RegistrySpace["Registry Space"]
        OM["OciManifest (crates/smolvm-registry/src/lib.rs)"]
        OI["OciIndex (crates/smolvm-registry/src/lib.rs)"]
    end

    subgraph GuestSpace["Guest Space (smolvm-agent)"]
        AG["smolvm-agent"]
        CR["crane (External Binary)"]
    end

    RC -- "Resolves Auth for" --> CL
    PU -- "Calls" --> CL
    PL -- "Calls" --> CL
    PL -- "Consults" --> BC
    
    CL -- "GET/PUT" --> OM
    CL -- "GET/PUT" --> OI
    
    AG -- "Executes" --> CR
```
Sources: [src/registry.rs:51-127](), [crates/smolvm-registry/src/client.rs:135-144](), [crates/smolvm-registry/src/lib.rs:30-148]()

---

