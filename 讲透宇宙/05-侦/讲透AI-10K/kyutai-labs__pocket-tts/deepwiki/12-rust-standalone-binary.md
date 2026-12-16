<!-- source: DeepWiki mcp.deepwiki.com · repo kyutai-labs/pocket-tts · page 12 Rust Standalone Binary · fetched 2026-11-19 -->

# Rust Standalone Binary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/rust-release.yml](.github/workflows/rust-release.yml)
- [rust/.cargo/config.toml](rust/.cargo/config.toml)
- [rust/Cargo.lock](rust/Cargo.lock)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/README.md](rust/README.md)
- [rust/build.rs](rust/build.rs)
- [rust/src/audio.rs](rust/src/audio.rs)

</details>



The `rust/` directory provides a standalone Rust implementation of the Pocket TTS command-line interface and server [rust/README.md:1-7](). Designed to operate entirely independently of a Python runtime, this binary bundles model configurations and web assets directly into the executable at compile time [rust/build.rs:1-2](), providing lightweight, CPU-optimized text-to-speech generation with high performance.

This parent page outlines the core structure of the standalone binary, its build and release workflow, and how it maps to internal Rust modules. For granular technical details, refer to the child pages:
- [Rust CLI and Server](#12.1) — Command parsing (`generate`, `serve`, `export-voice`), HTTP endpoints, and logging.
- [Rust Model and Text Internals](#12.2) — Model inference, weight loading, tokenization, and text chunking parity.

---

## Build Requirements and Compilation

Building the `pocket-tts` binary from source requires a standard Rust toolchain (edition 2024), along with `CMake` and a C++ compiler to support the SentencePiece tokenizer dependency [rust/Cargo.toml:1-5](), [rust/README.md:14-15](). For x86_64 architectures, builds target the `x86-64-v3` instruction set baseline (AVX2 and FMA) to optimize matrix multiplication performance [rust/.cargo/config.toml:1-4](). On macOS, the optional `accelerate` feature can be enabled to leverage Apple's Accelerate framework [rust/Cargo.toml:17-18]().

```mermaid
graph TD
    A[SourceFiles] -->|CargoBuild| B[TargetArchitecture]
    B --> C["x86_64-unknown-linux-gnu"]
    B --> D["aarch64-unknown-linux-gnu"]
    B --> E["aarch64-apple-darwin"]
    B --> F["x86_64-apple-darwin"]
    B --> G["x86_64-pc-windows-msvc"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Cross-compilation targets managed by the release workflow.*

Sources: `rust/Cargo.toml:1-54`, `rust/README.md:1-16`, `rust/.cargo/config.toml:1-5`, `.github/workflows/rust-release.yml:24-54`

---

## Embedded Assets and Build Script

To ensure the standalone binary does not depend on an external Python environment or file tree at runtime, the build script [`rust/build.rs`]() scans the Python package's configuration YAML files and web interface HTML templates, embedding them directly into the compiled binary via `include_str!` macros [rust/build.rs:1-46]().

```mermaid
graph TD
    sub-graph-config["Configuration & Assets"]
    YAML["pocket_tts/config/*.yaml"] -->|ReadDir| BuildRS["rust/build.rs"]
    HTML["pocket_tts/static/index.html"] -->|IncludeStr| BuildRS
    BuildRS -->|Generate| Embedded["OUT_DIR/embedded.rs"]
    Embedded -->|CompileInto| Binary["target/release/pocket-tts"]

    style YAML fill:none,stroke:#000,stroke-width:2px
    style HTML fill:none,stroke:#000,stroke-width:2px
    style BuildRS fill:none,stroke:#000,stroke-width:2px
    style Embedded fill:none,stroke:#000,stroke-width:2px
    style Binary fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Asset embedding pipeline mapping package files to code entities.*

Sources: `rust/build.rs:1-46`

---

## Architecture and Module Mapping

The Rust port mirrors the functionality of the Python package by dividing responsibilities across modular components. Audio decoding, streaming WAV writing, configuration management, and HTTP routing are isolated into dedicated files.

```mermaid
graph TD
    CLI["CLIEntrypoint: src/main.rs"] -->|ParseCommands| Commands["Commands: generate, serve, export-voice"]
    Commands -->|Execute| Server["HttpServer: src/server.rs"]
    Commands -->|Inference| Model["ModelInference: src/model.rs"]
    Model -->|DecodeAudio| Audio["AudioHandling: src/audio.rs"]
    BuildScript["BuildScript: src/build.rs"] -->|EmbedsConfigs| Model

    style CLI fill:none,stroke:#000,stroke-width:2px
    style Commands fill:none,stroke:#000,stroke-width:2px
    style Server fill:none,stroke:#000,stroke-width:2px
    style Model fill:none,stroke:#000,stroke-width:2px
    style Audio fill:none,stroke:#000,stroke-width:2px
    style BuildScript fill:none,stroke:#000,stroke-width:2px
```
*Figure 3: System architecture mapping high-level tasks to Rust source modules.*

Sources: `rust/src/audio.rs:1-78`, `rust/build.rs:1-46`

---

## Key Differences from the Python CLI

While the Rust binary aims for complete functional parity with the Python version, several implementation differences exist:
- **Device Support:** The Rust binary executes purely on the CPU (`--device cpu`), utilizing `xn`'s optimized int8 tensor weights when `--quantize` is specified [rust/README.md:17-19]().
- **Server Behavior:** The `serve` command accepts `--reload` for command-line compatibility but ignores it. It services `/`, `/health`, and `/tts` endpoints without exposing FastAPI's interactive `/docs` UI [rust/README.md:20-22]().
- **RNG and Threading:** Noise generation relies on Rust's random number generators rather than PyTorch's, producing sample-level audio differences for a given seed (though fixed seeds remain deterministic). Tensor operations default to 4 threads, configurable via `RAYON_NUM_THREADS` [rust/README.md:23-26]().

Sources: `rust/README.md:1-27`

---

## Release Automation

The GitHub Actions workflow defined in `.github/workflows/rust-release.yml` handles automated cross-platform compilation, testing, and artifact uploading whenever a new release is published [:.github/workflows/rust-release.yml:1-116](). It builds binaries across Linux (x86_64, aarch64), macOS (Intel, Apple Silicon with Accelerate), and Windows (MSVC), validating command-line flags before packaging [:.github/workflows/rust-release.yml:25-95]().

Sources: `:.github/workflows/rust-release.yml:1-116`

---

