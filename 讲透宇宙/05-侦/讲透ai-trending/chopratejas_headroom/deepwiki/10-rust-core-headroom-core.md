<!-- source: DeepWiki mcp.deepwiki.com · repo chopratejas/headroom · page 10 Rust Core (headroom-core) · fetched 2026-11-19 -->

# Rust Core (headroom-core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.commitlintrc.json](.commitlintrc.json)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [RUST_DEV.md](RUST_DEV.md)
- [crates/headroom-core/Cargo.toml](crates/headroom-core/Cargo.toml)
- [crates/headroom-core/src/lib.rs](crates/headroom-core/src/lib.rs)
- [crates/headroom-core/src/onnx_cpu.rs](crates/headroom-core/src/onnx_cpu.rs)
- [crates/headroom-core/src/relevance/base.rs](crates/headroom-core/src/relevance/base.rs)
- [crates/headroom-core/src/relevance/bm25.rs](crates/headroom-core/src/relevance/bm25.rs)
- [crates/headroom-core/src/relevance/embedding.rs](crates/headroom-core/src/relevance/embedding.rs)
- [crates/headroom-core/src/relevance/hybrid.rs](crates/headroom-core/src/relevance/hybrid.rs)
- [crates/headroom-core/src/relevance/mod.rs](crates/headroom-core/src/relevance/mod.rs)
- [crates/headroom-core/src/transforms/detection.rs](crates/headroom-core/src/transforms/detection.rs)
- [crates/headroom-core/src/transforms/live_zone.rs](crates/headroom-core/src/transforms/live_zone.rs)
- [crates/headroom-core/src/transforms/magika_detector.rs](crates/headroom-core/src/transforms/magika_detector.rs)
- [crates/headroom-core/src/transforms/mod.rs](crates/headroom-core/src/transforms/mod.rs)
- [crates/headroom-proxy/Cargo.toml](crates/headroom-proxy/Cargo.toml)
- [crates/headroom-proxy/src/bedrock/invoke.rs](crates/headroom-proxy/src/bedrock/invoke.rs)
- [crates/headroom-proxy/src/bedrock/invoke_streaming.rs](crates/headroom-proxy/src/bedrock/invoke_streaming.rs)
- [crates/headroom-proxy/src/bedrock/mod.rs](crates/headroom-proxy/src/bedrock/mod.rs)
- [crates/headroom-proxy/src/config.rs](crates/headroom-proxy/src/config.rs)
- [crates/headroom-proxy/src/lib.rs](crates/headroom-proxy/src/lib.rs)
- [crates/headroom-proxy/src/proxy.rs](crates/headroom-proxy/src/proxy.rs)
- [crates/headroom-proxy/tests/common/mod.rs](crates/headroom-proxy/tests/common/mod.rs)
- [crates/headroom-py/src/lib.rs](crates/headroom-py/src/lib.rs)
- [plugins/headroom-agent-hooks/.claude-plugin/plugin.json](plugins/headroom-agent-hooks/.claude-plugin/plugin.json)
- [plugins/headroom-agent-hooks/.github/plugin/plugin.json](plugins/headroom-agent-hooks/.github/plugin/plugin.json)
- [wiki/troubleshooting.md](wiki/troubleshooting.md)

</details>



The `headroom-core` crate is the high-performance engine of the Headroom project. It provides Rust implementations of the core compression algorithms, tokenization logic, and relevance scoring that power the Python extension module and the standalone proxy server.

The primary design goal of the Rust core is **byte-equal parity** with the original Python implementation while providing significant performance gains for hot-path operations like diff compression and tool-output crushing [crates/headroom-core/src/transforms/mod.rs:3-10]().

## System Architecture

The Rust core is structured as a library crate (`headroom-core`) that is consumed by both the Python bridge (`headroom-py`) via PyO3 and the standalone proxy (`headroom-proxy`) [crates/headroom-core/Cargo.toml:1-8]().

### Code Entity Mapping
The following diagram illustrates how high-level system concepts map to specific Rust modules and structures.

**High-Level Logic to Rust Entity Mapping**
```mermaid
graph TD
    subgraph "Compression Transforms"
        SC["SmartCrusher"] --> SC_MOD["crates/headroom-core/src/transforms/smart_crusher/mod.rs"]
        DC["DiffCompressor"] --> DC_MOD["crates/headroom-core/src/transforms/diff_compressor.rs"]
        LC["LogCompressor"] --> LC_MOD["crates/headroom-core/src/transforms/log_compressor.rs"]
        LZ["LiveZone Dispatcher"] --> LZ_MOD["crates/headroom-core/src/transforms/live_zone.rs"]
    end

    subgraph "Infrastructure"
        TOK["Tokenizer Registry"] --> TOK_REG["crates/headroom-core/src/lib.rs"]
        DET["Content Detector"] --> DET_MOD["crates/headroom-core/src/transforms/content_detector.rs"]
        CCR["CCR Storage"] --> CCR_MOD["crates/headroom-core/src/transforms/mod.rs"]
    end

    subgraph "Integration"
        PYO3["Python Bridge"] --> PY_LIB["crates/headroom-py/src/lib.rs"]
        PROXY["Rust Proxy"] --> PROXY_SRC["crates/headroom-proxy/src/proxy.rs"]
    end

    SC_MOD -.-> PYO3
    DC_MOD -.-> PYO3
    LZ_MOD -.-> PROXY_SRC
    TOK_REG -.-> LZ_MOD
```
Sources: [crates/headroom-core/src/transforms/mod.rs:18-32](), [crates/headroom-py/src/lib.rs:1-15](), [crates/headroom-proxy/src/proxy.rs:23-34]()

## Key Components

### SmartCrusher Implementation
`SmartCrusher` is a statistical compression engine for JSON and tool outputs. It analyzes arrays of objects to identify patterns and select relevant items within a token budget.

The Rust implementation of `SmartCrusher` aims for byte-equal output parity with its Python counterpart [crates/headroom-py/src/lib.rs:24-27](). It includes a statistical analysis pipeline and the `DocumentCompactor` which handles structural rewriting and is part of the compaction IR [crates/headroom-py/src/lib.rs:21-23]().

For details, see [SmartCrusher Rust Implementation](#10.1).

### Live-Zone Dispatcher
The `LiveZone` dispatcher is responsible for identifying which parts of an LLM request can be safely compressed without breaking provider prompt caches [crates/headroom-core/src/transforms/mod.rs:42-47]().

*   **Cache Safety**: It operates on the principle of information preservation, ensuring that only the "live" parts of the conversation (latest turns) are compressed [crates/headroom-core/src/transforms/mod.rs:3-10]().
*   **Provider Support**: Includes specific walkers for Anthropic (`compress_anthropic_live_zone`) and OpenAI Chat/Responses [crates/headroom-core/src/transforms/mod.rs:42-44]().
*   **Auth Gates**: Integrates with `AuthMode` to determine if compression should be bypassed for specific tiers [crates/headroom-proxy/src/proxy.rs:29-34]().

### Tokenization & Relevance
High-performance tokenization is achieved through `tiktoken-rs` and the HuggingFace `tokenizers` crate [crates/headroom-core/Cargo.toml:16-20]().

*   **Relevance Scoring**: Uses `fastembed` for semantic embeddings and `aho-corasick` for high-speed keyword detection [crates/headroom-core/Cargo.toml:49-55](), [crates/headroom-core/Cargo.toml:79-85]().
*   **Detection**: Uses `magika` for ONNX-backed content classification and `unidiff` for diff detection [crates/headroom-core/Cargo.toml:64-78]().

For details, see [Rust Tokenizer & Relevance Engine](#10.2).

## Performance & Safety

The Rust core is designed for sub-50ms latency on the proxy's hot path.

| Feature | Implementation | Performance Goal |
| :--- | :--- | :--- |
| **Bridge** | PyO3 (In-process) | Microseconds overhead [crates/headroom-py/src/lib.rs:12-14]() |
| **Hashing** | BLAKE3 / MD5 / SHA2 | High-speed CCR keying and parity [crates/headroom-core/Cargo.toml:28-31](), [crates/headroom-core/Cargo.toml:98-105]() |
| **Parallelism** | `rayon` | Parallel reformat-vs-bloat evaluation [crates/headroom-core/Cargo.toml:86-92]() |
| **Persistence** | `rusqlite` | Bundled SQLite for CCR storage [crates/headroom-core/Cargo.toml:106-112]() |

### Parity Testing
The workspace includes a dedicated `headroom-parity` crate to verify that the Rust port produces identical results to the Python reference [Cargo.toml:7-8]().

**Parity Verification Flow**
```mermaid
sequenceDiagram
    participant P as Python Reference
    participant F as JSON Fixture
    participant R as Rust Core (headroom-core)
    
    P->>F: Record input, config, and output
    F->>R: Load via headroom-py/headroom-parity
    R->>R: Run Rust transform
    R->>F: Compare actual vs expected
    Note over R: Must match byte-for-byte
```
Sources: [crates/headroom-py/src/lib.rs:3-10](), [crates/headroom-core/src/transforms/mod.rs:5-10]()

## Migration Roadmap
The **REALIGNMENT** initiative is currently migrating the remaining Python proxy logic to this Rust core to eliminate Python dependency on the hot path.

*   **Phase A (Lockdown)**: Establishes passthrough-sacred invariants where unmutated bytes must remain identical [crates/headroom-proxy/src/proxy.rs:38-42]().
*   **Phase B (Live-zone)**: Introduces the dispatcher to compress only latest turns [crates/headroom-proxy/src/config.rs:26-31]().
*   **Phase D (Native Cloud)**: Implements native AWS Bedrock and GCP Vertex handlers in Rust with SigV4 and ADC signing [crates/headroom-proxy/src/proxy.rs:43-50](), [crates/headroom-proxy/Cargo.toml:44-49]().
*   **Phase F (Auth Mode)**: Gates compression policy based on subscription status (PAYG vs Subscription) [crates/headroom-proxy/src/proxy.rs:29-33](), [crates/headroom-proxy/src/config.rs:122-140]().

For details, see [Realignment: Rust Migration Roadmap](#10.3).

---

