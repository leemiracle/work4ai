<!-- source: DeepWiki mcp.deepwiki.com · repo opensetlabs/openset-llm · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [NOTICE](NOTICE)
- [README.md](README.md)

</details>



`openset-llm` is a high-performance, CPU-only inference engine designed to run a 27-billion parameter ternary language model (PrismML's `Ternary-Bonsai-2-27B`) within 8 GB of system memory, without requiring a GPU or specialized accelerator [README.md:1-72](). Built as a collection of hand-written SIMD kernels, speculative decoding layers, and runtime patches on top of a pinned `llama.cpp` fork, it serves an OpenAI-compatible API that integrates transparently with existing LLM clients and agent loops [README.md:68-71]().

Sources: [README.md:1-72](), [NOTICE:1-51]()

## Repository Layout and Component Map

The repository is organized into directories handling build provisioning, engine patch series, custom SIMD kernels, runtime wrappers, and benchmark suites. The following diagram bridges natural language concepts to the underlying code entities in the codebase.

```mermaid
graph TD
  UserSpace["Natural Language Space"] --> CoreSystem["Code Entity Space"]

  subgraph Code Entity Space
    Install["Installation & Provisioning\n(install.sh, get.sh, scripts/graft_mtp.py)"]
    Engine["Engine Patches & Kernels\n(patches/, kernels/ *.inc)"]
    Runtime["Runtime Launchers\n(start, serve)"]
    Benchmarks["Benchmark Harness\n(bench/)"]
    Testing["Test Suite\n(tests/)"]
  end

  CoreSystem --> Install
  CoreSystem --> Engine
  CoreSystem --> Runtime
  CoreSystem --> Benchmarks
  CoreSystem --> Testing
```
Sources: [README.md:1-112](), [CHANGELOG.md:1-141]()

## Child Pages

For detailed instructions on setup, installation flags, and project governance, refer to the following child pages:

- **Getting Started** — One-command install via `get.sh`, `install.sh` flags, hardware checks, `./start` and `./serve` first-run behavior, and smoke testing.
- **Release History and Project Governance** — `CHANGELOG.md` highlights per version, security policy, contribution guidelines, code of conduct, and issue/PR templates.

Sources: [README.md:1-112](), [CHANGELOG.md:1-141]()

---

