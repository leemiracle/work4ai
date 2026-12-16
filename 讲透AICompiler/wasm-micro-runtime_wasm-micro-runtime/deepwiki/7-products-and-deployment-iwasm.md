<!-- source: DeepWiki mcp.deepwiki.com · repo wasm-micro-runtime/wasm-micro-runtime · page 7 Products and Deployment (iwasm) · fetched 2026-11-17 -->

# Products and Deployment (iwasm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/install_sgx_for_applicaiton_developer.sh](ci/install_sgx_for_applicaiton_developer.sh)
- [product-mini/platforms/linux-sgx/CMakeLists.txt](product-mini/platforms/linux-sgx/CMakeLists.txt)
- [product-mini/platforms/linux-sgx/enclave-sample/App/App.cpp](product-mini/platforms/linux-sgx/enclave-sample/App/App.cpp)
- [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.config.xml](product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.config.xml)
- [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.cpp](product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.cpp)
- [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.edl](product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.edl)
- [product-mini/platforms/linux-sgx/enclave-sample/Makefile](product-mini/platforms/linux-sgx/enclave-sample/Makefile)
- [product-mini/platforms/posix/main.c](product-mini/platforms/posix/main.c)
- [product-mini/platforms/windows/main.c](product-mini/platforms/windows/main.c)

</details>



## Purpose and Scope

The `product-mini` directory houses the reference runtime binary for WAMR, known as **`iwasm`**. It provides a lightweight, embeddable execution environment across various operating systems, real-time operating systems (RTOS), and trusted execution environments (TEE). This page offers a high-level overview of `iwasm` binaries, multi-platform deployments, and packaging SDKs. 

For comprehensive technical details, implementation mechanics, and usage instructions, refer to the respective child pages linked below.

Sources: [product-mini/platforms/posix/main.c:1-30](), [product-mini/platforms/linux-sgx/CMakeLists.txt:1-25]()

---

```mermaid
graph TD
    sub5["Product Deployment Space"]
    sub5 --> iwasmPosix["POSIX / Windows iwasm"]
    sub5 --> iwasmZephyr["Zephyr Integration"]
    sub5 --> iwasmSgx["Linux SGX Enclave iwasm"]
    sub5 --> wamrSdk["wamr-sdk & Extensions"]

    iwasmPosix --> CodePosix["product-mini/platforms/posix/main.c"]
    iwasmZephyr --> CodeZephyr["product-mini/platforms/zephyr/"]
    iwasmSgx --> CodeSgx["product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.cpp"]
    wamrSdk --> CodeSdk["wamr-sdk/"]

    classDef default fill:#f9f,stroke:#333,stroke-width:2px;
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for WAMR products and deployment targets.*

Sources: [product-mini/platforms/posix/main.c:1-30](), [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.cpp:36-56]()

---

## 7.1. iwasm CLI on POSIX/Windows

The `iwasm` command-line interface (CLI) acts as the primary standalone execution vehicle for WAMR on POSIX-compliant operating systems and Windows. It handles argument parsing, runtime initialization, running mode configuration (interpreter, fast JIT, LLVM JIT, multi-tier JIT), WASI capability setup, and module execution.

```mermaid
graph TD
    CLI["User Command iwasm"] --> ParseArgs["posix/main.c:print_help"]
    ParseArgs --> InitRuntime["wasm_runtime_init"]
    InitRuntime --> LoadModule["wasm_runtime_load"]
    LoadModule --> Instantiate["wasm_runtime_instantiate"]
    Instantiate --> Exec["wasm_application_execute_main / func"]

    Sources["Sources: product-mini/platforms/posix/main.c:31-142"]
```
*Diagram 2: Execution pipeline of the POSIX `iwasm` binary.*

For complete documentation on command-line options, WASI configuration parameters, running mode flags, and REPL execution, see [iwasm CLI on POSIX/Windows](#7.1).

Sources: [product-mini/platforms/posix/main.c:31-142](), [product-mini/platforms/windows/main.c:23-89]()

---

## 7.2. Zephyr Product Integration

WAMR integrates tightly with the Zephyr RTOS, providing low-footprint WebAssembly execution on microcontroller units (MCUs). The integration includes sample applications (`simple`, `simple-http`, `simple-file`), user-mode library support, automated `build_and_run` scripts, and Zephyr-specific test suites.

For implementation guides, sample configuration files, and memory footprint tuning on Zephyr, see [Zephyr Product Integration](#7.2).

Sources: [product-mini/platforms/linux-sgx/CMakeLists.txt:1-50]()

---

## 7.3. wamr-sdk and wamr-wasi-extensions

To facilitate application development for WAMR, `wamr-sdk` provides a complete sysroot supporting `libc-builtin` and `libc-wasi` workloads. Additionally, `wamr-wasi-extensions` packages extended WASI APIs and custom host libraries, enabling WebAssembly applications to interact seamlessly with advanced platform peripherals and extension modules.

For details on setting up the toolchain sysroot and packaging custom extensions, see [wamr-sdk and wamr-wasi-extensions](#7.3).

Sources: [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.cpp:36-77]()

---

## Linux SGX Secure Enclave Deployment

In addition to standard POSIX and RTOS environments, `iwasm` supports Intel Software Guard Extensions (`linux-sgx`), allowing WebAssembly modules to execute inside a protected secure enclave. 

```mermaid
graph TD
    App["App.cpp (Untrusted Host)"] -->|"ECALL ecall_handle_command"| Enclave["Enclave.cpp (Trusted Execution)"]
    Enclave -->|"wasm_runtime_instantiate"| Runtime["WAMR vmlib Core"]
    Enclave -->|"OCALL ocall_print"| App

    Sources["Sources: product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.cpp:36-56"]
```
*Diagram 3: SGX Enclave architecture bridge for `iwasm`.*

The SGX product integration splits execution between an untrusted host loader (`App.cpp`) and a trusted enclave container (`Enclave.cpp`) which manages secure handle tables (`EnclaveModule`, `InstanceTableEntry`) and communicates via ECALLs and OCALLs defined in `Enclave.edl`.

Sources: [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.cpp:36-95](), [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.edl:22-35]()

---

