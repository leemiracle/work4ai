<!-- source: DeepWiki mcp.deepwiki.com · repo BoomerangDecompiler/boomerang · page 3 Frontend: Disassembly and Lifting · fetched 2026-11-16 -->

# Frontend: Disassembly and Lifting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/ssl/ppc.ssl](data/ssl/ppc.ssl)
- [src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.cpp](src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.cpp)
- [src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.h](src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.h)
- [src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp](src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp)
- [src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.h](src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.h)
- [src/boomerang-plugins/decoder/st20/ST20Decoder.cpp](src/boomerang-plugins/decoder/st20/ST20Decoder.cpp)
- [src/boomerang-plugins/decoder/st20/ST20Decoder.h](src/boomerang-plugins/decoder/st20/ST20Decoder.h)
- [src/boomerang/db/LowLevelCFG.cpp](src/boomerang/db/LowLevelCFG.cpp)
- [src/boomerang/db/LowLevelCFG.h](src/boomerang/db/LowLevelCFG.h)
- [src/boomerang/frontend/DefaultFrontEnd.cpp](src/boomerang/frontend/DefaultFrontEnd.cpp)
- [src/boomerang/frontend/DefaultFrontEnd.h](src/boomerang/frontend/DefaultFrontEnd.h)
- [tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.cpp](tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.cpp)
- [tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.h](tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.h)
- [tests/unit-tests/boomerang/db/LowLevelCFGTest.cpp](tests/unit-tests/boomerang/db/LowLevelCFGTest.cpp)
- [tests/unit-tests/boomerang/db/LowLevelCFGTest.h](tests/unit-tests/boomerang/db/LowLevelCFGTest.h)

</details>



The purpose of this section is to provide an overview of Boomerang's frontend stage, which bridges raw binary machine code and the decompiler's intermediate register transfer language (RTL). The frontend handles binary disassembly, instruction decoding via machine-specific decoders or Capstone bindings, architectural translation using the Semantic Specification Language (SSL) dictionary, and low-level control flow graph (`LowLevelCFG`) construction.

As a parent page, this document provides a high-level architectural summary. For in-depth technical breakdowns, consult the linked child sections.

Sources: `src/boomerang/frontend/DefaultFrontEnd.cpp:42-48` [()](src/boomerang/frontend/DefaultFrontEnd.cpp:42-48), `src/boomerang/frontend/DefaultFrontEnd.h:37-43` [()](src/boomerang/frontend/DefaultFrontEnd.h:37-43)

```mermaid
graph TD
    subcode ["Natural/Code Space Mapping"]
    BinaryFile["Binary Image / BinaryFile"] -->|Disassemble| TargetQueue["TargetQueue & DefaultFrontEnd"]
    TargetQueue -->|MachineInstruction| IDecoder["IDecoder Plugins (CapstonePPCDecoder, CapstoneX86Decoder, ST20Decoder)"]
    IDecoder -->|Lift / RTLInstDict| RTL["RTL & LiftedInstruction"]
    RTL -->|Build CFG| LowLevelCFG["LowLevelCFG & BasicBlock"]
```
Sources: `src/boomerang/frontend/DefaultFrontEnd.cpp:42-230` [()](src/boomerang/frontend/DefaultFrontEnd.cpp:42-230), `src/boomerang/db/LowLevelCFG.h:34-47` [()](src/boomerang/db/LowLevelCFG.h:34-47)

---

## 3.1 DefaultFrontEnd and Target Discovery

The `DefaultFrontEnd` class serves as the default implementation for source-independent frontend operations [src/boomerang/frontend/DefaultFrontEnd.h:37-43](). It manages entry point discovery, recursive-descent disassembly using a `TargetQueue`, and the translation of basic blocks into low-level control flow graphs (`LowLevelCFG`).

For details on how procedures are lifted into `IRFragment` structures, how thunks and imports are processed, and how recursive-descent traversal populates basic blocks, see [DefaultFrontEnd and Target Discovery](#3.1).

Sources: `src/boomerang/frontend/DefaultFrontEnd.cpp:69-229` [()](src/boomerang/frontend/DefaultFrontEnd.cpp:69-229), `src/boomerang/frontend/DefaultFrontEnd.h:37-43` [()](src/boomerang/frontend/DefaultFrontEnd.h:37-43)

---

## 3.2 Instruction Decoders

Boomerang models decoded instructions through the `MachineInstruction` and `MIGroup` structures. Instruction decoders translate architecture-specific byte streams into internal representations. The decompiler supports both general-purpose decoding via libcapstone (such as `CapstoneX86Decoder` and `CapstonePPCDecoder`) and hand-written decoders (such as `ST20Decoder`).

For details on the decoder model, Capstone integration, register mapping, and decoder test suites, see [Instruction Decoders](#3.2).

Sources: `src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp:86-90` [()](src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp:86-90), `src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.cpp:134-136` [()](src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.cpp:134-136), `src/boomerang-plugins/decoder/st20/ST20Decoder.cpp:65-83` [()](src/boomerang-plugins/decoder/st20/ST20Decoder.cpp:65-83)

---

## 3.3 Architecture Frontend Plugins

Architectural frontends specialize the decoding and lifting pipeline for specific target instruction set architectures (ISAs). Classes like `X86FrontEnd` (incorporating helpers like `StringInstructionProcessor`), `PPCFrontEnd`, and `ST20FrontEnd` handle architecture-specific calling conventions, helper functions, and jump preprocessing.

For details on architecture-specific specializations and their respective verification tests, see [Architecture Frontend Plugins](#3.3).

Sources: `src/boomerang/frontend/DefaultFrontEnd.cpp:184-210` [()](src/boomerang/frontend/DefaultFrontEnd.cpp:184-210)

---

## 3.4 SSL Machine Specification Language

The Semantic Specification Language (SSL) defines machine instruction semantics, register sets, and bit-level representations through text files (`.ssl`) located in the data directory (e.g., `data/ssl/ppc.ssl`). Boomerang parses these specifications using a Flex/Bison scanner and parser into an `RTLInstDict` dictionary containing instruction templates, name tables (`InsNameElem`/`Table`), and register databases (`RegDB`).

For details on SSL syntax, parsing, instruction templates, and the register model, see [SSL Machine Specification Language](#3.4).

Sources: `data/ssl/ppc.ssl:1-46` [()](data/ssl/ppc.ssl:1-46), `src/boomerang-plugins/decoder/st20/ST20Decoder.h:15-79` [()](src/boomerang-plugins/decoder/st20/ST20Decoder.h:15-79)

---

```mermaid
graph TD
    subgraph FrontendPipeline ["Frontend Dataflow Pipeline"]
        DFE["DefaultFrontEnd"] -->|Disassemble| TQ["TargetQueue"]
        TQ -->|Address| DEC["IDecoder Implementation"]
        DEC -->|MachineInstruction| LIFT["LiftedInstruction"]
        LIFT -->|RTL & StmtList| LLCFG["LowLevelCFG"]
        LLCFG -->|BasicBlock Collections| PROC["UserProc / IRFragment"]
    end
```
Sources: `src/boomerang/frontend/DefaultFrontEnd.cpp:213-230` [()](src/boomerang/frontend/DefaultFrontEnd.cpp:213-230), `src/boomerang/frontend/DefaultFrontEnd.h:170-185` [()](src/boomerang/frontend/DefaultFrontEnd.h:170-185), `src/boomerang/db/LowLevelCFG.h:34-47` [()](src/boomerang/db/LowLevelCFG.h:34-47)

---

