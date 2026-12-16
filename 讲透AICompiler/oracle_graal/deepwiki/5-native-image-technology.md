<!-- source: DeepWiki mcp.deepwiki.com · repo oracle/graal · page 5 Native Image Technology · fetched 2026-11-17 -->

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

