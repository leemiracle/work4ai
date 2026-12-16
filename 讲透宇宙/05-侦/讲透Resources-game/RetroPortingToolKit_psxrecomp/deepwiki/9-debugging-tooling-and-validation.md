<!-- source: DeepWiki mcp.deepwiki.com · repo RetroPortingToolKit/psxrecomp · page 9 Debugging, Tooling and Validation · fetched 2026-11-16 -->

# Debugging, Tooling and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/RENDER_PASSES.md](docs/RENDER_PASSES.md)
- [docs/TCP_COMMANDS.md](docs/TCP_COMMANDS.md)
- [docs/internal/upstream/douglas-pr15-debug-client-parity.md](docs/internal/upstream/douglas-pr15-debug-client-parity.md)
- [runtime/include/render_pass.h](runtime/include/render_pass.h)
- [runtime/src/render_pass.c](runtime/src/render_pass.c)
- [runtime/tests/test_render_pass_abort.c](runtime/tests/test_render_pass_abort.c)
- [runtime/tests/test_render_pass_sandbox.c](runtime/tests/test_render_pass_sandbox.c)
- [tools/debug_client.py](tools/debug_client.py)
- [tools/kernel_patch_ab.py](tools/kernel_patch_ab.py)
- [tools/kernel_patch_common.py](tools/kernel_patch_common.py)
- [tools/kernel_patch_diff.py](tools/kernel_patch_diff.py)

</details>



## Purpose and Scope

The debugging, tooling, and validation infrastructure of `psxrecomp` provides mechanisms for live machine inspection, cross-implementation divergence analysis, reference oracle parity testing, and automated test execution. This subsystem spans runtime debug daemons, command-line inspection clients, kernel patch analysis scripts, and regression test suites.

This is a parent page providing a high-level overview. For detailed specifications, consult the child pages linked below:
- [TCP Debug Server and Clients](#9.1)
- [Reference Oracles and Parity Testing](#9.2)
- [Test Suites and Test ROMs](#9.3)

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Native Debug Server"]
        B["Python Debug CLI"]
        C["Kernel Patch Diff"]
        D["Reference Oracle"]
    end
    subgraph "Code Entity Space"
        E["runtime/src/debug_server.c"]
        F["tools/debug_client.py"]
        G["tools/kernel_patch_diff.py"]
        H["runtime/src/beetle_debug_server.c"]
    end
    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: `docs/TCP_COMMANDS.md:1-30`, `tools/debug_client.py:1-60`, `tools/kernel_patch_diff.py:1-35`

---

## 9.1 TCP Debug Server and Clients

The native runtime embeds a TCP debug server listening on port `4370` that implements a JSON-over-newline protocol (`docs/TCP_COMMANDS.md:1-15`). External tooling such as `tools/debug_client.py` connects to this port to query CPU registers, read or write physical address space (`docs/TCP_COMMANDS.md:46-50`), capture VRAM frames, and control execution flow. 

Companion tools like `tools/kernel_patch_diff.py` leverage this inspection interface to evaluate runtime kernel modifications against statically generated dispatch tables (`tools/kernel_patch_diff.py:1-30`).

For detailed protocol specifications, command inventories, disassembly shims, and kernel patch analysis workflows, see [TCP Debug Server and Clients](#9.1).

Sources: `docs/TCP_COMMANDS.md:1-60`, `tools/debug_client.py:1-110`, `tools/kernel_patch_diff.py:1-70`

---

## 9.2 Reference Oracles and Parity Testing

To validate execution correctness against known-good PlayStation emulators, the framework integrates reference oracle hooks and protocol servers (`docs/TCP_COMMANDS.md:9-15`). By running identical inputs against both the recompiled runtime and a reference backend (such as Beetle/libretro), developers can perform automated divergence analysis, instruction cycle comparisons, and GPU frame capture parity checks.

Divergence hunt workflows use comparison utilities (`tools/debug_client.py:53-56`) to query both servers simultaneously and pinpoint memory or register state drift down to the exact instruction frame.

For details on reference core integration, hook patches, cycle comparison tooling, and accuracy metrics, see [Reference Oracles and Parity Testing](#9.2).

Sources: `docs/TCP_COMMANDS.md:10-25`, `tools/debug_client.py:50-60`

---

## 9.3 Test Suites and Test ROMs

Automated testing is divided between host-side unit tests in `runtime/tests/` and recompiler tests in `recompiler/tests/`, orchestrated via CMake and CTest. These suites cover runtime sandboxing modules (`runtime/tests/test_render_pass_sandbox.c:1-25`), exception safety limits (`runtime/tests/test_render_pass_abort.c:1-13`), and specific architectural corner cases.

Specialized conformance and cycle test ROMs execute directly inside the runtime to verify memory mapping behavior, timer scheduling accuracy, and interrupt responsiveness.

For complete coverage of test organization, fixture linking, guard tests, and test ROM specifications, see [Test Suites and Test ROMs](#9.3).

```mermaid
graph TD
    subgraph "Validation Space"
        A["Runtime Unit Tests"] --> B["runtime/tests/test_render_pass_sandbox.c"]
        A --> C["runtime/tests/test_render_pass_abort.c"]
        D["Recompiler Tests"] --> E["recompiler/tests/"]
        F["Test ROMs"] --> G["Conformance & Cycle Suites"]
    end
```
Sources: `runtime/tests/test_render_pass_abort.c:1-13`, `runtime/tests/test_render_pass_sandbox.c:1-25`

---

