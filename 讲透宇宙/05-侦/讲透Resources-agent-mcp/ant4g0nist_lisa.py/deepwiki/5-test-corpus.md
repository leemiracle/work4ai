<!-- source: DeepWiki mcp.deepwiki.com · repo ant4g0nist/lisa.py · page 5 Test Corpus · fetched 2026-11-16 -->

# Test Corpus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/Makefile](tests/Makefile)
- [tests/abort.c](tests/abort.c)

</details>



## Purpose and Scope

The `tests/` directory serves as the test corpus and validation suite for `lisa.py`, specifically targeting the exploitability classification engine and debugging extensions. It contains a collection of intentional crash programs written in C, C++, and Objective-C that simulate diverse vulnerability types, memory corruption patterns, and execution anomalies. These programs allow developers to test how LLDB and `lisa.py` classify crashes, handle signals, and evaluate register states.

Sources: `tests/Makefile:1-54`, `tests/abort.c:1-4`

---

## 5.1 Crash Case Programs

The test corpus categorizes intentional failures into distinct failure domains to ensure robust coverage of the `exploitable` command heuristics. These include memory access violations (`crashread`, `crashwrite`, `crashexec`, `nullderef`, `invalid_address_64`), arithmetic exceptions (`divzero`), control flow violations (`bad_func_call`, `illegalinstruction`, `badsyscall`), heap and stack corruptions (`malloc_abort`, `fastMalloc`, `stack_buffer_overflow`, `uninit_heap`, `variable_length_stack_buffer`, `recursion`), language-specific runtimes (`objc_crash`, `cpp_crash`, `null_objc_msgSend`, `cfrelease_null`), and safe execution baselines (`nocrash`).

```mermaid
graph TD
    A["TestCorpusDirectory"] --> B["MemoryAccessTests"]
    A --> C["ControlFlowTests"]
    A --> D["HeapStackTests"]
    A --> E["LanguageRuntimeTests"]
    B --> F["tests/crashread.c"]
    B --> G["tests/crashwrite.c"]
    C --> H["tests/bad_func_call.c"]
    C --> I["tests/illegalinstruction.c"]
    D --> J["tests/stack_buffer_overflow.c"]
    D --> K["tests/malloc_abort.c"]
    E --> L["tests/objc_crash.m"]
    E --> M["tests/cpp_crash.cpp"]
```
Sources: `tests/Makefile:3-27`

For detailed breakdowns of each category and individual sample files, see [Crash Case Programs](#5.1).

---

## 5.2 Building and Running Tests

To manage the compilation of disparate source files into executable test cases, `tests/` relies on a centralized build and verification script. The build rules compile every sample source file using `clang`, outputting binaries into a local `binaries/` directory.

```mermaid
graph TD
    A["MakefileBuildWorkflow"] --> B["tests/Makefile"]
    B -->|clang compilation| C["binaries/aborted"]
    B -->|clang compilation| D["binaries/crashread"]
    B -->|clang compilation| E["binaries/stack_buffer_overflow"]
    C --> F["LLDBExploitabilityAnalysis"]
    D --> F
    E --> F
```
Sources: `tests/Makefile:1-54`, `tests/abort.c:1-4`

For full details on Makefile targets, test runners, and manual verification workflows, see [Building and Running Tests](#5.2).

---

