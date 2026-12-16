<!-- source: DeepWiki mcp.deepwiki.com · repo beehive-lab/mambo · page 6 Testing · fetched 2026-11-16 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/hw_div.S](test/hw_div.S)
- [test/makefile](test/makefile)
- [test/mmap_munmap.c](test/mmap_munmap.c)
- [test/mprotect_exec.c](test/mprotect_exec.c)
- [test/self_modifying.c](test/self_modifying.c)
- [test/signals.S](test/signals.S)
- [test/signals.c](test/signals.c)

</details>



## Purpose and Scope

MAMBO includes a regression test suite located under the `test/` directory to validate the correctness of its dynamic binary modification engine across various architectures (A32, T32, and A64). The test suite ensures robust handling of OS interactions, memory permissions, self-modifying code, and specialized instruction sequences. 

This page provides a high-level overview of the regression testing framework and build targets defined in `test/makefile:1-37`(). For detailed technical breakdowns of specific test categories, see the child pages:
- [Runtime Behaviour Tests](#6.1)
- [Instruction-level Tests](#6.2)

---

## Test Suite Architecture and Build Targets

The test suite is structured around a central Makefile [test/makefile:1-36]() that detects the host architecture and compiles portable tests alongside architecture-specific modules using PIE encoders and decoders (`pie/`).

```mermaid
---
title: "Test Suite Build and Execution Flow"
---
graph TD
  Makefile["test/makefile"] -->|Portable Targets| SignalsSource["test/signals.c"]
  Makefile -->|Portable Targets| SignalsAsm["test/signals.S"]
  Makefile -->|Portable Targets| MmapSource["test/mmap_munmap.c"]
  Makefile -->|Portable Targets| MprotectSource["test/mprotect_exec.c"]
  Makefile -->|AArch32 Target| HwDiv["test/hw_div.S"]
  SignalsSource -->|Builds| ExecSignals["signals"]
  MmapSource -->|Builds| ExecMmap["mmap_munmap"]
  HwDiv -->|Builds| ExecDiv["hw_div"]
```
Sources: `test/makefile:1-37`(), `test/signals.c:20-50`(), `test/mmap_munmap.c:20-30`(), `test/hw_div.S:25-35`()

The core build rules categorize tests into portable subsets (`mmap_munmap`, `mprotect_exec`, `self_modifying`, `signals`, `load_store`) and architecture-specific extensions such as `hw_div` for AArch32 [test/makefile:17-23]().

---

## 6.1 Runtime Behaviour Tests

Runtime behaviour tests evaluate how MAMBO handles asynchronous events, system call notifications, and dynamic memory alterations. These tests cover signal delivery under heavy code cache churn, virtual memory protection shifts (`mprotect`), and code cache invalidation triggered by self-modifying code (`test/self_modifying.c:1-114`()).

```mermaid
---
title: "Signal Handling Test Interaction"
---
graph TD
  Main["test/signals.c:main"] -->|Registers Handler| Sigaction["sigaction()"]
  Thread["test/signals.c:signal_parent"] -->|Sends TGKIL| Kernel["Linux Kernel"]
  Kernel -->|Delivers SIGRTMIN| SignalHandler["test/signals.c:sigusr_handler"]
  AsmLoops["test/signals.S:test_cbz"] -->|Executes Instructions| CodeCache["Code Cache Validation"]
```
Sources: `test/signals.c:113-140`(), `test/signals.c:98-111`(), `test/signals.S:24-42`()

For in-depth analysis of signal dispatchers, self-modifying code handlers, memory mapping checks (`test/mmap_munmap.c:1-69`()), and execution guard checks (`test/mprotect_exec.c:1-73`()), see [Runtime Behaviour Tests](#6.1).

---

## 6.2 Instruction-level Tests

Instruction-level tests focus on verifying correct translation and execution of complex memory access patterns, load/store pairs, and architecture-specific extensions (such as ARMv8.1/v8.2 atomic instructions). These tests reside under `test/arm_insts` and utilize custom test harnesses to validate individual instruction semantics within and outside the code cache.

For details on instruction translation coverage and test implementations, see [Instruction-level Tests](#6.2).

---

