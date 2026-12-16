<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/whisper.cpp · page 6 Development · fetched 2026-11-25 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/cmake/GitVars.cmake](ggml/cmake/GitVars.cmake)
- [ggml/cmake/ggml-config.cmake.in](ggml/cmake/ggml-config.cmake.in)
- [include/whisper.h](include/whisper.h)
- [models/for-tests-ggml-parakeet-tdt-bad-nfft0.bin](models/for-tests-ggml-parakeet-tdt-bad-nfft0.bin)
- [models/for-tests-silero-v6.2.0-ggml.bin](models/for-tests-silero-v6.2.0-ggml.bin)
- [models/generate-parakeet-test-model.py](models/generate-parakeet-test-model.py)
- [scripts/sync-ggml-am.sh](scripts/sync-ggml-am.sh)
- [scripts/sync-ggml.last](scripts/sync-ggml.last)
- [scripts/sync-ggml.sh](scripts/sync-ggml.sh)
- [src/parakeet-arch.h](src/parakeet-arch.h)
- [src/parakeet.cpp](src/parakeet.cpp)
- [src/whisper.cpp](src/whisper.cpp)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/test-parakeet.cpp](tests/test-parakeet.cpp)
- [tests/test-vad-full.cpp](tests/test-vad-full.cpp)
- [tests/test-vad.cpp](tests/test-vad.cpp)
- [tests/test-whisper-buffer-loader.cpp](tests/test-whisper-buffer-loader.cpp)
- [tests/test-whisper-lang-detect-abort.cpp](tests/test-whisper-lang-detect-abort.cpp)
- [tests/test-whisper-zero-samples.cpp](tests/test-whisper-zero-samples.cpp)

</details>



## Purpose and Scope

This document provides a high-level overview of development workflows for `whisper.cpp`, focusing on environment setup, GGML library synchronization, testing strategies, and build configuration management. For deep technical details on upstream patch workflows, see [GGML Synchronization](#6.1). For comprehensive documentation on unit tests, accuracy harnesses, and benchmarking tools, see [Testing and Benchmarking](#6.2).

**Sources:** [scripts/sync-ggml-am.sh:1-15](), [tests/run-tests.sh:1-22]().

## Repository Structure

`whisper.cpp` maintains a structured source tree that separates the core speech recognition engine, the vendored GGML computation library, application examples, and test suites:

### Repository Source Tree Architecture
```mermaid
graph TB
    Root["whisper.cpp/"]
    
    Root --> Src["src/<br/>src/whisper.cpp<br/>src/parakeet.cpp"]
    Root --> GGML["ggml/<br/>ggml/CMakeLists.txt<br/>ggml/include/ggml.h"]
    Root --> Examples["examples/<br/>examples/common.cpp<br/>examples/whisper-cli/"]
    Root --> Scripts["scripts/<br/>scripts/sync-ggml-am.sh<br/>scripts/sync-ggml.last"]
    Root --> Tests["tests/<br/>tests/CMakeLists.txt<br/>tests/test-vad-full.cpp"]
    
    Scripts --> SyncAM["sync-ggml-am.sh<br/>Git patch sync"]
    Scripts --> SyncLast["sync-ggml.last<br/>Commit tracking"]
    
    Tests --> RunTests["run-tests.sh<br/>Audio transcription tests"]
```
**Sources:** [scripts/sync-ggml-am.sh:1-15](), [scripts/sync-ggml.last:1](), [tests/CMakeLists.txt:1-156](), [src/whisper.cpp:1-10](), [src/parakeet.cpp:1-8]().

## GGML Synchronization

`whisper.cpp` vendors a copy of the GGML tensor library in the `ggml/` subdirectory [scripts/sync-ggml-am.sh:16](). Because GGML is developed upstream independently, maintainers periodically synchronize updates using automated patch scripts.

Two primary scripts drive this synchronization process: `scripts/sync-ggml-am.sh` (which applies upstream commits as git patches while preserving history) [scripts/sync-ggml-am.sh:1-152]() and `scripts/sync-ggml.sh` (which performs a direct file copy) [scripts/sync-ggml.sh:1-21](). The tracking state is maintained via `scripts/sync-ggml.last`, which stores the last synchronized upstream commit hash [scripts/sync-ggml.last:1]().

For detailed instructions on running patch workflows, resolving merge conflicts, and handling commit mapping, see [GGML Synchronization](#6.1).

### GGML Upstream Synchronization Workflow
```mermaid
graph LR
    UpstreamGGML["Upstream GGML Repository"]
    SyncLast["scripts/sync-ggml.last"]
    GeneratePatch["scripts/sync-ggml-am.sh"]
    TransformPaths["sed Path Rewriting"]
    ApplyPatch["git am Execution"]
    WhisperRepo["whisper.cpp ggml/"]
    
    SyncLast -->|"Read last hash"| GeneratePatch
    UpstreamGGML -->|"git log --oneline"| GeneratePatch
    GeneratePatch -->|"git format-patch"| TransformPaths
    TransformPaths -->|"Rewritten patch"| ApplyPatch
    ApplyPatch -->|"Update files"| WhisperRepo
    ApplyPatch -->|"Write commit hash"| SyncLast
```
**Sources:** [scripts/sync-ggml-am.sh:1-152](), [scripts/sync-ggml.last:1](), [scripts/sync-ggml.sh:1-21]().

## Testing and Benchmarking

The testing infrastructure validates core speech recognition accuracy, voice activity detection (`VAD`), model loaders, and alternative architectures like Parakeet [tests/CMakeLists.txt:106-150](). Integration harnesses process reference audio samples and compare outputs against expected transcriptions, utilizing target definitions like `tests/test-vad-full.cpp` [tests/test-vad-full.cpp:1-87]() and `tests/test-parakeet.cpp` [tests/test-parakeet.cpp:1-126]().

Additionally, benchmarking utilities measure encoder/decoder latencies and memory throughput across hardware backends. For complete documentation on unit test targets [tests/CMakeLists.txt:91-150](), VAD integration tests [tests/test-vad-full.cpp:1-87](), accuracy harnesses, and benchmarking scripts, see [Testing and Benchmarking](#6.2).

**Sources:** [tests/CMakeLists.txt:91-150](), [tests/test-vad-full.cpp:1-87](), [tests/test-parakeet.cpp:1-126]().

## Build Configuration Management

The build system relies on CMake [tests/CMakeLists.txt:1-2]() and integrates tightly with GGML's configuration templates. Package configuration files like `ggml/cmake/ggml-config.cmake.in` handle backend discovery and dependency resolution for hardware accelerators [ggml/cmake/ggml-config.cmake.in:1-181](). Furthermore, versioning scripts extract git commit hashes and timestamps to embed metadata into compiled binaries.

**Sources:** [tests/CMakeLists.txt:1-2](), [ggml/cmake/ggml-config.cmake.in:1-181]().

---

