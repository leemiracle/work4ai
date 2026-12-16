# Page: GraalVM Overview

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

# Page: Build System and Configuration

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common.json](common.json)
- [compiler/mx.compiler/mx_compiler.py](compiler/mx.compiler/mx_compiler.py)
- [compiler/mx.compiler/suite.py](compiler/mx.compiler/suite.py)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckLTSTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckLTSTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMain.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMain.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMaxValueTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMaxValueTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMiscTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMiscTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckOpenJDKTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckOpenJDKTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckVendorTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckVendorTest.java)
- [compiler/src/jdk.graal.compiler/.checkstyle_checks.xml](compiler/src/jdk.graal.compiler/.checkstyle_checks.xml)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/JVMCIVersionCheck.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/JVMCIVersionCheck.java)
- [espresso/mx.espresso/mx_espresso.py](espresso/mx.espresso/mx_espresso.py)
- [espresso/mx.espresso/suite.py](espresso/mx.espresso/suite.py)
- [regex/mx.regex/mx_regex.py](regex/mx.regex/mx_regex.py)
- [regex/mx.regex/suite.py](regex/mx.regex/suite.py)
- [sdk/mx.sdk/mx_sdk.py](sdk/mx.sdk/mx_sdk.py)
- [sdk/mx.sdk/mx_sdk_shaded.py](sdk/mx.sdk/mx_sdk_shaded.py)
- [sdk/mx.sdk/mx_sdk_toolchain.py](sdk/mx.sdk/mx_sdk_toolchain.py)
- [sdk/mx.sdk/mx_sdk_vm.py](sdk/mx.sdk/mx_sdk_vm.py)
- [sdk/mx.sdk/mx_sdk_vm_impl.py](sdk/mx.sdk/mx_sdk_vm_impl.py)
- [sdk/mx.sdk/mx_sdk_vm_ng.py](sdk/mx.sdk/mx_sdk_vm_ng.py)
- [sdk/mx.sdk/suite.py](sdk/mx.sdk/suite.py)
- [sdk/src/org.graalvm.launcher.native/src/launcher.cc](sdk/src/org.graalvm.launcher.native/src/launcher.cc)
- [substratevm/mx.substratevm/mx_substratevm.py](substratevm/mx.substratevm/mx_substratevm.py)
- [substratevm/mx.substratevm/suite.py](substratevm/mx.substratevm/suite.py)
- [sulong/mx.sulong/mx_sulong.py](sulong/mx.sulong/mx_sulong.py)
- [sulong/mx.sulong/mx_sulong_fuzz.py](sulong/mx.sulong/mx_sulong_fuzz.py)
- [sulong/mx.sulong/mx_sulong_path_helpers.py](sulong/mx.sulong/mx_sulong_path_helpers.py)
- [sulong/mx.sulong/mx_sulong_suite_constituents.py](sulong/mx.sulong/mx_sulong_suite_constituents.py)
- [sulong/mx.sulong/suite.py](sulong/mx.sulong/suite.py)
- [sulong/tests/toolchain-launchers-tests/CMakeLists.txt](sulong/tests/toolchain-launchers-tests/CMakeLists.txt)
- [sulong/tests/toolchain-launchers-tests/runner.cpp](sulong/tests/toolchain-launchers-tests/runner.cpp)
- [tools/mx.tools/mx_tools.py](tools/mx.tools/mx_tools.py)
- [tools/mx.tools/suite.py](tools/mx.tools/suite.py)
- [truffle/mx.truffle/mx_truffle.py](truffle/mx.truffle/mx_truffle.py)
- [truffle/mx.truffle/suite.py](truffle/mx.truffle/suite.py)
- [visualizer/mx.visualizer/mx_visualizer.py](visualizer/mx.visualizer/mx_visualizer.py)
- [vm/mx.vm/mx_vm.py](vm/mx.vm/mx_vm.py)
- [vm/mx.vm/suite.py](vm/mx.vm/suite.py)
- [wasm/mx.wasm/suite.py](wasm/mx.wasm/suite.py)

</details>



This document describes the build system and configuration for the GraalVM project, explaining how the components are organized, built, and assembled into distributions. The build system manages dependencies between components, compilation processes, and the creation of final products including both JVM-based and native image distributions.

## Overview

GraalVM uses a custom build tool called `mx` that orchestrates the build process across multiple suites (components). This tool handles dependency resolution, compilation, testing, and the creation of distributions.

Title: mx Build Tool Interaction
```mermaid
flowchart TD
    MX["mx Build Tool"]
    MX --> CMDS["Commands"]
    MX --> SUITES["Suites"]
    MX --> DIST["Distribution"]
    
    CMDS --> CMD1["mx build"]
    CMDS --> CMD2["mx clean"]
    CMDS --> CMD3["mx gate"]
    CMDS --> CMD4["mx vm"]
    
    SUITES --> S1["compiler"]
    SUITES --> S2["sdk"]
    SUITES --> S3["truffle"]
    SUITES --> S4["substratevm"]
    SUITES --> S5["vm"]
    SUITES --> S6["sulong"]
    SUITES --> S7["espresso"]
    
    DIST --> D1["GraalVM CE"]
    DIST --> D2["GraalVM EE"]
    DIST --> D3["Language-specific distributions"]
```

Sources:
- [vm/mx.vm/suite.py:1-40]()
- [substratevm/mx.substratevm/mx_substratevm.py:46-70]()
- [common.json:7-10]()

## Suite Structure

The codebase is organized into "suites," each representing a major component of GraalVM. Each suite is defined by a `suite.py` file that specifies its metadata, dependencies, projects, and distribution information.

Title: Suite Dependency Hierarchy
```mermaid
flowchart TD
    VM["vm (coordinator)"] --> SDK["sdk (common APIs)"]
    VM --> COMPILER["compiler (Graal compiler)"]
    VM --> SVN["substratevm (Native Image)"]
    VM --> TRUFFLE["truffle (language framework)"]
    
    TRUFFLE --> SULONG["sulong (LLVM runtime)"]
    TRUFFLE --> ESPRESSO["espresso (Java on Truffle)"]
    TRUFFLE --> WASM["wasm (WebAssembly)"]
    
    COMPILER --> SDK
    SVN --> COMPILER
    
    style VM stroke-width:2px
```

Each suite typically contains:

| Element | Description |
|---------|-------------|
| `name` | The suite identifier [vm/mx.vm/suite.py:2]() |
| `version` | The version number (e.g., "25.1.0") [vm/mx.vm/suite.py:3]() |
| `imports` | Dependencies on other suites [vm/mx.vm/suite.py:22-31]() |
| `libraries` | External library dependencies [substratevm/mx.substratevm/suite.py:41-97]() |
| `projects` | Software components defined by the suite [compiler/mx.compiler/suite.py:138-200]() |
| `distributions` | Deliverable artifacts produced by the suite [vm/mx.vm/suite.py:88-99]() |

Sources:
- [compiler/mx.compiler/suite.py:1-44]()
- [truffle/mx.truffle/suite.py:41-68]()
- [substratevm/mx.substratevm/suite.py:1-39]()
- [sulong/mx.sulong/suite.py:1-28]()

## Projects and Dependencies

Projects are defined within suites and represent individual components that can be built and packaged. Projects can depend on each other, and the build system resolves these dependencies to determine the build order.

### Project Types

- **Java projects**: Most common, defined with source directories and dependencies [compiler/mx.compiler/suite.py:142-156]()
- **Native projects**: C/C++ code, often using specialized builders like `CMakeNinjaProject` [compiler/mx.compiler/mx_compiler.py:45]()
- **Distribution projects**: For creating deliverable artifacts [vm/mx.vm/suite.py:88-99]()

### Project Definition Example

The `jdk.graal.compiler` project in the `compiler` suite depends on `sdk:WORD`, `sdk:COLLECTIONS`, and `truffle:TRUFFLE_COMPILER` [compiler/mx.compiler/suite.py:158-166](). It also specifies module requirements for `jdk.internal.vm.ci` [compiler/mx.compiler/suite.py:168-170]().

Sources:
- [truffle/mx.truffle/suite.py:41-68]()
- [substratevm/mx.substratevm/suite.py:2-39]()
- [compiler/mx.compiler/suite.py:138-200]()

## Build System Commands

The `mx` tool provides commands for various build operations. In `mx_substratevm.py`, the build directory is determined by `svmbuild_dir` [substratevm/mx.substratevm/mx_substratevm.py:122-126]().

| Command | Description |
|---------|-------------|
| `mx build` | Compiles all projects in the current suite |
| `mx clean` | Removes build artifacts |
| `mx gate` | Runs verification tasks via `mx_gate` [compiler/mx.compiler/mx_compiler.py:47]() |
| `mx vm` | Builds a GraalVM distribution |
| `mx unittest` | Invokes the unit testing framework [compiler/mx.compiler/mx_compiler.py:49-50]() |

Sources:
- [substratevm/mx.substratevm/mx_substratevm.py:46-61]()
- [compiler/mx.compiler/mx_compiler.py:26-63]()

## GraalVM Component Architecture

GraalVM is constructed from a collection of registered components. Each component has metadata that describes its dependencies, its content, and how it integrates with other components. For details, see [Component Model and Registration](#2.1).

Title: Component to Code Mapping
```mermaid
flowchart TD
    REG["mx_sdk_vm.register_graalvm_component"] --> COMP["GraalVmComponent Class"]
    COMP --> ATTR1["name: 'VisualVM'"]
    COMP --> ATTR2["short_name: 'vvm'"]
    COMP --> ATTR3["suite: _suite ('vm')"]
    
    subgraph "Code Entities"
        SDK_VM["mx_sdk_vm.py"]
        VM_PY["vm/mx.vm/mx_vm.py"]
        SDK_IMPL["mx_sdk_vm_impl.py"]
    end
    
    REG --- VM_PY
    COMP --- SDK_VM
```

### Component Registration

Components are registered using the `GraalVmComponent` class [vm/mx.vm/mx_vm.py:55-65](). This registration includes defining `license_files`, `dependencies`, and `support_distributions` [vm/mx.vm/mx_vm.py:60-63]().

Sources:
- [vm/mx.vm/mx_vm.py:55-80]()
- [sdk/mx.sdk/mx_sdk_vm_impl.py:96-120]()

### VM Configuration

VM configurations define collections of components that form a complete GraalVM distribution. The `community` configuration is registered with a specific list of short names like `cmp`, `gvm`, and `ni` [vm/mx.vm/mx_vm.py:96-99]().

Sources:
- [vm/mx.vm/mx_vm.py:83-116]()
- [sdk/mx.sdk/mx_sdk_vm_impl.py:120-178]()

## JDK Version Management

GraalVM requires specific JDK versions for building and running. These are defined in `common.json` [common.json:10-58](). The build system strictly enforces that Graal requires JDK 25 or later [compiler/mx.compiler/mx_compiler.py:169-171]().

### JVMCI Compatibility

The build system performs a `_check_jvmci_version` to ensure the host JDK supports the minimum JVMCI API required by Graal [compiler/mx.compiler/mx_compiler.py:174-187](). This involves running a Java utility `JVMCIVersionCheck.java` to compare versions [compiler/mx.compiler/mx_compiler.py:113-118]().

Sources:
- [common.json:10-60]()
- [compiler/mx.compiler/mx_compiler.py:78-196]()
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/JVMCIVersionCheck.java:1-100]()

## CI and Benchmarking

The build system integrates with a complex CI infrastructure and benchmarking framework. Benchmarks are registered via `mx_vm_benchmark.register_graalvm_vms()` [vm/mx.vm/mx_vm.py:122-123](). For details, see [Benchmarking and CI Infrastructure](#2.2).

Sources:
- [vm/mx.vm/mx_vm.py:122-123]()
- [compiler/mx.compiler/mx_compiler.py:43-62]()
- [truffle/mx.truffle/mx_truffle.py:84-117]()

## Distribution Creation

The final GraalVM distribution is assembled by resolving component dependencies and creating a layout. The `registered_graalvm_components` function calculates the list of components to include, handling stage1 and final stage requirements [sdk/mx.sdk/mx_sdk_vm_impl.py:120-178]().

Sources:
- [sdk/mx.sdk/mx_sdk_vm_impl.py:120-178]()
- [vm/mx.vm/mx_vm.py:83-116]()

---

# Page: Component Model and Registration

# Component Model and Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/mx.compiler/mx_compiler.py](compiler/mx.compiler/mx_compiler.py)
- [compiler/mx.compiler/suite.py](compiler/mx.compiler/suite.py)
- [espresso/mx.espresso/mx_espresso.py](espresso/mx.espresso/mx_espresso.py)
- [espresso/mx.espresso/suite.py](espresso/mx.espresso/suite.py)
- [regex/mx.regex/mx_regex.py](regex/mx.regex/mx_regex.py)
- [regex/mx.regex/suite.py](regex/mx.regex/suite.py)
- [sdk/mx.sdk/mx_sdk.py](sdk/mx.sdk/mx_sdk.py)
- [sdk/mx.sdk/mx_sdk_shaded.py](sdk/mx.sdk/mx_sdk_shaded.py)
- [sdk/mx.sdk/mx_sdk_toolchain.py](sdk/mx.sdk/mx_sdk_toolchain.py)
- [sdk/mx.sdk/mx_sdk_vm.py](sdk/mx.sdk/mx_sdk_vm.py)
- [sdk/mx.sdk/mx_sdk_vm_impl.py](sdk/mx.sdk/mx_sdk_vm_impl.py)
- [sdk/mx.sdk/mx_sdk_vm_ng.py](sdk/mx.sdk/mx_sdk_vm_ng.py)
- [sdk/mx.sdk/suite.py](sdk/mx.sdk/suite.py)
- [sdk/src/org.graalvm.launcher.native/src/launcher.cc](sdk/src/org.graalvm.launcher.native/src/launcher.cc)
- [sdk/src/org.graalvm.launcher/src/org/graalvm/launcher/AbstractLanguageLauncher.java](sdk/src/org.graalvm.launcher/src/org/graalvm/launcher/AbstractLanguageLauncher.java)
- [sdk/src/org.graalvm.launcher/src/org/graalvm/launcher/LanguageLauncherBase.java](sdk/src/org.graalvm.launcher/src/org/graalvm/launcher/LanguageLauncherBase.java)
- [sdk/src/org.graalvm.launcher/src/org/graalvm/launcher/Launcher.java](sdk/src/org.graalvm.launcher/src/org/graalvm/launcher/Launcher.java)
- [sdk/src/org.graalvm.launcher/src/org/graalvm/launcher/MultiLanguageShell.java](sdk/src/org.graalvm.launcher/src/org/graalvm/launcher/MultiLanguageShell.java)
- [sdk/src/org.graalvm.options/src/org/graalvm/options/OptionCategory.java](sdk/src/org.graalvm.options/src/org/graalvm/options/OptionCategory.java)
- [sdk/src/org.graalvm.options/src/org/graalvm/options/OptionDescriptor.java](sdk/src/org.graalvm.options/src/org/graalvm/options/OptionDescriptor.java)
- [sdk/src/org.graalvm.options/src/org/graalvm/options/OptionDescriptors.java](sdk/src/org.graalvm.options/src/org/graalvm/options/OptionDescriptors.java)
- [sdk/src/org.graalvm.options/src/org/graalvm/options/OptionKey.java](sdk/src/org.graalvm.options/src/org/graalvm/options/OptionKey.java)
- [sdk/src/org.graalvm.options/src/org/graalvm/options/OptionMap.java](sdk/src/org.graalvm.options/src/org/graalvm/options/OptionMap.java)
- [sdk/src/org.graalvm.options/src/org/graalvm/options/OptionType.java](sdk/src/org.graalvm.options/src/org/graalvm/options/OptionType.java)
- [sdk/src/org.graalvm.options/src/org/graalvm/options/OptionValues.java](sdk/src/org.graalvm.options/src/org/graalvm/options/OptionValues.java)
- [substratevm/mx.substratevm/mx_substratevm.py](substratevm/mx.substratevm/mx_substratevm.py)
- [substratevm/mx.substratevm/suite.py](substratevm/mx.substratevm/suite.py)
- [sulong/mx.sulong/mx_sulong.py](sulong/mx.sulong/mx_sulong.py)
- [sulong/mx.sulong/mx_sulong_fuzz.py](sulong/mx.sulong/mx_sulong_fuzz.py)
- [sulong/mx.sulong/mx_sulong_path_helpers.py](sulong/mx.sulong/mx_sulong_path_helpers.py)
- [sulong/mx.sulong/mx_sulong_suite_constituents.py](sulong/mx.sulong/mx_sulong_suite_constituents.py)
- [sulong/mx.sulong/suite.py](sulong/mx.sulong/suite.py)
- [sulong/tests/toolchain-launchers-tests/CMakeLists.txt](sulong/tests/toolchain-launchers-tests/CMakeLists.txt)
- [sulong/tests/toolchain-launchers-tests/runner.cpp](sulong/tests/toolchain-launchers-tests/runner.cpp)
- [tools/mx.tools/mx_tools.py](tools/mx.tools/mx_tools.py)
- [tools/mx.tools/suite.py](tools/mx.tools/suite.py)
- [truffle/mx.truffle/mx_truffle.py](truffle/mx.truffle/mx_truffle.py)
- [truffle/mx.truffle/suite.py](truffle/mx.truffle/suite.py)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/option/OptionProcessorTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/option/OptionProcessorTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ContextAPITest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ContextAPITest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ContextAPITestInternalLanguage.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ContextAPITestInternalLanguage.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ContextAPITestLanguage.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ContextAPITestLanguage.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/EngineAPITest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/EngineAPITest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/EngineAPITestLanguage.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/EngineAPITestLanguage.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/LanguageSPITest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/LanguageSPITest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/LanguageSPITestLanguage.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/LanguageSPITestLanguage.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/SourceAPITestLanguage.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/SourceAPITestLanguage.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/Option.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/Option.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/OptionProcessor.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/OptionProcessor.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/OptionValuesImpl.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/OptionValuesImpl.java)
- [visualizer/mx.visualizer/mx_visualizer.py](visualizer/mx.visualizer/mx_visualizer.py)
- [vm/mx.vm/ce](vm/mx.vm/ce)
- [vm/mx.vm/ce-aarch64](vm/mx.vm/ce-aarch64)
- [vm/mx.vm/ce-aarch64-complete](vm/mx.vm/ce-aarch64-complete)
- [vm/mx.vm/ce-complete](vm/mx.vm/ce-complete)
- [vm/mx.vm/ce-darwin-aarch64](vm/mx.vm/ce-darwin-aarch64)
- [vm/mx.vm/ce-darwin-aarch64-complete](vm/mx.vm/ce-darwin-aarch64-complete)
- [vm/mx.vm/ce-fastr](vm/mx.vm/ce-fastr)
- [vm/mx.vm/ce-llvm](vm/mx.vm/ce-llvm)
- [vm/mx.vm/ce-no_native](vm/mx.vm/ce-no_native)
- [vm/mx.vm/ce-nodejs](vm/mx.vm/ce-nodejs)
- [vm/mx.vm/ce-test](vm/mx.vm/ce-test)
- [vm/mx.vm/ce-win](vm/mx.vm/ce-win)
- [vm/mx.vm/ce-win-complete](vm/mx.vm/ce-win-complete)
- [vm/mx.vm/libgraal](vm/mx.vm/libgraal)
- [vm/mx.vm/mx_vm.py](vm/mx.vm/mx_vm.py)
- [vm/mx.vm/suite.py](vm/mx.vm/suite.py)
- [wasm/mx.wasm/suite.py](wasm/mx.wasm/suite.py)

</details>



## Purpose and Scope

This document explains the GraalVM component architecture and how components (languages, tools, launchers, libraries) are registered and assembled into the final GraalVM distribution. It covers component types, the registration API exposed by `mx_sdk_vm`, and how components contribute files and artifacts to the distribution layout.

For information about the mx build tool itself and suite structure, see [Build System and Configuration](#2). For details on CI and benchmarking infrastructure, see [Benchmarking and CI Infrastructure](#2.2).

## Component Architecture Overview

GraalVM is composed of modular components that are registered through the mx build system. Each component represents a distinct piece of functionality (a language runtime, tool, compiler infrastructure, etc.) and declares its dependencies, artifacts, and installation layout.

Title: Component Registration and Assembly Flow
```mermaid
graph TB
    subgraph "Component Registration"
        Suite["Suite Definition<br/>(suite.py)"]
        RegCall["register_graalvm_component()"]
        ComponentObj["GraalVmComponent<br/>Instance"]
    end
    
    subgraph "Component Registry"
        Registry["_graalvm_components<br/>Dictionary"]
        ByName["_graalvm_components_by_name<br/>Dictionary"]
    end
    
    subgraph "Distribution Assembly"
        Filter["registered_graalvm_components()"]
        DepsResolve["Dependency Resolution"]
        LayoutGen["BaseGraalVmLayoutDistribution"]
    end
    
    Suite --> RegCall
    RegCall --> ComponentObj
    ComponentObj --> Registry
    ComponentObj --> ByName
    
    Registry --> Filter
    Filter --> DepsResolve
    DepsResolve --> LayoutGen
```
Sources: [sdk/mx.sdk/mx_sdk_vm.py:70-100](), [sdk/mx.sdk/mx_sdk_vm_impl.py:97-178]()

## Component Types

GraalVM defines a hierarchy of component types, each with specific semantics about where they are installed and how they integrate with the JDK:

| Component Type | Installation Base | Purpose |
|----------------|------------------|---------|
| `GraalVmComponent` | `<jdk_base>/` | Generic component at JDK root |
| `GraalVmJdkComponent` | `<jdk_base>/lib/` | JDK library component |
| `GraalVmJreComponent` | `<jre_base>/lib/` | JRE library component |
| `GraalVmLanguage` | `<jre_base>/languages/` | Language implementation |
| `GraalVmTool` | `<jre_base>/tools/` | Development tool |
| `GraalVmSvmTool` | `<svm_base>/tools/` | Native Image specific tool |
| `GraalVMSvmMacro` | `<svm_base>/macros/` | Native Image macro definition |
| `GraalVmJvmciComponent` | Special handling for JVMCI jars | JVMCI integration |

Sources: [sdk/mx.sdk/mx_sdk_vm_impl.py:181-208](), [sdk/mx.sdk/mx_sdk.py:1-100]()

### Component Class Hierarchy

Title: Component Type Inheritance
```mermaid
classDiagram
    class GraalVmComponent {
        +name: str
        +short_name: str
        +dir_name: str
        +license_files: list
        +jar_distributions: list
        +support_distributions: list
        +launcher_configs: list
        +library_configs: list
        +dependencies: list
    }
    
    class GraalVmJreComponent {
        <<extends GraalVmComponent>>
    }
    
    class GraalVmJdkComponent {
        <<extends GraalVmComponent>>
    }
    
    class GraalVmLanguage {
        <<extends GraalVmJreComponent>>
        +support_distributions (with resources)
    }
    
    class GraalVmTool {
        <<extends GraalVmJreComponent>>
    }
    
    class GraalVmSvmTool {
        <<extends GraalVmJreComponent>>
    }
    
    class GraalVMSvmMacro {
        <<extends GraalVmComponent>>
        +image_config: LauncherConfig
    }
    
    class GraalVmJvmciComponent {
        <<extends GraalVmComponent>>
        +jvmci_jars: list
    }
    
    GraalVmComponent <|-- GraalVmJreComponent
    GraalVmComponent <|-- GraalVmJdkComponent
    GraalVmComponent <|-- GraalVmJvmciComponent
    GraalVmComponent <|-- GraalVMSvmMacro
    GraalVmJreComponent <|-- GraalVmLanguage
    GraalVmJreComponent <|-- GraalVmTool
    GraalVmJreComponent <|-- GraalVmSvmTool
```
Sources: [sdk/mx.sdk/mx_sdk.py:1-500]()

## Component Registration

Components are registered using the `mx_sdk_vm.register_graalvm_component()` function, typically in the `mx.<suite>/mx_<suite>.py` file of each suite. This function adds the component to global registries indexed by both `short_name` and `name`.

### Registration Example: GraalVM License Component

Title: Component Registration Sequence
```mermaid
sequenceDiagram
    participant Suite as vm/mx.vm/mx_vm.py
    participant API as mx_sdk_vm.register_graalvm_component()
    participant Registry as _graalvm_components
    
    Suite->>API: register_graalvm_component(GraalVmComponent(...))
    Note over Suite,API: suite='vm'<br/>name='GraalVM license files'<br/>short_name='gvm'<br/>dir_name='.'
    API->>Registry: _graalvm_components['gvm'] = component
    API->>Registry: _graalvm_components_by_name['GraalVM license files'] = component
```
Sources: [vm/mx.vm/mx_vm.py:55-65](), [sdk/mx.sdk/mx_sdk_vm.py:70-100]()

### Component Declaration Fields

The following table shows the key fields used when registering a component:

| Field | Type | Purpose |
|-------|------|---------|
| `suite` | `Suite` | The mx suite defining this component |
| `name` | `str` | Full component name (e.g., "GraalVM license files") |
| `short_name` | `str` | Short identifier (e.g., "gvm") |
| `dir_name` | `str` | Directory name within component base path |
| `license_files` | `list[str]` | License file paths relative to support distribution |
| `third_party_license_files` | `list[str]` | Third-party license files |
| `dependencies` | `list[str]` | Component dependencies by short_name |
| `jar_distributions` | `list[str]` | JAR distributions to include |
| `support_distributions` | `list[str]` | Support file distributions |
| `launcher_configs` | `list[LauncherConfig]` | Launcher specifications |
| `library_configs` | `list[LibraryConfig]` | Native library specifications |
| `provided_executables` | `list[tuple]` | Additional executables provided |
| `stability` | `str` | "supported", "experimental", etc. |

Sources: [sdk/mx.sdk/mx_sdk.py:1-300]()

## Component Contribution Mechanisms

Components contribute to the final GraalVM distribution through several mechanisms:

### JAR Distributions

Components specify JAR distributions that are placed in the component's directory:

Title: JAR Distribution Placement
```mermaid
graph LR
    Component["GraalVmComponent"]
    JarDists["jar_distributions<br/>['TRUFFLE_API', 'TRUFFLE_NFI']"]
    BuilderJars["builder_jar_distributions<br/>['TRUFFLE_NFI_NATIVE']"]
    JvmciJars["jvmci_parent_jars<br/>['TRUFFLE_COMPILER']"]
    BootJars["boot_jars<br/>['TRUFFLE_API']"]
    
    ComponentBase["<jre_base>/languages/nfi/"]
    BuilderBase["<jre_base>/languages/nfi/builder/"]
    JvmciBase["<jre_base>/lib/jvmci/"]
    
    Component --> JarDists
    Component --> BuilderJars
    Component --> JvmciJars
    Component --> BootJars
    
    JarDists --> ComponentBase
    BuilderJars --> BuilderBase
    JvmciJars --> ComponentBase
    BootJars --> JvmciBase
```
Sources: [sdk/mx.sdk/mx_sdk_vm_impl.py:500-533]()

### Launcher Configurations

Launchers are defined using `LauncherConfig` objects that specify how to build and install executable launchers:

Title: Launcher Build and Installation
```mermaid
graph TB
    LauncherConfig["LauncherConfig<br/>(destination, jar_distributions, main_class)"]
    
    NativeLauncher["Native Image Launcher<br/>GraalVmNativeImage"]
    BashLauncher["Bash Launcher<br/>GraalVmBashLauncher"]
    
    LauncherProj["GraalVmLauncher<br/>Build Project"]
    
    ComponentDest["<component_base>/bin/<launcher>"]
    JRELinks["<jre_base>/bin/<launcher>"]
    
    LauncherConfig --> |"stage1=True"| BashLauncher
    LauncherConfig --> |"stage1=False"| NativeLauncher
    
    BashLauncher --> LauncherProj
    NativeLauncher --> LauncherProj
    
    LauncherProj --> ComponentDest
    ComponentDest --> |"default_symlinks=True"| JRELinks
```
Sources: [sdk/mx.sdk/mx_sdk_vm_impl.py:564-593](), [sdk/mx.sdk/mx_sdk_vm_impl.py:1700-1900]()

### Library Configurations

Native libraries are defined using `LibraryConfig` objects:

Title: Native Library Contribution
```mermaid
graph TB
    LibraryConfig["LibraryConfig<br/>(destination, jar_distributions, build_args)"]
    
    NativeLib["Native Image Library<br/>GraalVmNativeImage"]
    
    LibProj["GraalVmLibrary<br/>Build Project"]
    
    LibDest["<jre_base>/lib/<library>.so"]
    
    LibraryConfig --> NativeLib
    NativeLib --> LibProj
    LibProj --> LibDest
```
Sources: [sdk/mx.sdk/mx_sdk_vm_impl.py:594-640]()

### Support Distributions

Support distributions are extracted into the component's directory and contain resources, native libraries, and other supporting files:

Title: Support Distribution Content Extraction
```mermaid
graph LR
    SupportDist["Support Distribution<br/>(LayoutDirDistribution)"]
    
    Resources["resources/<br/>files"]
    Licenses["LICENSE.txt"]
    NativeLibs["lib/<br/>native libraries"]
    Headers["include/<br/>header files"]
    
    ComponentBase["<component_base>/"]
    
    SupportDist --> Resources
    SupportDist --> Licenses
    SupportDist --> NativeLibs
    SupportDist --> Headers
    
    Resources --> ComponentBase
    Licenses --> ComponentBase
    NativeLibs --> ComponentBase
    Headers --> ComponentBase
```
Sources: [sdk/mx.sdk/mx_sdk_vm_impl.py:503-530]()

## VM Configuration and Component Selection

VM configurations define which components are included in a particular GraalVM distribution. These are registered using `mx_sdk_vm.register_vm_config()` and reference components by their `short_name`.

### VM Configuration Registration

Title: VM Config Registry Structure
```mermaid
graph TB
    VMConfig["register_vm_config()"]
    
    ConfigName["config_name: 'community'"]
    ComponentList["components: ['cmp', 'gvm', 'ni', 'svm', ...]"]
    Suite["suite: vm"]
    EnvFile["env_file: 'ce'"]
    
    Registry["_vm_configs<br/>list"]
    
    VMConfig --> ConfigName
    VMConfig --> ComponentList
    VMConfig --> Suite
    VMConfig --> EnvFile
    
    ConfigName --> Registry
    ComponentList --> Registry
    Suite --> Registry
    EnvFile --> Registry
```
Sources: [vm/mx.vm/mx_vm.py:95-111](), [sdk/mx.sdk/mx_sdk_vm.py:1-100]()

### Component Selection and Dependency Resolution

When building a GraalVM distribution, the system resolves which components to include:

Title: Dependency Resolution Logic
```mermaid
graph TB
    Input["VM Config Components<br/>+ Command Line Args"]
    
    IncludeList["Components Include List<br/>_components_include_list()"]
    ExcludeList["Excluded Components<br/>_excluded_components()"]
    
    DepsResolve["Dependency Resolution<br/>add_dependencies()"]
    
    Stage1Check{"stage1?"}
    
    Stage1Components["Stage1 Components<br/>(includes SVM for building)"]
    FinalComponents["Final Components<br/>(includes all selected)"]
    
    Registry["registered_graalvm_components(stage1)"]
    
    Input --> IncludeList
    Input --> ExcludeList
    
    IncludeList --> DepsResolve
    ExcludeList --> DepsResolve
    
    DepsResolve --> Stage1Check
    
    Stage1Check --> |"True"| Stage1Components
    Stage1Check --> |"False"| FinalComponents
    
    Stage1Components --> Registry
    FinalComponents --> Registry
```
Sources: [sdk/mx.sdk/mx_sdk_vm_impl.py:120-178]()

The `registered_graalvm_components()` function performs the following steps:

1. Parses command-line arguments to determine included/excluded components [sdk/mx.sdk/mx_sdk_vm_impl.py:126-128]().
2. Adds default components from `default_components` list [sdk/mx.sdk/mx_sdk_vm_impl.py:149-149]().
3. Transitively resolves dependencies via `component.direct_dependencies()` [sdk/mx.sdk/mx_sdk_vm_impl.py:146-146]().
4. For `stage1` builds, ensures Native Image components (`ni` or `niee`) and SVM support for Truffle NFI (`svmnfi`) are included to enable building native launchers [sdk/mx.sdk/mx_sdk_vm_impl.py:154-168]().

## Distribution Assembly

The `BaseGraalVmLayoutDistribution` class orchestrates the assembly of components into the final distribution layout:

Title: Layout Distribution Assembly
```mermaid
graph TB
    BaseLayout["BaseGraalVmLayoutDistribution"]
    
    JDKBase["Base JDK<br/>graalvm-jimage"]
    Components["Component Registry<br/>registered_graalvm_components()"]
    
    LayoutDict["layout: dict[dest, sources]"]
    
    AddBase["_add() base JDK files"]
    AddJars["_add() JAR distributions"]
    AddLaunchers["_add() launchers + symlinks"]
    AddLibs["_add() native libraries"]
    AddSupport["_add() support distributions"]
    AddLicenses["_add() license files"]
    AddMacros["_add_native_image_macro()"]
    
    FinalLayout["Final Distribution Layout"]
    
    BaseLayout --> JDKBase
    BaseLayout --> Components
    
    JDKBase --> LayoutDict
    Components --> LayoutDict
    
    LayoutDict --> AddBase
    LayoutDict --> AddJars
    LayoutDict --> AddLaunchers
    LayoutDict --> AddLibs
    LayoutDict --> AddSupport
    LayoutDict --> AddLicenses
    LayoutDict --> AddMacros
    
    AddBase --> FinalLayout
    AddJars --> FinalLayout
    AddLaunchers --> FinalLayout
    AddLibs --> FinalLayout
    AddSupport --> FinalLayout
    AddLicenses --> FinalLayout
    AddMacros --> FinalLayout
```
Sources: [sdk/mx.sdk/mx_sdk_vm_impl.py:263-680]()

### Component Base Path Calculation

Each component type has a specific base path in the distribution calculated by `_get_component_type_base()`:

Title: Component Base Path Selection
```mermaid
graph LR
    Component["Component"]
    
    TypeCheck{"Component Type"}
    
    Language["<jre_base>/languages/<dir_name>/"]
    Tool["<jre_base>/tools/<dir_name>/"]
    SvmTool["<svm_base>/tools/<dir_name>/"]
    JdkComp["<jdk_base>/lib/<dir_name>/"]
    JreComp["<jre_base>/lib/<dir_name>/"]
    SvmMacro["<svm_base>/macros/<dir_name>/"]
    Generic["<jdk_base>/<dir_name>/"]
    
    Component --> TypeCheck
    
    TypeCheck --> |"GraalVmLanguage"| Language
    TypeCheck --> |"GraalVmTool"| Tool
    TypeCheck --> |"GraalVmSvmTool"| SvmTool
    TypeCheck --> |"GraalVmJdkComponent"| JdkComp
    TypeCheck --> |"GraalVmJreComponent"| JreComp
    TypeCheck --> |"GraalVMSvmMacro"| SvmMacro
    TypeCheck --> |"GraalVmComponent"| Generic
```
Sources: [sdk/mx.sdk/mx_sdk_vm_impl.py:181-208]()

### Layout Priority and Override Rules

When multiple components contribute to the same destination path, the component with the highest priority wins (lower numerical value means higher priority):

Title: Priority Override Mechanism
```mermaid
graph TB
    Dest["Destination Path"]
    
    Comp1["Component A<br/>priority=100"]
    Comp2["Component B<br/>priority=50"]
    
    Check{"priority comparison"}
    
    Skip["Skip lower priority<br/>component"]
    Override["Override previous<br/>with higher priority"]
    
    Final["Final layout entry"]
    
    Dest --> Check
    Comp1 --> Check
    Comp2 --> Check
    
    Check --> |"Comp2.priority <= Comp1.priority"| Skip
    Check --> |"Comp2.priority > Comp1.priority"| Override
    
    Override --> Final
```
Sources: [sdk/mx.sdk/mx_sdk_vm_impl.py:336-362]()

## Component Priority System

Components are assigned priority values that determine precedence when multiple components contribute to the same location. Lower priority values indicate higher precedence:

| Priority | Typical Use |
|----------|-------------|
| 0-10 | Core infrastructure (compiler, SVM) |
| 20-30 | Languages |
| 40-50 | Tools |
| 90+ | Optional components |

The `_get_main_component()` function selects the component with the lowest priority value as the "main" component for a group of components with native launchers [sdk/mx.sdk/mx_sdk_vm_impl.py:229-242]().

## Stage1 vs Final Distribution

GraalVM uses a two-stage build process to handle Native Image launchers:

Title: Two-Stage Build Process
```mermaid
graph TB
    Stage1["Stage1 Distribution<br/>stage1=True"]
    Final["Final Distribution<br/>stage1=False"]
    
    BaseLaunchers["Bash/Java Launchers"]
    NativeLaunchers["Native Image Launchers"]
    
    BuildTools["SVM/Native Image<br/>(for building)"]
    RuntimeComponents["All Selected Components"]
    
    Stage1 --> BaseLaunchers
    Stage1 --> BuildTools
    Stage1 --> |"builds"| NativeLaunchers
    
    NativeLaunchers --> Final
    Final --> RuntimeComponents
```
Sources: [sdk/mx.sdk/mx_sdk_vm_impl.py:264-273](), [sdk/mx.sdk/mx_sdk_vm_impl.py:441-470]()

**Stage1 Distribution:**
- Includes SubstrateVM/Native Image even if not in final distribution to facilitate AOT compilation of launchers [sdk/mx.sdk/mx_sdk_vm_impl.py:165-168]().
- Uses bash launchers or Java-based launchers.
- Purpose: Build native launchers for the final distribution.

**Final Distribution:**
- Uses native launchers built by stage1.
- Only includes components specified in the selected VM configuration [vm/mx.vm/mx_vm.py:96-115]().

## Example: Truffle NFI Component Registration

The Truffle NFI (Native Function Interface) component is registered to provide low-level native access.

Title: NFI Registration Components
```mermaid
graph LR
    NFIComp["GraalVmLanguage: 'nfi'"]
    Jars["Jars: TRUFFLE_NFI"]
    Support["Support: TRUFFLE_NFI_NATIVE"]
    Lib["Library: libtrufflenfi"]
    
    NFIComp --> Jars
    NFIComp --> Support
    NFIComp --> Lib
```
Sources: [sdk/mx.sdk/mx_sdk_vm_impl.py:155-161](), [truffle/mx.truffle/mx_truffle.py:79-82]() (Support Distributions in `mx_truffle.py`)

This creates a component that:
- Is installed under `<jre_base>/languages/nfi/`.
- Includes the `TRUFFLE_NFI` JAR distribution.
- Extracts native support files and builds the `libtrufflenfi` native library.

---

# Page: Benchmarking and CI Infrastructure

# Benchmarking and CI Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-graalvm.yml](.github/workflows/build-graalvm.yml)
- [.github/workflows/cdt-inspect.yml](.github/workflows/cdt-inspect.yml)
- [.github/workflows/macaron-check-github-actions.yml](.github/workflows/macaron-check-github-actions.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/micronaut-compatibility-preserve-crema.yml](.github/workflows/micronaut-compatibility-preserve-crema.yml)
- [.github/workflows/micronaut-future-defaults.yml](.github/workflows/micronaut-future-defaults.yml)
- [.github/workflows/micronaut-template.yml](.github/workflows/micronaut-template.yml)
- [.github/workflows/micronaut.yml](.github/workflows/micronaut.yml)
- [.github/workflows/ni-layers.yml](.github/workflows/ni-layers.yml)
- [.github/workflows/quarkus-future-defaults.yml](.github/workflows/quarkus-future-defaults.yml)
- [.github/workflows/quarkus-template.yml](.github/workflows/quarkus-template.yml)
- [.github/workflows/quarkus.yml](.github/workflows/quarkus.yml)
- [.github/workflows/reachability-metadata-compatibility-preserve-crema.yml](.github/workflows/reachability-metadata-compatibility-preserve-crema.yml)
- [.github/workflows/reachability-metadata-future-defaults.yml](.github/workflows/reachability-metadata-future-defaults.yml)
- [.github/workflows/reachability-metadata-template.yml](.github/workflows/reachability-metadata-template.yml)
- [.github/workflows/reachability-metadata.yml](.github/workflows/reachability-metadata.yml)
- [.github/workflows/spring-future-defaults.yml](.github/workflows/spring-future-defaults.yml)
- [.github/workflows/spring-template.yml](.github/workflows/spring-template.yml)
- [.github/workflows/spring.yml](.github/workflows/spring.yml)
- [ci.jsonnet](ci.jsonnet)
- [ci/ci_common/bench-common.libsonnet](ci/ci_common/bench-common.libsonnet)
- [ci/ci_common/ci-check.libsonnet](ci/ci_common/ci-check.libsonnet)
- [ci/ci_common/ci-resources.libsonnet](ci/ci_common/ci-resources.libsonnet)
- [ci/ci_common/common.jsonnet](ci/ci_common/common.jsonnet)
- [ci/ci_common/musl-common.libsonnet](ci/ci_common/musl-common.libsonnet)
- [ci/common.jsonnet](ci/common.jsonnet)
- [compiler/ci/ci_common/benchmark-builders.jsonnet](compiler/ci/ci_common/benchmark-builders.jsonnet)
- [compiler/ci/ci_common/benchmark-suites.libsonnet](compiler/ci/ci_common/benchmark-suites.libsonnet)
- [compiler/ci/ci_common/compiler-common.libsonnet](compiler/ci/ci_common/compiler-common.libsonnet)
- [compiler/ci/ci_common/gate.jsonnet](compiler/ci/ci_common/gate.jsonnet)
- [compiler/ci/ci_includes/baseline-benchmarks.jsonnet](compiler/ci/ci_includes/baseline-benchmarks.jsonnet)
- [compiler/ci/ci_includes/bootstrap_extra.libsonnet](compiler/ci/ci_includes/bootstrap_extra.libsonnet)
- [compiler/mx.compiler/mx_graal_benchmark.py](compiler/mx.compiler/mx_graal_benchmark.py)
- [compiler/mx.compiler/mx_graal_tools.py](compiler/mx.compiler/mx_graal_tools.py)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/LambdaStableNameTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/LambdaStableNameTest.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/ProfileReplaySupport.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/ProfileReplaySupport.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/java/LambdaUtils.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/java/LambdaUtils.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/java/StableMethodNameFormatter.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/java/StableMethodNameFormatter.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/nodes/OptimizationLog.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/nodes/OptimizationLog.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/nodes/OptimizationLogImpl.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/nodes/OptimizationLogImpl.java)
- [espresso/ci/ci.jsonnet](espresso/ci/ci.jsonnet)
- [espresso/ci/ci_common/common.jsonnet](espresso/ci/ci_common/common.jsonnet)
- [graal-common.json](graal-common.json)
- [regex/ci/ci.jsonnet](regex/ci/ci.jsonnet)
- [sdk/ci/ci.jsonnet](sdk/ci/ci.jsonnet)
- [sdk/mx.sdk/mx_sdk_benchmark.py](sdk/mx.sdk/mx_sdk_benchmark.py)
- [substratevm/ci/ci.jsonnet](substratevm/ci/ci.jsonnet)
- [substratevm/ci/ci_common/svm-gate.libsonnet](substratevm/ci/ci_common/svm-gate.libsonnet)
- [substratevm/docs/README.md](substratevm/docs/README.md)
- [substratevm/docs/module-system/ModuleSystemSupportHosted.md](substratevm/docs/module-system/ModuleSystemSupportHosted.md)
- [substratevm/docs/module-system/ModuleSystemSupportRuntime.md](substratevm/docs/module-system/ModuleSystemSupportRuntime.md)
- [substratevm/mx.substratevm/mx_substratevm_benchmark.py](substratevm/mx.substratevm/mx_substratevm_benchmark.py)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/lambda/LambdaProxyRenamingSubstitutionProcessor.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/lambda/LambdaProxyRenamingSubstitutionProcessor.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/lambda/StableLambdaProxyNameFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/lambda/StableLambdaProxyNameFeature.java)
- [substratevm/src/com.oracle.svm.shared/src/com/oracle/svm/shared/util/ModuleSupport.java](substratevm/src/com.oracle.svm.shared/src/com/oracle/svm/shared/util/ModuleSupport.java)
- [substratevm/src/com.oracle.svm.truffle.tck/src/META-INF/native-image/native-image.properties](substratevm/src/com.oracle.svm.truffle.tck/src/META-INF/native-image/native-image.properties)
- [substratevm/src/com.oracle.svm.truffle.tck/src/com/oracle/svm/truffle/tck/AbstractMethodListParser.java](substratevm/src/com.oracle.svm.truffle.tck/src/com/oracle/svm/truffle/tck/AbstractMethodListParser.java)
- [substratevm/src/com.oracle.svm.truffle.tck/src/com/oracle/svm/truffle/tck/AllowListParser.java](substratevm/src/com.oracle.svm.truffle.tck/src/com/oracle/svm/truffle/tck/AllowListParser.java)
- [substratevm/src/com.oracle.svm.truffle.tck/src/com/oracle/svm/truffle/tck/PermissionsFeature.java](substratevm/src/com.oracle.svm.truffle.tck/src/com/oracle/svm/truffle/tck/PermissionsFeature.java)
- [substratevm/src/com.oracle.svm.truffle.tck/src/com/oracle/svm/truffle/tck/PrivilegedListParser.java](substratevm/src/com.oracle.svm.truffle.tck/src/com/oracle/svm/truffle/tck/PrivilegedListParser.java)
- [substratevm/src/com.oracle.svm.truffle.tck/src/com/oracle/svm/truffle/tck/resources/jdk_allowed_methods.json](substratevm/src/com.oracle.svm.truffle.tck/src/com/oracle/svm/truffle/tck/resources/jdk_allowed_methods.json)
- [sulong/ci/ci.jsonnet](sulong/ci/ci.jsonnet)
- [sulong/ci/ci_common/sulong-common.jsonnet](sulong/ci/ci_common/sulong-common.jsonnet)
- [sulong/mx.sulong/mx_sulong_gate.py](sulong/mx.sulong/mx_sulong_gate.py)
- [tools/ci/ci.jsonnet](tools/ci/ci.jsonnet)
- [truffle/ci/ci.jsonnet](truffle/ci/ci.jsonnet)
- [truffle/src/com.oracle.truffle.tck.tests.language/src/com/oracle/truffle/tck/tests/language/TCKSmokeTestLanguage.java](truffle/src/com.oracle.truffle.tck.tests.language/src/com/oracle/truffle/tck/tests/language/TCKSmokeTestLanguage.java)
- [visualizer/IdealGraphVisualizer/application/pom.xml](visualizer/IdealGraphVisualizer/application/pom.xml)
- [visualizer/IdealGraphVisualizer/application/src/main/resources/idealgraphvisualizer.conf](visualizer/IdealGraphVisualizer/application/src/main/resources/idealgraphvisualizer.conf)
- [visualizer/IdealGraphVisualizer/pom.xml](visualizer/IdealGraphVisualizer/pom.xml)
- [vm/ce-release-artifacts.json](vm/ce-release-artifacts.json)
- [vm/ci/ci_common/common-bench.jsonnet](vm/ci/ci_common/common-bench.jsonnet)
- [vm/ci/ci_common/common-runspec.jsonnet](vm/ci/ci_common/common-runspec.jsonnet)
- [vm/ci/ci_common/common.jsonnet](vm/ci/ci_common/common.jsonnet)
- [vm/ci/ci_common/libgraal.jsonnet](vm/ci/ci_common/libgraal.jsonnet)
- [vm/ci/ci_includes/vm-native.jsonnet](vm/ci/ci_includes/vm-native.jsonnet)
- [vm/ci/ci_includes/vm.jsonnet](vm/ci/ci_includes/vm.jsonnet)
- [vm/mx.vm/mx_vm_benchmark.py](vm/mx.vm/mx_vm_benchmark.py)
- [vm/mx.vm/mx_vm_gate.py](vm/mx.vm/mx_vm_gate.py)
- [wasm/ci/ci.jsonnet](wasm/ci/ci.jsonnet)
- [wasm/ci/ci_common/common.jsonnet](wasm/ci/ci_common/common.jsonnet)
- [wasm/mx.wasm/truffle.tck.permissions/unsafe_excludes.json](wasm/mx.wasm/truffle.tck.permissions/unsafe_excludes.json)
- [web-image/ci/ci.jsonnet](web-image/ci/ci.jsonnet)
- [web-image/ci/ci_common/common.jsonnet](web-image/ci/ci_common/common.jsonnet)
- [web-image/ci/ci_common/wi-run-spec.jsonnet](web-image/ci/ci_common/wi-run-spec.jsonnet)
- [web-image/src/com.oracle.svm.hosted.webimage.test/src/com/oracle/svm/hosted/webimage/test/util/JTTTestSuite.java](web-image/src/com.oracle.svm.hosted.webimage.test/src/com/oracle/svm/hosted/webimage/test/util/JTTTestSuite.java)
- [web-image/src/com.oracle.svm.hosted.webimage/src/com/oracle/svm/hosted/webimage/codegen/ClosureCompilerSupport.java](web-image/src/com.oracle.svm.hosted.webimage/src/com/oracle/svm/hosted/webimage/codegen/ClosureCompilerSupport.java)
- [web-image/src/com.oracle.svm.webimage.jtt/src/META-INF/native-image/native-image.properties](web-image/src/com.oracle.svm.webimage.jtt/src/META-INF/native-image/native-image.properties)
- [web-image/src/com.oracle.svm.webimage.thirdparty/src/com/oracle/svm/webimage/thirdparty/JavaScriptBodyFeature.java](web-image/src/com.oracle.svm.webimage.thirdparty/src/com/oracle/svm/webimage/thirdparty/JavaScriptBodyFeature.java)

</details>



This document describes the benchmarking framework and continuous integration (CI) infrastructure used within GraalVM. It covers the architecture of benchmark suites, how they're executed, and how the CI system is configured to run performance tests and collect metrics.

## Overview of Benchmarking Infrastructure

GraalVM's benchmarking infrastructure is designed to support a variety of benchmark types, execution modes, and reporting mechanisms. The framework allows benchmarking the compiler, language implementations, and native images across different platforms.

```mermaid
flowchart TD
    classDef core fill:#f9f9f9,stroke:#333,stroke-width:2px
    classDef suite fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef vm fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    MxBenchmark["mx_benchmark\nBase Framework"] --> MxSdkBenchmark["mx_sdk_benchmark\nGraalVM SDK Extensions"]
    MxSdkBenchmark --> MxVmBenchmark["mx_vm_benchmark\nVM-specific Benchmarks"]
    MxSdkBenchmark --> MxGraalBenchmark["mx_graal_benchmark\nCompiler Benchmarks"]
    MxSdkBenchmark --> MxSubstrateBenchmark["mx_substratevm_benchmark\nNative Image Benchmarks"]
    
    MxVmBenchmark --> PolyBench["PolyBenchBenchmarkSuite"]
    MxVmBenchmark --> FileSizeBench["FileSizeBenchmarkSuite"]
    MxVmBenchmark --> AgentScriptJs["AgentScriptJsBenchmarkSuite"]
    
    MxGraalBenchmark --> CompilerMetrics["CompilerMetricsBenchmarkMixin"]
    CompilerMetrics --> MetricValueRule["MetricValueRule"]
    
    MxSubstrateBenchmark --> RenaissanceNative["RenaissanceNativeImageBenchmarkSuite"]
    MxSubstrateBenchmark --> JMHNative["JMHNativeImageBenchmarkMixin"]
    
    class MxBenchmark,MxSdkBenchmark,MxVmBenchmark,MxGraalBenchmark,MxSubstrateBenchmark core
    class PolyBench,FileSizeBench,AgentScriptJs,RenaissanceNative,JMHNative suite
    class CompilerMetrics,MetricValueRule suite
```

Sources: [vm/mx.vm/mx_vm_benchmark.py:43-121](), [sdk/mx.sdk/mx_sdk_benchmark.py:81-116](), [compiler/mx.compiler/mx_graal_benchmark.py:82-137](), [substratevm/mx.substratevm/mx_substratevm_benchmark.py:36-42]().

## Benchmark Suite Architecture

The benchmarking infrastructure is organized around benchmark suites, which are collections of related benchmarks. Each suite defines how to execute the benchmarks, how to parse results, and how to report metrics.

```mermaid
classDiagram
    class VmBenchmarkSuite {
        +group()
        +subgroup()
        +name() 
        +version()
        +benchmarkList(bmSuiteArgs)
        +run(benchmarks, bmSuiteArgs)
        +rules(output, benchmarks, bmSuiteArgs)
        +get_vm_registry()
    }
    
    class OutputCapturingJavaVm {
        +rules(output, benchmarks, bmSuiteArgs)
    }

    class JvmciJdkVm {
        +raw_name
        +raw_config_name
        +extra_args
        +get_jdk()
        +generate_java_command(args)
    }
    
    class AgentScriptJsBenchmarkSuite {
        +createVmCommandLineArgs(benchmarks, runArgs)
        +successPatterns()
        +failurePatterns()
    }
    
    class FileSizeBenchmarkSuite {
        +SZ_MSG_PATTERN
        +SZ_RGX_PATTERN
        +runAndReturnStdOut(benchmarks, bmSuiteArgs)
    }

    VmBenchmarkSuite <|-- AgentScriptJsBenchmarkSuite
    VmBenchmarkSuite <|-- FileSizeBenchmarkSuite
    OutputCapturingJavaVm <|-- JvmciJdkVm
```

Sources: [vm/mx.vm/mx_vm_benchmark.py:43-120](), [vm/mx.vm/mx_vm_benchmark.py:121-200](), [sdk/mx.sdk/mx_sdk_benchmark.py:144-180]().

### Benchmark Types

The framework supports several types of benchmarks:

1.  **AgentScript JS** - Benchmarks utilizing the GraalVM Insight mechanism [vm/mx.vm/mx_vm_benchmark.py:43-51]().
2.  **File Size** - Benchmarks measuring binary size of compiled artifacts, including GraalVM base distributions and standalones [vm/mx.vm/mx_vm_benchmark.py:121-185]().
3.  **Renaissance** - Real-world JVM workloads [sdk/mx.sdk/mx_sdk_benchmark.py:104-107]().
4.  **DaCapo** and **Scala DaCapo** - Standard Java and Scala benchmark suites [sdk/mx.sdk/mx_sdk_benchmark.py:84-91]().
5.  **JMH** - Java Microbenchmark Harness integration for Native Image [compiler/mx.compiler/mx_graal_benchmark.py:34-36]().

### VM Configurations

The framework manages multiple VM variants for benchmarking, particularly for the Graal compiler:

*   **Compiler Variants**: Defined by `_graal_variants` including configurations like `no-tiered-comp`, `economy`, and various GC settings (`serialgc`, `g1gc`, `zgc`) [compiler/mx.compiler/mx_graal_benchmark.py:41-62]().
*   **JVMCI JDK VM**: A specialized VM implementation that requires specific JDK tags (e.g., `jvmci`) and handles extra command-line arguments [sdk/mx.sdk/mx_sdk_benchmark.py:144-168]().

## CI Infrastructure

The CI infrastructure uses Jsonnet to define a complex matrix of jobs, platforms, and configurations. It orchestrates builds across Linux (AMD64, AArch64), Darwin (AArch64), and Windows (AMD64).

### CI Configuration Structure

The CI system is centralized in `ci.jsonnet`, which imports component-specific configurations:

```mermaid
flowchart TD
    classDef file fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    MainCI["ci.jsonnet"] --> VM_CI["vm/ci/ci_includes/vm.jsonnet"]
    MainCI --> Compiler_CI["compiler/ci/ci.jsonnet"]
    MainCI --> Substrate_CI["substratevm/ci/ci.jsonnet"]
    
    VM_CI --> Common_VM["vm/ci/ci_common/common.jsonnet"]
    Common_VM --> Graal_Common["ci/ci_common/common.jsonnet"]
    
    class MainCI,VM_CI,Compiler_CI,Substrate_CI,Common_VM,Graal_Common file
```

Sources: [ci.jsonnet:1-43](), [vm/ci/ci_includes/vm.jsonnet:1-8]().

### Job Types and Platforms

Jobs are categorized by targets such as `gate` (pre-merge), `post-merge`, `daily`, and `deploy` [ci.jsonnet:54-59](). The configuration defines standard environments:

*   **Linux**: `vm_linux_amd64` (Oracle Linux), `vm_linux_amd64_ubuntu` [vm/ci/ci_common/common.jsonnet:81-87]().
*   **Darwin**: `vm_darwin_aarch64` [vm/ci/ci_common/common.jsonnet:95-100]().
*   **Windows**: `vm_windows_amd64` [vm/ci/ci_common/common.jsonnet:102-107]().

### CI Logic and Mixins

The infrastructure heavily utilizes Jsonnet mixins to apply common settings:

*   **`vm_env_mixin`**: Sets up `JAVA_HOME` and basic JDK version environment variables [vm/ci/ci_common/common.jsonnet:27-34]().
*   **`common_vm`**: Provides the base setup for all VM jobs, including Python version and log collection [vm/ci/ci_common/common.jsonnet:36-41]().
*   **`vm_base`**: A factory function to generate platform-specific job definitions with specified targets and deployment flags [vm/ci/ci_common/common.jsonnet:109-112]().

## Deployment and Artifact Management

The CI system manages the deployment of GraalVM distributions and standalone components to repositories (e.g., `lafo`, `lafo-maven`) [vm/ci/ci_includes/vm.jsonnet:20-21]().

### Artifact Definitions

Artifacts are defined in JSON files specifying OS, architecture, and naming templates:

| Artifact | JDK Version | Platform | Template |
| :--- | :--- | :--- | :--- |
| `graalvm-community` | JDK 25 | linux-amd64 | `{name}-community-{version}-{os}-{arch}` |
| `graaljs` | JDK 25 | darwin-aarch64 | `{name}-community-{version}-macos-{arch}` |
| `graalpy` | JDK 25 | windows-amd64 | `{name}-community-{version}-{os}-{arch}` |

Sources: [vm/ce-release-artifacts.json:2-181]().

### Deployment Tasks

Deployment involves running `mx` commands such as `maven-deploy` and `deploy-artifacts`. These tasks are often triggered in `daily` or `post-merge` targets [vm/ci/ci_common/common.jsonnet:121-135]().

## Gate Tasks and Verification

The `VmGateTasks` class in `mx_vm_gate.py` defines the various tasks executed during the gate phase to ensure code quality and functionality:

*   **Compiler and SVM**: Tasks for testing the core Graal compiler and SubstrateVM [vm/mx.vm/mx_vm_gate.py:59-61]().
*   **Language TCKs**: Native TCK tasks for Truffle languages (Sulong, JS, Python, Wasm) [vm/mx.vm/mx_vm_gate.py:73-77]().
*   **Libgraal Verification**: Specialized checks to ensure `libgraal` does not contain illegal build paths [vm/mx.vm/mx_vm_gate.py:127-143]().

### Verification Utilities

The CI uses `verify_ci` to validate the generated CI configuration and `verify_name` to ensure job names follow standard naming conventions (e.g., `targets-vm-os-arch`) [ci.jsonnet:75](), [vm/ci/ci_common/common.jsonnet:20-25]().

Sources: [vm/mx.vm/mx_vm_gate.py:58-84](), [vm/ci/ci_common/common.jsonnet:20-25]().

---

# Page: Graal Compiler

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

# Page: Truffle Runtime Integration

# Truffle Runtime Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/jdk.graal.compiler.libgraal/src/jdk/graal/compiler/libgraal/truffle/HSTruffleCompilerRuntime.java](compiler/src/jdk.graal.compiler.libgraal/src/jdk/graal/compiler/libgraal/truffle/HSTruffleCompilerRuntime.java)
- [compiler/src/jdk.graal.compiler.libgraal/src/jdk/graal/compiler/libgraal/truffle/LibGraalTruffleEntryPoints.java](compiler/src/jdk.graal.compiler.libgraal/src/jdk/graal/compiler/libgraal/truffle/LibGraalTruffleEntryPoints.java)
- [compiler/src/jdk.graal.compiler.libgraal/src/jdk/graal/compiler/libgraal/truffle/LibGraalTruffleHostEnvironmentLookup.java](compiler/src/jdk.graal.compiler.libgraal/src/jdk/graal/compiler/libgraal/truffle/LibGraalTruffleHostEnvironmentLookup.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/core/test/ProfilingInfoTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/core/test/ProfilingInfoTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/replacements/test/CheckIndexTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/replacements/test/CheckIndexTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/CastExactPartialEvaluationTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/CastExactPartialEvaluationTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/ColdCallTargetDetectionTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/ColdCallTargetDetectionTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/DynamicCompilationThresholdsTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/DynamicCompilationThresholdsTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/JFRPartialEvaluationTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/JFRPartialEvaluationTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/MaximumCompilationsTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/MaximumCompilationsTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/PartialEvaluationTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/PartialEvaluationTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/StaleCompilationTaskTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/StaleCompilationTaskTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/TrufflePreserveFrameStateCleanupPhaseTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/TrufflePreserveFrameStateCleanupPhaseTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/VarHandlePartialEvaluationTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/VarHandlePartialEvaluationTest.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/core/common/type/PrimitiveStamp.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/core/common/type/PrimitiveStamp.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/GraalHotSpotVMConfigAccess.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/GraalHotSpotVMConfigAccess.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/truffle/FlightRecorderInstrumentation.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/truffle/FlightRecorderInstrumentation.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/truffle/KnownTruffleTypes.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/truffle/KnownTruffleTypes.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/truffle/PartialEvaluator.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/truffle/PartialEvaluator.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/truffle/PostPartialEvaluationSuite.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/truffle/PostPartialEvaluationSuite.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/truffle/hotspot/HotSpotPartialEvaluator.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/truffle/hotspot/HotSpotPartialEvaluator.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/truffle/nodes/TrufflePreserveFrameStateNode.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/truffle/nodes/TrufflePreserveFrameStateNode.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/truffle/phases/SetIdentityForValueTypesPhase.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/truffle/phases/SetIdentityForValueTypesPhase.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/truffle/phases/TrufflePreserveFrameStateCleanupPhase.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/truffle/phases/TrufflePreserveFrameStateCleanupPhase.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/meta/SharedConstantReflectionProvider.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/meta/SharedConstantReflectionProvider.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/meta/SubstrateMemoryAccessProvider.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/meta/SubstrateMemoryAccessProvider.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/nodes/SubstrateNarrowOopStamp.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/nodes/SubstrateNarrowOopStamp.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/isolated/IsolateAwareConstantReflectionProvider.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/isolated/IsolateAwareConstantReflectionProvider.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/isolated/IsolateAwareObjectConstantEqualityFeature.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/isolated/IsolateAwareObjectConstantEqualityFeature.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/isolated/IsolatedObjectConstant.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/isolated/IsolatedObjectConstant.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/isolated/IsolatedObjectProxy.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/isolated/IsolatedObjectProxy.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/isolated/IsolatedRuntimeCodeInstaller.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/isolated/IsolatedRuntimeCodeInstaller.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/isolated/IsolatedSpeculationLog.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/isolated/IsolatedSpeculationLog.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/meta/SubstrateConstantReflectionProvider.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/meta/SubstrateConstantReflectionProvider.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/meta/SubstrateMemoryAccessProviderImpl.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/meta/SubstrateMemoryAccessProviderImpl.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedMemoryAccessProvider.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedMemoryAccessProvider.java)
- [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/TruffleBaseFeature.java](substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/TruffleBaseFeature.java)
- [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/TruffleFeature.java](substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/TruffleFeature.java)
- [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleCompiler.java](substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleCompiler.java)
- [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleCompilerImpl.java](substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleCompilerImpl.java)
- [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleRuntime.java](substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleRuntime.java)
- [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleType.java](substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleType.java)
- [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleUniverseFactory.java](substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleUniverseFactory.java)
- [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/TruffleType.java](substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/TruffleType.java)
- [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/isolated/IsolateAwareTruffleCompiler.java](substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/isolated/IsolateAwareTruffleCompiler.java)
- [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/isolated/IsolatedCompilableTruffleAST.java](substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/isolated/IsolatedCompilableTruffleAST.java)
- [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/isolated/IsolatedTruffleCompilationTask.java](substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/isolated/IsolatedTruffleCompilationTask.java)
- [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/isolated/IsolatedTruffleCompilerEventForwarder.java](substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/isolated/IsolatedTruffleCompilerEventForwarder.java)
- [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/isolated/IsolatedTruffleRuntimeSupport.java](substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/isolated/IsolatedTruffleRuntimeSupport.java)
- [truffle/docs/OnStackReplacement.md](truffle/docs/OnStackReplacement.md)
- [truffle/docs/Optimizing.md](truffle/docs/Optimizing.md)
- [truffle/docs/Options.md](truffle/docs/Options.md)
- [truffle/docs/StaticObjectModel.md](truffle/docs/StaticObjectModel.md)
- [truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/TransitionInterceptionTest.java](truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/TransitionInterceptionTest.java)
- [truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/TransitionTracingTest.java](truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/TransitionTracingTest.java)
- [truffle/src/com.oracle.truffle.api.bytecode/src/com/oracle/truffle/api/bytecode/BytecodeRootNode.java](truffle/src/com.oracle.truffle.api.bytecode/src/com/oracle/truffle/api/bytecode/BytecodeRootNode.java)
- [truffle/src/com.oracle.truffle.api.bytecode/src/com/oracle/truffle/api/bytecode/BytecodeTransition.java](truffle/src/com.oracle.truffle.api.bytecode/src/com/oracle/truffle/api/bytecode/BytecodeTransition.java)
- [truffle/src/com.oracle.truffle.api.staticobject.test/src/com/oracle/truffle/api/staticobject/test/BuilderPropertyTest.java](truffle/src/com.oracle.truffle.api.staticobject.test/src/com/oracle/truffle/api/staticobject/test/BuilderPropertyTest.java)
- [truffle/src/com.oracle.truffle.api.staticobject.test/src/com/oracle/truffle/api/staticobject/test/ClassLoaderTest.java](truffle/src/com.oracle.truffle.api.staticobject.test/src/com/oracle/truffle/api/staticobject/test/ClassLoaderTest.java)
- [truffle/src/com.oracle.truffle.api.staticobject.test/src/com/oracle/truffle/api/staticobject/test/InheritanceTest.java](truffle/src/com.oracle.truffle.api.staticobject.test/src/com/oracle/truffle/api/staticobject/test/InheritanceTest.java)
- [truffle/src/com.oracle.truffle.api.staticobject.test/src/com/oracle/truffle/api/staticobject/test/PropertyAccessTest.java](truffle/src/com.oracle.truffle.api.staticobject.test/src/com/oracle/truffle/api/staticobject/test/PropertyAccessTest.java)
- [truffle/src/com.oracle.truffle.api.staticobject.test/src/com/oracle/truffle/api/staticobject/test/StaticObjectModelTest.java](truffle/src/com.oracle.truffle.api.staticobject.test/src/com/oracle/truffle/api/staticobject/test/StaticObjectModelTest.java)
- [truffle/src/com.oracle.truffle.api.staticobject.test/src/com/oracle/truffle/api/staticobject/test/StaticTest.java](truffle/src/com.oracle.truffle.api.staticobject.test/src/com/oracle/truffle/api/staticobject/test/StaticTest.java)
- [truffle/src/com.oracle.truffle.api.staticobject.test/src/com/oracle/truffle/api/staticobject/test/SuperClassAndFactoryTest.java](truffle/src/com.oracle.truffle.api.staticobject.test/src/com/oracle/truffle/api/staticobject/test/SuperClassAndFactoryTest.java)
- [truffle/src/com.oracle.truffle.api.staticobject.test/src/com/oracle/truffle/api/staticobject/test/TutorialTest.java](truffle/src/com.oracle.truffle.api.staticobject.test/src/com/oracle/truffle/api/staticobject/test/TutorialTest.java)
- [truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/ArrayBasedShapeGenerator.java](truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/ArrayBasedShapeGenerator.java)
- [truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/ArrayBasedStaticShape.java](truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/ArrayBasedStaticShape.java)
- [truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/DefaultStaticObjectFactory.java](truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/DefaultStaticObjectFactory.java)
- [truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/DefaultStaticProperty.java](truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/DefaultStaticProperty.java)
- [truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/FieldBasedShapeGenerator.java](truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/FieldBasedShapeGenerator.java)
- [truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/FieldBasedStaticShape.java](truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/FieldBasedStaticShape.java)
- [truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/PodBasedShapeGenerator.java](truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/PodBasedShapeGenerator.java)
- [truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/PodBasedStaticShape.java](truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/PodBasedStaticShape.java)
- [truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/ShapeGenerator.java](truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/ShapeGenerator.java)
- [truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/SomAccessor.java](truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/SomAccessor.java)
- [truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/StaticProperty.java](truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/StaticProperty.java)
- [truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/StaticShape.java](truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/StaticShape.java)
- [truffle/src/com.oracle.truffle.api.test/src/META-INF/native-image/native-image.properties](truffle/src/com.oracle.truffle.api.test/src/META-INF/native-image/native-image.properties)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ContextPreInitializationNativeImageTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ContextPreInitializationNativeImageTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/GR22815Test.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/GR22815Test.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/InternalResourceTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/InternalResourceTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/LoomTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/LoomTest.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/InternalResource.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/InternalResource.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/impl/DefaultRuntimeAccessor.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/impl/DefaultRuntimeAccessor.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/nodes/BytecodeOSRNode.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/nodes/BytecodeOSRNode.java)
- [truffle/src/com.oracle.truffle.attach/src/truffle_attach.c](truffle/src/com.oracle.truffle.attach/src/truffle_attach.c)
- [truffle/src/com.oracle.truffle.compiler/src/com/oracle/truffle/compiler/TruffleCompilerRuntime.java](truffle/src/com.oracle.truffle.compiler/src/com/oracle/truffle/compiler/TruffleCompilerRuntime.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/BytecodeTransitionImplElement.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/BytecodeTransitionImplElement.java)
- [truffle/src/com.oracle.truffle.nfi.backend.libffi/src/com/oracle/truffle/nfi/backend/libffi/LibNFIResource.java](truffle/src/com.oracle.truffle.nfi.backend.libffi/src/com/oracle/truffle/nfi/backend/libffi/LibNFIResource.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/InternalResourceCache.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/InternalResourceCache.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/InternalResourceRoots.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/InternalResourceRoots.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/JDKSupport.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/JDKSupport.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotEngineOptions.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotEngineOptions.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotInstructionTracers.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotInstructionTracers.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/BackgroundCompileQueue.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/BackgroundCompileQueue.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/CompilationTask.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/CompilationTask.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/EngineCacheSupport.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/EngineCacheSupport.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/EngineData.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/EngineData.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/ModulesSupport.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/ModulesSupport.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/OptimizedCallTarget.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/OptimizedCallTarget.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/OptimizedRuntimeOptions.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/OptimizedRuntimeOptions.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/OptimizedRuntimeSupport.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/OptimizedRuntimeSupport.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/OptimizedTruffleRuntime.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/OptimizedTruffleRuntime.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/OptimizedTruffleRuntimeListener.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/OptimizedTruffleRuntimeListener.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/OptimizedTruffleRuntimeListenerDispatcher.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/OptimizedTruffleRuntimeListenerDispatcher.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/debug/JFRListener.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/debug/JFRListener.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/debug/TraceCompilationListener.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/debug/TraceCompilationListener.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/hotspot/HotSpotFastThreadLocal.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/hotspot/HotSpotFastThreadLocal.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/hotspot/HotSpotOptimizedCallTarget.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/hotspot/HotSpotOptimizedCallTarget.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/hotspot/HotSpotThreadLocalHandshake.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/hotspot/HotSpotThreadLocalHandshake.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/hotspot/HotSpotTruffleRuntime.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/hotspot/HotSpotTruffleRuntime.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/hotspot/HotSpotTruffleRuntimeAccess.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/hotspot/HotSpotTruffleRuntimeAccess.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/hotspot/libgraal/LibGraalHotSpotTruffleCompiler.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/hotspot/libgraal/LibGraalHotSpotTruffleCompiler.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/hotspot/libgraal/LibGraalTruffleCompilationSupport.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/hotspot/libgraal/LibGraalTruffleCompilationSupport.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/hotspot/libgraal/TruffleToLibGraalCalls.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/hotspot/libgraal/TruffleToLibGraalCalls.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/hotspot/libgraal/TruffleToLibGraalCalls3.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/hotspot/libgraal/TruffleToLibGraalCalls3.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/jfr/CompilationEvent.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/jfr/CompilationEvent.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/jfr/RootFunctionEvent.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/jfr/RootFunctionEvent.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/jfr/impl/CompilationEventImpl.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/jfr/impl/CompilationEventImpl.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/jfr/impl/CompilationFailureEventImpl.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/jfr/impl/CompilationFailureEventImpl.java)
- [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/jfr/impl/RootFunctionEventImpl.java](truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/jfr/impl/RootFunctionEventImpl.java)

</details>



This document explains how the Graal compiler integrates with Truffle to enable runtime compilation of guest language code. The integration enables Truffle ASTs to be optimized and compiled to machine code through partial evaluation and the Graal compiler infrastructure.

Key components covered:
- `TruffleFeature` - SubstrateVM feature that enables Truffle runtime compilation.
- `OptimizedCallTarget` - Compilable representation of Truffle ASTs.
- `PartialEvaluator` - Converts AST to Graal IR graphs.
- `BackgroundCompileQueue` - Manages asynchronous compilation.
- Runtime compilation support in Native Image.

For the Graal compiler architecture, see page 3. For Truffle language framework details, see page 4.

## Architectural Overview

The Truffle runtime integration consists of several layers that connect guest language execution to native code generation:

**Truffle Runtime Integration Architecture**
```mermaid
flowchart TB
    subgraph "Guest_Language_Layer"
        RootNode["RootNode\n(language AST root)"]
        OptimizedCallTarget["OptimizedCallTarget\n(compilable unit)"]
    end
    
    subgraph "Truffle_Runtime_Layer"
        SubstrateTruffleRuntime["SubstrateTruffleRuntime\n(runtime implementation)"]
        BackgroundCompileQueue["BackgroundCompileQueue\n(async compilation)"]
    end
    
    subgraph "Compilation_Layer"
        SubstrateTruffleCompiler["SubstrateTruffleCompiler\n(compiler implementation)"]
        PartialEvaluator["PartialEvaluator\n(AST->IR conversion)"]
        TruffleTier["TruffleTier\n(Truffle-specific opts)"]
    end
    
    subgraph "SubstrateVM_Integration"
        TruffleFeature["TruffleFeature\n(Native Image feature)"]
        RuntimeCompilationFeature["RuntimeCompilationFeature\n(JIT infrastructure)"]
    end
    
    RootNode --> OptimizedCallTarget
    OptimizedCallTarget --> SubstrateTruffleRuntime
    SubstrateTruffleRuntime --> BackgroundCompileQueue
    BackgroundCompileQueue --> SubstrateTruffleCompiler
    SubstrateTruffleCompiler --> PartialEvaluator
    SubstrateTruffleCompiler --> TruffleTier
    TruffleFeature --> RuntimeCompilationFeature
    TruffleFeature --> SubstrateTruffleRuntime
```

Sources: [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/TruffleFeature.java:191-205](), [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleRuntime.java:109-132]()

## TruffleFeature - SubstrateVM Integration

`TruffleFeature` is the Native Image feature that enables Truffle runtime compilation in SubstrateVM. It integrates with `RuntimeCompilationFeature` to set up the infrastructure needed for compiling Truffle ASTs at runtime.

**TruffleFeature Class Structure**
```mermaid
classDiagram
    class InternalFeature {
        <<interface>>
        +beforeAnalysis()
        +afterAnalysis()
        +duringSetup()
    }
    
    class TruffleFeature {
        -blocklistMethods: EconomicSet
        -neverPartOfCompilationViolations: Set
        -runtimeCompiledMethods: Set
        +afterRegistration()
        +duringSetup()
        +beforeAnalysis()
        +afterAnalysis()
        -initializeMethodBlocklist()
        -allowRuntimeCompilation()
        -checkBlockList()
    }
    
    class RuntimeCompilationFeature {
        +registerAllowInliningPredicate()
        +prepareMethodForRuntimeCompilation()
        +requireFrameInformationForMethod()
    }
    
    class SubstrateTruffleRuntime {
        +preinitializeTruffleCompiler()
        +initializeKnownMethods()
        +getAnyFrameMethod()
    }
    
    InternalFeature <|.. TruffleFeature
    TruffleFeature --> RuntimeCompilationFeature
    TruffleFeature --> SubstrateTruffleRuntime
```

### Key Responsibilities

1.  **Compiler Initialization** - Sets up `SubstrateTruffleCompiler` with `PartialEvaluator` [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/TruffleFeature.java:391-428]().
2.  **Method Blocklist Management** - Prevents unsuitable methods from runtime compilation [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/TruffleFeature.java:594-683]().
3.  **Inlining Control** - Configures which methods can be inlined during partial evaluation through `TruffleAllowInliningPredicate` [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/TruffleFeature.java:482-530]().
4.  **Graph Builder Configuration** - Registers invocation plugins including `CompilerAsserts.neverPartOfCompilation` checks [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/TruffleFeature.java:326-364]().
5.  **Frame Information** - Ensures stack frames for Truffle methods have complete metadata for stack walking [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/TruffleFeature.java:433-444]().

Sources: [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/TruffleFeature.java:195-262](), [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/TruffleFeature.java:314-428]()

## OptimizedCallTarget

`OptimizedCallTarget` is the compilable representation of a Truffle AST. It wraps a `RootNode` and manages compilation state, profiling data, and execution transitions between interpreted and compiled code [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/OptimizedCallTarget.java:1-100]().

**OptimizedCallTarget Lifecycle**
```mermaid
stateDiagram-v2
    [*] --> Interpreted
    Interpreted --> CompilationQueued: Threshold reached
    CompilationQueued --> Compiling: Picked by BackgroundCompileQueue
    Compiling --> Compiled: Compilation succeeds
    Compiling --> Interpreted: Compilation fails
    Compiled --> Interpreted: Deoptimization
    Compiled --> Recompiling: Invalidation
    Recompiling --> Compiled: Recompilation succeeds
```

### Call Target Creation

Call targets are created through `SubstrateTruffleRuntime.createOptimizedCallTarget()`, which delegates to the `TruffleSupport` singleton [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleRuntime.java:266-274](). The call target must be registered for compilation and triggers runtime initialization if not already initialized [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleRuntime.java:281-290]().

### Compilation Submission

When the compilation threshold is reached, `SubstrateTruffleRuntime.submitForCompilation()` is called:
-   In multi-threaded mode, it submits to `BackgroundCompileQueue` for asynchronous compilation [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleRuntime.java:161-165]().
-   In single-threaded mode, it compiles synchronously using a `SingleThreadedCompilationTask` [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleRuntime.java:319-352]().

Sources: [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleRuntime.java:266-290](), [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleRuntime.java:319-352]()

## Partial Evaluation

Partial evaluation is the process of converting Truffle AST nodes into Graal's intermediate representation (IR graphs). The `PartialEvaluator` performs this transformation through graph decoding and inlining [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/truffle/PartialEvaluator.java:1-50]().

**SubstratePartialEvaluator Structure**
```mermaid
classDiagram
    class PartialEvaluator {
        <<abstract>>
        #config: TruffleCompilerConfiguration
        #createGraphDecoder()
        #getMethodInfo()
        #getConstantFieldInfo()
        #isValueType()
    }
    
    class SubstratePartialEvaluator {
        -invocationPluginsCache: ConcurrentHashMap
        -specialCallTargetCache: ConcurrentHashMap
        +SubstratePartialEvaluator(config, graphBuilderConfig)
        #createGraphDecoder()
        +getMethodInfo()
        +getConstantFieldInfo()
        +isValueType()
    }
    
    PartialEvaluator <|-- SubstratePartialEvaluator
```

### Graph Decoding

The `SubstratePartialEvaluator` creates a `SubstratePEGraphDecoder` that manages method inlining and invocation plugins [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstratePartialEvaluator.java:72-78](). The partial evaluator queries metadata about methods and fields via `getMethodInfo()` and `getConstantFieldInfo()` [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstratePartialEvaluator.java:96-103]().

Sources: [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstratePartialEvaluator.java:60-132]()

## Compilation Queue

The `BackgroundCompileQueue` manages asynchronous compilation of Truffle call targets in a separate thread pool [truffle/src/com.oracle.truffle.runtime/src/com/oracle/truffle/runtime/BackgroundCompileQueue.java:1-100]().

### Multi-threaded vs Single-threaded Compilation

The compilation mode is controlled by `SubstrateTruffleOptions.TruffleMultiThreaded` [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleRuntime.java:88-106]():

| Mode | Behavior | Use Case |
| :--- | :--- | :--- |
| Multi-threaded (default) | Uses `BackgroundCompileQueue` for async compilation | Production deployments |
| Single-threaded | Compiles synchronously with `SingleThreadedCompilationTask` | Testing, debugging, limited resources |

### Compilation Task

The `SingleThreadedCompilationTask` is used for synchronous compilation when multi-threading is disabled. It implements the `AbstractCompilationTask` interface and provides state tracking for the compilation lifecycle [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleRuntime.java:482-507]().

Sources: [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleRuntime.java:319-369](), [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleRuntime.java:482-507]()

## SubstrateTruffleCompiler

`SubstrateTruffleCompiler` is the compiler implementation for SubstrateVM. It extends `TruffleCompilerImpl` and integrates with the Graal compiler infrastructure [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleCompilerImpl.java:65-146]().

### Compiler Initialization

The compiler is pre-initialized during image build through `SubstrateTruffleRuntime.preinitializeTruffleCompiler()` [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleRuntime.java:218-225](). At runtime, `initialize()` is called on first compilation to set up CPU features and compilation infrastructure [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleCompilerImpl.java:79-84]().

### Isolated Compilation

`IsolateAwareTruffleCompiler` enables Truffle compilation in a separate isolate to isolate the compiler from application state [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/isolated/IsolateAwareTruffleCompiler.java:69-285]().

**Isolated Compilation Architecture**
```mermaid
flowchart TB
    subgraph "Client_Isolate"
        ClientApp["Application Code"]
        OptimizedCallTarget["OptimizedCallTarget"]
        IsolateAwareTruffleCompiler["IsolateAwareTruffleCompiler"]
    end
    
    subgraph "Compiler_Isolate"
        CompilerIsolateThread["CompilerIsolateThread"]
        SubstrateTruffleCompilerImpl["SubstrateTruffleCompilerImpl"]
        GraalCompiler["Graal Compiler"]
    end
    
    ClientApp --> OptimizedCallTarget
    OptimizedCallTarget --> IsolateAwareTruffleCompiler
    IsolateAwareTruffleCompiler -->|"beforeCompilation()"| CompilerIsolateThread
    CompilerIsolateThread --> SubstrateTruffleCompilerImpl
    SubstrateTruffleCompilerImpl --> GraalCompiler
```

Sources: [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstrateTruffleCompilerImpl.java:65-146](), [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/isolated/IsolateAwareTruffleCompiler.java:69-285]()

## Static Object Model Integration

Truffle provides a **Static Object Model** for representing language objects with a fixed set of properties. The runtime integration handles the generation of these objects, particularly in AOT scenarios.

-   `StaticShape`: An immutable descriptor of the layout of a static object [truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/StaticShape.java:92-132]().
-   `ShapeGenerator`: Handles the creation of storage classes. In Native Image, this is supported via `TruffleBaseFeature` which patches offsets and indexes for AOT-generated shapes [truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/ArrayBasedStaticShape.java:54-68]().
-   `StorageStrategy`: Shapes can be `ARRAY_BASED`, `FIELD_BASED`, or `POD_BASED` [truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/StaticShape.java:93-97]().

Sources: [truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/StaticShape.java:92-153](), [truffle/src/com.oracle.truffle.api.staticobject/src/com/oracle/truffle/api/staticobject/ArrayBasedStaticShape.java:54-109]()

## Native Image Build-Time Setup

During Native Image generation, `TruffleFeature` coordinates the setup of runtime compilation infrastructure.

### Key Build-Time Activities

1.  **Compiler Pre-initialization** - `SubstrateTruffleRuntime.preinitializeTruffleCompiler()` creates and configures the compiler [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/TruffleFeature.java:392-393]().
2.  **Internal Resource Management** - `InternalResourceCache` manages language-specific resources (like LLVM bitcode or native libraries) that need to be bundled into the image [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/InternalResourceCache.java:139-158]().
3.  **Method Blocklist Initialization** - Methods unsuitable for runtime compilation are marked to prevent illegal inlining or compilation [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/TruffleFeature.java:431]().

Sources: [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/TruffleFeature.java:284-480](), [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/InternalResourceCache.java:88-158]()

---

# Page: Truffle Language Implementation Framework

# Truffle Language Implementation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/CHANGELOG.md](sdk/CHANGELOG.md)
- [sdk/src/org.graalvm.home/src/org/graalvm/home/HomeFinder.java](sdk/src/org.graalvm.home/src/org/graalvm/home/HomeFinder.java)
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Context.java](sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Context.java)
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Engine.java](sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Engine.java)
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/HostAccess.java](sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/HostAccess.java)
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Value.java](sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Value.java)
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/impl/AbstractPolyglotImpl.java](sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/impl/AbstractPolyglotImpl.java)
- [truffle/CHANGELOG.md](truffle/CHANGELOG.md)
- [truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/BytecodeDSLTestLanguage.java](truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/BytecodeDSLTestLanguage.java)
- [truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/LocalHelpersTest.java](truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/LocalHelpersTest.java)
- [truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/StackTraceTest.java](truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/StackTraceTest.java)
- [truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/basic_interpreter/BytecodeLocationTest.java](truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/basic_interpreter/BytecodeLocationTest.java)
- [truffle/src/com.oracle.truffle.api.bytecode/src/com/oracle/truffle/api/bytecode/BytecodeFrame.java](truffle/src/com.oracle.truffle.api.bytecode/src/com/oracle/truffle/api/bytecode/BytecodeFrame.java)
- [truffle/src/com.oracle.truffle.api.bytecode/src/com/oracle/truffle/api/bytecode/BytecodeLocation.java](truffle/src/com.oracle.truffle.api.bytecode/src/com/oracle/truffle/api/bytecode/BytecodeLocation.java)
- [truffle/src/com.oracle.truffle.api.bytecode/src/com/oracle/truffle/api/bytecode/BytecodeNode.java](truffle/src/com.oracle.truffle.api.bytecode/src/com/oracle/truffle/api/bytecode/BytecodeNode.java)
- [truffle/src/com.oracle.truffle.api.bytecode/src/com/oracle/truffle/api/bytecode/DefaultBytecodeStackTraceElement.java](truffle/src/com.oracle.truffle.api.bytecode/src/com/oracle/truffle/api/bytecode/DefaultBytecodeStackTraceElement.java)
- [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/InstrumentAccessor.java](truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/InstrumentAccessor.java)
- [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/TruffleInstrument.java](truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/TruffleInstrument.java)
- [truffle/src/com.oracle.truffle.api.test/src/META-INF/native-image/proxy-config.json](truffle/src/com.oracle.truffle.api.test/src/META-INF/native-image/proxy-config.json)
- [truffle/src/com.oracle.truffle.api.test/src/META-INF/native-image/reflect-config.json](truffle/src/com.oracle.truffle.api.test/src/META-INF/native-image/reflect-config.json)
- [truffle/src/com.oracle.truffle.api.test/src/META-INF/native-image/serialization-config.json](truffle/src/com.oracle.truffle.api.test/src/META-INF/native-image/serialization-config.json)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/CompileImmediatelyCheck.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/CompileImmediatelyCheck.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/FrameDescriptorTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/FrameDescriptorTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/FrameTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/FrameTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/IndexedFrameTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/IndexedFrameTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/RootNodeTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/RootNodeTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/StackTraceTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/StackTraceTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/TruffleRuntimeTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/TruffleRuntimeTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ContextPreInitializationTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ContextPreInitializationTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ExposeToGuestTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ExposeToGuestTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/HostAccessTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/HostAccessTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/LanguageSPIHostInteropTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/LanguageSPIHostInteropTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ValueAPITest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ValueAPITest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ValueHostConversionTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ValueHostConversionTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ValueHostInteropTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ValueHostInteropTest.java)
- [truffle/src/com.oracle.truffle.api.utilities/src/com/oracle/truffle/api/utilities/JSONHelper.java](truffle/src/com.oracle.truffle.api.utilities/src/com/oracle/truffle/api/utilities/JSONHelper.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/LanguageAccessor.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/LanguageAccessor.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleLanguage.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleLanguage.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleOptions.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleOptions.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleRuntime.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleRuntime.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleStackTraceElement.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleStackTraceElement.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/frame/Frame.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/frame/Frame.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/frame/FrameAccessor.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/frame/FrameAccessor.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/frame/FrameDescriptor.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/frame/FrameDescriptor.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/frame/FrameInstance.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/frame/FrameInstance.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/impl/Accessor.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/impl/Accessor.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/impl/DefaultCallTarget.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/impl/DefaultCallTarget.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/impl/DefaultTruffleRuntime.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/impl/DefaultTruffleRuntime.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/impl/FrameWithoutBoxing.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/impl/FrameWithoutBoxing.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/impl/ReadOnlyFrame.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/impl/ReadOnlyFrame.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/nodes/ExecutableNode.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/nodes/ExecutableNode.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/nodes/Node.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/nodes/Node.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/nodes/NodeAccessor.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/nodes/NodeAccessor.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/nodes/RootNode.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/nodes/RootNode.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/EngineAccessor.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/EngineAccessor.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotContextImpl.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotContextImpl.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotEngineImpl.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotEngineImpl.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotImpl.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotImpl.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotLanguageContext.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotLanguageContext.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotValueDispatch.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotValueDispatch.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/WeakAssumedValue.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/WeakAssumedValue.java)
- [truffle/src/com.oracle.truffle.tck.tests/src/com/oracle/truffle/tck/tests/ValueAssert.java](truffle/src/com.oracle.truffle.tck.tests/src/com/oracle/truffle/tck/tests/ValueAssert.java)

</details>



The Truffle Language Implementation Framework is a core component of GraalVM that enables the development of high-performance programming language implementations. It provides the infrastructure, APIs, and tools necessary for building language interpreters that benefit from GraalVM's optimization capabilities, such as partial evaluation and just-in-time compilation.

For information about how the Truffle runtime integrates with the Graal compiler, see [Truffle Runtime Integration](#3.1).

## Architecture Overview

Truffle architecture is built around the concept of Abstract Syntax Tree (AST) interpreters where nodes specialize themselves during execution.

```mermaid
classDiagram
    class TruffleLanguage {
        +createContext(Env)
        +initializeContext(Object)
        +parse(ParsingRequest)
        +disposeContext(Object)
        +Registration annotation
    }
    
    class Env {
        +getOptions()
        +getIn()/getOut()/getErr()
        +lookup(LanguageInfo,Class)
        +newTruffleThreadBuilder()
        +createSystemThread(Runnable)
    }
    
    class PolyglotEngineImpl {
        +idToInternalLanguageInfo : Map
        +createContext(PolyglotContextConfig)
    }
    
    class PolyglotContextImpl {
        +engine : PolyglotEngineImpl
        +eval(String, Source)
        +close()
    }
    
    class RootNode {
        +execute(VirtualFrame)
        +getCallTarget()
    }
    
    class CallTarget {
        +call(Object[])
    }
    
    TruffleLanguage --> Env : receives
    TruffleLanguage ..> RootNode : parses into
    RootNode --> CallTarget : creates
    PolyglotContextImpl o-- PolyglotEngineImpl : managed by
    PolyglotEngineImpl --> TruffleLanguage : instantiates
```

Sources: [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleLanguage.java:111-252](), [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotEngineImpl.java:149-160](), [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotContextImpl.java:129-154]()

## Language Implementation Lifecycle

The lifecycle of a Truffle language is managed by the `PolyglotEngineImpl`. Languages are discovered via the `Registration` annotation and initialized lazily when first accessed within a `Context`.

```mermaid
sequenceDiagram
    participant Host as "Host App (Java)"
    participant Context as "org.graalvm.polyglot.Context"
    participant PContext as "PolyglotContextImpl"
    participant TLang as "TruffleLanguage Subclass"
    
    Host->>Context: create()
    Context->>PContext: new PolyglotContextImpl
    Host->>Context: eval(source)
    PContext->>TLang: createContext(Env)
    PContext->>TLang: initializeContext(state)
    PContext->>TLang: parse(request)
    TLang-->>PContext: RootCallTarget
    PContext->>Host: Value (Result)
    Host->>Context: close()
    PContext->>TLang: finalizeContext(state)
    PContext->>TLang: disposeContext(state)
```

Sources: [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleLanguage.java:118-145](), [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Context.java:76-111](), [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotContextImpl.java:155-160]()

### Language Registration
Languages must be annotated with `@TruffleLanguage.Registration` to be discoverable by the Polyglot API. This metadata defines the language ID, name, version, and character MIME types.

```java
@TruffleLanguage.Registration(
    id = "js",
    name = "JavaScript",
    version = "25.1.0",
    characterMimeTypes = {"application/javascript"},
    contextPolicy = ContextPolicy.EXCLUSIVE
)
public final class JavaScriptLanguage extends TruffleLanguage<JSContext> { ... }
```
Sources: [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleLanguage.java:276-385]()

### Context and Environment
- **Context**: Represents the runtime state of a language. Languages override `createContext(Env)` to return a language-specific state object [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleLanguage.java:1065-1077]().
- **Env**: Provided by the framework to the language, giving access to standard I/O, polyglot bindings, and system resources [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleLanguage.java:1930-1950]().

### AST Execution
The framework executes code by calling a `CallTarget`. A `CallTarget` is associated with a `RootNode`, which is the entry point of a Truffle AST. During execution, nodes use `VirtualFrame` to store local variables efficiently on the stack [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/nodes/RootNode.java:33-50]().

## Multi-threading and Safepoints
Truffle provides a sophisticated threading model. Languages can allow or disallow multi-threaded access via `isThreadAccessAllowed` [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleLanguage.java:1660-1670](). 

The `TruffleSafepoint` mechanism allows the engine to interrupt guest language execution for tasks like garbage collection, thread-local actions, or termination [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleLanguage.java:97-105]().

## Core Sub-systems

The Truffle framework is composed of several specialized sub-systems documented in detail on child pages:

### [Polyglot Interoperability](#4.1)
Enables cross-language communication. It uses the `InteropLibrary` protocol to allow one language to call functions or access objects from another language without manual conversion.
- **Key Entities**: `InteropLibrary`, `TruffleString`, `HostAccess`.
- **Details**: See [Polyglot Interoperability](#4.1).

### [Truffle DSL and Node Generation](#4.2)
A domain-specific language implemented via Java annotations that generates optimized code for AST nodes. It handles type specializations and state transitions automatically.
- **Key Entities**: `@Specialization`, `@Cached`, `DynamicObject`, `Library`.
- **Details**: See [Truffle DSL and Node Generation](#4.2).

### [Instrumentation and Debugging Tools](#4.3)
Provides a framework for building language-agnostic tools like debuggers, profilers, and tracers.
- **Key Entities**: `TruffleInstrument`, `Instrumenter`, `ProbeNode`.
- **Details**: See [Instrumentation and Debugging Tools](#4.3).

## Specific Language Runtimes
Truffle hosts several mature language implementations:
- **[Sulong: LLVM Runtime](#4.4)**: Execution engine for LLVM bitcode.
- **[Espresso: Java on Truffle](#4.5)**: A Java implementation running on Truffle.
- **[GraalWasm: WebAssembly Runtime](#4.6)**: A high-performance Wasm engine.
- **[TRegex: Regular Expression Engine](#4.7)**: A shared regular expression engine used by multiple languages.

## Internal Accessors
The framework uses an `Accessor` pattern to allow communication between internal Truffle packages while maintaining a clean public API. Classes like `EngineAccessor` and `LanguageAccessor` provide internal hooks for the `polyglot` and `instrumentation` packages to interact with the core API [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/impl/Accessor.java:154-156]().

Sources: [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/EngineAccessor.java:149-151](), [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/LanguageAccessor.java:30-35]()

## Recent Framework Enhancements (Version 25.1)
- **Bytecode DSL Improvements**: Added `InstructionDescriptor` and `InstructionTracer` for better diagnostics and serialization of bytecode nodes [truffle/CHANGELOG.md:30-34]().
- **Threaded Switch Optimization**: Bytecode interpreters now use threaded switch optimization by default to improve interpreter speed [truffle/CHANGELOG.md:28-29]().
- **Auxiliary Engine Caching**: Added `Engine.persistCache` to persist engine state into a `ByteBuffer` [truffle/CHANGELOG.md:6-7]().
- **Unsupported Platform Support**: Introduced `-Dpolyglot.engine.allowUnsupportedPlatform=true` to allow Truffle to run on non-standard platforms in fallback mode [sdk/CHANGELOG.md:6-7]().

Sources: [truffle/CHANGELOG.md:1-40](), [sdk/CHANGELOG.md:1-20]()

---

# Page: Polyglot Interoperability

# Polyglot Interoperability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/CHANGELOG.md](sdk/CHANGELOG.md)
- [sdk/src/org.graalvm.maven.downloader/src/org/graalvm/maven/downloader/MVNDownloader.java](sdk/src/org.graalvm.maven.downloader/src/org/graalvm/maven/downloader/MVNDownloader.java)
- [sdk/src/org.graalvm.maven.downloader/src/org/graalvm/maven/downloader/Main.java](sdk/src/org.graalvm.maven.downloader/src/org/graalvm/maven/downloader/Main.java)
- [sdk/src/org.graalvm.maven.downloader/src/org/graalvm/maven/downloader/OptionProperties.java](sdk/src/org.graalvm.maven.downloader/src/org/graalvm/maven/downloader/OptionProperties.java)
- [sdk/src/org.graalvm.nativebridge.processor.test/src/org/graalvm/nativebridge/processor/test/references/ReferenceArrayOperations.java](sdk/src/org.graalvm.nativebridge.processor.test/src/org/graalvm/nativebridge/processor/test/references/ReferenceArrayOperations.java)
- [sdk/src/org.graalvm.nativebridge.processor/src/org/graalvm/nativebridge/processor/AbstractBridgeGenerator.java](sdk/src/org.graalvm.nativebridge.processor/src/org/graalvm/nativebridge/processor/AbstractBridgeGenerator.java)
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Context.java](sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Context.java)
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Engine.java](sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Engine.java)
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/HostAccess.java](sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/HostAccess.java)
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Instrument.java](sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Instrument.java)
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Language.java](sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Language.java)
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/PolyglotException.java](sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/PolyglotException.java)
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Source.java](sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Source.java)
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/SourceSection.java](sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/SourceSection.java)
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Value.java](sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Value.java)
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/impl/AbstractPolyglotImpl.java](sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/impl/AbstractPolyglotImpl.java)
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/io/FileSystem.java](sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/io/FileSystem.java)
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/io/IOHelper.java](sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/io/IOHelper.java)
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/proxy/ProxyHashMap.java](sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/proxy/ProxyHashMap.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/SLInspectProfileTest.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/SLInspectProfileTest.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/TypeHandler.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/TypeHandler.java)
- [truffle/CHANGELOG.md](truffle/CHANGELOG.md)
- [truffle/src/com.oracle.truffle.api.bytecode/src/com/oracle/truffle/api/bytecode/debug/HistogramInstructionTracer.java](truffle/src/com.oracle.truffle.api.bytecode/src/com/oracle/truffle/api/bytecode/debug/HistogramInstructionTracer.java)
- [truffle/src/com.oracle.truffle.api.exception/src/com/oracle/truffle/api/exception/AbstractTruffleException.java](truffle/src/com.oracle.truffle.api.exception/src/com/oracle/truffle/api/exception/AbstractTruffleException.java)
- [truffle/src/com.oracle.truffle.api.exception/src/com/oracle/truffle/api/exception/DefaultStackTraceElementObject.java](truffle/src/com.oracle.truffle.api.exception/src/com/oracle/truffle/api/exception/DefaultStackTraceElementObject.java)
- [truffle/src/com.oracle.truffle.api.exception/src/com/oracle/truffle/api/exception/ExceptionAccessor.java](truffle/src/com.oracle.truffle.api.exception/src/com/oracle/truffle/api/exception/ExceptionAccessor.java)
- [truffle/src/com.oracle.truffle.api.exception/src/com/oracle/truffle/api/exception/HostStackTraceElementObject.java](truffle/src/com.oracle.truffle.api.exception/src/com/oracle/truffle/api/exception/HostStackTraceElementObject.java)
- [truffle/src/com.oracle.truffle.api.exception/src/com/oracle/truffle/api/exception/MergedHostGuestIterator.java](truffle/src/com.oracle.truffle.api.exception/src/com/oracle/truffle/api/exception/MergedHostGuestIterator.java)
- [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/TruffleInstrument.java](truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/TruffleInstrument.java)
- [truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/ArityException.java](truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/ArityException.java)
- [truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/AssertUtils.java](truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/AssertUtils.java)
- [truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/InteropException.java](truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/InteropException.java)
- [truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/InteropLibrary.java](truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/InteropLibrary.java)
- [truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/InvalidArrayIndexException.java](truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/InvalidArrayIndexException.java)
- [truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/InvalidBufferOffsetException.java](truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/InvalidBufferOffsetException.java)
- [truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/StopIterationException.java](truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/StopIterationException.java)
- [truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/UnknownIdentifierException.java](truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/UnknownIdentifierException.java)
- [truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/UnknownKeyException.java](truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/UnknownKeyException.java)
- [truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/UnsupportedMessageException.java](truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/UnsupportedMessageException.java)
- [truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/UnsupportedTypeException.java](truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/UnsupportedTypeException.java)
- [truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/TStringBasicTests.java](truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/TStringBasicTests.java)
- [truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/TStringConstructorTests.java](truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/TStringConstructorTests.java)
- [truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/TStringTestBase.java](truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/TStringTestBase.java)
- [truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/TStringUTF16Tests.java](truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/TStringUTF16Tests.java)
- [truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/TStringUTF8Tests.java](truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/TStringUTF8Tests.java)
- [truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/ops/TStringAsNativeTest.java](truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/ops/TStringAsNativeTest.java)
- [truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/ops/TStringByteIndexOfStringTest.java](truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/ops/TStringByteIndexOfStringTest.java)
- [truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/ops/TStringCopyToNativeMemoryTest.java](truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/ops/TStringCopyToNativeMemoryTest.java)
- [truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/ops/TStringGetStringCompactionLevelTest.java](truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/ops/TStringGetStringCompactionLevelTest.java)
- [truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/ops/TStringLastByteIndexOfStringTest.java](truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/ops/TStringLastByteIndexOfStringTest.java)
- [truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/ops/TStringRegionEqualByteIndexTest.java](truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/ops/TStringRegionEqualByteIndexTest.java)
- [truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/ops/TStringRepeatTest.java](truffle/src/com.oracle.truffle.api.strings.test/src/com/oracle/truffle/api/strings/test/ops/TStringRepeatTest.java)
- [truffle/src/com.oracle.truffle.api.strings/snapshot.sigtest](truffle/src/com.oracle.truffle.api.strings/snapshot.sigtest)
- [truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/AbstractTruffleString.java](truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/AbstractTruffleString.java)
- [truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/Encodings.java](truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/Encodings.java)
- [truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/JCodings.java](truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/JCodings.java)
- [truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/JCodingsImpl.java](truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/JCodingsImpl.java)
- [truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/MutableTruffleString.java](truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/MutableTruffleString.java)
- [truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/TStringGuards.java](truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/TStringGuards.java)
- [truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/TStringInternalNodes.java](truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/TStringInternalNodes.java)
- [truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/TStringOps.java](truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/TStringOps.java)
- [truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/TStringOpsNodes.java](truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/TStringOpsNodes.java)
- [truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/TruffleString.java](truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/TruffleString.java)
- [truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/TruffleStringBuilder.java](truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/TruffleStringBuilder.java)
- [truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/TruffleStringIterator.java](truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/TruffleStringIterator.java)
- [truffle/src/com.oracle.truffle.api.test/src/META-INF/native-image/proxy-config.json](truffle/src/com.oracle.truffle.api.test/src/META-INF/native-image/proxy-config.json)
- [truffle/src/com.oracle.truffle.api.test/src/META-INF/native-image/reflect-config.json](truffle/src/com.oracle.truffle.api.test/src/META-INF/native-image/reflect-config.json)
- [truffle/src/com.oracle.truffle.api.test/src/META-INF/native-image/serialization-config.json](truffle/src/com.oracle.truffle.api.test/src/META-INF/native-image/serialization-config.json)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/HashTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/HashTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/common/AbstractExecutableTestLanguage.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/common/AbstractExecutableTestLanguage.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/host/HostInteropErrorTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/host/HostInteropErrorTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/interop/InteropAssertionsTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/interop/InteropAssertionsTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/interop/InteropDefaultsTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/interop/InteropDefaultsTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/interop/InteropLibraryBaseTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/interop/InteropLibraryBaseTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ContextParallelCloseTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ContextParallelCloseTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ContextPreInitializationTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ContextPreInitializationTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ExposeToGuestTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ExposeToGuestTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/FileSystemsTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/FileSystemsTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/HostAccessTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/HostAccessTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/HostClassLoadingTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/HostClassLoadingTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/HostClassLoadingTestClass4.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/HostClassLoadingTestClass4.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/LanguageSPIHostInteropTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/LanguageSPIHostInteropTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/MIMETypeTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/MIMETypeTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/MemoryFileSystem.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/MemoryFileSystem.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/NIOFileSystemIsolationTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/NIOFileSystemIsolationTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/NIOFileSystemTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/NIOFileSystemTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/SourceAPITest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/SourceAPITest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/TruffleFileTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/TruffleFileTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ValueAPITest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ValueAPITest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ValueHostConversionTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ValueHostConversionTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ValueHostInteropTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ValueHostInteropTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ValueScopingTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ValueScopingTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/source/CommonMIMETypeTestDetector.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/source/CommonMIMETypeTestDetector.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/source/FileTypeDetectorTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/source/FileTypeDetectorTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/source/SourceBuilderTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/source/SourceBuilderTest.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/CompilerAsserts.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/CompilerAsserts.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/LanguageAccessor.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/LanguageAccessor.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleFile.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleFile.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleLanguage.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleLanguage.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleStackTrace.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleStackTrace.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/impl/Accessor.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/impl/Accessor.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/source/Source.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/source/Source.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/source/SourceAccessor.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/source/SourceAccessor.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/source/SourceImpl.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/source/SourceImpl.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/source/SubSourceImpl.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/source/SubSourceImpl.java)
- [truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/GuestToHostCodeCache.java](truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/GuestToHostCodeCache.java)
- [truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/GuestToHostRootNode.java](truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/GuestToHostRootNode.java)
- [truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostAccessor.java](truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostAccessor.java)
- [truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostClassLoader.java](truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostClassLoader.java)
- [truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostContext.java](truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostContext.java)
- [truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostException.java](truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostException.java)
- [truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostInteropErrors.java](truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostInteropErrors.java)
- [truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostLanguage.java](truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostLanguage.java)
- [truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostLanguageService.java](truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostLanguageService.java)
- [truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostObject.java](truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostObject.java)
- [truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostProxy.java](truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostProxy.java)
- [truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostToTypeNode.java](truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostToTypeNode.java)
- [truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostUtil.java](truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostUtil.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/EngineAccessor.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/EngineAccessor.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/FileSystems.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/FileSystems.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotContextImpl.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotContextImpl.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotEngineImpl.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotEngineImpl.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotImpl.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotImpl.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotInstrumentDispatch.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotInstrumentDispatch.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotLanguageContext.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotLanguageContext.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotValueDispatch.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotValueDispatch.java)
- [truffle/src/com.oracle.truffle.tck.tests/src/com/oracle/truffle/tck/tests/ValueAssert.java](truffle/src/com.oracle.truffle.tck.tests/src/com/oracle/truffle/tck/tests/ValueAssert.java)

</details>



This document describes the polyglot interoperability system that enables cross-language communication in GraalVM. It covers the `InteropLibrary` protocol for low-level language-to-language messaging, the `Value` API for embedders, and the host-guest bridging mechanisms that allow Java and guest languages to interact seamlessly.

For information about the overall Truffle language implementation framework, see [Truffle Language Implementation Framework](#4). For details on specific language implementations, see [Truffle DSL and Node Generation](#4.2) or [Instrumentation and Debugging Tools](#4.3).

## Overview

The polyglot interoperability system consists of three main layers:

1.  **InteropLibrary Protocol** - Low-level message-based protocol for cross-language communication.
2.  **Value API** - High-level embedder interface for working with polyglot values.
3.  **Host-Guest Bridge** - Mechanisms for Java host and guest language interaction.

The system enables languages to expose their objects in a uniform way while maintaining language-specific semantics through language views.

**Diagram: Polyglot Interoperability Architecture**

```mermaid
graph TB
    subgraph "Embedder Layer"
        App["Host Application"]
        ValueAPI["org.graalvm.polyglot.Value<br/>Public API"]
    end
    
    subgraph "Polyglot Engine Layer"
        PolyglotValue["PolyglotValueDispatch<br/>Value Implementation"]
        HostAccess["HostAccess<br/>Access Policy"]
        HostObject["HostObject<br/>Java Wrapper"]
    end
    
    subgraph "Truffle Interop Layer"
        InteropLib["InteropLibrary<br/>Message Protocol"]
        
        subgraph "Message Categories"
            Identity["isNull, isBoolean<br/>isString, isNumber"]
            Members["hasMembers<br/>readMember, writeMember"]
            Arrays["hasArrayElements<br/>readArrayElement"]
            Executables["isExecutable<br/>execute"]
            Instantiables["isInstantiable<br/>instantiate"]
        end
    end
    
    subgraph "Guest Languages"
        JSObjects["JavaScript Objects"]
        PyObjects["Python Objects"]
        OtherLang["Other Language Objects"]
    end
    
    App --> ValueAPI
    ValueAPI --> PolyglotValue
    PolyglotValue --> InteropLib
    PolyglotValue --> HostObject
    HostObject --> InteropLib
    HostAccess --> HostObject
    
    InteropLib --> Identity
    InteropLib --> Members
    InteropLib --> Arrays
    InteropLib --> Executables
    InteropLib --> Instantiables
    
    InteropLib --> JSObjects
    InteropLib --> PyObjects
    InteropLib --> OtherLang
```

Sources:
- [truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/InteropLibrary.java:94-130]()
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Value.java:1-100]()
- [truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostObject.java:1-100]()
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotValueDispatch.java:1-100]()

## InteropLibrary Protocol

The `InteropLibrary` defines a comprehensive message-passing protocol that all Truffle languages implement to enable interoperability [truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/InteropLibrary.java:94-130](). It is a Truffle library generated using the `@GenerateLibrary` annotation.

### Core Message Categories

The protocol organizes messages into semantic categories [truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/InteropLibrary.java:132-4500]():

| Category | Key Messages | Purpose |
| :--- | :--- | :--- |
| **Identity** | `isNull()`, `isBoolean()`, `isString()`, `isNumber()` | Type identification |
| **Members** | `hasMembers()`, `getMembers()`, `readMember()`, `writeMember()` | Object property access |
| **Array Elements** | `hasArrayElements()`, `getArraySize()`, `readArrayElement()` | Array/list operations |
| **Executables** | `isExecutable()`, `execute()` | Function invocation |
| **Instantiables** | `isInstantiable()`, `instantiate()` | Object construction |
| **Iterables** | `hasIterator()`, `getIterator()`, `getIteratorNextElement()` | Iteration support |
| **Hash Entries** | `hasHashEntries()`, `getHashSize()`, `readHashValue()` | Map/dictionary operations |
| **Meta Objects** | `hasMetaObject()`, `getMetaObject()`, `getMetaQualifiedName()` | Type introspection |
| **Exceptions** | `isException()`, `getExceptionType()`, `getExceptionCause()` | Exception handling [sdk/CHANGELOG.md:18-18]() |

**Diagram: InteropLibrary Message Flow**

```mermaid
sequenceDiagram
    participant Lang1 as "Language 1<br/>(JavaScript)"
    participant Interop as "InteropLibrary"
    participant Lang2 as "Language 2<br/>(Python)"
    
    Lang1->>Interop: isMemberReadable(obj, "foo")
    Interop->>Lang2: dispatch to Python export
    Lang2-->>Interop: true
    Interop-->>Lang1: true
    
    Lang1->>Interop: readMember(obj, "foo")
    Interop->>Lang2: dispatch to Python export
    Lang2-->>Interop: value
    Interop-->>Lang1: value
    
    Lang1->>Interop: isExecutable(value)
    Interop->>Lang2: dispatch to Python export
    Lang2-->>Interop: true
    Interop-->>Lang1: true
```

Sources:
- [truffle/src/com.oracle.truffle.api.interop/src/com/oracle/truffle/api/interop/InteropLibrary.java:94-4500]()
- [sdk/CHANGELOG.md:18-18]()

## Value API

The `Value` class provides the embedder-facing API for interacting with polyglot values [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Value.java:1-100](). It wraps the low-level `InteropLibrary` protocol in a type-safe API.

### Key Value Capabilities

The `Value` API mirrors `InteropLibrary` messages but provides:

1.  **Type-safe accessors**: `asInt()`, `asString()`, `asBoolean()` throw `ClassCastException` on incompatible types [sdk/CHANGELOG.md:13-14]().
2.  **Type predicates**: `isNumber()`, `isString()`, `hasMembers()`.
3.  **Member access**: `getMember(String)`, `putMember(String, Object)`.
4.  **Invocation**: `execute(Object...)`, `newInstance(Object...)`.
5.  **Static Scopes**: `hasStaticScope()` and `getStaticScope()` return members associated with the meta-object [sdk/CHANGELOG.md:15-15]().

**Diagram: Value API Mapping to InteropLibrary**

```mermaid
graph LR
    subgraph "Value API (org.graalvm.polyglot.Value)"
        V_isNumber["Value.isNumber()"]
        V_asInt["Value.asInt()"]
        V_getMember["Value.getMember(key)"]
        V_execute["Value.execute(args)"]
    end
    
    subgraph "PolyglotValueDispatch"
        PV["PolyglotValueDispatch<br/>dispatch layer"]
    end
    
    subgraph "InteropLibrary Protocol"
        IL_isNumber["InteropLibrary.isNumber(obj)"]
        IL_asInt["InteropLibrary.asInt(obj)"]
        IL_readMember["InteropLibrary.readMember(obj, key)"]
        IL_execute["InteropLibrary.execute(obj, args)"]
    end
    
    V_isNumber --> PV
    V_asInt --> PV
    V_getMember --> PV
    V_execute --> PV
    
    PV --> IL_isNumber
    PV --> IL_asInt
    PV --> IL_readMember
    PV --> IL_execute
```

Sources:
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Value.java:100-300]()
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotValueDispatch.java:1-100]()
- [sdk/CHANGELOG.md:13-15]()

## Host-Guest Bridge

The host-guest bridge enables Java host applications and guest languages to interact. It consists of `HostObject` for wrapping Java objects and `HostAccess` for controlling access policies.

### HostObject and Type Conversion

`HostObject` is the core implementation that wraps Java objects and exposes them to guest languages via `InteropLibrary` [truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostObject.java:1-100]().
-   **Host to Guest**: Java objects are wrapped when passed into the guest context.
-   **Guest to Host**: Guest objects can be converted to Java types using `Value.as(Class)`.
-   **Native Interop**: Arrays of primitive types can be passed to native code through the Truffle NFI Panama backend [truffle/CHANGELOG.md:13-13]().

### HostAccess Configuration

`HostAccess` defines policies for what guest languages can access on the host [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/HostAccess.java:1-100]().
-   **MutableTargetMapping**: Supports custom type mappings between guest and host [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/HostAccess.java:96-96]().
-   **TargetMappingPrecedence**: Configures the order in which mappings are applied [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/HostAccess.java:97-97]().

Sources:
- [truffle/src/com.oracle.truffle.host/src/com/oracle/truffle/host/HostObject.java:1-100]()
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/HostAccess.java:1-100]()
- [truffle/CHANGELOG.md:13-13]()

## TruffleString API

`TruffleString` is the standard string representation for Truffle languages, designed for high-performance interoperability [truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/TruffleString.java:104-114]().

### Features and Implementation
-   **Multi-Encoding Support**: Supports various encodings (UTF-8, UTF-16, UTF-32, Latin-1, etc.) [truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/TruffleString.java:107-114]().
-   **Lazy Substrings**: Substrings can be created lazily to save memory. `MaterializeLazySubstringNode` and `MaterializeSubstringNode` are used to free memory by materializing these strings [truffle/CHANGELOG.md:21-22]().
-   **Endianness**: `ReadCharUTF16Node` provides explicit little-endian and big-endian methods [truffle/CHANGELOG.md:20-20]().
-   **Node-based API**: Operations like concatenation, comparison, and encoding conversion are implemented as Truffle nodes for optimal partial evaluation [truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/TruffleString.java:118-126]().

Sources:
- [truffle/src/com.oracle.truffle.api.strings/src/com/oracle/truffle/api/strings/TruffleString.java:1-130]()
- [truffle/CHANGELOG.md:20-22]()

## Context Management and Lifecycle

The `PolyglotContextImpl` manages the execution environment for multiple languages [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotContextImpl.java:129-144]().

-   **Context Policy**: Configured via `Registration#contextPolicy()`, determining if a `TruffleLanguage` instance is exclusive to a context or shared [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleLanguage.java:148-152]().
-   **Thread Safety**: `TruffleLanguage.Env#createSystemThread` allows creating threads that can execute without an explicitly entered context [truffle/CHANGELOG.md:11-11]().
-   **Cancellation and Exit**: Contexts support various states like `INTERRUPTING`, `CANCELLING`, and `EXITING` to manage lifecycle transitions [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotContextImpl.java:147-154]().
-   **Sandbox Policies**: Supports `ISOLATED` and `UNTRUSTED` policies even in Community Edition [sdk/CHANGELOG.md:21-23]().

Sources:
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotContextImpl.java:129-154]()
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleLanguage.java:118-152]()
- [truffle/CHANGELOG.md:11-11]()
- [sdk/CHANGELOG.md:21-23]()

---

# Page: Truffle DSL and Node Generation

# Truffle DSL and Node Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/BytecodeDSLCompilationTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/BytecodeDSLCompilationTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/BytecodeDSLContinuationCompilationTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/BytecodeDSLContinuationCompilationTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/BytecodeDSLOSRTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/BytecodeDSLOSRTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/CachedLibraryCompilationTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/CachedLibraryCompilationTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/ContextLookupCompilationTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/ContextLookupCompilationTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/DynamicObjectPartialEvaluationTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/DynamicObjectPartialEvaluationTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/SLCompileASTTestSuite.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/SLCompileASTTestSuite.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/SLCompileImmediatelyASTTestSuite.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/truffle/test/SLCompileImmediatelyASTTestSuite.java)
- [truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/InstructionBytecodeSizeTest.java](truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/InstructionBytecodeSizeTest.java)
- [truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/RootNodeOverridesTest.java](truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/RootNodeOverridesTest.java)
- [truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/basic_interpreter/BasicInterpreter.java](truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/basic_interpreter/BasicInterpreter.java)
- [truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/basic_interpreter/BasicInterpreterTest.java](truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/basic_interpreter/BasicInterpreterTest.java)
- [truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/basic_interpreter/YieldTest.java](truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/basic_interpreter/YieldTest.java)
- [truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/error_tests/ErrorTests.java](truffle/src/com.oracle.truffle.api.bytecode.test/src/com/oracle/truffle/api/bytecode/test/error_tests/ErrorTests.java)
- [truffle/src/com.oracle.truffle.api.bytecode/snapshot.sigtest](truffle/src/com.oracle.truffle.api.bytecode/snapshot.sigtest)
- [truffle/src/com.oracle.truffle.api.bytecode/src/com/oracle/truffle/api/bytecode/GenerateBytecode.java](truffle/src/com.oracle.truffle.api.bytecode/src/com/oracle/truffle/api/bytecode/GenerateBytecode.java)
- [truffle/src/com.oracle.truffle.api.dsl.test/src/com/oracle/truffle/api/dsl/test/AOTSupportTest.java](truffle/src/com.oracle.truffle.api.dsl.test/src/com/oracle/truffle/api/dsl/test/AOTSupportTest.java)
- [truffle/src/com.oracle.truffle.api.dsl.test/src/com/oracle/truffle/api/dsl/test/processor/InstrumentRegistrationTest.java](truffle/src/com.oracle.truffle.api.dsl.test/src/com/oracle/truffle/api/dsl/test/processor/InstrumentRegistrationTest.java)
- [truffle/src/com.oracle.truffle.api.dsl.test/src/com/oracle/truffle/api/dsl/test/processor/LanguageRegistrationTest.java](truffle/src/com.oracle.truffle.api.dsl.test/src/com/oracle/truffle/api/dsl/test/processor/LanguageRegistrationTest.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/CachedLibraryTest.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/CachedLibraryTest.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/DynamicDispatchTest.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/DynamicDispatchTest.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/ExportLibraryTest.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/ExportLibraryTest.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/ExportMethodTest.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/ExportMethodTest.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/ExportNodeTest.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/ExportNodeTest.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/ExportSubclassTest.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/ExportSubclassTest.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/GenerateLibraryTest.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/GenerateLibraryTest.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/LibraryAssertionsTest.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/LibraryAssertionsTest.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/MessageDeprecationTest.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/MessageDeprecationTest.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/MessageTest.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/MessageTest.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/NodeAdoptionTest.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/NodeAdoptionTest.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/ReflectionTest.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/ReflectionTest.java)
- [truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/SlowPathCallTest.java](truffle/src/com.oracle.truffle.api.library.test/src/com/oracle/truffle/api/library/test/SlowPathCallTest.java)
- [truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/DynamicDispatchLibrary.java](truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/DynamicDispatchLibrary.java)
- [truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/ExportLibrary.java](truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/ExportLibrary.java)
- [truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/ExportMessage.java](truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/ExportMessage.java)
- [truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/GenerateLibrary.java](truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/GenerateLibrary.java)
- [truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/Library.java](truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/Library.java)
- [truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/LibraryExport.java](truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/LibraryExport.java)
- [truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/LibraryFactory.java](truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/LibraryFactory.java)
- [truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/Message.java](truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/Message.java)
- [truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/ReflectionLibrary.java](truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/ReflectionLibrary.java)
- [truffle/src/com.oracle.truffle.api.object.test/src/com/oracle/truffle/api/object/test/CachedFallbackTest.java](truffle/src/com.oracle.truffle.api.object.test/src/com/oracle/truffle/api/object/test/CachedFallbackTest.java)
- [truffle/src/com.oracle.truffle.api.object.test/src/com/oracle/truffle/api/object/test/DOTestAsserts.java](truffle/src/com.oracle.truffle.api.object.test/src/com/oracle/truffle/api/object/test/DOTestAsserts.java)
- [truffle/src/com.oracle.truffle.api.object.test/src/com/oracle/truffle/api/object/test/DynamicObjectNodesTest.java](truffle/src/com.oracle.truffle.api.object.test/src/com/oracle/truffle/api/object/test/DynamicObjectNodesTest.java)
- [truffle/src/com.oracle.truffle.api.object.test/src/com/oracle/truffle/api/object/test/ParametrizedDynamicObjectTest.java](truffle/src/com.oracle.truffle.api.object.test/src/com/oracle/truffle/api/object/test/ParametrizedDynamicObjectTest.java)
- [truffle/src/com.oracle.truffle.api.object.test/src/com/oracle/truffle/api/object/test/TestNestedDispatchGetNode.java](truffle/src/com.oracle.truffle.api.object.test/src/com/oracle/truffle/api/object/test/TestNestedDispatchGetNode.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/BaseAllocator.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/BaseAllocator.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/ConsListPropertyMap.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/ConsListPropertyMap.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/Debug.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/Debug.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/DebugCounters.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/DebugCounters.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/DynamicObject.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/DynamicObject.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/DynamicObjectLibrary.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/DynamicObjectLibrary.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/DynamicObjectLibraryImpl.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/DynamicObjectLibraryImpl.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/DynamicObjectSnippets.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/DynamicObjectSnippets.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/DynamicObjectSupport.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/DynamicObjectSupport.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/ExtAllocator.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/ExtAllocator.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/ExtLocations.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/ExtLocations.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/FieldInfo.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/FieldInfo.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/Flags.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/Flags.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/LayoutImpl.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/LayoutImpl.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/Location.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/Location.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/ObjectStorageOptions.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/ObjectStorageOptions.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/Obsolescence.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/Obsolescence.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/ObsolescenceStrategy.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/ObsolescenceStrategy.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/PropertyMap.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/PropertyMap.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/Shape.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/Shape.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/Transition.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/Transition.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/TransitionMap.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/TransitionMap.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/TriePropertyMap.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/TriePropertyMap.java)
- [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/UnsafeAccess.java](truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/UnsafeAccess.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/nodes/NodeUtilTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/nodes/NodeUtilTest.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/nodes/NodeUtil.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/nodes/NodeUtil.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/AbstractRegistrationProcessor.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/AbstractRegistrationProcessor.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/InstrumentRegistrationProcessor.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/InstrumentRegistrationProcessor.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/LanguageRegistrationProcessor.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/LanguageRegistrationProcessor.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/TruffleTypes.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/TruffleTypes.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/AbstractBytecodeNodeElement.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/AbstractBytecodeNodeElement.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/BuilderElement.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/BuilderElement.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/BytecodeConfigEncoderImplElement.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/BytecodeConfigEncoderImplElement.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/BytecodeDSLNodeGeneratorPlugs.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/BytecodeDSLNodeGeneratorPlugs.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/BytecodeInstructionHandler.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/BytecodeInstructionHandler.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/BytecodeNodeElement.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/BytecodeNodeElement.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/BytecodeRootNodeElement.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/BytecodeRootNodeElement.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/BytecodeRootNodesImplElement.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/BytecodeRootNodesImplElement.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/CounterStateElement.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/CounterStateElement.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/InstructionImplElement.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/InstructionImplElement.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/InstructionTracerAccessImplElement.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/InstructionTracerAccessImplElement.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/InstructionsElement.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/InstructionsElement.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/TagNodeElement.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/TagNodeElement.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/model/BytecodeConfigEncoding.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/model/BytecodeConfigEncoding.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/model/BytecodeDSLBuiltins.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/model/BytecodeDSLBuiltins.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/model/BytecodeDSLModel.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/model/BytecodeDSLModel.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/model/InstructionModel.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/model/InstructionModel.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/model/OperationModel.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/model/OperationModel.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/parser/BytecodeDSLParser.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/parser/BytecodeDSLParser.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/parser/CustomOperationParser.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/parser/CustomOperationParser.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/parser/SpecializationSignatureParser.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/parser/SpecializationSignatureParser.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/generator/FlatNodeGenFactory.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/generator/FlatNodeGenFactory.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/java/ElementUtils.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/java/ElementUtils.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/java/model/CodeElement.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/java/model/CodeElement.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/java/model/CodeElementScanner.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/java/model/CodeElementScanner.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/java/transform/OrganizedImports.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/java/transform/OrganizedImports.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/library/ExportMessageData.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/library/ExportMessageData.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/library/ExportsGenerator.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/library/ExportsGenerator.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/library/ExportsLibrary.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/library/ExportsLibrary.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/library/ExportsParser.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/library/ExportsParser.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/library/LibraryData.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/library/LibraryData.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/library/LibraryGenerator.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/library/LibraryGenerator.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/library/LibraryParser.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/library/LibraryParser.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/model/CacheExpression.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/model/CacheExpression.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/model/NodeData.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/model/NodeData.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/model/SpecializationData.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/model/SpecializationData.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/parser/NodeParser.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/parser/NodeParser.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/parser/SpecializationMethodParser.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/parser/SpecializationMethodParser.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/InstrumentCache.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/InstrumentCache.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/LanguageCache.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/LanguageCache.java)
- [truffle/src/com.oracle.truffle.sl/src/com/oracle/truffle/sl/nodes/expression/SLReadPropertyNode.java](truffle/src/com.oracle.truffle.sl/src/com/oracle/truffle/sl/nodes/expression/SLReadPropertyNode.java)
- [truffle/src/com.oracle.truffle.sl/src/com/oracle/truffle/sl/nodes/expression/SLWritePropertyNode.java](truffle/src/com.oracle.truffle.sl/src/com/oracle/truffle/sl/nodes/expression/SLWritePropertyNode.java)
- [truffle/src/com.oracle.truffle.sl/src/com/oracle/truffle/sl/runtime/SLObject.java](truffle/src/com.oracle.truffle.sl/src/com/oracle/truffle/sl/runtime/SLObject.java)
- [truffle/src/org.graalvm.truffle.benchmark/src/org/graalvm/truffle/benchmark/DynamicObjectBenchmark.java](truffle/src/org.graalvm.truffle.benchmark/src/org/graalvm/truffle/benchmark/DynamicObjectBenchmark.java)

</details>



The Truffle DSL (Domain Specific Language) is a suite of annotation processors and APIs designed to simplify the implementation of Truffle AST nodes, interoperability protocols, and bytecode interpreters. It automates the generation of complex Java code required for specialization, polymorphism, and efficient data layout, allowing language implementers to focus on semantics rather than boilerplate.

## Specialization System and Node Generation

The specialization system is the core of the Truffle DSL. It allows developers to define multiple implementations of a node's logic based on the types and values of its inputs. The `NodeParser` and `FlatNodeGenFactory` are responsible for analyzing these definitions and generating a `NodeGen` class that handles the transition between specialized states.

### Data Flow and Specialization Transition
When a node is executed, it checks if the current state (encoded in a bitset) matches the incoming types. If no specialization matches, it triggers a "slow path" to find a compatible specialization or generalizes to a generic state.

```mermaid
graph TD
    "NodeGen::execute"["NodeGen::execute(VirtualFrame, ...)"] --> "CheckState"["Check State BitSet"]
    "CheckState" -- "Match" --> "SpecializationMethod"["Invoke @Specialization method"]
    "CheckState" -- "No Match" --> "SlowPath"["NodeGen::executeAndSpecialize"]
    "SlowPath" --> "TypeCheck"["Check Guards and Types"]
    "TypeCheck" -- "Success" --> "UpdateState"["Update State BitSet (Atomic)"]
    "UpdateState" --> "SpecializationMethod"
    "TypeCheck" -- "Failure" --> "Fallback"["Invoke @Fallback or throw UnsupportedSpecializationException"]
```

### Key Components
*   **`NodeParser`**: Parses classes annotated with `@NodeChild`, `@Specialization`, and `@Fallback`. It builds a `NodeData` model representing the specialization hierarchy [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/parser/NodeParser.java:41-131]().
*   **`FlatNodeGenFactory`**: The primary generator that produces the implementation of the `execute` methods. It manages "flat" node generation where state is stored in a few long fields rather than complex object hierarchies [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/generator/FlatNodeGenFactory.java:41-128]().
*   **`SpecializationData`**: Holds metadata for a single specialization, including its guards, caches, and assumptions [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/model/SpecializationData.java:69-117]().

Sources: [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/parser/NodeParser.java](), [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/generator/FlatNodeGenFactory.java](), [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/model/SpecializationData.java]()

## Truffle Library Framework

The Library framework provides a mechanism for polyglot interoperability and polymorphic dispatch. It allows a "message" to be sent to an object without knowing its concrete type, using `Library` exports.

### Exports Generation and Parsing
The framework relies on `ExportsParser` to validate `@ExportLibrary` and `@ExportMessage` annotations, and `ExportsGenerator` to create the dispatch logic.

*   **`ExportsParser`**: Validates that exported messages match the signatures defined in the library and handles the resolution of receiver types [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/library/ExportsParser.java:107-148]().
*   **`ExportsGenerator`**: Generates the `LibraryExport` subclass. This class contains the `createDelegate` and `createUncached` methods that provide the specialized implementation of the library for a specific receiver type [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/library/ExportsGenerator.java:107-150]().
*   **`LibraryFactory`**: The runtime entry point for resolving libraries. It manages the cache of uncached and dispatched library instances [truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/LibraryFactory.java:105-148]().

```mermaid
classDiagram
    class Library {
        <<interface>>
        +accepts(Object) boolean
    }
    class LibraryFactory {
        +resolve(Class) LibraryFactory
        +getUncached() Library
        +createDispatched(int) Library
    }
    class LibraryExport {
        +createUncached(Object) Library
        +createCached(Object) Library
    }
    LibraryFactory --> Library : creates
    LibraryFactory --> LibraryExport : uses
    LibraryExport ..|> Library : implements via generated inner classes
```

Sources: [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/library/ExportsParser.java](), [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/library/ExportsGenerator.java](), [truffle/src/com.oracle.truffle.api.library/src/com/oracle/truffle/api/library/LibraryFactory.java]()

## Bytecode DSL

The Bytecode DSL (via `@GenerateBytecode`) enables the generation of efficient bytecode interpreters. It bridges the gap between high-level node definitions and low-level bytecode loops.

### Implementation Details
*   **`BytecodeDSLParser`**: Analyzes the interpreter definition, identifying instructions and their signatures [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/parser/BytecodeDSLParser.java]().
*   **`BytecodeRootNodeElement`**: The central generator for the `RootNode` that executes the bytecode. It generates the dispatch loop (typically a `switch` or a computed jump in the Graal compiler) [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/BytecodeRootNodeElement.java:134-136]().
*   **Instruction Models**: `InstructionModel` and `OperationModel` define the structure of bytecode operations, including immediates and stack effects [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/model/InstructionModel.java](), [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/model/OperationModel.java]().

Sources: [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/generator/BytecodeRootNodeElement.java](), [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/bytecode/parser/BytecodeDSLParser.java]()

## DynamicObject and Shape API

The `DynamicObject` API provides a high-performance way to implement dynamic languages with object models similar to JavaScript or Python. It uses `Shape` objects to represent the layout of properties.

### Shape Transitions and Property Access
A `Shape` is an immutable descriptor of an object's layout. When a property is added, the object transitions to a new shape.

*   **`Shape`**: Stores a `PropertyMap` and a transition map. Transitions are cached to ensure that objects with the same properties share the same `Shape` instance [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/Shape.java:102-166]().
*   **`DynamicObject`**: The base class for objects with dynamic properties. It holds a reference to its current `Shape` [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/DynamicObject.java:82-137]().
*   **`DynamicObjectLibrary`**: The recommended way to access properties. It uses the `Shape` to perform fast constant-time accesses by checking the shape identity and then using a direct field or array offset [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/DynamicObjectLibrary.java]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        "ObjectLayout"["Object Layout"]
        "PropChange"["Property Addition"]
    end
    subgraph "Code Entity Space"
        "Shape"["com.oracle.truffle.api.object.Shape"]
        "DynObj"["com.oracle.truffle.api.object.DynamicObject"]
        "Trans"["Shape::queryTransition"]
    end
    "ObjectLayout" -- "described by" --> "Shape"
    "PropChange" -- "triggers" --> "Trans"
    "Trans" -- "updates" --> "DynObj"
```

Sources: [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/Shape.java](), [truffle/src/com.oracle.truffle.api.object/src/com/oracle/truffle/api/object/DynamicObject.java]()

## Registration Processors

Truffle uses annotation processors to register languages and instruments, making them discoverable by the Polyglot engine at runtime.

*   **`LanguageRegistrationProcessor`**: Processes `@TruffleLanguage.Registration`. It generates a provider class (implementing `TruffleLanguageProvider`) and writes the registration metadata to `META-INF/truffle/languages` [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/LanguageRegistrationProcessor.java]().
*   **`InstrumentRegistrationProcessor`**: Similarly processes `@TruffleInstrument.Registration` and generates `TruffleInstrumentProvider` metadata [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/InstrumentRegistrationProcessor.java]().
*   **`LanguageCache` / `InstrumentCache`**: At runtime, these classes load the generated metadata from the classpath or the native image heap to populate the engine's available components [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/LanguageCache.java:88-142](), [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/InstrumentCache.java:66-127]().

Sources: [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/LanguageRegistrationProcessor.java](), [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/LanguageCache.java](), [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/InstrumentCache.java]()

---

# Page: Instrumentation and Debugging Tools

# Instrumentation and Debugging Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/Commands.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/Commands.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/DebuggerCommand.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/DebuggerCommand.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/SteppingInfo.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/SteppingInfo.java)
- [sulong/mx.sulong/mx_sulong_unittest.py](sulong/mx.sulong/mx_sulong_unittest.py)
- [sulong/tests/com.oracle.truffle.llvm.tests/src/com/oracle/truffle/llvm/tests/util/ProcessHarnessManager.java](sulong/tests/com.oracle.truffle.llvm.tests/src/com/oracle/truffle/llvm/tests/util/ProcessHarnessManager.java)
- [tools/CHANGELOG.md](tools/CHANGELOG.md)
- [tools/docs/Insight-Embedding.md](tools/docs/Insight-Embedding.md)
- [tools/docs/Insight-Manual.md](tools/docs/Insight-Manual.md)
- [tools/docs/Insight-Tracing.md](tools/docs/Insight-Tracing.md)
- [tools/docs/Insight.md](tools/docs/Insight.md)
- [tools/docs/T-Trace-Embedding.md](tools/docs/T-Trace-Embedding.md)
- [tools/docs/T-Trace-Manual.md](tools/docs/T-Trace-Manual.md)
- [tools/docs/T-Trace-Tracing.md](tools/docs/T-Trace-Tracing.md)
- [tools/docs/T-Trace.md](tools/docs/T-Trace.md)
- [tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/AbstractContextObject.java](tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/AbstractContextObject.java)
- [tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/AgentObject.java](tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/AgentObject.java)
- [tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/AgentScriptInstrument.java](tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/AgentScriptInstrument.java)
- [tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/ArrayObject.java](tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/ArrayObject.java)
- [tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/EventContextObject.java](tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/EventContextObject.java)
- [tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/FilterExec.java](tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/FilterExec.java)
- [tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/InsightHookNode.java](tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/InsightHookNode.java)
- [tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/InsightInstrument.java](tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/InsightInstrument.java)
- [tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/InsightPerContext.java](tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/InsightPerContext.java)
- [tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/InsightPerSource.java](tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/InsightPerSource.java)
- [tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/InsightSourceFilter.java](tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/InsightSourceFilter.java)
- [tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/LocationObject.java](tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/LocationObject.java)
- [tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/RootNameFilter.java](tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/RootNameFilter.java)
- [tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/SourceEventObject.java](tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/SourceEventObject.java)
- [tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/VariablesObject.java](tools/src/com.oracle.truffle.tools.agentscript/src/com/oracle/truffle/tools/agentscript/impl/VariablesObject.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/AbstractFunctionValueTest.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/AbstractFunctionValueTest.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/BuggyLanguageInspectDebugTest.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/BuggyLanguageInspectDebugTest.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/DisabledDomainTest.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/DisabledDomainTest.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/EnginesGCedTest.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/EnginesGCedTest.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/ITLInspectDebugTest.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/ITLInspectDebugTest.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/InspectHashMapTest.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/InspectHashMapTest.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/InspectIteratorTest.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/InspectIteratorTest.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/InspectStringTest.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/InspectStringTest.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/InspectorAddressTest.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/InspectorAddressTest.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/InspectorMessageTransportTest.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/InspectorMessageTransportTest.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/InspectorObjectTest.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/InspectorObjectTest.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/InspectorReceiverTest.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/InspectorReceiverTest.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/InspectorTestInstrument.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/InspectorTestInstrument.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/InspectorTester.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/InspectorTester.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/LazyAccessInspectDebugTest.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/LazyAccessInspectDebugTest.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/MultiEngineTest.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/MultiEngineTest.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/NotReadableValuesTest.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/NotReadableValuesTest.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/ProfilerTest.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/ProfilerTest.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/RelativeSourceInspectDebugTest.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/RelativeSourceInspectDebugTest.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/SLInspectDebugTest.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/SLInspectDebugTest.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/SecureInspectorPathGenerator.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/SecureInspectorPathGenerator.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/TestMemoryLeaks.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/TestMemoryLeaks.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/TimeoutTest.java](tools/src/com.oracle.truffle.tools.chromeinspector.test/src/com/oracle/truffle/tools/chromeinspector/test/TimeoutTest.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/.checkstyle_checks.xml](tools/src/com.oracle.truffle.tools.chromeinspector/.checkstyle_checks.xml)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/BreakpointsHandler.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/BreakpointsHandler.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/InspectorDebugger.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/InspectorDebugger.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/InspectorExecutionContext.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/InspectorExecutionContext.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/InspectorProfiler.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/InspectorProfiler.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/InspectorRuntime.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/InspectorRuntime.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/LanguageChecks.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/LanguageChecks.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/ScriptsHandler.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/ScriptsHandler.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/SuspendableLocationFinder.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/SuspendableLocationFinder.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/client/InspectWSClient.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/client/InspectWSClient.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/domains/DebuggerDomain.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/domains/DebuggerDomain.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/instrument/InspectorIOException.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/instrument/InspectorIOException.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/instrument/InspectorInstrument.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/instrument/InspectorInstrument.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/instrument/InspectorWSConnection.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/instrument/InspectorWSConnection.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/instrument/Token.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/instrument/Token.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/server/InspectServerSession.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/server/InspectServerSession.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/server/InspectorServer.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/server/InspectorServer.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/server/InspectorServerConnection.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/server/InspectorServerConnection.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/server/WSInterceptorServer.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/server/WSInterceptorServer.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/types/CallFrame.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/types/CallFrame.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/types/ObjectPreview.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/types/ObjectPreview.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/types/RemoteObject.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/types/RemoteObject.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/types/Script.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/types/Script.java)
- [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/types/TypeInfo.java](tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/types/TypeInfo.java)
- [tools/src/com.oracle.truffle.tools.coverage.test/src/com/oracle/truffle/tools/coverage/test/CoverageTest.java](tools/src/com.oracle.truffle.tools.coverage.test/src/com/oracle/truffle/tools/coverage/test/CoverageTest.java)
- [tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/AbstractCoverageNode.java](tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/AbstractCoverageNode.java)
- [tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/BooleanCoverageNode.java](tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/BooleanCoverageNode.java)
- [tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/CountingCoverageNode.java](tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/CountingCoverageNode.java)
- [tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/CoverageTracker.java](tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/CoverageTracker.java)
- [tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/RootCoverage.java](tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/RootCoverage.java)
- [tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/SectionCoverage.java](tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/SectionCoverage.java)
- [tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/SourceCoverage.java](tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/SourceCoverage.java)
- [tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/impl/CoverageCLI.java](tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/impl/CoverageCLI.java)
- [tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/impl/CoverageException.java](tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/impl/CoverageException.java)
- [tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/impl/CoverageInstrument.java](tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/impl/CoverageInstrument.java)
- [tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/impl/JSONPrinter.java](tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/impl/JSONPrinter.java)
- [tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/impl/LCOVPrinter.java](tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/impl/LCOVPrinter.java)
- [tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/impl/LineCoverage.java](tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/impl/LineCoverage.java)
- [tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/impl/WildcardFilter.java](tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/impl/WildcardFilter.java)
- [tools/src/com.oracle.truffle.tools.dap/src/com/oracle/truffle/tools/dap/instrument/DAPIOException.java](tools/src/com.oracle.truffle.tools.dap/src/com/oracle/truffle/tools/dap/instrument/DAPIOException.java)
- [tools/src/com.oracle.truffle.tools.profiler.test/src/com/oracle/truffle/tools/profiler/test/AbstractProfilerTest.java](tools/src/com.oracle.truffle.tools.profiler.test/src/com/oracle/truffle/tools/profiler/test/AbstractProfilerTest.java)
- [tools/src/com.oracle.truffle.tools.profiler.test/src/com/oracle/truffle/tools/profiler/test/CPUSamplerTest.java](tools/src/com.oracle.truffle.tools.profiler.test/src/com/oracle/truffle/tools/profiler/test/CPUSamplerTest.java)
- [tools/src/com.oracle.truffle.tools.profiler.test/src/com/oracle/truffle/tools/profiler/test/CPUTracerTest.java](tools/src/com.oracle.truffle.tools.profiler.test/src/com/oracle/truffle/tools/profiler/test/CPUTracerTest.java)
- [tools/src/com.oracle.truffle.tools.profiler.test/src/com/oracle/truffle/tools/profiler/test/HeapMonitorTest.java](tools/src/com.oracle.truffle.tools.profiler.test/src/com/oracle/truffle/tools/profiler/test/HeapMonitorTest.java)
- [tools/src/com.oracle.truffle.tools.profiler.test/src/com/oracle/truffle/tools/profiler/test/ManualSamplingTest.java](tools/src/com.oracle.truffle.tools.profiler.test/src/com/oracle/truffle/tools/profiler/test/ManualSamplingTest.java)
- [tools/src/com.oracle.truffle.tools.profiler.test/src/com/oracle/truffle/tools/profiler/test/MemoryTracerTest.java](tools/src/com.oracle.truffle.tools.profiler.test/src/com/oracle/truffle/tools/profiler/test/MemoryTracerTest.java)
- [tools/src/com.oracle.truffle.tools.profiler.test/src/com/oracle/truffle/tools/profiler/test/NoTagSamplingTest.java](tools/src/com.oracle.truffle.tools.profiler.test/src/com/oracle/truffle/tools/profiler/test/NoTagSamplingTest.java)
- [tools/src/com.oracle.truffle.tools.profiler.test/src/com/oracle/truffle/tools/profiler/test/ProfilerCLITest.java](tools/src/com.oracle.truffle.tools.profiler.test/src/com/oracle/truffle/tools/profiler/test/ProfilerCLITest.java)
- [tools/src/com.oracle.truffle.tools.profiler/snapshot.sigtest](tools/src/com.oracle.truffle.tools.profiler/snapshot.sigtest)
- [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/CPUSampler.java](tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/CPUSampler.java)
- [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/CPUSamplerData.java](tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/CPUSamplerData.java)
- [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/CPUTracer.java](tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/CPUTracer.java)
- [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/HeapMonitor.java](tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/HeapMonitor.java)
- [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/HeapSummary.java](tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/HeapSummary.java)
- [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/MemoryTracer.java](tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/MemoryTracer.java)
- [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/ProfilerException.java](tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/ProfilerException.java)
- [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/ProfilerNode.java](tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/ProfilerNode.java)
- [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/SafepointStackSampler.java](tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/SafepointStackSampler.java)
- [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/ShadowStack.java](tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/ShadowStack.java)
- [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/StackTraceEntry.java](tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/StackTraceEntry.java)
- [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/impl/CPUSamplerCLI.java](tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/impl/CPUSamplerCLI.java)
- [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/impl/CPUSamplerInstrument.java](tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/impl/CPUSamplerInstrument.java)
- [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/impl/CPUTracerCLI.java](tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/impl/CPUTracerCLI.java)
- [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/impl/CPUTracerInstrument.java](tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/impl/CPUTracerInstrument.java)
- [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/impl/HeapMonitorInstrument.java](tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/impl/HeapMonitorInstrument.java)
- [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/impl/MemoryTracerCLI.java](tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/impl/MemoryTracerCLI.java)
- [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/impl/MemoryTracerInstrument.java](tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/impl/MemoryTracerInstrument.java)
- [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/impl/ProfilerCLI.java](tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/impl/ProfilerCLI.java)
- [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/impl/WildcardFilter.java](tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/impl/WildcardFilter.java)
- [tools/src/org.graalvm.tools.insight.test/src/org/graalvm/tools/insight/test/DoubleEnterTest.java](tools/src/org.graalvm.tools.insight.test/src/org/graalvm/tools/insight/test/DoubleEnterTest.java)
- [tools/src/org.graalvm.tools.insight.test/src/org/graalvm/tools/insight/test/EventContextObjectTest.java](tools/src/org.graalvm.tools.insight.test/src/org/graalvm/tools/insight/test/EventContextObjectTest.java)
- [tools/src/org.graalvm.tools.insight.test/src/org/graalvm/tools/insight/test/InsightAPI.java](tools/src/org.graalvm.tools.insight.test/src/org/graalvm/tools/insight/test/InsightAPI.java)
- [tools/src/org.graalvm.tools.insight.test/src/org/graalvm/tools/insight/test/InsightContextTest.java](tools/src/org.graalvm.tools.insight.test/src/org/graalvm/tools/insight/test/InsightContextTest.java)
- [tools/src/org.graalvm.tools.insight.test/src/org/graalvm/tools/insight/test/InsightObjectFactory.java](tools/src/org.graalvm.tools.insight.test/src/org/graalvm/tools/insight/test/InsightObjectFactory.java)
- [tools/src/org.graalvm.tools.insight.test/src/org/graalvm/tools/insight/test/InsightObjectTest.java](tools/src/org.graalvm.tools.insight.test/src/org/graalvm/tools/insight/test/InsightObjectTest.java)
- [tools/src/org.graalvm.tools.insight.test/src/org/graalvm/tools/insight/test/NoSuchFileTest.java](tools/src/org.graalvm.tools.insight.test/src/org/graalvm/tools/insight/test/NoSuchFileTest.java)
- [tools/src/org.graalvm.tools.insight.test/src/org/graalvm/tools/insight/test/TestinsightInstrument.java](tools/src/org.graalvm.tools.insight.test/src/org/graalvm/tools/insight/test/TestinsightInstrument.java)
- [tools/src/org.graalvm.tools.insight/src/org/graalvm/tools/insight/Insight.java](tools/src/org.graalvm.tools.insight/src/org/graalvm/tools/insight/Insight.java)
- [tools/src/org.graalvm.tools.lsp/src/org/graalvm/tools/lsp/exceptions/DiagnosticsNotification.java](tools/src/org.graalvm.tools.lsp/src/org/graalvm/tools/lsp/exceptions/DiagnosticsNotification.java)
- [tools/src/org.graalvm.tools.lsp/src/org/graalvm/tools/lsp/exceptions/EvaluationResultException.java](tools/src/org.graalvm.tools.lsp/src/org/graalvm/tools/lsp/exceptions/EvaluationResultException.java)
- [tools/src/org.graalvm.tools.lsp/src/org/graalvm/tools/lsp/exceptions/InvalidCoverageScriptURI.java](tools/src/org.graalvm.tools.lsp/src/org/graalvm/tools/lsp/exceptions/InvalidCoverageScriptURI.java)
- [tools/src/org.graalvm.tools.lsp/src/org/graalvm/tools/lsp/exceptions/UnknownLanguageException.java](tools/src/org.graalvm.tools.lsp/src/org/graalvm/tools/lsp/exceptions/UnknownLanguageException.java)
- [tools/src/org.graalvm.tools.lsp/src/org/graalvm/tools/lsp/server/utils/CoverageEventNode.java](tools/src/org.graalvm.tools.lsp/src/org/graalvm/tools/lsp/server/utils/CoverageEventNode.java)
- [tools/src/org.graalvm.tools.lsp/src/org/graalvm/tools/lsp/server/utils/ThreadId.java](tools/src/org.graalvm.tools.lsp/src/org/graalvm/tools/lsp/server/utils/ThreadId.java)
- [truffle/src/com.oracle.truffle.api.debug.test/src/com/oracle/truffle/api/debug/test/AbstractDebugTest.java](truffle/src/com.oracle.truffle.api.debug.test/src/com/oracle/truffle/api/debug/test/AbstractDebugTest.java)
- [truffle/src/com.oracle.truffle.api.debug.test/src/com/oracle/truffle/api/debug/test/BreakpointTest.java](truffle/src/com.oracle.truffle.api.debug.test/src/com/oracle/truffle/api/debug/test/BreakpointTest.java)
- [truffle/src/com.oracle.truffle.api.debug.test/src/com/oracle/truffle/api/debug/test/DebugYieldResumeTest.java](truffle/src/com.oracle.truffle.api.debug.test/src/com/oracle/truffle/api/debug/test/DebugYieldResumeTest.java)
- [truffle/src/com.oracle.truffle.api.debug.test/src/com/oracle/truffle/api/debug/test/DoubleHaltTest.java](truffle/src/com.oracle.truffle.api.debug.test/src/com/oracle/truffle/api/debug/test/DoubleHaltTest.java)
- [truffle/src/com.oracle.truffle.api.debug.test/src/com/oracle/truffle/api/debug/test/InstrumentLookupTest.java](truffle/src/com.oracle.truffle.api.debug.test/src/com/oracle/truffle/api/debug/test/InstrumentLookupTest.java)
- [truffle/src/com.oracle.truffle.api.debug.test/src/com/oracle/truffle/api/debug/test/StepTest.java](truffle/src/com.oracle.truffle.api.debug.test/src/com/oracle/truffle/api/debug/test/StepTest.java)
- [truffle/src/com.oracle.truffle.api.debug.test/src/com/oracle/truffle/api/debug/test/SuspendedEventTest.java](truffle/src/com.oracle.truffle.api.debug.test/src/com/oracle/truffle/api/debug/test/SuspendedEventTest.java)
- [truffle/src/com.oracle.truffle.api.debug.test/src/com/oracle/truffle/api/debug/test/SuspensionFilterTest.java](truffle/src/com.oracle.truffle.api.debug.test/src/com/oracle/truffle/api/debug/test/SuspensionFilterTest.java)
- [truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/Breakpoint.java](truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/Breakpoint.java)
- [truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/BreakpointLocation.java](truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/BreakpointLocation.java)
- [truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/Debugger.java](truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/Debugger.java)
- [truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/DebuggerNode.java](truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/DebuggerNode.java)
- [truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/DebuggerSession.java](truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/DebuggerSession.java)
- [truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/SteppingStrategy.java](truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/SteppingStrategy.java)
- [truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/SuspendedContext.java](truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/SuspendedContext.java)
- [truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/SuspendedEvent.java](truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/SuspendedEvent.java)
- [truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/SuspensionFilter.java](truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/SuspensionFilter.java)
- [truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/impl/DebuggerInstrument.java](truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/impl/DebuggerInstrument.java)
- [truffle/src/com.oracle.truffle.api.dsl.test/src/com/oracle/truffle/api/dsl/test/Issue8559Test.java](truffle/src/com.oracle.truffle.api.dsl.test/src/com/oracle/truffle/api/dsl/test/Issue8559Test.java)
- [truffle/src/com.oracle.truffle.api.dsl.test/src/com/oracle/truffle/api/dsl/test/MergeSpecializationsTest.java](truffle/src/com.oracle.truffle.api.dsl.test/src/com/oracle/truffle/api/dsl/test/MergeSpecializationsTest.java)
- [truffle/src/com.oracle.truffle.api.dsl.test/src/com/oracle/truffle/api/dsl/test/StateBitTest.java](truffle/src/com.oracle.truffle.api.dsl.test/src/com/oracle/truffle/api/dsl/test/StateBitTest.java)
- [truffle/src/com.oracle.truffle.api.dsl.test/src/com/oracle/truffle/api/dsl/test/examples/MathPow.java](truffle/src/com.oracle.truffle.api.dsl.test/src/com/oracle/truffle/api/dsl/test/examples/MathPow.java)
- [truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/AbstractInstrumentationTest.java](truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/AbstractInstrumentationTest.java)
- [truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/CompileImmediatelyCheck.java](truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/CompileImmediatelyCheck.java)
- [truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/ContextsEventsTest.java](truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/ContextsEventsTest.java)
- [truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/DeadlockTest.java](truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/DeadlockTest.java)
- [truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/ExecutionListenerTest.java](truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/ExecutionListenerTest.java)
- [truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/GenerateWrapperTest.java](truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/GenerateWrapperTest.java)
- [truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/GradualInstrumentationTest.java](truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/GradualInstrumentationTest.java)
- [truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/InputFilterTest.java](truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/InputFilterTest.java)
- [truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/InstrumentableNodeTest.java](truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/InstrumentableNodeTest.java)
- [truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/InstrumentationEventTest.java](truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/InstrumentationEventTest.java)
- [truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/InstrumentationMultiThreadingTest.java](truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/InstrumentationMultiThreadingTest.java)
- [truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/InstrumentationTest.java](truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/InstrumentationTest.java)
- [truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/InstrumentationTestLanguage.java](truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/InstrumentationTestLanguage.java)
- [truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/NearestSectionFilterTest.java](truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/NearestSectionFilterTest.java)
- [truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/SourceListenerTest.java](truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/SourceListenerTest.java)
- [truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/SourceSectionFilterTest.java](truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/SourceSectionFilterTest.java)
- [truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/TagsTest.java](truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/TagsTest.java)
- [truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/YieldResumeTest.java](truffle/src/com.oracle.truffle.api.instrumentation.test/src/com/oracle/truffle/api/instrumentation/test/YieldResumeTest.java)
- [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/ContextsListener.java](truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/ContextsListener.java)
- [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/DefaultNearestNodeSearch.java](truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/DefaultNearestNodeSearch.java)
- [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/EventBinding.java](truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/EventBinding.java)
- [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/EventContext.java](truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/EventContext.java)
- [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/ExecutionEventListener.java](truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/ExecutionEventListener.java)
- [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/ExecutionEventNode.java](truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/ExecutionEventNode.java)
- [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/GenerateWrapper.java](truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/GenerateWrapper.java)
- [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/InstrumentableNode.java](truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/InstrumentableNode.java)
- [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/InstrumentationHandler.java](truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/InstrumentationHandler.java)
- [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/Instrumenter.java](truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/Instrumenter.java)
- [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/NearestNodesCollector.java](truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/NearestNodesCollector.java)
- [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/ProbeNode.java](truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/ProbeNode.java)
- [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/RootNodeBits.java](truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/RootNodeBits.java)
- [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/SourceInstrumentationHandler.java](truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/SourceInstrumentationHandler.java)
- [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/SourceSectionFilter.java](truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/SourceSectionFilter.java)
- [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/StandardTags.java](truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/StandardTags.java)
- [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/Tag.java](truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/Tag.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/host/AsCollectionsTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/host/AsCollectionsTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ProxyAPITest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ProxyAPITest.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/InstrumentableProcessor.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/InstrumentableProcessor.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/DefaultPolyglotHostService.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/DefaultPolyglotHostService.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotExecutionListenerDispatch.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotExecutionListenerDispatch.java)
- [truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/AbstractSLTest.java](truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/AbstractSLTest.java)
- [truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/SLCodeSharingTest.java](truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/SLCodeSharingTest.java)
- [truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/SLDebugDirectTest.java](truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/SLDebugDirectTest.java)
- [truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/SLDebugTest.java](truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/SLDebugTest.java)
- [truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/SLExceptionTest.java](truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/SLExceptionTest.java)
- [truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/SLExecutionListenerTest.java](truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/SLExecutionListenerTest.java)
- [truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/SLExitTest.java](truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/SLExitTest.java)
- [truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/SLInstrumentTest.java](truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/SLInstrumentTest.java)
- [truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/SLJavaInteropConversionTest.java](truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/SLJavaInteropConversionTest.java)
- [truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/SLJavaInteropExceptionTest.java](truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/SLJavaInteropExceptionTest.java)
- [truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/SLJavaInteropTest.java](truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/SLJavaInteropTest.java)
- [truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/SLLoggerTest.java](truffle/src/com.oracle.truffle.sl.test/src/com/oracle/truffle/sl/test/SLLoggerTest.java)
- [truffle/src/com.oracle.truffle.sl/src/com/oracle/truffle/sl/builtins/SLRegisterShutdownHookBuiltin.java](truffle/src/com.oracle.truffle.sl/src/com/oracle/truffle/sl/builtins/SLRegisterShutdownHookBuiltin.java)
- [truffle/src/com.oracle.truffle.tck/src/com/oracle/truffle/tck/DebuggerTester.java](truffle/src/com.oracle.truffle.tck/src/com/oracle/truffle/tck/DebuggerTester.java)
- [vm/tests/all/agentscript/EmbRegisterSymbolInstrument.java](vm/tests/all/agentscript/EmbRegisterSymbolInstrument.java)
- [vm/tests/all/agentscript/Embedding.java](vm/tests/all/agentscript/Embedding.java)
- [vm/tests/all/agentscript/EmbeddingDoubled.java](vm/tests/all/agentscript/EmbeddingDoubled.java)
- [vm/tests/all/agentscript/EmbeddingMoreContexts.java](vm/tests/all/agentscript/EmbeddingMoreContexts.java)
- [vm/tests/all/agentscript/EmbeddingRegisterSymbols.java](vm/tests/all/agentscript/EmbeddingRegisterSymbols.java)
- [vm/tests/all/agentscript/EmbeddingSymlinks.java](vm/tests/all/agentscript/EmbeddingSymlinks.java)
- [vm/tests/all/agentscript/HeapQuery.java](vm/tests/all/agentscript/HeapQuery.java)
- [vm/tests/all/agentscript/agent-adminserver.js](vm/tests/all/agentscript/agent-adminserver.js)
- [vm/tests/all/agentscript/agent-adminserver.test](vm/tests/all/agentscript/agent-adminserver.test)
- [vm/tests/all/agentscript/agent-dump.js](vm/tests/all/agentscript/agent-dump.js)
- [vm/tests/all/agentscript/agent-dumparray.test](vm/tests/all/agentscript/agent-dumparray.test)
- [vm/tests/all/agentscript/agent-dumpheap.test](vm/tests/all/agentscript/agent-dumpheap.test)
- [vm/tests/all/agentscript/agent-embedding-symlinks.test](vm/tests/all/agentscript/agent-embedding-symlinks.test)
- [vm/tests/all/agentscript/agent-embedding.js](vm/tests/all/agentscript/agent-embedding.js)
- [vm/tests/all/agentscript/agent-embedding.test](vm/tests/all/agentscript/agent-embedding.test)
- [vm/tests/all/agentscript/agent-error.js](vm/tests/all/agentscript/agent-error.js)
- [vm/tests/all/agentscript/agent-error4.js](vm/tests/all/agentscript/agent-error4.js)
- [vm/tests/all/agentscript/agent-exception.js](vm/tests/all/agentscript/agent-exception.js)
- [vm/tests/all/agentscript/agent-exception.test](vm/tests/all/agentscript/agent-exception.test)
- [vm/tests/all/agentscript/agent-fib-main.js](vm/tests/all/agentscript/agent-fib-main.js)
- [vm/tests/all/agentscript/agent-fib.js](vm/tests/all/agentscript/agent-fib.js)
- [vm/tests/all/agentscript/agent-histogram.js](vm/tests/all/agentscript/agent-histogram.js)
- [vm/tests/all/agentscript/agent-histogram.test](vm/tests/all/agentscript/agent-histogram.test)
- [vm/tests/all/agentscript/agent-httpserver.js](vm/tests/all/agentscript/agent-httpserver.js)
- [vm/tests/all/agentscript/agent-limit.js](vm/tests/all/agentscript/agent-limit.js)
- [vm/tests/all/agentscript/agent-lli.test](vm/tests/all/agentscript/agent-lli.test)
- [vm/tests/all/agentscript/agent-location.js](vm/tests/all/agentscript/agent-location.js)
- [vm/tests/all/agentscript/agent-location.test](vm/tests/all/agentscript/agent-location.test)
- [vm/tests/all/agentscript/agent-nodeboot.test](vm/tests/all/agentscript/agent-nodeboot.test)
- [vm/tests/all/agentscript/agent-opentracing.js](vm/tests/all/agentscript/agent-opentracing.js)
- [vm/tests/all/agentscript/agent-opentracing.test](vm/tests/all/agentscript/agent-opentracing.test)
- [vm/tests/all/agentscript/agent-ping.js](vm/tests/all/agentscript/agent-ping.js)
- [vm/tests/all/agentscript/agent-python.py](vm/tests/all/agentscript/agent-python.py)
- [vm/tests/all/agentscript/agent-python.test](vm/tests/all/agentscript/agent-python.test)
- [vm/tests/all/agentscript/agent-r.R](vm/tests/all/agentscript/agent-r.R)
- [vm/tests/all/agentscript/agent-r.test](vm/tests/all/agentscript/agent-r.test)
- [vm/tests/all/agentscript/agent-sieve.c](vm/tests/all/agentscript/agent-sieve.c)
- [vm/tests/all/agentscript/agent-sum.test](vm/tests/all/agentscript/agent-sum.test)
- [vm/tests/all/agentscript/agent-summul2.js](vm/tests/all/agentscript/agent-summul2.js)
- [vm/tests/all/agentscript/agent-summul3.js](vm/tests/all/agentscript/agent-summul3.js)
- [vm/tests/all/agentscript/agent-sumneg.js](vm/tests/all/agentscript/agent-sumneg.js)
- [vm/tests/all/agentscript/iterateFrames.js](vm/tests/all/agentscript/iterateFrames.js)
- [vm/tests/all/agentscript/iterateFrames.test](vm/tests/all/agentscript/iterateFrames.test)
- [vm/tests/all/agentscript/iterateFramesJsInsight.js](vm/tests/all/agentscript/iterateFramesJsInsight.js)
- [vm/tests/all/agentscript/iterateFramesJsTypes.mjs](vm/tests/all/agentscript/iterateFramesJsTypes.mjs)
- [vm/tests/all/agentscript/iterateFramesJsTypesMod.mjs](vm/tests/all/agentscript/iterateFramesJsTypesMod.mjs)
- [vm/tests/all/agentscript/iterateFramesSieve.js](vm/tests/all/agentscript/iterateFramesSieve.js)
- [vm/tests/all/agentscript/log.js](vm/tests/all/agentscript/log.js)
- [vm/tests/gh_workflows/NILayerTests/README.md](vm/tests/gh_workflows/NILayerTests/README.md)
- [vm/tests/gh_workflows/NILayerTests/build_native_image_layer.py](vm/tests/gh_workflows/NILayerTests/build_native_image_layer.py)
- [vm/tests/gh_workflows/NILayerTests/excluded-popular-maven-libraries.json](vm/tests/gh_workflows/NILayerTests/excluded-popular-maven-libraries.json)
- [vm/tests/gh_workflows/NILayerTests/popular-maven-libraries.json](vm/tests/gh_workflows/NILayerTests/popular-maven-libraries.json)

</details>



The Truffle instrumentation framework provides a powerful, language-agnostic mechanism for observing and controlling the execution of guest language programs. By decoupling tool implementation from language logic, it enables the creation of debuggers, profilers, and coverage trackers that work across all Truffle-supported languages.

## Truffle Instrumentation Framework

The core of the instrumentation system is the `InstrumentationHandler`, which manages the lifecycle of instruments and their interaction with the polyglot engine [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/InstrumentationHandler.java:100-101](). It coordinates the attachment of listeners and the insertion of instrumentation nodes into the AST.

### Key Components

*   **InstrumentableNode**: An interface implemented by guest language AST nodes that want to support instrumentation [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/InstrumentableNode.java:54]().
*   **ProbeNode**: An event sink embedded in the AST. When an instrumented node is executed, it notifies the `ProbeNode`, which then dispatches events to attached listeners [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/ProbeNode.java:113-114]().
*   **SourceSectionFilter**: A mechanism to define which parts of the source code should be instrumented based on tags (e.g., `StatementTag`, `RootTag`), MIME types, or source locations [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/SourceSectionFilter.java:65]().
*   **WrapperNode**: Generated nodes (often via `@GenerateWrapper`) that wrap original AST nodes to intercept execution and delegate to a `ProbeNode` [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/InstrumentableNode.java:172]().

### Instrumentation Data Flow

The following diagram illustrates how an execution event travels from a guest language node to an instrument.

**AST Instrumentation Flow**
```mermaid
graph TD
    subgraph "AST Execution Space"
        "ParentNode" --> "WrapperNode"
        subgraph "WrapperNode [Generated]"
            "WrapperNode" --> "ProbeNode"
            "WrapperNode" --> "DelegateNode [Original AST]"
        end
    end

    subgraph "Instrumentation Logic"
        "ProbeNode" -- "onEnter/onReturnValue" --> "EventChainNode"
        "EventChainNode" -- "dispatch" --> "ExecutionEventListener"
        "ExecutionEventListener" --> "TruffleInstrument [User Tool]"
    end

    subgraph "Code Entities"
        "WrapperNode"["InstrumentableNode.WrapperNode"]
        "ProbeNode"["com.oracle.truffle.api.instrumentation.ProbeNode"]
        "EventChainNode"["ProbeNode.EventChainNode"]
        "ExecutionEventListener"["com.oracle.truffle.api.instrumentation.ExecutionEventListener"]
    end
```
Sources: [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/ProbeNode.java:85-109](), [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/InstrumentableNode.java:172-175]()

## Debugger API

The Truffle Debugger API provides high-level abstractions for building debuggers. It allows for thread suspension, stack inspection, and execution control (stepping).

### DebuggerSession and Breakpoints
A `DebuggerSession` represents an active debugging context [truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/DebuggerSession.java:99](). It manages `Breakpoint` instances, which can be configured with conditions and hit counts [truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/Breakpoint.java:54]().

When execution hits a breakpoint or a step completes, the session triggers a `SuspendedEvent`, providing access to the current stack frames and local variables [truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/DebuggerSession.java:110-112]().

### Stepping Mechanisms
Stepping is implemented by installing temporary instrumentation that triggers on specific `SourceSectionFilter` criteria.
*   **Step Into**: Suspends on the next instrumentable node reached [truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/DebuggerSession.java:131]().
*   **Step Over**: Suspends after the current node or its children finish execution.
*   **Step Out**: Suspends after the current root node (function) returns.

Sources: [truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/DebuggerSession.java:41-160](), [truffle/src/com.oracle.truffle.api.debug/src/com/oracle/truffle/api/debug/Breakpoint.java:54-100]()

## Profiling Tools

Truffle includes several built-in profilers that leverage the instrumentation framework and safepoints.

### CPUSampler
The `CPUSampler` is a sampling-based profiler that uses `TruffleSafepoint` to interrupt threads and capture stack traces [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/CPUSampler.java:68-73]().

*   **Sampling Mechanism**: It uses `SafepointStackSampler` to submit thread-local actions that iterate through `FrameInstance` objects [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/SafepointStackSampler.java:88-107]().
*   **Data Aggregation**: Samples are aggregated into a tree of `ProfilerNode` objects, tracking self-time and total time per call site [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/CPUSampler.java:73-75]().
*   **Tiers**: It can distinguish between interpreted code and various compilation tiers (e.g., Graal JIT tiers) [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/CPUSampler.java:92-93]().

### MemoryTracer
The `MemoryTracer` tracks object allocations. It uses the `AllocationReporter` provided by the instrumentation framework to intercept allocation events [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/MemoryTracer.java:45]().

Sources: [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/CPUSampler.java:84-137](), [tools/src/com.oracle.truffle.tools.profiler/src/com/oracle/truffle/tools/profiler/SafepointStackSampler.java:63-143]()

## Coverage Tracking

The `CoverageInstrument` provides code coverage metrics. It tracks which source sections have been executed at least once [tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/impl/CoverageInstrument.java:52]().

*   **Implementation**: It attaches an `ExecutionEventListener` to nodes matching the filter. On the first execution of a node, the instrument records the hit and can optionally detach itself for that node to minimize overhead [tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/CoverageTracker.java:40]().
*   **Output Formats**: Supports `histogram`, `detailed` (line-by-line), `json`, and `lcov` formats [tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/impl/CoverageInstrument.java:77-79]().

Sources: [tools/src/com.oracle.truffle.tools.coverage/src/com/oracle/truffle/tools/coverage/impl/CoverageInstrument.java:52-94]()

## Chrome Inspector Integration

The `InspectorInstrument` allows GraalVM guest languages to be debugged using the standard Chrome DevTools interface [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/instrument/InspectorInstrument.java:75-76]().

### Architecture and Communication

The integration consists of a WebSocket server that speaks the Chrome DevTools Protocol (CDP).

**Chrome Inspector System Architecture**
```mermaid
graph LR
    subgraph "External Debugger"
        "ChromeBrowser"["Chrome / VS Code"]
    end

    subgraph "GraalVM Process"
        "ChromeBrowser" <--- "CDP_over_WS" ---> "InspectorServer"
        "InspectorServer" --- "InspectServerSession"
        "InspectServerSession" --- "InspectorDebugger"
        
        subgraph "Truffle Core"
            "InspectorDebugger" --- "DebuggerSession"
            "DebuggerSession" --- "InstrumentationHandler"
        end
    end

    subgraph "Code Entities"
        "InspectorServer"["com.oracle.truffle.tools.chromeinspector.server.InspectorServer"]
        "InspectServerSession"["com.oracle.truffle.tools.chromeinspector.server.InspectServerSession"]
        "InspectorDebugger"["com.oracle.truffle.tools.chromeinspector.InspectorDebugger"]
        "DebuggerSession"["com.oracle.truffle.api.debug.DebuggerSession"]
    end
```

*   **InspectorServer**: Handles incoming WebSocket connections on a configurable port (default 9229) [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/instrument/InspectorInstrument.java:78-82]().
*   **InspectorDebugger**: Maps Truffle Debugger events (like `SuspendedEvent`) to CDP notifications and translates CDP commands (like `Debugger.stepInto`) into Truffle Debugger API calls [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/InspectorDebugger.java:50]().

Sources: [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/instrument/InspectorInstrument.java:75-120](), [tools/src/com.oracle.truffle.tools.chromeinspector/src/com/oracle/truffle/tools/chromeinspector/server/InspectServerSession.java:45]()

---

# Page: Sulong: LLVM Runtime

# Sulong: LLVM Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/mx.sdk/vm/exe_link_template.cmd](sdk/mx.sdk/vm/exe_link_template.cmd)
- [sdk/mx.sdk/vm/launcher_template.cmd](sdk/mx.sdk/vm/launcher_template.cmd)
- [sdk/mx.sdk/vm/launcher_template.sh](sdk/mx.sdk/vm/launcher_template.sh)
- [sdk/mx.sdk/vm/windows.md](sdk/mx.sdk/vm/windows.md)
- [sdk/src/org.graalvm.polyglot.tck/src/org/graalvm/polyglot/tck/IdentityFunctionResultVerifier.java](sdk/src/org.graalvm.polyglot.tck/src/org/graalvm/polyglot/tck/IdentityFunctionResultVerifier.java)
- [substratevm/mx.substratevm/rebuild-images.cmd](substratevm/mx.substratevm/rebuild-images.cmd)
- [substratevm/mx.substratevm/rebuild-images.sh](substratevm/mx.substratevm/rebuild-images.sh)
- [sulong/CHANGELOG.md](sulong/CHANGELOG.md)
- [sulong/mx.sulong/mx_sulong_gen.py](sulong/mx.sulong/mx_sulong_gen.py)
- [sulong/mx.sulong/mx_sulong_llvm_config.py](sulong/mx.sulong/mx_sulong_llvm_config.py)
- [sulong/projects/com.oracle.truffle.llvm.asm.amd64/src/com/oracle/truffle/llvm/asm/amd64/AsmFactory.java](sulong/projects/com.oracle.truffle.llvm.asm.amd64/src/com/oracle/truffle/llvm/asm/amd64/AsmFactory.java)
- [sulong/projects/com.oracle.truffle.llvm.asm.amd64/src/com/oracle/truffle/llvm/asm/amd64/InlineAssembly.g4](sulong/projects/com.oracle.truffle.llvm.asm.amd64/src/com/oracle/truffle/llvm/asm/amd64/InlineAssembly.g4)
- [sulong/projects/com.oracle.truffle.llvm.asm.amd64/src/com/oracle/truffle/llvm/asm/amd64/InlineAssemblyLexer.java](sulong/projects/com.oracle.truffle.llvm.asm.amd64/src/com/oracle/truffle/llvm/asm/amd64/InlineAssemblyLexer.java)
- [sulong/projects/com.oracle.truffle.llvm.asm.amd64/src/com/oracle/truffle/llvm/asm/amd64/InlineAssemblyParser.java](sulong/projects/com.oracle.truffle.llvm.asm.amd64/src/com/oracle/truffle/llvm/asm/amd64/InlineAssemblyParser.java)
- [sulong/projects/com.oracle.truffle.llvm.libraries.bitcode/libsulongxx/windows/cpp_threads.cpp](sulong/projects/com.oracle.truffle.llvm.libraries.bitcode/libsulongxx/windows/cpp_threads.cpp)
- [sulong/projects/com.oracle.truffle.llvm.libraries.bitcode/src/pthreads.c](sulong/projects/com.oracle.truffle.llvm.libraries.bitcode/src/pthreads.c)
- [sulong/projects/com.oracle.truffle.llvm.libraries.graalvm.llvm.libs/include/graalvm/llvm/threads.h](sulong/projects/com.oracle.truffle.llvm.libraries.graalvm.llvm.libs/include/graalvm/llvm/threads.h)
- [sulong/projects/com.oracle.truffle.llvm.libraries.graalvm.llvm.libs/src/threads.c](sulong/projects/com.oracle.truffle.llvm.libraries.graalvm.llvm.libs/src/threads.c)
- [sulong/projects/com.oracle.truffle.llvm.libraries.pthread/CMakeLists.txt](sulong/projects/com.oracle.truffle.llvm.libraries.pthread/CMakeLists.txt)
- [sulong/projects/com.oracle.truffle.llvm.libraries.pthread/include/pthread.h](sulong/projects/com.oracle.truffle.llvm.libraries.pthread/include/pthread.h)
- [sulong/projects/com.oracle.truffle.llvm.libraries.pthread/src/pthread.c](sulong/projects/com.oracle.truffle.llvm.libraries.pthread/src/pthread.c)
- [sulong/projects/com.oracle.truffle.llvm.nativemode.resources/src/META-INF/services/com.oracle.truffle.llvm.spi.internal.LLVMResourceProvider](sulong/projects/com.oracle.truffle.llvm.nativemode.resources/src/META-INF/services/com.oracle.truffle.llvm.spi.internal.LLVMResourceProvider)
- [sulong/projects/com.oracle.truffle.llvm.nativemode.resources/src/com/oracle/truffle/llvm/nativemode/resources/NativeResourceProvider.java](sulong/projects/com.oracle.truffle.llvm.nativemode.resources/src/com/oracle/truffle/llvm/nativemode/resources/NativeResourceProvider.java)
- [sulong/projects/com.oracle.truffle.llvm.nativemode.resources/src/com/oracle/truffle/llvm/nativemode/resources/SulongNativeLibResource.java](sulong/projects/com.oracle.truffle.llvm.nativemode.resources/src/com/oracle/truffle/llvm/nativemode/resources/SulongNativeLibResource.java)
- [sulong/projects/com.oracle.truffle.llvm.nativemode/src/com/oracle/truffle/llvm/nativemode/NativeConfiguration.java](sulong/projects/com.oracle.truffle.llvm.nativemode/src/com/oracle/truffle/llvm/nativemode/NativeConfiguration.java)
- [sulong/projects/com.oracle.truffle.llvm.nativemode/src/com/oracle/truffle/llvm/nativemode/NativeConfigurationFactory.java](sulong/projects/com.oracle.truffle.llvm.nativemode/src/com/oracle/truffle/llvm/nativemode/NativeConfigurationFactory.java)
- [sulong/projects/com.oracle.truffle.llvm.nativemode/src/com/oracle/truffle/llvm/nativemode/runtime/NFIContextExtension.java](sulong/projects/com.oracle.truffle.llvm.nativemode/src/com/oracle/truffle/llvm/nativemode/runtime/NFIContextExtension.java)
- [sulong/projects/com.oracle.truffle.llvm.nativemode/src/com/oracle/truffle/llvm/nativemode/runtime/SulongNativeOption.java](sulong/projects/com.oracle.truffle.llvm.nativemode/src/com/oracle/truffle/llvm/nativemode/runtime/SulongNativeOption.java)
- [sulong/projects/com.oracle.truffle.llvm.nativemode/src/com/oracle/truffle/llvm/nativemode/runtime/WellKnownNFIFunctionNode.java](sulong/projects/com.oracle.truffle.llvm.nativemode/src/com/oracle/truffle/llvm/nativemode/runtime/WellKnownNFIFunctionNode.java)
- [sulong/projects/com.oracle.truffle.llvm.parser.factories/src/com/oracle/truffle/llvm/parser/factories/BasicIntrinsicsProvider.java](sulong/projects/com.oracle.truffle.llvm.parser.factories/src/com/oracle/truffle/llvm/parser/factories/BasicIntrinsicsProvider.java)
- [sulong/projects/com.oracle.truffle.llvm.parser.factories/src/com/oracle/truffle/llvm/parser/factories/BasicNodeFactory.java](sulong/projects/com.oracle.truffle.llvm.parser.factories/src/com/oracle/truffle/llvm/parser/factories/BasicNodeFactory.java)
- [sulong/projects/com.oracle.truffle.llvm.parser.factories/src/com/oracle/truffle/llvm/parser/factories/BasicPlatformCapability.java](sulong/projects/com.oracle.truffle.llvm.parser.factories/src/com/oracle/truffle/llvm/parser/factories/BasicPlatformCapability.java)
- [sulong/projects/com.oracle.truffle.llvm.parser.factories/src/com/oracle/truffle/llvm/parser/factories/DarwinAArch64PlatformCapability.java](sulong/projects/com.oracle.truffle.llvm.parser.factories/src/com/oracle/truffle/llvm/parser/factories/DarwinAArch64PlatformCapability.java)
- [sulong/projects/com.oracle.truffle.llvm.parser.factories/src/com/oracle/truffle/llvm/parser/factories/DarwinAMD64PlatformCapability.java](sulong/projects/com.oracle.truffle.llvm.parser.factories/src/com/oracle/truffle/llvm/parser/factories/DarwinAMD64PlatformCapability.java)
- [sulong/projects/com.oracle.truffle.llvm.parser.factories/src/com/oracle/truffle/llvm/parser/factories/LinuxAArch64PlatformCapability.java](sulong/projects/com.oracle.truffle.llvm.parser.factories/src/com/oracle/truffle/llvm/parser/factories/LinuxAArch64PlatformCapability.java)
- [sulong/projects/com.oracle.truffle.llvm.parser.factories/src/com/oracle/truffle/llvm/parser/factories/LinuxAMD64PlatformCapability.java](sulong/projects/com.oracle.truffle.llvm.parser.factories/src/com/oracle/truffle/llvm/parser/factories/LinuxAMD64PlatformCapability.java)
- [sulong/projects/com.oracle.truffle.llvm.parser.factories/src/com/oracle/truffle/llvm/parser/factories/PlatformCapabilityBase.java](sulong/projects/com.oracle.truffle.llvm.parser.factories/src/com/oracle/truffle/llvm/parser/factories/PlatformCapabilityBase.java)
- [sulong/projects/com.oracle.truffle.llvm.parser.factories/src/com/oracle/truffle/llvm/parser/factories/UnknownBasicPlatformCapability.java](sulong/projects/com.oracle.truffle.llvm.parser.factories/src/com/oracle/truffle/llvm/parser/factories/UnknownBasicPlatformCapability.java)
- [sulong/projects/com.oracle.truffle.llvm.parser.factories/src/com/oracle/truffle/llvm/parser/factories/WindowsAMD64PlatformCapability.java](sulong/projects/com.oracle.truffle.llvm.parser.factories/src/com/oracle/truffle/llvm/parser/factories/WindowsAMD64PlatformCapability.java)
- [sulong/projects/com.oracle.truffle.llvm.parser/src/com/oracle/truffle/llvm/parser/LLVMParser.java](sulong/projects/com.oracle.truffle.llvm.parser/src/com/oracle/truffle/llvm/parser/LLVMParser.java)
- [sulong/projects/com.oracle.truffle.llvm.parser/src/com/oracle/truffle/llvm/parser/LLVMParserResult.java](sulong/projects/com.oracle.truffle.llvm.parser/src/com/oracle/truffle/llvm/parser/LLVMParserResult.java)
- [sulong/projects/com.oracle.truffle.llvm.parser/src/com/oracle/truffle/llvm/parser/LLVMParserRuntime.java](sulong/projects/com.oracle.truffle.llvm.parser/src/com/oracle/truffle/llvm/parser/LLVMParserRuntime.java)
- [sulong/projects/com.oracle.truffle.llvm.parser/src/com/oracle/truffle/llvm/parser/LazyToTruffleConverterImpl.java](sulong/projects/com.oracle.truffle.llvm.parser/src/com/oracle/truffle/llvm/parser/LazyToTruffleConverterImpl.java)
- [sulong/projects/com.oracle.truffle.llvm.parser/src/com/oracle/truffle/llvm/parser/metadata/MDAggregateNode.java](sulong/projects/com.oracle.truffle.llvm.parser/src/com/oracle/truffle/llvm/parser/metadata/MDAggregateNode.java)
- [sulong/projects/com.oracle.truffle.llvm.parser/src/com/oracle/truffle/llvm/parser/metadata/debuginfo/DIScopeBuilder.java](sulong/projects/com.oracle.truffle.llvm.parser/src/com/oracle/truffle/llvm/parser/metadata/debuginfo/DIScopeBuilder.java)
- [sulong/projects/com.oracle.truffle.llvm.parser/src/com/oracle/truffle/llvm/parser/nodes/LLVMBitcodeInstructionVisitor.java](sulong/projects/com.oracle.truffle.llvm.parser/src/com/oracle/truffle/llvm/parser/nodes/LLVMBitcodeInstructionVisitor.java)
- [sulong/projects/com.oracle.truffle.llvm.parser/src/com/oracle/truffle/llvm/parser/nodes/LLVMRuntimeDebugInformation.java](sulong/projects/com.oracle.truffle.llvm.parser/src/com/oracle/truffle/llvm/parser/nodes/LLVMRuntimeDebugInformation.java)
- [sulong/projects/com.oracle.truffle.llvm.parser/src/com/oracle/truffle/llvm/parser/nodes/LLVMSymbolReadResolver.java](sulong/projects/com.oracle.truffle.llvm.parser/src/com/oracle/truffle/llvm/parser/nodes/LLVMSymbolReadResolver.java)
- [sulong/projects/com.oracle.truffle.llvm.parser/src/com/oracle/truffle/llvm/parser/text/LLScanner.java](sulong/projects/com.oracle.truffle.llvm.parser/src/com/oracle/truffle/llvm/parser/text/LLScanner.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/CommonNodeFactory.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/CommonNodeFactory.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/ContextExtension.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/ContextExtension.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/InternalLibraryLocator.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/InternalLibraryLocator.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMAlias.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMAlias.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMConfig.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMConfig.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMContext.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMContext.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMFunction.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMFunction.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMFunctionCode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMFunctionCode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMFunctionDescriptor.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMFunctionDescriptor.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMGetStackFromThreadNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMGetStackFromThreadNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMIntrinsicProvider.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMIntrinsicProvider.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMLanguage.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMLanguage.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMScope.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMScope.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMSymbol.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMSymbol.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMThreadLocalPointer.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMThreadLocalPointer.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/NativeContextExtension.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/NativeContextExtension.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/NodeFactory.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/NodeFactory.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/PlatformCapability.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/PlatformCapability.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/SulongLibrary.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/SulongLibrary.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/config/Configuration.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/config/Configuration.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/config/ConfigurationFactory.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/config/ConfigurationFactory.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/config/Configurations.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/config/Configurations.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/debug/LLVMDebuggerValue.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/debug/LLVMDebuggerValue.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/debug/debugexpr/parser/antlr/DebugExprParser.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/debug/debugexpr/parser/antlr/DebugExprParser.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/debug/debugexpr/parser/antlr/DebugExpression.g4](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/debug/debugexpr/parser/antlr/DebugExpression.g4)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/debug/debugexpr/parser/antlr/DebugExpressionLexer.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/debug/debugexpr/parser/antlr/DebugExpressionLexer.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/debug/debugexpr/parser/antlr/DebugExpressionParser.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/debug/debugexpr/parser/antlr/DebugExpressionParser.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/floating/LLVM80BitFloat.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/floating/LLVM80BitFloat.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/global/LLVMGlobal.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/global/LLVMGlobal.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/global/LLVMGlobalContainer.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/global/LLVMGlobalContainer.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/instruments/trace/LLVMTraceNodeFactory.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/instruments/trace/LLVMTraceNodeFactory.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/instruments/trace/LLVMTracerInstrument.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/instruments/trace/LLVMTracerInstrument.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/LLVMAsForeignNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/LLVMAsForeignNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/LLVMDataEscapeNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/LLVMDataEscapeNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/LLVMForeignCallNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/LLVMForeignCallNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/LLVMForeignConstructorCallNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/LLVMForeignConstructorCallNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/LLVMForeignFunctionCallNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/LLVMForeignFunctionCallNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/LLVMInternalTruffleObject.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/LLVMInternalTruffleObject.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/LLVMNegatedForeignObject.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/LLVMNegatedForeignObject.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/LLVMTypedForeignObject.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/LLVMTypedForeignObject.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/access/LLVMAccessForeignObjectNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/access/LLVMAccessForeignObjectNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/access/LLVMInteropAccessNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/access/LLVMInteropAccessNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/access/LLVMInteropReadNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/access/LLVMInteropReadNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/access/LLVMInteropType.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/access/LLVMInteropType.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/access/LLVMInteropWriteNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/access/LLVMInteropWriteNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/access/LLVMResolveForeignClassChainNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/access/LLVMResolveForeignClassChainNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/access/LLVMWriteToForeignObjectNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/access/LLVMWriteToForeignObjectNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/convert/ToLLVM.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/convert/ToLLVM.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/export/LLVMForeignDirectSuperElemPtrNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/export/LLVMForeignDirectSuperElemPtrNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/export/LLVMForeignGetIndexPointerNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/export/LLVMForeignGetIndexPointerNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/export/LLVMForeignGetMemberPointerNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/export/LLVMForeignGetMemberPointerNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/export/LLVMForeignGetSuperElemPtrNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/export/LLVMForeignGetSuperElemPtrNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/export/LLVMForeignReadNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/export/LLVMForeignReadNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/export/LLVMForeignVirtualSuperElemPtrNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/export/LLVMForeignVirtualSuperElemPtrNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/export/LLVMForeignWriteNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/export/LLVMForeignWriteNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/nfi/LLVMNativeWrapper.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/nfi/LLVMNativeWrapper.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/library/internal/LLVMAsForeignLibrary.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/library/internal/LLVMAsForeignLibrary.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/library/internal/LLVMAsForeignLibraryDefaults.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/library/internal/LLVMAsForeignLibraryDefaults.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/library/internal/LLVMManagedAccessDefaults.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/library/internal/LLVMManagedAccessDefaults.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/library/internal/LLVMNativeLibrary.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/library/internal/LLVMNativeLibrary.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/library/internal/LLVMNativeLibraryDefaults.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/library/internal/LLVMNativeLibraryDefaults.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/memory/LLVMThreadingStack.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/memory/LLVMThreadingStack.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/api/LLVMStoreNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/api/LLVMStoreNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/api/LLVMToNativeNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/api/LLVMToNativeNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/asm/support/LLVMAMD64GetTlsNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/asm/support/LLVMAMD64GetTlsNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/asm/support/LLVMAMD64WriteNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/asm/support/LLVMAMD64WriteNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/asm/syscall/LLVMAMD64SyscallArchPrctlNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/asm/syscall/LLVMAMD64SyscallArchPrctlNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/asm/syscall/LLVMAMD64SyscallSetTidAddressNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/asm/syscall/LLVMAMD64SyscallSetTidAddressNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/asm/syscall/posix/LLVMPosixCallNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/asm/syscall/posix/LLVMPosixCallNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/cast/LLVMToAddressNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/cast/LLVMToAddressNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/func/LLVMCallNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/func/LLVMCallNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/func/LLVMDispatchNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/func/LLVMDispatchNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/func/LLVMGlobalRootNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/func/LLVMGlobalRootNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/func/LLVMLookupDispatchTargetNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/func/LLVMLookupDispatchTargetNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/func/LLVMLookupDispatchTargetSymbolNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/func/LLVMLookupDispatchTargetSymbolNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/func/LLVMNativeDispatchNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/func/LLVMNativeDispatchNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/c/LLVMCMathsIntrinsics.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/c/LLVMCMathsIntrinsics.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/c/LLVMDLClose.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/c/LLVMDLClose.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/c/LLVMDLOpen.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/c/LLVMDLOpen.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/c/LLVMDLSym.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/c/LLVMDLSym.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/interop/LLVMPolyglotBoxedPredicate.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/interop/LLVMPolyglotBoxedPredicate.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/interop/LLVMPolyglotEval.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/interop/LLVMPolyglotEval.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/interop/LLVMPolyglotImport.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/interop/LLVMPolyglotImport.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/interop/LLVMPolyglotNewInstance.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/interop/LLVMPolyglotNewInstance.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/interop/LLVMTruffleDecorateFunction.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/interop/LLVMTruffleDecorateFunction.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/interop/LLVMTruffleManagedMalloc.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/interop/LLVMTruffleManagedMalloc.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/interop/LLVMVirtualMalloc.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/interop/LLVMVirtualMalloc.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/interop/typed/LLVMPolyglotAsTyped.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/interop/typed/LLVMPolyglotAsTyped.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/interop/typed/LLVMPolyglotFromTyped.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/interop/typed/LLVMPolyglotFromTyped.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/interop/typed/LLVMTypeIDNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/interop/typed/LLVMTypeIDNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/aarch64/darwin/LLVMDarwinAarch64VaListStorage.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/aarch64/darwin/LLVMDarwinAarch64VaListStorage.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/aarch64/linux/LLVMLinuxAarch64VaListStorage.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/aarch64/linux/LLVMLinuxAarch64VaListStorage.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/debug/LLVMToDebugDeclaration.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/debug/LLVMToDebugDeclaration.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/va/LLVMVAArg.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/va/LLVMVAArg.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/va/LLVMVACopy.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/va/LLVMVACopy.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/va/LLVMVAEnd.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/va/LLVMVAEnd.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/va/LLVMVAListNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/va/LLVMVAListNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/va/LLVMVAStart.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/va/LLVMVAStart.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/va/LLVMVaListLibrary.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/va/LLVMVaListLibrary.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/va/LLVMVaListStorage.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/va/LLVMVaListStorage.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/x86/LLVMX86_64VaListStorage.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/x86/LLVMX86_64VaListStorage.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/x86/LLVMX86_VectorMathNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/x86/LLVMX86_VectorMathNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/x86_win/LLVMX86_64_WinVaListStorage.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/x86_win/LLVMX86_64_WinVaListStorage.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/multithreading/LLVMThreadIntrinsics.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/multithreading/LLVMThreadIntrinsics.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/multithreading/LLVMThreadKeyIntrinsics.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/multithreading/LLVMThreadKeyIntrinsics.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/multithreading/LLVMThreadStart.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/multithreading/LLVMThreadStart.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/sulong/LLVMRunDestructorFunctions.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/sulong/LLVMRunDestructorFunctions.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/memory/ProtectReadOnlyGlobalsBlockNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/memory/ProtectReadOnlyGlobalsBlockNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/memory/rmw/LLVMI16RMWNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/memory/rmw/LLVMI16RMWNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/memory/rmw/LLVMI1RMWNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/memory/rmw/LLVMI1RMWNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/memory/rmw/LLVMI32RMWNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/memory/rmw/LLVMI32RMWNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/memory/rmw/LLVMI64RMWNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/memory/rmw/LLVMI64RMWNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/memory/rmw/LLVMI8RMWNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/memory/rmw/LLVMI8RMWNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/op/LLVMAddressEqualsNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/op/LLVMAddressEqualsNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/op/LLVMArithmeticNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/op/LLVMArithmeticNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/op/LLVMFunnelShiftNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/op/LLVMFunnelShiftNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/op/LLVMPointerCompareNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/op/LLVMPointerCompareNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/op/ToComparableValue.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/op/ToComparableValue.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/others/LLVMAccessGlobalSymbolNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/others/LLVMAccessGlobalSymbolNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/others/LLVMAccessSymbolNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/others/LLVMAccessSymbolNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/others/LLVMAccessThreadLocalSymbolNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/others/LLVMAccessThreadLocalSymbolNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/util/LLVMSameObjectNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/util/LLVMSameObjectNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/vars/AggregateLiteralInPlaceNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/vars/AggregateLiteralInPlaceNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/vars/AggregateTLGlobalInPlaceNode.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/vars/AggregateTLGlobalInPlaceNode.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/options/SulongEngineOption.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/options/SulongEngineOption.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/options/TargetStream.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/options/TargetStream.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/pointer/CommonPointerLibraries.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/pointer/CommonPointerLibraries.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/pointer/LLVMMaybeVaPointer.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/pointer/LLVMMaybeVaPointer.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/pointer/LLVMPointerImpl.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/pointer/LLVMPointerImpl.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/pointer/ManagedPointerLibraries.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/pointer/ManagedPointerLibraries.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/pointer/NativePointerLibraries.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/pointer/NativePointerLibraries.java)
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/pthread/LLVMPThreadContext.java](sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/pthread/LLVMPThreadContext.java)
- [sulong/projects/com.oracle.truffle.llvm.spi/src/com/oracle/truffle/llvm/spi/NativeTypeLibrary.java](sulong/projects/com.oracle.truffle.llvm.spi/src/com/oracle/truffle/llvm/spi/NativeTypeLibrary.java)
- [sulong/projects/com.oracle.truffle.llvm.spi/src/com/oracle/truffle/llvm/spi/internal/LLVMResourceProvider.java](sulong/projects/com.oracle.truffle.llvm.spi/src/com/oracle/truffle/llvm/spi/internal/LLVMResourceProvider.java)
- [sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/AbstractToolchainWrapper.java](sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/AbstractToolchainWrapper.java)
- [sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/BinUtil.java](sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/BinUtil.java)
- [sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/ClangCL.java](sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/ClangCL.java)
- [sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/Flang.java](sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/Flang.java)
- [sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/LLVMConfig.java](sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/LLVMConfig.java)
- [sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/Linker.java](sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/Linker.java)
- [sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/NativeToolchainWrapper.java](sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/NativeToolchainWrapper.java)
- [sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/common/ClangLike.java](sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/common/ClangLike.java)
- [sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/common/ClangLikeBase.java](sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/common/ClangLikeBase.java)
- [sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/common/Driver.java](sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/common/Driver.java)
- [sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/darwin/DarwinClangLike.java](sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/darwin/DarwinClangLike.java)
- [sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/darwin/DarwinLinker.java](sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/darwin/DarwinLinker.java)
- [sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/linux/LinuxLinker.java](sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/linux/LinuxLinker.java)
- [sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/windows/WindowsLinker.java](sulong/projects/com.oracle.truffle.llvm.toolchain.launchers/src/com/oracle/truffle/llvm/toolchain/launchers/windows/WindowsLinker.java)
- [sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/ParserDriver.java](sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/ParserDriver.java)
- [sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/initialization/AllocExternalSymbolNode.java](sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/initialization/AllocExternalSymbolNode.java)
- [sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/initialization/DataSectionFactory.java](sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/initialization/DataSectionFactory.java)
- [sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/initialization/InitializeExternalNode.java](sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/initialization/InitializeExternalNode.java)
- [sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/initialization/InitializeGlobalNode.java](sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/initialization/InitializeGlobalNode.java)
- [sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/initialization/InitializeModuleNode.java](sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/initialization/InitializeModuleNode.java)
- [sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/initialization/InitializeOverwriteNode.java](sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/initialization/InitializeOverwriteNode.java)
- [sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/initialization/InitializeSymbolsNode.java](sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/initialization/InitializeSymbolsNode.java)
- [sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/initialization/LoadModulesNode.java](sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/initialization/LoadModulesNode.java)
- [sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/initialization/LoadNativeNode.java](sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/initialization/LoadNativeNode.java)
- [sulong/tests/com.oracle.truffle.llvm.tests.interop.native/interop/assignManagedFunction.c](sulong/tests/com.oracle.truffle.llvm.tests.interop.native/interop/assignManagedFunction.c)
- [sulong/tests/com.oracle.truffle.llvm.tests.pthread.native/c/pthread_test.c](sulong/tests/com.oracle.truffle.llvm.tests.pthread.native/c/pthread_test.c)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/expression/DSLExpression.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/expression/DSLExpression.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/expression/Expression.g4](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/expression/Expression.g4)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/expression/ExpressionLexer.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/expression/ExpressionLexer.java)
- [truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/expression/ExpressionParser.java](truffle/src/com.oracle.truffle.dsl.processor/src/com/oracle/truffle/dsl/processor/expression/ExpressionParser.java)
- [truffle/src/com.oracle.truffle.sl/src/com/oracle/truffle/sl/parser/SimpleLanguage.g4](truffle/src/com.oracle.truffle.sl/src/com/oracle/truffle/sl/parser/SimpleLanguage.g4)
- [truffle/src/com.oracle.truffle.sl/src/com/oracle/truffle/sl/parser/SimpleLanguageBaseVisitor.java](truffle/src/com.oracle.truffle.sl/src/com/oracle/truffle/sl/parser/SimpleLanguageBaseVisitor.java)
- [truffle/src/com.oracle.truffle.sl/src/com/oracle/truffle/sl/parser/SimpleLanguageLexer.java](truffle/src/com.oracle.truffle.sl/src/com/oracle/truffle/sl/parser/SimpleLanguageLexer.java)
- [truffle/src/com.oracle.truffle.sl/src/com/oracle/truffle/sl/parser/SimpleLanguageParser.java](truffle/src/com.oracle.truffle.sl/src/com/oracle/truffle/sl/parser/SimpleLanguageParser.java)
- [truffle/src/com.oracle.truffle.sl/src/com/oracle/truffle/sl/parser/SimpleLanguageVisitor.java](truffle/src/com.oracle.truffle.sl/src/com/oracle/truffle/sl/parser/SimpleLanguageVisitor.java)

</details>



Sulong is the LLVM bitcode execution engine for GraalVM, implemented as a Truffle language. It executes programs compiled to LLVM bitcode (`.bc` or `.ll` files) by translating LLVM IR into Truffle AST nodes, which are then optimized and compiled by the Graal compiler. Sulong enables native code execution on GraalVM with seamless interoperability with other GraalVM languages.

The implementation is located in the `sulong` suite. The core runtime is in `com.oracle.truffle.llvm.runtime`, the parser in `com.oracle.truffle.llvm.parser`, and the main language implementation in `com.oracle.truffle.llvm`.

Sources:
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMLanguage.java:101-117]()
- [sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/ParserDriver.java:30-70]()

## Architecture Overview

Sulong's architecture consists of several key subsystems that work together to execute LLVM bitcode:

**Core Components and Code Entities:**

```mermaid
graph TB
    subgraph "Language Entry Point"
        LLVMLanguage["LLVMLanguage<br/>(com.oracle.truffle.llvm.runtime)"]
    end
    
    subgraph "Execution Context"
        LLVMContext["LLVMContext<br/>(manages global state)"]
        LLVMThreadLocalValue["LLVMThreadLocalValue<br/>(thread-local storage)"]
    end
    
    subgraph "Parsing & Loading"
        ParserDriver["ParserDriver<br/>(com.oracle.truffle.llvm)"]
        LLVMParser["LLVMParser<br/>(com.oracle.truffle.llvm.parser)"]
        BinaryParser["BinaryParser<br/>(reads bitcode)"]
        LazyToTruffleConverter["LazyToTruffleConverterImpl<br/>(AST generation)"]
    end
    
    subgraph "Symbol Management"
        LLVMScope["LLVMScope<br/>(symbol table)"]
        LLVMSymbol["LLVMSymbol<br/>(functions/globals)"]
    end
    
    subgraph "Function Execution"
        LLVMFunction["LLVMFunction"]
        LLVMFunctionCode["LLVMFunctionCode"]
        LLVMFunctionDescriptor["LLVMFunctionDescriptor"]
        LLVMDispatchNode["LLVMDispatchNode<br/>(call dispatch)"]
    end
    
    subgraph "Initialization"
        LoadModulesNode["LoadModulesNode"]
        InitializeSymbolsNode["InitializeSymbolsNode"]
        InitializeGlobalNode["InitializeGlobalNode"]
        InitializeExternalNode["InitializeExternalNode"]
    end
    
    LLVMLanguage --> LLVMContext
    LLVMContext --> LLVMThreadLocalValue
    LLVMContext --> LLVMScope
    
    ParserDriver --> BinaryParser
    ParserDriver --> LLVMParser
    LLVMParser --> LazyToTruffleConverter
    LLVMParser --> LoadModulesNode
    
    LoadModulesNode --> InitializeSymbolsNode
    LoadModulesNode --> InitializeGlobalNode
    LoadModulesNode --> InitializeExternalNode
    
    LLVMScope --> LLVMSymbol
    LLVMSymbol --> LLVMFunction
    
    LLVMFunction --> LLVMFunctionCode
    LLVMFunction --> LLVMFunctionDescriptor
    LLVMFunctionDescriptor --> LLVMDispatchNode
```

Sources:
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMContext.java:92-135]()
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMLanguage.java:101-117]()
- [sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/ParserDriver.java:93-114]()
- [sulong/projects/com.oracle.truffle.llvm.parser/src/com/oracle/truffle/llvm/parser/LLVMParser.java:50-80]()

## Execution Context and Memory

The `LLVMContext` class manages the execution state for LLVM programs, holding global variables, function symbols, and library references. It handles the lifecycle of the execution environment, including initialization (`__sulong_init_context`) and disposal (`__sulong_dispose_context`) [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMContext.java:93-94]().

### Threading and Stack
Sulong manages its own threading stack through `LLVMThreadingStack` [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMContext.java:145](). Every thread has an `LLVMStack` which provides the memory area for `alloca` instructions.

### Thread-Local Storage (TLS)
TLS is supported via `LLVMThreadLocalValue` [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMLanguage.java:74](). Initializers for TLS globals are tracked in `LLVMContext` and applied when new threads are initialized [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMContext.java:143-144]().

Sources:
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMContext.java:141-150]()
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/memory/LLVMStack.java:64-72]()

## Function Dispatch and Handling

Sulong represents functions using a tiered structure to support lazy parsing and native execution.

| Class | Role |
| :--- | :--- |
| `LLVMFunction` | The logical symbol (name, type, index) [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMFunction.java:1-50](). |
| `LLVMFunctionCode` | The implementation, which can be bitcode, a native pointer, or an intrinsic [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMFunctionCode.java:1-100](). |
| `LLVMFunctionDescriptor` | A TruffleObject that links a symbol to its code and handles `toNative` transitions [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMFunctionDescriptor.java:79-109](). |

**Dispatch Flow:**
1. `LLVMDispatchNode` performs the call [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/func/LLVMDispatchNode.java:79]().
2. If the target is a bitcode function, it invokes the `CallTarget` stored in `LLVMFunctionCode`.
3. If the target is native, it uses the Truffle NFI via `NFIContextExtension` to transition to native execution [sulong/projects/com.oracle.truffle.llvm.nativemode/src/com/oracle/truffle/llvm/nativemode/runtime/NFIContextExtension.java:30-50]().

Sources:
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/LLVMFunctionDescriptor.java:148-160]()
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/func/LLVMDispatchNode.java:79-115]()

## Bitcode Parsing and Node Factory

The `ParserDriver` orchestrates the conversion of bitcode to Truffle ASTs [sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/ParserDriver.java:93-103]().

1. **Scanner & Model**: `LLVMScanner` reads the bitcode stream into a `ModelModule`.
2. **Instruction Visitor**: `LLVMBitcodeInstructionVisitor` iterates over LLVM instructions (e.g., `LoadInstruction`, `BinaryOperationInstruction`) and uses a `NodeFactory` to create Truffle nodes [sulong/projects/com.oracle.truffle.llvm.parser/src/com/oracle/truffle/llvm/parser/nodes/LLVMBitcodeInstructionVisitor.java:50-95]().
3. **Node Factory**: `BasicNodeFactory` implements the `NodeFactory` interface, producing nodes for arithmetic, memory operations (load/store), and control flow [sulong/projects/com.oracle.truffle.llvm.parser.factories/src/com/oracle/truffle/llvm/parser/factories/BasicNodeFactory.java:30-110]().

**Parser to Node Mapping:**

```mermaid
graph LR
    subgraph "LLVM IR Space"
        LoadInst["LoadInstruction"]
        AddInst["BinaryOperationInstruction (ADD)"]
        BrInst["BranchInstruction"]
    end

    subgraph "Node Factory (BasicNodeFactory)"
        Factory["NodeFactory Interface"]
    end

    subgraph "Truffle AST Space"
        LoadNode["LLVMLoadNode"]
        AddNode["LLVMArithmeticOperation (ADD)"]
        BrNode["LLVMBrUnconditionalNode"]
    end

    LoadInst --> Factory
    AddInst --> Factory
    BrInst --> Factory
    
    Factory --> LoadNode
    Factory --> AddNode
    Factory --> BrNode
```

Sources:
- [sulong/projects/com.oracle.truffle.llvm.parser/src/com/oracle/truffle/llvm/parser/nodes/LLVMBitcodeInstructionVisitor.java:1-102]()
- [sulong/projects/com.oracle.truffle.llvm.parser.factories/src/com/oracle/truffle/llvm/parser/factories/BasicNodeFactory.java:70-105]()

## Interoperability and Type System

Sulong implements the Truffle Interop Library to allow LLVM objects to be accessed by other languages.

### LLVMInteropType
The `LLVMInteropType` system describes how native memory should be interpreted during interop [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/access/LLVMInteropType.java:85](). It maps LLVM types to interop concepts:
- `Value`: Primitive types (I1, I8, Float, Pointer, etc.) [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/access/LLVMInteropType.java:156-175]().
- `Structured`: Structs and arrays.
- `Buffer`: Raw memory buffers [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/access/LLVMInteropType.java:88]().

### Variable Argument Lists (va_list)
Handling `va_list` across language boundaries is complex. Sulong uses `LLVMMaybeVaPointer` to wrap pointers that might be used as `va_list` [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/pointer/LLVMMaybeVaPointer.java:96](). 
- If `va_start` is called on such a pointer, it transitions to a managed `vaList` storage [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/pointer/LLVMMaybeVaPointer.java:102]().
- Architecture-specific storage (e.g., `LLVMX86_64VaListStorage`, `LLVMDarwinAarch64VaListStorage`) handles the actual argument extraction according to the platform's ABI [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/nodes/intrinsics/llvm/va/LLVMVaListStorage.java:1-50]().

Sources:
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/interop/access/LLVMInteropType.java:85-180]()
- [sulong/projects/com.oracle.truffle.llvm.runtime/src/com/oracle/truffle/llvm/runtime/pointer/LLVMMaybeVaPointer.java:76-123]()

## Module Initialization

When a bitcode file is loaded, `LoadModulesNode` executes the initialization pipeline in phases [sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/initialization/LoadModulesNode.java:114-130]():

1. **BUILD_SCOPES**: Creates the `LLVMScope` for the module.
2. **INIT_SYMBOLS**: Allocates symbols in the global scope [sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/initialization/InitializeSymbolsNode.java:1-50]().
3. **INIT_EXTERNALS**: Resolves symbols defined in other libraries [sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/initialization/InitializeExternalNode.java:1-40]().
4. **INIT_GLOBALS**: Allocates and initializes global variable memory [sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/initialization/InitializeGlobalNode.java:1-60]().
5. **INIT_MODULE**: Runs constructors (`llvm.global_ctors`).

Sources:
- [sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/initialization/LoadModulesNode.java:70-146]()
- [sulong/projects/com.oracle.truffle.llvm/src/com/oracle/truffle/llvm/ParserDriver.java:140-160]()

---

# Page: Espresso: Java on Truffle

# Espresso: Java on Truffle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/jdk.graal.compiler.hostvmaccess/src/META-INF/services/jdk.graal.compiler.vmaccess.VMAccess$Builder](compiler/src/jdk.graal.compiler.hostvmaccess/src/META-INF/services/jdk.graal.compiler.vmaccess.VMAccess$Builder)
- [compiler/src/jdk.graal.compiler.hostvmaccess/src/jdk/graal/compiler/hostvmaccess/HostVMAccess.java](compiler/src/jdk.graal.compiler.hostvmaccess/src/jdk/graal/compiler/hostvmaccess/HostVMAccess.java)
- [compiler/src/jdk.graal.compiler.hostvmaccess/src/jdk/graal/compiler/hostvmaccess/HostVMAccessBuilder.java](compiler/src/jdk.graal.compiler.hostvmaccess/src/jdk/graal/compiler/hostvmaccess/HostVMAccessBuilder.java)
- [compiler/src/jdk.graal.compiler.hostvmaccess/src/jdk/graal/compiler/hostvmaccess/HostVMAccessClassLoader.java](compiler/src/jdk.graal.compiler.hostvmaccess/src/jdk/graal/compiler/hostvmaccess/HostVMAccessClassLoader.java)
- [compiler/src/jdk.graal.compiler.hostvmaccess/src/jdk/graal/compiler/hostvmaccess/HostVMResolvedJavaModuleImpl.java](compiler/src/jdk.graal.compiler.hostvmaccess/src/jdk/graal/compiler/hostvmaccess/HostVMResolvedJavaModuleImpl.java)
- [compiler/src/jdk.graal.compiler.hostvmaccess/src/jdk/graal/compiler/hostvmaccess/HostVMResolvedJavaModuleLayerImpl.java](compiler/src/jdk.graal.compiler.hostvmaccess/src/jdk/graal/compiler/hostvmaccess/HostVMResolvedJavaModuleLayerImpl.java)
- [compiler/src/jdk.graal.compiler.hostvmaccess/src/jdk/graal/compiler/hostvmaccess/HostVMResolvedJavaPackageImpl.java](compiler/src/jdk.graal.compiler.hostvmaccess/src/jdk/graal/compiler/hostvmaccess/HostVMResolvedJavaPackageImpl.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/annotation/test/TestAnnotationsBase.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/annotation/test/TestAnnotationsBase.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/annotation/test/TestAnnotationsOnTypes.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/annotation/test/TestAnnotationsOnTypes.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/api/directives/test/BlackholeDirectiveTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/api/directives/test/BlackholeDirectiveTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/core/test/VerifyAnnotatedElementUsage.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/core/test/VerifyAnnotatedElementUsage.java)
- [compiler/src/jdk.graal.compiler.vmaccess/src/jdk/graal/compiler/vmaccess/ModuleSupport.java](compiler/src/jdk.graal.compiler.vmaccess/src/jdk/graal/compiler/vmaccess/ModuleSupport.java)
- [compiler/src/jdk.graal.compiler.vmaccess/src/jdk/graal/compiler/vmaccess/ResolvedJavaModule.java](compiler/src/jdk.graal.compiler.vmaccess/src/jdk/graal/compiler/vmaccess/ResolvedJavaModule.java)
- [compiler/src/jdk.graal.compiler.vmaccess/src/jdk/graal/compiler/vmaccess/ResolvedJavaModuleLayer.java](compiler/src/jdk.graal.compiler.vmaccess/src/jdk/graal/compiler/vmaccess/ResolvedJavaModuleLayer.java)
- [compiler/src/jdk.graal.compiler.vmaccess/src/jdk/graal/compiler/vmaccess/ResolvedJavaPackage.java](compiler/src/jdk.graal.compiler.vmaccess/src/jdk/graal/compiler/vmaccess/ResolvedJavaPackage.java)
- [compiler/src/jdk.graal.compiler.vmaccess/src/jdk/graal/compiler/vmaccess/VMAccess.java](compiler/src/jdk.graal.compiler.vmaccess/src/jdk/graal/compiler/vmaccess/VMAccess.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/annotation/EnumElement.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/annotation/EnumElement.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/core/common/type/CompressibleConstant.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/core/common/type/CompressibleConstant.java)
- [espresso-compiler-stub/src/com.oracle.truffle.espresso.vmaccess/src/com/oracle/truffle/espresso/vmaccess/EspressoExternalConstantReflectionProvider.java](espresso-compiler-stub/src/com.oracle.truffle.espresso.vmaccess/src/com/oracle/truffle/espresso/vmaccess/EspressoExternalConstantReflectionProvider.java)
- [espresso-compiler-stub/src/com.oracle.truffle.espresso.vmaccess/src/com/oracle/truffle/espresso/vmaccess/EspressoExternalObjectConstant.java](espresso-compiler-stub/src/com.oracle.truffle.espresso.vmaccess/src/com/oracle/truffle/espresso/vmaccess/EspressoExternalObjectConstant.java)
- [espresso-compiler-stub/src/com.oracle.truffle.espresso.vmaccess/src/com/oracle/truffle/espresso/vmaccess/EspressoExternalResolvedInstanceType.java](espresso-compiler-stub/src/com.oracle.truffle.espresso.vmaccess/src/com/oracle/truffle/espresso/vmaccess/EspressoExternalResolvedInstanceType.java)
- [espresso-compiler-stub/src/com.oracle.truffle.espresso.vmaccess/src/com/oracle/truffle/espresso/vmaccess/EspressoExternalResolvedJavaField.java](espresso-compiler-stub/src/com.oracle.truffle.espresso.vmaccess/src/com/oracle/truffle/espresso/vmaccess/EspressoExternalResolvedJavaField.java)
- [espresso-compiler-stub/src/com.oracle.truffle.espresso.vmaccess/src/com/oracle/truffle/espresso/vmaccess/EspressoExternalResolvedJavaMethod.java](espresso-compiler-stub/src/com.oracle.truffle.espresso.vmaccess/src/com/oracle/truffle/espresso/vmaccess/EspressoExternalResolvedJavaMethod.java)
- [espresso-compiler-stub/src/com.oracle.truffle.espresso.vmaccess/src/com/oracle/truffle/espresso/vmaccess/EspressoExternalResolvedJavaModule.java](espresso-compiler-stub/src/com.oracle.truffle.espresso.vmaccess/src/com/oracle/truffle/espresso/vmaccess/EspressoExternalResolvedJavaModule.java)
- [espresso-compiler-stub/src/com.oracle.truffle.espresso.vmaccess/src/com/oracle/truffle/espresso/vmaccess/EspressoExternalResolvedJavaPackage.java](espresso-compiler-stub/src/com.oracle.truffle.espresso.vmaccess/src/com/oracle/truffle/espresso/vmaccess/EspressoExternalResolvedJavaPackage.java)
- [espresso-compiler-stub/src/com.oracle.truffle.espresso.vmaccess/src/com/oracle/truffle/espresso/vmaccess/EspressoExternalVMAccess.java](espresso-compiler-stub/src/com.oracle.truffle.espresso.vmaccess/src/com/oracle/truffle/espresso/vmaccess/EspressoExternalVMAccess.java)
- [espresso-compiler-stub/src/com.oracle.truffle.espresso.vmaccess/src/com/oracle/truffle/espresso/vmaccess/EspressoExternalVMAccessBuilder.java](espresso-compiler-stub/src/com.oracle.truffle.espresso.vmaccess/src/com/oracle/truffle/espresso/vmaccess/EspressoExternalVMAccessBuilder.java)
- [espresso-shared/src/com.oracle.truffle.espresso.classfile/src/com/oracle/truffle/espresso/classfile/descriptors/ModifiedUTF8.java](espresso-shared/src/com.oracle.truffle.espresso.classfile/src/com/oracle/truffle/espresso/classfile/descriptors/ModifiedUTF8.java)
- [espresso-shared/src/com.oracle.truffle.espresso.classfile/src/com/oracle/truffle/espresso/classfile/descriptors/Symbols.java](espresso-shared/src/com.oracle.truffle.espresso.classfile/src/com/oracle/truffle/espresso/classfile/descriptors/Symbols.java)
- [espresso-shared/src/com.oracle.truffle.espresso.classfile/src/com/oracle/truffle/espresso/classfile/descriptors/SymbolsImpl.java](espresso-shared/src/com.oracle.truffle.espresso.classfile/src/com/oracle/truffle/espresso/classfile/descriptors/SymbolsImpl.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/api/CallFrame.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/api/CallFrame.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/api/Ids.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/api/Ids.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/api/JDWPContext.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/api/JDWPContext.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/api/KlassRef.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/api/KlassRef.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/api/MethodRef.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/api/MethodRef.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/api/ModuleRef.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/api/ModuleRef.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/api/VMEventListener.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/api/VMEventListener.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/api/VMEventListenerImpl.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/api/VMEventListenerImpl.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/AbstractBreakpointInfo.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/AbstractBreakpointInfo.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/BreakpointInfo.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/BreakpointInfo.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/ClassPrepareRequest.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/ClassPrepareRequest.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/DebuggerConnection.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/DebuggerConnection.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/DebuggerController.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/DebuggerController.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/EventInfo.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/EventInfo.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/HandshakeController.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/HandshakeController.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/JDWP.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/JDWP.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/JDWPInstrument.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/JDWPInstrument.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/LineBreakpointInfo.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/LineBreakpointInfo.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/MethodBreakpointInfo.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/MethodBreakpointInfo.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/RequestFilter.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/RequestFilter.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/RequestedJDWPEvents.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/RequestedJDWPEvents.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/SocketConnection.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/SocketConnection.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/SuspendedInfo.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/SuspendedInfo.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/UnknownSuspendedInfo.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/impl/UnknownSuspendedInfo.java)
- [espresso/src/com.oracle.truffle.espresso.jvmci/src/com/oracle/truffle/espresso/jvmci/meta/KlassConstant.java](espresso/src/com.oracle.truffle.espresso.jvmci/src/com/oracle/truffle/espresso/jvmci/meta/KlassConstant.java)
- [espresso/src/com.oracle.truffle.espresso.launcher/src/com/oracle/truffle/espresso/launcher/EspressoLauncher.java](espresso/src/com.oracle.truffle.espresso.launcher/src/com/oracle/truffle/espresso/launcher/EspressoLauncher.java)
- [espresso/src/com.oracle.truffle.espresso.libjavavm/src/com/oracle/truffle/espresso/libjavavm/Arguments.java](espresso/src/com.oracle.truffle.espresso.libjavavm/src/com/oracle/truffle/espresso/libjavavm/Arguments.java)
- [espresso/src/com.oracle.truffle.espresso.libjavavm/src/com/oracle/truffle/espresso/libjavavm/LibEspresso.java](espresso/src/com.oracle.truffle.espresso.libjavavm/src/com/oracle/truffle/espresso/libjavavm/LibEspresso.java)
- [espresso/src/com.oracle.truffle.espresso.libjavavm/src/com/oracle/truffle/espresso/libjavavm/arghelper/ArgumentsHandler.java](espresso/src/com.oracle.truffle.espresso.libjavavm/src/com/oracle/truffle/espresso/libjavavm/arghelper/ArgumentsHandler.java)
- [espresso/src/com.oracle.truffle.espresso.libjavavm/src/com/oracle/truffle/espresso/libjavavm/arghelper/PolyglotArgs.java](espresso/src/com.oracle.truffle.espresso.libjavavm/src/com/oracle/truffle/espresso/libjavavm/arghelper/PolyglotArgs.java)
- [espresso/src/com.oracle.truffle.espresso.libjavavm/src/com/oracle/truffle/espresso/libjavavm/jniapi/JNIVersion.java](espresso/src/com.oracle.truffle.espresso.libjavavm/src/com/oracle/truffle/espresso/libjavavm/jniapi/JNIVersion.java)
- [espresso/src/com.oracle.truffle.espresso.mokapot/include/jni.h](espresso/src/com.oracle.truffle.espresso.mokapot/include/jni.h)
- [espresso/src/com.oracle.truffle.espresso.mokapot/include/jni_unix.h](espresso/src/com.oracle.truffle.espresso.mokapot/include/jni_unix.h)
- [espresso/src/com.oracle.truffle.espresso.mokapot/include/jni_windows.h](espresso/src/com.oracle.truffle.espresso.mokapot/include/jni_windows.h)
- [espresso/src/com.oracle.truffle.espresso.mokapot/include/jvm.h](espresso/src/com.oracle.truffle.espresso.mokapot/include/jvm.h)
- [espresso/src/com.oracle.truffle.espresso.mokapot/include/jvmti_env.h](espresso/src/com.oracle.truffle.espresso.mokapot/include/jvmti_env.h)
- [espresso/src/com.oracle.truffle.espresso.mokapot/include/libjavavm_dynamic.h](espresso/src/com.oracle.truffle.espresso.mokapot/include/libjavavm_dynamic.h)
- [espresso/src/com.oracle.truffle.espresso.mokapot/include/management.h](espresso/src/com.oracle.truffle.espresso.mokapot/include/management.h)
- [espresso/src/com.oracle.truffle.espresso.mokapot/include/mokapot.h](espresso/src/com.oracle.truffle.espresso.mokapot/include/mokapot.h)
- [espresso/src/com.oracle.truffle.espresso.mokapot/mapfile-vers](espresso/src/com.oracle.truffle.espresso.mokapot/mapfile-vers)
- [espresso/src/com.oracle.truffle.espresso.mokapot/src/jvmti.c](espresso/src/com.oracle.truffle.espresso.mokapot/src/jvmti.c)
- [espresso/src/com.oracle.truffle.espresso.mokapot/src/management.c](espresso/src/com.oracle.truffle.espresso.mokapot/src/management.c)
- [espresso/src/com.oracle.truffle.espresso.mokapot/src/management1.c](espresso/src/com.oracle.truffle.espresso.mokapot/src/management1.c)
- [espresso/src/com.oracle.truffle.espresso.mokapot/src/management2.c](espresso/src/com.oracle.truffle.espresso.mokapot/src/management2.c)
- [espresso/src/com.oracle.truffle.espresso.mokapot/src/management3.c](espresso/src/com.oracle.truffle.espresso.mokapot/src/management3.c)
- [espresso/src/com.oracle.truffle.espresso.mokapot/src/management4.c](espresso/src/com.oracle.truffle.espresso.mokapot/src/management4.c)
- [espresso/src/com.oracle.truffle.espresso.mokapot/src/mokapot.c](espresso/src/com.oracle.truffle.espresso.mokapot/src/mokapot.c)
- [espresso/src/com.oracle.truffle.espresso.native/include/jni.h](espresso/src/com.oracle.truffle.espresso.native/include/jni.h)
- [espresso/src/com.oracle.truffle.espresso.native/include/jni_unix.h](espresso/src/com.oracle.truffle.espresso.native/include/jni_unix.h)
- [espresso/src/com.oracle.truffle.espresso.native/include/jni_windows.h](espresso/src/com.oracle.truffle.espresso.native/include/jni_windows.h)
- [espresso/src/com.oracle.truffle.espresso.native/include/nespresso.h](espresso/src/com.oracle.truffle.espresso.native/include/nespresso.h)
- [espresso/src/com.oracle.truffle.espresso.native/src/nespresso.c](espresso/src/com.oracle.truffle.espresso.native/src/nespresso.c)
- [espresso/src/com.oracle.truffle.espresso.processor/src/com/oracle/truffle/espresso/processor/EspressoProcessor.java](espresso/src/com.oracle.truffle.espresso.processor/src/com/oracle/truffle/espresso/processor/EspressoProcessor.java)
- [espresso/src/com.oracle.truffle.espresso.processor/src/com/oracle/truffle/espresso/processor/NativeEnvProcessor.java](espresso/src/com.oracle.truffle.espresso.processor/src/com/oracle/truffle/espresso/processor/NativeEnvProcessor.java)
- [espresso/src/com.oracle.truffle.espresso.processor/src/com/oracle/truffle/espresso/processor/SubstitutionFlag.java](espresso/src/com.oracle.truffle.espresso.processor/src/com/oracle/truffle/espresso/processor/SubstitutionFlag.java)
- [espresso/src/com.oracle.truffle.espresso.processor/src/com/oracle/truffle/espresso/processor/SubstitutionHelper.java](espresso/src/com.oracle.truffle.espresso.processor/src/com/oracle/truffle/espresso/processor/SubstitutionHelper.java)
- [espresso/src/com.oracle.truffle.espresso.processor/src/com/oracle/truffle/espresso/processor/SubstitutionProcessor.java](espresso/src/com.oracle.truffle.espresso.processor/src/com/oracle/truffle/espresso/processor/SubstitutionProcessor.java)
- [espresso/src/com.oracle.truffle.espresso.processor/src/com/oracle/truffle/espresso/processor/builders/StatementBuilder.java](espresso/src/com.oracle.truffle.espresso.processor/src/com/oracle/truffle/espresso/processor/builders/StatementBuilder.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/EspressoLanguage.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/EspressoLanguage.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/EspressoOptions.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/EspressoOptions.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/EspressoScope.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/EspressoScope.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/Util.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/Util.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/frame/EspressoFrameDescriptor.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/frame/EspressoFrameDescriptor.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/frame/FrameAnalysis.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/frame/FrameAnalysis.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/frame/FrameType.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/frame/FrameType.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/hierarchy/AssumptionGuardedValue.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/hierarchy/AssumptionGuardedValue.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/hierarchy/ClassHierarchyAssumption.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/hierarchy/ClassHierarchyAssumption.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/hierarchy/ClassHierarchyAssumptionImpl.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/hierarchy/ClassHierarchyAssumptionImpl.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/hierarchy/ClassHierarchyOracle.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/hierarchy/ClassHierarchyOracle.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/hierarchy/DefaultClassHierarchyOracle.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/hierarchy/DefaultClassHierarchyOracle.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/hierarchy/NoOpClassHierarchyOracle.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/hierarchy/NoOpClassHierarchyOracle.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/hierarchy/SingleImplementor.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/hierarchy/SingleImplementor.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/liveness/BlockBoundaryFinder.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/liveness/BlockBoundaryFinder.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/liveness/LivenessAnalysis.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/liveness/LivenessAnalysis.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/liveness/Record.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/analysis/liveness/Record.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/cds/Reader.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/cds/Reader.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/descriptors/EspressoSymbols.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/descriptors/EspressoSymbols.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/ffi/nfi/NativeUtils.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/ffi/nfi/NativeUtils.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ArrayKlass.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ArrayKlass.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/BootClassRegistry.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/BootClassRegistry.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ClassRegistries.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ClassRegistries.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ClassRegistry.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ClassRegistry.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ExtensionFieldsMetadata.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ExtensionFieldsMetadata.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/Field.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/Field.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/GuestClassRegistry.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/GuestClassRegistry.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/KeysArray.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/KeysArray.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/Klass.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/Klass.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/LinkedField.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/LinkedField.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/LinkedKlass.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/LinkedKlass.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/LinkedKlassFieldLayout.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/LinkedKlassFieldLayout.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/Method.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/Method.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ModuleTable.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ModuleTable.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ObjectKlass.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ObjectKlass.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/PackageTable.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/PackageTable.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/PrimitiveKlass.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/PrimitiveKlass.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/RedefineAddedField.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/RedefineAddedField.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/jvmci/external/JVMCIInteropHelper.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/jvmci/external/JVMCIInteropHelper.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/jni/JniEnv.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/jni/JniEnv.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/jni/JniVersion.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/jni/JniVersion.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/jni/NativeEnv.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/jni/NativeEnv.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/jni/RawBuffer.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/jni/RawBuffer.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/jvmti/JVMTI.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/jvmti/JVMTI.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/jvmti/JVMTIEnv.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/jvmti/JVMTIEnv.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/jvmti/JvmtiPhase.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/jvmti/JvmtiPhase.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/libs/Lib.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/libs/Lib.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/libs/libjava/LibJava.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/libs/libjava/LibJava.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/libs/libjava/impl/Target_java_lang_StackTraceElement.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/libs/libjava/impl/Target_java_lang_StackTraceElement.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/libs/libnet/LibNet.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/libs/libnet/LibNet.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/libs/libnio/LibNio.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/libs/libnio/LibNio.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/libs/libzip/LibZip.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/libs/libzip/LibZip.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/meta/Meta.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/meta/Meta.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/AbstractInstrumentableBytecodeNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/AbstractInstrumentableBytecodeNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/BciProvider.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/BciProvider.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/BytecodeNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/BytecodeNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/ContinuableMethodWithBytecode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/ContinuableMethodWithBytecode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/EspressoFrame.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/EspressoFrame.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/EspressoInstrumentableNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/EspressoInstrumentableNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/EspressoInstrumentableRootNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/EspressoInstrumentableRootNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/EspressoInstrumentableRootNodeImpl.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/EspressoInstrumentableRootNodeImpl.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/EspressoRootNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/EspressoRootNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/EspressoStatementNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/EspressoStatementNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/IntrinsicSubstitutorNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/IntrinsicSubstitutorNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/IntrinsifiedNativeMethodNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/IntrinsifiedNativeMethodNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/MethodWithBytecodeNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/MethodWithBytecodeNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/NativeMethodNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/NativeMethodNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/SubstitutionScope.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/SubstitutionScope.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/bytecodes/InitCheck.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/bytecodes/InitCheck.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/bytecodes/InstanceOf.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/bytecodes/InstanceOf.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/bytecodes/InvokeInterface.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/bytecodes/InvokeInterface.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/bytecodes/InvokeSpecial.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/bytecodes/InvokeSpecial.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/bytecodes/InvokeStatic.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/bytecodes/InvokeStatic.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/bytecodes/InvokeVirtual.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/bytecodes/InvokeVirtual.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/bytecodes/ReferenceArrayLoad.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/bytecodes/ReferenceArrayLoad.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/helper/EspressoReferenceArrayStoreNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/helper/EspressoReferenceArrayStoreNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/EspressoForeignProxyGenerator.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/EspressoForeignProxyGenerator.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/InvokeEspressoNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/InvokeEspressoNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/LookupInternalTypeConverterNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/LookupInternalTypeConverterNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/LookupProxyKlassNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/LookupProxyKlassNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/LookupTypeConverterNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/LookupTypeConverterNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/MethodArgsUtils.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/MethodArgsUtils.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/OverLoadedMethodSelectorNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/OverLoadedMethodSelectorNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/PolyglotTypeMappings.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/PolyglotTypeMappings.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/ToEspressoNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/ToEspressoNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/ToPrimitive.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/ToPrimitive.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/ToReference.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/ToReference.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/methodhandle/MHInvokeBasicNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/methodhandle/MHInvokeBasicNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/methodhandle/MHInvokeGenericNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/methodhandle/MHInvokeGenericNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/methodhandle/MHLinkToNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/methodhandle/MHLinkToNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/quick/BaseQuickNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/quick/BaseQuickNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/quick/QuickNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/quick/QuickNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/quick/invoke/InvokeContinuableNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/quick/invoke/InvokeContinuableNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/quick/invoke/InvokeDynamicCallSiteNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/quick/invoke/InvokeDynamicCallSiteNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/quick/invoke/InvokeHandleNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/quick/invoke/InvokeHandleNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/quick/invoke/InvokeInterfaceQuickNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/quick/invoke/InvokeInterfaceQuickNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/quick/invoke/InvokeQuickNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/quick/invoke/InvokeQuickNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/quick/invoke/InvokeSpecialQuickNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/quick/invoke/InvokeSpecialQuickNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/quick/invoke/InvokeStaticQuickNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/quick/invoke/InvokeStaticQuickNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/quick/invoke/InvokeVirtualQuickNode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/quick/invoke/InvokeVirtualQuickNode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/ClassInfo.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/ClassInfo.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/ClassRedefinition.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/ClassRedefinition.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/DetectedChange.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/DetectedChange.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/InnerClassRedefiner.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/InnerClassRedefiner.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/plugins/enums/EnumRedefinitionPlugin.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/plugins/enums/EnumRedefinitionPlugin.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/plugins/impl/ExternalPluginHandler.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/plugins/impl/ExternalPluginHandler.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/plugins/impl/RedefineListener.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/plugins/impl/RedefineListener.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/plugins/impl/RedefinitionPluginHandler.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/plugins/impl/RedefinitionPluginHandler.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/AgentLibraries.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/AgentLibraries.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoContext.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoContext.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoEnv.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoEnv.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoException.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoException.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoExitException.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoExitException.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoReferenceDrainer.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoReferenceDrainer.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoShutdownHandler.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoShutdownHandler.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoThreadLocalState.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoThreadLocalState.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/GuestAllocator.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/GuestAllocator.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/JDWPContextImpl.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/JDWPContextImpl.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/JImageLibrary.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/JImageLibrary.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/MethodKey.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/MethodKey.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/dispatch/staticobject/PrimitiveArrayInterop.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/dispatch/staticobject/PrimitiveArrayInterop.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/substitutions/CallableFromNative.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/substitutions/CallableFromNative.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/substitutions/Inject.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/substitutions/Inject.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/substitutions/InlineInBytecode.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/substitutions/InlineInBytecode.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/substitutions/JavaSubstitution.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/substitutions/JavaSubstitution.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/substitutions/LanguageFilter.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/substitutions/LanguageFilter.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/substitutions/ModuleExtension.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/substitutions/ModuleExtension.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/substitutions/Substitution.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/substitutions/Substitution.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/substitutions/SubstitutionFlag.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/substitutions/SubstitutionFlag.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/substitutions/Substitutions.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/substitutions/Substitutions.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/threads/EspressoThreadRegistry.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/threads/EspressoThreadRegistry.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/FrameCookie.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/FrameCookie.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/InterpreterToVM.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/InterpreterToVM.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/Management.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/Management.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/ModulesHelperVM.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/ModulesHelperVM.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/StackWalk.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/StackWalk.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/VM.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/VM.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/continuation/HostFrameRecord.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/continuation/HostFrameRecord.java)
- [espresso/src/org.graalvm.continuations/src/org/graalvm/continuations/Continuation.java](espresso/src/org.graalvm.continuations/src/org/graalvm/continuations/Continuation.java)
- [espresso/src/org.graalvm.continuations/src/org/graalvm/continuations/ContinuationEntryPoint.java](espresso/src/org.graalvm.continuations/src/org/graalvm/continuations/ContinuationEntryPoint.java)
- [espresso/src/org.graalvm.continuations/src/org/graalvm/continuations/ContinuationExecutionException.java](espresso/src/org.graalvm.continuations/src/org/graalvm/continuations/ContinuationExecutionException.java)
- [espresso/src/org.graalvm.continuations/src/org/graalvm/continuations/ContinuationImpl.java](espresso/src/org.graalvm.continuations/src/org/graalvm/continuations/ContinuationImpl.java)
- [espresso/src/org.graalvm.continuations/src/org/graalvm/continuations/ContinuationSerializable.java](espresso/src/org.graalvm.continuations/src/org/graalvm/continuations/ContinuationSerializable.java)
- [espresso/src/org.graalvm.continuations/src/org/graalvm/continuations/FormatVersionException.java](espresso/src/org.graalvm.continuations/src/org/graalvm/continuations/FormatVersionException.java)
- [espresso/src/org.graalvm.continuations/src/org/graalvm/continuations/FrameRecordSerializer.java](espresso/src/org.graalvm.continuations/src/org/graalvm/continuations/FrameRecordSerializer.java)
- [espresso/src/org.graalvm.continuations/src/org/graalvm/continuations/Generator.java](espresso/src/org.graalvm.continuations/src/org/graalvm/continuations/Generator.java)
- [espresso/src/org.graalvm.continuations/src/org/graalvm/continuations/SuspendCapability.java](espresso/src/org.graalvm.continuations/src/org/graalvm/continuations/SuspendCapability.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/ImageHeap.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/ImageHeap.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/ImageHeapArray.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/ImageHeapArray.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/ImageHeapConstant.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/ImageHeapConstant.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/ImageHeapInstance.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/ImageHeapInstance.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/ImageHeapObjectArray.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/ImageHeapObjectArray.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/ImageHeapPrimitiveArray.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/ImageHeapPrimitiveArray.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/TypeData.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/TypeData.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/GuestImageSingletonSupport.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/GuestImageSingletonSupport.java)
- [substratevm/src/com.oracle.svm.shared/src/com/oracle/svm/shared/singletons/ImageSingletonsSupportImpl.java](substratevm/src/com.oracle.svm.shared/src/com/oracle/svm/shared/singletons/ImageSingletonsSupportImpl.java)
- [substratevm/src/com.oracle.svm.shared/src/com/oracle/svm/shared/singletons/Invariants.java](substratevm/src/com.oracle.svm.shared/src/com/oracle/svm/shared/singletons/Invariants.java)
- [substratevm/src/com.oracle.svm.util/src/com/oracle/svm/util/GuestAccess.java](substratevm/src/com.oracle.svm.util/src/com/oracle/svm/util/GuestAccess.java)
- [substratevm/src/com.oracle.svm.util/src/com/oracle/svm/util/GuestElements.java](substratevm/src/com.oracle.svm.util/src/com/oracle/svm/util/GuestElements.java)
- [substratevm/src/com.oracle.svm.util/src/com/oracle/svm/util/HostModuleUtil.java](substratevm/src/com.oracle.svm.util/src/com/oracle/svm/util/HostModuleUtil.java)
- [substratevm/src/com.oracle.svm.util/src/com/oracle/svm/util/JVMCIReflectionUtil.java](substratevm/src/com.oracle.svm.util/src/com/oracle/svm/util/JVMCIReflectionUtil.java)

</details>



## Purpose and Scope

Espresso is an implementation of the Java Virtual Machine (JVM) that runs on the Truffle framework as part of GraalVM. It enables running Java applications on the Truffle runtime, allowing Java code to integrate with other GraalVM languages through the polyglot API. Espresso provides a complete Java runtime environment with support for JNI (Java Native Interface), class redefinition, multi-threading, JDWP debugging, and integration with Truffle's polyglot ecosystem.

This page describes the architecture and core components of Espresso, explaining how it implements a Java VM on top of Truffle. For information about other parts of GraalVM, such as the Graal compiler, see [Graal Compiler](#3), and for Native Image technology, see [Native Image Technology](#5).

## Architecture Overview

### High-Level Architecture

```mermaid
graph TD
    EspressoLanguage["EspressoLanguage<br>(TruffleLanguage implementation)"] --> EspressoContext["EspressoContext<br>(Runtime container)"]
    EspressoContext --> Meta["Meta<br>(Type introspection)"]
    EspressoContext --> VM["VM<br>(libjvm implementation)"]
    EspressoContext --> JniEnv["JniEnv<br>(JNI implementation)"]
    EspressoContext --> ClassRegistries["ClassRegistries<br>(Type management)"]
    
    VM --> NativeLibs["Native Libraries<br>(libjava, etc.)"]
    Meta --> KlassHierarchy["Klass Hierarchy<br>(Java type system)"]
    
    KlassHierarchy --> ObjectKlass["ObjectKlass<br>(Regular classes)"]
    KlassHierarchy --> ArrayKlass["ArrayKlass<br>(Array types)"]
    KlassHierarchy --> PrimitiveKlass["PrimitiveKlass<br>(Primitive types)"]
    
    ObjectKlass --> Methods["Method<br>(Method representation)"]
    ObjectKlass --> Fields["Field<br>(Field representation)"]
    
    EspressoContext --> Interop["Interoperability<br>(Foreign object integration)"]
    Interop --> ToEspresso["ToEspressoNode<br>(Foreign→Java conversion)"]
    Interop --> ForeignProxy["EspressoForeignProxyGenerator<br>(Java wrappers for foreign objects)"]
```

Sources:
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/EspressoLanguage.java:108-112]()
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoContext.java:135-143]()
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/VM.java:169-175]()
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/meta/Meta.java:90-95]()

### Initialization Sequence

The initialization of Espresso involves spawning a VM instance and loading the fundamental Java types before any user code can execute.

```mermaid
sequenceDiagram
    participant TruffleRuntime as "Truffle Runtime"
    participant EL as "EspressoLanguage"
    participant EC as "EspressoContext"
    participant VM as "VM"
    participant Meta as "Meta"
    participant KS as "Known Classes"
    
    TruffleRuntime->>EL: createContext()
    EL->>EC: new EspressoContext()
    EC->>EC: initialize()
    
    EC->>EC: spawnVM()
    Note over EC: Initialize VM components
    
    EC->>VM: initializeVM()
    EC->>VM: loadJavaLibrary()
    VM-->>EC: VM initialized
    
    EC->>Meta: new Meta()
    Meta-->>EC: Meta initialized
    
    EC->>KS: Load & initialize known classes
    Note over KS: java.lang.Object, String, Class, etc.
    
    EC->>EC: System.initializeSystemClass()
```

Sources:
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoContext.java:382-450]()
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/EspressoLanguage.java:188-210]()

## Core Components

### EspressoLanguage

`EspressoLanguage` is the entry point for Espresso as a `TruffleLanguage` implementation. It manages the lifecycle of `EspressoContext` and provides shared infrastructure like the `SymbolPool`.

Key responsibilities:
- Language registration and initialization via `@Registration` [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/EspressoLanguage.java:101-106]().
- Managing `StaticShape` for guest objects like arrays [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/EspressoLanguage.java:132-135]().
- Providing access to the `Utf8Symbols` and `TypeSymbols` pools [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/EspressoLanguage.java:122-126]().

Sources:
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/EspressoLanguage.java:101-140]()

### EspressoContext

`EspressoContext` is the central runtime container. It implements `RuntimeAccess` and provides access to all internal VM services.

Key responsibilities:
- Managing the `JniEnv` for native calls [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoContext.java:101-104]().
- Coordinating class redefinition through `ClassRedefinition` [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoContext.java:114-115]().
- Handling JDWP (Java Debug Wire Protocol) state via `JDWPContextImpl` [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/JDWPContextImpl.java:85-100]().

Sources:
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoContext.java:135-200]()
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/JDWPContextImpl.java:97-112]()

### VM (Virtual Machine Implementation)

The `VM` class provides the guest implementation of standard JVM internal functions (often referred to as `libjvm`).

Key functions:
- `JVM_GetClassName`: Returns the name of a class [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/VM.java:550-555]().
- `JVM_GetClassModifiers`: Returns the access flags for a class [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/VM.java:540-545]().
- `JVM_CurrentThread`: Returns the current guest thread object [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/VM.java:474-480]().

Sources:
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/VM.java:169-600]()

### Type System (Klass Hierarchy)

Espresso's type system mirrors the JVM's internal `Klass` structure. All types inherit from the `Klass` abstract base.

| Class Name | Purpose |
| :--- | :--- |
| `ObjectKlass` | Represents regular Java classes (non-primitive, non-array) [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ObjectKlass.java:103-105](). |
| `ArrayKlass` | Represents array types (e.g., `int[]`, `Object[]`) [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ArrayKlass.java:1-50](). |
| `PrimitiveKlass` | Represents the 8 primitive types plus `void` [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/PrimitiveKlass.java:1-50](). |

`ObjectKlass` manages a state machine for class initialization:
- `LOADED`, `LINKED`, `INITIALIZING`, `INITIALIZED` [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ObjectKlass.java:133-134]().

Sources:
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/Klass.java:116-120]()
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ObjectKlass.java:103-150]()

### Method and Field Representation

- **Method**: Represents a Java method. It contains the `CallTarget` for the bytecode interpreter or native entry point [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/Method.java:142-150]().
- **Field**: Represents a class or instance field. It handles field offsets and storage in `StaticObject` [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/Field.java:104-121]().

Sources:
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/Method.java:142-160]()
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/Field.java:104-130]()

## Bytecode Interpretation

The core of Espresso's execution engine is the `BytecodeNode`. It is a large Truffle node that interprets Java bytecodes.

Key features:
- Implements all standard bytecodes (e.g., `ALOAD`, `INVOKEVIRTUAL`, `GETFIELD`) [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/BytecodeNode.java:35-100]().
- Uses `BranchProfileHelper` for path profiling to assist Graal compilation [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/BytecodeNode.java:25-34]().
- Supports deoptimization and safepoints.

Sources:
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/BytecodeNode.java:23-150]()

## Interoperability and Polyglot Support

Espresso provides deep integration with the Truffle Polyglot API, allowing Java to act as both a host and a guest.

### Foreign Object Conversion

The `ToEspressoNode` and `ToReference` nodes handle the conversion of foreign objects (from JavaScript, Python, etc.) into Java representations.

- **ToEspressoNode**: Handles primitive and reference conversions [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/ToEspressoNode.java:59-62]().
- **EspressoForeignProxyGenerator**: Generates dynamic Java proxies that implement interfaces by delegating to a foreign `TruffleObject` [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/EspressoForeignProxyGenerator.java:100-110]().

Sources:
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/ToEspressoNode.java:59-93]()
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/nodes/interop/ToReference.java:67-80]()

## Debugging and JDWP

Espresso implements the Java Debug Wire Protocol (JDWP) on top of Truffle's instrumentation framework.

Key components:
- `JDWPContextImpl`: Manages the debugger controller and event listeners [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/JDWPContextImpl.java:85-95]().
- `DebuggerController`: Orchestrates the communication between the JDWP agent and the Truffle debugger [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/JDWPContextImpl.java:106-112]().
- `Ids`: Maps guest objects to unique JDWP IDs [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/JDWPContextImpl.java:99-100]().

Sources:
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/JDWPContextImpl.java:85-135]()

## Class Redefinition

Espresso supports HotSwap (Class Redefinition) which allows changing class definitions at runtime.

- `ClassRedefinition`: Coordinates the update of `Klass` versions and invalidates `Assumption` objects to trigger re-compilation [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/ClassRedefinition.java:89-100]().
- `KlassVersion`: Each `ObjectKlass` maintains a version. When a class is redefined, a new `KlassVersion` is created [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ObjectKlass.java:138-140]().

Sources:
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/ClassRedefinition.java:89-144]()
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ObjectKlass.java:138-155]()

## Configuration Options

Espresso behavior is controlled via `EspressoOptions`.

| Option | Description |
| :--- | :--- |
| `Classpath` | List of paths to search for class files [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/EspressoOptions.java:105-109](). |
| `JavaHome` | Path to the Java installation used for boot classes [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/EspressoOptions.java:152-156](). |
| `Properties` | User-defined system properties [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/EspressoOptions.java:99-103](). |

Sources:
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/EspressoOptions.java:99-160]()

---

# Page: GraalWasm: WebAssembly Runtime

# GraalWasm: WebAssembly Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wasm/CHANGELOG.md](wasm/CHANGELOG.md)
- [wasm/docs/user/README.md](wasm/docs/user/README.md)
- [wasm/includes/bench/harness.h](wasm/includes/bench/harness.h)
- [wasm/mx.wasm/mx_wasm.py](wasm/mx.wasm/mx_wasm.py)
- [wasm/mx.wasm/mx_wasm_benchmark.py](wasm/mx.wasm/mx_wasm_benchmark.py)
- [wasm/src/org.graalvm.wasm.benchcases.bench/src/org/graalvm/wasm/benchcases/bench/CMicroBenchmarkSuite.java](wasm/src/org.graalvm.wasm.benchcases.bench/src/org/graalvm/wasm/benchcases/bench/CMicroBenchmarkSuite.java)
- [wasm/src/org.graalvm.wasm.benchcases.bench/src/org/graalvm/wasm/benchcases/bench/WatBenchmarkSuite.java](wasm/src/org.graalvm.wasm.benchcases.bench/src/org/graalvm/wasm/benchcases/bench/WatBenchmarkSuite.java)
- [wasm/src/org.graalvm.wasm.benchmark/src/org/graalvm/wasm/benchmark/MemoryFootprintBenchmarkRunner.java](wasm/src/org.graalvm.wasm.benchmark/src/org/graalvm/wasm/benchmark/MemoryFootprintBenchmarkRunner.java)
- [wasm/src/org.graalvm.wasm.benchmark/src/org/graalvm/wasm/benchmark/WasmBenchmarkSuiteBase.java](wasm/src/org.graalvm.wasm.benchmark/src/org/graalvm/wasm/benchmark/WasmBenchmarkSuiteBase.java)
- [wasm/src/org.graalvm.wasm.benchmark/src/org/graalvm/wasm/benchmark/WasmCompilationBenchmarkSuiteBase.java](wasm/src/org.graalvm.wasm.benchmark/src/org/graalvm/wasm/benchmark/WasmCompilationBenchmarkSuiteBase.java)
- [wasm/src/org.graalvm.wasm.launcher/src/org/graalvm/wasm/launcher/WasmLauncher.java](wasm/src/org.graalvm.wasm.launcher/src/org/graalvm/wasm/launcher/WasmLauncher.java)
- [wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/AbstractBinarySuite.java](wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/AbstractBinarySuite.java)
- [wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/WasmFileSuite.java](wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/WasmFileSuite.java)
- [wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/WasmJsApiSuite.java](wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/WasmJsApiSuite.java)
- [wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/WasmPolyglotTestSuite.java](wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/WasmPolyglotTestSuite.java)
- [wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/WasmTestSuite.java](wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/WasmTestSuite.java)
- [wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/WasmTestUtils.java](wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/WasmTestUtils.java)
- [wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/suites/bytecode/BytecodeSuite.java](wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/suites/bytecode/BytecodeSuite.java)
- [wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/suites/bytecode/MultiInstantiationSuite.java](wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/suites/bytecode/MultiInstantiationSuite.java)
- [wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/suites/memory/MultiMemorySuite.java](wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/suites/memory/MultiMemorySuite.java)
- [wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/suites/validation/ReferenceTypesValidationSuite.java](wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/suites/validation/ReferenceTypesValidationSuite.java)
- [wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/suites/validation/ValidationSuite.java](wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/suites/validation/ValidationSuite.java)
- [wasm/src/org.graalvm.wasm.test/src/test/wasi/fd_read-stdin-eof.opts](wasm/src/org.graalvm.wasm.test/src/test/wasi/fd_read-stdin-eof.opts)
- [wasm/src/org.graalvm.wasm.test/src/test/wasi/fd_read-stdin-eof.result](wasm/src/org.graalvm.wasm.test/src/test/wasi/fd_read-stdin-eof.result)
- [wasm/src/org.graalvm.wasm.test/src/test/wasi/fd_read-stdin-eof.wat](wasm/src/org.graalvm.wasm.test/src/test/wasi/fd_read-stdin-eof.wat)
- [wasm/src/org.graalvm.wasm.test/src/test/wasi/fd_read-stdin-multi.opts](wasm/src/org.graalvm.wasm.test/src/test/wasi/fd_read-stdin-multi.opts)
- [wasm/src/org.graalvm.wasm.test/src/test/wasi/fd_read-stdin-multi.result](wasm/src/org.graalvm.wasm.test/src/test/wasi/fd_read-stdin-multi.result)
- [wasm/src/org.graalvm.wasm.test/src/test/wasi/fd_read-stdin-multi.wat](wasm/src/org.graalvm.wasm.test/src/test/wasi/fd_read-stdin-multi.wat)
- [wasm/src/org.graalvm.wasm.utils/src/org/graalvm/wasm/utils/SystemProperties.java](wasm/src/org.graalvm.wasm.utils/src/org/graalvm/wasm/utils/SystemProperties.java)
- [wasm/src/org.graalvm.wasm.utils/src/org/graalvm/wasm/utils/WasmBinaryTools.java](wasm/src/org.graalvm.wasm.utils/src/org/graalvm/wasm/utils/WasmBinaryTools.java)
- [wasm/src/org.graalvm.wasm.utils/src/org/graalvm/wasm/utils/WasmResource.java](wasm/src/org.graalvm.wasm.utils/src/org/graalvm/wasm/utils/WasmResource.java)
- [wasm/src/org.graalvm.wasm.utils/src/org/graalvm/wasm/utils/cases/WasmBinaryCase.java](wasm/src/org.graalvm.wasm.utils/src/org/graalvm/wasm/utils/cases/WasmBinaryCase.java)
- [wasm/src/org.graalvm.wasm.utils/src/org/graalvm/wasm/utils/cases/WasmCase.java](wasm/src/org.graalvm.wasm.utils/src/org/graalvm/wasm/utils/cases/WasmCase.java)
- [wasm/src/org.graalvm.wasm.utils/src/org/graalvm/wasm/utils/cases/WasmCaseData.java](wasm/src/org.graalvm.wasm.utils/src/org/graalvm/wasm/utils/cases/WasmCaseData.java)
- [wasm/src/org.graalvm.wasm.utils/src/org/graalvm/wasm/utils/cases/WasmMultiCase.java](wasm/src/org.graalvm.wasm.utils/src/org/graalvm/wasm/utils/cases/WasmMultiCase.java)
- [wasm/src/org.graalvm.wasm.utils/src/org/graalvm/wasm/utils/cases/WasmStringCase.java](wasm/src/org.graalvm.wasm.utils/src/org/graalvm/wasm/utils/cases/WasmStringCase.java)
- [wasm/src/org.graalvm.wasm/src/META-INF/native-image/org.graalvm.wasm/wasm-language/native-image.properties](wasm/src/org.graalvm.wasm/src/META-INF/native-image/org.graalvm.wasm/wasm-language/native-image.properties)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/Assert.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/Assert.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/BinaryParser.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/BinaryParser.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/BinaryStreamParser.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/BinaryStreamParser.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/GlobalRegistry.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/GlobalRegistry.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/Linker.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/Linker.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/ModuleLimits.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/ModuleLimits.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/RuntimeState.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/RuntimeState.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/SymbolTable.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/SymbolTable.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmCodeEntry.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmCodeEntry.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmContext.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmContext.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmContextOptions.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmContextOptions.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmFunction.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmFunction.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmFunctionInstance.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmFunctionInstance.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmInstance.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmInstance.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmInstanceExports.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmInstanceExports.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmInstantiator.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmInstantiator.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmLanguage.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmLanguage.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmModule.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmModule.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmOptions.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmOptions.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmScope.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmScope.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmStore.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmStore.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmTable.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmTable.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmType.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmType.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/api/ByteArrayBuffer.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/api/ByteArrayBuffer.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/api/Dictionary.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/api/Dictionary.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/api/Executable.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/api/Executable.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/api/JsConstants.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/api/JsConstants.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/api/Sequence.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/api/Sequence.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/api/WebAssembly.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/api/WebAssembly.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/constants/Bytecode.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/constants/Bytecode.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/constants/BytecodeBitEncoding.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/constants/BytecodeBitEncoding.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/constants/Instructions.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/constants/Instructions.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/exception/Failure.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/exception/Failure.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/exception/WasmException.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/exception/WasmException.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/exception/WasmJsApiException.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/exception/WasmJsApiException.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/globals/WasmGlobal.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/globals/WasmGlobal.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/ByteArrayWasmMemory.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/ByteArrayWasmMemory.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/NativeWasmMemory.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/NativeWasmMemory.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/UnsafeWasmMemory.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/UnsafeWasmMemory.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/WasmMemory.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/WasmMemory.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/WasmMemoryFactory.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/WasmMemoryFactory.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/nodes/WasmFunctionNode.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/nodes/WasmFunctionNode.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/nodes/WasmRootNode.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/nodes/WasmRootNode.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/bytecode/BytecodeParser.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/bytecode/BytecodeParser.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/bytecode/RuntimeBytecodeGen.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/bytecode/RuntimeBytecodeGen.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/validation/BlockFrame.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/validation/BlockFrame.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/validation/ControlFrame.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/validation/ControlFrame.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/validation/IfFrame.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/validation/IfFrame.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/validation/LoopFrame.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/validation/LoopFrame.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/validation/ParserState.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/validation/ParserState.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/BuiltinModule.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/BuiltinModule.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/emscripten/EmscriptenModule.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/emscripten/EmscriptenModule.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/spectest/SpectestModule.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/spectest/SpectestModule.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/testutil/TestutilModule.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/testutil/TestutilModule.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/WasiClockResGetNode.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/WasiClockResGetNode.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/WasiClockTimeGetNode.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/WasiClockTimeGetNode.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/WasiFdDatasyncNode.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/WasiFdDatasyncNode.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/WasiFdFilestatSetSizeNode.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/WasiFdFilestatSetSizeNode.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/WasiFdFilestatSetTimesNode.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/WasiFdFilestatSetTimesNode.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/WasiFdReaddirNode.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/WasiFdReaddirNode.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/WasiFdSyncNode.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/WasiFdSyncNode.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/WasiModule.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/WasiModule.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/WasiUnsupportedFunctionNode.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/WasiUnsupportedFunctionNode.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/fd/DirectoryFd.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/fd/DirectoryFd.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/fd/Fd.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/fd/Fd.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/fd/FdUtils.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/fd/FdUtils.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/fd/FileFd.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/fd/FileFd.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/fd/InputStreamFd.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/fd/InputStreamFd.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/fd/OutputStreamFd.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/fd/OutputStreamFd.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/fd/SeekableByteChannelFd.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/fd/SeekableByteChannelFd.java)

</details>



GraalWasm is an open-source implementation of the WebAssembly (Wasm) specification, built as a Truffle-based language on GraalVM. It supports executing WebAssembly binaries in a polyglot environment, providing high-performance execution through GraalVM's JIT compilation and seamless interoperability with other Graal languages.

## Architecture Overview

GraalWasm follows the standard Truffle architecture, translating WebAssembly binary modules into an internal bytecode representation that is executed by a specialized interpreter loop.

### Core Pipeline
1.  **Binary Parsing**: The `BinaryParser` reads the `.wasm` format, validating the structure and populating the `SymbolTable` [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/BinaryParser.java:139-146]().
2.  **Validation**: During parsing, GraalWasm ensures that the module adheres to the WebAssembly safety and typing rules using `ParserState` [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/validation/ParserState.java:54]().
3.  **Linking**: The `Linker` resolves imports and exports between modules and host functions [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/Linker.java:122-137]().
4.  **Instantiation**: `WasmInstantiator` creates a `WasmInstance`, which contains the runtime state (memory, globals, tables) [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmInstantiator.java:88-93]().
5.  **Execution**: The `WasmFunctionNode` contains the main interpreter loop, which fetches and dispatches GraalWasm-specific bytecodes [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/nodes/WasmFunctionNode.java:134-140]().

### GraalWasm Execution Flow
The following diagram illustrates the transition from a binary file to an executable Truffle `CallTarget`.

```mermaid
graph TD
    subgraph "Binary Space"
        WASM_FILE["Wasm Binary (.wasm)"]
    end

    subgraph "Parsing & Validation"
        BP["BinaryParser.java"]
        ST["SymbolTable.java"]
        PS["ParserState.java"]
    end

    subgraph "Linking & Instantiation"
        L["Linker.java"]
        WI["WasmInstantiator.java"]
        INST["WasmInstance.java"]
    end

    subgraph "Execution Space"
        WFN["WasmFunctionNode.java (Interpreter Loop)"]
        WFRN["WasmFunctionRootNode.java"]
        CT["RootCallTarget"]
    end

    WASM_FILE --> BP
    BP --> ST
    BP --> PS
    ST --> L
    L --> WI
    WI --> INST
    INST --> WFRN
    WFRN --> WFN
    WFRN --> CT
```
**Sources**: [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/BinaryParser.java:139-146](), [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/Linker.java:122-137](), [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmInstantiator.java:88-93](), [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/nodes/WasmFunctionNode.java:134-140]().

## Binary Parsing and Validation

GraalWasm uses a recursive-descent parser implemented in `BinaryParser` [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/BinaryParser.java:139](). It extends `BinaryStreamParser` for low-level LEB128 and primitive decoding [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/BinaryStreamParser.java:59]().

| Component | Responsibility |
| :--- | :--- |
| `BinaryParser` | High-level module structure (Sections: Type, Import, Function, Memory, etc.) [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/BinaryParser.java:431-500](). |
| `BytecodeParser` | Translates Wasm instructions into GraalWasm internal bytecode [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/bytecode/BytecodeParser.java:50](). |
| `SymbolTable` | Manages type indices, function signatures, and global definitions [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/SymbolTable.java:92](). |
| `ParserState` | Tracks the operand stack and control flow depth during validation [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/validation/ParserState.java:54](). |

**Sources**: [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/BinaryParser.java:139](), [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/BinaryStreamParser.java:59](), [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/SymbolTable.java:92]().

## Linking and Instantiation

Linking in GraalWasm is a multi-phase process managed by the `Linker` [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/Linker.java:122](). It uses a `ResolutionDag` to handle dependencies between modules [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/Linker.java:130]().

*   **Resolution**: Matches imports (functions, globals, tables, memories) with exports from other instances [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/Linker.java:102-113]().
*   **Initialization**: Executes the start function and initializes data/element segments [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/Linker.java:73-86]().
*   **Type Equivalence**: Since WebAssembly uses structural typing for some features, `WasmLanguage` maintains a global mapping of `DefinedType` to equivalence class IDs [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmLanguage.java:111-125]().

**Sources**: [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/Linker.java:122-130](), [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmLanguage.java:111-125]().

## Bytecode Interpreter

GraalWasm does not use a standard Truffle AST (Node-based) interpreter for the function body. Instead, it uses a high-performance **Bytecode Interpreter** loop within `WasmFunctionNode` [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/nodes/WasmFunctionNode.java:134]().

### Interpreter Implementation
The interpreter loop uses `@BytecodeInterpreterSwitch` to enable efficient JIT compilation [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/nodes/WasmFunctionNode.java:117]().

*   **Opcode Fetching**: Uses `BinaryStreamParser.rawPeekU8` and similar methods to read bytecodes and immediates [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/nodes/WasmFunctionNode.java:43-48]().
*   **Stack Management**: The operand stack is mapped to a `VirtualFrame`. Primitive values (I32, I64, F32, F64) and references are pushed/popped via `WasmFrame` helpers [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/nodes/WasmFrame.java:49-64]().
*   **Control Flow**: Branches and loops are implemented as jumps within the bytecode array.

### Memory Backends
GraalWasm supports multiple memory implementations through `WasmMemoryLibrary` [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/WasmMemoryLibrary.java:70]():

1.  **`UnsafeWasmMemory`**: Uses `sun.misc.Unsafe` for direct off-heap access, providing the highest performance [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/UnsafeWasmMemory.java:71]().
2.  **`ByteArrayWasmMemory`**: Uses a standard Java `byte[]`, useful for restricted environments [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/ByteArrayWasmMemory.java]().
3.  **`NativeWasmMemory`**: Specifically for interop with native code [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/NativeWasmMemory.java]().

**Sources**: [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/nodes/WasmFunctionNode.java:117-134](), [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/UnsafeWasmMemory.java:71-73]().

## WASI and Builtin Support

GraalWasm provides built-in modules to support common environments:
*   **WASI (WebAssembly System Interface)**: Implemented in `WasiModule`, providing access to file systems, clocks, and random numbers [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/wasi/WasiModule.java]().
*   **Emscripten**: Support for Emscripten-specific syscalls and runtime requirements [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/emscripten/EmscriptenModule.java]().
*   **JS API**: A JavaScript-compatible WebAssembly API is provided via the `WebAssembly` class, allowing JS host code to call `module_decode`, `module_instantiate`, and manage `WasmTable`/`WasmMemory` [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/api/WebAssembly.java:98-148]().

### Runtime Data Entities
The following diagram maps the logical WebAssembly entities to their implementation classes in the GraalWasm codebase.

```mermaid
classDiagram
    class WasmModule {
        +SymbolTable symbolTable
        +byte[] bytecode
        +List~LinkAction~ linkActions
    }
    class WasmInstance {
        +WasmStore store
        +WasmMemory[] memories
        +WasmTable[] tables
        +WasmGlobal[] globals
    }
    class WasmMemory {
        <<abstract>>
        +grow(long extraPages)
        +reset()
    }
    class UnsafeWasmMemory {
        +long startAddress
        +long size
    }
    class WasmTable {
        +Object[] elements
        +int maxSize
    }
    class WasmFunction {
        +int typeIndex
        +RootCallTarget target
    }

    WasmModule "1" -- "*" WasmFunction : defines
    WasmInstance "1" -- "1" WasmModule : instantiates
    WasmInstance "1" -- "*" WasmMemory : owns
    WasmInstance "1" -- "*" WasmTable : owns
    WasmMemory <|-- UnsafeWasmMemory
```
**Sources**: [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmModule.java](), [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmInstance.java](), [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/WasmMemory.java](), [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmTable.java](), [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmFunction.java]().

## WebAssembly JS-Compatible API

GraalWasm implements the standard WebAssembly JavaScript API, which is essential for polyglot integration with GraalJS.

*   **`WebAssembly.module_decode`**: Parses a byte array into a `WasmModule` [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/api/WebAssembly.java:106]().
*   **`WebAssembly.module_instantiate`**: Links and initializes a module with a provided import object [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/api/WebAssembly.java:151-155]().
*   **Memory/Table Objects**: `WasmMemory` and `WasmTable` are exported as interop-capable objects that can be manipulated by JavaScript or other languages [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/api/WebAssembly.java:110-126]().

**Sources**: [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/api/WebAssembly.java:98-155](), [wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/WasmJsApiSuite.java:122-146]().

---

# Page: TRegex: Regular Expression Engine

# TRegex: Regular Expression Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [regex/CHANGELOG.md](regex/CHANGELOG.md)
- [regex/src/com.oracle.truffle.regex.test/src/com/oracle/truffle/regex/tregex/test/JsTests.java](regex/src/com.oracle.truffle.regex.test/src/com/oracle/truffle/regex/tregex/test/JsTests.java)
- [regex/src/com.oracle.truffle.regex.test/src/com/oracle/truffle/regex/tregex/test/OracleDBTests.java](regex/src/com.oracle.truffle.regex.test/src/com/oracle/truffle/regex/tregex/test/OracleDBTests.java)
- [regex/src/com.oracle.truffle.regex.test/src/com/oracle/truffle/regex/tregex/test/PythonTests.java](regex/src/com.oracle.truffle.regex.test/src/com/oracle/truffle/regex/tregex/test/PythonTests.java)
- [regex/src/com.oracle.truffle.regex.test/src/com/oracle/truffle/regex/tregex/test/RegexTestBase.java](regex/src/com.oracle.truffle.regex.test/src/com/oracle/truffle/regex/tregex/test/RegexTestBase.java)
- [regex/src/com.oracle.truffle.regex.test/src/com/oracle/truffle/regex/tregex/test/RubyTests.java](regex/src/com.oracle.truffle.regex.test/src/com/oracle/truffle/regex/tregex/test/RubyTests.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/AbstractConstantKeysObject.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/AbstractConstantKeysObject.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/AbstractRegexObject.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/AbstractRegexObject.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/RegexFlags.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/RegexFlags.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/RegexLanguage.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/RegexLanguage.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/RegexObject.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/RegexObject.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/RegexOptions.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/RegexOptions.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/literal/LiteralRegexExecNode.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/literal/LiteralRegexExecNode.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/result/RegexResult.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/result/RegexResult.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/TRegexCompilationRequest.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/TRegexCompilationRequest.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/TRegexCompiler.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/TRegexCompiler.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/TRegexOptions.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/TRegexOptions.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/dfa/DFAGenerator.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/dfa/DFAGenerator.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/TRegexExecNode.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/TRegexExecNode.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/TRegexExecutorBaseNode.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/TRegexExecutorBaseNode.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/TRegexExecutorEntryNode.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/TRegexExecutorEntryNode.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/TRegexExecutorNode.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/TRegexExecutorNode.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/dfa/CGTrackingDFAStateNode.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/dfa/CGTrackingDFAStateNode.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/dfa/DFACaptureGroupPartialTransition.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/dfa/DFACaptureGroupPartialTransition.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/dfa/DFACaptureGroupTrackingData.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/dfa/DFACaptureGroupTrackingData.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/dfa/DFAFindInnerLiteralStateNode.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/dfa/DFAFindInnerLiteralStateNode.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/dfa/DFASimpleCGTransition.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/dfa/DFASimpleCGTransition.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/dfa/DFAStateNode.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/dfa/DFAStateNode.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/dfa/TRegexDFAExecutorNode.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/dfa/TRegexDFAExecutorNode.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/dfa/TraceFinderDFAStateNode.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/dfa/TraceFinderDFAStateNode.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/nfa/TRegexBacktrackingNFAExecutorLocals.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/nfa/TRegexBacktrackingNFAExecutorLocals.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/nfa/TRegexBacktrackingNFAExecutorNode.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/nfa/TRegexBacktrackingNFAExecutorNode.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/nfa/TRegexLiteralLookAroundExecutorNode.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/nfa/TRegexLiteralLookAroundExecutorNode.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/nfa/TRegexNFAExecutorLocals.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/nfa/TRegexNFAExecutorLocals.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/nfa/TRegexNFAExecutorNode.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/nfa/TRegexNFAExecutorNode.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/RegexASTBuilder.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/RegexASTBuilder.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/RegexASTPostProcessor.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/RegexASTPostProcessor.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/RegexLexer.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/RegexLexer.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/RegexParser.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/RegexParser.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/RegexProperties.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/RegexProperties.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/Token.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/Token.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/BackReference.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/BackReference.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/CalcASTPropsVisitor.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/CalcASTPropsVisitor.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/CharacterClass.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/CharacterClass.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/Group.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/Group.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/GroupBoundaries.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/GroupBoundaries.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/QuantifiableTerm.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/QuantifiableTerm.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/RegexAST.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/RegexAST.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/RegexASTNode.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/RegexASTNode.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/Sequence.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/Sequence.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/visitors/NFATraversalRegexASTVisitor.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/visitors/NFATraversalRegexASTVisitor.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/visitors/PreCalcResultVisitor.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/visitors/PreCalcResultVisitor.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/util/TruffleNull.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/util/TruffleNull.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/util/TruffleReadOnlyKeysArray.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/util/TruffleReadOnlyKeysArray.java)
- [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/util/TruffleReadOnlyMap.java](regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/util/TruffleReadOnlyMap.java)

</details>



TRegex is the Truffle-based regular expression engine used by GraalVM. It is designed to provide high-performance regex matching across multiple language flavors by compiling regular expressions into efficient Truffle ASTs or finite automata (DFA/NFA).

## Compilation Pipeline

The compilation of a regular expression in TRegex follows a multi-stage pipeline, managed primarily by `TRegexCompilationRequest` [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/TRegexCompilationRequest.java:98-151](). The process transitions from a raw string to a specialized execution node.

### 1. Parsing and AST Construction
The `RegexParser` interface [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/RegexParser.java:49-74]() defines the entry point for turning a pattern string into a `RegexAST` [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/RegexAST.java:79-116]().
*   **Lexing**: `RegexLexer` [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/RegexLexer.java:67-98]() handles flavor-specific escape sequences and character classes.
*   **AST Nodes**: The AST consists of `Group`, `Sequence`, `CharacterClass`, and `Term` nodes [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/RegexASTNode.java:1-40]().
*   **Post-Processing**: `RegexASTPostProcessor` [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/visitors/NFATraversalRegexASTVisitor.java:1-40]() and various visitors calculate properties like whether a sub-expression is fixed-width or contains backreferences.

### 2. NFA Generation
The engine converts the AST into a Non-deterministic Finite Automaton (NFA).
*   **AST Traversal**: `NFATraversalRegexASTVisitor` [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/visitors/NFATraversalRegexASTVisitor.java:112-155]() finds immediate successors for any given term to build transitions.
*   **NFA Types**: TRegex uses `PureNFA` [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nfa/PureNFAState.java:1-40]() for backtracking and `NFA` for DFA generation.

### 3. DFA Generation
For expressions that can be executed in linear time, `DFAGenerator` [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/dfa/DFAGenerator.java:129-150]() performs powerset construction to convert the NFA into a Deterministic Finite Automaton (DFA).

### Pipeline Flow Diagram
The following diagram illustrates the transformation from natural language regex patterns to executable code entities.

**Regex Compilation and Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        Pattern["Regex String (e.g., '/a+b/i')"]
        Flavor["Flavor (JS, Python, Ruby)"]
    end

    subgraph "Parser Space"
        Lexer["RegexLexer (Flavor-specific)"]
        Parser["RegexParser.parse()"]
        AST["RegexAST"]
    end

    subgraph "Automaton Space"
        NFA_Gen["NFAGenerator / PureNFAGenerator"]
        DFA_Gen["DFAGenerator"]
        NFA["PureNFA (for Backtracking)"]
        DFA["DFA (for Linear Match)"]
    end

    subgraph "Code Entity Space (Execution)"
        TExecNode["TRegexExecNode"]
        DFAExec["TRegexDFAExecutorNode"]
        BTExec["TRegexBacktrackingNFAExecutorNode"]
    end

    Pattern --> Lexer
    Flavor --> Lexer
    Lexer --> Parser
    Parser --> AST
    AST --> NFA_Gen
    NFA_Gen --> NFA
    NFA --> DFA_Gen
    DFA_Gen --> DFA
    
    DFA --> DFAExec
    NFA --> BTExec
    DFAExec --> TExecNode
    BTExec --> TExecNode
```
Sources: [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/TRegexCompilationRequest.java:102-139](), [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/RegexParser.java:49-74](), [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/dfa/DFAGenerator.java:129-150](), [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/nfa/TRegexBacktrackingNFAExecutorNode.java:87-111]().

---

## Execution Engines

TRegex selects an execution strategy based on the complexity of the regex and the required features (e.g., capture groups, backreferences).

### DFA Executor
The `TRegexDFAExecutorNode` [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/dfa/TRegexDFAExecutorNode.java:1-40]() provides linear-time matching. It uses specialized state nodes:
*   **`DFAStateNode`**: Basic matching logic.
*   **`CGTrackingDFAStateNode`**: Used when capture groups are required, utilizing "partial transitions" to record group boundaries [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/dfa/CGTrackingDFAStateNode.java:1-40]().
*   **`DFAFindInnerLiteralStateNode`**: Optimizes searches by looking for fixed strings within the regex [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/dfa/DFAFindInnerLiteralStateNode.java:1-40]().

### Backtracking NFA Executor
For features like backreferences or complex lookarounds that cannot be efficiently represented in a DFA, TRegex uses `TRegexBacktrackingNFAExecutorNode` [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/nfa/TRegexBacktrackingNFAExecutorNode.java:87-111]().
*   **State Management**: It maintains a stack of states to explore different paths.
*   **Capture Groups**: It tracks group boundaries in `TRegexBacktrackingNFAExecutorLocals` [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/nfa/TRegexBacktrackingNFAExecutorLocals.java:1-40]().
*   **Quantifiers**: Supports bounded quantifiers and zero-width quantifiers [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/nfa/TRegexBacktrackingNFAExecutorNode.java:132-135]().

### Executor Selection Logic
**System Entity Association**
```mermaid
graph TD
    subgraph "Condition"
        HasBackRef{"Has Backreferences?"}
        IsLiteral{"Is Simple Literal?"}
        ComplexLA{"Complex Lookarounds?"}
    end

    subgraph "TRegex Code Entities"
        LiteralNode["LiteralRegexExecNode"]
        DFANode["TRegexDFAExecutorNode"]
        BTNode["TRegexBacktrackingNFAExecutorNode"]
    end

    IsLiteral -- Yes --> LiteralNode
    IsLiteral -- No --> HasBackRef
    HasBackRef -- Yes --> BTNode
    HasBackRef -- No --> ComplexLA
    ComplexLA -- Yes --> BTNode
    ComplexLA -- No --> DFANode
```
Sources: [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/TRegexCompilationRequest.java:153-170](), [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/literal/LiteralRegexExecNode.java:1-40](), [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/nfa/TRegexBacktrackingNFAExecutorNode.java:87-105]().

---

## Supported Flavors

TRegex supports multiple regex dialects by providing specific `RegexFlavor` implementations. Each flavor influences lexing, parsing, and sometimes the execution strategy (e.g., how "last matched group" is tracked).

| Flavor | Key Features / Specifics | Test Reference |
| :--- | :--- | :--- |
| **ECMAScript (JS)** | Supports `v` flag, duplicate named groups, and standard JS semantics. | `JsTests` [regex/src/com.oracle.truffle.regex.test/src/com/oracle/truffle/regex/tregex/test/JsTests.java:55-70]() |
| **Python** | Supports atomic groups, possessive quantifiers, and locale-sensitive matching. | `PythonTests` [regex/src/com.oracle.truffle.regex.test/src/com/oracle/truffle/regex/tregex/test/PythonTests.java:55-70]() |
| **Ruby** | Supports `\G` anchors, non-recursive subexpression calls, and case-insensitive ligatures. | `RubyTests` [regex/src/com.oracle.truffle.regex.test/src/com/oracle/truffle/regex/tregex/test/RubyTests.java:51-65]() |
| **OracleDB** | Specialized for database-style regex matching. | `OracleDBTests` [regex/src/com.oracle.truffle.regex.test/src/com/oracle/truffle/regex/tregex/test/OracleDBTests.java:50-63]() |

Sources: [regex/CHANGELOG.md:5-50](), [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/RegexFlavor.java:1-40]().

## Key Classes and Roles

| Class | Role |
| :--- | :--- |
| `RegexLanguage` | The Truffle `TruffleLanguage` implementation for regex [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/RegexLanguage.java:1-40](). |
| `RegexAST` | The internal representation of the parsed regex pattern [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/parser/ast/RegexAST.java:79-116](). |
| `PureNFA` | A "clean" NFA representation used for the backtracking engine [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nfa/PureNFA.java:1-40](). |
| `TRegexExecNode` | The root Truffle node that executes a compiled regex [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/TRegexExecNode.java:1-40](). |
| `CompilationBuffer` | Provides reusable buffers (int, long, object arrays) to reduce allocations during compilation [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/buffer/CompilationBuffer.java:1-40](). |

Sources: [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/TRegexCompilationRequest.java:102-130](), [regex/src/com.oracle.truffle.regex/src/com/oracle/truffle/regex/tregex/nodes/nfa/TRegexBacktrackingNFAExecutorNode.java:125-135]().

---

# Page: Native Image Technology

# Native Image Technology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference-manual/java/Operations.md](docs/reference-manual/java/Operations.md)
- [docs/reference-manual/java/Options.md](docs/reference-manual/java/Options.md)
- [docs/reference-manual/java/README.md](docs/reference-manual/java/README.md)
- [docs/reference-manual/java/compiler.md](docs/reference-manual/java/compiler.md)
- [docs/reference-manual/native-image/BuildOutput.md](docs/reference-manual/native-image/BuildOutput.md)
- [docs/reference-manual/native-image/InteropWithNativeCode.md](docs/reference-manual/native-image/InteropWithNativeCode.md)
- [docs/reference-manual/native-image/JCASecurityServices.md](docs/reference-manual/native-image/JCASecurityServices.md)
- [docs/reference-manual/native-image/JFR.md](docs/reference-manual/native-image/JFR.md)
- [docs/reference-manual/native-image/README.md](docs/reference-manual/native-image/README.md)
- [docs/reference-manual/native-image/WorkshopsAndLabs.md](docs/reference-manual/native-image/WorkshopsAndLabs.md)
- [docs/reference-manual/native-image/assets/build-output-schema-v0.9.1.json](docs/reference-manual/native-image/assets/build-output-schema-v0.9.1.json)
- [docs/reference-manual/native-image/guides/access-environment-variables.md](docs/reference-manual/native-image/guides/access-environment-variables.md)
- [docs/reference-manual/native-image/guides/add-logging-to-native-executable.md](docs/reference-manual/native-image/guides/add-logging-to-native-executable.md)
- [docs/reference-manual/native-image/guides/build-and-run-native-executable-with-jfr.md](docs/reference-manual/native-image/guides/build-and-run-native-executable-with-jfr.md)
- [docs/reference-manual/native-image/guides/build-and-run-native-executable-with-remote-jmx.md](docs/reference-manual/native-image/guides/build-and-run-native-executable-with-remote-jmx.md)
- [docs/reference-manual/native-image/guides/build-java-module-app-aot.md](docs/reference-manual/native-image/guides/build-java-module-app-aot.md)
- [docs/reference-manual/native-image/guides/build-native-executable-from-jar.md](docs/reference-manual/native-image/guides/build-native-executable-from-jar.md)
- [docs/reference-manual/native-image/guides/build-native-shared-library.md](docs/reference-manual/native-image/guides/build-native-shared-library.md)
- [docs/reference-manual/native-image/guides/build-polyglot-native-executable.md](docs/reference-manual/native-image/guides/build-polyglot-native-executable.md)
- [docs/reference-manual/native-image/guides/build-static-and-mostly-static-executable.md](docs/reference-manual/native-image/guides/build-static-and-mostly-static-executable.md)
- [docs/reference-manual/native-image/guides/build-with-reflection.md](docs/reference-manual/native-image/guides/build-with-reflection.md)
- [docs/reference-manual/native-image/guides/configure-dynamic-proxies.md](docs/reference-manual/native-image/guides/configure-dynamic-proxies.md)
- [docs/reference-manual/native-image/guides/containerise-native-executable-with-docker.md](docs/reference-manual/native-image/guides/containerise-native-executable-with-docker.md)
- [docs/reference-manual/native-image/guides/create-heap-dump-from-native-executable.md](docs/reference-manual/native-image/guides/create-heap-dump-from-native-executable.md)
- [docs/reference-manual/native-image/guides/guides.md](docs/reference-manual/native-image/guides/guides.md)
- [docs/reference-manual/native-image/guides/img/rjmx_attributes.png](docs/reference-manual/native-image/guides/img/rjmx_attributes.png)
- [docs/reference-manual/native-image/guides/img/rjmx_monitor.png](docs/reference-manual/native-image/guides/img/rjmx_monitor.png)
- [docs/reference-manual/native-image/guides/img/rjmx_operations.png](docs/reference-manual/native-image/guides/img/rjmx_operations.png)
- [docs/reference-manual/native-image/guides/include-reachability-metadata-gradle.md](docs/reference-manual/native-image/guides/include-reachability-metadata-gradle.md)
- [docs/reference-manual/native-image/guides/include-reachability-metadata-maven.md](docs/reference-manual/native-image/guides/include-reachability-metadata-maven.md)
- [docs/reference-manual/native-image/guides/include-resources.md](docs/reference-manual/native-image/guides/include-resources.md)
- [docs/reference-manual/native-image/guides/optimize-native-executable-with-pgo.md](docs/reference-manual/native-image/guides/optimize-native-executable-with-pgo.md)
- [docs/reference-manual/native-image/guides/use-system-properties.md](docs/reference-manual/native-image/guides/use-system-properties.md)
- [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/hosted/Feature.java](sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/hosted/Feature.java)
- [substratevm/CHANGELOG.md](substratevm/CHANGELOG.md)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/AbstractAnalysisEngine.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/AbstractAnalysisEngine.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/BigBang.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/BigBang.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/ClassInclusionPolicy.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/ClassInclusionPolicy.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/ObjectScanner.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/ObjectScanner.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/PointsToAnalysis.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/PointsToAnalysis.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/ReachabilityAnalysis.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/ReachabilityAnalysis.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/api/HostVM.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/api/HostVM.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/constraints/ShortestInvokeChainPrinter.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/constraints/ShortestInvokeChainPrinter.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/HeapSnapshotVerifier.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/HeapSnapshotVerifier.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/ImageHeapScanner.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/ImageHeapScanner.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisField.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisField.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisMethod.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisMethod.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisType.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisType.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisUniverse.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisUniverse.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/InvokeInfo.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/InvokeInfo.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/reports/AnalysisHeapHistogramPrinter.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/reports/AnalysisHeapHistogramPrinter.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/reports/CallTreePrinter.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/reports/CallTreePrinter.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/reports/ObjectTreePrinter.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/reports/ObjectTreePrinter.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/reports/ReportUtils.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/reports/ReportUtils.java)
- [substratevm/src/com.oracle.graal.reachability/src/com/oracle/graal/reachability/ReachabilityAnalysisEngine.java](substratevm/src/com.oracle.graal.reachability/src/com/oracle/graal/reachability/ReachabilityAnalysisEngine.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/darwin/DarwinVMLockSupport.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/darwin/DarwinVMLockSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/SubstrateOptions.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/SubstrateOptions.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/feature/InternalFeature.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/feature/InternalFeature.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/StackOverflowCheckFeature.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/StackOverflowCheckFeature.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/stackvalue/StackValueFeature.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/stackvalue/StackValueFeature.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/locks/ClassInstanceReplacer.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/locks/ClassInstanceReplacer.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/AbstractImageHeapList.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/AbstractImageHeapList.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/ImageHeapList.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/ImageHeapList.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/ImageHeapMap.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/ImageHeapMap.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/LayeredHostedImageHeapMapCollector.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/LayeredHostedImageHeapMapCollector.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/LayeredImageHeapMap.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/LayeredImageHeapMap.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/LayeredImageHeapMapStore.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/LayeredImageHeapMapStore.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/RuntimeImageHeapList.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/RuntimeImageHeapList.java)
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/MemoryUtil.java](substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/MemoryUtil.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/FeatureImpl.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/FeatureImpl.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ImageClassLoader.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ImageClassLoader.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageClassLoaderSupport.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageClassLoaderSupport.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGeneratorRunner.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGeneratorRunner.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageOptions.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageOptions.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ProgressReporter.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ProgressReporter.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ProgressReporterJsonHelper.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ProgressReporterJsonHelper.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SVMHost.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SVMHost.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ameta/AnalysisConstantReflectionProvider.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ameta/AnalysisConstantReflectionProvider.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ameta/CustomTypeFieldHandler.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ameta/CustomTypeFieldHandler.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/analysis/Inflation.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/analysis/Inflation.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/analysis/NativeImagePointsToAnalysis.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/analysis/NativeImagePointsToAnalysis.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/analysis/NativeImageReachabilityAnalysisEngine.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/analysis/NativeImageReachabilityAnalysisEngine.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/AnalysisMethodCalleeWalker.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/AnalysisMethodCalleeWalker.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/RestrictHeapAccessAnnotationChecker.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/RestrictHeapAccessAnnotationChecker.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/RestrictHeapAccessCalleesImpl.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/RestrictHeapAccessCalleesImpl.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/UninterruptibleAnnotationChecker.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/UninterruptibleAnnotationChecker.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/heap/ImageHeapCollectionFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/heap/ImageHeapCollectionFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/heap/ImageHeapCollectionSupport.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/heap/ImageHeapCollectionSupport.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/heap/SVMImageHeapScanner.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/heap/SVMImageHeapScanner.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/heap/SVMImageHeapVerifier.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/heap/SVMImageHeapVerifier.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedConstantReflectionProvider.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedConstantReflectionProvider.java)

</details>



Native Image is a component of GraalVM that enables ahead-of-time (AOT) compilation of Java applications into standalone native executables. It performs static analysis of Java bytecode to determine which classes, methods, and fields are reachable from the application's entry points, and then compiles this code into a native binary. This technology addresses key challenges of traditional Java applications by providing faster startup times, reduced memory footprint, and simplified deployment without requiring a Java Virtual Machine at runtime.

For information on the Native Image command-line interface, see [Native Image Command-Line Interface](#5.1).

## Architecture Overview

The Native Image technology consists of several key components that work together through a multi-stage build process orchestrated by `NativeImageGenerator` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:111-111]().

Title: Native Image Core Architecture
```mermaid
graph TD
    subgraph "Native Image Architecture"
        NIG["NativeImageGenerator"] --> SA["Static Analysis"]
        NIG --> UB["UniverseBuilder"]
        NIG --> CQ["CompileQueue"]
        NIG --> NIH["NativeImageHeap"]
        NIG --> NCC["NativeImageCodeCache"]
        
        SA --> PA["Points-to Analysis (BigBang)"]
        SA --> RA["Reachability Analysis"]
        
        UB --> HU["HostedUniverse"]
        
        CQ --> MP["Method Parsing"]
        CQ --> MI["Method Inlining"]
        CQ --> MC["Method Compilation"]
        
        NIH --> IH["Image Heap"]
        NCC --> CC["Code Cache"]
        
        IH --> DH["DynamicHub"]
        CC --> CM["Compiled Methods"]
        
        IH --> FinalImage["Native Executable"]
        CC --> FinalImage
    end
```

Sources: [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:111-111](), [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/UniverseBuilder.java:143-178](), [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/DynamicHub.java:166-194]().

## Build Process

The Native Image build process follows a series of well-defined stages, reported to the user via `ProgressReporter` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ProgressReporter.java:153-153]().

Title: Build Stage Orchestration
```mermaid
graph TD
    subgraph "Native Image Build Process"
        Init["1. Initializing"] --> Analysis["2. Performing Analysis"]
        Analysis --> Universe["3. Building Universe"]
        Universe --> Parse["4. Parsing Methods"]
        Parse --> Inline["5. Inlining Methods"]
        Inline --> Compile["6. Compiling Methods"]
        Compile --> Layout["7. Laying Out Methods"]
        Layout --> CreateImage["8. Creating Image"]
    end
```

Sources: [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ProgressReporter.java:144-153](), [docs/reference-manual/native-image/BuildOutput.md:38-64]().

### 1. Initializing

During initialization, Native Image sets up the build environment, processes command-line options via `NativeImageGeneratorRunner` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGeneratorRunner.java:144-144](), and initializes features.

- Parses command-line options and configures the build environment.
- Sets up the platform-specific configurations using `SubstrateTarget` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:130-130]().
- Initializes the `ImageClassLoader` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ImageClassLoader.java:68-68]() and loads application classes.
- Registers features via `FeatureHandler` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/FeatureImpl.java:122-122]().

Sources: [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGeneratorRunner.java:144-176](), [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ImageClassLoader.java:113-130]().

### 2. Performing Analysis

The analysis phase performs a comprehensive static analysis of the application using the `BigBang` engine [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/BigBang.java]().

- **Points-to Analysis**: Tracks object references through `AnalysisType` [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisType.java:80-80]() and `AnalysisMethod` [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisMethod.java]().
- **Reachability Analysis**: Identifies all reachable elements from entry points.
- **Heap Scanning**: `ImageHeapScanner` [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/ImageHeapScanner.java:80-80]() identifies constants that must be part of the native image heap.

For details, see [Points-To Analysis and Static Analysis Engine](#5.3).

Sources: [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:576-577](), [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/ImageHeapScanner.java:132-150]().

### 3. Building Universe

The universe building phase constructs a complete model of all types, methods, and fields to be included in the native image.

- Creates a `HostedUniverse` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedUniverse.java]() which represents the compile-time view of the application.
- Maps `AnalysisType` to `HostedType` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedType.java]().
- Prepares virtual method tables (V-Tables) for `DynamicHub` [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/DynamicHub.java:166-166]().

Sources: [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/UniverseBuilder.java:143-178](), [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:584-602]().

### 4. Compilation Phases (Parsing, Inlining, Compiling)

Native Image uses the Graal compiler to perform AOT compilation. This is managed by the `CompileQueue` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CompileQueue.java]().

- **Parsing**: Converts bytecode into Graal IR graphs.
- **Inlining**: Applies AOT-specific inlining policies.
- **Compiling**: Generates machine code for the target architecture (AMD64, AArch64, etc.).

For details, see [Native Image Compilation Backend and Debug Info](#5.6).

Sources: [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:603-610](), [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:660-668]().

### 5. Creating Image

The final phase produces the executable or shared library.

- **Image Heap**: Finalizes the layout of objects in the native image heap via `NativeImageHeap` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageHeap.java]().
- **Code Cache**: Arranges compiled methods via `NativeImageCodeCache` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageCodeCache.java]().
- **Linker Integration**: Invokes the host C compiler/linker to produce the final binary.

Sources: [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:678-683]().

## Runtime Components

### DynamicHub

The `DynamicHub` class serves as the runtime representation of Java classes in the native image, replacing `java.lang.Class` instances.

Title: Runtime Type Representation (DynamicHub)
```mermaid
graph TD
    subgraph "DynamicHub Structure"
        DH["DynamicHub (com.oracle.svm.core.hub)"] --> TI["Type Information"]
        DH --> LE["Layout Encoding"]
        DH --> VT["VTable"]
        DH --> DHC["DynamicHubCompanion"]
        
        TI --> CN["Class Name"]
        TI --> RT["ReferenceType (com.oracle.svm.core.hub)"]
        
        LE --> IS["Instance Size"]
        LE --> FL["Field Layout"]
        
        DHC --> ST["Super Type"]
        DHC --> IF["Interfaces"]
    end
```

Sources: [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/DynamicHub.java:166-194](), [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/DynamicHub.java:377-407]().

### Runtime Systems

SubstrateVM provides the runtime subsystems required by the compiled Java code, including:
- **Garbage Collection**: Defaulting to Serial GC or G1 GC [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/SubstrateOptions.java:59-59]().
- **Threading Model**: Implementation of Java threads and monitors.
- **JDK Integration**: Substitutions for JDK internals via `@Substitute` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/substitute/AnnotationSubstitutionProcessor.java]().

For details, see [Native Image Runtime Systems](#5.4) and [Native Image JDK Integration and Substitutions](#5.5).

## Configuration and Customization

### Feature API

The Native Image Feature API allows extending the build process. Features implement the `Feature` interface [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/hosted/Feature.java]().

Title: Feature API Lifecycle
```mermaid
graph TD
    subgraph "Feature API Lifecycle (com.oracle.nativeimage.hosted.Feature)"
        Reg["registerFeature()"] --> BAA["beforeAnalysis()"]
        BAA --> DA["duringAnalysis()"]
        DA --> AAA["afterAnalysis()"]
        AAA --> BC["beforeCompilation()"]
        BC --> AC["afterCompilation()"]
        AC --> BHL["beforeHeapLayout()"]
        BHL --> AHL["afterHeapLayout()"]
        AHL --> BIW["beforeImageWrite()"]
        BIW --> AIW["afterImageWrite()"]
    end
```

Sources: [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/FeatureImpl.java](), [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:573-574]().

### Build Options

Native Image behavior is controlled via `SubstrateOptions` [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/SubstrateOptions.java]() and `NativeImageOptions` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageOptions.java]().

| Option | Description |
|--------|-------------|
| `-O[0-3,b,s]` | Optimization level: 0 (none), 2 (default), b (quick), s (size) [docs/reference-manual/native-image/BuildOutput.md:123-126]() |
| `-g` | Include debug information [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/SubstrateOptions.java:108-108]() |
| `--gc` | Select garbage collector (Serial, G1, Epsilon) [docs/reference-manual/native-image/BuildOutput.md:47-47]() |
| `-march` | Target architecture (e.g., `x86-64-v3`, `native`) [docs/reference-manual/native-image/BuildOutput.md:127-127]() |

## Advanced Building Technologies

- **Layered Image Building**: Enables splitting builds into base and extension layers for incremental updates. See [Layered Image Building](#5.2).
- **Web Image**: Experimental backend for compiling Java to WebAssembly. See [Web Image: Java-to-WebAssembly Backend](#5.7).

Sources: [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/imagelayer/LayeredImageOptions.java](), [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:28-28]().

---

# Page: Native Image Command-Line Interface

# Native Image Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference-manual/native-image/BuildOptions.md](docs/reference-manual/native-image/BuildOptions.md)
- [substratevm/src/com.oracle.svm.driver.launcher/resources/com/oracle/svm/driver/launcher/BundleLauncherHelp.txt](substratevm/src/com.oracle.svm.driver.launcher/resources/com/oracle/svm/driver/launcher/BundleLauncherHelp.txt)
- [substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/BundleLauncher.java](substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/BundleLauncher.java)
- [substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/BundleLauncherUtil.java](substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/BundleLauncherUtil.java)
- [substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/ContainerSupport.java](substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/ContainerSupport.java)
- [substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/configuration/BundleArgsParser.java](substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/configuration/BundleArgsParser.java)
- [substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/configuration/BundleConfigurationParser.java](substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/configuration/BundleConfigurationParser.java)
- [substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/configuration/BundleContainerSettingsParser.java](substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/configuration/BundleContainerSettingsParser.java)
- [substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/configuration/BundleEnvironmentParser.java](substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/configuration/BundleEnvironmentParser.java)
- [substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/configuration/BundlePathMapParser.java](substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/configuration/BundlePathMapParser.java)
- [substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/json/BundleJSONParser.java](substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/json/BundleJSONParser.java)
- [substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/json/BundleJSONParserException.java](substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/json/BundleJSONParserException.java)
- [substratevm/src/com.oracle.svm.driver.test/src/com/oracle/svm/driver/BundlePathMapTest.java](substratevm/src/com.oracle.svm.driver.test/src/com/oracle/svm/driver/BundlePathMapTest.java)
- [substratevm/src/com.oracle.svm.driver/resources/Help.txt](substratevm/src/com.oracle.svm.driver/resources/Help.txt)
- [substratevm/src/com.oracle.svm.driver/resources/HelpExtra.txt](substratevm/src/com.oracle.svm.driver/resources/HelpExtra.txt)
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/APIOptionHandler.java](substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/APIOptionHandler.java)
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/BundlePathMap.java](substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/BundlePathMap.java)
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/BundleSupport.java](substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/BundleSupport.java)
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/BundleSupportArgumentRewriter.java](substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/BundleSupportArgumentRewriter.java)
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/CmdLineOptionHandler.java](substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/CmdLineOptionHandler.java)
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/DefaultOptionHandler.java](substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/DefaultOptionHandler.java)
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/DriverPathOptions.java](substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/DriverPathOptions.java)
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/MacroOption.java](substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/MacroOption.java)
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/MacroOptionHandler.java](substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/MacroOptionHandler.java)
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/NativeImage.java](substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/NativeImage.java)

</details>



This page documents the command-line interface (CLI) of the Native Image tool. The CLI is implemented as a "driver" that orchestrates argument processing, manages build configurations, and launches the actual image generator process.

## Command-Line Processing Architecture

The Native Image CLI is built around a pipeline that processes user-provided arguments through a series of specialized handlers. These handlers transform raw arguments into configuration settings for the native image generation process.

### Argument Processing Pipeline

```mermaid
flowchart TD
    A["Command-line Arguments"] --> B["ArgumentQueue"]
    B --> C["Option Handlers"]
    subgraph "Handlers (com.oracle.svm.driver)"
        D["CmdLineOptionHandler"]
        E["DefaultOptionHandler"]
        F["MacroOptionHandler"]
        G["APIOptionHandler"]
    end
    C --> D
    C --> E
    C --> F
    C --> G
    D --> H["NativeImageArgsProcessor"]
    E --> H
    F --> H
    G --> H
    H --> I["NativeImageGeneratorRunner"]
```

Sources:
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/NativeImage.java:113-971]()
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/DefaultOptionHandler.java:53-159]()
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/CmdLineOptionHandler.java:53-159]()
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/MacroOptionHandler.java:50-67]()

## Key Components

The CLI consists of several key classes that work together to process arguments and configure the build:

```mermaid
classDiagram
    class NativeImage {
        -BuildConfiguration config
        -ArgumentQueue argumentQueue
        -List~OptionHandler~ optionHandlers
        -BundleSupport bundleSupport
        -MacroOption.Registry optionRegistry
        +main(String[] args)
        +processNativeImageArgs()
    }
    
    class OptionHandler {
        <<abstract>>
        #NativeImage nativeImage
        +consume(ArgumentQueue args)* boolean
    }
    
    class ArgumentQueue {
        -ArrayDeque~String~ queue
        +String argumentOrigin
        +poll() String
        +peek() String
    }
    
    class BuildConfiguration {
        #Path workDir
        #Path rootDir
        +getBuilderClasspath() List~Path~
        +getBuilderJavaArgs() List~String~
    }

    class BundleSupport {
        -Path bundlePath
        -boolean loadBundle
        -boolean writeBundle
        +applyBundle()
        +createBundle()
    }
    
    NativeImage --> "1" BuildConfiguration
    NativeImage --> "*" OptionHandler
    NativeImage --> "1" BundleSupport
    OptionHandler <|-- CmdLineOptionHandler
    OptionHandler <|-- DefaultOptionHandler
    OptionHandler <|-- MacroOptionHandler
    OptionHandler <|-- APIOptionHandler
    OptionHandler -- ArgumentQueue
```

Sources:
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/NativeImage.java:119-250]()
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/NativeImage.java:2348-2374]() (ArgumentQueue)
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/NativeImage.java:252-339]() (BuildConfiguration)
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/BundleSupport.java:75-154]()

### Main Classes

1.  **`NativeImage`**: The entry point (`main`) that orchestrates the driver. It initializes the `BuildConfiguration` and runs the argument processing loop [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/NativeImage.java:119-250]().
2.  **`OptionHandler`**: An abstract base class for consuming arguments. Each handler returns `true` if it recognizes and consumes the head of the `ArgumentQueue` [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/NativeImage.java:216-250]().
3.  **`ArgumentQueue`**: A specialized queue that tracks the `argumentOrigin` (e.g., command line, properties file, or bundle) for error reporting and auditing [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/NativeImage.java:2348-2374]().
4.  **`BuildConfiguration`**: Manages the environment for the build, including the `rootDir` of the GraalVM installation and the `javaExecutable` used to launch the generator [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/NativeImage.java:252-339]().

## Option Handlers

### DefaultOptionHandler
Handles standard Java-like options and module system configurations:
- **Module Options**: `-m`, `--module`, `--add-modules`, `--limit-modules` [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/DefaultOptionHandler.java:61-90]().
- **Classpath/ModulePath**: Dispatches to `DriverPathOptions` for `-cp`, `-classpath`, and `-p` [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/DefaultOptionHandler.java:55-59]().
- **System Properties**: `-D<name>=<value>` for build-time properties [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/DefaultOptionHandler.java:145-149]().

### CmdLineOptionHandler
Handles driver-specific behavior and help systems:
- **Execution Mode**: `--verbose`, `--dry-run` [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/CmdLineOptionHandler.java:77-84]().
- **Help/Query**: `--expert-options`, `--print-options` [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/CmdLineOptionHandler.java:85-118]().
- **Bundles**: Intercepts `--bundle-create` and `--bundle-apply` to initialize `BundleSupport` [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/CmdLineOptionHandler.java:120-127]().

### MacroOptionHandler
Processes "Macro Options" which are configurations stored in `native-image.properties` files within the classpath or specific directories (`META-INF/native-image/`).
- **Expansion**: Macros expand into sets of other options (Args, JavaArgs, ImageClasspath) [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/MacroOptionHandler.java:77-128]().
- **Registry**: Uses `MacroOption.Registry` to discover and enable these options [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/MacroOption.java:173-185]().

### APIOptionHandler
Handles the low-level `-H:` (hosted) and `-R:` (runtime) options:
- **Discovery**: Uses `OptionDescriptors` to find all available options in the generator and runtime [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/APIOptionHandler.java:123-146]().
- **Validation**: Enforces stability checks (e.g., requiring `UnlockExperimentalVMOptions` for experimental flags) [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/APIOptionHandler.java:107-108]().

## Native Image Bundles

Native Image Bundles (`.nib` files) are self-contained archives used to capture the entire state of a build for later reproduction or containerized execution.

### Bundle Structure and Logic
- **`BundleSupport`**: Orchestrates the creation of the bundle. It copies all jars, modules, and configuration files into a staging directory before zipping them [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/BundleSupport.java:75-154]().
- **Path Canonicalization**: To ensure reproducibility across different environments, `BundleSupport` canonicalizes paths and records substitutions in `path_substitutions.json` [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/BundleSupport.java:89-91]().

### Containerized Builds
Bundles support building inside containers via the `container` sub-option:
- **`ContainerSupport`**: Detects available tools (`podman` or `docker`) and generates a `Dockerfile` based on Oracle Linux [substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/ContainerSupport.java:44-269]().
- **Mounting**: Automatically maps local paths to container paths to ensure the build environment is consistent [substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/ContainerSupport.java:163-172]().

### Bundle Application
When `--bundle-apply` is used, the driver:
1.  Unpacks the `.nib` file (which is a JAR with a custom manifest) [substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/BundleLauncher.java:98]().
2.  Reconstructs the command line using the recorded `run.json` [substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/BundleLauncher.java:101-119]().
3.  Executes the image generator using the bundled assets.

Sources:
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/BundleSupport.java:75-154]()
- [substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/BundleLauncher.java:55-152]()
- [substratevm/src/com.oracle.svm.driver.launcher/src/com/oracle/svm/driver/launcher/ContainerSupport.java:44-269]()

## Environment Variable Access

Since GraalVM 23.1, access to environment variables during build time is restricted for better build hermeticity.
- **`-E<key>[=<value>]`**: Explicitly permits the image builder to access an environment variable. If the value is omitted, it is inherited from the driver's environment [substratevm/src/com.oracle.svm.driver/resources/HelpExtra.txt:64-70]().
- **Implementation**: The `DefaultOptionHandler` captures these and passes them to the generator process [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/DefaultOptionHandler.java:43-44]().

Sources:
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/DefaultOptionHandler.java:43-44]()
- [substratevm/src/com.oracle.svm.driver/resources/HelpExtra.txt:64-70]()

## Summary of Option Categories

| Category | Prefix | Handler | Purpose |
| :--- | :--- | :--- | :--- |
| **Standard** | None / `-` | `DefaultOptionHandler` | Classpath, modules, and basic Java flags. |
| **Hosted** | `-H:` | `APIOptionHandler` | Configure the AOT compilation and build process. |
| **Runtime** | `-R:` | `APIOptionHandler` | Set default values for the resulting executable's runtime. |
| **Macro** | `--` | `MacroOptionHandler` | Expand predefined configuration sets from properties. |
| **Driver** | `--` | `CmdLineOptionHandler` | Control driver behavior (verbose, dry-run, bundles). |

Sources:
- [docs/reference-manual/native-image/BuildOptions.md:22-29]()
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/NativeImage.java:216-224]()

---

# Page: Layered Image Building

# Layered Image Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisMetaAccessExtensionProvider.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisMetaAccessExtensionProvider.java)
- [substratevm/src/com.oracle.svm.core.graal.aarch64/src/com/oracle/svm/core/graal/aarch64/SubstrateAArch64Backend.java](substratevm/src/com.oracle.svm.core.graal.aarch64/src/com/oracle/svm/core/graal/aarch64/SubstrateAArch64Backend.java)
- [substratevm/src/com.oracle.svm.core.graal.amd64/src/com/oracle/svm/core/graal/amd64/SubstrateAMD64Backend.java](substratevm/src/com.oracle.svm.core.graal.amd64/src/com/oracle/svm/core/graal/amd64/SubstrateAMD64Backend.java)
- [substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/LLVMFeature.java](substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/LLVMFeature.java)
- [substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/LLVMNativeImageCodeCache.java](substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/LLVMNativeImageCodeCache.java)
- [substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/runtime/LLVMExceptionUnwind.java](substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/runtime/LLVMExceptionUnwind.java)
- [substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/util/LLVMDirectives.java](substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/util/LLVMDirectives.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/SubstrateDiagnostics.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/SubstrateDiagnostics.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/deopt/DeoptimizationRuntime.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/deopt/DeoptimizationRuntime.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/deopt/DeoptimizedFrame.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/deopt/DeoptimizedFrame.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/deopt/Deoptimizer.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/deopt/Deoptimizer.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/code/SubstrateBackend.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/code/SubstrateBackend.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/code/SubstrateMetaAccessExtensionProvider.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/code/SubstrateMetaAccessExtensionProvider.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/meta/RuntimeConfiguration.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/meta/RuntimeConfiguration.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/nodes/SubstrateFieldLocationIdentity.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/nodes/SubstrateFieldLocationIdentity.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/NonSnippetLowerings.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/NonSnippetLowerings.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/TypeSnippets.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/TypeSnippets.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/word/SubstrateWordOperationPlugins.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/word/SubstrateWordOperationPlugins.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/LayeredReflectionMetadataSingleton.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/LayeredReflectionMetadataSingleton.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/imagelayer/NativeImageLayers.md](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/imagelayer/NativeImageLayers.md)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/meta/SharedField.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/meta/SharedField.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/meta/SharedMethod.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/meta/SharedMethod.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/snippets/ExceptionUnwind.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/snippets/ExceptionUnwind.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/stack/JavaFrameAnchors.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/stack/JavaFrameAnchors.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/stack/SubstrateStackIntrospection.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/stack/SubstrateStackIntrospection.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/ArchiveSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/ArchiveSupport.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/meta/SubstrateField.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/meta/SubstrateField.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/meta/SubstrateMethod.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/meta/SubstrateMethod.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/meta/SubstrateRuntimeConfigurationBuilder.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/meta/SubstrateRuntimeConfigurationBuilder.java)
- [substratevm/src/com.oracle.svm.hosted/resources/SharedLayerSnapshotCapnProtoSchema.capnp](substratevm/src/com.oracle.svm.hosted/resources/SharedLayerSnapshotCapnProtoSchema.capnp)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/OpenTypeWorldFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/OpenTypeWorldFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SubstrateDiagnosticFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SubstrateDiagnosticFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ameta/AnalysisConstantFieldProvider.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ameta/AnalysisConstantFieldProvider.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CompilationInfo.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CompilationInfo.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CompileQueue.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CompileQueue.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/HostedRuntimeConfigurationBuilder.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/HostedRuntimeConfigurationBuilder.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/SharedRuntimeConfigurationBuilder.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/SharedRuntimeConfigurationBuilder.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/SubstrateLIRBackendFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/SubstrateLIRBackendFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/driver/IncludeOptionsSupport.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/driver/IncludeOptionsSupport.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/driver/LayerOptionsSupport.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/driver/LayerOptionsSupport.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/LIRNativeImageCodeCache.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/LIRNativeImageCodeCache.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImage.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImage.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageCodeCache.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageCodeCache.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageHeap.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageHeap.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageHeapWriter.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageHeapWriter.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/HostedDynamicLayerInfo.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/HostedDynamicLayerInfo.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/HostedImageLayerBuildingSupport.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/HostedImageLayerBuildingSupport.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/LayerArchiveSupport.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/LayerArchiveSupport.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/LoadImageSingletonFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/LoadImageSingletonFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/LoadLayerArchiveSupport.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/LoadLayerArchiveSupport.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/SVMImageLayerLoader.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/SVMImageLayerLoader.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/SVMImageLayerSingletonLoader.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/SVMImageLayerSingletonLoader.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/SVMImageLayerSnapshotUtil.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/SVMImageLayerSnapshotUtil.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/SVMImageLayerWriter.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/SVMImageLayerWriter.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/SharedLayerSnapshotCapnProtoSchemaHolder.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/SharedLayerSnapshotCapnProtoSchemaHolder.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/WriteLayerArchiveSupport.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/WriteLayerArchiveSupport.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedConstantFieldProvider.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedConstantFieldProvider.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedField.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedField.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedMethod.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedMethod.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedMethodNameFactory.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedMethodNameFactory.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedUniverse.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedUniverse.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/SharedConstantFieldProvider.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/SharedConstantFieldProvider.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/UniverseBuilder.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/UniverseBuilder.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/VTableBuilder.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/VTableBuilder.java)

</details>



Layered Image Building enables splitting Native Image builds into reusable base layers and extension layers, significantly reducing incremental build times by reusing analysis and compilation results from previous builds. This system allows building a shared base image containing common application components, then building extension images on top that add or override functionality without re-analyzing the base layer.

For information about the command-line driver and bundle support, see [Native Image Command-Line Interface](#5.1). For general Native Image build concepts, see [Native Image Technology](#5).

## Overview

The layered image system supports three build modes:

| Build Mode | Description | Key Option |
|------------|-------------|------------|
| **Initial Layer** | Standard single-layer build (default) | None |
| **Shared Layer** | Creates a reusable base layer with persisted analysis results | `-H:+LayerCreate` |
| **Extension Layer** | Builds on top of a shared layer, reusing its analysis | `-H:+LayerUse` with layer file |

When building an extension layer, the system loads persisted analysis results from the base layer and skips re-analyzing base layer methods, types, and fields. Only new or overridden elements in the extension layer are analyzed, dramatically reducing build time.

**Sources:** [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/imagelayer/LayeredImageOptions.java:31-35](), [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/imagelayer/ImageLayerBuildingSupport.java:42-45]()

## Architecture Components

The layered building system is orchestrated by `HostedImageLayerBuildingSupport` which manages the lifecycle of persistence and loading components.

### Layered Building Orchestration

```mermaid
graph TB
    subgraph "Build Orchestration"
        NIG["NativeImageGenerator"]
        HIL["HostedImageLayerBuildingSupport"]
    end
    
    subgraph "Layer State Management"
        SVMHost["SVMHost"]
        ILS["ImageLayerBuildingSupport"]
        DII["DynamicImageLayerInfo"]
    end
    
    subgraph "Layer Persistence"
        Writer["SVMImageLayerWriter"]
        Loader["SVMImageLayerLoader"]
        LayerFile["Layer File (.nil)"]
    end
    
    subgraph "Analysis Components"
        AU["AnalysisUniverse"]
        AM["AnalysisMethod"]
        AT["AnalysisType"]
        HU["HostedUniverse"]
    end
    
    NIG --> HIL
    HIL --> Writer
    HIL --> Loader
    HIL --> ILS
    
    SVMHost --> ILS
    SVMHost --> DII
    
    Writer --> LayerFile
    LayerFile --> Loader
    
    Loader --> AU
    AU --> AM
    AU --> AT
    AU --> HU
```

**Key Components:**

- **`HostedImageLayerBuildingSupport`**: Central coordinator for layer operations, manages writer/loader lifecycle [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/HostedImageLayerBuildingSupport.java:37-45]().
- **`SVMImageLayerWriter`**: Persists analysis results (types, methods, fields, graphs) to layer files [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/SVMImageLayerWriter.java:34-40]().
- **`SVMImageLayerLoader`**: Loads and reconstructs analysis state from layer files [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/SVMImageLayerLoader.java:45-55]().
- **`ImageLayerBuildingSupport`**: Runtime-accessible layer state and utilities [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/imagelayer/ImageLayerBuildingSupport.java:34-40]().
- **`SVMHost`**: Contains layer identification and provides layer-aware behavior [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SVMHost.java:55-65]().

**Sources:** [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/HostedImageLayerBuildingSupport.java:37-60](), [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:526-542]()

## Build Process Flow

### Shared Layer Creation

Creating a shared layer involves capturing the state of the `AnalysisUniverse` and `HostedUniverse` after the points-to analysis and compilation phases.

```mermaid
sequenceDiagram
    participant Driver as native-image driver
    participant NIG as NativeImageGenerator
    participant HIL as HostedImageLayerBuildingSupport
    participant Analysis as Analysis Phase
    participant Writer as SVMImageLayerWriter
    participant LayerFile as .nil file
    
    Driver->>NIG: --layer-create
    NIG->>HIL: initialize(options, loader, tempDir)
    Note over HIL: buildingSharedLayer = true
    
    NIG->>Analysis: runPointsToAnalysis()
    Analysis->>Analysis: Analyze reachable types/methods
    Analysis->>Analysis: Build type/method flows
    
    NIG->>HIL: Writer.setHostedUniverse(hUniverse)
    NIG->>HIL: Writer.setNativeImageHeap(heap)
    
    NIG->>Writer: persistAnalysisInfo()
    Writer->>Writer: writeTypes()
    Writer->>Writer: writeMethods()
    Writer->>Writer: writeFields()
    Writer->>Writer: writeGraphs()
    Writer->>LayerFile: Serialize to .nil
    
    Note over LayerFile: Layer file contains:<br/>- Type IDs<br/>- Method IDs<br/>- Field IDs<br/>- Strengthened graphs<br/>- Analysis results
```

**Sources:** [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:526-542](), [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/HostedImageLayerBuildingSupport.java:37-60]()

### Extension Layer Build

When building an extension layer, the `SVMImageLayerLoader` populates the `AnalysisUniverse` with entities from the base layer before new analysis begins.

```mermaid
sequenceDiagram
    participant Driver as native-image driver
    participant NIG as NativeImageGenerator
    participant HIL as HostedImageLayerBuildingSupport
    participant Loader as SVMImageLayerLoader
    participant Analysis as Analysis Phase
    participant SVMHost as SVMHost
    
    Driver->>NIG: --layer-use=base.nil
    NIG->>HIL: initialize(options, loader, tempDir)
    Note over HIL: buildingExtensionLayer = true
    
    HIL->>Loader: loadLayerFile(base.nil)
    Loader->>Loader: readTypes()
    Loader->>Loader: readMethods()
    Loader->>Loader: readFields()
    Loader->>Loader: readGraphs()
    Note over Loader: Reconstruct base layer state
    
    NIG->>Analysis: runPointsToAnalysis()
    
    loop For each method
        Analysis->>SVMHost: analyzedInPriorLayer(method)?
        alt Method from base layer
            SVMHost-->>Analysis: true (skip)
            Note over Analysis: Reuse persisted results
        else New/overridden method
            SVMHost-->>Analysis: false
            Analysis->>Analysis: Analyze method
        end
    end
    
    Note over Analysis: Only extension layer<br/>elements analyzed
    Analysis->>NIG: Complete (faster)
```

The key optimization is in `SVMHost.analyzedInPriorLayer()` which checks if a method has persisted strengthened graphs or prior compilation results [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SVMHost.java:356-376]().

**Sources:** [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SVMHost.java:356-376](), [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:590-595]()

## Layer State and Identification

Each layer has a unique identifier managed through the layer system. `SVMHost` maintains the state of the current build relative to the layer hierarchy.

**Layer Detection Logic:**

The system determines the build mode through these key checks in `SVMHost`:

| Field | Purpose | Location |
|-------|---------|----------|
| `layerId` | Current layer number (0 for initial) | [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SVMHost.java:247]() |
| `buildingImageLayer` | True if creating any layer | [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SVMHost.java:248]() |
| `buildingInitialLayer` | True for standard single build | [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SVMHost.java:249]() |
| `buildingSharedLayer` | True when creating base layer | [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SVMHost.java:250]() |
| `buildingExtensionLayer` | True when building on base | [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SVMHost.java:251]() |

**Type and Method Identity:**

Types and methods maintain consistent IDs across layers to enable matching:

- **`AnalysisType.id`**: Unique ID assigned sequentially, preserved in layer files [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisType.java:137-142]().
- **`AnalysisType.isInSharedLayer`**: Marks types loaded from base layer [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisType.java:142]().
- **Extension layer lookup**: Uses base layer IDs to match types [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisType.java:305-311]().

**Sources:** [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SVMHost.java:247-354](), [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisType.java:137-142]()

## Analysis Reuse Strategy

### Skip Conditions

The extension layer analysis skips work for base layer elements through `SVMHost.analyzedInPriorLayer()`:

```java
// Returns true if method analyzed in prior layer
public boolean analyzedInPriorLayer(AnalysisMethod method) {
    SVMImageLayerLoader imageLayerLoader = HostedImageLayerBuildingSupport.singleton().getLoader();
    return imageLayerLoader.hasStrengthenedGraph(method) || 
           HostedDynamicLayerInfo.singleton().compiledInPriorLayer(method);
}
```

**Reuse Criteria:**

1. **Strengthened Graph Available**: Method has persisted optimized graph from base layer.
2. **Compiled in Prior Layer**: Method has existing compilation target callable from extension [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedMethod.java:129-130]().

Methods meeting these criteria skip graph parsing, type flow building, and reachability analysis [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SVMHost.java:356-376]().

**Sources:** [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SVMHost.java:356-376](), [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedMethod.java:127-130]()

### Method Graph Persistence

Only methods with strengthened graphs are persisted. Methods with only analysis parsed graphs are not persisted because they are typically inlined or specialized during analysis.

```mermaid
graph TB
    subgraph "Base Layer Build"
        Parse["Parse Method<br/>BytecodeParser"]
        Analyze["Build Type Flows<br/>MethodTypeFlowBuilder"]
        Strengthen["Strengthen Graph<br/>StrengthenGraphs"]
        Persist["Persist to Layer<br/>SVMImageLayerWriter"]
    end
    
    subgraph "Extension Layer Build"
        Load["Load from Layer<br/>SVMImageLayerLoader"]
        Check["analyzedInPriorLayer?"]
        Skip["Skip Analysis"]
        Use["Use Persisted Graph"]
    end
    
    Parse --> Analyze
    Analyze --> Strengthen
    Strengthen --> Persist
    
    Persist -.->|".nil file"| Load
    Load --> Check
    Check -->|"true"| Skip
    Skip --> Use
```

**Sources:** [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SVMHost.java:356-376](), [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/MethodTypeFlowBuilder.java:1-50]()

## Image Heap and Code Cache in Layers

Layered builds require careful management of memory layouts to ensure extension layers can reference base layer objects and code.

### Image Heap Persistence

The `NativeImageHeap` distinguishes between objects in the current layer and the base layer using a `BaseLayerPartition` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageHeap.java:117]().

- **Base Layer Constants**: Objects already written in the base layer heap are added to the heap model to store their absolute offset but are not re-written [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageHeapWriter.java:122-129]().
- **Static Fields**: Writable static fields are written to the native image heap, while read-only fields may be inlined [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageHeapWriter.java:136-138]().

### Code Cache Management

`NativeImageCodeCache` manages the collection of compiled methods. In extension layers, it tracks which methods were `compiledInPriorLayer` to avoid redundant compilation [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedMethod.java:129-130]().

- **Relocations**: Cross-layer references require relocations. The `NativeImage` class manages these via `RelocatableBuffer` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImage.java:113-115]().
- **Dispatch Tables**: VTables and other dispatch structures are extended in extension layers, often requiring the base layer's table to be copied or referenced [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/VTableBuilder.java:1-50]().

**Sources:** [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageHeap.java:115-140](), [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageHeapWriter.java:117-135](), [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedMethod.java:127-130]()

## Universe Building with Layers

When building extension layers, the `UniverseBuilder` seals the `AnalysisUniverse` and maps base layer entities into the new `HostedUniverse` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/UniverseBuilder.java:150-155]().

```mermaid
graph TB
    subgraph "Base Layer State"
        BaseTypes["Base Types<br/>(from .nil)"]
        BaseMethods["Base Methods<br/>(from .nil)"]
        BaseHeap["Base Heap<br/>(from .nil)"]
    end
    
    subgraph "Extension Layer Build"
        AnalysisUniverse["AnalysisUniverse"]
        HostedUniverse["HostedUniverse"]
        Loader["SVMImageLayerLoader"]
    end
    
    subgraph "Extension Elements"
        NewTypes["New Types"]
        NewMethods["New Methods"]
        ExtendedHeap["Extended Heap"]
    end
    
    Loader --> BaseTypes
    Loader --> BaseMethods
    Loader --> BaseHeap
    
    BaseTypes --> AnalysisUniverse
    BaseMethods --> AnalysisUniverse
    BaseHeap --> AnalysisUniverse
    
    AnalysisUniverse --> HostedUniverse
    NewTypes --> HostedUniverse
    NewMethods --> HostedUniverse
    ExtendedHeap --> HostedUniverse
    
    Loader -.->|"setHostedUniverse()"| HostedUniverse
```

**Sources:** [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/UniverseBuilder.java:135-157](), [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:590-595]()

## Build Options and Verification

### Layer Options

Layered building is controlled by specific hosted options in `LayeredImageOptions`:

- `-H:+LayerCreate`: Triggers the creation of a base layer [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/imagelayer/LayeredImageOptions.java:31]().
- `-H:Layers`: Specifies the base layer file(s) to use [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/imagelayer/LayeredImageOptions.java:35]().

### Option Verification

Critical options must remain consistent across layers to ensure binary compatibility. These are often validated using internal mechanisms in `SubstrateOptions` and `NativeImageOptions`.

| Feature | Requirement |
|---------|-------------|
| **Target Platform** | Must match base layer exactly. |
| **Optimization Level** | Must be compatible with base layer code. |
| **GC Configuration** | Must use the same GC type (e.g., Serial vs G1). |

**Sources:** [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/imagelayer/LayeredImageOptions.java:30-40](), [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/SubstrateOptions.java:211-213]()

---

# Page: Points-To Analysis and Static Analysis Engine

# Points-To Analysis and Static Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [espresso-compiler-stub/mx.espresso-compiler-stub/suite.py](espresso-compiler-stub/mx.espresso-compiler-stub/suite.py)
- [espresso-compiler-stub/src/com.oracle.truffle.espresso.graal/src/com/oracle/truffle/espresso/graal/DummyEspressoBackend.java](espresso-compiler-stub/src/com.oracle.truffle.espresso.graal/src/com/oracle/truffle/espresso/graal/DummyEspressoBackend.java)
- [espresso-compiler-stub/src/com.oracle.truffle.espresso.graal/src/com/oracle/truffle/espresso/graal/DummyEspressoGraalJVMCICompiler.java](espresso-compiler-stub/src/com.oracle.truffle.espresso.graal/src/com/oracle/truffle/espresso/graal/DummyEspressoGraalJVMCICompiler.java)
- [espresso-compiler-stub/src/com.oracle.truffle.espresso.graal/src/com/oracle/truffle/espresso/graal/DummyForeignCallsProvider.java](espresso-compiler-stub/src/com.oracle.truffle.espresso.graal/src/com/oracle/truffle/espresso/graal/DummyForeignCallsProvider.java)
- [espresso-compiler-stub/src/com.oracle.truffle.espresso.graal/src/com/oracle/truffle/espresso/graal/DummyLoweringProvider.java](espresso-compiler-stub/src/com.oracle.truffle.espresso.graal/src/com/oracle/truffle/espresso/graal/DummyLoweringProvider.java)
- [espresso-compiler-stub/src/com.oracle.truffle.espresso.graal/src/com/oracle/truffle/espresso/graal/DummyPlatformConfigurationProvider.java](espresso-compiler-stub/src/com.oracle.truffle.espresso.graal/src/com/oracle/truffle/espresso/graal/DummyPlatformConfigurationProvider.java)
- [espresso-compiler-stub/src/com.oracle.truffle.espresso.graal/src/com/oracle/truffle/espresso/graal/DummyStampProvider.java](espresso-compiler-stub/src/com.oracle.truffle.espresso.graal/src/com/oracle/truffle/espresso/graal/DummyStampProvider.java)
- [espresso-compiler-stub/src/com.oracle.truffle.espresso.graal/src/com/oracle/truffle/espresso/graal/EspressoGraalRuntime.java](espresso-compiler-stub/src/com.oracle.truffle.espresso.graal/src/com/oracle/truffle/espresso/graal/EspressoGraalRuntime.java)
- [espresso-compiler-stub/src/com.oracle.truffle.espresso.graal/src/com/oracle/truffle/espresso/graal/SuspiciousHostAccessCollector.java](espresso-compiler-stub/src/com.oracle.truffle.espresso.graal/src/com/oracle/truffle/espresso/graal/SuspiciousHostAccessCollector.java)
- [espresso/src/com.oracle.truffle.espresso.jvmci/src/com/oracle/truffle/espresso/jvmci/meta/EspressoResolvedJavaField.java](espresso/src/com.oracle.truffle.espresso.jvmci/src/com/oracle/truffle/espresso/jvmci/meta/EspressoResolvedJavaField.java)
- [espresso/src/com.oracle.truffle.espresso.jvmci/src/com/oracle/truffle/espresso/jvmci/meta/EspressoResolvedJavaRecordComponent.java](espresso/src/com.oracle.truffle.espresso.jvmci/src/com/oracle/truffle/espresso/jvmci/meta/EspressoResolvedJavaRecordComponent.java)
- [substratevm/src/com.oracle.graal.pointsto.standalone.test/src/com/oracle/graal/pointsto/standalone/test/StandaloneAnalysisReportTest.java](substratevm/src/com.oracle.graal.pointsto.standalone.test/src/com/oracle/graal/pointsto/standalone/test/StandaloneAnalysisReportTest.java)
- [substratevm/src/com.oracle.graal.pointsto.standalone/src/com/oracle/graal/pointsto/standalone/PointsToAnalyzer.java](substratevm/src/com.oracle.graal.pointsto.standalone/src/com/oracle/graal/pointsto/standalone/PointsToAnalyzer.java)
- [substratevm/src/com.oracle.graal.pointsto.standalone/src/com/oracle/graal/pointsto/standalone/StandaloneHost.java](substratevm/src/com.oracle.graal.pointsto.standalone/src/com/oracle/graal/pointsto/standalone/StandaloneHost.java)
- [substratevm/src/com.oracle.graal.pointsto.standalone/src/com/oracle/graal/pointsto/standalone/StandaloneObjectScanner.java](substratevm/src/com.oracle.graal.pointsto.standalone/src/com/oracle/graal/pointsto/standalone/StandaloneObjectScanner.java)
- [substratevm/src/com.oracle.graal.pointsto.standalone/src/com/oracle/graal/pointsto/standalone/StandaloneOptions.java](substratevm/src/com.oracle.graal.pointsto.standalone/src/com/oracle/graal/pointsto/standalone/StandaloneOptions.java)
- [substratevm/src/com.oracle.graal.pointsto.standalone/src/com/oracle/graal/pointsto/standalone/StandalonePointsToAnalysis.java](substratevm/src/com.oracle.graal.pointsto.standalone/src/com/oracle/graal/pointsto/standalone/StandalonePointsToAnalysis.java)
- [substratevm/src/com.oracle.graal.pointsto.standalone/src/com/oracle/graal/pointsto/standalone/features/StandaloneAnalysisFeatureImpl.java](substratevm/src/com.oracle.graal.pointsto.standalone/src/com/oracle/graal/pointsto/standalone/features/StandaloneAnalysisFeatureImpl.java)
- [substratevm/src/com.oracle.graal.pointsto.standalone/src/com/oracle/graal/pointsto/standalone/heap/StandaloneImageHeapScanner.java](substratevm/src/com.oracle.graal.pointsto.standalone/src/com/oracle/graal/pointsto/standalone/heap/StandaloneImageHeapScanner.java)
- [substratevm/src/com.oracle.graal.pointsto.standalone/src/com/oracle/graal/pointsto/standalone/meta/StandaloneConstantFieldProvider.java](substratevm/src/com.oracle.graal.pointsto.standalone/src/com/oracle/graal/pointsto/standalone/meta/StandaloneConstantFieldProvider.java)
- [substratevm/src/com.oracle.graal.pointsto.standalone/src/com/oracle/graal/pointsto/standalone/meta/StandaloneConstantReflectionProvider.java](substratevm/src/com.oracle.graal.pointsto.standalone/src/com/oracle/graal/pointsto/standalone/meta/StandaloneConstantReflectionProvider.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/AbstractAnalysisEngine.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/AbstractAnalysisEngine.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/BigBang.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/BigBang.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/ClassInclusionPolicy.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/ClassInclusionPolicy.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/ObjectScanner.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/ObjectScanner.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/PointsToAnalysis.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/PointsToAnalysis.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/ReachabilityAnalysis.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/ReachabilityAnalysis.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/constraints/ShortestInvokeChainPrinter.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/constraints/ShortestInvokeChainPrinter.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/AbstractStaticInvokeTypeFlow.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/AbstractStaticInvokeTypeFlow.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/ArrayElementsTypeFlow.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/ArrayElementsTypeFlow.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/CallSiteSensitiveMethodTypeFlow.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/CallSiteSensitiveMethodTypeFlow.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/CloneTypeFlow.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/CloneTypeFlow.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/ConstantTypeFlow.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/ConstantTypeFlow.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/DynamicNewInstanceTypeFlow.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/DynamicNewInstanceTypeFlow.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/FieldFilterTypeFlow.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/FieldFilterTypeFlow.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/FilterTypeFlow.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/FilterTypeFlow.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/FormalParamTypeFlow.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/FormalParamTypeFlow.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/FormalReceiverTypeFlow.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/FormalReceiverTypeFlow.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/FormalReturnTypeFlow.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/FormalReturnTypeFlow.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/LoadFieldTypeFlow.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/LoadFieldTypeFlow.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/MethodFlowsGraph.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/MethodFlowsGraph.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/MethodFlowsGraphClone.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/MethodFlowsGraphClone.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/MethodTypeFlow.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/MethodTypeFlow.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/MethodTypeFlowBuilder.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/MethodTypeFlowBuilder.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/NewInstanceTypeFlow.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/NewInstanceTypeFlow.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/OffsetLoadTypeFlow.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/OffsetLoadTypeFlow.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/OffsetStoreTypeFlow.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/OffsetStoreTypeFlow.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/SourceTypeFlow.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/SourceTypeFlow.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/StoreFieldTypeFlow.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/StoreFieldTypeFlow.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/TypeFlow.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/TypeFlow.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/HeapSnapshotVerifier.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/HeapSnapshotVerifier.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/HostedValuesProvider.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/HostedValuesProvider.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/ImageHeapScanner.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/heap/ImageHeapScanner.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/InvokeInfo.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/InvokeInfo.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/PointsToAnalysisMethod.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/PointsToAnalysisMethod.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/reports/AnalysisHeapHistogramPrinter.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/reports/AnalysisHeapHistogramPrinter.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/reports/CallTreePrinter.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/reports/CallTreePrinter.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/reports/ObjectTreePrinter.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/reports/ObjectTreePrinter.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/reports/ReportUtils.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/reports/ReportUtils.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/results/ReachabilitySimplifier.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/results/ReachabilitySimplifier.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/results/StrengthenGraphs.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/results/StrengthenGraphs.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/results/TypeFlowSimplifier.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/results/TypeFlowSimplifier.java)
- [substratevm/src/com.oracle.graal.reachability/src/com/oracle/graal/reachability/DirectMethodProcessingHandler.java](substratevm/src/com.oracle.graal.reachability/src/com/oracle/graal/reachability/DirectMethodProcessingHandler.java)
- [substratevm/src/com.oracle.graal.reachability/src/com/oracle/graal/reachability/MethodSummary.java](substratevm/src/com.oracle.graal.reachability/src/com/oracle/graal/reachability/MethodSummary.java)
- [substratevm/src/com.oracle.graal.reachability/src/com/oracle/graal/reachability/MethodSummaryBasedHandler.java](substratevm/src/com.oracle.graal.reachability/src/com/oracle/graal/reachability/MethodSummaryBasedHandler.java)
- [substratevm/src/com.oracle.graal.reachability/src/com/oracle/graal/reachability/ReachabilityAnalysisEngine.java](substratevm/src/com.oracle.graal.reachability/src/com/oracle/graal/reachability/ReachabilityAnalysisEngine.java)
- [substratevm/src/com.oracle.graal.reachability/src/com/oracle/graal/reachability/ReachabilityAnalysisMethod.java](substratevm/src/com.oracle.graal.reachability/src/com/oracle/graal/reachability/ReachabilityAnalysisMethod.java)
- [substratevm/src/com.oracle.graal.reachability/src/com/oracle/graal/reachability/ReachabilityAnalysisType.java](substratevm/src/com.oracle.graal.reachability/src/com/oracle/graal/reachability/ReachabilityAnalysisType.java)
- [substratevm/src/com.oracle.graal.reachability/src/com/oracle/graal/reachability/SimpleInMemoryMethodSummaryProvider.java](substratevm/src/com.oracle.graal.reachability/src/com/oracle/graal/reachability/SimpleInMemoryMethodSummaryProvider.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/darwin/DarwinVMLockSupport.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/darwin/DarwinVMLockSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/StaticFieldsSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/StaticFieldsSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/fieldvaluetransformer/JavaConstantWrapper.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/fieldvaluetransformer/JavaConstantWrapper.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/fieldvaluetransformer/StaticFieldBaseFieldValueTransformer.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/fieldvaluetransformer/StaticFieldBaseFieldValueTransformer.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/meta/SubstrateBasicLoweringProvider.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/meta/SubstrateBasicLoweringProvider.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/phases/SubstrateSafepointInsertionPhase.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/phases/SubstrateSafepointInsertionPhase.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/stackvalue/AbstractStackValueNode.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/stackvalue/AbstractStackValueNode.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/VarHandleSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/VarHandleSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/locks/ClassInstanceReplacer.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/locks/ClassInstanceReplacer.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/nodes/SubstrateMethodCallTargetNode.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/nodes/SubstrateMethodCallTargetNode.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/snippets/SnippetRuntime.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/snippets/SnippetRuntime.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/AbstractImageHeapList.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/AbstractImageHeapList.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/ImageHeapList.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/ImageHeapList.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/ImageHeapMap.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/ImageHeapMap.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/LayeredHostedImageHeapMapCollector.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/LayeredHostedImageHeapMapCollector.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/LayeredImageHeapMap.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/LayeredImageHeapMap.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/LayeredImageHeapMapStore.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/LayeredImageHeapMapStore.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/RuntimeImageHeapList.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/util/RuntimeImageHeapList.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/DynamicAccessDetectionFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/DynamicAccessDetectionFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/DynamicAccessDetectionSupport.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/DynamicAccessDetectionSupport.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/DynamicAccessMethodLookupSupport.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/DynamicAccessMethodLookupSupport.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/HostedStaticFieldSupportFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/HostedStaticFieldSupportFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SubstrateStrengthenGraphs.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SubstrateStrengthenGraphs.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ameta/AnalysisConstantReflectionProvider.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ameta/AnalysisConstantReflectionProvider.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ameta/CustomTypeFieldHandler.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ameta/CustomTypeFieldHandler.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ameta/FieldValueInterceptionSupport.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ameta/FieldValueInterceptionSupport.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ameta/SVMHostedValueProvider.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ameta/SVMHostedValueProvider.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/analysis/Inflation.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/analysis/Inflation.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/analysis/NativeImagePointsToAnalysis.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/analysis/NativeImagePointsToAnalysis.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/analysis/NativeImageReachabilityAnalysisEngine.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/analysis/NativeImageReachabilityAnalysisEngine.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/analysis/flow/SVMMethodTypeFlowBuilder.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/analysis/flow/SVMMethodTypeFlowBuilder.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/AnalysisMethodCalleeWalker.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/AnalysisMethodCalleeWalker.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/RestrictHeapAccessAnnotationChecker.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/RestrictHeapAccessAnnotationChecker.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/RestrictHeapAccessCalleesImpl.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/RestrictHeapAccessCalleesImpl.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/UninterruptibleAnnotationChecker.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/UninterruptibleAnnotationChecker.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/heap/ImageHeapCollectionFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/heap/ImageHeapCollectionFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/heap/ImageHeapCollectionSupport.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/heap/ImageHeapCollectionSupport.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/heap/SVMImageHeapScanner.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/heap/SVMImageHeapScanner.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/heap/SVMImageHeapVerifier.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/heap/SVMImageHeapVerifier.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/VarHandleFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/VarHandleFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedConstantReflectionProvider.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedConstantReflectionProvider.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/phases/DynamicAccessDetectionPhase.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/phases/DynamicAccessDetectionPhase.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/phases/DynamicAccessMarkingPhase.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/phases/DynamicAccessMarkingPhase.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/reflect/StaticFieldValidatorImpl.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/reflect/StaticFieldValidatorImpl.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/substitute/FieldValueTransformation.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/substitute/FieldValueTransformation.java)

</details>



The Points-To Analysis engine, often referred to as **BigBang**, is the core static analysis component of GraalVM Native Image. Its primary purpose is to determine reachability and compute the possible types (points-to sets) for all values in a Java program. This analysis drives the "closed-world" optimization, allowing the compiler to remove unused code and the image generator to include only necessary objects in the initial heap.

## 1. Analysis Architecture and BigBang

The `BigBang` interface serves as the central orchestration point for static analysis, grouping reachability analysis, heap scanning, and type flow propagation [com/oracle/graal/pointsto/BigBang.java:51-61](). The implementation, `PointsToAnalysis`, manages the iterative process of discovering reachable methods and types until a fixed point is reached [com/oracle/graal/pointsto/PointsToAnalysis.java:90-120]().

### Core Analysis Entities

| Class | Role |
| :--- | :--- |
| `BigBang` | Central interface for reachability and heap scanning lifecycle [com/oracle/graal/pointsto/BigBang.java:61](). |
| `AnalysisUniverse` | Stores the global state of discovered types, methods, and fields [com/oracle/graal/pointsto/meta/AnalysisUniverse.java](). |
| `TypeFlow` | Represents a node in the type flow graph, tracking potential `TypeState` [com/oracle/graal/pointsto/flow/TypeFlow.java:52-59](). |
| `TypeState` | An immutable set of `AnalysisType` objects representing the possible types of a flow [com/oracle/graal/pointsto/typestate/TypeState.java](). |

### System Data Flow: From Code to TypeState
The following diagram illustrates how Java bytecode is transformed into a TypeFlow graph to compute reachability.

```mermaid
graph TD
    subgraph "Code Entity Space"
        M["AnalysisMethod"]
        F["AnalysisField"]
        T["AnalysisType"]
    end

    subgraph "BigBang Engine"
        MTFB["MethodTypeFlowBuilder"]
        IHS["ImageHeapScanner"]
        TFG["TypeFlow Graph"]
    end

    M -->|Parses Bytecode| MTFB
    MTFB -->|Generates| TFG
    IHS -->|Scans Static Fields| F
    F -->|Injects Types| TFG
    TFG -->|Fixed Point Iteration| T
    T -->|Marks Reachable| M
```
Sources: [com/oracle/graal/pointsto/BigBang.java:96-103](), [com/oracle/graal/pointsto/flow/MethodTypeFlowBuilder.java:141-160](), [com/oracle/graal/pointsto/heap/ImageHeapScanner.java:71-79]()

## 2. TypeFlow Graph Construction

The analysis builds a directed graph where nodes (`TypeFlow`) represent program locations (parameters, return values, fields, array elements) and edges represent the flow of types between them [com/oracle/graal/pointsto/flow/TypeFlow.java:52-59]().

### MethodTypeFlowBuilder
`MethodTypeFlowBuilder` translates Graal IR (`StructuredGraph`) into `TypeFlow` nodes [com/oracle/graal/pointsto/flow/MethodTypeFlowBuilder.java:141](). It iterates through the nodes of a method's graph and creates corresponding flow entities:
*   **LoadFieldNode**: Creates a `LoadFieldTypeFlow` [com/oracle/graal/pointsto/flow/MethodTypeFlowBuilder.java:134]().
*   **InvokeNode**: Creates an `InvokeTypeFlow`, which handles virtual method dispatch by connecting the receiver's type state to potential call targets [com/oracle/graal/pointsto/flow/MethodTypeFlowBuilder.java:92]().
*   **NewInstanceNode**: Sources a `TypeState` containing the specific allocated type [com/oracle/graal/pointsto/flow/MethodTypeFlowBuilder.java:139]().

### Flow States
A `TypeFlow` transitions through lifecycle states to optimize performance:
1.  **DISABLED**: Initial state; accepts values but does not propagate [com/oracle/graal/pointsto/flow/TypeFlow.java:64-67]().
2.  **ENABLED**: Activated by a predicate (e.g., a method becoming reachable) [com/oracle/graal/pointsto/flow/TypeFlow.java:68-72]().
3.  **ACTIVE**: Propagating types to uses [com/oracle/graal/pointsto/flow/TypeFlow.java:74-77]().
4.  **SATURATED**: When the number of types exceeds a threshold, the flow is simplified to represent "all possible types" to save memory [com/oracle/graal/pointsto/flow/TypeFlow.java:78-83]().

Sources: [com/oracle/graal/pointsto/flow/TypeFlow.java:85-94](), [com/oracle/graal/pointsto/flow/MethodTypeFlowBuilder.java:41-54]()

## 3. ImageHeapScanner and Reachability

Reachability analysis is not limited to code; it also includes objects in the **Image Heap**. The `ImageHeapScanner` identifies objects reachable from static fields or embedded constants in methods [com/oracle/graal/pointsto/heap/ImageHeapScanner.java:71-79]().

### Key Functions
*   **`scanBootImageHeapRoots()`**: Initiates scanning from all static fields marked as read [com/oracle/graal/pointsto/ObjectScanner.java:91-116]().
*   **`onFieldRead(AnalysisField)`**: Triggered when the analysis discovers a field access. If it's a static field, its value is scanned; if instance, all objects of that type are re-scanned [com/oracle/graal/pointsto/heap/ImageHeapScanner.java:140-149]().
*   **`scanEmbeddedRoot(JavaConstant, BytecodePosition)`**: Scans constants found directly in the Graal IR of a method [com/oracle/graal/pointsto/heap/ImageHeapScanner.java:132-138]().

### Object Scanning Logic
```mermaid
sequenceDiagram
    participant BB as BigBang
    participant OS as ObjectScanner
    participant IHS as ImageHeapScanner
    participant AU as AnalysisUniverse

    BB->>OS: scanBootImageHeapRoots()
    OS->>AU: getFields()
    loop For each Static Field
        OS->>IHS: scanStaticFieldRoot(field)
        IHS->>IHS: getOrCreateImageHeapConstant()
        IHS->>BB: onTypeReachable(type)
    end
```
Sources: [com/oracle/graal/pointsto/ObjectScanner.java:103-116](), [com/oracle/graal/pointsto/heap/ImageHeapScanner.java:105-122]()

## 4. Strengthening Graphs

After the points-to analysis reaches a fixed point, the results are used to "strengthen" the Graal IR. `StrengthenGraphs` applies the computed `TypeState` back to the IR nodes as more precise stamps [com/oracle/graal/pointsto/results/StrengthenGraphs.java:86-101]().

This process:
*   **Constant Folds**: Replaces loads from stable static fields with constants [com/oracle/graal/pointsto/results/StrengthenGraphs.java:104-107]().
*   **Devirtualizes Invokes**: Replaces virtual calls with direct calls if the `TypeState` indicates only one possible target [com/oracle/graal/pointsto/results/StrengthenGraphs.java:69-70]().
*   **Prunes Dead Branches**: Uses `IsNullNode` and `InstanceOfNode` results to remove branches that can never be taken [com/oracle/graal/pointsto/results/StrengthenGraphs.java:64-67]().

Sources: [com/oracle/graal/pointsto/results/StrengthenGraphs.java:151-160]()

## 5. Standalone Analysis Mode

The analysis engine can run in a standalone mode via `PointsToAnalyzer`, which is used for analysis outside the standard Native Image build pipeline (e.g., for library analysis or tools) [com/oracle/graal/pointsto/standalone/PointsToAnalyzer.java:95-130]().

### Standalone Components
*   **`StandalonePointsToAnalysis`**: Extension of the base analysis for standalone execution [com/oracle/graal/pointsto/standalone/PointsToAnalyzer.java:130]().
*   **`StandaloneImageHeapScanner`**: Custom scanner for non-SubstrateVM environments [com/oracle/graal/pointsto/standalone/PointsToAnalyzer.java:63]().
*   **`VMAccess`**: Provides the abstraction for accessing the guest VM (e.g., Espresso) [com/oracle/graal/pointsto/standalone/PointsToAnalyzer.java:98-101]().

Sources: [com/oracle/graal/pointsto/standalone/PointsToAnalyzer.java:141-153]()

## 6. Analysis Reports

The engine provides several reporting tools to debug reachability:
*   **`CallTreePrinter`**: Generates a tree showing why a method was included in the image [com/oracle/graal/pointsto/reports/CallTreePrinter.java:77-80]().
*   **`Used Methods/Classes`**: Outputs text or CSV files listing all reachable entities [com/oracle/graal/pointsto/reports/CallTreePrinter.java:93-98]().
*   **`ObjectTreePrinter`**: Traces the path from a root (static field) to a specific object in the heap.

Sources: [com/oracle/graal/pointsto/reports/CallTreePrinter.java:120-147](), [com/oracle/graal/pointsto/reports/ReportUtils.java]()

---

# Page: Native Image Runtime Systems

# Native Image Runtime Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [espresso/src/com.oracle.truffle.espresso.mokapot/include/graal_isolate_dynamic.h](espresso/src/com.oracle.truffle.espresso.mokapot/include/graal_isolate_dynamic.h)
- [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/Isolates.java](sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/Isolates.java)
- [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/ProcessProperties.java](sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/ProcessProperties.java)
- [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/c/function/CEntryPoint.java](sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/c/function/CEntryPoint.java)
- [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/impl/ProcessPropertiesSupport.java](sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/impl/ProcessPropertiesSupport.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AbstractCollectionPolicy.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AbstractCollectionPolicy.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AdaptiveCollectionPolicy.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AdaptiveCollectionPolicy.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AdaptiveCollectionPolicy2.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AdaptiveCollectionPolicy2.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AdaptiveWeightedAverage.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AdaptiveWeightedAverage.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AdaptiveWeightedAverageStruct.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AdaptiveWeightedAverageStruct.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AddressRangeCommittedMemoryProvider.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AddressRangeCommittedMemoryProvider.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AlignedHeapChunk.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AlignedHeapChunk.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/BasicCollectionPolicies.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/BasicCollectionPolicies.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/CollectionPolicy.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/CollectionPolicy.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/DynamicCollectionPolicy.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/DynamicCollectionPolicy.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/GCAccounting.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/GCAccounting.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/GCImpl.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/GCImpl.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/Generation.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/Generation.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/GreyToBlackObjRefVisitor.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/GreyToBlackObjRefVisitor.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HeapChunk.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HeapChunk.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HeapChunkProvider.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HeapChunkProvider.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HeapImpl.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HeapImpl.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HeapParameters.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HeapParameters.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HeapVerifier.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HeapVerifier.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HostedImageHeapChunkWriter.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HostedImageHeapChunkWriter.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/LibGraalCollectionPolicy.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/LibGraalCollectionPolicy.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/LinearLeastSquareFit.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/LinearLeastSquareFit.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/NumberSeq.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/NumberSeq.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/ObjectHeaderImpl.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/ObjectHeaderImpl.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/OldGeneration.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/OldGeneration.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/ProportionateSpacesPolicy.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/ProportionateSpacesPolicy.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/ReciprocalLeastSquareFit.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/ReciprocalLeastSquareFit.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/RuntimeCodeCacheWalker.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/RuntimeCodeCacheWalker.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/RuntimeImageHeapChunkWriter.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/RuntimeImageHeapChunkWriter.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/Space.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/Space.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/StackVerifier.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/StackVerifier.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/ThreadLocalAllocation.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/ThreadLocalAllocation.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/UnalignedHeapChunk.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/UnalignedHeapChunk.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/YoungGeneration.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/YoungGeneration.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/graal/GenScavengeAllocationSnippets.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/graal/GenScavengeAllocationSnippets.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/AlignedChunkRememberedSet.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/AlignedChunkRememberedSet.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/CardTable.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/CardTable.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/CardTableBasedRememberedSet.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/CardTableBasedRememberedSet.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/FirstObjectTable.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/FirstObjectTable.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/NoRememberedSet.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/NoRememberedSet.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/RememberedSet.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/RememberedSet.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/UnalignedChunkRememberedSet.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/UnalignedChunkRememberedSet.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/PosixProcessPropertiesSupport.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/PosixProcessPropertiesSupport.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/PosixSignalHandlerSupport.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/PosixSignalHandlerSupport.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/PosixSubstrateGlobalSigprofHandler.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/PosixSubstrateGlobalSigprofHandler.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/PosixSubstrateSegfaultHandler.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/PosixSubstrateSegfaultHandler.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/PosixSubstrateSigprofHandler.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/PosixSubstrateSigprofHandler.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/PosixSubstrateSigprofHandlerFeature.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/PosixSubstrateSigprofHandlerFeature.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/PosixUtils.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/PosixUtils.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/PosixVirtualMemoryProvider.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/PosixVirtualMemoryProvider.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/Target_java_lang_System_Posix.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/Target_java_lang_System_Posix.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/darwin/DarwinImageHeapProvider.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/darwin/DarwinImageHeapProvider.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/darwin/DarwinSubstitutions.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/darwin/DarwinSubstitutions.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/darwin/DarwinThreadCpuTimeSupport.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/darwin/DarwinThreadCpuTimeSupport.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/Mman.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/Mman.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/PosixDirectives.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/PosixDirectives.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/Pthread.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/Pthread.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/Signal.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/Signal.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/Time.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/Time.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/Unistd.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/Unistd.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/darwin/DarwinPthread.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/darwin/DarwinPthread.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/darwin/DarwinThreadInfo.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/darwin/DarwinThreadInfo.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/darwin/DarwinVirtualMemory.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/darwin/DarwinVirtualMemory.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/linux/LinuxPthread.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/linux/LinuxPthread.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/linux/LinuxTime.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/linux/LinuxTime.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/linux/LinuxImageHeapProvider.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/linux/LinuxImageHeapProvider.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/linux/LinuxLibCHelper.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/linux/LinuxLibCHelper.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/linux/LinuxSubstitutions.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/linux/LinuxSubstitutions.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/linux/LinuxSubstrateSigprofHandler.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/linux/LinuxSubstrateSigprofHandler.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/linux/LinuxThreadCpuTimeSupport.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/linux/LinuxThreadCpuTimeSupport.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/linux/ProcFSSupport.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/linux/ProcFSSupport.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/pthread/PthreadConditionUtils.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/pthread/PthreadConditionUtils.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/thread/PosixPlatformThreads.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/thread/PosixPlatformThreads.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/thread/PosixVMThreads.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/thread/PosixVMThreads.java)
- [substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsImageHeapProvider.java](substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsImageHeapProvider.java)
- [substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsPlatformThreads.java](substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsPlatformThreads.java)
- [substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsProcessPropertiesSupport.java](substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsProcessPropertiesSupport.java)
- [substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsSignalHandlerSupport.java](substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsSignalHandlerSupport.java)
- [substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsSubstrateSegfaultHandler.java](substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsSubstrateSegfaultHandler.java)
- [substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsThreadCpuTimeSupport.java](substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsThreadCpuTimeSupport.java)
- [substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsUtils.java](substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsUtils.java)
- [substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsVMThreads.java](substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsVMThreads.java)
- [substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsVirtualMemoryProvider.java](substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsVirtualMemoryProvider.java)
- [substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/headers/ErrHandlingAPI.java](substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/headers/ErrHandlingAPI.java)
- [substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/headers/FileAPI.java](substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/headers/FileAPI.java)
- [substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/headers/MemoryAPI.java](substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/headers/MemoryAPI.java)
- [substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/headers/Process.java](substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/headers/Process.java)
- [substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/headers/WinBase.java](substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/headers/WinBase.java)
- [substratevm/src/com.oracle.svm.core/headers/graal_isolate.preamble](substratevm/src/com.oracle.svm.core/headers/graal_isolate.preamble)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/Isolates.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/Isolates.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/JavaMainWrapper.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/JavaMainWrapper.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/JavaMemoryUtil.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/JavaMemoryUtil.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/SubstrateSegfaultHandler.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/SubstrateSegfaultHandler.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/UnmanagedMemoryUtil.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/UnmanagedMemoryUtil.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/c/NonmovableArrays.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/c/NonmovableArrays.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/c/UnmanagedPrimitiveArray.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/c/UnmanagedPrimitiveArray.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/c/UnmanagedPrimitiveArrays.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/c/UnmanagedPrimitiveArrays.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/c/function/IsolateSupportImpl.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/c/function/IsolateSupportImpl.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/CodeInfo.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/CodeInfo.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/CodeInfoAccess.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/CodeInfoAccess.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/CodeInfoDecoder.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/CodeInfoDecoder.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/CodeInfoEncoder.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/CodeInfoEncoder.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/CodeInfoImpl.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/CodeInfoImpl.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/CodeInfoTable.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/CodeInfoTable.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/FrameInfoDecoder.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/FrameInfoDecoder.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/FrameInfoEncoder.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/FrameInfoEncoder.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/FrameInfoQueryResult.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/FrameInfoQueryResult.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/ImageCodeInfo.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/ImageCodeInfo.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/RuntimeCodeCache.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/RuntimeCodeCache.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/RuntimeCodeInfoAccess.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/RuntimeCodeInfoAccess.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/RuntimeCodeInfoHistory.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/RuntimeCodeInfoHistory.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/RuntimeCodeInfoMemory.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/RuntimeCodeInfoMemory.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/jdk/SubstrateObjectCloneSnippets.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/jdk/SubstrateObjectCloneSnippets.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/CEntryPointSnippets.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/CEntryPointSnippets.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/SubstrateAllocationSnippets.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/SubstrateAllocationSnippets.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/heap/GC.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/heap/GC.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/heap/Heap.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/heap/Heap.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/heap/ObjectHeader.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/heap/ObjectHeader.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/heap/RuntimeCodeCacheCleaner.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/heap/RuntimeCodeCacheCleaner.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/LayoutEncoding.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/LayoutEncoding.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/identityhashcode/IdentityHashCodeSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/identityhashcode/IdentityHashCodeSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/identityhashcode/SubstrateIdentityHashCodeNode.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/identityhashcode/SubstrateIdentityHashCodeNode.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/identityhashcode/SubstrateIdentityHashCodeSnippets.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/identityhashcode/SubstrateIdentityHashCodeSnippets.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/imagelayer/ImageLayerSection.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/imagelayer/ImageLayerSection.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/SignalHandlerSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/SignalHandlerSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/management/SubstrateThreadMXBean.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/management/SubstrateThreadMXBean.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrBuffer.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrBuffer.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrBufferAccess.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrBufferAccess.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrBufferList.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrBufferList.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrBufferNode.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrBufferNode.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrBufferNodeAccess.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrBufferNodeAccess.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrChunkWriter.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrChunkWriter.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrEvent.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrEvent.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrGlobalMemory.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrGlobalMemory.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrMethodRepository.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrMethodRepository.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrNativeEventWriter.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrNativeEventWriter.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrOptions.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrOptions.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrRecorderThread.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrRecorderThread.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrStackTraceRepository.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrStackTraceRepository.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrSymbolRepository.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrSymbolRepository.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrThreadLocal.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrThreadLocal.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrThreadRepository.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrThreadRepository.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrTypeRepository.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrTypeRepository.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/SubstrateJVM.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/SubstrateJVM.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/Target_jdk_jfr_internal_JVM.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/Target_jdk_jfr_internal_JVM.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/events/JavaMonitorEnterEvent.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/events/JavaMonitorEnterEvent.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/events/JavaMonitorInflateEvent.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/events/JavaMonitorInflateEvent.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/events/JavaMonitorWaitEvent.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/events/JavaMonitorWaitEvent.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/events/ThreadParkEvent.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/events/ThreadParkEvent.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/locks/VMLockSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/locks/VMLockSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/monitor/JavaMonitor.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/monitor/JavaMonitor.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/monitor/JavaMonitorQueuedSynchronizer.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/monitor/JavaMonitorQueuedSynchronizer.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/monitor/MonitorSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/monitor/MonitorSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/monitor/MultiThreadedMonitorSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/monitor/MultiThreadedMonitorSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/os/AbstractCommittedMemoryProvider.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/os/AbstractCommittedMemoryProvider.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/os/AbstractCopyingImageHeapProvider.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/os/AbstractCopyingImageHeapProvider.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/os/AbstractImageHeapProvider.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/os/AbstractImageHeapProvider.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/os/ChunkBasedCommittedMemoryProvider.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/os/ChunkBasedCommittedMemoryProvider.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/os/CommittedMemoryProvider.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/os/CommittedMemoryProvider.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/os/CopyingImageHeapProvider.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/os/CopyingImageHeapProvider.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/os/ImageHeapProvider.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/os/ImageHeapProvider.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/os/ImageHeapProviderFeature.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/os/ImageHeapProviderFeature.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/os/MemoryProtectionProvider.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/os/MemoryProtectionProvider.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/os/OSCommittedMemoryProvider.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/os/OSCommittedMemoryProvider.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/os/VirtualMemoryProvider.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/os/VirtualMemoryProvider.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/sampler/SamplerBuffersAccess.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/sampler/SamplerBuffersAccess.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/sampler/SamplerSampleWriter.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/sampler/SamplerSampleWriter.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/sampler/SubstrateSigprofHandler.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/sampler/SubstrateSigprofHandler.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/stack/ThreadStackPrinter.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/stack/ThreadStackPrinter.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/JavaThreads.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/JavaThreads.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/JavaVMOperation.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/JavaVMOperation.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/NativeVMOperation.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/NativeVMOperation.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/NativeVMOperationData.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/NativeVMOperationData.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/Parker.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/Parker.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/PlatformThreads.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/PlatformThreads.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/Safepoint.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/Safepoint.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/Target_java_lang_Thread.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/Target_java_lang_Thread.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/Target_java_lang_VirtualThread.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/Target_java_lang_VirtualThread.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/Target_jdk_internal_misc_Unsafe_JavaThreads.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/Target_jdk_internal_misc_Unsafe_JavaThreads.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/ThreadCpuTimeSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/ThreadCpuTimeSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/ThreadData.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/ThreadData.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/ThreadingSupportImpl.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/ThreadingSupportImpl.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/VMOperation.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/VMOperation.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/VMOperationControl.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/VMOperationControl.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/VMThreads.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/VMThreads.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/isolated/IsolatedGraalUtils.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/isolated/IsolatedGraalUtils.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/meta/RuntimeCodeInstaller.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/meta/RuntimeCodeInstaller.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CEntryPointData.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CEntryPointData.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CEntryPointGuestValue.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CEntryPointGuestValue.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CEntryPointOptionsGuestValue.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CEntryPointOptionsGuestValue.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/ImageLayerSectionFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/ImageLayerSectionFeature.java)
- [substratevm/src/com.oracle.svm.native.libchelper/src/getThreadId.c](substratevm/src/com.oracle.svm.native.libchelper/src/getThreadId.c)
- [substratevm/src/com.oracle.svm.native.libchelper/src/getThreadUserTime.c](substratevm/src/com.oracle.svm.native.libchelper/src/getThreadUserTime.c)
- [substratevm/src/com.oracle.svm.test/src/com/oracle/svm/test/ProcessPropertiesTest.java](substratevm/src/com.oracle.svm.test/src/com/oracle/svm/test/ProcessPropertiesTest.java)
- [substratevm/src/com.oracle.svm.test/src/com/oracle/svm/test/jfr/TestOmitInternalParkEvents.java](substratevm/src/com.oracle.svm.test/src/com/oracle/svm/test/jfr/TestOmitInternalParkEvents.java)
- [web-image/src/com.oracle.svm.webimage/src/com/oracle/svm/webimage/posix/WebImageProcessPropertiesSupport.java](web-image/src/com.oracle.svm.webimage/src/com/oracle/svm/webimage/posix/WebImageProcessPropertiesSupport.java)

</details>



Native Image provides a comprehensive runtime environment, known as **SubstrateVM**, which implements the necessary low-level services for Java execution without a traditional JVM. These systems include a generational garbage collector, a threading model supporting both platform and virtual threads, safepoint synchronization, and specialized implementations for monitors and signal handling.

## Garbage Collection: Generational Scavenge

The default garbage collector in SubstrateVM is a generational, partially concurrent collector implemented in the `com.oracle.svm.core.genscavenge` package. It divides the heap into a **Young Generation** for new allocations and an **Old Generation** for long-lived objects.

### Heap Structure and Allocation
The heap is composed of `HeapChunk` units, which are further categorized into `AlignedHeapChunk` (for small objects) and `UnalignedHeapChunk` (for large objects) [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HeapImpl.java:108-115](). 
*   **Young Generation**: Uses a scavenging (copying) approach. It consists of an "Eden" space and survivor spaces [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/YoungGeneration.java]().
*   **Old Generation**: Can be configured as either a `CopyingOldGeneration` or a `CompactingOldGeneration` [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HeapImpl.java:131-132]().
*   **Thread Local Allocation**: To reduce contention, threads allocate small objects into Thread Local Allocation Buffers (TLABs) via `ThreadLocalAllocation` [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/ThreadLocalAllocation.java]().

### GC Execution Flow
GC cycles are triggered when a TLAB cannot be refilled or a large allocation fails. The process is orchestrated by `GCImpl` and executed as a `VMOperation` [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/GCImpl.java:138-143]().

| Phase | Description | Key Entities |
| :--- | :--- | :--- |
| **Preparation** | Suspends all threads at a safepoint and verifies heap consistency. | `Safepoint`, `HeapVerifier` |
| **Root Scanning** | Identifies live objects from stacks, static fields, and JNI handles. | `JavaStackWalker`, `GreyToBlackObjRefVisitor` |
| **Scavenge** | Copies live objects from Young to Old or Survivor spaces. | `Space`, `GreyToBlackObjectVisitor` |
| **Reference Processing** | Handles `Soft`, `Weak`, and `Phantom` references. | `ReferenceHandler`, `ReferenceHandlerThread` |

**Sources:** [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/GCImpl.java:125-145](), [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HeapImpl.java:102-120]()

## Threading Model and Safepoints

SubstrateVM supports a unified threading model that bridges Java `Thread` objects with low-level `IsolateThread` pointers used by the C-based runtime.

### Platform and Virtual Threads
*   **Platform Threads**: Map 1:1 to OS threads. Managed by `PlatformThreads` [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/PlatformThreads.java:114]().
*   **Virtual Threads**: Lightweight threads (Project Loom) that are mounted onto platform "carrier" threads [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/JavaThreads.java:70-77]().
*   **IsolateThread**: A `word`-sized pointer to the internal representation of a thread's state, including its stack boundaries and thread-local storage [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/VMThreads.java:136-140]().

### Safepoint Mechanism
Safepoints are used to bring the VM to a consistent state for global operations like GC or thread dumping.

**Safepoint State Machine Diagram**
```mermaid
graph TD
    subgraph "Safepoint States"
        NOT_AT_SAFEPOINT["NOT_AT_SAFEPOINT (0)"]
        SYNCHRONIZING["SYNCHRONIZING (1)"]
        AT_SAFEPOINT["AT_SAFEPOINT (2)"]
    end

    NOT_AT_SAFEPOINT -- "VMOperation requested" --> SYNCHRONIZING
    SYNCHRONIZING -- "All threads reach slowpath/native" --> AT_SAFEPOINT
    AT_SAFEPOINT -- "VMOperation complete" --> NOT_AT_SAFEPOINT

    subgraph "Thread Behavior"
        T_JAVA["In Java: Checks SafepointCheckCounter"]
        T_NATIVE["In Native: Blocked on return"]
    end

    SYNCHRONIZING -.-> T_JAVA
    SYNCHRONIZING -.-> T_NATIVE
```
**Sources:** [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/Safepoint.java:89-105](), [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/VMThreads.java:107-114]()

## Synchronization and Monitors

Native Image implements Java monitors (the `synchronized` keyword) using a specialized `MonitorSupport` system.

### JavaMonitor Implementation
Because object headers in Native Image are compact, they do not always have space for a monitor pointer. 
1.  **Monitor Slots**: Most classes have a dedicated field injected during image building to store a `JavaMonitor` [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/monitor/MultiThreadedMonitorSupport.java:69-73]().
2.  **Additional Monitors**: For types that cannot have slots (like `String` or arrays), monitors are stored in a global `WeakIdentityHashMap` called `additionalMonitors` [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/monitor/MultiThreadedMonitorSupport.java:81-85]().
3.  **Inflation**: When contention occurs, a monitor is "inflated" and a `JavaMonitor` object is allocated to manage the wait queue via `JavaMonitorQueuedSynchronizer` [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/monitor/JavaMonitorQueuedSynchronizer.java]().

**Sources:** [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/monitor/MultiThreadedMonitorSupport.java:102-115](), [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/monitor/JavaMonitor.java]()

## JFR: JDK Flight Recorder

SubstrateVM provides a native implementation of JFR, allowing for low-overhead profiling of AOT-compiled binaries.

### Infrastructure
*   **SubstrateJVM**: The central manager that implements the `jdk.jfr.internal.JVM` interface [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/SubstrateJVM.java:86]().
*   **Repositories**: Metadata and data are managed in specialized repositories for symbols, types, stack traces, and threads [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/SubstrateJVM.java:93-98]().
*   **Buffers**: Each thread maintains a `javaBuffer` for Java-level events and a `nativeBuffer` for VM-level events (like GC) to prevent recursive event emission [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrThreadLocal.java:63-76]().

**JFR Data Flow Diagram**
```mermaid
flowchart LR
    subgraph "Thread Local Context"
        E_JAVA["Java Event"] -- "EventWriter" --> BUF_JAVA["JfrBuffer (Java)"]
        E_VM["VM Event (GC/Alloc)"] -- "NativeEventWriter" --> BUF_NATIVE["JfrBuffer (Native)"]
    end

    BUF_JAVA -- "Retire/Flush" --> GLOBAL_MEM["JfrGlobalMemory"]
    BUF_NATIVE -- "Flush" --> GLOBAL_MEM

    GLOBAL_MEM --> REC_THREAD["JfrRecorderThread"]
    REC_THREAD --> CHUNK_WRITER["JfrChunkFileWriter"]
    CHUNK_WRITER --> DISK[".jfr File"]

    subgraph "Metadata Repositories"
        REPO_ST["JfrStackTraceRepository"]
        REPO_TH["JfrThreadRepository"]
    end

    REC_THREAD -.-> REPO_ST
    REC_THREAD -.-> REPO_TH
```
**Sources:** [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/SubstrateJVM.java:126-152](), [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrThreadLocal.java:84-97]()

## Code Metadata and Frame Encoding

To support stack walking, exception handling, and GC root scanning, the runtime maintains extensive metadata about the compiled code.

### Code Info Tables
The `CodeInfoTable` serves as a lookup mechanism to map an instruction pointer (IP) to metadata.
*   **ImageCodeInfo**: Contains metadata for code compiled during image generation [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/ImageCodeInfo.java]().
*   **RuntimeCodeInfo**: Manages metadata for code compiled at runtime (e.g., via the Ristretto interpreter or JIT) [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/RuntimeCodeInfoMemory.java]().

### Frame Encoding
`FrameInfoEncoder` and `CodeReferenceMapDecoder` are used to compress and retrieve information about stack frames. This includes:
*   **Reference Maps**: Identifying which stack slots contain object references for the GC [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/heap/CodeReferenceMapDecoder.java]().
*   **Frame Info**: Mapping the current IP to a Java method and bytecode index (BCI) [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/FrameInfoEncoder.java]().

**Sources:** [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/CodeInfoTable.java](), [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/CodeInfoAccess.java:54-58]()

## Signal Handling and OS Integration

SubstrateVM interacts directly with OS signals to handle hardware exceptions and platform-specific events.

*   **Segfault Handling**: `SubstrateSegfaultHandler` catches null pointer accesses (via `SIGSEGV` or `SIGBUS`) and translates them into Java `NullPointerException` [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/SubstrateSegfaultHandler.java]().
*   **Signal Dispatch**: `SignalHandlerSupport` manages the registration of Java-level signal handlers [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/SignalHandlerSupport.java]().
*   **Platform Specifics**: Platform-specific logic (e.g., POSIX thread creation or Windows memory mapping) is abstracted in classes like `PosixPlatformThreads` and `LinuxImageHeapProvider` [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/thread/PosixPlatformThreads.java](), [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/linux/LinuxImageHeapProvider.java]().

**Sources:** [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/CEntryPointSnippets.java:65-69](), [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/thread/PlatformThreads.java:124-130]()

---

# Page: Native Image JDK Integration and Substitutions

# Native Image JDK Integration and Substitutions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/core/test/VolatileAccessReadEliminationTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/core/test/VolatileAccessReadEliminationTest.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/replacements/nodes/MethodHandleWithExceptionNode.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/replacements/nodes/MethodHandleWithExceptionNode.java)
- [docs/reference-manual/native-image/CertificateManagement.md](docs/reference-manual/native-image/CertificateManagement.md)
- [docs/reference-manual/native-image/ForeignInterface.md](docs/reference-manual/native-image/ForeignInterface.md)
- [docs/reference-manual/native-image/assets/embedded-resources-schema-v1.0.0.json](docs/reference-manual/native-image/assets/embedded-resources-schema-v1.0.0.json)
- [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/ImageInfo.java](sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/ImageInfo.java)
- [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/RuntimeOptions.java](sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/RuntimeOptions.java)
- [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/hosted/RuntimeClassInitialization.java](sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/hosted/RuntimeClassInitialization.java)
- [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/hosted/RuntimeForeignAccess.java](sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/hosted/RuntimeForeignAccess.java)
- [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/hosted/RuntimeResourceAccess.java](sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/hosted/RuntimeResourceAccess.java)
- [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/impl/RuntimeForeignAccessSupport.java](sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/impl/RuntimeForeignAccessSupport.java)
- [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/impl/RuntimeOptionsSupport.java](sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/impl/RuntimeOptionsSupport.java)
- [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/impl/RuntimeResourceSupport.java](sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/impl/RuntimeResourceSupport.java)
- [substratevm/AGENTS.md](substratevm/AGENTS.md)
- [substratevm/src/com.oracle.svm.agent/src/com/oracle/svm/agent/BreakpointInterceptor.java](substratevm/src/com.oracle.svm.agent/src/com/oracle/svm/agent/BreakpointInterceptor.java)
- [substratevm/src/com.oracle.svm.agent/src/com/oracle/svm/agent/JniCallInterceptor.java](substratevm/src/com.oracle.svm.agent/src/com/oracle/svm/agent/JniCallInterceptor.java)
- [substratevm/src/com.oracle.svm.agent/src/com/oracle/svm/agent/NativeImageAgent.java](substratevm/src/com.oracle.svm.agent/src/com/oracle/svm/agent/NativeImageAgent.java)
- [substratevm/src/com.oracle.svm.agent/src/com/oracle/svm/agent/NativeImageAgentJNIHandleSet.java](substratevm/src/com.oracle.svm.agent/src/com/oracle/svm/agent/NativeImageAgentJNIHandleSet.java)
- [substratevm/src/com.oracle.svm.agent/src/com/oracle/svm/agent/tracing/core/Tracer.java](substratevm/src/com.oracle.svm.agent/src/com/oracle/svm/agent/tracing/core/Tracer.java)
- [substratevm/src/com.oracle.svm.configure.test/src/com/oracle/svm/configure/test/config/OmitPreviousConfigTests.java](substratevm/src/com.oracle.svm.configure.test/src/com/oracle/svm/configure/test/config/OmitPreviousConfigTests.java)
- [substratevm/src/com.oracle.svm.configure.test/src/com/oracle/svm/configure/test/config/ResourceConfigurationTest.java](substratevm/src/com.oracle.svm.configure.test/src/com/oracle/svm/configure/test/config/ResourceConfigurationTest.java)
- [substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/ConfigurationBase.java](substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/ConfigurationBase.java)
- [substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/ConfigurationTool.java](substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/ConfigurationTool.java)
- [substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/config/ConfigurationSet.java](substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/config/ConfigurationSet.java)
- [substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/config/ConfigurationType.java](substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/config/ConfigurationType.java)
- [substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/config/FieldInfo.java](substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/config/FieldInfo.java)
- [substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/config/ParserConfigurationAdapter.java](substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/config/ParserConfigurationAdapter.java)
- [substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/config/PredefinedClassesConfiguration.java](substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/config/PredefinedClassesConfiguration.java)
- [substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/config/ProxyConfiguration.java](substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/config/ProxyConfiguration.java)
- [substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/config/ResourceConfiguration.java](substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/config/ResourceConfiguration.java)
- [substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/config/SerializationConfiguration.java](substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/config/SerializationConfiguration.java)
- [substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/config/TypeConfiguration.java](substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/config/TypeConfiguration.java)
- [substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/filters/ComplexFilter.java](substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/filters/ComplexFilter.java)
- [substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/filters/ConfigurationFilter.java](substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/filters/ConfigurationFilter.java)
- [substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/filters/FilterConfigurationParser.java](substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/filters/FilterConfigurationParser.java)
- [substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/filters/ModuleFilterTools.java](substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/filters/ModuleFilterTools.java)
- [substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/filters/RegexFilter.java](substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/filters/RegexFilter.java)
- [substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/trace/AccessAdvisor.java](substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/trace/AccessAdvisor.java)
- [substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/trace/JniProcessor.java](substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/trace/JniProcessor.java)
- [substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/trace/ReflectionProcessor.java](substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/trace/ReflectionProcessor.java)
- [substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/trace/SerializationProcessor.java](substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/trace/SerializationProcessor.java)
- [substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/trace/TraceProcessor.java](substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/trace/TraceProcessor.java)
- [substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/AbiUtils.java](substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/AbiUtils.java)
- [substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/DowncallStubsHolder.java](substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/DowncallStubsHolder.java)
- [substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/ForeignAPIPredicates.java](substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/ForeignAPIPredicates.java)
- [substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/ForeignFunctionsRuntime.java](substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/ForeignFunctionsRuntime.java)
- [substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/JavaEntryPointInfo.java](substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/JavaEntryPointInfo.java)
- [substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/NativeEntryPointHelper.java](substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/NativeEntryPointHelper.java)
- [substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/NativeEntryPointInfo.java](substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/NativeEntryPointInfo.java)
- [substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/SubstrateForeignUtil.java](substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/SubstrateForeignUtil.java)
- [substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/Target_java_lang_foreign_SymbolLookup.java](substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/Target_java_lang_foreign_SymbolLookup.java)
- [substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/Target_jdk_internal_foreign_SystemLookup.java](substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/Target_jdk_internal_foreign_SystemLookup.java)
- [substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/Target_jdk_internal_foreign_Utils_BaseAndScale.java](substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/Target_jdk_internal_foreign_Utils_BaseAndScale.java)
- [substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/Target_jdk_internal_foreign_abi_AbstractLinker.java](substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/Target_jdk_internal_foreign_abi_AbstractLinker.java)
- [substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/Target_jdk_internal_foreign_abi_NativeEntryPoint.java](substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/Target_jdk_internal_foreign_abi_NativeEntryPoint.java)
- [substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/Target_jdk_internal_foreign_abi_SharedUtils.java](substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/Target_jdk_internal_foreign_abi_SharedUtils.java)
- [substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/Target_jdk_internal_foreign_abi_UpcallLinker.java](substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/Target_jdk_internal_foreign_abi_UpcallLinker.java)
- [substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/Target_jdk_internal_foreign_abi_UpcallStubs.java](substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/Target_jdk_internal_foreign_abi_UpcallStubs.java)
- [substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/Target_jdk_internal_misc_ScopedMemoryAccess.java](substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/Target_jdk_internal_misc_ScopedMemoryAccess.java)
- [substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/UpcallStubsHolder.java](substratevm/src/com.oracle.svm.core.foreign/src/com/oracle/svm/core/foreign/UpcallStubsHolder.java)
- [substratevm/src/com.oracle.svm.core.graal.aarch64/src/com/oracle/svm/core/graal/aarch64/SubstrateAArch64RegisterConfig.java](substratevm/src/com.oracle.svm.core.graal.aarch64/src/com/oracle/svm/core/graal/aarch64/SubstrateAArch64RegisterConfig.java)
- [substratevm/src/com.oracle.svm.core.graal.amd64/src/com/oracle/svm/core/graal/amd64/SubstrateAMD64RegisterConfig.java](substratevm/src/com.oracle.svm.core.graal.amd64/src/com/oracle/svm/core/graal/amd64/SubstrateAMD64RegisterConfig.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/PosixNativeLibraryFeature.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/PosixNativeLibraryFeature.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/PosixSystemPropertiesSupport.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/PosixSystemPropertiesSupport.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/darwin/DarwinSystemPropertiesSupport.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/darwin/DarwinSystemPropertiesSupport.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/Pwd.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/Pwd.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/Utsname.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/Utsname.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/darwin/Foundation.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/headers/darwin/Foundation.java)
- [substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/linux/LinuxSystemPropertiesSupport.java](substratevm/src/com.oracle.svm.core.posix/src/com/oracle/svm/core/posix/linux/LinuxSystemPropertiesSupport.java)
- [substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsJavaNIOSubstitutions.java](substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsJavaNIOSubstitutions.java)
- [substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsSystemPropertiesSupport.java](substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsSystemPropertiesSupport.java)
- [substratevm/src/com.oracle.svm.core/.checkstyle_checks.xml](substratevm/src/com.oracle.svm.core/.checkstyle_checks.xml)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/ClassLoaderSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/ClassLoaderSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/FutureDefaultsOptions.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/FutureDefaultsOptions.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/PreMainSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/PreMainSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/UninterruptibleAnnotationUtils.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/UninterruptibleAnnotationUtils.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/RuntimeMetadataDecoderImpl.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/RuntimeMetadataDecoderImpl.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/container/ContainerLibrary.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/container/ContainerLibrary.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/debug/SubstrateDebugInfoProvider.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/debug/SubstrateDebugInfoProvider.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/doc-files/FutureDefaultsHelp.txt](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/doc-files/FutureDefaultsHelp.txt)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/code/AssignedLocation.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/code/AssignedLocation.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/code/CustomCallingConventionMethod.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/code/CustomCallingConventionMethod.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/code/SubstrateCallingConventionKind.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/code/SubstrateCallingConventionKind.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/code/SubstrateCallingConventionType.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/code/SubstrateCallingConventionType.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/meta/KnownOffsets.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/meta/KnownOffsets.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/OpenTypeWorldDispatchTableSnippets.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/OpenTypeWorldDispatchTableSnippets.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/OpenTypeWorldSnippets.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/OpenTypeWorldSnippets.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/stackvalue/StackValueSnippets.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/stackvalue/StackValueSnippets.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/heap/Target_jdk_internal_ref_Cleaner.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/heap/Target_jdk_internal_ref_Cleaner.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/ConstantPoolProvider.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/ConstantPoolProvider.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/DynamicHubUtils.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/DynamicHubUtils.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/PredefinedClassesSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/PredefinedClassesSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/RuntimeClassLoading.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/RuntimeClassLoading.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/registry/BootClassRegistry.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/registry/BootClassRegistry.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/registry/ClassRegistries.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/registry/ClassRegistries.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/registry/TypeIDs.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/registry/TypeIDs.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/image/DisallowedImageHeapObjects.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/image/DisallowedImageHeapObjects.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/imagelayer/BuildingInitialLayerPredicate.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/imagelayer/BuildingInitialLayerPredicate.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/invoke/MethodHandleUtils.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/invoke/MethodHandleUtils.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/BootLoaderClassPathSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/BootLoaderClassPathSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/ClassValueSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/ClassValueSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/ForeignDisabledSubstitutions.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/ForeignDisabledSubstitutions.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/JNIPlatformNativeLibrarySupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/JNIPlatformNativeLibrarySupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/JNIRegistrationUtil.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/JNIRegistrationUtil.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/JRTSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/JRTSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/JavaIOSubstitutions.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/JavaIOSubstitutions.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/JavaLangReflectSubstitutions.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/JavaLangReflectSubstitutions.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/JavaLangSubstitutions.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/JavaLangSubstitutions.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/JavaNetSubstitutions.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/JavaNetSubstitutions.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/LayeredModuleSingleton.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/LayeredModuleSingleton.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/NativeLibraries.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/NativeLibraries.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/NativeLibrarySupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/NativeLibrarySupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/PlatformNativeLibrarySupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/PlatformNativeLibrarySupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/RecomputedFields.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/RecomputedFields.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Resources.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Resources.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/ResourcesHelper.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/ResourcesHelper.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/RuntimeBootModuleLayerSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/RuntimeBootModuleLayerSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/RuntimeModuleSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/RuntimeModuleSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/SecurityProvidersSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/SecurityProvidersSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/SecuritySubstitutions.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/SecuritySubstitutions.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/ServiceCatalogSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/ServiceCatalogSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/SunMiscSubstitutions.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/SunMiscSubstitutions.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/SystemPropertiesSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/SystemPropertiesSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_java_lang_ClassLoader.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_java_lang_ClassLoader.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_java_lang_Module.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_java_lang_Module.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_java_lang_ModuleLayer.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_java_lang_ModuleLayer.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_java_lang_Package.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_java_lang_Package.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_java_net_URLClassLoader.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_java_net_URLClassLoader.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_java_nio_Buffer.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_java_nio_Buffer.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_java_nio_DirectByteBuffer.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_java_nio_DirectByteBuffer.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_java_util_ServiceLoader.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_java_util_ServiceLoader.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_java_util_concurrent_CompletableFuture.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_java_util_concurrent_CompletableFuture.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_jdk_internal_loader_BuiltinClassLoader.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_jdk_internal_loader_BuiltinClassLoader.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_jdk_internal_loader_Loader.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_jdk_internal_loader_Loader.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_jdk_internal_module_DefaultRoots.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_jdk_internal_module_DefaultRoots.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_jdk_internal_module_ModuleBootstrap.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_jdk_internal_module_ModuleBootstrap.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_jdk_internal_reflect_Reflection.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_jdk_internal_reflect_Reflection.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_jdk_internal_util_Exceptions.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_jdk_internal_util_Exceptions.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_jdk_internal_util_StaticProperty.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_jdk_internal_util_StaticProperty.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_sun_security_ssl_TrustStoreManager.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_sun_security_ssl_TrustStoreManager.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/localization/BundleContentSubstitutedLocalizationSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/localization/BundleContentSubstitutedLocalizationSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/localization/LocalizationSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/localization/LocalizationSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/localization/substitutions/Target_sun_util_locale_provider_LocaleServiceProviderPool.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/localization/substitutions/Target_sun_util_locale_provider_LocaleServiceProviderPool.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/localization/substitutions/modes/SubstituteLoadLookup.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/localization/substitutions/modes/SubstituteLoadLookup.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/proxy/DynamicProxyRegistry.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/proxy/DynamicProxyRegistry.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/proxy/ProxySubstitutions.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/proxy/ProxySubstitutions.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/resources/NativeImageResourceDirectoryStream.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/resources/NativeImageResourceDirectoryStream.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/resources/NativeImageResourceFileSystem.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/resources/NativeImageResourceFileSystem.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/resources/NativeImageResourceFileSystemUtil.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/resources/NativeImageResourceFileSystemUtil.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/resources/NativeImageResourcePath.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/resources/NativeImageResourcePath.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/resources/ResourceStorageEntry.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/resources/ResourceStorageEntry.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/resources/ResourceStorageEntryBase.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/resources/ResourceStorageEntryBase.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/resources/ResourceURLConnection.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/resources/ResourceURLConnection.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/runtimeinit/SecuritySubstitutionRuntimeInit.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/runtimeinit/SecuritySubstitutionRuntimeInit.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jni/access/JNIAccessibleClass.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jni/access/JNIAccessibleClass.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jni/access/JNIAccessibleField.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jni/access/JNIAccessibleField.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jni/access/JNIAccessibleMember.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jni/access/JNIAccessibleMember.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jni/access/JNIAccessibleMethod.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jni/access/JNIAccessibleMethod.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jni/access/JNIAccessibleMethodDescriptor.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jni/access/JNIAccessibleMethodDescriptor.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jni/access/JNIReflectionDictionary.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jni/access/JNIReflectionDictionary.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jni/access/PreservableJNIElement.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jni/access/PreservableJNIElement.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/libjvm/LibJVMEntryPoints.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/libjvm/LibJVMEntryPoints.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/libjvm/LibJVMMainMethodWrappers.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/libjvm/LibJVMMainMethodWrappers.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/libjvm/LibJVMSubstitutions.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/libjvm/LibJVMSubstitutions.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/meta/SharedType.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/meta/SharedType.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/metadata/MetadataTracer.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/metadata/MetadataTracer.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/methodhandles/Target_java_lang_invoke_MethodHandles_Lookup.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/methodhandles/Target_java_lang_invoke_MethodHandles_Lookup.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/option/RuntimeOptionKey.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/option/RuntimeOptionKey.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/option/RuntimeOptionParser.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/option/RuntimeOptionParser.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/option/RuntimeOptionValues.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/option/RuntimeOptionValues.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/option/XOptions.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/option/XOptions.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/properties/RuntimeSystemPropertyParser.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/properties/RuntimeSystemPropertyParser.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/reflect/RuntimeMetadataDecoder.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/reflect/RuntimeMetadataDecoder.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/reflect/proxy/DynamicProxySupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/reflect/proxy/DynamicProxySupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/reflect/serialize/SerializationSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/reflect/serialize/SerializationSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/reflect/target/ExecutableAccessorComputer.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/reflect/target/ExecutableAccessorComputer.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/reflect/target/ReflectionSubstitutionSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/reflect/target/ReflectionSubstitutionSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/reflect/target/Target_jdk_internal_reflect_ConstantPool.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/reflect/target/Target_jdk_internal_reflect_ConstantPool.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/reflect/target/Target_sun_reflect_annotation_AnnotationParser.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/reflect/target/Target_sun_reflect_annotation_AnnotationParser.java)
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/BundleOptions.java](substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/BundleOptions.java)
- [substratevm/src/com.oracle.svm.hosted.foreign/src/com/oracle/svm/hosted/foreign/DowncallStub.java](substratevm/src/com.oracle.svm.hosted.foreign/src/com/oracle/svm/hosted/foreign/DowncallStub.java)
- [substratevm/src/com.oracle.svm.hosted.foreign/src/com/oracle/svm/hosted/foreign/ForeignCapableMethodHandleWithExceptionNode.java](substratevm/src/com.oracle.svm.hosted.foreign/src/com/oracle/svm/hosted/foreign/ForeignCapableMethodHandleWithExceptionNode.java)
- [substratevm/src/com.oracle.svm.hosted.foreign/src/com/oracle/svm/hosted/foreign/ForeignCapableMethodHandleWithExceptionPlugin.java](substratevm/src/com.oracle.svm.hosted.foreign/src/com/oracle/svm/hosted/foreign/ForeignCapableMethodHandleWithExceptionPlugin.java)
- [substratevm/src/com.oracle.svm.hosted.foreign/src/com/oracle/svm/hosted/foreign/ForeignFunctionsConfigurationParser.java](substratevm/src/com.oracle.svm.hosted.foreign/src/com/oracle/svm/hosted/foreign/ForeignFunctionsConfigurationParser.java)
- [substratevm/src/com.oracle.svm.hosted.foreign/src/com/oracle/svm/hosted/foreign/ForeignFunctionsFeature.java](substratevm/src/com.oracle.svm.hosted.foreign/src/com/oracle/svm/hosted/foreign/ForeignFunctionsFeature.java)
- [substratevm/src/com.oracle.svm.hosted.foreign/src/com/oracle/svm/hosted/foreign/ForeignGraphKit.java](substratevm/src/com.oracle.svm.hosted.foreign/src/com/oracle/svm/hosted/foreign/ForeignGraphKit.java)
- [substratevm/src/com.oracle.svm.hosted.foreign/src/com/oracle/svm/hosted/foreign/StronglyTypedRuntimeForeignAccessSupport.java](substratevm/src/com.oracle.svm.hosted.foreign/src/com/oracle/svm/hosted/foreign/StronglyTypedRuntimeForeignAccessSupport.java)
- [substratevm/src/com.oracle.svm.hosted.foreign/src/com/oracle/svm/hosted/foreign/UpcallStub.java](substratevm/src/com.oracle.svm.hosted.foreign/src/com/oracle/svm/hosted/foreign/UpcallStub.java)
- [substratevm/src/com.oracle.svm.hosted/.checkstyle_checks.xml](substratevm/src/com.oracle.svm.hosted/.checkstyle_checks.xml)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ClassLoaderFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ClassLoaderFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ClassLoaderSupportImpl.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ClassLoaderSupportImpl.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ClassPredefinitionFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ClassPredefinitionFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ClassValueFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ClassValueFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ConditionalConfigurationRegistry.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ConditionalConfigurationRegistry.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/EmbeddedResourceExporter.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/EmbeddedResourceExporter.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/EmbeddedResourcesInfo.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/EmbeddedResourcesInfo.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ForeignHostedSupport.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ForeignHostedSupport.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/HostedLayeredModuleSingleton.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/HostedLayeredModuleSingleton.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/InstrumentFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/InstrumentFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ModuleLayerFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ModuleLayerFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageClassLoader.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageClassLoader.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageSystemClassLoader.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageSystemClassLoader.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ResourcesFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ResourcesFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SecurityServicesFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SecurityServicesFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ServiceLoaderFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ServiceLoaderFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SharedLayerBootLayerModulesSingleton.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SharedLayerBootLayerModulesSingleton.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/cenum/CEnumCallWrapperMethod.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/cenum/CEnumCallWrapperMethod.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/classinitialization/ClassInitializationConfiguration.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/classinitialization/ClassInitializationConfiguration.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/classinitialization/ClassInitializationFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/classinitialization/ClassInitializationFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/classinitialization/ClassInitializationOptions.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/classinitialization/ClassInitializationOptions.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/classinitialization/ClassInitializationSupport.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/classinitialization/ClassInitializationSupport.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/classinitialization/InitKind.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/classinitialization/InitKind.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CEntryPointCallStubMethod.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CEntryPointCallStubMethod.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CFunctionSubstitutionProcessor.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CFunctionSubstitutionProcessor.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/EntryPointCallStubMethod.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/EntryPointCallStubMethod.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/ReflectionRuntimeMetadata.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/ReflectionRuntimeMetadata.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/RuntimeMetadataEncoderImpl.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/RuntimeMetadataEncoderImpl.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/config/ReflectionRegistryAdapter.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/config/ReflectionRegistryAdapter.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/config/RegistryAdapter.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/config/RegistryAdapter.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/DisallowedImageHeapObjectFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/DisallowedImageHeapObjectFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/CapnProtoAdapters.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/CapnProtoAdapters.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/InitialLayerFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/imagelayer/InitialLayerFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/JDKInitializationFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/JDKInitializationFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/JDKRegistrations.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/JDKRegistrations.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/JNIRegistrationJava.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/JNIRegistrationJava.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/JNIRegistrationJavaNet.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/JNIRegistrationJavaNet.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/JNIRegistrationJavaNio.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/JNIRegistrationJavaNio.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/JNIRegistrationPrefs.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/JNIRegistrationPrefs.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/localization/LocalizationFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/localization/LocalizationFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jni/JNIAccessFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jni/JNIAccessFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/lambda/LambdaSubstitutionType.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/lambda/LambdaSubstitutionType.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/option/HostedOptionParser.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/option/HostedOptionParser.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/option/RuntimeOptionFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/option/RuntimeOptionFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/pltgot/HostedPLTGOTConfiguration.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/pltgot/HostedPLTGOTConfiguration.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/reflect/ReflectionDataBuilder.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/reflect/ReflectionDataBuilder.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/reflect/ReflectionFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/reflect/ReflectionFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/reflect/proxy/DynamicProxyFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/reflect/proxy/DynamicProxyFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/reflect/serialize/SerializationFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/reflect/serialize/SerializationFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/substitute/AnnotationSubstitutionProcessor.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/substitute/AnnotationSubstitutionProcessor.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/substitute/PolymorphicSignatureWrapperMethod.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/substitute/PolymorphicSignatureWrapperMethod.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/util/ResourcesUtils.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/util/ResourcesUtils.java)
- [substratevm/src/com.oracle.svm.jdwp.resident/src/com/oracle/svm/jdwp/resident/ObjectIdMap.java](substratevm/src/com.oracle.svm.jdwp.resident/src/com/oracle/svm/jdwp/resident/ObjectIdMap.java)
- [substratevm/src/com.oracle.svm.jvmtiagentbase/src/com/oracle/svm/jvmtiagentbase/JNIHandleSet.java](substratevm/src/com.oracle.svm.jvmtiagentbase/src/com/oracle/svm/jvmtiagentbase/JNIHandleSet.java)
- [substratevm/src/com.oracle.svm.jvmtiagentbase/src/com/oracle/svm/jvmtiagentbase/Support.java](substratevm/src/com.oracle.svm.jvmtiagentbase/src/com/oracle/svm/jvmtiagentbase/Support.java)
- [substratevm/src/com.oracle.svm.jvmtiagentbase/src/com/oracle/svm/jvmtiagentbase/jvmti/JvmtiDirectives.java](substratevm/src/com.oracle.svm.jvmtiagentbase/src/com/oracle/svm/jvmtiagentbase/jvmti/JvmtiDirectives.java)
- [substratevm/src/com.oracle.svm.jvmtiagentbase/src/com/oracle/svm/jvmtiagentbase/jvmti/JvmtiInterface.java](substratevm/src/com.oracle.svm.jvmtiagentbase/src/com/oracle/svm/jvmtiagentbase/jvmti/JvmtiInterface.java)
- [substratevm/src/com.oracle.svm.native.darwin/src/foundation.c](substratevm/src/com.oracle.svm.native.darwin/src/foundation.c)
- [substratevm/src/com.oracle.svm.test/src/META-INF/native-image/com.oracle.svm.test/native-image.properties](substratevm/src/com.oracle.svm.test/src/META-INF/native-image/com.oracle.svm.test/native-image.properties)
- [substratevm/src/com.oracle.svm.test/src/META-INF/native-image/com.oracle.svm.test/resource-config.json](substratevm/src/com.oracle.svm.test/src/META-INF/native-image/com.oracle.svm.test/resource-config.json)
- [substratevm/src/com.oracle.svm.test/src/com/oracle/svm/test/ArraySetTest.java](substratevm/src/com.oracle.svm.test/src/com/oracle/svm/test/ArraySetTest.java)
- [substratevm/src/com.oracle.svm.test/src/com/oracle/svm/test/LibJVMLauncherOptionTest.java](substratevm/src/com.oracle.svm.test/src/com/oracle/svm/test/LibJVMLauncherOptionTest.java)
- [substratevm/src/com.oracle.svm.test/src/com/oracle/svm/test/NativeImageResourceFileSystemProviderTest.java](substratevm/src/com.oracle.svm.test/src/com/oracle/svm/test/NativeImageResourceFileSystemProviderTest.java)
- [substratevm/src/com.oracle.svm.test/src/com/oracle/svm/test/NativeImageResourceTest.java](substratevm/src/com.oracle.svm.test/src/com/oracle/svm/test/NativeImageResourceTest.java)
- [substratevm/src/com.oracle.svm.test/src/com/oracle/svm/test/NativeImageResourceUtils.java](substratevm/src/com.oracle.svm.test/src/com/oracle/svm/test/NativeImageResourceUtils.java)
- [substratevm/src/com.oracle.svm.test/src/com/oracle/svm/test/services/SecurityServiceTest.java](substratevm/src/com.oracle.svm.test/src/com/oracle/svm/test/services/SecurityServiceTest.java)
- [substratevm/src/com.oracle.svm.test/src/resources/empty/.mxkeep](substratevm/src/com.oracle.svm.test/src/resources/empty/.mxkeep)
- [substratevm/src/com.oracle.svm.thirdparty/src/META-INF/native-image/com.oracle.svm/thirdparty/native-image.properties](substratevm/src/com.oracle.svm.thirdparty/src/META-INF/native-image/com.oracle.svm/thirdparty/native-image.properties)

</details>



Native Image provides a specialized runtime environment that does not include a traditional Java Virtual Machine (JVM). To achieve compatibility with existing Java applications, SubstrateVM must integrate deeply with the JDK by replacing or augmenting internal classes that assume a dynamic JVM environment. This is achieved through a combination of **Substitutions**, **Class Initialization Policies**, and **Feature-based Registration** of dynamic JDK services.

## 1. JDK Substitutions Framework

SubstrateVM uses the `@Substitute` annotation framework to replace JDK method implementations and field behaviors that are incompatible with AOT compilation or the SubstrateVM runtime.

### 1.1 Annotation-Based Redefinition
The `AnnotationSubstitutionProcessor` is the core engine that intercepts class lookups during the `AnalysisUniverse` phase and redirects them to substitution classes [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/substitute/AnnotationSubstitutionProcessor.java:131-131]().

Key annotations include:
*   `@TargetClass`: Specifies the original JDK class to be modified [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/substitute/AnnotationSubstitutionProcessor.java:71-71]().
*   `@Substitute`: Replaces the implementation of a method in the target class [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/JavaLangSubstitutions.java:60-60]().
*   `@Alias`: Refers to an existing field or method in the target class without replacing it [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/JavaLangSubstitutions.java:54-54]().
*   `@RecomputeFieldValue`: Updates field values during image building (e.g., resetting pointers to null or calculating offsets) [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/JavaLangSubstitutions.java:58-58]().

### 1.2 Core Class Substitutions
Many `java.lang` classes require substitutions to bridge the gap between Java semantics and SubstrateVM's internal structures like `DynamicHub`.

| Target Class | Substitution Purpose | Implementation |
| :--- | :--- | :--- |
| `java.lang.Object` | Replaces `getClass()` with `readHub(this)` and redirects `wait/notify` to `MonitorSupport`. | [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/JavaLangSubstitutions.java:85-121]() |
| `java.lang.Enum` | Replaces `valueOf` with a linear search over `DynamicHub` constants. | [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/JavaLangSubstitutions.java:129-153]() |
| `java.lang.ClassLoader` | Disables parallel class loading and redirects resource lookups. | [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_java_lang_ClassLoader.java:85-110]() |

**Sources:** [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/substitute/AnnotationSubstitutionProcessor.java](), [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/JavaLangSubstitutions.java](), [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Target_java_lang_ClassLoader.java]()

---

## 2. Class Initialization Policy

Native Image distinguishes between classes initialized at **build time** and those initialized at **run time**. The `JDKInitializationFeature` manages these policies for the core JDK.

### 2.1 Build-time Initialization
By default, most core JDK packages (e.g., `java.lang`, `java.util`, `java.io`) are initialized at build time to improve startup performance and allow the static analysis to see the initialized state of constants [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/JDKInitializationFeature.java:91-104]().

### 2.2 Run-time Initialization
Classes that capture system-specific state or start threads must be deferred to run time. Examples include:
*   `java.util.zip.Inflater`/`Deflater`: Lazily load native libraries [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/JDKInitializationFeature.java:74-78]().
*   `java.util.concurrent.SubmissionPublisher`: Requires executor service recomputation [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/JDKInitializationFeature.java:105-105]().

**Sources:** [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/JDKInitializationFeature.java]()

---

## 3. Resource Embedding and Localization

Native Image does not support loading resources from a filesystem or JAR at runtime via standard I/O. Instead, resources must be registered and embedded into the image heap.

### 3.1 ResourcesFeature
The `ResourcesFeature` collects resources during image building and stores them in a hash map within the `Resources` class [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ResourcesFeature.java:124-127]().

*   **FileSystem Integration**: Native Image provides a `NativeImageResourceFileSystemProvider` which implements a read-only in-memory filesystem for embedded resources [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ResourcesFeature.java:130-136]().
*   **Registration**: Resources are registered via `RuntimeResourceAccess` or through configuration files [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ResourcesFeature.java:61-67]().

### 3.2 Localization
The `LocalizationFeature` (supported by `LocalizationSupport`) handles `ResourceBundle` loading. It allows for pre-populating bundles at build time or ensuring the necessary `Locale` data is available for runtime lookup [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/localization/LocalizationFeature.java:92-92]().

**Sources:** [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ResourcesFeature.java](), [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Resources.java]()

---

## 4. Reflection, JNI, and Dynamic Proxies

Since the static analysis engine (`BigBang`) must know all reachable code, dynamic features like reflection and JNI require explicit registration.

### 4.1 Reflection Registration
`ReflectionDataBuilder` processes reflection configuration and populates the `RuntimeMetadata` used by the image at runtime [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/reflect/ReflectionDataBuilder.java:25-42]().
*   **ServiceLoader**: The `ServiceLoaderFeature` automatically registers service implementations found in `META-INF/services/` if the service interface is reachable [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ServiceLoaderFeature.java:74-91]().

### 4.2 Security Services
The `SecurityServicesFeature` ensures that `java.security.Provider` implementations and their associated algorithms are registered for reflection. It handles the complexity of providers that require runtime initialization due to system resource dependencies (e.g., `NativePRNG` accessing `/dev/urandom`) [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SecurityServicesFeature.java:136-155]().

### 4.3 Proxy Support
`DynamicProxySupport` manages the generation of proxy classes. Because classes cannot be generated at runtime, all necessary proxy interfaces must be known at build time [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/reflect/proxy/DynamicProxySupport.java:97-97]().

**Sources:** [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/reflect/ReflectionDataBuilder.java](), [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ServiceLoaderFeature.java](), [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SecurityServicesFeature.java]()

---

## 5. Module System Support

SubstrateVM synthesizes a runtime module layer that mimics the hosted environment.

### 5.1 ModuleLayerFeature
The `ModuleLayerFeature` performs several critical tasks:
1.  **Synthesis**: It creates the runtime boot module layer using reachability information from the analysis [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ModuleLayerFeature.java:109-116]().
2.  **Mapping**: It maintains mappings from module names to class loaders [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ModuleLayerFeature.java:124-129]().
3.  **Replication**: It ensures that build-time module relations (reads, exports, opens) are preserved at runtime [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ModuleLayerFeature.java:113-113]().

### 5.2 Implementation Diagram: Module Synthesis

Title: Module Layer Synthesis Flow
```mermaid
graph TD
    subgraph "Hosted Space"
        A["AnalysisUniverse"] -- "provides" --> B["Reachability Info"]
        C["Hosted Module Layer"] -- "describes" --> D["Module Relations"]
    end

    subgraph "Feature Execution (ModuleLayerFeature)"
        E["ModuleLayerFeature.beforeAnalysis"]
        F["ModuleLayerFeature.afterAnalysis"]
        G["ModuleLayerFeature.createRuntimeModules"]
    end

    subgraph "Runtime Space (Image Heap)"
        H["Runtime Boot Module Layer"]
        I["Module Mappings"]
        J["RuntimeModuleSupport"]
    end

    B --> E
    D --> E
    E --> F
    F --> G
    G --> H
    G --> I
    H --> J
```
**Sources:** [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ModuleLayerFeature.java](), [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/RuntimeBootModuleLayerSupport.java]()

---

## 6. The Tracing Agent

To simplify the creation of configuration files for reflection, JNI, and resources, Native Image provides a Tracing Agent.

### 6.1 Agent Architecture
The agent runs on a standard HotSpot JVM and uses JVMTI to intercept calls to dynamic JDK APIs.
*   **BreakpointInterceptor**: Sets breakpoints on caller-sensitive methods (like `Class.forName`) to capture the parameters and return values [substratevm/src/com.oracle.svm.agent/src/com/oracle/svm/agent/BreakpointInterceptor.java:116-128]().
*   **NativeImageAgent**: Orchestrates the collection of data and writes the JSON configuration files required by the `native-image` builder [substratevm/src/com.oracle.svm.agent/src/com/oracle/svm/agent/NativeImageAgent.java:137-137]().

### 6.2 Code Entity Interaction Diagram

Title: Tracing Agent Code Entity Interactions
```mermaid
sequenceDiagram
    participant App as "Java Application (HotSpot)"
    participant Agent as "NativeImageAgent"
    participant BP as "BreakpointInterceptor"
    participant Adv as "AccessAdvisor"
    participant Out as "JSON Configuration"

    App->>BP: Calls Class.forName("com.Foo")
    BP->>BP: Trigger JVMTI_EVENT_BREAKPOINT
    BP->>Adv: notifyAccess("com.Foo")
    Adv->>Agent: Record reflection access
    Agent->>Out: Write reflect-config.json
```
**Sources:** [substratevm/src/com.oracle.svm.agent/src/com/oracle/svm/agent/BreakpointInterceptor.java](), [substratevm/src/com.oracle.svm.agent/src/com/oracle/svm/agent/NativeImageAgent.java](), [substratevm/src/com.oracle.svm.configure/src/com/oracle/svm/configure/trace/AccessAdvisor.java]()

---

## 7. Native Library Integration

SubstrateVM provides a mechanism to load and link native libraries that the JDK depends on.

*   **NativeLibrarySupport**: Manages the loading of libraries like `libzip`, `libnet`, and `libnio` [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/NativeLibrarySupport.java:41-41]().
*   **Container Support**: The `ContainerLibrary` provides Java-level access to native `libsvm_container` code, which is based on the JDK's internal CGroup and OS container logic [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/container/ContainerLibrary.java:38-47]().

**Sources:** [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/NativeLibrarySupport.java](), [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/container/ContainerLibrary.java]()

---

# Page: Native Image Compilation Backend and Debug Info

# Native Image Compilation Backend and Debug Info

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/ci_common/galahad-common.libsonnet](ci/ci_common/galahad-common.libsonnet)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/GraalOSRTestBase.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/GraalOSRTestBase.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/PreciseUnresolvedDeoptTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/PreciseUnresolvedDeoptTest.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/bytecode/Bytecodes.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/bytecode/Bytecodes.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/HotSpotGraalCompiler.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/HotSpotGraalCompiler.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/java/BciBlockMapping.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/java/BciBlockMapping.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/java/BytecodeParser.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/java/BytecodeParser.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/java/FrameStateBuilder.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/java/FrameStateBuilder.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/java/JsrScope.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/java/JsrScope.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/java/LocalLiveness.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/java/LocalLiveness.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/nodes/DeoptimizeNode.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/nodes/DeoptimizeNode.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/nodes/FrameState.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/nodes/FrameState.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/nodes/extended/BytecodeExceptionNode.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/nodes/extended/BytecodeExceptionNode.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/nodes/extended/ForeignCall.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/nodes/extended/ForeignCall.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/nodes/graphbuilderconf/GraphBuilderConfiguration.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/nodes/graphbuilderconf/GraphBuilderConfiguration.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/nodes/graphbuilderconf/GraphBuilderContext.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/nodes/graphbuilderconf/GraphBuilderContext.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/replacements/IntrinsicGraphBuilder.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/replacements/IntrinsicGraphBuilder.java)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/replacements/PEGraphDecoder.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/replacements/PEGraphDecoder.java)
- [docs/reference-manual/native-image/assets/build-artifacts-schema-v0.9.0.json](docs/reference-manual/native-image/assets/build-artifacts-schema-v0.9.0.json)
- [docs/reference-manual/native-image/assets/build-output-schema-v0.9.2.json](docs/reference-manual/native-image/assets/build-output-schema-v0.9.2.json)
- [docs/reference-manual/native-image/assets/native-image-inspect-schema-v0.2.0.json](docs/reference-manual/native-image/assets/native-image-inspect-schema-v0.2.0.json)
- [espresso-shared/src/com.oracle.truffle.espresso.shared/src/com/oracle/truffle/espresso/shared/resolver/CallKind.java](espresso-shared/src/com.oracle.truffle.espresso.shared/src/com/oracle/truffle/espresso/shared/resolver/CallKind.java)
- [sdk/src/org.graalvm.nativeimage/src/META-INF/services/org.graalvm.nativeimage.Platform](sdk/src/org.graalvm.nativeimage/src/META-INF/services/org.graalvm.nativeimage.Platform)
- [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/Platform.java](sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/Platform.java)
- [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/c/CHeader.java](sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/c/CHeader.java)
- [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/c/function/CLibrary.java](sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/c/function/CLibrary.java)
- [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/c/struct/RawPointerTo.java](sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/c/struct/RawPointerTo.java)
- [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/c/type/CConst.java](sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/c/type/CConst.java)
- [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/c/type/CTypedef.java](sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/c/type/CTypedef.java)
- [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/c/type/CUnsigned.java](sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/c/type/CUnsigned.java)
- [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/impl/InternalPlatform.java](sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/impl/InternalPlatform.java)
- [substratevm/docs/runtime-class-loading.md](substratevm/docs/runtime-class-loading.md)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/AnalysisParsedGraph.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/flow/AnalysisParsedGraph.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/infrastructure/ConstantPoolPatch.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/infrastructure/ConstantPoolPatch.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/infrastructure/Universe.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/infrastructure/Universe.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/infrastructure/WrappedConstantPool.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/infrastructure/WrappedConstantPool.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisMetaAccessExtensionProvider.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisMetaAccessExtensionProvider.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/phases/InlineBeforeAnalysis.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/phases/InlineBeforeAnalysis.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/phases/InlineBeforeAnalysisGraphDecoder.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/phases/InlineBeforeAnalysisGraphDecoder.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/phases/InlineBeforeAnalysisPolicy.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/phases/InlineBeforeAnalysisPolicy.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/phases/SubstrateIntrinsicGraphBuilder.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/phases/SubstrateIntrinsicGraphBuilder.java)
- [substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/debugentry/ArrayTypeEntry.java](substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/debugentry/ArrayTypeEntry.java)
- [substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/debugentry/ClassEntry.java](substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/debugentry/ClassEntry.java)
- [substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/debugentry/DebugInfoBase.java](substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/debugentry/DebugInfoBase.java)
- [substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/debugentry/InterfaceClassEntry.java](substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/debugentry/InterfaceClassEntry.java)
- [substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/debugentry/MethodEntry.java](substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/debugentry/MethodEntry.java)
- [substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/debugentry/PrimitiveTypeEntry.java](substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/debugentry/PrimitiveTypeEntry.java)
- [substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/debugentry/StructureTypeEntry.java](substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/debugentry/StructureTypeEntry.java)
- [substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/debuginfo/DebugInfoProvider.java](substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/debuginfo/DebugInfoProvider.java)
- [substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfARangesSectionImpl.java](substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfARangesSectionImpl.java)
- [substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfAbbrevSectionImpl.java](substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfAbbrevSectionImpl.java)
- [substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfDebugInfo.java](substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfDebugInfo.java)
- [substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfFrameSectionImpl.java](substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfFrameSectionImpl.java)
- [substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfFrameSectionImplAArch64.java](substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfFrameSectionImplAArch64.java)
- [substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfFrameSectionImplX86_64.java](substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfFrameSectionImplX86_64.java)
- [substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfInfoSectionImpl.java](substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfInfoSectionImpl.java)
- [substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfLineSectionImpl.java](substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfLineSectionImpl.java)
- [substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfLocSectionImpl.java](substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfLocSectionImpl.java)
- [substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfSectionImpl.java](substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfSectionImpl.java)
- [substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfStrSectionImpl.java](substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfStrSectionImpl.java)
- [substratevm/src/com.oracle.svm.core.graal.aarch64/src/com/oracle/svm/core/graal/aarch64/AArch64CalleeSavedRegisters.java](substratevm/src/com.oracle.svm.core.graal.aarch64/src/com/oracle/svm/core/graal/aarch64/AArch64CalleeSavedRegisters.java)
- [substratevm/src/com.oracle.svm.core.graal.aarch64/src/com/oracle/svm/core/graal/aarch64/AArch64FarReturnOp.java](substratevm/src/com.oracle.svm.core.graal.aarch64/src/com/oracle/svm/core/graal/aarch64/AArch64FarReturnOp.java)
- [substratevm/src/com.oracle.svm.core.graal.aarch64/src/com/oracle/svm/core/graal/aarch64/AArch64InterpreterStubs.java](substratevm/src/com.oracle.svm.core.graal.aarch64/src/com/oracle/svm/core/graal/aarch64/AArch64InterpreterStubs.java)
- [substratevm/src/com.oracle.svm.core.graal.aarch64/src/com/oracle/svm/core/graal/aarch64/SubstrateAArch64Backend.java](substratevm/src/com.oracle.svm.core.graal.aarch64/src/com/oracle/svm/core/graal/aarch64/SubstrateAArch64Backend.java)
- [substratevm/src/com.oracle.svm.core.graal.aarch64/src/com/oracle/svm/core/graal/aarch64/SubstrateAArch64Feature.java](substratevm/src/com.oracle.svm.core.graal.aarch64/src/com/oracle/svm/core/graal/aarch64/SubstrateAArch64Feature.java)
- [substratevm/src/com.oracle.svm.core.graal.amd64/src/com/oracle/svm/core/graal/amd64/AMD64CalleeSavedRegisters.java](substratevm/src/com.oracle.svm.core.graal.amd64/src/com/oracle/svm/core/graal/amd64/AMD64CalleeSavedRegisters.java)
- [substratevm/src/com.oracle.svm.core.graal.amd64/src/com/oracle/svm/core/graal/amd64/AMD64FarReturnOp.java](substratevm/src/com.oracle.svm.core.graal.amd64/src/com/oracle/svm/core/graal/amd64/AMD64FarReturnOp.java)
- [substratevm/src/com.oracle.svm.core.graal.amd64/src/com/oracle/svm/core/graal/amd64/AMD64InterpreterStubs.java](substratevm/src/com.oracle.svm.core.graal.amd64/src/com/oracle/svm/core/graal/amd64/AMD64InterpreterStubs.java)
- [substratevm/src/com.oracle.svm.core.graal.amd64/src/com/oracle/svm/core/graal/amd64/SubstrateAMD64Backend.java](substratevm/src/com.oracle.svm.core.graal.amd64/src/com/oracle/svm/core/graal/amd64/SubstrateAMD64Backend.java)
- [substratevm/src/com.oracle.svm.core.graal.amd64/src/com/oracle/svm/core/graal/amd64/SubstrateAMD64Feature.java](substratevm/src/com.oracle.svm.core.graal.amd64/src/com/oracle/svm/core/graal/amd64/SubstrateAMD64Feature.java)
- [substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/LLVMFeature.java](substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/LLVMFeature.java)
- [substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/LLVMGenerator.java](substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/LLVMGenerator.java)
- [substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/LLVMNativeImageCodeCache.java](substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/LLVMNativeImageCodeCache.java)
- [substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/NodeLLVMBuilder.java](substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/NodeLLVMBuilder.java)
- [substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/SubstrateLLVMBackend.java](substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/SubstrateLLVMBackend.java)
- [substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/objectfile/LLVMObjectFile.java](substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/objectfile/LLVMObjectFile.java)
- [substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/runtime/LLVMExceptionUnwind.java](substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/runtime/LLVMExceptionUnwind.java)
- [substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/util/LLVMDirectives.java](substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/util/LLVMDirectives.java)
- [substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/util/LLVMHelperFunctions.java](substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/util/LLVMHelperFunctions.java)
- [substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/util/LLVMIRBuilder.java](substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/util/LLVMIRBuilder.java)
- [substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/util/LLVMOptions.java](substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/util/LLVMOptions.java)
- [substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/util/LLVMStackMapInfo.java](substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/util/LLVMStackMapInfo.java)
- [substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/util/LLVMTargetSpecific.java](substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/util/LLVMTargetSpecific.java)
- [substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/util/LLVMUtils.java](substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/util/LLVMUtils.java)
- [substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsJavaLangSubstitutions.java](substratevm/src/com.oracle.svm.core.windows/src/com/oracle/svm/core/windows/WindowsJavaLangSubstitutions.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/BuildArtifacts.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/BuildArtifacts.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/FrameAccess.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/FrameAccess.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/LibCHelper.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/LibCHelper.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/LinkerInvocation.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/LinkerInvocation.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/MethodRefHolder.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/MethodRefHolder.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/SubstrateDiagnostics.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/SubstrateDiagnostics.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/VM.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/VM.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/aarch64/AArch64FrameAccess.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/aarch64/AArch64FrameAccess.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/amd64/AMD64FrameAccess.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/amd64/AMD64FrameAccess.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/bootstrap/BootstrapMethodInfoCache.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/bootstrap/BootstrapMethodInfoCache.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/c/CUnsigned.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/c/CUnsigned.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/c/function/GraalIsolateHeader.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/c/function/GraalIsolateHeader.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/c/locale/LocaleCHelper.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/c/locale/LocaleCHelper.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/CodeInfoPointer.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/code/CodeInfoPointer.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/configure/RuntimeDynamicAccessMetadata.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/configure/RuntimeDynamicAccessMetadata.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/cpufeature/RuntimeCPUFeatureCheckImpl.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/cpufeature/RuntimeCPUFeatureCheckImpl.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/deopt/DeoptimizationRuntime.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/deopt/DeoptimizationRuntime.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/deopt/DeoptimizedFrame.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/deopt/DeoptimizedFrame.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/deopt/Deoptimizer.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/deopt/Deoptimizer.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/GraalConfiguration.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/GraalConfiguration.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/code/InterpreterAccessStubData.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/code/InterpreterAccessStubData.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/code/PreparedSignature.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/code/PreparedSignature.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/code/SubstrateBackend.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/code/SubstrateBackend.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/code/SubstrateDebugInfoBuilder.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/code/SubstrateDebugInfoBuilder.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/code/SubstrateMetaAccessExtensionProvider.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/code/SubstrateMetaAccessExtensionProvider.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/meta/InterpreterExecutionOffsets.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/meta/InterpreterExecutionOffsets.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/meta/RuntimeConfiguration.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/meta/RuntimeConfiguration.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/meta/SubstrateReplacements.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/meta/SubstrateReplacements.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/nodes/SubstrateFieldLocationIdentity.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/nodes/SubstrateFieldLocationIdentity.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/NonSnippetLowerings.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/NonSnippetLowerings.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/TypeSnippets.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/TypeSnippets.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/riscv64/PosixRISCV64VaListSnippets.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/riscv64/PosixRISCV64VaListSnippets.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/word/SubstrateWordOperationPlugins.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/word/SubstrateWordOperationPlugins.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/DynamicHub.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/DynamicHub.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/DynamicHubCompanion.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/DynamicHubCompanion.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/DynamicHubMetadata.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/DynamicHubMetadata.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/ImageReflectionMetadata.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/ImageReflectionMetadata.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/ReflectionMetadata.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/ReflectionMetadata.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/RuntimeDynamicHubMetadata.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/RuntimeDynamicHubMetadata.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/RuntimeReflectionMetadata.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/RuntimeReflectionMetadata.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/crema/CremaResolvedJavaType.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/crema/CremaResolvedJavaType.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/crema/CremaSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/crema/CremaSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/registry/AbstractRuntimeClassRegistry.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/registry/AbstractRuntimeClassRegistry.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/interpreter/InterpreterEnterStub.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/interpreter/InterpreterEnterStub.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/interpreter/InterpreterSupport.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/interpreter/InterpreterSupport.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Jvm.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/Jvm.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/TimeZoneSubstitutions.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jdk/TimeZoneSubstitutions.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrStackWalker.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jfr/JfrStackWalker.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jvmti/headers/JvmtiDirectives.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/jvmti/headers/JvmtiDirectives.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/memory/NativeMemory.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/memory/NativeMemory.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/meta/SharedField.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/meta/SharedField.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/meta/SharedMethod.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/meta/SharedMethod.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/methodhandles/Target_java_lang_invoke_MethodHandleNatives.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/methodhandles/Target_java_lang_invoke_MethodHandleNatives.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/reflect/AbstractCremaAccessor.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/reflect/AbstractCremaAccessor.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/reflect/CremaConstructorAccessor.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/reflect/CremaConstructorAccessor.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/reflect/CremaMethodAccessor.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/reflect/CremaMethodAccessor.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/snippets/ExceptionUnwind.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/snippets/ExceptionUnwind.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/snippets/ImplicitExceptions.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/snippets/ImplicitExceptions.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/stack/JavaFrameAnchors.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/stack/JavaFrameAnchors.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/stack/SubstrateStackIntrospection.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/stack/SubstrateStackIntrospection.java)
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/WindowsBuildEnvironmentUtil.java](substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/WindowsBuildEnvironmentUtil.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/GraalSupport.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/GraalSupport.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/RuntimeCPUFeatureRegion.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/RuntimeCPUFeatureRegion.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/SubstrateGraalUtils.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/SubstrateGraalUtils.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/hosted/FieldsOffsetsFeature.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/hosted/FieldsOffsetsFeature.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/hosted/runtimecompilation/CallTreeInfo.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/hosted/runtimecompilation/CallTreeInfo.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/hosted/runtimecompilation/GraalGraphObjectReplacer.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/hosted/runtimecompilation/GraalGraphObjectReplacer.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/hosted/runtimecompilation/RuntimeCompilationFeature.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/hosted/runtimecompilation/RuntimeCompilationFeature.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/hosted/runtimecompilation/RuntimeCompiledMethod.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/hosted/runtimecompilation/RuntimeCompiledMethod.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/hosted/runtimecompilation/RuntimeCompiledMethodSupport.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/hosted/runtimecompilation/RuntimeCompiledMethodSupport.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/meta/SubstrateConstantFieldProvider.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/meta/SubstrateConstantFieldProvider.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/meta/SubstrateField.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/meta/SubstrateField.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/meta/SubstrateMethod.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/meta/SubstrateMethod.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/meta/SubstrateRuntimeConfigurationBuilder.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/meta/SubstrateRuntimeConfigurationBuilder.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/meta/SubstrateUniverseFactory.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/meta/SubstrateUniverseFactory.java)
- [substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/substitutions/GraalSubstitutions.java](substratevm/src/com.oracle.svm.graal/src/com/oracle/svm/graal/substitutions/GraalSubstitutions.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/BuildArtifactsExporter.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/BuildArtifactsExporter.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ExceptionSynthesizer.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ExceptionSynthesizer.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SubstrateDiagnosticFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SubstrateDiagnosticFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/VMFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/VMFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ameta/AnalysisConstantFieldProvider.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ameta/AnalysisConstantFieldProvider.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/analysis/DynamicHubInitializer.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/analysis/DynamicHubInitializer.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/bootstrap/BootstrapMethodConfiguration.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/bootstrap/BootstrapMethodConfiguration.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/CAnnotationProcessor.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/CAnnotationProcessor.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/CAnnotationProcessorCache.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/CAnnotationProcessorCache.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/NativeCodeContext.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/NativeCodeContext.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/NativeLibraries.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/NativeLibraries.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/codegen/CCompilerInvoker.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/codegen/CCompilerInvoker.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/codegen/CSourceCodeWriter.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/codegen/CSourceCodeWriter.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/codegen/QueryCodeWriter.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/codegen/QueryCodeWriter.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/info/AccessorInfo.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/info/AccessorInfo.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/info/ConstantInfo.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/info/ConstantInfo.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/info/EnumConstantInfo.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/info/EnumConstantInfo.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/info/EnumInfo.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/info/EnumInfo.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/info/InfoTreeBuilder.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/info/InfoTreeBuilder.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/info/InfoTreeVisitor.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/info/InfoTreeVisitor.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/info/PointerToInfo.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/info/PointerToInfo.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/info/RawPointerToInfo.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/info/RawPointerToInfo.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/info/SizableInfo.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/info/SizableInfo.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/info/StructInfo.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/info/StructInfo.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/query/NativeInfoTreeVisitor.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/query/NativeInfoTreeVisitor.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/query/QueryResultParser.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/query/QueryResultParser.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/query/RawStructureLayoutPlanner.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/query/RawStructureLayoutPlanner.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/query/SizeAndSignednessVerifier.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/query/SizeAndSignednessVerifier.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/classinitialization/SimulateClassInitializerClusterMember.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/classinitialization/SimulateClassInitializerClusterMember.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/classinitialization/SimulateClassInitializerConstantFieldProvider.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/classinitialization/SimulateClassInitializerConstantFieldProvider.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/classinitialization/SimulateClassInitializerPolicy.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/classinitialization/SimulateClassInitializerPolicy.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/classinitialization/SimulateClassInitializerResult.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/classinitialization/SimulateClassInitializerResult.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CompilationInfo.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CompilationInfo.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CompileQueue.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CompileQueue.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/DeoptimizationUtils.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/DeoptimizationUtils.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/HostedRuntimeConfigurationBuilder.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/HostedRuntimeConfigurationBuilder.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/SharedRuntimeConfigurationBuilder.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/SharedRuntimeConfigurationBuilder.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/SubstrateLIRBackendFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/SubstrateLIRBackendFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/diagnostic/HostedHeapDumpFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/diagnostic/HostedHeapDumpFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/diagnostic/HostedHeapDumpHandler.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/diagnostic/HostedHeapDumpHandler.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/AbstractImage.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/AbstractImage.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/CCLinkerInvocation.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/CCLinkerInvocation.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/LIRNativeImageCodeCache.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/LIRNativeImageCodeCache.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/LLVMToolchain.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/LLVMToolchain.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImage.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImage.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageCodeCache.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageCodeCache.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageDebugInfoFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageDebugInfoFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageDebugInfoProvider.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageDebugInfoProvider.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageDebugInfoStripFeature.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageDebugInfoStripFeature.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageHeap.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageHeap.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageHeapWriter.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageHeapWriter.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageViaCC.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageViaCC.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/JNIRegistrationAWTSupport.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/JNIRegistrationAWTSupport.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/JNIRegistrationSupport.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/jdk/JNIRegistrationSupport.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedConstantFieldProvider.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedConstantFieldProvider.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedField.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedField.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedMethod.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedMethod.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedUniverse.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/HostedUniverse.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/SharedConstantFieldProvider.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/SharedConstantFieldProvider.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/UniverseBuilder.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/meta/UniverseBuilder.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/phases/AnalysisGraphBuilderPhase.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/phases/AnalysisGraphBuilderPhase.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/phases/DevirtualizeInterfaceCallPlugin.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/phases/DevirtualizeInterfaceCallPlugin.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/phases/InlineBeforeAnalysisGraphDecoderImpl.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/phases/InlineBeforeAnalysisGraphDecoderImpl.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/phases/InlineBeforeAnalysisPolicyImpl.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/phases/InlineBeforeAnalysisPolicyImpl.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/phases/InlineBeforeAnalysisPolicyUtils.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/phases/InlineBeforeAnalysisPolicyUtils.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/phases/SharedGraphBuilderPhase.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/phases/SharedGraphBuilderPhase.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/snippets/ReflectionPlugins.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/snippets/ReflectionPlugins.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/snippets/SubstrateGraphBuilderPlugins.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/snippets/SubstrateGraphBuilderPlugins.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/util/VMErrorReporter.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/util/VMErrorReporter.java)
- [substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/Bytecodes.java](substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/Bytecodes.java)
- [substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/CremaMethodAccess.java](substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/CremaMethodAccess.java)
- [substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/CremaResolvedJavaFieldImpl.java](substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/CremaResolvedJavaFieldImpl.java)
- [substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/CremaResolvedJavaMethodImpl.java](substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/CremaResolvedJavaMethodImpl.java)
- [substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/CremaResolvedObjectType.java](substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/CremaResolvedObjectType.java)
- [substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/InterpreterConstantPool.java](substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/InterpreterConstantPool.java)
- [substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/InterpreterResolvedInvokeGenericJavaMethod.java](substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/InterpreterResolvedInvokeGenericJavaMethod.java)
- [substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/InterpreterResolvedJavaField.java](substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/InterpreterResolvedJavaField.java)
- [substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/InterpreterResolvedJavaMethod.java](substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/InterpreterResolvedJavaMethod.java)
- [substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/InterpreterResolvedJavaType.java](substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/InterpreterResolvedJavaType.java)
- [substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/InterpreterResolvedObjectType.java](substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/InterpreterResolvedObjectType.java)
- [substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/InterpreterResolvedPrimitiveType.java](substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/InterpreterResolvedPrimitiveType.java)
- [substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/profile/InterpreterProfilingOptions.java](substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/profile/InterpreterProfilingOptions.java)
- [substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/profile/MethodProfile.java](substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/profile/MethodProfile.java)
- [substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/serialization/Serializers.java](substratevm/src/com.oracle.svm.interpreter.metadata/src/com/oracle/svm/interpreter/metadata/serialization/Serializers.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/BuildTimeConstantPool.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/BuildTimeConstantPool.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/BuildTimeInterpreterUniverse.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/BuildTimeInterpreterUniverse.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/CremaFeature.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/CremaFeature.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/CremaLinkResolver.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/CremaLinkResolver.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/CremaSupportImpl.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/CremaSupportImpl.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/DebuggerFeature.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/DebuggerFeature.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/DebuggerSupport.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/DebuggerSupport.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/Interpreter.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/Interpreter.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/InterpreterFeature.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/InterpreterFeature.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/InterpreterNotCompiledMethodPointerHolder.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/InterpreterNotCompiledMethodPointerHolder.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/InterpreterStubSection.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/InterpreterStubSection.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/InterpreterSupportImpl.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/InterpreterSupportImpl.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/InterpreterToVM.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/InterpreterToVM.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/RuntimeInterpreterConstantPool.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/RuntimeInterpreterConstantPool.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/RistrettoFeature.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/RistrettoFeature.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/RistrettoOptions.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/RistrettoOptions.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/RistrettoUtils.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/RistrettoUtils.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/compile/RistrettoNoDeoptPhase.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/compile/RistrettoNoDeoptPhase.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/compile/RistrettoParser.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/compile/RistrettoParser.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/compile/RistrettoSubstitutions.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/compile/RistrettoSubstitutions.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/meta/RistrettoConstantPool.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/meta/RistrettoConstantPool.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/meta/RistrettoConstantReflectionProvider.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/meta/RistrettoConstantReflectionProvider.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/meta/RistrettoField.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/meta/RistrettoField.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/meta/RistrettoMetaAccess.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/meta/RistrettoMetaAccess.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/meta/RistrettoMethod.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/meta/RistrettoMethod.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/meta/RistrettoReplacements.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/meta/RistrettoReplacements.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/meta/RistrettoType.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/meta/RistrettoType.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/meta/RistrettoUnresolvedSignature.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/meta/RistrettoUnresolvedSignature.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/profile/RistrettoCompilationManager.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/profile/RistrettoCompilationManager.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/profile/RistrettoCompilationRequest.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/profile/RistrettoCompilationRequest.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/profile/RistrettoProfileSupport.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/profile/RistrettoProfileSupport.java)
- [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/profile/RistrettoProfilingInfo.java](substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/ristretto/profile/RistrettoProfilingInfo.java)
- [substratevm/src/com.oracle.svm.jdwp.resident/src/com/oracle/svm/jdwp/resident/impl/ResidentJDWP.java](substratevm/src/com.oracle.svm.jdwp.resident/src/com/oracle/svm/jdwp/resident/impl/ResidentJDWP.java)
- [substratevm/src/com.oracle.svm.native.jvm.posix/src/JvmFuncs.c](substratevm/src/com.oracle.svm.native.jvm.posix/src/JvmFuncs.c)
- [substratevm/src/com.oracle.svm.native.jvm.windows/src/JvmFuncs.c](substratevm/src/com.oracle.svm.native.jvm.windows/src/JvmFuncs.c)
- [substratevm/src/com.oracle.svm.native.libchelper/src/locale.c](substratevm/src/com.oracle.svm.native.libchelper/src/locale.c)
- [substratevm/src/com.oracle.svm.native.libchelper/src/timeZone.c](substratevm/src/com.oracle.svm.native.libchelper/src/timeZone.c)
- [substratevm/src/com.oracle.svm.truffle.tck/src/com/oracle/svm/truffle/tck/resources/jdk_privileged_methods.json](substratevm/src/com.oracle.svm.truffle.tck/src/com/oracle/svm/truffle/tck/resources/jdk_privileged_methods.json)
- [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/TruffleSupport.java](substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/TruffleSupport.java)
- [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstratePEGraphDecoder.java](substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstratePEGraphDecoder.java)
- [substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstratePartialEvaluator.java](substratevm/src/com.oracle.svm.truffle/src/com/oracle/svm/truffle/api/SubstratePartialEvaluator.java)
- [web-image/src/com.oracle.svm.hosted.webimage/src/com/oracle/svm/hosted/webimage/codegen/WebImage.java](web-image/src/com.oracle.svm.hosted.webimage/src/com/oracle/svm/hosted/webimage/codegen/WebImage.java)
- [web-image/src/com.oracle.svm.hosted.webimage/src/com/oracle/svm/hosted/webimage/wasm/gc/WasmAllocation.java](web-image/src/com.oracle.svm.hosted.webimage/src/com/oracle/svm/hosted/webimage/wasm/gc/WasmAllocation.java)

</details>



The Native Image compilation backend is responsible for transforming the high-level Graal IR graphs, produced after static analysis and optimization, into machine-specific executable code. This process involves a complex pipeline including a centralized compilation queue, the layout of the native image heap, backend-specific code generation for various architectures (AMD64, AArch64, LLVM), and the generation of DWARF debug information to support native debugging tools.

## AOT Compilation Pipeline

The Ahead-of-Time (AOT) compilation process is orchestrated by the `CompileQueue`, which manages the parallel compilation of methods identified as reachable by the points-to analysis.

### CompileQueue and Compilation Orchestration
The `CompileQueue` uses a `CompletionExecutor` to process compilation tasks in parallel [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CompileQueue.java:49-50](). It consumes `HostedMethod` objects and produces `CompilationResult` objects using the Graal compiler [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CompileQueue.java:80-96]().

Key steps in the compilation task:
1.  **Graph Building**: Converting bytecode to Graal IR using `SharedGraphBuilderPhase` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/phases/SharedGraphBuilderPhase.java:101-101]().
2.  **Optimization**: Applying standard Graal suites (High, Mid, and Low tiers) [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CompileQueue.java:137-138]().
3.  **LIR Generation**: Transforming the optimized IR into Low-Level Intermediate Representation (LIR) via backend-specific builders like `SubstrateLIRGenerator` [substratevm/src/com.oracle.svm.core.graal.amd64/src/com/oracle/svm/core/graal/amd64/SubstrateAMD64Backend.java:81-81]().
4.  **Code Generation**: The `Assembler` emits machine code from the LIR [substratevm/src/com.oracle.svm.core.graal.amd64/src/com/oracle/svm/core/graal/amd64/SubstrateAMD64Backend.java:115-117]().

### Data Flow: From HostedMethod to Object File
The following diagram illustrates the flow from the universe of reachable methods to the final binary sections.

**Compilation Pipeline Architecture**
```mermaid
graph TD
    subgraph "Hosted Universe"
        HM["HostedMethod"]
        HU["HostedUniverse"]
    end

    subgraph "Compilation Orchestrator"
        CQ["CompileQueue"]
        CE["CompletionExecutor"]
    end

    subgraph "Graal Compiler"
        SGBP["SharedGraphBuilderPhase"]
        Tiers["Optimization Tiers"]
        LIRG["SubstrateLIRGenerator"]
        CR["CompilationResult"]
    end

    subgraph "Backend Code Generation"
        AMD["SubstrateAMD64Backend"]
        ARM["SubstrateAArch64Backend"]
        LLVM["LLVMGenerator"]
    end

    subgraph "Image Generation"
        NICC["NativeImageCodeCache"]
        NIH["NativeImageHeap"]
        NI["NativeImage"]
    end

    HM --> CQ
    CQ --> CE
    CE --> SGBP
    SGBP --> Tiers
    Tiers --> LIRG
    LIRG --> AMD & ARM & LLVM
    AMD & ARM & LLVM --> CR
    CR --> NICC
    NICC --> NI
    NIH --> NI
```
Sources: [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CompileQueue.java:49-96](), [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageCodeCache.java:146-148](), [substratevm/src/com.oracle.svm.core.graal.amd64/src/com/oracle/svm/core/graal/amd64/SubstrateAMD64Backend.java:73-83]()

## Native Image Heap

The `NativeImageHeap` manages the layout of all objects that are reachable at image build time and must be included in the final executable's data segments.

### Heap Layout and Partitions
The heap is divided into partitions (e.g., Read-Only, Read-Write, Relocatable) to optimize memory protection and relocations [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageHeap.java:76-76]().
*   **DynamicHub**: Every class is represented by a `DynamicHub` instance in the image heap, which contains the class metadata, V-table, and reference maps [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/DynamicHub.java:25-46]().
*   **Object Layout**: Managed by `ObjectLayout`, which defines the header format (e.g., `ObjectHeader`) and field alignment [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageHeap.java:127-128]().
*   **Interned Strings**: Strings reachable during analysis are deduplicated and placed in the heap via `StringInternSupport` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageHeap.java:78-78]().

Sources: [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageHeap.java:115-131](), [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/hub/DynamicHub.java:114-118]()

## Backend Implementations

SubstrateVM supports multiple backends for code generation.

### AMD64 and AArch64 Backends
The native backends (AMD64/AArch64) extend the standard Graal backends to handle SubstrateVM-specific requirements:
*   **Prologue/Epilogue**: Specialized for SubstrateVM stack frames, including safepoint checks and frame pointer management [substratevm/src/com.oracle.svm.core.graal.amd64/src/com/oracle/svm/core/graal/amd64/SubstrateAMD64Backend.java:27-30]().
*   **Foreign Calls**: Integration with C-land via `SubstrateForeignCallLinkage` [substratevm/src/com.oracle.svm.core.graal.amd64/src/com/oracle/svm/core/graal/amd64/SubstrateAMD64Backend.java:86-86]().
*   **Deoptimization Support**: Emitting deoptimization entry points and metadata [substratevm/src/com.oracle.svm.core.graal.amd64/src/com/oracle/svm/core/graal/amd64/SubstrateAMD64Backend.java:65-67]().

### LLVM Backend
The LLVM backend provides an alternative path, primarily used for Bitcode generation or targeting platforms with existing LLVM toolchains.
*   **LLVMGenerator**: Converts Graal IR into LLVM IR using `LLVMIRBuilder` [substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/LLVMGenerator.java]().
*   **Code Cache**: Managed by `LLVMNativeImageCodeCache` [substratevm/src/com.oracle.svm.core.graal.llvm/src/com/oracle/svm/core/graal/llvm/LLVMNativeImageCodeCache.java]().

Sources: [substratevm/src/com.oracle.svm.core.graal.amd64/src/com/oracle/svm/core/graal/amd64/SubstrateAMD64Backend.java:73-87](), [substratevm/src/com.oracle.svm.core.graal.aarch64/src/com/oracle/svm/core/graal/aarch64/SubstrateAArch64Backend.java]()

## Debug Info Generation

Native Image generates DWARF debug information to allow standard debuggers (GDB, LLDB) to inspect the binary.

### NativeImageDebugInfoProvider
The `NativeImageDebugInfoProvider` implements the logic to map Java-level constructs to DWARF entries:
*   **Types**: Maps `HostedType` to DWARF `TypeEntry` (e.g., `PrimitiveTypeEntry`, `ClassEntry`, `ArrayTypeEntry`) [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageDebugInfoProvider.java:50-63]().
*   **Source Mapping**: Uses `SourceManager` to map machine code offsets back to Java source files and line numbers [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageDebugInfoProvider.java:122-122]().
*   **Local Variables**: Captures frame information and local variable locations from Graal `CompilationResult` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageDebugInfoProvider.java:105-110]().

### DWARF Sections
The generation involves creating specific ELF/Mach-O sections:
*   `.debug_info`: The core DIE (Debugging Information Entry) tree [substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfInfoSectionImpl.java:65-71]().
*   `.debug_abbrev`: Definitions of the abbreviations used in `.debug_info` [substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfAbbrevSectionImpl.java]().
*   `.debug_line`: Line number program [substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfDebugInfo.java]().

Sources: [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageDebugInfoProvider.java:118-136](), [substratevm/src/com.oracle.objectfile/src/com/oracle/objectfile/elf/dwarf/DwarfInfoSectionImpl.java:140-160]()

## Deoptimization and Runtime Compilation

SubstrateVM supports deoptimization, allowing the VM to transition from highly optimized AOT code back to a state where it can be interpreted or recompiled.

### Deoptimization Support
*   **Infopoints**: During AOT compilation, `DeoptEntryInfopoint` entries are created at deoptimization points to record the state of local variables and the stack [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageCodeCache.java:84-84]().
*   **Deoptimizer**: The runtime component that performs the transition, restoring the frame state [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/deopt/Deoptimizer.java]().

### Ristretto Interpreter
For deoptimization targets and runtime-loaded classes, Native Image uses the **Ristretto** interpreter (often referred to as Crema in the codebase).
*   **CremaSupport**: Provides the infrastructure for the interpreter to interact with the SubstrateVM runtime, including V-Table integration [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/CremaSupportImpl.java:92-96]().
*   **Stubs**: The interpreter uses specialized stubs to bridge between native code and the interpreted state [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/CremaSupportImpl.java:51-51]().

Sources: [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageCodeCache.java:73-84](), [substratevm/src/com.oracle.svm.interpreter/src/com/oracle/svm/interpreter/CremaSupportImpl.java:25-52]()

## C Compiler Integration

The final stage of the build process involves invoking a system C compiler (like `gcc` or `clang`) to link the generated object files.

### CLinkerInvocation and CCompilerInvoker
*   **CCLinkerInvocation**: Manages the command-line arguments for the linker, including library paths and specific flags for the target OS/architecture [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/CCLinkerInvocation.java]().
*   **NativeLibraries**: Tracks all native libraries (static and dynamic) that need to be linked into the image [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/NativeLibraries.java]().

Sources: [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImage.java:150-155](), [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/c/NativeLibraries.java]()

## Technical Entity Map

The following diagram maps high-level compilation concepts to their implementation classes in the Native Image codebase.

**Backend Implementation Map**
```mermaid
classDiagram
    class "AOT Orchestrator" {
        CompileQueue
        NativeImageGenerator
    }
    class "Backend (Machine Code)" {
        SubstrateAMD64Backend
        SubstrateAArch64Backend
        Assembler
    }
    class "Backend (LLVM)" {
        LLVMGenerator
        LLVMIRBuilder
    }
    class "Debug Info" {
        NativeImageDebugInfoProvider
        DwarfInfoSectionImpl
        SourceManager
    }
    class "Runtime/Deopt" {
        Deoptimizer
        CremaSupportImpl
        Interpreter
    }
    class "Build Artifacts" {
        NativeImage
        NativeImageCodeCache
        NativeImageHeap
    }

    CompileQueue --> SubstrateAMD64Backend : triggers
    CompileQueue --> LLVMGenerator : triggers
    SubstrateAMD64Backend --> NativeImageCodeCache : populates
    NativeImageDebugInfoProvider --> DwarfInfoSectionImpl : uses
    NativeImageDebugInfoProvider --> SourceManager : uses
    NativeImage --> NativeImageCodeCache : contains
    NativeImage --> NativeImageHeap : contains
```
Sources: [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/code/CompileQueue.java](), [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImage.java](), [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/image/NativeImageDebugInfoProvider.java]()

---

# Page: Web Image: Java-to-WebAssembly Backend

# Web Image: Java-to-WebAssembly Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference-manual/native-image/BuildOutput.md](docs/reference-manual/native-image/BuildOutput.md)
- [docs/reference-manual/native-image/assets/build-output-schema-v0.9.1.json](docs/reference-manual/native-image/assets/build-output-schema-v0.9.1.json)
- [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/hosted/Feature.java](sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/hosted/Feature.java)
- [substratevm/CHANGELOG.md](substratevm/CHANGELOG.md)
- [substratevm/docs/README.md](substratevm/docs/README.md)
- [substratevm/docs/module-system/ModuleSystemSupportHosted.md](substratevm/docs/module-system/ModuleSystemSupportHosted.md)
- [substratevm/docs/module-system/ModuleSystemSupportRuntime.md](substratevm/docs/module-system/ModuleSystemSupportRuntime.md)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/api/HostVM.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/api/HostVM.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisField.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisField.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisMethod.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisMethod.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisType.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisType.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisUniverse.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisUniverse.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/SubstrateOptions.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/SubstrateOptions.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/feature/InternalFeature.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/feature/InternalFeature.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/StackOverflowCheckFeature.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/StackOverflowCheckFeature.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/stackvalue/StackValueFeature.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/stackvalue/StackValueFeature.java)
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/MemoryUtil.java](substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/MemoryUtil.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/FeatureImpl.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/FeatureImpl.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ImageClassLoader.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ImageClassLoader.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageClassLoaderSupport.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageClassLoaderSupport.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGeneratorRunner.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGeneratorRunner.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageOptions.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageOptions.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ProgressReporter.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ProgressReporter.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ProgressReporterJsonHelper.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ProgressReporterJsonHelper.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SVMHost.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SVMHost.java)
- [substratevm/src/com.oracle.svm.shared/src/com/oracle/svm/shared/util/ModuleSupport.java](substratevm/src/com.oracle.svm.shared/src/com/oracle/svm/shared/util/ModuleSupport.java)
- [substratevm/src/com.oracle.svm.truffle.tck/src/META-INF/native-image/native-image.properties](substratevm/src/com.oracle.svm.truffle.tck/src/META-INF/native-image/native-image.properties)
- [substratevm/src/com.oracle.svm.truffle.tck/src/com/oracle/svm/truffle/tck/AbstractMethodListParser.java](substratevm/src/com.oracle.svm.truffle.tck/src/com/oracle/svm/truffle/tck/AbstractMethodListParser.java)
- [substratevm/src/com.oracle.svm.truffle.tck/src/com/oracle/svm/truffle/tck/AllowListParser.java](substratevm/src/com.oracle.svm.truffle.tck/src/com/oracle/svm/truffle/tck/AllowListParser.java)
- [substratevm/src/com.oracle.svm.truffle.tck/src/com/oracle/svm/truffle/tck/PermissionsFeature.java](substratevm/src/com.oracle.svm.truffle.tck/src/com/oracle/svm/truffle/tck/PermissionsFeature.java)
- [substratevm/src/com.oracle.svm.truffle.tck/src/com/oracle/svm/truffle/tck/PrivilegedListParser.java](substratevm/src/com.oracle.svm.truffle.tck/src/com/oracle/svm/truffle/tck/PrivilegedListParser.java)
- [substratevm/src/com.oracle.svm.truffle.tck/src/com/oracle/svm/truffle/tck/resources/jdk_allowed_methods.json](substratevm/src/com.oracle.svm.truffle.tck/src/com/oracle/svm/truffle/tck/resources/jdk_allowed_methods.json)
- [truffle/src/com.oracle.truffle.tck.tests.language/src/com/oracle/truffle/tck/tests/language/TCKSmokeTestLanguage.java](truffle/src/com.oracle.truffle.tck.tests.language/src/com/oracle/truffle/tck/tests/language/TCKSmokeTestLanguage.java)
- [vm/mx.vm/mx_vm_gate.py](vm/mx.vm/mx_vm_gate.py)
- [wasm/mx.wasm/truffle.tck.permissions/unsafe_excludes.json](wasm/mx.wasm/truffle.tck.permissions/unsafe_excludes.json)
- [web-image/src/com.oracle.svm.hosted.webimage.test/src/com/oracle/svm/hosted/webimage/test/util/JTTTestSuite.java](web-image/src/com.oracle.svm.hosted.webimage.test/src/com/oracle/svm/hosted/webimage/test/util/JTTTestSuite.java)
- [web-image/src/com.oracle.svm.hosted.webimage/src/com/oracle/svm/hosted/webimage/codegen/ClosureCompilerSupport.java](web-image/src/com.oracle.svm.hosted.webimage/src/com/oracle/svm/hosted/webimage/codegen/ClosureCompilerSupport.java)
- [web-image/src/com.oracle.svm.webimage.jtt/src/META-INF/native-image/native-image.properties](web-image/src/com.oracle.svm.webimage.jtt/src/META-INF/native-image/native-image.properties)
- [web-image/src/com.oracle.svm.webimage.thirdparty/src/com/oracle/svm/webimage/thirdparty/JavaScriptBodyFeature.java](web-image/src/com.oracle.svm.webimage.thirdparty/src/com/oracle/svm/webimage/thirdparty/JavaScriptBodyFeature.java)

</details>



The **Web Image** backend is an experimental feature within the GraalVM Native Image infrastructure designed to compile Java applications directly into WebAssembly (Wasm). Unlike the standard Native Image pipeline that targets machine code (AMD64, AArch64), the Web Image backend produces a `.wasm` binary along with a JavaScript wrapper to facilitate execution in web browsers and other WebAssembly runtimes.

## Architecture and Code Generation Pipeline

The Web Image backend leverages the existing Native Image hosted infrastructure, including points-to analysis and the Graal compiler, but replaces the traditional machine code generation with a WebAssembly-specific pipeline.

### Integration with Native Image Stages
The Web Image generation follows the standard build stages defined in `ProgressReporter` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ProgressReporter.java:110-111](), but utilizes a specialized `SubstrateBackend` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:138]() tailored for Wasm.

1.  **Points-to Analysis**: The `BigBang` engine [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:84]() performs reachability analysis on the `AnalysisUniverse` [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisUniverse.java:1]() to determine the minimal set of types and methods.
2.  **Method Compilation**: The Graal compiler lowers Java bytecode into an intermediate representation (IR). For the Web Image backend, the backend translates this IR into WebAssembly instructions rather than native assembly.
3.  **Image Creation**: Instead of an ELF or Mach-O binary, the `Creating image` stage [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ProgressReporter.java:64]() produces a Wasm module.

### Data Flow Diagram: Java to WebAssembly

The following diagram illustrates how Java source code is transformed into a Web Image artifact using the Native Image components.

Title: Web Image Compilation Pipeline
```mermaid
graph TD
    subgraph "Hosted Environment"
        A["Java Bytecode"] --> B["AnalysisUniverse"]
        B --> C["BigBang Analysis"]
        C --> D["CompileQueue"]
        D --> E["Graal Compiler (Wasm Backend)"]
    end

    subgraph "Web Image Artifacts"
        E --> F["output.wasm"]
        E --> G["wrapper.js"]
    end

    subgraph "Runtime Environment"
        G --> H["JS Engine / Browser"]
        F --> H
    end

    style F stroke-dasharray: 5 5
    style G stroke-dasharray: 5 5
```
Sources: [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:84-102](), [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ProgressReporter.java:53-64]()

## Core Components and Implementation

The implementation of the Web Image backend is housed within the `web-image` directory and integrates with `com.oracle.svm.hosted` classes.

### Web Image Generation Logic
The generation process is orchestrated by specialized features and runners. The `NativeImageGenerator` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:25]() provides the entry point for the image building process, while the Web Image backend hooks into the `AbstractImage` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/FeatureImpl.java:90]() creation logic to define how the final binary is structured.

| Component | Responsibility |
| :--- | :--- |
| `ClosureCompilerSupport` | Optimizes the generated JavaScript wrapper code [web-image/src/com.oracle.svm.hosted.webimage/src/com/oracle/svm/hosted/webimage/codegen/ClosureCompilerSupport.java:1](). |
| `JavaScriptBodyFeature` | Handles the integration of `@JavaScriptBody` annotations for Java-to-JS interoperability [web-image/src/com.oracle.svm.webimage.thirdparty/src/com/oracle/svm/webimage/thirdparty/JavaScriptBodyFeature.java:1](). |
| `JTTTestSuite` | Provides testing infrastructure for the Web Image backend using Java TCK tests [web-image/src/com.oracle.svm.hosted.webimage.test/src/com/oracle/svm/hosted/webimage/test/util/JTTTestSuite.java:1](). |

### Runtime Integration (GC and Exceptions)
WebAssembly does not have a native garbage collector in all environments. The Web Image backend must either:
1.  **Linear Memory Management**: Implement a custom GC (like the Serial GC [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ProgressReporter.java:47]()) that operates on the Wasm linear memory.
2.  **Wasm-GC**: Utilize the experimental WebAssembly Garbage Collection proposal.

Similarly, exception handling is mapped to the WebAssembly `try-catch` instructions or implemented via JavaScript-assisted unwinding.

## JavaScript Wrapper and Interoperability

The Web Image backend generates a JavaScript wrapper that serves as the "host" for the Wasm module. This wrapper is responsible for:
*   **Loading and Instantiation**: Fetching the `.wasm` file and instantiating it with the necessary imports.
*   **Memory Management**: Exporting the `WebAssembly.Memory` object and providing utilities to read/write strings and arrays.
*   **Interop**: Mapping Java native methods (declared via `CEntryPoint` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:65]()) to JavaScript functions.

Title: Web Image Entity Association
```mermaid
graph LR
    subgraph "Java Space"
        J1["@CEntryPoint"] -- "Exposes" --> J2["AnalysisMethod"]
        J3["@JavaScriptBody"] -- "Defines" --> J4["Native Implementation"]
    end

    subgraph "Web Image Backend"
        B1["SubstrateBackend"] -- "Translates" --> B2["Wasm Instructions"]
        B3["ClosureCompilerSupport"] -- "Minifies" --> B4["JS Wrapper"]
    end

    subgraph "Wasm Space"
        W1["Exported Function"]
        W2["Linear Memory"]
    end

    J2 --> B1
    B2 --> W1
    B4 --> W1
    W2 -- "Managed by" --> B1
```
Sources: [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:65-100](), [web-image/src/com.oracle.svm.hosted.webimage/src/com/oracle/svm/hosted/webimage/codegen/ClosureCompilerSupport.java:1](), [web-image/src/com.oracle.svm.webimage.thirdparty/src/com/oracle/svm/webimage/thirdparty/JavaScriptBodyFeature.java:1]()

## Experimental Options and Configuration

The Web Image backend is controlled via specific hosted options. While standard options like `OptimizationLevel` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SVMHost.java:85]() apply, additional flags are required to trigger the Wasm backend.

*   **Target Selection**: The backend is activated when the target platform is set to a Web-compatible environment.
*   **Debugging**: Source-level debugging for Web Image is integrated with the standard `SourceLevelDebug` option [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/SubstrateOptions.java:108](), generating DWARF info that can be consumed by browser dev tools.

Sources: [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/SubstrateOptions.java:108-120](), [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:138-144]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common.json](common.json)
- [compiler/mx.compiler/mx_compiler.py](compiler/mx.compiler/mx_compiler.py)
- [compiler/mx.compiler/suite.py](compiler/mx.compiler/suite.py)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckLTSTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckLTSTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMain.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMain.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMaxValueTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMaxValueTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMiscTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMiscTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckOpenJDKTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckOpenJDKTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckVendorTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckVendorTest.java)
- [compiler/src/jdk.graal.compiler/.checkstyle_checks.xml](compiler/src/jdk.graal.compiler/.checkstyle_checks.xml)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/JVMCIVersionCheck.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/JVMCIVersionCheck.java)
- [docs/reference-manual/native-image/BuildOutput.md](docs/reference-manual/native-image/BuildOutput.md)
- [docs/reference-manual/native-image/assets/build-output-schema-v0.9.1.json](docs/reference-manual/native-image/assets/build-output-schema-v0.9.1.json)
- [espresso/mx.espresso/mx_espresso.py](espresso/mx.espresso/mx_espresso.py)
- [espresso/mx.espresso/suite.py](espresso/mx.espresso/suite.py)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/api/KlassRef.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/api/KlassRef.java)
- [espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/api/ModuleRef.java](espresso/src/com.oracle.truffle.espresso.jdwp/src/com/oracle/truffle/espresso/jdwp/api/ModuleRef.java)
- [espresso/src/com.oracle.truffle.espresso.launcher/src/com/oracle/truffle/espresso/launcher/EspressoLauncher.java](espresso/src/com.oracle.truffle.espresso.launcher/src/com/oracle/truffle/espresso/launcher/EspressoLauncher.java)
- [espresso/src/com.oracle.truffle.espresso.libjavavm/src/com/oracle/truffle/espresso/libjavavm/Arguments.java](espresso/src/com.oracle.truffle.espresso.libjavavm/src/com/oracle/truffle/espresso/libjavavm/Arguments.java)
- [espresso/src/com.oracle.truffle.espresso.libjavavm/src/com/oracle/truffle/espresso/libjavavm/arghelper/ArgumentsHandler.java](espresso/src/com.oracle.truffle.espresso.libjavavm/src/com/oracle/truffle/espresso/libjavavm/arghelper/ArgumentsHandler.java)
- [espresso/src/com.oracle.truffle.espresso.libjavavm/src/com/oracle/truffle/espresso/libjavavm/arghelper/PolyglotArgs.java](espresso/src/com.oracle.truffle.espresso.libjavavm/src/com/oracle/truffle/espresso/libjavavm/arghelper/PolyglotArgs.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/EspressoLanguage.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/EspressoLanguage.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/EspressoOptions.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/EspressoOptions.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/cds/Reader.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/cds/Reader.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/descriptors/EspressoSymbols.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/descriptors/EspressoSymbols.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ArrayKlass.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ArrayKlass.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/BootClassRegistry.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/BootClassRegistry.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ClassRegistries.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ClassRegistries.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ClassRegistry.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ClassRegistry.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ExtensionFieldsMetadata.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ExtensionFieldsMetadata.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/Field.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/Field.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/GuestClassRegistry.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/GuestClassRegistry.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/Klass.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/Klass.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/LinkedField.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/LinkedField.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/LinkedKlass.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/LinkedKlass.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/LinkedKlassFieldLayout.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/LinkedKlassFieldLayout.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/Method.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/Method.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ModuleTable.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ModuleTable.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ObjectKlass.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/ObjectKlass.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/PackageTable.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/PackageTable.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/PrimitiveKlass.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/PrimitiveKlass.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/RedefineAddedField.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/impl/RedefineAddedField.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/jni/JniEnv.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/jni/JniEnv.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/jni/NativeEnv.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/jni/NativeEnv.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/jni/RawBuffer.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/jni/RawBuffer.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/jvmti/JVMTIEnv.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/jvmti/JVMTIEnv.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/meta/Meta.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/meta/Meta.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/ClassInfo.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/ClassInfo.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/ClassRedefinition.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/ClassRedefinition.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/DetectedChange.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/DetectedChange.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/InnerClassRedefiner.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/InnerClassRedefiner.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/plugins/enums/EnumRedefinitionPlugin.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/plugins/enums/EnumRedefinitionPlugin.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/plugins/impl/ExternalPluginHandler.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/plugins/impl/ExternalPluginHandler.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/plugins/impl/RedefineListener.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/plugins/impl/RedefineListener.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/plugins/impl/RedefinitionPluginHandler.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/redefinition/plugins/impl/RedefinitionPluginHandler.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoContext.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoContext.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoEnv.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoEnv.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoException.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoException.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoExitException.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoExitException.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoReferenceDrainer.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoReferenceDrainer.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoShutdownHandler.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoShutdownHandler.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoThreadLocalState.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/EspressoThreadLocalState.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/GuestAllocator.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/GuestAllocator.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/JImageLibrary.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/runtime/JImageLibrary.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/substitutions/ModuleExtension.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/substitutions/ModuleExtension.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/threads/EspressoThreadRegistry.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/threads/EspressoThreadRegistry.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/InterpreterToVM.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/InterpreterToVM.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/Management.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/Management.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/ModulesHelperVM.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/ModulesHelperVM.java)
- [espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/VM.java](espresso/src/com.oracle.truffle.espresso/src/com/oracle/truffle/espresso/vm/VM.java)
- [regex/mx.regex/mx_regex.py](regex/mx.regex/mx_regex.py)
- [regex/mx.regex/suite.py](regex/mx.regex/suite.py)
- [sdk/CHANGELOG.md](sdk/CHANGELOG.md)
- [sdk/mx.sdk/mx_sdk.py](sdk/mx.sdk/mx_sdk.py)
- [sdk/mx.sdk/mx_sdk_shaded.py](sdk/mx.sdk/mx_sdk_shaded.py)
- [sdk/mx.sdk/mx_sdk_toolchain.py](sdk/mx.sdk/mx_sdk_toolchain.py)
- [sdk/mx.sdk/mx_sdk_vm.py](sdk/mx.sdk/mx_sdk_vm.py)
- [sdk/mx.sdk/mx_sdk_vm_impl.py](sdk/mx.sdk/mx_sdk_vm_impl.py)
- [sdk/mx.sdk/mx_sdk_vm_ng.py](sdk/mx.sdk/mx_sdk_vm_ng.py)
- [sdk/mx.sdk/suite.py](sdk/mx.sdk/suite.py)
- [sdk/src/org.graalvm.launcher.native/src/launcher.cc](sdk/src/org.graalvm.launcher.native/src/launcher.cc)
- [sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/hosted/Feature.java](sdk/src/org.graalvm.nativeimage/src/org/graalvm/nativeimage/hosted/Feature.java)
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Context.java](sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Context.java)
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Engine.java](sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Engine.java)
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/HostAccess.java](sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/HostAccess.java)
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Value.java](sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/Value.java)
- [sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/impl/AbstractPolyglotImpl.java](sdk/src/org.graalvm.polyglot/src/org/graalvm/polyglot/impl/AbstractPolyglotImpl.java)
- [substratevm/CHANGELOG.md](substratevm/CHANGELOG.md)
- [substratevm/mx.substratevm/mx_substratevm.py](substratevm/mx.substratevm/mx_substratevm.py)
- [substratevm/mx.substratevm/suite.py](substratevm/mx.substratevm/suite.py)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/api/HostVM.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/api/HostVM.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisField.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisField.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisMethod.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisMethod.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisType.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisType.java)
- [substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisUniverse.java](substratevm/src/com.oracle.graal.pointsto/src/com/oracle/graal/pointsto/meta/AnalysisUniverse.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AbstractCollectionPolicy.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AbstractCollectionPolicy.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AdaptiveCollectionPolicy.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AdaptiveCollectionPolicy.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AdaptiveCollectionPolicy2.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AdaptiveCollectionPolicy2.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AdaptiveWeightedAverage.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AdaptiveWeightedAverage.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AdaptiveWeightedAverageStruct.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AdaptiveWeightedAverageStruct.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AlignedHeapChunk.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/AlignedHeapChunk.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/BasicCollectionPolicies.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/BasicCollectionPolicies.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/CollectionPolicy.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/CollectionPolicy.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/DynamicCollectionPolicy.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/DynamicCollectionPolicy.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/GCAccounting.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/GCAccounting.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/GCImpl.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/GCImpl.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/Generation.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/Generation.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/GreyToBlackObjRefVisitor.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/GreyToBlackObjRefVisitor.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HeapChunk.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HeapChunk.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HeapChunkProvider.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HeapChunkProvider.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HeapImpl.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HeapImpl.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HeapParameters.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HeapParameters.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HeapVerifier.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HeapVerifier.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HostedImageHeapChunkWriter.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/HostedImageHeapChunkWriter.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/LibGraalCollectionPolicy.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/LibGraalCollectionPolicy.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/LinearLeastSquareFit.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/LinearLeastSquareFit.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/NumberSeq.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/NumberSeq.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/OldGeneration.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/OldGeneration.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/ProportionateSpacesPolicy.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/ProportionateSpacesPolicy.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/ReciprocalLeastSquareFit.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/ReciprocalLeastSquareFit.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/RuntimeImageHeapChunkWriter.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/RuntimeImageHeapChunkWriter.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/Space.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/Space.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/StackVerifier.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/StackVerifier.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/ThreadLocalAllocation.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/ThreadLocalAllocation.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/UnalignedHeapChunk.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/UnalignedHeapChunk.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/YoungGeneration.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/YoungGeneration.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/AlignedChunkRememberedSet.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/AlignedChunkRememberedSet.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/CardTable.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/CardTable.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/CardTableBasedRememberedSet.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/CardTableBasedRememberedSet.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/FirstObjectTable.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/FirstObjectTable.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/NoRememberedSet.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/NoRememberedSet.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/RememberedSet.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/RememberedSet.java)
- [substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/UnalignedChunkRememberedSet.java](substratevm/src/com.oracle.svm.core.genscavenge/src/com/oracle/svm/core/genscavenge/remset/UnalignedChunkRememberedSet.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/SubstrateOptions.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/SubstrateOptions.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/feature/InternalFeature.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/feature/InternalFeature.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/StackOverflowCheckFeature.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/snippets/StackOverflowCheckFeature.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/stackvalue/StackValueFeature.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/graal/stackvalue/StackValueFeature.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/heap/GC.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/heap/GC.java)
- [substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/heap/Heap.java](substratevm/src/com.oracle.svm.core/src/com/oracle/svm/core/heap/Heap.java)
- [substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/MemoryUtil.java](substratevm/src/com.oracle.svm.driver/src/com/oracle/svm/driver/MemoryUtil.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/FeatureImpl.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/FeatureImpl.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ImageClassLoader.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ImageClassLoader.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageClassLoaderSupport.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageClassLoaderSupport.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGeneratorRunner.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGeneratorRunner.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageOptions.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageOptions.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ProgressReporter.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ProgressReporter.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ProgressReporterJsonHelper.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/ProgressReporterJsonHelper.java)
- [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SVMHost.java](substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/SVMHost.java)
- [sulong/mx.sulong/mx_sulong.py](sulong/mx.sulong/mx_sulong.py)
- [sulong/mx.sulong/mx_sulong_fuzz.py](sulong/mx.sulong/mx_sulong_fuzz.py)
- [sulong/mx.sulong/mx_sulong_path_helpers.py](sulong/mx.sulong/mx_sulong_path_helpers.py)
- [sulong/mx.sulong/mx_sulong_suite_constituents.py](sulong/mx.sulong/mx_sulong_suite_constituents.py)
- [sulong/mx.sulong/suite.py](sulong/mx.sulong/suite.py)
- [sulong/tests/toolchain-launchers-tests/CMakeLists.txt](sulong/tests/toolchain-launchers-tests/CMakeLists.txt)
- [sulong/tests/toolchain-launchers-tests/runner.cpp](sulong/tests/toolchain-launchers-tests/runner.cpp)
- [tools/mx.tools/mx_tools.py](tools/mx.tools/mx_tools.py)
- [tools/mx.tools/suite.py](tools/mx.tools/suite.py)
- [truffle/CHANGELOG.md](truffle/CHANGELOG.md)
- [truffle/mx.truffle/mx_truffle.py](truffle/mx.truffle/mx_truffle.py)
- [truffle/mx.truffle/suite.py](truffle/mx.truffle/suite.py)
- [truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/TruffleInstrument.java](truffle/src/com.oracle.truffle.api.instrumentation/src/com/oracle/truffle/api/instrumentation/TruffleInstrument.java)
- [truffle/src/com.oracle.truffle.api.test/src/META-INF/native-image/proxy-config.json](truffle/src/com.oracle.truffle.api.test/src/META-INF/native-image/proxy-config.json)
- [truffle/src/com.oracle.truffle.api.test/src/META-INF/native-image/reflect-config.json](truffle/src/com.oracle.truffle.api.test/src/META-INF/native-image/reflect-config.json)
- [truffle/src/com.oracle.truffle.api.test/src/META-INF/native-image/serialization-config.json](truffle/src/com.oracle.truffle.api.test/src/META-INF/native-image/serialization-config.json)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ContextPreInitializationTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ContextPreInitializationTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ExposeToGuestTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ExposeToGuestTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/HostAccessTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/HostAccessTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/LanguageSPIHostInteropTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/LanguageSPIHostInteropTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ValueAPITest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ValueAPITest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ValueHostConversionTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ValueHostConversionTest.java)
- [truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ValueHostInteropTest.java](truffle/src/com.oracle.truffle.api.test/src/com/oracle/truffle/api/test/polyglot/ValueHostInteropTest.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/LanguageAccessor.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/LanguageAccessor.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleLanguage.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/TruffleLanguage.java)
- [truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/impl/Accessor.java](truffle/src/com.oracle.truffle.api/src/com/oracle/truffle/api/impl/Accessor.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/EngineAccessor.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/EngineAccessor.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotContextImpl.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotContextImpl.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotEngineImpl.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotEngineImpl.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotImpl.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotImpl.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotLanguageContext.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotLanguageContext.java)
- [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotValueDispatch.java](truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotValueDispatch.java)
- [truffle/src/com.oracle.truffle.tck.tests/src/com/oracle/truffle/tck/tests/ValueAssert.java](truffle/src/com.oracle.truffle.tck.tests/src/com/oracle/truffle/tck/tests/ValueAssert.java)
- [visualizer/mx.visualizer/mx_visualizer.py](visualizer/mx.visualizer/mx_visualizer.py)
- [vm/mx.vm/mx_vm.py](vm/mx.vm/mx_vm.py)
- [vm/mx.vm/suite.py](vm/mx.vm/suite.py)
- [wasm/mx.wasm/suite.py](wasm/mx.wasm/suite.py)
- [wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/AbstractBinarySuite.java](wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/AbstractBinarySuite.java)
- [wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/WasmFileSuite.java](wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/WasmFileSuite.java)
- [wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/WasmJsApiSuite.java](wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/WasmJsApiSuite.java)
- [wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/WasmPolyglotTestSuite.java](wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/WasmPolyglotTestSuite.java)
- [wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/WasmTestSuite.java](wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/WasmTestSuite.java)
- [wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/WasmTestUtils.java](wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/WasmTestUtils.java)
- [wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/suites/bytecode/BytecodeSuite.java](wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/suites/bytecode/BytecodeSuite.java)
- [wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/suites/bytecode/MultiInstantiationSuite.java](wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/suites/bytecode/MultiInstantiationSuite.java)
- [wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/suites/validation/ReferenceTypesValidationSuite.java](wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/suites/validation/ReferenceTypesValidationSuite.java)
- [wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/suites/validation/ValidationSuite.java](wasm/src/org.graalvm.wasm.test/src/org/graalvm/wasm/test/suites/validation/ValidationSuite.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/Assert.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/Assert.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/BinaryParser.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/BinaryParser.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/BinaryStreamParser.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/BinaryStreamParser.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/GlobalRegistry.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/GlobalRegistry.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/Linker.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/Linker.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/ModuleLimits.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/ModuleLimits.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/RuntimeState.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/RuntimeState.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/SymbolTable.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/SymbolTable.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmCodeEntry.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmCodeEntry.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmContext.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmContext.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmContextOptions.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmContextOptions.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmFunction.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmFunction.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmFunctionInstance.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmFunctionInstance.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmInstance.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmInstance.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmInstanceExports.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmInstanceExports.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmInstantiator.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmInstantiator.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmLanguage.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmLanguage.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmModule.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmModule.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmOptions.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmOptions.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmStore.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmStore.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmTable.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmTable.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmType.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/WasmType.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/api/JsConstants.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/api/JsConstants.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/api/WebAssembly.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/api/WebAssembly.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/constants/Bytecode.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/constants/Bytecode.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/constants/BytecodeBitEncoding.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/constants/BytecodeBitEncoding.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/constants/Instructions.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/constants/Instructions.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/exception/Failure.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/exception/Failure.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/exception/WasmException.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/exception/WasmException.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/exception/WasmJsApiException.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/exception/WasmJsApiException.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/globals/WasmGlobal.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/globals/WasmGlobal.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/ByteArrayWasmMemory.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/ByteArrayWasmMemory.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/NativeWasmMemory.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/NativeWasmMemory.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/UnsafeWasmMemory.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/UnsafeWasmMemory.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/WasmMemory.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/WasmMemory.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/WasmMemoryFactory.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/memory/WasmMemoryFactory.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/nodes/WasmFunctionNode.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/nodes/WasmFunctionNode.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/nodes/WasmRootNode.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/nodes/WasmRootNode.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/bytecode/BytecodeParser.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/bytecode/BytecodeParser.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/bytecode/RuntimeBytecodeGen.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/bytecode/RuntimeBytecodeGen.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/validation/BlockFrame.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/validation/BlockFrame.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/validation/ControlFrame.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/validation/ControlFrame.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/validation/IfFrame.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/validation/IfFrame.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/validation/LoopFrame.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/validation/LoopFrame.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/validation/ParserState.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/parser/validation/ParserState.java)
- [wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/BuiltinModule.java](wasm/src/org.graalvm.wasm/src/org/graalvm/wasm/predefined/BuiltinModule.java)

</details>



This glossary defines technical terms, architectural concepts, and jargon specific to the GraalVM codebase. It is intended to help onboarding engineers navigate the intersection of high-level concepts and their implementation in code.

## Core System Concepts

### Suite
In the GraalVM build system, a **Suite** is a fundamental unit of modularity. It is a directory containing a `mx.<suite_name>` subdirectory with a `suite.py` file that defines dependencies, projects, distributions, and libraries.
*   **Implementation**: Defined in `suite.py` files across the repository (e.g., `vm/mx.vm/suite.py`, `substratevm/mx.substratevm/suite.py`).
*   **Key Logic**: The `mx` tool parses these files to build a dependency graph of the entire GraalVM ecosystem.
*   **Sources**: [vm/mx.vm/suite.py:1-40](), [substratevm/mx.substratevm/suite.py:1-40]()

### Distribution
A **Distribution** is a build artifact produced by a suite. It can be a JAR file, a native executable, or a complex directory layout (like a GraalVM JDK image).
*   **Implementation**: Distributions are defined in the `distributions` dictionary within `suite.py`.
*   **Sources**: [vm/mx.vm/suite.py:88-99](), [sdk/mx.sdk/mx_sdk_vm_impl.py:97-120]()

### Component
A **GraalVM Component** is a pluggable unit (like a language or a tool) that can be added to a GraalVM installation. Components are registered via the `mx_sdk_vm` API.
*   **Key Class**: `mx_sdk_vm.GraalVmComponent` [sdk/mx.sdk/mx_sdk_vm.py:55-65]().
*   **Registration**: Components register themselves using `mx_sdk_vm.register_graalvm_component`.
*   **Sources**: [vm/mx.vm/mx_vm.py:55-80](), [sdk/mx.sdk/mx_sdk_vm_impl.py:120-178]()

## Native Image (SubstrateVM) Terms

### Points-To Analysis (BigBang)
The static analysis engine that determines the set of all types, methods, and fields reachable in a program. It is often referred to internally as "BigBang" because it starts from entry points and expands to the entire reachable universe.
*   **Key Class**: `com.oracle.graal.pointsto.BigBang` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:84-84]().
*   **Logic**: It constructs a `TypeFlow` graph to track how data flows through the program [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:89-89]().
*   **Sources**: [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:82-105]()

### Analysis Universe
The set of all code and heap objects discovered during Points-To Analysis.
*   **Key Class**: `com.oracle.graal.pointsto.meta.AnalysisUniverse` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:102-102]().
*   **Sources**: [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:100-107]()

### Substitution
A mechanism to replace JDK classes or methods with SubstrateVM-compatible versions during image building. This is used when the original JDK code relies on features not supported in AOT (like dynamic class loading).
*   **Annotation**: `@Substitute`.
*   **Logic**: Handled by `SubstitutionProcessor` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:95-95]().
*   **Sources**: [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:90-100]()

### Feature
A plugin for the Native Image generator that can participate in different phases of the build process (e.g., before analysis, during analysis, or after compilation).
*   **Key Interface**: `org.graalvm.nativeimage.hosted.Feature` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:72-72]().
*   **Sources**: [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:70-80]()

## Truffle Framework Terms

### Polyglot Context & Engine
The high-level API for executing guest language code. The `Engine` manages shared resources (like the compilation queue), while the `Context` represents an isolated execution environment for a specific set of guest languages.
*   **Key Classes**: `org.graalvm.polyglot.Engine` and `org.graalvm.polyglot.Context`.
*   **Implementation**: Managed by `PolyglotEngineImpl` [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotEngineImpl.java]() and `PolyglotContextImpl` [truffle/src/com.oracle.truffle.polyglot/src/com/oracle/truffle/polyglot/PolyglotContextImpl.java]().
*   **Sources**: [truffle/mx.truffle/suite.py:41-68](), [truffle/CHANGELOG.md:6-7]()

### Partial Evaluation (PE)
The process by which the Graal compiler takes a Truffle AST and a set of execution profiles to produce highly optimized machine code. It "partially evaluates" the interpreter with respect to the specific guest program.
*   **Key Class**: `OptimizedCallTarget`.
*   **Sources**: [truffle/CHANGELOG.md:16-16]()

### Truffle DSL
A set of annotations and an annotation processor used to simplify the implementation of Truffle Nodes, handling specializations and type guards automatically.
*   **Processor**: `TRUFFLE_DSL_PROCESSOR` [sulong/mx.sulong/suite.py:176-176]().
*   **Sources**: [truffle/CHANGELOG.md:9-15]()

## Language-Specific Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Sulong** | The LLVM bitcode interpreter built on Truffle. | `sulong/mx.sulong/mx_sulong.py` |
| **Espresso** | Java-on-Truffle; an implementation of the JVM using Truffle. | `espresso/mx.espresso/mx_espresso.py` |
| **GraalWasm** | WebAssembly engine built on Truffle. | `wasm/mx.wasm/suite.py` |
| **TRegex** | A regular expression engine that compiles regexes to Truffle ASTs or DFAs. | `truffle/mx.truffle/suite.py` |

## Mapping Concepts to Code Entities

### Build System Architecture
This diagram maps high-level build concepts to the Python scripts and suite definitions that implement them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        BuildTool["mx Build Tool"]
        SuiteDef["Suite Definition"]
        CompReg["Component Registration"]
        DistLayout["Distribution Layout"]
    end

    subgraph "Code Entity Space"
        MX_PY["mx.py (External)"]
        SUITE_PY["suite.py"]
        MX_SDK_VM["mx_sdk_vm.py"]
        MX_SDK_VM_IMPL["mx_sdk_vm_impl.py"]
    end

    BuildTool --> MX_PY
    SuiteDef --> SUITE_PY
    CompReg --> MX_SDK_VM
    DistLayout --> MX_SDK_VM_IMPL

    SUITE_PY -- "defines" --> Distributions["distributions = {...}"]
    MX_SDK_VM -- "calls" --> register_graalvm_component["register_graalvm_component()"]
    MX_SDK_VM_IMPL -- "manages" --> _registered_graalvm_components["_registered_graalvm_components"]
```
**Sources**: [vm/mx.vm/suite.py:1-100](), [sdk/mx.sdk/mx_sdk_vm_impl.py:96-178](), [vm/mx.vm/mx_vm.py:55-65]()

### Native Image Build Pipeline
This diagram maps the conceptual phases of Native Image generation to the primary Java classes responsible for their execution.

```mermaid
graph LR
    subgraph "Phases"
        Setup["1. Setup & Features"]
        Analysis["2. Points-To Analysis"]
        Universe["3. Universe Building"]
        Compile["4. AOT Compilation"]
    end

    subgraph "Implementation Classes"
        NIG["NativeImageGenerator"]
        BB["BigBang"]
        AU["AnalysisUniverse"]
        CQ["CompileQueue"]
    end

    Setup --> NIG
    Analysis --> BB
    Universe --> AU
    Compile --> CQ

    NIG -- "orchestrates" --> BB
    BB -- "populates" --> AU
    AU -- "provides data to" --> CQ
```
**Sources**: [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:25-145](), [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:84-105]()

## Infrastructure & Tooling

### mx
The command-line tool used for building, testing, and managing GraalVM suites. It is written in Python and serves as a wrapper around various compilers and build systems.
*   **Version Management**: Specified in `common.json` [common.json:7-7]().
*   **Sources**: [common.json:1-10]()

### LabsJDK
A specialized distribution of the JDK that includes **JVMCI** (JVM Compiler Interface), which is required for the Graal compiler to run as a JIT.
*   **Definitions**: Managed in `common.json` under the `jdks` key [common.json:10-58]().
*   **Sources**: [common.json:10-60]()

### Gate
A set of automated tests and checks (like checkstyle) that must pass before code is merged.
*   **Implementation**: Registered in `mx_<suite>.py` via `mx_gate.add_gate_runner`.
*   **Sources**: [vm/mx.vm/mx_vm.py:119-119](), [sdk/mx.sdk/mx_sdk_vm_impl.py:117-117]()

### JVMCI
The **Java Virtual Machine Compiler Interface**. It allows a compiler written in Java (like Graal) to be used as a dynamic compiler by the JVM.
*   **Implementation**: Integrated into LabsJDK. Version checks are performed by `JVMCIVersionCheck` [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:31-31]().
*   **Sources**: [substratevm/src/com.oracle.svm.hosted/src/com/oracle/svm/hosted/NativeImageGenerator.java:25-40]()