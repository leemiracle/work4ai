<!-- source: DeepWiki mcp.deepwiki.com · repo jindrapetrik/jpexs-decompiler · page 4 ActionScript Decompilation · fetched 2026-11-16 -->

# ActionScript Decompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/BaseLocalData.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/BaseLocalData.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/AVM2LocalData.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/AVM2LocalData.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2Graph.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2Graph.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2GraphSource.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2GraphSource.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/FullMultinameAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/FullMultinameAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/GetLexAVM2Item.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/GetLexAVM2Item.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraph.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraph.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraphSource.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraphSource.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionLocalData.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionLocalData.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Graph.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Graph.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphPart.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphPart.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphSource.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphSource.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Loop.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Loop.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/SecondPassData.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/SecondPassData.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2AssemblerTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ActionScript2AssemblerTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassicAirDecompileTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassicAirDecompileTest.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassicDecompileTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/as3decompile/ActionScript3ClassicDecompileTest.java)
- [libsrc/ffdec_lib/testdata/as3_new/bin/as3_new.air.swf](libsrc/ffdec_lib/testdata/as3_new/bin/as3_new.air.swf)
- [libsrc/ffdec_lib/testdata/as3_new/bin/as3_new.flex.swf](libsrc/ffdec_lib/testdata/as3_new/bin/as3_new.flex.swf)
- [libsrc/ffdec_lib/testdata/as3_new/obj/as3_newConfig.old](libsrc/ffdec_lib/testdata/as3_new/obj/as3_newConfig.old)
- [libsrc/ffdec_lib/testdata/as3_new/obj/as3_newConfig.xml](libsrc/ffdec_lib/testdata/as3_new/obj/as3_newConfig.xml)
- [libsrc/ffdec_lib/testdata/as3_new/src/Main.as](libsrc/ffdec_lib/testdata/as3_new/src/Main.as)

</details>



The purpose of this section is to provide a high-level overview of the decompilation engine in JPEXS Free Flash Decompiler, which translates low-level AVM1 (ActionScript 1/2) and AVM2 (ActionScript 3) bytecode into readable, high-level ActionScript source code. 

The decompilation pipeline relies on a shared control-flow graph framework (`Graph`, `GraphPart`, and `GraphSource`) that bridges raw instructions to an abstract syntax tree (`GraphTargetItem`), branching into version-specific processors for ActionScript 3 and ActionScript 1/2.

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Graph.java:82-90](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2Graph.java:17-51](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraph.java:100-110]()

```mermaid
flowchart TB
    subgraph "ActionScript Decompilation Overview"
        Bytecode["Bytecode (AVM1 / AVM2)"] --> GraphEngine["Graph Control-Flow Framework"]
        GraphEngine --> AVM2Proc["AVM2 Processing (AS3)"]
        GraphEngine --> AS12Proc["ActionScript 1/2 Processing"]
        AVM2Proc --> Deobfuscation["Deobfuscation System"]
        AS12Proc --> Deobfuscation
        Deobfuscation --> SourceGen["ActionScript Source Generation"]
    end
```
Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Graph.java:82-90](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2Graph.java:17-51]()

---

## 4.1. Core Decompilation Engine

The foundational architecture of the decompiler is built around the `Graph` class and its supporting classes (`GraphPart`, `GraphSource`, and `GraphTargetItem`). This control-flow engine transforms linear bytecode streams into basic blocks, detects loops and try-finally structures, and constructs an abstract syntax tree (`GraphTargetItem`) representation of the program logic.

For deep technical details on control-flow analysis, loop structuring, and AST node models, see [Core Decompilation Engine](#4.1).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/Graph.java:82-106](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/graph/GraphPart.java:28-35]()

---

## 4.2. AVM2 (ActionScript 3) Processing

ActionScript 3 bytecode is stored inside ABC (ActionScript Byte Code) files and processed via `AVM2Graph`. This subsystem handles constant pools, multinames (`FullMultinameAVM2Item`), metadata traits, script packs, and the `AVM2Code` instruction set to reconstruct typed AS3 classes and methods.

For details on ABC parsing, multiname resolution, and AVM2 instruction modeling, see [AVM2 (ActionScript 3) Processing](#4.2).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/graph/AVM2Graph.java:17-89](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/avm2/model/FullMultinameAVM2Item.java:43-55]()

---

## 4.3. ActionScript 1/2 Processing

Legacy ActionScript 1 and 2 bytecode (AVM1) uses action records read by `ActionListReader` and processed through `ActionGraph`. This module handles prototype-based object models, function definitions (`ActionDefineFunction`, `ActionDefineFunction2`), class detection (`ActionScript2ClassDetector`), and the ASM P-code assembler.

For details on AVM1 action records, AS2 class reconstruction, and parsers, see [ActionScript 1/2 Processing](#4.3).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraph.java:100-125](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/as2/ActionScript2ClassDetector.java]()

---

## 4.4. Deobfuscation System

To counteract obfuscation techniques commonly applied to Flash SWF files, the decompiler includes dedicated deobfuscation pipelines. AVM2 utilizes specialized deobfuscators (targeting jumps, registers, getters/setters, and dead code), while AS1/2 relies on `ActionDeobfuscator` and `FastActionList` to clean up control flow and identifier naming.

For details on deobfuscation levels, algorithms, and identifier cleanup, see [Deobfuscation System](#4.4).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/abc/types/MethodBody.java:308-350](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/action/ActionGraph.java:100-110]()

---

