<!-- source: DeepWiki mcp.deepwiki.com · repo JingMatrix/Vector · page 6 dex2oat Wrapper · fetched 2026-11-16 -->

# dex2oat Wrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/src/main/kotlin/org/matrix/vector/daemon/Cli.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/Cli.kt)
- [daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt](daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt)
- [dex2oat/README.md](dex2oat/README.md)
- [dex2oat/src/main/cpp/CMakeLists.txt](dex2oat/src/main/cpp/CMakeLists.txt)
- [dex2oat/src/main/cpp/dex2oat.cpp](dex2oat/src/main/cpp/dex2oat.cpp)
- [dex2oat/src/main/cpp/include/logging.h](dex2oat/src/main/cpp/include/logging.h)
- [dex2oat/src/main/cpp/include/oat.h](dex2oat/src/main/cpp/include/oat.h)
- [dex2oat/src/main/cpp/oat_hook.cpp](dex2oat/src/main/cpp/oat_hook.cpp)

</details>



The `dex2oat/` Gradle module provides a specialized instrumentation suite for the Android `dex2oat` (Ahead-of-Time compiler) binary [dex2oat/README.md:1-3](). Its primary purpose is to intercept the ART compilation process to force specific compiler behaviors—specifically suppressing method inlining—and transparently spoof the resulting OAT metadata to hide the presence of the wrapper from the system [dex2oat/README.md:3]().

This page serves as a high-level overview of the dex2oat interception architecture. For detailed technical implementation, refer to the child pages:
- For hook implementation and OAT structure manipulation, see [oat_hook and OAT Internals](#6.1).
- For daemon binding, socket protocols, and wrapper packaging, see [Wrapper Deployment and Socket Protocol](#6.2).

## Architecture Overview

The wrapper architecture splits functionality across a daemon coordinator, an intercepted executable wrapper, and a preloaded hook library.

```mermaid
graph TD
    subgraph "Daemon Subsystem"
        A["org.matrix.vector.daemon.env.Dex2OatServer"]
    end
    subgraph "Interception Layer"
        B["dex2oat/src/main/cpp/dex2oat.cpp"]
        C["dex2oat/src/main/cpp/oat_hook.cpp"]
    end
    A -- "SCM_RIGHTS FD Passing via Abstract Socket" --> B
    B -- "LD_PRELOAD" --> C
    B -- "execve via linker" --> D["Original dex2oat Binary"]
```
Sources: [dex2oat/src/main/cpp/dex2oat.cpp:111-222](), [daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt:29-155](), [dex2oat/README.md:9-12]()

## Sub-Topics and Child Pages

### OAT Internals and Metadata Spoofing

The compilation wrapper appends `--inline-max-code-units=0` to force methods to remain discrete, avoiding inlining optimizations that would prevent runtime hooking [dex2oat/README.md:13-17](). Because this flag and wrapper execution paths alter the generated binary's `dex2oat-cmdline` key-value store, `liboat_hook.so` intercepts ART header methods (`art::OatHeader::GetKeyValueStore` or checksum computation) via **LSPlt** to sanitize the OAT metadata in-place [dex2oat/src/main/cpp/oat_hook.cpp:22-193](), [dex2oat/README.md:31-37]().

For detailed analysis of PLT hooking, header structures in `include/oat.h`, and version-specific hooking logic, see [oat_hook and OAT Internals](#6.1).

Sources: [dex2oat/src/main/cpp/oat_hook.cpp:22-193](), [dex2oat/src/main/cpp/include/oat.h:32-108](), [dex2oat/README.md:31-37]()

### Wrapper Deployment and Socket Protocol

The root daemon (`VectorDaemon`) mounts the custom wrapper binaries over the system `/apex` `dex2oat` paths using loop mounts or bind mounts [daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt:124-190](). When invoked, `dex2oat.cpp` connects to an abstract Unix domain socket handled by `Dex2OatServer`, requesting file descriptors for both the stock binary and the hook library via `SCM_RIGHTS` [dex2oat/src/main/cpp/dex2oat.cpp:111-148]().

For detailed coverage of SELinux context labeling (`setSockCreateContext`), file descriptor passing protocols, and Gradle packaging (`dex2oat/build.gradle.kts`), see [Wrapper Deployment and Socket Protocol](#6.2).

Sources: [dex2oat/src/main/cpp/dex2oat.cpp:111-148](), [daemon/src/main/kotlin/org/matrix/vector/daemon/env/Dex2OatServer.kt:29-155]()

---

