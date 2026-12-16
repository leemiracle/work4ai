<!-- source: DeepWiki mcp.deepwiki.com · repo oracle/graal · page 3 Graal Compiler · fetched 2026-11-17 -->

# Graal Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common.json](common.json)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/core/test/ConditionalNodeTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/core/test/ConditionalNodeTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/HotSpotCryptoSubstitutionTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/HotSpotCryptoSubstitutionTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckLTSTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckLTSTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMain.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMain.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMaxValueTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMaxValueTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMiscTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMiscTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckOpenJDKTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckOpenJDKTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckVendorTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckVendorTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/SecondarySupersLookupTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/SecondarySupersLookupTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/replacements/test/StandardMethodSubstitutionsTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/replacements/test/StandardMethodSubstitutionsTest.java)
- [compiler/src/jdk.graal.compiler/.checkstyle_checks.xml](compiler/src/jdk.graal.compiler/.checkstyle_checks.xml)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/asm/amd64/AMD64Assembler.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/asm/amd64/AMD64Assembler.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/core/aarch64/AArch64LIRGenerator.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/core/aarch64/AArch64LIRGenerator.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/core/amd64/AMD64ArithmeticLIRGenerator.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/core/amd64/AMD64ArithmeticLIRGenerator.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/core/amd64/AMD64LIRGenerator.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/core/amd64/AMD64LIRGenerator.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/core/amd64/AMD64NodeMatchRules.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/core/amd64/AMD64NodeMatchRules.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/core/gen/NodeLIRBuilder.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/core/gen/NodeLIRBuilder.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/GraalHotSpotVMConfig.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/GraalHotSpotVMConfig.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/HotSpotBackend.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/HotSpotBackend.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/JVMCIVersionCheck.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/JVMCIVersionCheck.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/amd64/AMD64HotSpotForeignCallsProvider.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/amd64/AMD64HotSpotForeignCallsProvider.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/amd64/AMD64HotSpotLoweringProvider.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/amd64/AMD64HotSpotLoweringProvider.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/amd64/AMD64MathStub.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/amd64/AMD64MathStub.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/meta/DefaultHotSpotLoweringProvider.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/meta/DefaultHotSpotLoweringProvider.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/meta/HotSpotGraphBuilderPlugins.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/meta/HotSpotGraphBuilderPlugins.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/meta/HotSpotHostForeignCallsProvider.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/meta/HotSpotHostForeignCallsProvider.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/meta/UnimplementedGraalIntrinsics.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/meta/UnimplementedGraalIntrinsics.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/nodes/HotSpotCompressionNode.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/nodes/HotSpotCompressionNode.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/replacements/HotSpotReplacementsUtil.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/replacements/HotSpotReplacementsUtil.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/replacements/InstanceOfSnippets.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/replacements/InstanceOfSnippets.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/stubs/IntrinsicStubs.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/stubs/IntrinsicStubs.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/lir/StandardOp.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/lir/StandardOp.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/lir/aarch64/AArch64ControlFlow.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/lir/aarch64/AArch64ControlFlow.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/lir/amd64/AMD64ControlFlow.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/lir/amd64/AMD64ControlFlow.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/lir/amd64/AMD64ElectronicCodeBookAESDecryptOp.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/lir/amd64/AMD64ElectronicCodeBookAESDecryptOp.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/lir/amd64/AMD64ElectronicCodeBookAESEncryptOp.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/lir/amd64/AMD64ElectronicCodeBookAESEncryptOp.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/lir/amd64/vector/AMD64VectorMove.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/lir/amd64/vector/AMD64VectorMove.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/lir/gen/ArithmeticLIRGenerator.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/lir/gen/ArithmeticLIRGenerator.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/lir/gen/ArithmeticLIRGeneratorTool.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/lir/gen/ArithmeticLIRGeneratorTool.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/lir/gen/LIRGenerator.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/lir/gen/LIRGenerator.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/lir/gen/LIRGeneratorTool.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/lir/gen/LIRGeneratorTool.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/nodes/CompressionNode.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/nodes/CompressionNode.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/replacements/StandardGraphBuilderPlugins.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/replacements/StandardGraphBuilderPlugins.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/replacements/aarch64/AArch64GraphBuilderPlugins.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/replacements/aarch64/AArch64GraphBuilderPlugins.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/replacements/amd64/AMD64GraphBuilderPlugins.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/replacements/amd64/AMD64GraphBuilderPlugins.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/replacements/nodes/UnaryMathIntrinsicNode.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/replacements/nodes/UnaryMathIntrinsicNode.java)
- [compiler/src/org.graalvm.micro.benchmarks/src/micro/benchmarks/FPComparisonBenchmark.java](compiler/src/org.graalvm.micro.benchmarks/src/micro/benchmarks/FPComparisonBenchmark.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/cpufeature/Stubs.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/cpufeature/Stubs.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/stubs/AArch64StubForeignCallsFeature.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/stubs/AArch64StubForeignCallsFeature.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/stubs/AMD64StubForeignCallsFeature.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/stubs/AMD64StubForeignCallsFeature.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/stubs/SVMIntrinsicStubs.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/stubs/SVMIntrinsicStubs.java)
- [web-image/src/com.oracle.svm.hosted.webimage/src/com/oracle/svm/hosted/webimage/wasm/codegen/WebImageWasmNodeLowerer.java](web-image/src/com.oracle.svm.hosted.webimage/src/com/oracle/svm/hosted/webimage/wasm/codegen/WebImageWasmNodeLowerer.java)

</details>



This page describes the Graal Compiler, a high-performance dynamic and static compiler that serves as a core component of GraalVM. The Graal Compiler transforms Java bytecode into optimized machine code using a graph-based intermediate representation (IR). It provides both Just-in-Time (JIT) and Ahead-of-Time (AOT) compilation capabilities, integrated with the JVM via the **JVMCI** (JVM Compiler Interface).

## Architecture and JVMCI Integration

The Graal Compiler is written in Java and communicates with the HotSpot VM through JVMCI. This allows Graal to be used as a pluggable compiler for the JVM.

```mermaid
flowchart TD
    subgraph "HotSpot VM"
        JVMCI["JVMCI (jdk.vm.ci)"]
        VMCore["VM Core / Runtime"]
    end

    subgraph "Graal Compiler (jdk.graal.compiler)"
        GRuntime["HotSpotGraalRuntime"]
        GConfig["GraalHotSpotVMConfig"]
        GBackend["HotSpotBackend"]
    end

    VMCore <--> JVMCI
    JVMCI <--> GRuntime
    GRuntime --> GConfig
    GConfig --> GBackend
```

### Version Compatibility
Because Graal depends on specific JVMCI features provided by the underlying JDK, it performs strict version checking at startup. The `JVMCIVersionCheck` class ensures the current Java environment supports the minimum JVMCI API required [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/JVMCIVersionCheck.java:49-62](). It maps specification versions to required JVMCI build numbers [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/JVMCIVersionCheck.java:59-63]().

### VM Configuration
The compiler accesses native VM details (like GC configuration, flag values, and memory layout) through `GraalHotSpotVMConfig` [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/GraalHotSpotVMConfig.java:46-77](). This class retrieves constants and flags such as `UseG1GC`, `LockingMode`, and `CodeEntryAlignment` directly from the VM [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/GraalHotSpotVMConfig.java:95-143]().

Sources: [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/JVMCIVersionCheck.java:39-95](), [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/GraalHotSpotVMConfig.java:46-160]()

## Compilation Pipeline

The Graal Compiler uses a multi-phase approach to transform code into machine-specific instructions.

```mermaid
flowchart TD
    BC["Bytecode"] --> Parser["BytecodeParser"]
    Parser --> HighIR["High-Level IR (Graph)"]
    HighIR --> Opt["Optimization Phases"]
    Opt --> LowIR["Low-Level IR (Lowering)"]
    LowIR --> LIR["LIR (Low-level IR) Generation"]
    LIR --> CodeGen["Machine Code Generation"]

    subgraph "Code Entity Space"
        ParserNode["jdk.graal.compiler.java.BytecodeParser"]
        LoweringNode["jdk.graal.compiler.nodes.spi.LoweringProvider"]
        LIRGenNode["jdk.graal.compiler.lir.gen.LIRGenerator"]
        AsmNode["jdk.graal.compiler.asm.amd64.AMD64Assembler"]
    end

    Parser -.-> ParserNode
    LowIR -.-> LoweringNode
    LIR -.-> LIRGenNode
    CodeGen -.-> AsmNode
```

### Graph Construction and Intrinsics
During parsing, Graal uses **Invocation Plugins** to "intrinsify" certain method calls, replacing them with specialized graph nodes for better performance. 
- **Standard Plugins**: Handle common JDK methods like `Math.sqrt` or `Object.clone` [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/replacements/StandardGraphBuilderPlugins.java:118-130]().
- **HotSpot Plugins**: Handle VM-specific operations like `System.identityHashCode` or crypto intrinsics [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/meta/HotSpotGraphBuilderPlugins.java:107-112]().
- **Unimplemented Intrinsics**: The compiler tracks which HotSpot intrinsics are not yet implemented or are handled by enterprise-only features [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/meta/UnimplementedGraalIntrinsics.java:48-70]().

### Lowering
Lowering is the process of transforming high-level nodes into lower-level nodes that are closer to machine instructions. The `DefaultHotSpotLoweringProvider` handles this for the HotSpot backend, converting operations like `LoadHubNode` or `MonitorEnterNode` into memory-level accesses [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/meta/DefaultHotSpotLoweringProvider.java:70-100]().

Sources: [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/meta/HotSpotGraphBuilderPlugins.java:25-112](), [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/meta/DefaultHotSpotLoweringProvider.java:25-109](), [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/replacements/StandardGraphBuilderPlugins.java:99-141]()

## Backend and Code Generation

Graal supports multiple architectures (AMD64, AArch64) and execution modes (JIT, AOT).

### LIR Generation
The `LIRGenerator` converts the optimized graph into a Linear Intermediate Representation (LIR). For AMD64, `AMD64LIRGenerator` manages registers and emits LIR instructions for operations like AES encryption or array comparisons [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/core/amd64/AMD64LIRGenerator.java:85-129]().

### Assembler
The final machine code is produced by architecture-specific assemblers. The `AMD64Assembler` provides the low-level encoding for x86 instructions, including support for AVX/EVEX SIMD extensions [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/asm/amd64/AMD64Assembler.java:77-130]().

### Foreign Calls
When the compiler needs to call back into the VM (e.g., for slow-path allocations or exception handling), it uses `ForeignCallDescriptor` objects [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/meta/HotSpotHostForeignCallsProvider.java:25-80](). These define the linkage and register-saving requirements for crossing the boundary between compiled code and the VM runtime.

Sources: [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/core/amd64/AMD64LIRGenerator.java:26-135](), [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/asm/amd64/AMD64Assembler.java:104-150](), [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/meta/HotSpotHostForeignCallsProvider.java:25-101]()

## Truffle Runtime Integration

Graal serves as the optimizing backend for the Truffle Language Implementation Framework. It provides specialized optimizations for guest language execution, such as partial evaluation and speculative deoptimization.

For details on how Graal optimizes Truffle languages, see [Truffle Runtime Integration](#3.1).

Sources: [common.json:10-58]() (Listing JDKs with sulong/jvmci support for Truffle).

---

