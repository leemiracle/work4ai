<!-- source: DeepWiki mcp.deepwiki.com · repo AbertayMachineLearningGroup/CryptoKnight · page 3 Dynamic Binary Instrumentation (CryptoTrace Pintool) · fetched 2026-11-16 -->

# Dynamic Binary Instrumentation (CryptoTrace Pintool)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Trace/Trace.cpp](src/Trace/Trace.cpp)
- [src/Trace/Track.cpp](src/Trace/Track.cpp)

</details>



## Purpose and Scope

This section provides a high-level overview of the dynamic binary instrumentation subsystem located in `src/Trace`. By leveraging the Intel Pin framework, CryptoKnight intercepts instruction execution in compiled cryptographic binaries, records behavioral traits, computes Shannon entropy on memory write values, and constructs structured feature vectors. 

This is a parent page. For deep technical details, refer to the following child pages:
- Instrumentation and Entropy Analysis: [Instrumentation and Entropy Analysis (Trace.cpp)](#3.1)
- Basic-Block Tracking and Feature Construction: [Basic-Block Tracking and Feature Construction (Track)](#3.2)
- Pintool Build System: [Pintool Build System](#3.3)

---

## 3.1 Instrumentation and Entropy Analysis (`Trace.cpp`)

The pintool entrypoint is implemented in `src/Trace/Trace.cpp`. It configures Intel Pin execution knobs (`KnobOutputFile`, `KnobLabel`, `KnobOctal`) to accept command-line parameters specifying the output destination, sample classification label, and verbosity flags `[src/Trace/Trace.cpp:62-69]()`.

During runtime, `ImageLoad` identifies the main executable image boundaries (`main_begin` and `main_end`) `[src/Trace/Trace.cpp:201-214]()`. The `Instruction` instrumentation routine monitors memory writes and instruction fall-throughs, registering analysis callbacks via `INS_InsertPredicatedCall` and `INS_InsertCall` `[src/Trace/Trace.cpp:173-199]()`. When memory writes occur, `analyseWrite` captures the target address and operand size `[src/Trace/Trace.cpp:131-136]`. The `analyseINS` routine logs instruction pointers, opcodes, disassembly strings, branch flags, and Shannon entropy values computed over modified memory buffers `[src/Trace/Trace.cpp:138-171]()`. Trace buffers are rotated dynamically into `tmp/trace-file.bin.*` when instruction counts exceed predefined thresholds `[src/Trace/Trace.cpp:47-56]()`.

```mermaid
graph TD
    A["BinaryExecution"] --> B["ImageLoad[src/Trace/Trace.cpp:201]"]
    B --> C["InstructionInstrumentation[src/Trace/Trace.cpp:173]"]
    C --> D["MemoryWriteCapture[src/Trace/Trace.cpp:131]"]
    D --> E["EntropyCalculation[src/Trace/Trace.cpp:87]"]
    E --> F["RotatingBuffer[src/Trace/Trace.cpp:47]"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 3.1: Instruction Instrumentation and Trace Emission Flow*

Sources: `[src/Trace/Trace.cpp:47-257]()`

For details, see [Instrumentation and Entropy Analysis (Trace.cpp)](#3.1).

---

## 3.2 Basic-Block Tracking and Feature Construction (`Track`)

Once binary execution completes, the `End` function initializes the `Track` class using the generated trace file paths and entropy logs `[src/Trace/Trace.cpp:216-227]()`. Implemented across `src/Trace/Track.hpp` and `src/Trace/Track.cpp`, the tracking subsystem processes raw instruction logs into Basic Blocks (BBLs).

The `trackBBL` method parses trace files, groups instructions into basic blocks based on control-flow boundaries, evaluates loop iterations, and computes entropy fluctuation scores via `trackENT` `[src/Trace/Track.cpp:65-93, 169-235]()`. Subsequently, `createWord` tallies XED instruction classes (such as comparison, move, arithmetic, and logic operations) into a fixed-size embedding vector (`ATR`), modulating features with loop multipliers and entropy weights `[src/Trace/Track.cpp:95-147]()`.

```mermaid
graph TD
    A["TraceFiles"] --> B["Track::trackBBL[src/Trace/Track.cpp:169]"]
    B --> C["Track::trackENT[src/Trace/Track.cpp:65]"]
    B --> D["Track::createWord[src/Trace/Track.cpp:95]"]
    D --> E["FeatureSentence[src/Trace/Track.cpp:144]"]
    E --> F["DistributionOutput[src/Trace/Trace.cpp:225]"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 3.2: Basic Block Analysis and Feature Construction Pipeline*

Sources: `[src/Trace/Track.cpp:65-235]()`

For details, see [Basic-Block Tracking and Feature Construction (Track)](#3.2).

---

## 3.3 Pintool Build System

The CryptoTrace pintool integration relies on makefile rules integrated with the Intel Pin SDK directory structure. The top-level setup script (`src/setup.py`) copies the pintool source directory into the Intel Pin workspace tree (`pin_tool/source/tools/CryptoKnight`), where compilation targets are resolved via `makefile` and `makefile.rules`.

Building the tool compiles the source files against the Pin headers and XED decoders, yielding the shared object `obj-intel64/CryptoTrace.so`. This artifact is subsequently invoked during automated sample tracing workflows.

Sources: `[src/Trace/Trace.cpp:1-258]`, `[src/Trace/Track.cpp:1-265]()`

For details, see [Pintool Build System](#3.3).

---

