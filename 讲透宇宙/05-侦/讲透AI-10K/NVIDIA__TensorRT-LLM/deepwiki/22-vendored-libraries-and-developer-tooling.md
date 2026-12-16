<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · page 22 Vendored Libraries and Developer Tooling · fetched 2026-11-19 -->

# Vendored Libraries and Developer Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/vendor_patches/flashinfer-prims-ts.patch](3rdparty/vendor_patches/flashinfer-prims-ts.patch)
- [3rdparty/vendor_sources.lock.yaml](3rdparty/vendor_sources.lock.yaml)
- [tensorrt_llm/_torch/attention/backends/prims_ts/_block_sparse/compiler.py](tensorrt_llm/_torch/attention/backends/prims_ts/_block_sparse/compiler.py)
- [tensorrt_llm/_torch/attention/backends/prims_ts/context.py](tensorrt_llm/_torch/attention/backends/prims_ts/context.py)
- [tensorrt_llm/_torch/attention/backends/prims_ts/decode.py](tensorrt_llm/_torch/attention/backends/prims_ts/decode.py)
- [tensorrt_llm/_torch/attention/backends/prims_ts/kernels/fmha_context/fmha_kernel.py](tensorrt_llm/_torch/attention/backends/prims_ts/kernels/fmha_context/fmha_kernel.py)
- [tensorrt_llm/_torch/attention/backends/prims_ts/kernels/fmha_context/fmha_resources.py](tensorrt_llm/_torch/attention/backends/prims_ts/kernels/fmha_context/fmha_resources.py)
- [tensorrt_llm/_torch/attention/backends/prims_ts/kernels/fmha_decode/fmha_decode_config.py](tensorrt_llm/_torch/attention/backends/prims_ts/kernels/fmha_decode/fmha_decode_config.py)
- [tensorrt_llm/_torch/attention/backends/prims_ts/kernels/fmha_decode/fmha_decode_constants.py](tensorrt_llm/_torch/attention/backends/prims_ts/kernels/fmha_decode/fmha_decode_constants.py)
- [tensorrt_llm/_torch/attention/backends/prims_ts/kernels/fmha_decode/fmha_decode_kernel.py](tensorrt_llm/_torch/attention/backends/prims_ts/kernels/fmha_decode/fmha_decode_kernel.py)
- [tensorrt_llm/_torch/attention/backends/prims_ts/kernels/fmha_decode/fmha_decode_resources/smem_resources.py](tensorrt_llm/_torch/attention/backends/prims_ts/kernels/fmha_decode/fmha_decode_resources/smem_resources.py)
- [tensorrt_llm/_torch/attention/backends/prims_ts/kernels/fmha_decode/fmha_decode_resources/tmem_s.py](tensorrt_llm/_torch/attention/backends/prims_ts/kernels/fmha_decode/fmha_decode_resources/tmem_s.py)
- [tensorrt_llm/_torch/attention/backends/prims_ts/kernels/fmha_decode/fmha_decode_tasks.py](tensorrt_llm/_torch/attention/backends/prims_ts/kernels/fmha_decode/fmha_decode_tasks.py)
- [tensorrt_llm/_torch/attention/backends/prims_ts/kernels/mla_decode/throughput_2cta/tasks.py](tensorrt_llm/_torch/attention/backends/prims_ts/kernels/mla_decode/throughput_2cta/tasks.py)
- [tensorrt_llm/_torch/attention/backends/prims_ts/mla_decode.py](tensorrt_llm/_torch/attention/backends/prims_ts/mla_decode.py)

</details>



## Purpose and scope

This page maps TensorRT-LLM’s vendored code and developer-facing tooling at a high level. C++ dependencies are declared through the `3rdparty` CMake setup, while the repository also documents a lock-based workflow for managing selected vendored source trees (such as `3rdparty/vendor_sources.lock.yaml`) [3rdparty/vendor_sources.lock.yaml:1-15](). Developer agents and repository scripts provide separate support for development and maintenance. For implementation details, see the child pages linked below. [3rdparty/CMakeLists.txt:83-107]()

Sources: [3rdparty/CMakeLists.txt:83-107](), [3rdparty/vendor_sources.lock.yaml:1-15]()

---

## Triton Kernels (Vendored)

Vendored Triton kernels are one part of the repository’s external-code story. The provided dependency manifest documents CMake-fetched dependencies and their pinned revisions; the separate vendored-source documentation describes how selected source trees are recorded and maintained via locks like `3rdparty/vendor_sources.lock.yaml`. For the Triton kernels themselves and their update process, see [Triton Kernels (Vendored)](#22.1). [3rdparty/vendor_sources.lock.yaml:1-15]() [3rdparty/vendor-sources.md:6-18]()

Sources: [3rdparty/vendor_sources.lock.yaml:1-15](), [3rdparty/vendor-sources.md:6-18]()

---

## Claude Code Skills and Developer Agents

Agent-related repository configuration includes `.claude/`, `.codex/`, and `AGENTS.md`; the ownership rules assign these paths to the agent development group. `AGENTS.md` provides shared contributor instructions and points to common build and test workflows. For the custom skills, sub-agents, and agent definitions, see [Claude Code Skills and Developer Agents](#22.2). [.github/CODEOWNERS:80-86]() [AGENTS.md:1-17]()

Sources: [.github/CODEOWNERS:80-86](), [AGENTS.md:1-17]()

---

## Repository Scripts and Attribution Tooling

The repository’s tooling spans scripts for managing vendored sources and data used for dependency attribution. `scripts/vendor/manage.py` is the documented interface for vendor-state changes; `3rdparty/vendor-sources.md` describes the lock contract and workflow. Attribution metadata maps dependency identifiers to license and source information. For build and release helpers, scanning, and other script workflows, see [Repository Scripts and Attribution Tooling](#22.3). [3rdparty/vendor-sources.md:11-20]() [scripts/attribution/data/dependency_metadata.yml:1-28]()

Sources: [3rdparty/vendor-sources.md:11-20](), [scripts/attribution/data/dependency_metadata.yml:1-28]()

---

## Dependency and Tooling Map

The CMake dependency manifest supplies pinned sources and optional patches; `3rdparty/CMakeLists.txt` reads that manifest and configures FetchContent. The vendor lock workflow is distinct: it records upstream source details in `3rdparty/vendor_sources.lock.yaml` and validates materialized destination state [3rdparty/vendor_sources.lock.yaml:1-15](). These mechanisms complement developer agents and scripts, which support repository workflows rather than serving as inference libraries. [3rdparty/CMakeLists.txt:83-107]() [3rdparty/vendor-sources.md:6-18]()

### Diagram: Dependency manifests and code entities

```mermaid
flowchart LR
    Upstream["Pinned upstream dependencies"]
    Manifest["3rdparty/vendor_sources.lock.yaml"]
    CMake["3rdparty/CMakeLists.txt"]
    FetchContent["FetchContent_MakeAvailable"]
    VendorGuide["3rdparty/vendor-sources.md"]
    VendorTool["scripts/vendor/manage.py"]
    VendorLock["3rdparty/vendor_sources.lock.yaml"]
    Upstream --> Manifest --> CMake --> FetchContent
    VendorGuide --> VendorTool --> VendorLock
```

Sources: [3rdparty/CMakeLists.txt:83-107](), [3rdparty/vendor_sources.lock.yaml:1-15](), [3rdparty/vendor-sources.md:11-20]()

### Diagram: Developer-facing names and repository paths

```mermaid
flowchart LR
    Skills["Developer skills"]
    Agents["Developer agents"]
    Instructions["Shared agent instructions"]
    AgentDir[".claude/"]
    CodexDir[".codex/"]
    AgentsFile["AGENTS.md"]
    Scripts["Repository helper tooling"]
    VendorManager["scripts/vendor/manage.py"]
    Attribution["scripts/attribution/data/dependency_metadata.yml"]
    Skills --> AgentDir
    Agents --> CodexDir
    Instructions --> AgentsFile
    Scripts --> VendorManager
    Scripts --> Attribution
```

Sources: [.github/CODEOWNERS:80-86](), [AGENTS.md:1-17](), [3rdparty/vendor-sources.md:11-20](), [scripts/attribution/data/dependency_metadata.yml:1-8]()

---

## References to Child Pages

- For vendored Triton kernels and their maintenance workflow, see [Triton Kernels (Vendored)](#22.1).
- For `.claude/`, `.codex/`, and `AGENTS.md`, see [Claude Code Skills and Developer Agents](#22.2).
- For repository scripts and attribution tooling, see [Repository Scripts and Attribution Tooling](#22.3).

Sources: [.github/CODEOWNERS:80-86](), [AGENTS.md:1-17](), [3rdparty/vendor-sources.md:11-20]()

---

