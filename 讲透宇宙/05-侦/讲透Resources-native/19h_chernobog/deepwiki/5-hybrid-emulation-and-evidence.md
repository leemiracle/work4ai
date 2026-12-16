<!-- source: DeepWiki mcp.deepwiki.com · repo 19h/chernobog · page 5 Hybrid Emulation and Evidence · fetched 2026-11-16 -->

# Hybrid Emulation and Evidence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/chernobog_temporal_strings.py](python/chernobog_temporal_strings.py)
- [src/hybrid/emu_driver.cpp](src/hybrid/emu_driver.cpp)
- [src/hybrid/emu_driver.hpp](src/hybrid/emu_driver.hpp)
- [src/hybrid/evidence.cpp](src/hybrid/evidence.cpp)
- [src/hybrid/evidence.hpp](src/hybrid/evidence.hpp)
- [src/hybrid/session.cpp](src/hybrid/session.cpp)
- [src/hybrid/z3_bridge.cpp](src/hybrid/z3_bridge.cpp)
- [src/hybrid/z3_bridge.hpp](src/hybrid/z3_bridge.hpp)
- [src/plugin/idc_api.cpp](src/plugin/idc_api.cpp)
- [src/vm/ida_native_trace.cpp](src/vm/ida_native_trace.cpp)
- [src/vm/ida_native_trace.hpp](src/vm/ida_native_trace.hpp)
- [tests/hybrid_tests.cpp](tests/hybrid_tests.cpp)
- [tests/ida_region_strings_probe.py](tests/ida_region_strings_probe.py)
- [tests/ida_region_temporal_probe.py](tests/ida_region_temporal_probe.py)
- [tests/run_vmp_region_temporal.py](tests/run_vmp_region_temporal.py)

</details>



This page provides a high-level overview of Chernobog's hybrid emulation capabilities, focusing on the `src/hybrid` and `src/vm` modules. These modules are responsible for executing code using the `rax` emulation framework, collecting runtime evidence, and presenting this evidence for analysis. The hybrid approach combines static analysis with dynamic emulation to overcome limitations of purely static methods, especially in the presence of obfuscation.

The core idea is to use `rax` to execute portions of the target binary, observe its behavior (control flow, data accesses, register states), and then use these observations as "evidence" to inform and refine IDA's static analysis. This evidence is then modeled and presented in various views, including for string recovery and VM region analysis.

## Emulation Driver and Program Model

The `EmuDriver` [src/hybrid/emu_driver.hpp:28-28]() is the central component for orchestrating `rax`-based emulation. It takes a `ProgramImage` [src/hybrid/program_model.hpp:19-19]() (a representation of the binary's memory layout and functions) and an `EmuInput` [src/hybrid/emu_driver.hpp:18-18]() (initial register states and memory objects) to execute a function. The `EmuDriver` [src/hybrid/emu_driver.hpp:28-28]() is designed to be pure `rax`, meaning it does not directly interact with IDA's database, allowing it to run off the main thread.

The `ProgramImage` [src/hybrid/program_model.hpp:19-19]() captures the essential characteristics of the binary, including its architecture, endianness, memory segments (`SegImage`), and function ranges (`FuncRange`). The `abi_policy` [src/hybrid/abi_policy.hpp:18-18]() module defines how function arguments are passed and return values are handled for different architectures, which is crucial for setting up the initial emulation state and interpreting results. Call summaries (`EmuCallSummary`) [src/hybrid/emu_driver.hpp:61-61]() are used to model the behavior of external or library functions, allowing the emulator to skip their execution while still accounting for their effects.

The emulation process is bounded by static analysis budgets, such as maximum instruction counts and timeouts, to prevent infinite loops or excessively long runs. The `EmuDriver` [src/hybrid/emu_driver.hpp:28-28]() records various events during execution, including control flow transfers (`ExecEdge`), data accesses (`DataAcc`), and register state changes (`StatePoint`), which form the raw evidence.

For details, see [Emulation Driver and Program Model](#5.1).

Sources:
- [src/hybrid/emu_driver.cpp:1-16]()
- [src/hybrid/emu_driver.hpp:28-28]()
- [src/hybrid/program_model.hpp:19-19]()
- [src/hybrid/abi_policy.hpp:18-18]()
- [src/hybrid/emu_driver.hpp:61-61]()

## Evidence Model and Views

The `TargetEvidence` [src/hybrid/evidence.hpp:225-225]() structure is the primary container for all observations gathered during emulation and static analysis. It includes information about control flow, data accesses, register states, and other runtime behaviors. Each piece of evidence is associated with `EvidenceProvenance` [src/hybrid/evidence.hpp:34-46](), detailing its producer (e.g., `IDA_STATIC`, `RAX_CONCRETE`) and proof character (e.g., `STATIC_FACT`, `CONCRETE_WITNESS`).

The `Session` [src/hybrid/session.cpp:184-184]() class manages the lifecycle of emulation runs for a specific function within IDA. It coordinates the execution of `EmuDriver` [src/hybrid/emu_driver.hpp:28-28()] instances, accumulates their results, and publishes the `TargetEvidence` [src/hybrid/evidence.hpp:225-225]() to a global registry (`z3_bridge.cpp` [src/hybrid/z3_bridge.cpp:38-59]()). This registry allows other parts of the plugin to access and query the collected evidence.

The `project_evidence_view` provides a structured way to inspect and present this evidence, often serialized into JSON for external tools or the Python evidence viewer. This viewer allows users to visualize the collected data, identify patterns, and understand the runtime behavior of obfuscated code.

For details, see [Evidence Model and Views](#5.2).

Sources:
- [src/hybrid/evidence.hpp:225-225]()
- [src/hybrid/evidence.hpp:34-46]()
- [src/hybrid/session.cpp:184-184]()
- [src/hybrid/z3_bridge.cpp:38-59]()

### Evidence Collection and Processing Flow

The following diagram illustrates the high-level flow of evidence collection and processing:

```mermaid
graph TD
    A["IDA Pro (User Interaction)"] --> B{{"chernobog_idc_api"}};
    B --> C["Host (IDA Database Context)"];
    C --> D["Session (Manages Emulation)"];
    D --> E["ProgramImage (Binary Representation)"];
    D --> F["EmuInput (Initial State)"];
    D --> G["EmulationWorkerPool"];
    G --> H["EmuDriver (rax Emulation)"];
    H --> I["ExecEdge (Control Flow)"];
    H --> J["DataAcc (Memory Accesses)"];
    H --> K["StatePoint (Register States)"];
    H --> L["EmuOutcome (Run Summary)"];
    I,J,K,L --> M["TargetEvidence (Accumulated Observations)"];
    M --> N["z3_bridge (Evidence Registry)"];
    N --> O["project_evidence_view (JSON Serialization)"];
    O --> P["Python Evidence Viewer"];
    D --> Q["StaticAnalysisResult"];
    Q --> M;
```
**Diagram 5.1: Evidence Collection and Processing Flow**

Sources:
- [src/plugin/idc_api.cpp:1-12]()
- [src/plugin/idc_api.cpp:65-73]()
- [src/hybrid/session.cpp:184-184]()
- [src/hybrid/emu_driver.hpp:28-28]()
- [src/hybrid/program_model.hpp:19-19]()
- [src/hybrid/emu_driver.hpp:18-18]()
- [src/hybrid/emu_driver.hpp:32-48]()
- [src/hybrid/emu_driver.hpp:97-107]()
- [src/hybrid/emu_driver.hpp:119-134]()
- [src/hybrid/emu_driver.hpp:183-215]()
- [src/hybrid/evidence.hpp:225-225]()
- [src/hybrid/z3_bridge.cpp:38-59]()

## Runtime String Recovery

The `native_read_strings` functionality focuses on identifying and recovering strings that are dynamically generated or decrypted at runtime. This is a common obfuscation technique where strings are not present in their cleartext form in the static binary. The emulation process captures memory writes (`MemoryBytes`) [src/hybrid/emu_driver.hpp:139-146]() and data accesses (`DataAcc`) [src/hybrid/emu_driver.hpp:97-107]() that can reveal these strings.

The system distinguishes between "consensus runtime strings" and "temporal strings." Consensus strings are those that appear consistently across multiple emulation runs, suggesting a stable, intended value. Temporal strings, on the other hand, are transient values observed at specific points in time during a single run. The `python/chernobog_temporal_strings.py` script and related IDC functions like `chernobog_vm_temporal_strings` [src/vm/ida_native_trace.hpp:33-33]() and `chernobog_vm_temporal_prefix_strings` [src/vm/ida_native_trace.hpp:35-35]() provide tools for inspecting these strings, even when they are interleaved or permuted in memory. The `string_recovery::recover_runtime_utf8_prefix` [src/hybrid/session.cpp:143-143]() function is used to extract printable string previews from raw byte sequences.

For details, see [Runtime String Recovery](#5.3).

Sources:
- [src/hybrid/emu_driver.hpp:139-146]()
- [src/hybrid/emu_driver.hpp:97-107]()
- [src/vm/ida_native_trace.hpp:33-33]()
- [src/vm/ida_native_trace.hpp:35-35]()
- [src/hybrid/session.cpp:143-143]()
- [tests/ida_region_strings_probe.py:1-174]()
- [tests/run_vmp_region_temporal.py:1-158]()

## VM Region Modeling and Temporal State

The `src/vm` module is dedicated to modeling virtual machine (VM) regions within the target binary. This involves understanding the semantics of these regions, capturing native observations during emulation, and tracking temporal state. The `native_region` [src/vm/native_region.hpp:1-1]() and `native_observations` [src/vm/native_observations.hpp:1-1]() components are key here.

The `ida_regions.hpp` [src/vm/ida_regions.hpp:1-1]() and `ida_native_trace.hpp` [src/vm/ida_native_trace.hpp:1-1]() files define the interface for interacting with IDA's representation of these regions and for tracing native execution within them. This includes functions like `trace_native_region` [src/vm/ida_native_trace.hpp:8-8]() and `trace_native_candidate_region` [src/vm/ida_native_trace.hpp:9-9](). The system also provides mechanisms for handling undefined behavior (`native_undefined.hpp` [src/vm/native_undefined.hpp:1-1]()) and managing native extension quotas. The temporal state refers to how the VM's internal state evolves over time, which is crucial for understanding complex obfuscation schemes. The VM GUI bindings allow for visual inspection of these regions and their temporal state within IDA.

For details, see [VM Region Modeling and Temporal State](#5.4).

Sources:
- [src/vm/native_region.hpp:1-1]()
- [src/vm/native_observations.hpp:1-1]()
- [src/vm/ida_regions.hpp:1-1]()
- [src/vm/ida_native_trace.hpp:1-1]()
- [src/vm/ida_native_trace.hpp:8-8]()
- [src/vm/ida_native_trace.hpp:9-9]()
- [src/vm/native_undefined.hpp:1-1]()

## Native Runtime Shadowing and Checkpoints

Native runtime shadowing involves creating a "shadow" trace of the program's execution, capturing every instruction, memory access, and register state change. This detailed trace can then be used for various analyses, including identifying self-modifying code (`self_modifying_ranges`) [src/hybrid/evidence.hpp:158-158]() and understanding complex control flow.

Checkpoints are critical for efficient analysis. Branch checkpoints allow the emulator to save and restore state at conditional branches, enabling exploration of different execution paths without re-emulating from the beginning. Owned-call checkpoints are similar, focusing on saving state before and after calls to functions whose behavior is either known or can be summarized. The system can also leverage external oracles like `lldb` or `qemu` to provide ground truth for specific execution scenarios, enhancing the accuracy and completeness of the shadow traces. Functions like `trace_native_candidate_shadow` [src/vm/ida_native_trace.hpp:12-12]() and `trace_native_candidate_shadow_checkpoint` [src/vm/ida_native_trace.hpp:20-20]() are used to manage these shadow traces and checkpoints.

For details, see [Native Runtime Shadowing and Checkpoints](#5.5).

Sources:
- [src/hybrid/evidence.hpp:158-158]()
- [src/vm/ida_native_trace.hpp:12-12]()
- [src/vm/ida_native_trace.hpp:20-20]()

---

