<!-- source: DeepWiki mcp.deepwiki.com · repo oracle/graal · page 1 GraalVM Overview · fetched 2026-11-17 -->

# GraalVM Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/0_feature_request.md](.github/ISSUE_TEMPLATE/0_feature_request.md)
- [.github/ISSUE_TEMPLATE/1_1_native_image_run_time_bug_report.yml](.github/ISSUE_TEMPLATE/1_1_native_image_run_time_bug_report.yml)
- [.github/ISSUE_TEMPLATE/1_2_native_image_build_time_bug_report.yml](.github/ISSUE_TEMPLATE/1_2_native_image_build_time_bug_report.yml)
- [.github/ISSUE_TEMPLATE/1_3_native_image_error_report.yml](.github/ISSUE_TEMPLATE/1_3_native_image_error_report.yml)
- [.github/ISSUE_TEMPLATE/2_issues_truffle.md](.github/ISSUE_TEMPLATE/2_issues_truffle.md)
- [.github/ISSUE_TEMPLATE/3_issues_tools.md](.github/ISSUE_TEMPLATE/3_issues_tools.md)
- [.github/ISSUE_TEMPLATE/4_issues_llvm.md](.github/ISSUE_TEMPLATE/4_issues_llvm.md)
- [.github/ISSUE_TEMPLATE/5_issues_other.md](.github/ISSUE_TEMPLATE/5_issues_other.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CENSUS.md](CENSUS.md)
- [CODING_ASSISTANTS.md](CODING_ASSISTANTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [compiler/README.md](compiler/README.md)
- [compiler/docs/Debugging.md](compiler/docs/Debugging.md)
- [compiler/docs/IDEs.md](compiler/docs/IDEs.md)
- [docs/README.md](docs/README.md)
- [docs/graalvm-as-a-platform/graalvm-as-a-platform.md](docs/graalvm-as-a-platform/graalvm-as-a-platform.md)
- [docs/graalvm-as-a-platform/implement-instrument.md](docs/graalvm-as-a-platform/implement-instrument.md)
- [docs/graalvm-as-a-platform/implement-language.md](docs/graalvm-as-a-platform/implement-language.md)
- [docs/introduction.md](docs/introduction.md)
- [docs/reference-manual/embedding/embed-languages.md](docs/reference-manual/embedding/embed-languages.md)
- [docs/reference-manual/graalvm-updater.md](docs/reference-manual/graalvm-updater.md)
- [docs/reference-manual/java-on-truffle/Demos.md](docs/reference-manual/java-on-truffle/Demos.md)
- [docs/reference-manual/java-on-truffle/FAQ.md](docs/reference-manual/java-on-truffle/FAQ.md)
- [docs/reference-manual/java-on-truffle/HotSwap.md](docs/reference-manual/java-on-truffle/HotSwap.md)
- [docs/reference-manual/java-on-truffle/ImplementationDetails.md](docs/reference-manual/java-on-truffle/ImplementationDetails.md)
- [docs/reference-manual/java-on-truffle/Interoperability.md](docs/reference-manual/java-on-truffle/Interoperability.md)
- [docs/reference-manual/java-on-truffle/README.md](docs/reference-manual/java-on-truffle/README.md)
- [docs/reference-manual/languages.md](docs/reference-manual/languages.md)
- [docs/reference-manual/llvm/Compatibility.md](docs/reference-manual/llvm/Compatibility.md)
- [docs/reference-manual/llvm/Compiling.md](docs/reference-manual/llvm/Compiling.md)
- [docs/reference-manual/llvm/Debugging.md](docs/reference-manual/llvm/Debugging.md)
- [docs/reference-manual/llvm/Interoperability.md](docs/reference-manual/llvm/Interoperability.md)
- [docs/reference-manual/llvm/README.md](docs/reference-manual/llvm/README.md)
- [docs/reference-manual/polyglot-programming.md](docs/reference-manual/polyglot-programming.md)
- [docs/reference-manual/reference-manuals.md](docs/reference-manual/reference-manuals.md)
- [docs/tools/chrome-debugger.md](docs/tools/chrome-debugger.md)
- [docs/tools/code-coverage.md](docs/tools/code-coverage.md)
- [docs/tools/dap.md](docs/tools/dap.md)
- [docs/tools/ideal-graph-visualizer.md](docs/tools/ideal-graph-visualizer.md)
- [docs/tools/lsp.md](docs/tools/lsp.md)
- [docs/tools/profiling.md](docs/tools/profiling.md)
- [docs/tools/tools.md](docs/tools/tools.md)
- [docs/tools/visualvm.md](docs/tools/visualvm.md)
- [docs/tools/vscode/graalvm/README.md](docs/tools/vscode/graalvm/README.md)
- [docs/tools/vscode/graalvm/polyglot-runtime.md](docs/tools/vscode/graalvm/polyglot-runtime.md)
- [docs/tools/vscode/graalvm/visualvm-integration.md](docs/tools/vscode/graalvm/visualvm-integration.md)
- [espresso-shared/src/com.oracle.truffle.espresso.classfile/src/com/oracle/truffle/espresso/classfile/bytecode/BytecodeStream.java](espresso-shared/src/com.oracle.truffle.espresso.classfile/src/com/oracle/truffle/espresso/classfile/bytecode/BytecodeStream.java)
- [espresso-shared/src/com.oracle.truffle.espresso.classfile/src/com/oracle/truffle/espresso/classfile/bytecode/Bytecodes.java](espresso-shared/src/com.oracle.truffle.espresso.classfile/src/com/oracle/truffle/espresso/classfile/bytecode/Bytecodes.java)
- [espresso-shared/src/com.oracle.truffle.espresso.classfile/src/com/oracle/truffle/espresso/classfile/bytecode/Bytes.java](espresso-shared/src/com.oracle.truffle.espresso.classfile/src/com/oracle/truffle/espresso/classfile/bytecode/Bytes.java)
- [espresso/CHANGELOG.md](espresso/CHANGELOG.md)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/bytecode/BranchProfileHelper.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/bytecode/BranchProfileHelper.java)
- [sdk/README.md](sdk/README.md)
- [substratevm/README.md](substratevm/README.md)
- [sulong/README.md](sulong/README.md)
- [tools/README.md](tools/README.md)
- [truffle/CONTRIBUTING.md](truffle/CONTRIBUTING.md)
- [truffle/README.md](truffle/README.md)
- [truffle/docs/AOT.md](truffle/docs/AOT.md)
- [truffle/docs/AOTOverview.md](truffle/docs/AOTOverview.md)
- [truffle/docs/AuxiliaryEngineCachingEnterprise.md](truffle/docs/AuxiliaryEngineCachingEnterprise.md)
- [truffle/docs/BranchInstrumentation.md](truffle/docs/BranchInstrumentation.md)
- [truffle/docs/DynamicObjectModel.md](truffle/docs/DynamicObjectModel.md)
- [truffle/docs/Inlining.md](truffle/docs/Inlining.md)
- [truffle/docs/InteropMigration.md](truffle/docs/InteropMigration.md)
- [truffle/docs/LanguageTutorial.md](truffle/docs/LanguageTutorial.md)
- [truffle/docs/Languages.md](truffle/docs/Languages.md)
- [truffle/docs/NFI.md](truffle/docs/NFI.md)
- [truffle/docs/Profiling.md](truffle/docs/Profiling.md)
- [truffle/docs/README.md](truffle/docs/README.md)
- [truffle/docs/SpecializationHistogram.md](truffle/docs/SpecializationHistogram.md)
- [truffle/docs/SpecializationTesting.md](truffle/docs/SpecializationTesting.md)
- [truffle/docs/TraversingCompilationQueue.md](truffle/docs/TraversingCompilationQueue.md)
- [truffle/docs/TruffleLibraries.md](truffle/docs/TruffleLibraries.md)
- [truffle/docs/splitting/MonomorphizationUseCases.md](truffle/docs/splitting/MonomorphizationUseCases.md)
- [truffle/docs/splitting/ReportingPolymorphism.md](truffle/docs/splitting/ReportingPolymorphism.md)
- [truffle/docs/splitting/Splitting.md](truffle/docs/splitting/Splitting.md)
- [truffle/src/com.oracle.truffle.api.dsl.test/src/com/oracle/truffle/api/dsl/test/AlwaysGenerateOnlySlowPath.java](truffle/src/com.oracle.truffle.api.dsl.test/src/com/oracle/truffle/api/dsl/test/AlwaysGenerateOnlySlowPath.java)
- [truffle/src/com.oracle.truffle.api.dsl.test/src/com/oracle/truffle/api/dsl/test/SpecializationSlowPathOnlyModeTest.java](truffle/src/com.oracle.truffle.api.dsl.test/src/com/oracle/truffle/api/dsl/test/SpecializationSlowPathOnlyModeTest.java)
- [truffle/src/com.oracle.truffle.api.dsl.test/src/com/oracle/truffle/api/dsl/test/examples/AOTTutorial.java](truffle/src/com.oracle.truffle.api.dsl.test/src/com/oracle/truffle/api/dsl/test/examples/AOTTutorial.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/AcceptsTest.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/AcceptsTest.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/CachedLibrarySharingTest.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/CachedLibrarySharingTest.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/ExportSharingTest.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/ExportSharingTest.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/MessageLegacyTest.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/MessageLegacyTest.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/ReflectiveExportTest.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/ReflectiveExportTest.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/examples/ArrayStrategy1.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/examples/ArrayStrategy1.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/examples/ArrayStrategy2.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/examples/ArrayStrategy2.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/examples/ArrayStrategy3.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/examples/ArrayStrategy3.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/examples/DynamicDispatchExample.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/examples/DynamicDispatchExample.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/examples/ReflectiveCallExample.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/examples/ReflectiveCallExample.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/examples/ReflectiveExportExample.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/examples/ReflectiveExportExample.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/examples/TaintTrackingExample.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/examples/TaintTrackingExample.java)
- [truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/CachedLibrary.java](truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/CachedLibrary.java)
- [truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/package-info.java](truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/package-info.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/java/model/CodeVariableElement.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/java/model/CodeVariableElement.java)
- [vm/GRAALVM-README.md](vm/GRAALVM-README.md)
- [vm/README.md](vm/README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the GraalVM architecture, explaining the major components and how they interact to provide polyglot execution capabilities and ahead-of-time (AOT) compilation to native executables. It covers the SDK layer, Truffle language implementation framework, Graal compiler, SubstrateVM native image technology, and the component-based distribution system.

GraalVM compiles applications ahead of time into standalone binaries that start instantly, provide peak performance with no warmup, and use fewer resources [README.md:5-5]().

## GraalVM Component Architecture

GraalVM is organized as a layered system where components register themselves and contribute to the final distribution. The architecture enables both polyglot language execution on the JVM (JIT mode) and ahead-of-time compilation to standalone native executables via SubstrateVM.

### System Component Map

The following diagram bridges the high-level system concepts to the specific code entities and directories found in the repository.

```mermaid
graph TB
    subgraph "Public APIs & SDK [sdk/]"
        PolyglotAPI["org.graalvm.polyglot<br/>(Context, Engine, Value)"]
        NativeImageAPI["org.graalvm.nativeimage<br/>(Isolates, CEntryPoint)"]
    end
    
    subgraph "Language Framework [truffle/]"
        TruffleAPI["com.oracle.truffle.api<br/>(TruffleLanguage, Node)"]
        TruffleDSL["com.oracle.truffle.api.dsl<br/>(Specialization)"]
    end
    
    subgraph "Compiler Infrastructure [compiler/]"
        GraalComp["jdk.graal.compiler<br/>(GraalCompiler)"]
        JVMCI["jdk.internal.vm.ci<br/>(JVMCI Interface)"]
    end
    
    subgraph "Native Image [substratevm/]"
        SVM_Core["com.oracle.svm.core<br/>(SubstrateVM Runtime)"]
        SVM_Hosted["com.oracle.svm.hosted<br/>(NativeImageGenerator)"]
    end

    subgraph "Language Implementations"
        Espresso["espresso/<br/>(Java on Truffle)"]
        Sulong["sulong/<br/>(LLVM on Truffle)"]
        Wasm["wasm/<br/>(GraalWasm)"]
        TRegex["regex/<br/>(Regex Engine)"]
    end

    PolyglotAPI --> TruffleAPI
    TruffleAPI --> Espresso
    TruffleAPI --> Sulong
    TruffleAPI --> Wasm
    
    GraalComp --> JVMCI
    JVMCI --> SVM_Hosted
    SVM_Hosted --> SVM_Core
    
    Espresso --> TRegex
```

**Sources:**
- [README.md:28-48]()
- [docs/introduction.md:38-42]()

## Core Components

### GraalVM SDK

The SDK layer provides the long-term supported APIs of GraalVM [README.md:40-40](). It is the primary entry point for developers embedding GraalVM into Java applications.

*   **Polyglot API**: Located in `org.graalvm.polyglot`, it allows embedding and running code from guest languages (JavaScript, Python, Ruby, etc.) in Java host applications [docs/reference-manual/embedding/embed-languages.md:28-31]().
*   **Native Image API**: Provides annotations and interfaces for controlling the AOT compilation process and interacting with the SubstrateVM runtime.

**Sources:**
- [README.md:40-40]()
- [docs/reference-manual/embedding/embed-languages.md:28-33]()

### Truffle Language Implementation Framework

Truffle is an open-source library for building tools and programming languages as interpreters for self-modifying Abstract Syntax Trees (ASTs) [truffle/docs/README.md:9-10]().

*   **TruffleLanguage**: The base class that every language implementation must subclass [truffle/docs/README.md:53-53]().
*   **AST Interpreters**: Truffle simplifies language implementation by automatically deriving high-performance code from AST interpreters through partial evaluation [truffle/docs/README.md:47-49]().
*   **Instrumentation**: Truffle provides a language-agnostic framework for building tools like debuggers and profilers via the `TruffleInstrument` class [truffle/docs/README.md:72-74]().

**Sources:**
- [truffle/docs/README.md:9-15]()
- [truffle/docs/README.md:47-53]()
- [truffle/docs/README.md:72-74]()

### Graal Compiler

The Graal compiler is a modern, versatile dynamic compiler written in Java [README.md:35-35](). It integrates with the HotSpot JVM via the JVMCI (JVM Compiler Interface) [compiler/README.md:3-3]().

*   **JIT Mode**: In standard JVM execution, Graal acts as a high-performance Just-In-Time compiler, often used as a replacement for the C2 compiler.
*   **AOT Mode**: In Native Image, Graal performs the compilation of the reachable code discovered during static analysis into machine code [compiler/README.md:98-102]().
*   **libgraal**: To improve performance and isolation, the compiler itself can be compiled into a native shared library using Native Image, separating its memory usage from the application heap [compiler/README.md:98-102]().

**Sources:**
- [README.md:35-35]()
- [compiler/README.md:3-5]()
- [compiler/README.md:98-102]()

### SubstrateVM (Native Image)

SubstrateVM is the framework that enables Ahead-of-Time (AOT) compilation of Java applications into standalone native binaries [README.md:41-41]().

*   **Closed World Assumption**: GraalVM's static analysis requires an explicit list of dynamic features (reflection, serialization) used by the application, as it excludes unreachable code to reduce attack surface and binary size [docs/introduction.md:23-23]().
*   **Static Analysis**: The generator performs points-to analysis to find all reachable methods and fields starting from the main entry point.
*   **Snapshotting**: Parts of the application can be initialized at build time, and their state is saved into the "image heap" for near-instant startup [docs/introduction.md:21-21]().

**Sources:**
- [README.md:41-41]()
- [docs/introduction.md:21-23]()

## Language Runtimes

GraalVM ships with several languages implemented using the Truffle framework.

| Language | Directory | Description |
| :--- | :--- | :--- |
| **Espresso** | `espresso/` | A meta-circular Java bytecode interpreter [README.md:38-38](). It allows running Java on Truffle for better isolation and polyglot interop [docs/reference-manual/java-on-truffle/README.md:19-27](). |
| **Sulong** | `sulong/` | An engine for running LLVM bitcode [README.md:42-42](). |
| **GraalWasm** | `wasm/` | An engine for running WebAssembly programs [README.md:47-47](). |
| **TRegex** | `regex/` | A regular expression engine shared by other GraalVM languages [README.md:39-39](). |

### Espresso Architecture

Espresso implements the Java Virtual Machine Specification as a Truffle interpreter, reusing the existing standard library and implementing the `libjvm.so` API [docs/reference-manual/java-on-truffle/README.md:13-15]().

```mermaid
graph LR
    subgraph "Host VM (HotSpot or Native Image)"
        HostRuntime["Host Runtime"]
    end
    
    subgraph "Espresso (Guest VM)"
        TruffleBridge["Truffle Framework"]
        BytecodeInterp["espresso.nodes.BytecodeNode"]
        GuestStack["Guest Stack / Frame"]
        KlassRepo["espresso.runtime.Klass"]
    end

    HostRuntime -- "Polyglot API" --> TruffleBridge
    TruffleBridge --> BytecodeInterp
    BytecodeInterp --> KlassRepo
    BytecodeInterp --> GuestStack
```

**Sources:**
- [docs/reference-manual/java-on-truffle/README.md:13-20]()
- [README.md:38-47]()

## Distribution and Build

The GraalVM distribution is assembled using a specialized tool called `mx` [vm/README.md:32-33]().

*   **Suites**: A suite is an `mx` construct defining dependencies, source locations, and build results [vm/README.md:136-141]().
*   **Base Package**: The base GraalVM package contains the SDK, the Graal JIT compiler, SubstrateVM, and the Truffle framework [vm/README.md:4-5]().
*   **JVMCI-Enabled JDK**: Building GraalVM requires a JDK that supports the JVM Compiler Interface, typically a LabsJDK [vm/README.md:62-65]().

**Sources:**
- [vm/README.md:4-5]()
- [vm/README.md:32-33]()
- [vm/README.md:136-141]()

---

