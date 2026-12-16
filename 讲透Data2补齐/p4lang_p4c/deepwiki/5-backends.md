<!-- source: DeepWiki mcp.deepwiki.com · repo p4lang/p4c · page 5 Backends · fetched 2026-11-22 -->

# Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [backends/bmv2/CMakeLists.txt](backends/bmv2/CMakeLists.txt)
- [backends/bmv2/bmv2stf.py](backends/bmv2/bmv2stf.py)
- [backends/bmv2/run-bmv2-ptf-test.py](backends/bmv2/run-bmv2-ptf-test.py)
- [backends/bmv2/run-bmv2-test.py](backends/bmv2/run-bmv2-test.py)
- [backends/dpdk/DPDK_context_schema.json](backends/dpdk/DPDK_context_schema.json)
- [backends/dpdk/DpdkXfail.cmake](backends/dpdk/DpdkXfail.cmake)
- [backends/dpdk/backend.cpp](backends/dpdk/backend.cpp)
- [backends/dpdk/backend.h](backends/dpdk/backend.h)
- [backends/dpdk/constants.h](backends/dpdk/constants.h)
- [backends/dpdk/control-plane/bfruntime_arch_handler.h](backends/dpdk/control-plane/bfruntime_arch_handler.h)
- [backends/dpdk/dbprint-dpdk.cpp](backends/dpdk/dbprint-dpdk.cpp)
- [backends/dpdk/dpdk.def](backends/dpdk/dpdk.def)
- [backends/dpdk/dpdkArch.cpp](backends/dpdk/dpdkArch.cpp)
- [backends/dpdk/dpdkArch.h](backends/dpdk/dpdkArch.h)
- [backends/dpdk/dpdkCheckExternInvocation.h](backends/dpdk/dpdkCheckExternInvocation.h)
- [backends/dpdk/dpdkContext.cpp](backends/dpdk/dpdkContext.cpp)
- [backends/dpdk/dpdkContext.h](backends/dpdk/dpdkContext.h)
- [backends/dpdk/dpdkHelpers.cpp](backends/dpdk/dpdkHelpers.cpp)
- [backends/dpdk/dpdkHelpers.h](backends/dpdk/dpdkHelpers.h)
- [backends/dpdk/dpdkProgram.cpp](backends/dpdk/dpdkProgram.cpp)
- [backends/dpdk/dpdkProgram.h](backends/dpdk/dpdkProgram.h)
- [backends/dpdk/dpdkProgramStructure.h](backends/dpdk/dpdkProgramStructure.h)
- [backends/dpdk/main.cpp](backends/dpdk/main.cpp)
- [backends/dpdk/midend.h](backends/dpdk/midend.h)
- [backends/dpdk/options.h](backends/dpdk/options.h)
- [backends/dpdk/spec.cpp](backends/dpdk/spec.cpp)
- [backends/dpdk/version.h.cmake](backends/dpdk/version.h.cmake)
- [backends/ebpf/CMakeLists.txt](backends/ebpf/CMakeLists.txt)
- [backends/ebpf/build_libbpf](backends/ebpf/build_libbpf)
- [backends/ebpf/codeGen.cpp](backends/ebpf/codeGen.cpp)
- [backends/ebpf/codeGen.h](backends/ebpf/codeGen.h)
- [backends/ebpf/ebpfBackend.cpp](backends/ebpf/ebpfBackend.cpp)
- [backends/ebpf/ebpfControl.cpp](backends/ebpf/ebpfControl.cpp)
- [backends/ebpf/ebpfControl.h](backends/ebpf/ebpfControl.h)
- [backends/ebpf/ebpfDeparser.cpp](backends/ebpf/ebpfDeparser.cpp)
- [backends/ebpf/ebpfDeparser.h](backends/ebpf/ebpfDeparser.h)
- [backends/ebpf/ebpfObject.h](backends/ebpf/ebpfObject.h)
- [backends/ebpf/ebpfParser.cpp](backends/ebpf/ebpfParser.cpp)
- [backends/ebpf/ebpfParser.h](backends/ebpf/ebpfParser.h)
- [backends/ebpf/ebpfProgram.cpp](backends/ebpf/ebpfProgram.cpp)
- [backends/ebpf/ebpfProgram.h](backends/ebpf/ebpfProgram.h)
- [backends/ebpf/ebpfTable.cpp](backends/ebpf/ebpfTable.cpp)
- [backends/ebpf/ebpfTable.h](backends/ebpf/ebpfTable.h)
- [backends/ebpf/ebpfType.cpp](backends/ebpf/ebpfType.cpp)
- [backends/ebpf/ebpfType.h](backends/ebpf/ebpfType.h)
- [backends/ebpf/psa/ebpfPsaDeparser.cpp](backends/ebpf/psa/ebpfPsaDeparser.cpp)
- [backends/ebpf/psa/ebpfPsaDeparser.h](backends/ebpf/psa/ebpfPsaDeparser.h)
- [backends/ebpf/psa/ebpfPsaGen.h](backends/ebpf/psa/ebpfPsaGen.h)
- [backends/ebpf/psa/ebpfPsaParser.cpp](backends/ebpf/psa/ebpfPsaParser.cpp)
- [backends/ebpf/psa/ebpfPsaParser.h](backends/ebpf/psa/ebpfPsaParser.h)
- [backends/ebpf/psa/externs/ebpfPsaChecksum.cpp](backends/ebpf/psa/externs/ebpfPsaChecksum.cpp)
- [backends/ebpf/psa/externs/ebpfPsaChecksum.h](backends/ebpf/psa/externs/ebpfPsaChecksum.h)
- [backends/ebpf/psa/externs/ebpfPsaHashAlgorithm.cpp](backends/ebpf/psa/externs/ebpfPsaHashAlgorithm.cpp)
- [backends/ebpf/psa/externs/ebpfPsaHashAlgorithm.h](backends/ebpf/psa/externs/ebpfPsaHashAlgorithm.h)
- [backends/ebpf/run-ebpf-test.py](backends/ebpf/run-ebpf-test.py)
- [backends/ebpf/runtime/.gitignore](backends/ebpf/runtime/.gitignore)
- [backends/ebpf/runtime/contrib/.gitignore](backends/ebpf/runtime/contrib/.gitignore)
- [backends/ebpf/target.cpp](backends/ebpf/target.cpp)
- [backends/ebpf/target.h](backends/ebpf/target.h)
- [backends/ebpf/targets/bcc_target.py](backends/ebpf/targets/bcc_target.py)
- [backends/ebpf/targets/ebpfenv.py](backends/ebpf/targets/ebpfenv.py)
- [backends/ebpf/targets/ebpfstf.py](backends/ebpf/targets/ebpfstf.py)
- [backends/ebpf/targets/kernel_target.py](backends/ebpf/targets/kernel_target.py)
- [backends/ebpf/targets/target.py](backends/ebpf/targets/target.py)
- [backends/ebpf/targets/test_target.py](backends/ebpf/targets/test_target.py)
- [backends/ebpf/tests/p4testdata/conditional-emit.p4](backends/ebpf/tests/p4testdata/conditional-emit.p4)
- [backends/ebpf/tests/p4testdata/hash-wide-field.p4](backends/ebpf/tests/p4testdata/hash-wide-field.p4)
- [backends/ebpf/tests/p4testdata/internet-checksum.p4](backends/ebpf/tests/p4testdata/internet-checksum.p4)
- [backends/ebpf/tests/p4testdata/verify.p4](backends/ebpf/tests/p4testdata/verify.p4)
- [backends/ebpf/tests/ptf/checksum.py](backends/ebpf/tests/ptf/checksum.py)
- [backends/graphs/CMakeLists.txt](backends/graphs/CMakeLists.txt)
- [backends/p4test/CMakeLists.txt](backends/p4test/CMakeLists.txt)
- [backends/p4test/run-p4-sample.py](backends/p4test/run-p4-sample.py)
- [backends/p4tools/modules/testgen/targets/ebpf/test/EBPFXfail.cmake](backends/p4tools/modules/testgen/targets/ebpf/test/EBPFXfail.cmake)
- [backends/ubpf/targets/ubpf_target.py](backends/ubpf/targets/ubpf_target.py)
- [cmake/Linters.cmake](cmake/Linters.cmake)
- [cmake/P4CUtils.cmake](cmake/P4CUtils.cmake)
- [testdata/p4_16_samples/v1model-special-ops-bmv2.stf](testdata/p4_16_samples/v1model-special-ops-bmv2.stf)
- [testdata/p4_16_samples/verify_ebpf.p4](testdata/p4_16_samples/verify_ebpf.p4)
- [testdata/p4_16_samples_outputs/pna-add-on-miss.p4.spec](testdata/p4_16_samples_outputs/pna-add-on-miss.p4.spec)
- [testdata/p4_16_samples_outputs/pna-dpdk-parser-state-err.p4.spec](testdata/p4_16_samples_outputs/pna-dpdk-parser-state-err.p4.spec)
- [testdata/p4_16_samples_outputs/pna-dpdk-table-key-use-annon.p4.spec](testdata/p4_16_samples_outputs/pna-dpdk-table-key-use-annon.p4.spec)
- [testdata/p4_16_samples_outputs/pna-example-tcp-connection-tracking.p4.spec](testdata/p4_16_samples_outputs/pna-example-tcp-connection-tracking.p4.spec)
- [testdata/p4_16_samples_outputs/pna-example-template.p4.spec](testdata/p4_16_samples_outputs/pna-example-template.p4.spec)
- [testdata/p4_16_samples_outputs/pna-mux-dismantle.p4.spec](testdata/p4_16_samples_outputs/pna-mux-dismantle.p4.spec)
- [testdata/p4_16_samples_outputs/psa-example-incremental-checksum.p4.spec](testdata/p4_16_samples_outputs/psa-example-incremental-checksum.p4.spec)
- [tools/testutils.py](tools/testutils.py)

</details>





## Introduction

Backends in the P4C compiler translate the Intermediate Representation (IR) produced by the frontend and midend into target-specific code or configuration artifacts. Each backend implementation focuses on a distinct execution environment or hardware target, enabling modular and extensible support for multiple platforms.

The backends consume an `IR::ToplevelBlock`—a fully elaborated and typed representation of the P4 program's instantiated architecture. They then convert this abstract, architecture-neutral form into native target artifacts such as JSON files, eBPF C code, DPDK assembly specifications, or eBPF programs integrated with Linux traffic control utilities.

## Backend Architecture

The basic flow from the P4 compiler IR to backend executables and their outputs is illustrated below:

```mermaid
flowchart TD
    TLB["IR::ToplevelBlock"] --> p4c-bm2-ss["p4c-bm2-ss<br/>(v1model)"]
    TLB --> p4c-bm2-psa["p4c-bm2-psa<br/>(PSA)"]
    TLB --> p4c-bm2-pna["p4c-bm2-pna<br/>(PNA)"]
    TLB --> p4c-ebpf["p4c-ebpf<br/>(kernel/BCC/test)"]
    TLB --> p4c-dpdk["p4c-dpdk<br/>(PNA/PSA)"]
    TLB --> p4c-pna-p4tc["p4c-pna-p4tc<br/>(Linux TC)"]
    TLB --> p4test["p4test"]
    TLB --> p4c-graphs["p4c-graphs"]
    
    p4c-bm2-ss --> BMV2JSON["BMv2 JSON<br/>+ P4Runtime P4Info"]
    p4c-bm2-psa --> BMV2JSON
    p4c-bm2-pna --> BMV2JSON
    p4c-ebpf --> EBPFC["eBPF C Code<br/>+ Headers"]
    p4c-dpdk --> DPDKSpec[".spec File<br/>+ context.json"]
    p4c-pna-p4tc --> TCEBPF["TC eBPF<br/>+ Templates"]
    p4test --> IR["Validated IR"]
    p4c-graphs --> DOT["Graphviz DOT"]
```

This diagram maps compiler artifacts:
- **IR::ToplevelBlock** is the central input from the frontend/midend phases.
- Backend executables consume it and emit artifact files.
- These artifacts are consumed by target runtime systems or further tools.

Sources: [backends/bmv2/CMakeLists.txt:96-110](), [backends/ebpf/CMakeLists.txt:116-118](), [backends/dpdk/backend.cpp:39-116](), [backends/p4test/CMakeLists.txt:21-37]()

## Backend Components

The main backend implementations, their primary executables, and key components are summarized in the table below:

| Backend | Executable | Backend Class | Main Output | Test Driver |
|---------|------------|---------------|-------------|-------------|
| BMv2 (Behavioral Model v2) | `p4c-bm2-ss`, `p4c-bm2-psa`, `p4c-bm2-pna` | `BMV2::Backend` | JSON configuration for BMv2 | `run-bmv2-test.py` |
| eBPF (Linux eBPF) | `p4c-ebpf` | `EBPF::EBPFBackend` | eBPF C code and headers | `run-ebpf-test.py` |
| DPDK (Intel Data Plane Development Kit) | `p4c-dpdk` | `DPDK::DpdkBackend` | `.spec` assembly file + context JSON | `run-dpdk-test.py` |
| P4TC (Linux Traffic Control) | `p4c-pna-p4tc` | `P4TC::P4TCBackend` | eBPF for TC + iproute2 integration | `run-p4tc-test.py` |
| p4test (Validation & Testing) | `p4test` | `p4test` backend | Validated IR output | `run-p4-sample.py` |
| Graphs | `p4c-graphs` | Visualization backend | Graphviz DOT files | - |

All backends reside in `backends/` subdirectories specialized by target platform, and share common core utilities in `backends/common/`.

Sources: [backends/bmv2/CMakeLists.txt:16-89](), [backends/ebpf/CMakeLists.txt:43-119](), [backends/dpdk/backend.cpp:39-116](), [backends/p4test/CMakeLists.txt:11-46]()

---

## BMv2 Backend (#5.1)

The BMv2 backend generates JSON configuration files for the Behavioral Model version 2 (BMv2) software switch simulator. It supports three P4 architectures:

- **v1model** (simple_switch)
- **PSA** (psa_switch)
- **PNA** (pna_nic)

Each architecture variant is a separate executable (`p4c-bm2-ss`, `p4c-bm2-psa`, `p4c-bm2-pna`) but shares core JSON generation code.

### BMv2 Backend Pipeline

```mermaid
flowchart TB
    subgraph "BMv2 Backend Pipeline"
        TLB["IR::ToplevelBlock"] --> Backend["BMV2::Backend"]
        Backend --> JsonObjects["JsonObjects"]
        
        JsonObjects --> Headers["headers<br/>(JsonObjects::create_headers)"]
        JsonObjects --> Parsers["parsers<br/>(JsonObjects::create_parser)"]
        JsonObjects --> Deparsers["deparsers<br/>(JsonObjects::create_deparser)"]
        JsonObjects --> Actions["actions<br/>(JsonObjects::create_actions)"]
        JsonObjects --> Pipelines["pipelines<br/>(JsonObjects::create_pipelines)"]
        JsonObjects --> Tables["tables<br/>(ConvertTables)"]
        
        Headers --> JSON["BMv2 JSON"]
        Parsers --> JSON
        Deparsers --> JSON
        Actions --> JSON
        Pipelines --> JSON
        Tables --> JSON
    end
    
    subgraph "Testing"
        JSON --> RunBMV2["RunBMV2"]
        STF["STF File"] --> Bmv2StfParser["Bmv2StfParser"]
        Bmv2StfParser --> RunBMV2
        RunBMV2 --> simple_switch["simple_switch<br/>(BMv2 simulator)"]
        simple_switch --> PCAP["PCAP Output"]
    end
```

- The `JsonObjects` module builds JSON representations of headers, parsers, tables, actions, and pipelines conforming to BMv2 specification.
- Testing uses STF (Simple Test Format) files processed by `Bmv2StfParser` and executed against the `simple_switch` executable.

### Architecture Variants

- The **v1model** backend targets the original BMv2 architecture with standard_metadata and basic ingress/egress pipelines.
- The **PSA** variant supports the PSA architecture with corresponding metadata and externs.
- The **PNA** variant targets the PNA NIC architecture with specialized program structures.

### Testing

BMv2 tests use STF-based tests run by `run-bmv2-test.py`, integrating the BMv2 behavioral model simulator and verifying packet input/output.

Sources: [backends/bmv2/CMakeLists.txt:16-110](), [backends/bmv2/common/JsonObjects.cpp:50-100](), [backends/bmv2/bmv2stf.py:1-926](), [backends/bmv2/run-bmv2-test.py:1-220]()

For details, see [BMv2 Backend](#5.1).

---

## DPDK Backend (#5.3)

The DPDK backend generates a specialized assembly (`.spec`) file and runtime context JSON for Intel DPDK-based targets, primarily supporting PSA and PNA architectures.

### Compilation and Transformation Pipeline

```mermaid
flowchart TB
    subgraph "DPDK Backend Passes"
        TLB["IR::ToplevelBlock"] --> ParseDpdkArch["ParseDpdkArchitecture"]
        ParseDpdkArch --> DpdkProgramStructure["DpdkProgramStructure"]
        
        DpdkProgramStructure --> ConvertToDpdkArch["ConvertToDpdkArch"]
        ConvertToDpdkArch --> ByteAlignment["ByteAlignment"]
        ByteAlignment --> StatementUnroll["StatementUnroll"]
        StatementUnroll --> ConvertToDpdkProgram["ConvertToDpdkProgram"]
        
        ConvertToDpdkProgram --> DpdkAsmProgram["IR::DpdkAsmProgram"]
    end
    
    subgraph "Output Generation"
        DpdkAsmProgram --> toSpec["toSpec()"]
        DpdkAsmProgram --> DpdkContextGenerator["DpdkContextGenerator"]
        
        toSpec --> SpecFile[".spec File"]
        DpdkContextGenerator --> ContextJSON["context.json"]
    end
    
    subgraph "Assembly Optimization"
        DpdkAsmProgram --> ThreadJumps["ThreadJumps"]
        ThreadJumps --> RemoveRedundantLabel["RemoveRedundantLabel"]
        RemoveRedundantLabel --> RemoveLabelAfterLabel["RemoveLabelAfterLabel"]
        RemoveLabelAfterLabel --> OptimizedSpec["Optimized .spec"]
    end
```

- **ConvertToDpdkArch** rewrites PSA control and parser signatures to a simplified form expected by the DPDK backend.
- The **ByteAlignment** pass merges and aligns header fields to 8-bit boundaries for DPDK hardware constraints.
- **StatementUnroll** flattens complex expressions and statements suitable for the DPDK assembly model.
- **ConvertToDpdkProgram** collects all parts into an `IR::DpdkAsmProgram` IR node representing the assembly program.

### Statement and Expression Translation

The backend includes `ConvertStatementToDpdk` which converts P4 IR statements into DPDK-specific instructions, including jumps, moves, and arithmetic.

### Assembly Optimizations

Optimization passes clean up jump chains, eliminate redundant labels, and shorten token names to conform to DPDK identifier limits.

### Outputs

- `.spec` assembly file representing the data plane program in the DPDK runtime's assembly language.
- `context.json` file describing match-action tables and control plane metadata.

Sources: [backends/dpdk/backend.cpp:39-116](), [backends/dpdk/dpdkArch.cpp:36-571](), [backends/dpdk/dpdkProgram.cpp:30-246](), [backends/dpdk/dpdkContext.cpp:35-334](), [backends/dpdk/spec.cpp:27-68]()

For details, see [DPDK Backend](#5.3).

---

## eBPF Backend (#5.2)

The eBPF backend produces C code compiled to eBPF bytecode for packet processing in the Linux kernel environment, supporting multiple runtimes (kernel, BCC, and test). 

### eBPF Backend Overview

```mermaid
flowchart TB
    subgraph "eBPF Backend"
        TLB["IR::ToplevelBlock"] --> Target["EBPFTarget<br/>(kernel/bcc/test)"]
        Target --> EBPFProgram["EBPFProgram"]
        
        EBPFProgram --> EBPFParser["EBPFParser"]
        EBPFProgram --> EBPFControl["EBPFControl"]
        EBPFProgram --> EBPFDeparser["EBPFDeparser"]
        
        EBPFControl --> EBPFTable["EBPFTable"]
        EBPFTable --> EBPFHashTable["EBPFHashTable"]
        EBPFTable --> EBPFArrayTable["EBPFArrayTable"]
        EBPFTable --> EBPFLPMTable["EBPFLPMTable"]
        
        EBPFProgram --> CodeGen["CodeGenInspector"]
        CodeGen --> CCode["C Code<br/>.c and .h files"]
    end
    
    subgraph "Compilation & Testing"
        CCode --> LLVM["clang/llc"]
        LLVM --> BPF["BPF Bytecode<br/>.o file"]
        BPF --> TestTarget["Test Target"]
        TestTarget --> KernelTarget["KernelTarget<br/>(Linux namespace)"]
        TestTarget --> BCCTarget["BCCTarget<br/>(BCC framework)"]
        TestTarget --> TestTarget2["TestTarget<br/>(userspace)"]
    end
```

- Different target classes manage runtime specifics:
  - **KernelTarget** attaches eBPF code to TC/XDP in Linux.
  - **BCCTarget** integrates with BCC APIs.
  - **TestTarget** runs userspace simulation.
  
### Program Structure

- `EBPFProgram` composes parser, control, deparser, and tables.
- `EBPFParser` and `EBPFDeparser` convert parse and emit logic into C.
- `EBPFControl` maps P4 tables to BPF maps and translates actions.
- Table types correspond to BPF map types: hash, LPM trie, array.

### Code Generation

- The backend uses a `CodeGenInspector` class to turn P4 IR constructs into C code, including:
  - P4 expressions and statements translated into C.
  - Table apply operations mapped to BPF map lookups.
  - Extern operations translated to BPF helper calls.

### Testing Infrastructure

- Uses `run-ebpf-test.py` to run tests across kernel, BCC, and test runtimes.
- Supports isolation via Linux network namespaces and veth pairs.
- Uses `tcpdump` for output capture and verification.

Sources: [backends/ebpf/ebpfBackend.cpp:58-89](), [backends/ebpf/ebpfProgram.cpp:32-84](), [backends/ebpf/ebpfTable.cpp:26-83](), [backends/ebpf/run-ebpf-test.py:1-60](), [backends/ebpf/targets/ebpfenv.py:1-120]()

For details, see [eBPF Backend](#5.2).

---

## P4TC Backend (#5.4)

The P4TC backend targets the Linux Traffic Control (TC) subsystem by generating eBPF programs integrated via iproute2 tools with P4 extensions.

### Backend Processing Flow

```mermaid
flowchart TB
    subgraph "P4TC Backend"
        TLB["IR::ToplevelBlock"] --> P4TCBackend["P4TC::P4TCBackend"]
        P4TCBackend --> ConvertToBackendIR["ConvertToBackendIR"]
        ConvertToBackendIR --> IntrospectionGenerator["IntrospectionGenerator"]
        IntrospectionGenerator --> TCCode["TC eBPF C Code<br/>+ Templates"]
    end
    
    subgraph "Control Plane Integration"
        TCCode --> p4tc["iproute2-p4tc"]
        p4tc --> Pipeline["TC P4 Pipeline"]
        Pipeline --> Kernel["Linux Kernel TC"]
    end
    
    subgraph "Testing"
        TCCode --> Virtme["Virtme VM"]
        Virtme --> CustomKernel["Custom Kernel<br/>with P4TC support"]
        CustomKernel --> TCTest["TC Test Environment"]
    end
```

- Generates eBPF C code and metadata to enable P4 processing in the Linux kernel TC subsystem.
- Integrates with customized iproute2 utilities (`iproute2-p4tc`).
- Testing environment relies on Virtme VMs with patched kernels supporting P4TC features.

Sources: (Main code in `backends/p4tc/`, see child page)

For details, see [P4TC Backend](#5.4).

---

## P4Test Backend

The p4test backend provides a testing framework focusing on frontend and midend validation. It does not produce target-specific code but validates IR correctness and optionally produces pretty-printed IR.

- Executable: `p4test`
- Validates frontend parsing, semantic checks, and IR transformations.
- Supports idempotency tests by recompiling outputs.
- Integrates P4Runtime generation for testing P4Info artifacts.
- Test driver: `run-p4-sample.py`

Sources: [backends/p4test/CMakeLists.txt:11-46](), [backends/p4test/run-p4-sample.py:1-467]()

For details, see child pages related to testing (#5.6).

---

## Graphs Backend

The graphs backend generates Graphviz DOT files to visualize P4 program components such as parsers, controls, and tables.

- Executable: `p4c-graphs`
- Produces graphs useful for debugging and understanding program control and data flow.

Sources: [backends/graphs/CMakeLists.txt:1-73]()

---

## Backend Common Infrastructure

Common utilities shared by backends are located under `backends/common/` and provide building blocks such as:

- Backend base classes and interfaces (`backend.h`).
- Architecture parsing utilities (`programStructure.h`).
- Backend options and expression handling (`options.h`, `expression.h`).
- P4Runtime generation support for backends (`control-plane/p4RuntimeSerializer.h`).

This code is reused across backend implementations to reduce duplication.

---

## Backend Testing Framework (#5.6)

A robust testing infrastructure supports backend validation through a combination of:

- **Test Format:** STF (Simple Test Format) files define input packets, expected outputs, and control plane operations.
- **Test Drivers:** Specialized Python scripts (`run-bmv2-test.py`, `run-ebpf-test.py`, `run-dpdk-test.py`, `run-p4-sample.py`) automate compilation and runtime test execution.
- **Execution Environment:**
  - BMv2: Executes `simple_switch` behavioral simulator.
  - eBPF: Uses Linux namespaces and veth pairs to isolate tests.
  - DPDK: Runs tests against the DPDK runtime environment.
  
- **CTest Integration:** Tests are registered in CMake for parallel execution with timeouts and expected failure support.

Example test registration macros and details are implemented in `cmake/P4CUtils.cmake`.

### Diagram of Backend Testing Flow

```mermaid
flowchart LR
    STF["STF Test File"] --> DriverScript["run-*-test.py"]
    
    subgraph BMv2_Test["BMv2 Testing"]
        DriverScript --> SimpleSwitch["simple_switch Simulator"]
        SimpleSwitch --> PCAP["Packet Capture (PCAP)"]
    end
    
    subgraph eBPF_Test["eBPF Testing"]
        DriverScript --> LinuxNS["Linux Network Namespace"]
        LinuxNS --> TCOrBCC["TC / BCC Target"]
        TCOrBCC --> PacketVerification["Packet Capture & Verification"]
    end
    
    subgraph DPDK_Test["DPDK Testing"]
        DriverScript --> DpdkRuntime["DPDK Runtime"]
        DpdkRuntime --> PacketVerification
    end
    
    DriverScript --> ResultsVerification["Expected Outputs Comparison"]
    ResultsVerification --> CTest["CTest Framework"]
```

Sources: [cmake/P4CUtils.cmake:140-278](), [tools/testutils.py:1-400](), [backends/bmv2/bmv2stf.py:1-926](), [backends/ebpf/targets/ebpfenv.py:1-120]()

---

## Summary

The P4C compiler’s backend system provides a flexible architecture to target diverse platforms ranging from software switches (BMv2), kernel-based packet processing (eBPF), optimized hardware targets (DPDK), to Linux kernel traffic control (P4TC). Backend implementations share a common interface but realize target-specific transformations, code generation, and testing.

This structure enables users and developers to extend P4C with new backends and maintain consistency across diverse compilation targets.

For detailed technical information on individual backends and testing, refer to the respective child pages:

- [BMv2 Backend](#5.1)
- [eBPF Backend](#5.2)
- [DPDK Backend](#5.3)
- [P4TC Backend](#5.4)
- [Tofino Backend](#5.5)
- [Backend Testing Framework](#5.6)

---

